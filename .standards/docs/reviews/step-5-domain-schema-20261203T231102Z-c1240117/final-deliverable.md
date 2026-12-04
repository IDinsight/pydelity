<!-- STANDARDS
Artifact: REVIEW
Cycle: step-5-domain-schema-20261203T231102Z-c1240117
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `step-5-domain-schema-20261203T231102Z-c1240117` `ReviewKind`:
`FINAL_DELIVERABLE` `Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

- Entry for this pass: `REVIEWING_FINAL`, cycle mode `STANDARD`, completion
  policy `FULL_DELIVERABLE`, project mode `BROWNFIELD`. `Handoff.Kind: RESUME`
  from `DOCUMENTING`: recovery frame 1 (this report's F-003, `ARCHITECTURE`,
  `ResumeAt` `REVIEWING_FINAL`, `RerunThrough` `DOCUMENTING`) passed its rerun
  boundary and was popped. Recovery inactive, no outstanding obligations,
  `BlockedOn: NONE` at entry, `BaselineReconciliation` and
  `PendingVerificationCadence` `NONE`. `node .standards/bin/check.mjs` passed at
  entry.
- HEAD `6523399` (= `origin/tz6/step5`), clean tree. Baseline `ef8fe81` (the
  STANDARDS install on `478c814`, `v0.5.1`). The last pass assessed `0893e63`.
  Since then: `52bafb4` (this report), `5e56902` (design; it also reformatted
  this report, whitespace only, R11), `087c63b` (`_EDITED_WAYS_ON` in
  `src/pydelity/proposing/domain_schema.py`, the plan), `ddccf51` (tests, the
  verification report), `74860a2` (the implementation review rerun) and
  `6523399` (`README.md`, nine docs pages, the documentation record,
  `STATE.md`).
- Input identities, SHA-256 (first 16 hex digits): scope `438834fa9c1a54a5`
  (unchanged, so the current AC set is unchanged), design `88dae51d5ce76475`,
  plan `b59317cfef4678af`, verification `4e00bbeb3a1b23a6`, implementation
  review `12328308df12a594`, documentation record `99ac2fb150274239`,
  `.standards/CONTEXT.md` `448c1eaa06ef8cf9`, `README.md` `689a2b9d4a17b8cc`,
  `artifacts/next_cycle_inputs.md` `a2f260cd7c807b14`, `pyproject.toml`
  `31d91fb54c0ad9c9`, `docs/astro.config.mjs` `3e7c166d052a7584`,
  `src/pydelity/costs/schemas.py` `e0c86eb702060341`,
  `src/pydelity/proposing/domain_schema.py` `222680f3e0cd4ef3`. Git trees (first
  12 hex digits): `src` `1cd98ba0548f`, `tests` `75fde86d6822`, `scripts`
  `a27fee662297`, `examples` `dd0d5b2d53e8`, `.github` `704d53b0d000`,
  `docs/src/content/docs` `a4cb5576b4f2`. `scripts`, `examples`, `.github`,
  `pyproject.toml`, `next_cycle_inputs.md` and `CONTEXT.md` match the last pass.
- Earlier pass, at `0893e63`: design `b356423f29cb50d2`, plan
  `4e372aeb99d7886c`, verification `32281ad1ccf9a0e1`, implementation review
  `2c9612637e6d7473`, documentation record `626316379e817c84`, `README.md`
  `cbd776f607d6a3bc`, trees `src` `1cf45894647e`, `tests` `61c6bbbf676f`,
  `docs/src/content/docs` `aa6ce93a64fc`.
- Project references loaded: `NONE`.
- Inspected in depth this pass: the full diff `52bafb4..6523399` of the design,
  source, tests and docs; `read_schema_file` against the guide's new wording
  (L7); the generated `reference/schema-checks.md` (L6); the implementation
  review rerun and the documentation record's rerun section. Areas unchanged
  since the last pass keep that pass's conclusions (see **Checks and Results**
  for what is reused).
- Session: this conversation was opened by a `/reviewer` invocation and holds no
  authoring history. Reviewer model: Claude Opus 5.5; the authoring models are
  not recorded.

## Contract and Evidence Assessment

Tester's results are formal evidence; Reviewer checks (R1 to R18 under **Checks
and Results**) are diagnostics. Since the last pass the source changed only in
the text of `_EDITED_WAYS_ON`, which the implementation review rerun at
`ddccf51` assessed, so its code and test conclusions, and the design's technical
acceptance criteria it checked under each AC, still apply.

| Obligation / criterion                                                                              | Assessed evidence                                                                                                                                                                                                                                                                                         | Current disposition                                                                                                                                                                                                                                               |
| --------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AC-001 to AC-030, AC-033, AC-034, AC-036 to AC-040, AC-058 to AC-060, with their technical criteria | Verification report rows; implementation review rows, probes 1 to 9; R11 (only `_EDITED_WAYS_ON` changed), R12 (486 tests pass)                                                                                                                                                                           | Supported. Implementation review findings [F-001](implementation.md#F-001) and [F-002](implementation.md#F-002) stay resolved.                                                                                                                                    |
| AC-041                                                                                              | Verification report; `_schema_section` in `src/pydelity/report/html.py`; R19                                                                                                                                                                                                                              | Finding F-004: a section mapped to the schema's root shows an empty "Schema path or reason" cell. Everything else under AC-041 is supported.                                                                                                                      |
| AC-031, AC-061                                                                                      | Verification report, including `test_domain_schema.py::test_an_overwrite_with_the_pause_on_keeps_a_proposed_schema_that_is_not_json`, `::test_an_overwrite_with_the_pause_on_keeps_an_edit_for_the_next_run_to_map`, the API and CLI cases; design decisions 2 and 16; R13; implementation review probe 9 | Supported. F-003 resolved: the error names `--overwrite --no-pause`, and following it replaces the file on the CLI, in Python and from `propose_schema`. With the pause on, an `overwrite` run leaves the file as it is, as the design and docs now say.          |
| AC-042                                                                                              | Verification report; R12                                                                                                                                                                                                                                                                                  | Supported.                                                                                                                                                                                                                                                        |
| AC-043                                                                                              | R17: pull request 36's CI on `6523399`; ruleset 27420482                                                                                                                                                                                                                                                  | Supported. G-2 resolved: "Lint and test (Python 3.13)", "Test (Python 3.14)" and the "Lint and test" gate pass, "TruffleHog secret scan" passes, and the ruleset still requires both checks.                                                                      |
| AC-044                                                                                              | Verification report: smoke 13 of 13 on macOS; R17: CI's wheel jobs on `6523399`                                                                                                                                                                                                                           | Supported. G-2 resolved: the wheel smoke test passes 13 of 13 on Linux, macOS and Windows, the command and the Python API running every step through the domain schema against the stand-in.                                                                      |
| AC-045                                                                                              | Verification report: `uv build`, `twine check --strict`, clean-venv install at `087c63b`; `pyproject.toml`, `uv.lock` unchanged since (R11)                                                                                                                                                               | Supported for release readiness, as the scope limits in-cycle evidence. The 0.6.0-numbered artifacts come from the release.                                                                                                                                       |
| AC-046                                                                                              | `pyproject.toml` unchanged (R5); `README.md` lines 5 to 39 unchanged                                                                                                                                                                                                                                      | Supported.                                                                                                                                                                                                                                                        |
| AC-047                                                                                              | Release files, `.github/`, `uv.lock` unchanged (R6, R11); R17                                                                                                                                                                                                                                             | Supported for release readiness. L9: pull request 36 is titled "Tz6/step5", so its squash commit needs a `feat:` title for release-please to open 0.6.0. The release itself follows sign-off and merge.                                                           |
| AC-048                                                                                              | R10 for unchanged text; this pass's reading of every changed passage; R13                                                                                                                                                                                                                                 | Supported. The domain schema guide, FAQ, reruns guide, Python guide and README now give `--overwrite --no-pause` (or `overwrite=True, pause=False`, or `apropose_schema(overwrite=True)`) as the way to replace an edit, and say deleting the file costs nothing. |
| AC-049                                                                                              | `guides/domain-schema.md` "Write a schema"; `read_schema_file`                                                                                                                                                                                                                                            | Supported. The optional `other_text` (L6) and the reading problems (L7) are now stated accurately in the guide.                                                                                                                                                   |
| AC-050                                                                                              | R14 (regenerated pages identical)                                                                                                                                                                                                                                                                         | Supported. L6 remains, non-material, in the generated `reference/schema-checks.md` line 57.                                                                                                                                                                       |
| AC-051                                                                                              | R10; this pass's reading; R15                                                                                                                                                                                                                                                                             | Supported. L1 to L3 corrected.                                                                                                                                                                                                                                    |
| AC-052                                                                                              | `artifacts/next_cycle_inputs.md` unchanged since R8                                                                                                                                                                                                                                                       | Supported.                                                                                                                                                                                                                                                        |
| AC-053                                                                                              | `artifacts/next_cycle_inputs.md` unchanged since the last pass                                                                                                                                                                                                                                            | Supported. The fix adds no decision or deferred work for that file to record.                                                                                                                                                                                     |
| AC-054                                                                                              | R19, R20: six default runs (Arabic, Chinese, Japanese gazette, W-9, slides, CAPS Grade 3); R24 to R27, R30: extra runs on the IMNCI chart booklet, GPF mathematics and reading, an Afrikaans teacher's guide and a Wolof and French mathematics framework; R29: a second CAPS Grade 3 proposal            | Gap G-1, in part. The twelve runs' outputs hold up to the code's rules (R19, R20, R24 to R27, R29, R30); the user's acceptance remains. Q-1 and Q-2 are for that acceptance.                                                                                      |
| AC-055                                                                                              | R20, R29: two CAPS Grade 3 schemas against KGForEdGlobal's hierarchy                                                                                                                                                                                                                                      | Gap G-1, in part. Both schemas hold Grade, Term, Skill Area, Sub-strand and Skill (R20, R29); the user's comparison and acceptance remain. Q-1 and Q-2 bear on it.                                                                                                |
| AC-056                                                                                              | R21: the verifier on CAPS Grade 3 and the Arabic document                                                                                                                                                                                                                                                 | Finding F-005: the report does not say what the verifier did. Gap G-1, in part: each run sent one verifier request that reviewed the saved proposal and passed it (R21); the user's acceptance remains. L11 is non-material.                                      |
| AC-057                                                                                              | R22: a user schema on CAPS Grade 3, failing and passing, with and without the verifier; R23: an edited W-9 proposal, valid and broken                                                                                                                                                                     | Gap G-1, in part. The user schema and edited proposal runs behave as the scope and design say (R22, R23); the user's acceptance remains.                                                                                                                          |

Retired `AC-032` and `AC-035` are history only.

## Checks and Results

This pass, from `/Users/tzz/Projects/private/idi/pydelity` on 2026-12-04 at
`6523399`, clean tree apart from this report:

- **R11.** `git diff --stat 52bafb4 6523399` and the full diff of the design,
  `src/`, `tests/`, `README.md` and `docs/`. Source: only the `_EDITED_WAYS_ON`
  string. This report's change in `5e56902` is whitespace only: both versions
  match byte for byte once runs of spaces and newlines and table dashes are
  collapsed (`cmp`).
- **R12.** `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 486
  passed, 70 warnings (the existing `missing_page_files` warnings).
  `--doctest-modules src`: 58 passed, 1 skipped. `ruff check`,
  `ruff format --check` and `ty check` on `scripts src tests`: passed. macOS,
  Python 3.13.9.
- **R13.** Probe `probe_rerun.py` in the session scratchpad, run with
  `PYTHONPATH=. .venv/bin/pytest -p tests.conftest -p no:cacheprovider -q -s --rootdir . <scratchpad>/probe_rerun.py`,
  using the suite's `canned_answers`, `mock_providers`, `pdf_path`, `run_cli`,
  `_edit_proposed` and `_model_agents` on `irs_form_1040a_1965_scan.pdf`, no
  network; 2 passed, tree unchanged. (a) R9's case (a) on the CLI: after a
  `--no-pause` run, `schema_proposed.json` is broken; a plain run exits 2 with
  no request, its last stderr line ending "(--overwrite --no-pause), which
  redoes every step."; `--overwrite --no-pause` exits 0, sends `surveyor` first
  and `proposer` last, and the file holds the proposal's schema; the next plain
  run exits 0 with no model request and source `proposed`. (b) R9's case (b) in
  Python: after a valid edit, `run(overwrite=True, pause=False)` sends
  `surveyor` first and `proposer` last, source `proposed`, and the file holds
  the new schema. Tester's new cases cover the same runs with the pause on.
- **R14.** `git archive HEAD` into a scratch folder made a git repository, then
  `.venv/bin/python scripts/generate_reference_docs.py` (18 pages) and
  `.venv/bin/prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  there (outside the sandbox, which blocks prek's log under `~/.cache`).
  `diff -r` against `docs/src/content/docs/reference/`: identical.
- **R15.** In `docs/`, `pnpm run build` (40 pages) and `pnpm run check-links`
  ("Checked local links and fragments in 40 HTML pages."), exit 0, with the
  installed `node_modules`. `prek run markdownlint-cli2 --all-files`: Passed.
- **R16.** SHA-256 of `README.md` and the eleven docs pages the documentation
  record lists for this rerun match the record's identities, so the record
  describes the saved files.
- **R17.** `gh pr list --head tz6/step5 --state all`, `gh run list`,
  `gh run view` and `gh api .../rulesets` (outside the sandbox, which fails
  GitHub's TLS check). Pull request 36, draft, open, `tz6/step5` into `main`,
  head `6523399`. CI run 47425196772 (`pull_request`, head `6523399`): "Lint and
  test (Python 3.13)", "Test (Python 3.14)", "Wheel install" on `ubuntu-latest`,
  `macos-latest` and `windows-latest` (each log ends "13 of 13 checks passed")
  and the "Lint and test" gate: all success. TruffleHog run 47425196548:
  "TruffleHog secret scan" success. Ruleset 27420482 on the default branch
  requires "Lint and test" and "TruffleHog secret scan". Pull request 35
  (closed, head `5e56902`) had a passing CI run (47414648651), superseded by
  36's.
- **R18.** `pydelity-output/` holds the same six folders from earlier steps'
  runs and no `schema_notes.json` or `schema_proposed.json`.
- **R19.** The user's five default runs at `d982010` (same code as `6523399`;
  `d982010` changed only this report and `STATE.md`), in
  `pydelity-output/real-0.6.0/default/`: `irs_pub1_arabic`,
  `irs_pub1_chinese_simplified`, `japan_official_gazette_2019_extra_9`,
  `irs_form_w9` and `bls_navigating_slides`, pause off, no verifier, Anthropic
  `claude-opus-5-5` for every step. Read with Python from the repo's `.venv`
  (the code's own models and functions) and the reports' HTML. Every run
  `completed`, every step `completed` (the gazette's page breaks `skipped`, one
  page), $8.90 in all; the domain schema cost $0.19, $0.17, $0.14, $0.46 and
  $0.29, one proposer request each (3,089 to 10,265 output tokens against the
  estimate's 16,000), the gazette's two (one check retry; the record keeps only
  the final failures, all none). Each `schema_proposed.json` equals the saved
  answer's `domain_schema` and the notes' copy; `run_proposal_checks` on the
  saved answer, with the outline and printed texts of the current
  `document.json`, finds no failure, and `check_user_schema` finds none in the
  file; every enum value (two on the W-9: `C`, `S`, `P`; `SSN`, `EIN`) is in the
  pack's printed text; `other_text` is at every root. Every outline section (28,
  24, 24, 24, 5) has a path or, once (the slides' divider slide "Where do I
  start?"), a fitting reason. No review issues. Property names and descriptions
  are in English; Arabic, Chinese and Japanese text is only in descriptions'
  examples and in `x-verbatim` fields' content. The Arabic run maps its top
  section to `""`, the root (F-004). Record types that no section's path
  reaches, at, above or below: W-9 `form_header`, `tax_classification_guide`,
  `exempt_payee_codes`, `backup_withholding_exemption_chart`,
  `fatca_exemption_codes`, `signature_requirements`; the gazette's `issue`
  (Q-1).
- **R20.** The user's CAPS Grade 3 run at `d982010`, in
  `pydelity-output/real-0.6.0/default/caps_english_hl_grade_3_fs` (run
  `20261204T213959Z-b374fb16`), default settings, read as in R19. Every earlier
  step was `reused` at no cost. The domain schema made one proposer request:
  $3.60, 667,694 input tokens (the whole pack of 761,543 characters and the PDF,
  with no sampling, as the scope settles) and 13,127 output tokens. Every check
  passed on the first attempt, and there are no review issues. The file, the
  saved answer and the notes' copy are the same; `run_proposal_checks` and
  `check_user_schema` find nothing; every value of the five enums is printed
  (`GRADE R` to `GRADE 3`, `TERM 1` to `TERM 4`, five skill-area headings,
  `minimum time` and `maximum time`). Of 78 outline sections, 77 have a path and
  the contents page is left out with a fitting reason; none maps to the root.
  Against KGForEdGlobal's config (pages 35 to 135; Grade, Term, Skill Area,
  Sub-strand, Skill): `grade_plans`, keyed by `grade`, holds
  `term_requirements`, keyed by `term` and `skill_area`, whose `content_groups`
  have a `heading` such as "Phonics" or "Shared Reading" (the sub-strand) and
  `skills`, a list of printed lines (the skills). The skill-area enum matches
  the printed headings: `LISTENING AND SPEAKING (ORAL)`, `EMERGENT READING` and
  `EMERGENT WRITING` for Grade R, and `LISTENING AND SPEAKING (ORAL)`,
  `READING AND PHONICS` and `WRITING` for Grades 1 to 3. Term and skill area are
  two fields of one record type, not two levels. The schema also covers what
  KGForEdGlobal leaves out: Sections 1 and 2, the time tables, the formal
  assessment counts, the Grade R daily programme, each term's assessment
  activities, the resources and the glossary. Record types no section's path
  reaches: `document` (the cover and imprint, before the first heading) and
  `skills_overview`, the eight-page table "OVERVIEW OF THE LANGUAGE SKILLS TO BE
  TAUGHT IN THE HOME LANGUAGE GRADES R-3" (pages 27 to 34), which sits under the
  heading "DAILY PROGRAMME: GRADE R", mapped to `grade_r_daily_programme` (Q-1).
  Five arrays are keyed only by `sequence`, a number the model gives each item
  (Q-2). Grades 1 to 3 have no term or skill-area headings in the outline (their
  term plans are tables), so their sections map to `grade_plans/items`; that
  comes from `document.json`'s outline, not from this step.
- **R21.** The user's verifier runs at `d982010`, in
  `pydelity-output/real-0.6.0/verify/`: copies of the default
  `caps_english_hl_grade_3_fs` and `irs_pub1_arabic` folders, run with
  `inputs/schema-verify.yaml` (`advanced.schema.verify: true` only) and default
  settings otherwise. Both `completed`, with every earlier step reused. The
  domain schema sent one `verifier` request each and no new proposal (`AC-059`):
  CAPS $3.45 (677,884 input tokens, all written to the cache, and 2,933 output),
  Arabic $0.14 (27,783 input, 704 output). Each verdict passed with no problems
  and no correction, at the first attempt. The saved answer and the notes gained
  `verification` and `verified: true`; the schema, the section mapping, the
  answer's time and the fingerprint are unchanged, and `schema_proposed.json` is
  byte for byte the default run's. The verifier reviews against the proposer's
  own rules (`verifier_instructions`), which ask neither that every record type
  be reached nor that key fields be printed, so its pass does not bear on Q-1 or
  Q-2. `estimate()` on scratch copies of the default folders, without API keys,
  gives about $2.85 for the CAPS review and $0.43 for the Arabic one, and about
  $2.79 and $0.37 for the proposals the default runs paid $3.60 and $0.19 for
  (L11). The report's domain schema section shows nothing of the verifier
  (F-005).
- **R22.** The user's user schema runs at `d982010`, in
  `pydelity-output/real-0.6.0/user_schema/caps_english_hl_grade_3_fs`, a copy of
  the default CAPS folder. (a) With `--schema inputs/caps_user_schema_bad.json`
  the run stopped before any request and listed the three problems the file was
  made with (a `title` keyword at the root, an array of objects without `x-key`,
  `x-verbatim` on a node that is not a string), as the user's terminal showed.
  Rerun on a scratch copy without API keys, it exits `2` and leaves every file
  in the folder unchanged. (b) With `--schema inputs/caps_user_schema.json`, run
  `20261204T221455Z-b0bd7ef5` reused every earlier step and sent one `mapper`
  request: $3.41, 667,858 input tokens and 3,659 output. (c) The same with
  `inputs/schema-verify.yaml`, run `20261204T223027Z-7262f45e`, sent one
  `verifier` request, $3.38, which reviewed the saved mapping and passed it,
  with no new mapping. `schema_notes.json` has `schema_source: user`, the file's
  path, the user's schema as the file holds it, only the `sections` and `paths`
  checks, both passed at the first attempt, `verified: true` and no review
  issues; `run_mapping_checks` on the saved mapping finds nothing. The schema
  file keeps its time of writing. `schema_proposed.json` and the saved proposal
  are byte for byte the default run's. The report gives the source as "yours,
  given with the schema setting". The schema Reviewer drafted holds one grade at
  its root, and its description names Grade 3, so the mapper mapped "3.4 GRADE
  3" to the root (`""`) and left out the other 77 sections, Grades R to 2 among
  them, each with a fitting reason. That is the mapping this schema allows; a
  schema with a list of grades at its root would take all four. The report's row
  for "3.4 GRADE 3" has an empty cell (F-004).
- **R23.** The user's edited proposal runs at `d982010`, in
  `pydelity-output/real-0.6.0/edited/irs_form_w9`, a copy of the default W-9
  folder. The user renamed the record type `form_header` to `form_headers` in
  `schema_proposed.json`, in its `properties` and the root's `required`. Run
  `20261204T224112Z-b91daa97`, with default settings, reused every earlier step
  and sent one `mapper` request: $0.33, 57,918 input tokens and 1,976 output.
  `schema_notes.json` has `schema_source: edited`, the schema as the edited file
  holds it (which `check_user_schema` passes), the edit's `schema_sha256` among
  its inputs, only the `sections` and `paths` checks, both passed at the first
  attempt, `verified: false` and no review issues; `run_mapping_checks` on the
  saved mapping finds nothing, and the saved proposal is unchanged. The report
  gives the source as "edited by you in schema_proposed.json". The mapper mapped
  20 of 24 sections as the proposer had and four to the root (`""`): the form's
  top section, "Line 3a", "Exempt payee code." and "Part II. Certification",
  which line up with four of the record types no path reached in R19
  (`form_header`, `tax_classification_guide`, `exempt_payee_codes`,
  `signature_requirements`) (Q-1). The report shows those four rows with empty
  cells (F-004). No path names `form_headers`; only the root reaches it. The
  user then broke the file (an open `{` and one property). The next run stopped
  before any request with "not valid JSON at line 3, column 1", the end of the
  file, and the advice F-003 fixed, word for word. It wrote nothing (every other
  file dates from the mapping run, 13 seconds before), and the user put the edit
  back. Rerun the same way on a scratch copy without API keys, it exits `2` and
  leaves every file unchanged.
- **R24.** An extra default run the user made, on `data/imnci.pdf` (94 pages, a
  chart booklet for health workers), in
  `pydelity-output/real-0.6.0/default/imnci`, a copy of the 0.5.0 run in
  `pydelity-output/imnci`. Run `20261204T224800Z-d9826e73` reused every earlier
  step and sent one proposer request: $3.07, 512,757 input tokens, all written
  to the cache, and 25,100 output, against an estimate of about $2.06 (L11).
  Every check passed at the first attempt, with no review issues; the file, the
  saved answer and the notes' copy are the same, and `run_proposal_checks` and
  `check_user_schema` find nothing. There are no enums; 60 of 78 string nodes
  have `x-verbatim`, and the others are labels or text the model writes, such as
  `age_group`, a table's `title` and a figure's `description`. All 207 outline
  sections have a path. Of the ten record types (classification charts,
  immunization schedules, guidance topics, follow-up care, age-band
  recommendations, recording forms, growth references, a change summary, the
  contents and the cover), only the cover (`document`) is reached by no path but
  the root's. The proposer mapped two part headings, "COUNSEL" and "WHERE
  REFERAL IS NOT POSSIBLE AND ANNEXES", to the root (`""`); their subsections go
  to four record types each (Q-1). The report shows those two rows with empty
  cells (F-004). 88 sections map to
  `/$defs/GuidanceTopic/properties/subtopics/items`, a shape used in four
  places, which each section's parent path places. Eight arrays are keyed only
  by text the model writes, a table's short name or a figure's description
  (Q-2).
- **R25.** A second extra default run, on `data/gpf_math.pdf` (183 pages, the
  Global Proficiency Framework for mathematics), in
  `pydelity-output/real-0.6.0/default/gpf_math`, a copy of the 0.5.0 run in
  `pydelity-output/gpf_math`. Run `20261204T225602Z-ecd81001` reused every
  earlier step and sent one proposer request: $4.30, 814,663 input tokens (the
  largest request yet, from a pack of 896,427 characters and the PDF), all
  written to the cache, and 11,307 output, against an estimate of about $3.42
  (L11). Every check passed at the first attempt, with no review issues; the
  file, the saved answer and the notes' copy are the same, and
  `run_proposal_checks` and `check_user_schema` find nothing. Of 49 outline
  sections, 48 have a path and the contents page is left out with a fitting
  reason; none maps to the root. The schema follows the framework's own tables:
  the proficiency levels as a printed enum, the domain, construct and
  subconstruct structure with each subconstruct's grade marks, key skills by
  domain, the "Meets" descriptors, and per grade a row for each skill with its
  "Partially Meets", "Meets" and "Exceeds" codes and descriptors. Its keys are
  printed codes and headings, apart from grade numbers, a skill code without its
  level suffix, and four arrays of figures keyed by a description the model
  writes (Q-2). Only the cover (`publication`) is reached by no path (Q-1).
- **R26.** A third extra default run, on `data/gpf_reading.pdf` (194 pages, the
  Global Proficiency Framework for reading), in
  `pydelity-output/real-0.6.0/default/gpf_reading`, a copy of the 0.5.0 run in
  `pydelity-output/gpf_reading`. Run `20261204T230021Z-1b4221af` reused every
  earlier step and sent one proposer request: $4.25, 773,753 input tokens, all
  but 1,596 written to the cache, and 19,282 output, against an estimate of
  about $3.43 (L11). Every check passed at the first attempt, with no review
  issues; the file, the saved answer and the notes' copy are the same, and
  `run_proposal_checks` and `check_user_schema` find nothing. All 102 outline
  sections have a path, none the root. As in R25, the schema follows the
  framework's tables, by printed code (proficiency levels as a printed enum, the
  domain, construct and subconstruct structure, key knowledge and skills, the
  "Meets" descriptors, each grade's descriptors at three levels), and adds the
  three appendices of example texts and items. Record types no path reaches: the
  cover (`publication`) and `proficiency_levels`, Table 1, which has no heading
  of its own and sits in "USING THE FRAMEWORK", mapped to `narrative_sections`,
  while Tables 2 and 3 have headings and their own paths (Q-1). A generic table
  in `$defs` keys its rows by `row_number`, a position the model gives; example
  tables are keyed by a label the model writes, and figures by a description
  (Q-2).
- **R27.** A fourth extra default run, on
  `data/afrikaans_math_grade_1_term_1.pdf` (257 pages, a bilingual Afrikaans and
  English Grade 1 mathematics teacher's guide), in
  `pydelity-output/real-0.6.0/default/afrikaans_math_grade_1_term_1`, a copy of
  the 0.5.0 run in `pydelity-output/afrikaans_math_grade_1_term_1`. Run
  `20261204T230633Z-167f4d6a` reused every earlier step and the survey's upload
  of the 60 MB PDF, and sent one proposer request: $4.59, 820,632 input tokens,
  all written to the cache, and 24,452 output, against an estimate of about
  $4.15 (L11). Every check passed at the first attempt, with no review issues;
  the file, the saved answer and the notes' copy are the same, and
  `run_proposal_checks` and `check_user_schema` find nothing. Of 216 outline
  sections, 213 have a path; the contents page and two blank "Onderwysersnotas"
  pages are left out with fitting reasons, and none maps to the root. Property
  names and descriptions are in English, with Afrikaans only in examples and in
  `x-verbatim` fields; the two languages appear as paired fields
  (`name_afrikaans`, `name_english`) or as a `language` enum of `Afrikaans` and
  `English`. The schema holds the programme's sections, support materials,
  timetables, term plans, each week's overview pages and daily lessons with
  their worksheets, and the term's assessments. 162 sections map into `$defs`
  (`DayLesson`, `WeekOverview`, `InfoSection`), shapes each used in one place or
  nested in themselves, so the place is clear. Record types no path reaches: the
  cover (`document`) and the poster and manipulatives checklists, which sit in
  the support materials sections, mapped to `support_materials` (Q-1). Some
  lists are keyed by a number the model gives in order (`row_number`, `order`)
  (Q-2).
- **R28.** Reuse of a saved proposal with real outputs. The user copied R20's
  `schema/` into the original `pydelity-output/caps_english_hl_grade_3_fs` (the
  0.5.0 run whose `document.json` R20's copy shares byte for byte) and ran it
  with default settings: run `20261204T231348Z-5ec04d75` sent no request and
  cost $0, wrote `schema_proposed.json` byte for byte R20's and
  `schema_notes.json` equal to R20's, and records the step `completed`, which
  the design gives a step that wrote its outputs. A copy of that folder, run
  again (`pydelity-output/real-0.6.0/second/`, run `20261204T231412Z-fb188b28`),
  wrote nothing and records the step `reused`. Both match the design's reuse
  rules (`AC-029`).
- **R29.** A second proposal for CAPS Grade 3. The user removed `schema/`,
  `schema_proposed.json` and `schema_notes.json` from R28's copy and ran it with
  default settings: run `20261204T231710Z-525afccf` sent one request with the
  PDF uploaded and cost $3.63, against R20's $3.60 (L11); every check passed at
  the first attempt, with no review issues; `document.json` is byte for byte
  R20's. The record types projection needs match R20's: grade plans with the
  same `grade` enum, and term requirements keyed by the same `term` and
  `skill_area` enums, holding content groups (heading, sub-heading, skills) and
  assessment entries, so R20's comparison with KGForEdGlobal holds for both. The
  rest is shaped differently. Sections 1 and 2 are one `text_section` type that
  nests its subsections, where R20 had a flat list with each section's parent
  heading. The time allocation tables, the weekly breakdowns and the formal
  assessment counts are generic tables of strings inside their sections, where
  R20 gave each its own record type. 72 of the 78 sections map to an entry of
  `$defs` rather than a place under the root. The design allows that (an entry
  of the root's `$defs` is a schema node), and the printed heading path beside
  each path in the notes and the report tells projection where a subsection
  nests. The cover (`document`) is still reached by no path. The skills overview
  now sits under `content_and_teaching_plans`, which SECTION 3's path reaches
  from above, but the table's own section, "DAILY PROGRAMME: GRADE R", still
  maps to the daily programme (Q-1). Four arrays are keyed only by `sequence`,
  and one by a setting the model names ("Indoor or outdoor"); a skills group is
  keyed by a `heading` that may be null, and a content group by a `heading` and
  `sub_heading` that may both be null, so two groups without headings in one
  entry would share a key (Q-2). Two proposals for one document can differ this
  much; the pause after the step is where the user reads and edits the one they
  keep.
- **R30.** An extra default run on `math_wolof_OA_fixed.pdf`, a 59-page
  bilingual Wolof and French mathematics framework for CE1 and CE2. The user
  copied the folder of their 0.5.0 run into
  `pydelity-output/real-0.6.0/default/` and ran it with default settings: run
  `20261204T232343Z-348c7bff` reused steps 1 to 4 and sent one request with the
  PDF uploaded, 217,943 input tokens, all written to the cache, and 7,407
  output, for $1.24 against an estimate of about $1.20 (L11). Every check passed
  at the first attempt, with no review issues. Property names and descriptions
  are in English; each bilingual statement has a Wolof and a French field, both
  `x-verbatim`, and the level enum (`CE1`, `CE2`) is printed. The record types
  follow the document: the cycle and stage competences, the basic competence of
  each activity domain, each domain's paliers keyed by their printed number, the
  two weekly planning tables of five and seven pages, whose rows are keyed by
  their printed first column ("Palier 1", "Semaine 10", unique in each table),
  and the 24 "Apprentissages ponctuels" tables. The three "PLANIFICATION DES
  APPRENTISSAGES" headings, whose subsections go to three record types each, map
  to the root, and the report shows those three rows with empty cells (F-004).
  The cover (country, motto, ministry and titles, before the outline's first
  heading) is reached by no path (Q-1). The "Apprentissages ponctuels" rows are
  keyed by `sequence`; no printed column alone tells them apart, since the
  objective numbers and some specific objectives repeat, and 15 of the 24 tables
  run over two or three pages (Q-2).

Reused from the last pass, at `0893e63`, and why it still applies:

- **R5, R6.** `pyproject.toml`, `.release-please-manifest.json`,
  `release-please-config.json`, `.github/` and `uv.lock` are unchanged (R11).
- **R8.** `artifacts/next_cycle_inputs.md` is unchanged, and the refs it names
  are fixed commits and tags.
- **R10.** The subagents' reading of the docs against the code holds for text
  this pass did not see change; every changed passage was read again here.

Superseded: R1 to R4 (by R11, R12, R14, R15), R7's pull request and CI part (by
R17), R9 (by R13 on the corrected code).

## Findings

### F-003 — "Rerun with overwrite" does not replace an edited or broken `schema_proposed.json` while the pause is on

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design `b356423f29cb50d2`, **Schema source** and decision 2
  with the `AC-031`, `AC-060` and `AC-061` technical criteria;
  `src/pydelity/proposing/domain_schema.py` `_EDITED_WAYS_ON`;
  `src/pydelity/pipeline/runner.py` (with `pause` on, an `overwrite` run stops
  after its new survey); `guides/domain-schema.md`, `faq.md`. `AC-031`,
  `AC-061`, `AC-048`; `AC-057` relies on it.
- **Failure case:** (a) A broken `schema_proposed.json`: the error said to
  "rerun with overwrite (--overwrite/-o)"; `pydelity doc.pdf -o` paid for a
  survey, paused, and left the file, and the next run failed the same way. (b) A
  valid edit: `-o` paid for a survey and paused, and the next run mapped the
  edit instead of proposing.
- **Impact:** The remedy the error and the docs gave failed with default
  settings, and each try paid for a new survey.
- **Evidence:** R9 at `0893e63` reproduced (a) and (b); every `overwrite` test
  also passed `pause=False`.
- **Smallest correction:** Architect decides how the way on works with the pause
  on; Developer, Tester and Documenter follow.
- **Reassessment:** Resolved at `6523399`. Architect named
  `--overwrite --no-pause` as the third way on (design `88dae51d5ce76475`,
  decisions 2 and 16, **Schema source**, a new risk and two rejected
  alternatives), keeping decision 2's "an `overwrite` run that fails keeps your
  edit". `_EDITED_WAYS_ON` now ends "rerun with overwrite and the pause off
  (--overwrite --no-pause), which redoes every step." R13 (a) and (b) show that
  following it replaces the file on the CLI and in Python; Tester's API case
  shows `propose_schema(overwrite=True)` does too; Tester's two new cases show
  `overwrite` with the pause on leaves the file and the next run stops again or
  maps the edit, as the design and docs now say. The domain schema guide (Edit
  the proposed schema, its limits, the error example word for word, Answers are
  saved), the FAQ, the reruns guide, the Python guide and the README now give
  that way and say that deleting the file costs nothing. No other page gives
  plain `overwrite` as the way to replace an edit (`grep` of `docs/`,
  `README.md` and `src/`).

### F-004 — The report shows an empty cell for a section mapped to the schema's root

`Severity`: `P2` `Status`: `OPEN` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** `src/pydelity/report/html.py` `_schema_section`, the rows of
  the Sections table (`section.path if section.path is not None else ...`), at
  `d982010`. Design **Report** ("schema path or reason") and decision 11 (a path
  is a JSON Pointer of a schema node; `_schema_nodes` gives `""` for the root,
  and `check_paths` accepts it). `AC-041`.
- **Failure case:** the user's default run of `irs_pub1_arabic.pdf` (R19). The
  proposer mapped the top section, "حقوقك بصفتك دافع للضرائب" (`u-p0000-002`),
  to `""`, the whole schema. `report.html`'s Sections table shows that row with
  an empty "Schema path or reason" cell, so the reader cannot tell a section
  mapped to the whole schema from one with no path and no reason.
- **Impact:** `AC-041` asks the report to show each section with its schema path
  or the reason it is left out; for a root mapping it shows neither. The counts
  above the table ("24 mapped, 0 left out") are right.
- **Evidence:** the Arabic `report.html` row and `schema_notes.json`
  (`"path": ""`, `"reason": null`); the CAPS user schema run's row for "3.4
  GRADE 3" (R22) and the edited W-9 run's four rows (R23) the imnci run's two
  (R24) and the Wolof run's three (R30), mapped to `""` too. `_schema_place` in
  the same file already names the empty pointer "the root" for review issues, so
  the intended display exists; `_schema_section` does not use it. No test maps a
  section to `""` (`grep` of `tests/`).
- **Smallest correction:** Developer shows a root mapping in the Sections table
  as `_schema_place` names it ("the root", as code), and Tester adds a report
  case with a section mapped to `""`. Rerunning the Arabic folder after the fix
  sends no request and writes the corrected report.

### F-005 — The report does not say whether the domain schema's verifier ran or what it did

`Severity`: `P2` `Status`: `OPEN` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** scope section 7, whose intent gives the step "the run features
  the earlier steps have", the report among them, and the cross-cutting outcomes
  the scope extends to step 5; design **Report**, which lists the section's
  contents without the verifier; `src/pydelity/report/html.py`
  `_schema_section`, at `d982010`. `AC-056`, with `AC-041` and `AC-059`.
- **Failure case:** the user's verifier runs (R21). The CAPS and Arabic reports'
  Domain schema sections read the same as the default runs': source, file,
  model, section counts and review issues, with nothing about the review. The
  survey's, pages', page breaks', assembly's and translation's sections each say
  what their verifier made of the answers.
- **Impact:** a reader of `report.html` cannot tell a reviewed schema from one
  never reviewed, nor see that the schema in use is the verifier's correction:
  `_verifier_issues` lists the verifier's problems only when no correction is
  used, so a pass and a used correction both leave no trace in the report. The
  user raised this in reviewing the verifier runs (`AC-056` asks that every
  issue they raise be resolved).
- **Evidence:** both runs' `schema_notes.json` have `verified: true` and the
  answer record's `verification` (passed, no problems, no correction); their
  reports have no line for it (R21). `_answers_verifier` in the same file
  already words the verification of answer records, the kind the notes' `answer`
  is, for assembly.
- **Smallest correction:** Architect adds the verifier's result to the design's
  **Report** for the domain schema. Developer shows it as the other steps word
  theirs (for example `_answers_verifier` on the notes' answer record, and "no
  verifier ran" when there is none). Tester adds report cases with the verifier
  off, passing, and with its correction used. Documenter adds it to the Domain
  schema section's description in `guides/outputs.md` and
  `guides/domain-schema.md`. Rerunning the verifier folders after the fix sends
  no request and writes the corrected reports.

New material findings in this pass: F-004, F-005.

## Questions, Limitations, and Later Dependencies

- **G-1 (`AC-054` to `AC-057`): open, blocking.** No real run of the domain
  schema exists (R18), and the scope rests acceptance on the user's review of
  real Anthropic runs. Consequence: this gate cannot pass. Required user action,
  recorded in `Active Work.BlockedOn`: with the user's own keys, run every step
  through the domain schema at `6523399` or later with default settings on PDFs
  covering a two-column right-to-left document, a Chinese or Japanese document,
  a tax or fillable form, a slide deck or image-heavy PDF, and CAPS Grade 3
  (`data/caps_english_hl_grade_3_fs.pdf`, compared with KGForEdGlobal's CAPS
  hierarchy); run the step with the verifier on; run it with a user schema and
  with an edited proposal; review the schemas, notes, review lists and reports,
  and accept them or raise issues. Next check: Reviewer reads each run folder
  (`run.json`, `cost.jsonl`, `schema_notes.json`, `schema_proposed.json`,
  `schema/`, the report) against the code for defects, then records the user's
  acceptance and any issues, which route to their owners. Progress: the six
  default runs (R19, R20) cover every kind `AC-054` names, CAPS Grade 3
  included, the two verifier runs (R21) cover `AC-056`, and the user schema and
  edited proposal runs (R22, R23) cover `AC-057`; the extra imnci, GPF
  mathematics and reading, and Afrikaans runs (R24 to R27) add a chart booklet,
  two proficiency frameworks and a bilingual teacher's guide, and R29 and R30 a
  second CAPS proposal and a bilingual Wolof and French framework. Every run the
  scope lists has been made and read. The user did not accept them: they raised
  Q-1 and Q-2 and asked for F-004, F-005 and L11 to be fixed in this cycle
  (routing below). The rework changes what the step asks of the model, so this
  gap closes only when Reviewer has read real runs on the corrected code and the
  user accepts them, with the comparison `AC-055` asks for.
- **Q-1 (`AC-054`, `AC-055`): raised by the user for this cycle.** Some record
  types are reached by no section's path: six of the W-9's nine top-level
  properties, among them the code tables of "Line 4 Exemptions", whose section
  maps to an `instruction_sections` item, and the gazette's masthead `issue`
  (R19); CAPS's eight-page skills overview table, under a heading mapped to the
  daily programme, and its cover (R20). The scope asks only that each section
  get one path or a reason, so this is no finding. But the brief has projection
  choose windows from the outline and this mapping, so unless projection's
  design also finds tables or boxes for such record types, they may stay empty.
  Given the edited W-9 schema, the mapper took the other way out for four such
  sections and mapped them to the root (R23), which reaches every record type
  but tells projection nothing about which. In the extra imnci run, whose
  outline is finer (207 sections), every record type but the cover is reached,
  and the proposer itself mapped two part headings, whose subsections go to four
  record types each, to the root (R24). In the GPF mathematics run, too, only
  the cover is unreached (R25). In the GPF reading run, Table 1, the proficiency
  levels, has no heading of its own, so like CAPS's skills overview it sits in a
  section mapped elsewhere and no path reaches it (R26). The Afrikaans guide's
  poster and manipulatives checklists sit the same way in its support materials
  sections (R27). A second CAPS proposal puts the skills overview under the
  property SECTION 3 maps to, while the table's own section still maps to the
  daily programme (R29). The Wolof framework leaves only its cover unreached,
  and maps three part headings to the root as imnci did (R30). Accepting leaves
  it to projection's cycle. Raising it routes to Scoper and Architect, then
  Developer, Tester and Documenter; only the domain schema step reruns. Ways to
  fix it in this cycle: (1) let a section map to several paths (`path` becomes a
  list in `schema_notes.json`, with the checks, prompts, report, docs and
  tests); (2) add a check that some section's path reaches every record type,
  at, above or below; on its own it pushes the model toward fewer, larger record
  types, and counting a path above would pass R29's skills overview, so it pairs
  with (1); (3) map tables and lists by unit ID as well as sections, the most
  precise and the largest change; (4) ask for it in the prompt only, with no
  check to hold the model to it. If raised, Reviewer suggests (1) with (2).
- **Q-2 (`AC-054`, `AC-055`): raised by the user for this cycle.** Five of
  CAPS's arrays are keyed only by `sequence`, a position number the model gives
  each item (the daily programme's blocks, the skills overview's groups, and a
  term plan's content groups, assessment groups and their subgroups) (R20). The
  scope gives `x-key` so that projection can merge the pieces it fills from
  different windows; two windows that each see part of one list have no shared
  way to number its items. The prompt asks only for "the item fields that
  identify an object", and no check looks at which fields those are, so this is
  no finding. The other five runs' keys are mostly printed text or enum values.
  The imnci schema keys eight arrays by text the model writes rather than
  prints, a table's short name or a figure's description, which two windows
  would word differently (R24); the GPF mathematics schema does the same for
  four arrays of figures, and otherwise keys on printed codes (R25). The GPF
  reading schema keys a generic table's rows by position, as CAPS did, and
  example tables and figures by text the model writes (R26). The Afrikaans
  schema keys a timetable's rows and a worksheet's activities by a number it
  gives in order (R27). A second CAPS proposal keys four arrays by `sequence`,
  one by a setting it names, and two by headings that may all be null (R29). The
  Wolof schema keys its weekly plans' rows by the printed week, but its
  objectives tables' rows by `sequence`, across tables of two or three pages
  (R30). A list that falls inside one window merges fine; one that crosses a
  window's edge does not, and a rerun that numbers it differently changes its
  items' IDs. Accepting leaves it to projection's design, which cites the units
  each item comes from and could tell items apart by where they appear in the
  document. Raising it routes to Scoper and Architect, then Developer, Tester
  and Documenter; only the domain schema step reruns. Ways to fix it in this
  cycle: (1) have the prompt ask for key fields whose values the document
  prints; (2) add a check that every `x-key` names at least one field that has
  `x-verbatim` or an `enum` and cannot be null, to hold the model to (1). The
  verifier, which reviews against the proposer's rules, follows either.
- **G-2 (`AC-043`, `AC-044` on Linux and Windows): resolved.** Pull request 36
  runs CI on the reviewed head `6523399`, and every job passes (R17). A later
  push changes the head, so the merged commit still needs its own green run,
  which the ruleset enforces.
- **L1 to L5, L7, L8: corrected.** L1 `start/first-survey.md` (fifth, or sixth
  with translation); L2 `README.md` and `index.md` step 9 (the fourth run stops
  only when the model decided how content joins or made the outline); L3
  `guides/command-line.md` (three failures write no `run.json`; the schema one
  after the output folder is ready); L4 `README.md` (how an edit is replaced);
  L5 `guides/assembly.md` (up to five runs, six with `translate_to`); L7
  `guides/domain-schema.md` (a file that fails to read lists only its reading
  problems, then the next run lists any others; `read_schema_file` gives one
  problem per repeated name, which the guide's "only that problem" covers in
  kind); L8 `guides/domain-schema.md` and `guides/reruns.md`.
- **L6 (non-material), `AC-050`: corrected in the guide, still in the generated
  page.** `guides/domain-schema.md` now says a proposal still lacking
  `other_text` after the retries is used and listed. The generated
  `reference/schema-checks.md` line 57 still says "Every proposed schema has an
  `other_text` property at its root"; its prose comes from
  `scripts/generate_reference_docs.py`. Not material: it states the rule the
  `other_text` check enforces and asks for, the same page lists that check's
  failures as review issues, and the guide states the exception.
- **L9 (non-material), `AC-047`:** pull request 36 is titled "Tz6/step5".
  Squash-merging it under that title gives `main` a commit that is not a
  conventional `feat:` commit, and release-please then opens no 0.6.0 release
  pull request. Step 4's pull request 31 was titled "feat: assemble
  document.json and add optional translation". The release setup is ready; the
  title is set at merge, after sign-off. Required user action at merge: a
  non-breaking `feat:` title, such as "feat: propose or check a domain schema
  for the document".
- **L10 (non-material), `AC-050`:** `reference/schema-notes-json.md` and the
  guide describe `path` as a JSON Pointer with examples such as
  `/properties/grades/items`, but do not say that `""` is the root, as the
  Arabic run gives (R19). It is standard JSON Pointer, and the report fix in
  F-004 will name it.
- **L11 (`AC-038`): raised by the user for this cycle; first recorded as
  non-material.** The domain schema's estimate ran low on CAPS, about $2.79 for
  a proposal that cost $3.60 and $2.85 for a review that cost $3.45, and on
  imnci about $2.06 for a proposal that cost $3.07, whose answer of 25,100
  output tokens was also longer than the 16,000 the estimate expects (R24), on
  GPF mathematics about $3.42 for a proposal that cost $4.30 (R25), on GPF
  reading about $3.43 for one that cost $4.25 (R26), on the Afrikaans guide
  about $4.15 for one that cost $4.59 (R27), and on CAPS again about $2.79 for a
  second proposal that cost $3.63 (R29); it was close on the Wolof framework,
  about $1.20 for a proposal that cost $1.24 (R30); it ran high on the small
  documents (R21). Each of the step's requests puts a cache point after the pack
  and the PDF, so Anthropic charges the whole input as a cache write (for
  `claude-opus-5-5`, $5 a million tokens against $4 for plain input), and only a
  check retry reads it back (the gazette's retry read 5,485 tokens). The
  estimate also counts the pack at four characters a token and the PDF at 3,000
  tokens a page; across the five large runs the packs came to 2.2 to 2.5
  characters a token, and the survey's requests show 1,900 to 2,500 tokens a
  page, so the two errors partly cancel. The `estimate_schema` docstring says
  that ignoring caching overestimates the input's cost, and
  `guides/verifiers.md` says the estimate can be higher than what you pay; for
  the domain schema on Anthropic it can be lower. Not material:
  `guides/costs.md` calls each estimate a rough guide that can differ, and
  `max_cost` still holds: the check before each request counts the most it could
  cost, at 7,784 tokens a PDF page and an answer of `max_output_tokens`, $7.75
  for CAPS's proposal (or $5.51 with a 16,000-token answer). The wording could
  be corrected along with F-004 and F-005.
- **L12: raised to F-005.** First recorded as non-material, since `AC-041` and
  the design's **Report** do not ask for the verifier's result; the user raised
  it as an issue of the verifier runs (`AC-056`), and a closer reading shows a
  used correction leaves no trace in the report either.
- No other later dependency: the implementation review's dependencies on
  Documenter (`AC-046`, `AC-048` to `AC-053`) stay resolved under their ACs
  above, and `AC-047`'s release follows sign-off as the scope says.

## Progress and Conclusion

- Done this pass, at `6523399`: inputs reconciled with the last pass's
  identities; F-003 rechecked against both of R9's cases on the corrected code
  and docs and resolved; L1 to L8 rechecked; G-2 resolved by pull request 36's
  CI; R11 to R18; every current AC accounted for above.
- Done after the user's five default runs: R19, F-004, Q-1, L10.
- Done after the user's CAPS Grade 3 run: R20, Q-2, and Q-1's CAPS cases and
  ways to fix it.
- Done after the user's verifier runs: R21, L11, L12, and Q-2's ways to fix it;
  then F-005, which the user raised from L12.
- Done after the user's user schema runs: R22, and a second case for F-004.
- Done after the user's edited proposal runs: R23, a third case for F-004, and a
  mapper case for Q-1.
- Done after the user's extra imnci run: R24, with more cases for F-004, Q-1,
  Q-2 and L11.
- Done after the user's extra GPF mathematics run: R25, with more cases for Q-1,
  Q-2 and L11.
- Done after the user's extra GPF reading run: R26, with more cases for Q-1, Q-2
  and L11.
- Done after the user's extra Afrikaans run: R27, with more cases for Q-1, Q-2
  and L11, and L11's token counts.
- Done after the user's CAPS reuse runs: R28.
- Done after the user's second CAPS proposal: R29, with more cases for Q-1, Q-2
  and L11.
- Done after the user's extra Wolof run: R30, with more cases for F-004, Q-1,
  Q-2 and L11.
- Done after the user's decision of 2026-12-04: they raised Q-1 and Q-2 and
  asked for F-004, F-005 and L11 to be fixed in this cycle.
  `Active Work.Request` records the rework, and `BlockedOn` is cleared.
- Gate: does not pass. Status `BLOCKED`. F-004 (P2, `IMPLEMENTATION`, owner
  Developer) and F-005 (P2, `ARCHITECTURE`, owner Architect) are open. Q-1, Q-2
  and L11 are raised as rework. Gap G-1 is open: real runs on the corrected code
  and the user's acceptance remain.
- Routing: `USER_REWORK` to `SCOPING` (`FailureType: SCOPING`), the earliest
  owner the rework invalidates, with recovery frame 1 (`From` and `ResumeAt`
  `REVIEWING_FINAL`, `RerunThrough` `NONE`). Scoper settles with the user how
  Q-1, Q-2 and L11 are fixed, using the ways listed under each, and as the
  frame's owner plans the rerun. That rerun goes through `ARCHITECTING`,
  `DEVELOPING`, `TESTING` and `DOCUMENTING` and carries F-005 (Architect) and
  F-004 (Developer).
- Next action: when the frame returns to `REVIEWING_FINAL`, reconcile the
  changed scope, design, code, tests and docs with this report, recheck F-004
  and F-005 against their failure cases, and read the new real runs.
- Summary: the fix for the `--overwrite` advice works. The error and the docs
  now say `--overwrite --no-pause`, and following that advice replaces the file.
  The code, tests, generated pages, docs site and release setup are in order.
  Your six default runs, CAPS included, gave schemas that pass every check, and
  the CAPS schema holds KGForEdGlobal's five levels. The verifier reviewed two
  saved proposals for one request each and passed both. A schema of yours, or
  your edit of the proposal, is checked before anything is sent, and a good one
  is mapped for one request. Every run is done and read. You raised Q-1 and Q-2
  and asked for the report's two fixes (an empty cell for a root mapping, F-004,
  and no line saying what the verifier did, F-005) and the estimate (L11) to be
  fixed in this cycle, so the work goes back to Scoper, then through design,
  code, tests and docs, before this review resumes and reads new runs. Before
  you merge, give pull request 36 a `feat:` title so that the 0.6.0 release
  starts.
