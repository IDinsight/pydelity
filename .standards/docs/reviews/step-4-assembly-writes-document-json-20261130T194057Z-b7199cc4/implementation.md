<!-- STANDARDS
Artifact: REVIEW
Cycle: step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4`
`ReviewKind`: `IMPLEMENTATION` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Seventh re-review (2026-12-03): recovery frame 1 (the twelfth
  user rework, from `SYNCHRONIZING`, owner Scoper, `ResumeAt: SYNCHRONIZING`,
  `RerunThrough: REVIEWING_FINAL`) and frame 2 (the thirteenth user rework, a
  higher assembly output-token default, from `REVIEWING_FINAL`, owner Scoper,
  `ResumeAt: REVIEWING_FINAL`, `RerunThrough: DOCUMENTING`) are active. The
  earlier frame 2 (the final review's split-row F-002) was popped when the
  final review resumed. This review is a rerun state on the new frame 2's
  route, entered by Tester's `FORWARD` handoff. Outstanding obligations are
  inactive; `BaselineReconciliation` and `PendingVerificationCadence` are
  `NONE`. `check.mjs` at the start reported four problems, all in this report
  (`COMPLETE` without `AC-114`–`AC-117`), which this re-review reconciles.
- **Seventh re-review inputs (current).** SHA-256, first 16 hex digits. Scope
  `8b980978cf9b5239` (revised in `c969ff1`: adds `AC-114`–`AC-117`, a
  constraint, two non-goals and three notes; no other condition changed),
  design `df223b83dc3f6175` (revised in `2e642e6`: decision 26,
  **Defaults**, **Settings**, **Requests**, the stand-in paragraph, criteria
  for `AC-114`–`AC-116`, build step 18, risks, alternatives), plan
  `d15501895b896762` (`COMPLETE`, `AFTER_IMPLEMENTATION`, DEV-022 `DONE`),
  verification report `e196c6ce3cea6cdb` (`COMPLETE`, `REVERIFY`, `FULL`,
  target `NONE`, seventh reverification, V01–V09, EE 30–35), context
  `9556cdc82e3ca38a` (unchanged). Final review `0feb191f93cbae05` (R46, R48
  and the routing to this rework) and documentation record
  `d33645c6c206101d` read for context only.
- Seventh re-review range: `ad4af74` (the sixth re-review's assessed head) to
  `c3ec331` on `tz6/step4`, equal to `origin/tz6/step4`, clean working tree
  apart from this report. Source commit `5d31512`: `assembling/llm.py`,
  `config/schemas.py`, `providers/ledger_model.py`, both example config files
  and the generated `configuration.md`; `git diff 2e642e6 5d31512 -- src docs
  examples` hashes to `1c6314fc6c5c1a54`, the identity Developer recorded.
  Tests: `c3ec331` (`fixtures/mock_providers.py`,
  `assembling/test_assembly.py`, `assembling/test_reruns.py`), whose `git diff
  5d31512 c3ec331 -- tests` hashes to `5da3b72289718212`, the identity Tester
  assessed (its report says the changes were not yet committed; `c3ec331`
  commits exactly them). Nothing under `src`, `docs`, `examples`, `scripts`,
  `pyproject.toml`, `uv.lock` or `.github/` changed after `5d31512`.
  Documenter's `c9d436b` (the assembly guide and `next_cycle_inputs.md`) lies
  in the range and was read only for the guides `AC-116` names.
- Libraries read for DEV-022's behavior: `pydantic-ai-slim` 2.69.0
  (`agent/abstract.py` `run` with an event stream handler,
  `models/anthropic` stream opening, error mapping and usage,
  `models/_request_timeout.py`, `profiles/anthropic.py` output maxima),
  `anthropic` 2.10.0, `openai` 3.53.0 (both on `httpx2`).
- Seventh re-review scope: DEV-022 against decision 26 and build step 18,
  Tester's V01–V09 and EE 30–35, the stand-in's streamed replies, the
  128,000 figure, and probes of streamed-request faults the tests do not
  cover (Checks and Results).
- **Sixth re-review inputs (history).** SHA-256, first 16 hex digits. Scope
  `185776a0136ea409` (unchanged, so the acceptance set is unchanged), design
  `12b5b8db57ac669e` (revised in `9c69cfa`: decision 23, **Joining text**,
  **Checks** `verdict_joins`, the `AC-107` criterion, build step 17, risks,
  rejected alternatives), plan `c45c93cd690a5a87` (`COMPLETE`,
  `AFTER_IMPLEMENTATION`, DEV-021 `DONE`, approved by the user on 2026-12-03),
  verification report `d6df9996b23417ad` (`COMPLETE`, `REVERIFY`, `FULL`,
  target `NONE`, sixth reverification, R01–R08, EE 26–29), context
  `9556cdc82e3ca38a` (unchanged), final review `cbefb1329d93a96d` (`BLOCKED`
  on F-002 and G-2) and documentation record `42ee34e188c9acca`, both read for
  context only.
- Sixth re-review range (history): `8030c1d` (the fifth re-review's assessed head) to
  `ad4af74` on `tz6/step4`, equal to `origin/tz6/step4`, clean working tree
  apart from this report and `STATE.md`. Source commit `91d6d0c`:
  `assembling/validators.py`, `assembling/prompts.py` and the generated
  `assembly-checks.md`; `git diff 9c69cfa 91d6d0c -- src docs` hashes to
  `69b8a8136917cd00`, the identity Developer recorded. Tests: `ad4af74`, whose
  `git diff 91d6d0c ad4af74 -- tests` (`assembling/test_chains.py` only, 649
  lines added) hashes to `09d0a8f4d96afcb5`, the identity Tester assessed.
  Between `8030c1d` and `9c69cfa`, `src`, `tests`, `pyproject.toml`, `uv.lock`,
  `.github/` and `examples/` are unchanged; Documenter's `d2435b8` changed the
  guides, `next_cycle_inputs.md` and one prose literal in
  `scripts/generate_reference_docs.py`, which the final review assessed.
  Nothing under `src`, `docs`, `scripts`, `pyproject.toml`, `uv.lock`,
  `.github/` or `examples/` changed after `91d6d0c`.
- Real data read (sixth re-review): CAPS Grade 3's 2026-12-03 rerun folder
  `pydelity-output/real-0.5.0b/extra/caps_english_hl_grade_3/` (git-ignored):
  its page files, verdict files and the overview chain's saved answer
  `assembly/chain-544f0c4eec81a48d.json` (PDF pages 28–35).
- Sixth re-review scope (history): DEV-021 against design build step 17, the final
  review's F-002 against the CAPS Grade 3 chain and both orders, Tester's
  R01–R08 and EE 26–29, the shapes build step 17 names and others it does not,
  and regressions in the earlier spanning-cell rules (Checks and Results).
- **Fifth re-review inputs (history).** Identities are the first 16 hex digits
  of SHA-256. Scope `.standards/docs/scope/<id>.md` `185776a0136ea409`
  (unchanged, so the acceptance set is unchanged), design
  `.standards/docs/specs/<id>.md` `a22c6a45c34ca3d6` (revised in `23f3e6c`:
  decision 23, **Joining text**, **Checks** `verdict_joins`, the verdict rules'
  last-row sentence, the `AC-107` criterion, build step 16, risks, rejected
  alternatives), plan `.standards/docs/development/<id>.md`
  `c5c2b84e508a45b6` (`COMPLETE`, DEV-020 `DONE`, approved by the user on
  2026-12-02), verification report `.standards/docs/verification/<id>.md`
  `2df942fa188a7670` (`COMPLETE`, `FULL`, fifth reverification, EE 22–25,
  S01–S12), context `.standards/CONTEXT.md` `9556cdc82e3ca38a` (unchanged).
  The documentation record `5f8e20775c39fdcd` and the final review were read
  for context only.
- Fifth re-review range (history): `8445816` (the fourth re-review) to `8030c1d` on
  `tz6/step4`, equal to `origin/tz6/step4`, clean working tree apart from this
  report. Source commit `c5fdd7a`: `assembling/chains.py`
  (`ChainContext.stands_on`, `_repeated_cells`, `_cell_joins`),
  `assembling/validators.py` (`check_verdict_joins` and its helpers),
  `assembling/prompts.py`, `verifying/prompts.py` and the generated
  `assembly-checks.md`; `git diff 1c8caa3 c5fdd7a -- src docs` hashes to
  `f7d4a80e21f5d537`, the identity Developer recorded. Tests: `8030c1d`, whose
  `git diff c5fdd7a 8030c1d -- tests` (`assembling/test_chains.py` only)
  hashes to `7f1fc8c50599e2e4`, the identity Tester assessed. `scripts/`,
  `pyproject.toml`, `uv.lock`, `.github/` and `examples/` are unchanged from
  `1c8caa3`.
- Fourth re-review inputs (history): scope `185776a0136ea409`, design
  `b84040d0d2aa8d44`, plan `e4b2290b00c7e05d`, verification report
  `38b948008ecbb57e`, context `9556cdc82e3ca38a`.
- Fourth re-review range (history): `1796771` (the final review's pass; source unchanged since
  this report's third re-review at `b459d04`, apart from Documenter's
  `scripts/generate_reference_docs.py` change in `bf33248`, which the final
  review assessed) to `8445816` on `tz6/step4`, equal to `origin/tz6/step4`.
  Clean working tree apart from this report. Source commits: `49b6350`
  (`assembling/chains.py` `_answer_unit`, `assembling/schemas.py` docstrings),
  `1836422` (`verifying/schemas.py`, `validators.py`, `prompts.py`,
  `assembling/chains.py`, `validators.py`, `prompts.py`, `report/html.py`),
  `1c8caa3` (`extracting/schemas.py`, `prompts.py`, `validators.py`,
  `text_layer.py`, `extraction.py`, `review.py`, `verifying/prompts.py`,
  `assembling/chains.py`, `validators.py`, `prompts.py`, `schemas.py`), each
  with generated reference pages. Tests: `8445816`, whose
  `git diff 1c8caa3 8445816 -- tests` hashes to `c3073538570f9c36`, the
  identity Tester assessed; `src/`, `scripts/`, `docs/`, `pyproject.toml`,
  `uv.lock`, `.github/` and `examples/` are unchanged from `1c8caa3`.
- Real data read: the page files and verdicts of
  `pydelity-output/real-0.5.0b/extra/gpf_math/` (git-ignored, the 2026-12-02
  runs) for PDF pages 21–23 and 42–44, and
  `data/afrikaans_math_grade_1_term_1.pdf`
  pages 8, 11 and 212.
- Earlier passes (history): third re-review `d6f88d4` to `b459d04`; second
  `b3070c5` to `b50aa19`; first `6875199` (`main`, tag `v0.4.0`) to
  `b3070c5`. Code outside the current range is unchanged, so those conclusions
  hold apart from the rows updated below.
- Fifth re-review scope (history): DEV-020 against design build step 16, F-003 and F-004
  against their reproducers, the limitations the revision settles, the GPF math
  shapes, Tester's S01–S12 and the corrected W04–W06, and new probes for shapes
  the page-by-page rules might reject (Checks and Results).
- Current acceptance set: `AC-001`–`AC-015`, `AC-017`–`AC-022`,
  `AC-024`–`AC-028`, `AC-030`, `AC-031`, `AC-039`–`AC-054`,
  `AC-056`–`AC-059`, `AC-064`–`AC-082`, `AC-085`, `AC-087`, `AC-089`,
  `AC-091`–`AC-104`, `AC-106`–`AC-108`, `AC-110`–`AC-117`. The retired IDs the
  scope lists, `AC-105` and `AC-109` included, are historical only.
- Excluded: the README, guides and `artifacts/next_cycle_inputs.md` content
  left to Documenter, and the real runs of `AC-075`–`AC-077`, `AC-111` and
  `AC-117`.
- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist).
- Session: the seventh re-review's conversation began with the Reviewer
  invocation and holds no authoring history. The client gives no session
  metadata, so freshness is not machine-certified. It ran on Claude Opus 5.5;
  the authoring models are unknown. It used no subagents; it read the
  `claude-api` skill's model reference for the 128,000 figure. The sixth and
  fifth re-reviews ran the same way, without the skill. In the fourth
  re-review, two read-only subagents, given the code and design and not this
  report's conclusions, probed decision 23 and decisions 24–25 with scratch
  scripts outside the repository; every finding was rerun by Reviewer.

## Contract and Evidence Assessment

"Tester" means the verification report's evidence (its scenario IDs and EE
numbers). "Reviewer" means a Reviewer diagnostic or inspection under **Checks
and Results**. DEV-022 changes two setting defaults and how assembly's
requests are sent and recorded (streamed, through the same SDK clients), not
what assembly asks, checks or writes, so rows it does not touch keep their
earlier disposition: their code is unchanged apart from that, and the full
suite passes at `c3ec331`, every assembly request in it now streamed.

| Obligation | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001 | Tester X01, P01; `_steps` and `_document_steps` inspected | Supported. |
| AC-002 | Tester P02, P03; `_assembly_pages` | Supported. |
| AC-003 | Tester CLI `--pages` test, P02 | Supported. |
| AC-004 | Tester A15 | Supported. |
| AC-005 | Tester X01 and the pause tests | Supported. |
| AC-006 | Tester P01, P02 | Supported. |
| AC-007 | Tester P03 | Supported. |
| AC-008 | Tester A27 | Supported. |
| AC-009 | Tester A25 | Supported. |
| AC-010 | Tester example-file test | Supported. |
| AC-011 | Tester J01, J02 | Supported. |
| AC-012 | Tester every assembling test, J14, W02 | Supported. A `repeat` continuing cell's later cell is left out and recorded (`repeat_cell`), as a `repeat` cell join is. |
| AC-013 | Tester J01, J03, J04 | Supported. |
| AC-014 | Tester A13, A14 | Supported. See the limitation on a placed figure of role `artifact`. |
| AC-015 | Tester J04 | Supported. |
| AC-017 | Tester A23, A24, W27, W28; Reviewer check of image boxes on the real pages | Supported. Image boxes use the page's rotation matrix and the same grid as the text boxes. |
| AC-018 | Tester J12, J14; Reviewer read of `_continuing_cells` and `_row_drops` | Supported. Each continuing cell code cannot apply is skipped and listed `verdict_not_applied`, as decision 4 lists them. |
| AC-019 | Reviewer search of the added lines in `src/`, `tests/`, `scripts/` and the reference pages | Supported. No workflow IDs, dates or process notes. |
| AC-020 | Tester J01, J05, A04 | Supported. |
| AC-021 | Tester J01, J05 | Supported. |
| AC-022 | Tester J01–J04, J11, J14, J15, W01; Reviewer read of `_cell_joins` | Supported. A continuing cell's text join replaces the split row's cell join for its cells. |
| AC-024 | Tester J07–J09, W10 | Supported. Placed figures are not offered and do not end the run of figures after a table. |
| AC-025 | Tester J10 | Supported. |
| AC-026 | Tester A01–A03, J03, J16–J19, S01–S12, R01–R08 | Supported, with spanning cells included (F-003, F-004 and the final review's F-002 shapes). |
| AC-027 | Tester A04, A05, H02; W20, W21; EE 21 | Supported. Decisions use page-break verification's checks, continuing cells included. |
| AC-028 | Tester A06, J02 | Supported. |
| AC-030 | Tester A07 | Supported. |
| AC-031 | Tester J13, W08 | Supported. |
| AC-039 | Tester T02 | Supported. |
| AC-040 | Tester T05 | Supported. |
| AC-041 | Tester T08 | Supported. |
| AC-042 | Tester T09 | Supported. |
| AC-043 | Tester T11 | Supported. |
| AC-044 | Tester T10 | Supported. |
| AC-045 | Tester H01, report no-verifier test | Supported. |
| AC-046 | Tester X02, G01 | Supported. |
| AC-047 | Tester X02, A19–A21, A28 | Supported. |
| AC-048 | Tester T06, T07 | Supported. |
| AC-049 | Tester A02, A06, T05, T07, X01, W29 | Supported. |
| AC-050 | Tester A01, A05, A11, T05 | Supported. |
| AC-051 | Tester J01, A27, X02, T01 | Supported. |
| AC-052 | Tester X03, T14, B01, A26, X01, A29, E1 | Supported. The estimate code is unchanged. |
| AC-053 | Tester A26 | Supported. |
| AC-054 | Tester A16, rerun test | Supported. |
| AC-056 | Tester A22 | Supported. |
| AC-057 | Tester A17, A18 | Supported. |
| AC-058 | Tester A17 | Supported. |
| AC-059 | Tester H01–H03; Reviewer read of the report's continuing-cell lines | Supported. The new lines hold integers and fixed join names only. |
| AC-064 | Tester Scenario Budget, with the user's fifth (S01–S12), sixth (R01–R08) and seventh (V01–V09) targeted increases | Supported for the cases it names. S01 and S03 cover the F-003 and F-004 shapes, R01–R05 the final review's F-002 shapes in both orders, V01–V09 streamed assembly requests. |
| AC-065 | Tester EE 34, EE 17; `ci.yml` unchanged | Supported: 3.13 and 3.14 at `5d31512` with these tests. |
| AC-066 | Tester EE 34 (macOS at `5d31512`); EE 13 and CI run `46762502380` on `b50aa19`, reused | Supported. See the `AC-066` limitation. |
| AC-067 | Tester EE 34 | Supported. |
| AC-068 | `pyproject.toml` description | Supported for the package description. README: permitted dependency on Documenter. |
| AC-069 | `.release-please-manifest.json` at `0.4.0` | Supported for release readiness; the release follows sign-off and merge. |
| AC-070 | none | Permitted dependency on Documenter. |
| AC-071 | Tester EE 34; Reviewer regeneration check at `c3ec331` | Supported for the generated pages. Guides: permitted dependency on Documenter. |
| AC-072 | none | Permitted dependency on Documenter. |
| AC-073 | none | Permitted dependency on Documenter. |
| AC-074 | none | Permitted dependency on Documenter. |
| AC-075 | none | Permitted dependency on the user's real runs. |
| AC-076 | none | Permitted dependency on the user's real runs. |
| AC-077 | none | Permitted dependency on the user's real runs. |
| AC-078 | Tester J02, J03, J07, A19, W01, W03 | Supported. Spans come from the answer. |
| AC-079 | Tester J01, rerun test | Supported. |
| AC-080 | Tester J02, J06, J14, W02 | Supported. |
| AC-081 | Tester A08, A09 | Supported. |
| AC-082 | Tester A06 | Supported. |
| AC-085 | Tester T01, T12, T13 | Supported. |
| AC-087 | Tester A11 | Supported. |
| AC-089 | Tester A10, A11 | Supported. |
| AC-091 | Tester T01, T15 | Supported. |
| AC-092 | Tester C01, C02, B01, A12 | Supported. |
| AC-093 | Tester T14 | Supported. |
| AC-094 | Tester T03, T04 | Supported. |
| AC-095 | Tester J01–J04 | Supported. |
| AC-096 | Tester EE 9, EE 21; Reviewer read of the new prompt sentences | Supported. They name no language and no particular mark. |
| AC-097 | Tester J13 | Supported. |
| AC-098 | Tester E2–E4 | Supported. |
| AC-099 | Tester E4 | Supported. |
| AC-100 | Tester EE 16, E1 | Supported. The estimate code is unchanged. |
| AC-101 | none | Permitted dependency on Documenter. |
| AC-102 | Tester EE 14, EE 19 | Supported for the generated pages. Guides: permitted dependency on Documenter. |
| AC-103 | Tester W09, W23–W26 (controls EE 20); Reviewer read of `_figure_cell`, `_figure_cell_problem` and the rules | Supported. The rules ask for each picture in a cell as a figure with its cell; `content` fails a cell of a non-table item, a missing row and a cell its row does not list; the page file maps the ref to the table's ID. |
| AC-104 | Tester W09–W11 (controls EE 20); Reviewer read of `_placed_cells`, `_placed_in`, `_table`, `_offered_figures` and `_figure_problem`; subagent runs rerun | Supported. Each placed figure is listed once, by the cell holding its page cell, in a one-page table, a copied row and an answer cell, and by no cell when a verdict leaves its page cell out. See the limitations on furniture and list entries. |
| AC-106 | Tester W01–W03, W12–W22 (controls EE 20), S03, S06 (controls EE 24); Reviewer read of `_continuing_cell_problems`, `_continuing_repeat_problems`, `_continuing_cell_values` and the verdict rules, the last-row sentence included | Supported. Each rule of decision 23 fails when it should, and the comparison gives one difference per earlier cell. The judge request carries the rule to name the cell in the last row of a label column given one cell per row, and a verdict naming such an empty cell passes. |
| AC-107 | Tester W01–W07 (controls EE 20), S01–S12 (controls EE 24), R01–R08 (controls EE 28); Reviewer recheck of the CAPS Grade 3 overview chain from its saved folder, probes P1–P9 and N1–N2, a pre-fix control, and the fifth re-review's reruns | Supported. Correct answers pass every check on the first answer: nested labels that start in different rows (F-003, GPF math PDF 22–23), a label over two or four breaks whose middle pages give its column as one cell, one empty cell per row, a reprinted `repeat` label or a mix (F-004), nested labels over two breaks, a label's text over an empty earlier cell beside a split row, a later table kept only in a spanning cell, and now a label in a row split at one break that goes on past another, in either order (the final review's F-002: R01–R05, CAPS Grade 3 PDF 31–33, P1–P9). The wrong answers the design lists are sent back (R06–R08, N1, N2). See the limitations on a label split into two cells. |
| AC-108 | Tester W08 (control EE 20); Reviewer read of `_answer_unit` and `_unit_pieces` | Supported. Role and label come from the first piece in reading order whose item has the unit's kind. |
| AC-110 | Tester EE 25, EE 27, EE 29, EE 34; Reviewer regeneration check at `c3ec331` and the sixth re-review's read of the `assembly-checks.md` change | Supported for the generated pages: `page-break-json.md` (`continuing_cells`), `page-break-checks.md`, `assembly-checks.md` (spanning cells as restated page by page, now with the split-row rules, placed figures), `page-json.md` and `document-json.md` (`cell`, cell figures, role and label), `extraction-checks.md` (`images_dropped`). Guides: permitted dependency on Documenter, whose rerun follows (see the note on the guides). |
| AC-111 | Final review G-2 (GPF math, GPF reading and the Afrikaans guide accepted by the user on 2026-12-03) and R46 (CAPS Grade 3's rerun stopped at the outline's 32,000 output tokens) | Permitted dependency on the user's real runs. Left: CAPS Grade 3 PDF pages 28–35 and 89–90, now on `c3ec331` or later with the defaults, which is also `AC-117`'s run. Every saved assembly answer is asked again there, since `max_output_tokens` is among its inputs (design risks). |
| AC-112 | Tester W27–W33 (controls EE 20); Reviewer check of the image boxes on the three Afrikaans pages; subagent's clipped-image runs rerun | Supported. See the clipped-image limitation. |
| AC-113 | Tester W01–W33, S01–S12, R01–R08, EE 27 | Supported for every case it names. |
| AC-114 | Tester V01–V03 (controls EE 33), EE 35; Reviewer read of `AssemblyConfig`, `providers/factory.py` (`max_tokens` from the step's setting), PydanticAI's Claude profile, and the `claude-api` skill's model reference | Supported. The default is 128,000 for every model, and every assembly request, the outline's included, sends it (`max_tokens` on Anthropic, `max_output_tokens` on OpenAI). The figure is Claude Opus 5.5's documented maximum output (the skill's model table and its note that the SDKs need streaming for values that large, cached 2026-11-03) and the value PydanticAI's profile holds from Anthropic's Models API, so PydanticAI sends it unlowered. The live provider page was not fetched (limitation). |
| AC-115 | Tester V01–V09 (controls EE 33); Reviewer read of `run_agent`, `LedgerModel.request_stream`, PydanticAI's streaming path, and probes Q1–Q4 | Supported. Every assembly request streams with the SDK client's 3,600-second timeout, translation's and the earlier steps' do not, and pydelity sets no PydanticAI `request_timeout`, so the timeout bounds each wait, not the whole answer (Q3: a 1-second timeout and a 5.4-second stream finish). Refused, cut-off, unusable and dropped answers, an error event part way (Q1, Q2) and a stall past the timeout (Q4) each stop with the right error and one `cost.jsonl` line. Whether a real long answer finishes in time rests on `AC-117`. |
| AC-116 | Tester EE 34, EE 35, V09; Reviewer read of the docstrings and regeneration check at `c3ec331` | Supported for the generated configuration page and the example files: the default, that it is the most the default model gives in one answer, that a model allowing fewer needs it lowered, that the estimate's maximum and the `max_cost` reserve count it per request, and what the timeout bounds. Guides: permitted dependency on Documenter (see the note on the guides). |
| AC-117 | none | Permitted dependency on the user's real run of CAPS Grade 3 with real Anthropic models and no setting changed but the pauses. |

Developer's DEV-022 claims match the code, the libraries and the Reviewer's
probes. `run_agent` passes `_ignore_events` only when the step model's step is
assembly, so PydanticAI's `run` streams each model request through
`LedgerModel.request_stream`; translation's requests, which share `run_agent`,
and the earlier steps' stay unstreamed (V01, V02). `request_stream` holds the
reserve as `request` does and records the response in a `finally` around the
`yield`, so a clean close, a refused, cut-off or unusable answer, a stream the
provider breaks and a run that stops while the stream is open each give one
line; a failure before the stream opens gives none and keeps the SDK's
retries, and `answer_started` follows whether the stream opened. PydanticAI
maps a broken stream's SDK and transport errors to `ModelAPIError` (its
`map_api_errors` wraps the stream's reading), and its usage from Anthropic's
stream events is replaced, not added, as each event's figures are cumulative,
so a real `message_delta` that repeats the input and cache figures is not
counted twice. The estimate and `SpendGuard` take `max_output_tokens` from the
step's settings, so both follow the new default with no code change.
`factory.py` sets `max_tokens` in the model settings, so PydanticAI's own
choice to stream an unstreamed request with no `max_tokens` never applies.
DEV-022 adds no compatibility code: a config file that sets the old values
keeps them, and saved answers are asked again, as the design states.

Developer's DEV-021 claims match the code and the Reviewer's reruns:
`_Continuing.anchor` (the cell a continuing cell stands on, else its later cell
when the verdicts keep it) replaces the standing cell wherever spanning cells
were found, `_merged_table_problems` passes the atoms of the spanning cells
whose rows include the merged row to `_merged_row_problems`, `_split_tables`
lets a spanning cell hold the two tables of each `merge_split_row` piece whose
merged row (`_merged_row`, through `_rows_with_both`) lies within its rows, and
`ChainContext.joins` and `_split_cells` are unchanged. The chain request's
rules and the `check_verdict_joins` docstring say what the design says, and
`PROMPT_VERSION` stays 1 as the design states. DEV-021 adds no compatibility
code. Its widening also checks a continuing cell that stands on none when the
verdicts keep its later cell, which was not checked before. Every earlier
scenario still passes unchanged (Tester EE 26, the suite here), and the answers
this newly sends back, such as a copied row holding such a later cell (R08, the
saved CAPS answer's remaining failure), break `AC-107`'s one cell.

Developer's DEV-017 to DEV-020 claims match the code. DEV-020 replaces the
spanning-cell rules DEV-018 built, as its plan note says, and its Self-Check
results (the three replaced message checks, the scratch runs, the Reviewer's
reproducers) match the Reviewer's reruns. No compatibility code the contract
did not ask for was found: a page file holding a figure without `cell`, and a
verdict, decision or `document.json` holding a piece without
`continuing_cells`, fail to load and are made again, with no default,
migration or fallback. DEV-020 adds none: saved verdicts and chain answers are
reused only because both prompt versions stay 1, which the design states as a
risk.

## Checks and Results

Seventh re-review, 2026-12-03, from `/Users/tzz/Projects/private/idi/pydelity`
at `c3ec331`, macOS arm64, `.venv` CPython 3.13 (editable install linking
`src/`). Reviewer diagnostics; they do not replace Tester's formal evidence.
They supersede the sixth re-review's runs of the same commands. Scratch files
are in `$TMPDIR/rv15/` and the session scratchpad
`/private/tmp/claude-501/s/841484451096/scratchpad/rv15/`, outside the
repository.

- `node .standards/bin/check.mjs` at the start: four problems, all in this
  report (`COMPLETE` without `AC-114`–`AC-117`), reconciled here.
- Identities: `git diff 2e642e6 5d31512 -- src docs examples` hashes to
  `1c6314fc6c5c1a54` and `git diff 5d31512 c3ec331 -- tests` to
  `5da3b72289718212`, the identities Developer and Tester recorded; `git diff
  --stat 5d31512 c3ec331` outside `tests/` touches only `.standards/`.
- `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q -p no:warnings`:
  429 passed, exit 0. Doctests (`--doctest-modules src`): 52 passed, 1
  skipped. `ruff check`, `ruff format --check` (124 files), `ty check` and
  `interrogate` (100%) on `scripts src tests`: all pass; the working tree
  stayed clean apart from this report (`interrogate` rewrote the tracked badge
  with the same content).
- Reference pages: `git archive HEAD` into `$TMPDIR/rv15/refcheck`,
  `scripts/generate_reference_docs.py` there (16 pages), then Prettier 3.10.1
  from prek's hook cache on the reference folder: no difference from `HEAD`
  apart from the untracked `reference/.claude` editor folder.
- CI: `.github/workflows/ci.yml` runs on pull requests to and pushes on
  `main` only, and pull request 30 is closed at `b50aa19`, so no CI run covers
  the later source (unchanged from the sixth re-review; `gh` not rerun).
- Probes, `scratchpad/rv15/test_stream_probe.py`, run with `PYTHONPATH=.
  .venv/bin/pytest <file> -p tests.conftest -p
  tests.pydelity.assembling.conftest --rootdir=. -s`, each three paused runs
  then a run whose joiner stream is changed by patching the stand-in
  (Anthropic, the default model). 4 passed.
  - Q1, an `overloaded_error` event after the first text: `ProviderError`
    "anthropic:claude-opus-5-5: Overloaded. ... The answer stopped part way. A
    request is not retried once its answer has started.", temporary, one
    request, one joiner line (3,000 and 1 tokens); the next run completes with
    the joined text.
  - Q2, the same event right after `message_start`: the same result, since
    the stream has opened.
  - Q3, a 1-second `request_timeout_seconds` and every streamed event 0.3
    seconds apart: the run completes in 5.4 seconds with the joined text, so
    the timeout bounds each wait, not the whole answer, as decision 26 says.
  - Q4, the same timeout and one 1.6-second stall after the first text:
    `ProviderError` "ReadTimeout. ... The answer stopped part way ...",
    temporary, one request, one line with the usage the stream gave.
- Library reads (no command): PydanticAI's `run` streams each model-request
  and call-tools node through the handler and drains what it leaves;
  `anthropic/_errors.py` `map_api_errors` turns a stream's error event
  (status taken from its type, 529 for `overloaded_error`), `APIConnectionError`
  and `httpx2.TransportError` into `ModelAPIError` and wraps the stream's
  reading; `_response.py` `map_usage` replaces streamed usage figures, since
  they are cumulative; `_request_timeout.py` applies a whole-request deadline
  only when `ModelSettings['request_timeout']` is set, which pydelity never
  sets (`grep` of `src/`); `profiles/anthropic.py` gives `claude-opus-5`
  models, `claude-opus-5-5` included, 128,000 output tokens.

Sixth re-review (history), 2026-12-03, from `/Users/tzz/Projects/private/idi/pydelity`
at `ad4af74`, macOS arm64, `.venv` CPython 3.13 (editable install linking
`src/`). Reviewer diagnostics; they do not replace Tester's formal evidence.
They superseded the fifth re-review's runs of the same commands. Scratch files
are in `$TMPDIR/rv14/`, outside the repository.

- `node .standards/bin/check.mjs` at the start: passed.
- `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q -p no:warnings`:
  420 passed, exit 0. Doctests (`--doctest-modules src`): 52 passed, 1
  skipped. `ruff check`, `ruff format --check` (124 files), `ty check` and
  `interrogate` (100%) on `scripts src tests`: all pass; the working tree
  stayed clean.
- Reference pages: `git archive HEAD` into `$TMPDIR/rv14/refcheck`,
  `scripts/generate_reference_docs.py` there (16 pages), then Prettier 3.10.1
  from prek's hook cache on the reference folder: no difference from `HEAD`
  apart from the untracked `reference/.claude` editor folder.
- `gh run list --branch tz6/step4` and `gh pr list --head tz6/step4 --state
  all` (outside the sandbox, which blocks the system trust store): unchanged.
  Pull request 30 is closed at `b50aa19`, and no CI run exists for later
  source.
- CAPS Grade 3 overview chain, `$TMPDIR/rv14/caps_recheck.py`: page files and
  verdict files read from the 2026-12-03 folder, `apply_verdict`,
  `merge_containers`, `find_chains` and `chain_context` rebuild the chain
  `u-p0027-002` (8 tables, PDF pages 28–35; `merge_split_row` at PDF 29–30 and
  31–32, one continuing cell `p0031-002` row 2 cell 0 to `p0032-003` row 2
  cell 0 at PDF 32–33), and `run_checks` checks answers with no request.
  - The saved last answer: one failure left, that the cell holding
    `p0031-002/r2/c0` must hold `p0032-003/r2/c0` too. The answer copies PDF
    33's row whole beside a one-row label cell, a model error. The two
    failures R38 of the final review names are gone.
  - The natural answer (the same answer with the label one cell of `row_span`
    2 holding `p0030-003/r2/c0`, `p0031-002/r2/c0` and `p0032-003/r2/c0`, and
    PDF 33's row given cell by cell without its label): passes every check,
    with the label's separator `space`, `newline` or as saved.
  - Sent back: that label cell with `row_span` 1 (the reach rule), and the
    label split, PDF 31's cell in the merged row and the other two in a
    spanning cell in the row below (the merged row misses `p0031-002/r2/c0`,
    and the reach rule).
- Shape probes, `$TMPDIR/rv14/test_probe.py`, run with `PYTHONPATH=.
  .venv/bin/pytest <file> -p tests.conftest -p tests.pydelity.assembling.conftest
  --rootdir=. -s`, each a full `pydelity.run` against the stand-in through
  Tester's `assemble_pdf` fixture and `test_chains.py` helpers. Every break
  check passes on the first attempt in each.
  - Correct answers, each joined into one table with one joiner request and no
    issue: P1, a label that goes on with a `repeat` continuing cell into the
    middle page's one row, which the next break splits (the reprinted label
    left out as `repeat_cell`); P2, a row split under a label that spans the
    earlier page's last two rows, the label going on past the next break; P3,
    an outer label that goes on at a split-row break beside an inner label in
    the split row, which goes on at the next break (spans 4 and 3); P4, a split
    row, then a split row whose verdict names the label as a continuing cell;
    P9, a split row whose label is printed again (`repeat` cell join), a
    `repeat` continuing cell, then `(contd)` on a fourth page, both reprints
    left out and the label one cell of `row_span` 4.
  - Wrong answers, each sent back three times and the chain left split with
    one `chain_split` issue: N1, P1's label cell ending above the merged row;
    N2, P9's label cell of `row_span` 1.
  - Model errors that pass on the first answer (limitation below): E1, R01's
    shape with the first page's label in its own cell of the merged row beside
    a spanning cell holding the other pages' label cells, so the merged row
    has three cells; E2, R03's shape with the label left as two cells, the
    first page's in the merged row and `(contd)` in the third page's row.
- Pre-fix control: `git archive 9c69cfa src` into `$TMPDIR/rv14/old` and
  `PYTHONPATH=$TMPDIR/rv14/old/src:.` (checked to load that `validators.py`).
  Tester's R01–R08 all fail, and P1–P4 and P9 fail with three joiner requests,
  so these tests and probes exercise DEV-021. N1 and N2 are sent back there
  too.

Fifth re-review (history), 2026-12-02, from
`/Users/tzz/Projects/private/idi/pydelity` at `8030c1d`, macOS arm64, `.venv`
CPython 3.13.

- `node .standards/bin/check.mjs` at the start: passed.
- `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 412 passed,
  exit 0. Doctests (`--doctest-modules src`): 52 passed, 1 skipped, exit 0.
- `ruff check`, `ruff format --check` (124 files), `ty check` and
  `interrogate` (100%) on `scripts src tests`: all pass.
- Reference pages: `git archive HEAD` into `$TMPDIR/rv13/refcheck`,
  `scripts/generate_reference_docs.py` there, then the pinned Prettier 3.10.1
  from prek's cache on the reference folder: no difference from `HEAD` apart
  from the untracked `reference/.claude` editor folder.
- `gh pr list --head tz6/step4 --state all` and `gh run list --branch
  tz6/step4` (outside the sandbox): unchanged, pull request 30 closed at
  `b50aa19`, no CI run for later source.
- The fourth re-review's reproducers, `/tmp/claude-501/rv12-a/test_rv_assembly.py`,
  run with `PYTHONPATH=. .venv/bin/pytest <file> -p tests.conftest -p
  tests.pydelity.assembling.conftest --rootdir=. -s`, each a full
  `pydelity.run` against the stand-in: 13 of 13 ran. F-003's nested labels and
  F-004's three pages (middle page as one empty cell per row) pass every check
  on the first answer, with spans 5 and 3 and one spanning cell of `row_span`
  5 over three pages. The later table kept only in a spanning cell passes. The
  four answers the fourth re-review listed as passing model errors (a
  `repeat` span ending at the break, a spanning cell holding the cell beside
  its later cell, a spanning cell one row low, the label kept apart around a
  middle `repeat`) now fail `verdict_joins` three times and stay split, as the
  design asks. One label, two labels in one row, repeated header rows, the
  `merge_split_row` cell join that gives way and the skipped continuing cells
  still pass first time; the short-span control still fails.
- GPF math shapes, `$TMPDIR/rv12/recheck/test_recheck.py`: the PDF 22–23
  nested shape and the PDF 21–22 same-row shape both pass every check on the
  first answer.
- Four breaks, `$TMPDIR/rv12/multi/test_multi.py`: middle pages as one cell
  per row, as one spanning empty cell, or mixed (the PDF 42–44 forms): each
  joins into one table on the first answer with no issue.
- Middle-page items, `$TMPDIR/rv12/middle/` (16 cases, as in the fourth
  re-review): all pass first time, text and records as printed. The one issue
  listed, `verdict_not_applied` for a probe marker placed on the page before
  the break, is the probe's own invalid input and unrelated to DEV-020.
- New probes, `$TMPDIR/rv13/test_probe.py`, run the same way:
  - nested labels both going on over two breaks, the middle page giving both
    columns as one empty cell per row, or the outer as one spanning empty cell
    and the inner one per row: each passes every check on the first answer,
    spans 7 and 5;
  - a label's text over an empty earlier cell in a `merge_split_row` split
    row: passes on the first answer, the merged row as printed;
  - a label reprinted over an empty cell on a middle page (`repeat` at the
    first break, the last-row empty cell named at the second): one spanning
    cell over three pages passes on the first answer;
  - the same pages with the label split into two cells at the middle page
    (model error): passes `verdict_joins` on the first answer (limitation
    below).

Fourth re-review (history), 2026-12-02, at `8445816`:

- `node .standards/bin/check.mjs` at the start: nine problems, all in this
  report (`COMPLETE` without `AC-103`, `AC-104`, `AC-106`–`AC-108`,
  `AC-110`–`AC-113`), which this re-review reconciles.
- `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 400 passed,
  exit 0. Doctests (`--doctest-modules src`): 52 passed, 1 skipped, exit 0.
- `ruff check`, `ruff format --check` (124 files), `ty check` and
  `interrogate` (100%) on `scripts src tests`: all pass.
- Reference pages: `git archive HEAD` into `$TMPDIR/rv12/refcheck`,
  `scripts/generate_reference_docs.py` there, then the pinned Prettier 3.10.1
  from prek's cache on the reference folder: no difference from `HEAD` apart
  from the untracked `reference/.claude` editor folder.
- `gh pr list --head tz6/step4 --state all` and `gh run list --branch
  tz6/step4` (outside the sandbox): pull request 30 is closed at `b50aa19`; no
  CI run exists for the source after it.
- Recheck of the GPF math shapes, `$TMPDIR/rv12/recheck/test_recheck.py`, run
  the same way: the PDF 21–22 shape (four labels from one row going on beside
  a `merge_split_row`, one joining "relative magnitude" by `space`) passes
  every break check and every chain check on the first answer, with the rows
  as printed. The PDF 22–23 shape (`M1` and its neighbor from row 1, `M1.2`
  and "Solve problems" from row 3, four `row_span` 2 cells under them,
  "involving measurement" joined by `space`) passes every break check, then
  its correct answer fails `verdict_joins` three times and the chain stays
  split with one `chain_split` issue.
- A label over four breaks, `$TMPDIR/rv12/multi/test_multi.py`, run the
  same way, five pages with "Week 1" from page 1 to page 5: with each middle
  page giving the label column as one spanning empty cell, every chain check
  passes on the first answer and the document holds one table; with every
  middle page, or only the middle one, giving it as one empty cell per row,
  `verdict_joins` fails three times and the chain stays split into five
  tables with one `chain_split` issue.
- An item on a middle page that goes on across both its breaks,
  `$TMPDIR/rv12/middle/test_middle.py`, `test_middle_cells.py` and
  `test_middle_box.py`, run the same way, each with the answer the design
  asks for: a paragraph (`dehyphenate` then `space`), code (`newline` twice,
  indentation kept), a list entry (`continue_entry` twice), a split row over
  three pages (`merge_split_row` twice, with and without repeated header
  rows), a container, a box in two forms (table, container, container and
  container, table, container), a label reprinted on later pages (`repeat`
  then `repeat`, `repeat` then `space`, `space` then `repeat`), and a label
  going on beside a split row at the second break. Every chain check passes
  on the first answer, and the text, rows and records are as printed. The
  rules for these are each about two neighbors at one break, so they hold on
  a middle page; only the spanning-cell rule F-004 names limits what else a
  cell holds of one side's table.
- `$TMPDIR/rv12/multi/scan3.py` over every page file and verdict in
  `pydelity-output/`: each table piece whose earlier table ends with a labeled
  spanning cell, with the shape of that column at the top of the later table.
  GPF math's `M1.2` goes on across two breaks, PDF pages 42–44: `p0042-002`
  (PDF page 43) gives its column as one empty cell of `row_span` 12, and
  `p0043-002` (PDF page 44) gives the same label's column as two empty cells
  of `row_span` 1. No middle page in these runs has the second form.
- F-003 and F-004 reproducers: `/tmp/claude-501/rv12-a/test_rv_assembly.py`,
  run from the repository root with `PYTHONPATH=. .venv/bin/pytest <file>
  -p tests.conftest -p tests.pydelity.assembling.conftest --rootdir=. -s`.
  Each is a full `pydelity.run` against the stand-in through Tester's
  `assemble_pdf` fixture. Results in the findings. The same file's runs for a
  `repeat` continuing cell with a short span, a spanning cell that also holds
  a later cell beside it, and a spanning cell one row low each pass
  `verdict_joins` on the first answer (limitations below).
- GPF math real page files, read with Python: `p0021-004` (PDF page 22) ends
  with `M1` at row 2 (`row_span` 6) and `M1.2` at row 6 (`row_span` 2), both
  reaching its last row 7, and `p0022-002` (PDF page 23) starts with four
  cells of `row_span` 7 under them. `p0020-002` (PDF page 21) ends with four
  labels all starting at row 8. The saved verdicts predate `continuing_cells`,
  so they fail to load and are made again on the next run.
- `$TMPDIR/rv12/clip/check.py` on `data/afrikaans_math_grade_1_term_1.pdf`
  pages 8, 11 and 212: each kept image placement compared with the pixels that
  change when the page's images are removed (PyMuPDF redaction, images only).
  Pages 8 and 212: all 32 and 6 boxes match their visible pixels. Page 11: 63
  of 66 match, and the other 3 show less of their box (white or transparent
  areas) with their centers inside the visible part.
- The subagent's clipped-image reproducer (`/tmp/claude-501/rv12-b/test_clip.py`):
  an image clipped to a 50 by 50 point window, covered by a figure, is still
  listed with its unclipped box `[408, 189, 735, 442]`.
- Earlier checks still applicable: the `gh api` ruleset check (`.github/`
  unchanged), the estimate reruns on the real-run folders (estimate code
  unchanged), the F-001 and F-002 reruns (that code is unchanged apart from
  the continuing-cell pairs added beside it).

## Findings

Seventh re-review: **no material findings**. DEV-022 gives every assembly
request the default model's 128,000 output tokens, streamed, with a timeout
that bounds each wait, and records each streamed request once, in the cases
Tester covers and the faults probed here. It touches none of the code F-001
to F-004 concern, which stay resolved.

Sixth re-review: **no material findings**. DEV-021 fixes the defect of the
final review's
`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/final-deliverable.md#F-002`
in the shapes checked here (the CAPS Grade 3 chain, both orders, R01–R08 and
P1–P9); that finding's status is the final review's to change when it resumes.
F-001 to F-004 below stay resolved: DEV-021 does not touch `_join`,
`ChainContext.joins` or the reach rule's exclusion of other spanning cells,
and S01–S12 and J14–J15 pass unchanged.

### F-001 — A kept verdict's `repeat` text join deletes the later page's text

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** `src/pydelity/assembling/chains.py` (`da6f08f10a155b0f` at
  `b3070c5`), `_join` and `ChainContext.joins`. `AC-012`, `AC-018`, `AC-022`,
  `AC-080`; design decision 4.
- **Failure case:** a kept `continue_text` verdict whose `text_join` is
  `repeat`, with a chain answer joining both pages' text in one slot.
- **Impact:** `document.json` held the earlier page's text only, with no
  `left_out` record and no issue.
- **Evidence:** `$TMPDIR/rv-mine/test_join_text.py::test_repeat_text_join`.
- **Smallest correction:** skip such a text join, keep both texts and list
  `verdict_not_applied`.
- **Reassessment:** resolved at `b50aa19` (Tester J14, controls EE 11). The
  twelfth rework adds continuing-cell pairs beside this code without changing
  it.

### F-002 — Joining code across a break removes the later page's first indentation

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design **Joining text**; `chains.py` `_join` at `b3070c5`.
  `AC-022`.
- **Failure case:** a `code` item continuing on the next page joined by
  `newline`.
- **Impact:** the loop body moved out of the loop in `document.json`.
- **Evidence:** `$TMPDIR/rv-mine/test_join_text.py::test_code_indentation`.
- **Smallest correction:** keep the later text's leading spaces and tabs for
  `newline` joins.
- **Reassessment:** resolved at `b50aa19` (Tester J15, control EE 11). The
  twelfth rework does not touch this code.

### F-003 — Nested spanning labels that start in different rows can never pass `verdict_joins`

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design `b84040d0d2aa8d44`, **Checks**, `verdict_joins`, the
  spanning-cell rule "spans its rows on both pages: for each cell of the later
  table it holds, every row of the unit that holds another cell from that
  cell's page rows ... lies within the spanning cell's rows";
  `src/pydelity/assembling/validators.py` at `8445816`, `_reach_problems`
  (`_row_atoms(row, context=context, spanning=())`); DEV-018's note "the reach
  rule counts every cell of the unit's rows, spanning cells included".
  `AC-107`, `AC-111`.
- **Failure case:** the earlier table holds an outer label spanning rows 1–3
  ("Unit 1") and an inner label in row 3 ("Week 2"); both go on past an
  `append_rows` break, and the later table's first row gives a `row_span` 2
  cell under each. The correct answer puts "Unit 1" with its later cell in row
  1 (`row_span` 5) and "Week 2" with its later cell in row 3 (`row_span` 3).
  For the inner cell, the outer spanning cell holds a cell from the same later
  page rows but sits in row 1, above it, so the rule asks the inner cell's
  `row_span` to reach row 1, which no span can.
- **Impact:** no answer that keeps the table's structure passes. After the
  retries the chain stays split, each page's table a unit of its own, with one
  `chain_split` issue. Nothing is lost, but the table is not joined and the
  rows after the break do not get their labels, which is the fault `AC-107`
  fixes. GPF math PDF pages 22–23, which `AC-111` names, have this shape:
  `M1` from row 2 and `M1.2` from row 6 of `p0021-004` both reach its last
  row, under four spanning cells on page 23. The tables Tester covers have
  one spanning cell, or several starting in one row, which pass.
- **Evidence:** `test_nested_labels_two_continuing_cells_in_different_rows`
  in `/tmp/claude-501/rv12-a/test_rv_assembly.py`, rerun by Reviewer:
  `verdict_joins` fails three times with "the cell that holds
  p0000-001/r3/c0 spans rows 3 to 5 of the table unit that holds both, and
  cells from the page rows of p0001-001/r0/c1, which it also holds, are in row
  1, so its row_span must reach them", and the document keeps both tables
  apart with one `chain_split` issue. The code follows the design's wording,
  so the design's rule is at fault.
- **Smallest correction:** Architect revises the reach rule so that other
  spanning cells do not count against a spanning cell's reach (for example,
  only cells that are not spanning cells count), keeping the rule that fails
  a span ending above a row holding later cells beside it. Developer and
  Tester follow it, with a scenario for labels that start in different rows.
- **Reassessment:** resolved at `c5fdd7a`, rechecked at `8030c1d` on
  2026-12-02. Design `a22c6a45c34ca3d6` restates the reach rule so that other
  spanning cells never count, and `_reach_problems` looks only at cells
  outside spanning cells while keeping the check that fails a span ending
  above a row holding cells beside it (Tester W06, S10, S11). The reproducer
  above and the GPF math PDF 22–23 shape pass every check on the first answer,
  with spans 5 and 3, and so do nested labels over two breaks (new probes).
  Tester S01 covers it, and EE 24's `reach_counts_spanning` control fails S01
  as this finding did.

### F-004 — A label spanning more than one break cannot pass when a middle page gives it as empty cells

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design `b84040d0d2aa8d44`, decision 23 (the spanning cell
  holds "the earlier cell, then the later cell ..., then any of the later
  table's empty cells its span covers, and no other cell of the earlier
  table") and **Checks**, `verdict_joins` ("holds no other cell of the
  earlier table"); `assembling/validators.py` `_spanning_problems`. `AC-107`.
- **Failure case:** a label goes on across two breaks. The middle page's
  table gives the label column as one empty cell per row, `[[∅, C], [∅, D]]`:
  the first break's continuing cell names row 0, cell 0 as its later cell, and
  the second break's names row 1, cell 0 as its earlier cell. The design's own
  spanning cell, `[page 1 r1c0, page 2 r0c0, page 2 r1c0, page 3 r0c0]`, is
  for the second break a cell that holds other cells of its earlier table
  (page 2's), which the same rule forbids. Each further break adds a middle
  page that can have this shape.
- **Impact:** the correct answer fails `verdict_joins` on every retry and the
  whole chain stays split, one table per page, even when only one middle page
  has this shape. An answer passes only by splitting the label into two
  cells, which `AC-107` ("is one cell") rules out. No text is lost, and the
  split is listed.
- **Evidence:** `test_three_pages_middle_label_column_as_empty_cells` in the
  same file, rerun by Reviewer: three failures "the cell that holds
  p0001-001/r1/c0, which goes on past the break, also holds p0001-001/r0/c0,
  and it must hold no other cell of p0001-001", then `chain_split`. Over
  four breaks (`$TMPDIR/rv12/multi/test_multi.py`) the chain splits into five
  tables when one of three middle pages has this shape. In the real runs,
  GPF math's `M1.2` goes on from PDF page 42 to 44: page 43 gives its column
  as one spanning empty cell, which passes, and page 44 gives the same column
  as one empty cell per row, which passes only because page 44 is the last
  page. Extraction gives both forms for one label, so a middle page can have
  either.
- **Smallest correction:** Architect states the rule for each table in the
  middle of a spanning cell: the cell holds that table's cells in the label
  column from its later cell of the break before down to its earlier cell of
  the break after, all of them empty but the first, and no other cell of that
  table. Each table is checked on its own, so the rule holds for any number
  of breaks. Developer and Tester follow it, with a scenario of more than one
  break and a middle page given as one empty cell per row.
- **Reassessment:** withdrawn on a first recheck, 2026-12-02, because no
  middle page in the real runs has this shape. Reopened the same day on a
  second recheck: one such middle page splits a whole long table, and the
  real GPF math pages give one label's column in both forms (PDF pages 43
  and 44), so the shape depends on how a page is extracted, not on the PDF.
  Resolved at `c5fdd7a`, rechecked at `8030c1d` on 2026-12-02: design
  `a22c6a45c34ca3d6` replaces "holds no other cell of the earlier table" with
  page-by-page rules, under which a spanning cell holds cells only of the
  tables of the pieces it carries, each table's page cells one under another.
  The reproducer above joins into one table with one spanning cell of
  `row_span` 5 on the first answer, the four-break probe does so with middle
  pages in either form or mixed, and nested labels over two breaks do too.
  Tester S03–S05 cover it, and EE 24's `no_other_cell_rule` control fails S03
  as this finding did.

## Questions, Limitations, and Later Dependencies

- **Note for Documenter's rerun (`AC-116`, seventh re-review).** At `c3ec331`
  `guides/configuration.md` still lists `advanced.assembly.max_output_tokens`
  `32000` and `request_timeout_seconds` `900` ("How long to wait for one of
  assembly's requests"), and `guides/models-and-providers.md` gives assembly's
  timeout as 900 seconds and, for an answer that runs out of output tokens,
  advises raising `advanced.assembly.max_output_tokens`, which cannot help at
  the default model's maximum (the design's risks; the error message gives the
  same advice). `AC-116` asks the guides to state the default, that it is the
  default model's maximum, that a model allowing fewer needs it lowered, and
  that the "at most" estimate and the `max_cost` reserve follow it. Tester's
  EE 35 records the same pages. Documenter is the next state on frame 2's
  route.
- **Limitation, the 128,000 figure's source.** The `claude-api` skill's model
  reference (cached 2026-11-03) and PydanticAI's profile (from Anthropic's
  Models API) agree on 128,000 for `claude-opus-5-5`; the provider's live
  page was not fetched. Not material: two independent sources agree, and
  `AC-117`'s real run would show a rejection.
- **Limitation, the real-provider side of `AC-115`.** The stand-in sends no
  thinking blocks and no long pauses, so whether a real 128,000-token answer
  finishes inside one hour per wait rests on `AC-117`'s run, as the design and
  Tester's report say. Q3 and Q4 show the timeout's meaning.
- **Limitation, a label split into two cells at a split row (sixth
  re-review).** Two more model errors of the kind recorded below for a middle
  page pass `verdict_joins` on the first answer (E1, E2). In R01's shape, the
  first page's label kept in its own cell of the merged row beside a spanning
  cell holding the other pages' label cells gives the merged row three cells
  (Developer's DEV-021 evidence and Tester's open notes record it too). In
  R03's shape, where the split row's verdict leaves out the reprinted label,
  the label kept as two cells, the first page's in the merged row and
  `(contd)` in its own row, passes too. Its continuing cell stands on no
  earlier cell, so the cell holding `(contd)` alone meets every rule of a
  spanning cell. Each keeps every piece's text, so `AC-107`'s "still sends back one that
  loses, repeats or adds a piece" holds, and the prompt asks for one spanning
  cell, which passes. The design's risks name the rows-only checks and the
  verifier as the guard but not these two forms. Not material for the same
  reasons as the middle-page form; Documenter may list them with it.
- **Note for Documenter's rerun (`AC-074`, `AC-110`; sixth re-review,
  history).** Documenter's `c9d436b` answered it, and the final review read
  that rerun; not reassessed here. DEV-021 made two
  statements at `d2435b8` out of date: `artifacts/next_cycle_inputs.md` (Risks)
  says a continuing cell that stands on no cell "is not checked", which now
  holds only when the verdicts keep no later cell; and the design's new risk
  that a folder assembled before `91d6d0c` reuses its `document.json` and chain
  answers, so CAPS Grade 3's rerun must remove `document.json` and `assembly/`
  (or use `overwrite`), is in no guide or `next_cycle_inputs.md` yet. The
  guide `assembly.md` describes the spanning-cell checks in general terms that
  still hold. Documenter is the next state on frame 2's route.
- **Settled by the design revision (fifth re-review).** The fourth re-review's
  limitations on the spanning-cell rules are settled, each rechecked with its
  reproducer: a `repeat` later cell's rows now count for the reach, a spanning
  cell holding the cell beside its later cell fails (two cells of one page
  row), a spanning cell one row below its earlier rows fails (the reach covers
  the earlier page's rows), a label kept apart around a middle `repeat` fails
  (`stands_on` follows the `repeat` back), and a later table kept only in a
  spanning cell passes. The design lists the model errors its rows-only checks
  still let through, with the verifier as the guard.
- **Limitation, a label split into two cells at a middle page.** When a label
  goes on over two breaks and the middle page gives its column as one cell per
  row, the second break's continuing cell stands on the middle page's last-row
  cell. An answer that puts the label in one cell down to the middle page's
  first row and a second cell from the middle page's last row on passes
  `verdict_joins` on the first answer (`$TMPDIR/rv13/test_probe.py`, the label
  reprinted over an empty cell; the same holds for empty cells only): each
  cell keeps its own rules, and no rule ties the two. It is a model error that
  keeps every piece's text, so `AC-107`'s "still sends back one that loses,
  repeats or adds a piece" holds, but the rows under the second cell show it
  empty. The prompt asks for one spanning cell over all the label's pages, the
  correct answer passes, and the verifier is the guard. The design's list of
  model errors that pass does not name this one; Documenter may list it with
  them.
- **Limitation, page-break `joins` with a table item that has no table.**
  `_continuing_cell_problems` returns early when the earlier table has no
  rows, so bad continuing cells there pass `joins`. Page extraction's
  `content` check fails such an item, and assembly skips each continuing cell
  naming a missing cell with `verdict_not_applied`, so nothing is joined
  wrongly.
- **Limitation, clipped images in `images_dropped`.** `get_image_info` gives
  an image's whole placement, not the part a clip path shows, so a cropped
  picture covered by a figure can still be listed, and a large image clipped
  to a small window can be skipped as holding the whole table. It is a hint:
  nothing is sent back and no output changes. On the three Afrikaans pages
  every kept box matches the visible picture (Checks), so it does not affect
  the pages `AC-111` names. Documenter may list it with the hint's other
  limits.
- **Limitation, a placed figure of role `artifact`.** Its cell lists its unit
  ID while the unit sits in `furniture` (unless `keep_page_furniture` is on).
  The ID still names a unit of the document and the report links it. The
  revised design now lists it under its risks.
- **Limitation, a placed figure in a table cell that becomes a list entry's
  source.** No cell lists it, as for a page cell a verdict leaves out; it stays
  its own unit. The revised design now lists it under its risks.
- **Limitation, `AC-066`.** No CI run covers the source after `b50aa19`.
  Linux and Windows rest on CI run `46762502380`. The reuse holds for this
  rework: it adds model fields, checks, prompt text and image boxes read
  through PyMuPDF's `get_image_info`, and DEV-020 only check, join and prompt
  logic, with no file, path, process or platform code, and the wheel smoke
  test passes 13 of 13 on macOS at `c5fdd7a` (Tester EE 23). DEV-021 changes
  only check logic and prompt text, and the smoke test passes 13 of 13 on macOS
  at `91d6d0c` (Tester EE 27). DEV-022 changes two defaults and sends
  assembly's requests streamed through the same SDK clients and their
  `httpx2` transport, with no file, path, process or platform code, and the
  smoke test passes 13 of 13 on macOS at `5d31512` with assembly's requests
  streamed (Tester EE 34). The next pull request's CI runs all three systems.
- **Earlier limitations still current:** list entries moved away from a
  `continue_entry` or `new_entry` boundary, references with leading zeros,
  saved answers after the reworks (prompt versions stay 1), `AC-041`'s pause,
  the plain-version cost of copied translations, and OpenAI coverage of the
  arbiter and verifiers, as the third re-review recorded them.
- **Permitted later dependencies.** Documenter: `AC-068` README, `AC-070`,
  `AC-071` guides, `AC-072`–`AC-074`, `AC-101`, and the guides of `AC-102`,
  `AC-110` and `AC-116` (the first ones written at `d2435b8` and `c9d436b`
  and assessed by the final review; the rerun for DEV-022 follows). User:
  `AC-075`–`AC-077` (accepted, final review G-1), `AC-111` (GPF math, GPF
  reading and the Afrikaans guide accepted; CAPS Grade 3 PDF pages 28–35 and
  89–90 left) and `AC-117` (CAPS Grade 3 through assembly with real Anthropic
  models and the defaults; one run on `c3ec331` or later can serve both).
  `AC-069`: the release after sign-off and merge.
- No blocking user question.

## Progress and Conclusion

- **Seventh re-review (current, 2026-12-03, at `c3ec331`).** Every current AC
  assessed, `AC-114`–`AC-117` added, against decision 26 and build step 18,
  DEV-022 in `5d31512`, the regenerated `configuration.md`, and Tester's
  V01–V09 with EE 30–35. The suite, doctests, lint and reference pages pass.
  Developer's and Tester's claims match the code, PydanticAI's streaming and
  error handling, and the Reviewer's probes Q1–Q4.
- No open finding, material assessment gap or blocking question. The guides
  still give assembly's old limit and timeout (note above), which is
  Documenter's next work on this route. The remaining dependencies are
  Documenter's rerun, the user's CAPS Grade 3 run for `AC-111` and `AC-117`,
  and the release (`AC-069`), each permitted at this phase. The
  implementation review gate passes: `COMPLETE`.
- Handoff: `FORWARD` to Documenter (`DOCUMENTING`), the next state on recovery
  frame 2's route and its `RerunThrough` boundary (`ResumeAt:
  REVIEWING_FINAL`). Frames 1 and 2 stay active.
- Summary: the work can move on. Assembly may now use up to 128,000 output
  tokens in each answer, the most the default model allows, and its requests
  now stream, so a long outline such as CAPS Grade 3's no longer stops at
  32,000. A request that breaks off part way stops the run, says so, and is
  logged once; the next run asks it again. Waiting is limited per pause in the
  answer, not for the whole answer, so a long answer is not cut short by the
  clock. Nothing is wrong in the code. Next, Documenter brings two guides up
  to date with the new limit and timeout, then the final review resumes.
  Still unvalidated: the real CAPS Grade 3 run with the default settings
  (`AC-117`), and Linux and Windows on the newest code.

Sixth re-review (history):

- **Sixth re-review (2026-12-03, at `ad4af74`).** Every current AC
  assessed against the revised design (decision 23, **Joining text**,
  **Checks**, build step 17), DEV-021 in `91d6d0c`, the regenerated
  `assembly-checks.md`, and Tester's R01–R08 with EE 26–29. The suite,
  doctests, lint and reference pages pass. Developer's and Tester's claims
  match the code and the Reviewer's reruns: the CAPS Grade 3 overview chain's
  natural answer now passes every check, and so do both orders and the other
  shapes probed, while the wrong answers the design lists are sent back.
- No open finding, material assessment gap or blocking question. Two more
  model errors of the recorded split-label kind pass (limitation), and
  Documenter's rerun has two statements to bring up to date (note above). The
  remaining dependencies are Documenter's rerun, the user's CAPS Grade 3
  rerun for `AC-111` and the release (`AC-069`), each permitted at this phase.
  The implementation review gate passed then: `COMPLETE`.
- Handoff then: `FORWARD` to Documenter (`DOCUMENTING`), the next state on
  the earlier recovery frame 2's route (the final review's F-002,
  `RerunThrough: DOCUMENTING`, `ResumeAt: REVIEWING_FINAL`), since popped.
- Summary then: the work could move on. The fix for the final review's split-row
  problem is right: CAPS Grade 3's 8-page overview table can now join into one
  table with "READING AND VIEWING" as one cell from PDF page 31 to 33, and the
  same holds for the other ways a label and a split row can meet. Wrong answers
  are still sent back, apart from two more ways of splitting the label into two
  cells, which keep all the text and which the optional verifier can catch.
  Next, Documenter updates two notes the fix made out of date, then the final
  review resumes. Still unvalidated: the CAPS Grade 3 rerun on real models,
  which must ask the chain again (remove `document.json` and `assembly/` from a
  copy of the folder, or use `overwrite`), and Linux and Windows on the newest
  code.

Fifth re-review (history):

- Fifth re-review assessed every current AC against `8030c1d`: the revised
  decision 23, **Joining text** and **Checks**, DEV-020 in `c5fdd7a`, the
  regenerated `assembly-checks.md`, and Tester's S01–S12 and corrected
  W04–W06 with EE 22–25. The suite, doctests, lint and reference pages pass,
  and Developer's and Tester's claims match the code and the Reviewer's
  reruns.
- F-003 and F-004 are resolved. No open finding, material assessment gap or
  blocking question remains. The remaining dependencies are Documenter's
  (`AC-068` README, `AC-070`–`AC-074`, `AC-101`, the guides of `AC-071`,
  `AC-102` and `AC-110`), the user's real runs (`AC-075`–`AC-077`, `AC-111`)
  and the release (`AC-069`), each permitted at this phase. The
  implementation review gate passed then: `COMPLETE`.
- Handoff then: `FORWARD` to Documenter (`DOCUMENTING`), the next state on
  recovery frame 1's route (`RerunThrough: REVIEWING_FINAL`, `ResumeAt:
  SYNCHRONIZING`), which stayed active.
- Fourth re-review (history): F-003 (P1) and F-004 (P2) were open, both
  design rules that rejected correct answers, routed to Architect as
  `ARCHITECTURE` failures with recovery frame 2.
- Summary: the work can move on to documentation. The checks for cells that
  span rows past a page break now accept the correct answer in every shape
  the last review found rejected: GPF math's nested "M1" and "M1.2" labels on
  PDF pages 22–23, and a label running over several pages whatever form the
  middle pages take. The wrong answers the last review listed are now sent
  back. One model mistake still gets through: splitting such a label into two
  cells at a middle page. No text is lost, the prompt asks for one cell, and
  the optional verifier can catch it, so it is recorded as a limitation.
  Passing this review does not finish the cycle: the guides, the final review
  and synchronization still follow. Still unvalidated: Linux and Windows on
  the newest code, and the real runs, which need `overwrite` on or a new
  output folder.
