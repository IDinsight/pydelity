<!-- STANDARDS
Artifact: REVIEW
Cycle: step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4`
`ReviewKind`: `FINAL_DELIVERABLE` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- **Sixth assessment (current, 2026-12-03, the thirteenth user rework).** Cycle
  mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Handoff `RESUME` from `DOCUMENTING`: frame 2 (the thirteenth
  user rework, owner Scoper, `RerunThrough: DOCUMENTING`) was popped at its
  boundary, and frame 1 (the twelfth user rework, owner Scoper,
  `ResumeAt: SYNCHRONIZING`, `RerunThrough: REVIEWING_FINAL`) is active, with
  this review its last rerun state. Outstanding obligations inactive;
  `BaselineReconciliation` and `PendingVerificationCadence` `NONE`; `check`
  passed at entry (R49).
- HEAD `e3beee9` (= `origin/tz6/step4`), clean working tree. Range `c9d436b`
  (the fifth assessment's HEAD) to `e3beee9`: `e357f1a` (this report routing the
  rework), `c969ff1` (scope: `AC-114` to `AC-117`), `2e642e6` (design: decision
  26, build step 18), `5d31512` (DEV-022: `assembling/llm.py`,
  `config/schemas.py`, `providers/ledger_model.py`, the example config files,
  generated `reference/configuration.md`), `c3ec331` (stand-in and tests),
  `e8b7859` (implementation review, seventh re-review), `e3beee9` (guides, start
  page, `next_cycle_inputs.md`, documentation record, `STATE.md`). Git blob IDs,
  first 12 hex digits: scope `964fffd4276e` (adds `AC-114` to `AC-117`; no other
  condition changed), design `34b55863ce26`, plan `b6d8cec05a96` (`COMPLETE`,
  DEV-022), verification `3458e3005178` (`COMPLETE`, V01–V09, EE 30–35),
  implementation review `e5b3794ca2bf` (`COMPLETE`, seventh re-review at
  `c3ec331`), documentation record `0390c2311298` (`COMPLETE`),
  `.standards/CONTEXT.md` `f334dfab526c`, `README.md` `f187bfdeae0d`,
  `next_cycle_inputs.md` `4112d1d8427d`, guides `assembly.md` `b4f3d3fd61a1`,
  `configuration.md` `ed3b1d9b408d`, `costs.md` `b1d66f580d3b`,
  `models-and-providers.md` `b6f657fbe13f`, `verifiers.md` `557eb5a37a19`,
  `start/first-survey.md` `240b6017dd7c`, reference `configuration.md`
  `797656c3bf8c`, `llm.py` `7c859d1b4bc7`, `schemas.py` `126946e19c78`,
  `ledger_model.py` `7017ff5f4577`, `examples/config.json` `a8696dd48f42`,
  `examples/config.yaml` `5eba448bd0e3`, `tests/fixtures/mock_providers.py`
  `cba773add0d1`; trees `src` `eb42f36123ad`, `tests` `82e45243592d`, `scripts`
  `d32b6dd52a8c`, `examples` `052d3ecc02e1`, `.github` `5cc03340a06e`,
  `docs/src/content/docs` `58489b8d80c7`. `pyproject.toml`, `uv.lock`,
  `.github`, `scripts`, `README.md` and `docs/package.json` are unchanged from
  `c9d436b`. Each output's blob ID equals the one the documentation record
  gives.
- Libraries the rework rests on, as installed in `.venv`: `pydantic-ai` 2.69.0,
  `anthropic` 2.10.0, `openai` 3.53.0 (R52).
- Real runs: no `run.json` is newer than `5d31512`. The newest is R46's failed
  CAPS Grade 3 run in `real-0.5.0b/extra/caps_english_hl_grade_3_split_rows/`,
  and `data/caps_english_hl_grade_3_fs.pdf` still has R46's SHA-256 (R56).
- Session: a fresh `/reviewer` conversation holding no authoring history, on
  Claude Opus 5.5; the authoring models are not recorded and the client gives no
  session metadata. No subagent was used. The `claude-api` skill was read for
  the default model's output limit (R52). Project references loaded: `NONE`.
- **Fifth assessment (history, 2026-12-03, re-review of F-002).** Cycle mode
  `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode `BROWNFIELD`.
  Handoff `RESUME` from `DOCUMENTING`: frame 2 (F-002, owner Architect,
  `RerunThrough: DOCUMENTING`) was popped at its boundary, and frame 1 (the
  twelfth user rework, owner Scoper, `ResumeAt: SYNCHRONIZING`,
  `RerunThrough: REVIEWING_FINAL`) is active, with this review its last rerun
  state. Outstanding obligations inactive; `BaselineReconciliation` and
  `PendingVerificationCadence` `NONE`; `check` passed at entry (R39).
- HEAD `c9d436b` (= `origin/tz6/step4`), clean working tree. Range `2008dee`
  (this report routing F-002) to `c9d436b`: `9c69cfa` (design), `91d6d0c`
  (`assembling/validators.py`, `assembling/prompts.py`, generated
  `reference/assembly-checks.md`), `ad4af74` (`assembling/test_chains.py`),
  `2b0d2c9` (implementation review, sixth re-review), `c9d436b` (`assembly.md`,
  `next_cycle_inputs.md`, documentation record, `STATE.md`). Git blob IDs, first
  12 hex digits: scope `9e8c67902e96` (unchanged, so the acceptance set is
  unchanged), design `60a7cf0762b4`, plan `052dd1f8515a` (DEV-021), verification
  `7529b3a0378f` (R01–R08, EE 26–29), implementation review `099177a31ac1`
  (`COMPLETE`, sixth re-review at `ad4af74`), documentation record
  `26f5c03d2252` (`COMPLETE`), `.standards/CONTEXT.md` `f334dfab526c`,
  `README.md` `f187bfdeae0d`, `next_cycle_inputs.md` `aa17a3a004e0`,
  `assembly.md` `5a49964e963e`, `assembly-checks.md` `4032de7e8e85`,
  `prompts.py` `37242b02bdaf`, `validators.py` `5fd8cfac9453`, `test_chains.py`
  `a90ff3e25c36`; trees `src` `a97d7f80665b`, `tests` `9f5fbb60b88a`, `scripts`
  `d32b6dd52a8c`, `examples` `6b29ffdb7f15`, `.github` `5cc03340a06e`,
  `docs/src/content/docs` `6421f7d14517`. `pyproject.toml`, `uv.lock`,
  `.github`, `examples`, `scripts`, `README.md` and `docs/package.json` are
  unchanged from `d2435b8`.
- Real runs: no `run.json` is newer than `91d6d0c`; the CAPS Grade 3 folder is
  still R38's run (R45). Its page files, verdicts and saved overview chain
  answer were read with no request (R42).
- Session: a fresh `/reviewer` conversation holding no authoring history, on
  Claude Opus 5.5; the authoring models are not recorded and the client gives no
  session metadata. No subagent was used. Project references loaded: `NONE`.
- **Fourth assessment (history, 2026-12-02, the twelfth user rework).** Cycle
  mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Handoff `FORWARD` from `DOCUMENTING`. Recovery frame 1 (the
  twelfth user rework, from `SYNCHRONIZING`, owner Scoper,
  `ResumeAt: SYNCHRONIZING`, `RerunThrough: REVIEWING_FINAL`) is active, and
  this review is its last rerun state. Outstanding obligations are inactive.
  `BaselineReconciliation` and `PendingVerificationCadence` are `NONE`. `check`
  at entry reported nine problems, all in this report: `COMPLETE` without
  `AC-103`, `AC-104`, `AC-106` to `AC-108` and `AC-110` to `AC-113` (R26). This
  assessment reconciles them.
- HEAD `d2435b8` (Documenter's commit, made by the user during this review;
  `STATE.md` and the outputs were staged at entry with the same content), clean
  working tree. Git blob IDs, first 12 hex digits: scope `9e8c67902e96`, design
  `a66d140c2c70`, plan `6e9a60b501b2` (`COMPLETE`, `AFTER_IMPLEMENTATION`),
  verification `fb54c7fb9ae6` (`COMPLETE`, `REVERIFY`, `FULL`), implementation
  review `813b12b17807` (`COMPLETE`, fifth re-review at `8030c1d`),
  documentation record `cee75873f2f2` (`COMPLETE`), `.standards/CONTEXT.md`
  `f334dfab526c`. Deliverable: `README.md` `f187bfdeae0d` (unchanged),
  `artifacts/next_cycle_inputs.md` `db1a81055d8a`, guides `assembly.md`
  `ea599e2851c3`, `costs.md` `8fb002c06b39`, `outputs.md` `7f9f7261370d`,
  `page-breaks.md` `255eb3592106`, `page-extraction.md` `a9b1ae2eeb31`,
  `verifiers.md` `9f4cd13f1d96`, `start/first-survey.md` `ad6ddb07ca0d`,
  reference `page-break-checks.md` `efba0bc09d14`,
  `scripts/generate_reference_docs.py` `3a41a4c4109f`; trees `src`
  `1e44e3cc2b42`, `tests` `62eecf16c5d5`, `scripts` `d32b6dd52a8c`, `examples`
  `6b29ffdb7f15`, `docs/src/content/docs` `3a081705bfc5`. Each output's blob ID
  equals the one the documentation record gives.
- Range: `1796771` (this report's pass before the rework) to `d2435b8`. Commits:
  `6cdcf89` (`next_cycle_inputs.md`, the three entries), `5d94404` (scope:
  `AC-103` to `AC-113`, `AC-105` and `AC-109` retired), `64211ab` and `23f3e6c`
  (design: decisions 23 to 25), `49b6350`, `1836422`, `1c8caa3`, `c5fdd7a`
  (source and generated reference pages), `8445816`, `8030c1d` (tests),
  `c28bcb7`, `9c1574c` (implementation review), `e5d2829` (plan), `d2435b8`
  (docs, documentation record, `STATE.md`). `src`, `tests`, `pyproject.toml`,
  `uv.lock`, `.github`, `examples` and `README.md` are unchanged from `8030c1d`,
  the implementation review's assessed head; `scripts/` changed only in one
  prose literal (R27).
- Real runs: every run folder under `pydelity-output/` predates the fixes. The
  newest, `real-0.5.0b/extra/` (imnci, GPF math, GPF reading, CAPS Grade 3, the
  Afrikaans guide), were made between 13:00 and 15:06 local time on 2026-12-02,
  before `1836422` (17:06) and `c5fdd7a` (20:44); they are the runs that found
  the three faults. No `run.json` is newer than `c5fdd7a` (R34).
- Session: this assessment runs in a fresh `/reviewer` conversation holding no
  authoring history, on Claude Opus 5.5; the authoring models are not recorded
  and the client gives no session metadata. No subagent was used. Project
  references loaded: `NONE`.
- **Third assessment (history, 2026-12-02, re-review of F-001).** HEAD `c37fff1`
  (= `origin/tz6/step4`), clean working tree. Range `bf33248..c37fff1`:
  `8906985` (this report and `STATE.md`, routing F-001) and `c37fff1`
  (Documenter's correction). Changed since the second assessment, by blob ID:
  `README.md` `f187bfdeae0d`, guides `command-line.md` `604728daa99c`,
  `configuration.md` `cd3aae4f25e3`, `costs.md` `34c06f7a1b59`, `outputs.md`
  `d78989f3f873`, `verifiers.md` `5415069994ee` (tree `docs/src/content/docs`
  `c1c3e45d38b4`), documentation record `ba5ff0f034b3` (`COMPLETE`), `STATE.md`
  `151429dedc89`. Everything else matches the second assessment's identities:
  scope, design, plan, verification, implementation review, `CONTEXT.md`,
  `next_cycle_inputs.md`, `pyproject.toml`, trees `src`, `tests`, `scripts`,
  `examples`, and `git diff --quiet bf33248 HEAD` over
  `src tests scripts examples pyproject.toml uv.lock .github docs/src/content/docs/reference docs/package.json`
  (R21). So R10, R12, R13 and R16 still hold: no code, test, dependency,
  generator or generated page changed.
- Real runs: at entry `pydelity-output/` held only `real-0.5.0/` from 2026-12-01
  (R21). The user then made `real-0.5.0b/default/` (six PDFs) and
  `real-0.5.0b/verify/` (two PDFs) on 2026-12-02 between 16:47 and 17:03 UTC,
  after `c37fff1` (16:40 UTC), with the repository's editable install, whose
  `src` matches every assessed identity. No `translate/` folder and no terminal
  logs were kept (R22). Later, between 17:27 and 17:35 UTC, the user made
  `real-0.5.0b/translate/` from copies of two `default/` and both `verify/`
  folders, with terminal output in `real-0.5.0b/logs/` (R24). HEAD and the tree
  were unchanged apart from this report and `STATE.md`.
- Closing (2026-12-02, after the user accepted the runs): HEAD `6660dc7`, clean
  working tree. `6660dc7` holds only this report and `STATE.md`; every
  deliverable path and the run folders are unchanged (R25).
- Session: this re-review runs in a fresh `/reviewer` conversation holding no
  authoring history, on Claude Opus 5.5. No subagent was used. Project
  references loaded: `NONE`.
- **Second assessment (history, 2026-12-02).** HEAD `bf33248` (=
  `origin/tz6/step4`), clean working tree apart from this report. Git blob IDs,
  first 12 hex digits: scope `84eb3129d34d`, design `270de70455d5`, plan
  `4871fcad928e` (`COMPLETE`), verification `1c3ad191b0c0` (`COMPLETE`, `FULL`,
  `REVERIFY`), implementation review `a73cd96d0ecb` (`COMPLETE`, assessed at
  `b459d04`), documentation record `2ba954243f91` (`COMPLETE`),
  `.standards/CONTEXT.md` `f334dfab526c` (unchanged). Deliverable: `README.md`
  `dfd259de65c8`, `artifacts/next_cycle_inputs.md` `948f579fff2e`,
  `pyproject.toml` `a4313e6046e1`; trees `src` `55ba96452170`, `tests`
  `d9cb5c15f99a`, `docs/src/content/docs` `677e8098f984`, `scripts`
  `bd5c6226d9af`, `examples` `6b29ffdb7f15`, `.github` `5cc03340a06e`.
- Range for this assessment: `18ed378` (the first assessment's HEAD) to
  `bf33248`. Commits: `ed4cd21` (this report), `2ec8bd3` (scope: `AC-098` to
  `AC-102`), `f146aa3` (design: decisions 21 and 22), `e46a527` (estimate),
  `2f35ab8` (figure description language), `b459d04` (tests, verification),
  `9452a14` (implementation review), `bf33248` (README, guides,
  `next_cycle_inputs.md`, one prose literal in
  `scripts/generate_reference_docs.py`, documentation record). `src` and `tests`
  are unchanged since `b459d04`, the implementation review's assessed head, so
  its conclusions on code and tests apply to HEAD.
  `artifacts/user-styles/developer/tony.md` also changed; it is not part of the
  deliverable.
- Real runs: `pydelity-output/real-0.5.0/` holds only the 2026-12-01 runs read
  in R9 (made at `18ed378`). No run exists on the rework's code. Their page
  files that hold a figure no longer load (decision 21), so they are prior
  evidence for `AC-075` to `AC-077` and input data for `AC-100`'s check.
- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist).
- Session: opened by a fresh `/reviewer` invocation; this conversation holds no
  scoping, design, implementation, test or documentation authoring. The client
  gives no session metadata, so freshness is not machine-certified. This review
  runs on Claude Opus 5.5; the authoring models are not recorded. Two read-only
  subagents checked the changed guides against the code (R11); their reports
  were rechecked here before use.
- **First assessment (history, 2026-12-01).** HEAD `18ed378`: scope
  `b918ad9cbb49`, design `0e605a57175f`, plan `005bc05b2335`, verification
  `fdc848c9f1ab`, implementation review `5ca9580f7ba0`, documentation record
  `e6cf2c675ea1`, `README.md` `b599cedd3135`, `next_cycle_inputs.md`
  `a49f2ea93671`, trees `src` `7ae6a0364c91`, `tests` `8cbf458df0b4`,
  `docs/src/content/docs` `7501a4366913`. Range `main` (`6875199`, tag `v0.4.0`)
  to `18ed378`. Superseded by the eleventh rework.

## Contract and Evidence Assessment

"Implementation review" means
`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md`
(seventh re-review, at `c3ec331`) and its Tester references. "Reused" means the
row's evidence rests on the implementation review's reassessment of every
current AC against `5d31512` and `c3ec331`, with the full suite passing again
here at `e3beee9` (R50, which supersedes R40 and R27 in every row citing them).
DEV-022 changed two setting defaults, how assembly's requests are sent and how a
streamed request is recorded; the answers, checks, joins and files are the same
for the same replies (Tester V04 to V08, R53), so rows other than `AC-058`,
`AC-065`, `AC-066`, `AC-072`, `AC-074` and `AC-114` to `AC-117` keep their
disposition. DEV-021 changed only `verdict_joins` and the chain request's rules,
so rows other than `AC-064`, `AC-107`, `AC-110`, `AC-111` and `AC-113` kept
their disposition then (implementation review). The twelfth rework changed page
extraction, page-break verification and assembly code; the implementation review
reassessed every row against it, and rows it did not touch keep their earlier
disposition. Guides were read against the code for each row's behavior (R5 at
`18ed378`; R11 for the eleventh rework's pages; R18 for F-001's correction; R31
for the twelfth rework's pages).

| Obligation                                                                             | Assessed evidence                                                                                                                                                                                                                                                                                                             | Current disposition                                                                                                                                                                                                                                                                                                                               |
| -------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AC-001, AC-002, AC-003, AC-004, AC-005, AC-006, AC-007, AC-008, AC-009, AC-010         | Implementation review rows; R10; guides `assembly.md`, `first-survey.md`, `python.md`, `configuration.md`, `models-and-providers.md` (R5, R11)                                                                                                                                                                                | Supported. Reused.                                                                                                                                                                                                                                                                                                                                |
| AC-011, AC-012, AC-013, AC-014, AC-015, AC-078, AC-079                                 | Implementation review rows; R10; `outputs.md`, `assembly.md`, reference `document-json.md` (R5, R11, R12)                                                                                                                                                                                                                     | Supported. Reused.                                                                                                                                                                                                                                                                                                                                |
| AC-017, AC-018, AC-019                                                                 | Implementation review rows; R10; R6, R15 (no process words or compatibility code in the added lines)                                                                                                                                                                                                                          | Supported. Reused.                                                                                                                                                                                                                                                                                                                                |
| AC-020, AC-021, AC-022, AC-024, AC-025, AC-026, AC-027, AC-080, AC-095                 | Implementation review rows (`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-001` and `#F-002` resolved); R10; `assembly.md` joins and repeats, reference `assembly-checks.md` (R11, R12)                                                                          | Supported. Reused.                                                                                                                                                                                                                                                                                                                                |
| AC-028, AC-030, AC-031, AC-081, AC-082, AC-097                                         | Implementation review rows; R10; `assembly.md` "The outline" (R11)                                                                                                                                                                                                                                                            | Supported. Reused.                                                                                                                                                                                                                                                                                                                                |
| AC-087, AC-089, AC-092, AC-096                                                         | Implementation review rows (AC-096 includes the new prompt sentences); R10; `assembly.md`, `command-line.md`, `reruns.md` (R5, R11)                                                                                                                                                                                           | Supported. Reused.                                                                                                                                                                                                                                                                                                                                |
| AC-039, AC-040, AC-041, AC-042, AC-043, AC-044, AC-085, AC-091, AC-093                 | Implementation review rows; R10; `translation.md` (R11)                                                                                                                                                                                                                                                                       | Supported. Reused. AC-039 now holds per text, a figure's description included.                                                                                                                                                                                                                                                                    |
| AC-045, AC-046, AC-047, AC-048                                                         | Implementation review rows; R10; `verifiers.md` (R11)                                                                                                                                                                                                                                                                         | Supported. Reused.                                                                                                                                                                                                                                                                                                                                |
| AC-049, AC-050, AC-051, AC-052, AC-053, AC-054, AC-056, AC-057, AC-058, AC-059, AC-094 | Implementation review rows; R10; R13 (estimate); `costs.md`, `reruns.md`, `outputs.md` (R11); R53 (a stream that stops part way)                                                                                                                                                                                              | Supported. Reused. `AC-058` also covers a streamed assembly request that fails before or after its answer starts (Tester V06–V08, R53).                                                                                                                                                                                                           |
| AC-064                                                                                 | Implementation review row (Tester R01–R08 with the user's sixth targeted increase); R50 (429 passed)                                                                                                                                                                                                                          | Supported. Reused.                                                                                                                                                                                                                                                                                                                                |
| AC-065, AC-066                                                                         | CI on pull request 30 at `b50aa19` (R4); implementation review's `AC-066` limitation; R50, R51 locally                                                                                                                                                                                                                        | Supported. No CI run covers the source since `b50aa19`; see L9.                                                                                                                                                                                                                                                                                   |
| AC-067                                                                                 | Implementation review row (Tester EE 14)                                                                                                                                                                                                                                                                                      | Supported. Reused.                                                                                                                                                                                                                                                                                                                                |
| AC-068                                                                                 | README intro and bullets, `pyproject.toml` description (R5; unchanged since)                                                                                                                                                                                                                                                  | Supported.                                                                                                                                                                                                                                                                                                                                        |
| AC-069                                                                                 | Manifest `0.4.0`; release-please files, `CHANGELOG.md`, `uv.lock` and `.github/` unchanged from `main` (R16)                                                                                                                                                                                                                  | Supported for release readiness, as the scope limits in-cycle evidence. The release follows sign-off and merge. See L2.                                                                                                                                                                                                                           |
| AC-070                                                                                 | Guides and start pages (R5, R11, R18, R31); docs build and link check (R29)                                                                                                                                                                                                                                                   | Supported.                                                                                                                                                                                                                                                                                                                                        |
| AC-071                                                                                 | Reference pages regenerated from `d2435b8` match the committed pages (R28); guides link to them (R29)                                                                                                                                                                                                                         | Supported.                                                                                                                                                                                                                                                                                                                                        |
| AC-072                                                                                 | README and docs commands and examples (R5, R11, R31); the changed estimate lines are pydelity's output on the stand-in (documentation record C9, C25), in the range R33 measures; the assembly estimate lines decision 26 changed are pydelity's output on the stand-in (documentation record C39) and match R54's arithmetic | Supported.                                                                                                                                                                                                                                                                                                                                        |
| AC-073                                                                                 | `next_cycle_inputs.md` 0.4.0 entry (unchanged since the first assessment, which read it against `c8b8701`)                                                                                                                                                                                                                    | Supported.                                                                                                                                                                                                                                                                                                                                        |
| AC-074                                                                                 | `next_cycle_inputs.md` diffs `18ed378..bf33248` (R16), `9c1574c..d2435b8` (R32), `2008dee..c9d436b` (R44) and `c9d436b..e3beee9` (R55) read in full against the scope, design, code and R22 to R24, R35 to R38, R46 to R48                                                                                                    | Supported. See L13 for one number carried from the design.                                                                                                                                                                                                                                                                                        |
| AC-103                                                                                 | Implementation review row (Tester W09, W23–W26); R27; `page-extraction.md` (R31); Afrikaans rerun (R37)                                                                                                                                                                                                                       | Supported. Reused; seen on real models in R37.                                                                                                                                                                                                                                                                                                    |
| AC-104                                                                                 | Implementation review row (Tester W09–W11); R27; `assembly.md`, `outputs.md` against `_table`, `_answer_table`, `_placed_in` (R31); Afrikaans rerun (R37)                                                                                                                                                                     | Supported. Reused; seen on real models in R37.                                                                                                                                                                                                                                                                                                    |
| AC-106                                                                                 | Implementation review row (Tester W01–W03, W12–W22, S03, S06); R27; `page-breaks.md`, `outputs.md`, reference `page-break-checks.md` (R28, R31); reruns (R35 to R38)                                                                                                                                                          | Supported. Reused; seen on real models in R35 to R38.                                                                                                                                                                                                                                                                                             |
| AC-107                                                                                 | Implementation review row (Tester W01–W07, S01–S12, R01–R08; probes P1–P9, N1, N2); R40; R42 (the CAPS Grade 3 chain from its saved folder); R43 (pre-fix control); `assembly.md` (R31, R44); reruns (R35 to R38)                                                                                                             | Supported. F-002 resolved: the CAPS Grade 3 overview chain's natural answer passes every check, and so do both orders (R42, R43). Real-model evidence for CAPS Grade 3 waits on G-2.                                                                                                                                                              |
| AC-108                                                                                 | Implementation review row (Tester W08); R27; `assembly.md` against `_answer_unit` (R31); reruns (R37, R38)                                                                                                                                                                                                                    | Supported. Reused. Not exercised on real models: nothing joins at Afrikaans PDF pages 10–11 or CAPS Grade 3 PDF pages 89–90 (R37, R38).                                                                                                                                                                                                           |
| AC-110                                                                                 | `page-breaks.md`, `assembly.md`, `page-extraction.md`, `outputs.md`, `verifiers.md` (R31); `assembly.md`'s split-row paragraph and check sentence (R44); reference pages (R41)                                                                                                                                                | Supported. See L14.                                                                                                                                                                                                                                                                                                                               |
| AC-111                                                                                 | The user's reruns (R35 to R38, R46 to R48, R57 to R59); R42, R45, R56; R60                                                                                                                                                                                                                                                    | Supported. GPF math, GPF reading and the Afrikaans guide accepted. CAPS Grade 3's run at `e3beee9` completed (R57): PDF pages 28–35 are one table with READING AND VIEWING one cell from PDF page 31 to 33 (R58), and PDF pages 89–90 join nothing and give no outline node (R59). The user accepted those pages on 2026-12-03 (R60); G-2 closed. |
| AC-112                                                                                 | Implementation review row (Tester W27–W33); R27; `page-extraction.md` "Pictures inside tables", `outputs.md`, `verifiers.md` against `check_images_dropped` and `read_page_text` (R31); Afrikaans rerun (R37)                                                                                                                 | Supported. Reused; seen on real models in R37.                                                                                                                                                                                                                                                                                                    |
| AC-113                                                                                 | Implementation review row (Tester W01–W33, S01–S12, R01–R08); R40                                                                                                                                                                                                                                                             | Supported. Reused.                                                                                                                                                                                                                                                                                                                                |
| AC-098                                                                                 | Implementation review row (Tester E2, E3, E4, EE 15); R10; `page-extraction.md`, reference `page-json.md` (R11, R12)                                                                                                                                                                                                          | Supported. Confirmed on real models (R22); the user accepted the runs (G-1).                                                                                                                                                                                                                                                                      |
| AC-099                                                                                 | Implementation review row (Tester E4, EE 15); R10; `translation.md` (R11)                                                                                                                                                                                                                                                     | Supported. Confirmed on real models (R24); the user accepted the runs (G-1).                                                                                                                                                                                                                                                                      |
| AC-100                                                                                 | R13: assembly's expected cost on copies of the six 2026-12-01 default folders, $1.904975 before page files exist (HEAD) and $1.431096 with page files and verdicts (`e46a527`, whose estimate code equals HEAD's), both within $0.78–$2.33 of $1.545433 spent; implementation review row (Tester EE 16, E1)                   | Supported. R23 repeats it on the 2026-12-02 runs.                                                                                                                                                                                                                                                                                                 |
| AC-101                                                                                 | R11: each of the twelve statements L4 listed, read against the code; R18: statements 7, 8, 11 and 12 as corrected                                                                                                                                                                                                             | Supported. F-001 (a) to (d) resolved. All twelve statements hold.                                                                                                                                                                                                                                                                                 |
| AC-102                                                                                 | `page-extraction.md`, `assembly.md`, `translation.md`, `costs.md` (R11, R18); reference `page-json.md`, `document-json.md`, `cost-jsonl.md` (R12)                                                                                                                                                                             | Supported. F-001 (e) resolved.                                                                                                                                                                                                                                                                                                                    |
| AC-075                                                                                 | 2026-12-02 `default/` runs at `c37fff1` (R22, R23)                                                                                                                                                                                                                                                                            | Supported. The user accepted the runs on 2026-12-02 (G-1); the scope keeps them for the twelfth rework.                                                                                                                                                                                                                                           |
| AC-076                                                                                 | 2026-12-02 `verify/` runs at `c37fff1` (R22, R23)                                                                                                                                                                                                                                                                             | Supported. The user accepted the runs on 2026-12-02 (G-1); the scope keeps them for the twelfth rework.                                                                                                                                                                                                                                           |
| AC-077                                                                                 | 2026-12-02 `translate/` runs at `c37fff1` (R24)                                                                                                                                                                                                                                                                               | Supported. The user accepted the runs on 2026-12-02 (G-1); the scope keeps them for the twelfth rework.                                                                                                                                                                                                                                           |
| AC-114                                                                                 | Implementation review row (Tester V01–V03, EE 35); R50; R52 (the `claude-api` skill: Claude Opus 5.5 gives 128K output tokens; PydanticAI holds 128,000 for `claude-opus-5*`); R53                                                                                                                                            | Supported. Every assembly request sends 128,000 with any model; that it is the default model's maximum rests on the provider's figure as the skill gives it (cached 2026-11-03). A real answer that long is `AC-117`'s.                                                                                                                           |
| AC-115                                                                                 | Implementation review row (Tester V01–V09); R50; R52 (PydanticAI maps a stream's error event and a transport error part way to `ModelAPIError`; the SDK's expected time is an hour per 128,000 output tokens); R53                                                                                                            | Supported against the stand-in. Whether a real provider finishes a long answer inside each wait is `AC-117`'s. See L15.                                                                                                                                                                                                                           |
| AC-116                                                                                 | Reference `configuration.md` regenerated (R51); `assembly.md`, `configuration.md`, `costs.md`, `models-and-providers.md`, `verifiers.md`, `first-survey.md` against the code (R54); Tester V09 for the reserve                                                                                                                | Supported.                                                                                                                                                                                                                                                                                                                                        |
| AC-117                                                                                 | The user's CAPS Grade 3 run at `e3beee9` (R57)                                                                                                                                                                                                                                                                                | Supported. The run completed with default settings and pauses off, wrote `document.json`, and no assembly answer used up its output tokens (the outline's 32,344 of 128,000) or timed out.                                                                                                                                                        |

## Checks and Results

R0 to R9 are from the first assessment at `18ed378`, on 2026-12-01; R10 to R16
are the second assessment's, at `bf33248` on 2026-12-02; R17 to R25 are the
third assessment's, at `c37fff1` and `6660dc7` on 2026-12-02; R26 to R38 are the
fourth assessment's, R35 to R38 on the user's reruns of 2026-12-03; R39 to R48
are the fifth assessment's, at `c9d436b` on 2026-12-03; R49 to R56 are the sixth
assessment's, at `e3beee9` on 2026-12-03. All from
`/Users/tzz/Projects/private/idi/pydelity`, macOS arm64, `.venv` CPython 3.13,
whose editable install links each module to `src/`. Reviewer diagnostics; they
do not replace Tester's formal evidence. R1 to R3 are superseded by R10, R12 and
R14.

- **R0.** `node .standards/bin/check.mjs`: "STANDARDS check passed." (exit 0).
- **R1.** (superseded by R10) 366 passed; doctests 49 passed, 1 skipped; ruff,
  ty, interrogate pass.
- **R2.** (superseded by R12) reference pages regenerated from `HEAD` matched.
- **R3.** (superseded by R14) docs build, link check and markdownlint passed.
- **R4.** `gh pr view 30`, `gh pr checks 30` (outside the sandbox): pull request
  30 is a closed draft whose head is `b50aa19`; every check passed there.
- **R5.** Documentation against code at `18ed378`, every changed guide, start
  page and the README, with three read-only subagents. Results under L4.
- **R6.** Search for workflow words and compatibility code in shipped files at
  `18ed378`: only graph cycles in three docstrings.
- **R7.** Real-run search at `18ed378`: only an early W-9 run, made before
  `3196c3f`.
- **R8.** Planning estimates at `18ed378` (`pydelity.aestimate`, no API key):
  about $20.36 for the six default runs.
- **R9.** The user's real runs of 2026-12-01, made at `18ed378` into
  `pydelity-output/real-0.5.0/`, read with scratch `<scratchpad>/runs.py` (not
  in the repository) and `pydelity.load`. Prior evidence now: the rework changed
  page extraction and assembly's estimate after them.
  - `default/` (six PDFs, `-np -y`): all `completed`. Independent accounting
    from the page files clean; single-piece units equal the page files. Joins
    follow the verdicts: the W-9 form's sentence across pages 1–2 and list
    across pages 3–4; the CAPS excerpt's one table across all eight pages (7
    rows from 16 page rows, repeated titles and header rows and "PHONICS
    (contd)" in `left_out`, "READING AND VIEWING (contd)" kept and listed in
    `markers`). Slides, Arabic and Chinese had no chain. Outlines 1 to 28
    headings, `section_path_text` agrees, 1 to 3 `heading_left_out` each with a
    fitting reason. Plain versions: 19 differ from their text, all on the W-9;
    the model answered "no change" for all 46 CAPS texts, the `/f/` cell
    included. Review lists match 0.4.0's apart from W-9 `text_added` 1 to 5,
    Chinese none to 1 and the slides' `no_matching_label` 1. The Arabic PDF's
    page files read right to left with no column order.
  - Spend: $9.90 against $20.38 estimated; assembly $1.55 against $7.76, with 3
    chains in 29 breaks (35 pages across six PDFs; the first assessment wrote 32
    breaks in error, corrected here after counting the verdict files: 15, 7, 5,
    1, 1, 0). 3 `joiner`, 6 `outliner` and 10 `simplifier` requests, each
    passing every check on the first attempt.
  - `verify/` (`-vf`): CAPS excerpt $3.45 (about $9.31), W-9 instructions $4.40
    (about $9.24), 5 chains in 6 breaks, each joined as the verdicts say;
    assembly's verifier passed every answer. In the CAPS excerpt, page 2's
    header row stays a body row because extraction's verifier corrected page 1's
    header (upstream of assembly; the user chose on 2026-12-01 to record it
    neither as an issue nor as a limitation). No break's two judgments differed,
    so no decision ran on real models.
  - `translate/`: Arabic and Chinese into English with the verifier off ($0.19,
    $0.17); CAPS excerpt and W-9 instructions into French with verifiers on
    ($0.52, $1.63). Every text has a translation and its plain version. The
    French verifier caught three real errors in W-9 batches and each correction
    was kept. Terms vary between batches ("retenue de sauvegarde" 25 times,
    "retenue de réserve" 11). The IRS logo's Arabic and Chinese descriptions
    were copied untranslated (L6, now fixed in code).
- **R10.** `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 369
  passed (70 warnings: PyMuPDF SWIG and the expected `missing_page_files`).
  `--doctest-modules src`: 51 passed, 1 skipped. `ruff check`,
  `ruff format --check` (124 files), `ty check` on `scripts src tests`: pass.
  `interrogate src`: 100%.
- **R11.** Changed guides against the code. Two read-only subagents, one for
  `assembly.md`, `outputs.md`, `assembly-checks.md` and `verifiers.md`, one for
  `command-line.md`, `first-survey.md`, the README, `configuration.md`,
  `page-extraction.md`, `translation.md`, `faq.md`, `python.md` and `costs.md`,
  each statement checked for every case it covers. Each claim used here was
  rechecked against the code cited. Results:
  - True in every case they cover: a figure description's own language
    (`assembly.md`, `page-extraction.md`, `translation.md`, `_figure`,
    `check_languages`); the four runs and when a run with `translate_to` stops
    before translation (`_document_steps`, the counters count only answers with
    no saved answer); the `verdict_not_applied` list (every `pages.skip` call in
    `chains.py` is covered, and a skipped piece takes its repeats and markers
    with it); `details.file` and `details.kind` on every other assembly issue;
    the outline accounting for heading units only; which batch failures go on
    the review list (`_plain_issues`, translation's `_issues`); `run.json`
    `steps` after a pause; a text already in the target language still sent for
    its plain version; `--no-plain-text` keeping held plain versions (the
    `overwrite` exception is stated in `assembly.md`); the `--pages` error (exit
    2, no folder change); the placeholder price; assembly's estimate before and
    after the verdicts apart from F-001 (e).
  - Not true in every case they cover: F-001 (a) to (e).
  - Smaller mismatches outside `AC-101`'s statements: L11.
- **R12.** `git archive HEAD` into `$TMPDIR/fr2-ref`,
  `scripts/generate_reference_docs.py` there ("Wrote 16 reference pages"),
  pinned Prettier 3.10.1 from prek's cache, `diff -r` against the working tree:
  no difference apart from an untracked `reference/.claude` editor folder.
- **R13.** `$TMPDIR/fr2/est.py`, no API key set, no request: copies each
  2026-12-01 default folder and calls `pydelity.estimate` with its PDF and
  `pause=False`. Spend in the folders' `cost.jsonl` assembly lines: $1.545433.
  - Facts and survey only, at HEAD: assembly expected $1.904975 (slides 0.708,
    CAPS 0.418, W-9 0.410, Arabic 0.162, Chinese 0.124, gazette 0.083).
  - Everything but `assembly/`, `document.json` and the report, at `e46a527`
    (`git archive` on `PYTHONPATH`; `git diff e46a527 HEAD` is empty for
    `costs/`, `pipeline/`, `assembling/assembly.py` and `api.py`): $1.431096
    (0.275, 0.432, 0.432, 0.108, 0.102, 0.082). At HEAD the same copies give
    $1.941015, since four folders' page files hold figures without
    `description_language` and are counted as extracted again.
  - Both totals lie between $0.78 and $2.33, matching the implementation review
    and Tester EE 16.
- **R14.** In `docs/`: `pnpm run build` (37 pages), `pnpm run check-links`
  ("Checked local links and fragments in 37 HTML pages.").
  `.venv/bin/prek run markdownlint-cli2 --all-files` (outside the sandbox, which
  blocks prek's cache): **Failed**, two `MD024/no-duplicate-heading` errors in
  the documentation record, lines 346 ("This pass (2026-12-02)") and 398
  ("Earlier pass (2026-12-01)"). See L8.
- **R15.** Added lines in `src`, `scripts`, `README.md` and `docs/src` since
  `18ed378`: no workflow IDs, dates or process notes, and no legacy,
  compatibility, alias or fallback code. A page file whose figure lacks
  `description_language` fails to load and is extracted again, with no
  migration.
- **R16.** `next_cycle_inputs.md` diff read against the scope, design decisions
  21 and 22, R9 and R13: the decisions of 2026-12-02, the estimate's measured
  sizes and remaining limits, which folders' page files hold figures, and the
  2026-12-01 runs match. Release-please files, `CHANGELOG.md`, `uv.lock` and
  `.github/` are unchanged from `6875199`.
- **R17.** `node .standards/bin/check.mjs` at entry: "STANDARDS check passed."
  (exit 0).
- **R18.** F-001's correction (`git diff bf33248..c37fff1 -- README.md docs`)
  read against the code at `c37fff1`, each case for every run it covers:
  - (a) `assembling/assembly.py`: the record's
    `verified=config.verify_assembly and all(...)` and `plan_assembly`'s reuse
    test; `_hold_translations` returns the earlier translation record with only
    `answers`, `fingerprint` and `inputs` cleared, so `verified` is kept, and
    `None` when no text keeps a translation; `translating/translation.py`: the
    record's `verified=config.verify_translation and all(...)` and
    `plan_translation`'s reuse test. `_plan_translations` batches from the saved
    answer files, not from the translations the document holds, so "every answer
    used" means those files. `verifiers.md` and `outputs.md` now match each
    case. "Turn a verifier on or off later", which `verifiers.md` links to, says
    the same.
  - (b) `pipeline/runner.py`: `_ask_before_spending` sets `run.estimated`;
    `_ask_assembly_model` estimates only while it is unset and adds
    `_translation_ahead` (every page's stored text) when translation follows;
    `run_assembly_step` passes `model=None` when nothing is to be asked;
    `_ask_translation_model` estimates from its plan while `run.estimated` is
    unset; `_translation_estimate` (for `estimate`) counts every page's stored
    text whenever assembly would not reuse `document.json`, unless the run
    pauses first. `costs.md` matches each case.
  - (c) `Config.model_fields`' only required field is `pdf`;
    `examples/config.yaml` line 178 and `config.json` line 73 set it to
    `document.pdf`. The README and `configuration.md` match.
  - (d) `_open_run` runs `_open`, `_selected_pages`, then `_prepare_folder`
    before the run exists. With both API keys unset, from `$TMPDIR/fr3`,
    `env -u ANTHROPIC_API_KEY -u OPENAI_API_KEY .venv/bin/pydelity <repo>/tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf --output-dir $TMPDIR/fr3/out -y`
    exited 2 with "ANTHROPIC_API_KEY is not set" and left `run.json`,
    `pdf_facts.json` and `report.html`: a failure after the folder is ready
    writes both files, as `command-line.md` says. The unwritable folder case is
    R11's run (exit 1, no `run.json`).
  - (e) `_assembly_before_verdicts` passes
    `decision_request_sizes_before_verdicts` (every break, only with page-break
    verification's verifier on) as `possible_decisions`, which `budget.py`
    counts in the maximum only; `_planned_estimate` passes no possible decisions
    and `decision_request_sizes(plan)` over `plan.decisions_to_send` as
    `decisions`, counted in both totals. `costs.md` matches.
- **R19.** In `docs/`: `pnpm run build` (37 pages, exit 0),
  `pnpm run check-links` ("Checked local links and fragments in 37 HTML pages.",
  exit 0).
- **R20.** Outside the sandbox, which blocks prek's cache:
  `.venv/bin/prek run markdownlint-cli2 --all-files` passed;
  `.venv/bin/prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  formatted no file (it leaves two earlier STANDARDS records unformatted by
  design) and the tree stayed clean.
- **R21.** `git diff --quiet bf33248 HEAD` over the paths named under **Assessed
  Inputs and Scope** (no change). `grep -rn` over the README and
  `docs/src/content/docs` outside `reference/` for "false whenever", "every
  setting at", "settings at their default", "still writes", "decision at each"
  and `.verified`: only the corrected sentences. `ls pydelity-output/`: only
  `real-0.5.0`.
- **R22.** The user's 2026-12-02 runs in `pydelity-output/real-0.5.0b/`, read
  with scratch `<scratchpad>/runs.py` (not in the repository) and compared with
  the 2026-12-01 runs. Each `run.json` names its PDF and settings (`default/`:
  verifiers off, `translate_to` unset, `plain_text` on, pauses off; `verify/`:
  `verify` on).
  - Every run `completed` with no error and no warning; `cost.jsonl` has no
    unpriced request. Every assembly answer passed every check on the first
    attempt.
  - Independent accounting from the page files: every item, list entry and table
    row is placed (a text item and each list entry exactly once) in a unit, the
    furniture or `left_out`, and no unit names an unknown item or entry. Every
    single-piece text unit equals its page item's text.
  - Joins follow the verdicts. W-9 form: the sentence across pages 1–2 and the
    list across pages 3–4 (a text item on page 3 opens the list as an entry with
    no marker, its text starting "1—"). CAPS excerpt, both runs: one table
    across all eight pages, 7 rows; repeated titles and header rows and one
    repeated cell in `left_out`, two "(contd)" markers listed. W-9 instructions:
    5 chains in 6 breaks. Slides, Arabic, Chinese and the gazette have no chain.
    No break's two judgments differed in either `verify/` run (every
    verification `same`), so no decision ran on real models.
  - In the W-9 instructions, page 1's lead-in ("...(backup withholding), if:")
    and page 2's list of four conditions carry a `continue_entry` verdict, the
    same as on 2026-12-01. This time the chain answer put the lead-in and
    condition 1 in one text unit and left conditions 2 to 4 as their own list
    (markers "2.", "3.", "4."). On 2026-12-01 the lead-in became the start of
    list entry 1 instead. Either way the "1." marker is not kept, as the
    design's `UnitEntry.marker` rule has it (the first source's marker, none for
    a text item). The answer passes `verdict_joins`, and assembly's verifier
    passed it; the design records this as a known limit of `verdict_joins` for
    list entries.
  - Outlines: 1 to 28 headings each, every heading unit in the outline or in
    `heading_left_out` with a fitting reason, and `section_path_text` the same
    length as `section_path` everywhere.
  - Plain versions: W-9 form 20 differ from their text; slides, Arabic, Chinese,
    gazette, W-9 instructions and the default CAPS run none. The `verify/` CAPS
    run has 17 differing cells, each only with its "•" bullets removed (one
    other bulleted cell keeps them), the verifier passing both batches. In every
    CAPS run "Recognises digraphs making /f/" keeps "/f/" in its plain version.
  - Figure descriptions: the Arabic and Chinese IRS logos have
    `description_language` `ar` and `zh-Hans` and item language `en` (decision
    21, as wanted); every other figure's two languages match.
  - `verified` is `true` in both `verify/` runs, with every answer reviewed and
    no correction, and `false` in every `default/` run.
  - Review lists match 2026-12-01's apart from model variation: one fewer or
    more `text_added` (W-9 form 5 to 6, gazette 6 to 5), and fewer
    `heading_left_out` (slides, Arabic and Chinese 1 to 0, W-9 form 3 to 2) and
    `no_matching_label` (slides 1 to 0). Each folder has `report.html`.
- **R24.** The user's 2026-12-02 translation runs in
  `pydelity-output/real-0.5.0b/translate/`, read with scratch
  `<scratchpad>/trans.py` and the four logs in `real-0.5.0b/logs/`, and compared
  with the 2026-12-01 `translate/` runs.
  - Arabic and Chinese into English with the verifier off (copies of
    `default/`), CAPS excerpt and W-9 instructions into French with it on
    (copies of `verify/`). Each run `completed` with no error or warning, reused
    every earlier step with no request, and asked only translation's model. No
    translation answer failed a check or needed a retry.
  - Every text has a translation and a plain version of it: CAPS 63 texts (46
    sent, 17 repeats sharing a translation, as `translation.md` says each text
    and language is sent once), W-9 instructions 237 (226 sent, 11 repeats),
    Arabic 65 (63 sent, 2 already in English), Chinese 66 (64 sent, 2 already in
    English).
  - L6 on real models: the IRS logo's descriptions, `ar` and `zh-Hans`, were
    sent and came back as "IRS logo: an eagle and scales with an olive branch
    above the letters IRS" and "IRS logo: an eagle and scales design, with the
    letters IRS below". On 2026-12-01 both were copied untranslated. The logo's
    printed "IRS" and the English catalog line are still kept as already in
    English.
  - Texts kept unchanged in French: the CAPS "CAPS" header (4), "GRADE R" to
    "GRADE 3" (8) and page numbers (8); the W-9 instructions' "Department of the
    Treasury / Internal Revenue Service" inside the logo and page numbers 2
    to 7. Both match 2026-12-01.
  - Verifier: `translation.verified` is `true` in both French runs and `false`
    in both English runs. In the French runs it reviewed every answer (4 and 9)
    and corrected three translation batches: CAPS's "(homophones)" turned into
    "(homonymes)", and twice "registered at all times during the tax year"
    turned into "à tout moment". Each correction is kept. In the W-9
    instructions, "backup withholding" is now "retenue de sauvegarde" all 37
    times, where 2026-12-01 split it 25 and 11.
  - Plain versions of translations: none differs from its translation in any of
    the four runs, as on 2026-12-01. In CAPS the French line keeps "/f/" and its
    bullet in both.
  - Spend against the printed estimate: CAPS $0.64 against about $0.93, W-9
    instructions $1.54 against $1.90, Arabic $0.19 against $0.25, Chinese $0.18
    against $0.24 (2026-12-01: $0.52 against $1.15, $1.63 against $2.34, $0.19
    against $0.35, $0.17 against $0.34). Review lists hold only the earlier
    steps' issues. Each folder's `report.html` shows the translations.
- **R23.** `<scratchpad>/est.py` with no API key set: copies each 2026-12-02
  folder's `pdf_facts.json` (the estimate made at the start of the run) and also
  `pdf_survey.json` (once the survey exists), then calls `pydelity.estimate`
  with the run's `verify` and `pause=False`.
  - `default/`: expected $14.50 at the start ($12.19 with the surveys) against
    $9.80 spent. Assembly: $1.905 expected against $1.530 spent, within half to
    one and a half times (slides $0.708 against $0.249, CAPS $0.418 against
    $0.471, W-9 $0.410 against $0.495, Arabic $0.162 against $0.153, Chinese
    $0.124 against $0.111, gazette $0.083 against $0.052). The total equals
    R13's at HEAD, as expected from the same facts and surveys.
  - `verify/`: expected $12.94 at the start against $8.46 spent; assembly $1.879
    against $2.265 (CAPS $0.866 against $1.066, W-9 instructions $1.013 against
    $1.199).
- **R25.** Closing recheck after the user's acceptance:
  `git show --stat 6660dc7` lists only this report and `STATE.md`;
  `git status --short` is empty; `git diff --quiet c37fff1` over `src`, `tests`,
  `scripts`, `examples`, `pyproject.toml`, `uv.lock`, `.github`, `docs`,
  `README.md`, `artifacts/next_cycle_inputs.md`, the scope, design, plan,
  verification, documentation record, implementation review and `CONTEXT.md`
  exits 0; no file under `pydelity-output/real-0.5.0b/` is newer than
  `STATE.md`. So R18 to R24 still hold. `node .standards/bin/check.mjs` after
  the handoff first flagged 27 IDs the table covered only as ranges (such as
  `AC-001`–`AC-010`); with each ID written out it passed (exit 0).

Fourth assessment, 2026-12-02, at `d2435b8`, same machine and `.venv`. R26 to
R34 supersede R10, R12, R14, R19 and R20 for the current content.

- **R26.** `node .standards/bin/check.mjs` at entry: nine problems, each this
  report being `COMPLETE` without one of `AC-103`, `AC-104`, `AC-106`, `AC-107`,
  `AC-108`, `AC-110`, `AC-111`, `AC-112`, `AC-113`. No problem in any other
  file.
- **R27.** `git diff --quiet 8030c1d HEAD` over
  `src tests pyproject.toml uv.lock .github examples README.md`: no change.
  `git diff --stat 8030c1d HEAD -- scripts`: `generate_reference_docs.py` only,
  4 added and 2 removed lines, all inside one prose literal.
  `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 412 passed (70
  warnings), exit 0. `--doctest-modules src`: 52 passed, 1 skipped, exit 0.
  `ruff check`, `ruff format --check` (124 files), `ty check` on
  `scripts src tests`, `interrogate src` (100%): exit 0.
- **R28.** `git archive HEAD` into `$TMPDIR/fr4/ref`,
  `scripts/generate_reference_docs.py` there ("Wrote 16 reference pages"),
  Prettier 3.10.1 from prek's cache on the reference folder, `diff -r` against
  the working tree: no difference apart from the untracked `reference/.claude`
  editor folder.
- **R29.** In `docs/`: `pnpm run build` (37 pages, exit 0),
  `pnpm run check-links` ("Checked local links and fragments in 37 HTML
  pages.").
- **R30.** Outside the sandbox, which blocks prek's cache:
  `.venv/bin/prek run markdownlint-cli2 --all-files` passed; the tree stayed
  clean.
- **R31.** `git diff 9c1574c d2435b8` of each changed guide, the start page, the
  generator literal and `page-break-checks.md`, read against the code at
  `d2435b8`, each statement for every case it covers:
  - Role and label: `_answer_unit` takes them from the first piece in reading
    order whose item has the unit's kind, else the first piece; a one-item unit
    goes through `_item_unit`. `assembly.md` matches.
  - Cell `figures`: `_answer_table` lists the answer's figures, then
    `_placed_in` the cell's sources; a copied row and a one-page table use
    `_table`, which lists the figures placed in each cell. `_offered_figures`
    skips placed figures while letting them continue the run after a table.
    `assembly.md` and `outputs.md` match, and so do the cases listed by no cell
    and the `artifact` case, as the design's risks give them.
  - Continuing cells in verdicts: `ContinuingPiece.continuing_cells` (null for
    other joins), `_earlier_cell_problems`, `_later_cell_problems`,
    `_named_twice_problems`, the `merge_split_row` `null` rule and
    `_continuing_repeat_problems` give the checks `page-breaks.md` lists.
    `_pair_differences` compares continuing cells only when the two joins match,
    by earlier cell, on `later_cell` and `text_join` (`_later_value`), with
    `row` and `cell` in the details, as `page-breaks.md`, `outputs.md` and the
    regenerated `page-break-checks.md` say. Two paired pieces with the same
    table join and a null list arise only from a verdict that fails its checks.
  - Assembly's join and its skips: `_continuing_cells` skips the three cases
    `assembly.md` lists; the spanning-cell checks are described as the
    implementation review found them, the label split at a middle page included.
  - `images_dropped`: `read_page_text` keeps image placements whose shorter side
    on the displayed page is at least 18 points (`_MIN_IMAGE_SIDE`), boxes
    through the page's rotation matrix; `check_images_dropped` counts an image
    whose center lies in the table's box unless the table's box lies inside it,
    and treats it as covered when its center lies in a figure's box.
    `page-extraction.md`, `outputs.md` and `verifiers.md` match, the clipping
    limit included. `figure.cell` and the `content` check follow `FigureCell`
    and `_figure_cell_problem`.
  - `first-survey.md`, `costs.md`, `verifiers.md`: only the estimate lines
    changed (R33).
- **R32.** `next_cycle_inputs.md` diff `9c1574c..d2435b8` read in full against
  the scope, the design's decisions 23 to 25 and risks, R22 to R24 and this
  report's L12: the three decisions, the versions note, the old-files risk, the
  spanning-cell, placed-figure and `images_dropped` limits, the 2026-12-02 runs
  and their spend, and the extra runs' faults all match. Scoper's three entries
  are gone from "Pushed to later steps" and "Loose ends" points at `AC-111`.
  With `$TMPDIR/fr4/imgs.py` (PyMuPDF `get_image_info`, boxes through the
  rotation matrix): the Afrikaans guide's PDF pages 8, 11 and 212 place 37, 67
  and 6 images, whose shorter sides run from 10.9 to 107.1 points (parts 10.9 to
  15.3, pictures from 19.4); GPF math PDF pages 21–23 and CAPS Grade 3 PDF pages
  89–90 place none. See L13.
- **R33.** With no API key set, from `$TMPDIR/fr4/est`,
  `pydelity.estimate(<repo>/tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf, output_dir=..., pause=False)`:
  extraction about $0.277, at most $4.958 (2 pages, 6 requests), page-break
  verification about $0.149, at most $2.512. These are made before any survey
  exists, so they don't reproduce the docs' lines, which come after the stand-in
  survey (documentation record C25), but they fall in the same range. The
  estimate code is unchanged since the implementation review.
- **R34.** `find . -name run.json -newer <2026-12-02 20:44>` outside `.venv`:
  none. `real-0.5.0b/extra/` holds the runs of 13:00–15:06; their page files for
  the Afrikaans guide's PDF pages 8, 11 and 212 (`pages/0007.json`, `0010.json`,
  `0211.json`) hold no figure. Page files with a figure, verdicts with a piece
  and the chain answers built on them fail to load or no longer match and are
  made again, while a page file with no figure is reused (design,
  `next_cycle_inputs.md` Risks). Spend in those folders' `cost.jsonl`: GPF math
  $47.77, GPF reading $47.82, Afrikaans $57.90, CAPS Grade 3 $37.08.
- **R35.** The user's GPF math rerun for `AC-111`, made with
  `--overwrite --no-pause` into `real-0.5.0b/extra/gpf_math/` (run
  `20261203T024858Z-e6bc2757`, 02:48–03:01 UTC on 2026-12-03, HEAD `9dcc173`,
  whose `src` equals `d2435b8`'s). Read with scratch `$TMPDIR/fr4/gpf.py`,
  `grid.py` (lays out a table unit's cells on a grid by HTML span rules),
  `span.py` and `scan.py`, not in the repository, and PDF pages 21 and 22
  rendered with PyMuPDF.
  - `completed`, no error. 323 `damaged_output` warnings (corrected: an earlier
    version of this entry said no warning): 171 page files saved before `cell`
    and 152 verdicts saved before `continuing_cells`, each failing to load and
    made again. `_saved_page` and its verdict counterpart load saved files
    before checking `overwrite`, so an `overwrite` run still names each one; the
    warning's words ("extracting page N again") hold, since `overwrite` redoes
    it too. Not a finding: the contract asks for no compatibility with files an
    earlier version wrote. This run: $49.55 (survey $2.18, extraction $22.12,
    page breaks $13.73, assembly $11.52 against $10.92 in the earlier run).
    Review list: 63 `text_dropped` and 9 `heading_left_out`, each for a grade's
    descriptor table title; no `chain_split`, `verdict_not_applied` or check
    failure.
  - 151 pieces (114 `append_rows`, 33 `merge_split_row`, 2 `continue_text`, 2
    `new_entry`); 30 table pieces name 70 continuing cells. Each of the 70 is
    one cell in `document.json` that holds its earlier cell and, where named,
    its later cell, and whose rows cover the later table's first row outside
    spanning cells. 33 chains, each passing every check on its first attempt. 29
    joined tables, none with role `heading`.
  - PDF 22–23 (`u-p0021-004`): M1 spans 13 rows and M1.2 9 rows (M1.2.1 to
    M1.2.9), its text "Solve problems" and "involving measurement" joined by a
    space; M1.2.2 and M1.2.3 are separate rows, each with its own grade marks.
  - PDF 21–22 (`u-p0018-004`, pages 19–22): N5 spans 5 rows and N5.1 4, its text
    ending "…and identify the relative magnitude"; N5.1.3 and N5.2.1 keep their
    labels. The verdict reads page 22's top strip, where only "relative
    magnitude" is printed and the row's other cells are empty, as a new row
    (`append_rows`), so the table holds one empty row between N5.1.3 and N5.2.1,
    inside both spans. The PDF draws that strip as a bordered row; it is the
    N5.1.3 row carried over the break, which `merge_split_row` would have merged
    into N5.1.3. Nothing is lost. It is the only such break in the run.
- **R36.** The user's GPF reading rerun for `AC-111`, made the same way into
  `real-0.5.0b/extra/gpf_reading/` (run `20261203T033106Z-360d1ef8`, 03:31–03:42
  UTC on 2026-12-03, `src` as at `d2435b8`). Read with scratch `span.py`,
  `grid.py` and `missed.py` in the session scratchpad, rewritten from R35's.
  - `completed`, no error. 117 `damaged_output` warnings, as in R35: 13 page
    files without `cell` and 104 verdicts without `continuing_cells`, made
    again. This run: $48.13 (survey $2.43, extraction $21.62, page breaks
    $13.64, assembly $10.44 against $10.51 in the earlier run). Review list: 47
    `text_dropped` and 31 `heading_left_out`; no `chain_split`,
    `verdict_not_applied` or check failure.
  - 103 pieces, 56 of them `merge_split_row`, as in the earlier run. 8 table
    pieces name 20 continuing cells, 6 of them beside split rows (PDF 16–17,
    19–20, 22–23, 24–25, 25–26, 29–30). Each of the 20 is one cell in
    `document.json` whose rows cover the first row after the break. No
    `append_rows` break leaves a row holding only continuing cells. 48 chains,
    each passing every check, 47 on the first attempt and 1 on the second. 36
    joined tables, none with role `heading`.
  - `missed.py` lists each table piece whose earlier table has a cell spanning
    from an earlier row to the last row that no continuing cell names: only R2.2
    at PDF 20–21, where page 21's table starts R2.3, so it rightly ends at the
    break.
  - PDF 19–20 (`u-p0018-004`, pages 19–21): the split row R1.3.2 is one row
    reading "…by synonymous word matching"; R1 spans 7 rows and R1.3 3, so
    R1.3.3 after the break keeps both. R2 spans 11 rows across PDF 20–21.
- **R37.** The user's Afrikaans Grade 1 maths guide rerun for `AC-111`, made the
  same way into `real-0.5.0b/extra/afrikaans_math_grade_1_term_1/` (run
  `20261203T134536Z-381f2130`, 13:45–14:05 UTC on 2026-12-03, `src` as at
  `d2435b8`). Read with the scratch scripts of R36, a check that each figure
  item with a `cell` is listed in that cell's `figures` in `document.json`, and
  PDF pages 10, 11 and 212 rendered with PyMuPDF.
  - `completed`, no error. 242 `damaged_output` warnings, all for page files
    saved before `cell`, made again. This run: $60.52 (survey $2.51, extraction
    $35.67, page breaks $17.14, assembly $5.20 against $4.91 in the earlier
    run). Review list: 176 `heading_left_out`, 94 `text_dropped`, 17
    `artifacts`, 12 `no_matching_label`, 8 `page_number_differs` and 4
    `contents_unmatched`; no `images_dropped`, `chain_split`,
    `verdict_not_applied` or check failure. On the named pages only one entry:
    `text_dropped` for the "WEEK 10" side tab on PDF page 212, which the answer
    keeps as page furniture.
  - Pictures in table cells: 88 figure items on 26 pages carry a `cell`, and
    each is listed in its cell's `figures`. PDF page 8 (`pages/0007.json`): 7
    figures, one in each row's picture cell. PDF page 11 (`0010.json`): 11
    figures, one for each of the 11 picture cells; a figure takes all the images
    in its cell, such as the three number cards. PDF page 212 (`0211.json`): the
    row of five resource pictures is one figure in that row's single cell, which
    spans three columns. PDF page 10 places all 14 posters in their cells.
    `images_dropped` found no difference on any page.
  - PDF pages 10–11: two table units, `u-p0009-001` and `u-p0010-001`, both role
    `body`, neither an outline node, and no unit's `section_path` names either.
    This time extraction made "Kontrolelys • Checklist" and "Plakkate • Posters"
    the first two rows of page 10's table, with no heading item, and the verdict
    reads page 11's box, with its own header row and two columns against five,
    as a new table, so nothing is joined. All 256 verdicts are the model's and
    none continues. The joined-role fix is therefore not exercised on this PDF;
    page 11's manipulatives box no longer sits under the checklist heading, and
    no text is lost.
- **R38.** The user's CAPS Grade 3 rerun for `AC-111`, made the same way into
  `real-0.5.0b/extra/caps_english_hl_grade_3/` (run `20261203T141100Z-4dc7cae8`,
  14:11–14:25 UTC on 2026-12-03, `src` as at `d2435b8`). Read with the scratch
  scripts of R36, PDF pages 31 to 33, 89 and 90 rendered with PyMuPDF, and a
  throwaway test in `tests/pydelity/assembling/`, deleted after the run, which
  used `test_chains.py`'s helpers and the `assemble_pdf` fixture.
  - `completed`, no error. 25 `damaged_output` warnings: 4 page files and 21
    verdicts, made again. This run: $37.27 (survey $1.83, extraction $19.05,
    page breaks $10.81, assembly $5.58 against $5.31 in the earlier run). Review
    list: 719 `heading_left_out`, 6 `page_number_differs`, 4 `artifacts`, 4
    `box_forms_differ` and 1 `chain_split`. No picture sits in a table cell.
  - PDF pages 89–90: page extraction gives page 89 as headings, lists and a
    one-row table inside the shaded boxes, with no table across the break. The
    verdict links the ASSESSMENT box across the break and says no text goes on,
    which the pages bear out: page 89's last bullet is complete and page 90
    starts "Suggestions for Informal Assessment Activities". Nothing is joined,
    and no unit on pages 89–90 is an outline node, so `AC-108`'s fix is not
    exercised on this PDF either.
  - 23 pieces (13 `new_entry`, 5 `append_rows`, 3 `continue_text`, 2
    `merge_split_row`), 21 chains: 20 pass every check on the first attempt and
    20 units are joined, 4 of them tables, none with role `heading`. One table
    piece names a continuing cell.
  - The 21st chain, the overview table over PDF pages 28–35 (`u-p0027-002`, 8
    table items), fails `verdict_joins` after all 3 attempts and stays split
    (`chain_split`); nothing is left out. Its verdicts: PDF 31–32
    `merge_split_row` (the READING AND VIEWING row goes on in its Grade 1 cell,
    the label cell on page 32 empty), then PDF 32–33 `append_rows` with one
    continuing cell, `p0031-002` row 2 cell 0 to `p0032-003` row 2 cell 0 (the
    label goes on, printed "READING AND VIEWING (contd)" on page 33). The
    rendered pages bear both out. The last answer's failures: the merged row
    misses `p0030-003/r2/c0` and `p0031-002/r2/c0`, and the cell holding
    `p0031-002/r2/c0` also holds `p0030-003/r2/c0` but must hold cells only of
    `p0031-002` and `p0032-003`.
  - The throwaway test builds the same shape on three blank pages: a two-column
    table whose last row, a label and its text, is split at the first break
    (`merge_split_row`, the later label cell empty), and whose label goes on
    past the second (`append_rows`, one continuing cell from that empty cell).
    An answer with one label cell holding all three pages' label cells, spanning
    two rows, beside the merged text cell, fails `verdict_joins` with the two
    messages of the real run. An answer that puts the first page's label in a
    cell of its own and the other two in a spanning cell fails too: the merged
    row misses `p0001-001/r0/c0`. Both leave the chain split. See F-002.
  - Recheck, 2026-12-03: the same test with the first break's verdict also
    naming the label as a continuing cell (page 1's row 1 cell 0 to page 2's row
    0 cell 0) passes every check on the first attempt with the natural answer.
    The real verdict rightly names none there: the page-break prompt
    (`verifying/prompts.py`, "Cells that go on") lists a cell that goes on while
    the other cells of its rows end at the break, and at a split row they all go
    on; the model also sees only pages 31 and 32. `_split_cells` leaves out of
    the merged row only the cells that the piece's own continuing cells name, as
    the design's merged-row rule reads.
  - Recheck of the review list for major issues: the 719 `heading_left_out`
    entries give reasons, 698 of them "label inside a per-term requirement
    table", the outline keeps 62 nodes, and 1,475 of 1,495 units have a
    `section_path`. The outline's choices are the model's, as designed, and the
    twelfth rework does not touch them. No finding.
  - Reverse order, 2026-12-03, with another throwaway test, deleted after the
    run: a label that goes on at the first break (`append_rows`, one continuing
    cell into the middle page's single row) and whose row the second break
    splits (`merge_split_row`, the later label cell empty). The natural answer,
    one label cell holding all three pages' label cells beside the rows, fails
    `verdict_joins` the same two ways and the chain stays split.

Fifth assessment, 2026-12-03, at `c9d436b`, same machine and `.venv`. R39 to R48
supersede R26 to R30 for the current content. Scratch files are in
`$TMPDIR/fr5/`, outside the repository.

- **R39.** `node .standards/bin/check.mjs` at entry: "STANDARDS check passed."
  (exit 0). `git status --short` empty; `git rev-parse HEAD origin/tz6/step4`
  both `c9d436b`. `git diff --quiet d2435b8 c9d436b` over `pyproject.toml`,
  `uv.lock`, `.github`, `examples`, `README.md`, `scripts` and
  `docs/package.json`: exit 0.
- **R40.**
  `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q -p no:warnings`:
  420 passed, exit 0. `--doctest-modules src`: 52 passed, 1 skipped, exit 0.
  `ruff check`: pass. `ruff format --check scripts src tests`: 124 files
  formatted (run with no paths it also flags 17 code blocks in the installed
  framework skills' references under `.agents/`, outside the deliverable).
  `ty check scripts src tests` and `interrogate src` (100%): pass.
- **R41.** `git archive HEAD` into `$TMPDIR/fr5/ref`,
  `scripts/generate_reference_docs.py` there ("Wrote 16 reference pages"),
  Prettier 3.10.1 from prek's cache with the repository's settings, `diff -r`
  against the working tree: no difference apart from the untracked
  `reference/.claude` editor folder. In `docs/`: `pnpm run build` (37 pages,
  exit 0), `pnpm run check-links` ("Checked local links and fragments in 37 HTML
  pages.", exit 0). Outside the sandbox, which blocks prek's cache:
  `.venv/bin/prek run markdownlint-cli2 --all-files` passed. The tree stayed
  clean.
- **R42.** F-002's failure case on the real data: `$TMPDIR/fr5/caps.py`, run
  with `.venv/bin/python -I`, loads every page file and verdict of the
  2026-12-03 CAPS Grade 3 folder, applies the verdicts (`apply_verdict`,
  `merge_containers`, `find_chains`, `chain_context`), and calls `run_checks` on
  answers with no request. The chain is the eight tables `p0027-002` to
  `p0034-003` (PDF pages 28–35): `merge_split_row` at PDF 29–30 and 31–32, the
  one continuing cell `p0031-002/r2/c0` to `p0032-003/r2/c0` at PDF 32–33,
  `append_rows` elsewhere.
  - The saved last answer fails one rule: the cell holding `p0031-002/r2/c0`
    must hold `p0032-003/r2/c0` too, since the answer copies PDF 33's row whole.
    That is a model error the new rules rightly send back; R38's two other
    failures are gone.
  - The natural answer, the saved one with the READING AND VIEWING label one
    cell of `row_span` 2 holding `p0030-003/r2/c0`, `p0031-002/r2/c0` and
    `p0032-003/r2/c0`, and PDF 33's row given cell by cell without its label,
    passes every check with the label's separator `newline`, `space` or `null`.
  - Sent back: that label cell with `row_span` 1 (its rows must cover PDF 33's
    row); the label kept in the merged row for PDF 31–32 with PDF 33's in a cell
    of its own (the later cell missing); PDF 31's label alone in the merged row
    with the other two in a spanning cell below (the merged row misses
    `p0031-002/r2/c0`, and the reach rule).
- **R43.** Pre-fix control: `git archive 9c69cfa src` into `$TMPDIR/fr5/old`,
  checked to load that `validators.py` through `PYTHONPATH`; Tester's R01–R08
  (`test_chains.py`) all fail there, and pass at HEAD (R40). R01–R03 are the
  shape of R38's first throwaway test (a split row whose label goes on past the
  next break, the middle cell empty, with more text or a `repeat` cell join),
  R04 its reverse order, and R05 a label in two split rows in a row. Each
  asserts one joiner request, every check passed on the first attempt and the
  label one cell over all its pages.
- **R44.** `git diff 2008dee c9d436b` of `assembly.md`, `next_cycle_inputs.md`,
  `prompts.py` and `assembly-checks.md`, read against the code at `c9d436b`:
  - `assembly.md`: a label in a cut row is one cell whose rows include the
    merged row (`_split_tables`, `_merged_table_problems`' covered cells); its
    two parts in the cut row join by the later part's `cell_joins` entry
    (`ChainContext._cell_joins` leaves out of the split row's pairs only the
    cells the same piece's continuing cells name); after a split row whose
    verdict leaves out the reprinted label, `stands_on` gives none, no pair
    holds the next page's cell, and it joins by the separator. The check
    sentence's split label at a cut row is the implementation review's E1 and
    E2.
  - `next_cycle_inputs.md`: the decision bullet; Risks: `document.json`'s
    fingerprint (`_assembly_inputs`, `_document_fingerprint`) holds no code
    version, and a saved chain answer is checked again with `run_checks` and,
    when it fails, the chain stays split with no request (`assembly.py`, the
    loop over the planned chains' answer files), so the rerun must remove
    `assembly/`; the spanning-cell bullet against `_Continuing.anchor`; the
    2026-12-03 reruns against R35 to R38 (spend $49.55, $48.13, $60.52 and
    $37.27, 70 and 20 continuing cells, 88 pictures on 26 pages, 323
    `damaged_output` warnings); "19 to 107 points" (L13); "Loose ends". All
    match.
  - `prompts.py` and `assembly-checks.md` say what the design's decision 23,
    **Joining text** and **Checks** say; `PROMPT_VERSION` stays 1, as the design
    states. Added lines in `src`, `docs` and `scripts` hold no workflow IDs,
    dates or compatibility code.
- **R45.**
  `find pydelity-output -name run.json -newer src/pydelity/assembling/validators.py`:
  none. `real-0.5.0b/extra/caps_english_hl_grade_3/` is R38's run
  (`20261203T141100Z-4dc7cae8`), PDF `data/caps_english_hl_grade_3_fs.pdf`,
  default settings with pauses off.
- **R46.** The user's CAPS Grade 3 rerun for G-2 (its terminal output pasted in
  chat), run `20261203T163604Z-b3ca65c0`, 16:36–16:49 UTC on 2026-12-03, into
  the copy `real-0.5.0b/extra/caps_english_hl_grade_3_split_rows/`, HEAD
  `c9d436b` with a clean tree. It warned `other_pdf_in_folder` and made every
  step again: `data/caps_english_hl_grade_3_fs.pdf` was saved again at 14:42:17
  UTC that day, after R38's run, by macOS (producer "Quartz PDFContext,
  AppendMode 1.1"), so it now has 2,074,872 bytes and SHA-256 `58659515…`
  against R38's 2,007,018 bytes and `c939a3a9…`, with the same 142 pages.
  `_warn_other_pdf` compares SHA-256, and every fingerprint follows the PDF's
  and page files' bytes, so this is correct behavior. Spend $37.08 (survey
  $1.81, extraction $19.08, page breaks $11.08, assembly $5.11). The run ended
  `failed` with `AssemblyError`: the outline request used all 32,000 output
  tokens. No `document.json` was written; the chain and plain-version answers
  are saved in `assembly/`, with no outline answer.
- **R47.** The rerun's chains, read from `assembly/` and checked again with
  scratch `$TMPDIR/fr5/caps2.py` (R42's script, finding the chain by its first
  item), no request. 17 chains, each joined and passing every check on the first
  attempt. The overview chain (`p0027-002` to `p0034-003`, PDF pages 28–35) has
  R38's verdict pieces: `merge_split_row` at PDF 29–30 and 31–32, the continuing
  cell `p0031-002/r2/c0` to `p0032-003/r2/c0`. Its answer is one table: READING
  AND VIEWING is one cell, `row_span` 2, holding `p0030-002/r2/c0`,
  `p0031-002/r2/c0` and `p0032-003/r2/c0` (separator `newline`), beside the
  merged row of PDF 31–32, then PDF 33's row cell by cell without its label,
  then HANDWRITING and WRITING copied whole. F-002's fix is seen on a real
  model. PDF pages 89–90: the verdict links the box containers `p0088-c02` and
  `p0089-c01` and has no piece, as in R38, and no chain covers either page, so
  nothing joins and `AC-108`'s fix is again not exercised; page 89's top is now
  read as a table rather than headings.
- **R48.** Outline output tokens in every real run's `cost.jsonl` (`outliner`
  lines): CAPS Grade 3 (142 pages) 26,331 on 2026-12-02, 29,302 in R38 and
  32,000 (cut off) in R46; the Afrikaans guide (257 pages) 21,482 and 12,261;
  imnci (94 pages) 18,537; GPF reading (194 pages) 4,884 and 6,034; GPF math
  (183 pages) 2,455 and 2,267; every PDF of 16 pages or fewer under 1,900. The
  answer lists each heading unit as a node or in `heading_left_out` with a
  reason, so its size follows the number of heading units, about 780 on CAPS
  Grade 3 (R38: 62 nodes, 719 left out). Stopping with `AssemblyError`, keeping
  saved answers and naming `advanced.assembly.max_output_tokens` is what
  decision 17 and the scope state for used-up output tokens. The design's
  measured outline sizes (decision 22) come only from PDFs of 16 pages or fewer,
  and changing `max_output_tokens` asks every assembly answer again
  (`assembly.md`, `reruns.md`).

Sixth assessment, 2026-12-03, at `e3beee9`, same machine and `.venv`. R49 to R56
supersede R39 to R41 for the current content. Scratch files are in
`$TMPDIR/fr6/`, outside the repository.

- **R49.** `node .standards/bin/check.mjs` at entry: "STANDARDS check passed."
  (exit 0). `git status --short` empty; `git rev-parse HEAD origin/tz6/step4`
  both `e3beee9`. `git diff --quiet c9d436b e3beee9` over `pyproject.toml`,
  `uv.lock`, `.github`, `scripts`, `README.md` and `docs/package.json`: exit 0.
- **R50.**
  `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q -p no:warnings`:
  429 passed, exit 0. `--doctest-modules src`: 52 passed, 1 skipped, exit 0.
  `ruff check scripts src tests`: pass. `ruff format --check scripts src tests`:
  124 files formatted. `ty check scripts src tests` and `interrogate src`
  (100%): pass. The tree stayed clean.
- **R51.** `git archive HEAD` into `$TMPDIR/fr6/ref`,
  `scripts/generate_reference_docs.py` there ("Wrote 16 reference pages"),
  Prettier 3.10.1 from prek's cache, `diff -r` against the working tree: no
  difference apart from the untracked `reference/.claude` editor folder. In
  `docs/`: `pnpm run build` (37 pages, exit 0), `pnpm run check-links` ("Checked
  local links and fragments in 37 HTML pages.", exit 0). Outside the sandbox,
  which blocks prek's cache: `.venv/bin/prek run markdownlint-cli2 --all-files`
  passed.
- **R52.** The facts decision 26 rests on, read in the installed libraries and
  the `claude-api` skill (Anthropic's model table, cached 2026-11-03):
  - Claude Opus 5.5 gives 128K output tokens in one answer, at $4 and $20 per
    million input and output tokens, and the SDKs need streaming for a
    `max_tokens` that large. PydanticAI's `anthropic_max_output_tokens` holds
    128,000 for `claude-opus-5*` and 64,000 for Claude Opus, Sonnet and Haiku
    4.5, and `cap_max_tokens` lowers a larger `max_tokens` to it with no
    warning.
  - `anthropic`'s `_calculate_nonstreaming_timeout` expects an hour per 128,000
    output tokens and refuses a non-streamed request expected to take over 10
    minutes, as the design and `models-and-providers.md` say.
  - PydanticAI's `map_api_errors` wraps the Anthropic stream's iteration: an
    `error` event that arrives after the 200 status becomes a `ModelAPIError`
    with the error type's status, and a `httpx2` transport error part way
    becomes a connection error, also a `ModelAPIError`. So
    `LedgerModel.request_stream`'s `except ModelAPIError` sees a stream that
    breaks part way, as Developer's and Tester's evidence (V06, V07) shows.
- **R53.** DEV-022 read against decision 26: `AssemblyConfig` defaults 128,000
  and 3,600 with the docstrings the design gives; `run_agent` passes
  `_ignore_events` only when the step is assembly, so translation's requests go
  out unstreamed; `request_stream` holds the reserve, records the response once
  in a `finally` inside the stream's context, and gives `_provider_error`
  `answer_started` from whether the stream had opened; the example files hold
  the new values. Added lines hold no workflow IDs, dates, compatibility code,
  aliases or fallbacks; a config file that sets the old values keeps them, which
  is ordinary setting behavior. One edge, not material (L15): PydanticAI peeks
  the stream's first event while opening it (`_process_streamed_response`), so a
  connection that breaks after the response headers but before the first event
  fails with `stream` still unset, and the message says the request "still
  failed after" its retries though the SDK made none.
- **R54.** `git diff c9d436b e3beee9` of the guides, start page and generated
  page, read against the code at `e3beee9`:
  - `assembly.md`: 128,000 output tokens, thinking included; the same default
    with any model; a model that gives fewer is rejected by its provider or, for
    the Claude models PydanticAI knows, sent at its own maximum (R52); the
    estimate's maximum and the reserve follow the setting (`estimate_assembly`'s
    `longest`, Tester V09); streamed requests and what the timeout bounds.
  - `costs.md`: "at most" counts each step's `max_output_tokens`; the likely
    cost uses `min(longest, typical)`, so it changes only below the typical
    size; the reserve; an assembly request stopped after its answer started has
    a line (`request_stream`'s `finally`). `models-and-providers.md`: no retry
    once a streamed answer has started, the `ProviderError` sentence
    (`_provider_error`), the per-wait timeout and the SDK's hour, the advice for
    used-up output tokens. `configuration.md`'s table: `128000`, `3600`.
  - The estimate lines: with check retries at 2, each answer's maximum counts 3
    attempts of 96,000 more output tokens at $20 per million ($5.76) and 96,000
    plus 192,000 more input tokens of earlier answers at $4 per million
    ($1.152), so two answers (6 requests) add $13.824: $4.83 to $18.65. With the
    verifier (12 requests) each verifier adds $5.76, $1.152 for the answer it
    reads and $1.152 for its own earlier answers: $10.43 to $40.38. Both match
    `first-survey.md`, `costs.md` and `verifiers.md`.
  - A search of the README, guides, start pages and FAQ for `32000`, `32,000`,
    `900`, `4.83` and `10.43` finds only the other steps' settings.
- **R55.** `next_cycle_inputs.md` diff `c9d436b..e3beee9` read in full: the
  2026-12-03 decision bullet; Risks ($7.68 is 3 × 128,000 × $20 per million; 141
  breaks give $1,082.88 against $270.72 at 32,000; $4.83 to $18.65 as R54); the
  CAPS Grade 3 observations against R46 to R48 ($37.08, $1.81, $19.08, $11.08,
  $5.11, 17 chains, the outline tokens); "Loose ends"; the new entry under
  "Pushed to later steps", which the scope's non-goal leaves out. All match.
- **R56.**
  `find pydelity-output -name run.json -newer src/pydelity/config/schemas.py`:
  none. `real-0.5.0b/extra/caps_english_hl_grade_3_split_rows/` is R46's run
  (`20261203T163604Z-b3ca65c0`, `failed`, `AssemblyError` at the outline's
  32,000 tokens, `pause` off, `verify` off, no `overwrite`), with `assembly/`
  holding 34 answer files and no `document.json`.
  `data/caps_english_hl_grade_3_fs.pdf` has SHA-256 `586595152c73e2a5…`, as in
  that run, so a copy of the folder reuses its survey, page files and verdicts
  and asks every assembly answer again (`max_output_tokens` is among their
  inputs).

The user's CAPS Grade 3 run for G-2 and G-3, read 2026-12-03 at 13:52 local
time. HEAD still `e3beee9`; the only changes in the tree are this report and
`STATE.md`; `check` passed. Scratch: R47's `caps2.py`, run with
`.venv/bin/python -I`.

- **R57.** Run `20261203T184635Z-92ce2f5a`, 18:46:35–18:50:53 UTC, into
  `real-0.5.0b/extra/caps_english_hl_grade_3_128k/` (a copy of R46's folder),
  PDF SHA-256 `586595152c73e2a5…`, settings at their defaults with `pause` off
  (`advanced.assembly.max_output_tokens` 128,000, `request_timeout_seconds`
  3,600), the run newer than `5d31512`. `completed`, no error, no warning.
  Survey, 142 page files and 141 verdicts reused; assembly `completed`, 36
  requests, $5.139531. `cost.jsonl` holds 36 lines for the run, one per request:
  the outline 1 (32,344 output tokens, over the earlier 32,000 limit and a
  quarter of the new one; 396,023 input tokens, $2.63), 18 chain requests (at
  most 2,774 output tokens) and 17 plain-version batches (at most 2,357). No
  answer used up its output tokens and none timed out; the whole assembly step
  took 4 minutes 18 seconds. `document.json` was written, 1,680 units.
- **R58.** Answers in `document.json`: 17 chains, 17 plain-version batches and
  the outline, each passing every check, all on the first attempt except the
  overview chain (`u-p0027-002`), which passed on its second; the answer file
  keeps only the final checks, so the first attempt's failure is not recorded.
  `caps2.py` on the saved answer, with no request: the chain is `p0027-002` to
  `p0034-003` (PDF pages 28–35) with R47's verdict pieces, and the answer passes
  every check again. In `document.json` the unit is one `data_table`, `joined`,
  pages 27–34, 9 rows with 2 header rows: the title row, LISTENING AND SPEAKING
  (label over 2 rows), PDF page 29's grade row (an empty label, kept as
  printed), PHONICS (its repeated label left out, "(contd)" in `markers`),
  READING AND VIEWING as one cell with `row_span` 2 holding PDF pages 31, 32 and
  33's label cells, text "READING AND VIEWING" and "READING AND VIEWING (contd)"
  on two lines ("(contd)" in `markers`), beside the merged row of PDF pages
  31–32 and above PDF page 33's row without its label, then HANDWRITING and
  WRITING. Its `section_path_text` is SECTION 3, DAILY PROGRAMME: GRADE R, the
  last outline node before it; the next is 3.1 GRADE R on PDF page 36, and the
  table's own title is a cell, not a heading.
- **R59.** PDF pages 89–90: page 89 holds a 3-row table and the headings, text
  and lists of two shaded boxes; the ASSESSMENT box (`c-p0088-c02`) runs onto
  page 90, whose units sit in it. No unit is joined across the break, and no
  unit on either page is an outline node, so `AC-108`'s fix is again not
  exercised. Outline: 78 nodes and 843 heading units left out with a reason,
  together the document's 921 heading units, no unmatched entry; 1,663 of 1,680
  units have a `section_path`. Review list (`run.json`): 843 `heading_left_out`
  (770 "label inside a requirement table"), 6 `page_number_differs` (survey), 4
  `artifacts` (extraction); no `chain_split`.
- **R60.** The user's answer, 2026-12-03, to G-2: "Accept pages", for CAPS Grade
  3 PDF pages 28–35 and 89–90 in
  `real-0.5.0b/extra/caps_english_hl_grade_3_128k/` (R57 to R59), with the
  points listed under G-2. Before recording it, every input was compared again
  with the sixth assessment's identities: HEAD `e3beee9`, the scope, design,
  plan, verification, implementation review and documentation record, the
  guides, `CONTEXT.md`, `README.md`, `next_cycle_inputs.md` and the `src`,
  `tests`, `scripts`, `examples`, `.github` and docs trees are unchanged, and
  the working tree differs from HEAD only in this report and `STATE.md`.

## Findings

### F-001 — Five corrected or new doc statements are still false in some cases they cover

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `DOCUMENTER` `FailureType`:
`DOCUMENTATION`

- **Resolution (2026-12-02, at `c37fff1`):** Documenter's correction states (a)
  to (e) as the code has them: `verifiers.md` and `outputs.md` for `verified`,
  `costs.md` for translation's estimate and assembly's maximum, the README and
  `configuration.md` for the example files' `pdf`, and `command-line.md` for the
  failures before the output folder is ready. Each was rechecked against the
  code for every case its statement covers (R18), no other page repeats an old
  claim (R21), and the docs build, link check and markdownlint pass (R19, R20).
  The code is unchanged, so nothing else the finding touched moved. One wording
  point in (d) is recorded under L11; it misleads no reader about which runs
  write the files.

- **Reference:** `AC-101` (statements 7, 8, 11 and 12 of its list) and `AC-102`
  (assembly's estimate after the verdicts exist). Files at `bf33248`:
  `docs/src/content/docs/guides/verifiers.md` `9c117144fdaa`, `costs.md`
  `317898ee9ee4`, `command-line.md` `a91a5a804616`, `configuration.md`
  `fc0945e7f77e`, `README.md` `dfd259de65c8`. Code at `src` `55ba96452170`.
- **Failure cases:**
  - (a) `verifiers.md` says `assembly.verified` and `translation.verified` are
    "false whenever the verifier is off". Run with `--verify`, then run again
    with the same settings and no `--verify` (for example to translate):
    `plan_assembly` reuses `document.json` because its fingerprint matches and
    `saved.assembly.verified or not config.verify_assembly` holds
    (`assembling/assembly.py`, `plan_assembly`), so `assembly.verified` stays
    `true` with the verifier off. Translation does the same
    (`translating/translation.py`, the reuse test on `saved.verified`), and
    `_hold_translations` keeps an earlier translation record's `verified` when
    assembly runs again. What holds: `verified` is `true` only when the run that
    made the answers had the step's verifier on and it reviewed every answer
    used, and a later run that reuses them keeps the value.
  - (b) `costs.md` says that when assembly will make `document.json` again in
    the same run, translation's estimate counts every page's stored text. When
    assembly rebuilds `document.json` from saved answers with no request (for
    example after `document.json` is removed, or a setting that changes only the
    document), `run_assembly_step` calls `assemble_document` with `model=None`
    and makes no estimate, so translation's estimate is made later in
    `_ask_translation_model` from its plan of the new document: only the texts
    with no saved translation. What holds: it counts every page's stored text
    when the run's estimate is made before `document.json` is written
    (`aestimate`, an earlier step's estimate, or assembly's before its first
    request).
  - (c) The README and `configuration.md` say the example files hold every
    setting at its default plus a placeholder price. Both also set
    `pdf: document.pdf` (`examples/config.yaml` line 178, `config.json` line
    73), a required setting with no default (`Config.pdf`).
  - (d) `command-line.md` says that once the PDF is open a failed run still
    writes `run.json` and `report.html`, with the `--pages` error as the
    exception. A run whose output folder can't be created ends with an error and
    writes neither:
    `pydelity tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf --output-dir $TMPDIR/afile/out -y`,
    where `afile` is a file, printed `NotADirectoryError` and wrote no
    `run.json` (`_prepare_folder` runs before the step loop's error handling in
    `runner.py`).
  - (e) `costs.md` says that with page-break verification's verifier on,
    assembly's maximum also counts a decision at each break. That holds before
    the verdicts exist (`decision_request_sizes_before_verdicts`). Once they
    exist, `_planned_estimate` passes no possible decisions and
    `decision_request_sizes` counts only the breaks whose two judgments differ,
    so with every break's judgments agreeing the maximum counts no decision.
- **Impact:** `AC-101` asks for each listed behavior to be stated as the code
  has it in every case the statement covers, and `AC-102` for assembly's
  estimate after the verdicts exist; (a) to (e) leave both unmet. (a) is the
  common case of a verified folder run again without `--verify`, where a script
  following the guide would read `verified: true` as impossible. Nothing in the
  code is wrong.
- **Evidence:** R11; each case above read in the code at `bf33248`; (d) run
  here.
- **Reviewer's part:** (a), (b) and (c) follow this report's own first
  assessment. Its L4 said `verified` "is also false whenever the step's verifier
  is off" (the guide's earlier sentence, that `verified` says whether the
  verifier reviewed every answer used, was right apart from a run with no
  answers), said translation's estimate counts stored text "whenever assembly
  will rebuild `document.json` in that run", and said every key of the example
  files other than the price matches `Config`, missing `pdf`. `AC-101`'s wording
  and the guides followed those statements. The scope's bullets name the topics;
  stating the behavior as the code has it satisfies them, so no scope change is
  needed.
- **Smallest correction:** Documenter states (a) to (e) as the code has them in
  the pages named, the generated reference pages left as they are unless a
  docstring they render says otherwise.

### F-002 — Assembly's check rejects every answer for a split row whose label goes on past the next break

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Resolution (2026-12-03, at `c9d436b`):** the design (`9c69cfa`) lets a
  spanning cell hold the cells of a split row whose merged row lies within its
  rows, counts them as the merged row's, and makes the answer cell holding a
  kept later cell a spanning cell when its continuing cell stands on none.
  DEV-021 (`91d6d0c`) applies it in `verdict_joins` and the chain request, and
  Tester's R01–R08 (`ad4af74`) cover both orders and the answers that must still
  fail. Rechecked here against the original failure case: on the saved CAPS
  Grade 3 data the natural answer passes every check, while the wrong answers
  are sent back (R42); R01–R05 fail on the pre-fix code and pass now (R43); the
  full suite, reference pages and docs pass (R40, R41). The suggested
  correction's other route, letting a continuing cell stand on the split row's
  earlier cell, was rejected in the design with a reason that holds: a split
  row's verdict pairs no earlier cell with a later one. What remains is
  real-model evidence on CAPS Grade 3, which is `AC-111`'s and stays open as
  G-2, not part of this finding.

- **Reference:** the design's **Checks**, `verdict_joins` (the merged row's
  rules, and "Each spanning cell … holds cells of no other table"),
  `.standards/docs/specs/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4.md`
  at `d2435b8` (blob `a66d140c2c70`), as the code applies it in
  `src/pydelity/assembling/validators.py` `_page_cell_problems` (lines 754–816)
  and `_merged_row_problems`; `AC-107`.
- **Failure case:** a table row split at one break (`merge_split_row`) whose
  label cell, empty on the middle page, goes on past the next break
  (`append_rows` or `merge_split_row` with a continuing cell from that cell).
  The cell holding the middle page's label cell is a spanning cell. The merged
  row's rule looks only at cells outside spanning cells, yet needs both pages'
  label cells there, and the spanning cell may hold cells only of the tables of
  the piece whose continuing cell it carries, which leaves out the first page's
  label cell. No answer passes, so the whole chain stays split after its
  retries. On CAPS Grade 3 the 8-page overview table (PDF pages 28–35) stays 8
  table units with a `chain_split` issue (R38).
- **Impact:** `AC-107`'s joined table and one label cell over every page it
  covers can't be reached for this shape, and every other join in the same chain
  is lost with it. Nothing is left out of `document.json`, but a table that the
  verdicts join across 7 breaks comes out in 8 pieces, and each run spends its 3
  attempts on it. The earlier verdicts could not name a continuing cell, so this
  rule could not trip before the twelfth rework.
- **Evidence:** R38: the real chain's checks and verdicts, the rendered pages,
  and a throwaway test whose two answers, the natural one and the split label,
  both fail `verdict_joins`. The same answer passes on the first attempt when
  the split-row break's verdict also names the label as a continuing cell, which
  the page-break prompt rightly does not ask for. So the gap is how a continuing
  cell stands on cells across a split row: the design lets it stand on an
  earlier page's cell only through a `repeat` later cell of a continuing cell at
  the break before. The design states the rules the natural answer breaks, and
  the code follows it (`_split_cells`, `_page_cell_problems`), so the defect is
  in the design.
- **Smallest correction:** Architect states rules under which a label that a
  `merge_split_row` piece joins at one break and a continuing cell carries past
  a later break is one spanning cell over all its pages, and under which that
  answer passes on the first attempt, for example by letting such a continuing
  cell stand on the split row's earlier cell as it does through a `repeat`;
  Developer and Tester then follow, with tests of this shape in both orders: the
  reverse order, a continuing cell at one break and a split row at the next,
  fails the same way (R38). The user then reruns CAPS Grade 3's assembly for
  `AC-111`.

The sixth assessment finds **no material findings** in the thirteenth rework's
scope, design, code, tests, docs or `next_cycle_inputs.md` (R49 to R56). The
fifth assessment found **no material findings** in the F-002 correction's
design, code, tests, docs or `next_cycle_inputs.md`, and F-002 is resolved. The
fourth assessment found none in the twelfth rework's docs,
`next_cycle_inputs.md` or code-side evidence. The implementation review's four
findings, from
`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-001`
on, stay resolved.

## Questions, Limitations, and Later Dependencies

- **G-2 (`AC-111`): closed 2026-12-03; the user accepted the pages (R60).** The
  run completed (R57), so G-3 is closed and `AC-117` supported. For `AC-111`,
  the user accepts CAPS Grade 3 PDF pages 28–35 and 89–90 in
  `real-0.5.0b/extra/caps_english_hl_grade_3_128k/`, or raises issues. Points
  put to the user (R58, R59): the READING AND VIEWING cell keeps the reprinted
  label, "READING AND VIEWING" then "READING AND VIEWING (contd)" on a second
  line, with "(contd)" listed in `markers`, as the verdict names that cell as
  going on and not as a repeat, and as the 2026-12-01 runs did for the CAPS
  excerpt; PDF page 29's grade row stays a body row with an empty label, as
  printed; the outline puts the table under SECTION 3, DAILY PROGRAMME: GRADE R,
  the last heading before it, since its title is a table cell; the overview
  chain passed on its second attempt; PDF pages 89–90 join nothing, so
  `AC-108`'s fix rests on Tester W08. The user accepted the pages, so `AC-111`
  is supported and `Active Work.BlockedOn` is cleared.
- **G-2 and G-3, history (sixth assessment, before R57): waited on one user
  run.** The rework is in the code (R50, R52 to R54), but no real run uses it
  (R56). `AC-117` needs CAPS Grade 3 run through assembly with real Anthropic
  models and no setting changed but the pauses, completing with `document.json`
  and no assembly answer out of output tokens or past its timeout. `AC-111`
  needs that completed run for the user to accept CAPS Grade 3 PDF pages 28–35
  and 89–90. Required user action, which spends real money (about $5 to $8 for
  assembly, by the scope; R46's assembly cost $5.11 with no outline answer):
  copy `real-0.5.0b/extra/caps_english_hl_grade_3_split_rows/` to a new folder
  and run pydelity at `e3beee9` on `data/caps_english_hl_grade_3_fs.pdf` into
  the copy with pauses off (`-np -y`), as R46 was run. It reuses the survey,
  page files and verdicts and asks every assembly answer again (R56). Next
  check: the run's `run.json` (`completed`), `cost.jsonl` (each assembly
  answer's output tokens under 128,000, the outline's size, no timeout),
  `document.json` for PDF pages 28–35 (one table, READING AND VIEWING one cell
  from PDF page 31 to 33) and 89–90, the outline and the review list; then ask
  the user to accept those pages. `Active Work.BlockedOn` holds this request.
- **L15: a stream that breaks before its first event (not material).** A
  connection that breaks after the response headers and before the stream's
  first event fails while PydanticAI opens the stream, so the `ProviderError`
  says the request still failed after its retries, though the SDK made none
  (R53). Only the message's last sentence is off; the run stops, nothing is
  recorded wrongly and the next run asks again. Anthropic sends `message_start`
  first, so the window is small.
- **G-2, history (fifth assessment, after R46): waited on the thirteenth user
  rework (Q-1) and a completed run.** The user's rerun (R46, R47) shows the fix
  on a real model: CAPS Grade 3's overview chain joins PDF pages 28–35 into one
  table with READING AND VIEWING one cell from PDF page 31 to 33, on the first
  attempt, and PDF pages 89–90 join nothing, as in R38. The run stopped at the
  outline (Q-1), so no `document.json` or report document exists for the user to
  accept the pages from. Next check, once the rework's route returns here: a run
  of CAPS Grade 3 with the default settings at the reworked code completes; read
  its `document.json` for those pages, the outline and the review list, then ask
  the user to accept CAPS Grade 3 PDF pages 28–35 and 89–90.
- **Q-1: the outline ran out of output tokens on CAPS Grade 3 (resolved
  2026-12-03 by the user's decision: rework; the rework checked in the sixth
  assessment).** Of what this entry said the review would check: the new
  default's effect on the "at most" estimate, the reserve and the docs (R54),
  the request form and timeout (R52, R53) and the provider's output ceiling
  (R52) are supported; CAPS Grade 3 completing with the default settings is G-3.
  The user asked why the limit exists. The answer given: the Anthropic API needs
  `max_tokens` on every request, and pydelity prices each request's most
  possible cost from it for the `max_cost` guard and the "at most" estimate, but
  one 32,000 default for every assembly answer is a choice, too low for a long
  document's outline. The user chose to rework in this cycle: "it seems that we
  should have a higher assembly default so that long PDFs finish with default
  settings". Recorded as the thirteenth user rework in `Active Work.Request` and
  routed to Scoper (Progress and Conclusion). What this review will check when
  the route returns: CAPS Grade 3 completes with the default settings; the new
  default's effect on the "at most" estimate, the `max_cost` guard's held cost
  and the docs that state them; the request timeout or streaming a larger answer
  needs; and each provider's own output ceiling. The question as asked, kept as
  history: R46, R48. Not a finding: the contract has a run stop, with saved
  answers kept and the setting named, when an answer uses up its output tokens,
  and the run did that. But at the default 32,000, CAPS Grade 3's outline has
  now used 26,331, 29,302 and over 32,000 tokens in three runs, the Afrikaans
  guide's 21,482, and a PDF with more headings would always stop there. The
  design sized the outline only on short PDFs, and `next_cycle_inputs.md`
  records the 32,000 limit only for a dense page in extraction. Whether this
  cycle accepts that limit is the user's call: keep it, record it, and finish
  the CAPS Grade 3 copy (asking only the outline again, about $2.60, which may
  stop again, or with a higher `advanced.assembly.max_output_tokens` in a config
  file, which asks every assembly answer again, about $8), or ask for a rework
  so the outline fits long documents at the default settings.
  `Active Work.BlockedOn` held this question until the user answered.
- **G-2, history (fifth assessment, before R46): waited on the user's CAPS Grade
  3 rerun.** F-002 is fixed in code (R42, R43), but no real run shows it: the
  2026-12-03 folder still holds the split table (R45). Its `document.json` would
  be reused and its saved chain answer fails the new rules on a model error
  (R42), so a rerun must ask the chain again (R44). Required user action: copy
  `real-0.5.0b/extra/caps_english_hl_grade_3/`, remove `document.json` and
  `assembly/` from the copy, and run pydelity on
  `data/caps_english_hl_grade_3_fs.pdf` into it at `c9d436b` with the same
  default settings and pauses off. It reuses the survey, page files and verdicts
  and asks only assembly again ($5.58 on 2026-12-03). Then the user accepts CAPS
  Grade 3 PDF pages 28–35 and 89–90, or raises issues. Next check: read the
  copy's `document.json` for PDF pages 28–35 as one table with READING AND
  VIEWING one cell from PDF page 31 to 33, its review list, and PDF pages 89–90
  against R38. `Active Work.BlockedOn` holds this question. History below.
- **G-2, history (fourth assessment): waited on F-002's fix.** Until the reruns
  (R34), nothing showed on real models that GPF math PDF pages 21–23 and GPF
  reading's split rows such as PDF pages 19–20 keep their spanning labels, that
  Afrikaans PDF pages 10–11 and CAPS Grade 3 PDF pages 89–90 give table units
  and no outline node, and that Afrikaans PDF pages 8, 11 and 212 place their
  pictures in their cells. Consequence: the final-deliverable gate cannot pass.
  Required user action: rerun the four PDFs with real Anthropic models at
  `d2435b8` or later and accept those pages, or raise issues. A run on a copy of
  each `extra/` folder without `overwrite` makes again every page file with a
  figure and every verdict with a piece, but reuses the Afrikaans page files for
  PDF pages 8, 11 and 212, which hold no figure, so those pictures would stay
  missing unless those three page files are removed or the run uses `overwrite`.
  The earlier runs spent about $190 on the four PDFs together. The user chose on
  2026-12-02 to rerun all four with `overwrite`, as the earlier runs were made
  (default settings, pause off), so every step is made again. Next check: read
  the new folders' page files, verdicts and `document.json` on the named pages,
  as R22 did. Progress: GPF math rerun read (R35); its named pages show the fix.
  The user accepted GPF math PDF pages 21–23 on 2026-12-03, the empty row at PDF
  page 22 as it is. GPF reading rerun read (R36); its named pages show the fix,
  and the user accepted them as they are on 2026-12-03. Afrikaans rerun read
  (R37): its pictures sit in their cells, and PDF pages 10–11 give table units
  and no outline node, though no join happened there, so only CAPS Grade 3 PDF
  pages 89–90 can still show the joined-role fix. The user accepted the
  Afrikaans pages as they are on 2026-12-03, page 11's box apart from the
  checklist included. CAPS Grade 3 rerun read (R38): PDF pages 89–90 join
  nothing and give no outline node, so no real run exercises `AC-108`'s fix,
  which rests on the tests (Tester W08); and the overview table at PDF pages
  28–35 stays split because of F-002. `Active Work.BlockedOn` is cleared while
  F-002 is routed to Architect. Next check, when the final review resumes: read
  CAPS Grade 3's assembly rerun on the fixed code, with PDF pages 28–35 joined
  into one table and the READING AND VIEWING label one cell from PDF page 31 to
  33, then ask the user to accept CAPS Grade 3 PDF pages 28–35 and 89–90.
- **G-1, `AC-075` to `AC-077`: closed 2026-12-02.** The user accepted all three
  sets of 2026-12-02 runs on the current code (`real-0.5.0b/default/`, `verify/`
  and `translate/`) and raised no issue. The four points put to the user were
  accepted as they are: the W-9 instructions' lead-in and list of conditions
  split differently from 2026-12-01 (condition 1 joined to the lead-in,
  conditions 2 to 4 in their own list, no "1." marker either time); the CAPS
  plain versions keep "/f/" in every run, and in the `verify/` run only drop
  bullets; no break's judgments differed, so `AC-076`'s decision at such a break
  was not exercised on real models; the plain versions of translations never
  differ from the translations. The user's earlier call on the CAPS plain
  versions and on the Arabic PDF as the two-column right-to-left kind is part of
  this acceptance. History: the 2026-12-01 runs (R9) drew three issues instead
  of acceptance, L4, L6 and L7, which the eleventh rework fixed (rows `AC-098`
  to `AC-102`); the runs were then made again on the fixed code and checked (R22
  to R24). `Active Work.BlockedOn` was cleared with this answer.
- **L2: release.** Pull request 30 is closed, so the work reaches `main` through
  a new pull request after sign-off and the STANDARDS reset or uninstallation.
  Its squash title must be a non-breaking `feat:` commit for release-please to
  propose 0.5.0 (`next_cycle_inputs.md` "Loose ends" says so). Not material: the
  scope limits in-cycle evidence to release readiness.
- **L3: outputs of a stopped step.** A run stopped at the cost question before
  assembly lists `assembly/` and `document.json` as that step's outputs though
  neither was written. Repeats 0.4.0's recorded behavior, writes no wrong file,
  and is recorded in `next_cycle_inputs.md`. Not material under the review bar.
- **L4: guide statements true only in some cases (resolved).** The twelve
  statements the first assessment listed, raised by the user on 2026-12-01 and
  scoped as `AC-101`. Eight held at `bf33248` (R11); the other four held after
  F-001's correction (R18).
- **L5: upload expiry range (code, non-material, unchanged).** `_expiry_problem`
  in `config/loading.py` checks `advanced.uploads.expiry_hours` against the
  survey's provider only, while assembly's outline also uploads the PDF. With
  the survey on Anthropic, assembly on OpenAI and an expiry above OpenAI's 720
  hours, the outline request falls back to sending the PDF inline with an
  `upload_fallback` warning, and the run goes on. Needs mixed providers and a
  non-default expiry.
- **L6: a figure description's language (resolved).** The page file's `Figure`
  now holds `description_language`, `_figure` gives the description that
  language and the printed text the item's, and translation compares each text's
  own language (decision 21; Tester E4 with its control). On real models the IRS
  logo's Arabic and Chinese descriptions now come back in English (R24).
- **L12: the translation summary's "reused" (not material).** The run summary
  counts as "reused" both texts with a saved translation and repeats of a text
  sent once in the same run, so a first translation of CAPS reports "17 reused".
  `translation.md` says each text and language is sent once; no doc says what
  the summary's "reused" counts. No output or cost is affected.
- **L7: assembly's estimate (resolved).** The expected cost uses measured answer
  sizes, 3,000 tokens a PDF page for the outline, and a quarter of each possible
  chain before the verdicts exist; the maximum is unchanged (R13, `AC-100`). A
  PDF where most breaks carry content still spends more than expected before its
  verdicts exist, as the design's risks and `next_cycle_inputs.md` say.
- **L8: markdownlint on the documentation record (resolved).** The two duplicate
  headings R14 found now differ, and markdownlint passes on every file (R20).
- **L9: CI on the current source.** No CI run covers the source since `b50aa19`;
  Linux and Windows rest on CI run `46762502380`, as the implementation review's
  `AC-066` limitation explains. The next pull request's CI runs all three
  systems.
- **L10: record consistency (non-material).** The scope's assumptions give 32
  breaks for the 2026-12-01 default runs, carried over from this report's first
  assessment; there were 29 (R9). They also say no page file made before is
  reused, while decision 21 reuses a page file with no figure, which holds
  nothing the new rule asks for. Translation's expected cost dropped with the
  shared `TYPICAL_PLAIN_OUTPUT_TOKENS` although the scope leaves a closer
  translation estimate out; the user chose this on 2026-12-02 (plan, DEV-015),
  and `next_cycle_inputs.md` and the guides describe it. None changes an
  acceptance condition, the code or the delivered docs.
- **L11: smaller doc mismatches outside `AC-101`'s statements (not material
  under the review bar; each rechecked in the code).** None makes an output
  wrong, loses money or fails a run. In `assembly.md`, "A chain stays split"
  when its checks still fail leaves out a verifier correction that passes every
  check and is used; "every reference names one of the chain's items" leaves out
  a cell naming an offered figure; a `null` cell join with one empty side keeps
  the other side's leading whitespace, and one with text on both sides joins
  with the separator or a space. In `outputs.md`, a one-page PDF lists
  `page_breaks` as `skipped`; a `mismatched_boxes` "both tables" issue names
  only the earlier item; after assembly keeps earlier translations, the
  `translation` record's `inputs` and `fingerprint` are `null` and `answers`
  empty. In `costs.md`, a saved outline answer is counted while a chain or
  decision is still to be asked. In `page-extraction.md`, a choice field whose
  only text is its options passes the `languages` check with no language. In
  `faq.md`, "text already in that language" means text whose language tag names
  it, as `translation.md` says. `first-survey.md` says when a run with
  `--translate-to` stops without repeating that this needs the pause, which the
  page's walkthrough assumes. A run whose `report.html` fails to write logs an
  error and leaves it out. An output folder that can't be created ends with a
  Python traceback (exit 1) rather than a pydelity error; this is 0.4.0's code
  (`_prepare_folder`), outside this cycle's changes, and `command-line.md` now
  says so. In that paragraph, "Two failures come before that" counts only the
  failures between the PDF opening and the folder being ready; an invalid
  setting or a PDF that can't be opened (exit `2` in the table just above) also
  comes first and writes neither file. The paragraph's first sentence already
  limits the files to runs past that point, so no reader is told a wrong
  outcome. The exit-code table's row for `1` does not name the folder case,
  which the paragraph under it does (documentation record's note).
- **L13: two small record points (not material).** The design's context and
  `next_cycle_inputs.md` (Risks and the extra runs) say the Afrikaans guide's
  pictures are "19 to 145 points on their shorter side". The shorter sides run
  to 107.1 points; 144.5 is the largest longer side (R32). The lower bound,
  which the 18-point rule rests on, is right, so no reader is misled about which
  pictures the hint counts. Separately, `page-extraction.md` says a picture in a
  table cell comes after its table in reading order; the prompt asks for that
  and no check enforces it, and assembly places such a picture by its `cell`
  wherever it sits, so nothing in `document.json` depends on it.
- **L14: a continuing cell's join in `assembly.md` (not material).** The guide's
  paragraph on cells that go on says their text "joins as the verdict says". For
  a continuing cell that stands on no cell, the later text joins by the answer's
  separator instead (`stands_on`, `_cell_joins`), as before DEV-021
  (documentation record's note). The new paragraph states this case where it
  arises, after a split row whose verdict leaves out the reprinted label, and no
  other way of leaving out a continuing cell's earlier cell is described or
  likely. Nothing is lost either way. Separately, the design's context still
  gives the Afrikaans pictures' shorter sides as up to 145 points (L13);
  `next_cycle_inputs.md` now says 107.
- **The twelfth rework's limits.** The implementation review's limitations (a
  label split into two cells at a middle page or at a split row (its E1 and E2),
  `joins` skipping a table item with no rows, clipped images in
  `images_dropped`, a placed `artifact` figure, a placed figure in a list entry)
  are stated in the guides where a user needs them and in `next_cycle_inputs.md`
  Risks (R31, R32).
- The implementation review's other limitations (list-entry boundaries in chain
  answers, references with leading zeros, saved answers after the reworks, the
  pause before translation after a later verifier correction, the simplifier
  cost on text already in the target language, OpenAI coverage of the arbiter
  and verifiers) still apply. `next_cycle_inputs.md` records each.
- Earlier later dependencies: `AC-068`, `AC-070` to `AC-074`, `AC-101`,
  `AC-102`, `AC-110` and `AC-116`'s guides resolved by Documenter (rows above).
  `AC-111` is G-2 and `AC-117` G-3. `AC-069`'s release follows sign-off and
  merge.

## Progress and Conclusion

- **Sixth assessment (current, 2026-12-03, at `e3beee9`).** Done: every input
  compared with the fifth assessment's and the range `c9d436b..e3beee9` read
  (Assessed Inputs, R49); suite, doctests, lint, reference pages, docs build,
  links and markdownlint pass (R50, R51); decision 26's facts checked in the
  installed libraries and the `claude-api` skill (R52); DEV-022 read against the
  design (R53); the guides, estimate lines and `next_cycle_inputs.md` read
  against the code and records (R54, R55). No material finding. `AC-114` to
  `AC-116` are supported; L15 is a non-material message edge.
- Gate then: did not pass. `AC-117` had no evidence (G-3) and `AC-111` kept its
  gap (G-2); both waited on one real CAPS Grade 3 run at `e3beee9`, the user's
  (R56). `Active Work.BlockedOn` was set to that request before asking.
- The user's run, read 2026-12-03 (R57 to R59): it completed with the default
  settings; the outline took 32,344 output tokens and passed on its first
  attempt; every chain joined, the overview table over PDF pages 28–35 with
  READING AND VIEWING one cell from PDF page 31 to 33. `AC-117` is supported and
  G-3 closed. No material finding.
- The user accepted CAPS Grade 3 PDF pages 28–35 and 89–90 on 2026-12-03 (R60),
  after the inputs were compared again and found unchanged. G-2 is closed and
  `AC-111` supported.
- Gate: passes. Every current acceptance condition, `AC-001` to `AC-117`, has
  sufficient current evidence; F-001 and F-002 are resolved; no gap, later
  dependency, blocking question or obligation of this state remains. L1 to L15
  are non-material and stay recorded. Status `COMPLETE`; `BlockedOn` cleared.
- Handoff: this review is frame 1's `RerunThrough`, so frame 1 is popped,
  recovery ends, and the cycle returns to `SYNCHRONIZING` with `RESUME`.
- Summary: the higher limit is in place and correct. Assembly's answers may now
  use 128,000 output tokens, the most the default model gives, its requests
  stream, and the docs, estimates and notes match the code. CAPS Grade 3
  finishes with the default settings, its outline needing 32,344 tokens, and you
  accepted its pages 28–35 and 89–90. Nothing is wrong and nothing is waiting.
  Synchronization is next.

Fifth assessment (history):

- **Fifth assessment (history, 2026-12-03, at `c9d436b`).** Done: every input
  compared with the fourth assessment's and the range `2008dee..c9d436b` read
  (Assessed Inputs, R39); suite, doctests, lint, reference pages, docs build,
  links and markdownlint pass (R40, R41); F-002 rechecked against its original
  failure case on the CAPS Grade 3 data (R42) and against the pre-fix code
  (R43), and resolved; the guide, `next_cycle_inputs.md`, prompt and generated
  page read against the code (R44). No material finding. `AC-107` is supported.
- The user's rerun, read 2026-12-03 (R46 to R48): the PDF file had been saved
  again by macOS, so every step was made again ($37.08). The overview chain
  joined as F-002's fix intends, on the first attempt, but the outline used all
  32,000 output tokens and the run stopped before writing `document.json`.
- Gate: does not pass. `AC-111` keeps a material gap (G-2): no completed run
  holds CAPS Grade 3's joined table for the user to accept. Status `BLOCKED`.
- Q-1 answered 2026-12-03: the user chose a rework, a higher assembly default so
  that long PDFs finish with the default settings. Routed as **Rework an active
  cycle**: `Active Work.Request` gains the thirteenth user rework,
  `Active Work.BlockedOn` is cleared, and a `USER_REWORK` handoff
  (`FailureType: SCOPING`) moves the cycle to `SCOPING`, pushing recovery frame
  2 (`From` and `ResumeAt` `REVIEWING_FINAL`, `RerunThrough: NONE`) on top of
  frame 1, which stays. Scoper settles the acceptance, then plans the reruns.
- Next action, when frame 2 returns here: recheck every input against this
  assessment's identities, then check what Q-1 lists and G-2's next check; ask
  the user to accept CAPS Grade 3 PDF pages 28–35 and 89–90; on a pass, mark
  `COMPLETE`, pop frame 1 and hand off `RESUME` to `SYNCHRONIZING`.
- Summary: the fix for the split-row label is right, and a real run shows it:
  CAPS Grade 3's 8-page overview table joins into one table with READING AND
  VIEWING as one cell from PDF page 31 to 33. The run still stopped, because the
  outline needed more than its 32,000-token limit. You asked for a higher
  assembly default so long PDFs finish with the default settings; that rework
  now goes to Scoper, and this review resumes after it.

Fourth assessment (history):

- **Fourth assessment (history, 2026-12-02, at `d2435b8`).** Done: every input
  identified (Assessed Inputs); code and tests unchanged since the
  implementation review's `8030c1d`, suite, doctests and lint pass (R27);
  reference pages regenerate identically (R28); docs build, links and
  markdownlint pass (R29, R30); the twelfth rework's guide changes read against
  the code (R31) and `next_cycle_inputs.md` against the records and the PDFs
  (R32); the estimate lines checked (R33). No material finding.
- The user's four reruns, read 2026-12-03 (R35 to R38): GPF math, GPF reading
  and the Afrikaans guide show their fixes and the user accepted them. CAPS
  Grade 3's rerun shows F-002 (P1, `ARCHITECTURE`, owner Architect): assembly's
  check rejects every answer for a split row whose label goes on past the next
  break, so its 8-page overview table stays split. `AC-107` has a finding and
  `AC-111` a gap (G-2), so the gate does not pass. Status `BLOCKED`.
- Routing: F-002 goes to `ARCHITECTING` as a `FAILURE` handoff, pushing recovery
  frame 2 (`ResumeAt` `REVIEWING_FINAL`) on top of frame 1, which stays.
  `Active Work.BlockedOn` is cleared: the reruns it asked for are done, and the
  rest of G-2 waits on the fix.
- Next action, when the final review resumes: check which inputs changed and
  re-establish the evidence they touch, reassess F-002 against the corrected
  design, code and tests, read CAPS Grade 3's assembly rerun on the fixed code
  and ask the user to accept CAPS Grade 3 PDF pages 28–35 and 89–90. On a pass,
  pop frame 1 and hand off `RESUME` to `SYNCHRONIZING`.
- Summary: three of the four reruns show the fixes and are accepted. CAPS Grade
  3 turned up a new defect: a table row split at one page break whose label
  carries on past the next can never pass assembly's check, so the whole table
  stays in pieces. Architect fixes the rule, then Developer and Tester, and CAPS
  Grade 3's assembly is rerun.

Third assessment (history):

- Done this assessment (third, at `c37fff1`): every input compared with the
  second assessment's identities, and only the six corrected pages, the
  documentation record and `STATE.md` changed (R21); F-001 (a) to (e) rechecked
  against the code and resolved (R18); docs build, links, markdownlint and
  formatting rerun (R19, R20). Code-side evidence (R10, R12, R13, R16) is kept,
  since no code, test, dependency, generator or generated page changed.
- Every current AC from `AC-001` to `AC-102` other than `AC-075` to `AC-077` is
  supported with current evidence, and no finding is open.
- Later the same day: the user's `default/` and `verify/` runs on the current
  code were checked (R22, R23). Nothing in them is a defect; their acceptance is
  the user's. `AC-100` gains a second measurement: assembly's expected $1.905
  against $1.530 spent.
- Then the translation runs were checked (R24). Nothing in them is a defect, and
  L6 is confirmed on real models.
- Closing, after the user accepted all three sets of runs: every input matches
  the assessed identities (R25), G-1 is closed, and `AC-075` to `AC-077` are
  supported. Every current AC from `AC-001` to `AC-102` is supported with
  current evidence. No finding is open, no material gap remains, and no
  obligation or recovery frame is active.
- Status then `COMPLETE`: the final-deliverable gate passed.
  `Active Work.BlockedOn` was cleared and the work handed off `FORWARD` to
  `SYNCHRONIZING`; `node .standards/bin/check.mjs` passed after the handoff was
  written. The twelfth user rework reopened this report.
- Remaining limitations (L2, L3, L5, L9 to L12 and the implementation review's)
  are recorded above; none is material under the review bar. L12 is new in this
  review and not yet in `next_cycle_inputs.md`.
- Summary: the review passes. F-001's five doc statements are fixed, and you
  accepted the default, verifier and translation runs as they are, the four
  points included. Next is Synchronizer.
