<!-- STANDARDS
Artifact: REVIEW
Cycle: step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4`
`ReviewKind`: `FINAL_DELIVERABLE` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Handoff `RESUME` from `DOCUMENTING`: recovery frame 1 (owner
  Documenter, for F-001, `ResumeAt: REVIEWING_FINAL`, `RerunThrough: NONE`) was
  popped with no rerun. Recovery and outstanding obligations are inactive.
  `BaselineReconciliation` and `PendingVerificationCadence` are `NONE`. `check`
  passed at entry (R17).
- **Third assessment (current, 2026-12-02, re-review of F-001).** HEAD `c37fff1`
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
(third re-review, at `b459d04`) and its Tester references. "Reused" means the
row's evidence rests on code and tests unchanged since `b459d04`, with the full
suite passing again here (R10), which still holds at `c37fff1` (R21). Guides
were read against the code for each row's behavior (R5 at `18ed378`; R11 for the
pages the eleventh rework changed; R18 for F-001's correction).

| Obligation                                                                             | Assessed evidence                                                                                                                                                                                                                                                                                           | Current disposition                                                                                                     |
| -------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| AC-001, AC-002, AC-003, AC-004, AC-005, AC-006, AC-007, AC-008, AC-009, AC-010         | Implementation review rows; R10; guides `assembly.md`, `first-survey.md`, `python.md`, `configuration.md`, `models-and-providers.md` (R5, R11)                                                                                                                                                              | Supported. Reused.                                                                                                      |
| AC-011, AC-012, AC-013, AC-014, AC-015, AC-078, AC-079                                 | Implementation review rows; R10; `outputs.md`, `assembly.md`, reference `document-json.md` (R5, R11, R12)                                                                                                                                                                                                   | Supported. Reused.                                                                                                      |
| AC-017, AC-018, AC-019                                                                 | Implementation review rows; R10; R6, R15 (no process words or compatibility code in the added lines)                                                                                                                                                                                                        | Supported. Reused.                                                                                                      |
| AC-020, AC-021, AC-022, AC-024, AC-025, AC-026, AC-027, AC-080, AC-095                 | Implementation review rows (`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-001` and `#F-002` resolved); R10; `assembly.md` joins and repeats, reference `assembly-checks.md` (R11, R12)                                                        | Supported. Reused.                                                                                                      |
| AC-028, AC-030, AC-031, AC-081, AC-082, AC-097                                         | Implementation review rows; R10; `assembly.md` "The outline" (R11)                                                                                                                                                                                                                                          | Supported. Reused.                                                                                                      |
| AC-087, AC-089, AC-092, AC-096                                                         | Implementation review rows (AC-096 includes the new prompt sentences); R10; `assembly.md`, `command-line.md`, `reruns.md` (R5, R11)                                                                                                                                                                         | Supported. Reused.                                                                                                      |
| AC-039, AC-040, AC-041, AC-042, AC-043, AC-044, AC-085, AC-091, AC-093                 | Implementation review rows; R10; `translation.md` (R11)                                                                                                                                                                                                                                                     | Supported. Reused. AC-039 now holds per text, a figure's description included.                                          |
| AC-045, AC-046, AC-047, AC-048                                                         | Implementation review rows; R10; `verifiers.md` (R11)                                                                                                                                                                                                                                                       | Supported. Reused.                                                                                                      |
| AC-049, AC-050, AC-051, AC-052, AC-053, AC-054, AC-056, AC-057, AC-058, AC-059, AC-094 | Implementation review rows; R10; R13 (estimate); `costs.md`, `reruns.md`, `outputs.md` (R11)                                                                                                                                                                                                                | Supported. Reused.                                                                                                      |
| AC-064                                                                                 | Implementation review row; R10 (369 passed)                                                                                                                                                                                                                                                                 | Supported. Reused.                                                                                                      |
| AC-065, AC-066                                                                         | CI on pull request 30 at `b50aa19` (R4); implementation review's `AC-066` limitation; R10, R12, R14 locally                                                                                                                                                                                                 | Supported. No CI run covers the source since `b50aa19`; see L9.                                                         |
| AC-067                                                                                 | Implementation review row (Tester EE 14)                                                                                                                                                                                                                                                                    | Supported. Reused.                                                                                                      |
| AC-068                                                                                 | README intro and bullets, `pyproject.toml` description (R5; unchanged since)                                                                                                                                                                                                                                | Supported.                                                                                                              |
| AC-069                                                                                 | Manifest `0.4.0`; release-please files, `CHANGELOG.md`, `uv.lock` and `.github/` unchanged from `main` (R16)                                                                                                                                                                                                | Supported for release readiness, as the scope limits in-cycle evidence. The release follows sign-off and merge. See L2. |
| AC-070                                                                                 | Guides and start pages (R5, R11, R18); docs build and link check (R19)                                                                                                                                                                                                                                      | Supported.                                                                                                              |
| AC-071                                                                                 | Reference pages regenerated from `HEAD` match the committed pages (R12); guides link to them (R14)                                                                                                                                                                                                          | Supported.                                                                                                              |
| AC-072                                                                                 | README and docs commands and examples (R5, R11); the changed estimate lines are pydelity's output on the stand-in (documentation record C9)                                                                                                                                                                 | Supported.                                                                                                              |
| AC-073                                                                                 | `next_cycle_inputs.md` 0.4.0 entry (unchanged since the first assessment, which read it against `c8b8701`)                                                                                                                                                                                                  | Supported.                                                                                                              |
| AC-074                                                                                 | `next_cycle_inputs.md` diff `18ed378..bf33248` read in full against the scope, design, code and R9 (R16)                                                                                                                                                                                                    | Supported.                                                                                                              |
| AC-098                                                                                 | Implementation review row (Tester E2, E3, E4, EE 15); R10; `page-extraction.md`, reference `page-json.md` (R11, R12)                                                                                                                                                                                        | Supported. Confirmed on real models (R22); the user accepted the runs (G-1).                                            |
| AC-099                                                                                 | Implementation review row (Tester E4, EE 15); R10; `translation.md` (R11)                                                                                                                                                                                                                                   | Supported. Confirmed on real models (R24); the user accepted the runs (G-1).                                            |
| AC-100                                                                                 | R13: assembly's expected cost on copies of the six 2026-12-01 default folders, $1.904975 before page files exist (HEAD) and $1.431096 with page files and verdicts (`e46a527`, whose estimate code equals HEAD's), both within $0.78–$2.33 of $1.545433 spent; implementation review row (Tester EE 16, E1) | Supported. R23 repeats it on the 2026-12-02 runs.                                                                       |
| AC-101                                                                                 | R11: each of the twelve statements L4 listed, read against the code; R18: statements 7, 8, 11 and 12 as corrected                                                                                                                                                                                           | Supported. F-001 (a) to (d) resolved. All twelve statements hold.                                                       |
| AC-102                                                                                 | `page-extraction.md`, `assembly.md`, `translation.md`, `costs.md` (R11, R18); reference `page-json.md`, `document-json.md`, `cost-jsonl.md` (R12)                                                                                                                                                           | Supported. F-001 (e) resolved.                                                                                          |
| AC-075                                                                                 | 2026-12-02 `default/` runs on the current code (R22, R23)                                                                                                                                                                                                                                                   | Supported. The user accepted the runs on 2026-12-02 (G-1).                                                              |
| AC-076                                                                                 | 2026-12-02 `verify/` runs on the current code (R22, R23)                                                                                                                                                                                                                                                    | Supported. The user accepted the runs on 2026-12-02 (G-1).                                                              |
| AC-077                                                                                 | 2026-12-02 `translate/` runs on the current code (R24)                                                                                                                                                                                                                                                      | Supported. The user accepted the runs on 2026-12-02 (G-1).                                                              |

## Checks and Results

R0 to R9 are from the first assessment at `18ed378`, on 2026-12-01; R10 to R16
are the second assessment's, at `bf33248` on 2026-12-02; R17 to R21 are this
assessment's, at `c37fff1` on 2026-12-02. All from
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

No open findings. The implementation review's
`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-001`
and `#F-002` stay resolved.

## Questions, Limitations, and Later Dependencies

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
- The implementation review's other limitations (list-entry boundaries in chain
  answers, references with leading zeros, saved answers after the reworks, the
  pause before translation after a later verifier correction, the simplifier
  cost on text already in the target language, OpenAI coverage of the arbiter
  and verifiers) still apply. `next_cycle_inputs.md` records each.
- Earlier later dependencies: `AC-068`, `AC-070` to `AC-074`, `AC-101` and
  `AC-102` resolved by Documenter (rows above). `AC-069`'s release follows
  sign-off and merge.

## Progress and Conclusion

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
- Status `COMPLETE`: the final-deliverable gate passes. `Active Work.BlockedOn`
  is cleared and the work hands off `FORWARD` to `SYNCHRONIZING`;
  `node .standards/bin/check.mjs` passed after the handoff was written.
- Remaining limitations (L2, L3, L5, L9 to L12 and the implementation review's)
  are recorded above; none is material under the review bar. L12 is new in this
  review and not yet in `next_cycle_inputs.md`.
- Summary: the review passes. F-001's five doc statements are fixed, and you
  accepted the default, verifier and translation runs as they are, the four
  points included. Next is Synchronizer.
