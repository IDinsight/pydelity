<!-- STANDARDS
Artifact: REVIEW
Cycle: step-5-domain-schema-20261203T231102Z-c1240117
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `step-5-domain-schema-20261203T231102Z-c1240117` `ReviewKind`:
`FINAL_DELIVERABLE` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Entry for this pass: `REVIEWING_FINAL`, cycle mode `STANDARD`, completion
  policy `FULL_DELIVERABLE`, project mode `BROWNFIELD`. `Handoff.Kind: RESUME`
  from `DOCUMENTING`. Recovery frame 1 of the user's rework of 2026-12-05 after
  this review's pass at `7b63b8c` (`Owner` `SCOPING`, `ResumeAt`
  `REVIEWING_FINAL`, `RerunThrough` `DOCUMENTING`) reached its boundary at
  `50c33be` and was popped. Recovery inactive, no outstanding obligations,
  `BlockedOn: NONE` at entry, `BaselineReconciliation` and
  `PendingVerificationCadence` `NONE`. `node .standards/bin/check.mjs` passed at
  entry.
- HEAD `50c33be` (= `origin/tz6/step5`), clean tree. Baseline `ef8fe81` (the
  STANDARDS install on `478c814`, `v0.5.1`). Since the last pass (`7b63b8c`):
  `88dc0c9` and `2b74146` (this report and the route to Scoper), `afa182f`
  (scope), `7ab43e3` and `934a8ba` (design), `4b5a33b` (DEV-014), `b0d3e40`
  (plan), `ad26278` (verification report), `80397e3` (implementation review),
  `50c33be` (README, three docs pages, the handoff notes, the badge script's
  docstring, the documentation record). `src/`, `tests/` and `examples/` are
  unchanged since `7b63b8c`.
- Input identities, SHA-256 (first 16 hex digits): scope `543729780c1c5b9e`,
  design `1cd25f4b54d2c0fd`, plan `96eaa3c0d0f0e52a` (`COMPLETE`, DEV-001 to
  DEV-014 `DONE`, cadence `AFTER_IMPLEMENTATION`, `Current Increment: NONE`),
  verification report `53e993a9050b301b` (`REVERIFY`, `COMPLETE`, `FULL`, target
  `NONE`), implementation review `1d51e774b653a44c` (`COMPLETE`), documentation
  record `1104cebfe63529ad` (`COMPLETE`), `.standards/CONTEXT.md`
  `448c1eaa06ef8cf9` (unchanged), `README.md` `e1a721617c15dc44`,
  `artifacts/next_cycle_inputs.md` `caa6ff5d99a22eda`, `pyproject.toml`
  `c698b7ffc055eed4`, `uv.lock` `a03a058ce589ed0f`, `justfile`
  `30cbcfe681615b70`, `.github/workflows/ci.yml` `00ca2c63f5809f26`,
  `scripts/write_coverage_badge.py` `48fba186ca96295d`, `coverage_badge.svg`
  `df3129a6b5e02102`, `contributing/development.md` `1c935bea63217660`,
  `guides/domain-schema.md` `8b05c9201ca71fe3`, `guides/command-line.md`
  `dfd0b4cdc113b735`. Git trees (first 12 hex digits): `src` `79e03530490b`,
  `tests` `5a9e21b16c91`, `examples` `dd0d5b2d53e8` (all three unchanged),
  `scripts` `8ca633768ddc`, `.github` `5a176c625729`, `docs/src/content/docs`
  `2992a8bae791`. Each matches the identities the plan, the verification
  report, the implementation review and the documentation record give.
- Current acceptance set: `AC-001` to `AC-011`, `AC-013` to `AC-019`, `AC-023`,
  `AC-025`, `AC-027` to `AC-031`, `AC-033`, `AC-034`, `AC-036` to `AC-040`,
  `AC-042` to `AC-065`, `AC-067` to `AC-080`. New since the last pass: `AC-075`
  to `AC-080`. Retired, unchanged: `AC-012`, `AC-020`, `AC-021`, `AC-022`,
  `AC-024`, `AC-026`, `AC-032`, `AC-035`, `AC-041`, `AC-066`.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Inspected in depth this pass: the scope's section 12, its new non-goal and the
  docs bullets `AC-075` and `AC-076`; the design's decision 24, **Test
  coverage**, its criteria and risks; DEV-014's six files and the script's later
  docstring change; the `test` and `clean` recipes; `ci.yml`'s `lint-and-test`,
  `test-py314` and `gate`; `.gitignore` and `.python-version`; the verification
  report's rows and evidence for `AC-075` to `AC-080`; the implementation
  review's seventh pass; the documentation record's coverage rerun; every
  changed passage of the README, the three docs pages and the handoff notes,
  against the code and against the handoff notes at `c27c3d0`, before the trim.
- Not reread this pass: code under `src/` and the generated reference pages,
  unchanged since the last pass read them (R31 to R35 there).
- Session: this conversation was opened by a `/reviewer` invocation and holds no
  authoring history. Reviewer model: Claude Opus 5.5; the authoring models are
  not recorded.
- User style `tony`: DEV-014 removes `omit` outright and adds no alias, fallback
  or setting kept for older runs. Nothing to report under the style.

## Contract and Evidence Assessment

Tester's results are formal evidence; Reviewer checks (R40 onward under
**Checks and Results**) are diagnostics. Since the last pass, no code under
`src/` and no test changed, so its conclusions on `AC-001` to `AC-074` and the
technical criteria under them still apply; the suite passes again (R41).

| Obligation / criterion                                                                                                               | Assessed evidence                                                                                                      | Current disposition                                                                                                                                                                                                       |
| ------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AC-001, AC-002, AC-003, AC-004, AC-005, AC-006, AC-007, AC-008, AC-009, AC-010, AC-011, AC-013, AC-014, AC-015, AC-016, AC-017       | Verification report; implementation review; the last pass's R31 to R33; R41                                            | Supported.                                                                                                                                                                                                                |
| AC-018, AC-019, AC-023, AC-025, AC-027, AC-028, AC-029, AC-030, AC-033, AC-034, AC-036, AC-037, AC-039, AC-040, AC-058, AC-059       | Verification report; implementation review; the last pass's R31 to R33; R41                                            | Supported.                                                                                                                                                                                                                |
| AC-031, AC-060, AC-061                                                                                                               | Verification report; implementation review; R41                                                                        | Supported. F-003 stays resolved.                                                                                                                                                                                          |
| AC-062, AC-063, AC-064, AC-065, AC-067, AC-072, AC-073, AC-074                                                                       | Verification report; implementation review and its probes 10 to 15; R41                                                | Supported in code and tests, and on real documents: every accepted run gives entries for its boxes and printed or position keys (R49 to R55).                                                                             |
| AC-068, AC-069                                                                                                                       | Verification report; the last pass's R33; R41                                                                          | Supported. F-004 and F-005 stay resolved.                                                                                                                                                                                 |
| AC-038, AC-070                                                                                                                       | Verification report; the last pass's R34                                                                               | Supported.                                                                                                                                                                                                                |
| AC-042                                                                                                                               | Verification report; R41 (495 pass, 61 examples)                                                                       | Supported.                                                                                                                                                                                                                |
| AC-043, AC-044 on Linux and Windows                                                                                                  | R46                                                                                                                    | Supported. G-2 resolved: every CI job passed on pull request 38 at `717ec12`, which equals `50c33be` outside `.standards/` (R48).                                                                                         |
| AC-044 on macOS, AC-045                                                                                                              | Verification report: smoke 13 of 13, `uv build`, `twine check --strict` on `b0d3e40`; R40 (no code change since)       | Supported. The 0.6.0-numbered artifacts come from the release.                                                                                                                                                            |
| AC-046                                                                                                                               | `README.md` lines 1 to 40; `pyproject.toml` (only the `dev` group and the coverage settings changed)                   | Supported.                                                                                                                                                                                                                |
| AC-047                                                                                                                               | Release files unchanged; `ci.yml` changed only in `lint-and-test`                                                      | Supported for release readiness. L9 stands: the pull request's squash title must be a `feat:` title.                                                                                                                      |
| AC-048, AC-049, AC-050, AC-051, AC-071                                                                                               | Documentation record; the last pass's R35 and R36; R42, R43                                                            | Supported. L13 resolved.                                                                                                                                                                                                  |
| AC-075                                                                                                                               | R43                                                                                                                    | Supported. Each of the five statements now matches the code.                                                                                                                                                              |
| AC-052, AC-053                                                                                                                       | Documentation record; the last pass's R37; R44                                                                         | Supported. The cycle's entry names the coverage report and badge.                                                                                                                                                         |
| AC-076                                                                                                                               | R44                                                                                                                    | Supported. L14 resolved.                                                                                                                                                                                                  |
| AC-077                                                                                                                               | Verification report (AC-077 row, passing and failing runs in both modes); implementation review's probes; R41          | Supported. One report over both sessions, 83 module rows, then the total; no minimum anywhere.                                                                                                                            |
| AC-078                                                                                                                               | Verification report (AC-078 row); R41; R45 (README)                                                                    | Supported. `just test` writes the committed bytes; the README shows the badge on the line before the docstring badge, so the two render side by side.                                                                     |
| AC-079                                                                                                                               | Verification report (the step run in a scratch clone); implementation review; `ci.yml` read (R45); R46                 | Supported. The step ran and passed on GitHub (R48), so the Linux figure matches the committed 95%.                                                                                                                        |
| AC-080                                                                                                                               | R45                                                                                                                    | Supported.                                                                                                                                                                                                                |
| AC-054, AC-055, AC-056, AC-057                                                                                                       | R49 to R55; R21 to R23 (at d982010) with R40 to R47                                                                    | Pass: all 11 default runs accepted; AC-056 and AC-057 rest on R21 to R23, whose issues are fixed, by the user's choice (G-1).                                                                                             |

Retired `AC-012`, `AC-020`, `AC-021`, `AC-022`, `AC-024`, `AC-026`, `AC-032`,
`AC-035`, `AC-041` and `AC-066` are history only.

## Checks and Results

This pass, from `/Users/tzz/Projects/private/idi/pydelity` on 2026-12-05 at
`50c33be`, clean tree apart from this report, macOS (Darwin 25.6.0), Python
3.13.9 in `.venv`, `coverage` 7.17.3, `pytest-cov` 7.1.0. Commands that use
`uv`, `pnpm` or `gh` ran outside the sandbox, which blocks uv's cache and fails
GitHub's TLS check. Logs are in the session scratchpad (`fr_*.log`).

- **R40.** `git diff 7b63b8c 50c33be`: no change under `src/`, `tests/` or
  `examples/`. Outside `.standards/`, the changes are DEV-014's six files, the
  README, three docs pages and the handoff notes. `git diff 4b5a33b 50c33be` on
  DEV-014's files: only "grey" became "gray" in `_badge_svg`'s docstring (the
  implementation review's L11), so Tester's evidence for the script holds.
- **R41.** `uv run --locked just test`: exit 0 in 52 seconds. 495 passed and 70
  warnings, then 61 examples passed and 1 skipped. One `tests coverage` header
  after the examples, 83 module rows, then
  `TOTAL 12620 426 3270 344 95%`, the totals Tester and the implementation
  review recorded. `coverage_badge.svg` kept its committed bytes and
  `git status` stayed clean; `.coverage` is left and ignored. The recipe's
  failure paths were not run again: the recipe is unchanged since `4b5a33b`, and
  Tester and the implementation review each ran them in both modes.
- **R42.** `ruff check`, `ruff format --check`, `ty check` on
  `scripts src tests`: passed. `interrogate scripts src tests`: 100%, its badge
  unchanged. `uv lock --check`: passed.
  `uv run --locked prek run markdownlint-cli2 --all-files`: Passed. In `docs/`,
  `pnpm run build` exit 0 and `pnpm run check-links` "Checked local links and
  fragments in 40 HTML pages." The tree stayed clean. The reference generator
  was not run again: no code changed since the last pass's R35 showed the
  committed pages are what it makes, and no page under `reference/` changed.
- **R43.** `AC-075`, the docs against the code. `guides/domain-schema.md`: a
  unit is "a paragraph, list, table, figure, form field, piece of code or
  formula", the kinds `reference/document-json.md` gives (`text`, `list`,
  `table`, `figure`, `field`, `code`, `formula`); a unit without its own entry
  goes where "the innermost box that holds it and has an entry in `parts`" puts
  it, as `proposing/prompts.py` and `reference/schema-notes-json.md` say; the
  school-report schema passes "the `keywords`, `keys` and `verbatim` checks, the
  ones a user schema gets", the three `check_user_schema` runs
  (`validators.py` line 1824); a key field "has a `type`, can't be `null`, and
  has `"x-verbatim": true` or an `enum`", the four problems of
  `_printed_key_problems`. `guides/command-line.md`: the summary gives "how many
  units and boxes it places on their own (its entries in `parts`)", which
  `_schema_summary` counts as `len(notes.parts)`. A `grep` of the hand-written
  pages finds none of the old wordings; the remaining "every check" sentences
  are about verifier corrections and assembly, and are accurate.
- **R44.** `AC-076`, `next_cycle_inputs.md` against its text at `c27c3d0`, before
  the trim. 0.4.0's runs: made at `a5882e1`, `neighbor_pages` 0 on the CAPS
  excerpt and the slides and 2 on the CAPS excerpt, as the old text said. Step
  4's 2026-12-01 runs made at `18ed378`. Every item, list entry and table row in
  one place. The CAPS excerpt's verifier run had no heading unit. CAPS Grade 3's
  accepted folder `real-0.5.0b/extra/caps_english_hl_grade_3_128k/` with 1,680
  units, and `..._split_rows/` without `document.json` because its outline used
  up the 32,000-token limit. `c5fdd7a` and `91d6d0c` in the reuse risk. No real
  run has set `max_cost`, under not exercised by real runs. Each matches the old
  text. The cycle's entry (lines 35 to 38) and the repo-setup risks name the
  coverage report and the badge CI checks.
- **R45.** `AC-077` to `AC-080` in the docs. `contributing/development.md`:
  coverage.py among the pinned tools; the `just test` row; one report for the
  tests and the examples together, each module's statements, branches, missed
  lines and branches and percentage, then the total; code a test runs in a child
  process counts (`patch = ["subprocess"]`); no minimum; the total written to
  `coverage_badge.svg`; no report and the badge untouched on a failure; data in
  `.coverage`, which `.gitignore` lists; commit the badge when `just test`
  changes it, since CI runs `just test` on Python 3.13 (`.python-version`) and
  fails "Lint and test" otherwise; the same for a dependency change and a
  Dependabot pull request that moves the figure. Each claim matches the
  `justfile`, `pyproject.toml`, `.gitignore`, `ci.yml` and the owners' evidence.
  `README.md`: the "Test coverage" badge, linked to coverage.py's docs, on the
  line before the docstring badge.
- **R46.** `gh pr list --head tz6/step5 --state all` and
  `gh run list --branch tz6/step5`: pull request 37, a draft, was opened at
  2026-12-05 16:26 UTC and closed at 16:37. CI, Docs and TruffleHog passed on
  `7b63b8c`, `88dc0c9` and `2b74146`; on `2b74146` every CI job passed: "Lint
  and test (Python 3.13)", "Test (Python 3.14)", the wheel on Linux, macOS and
  Windows, and "Lint and test". `src/` and the tests at `2b74146` are today's,
  so that run is evidence for the code under `AC-043` and `AC-044`. Since
  `2b74146`, `ci.yml`, the `test` recipe, the coverage settings, the lock and
  the badge changed, and no pull request is open, so no CI run has used them:
  `just test` with coverage on Linux and on Python 3.14, and the badge step,
  have never run on GitHub (the implementation review's L10).
- **R47.** `pydelity-output/`: the newest `schema_notes.json` is from
  2026-12-04 18:24, before the corrected code (`d639806`, 2026-12-05 09:27). No
  real run uses it.
- **R48.** After the user opened draft pull request 38 (head `717ec12`, this
  report's commit on `50c33be`; `git diff 50c33be 717ec12` outside
  `.standards/` is empty): `gh pr checks 38` and `gh run view 47556145062`.
  Every check passed: "Lint and test (Python 3.13)" with its steps "Run the
  tests" and "Fail if the coverage badge is out of date", "Test (Python 3.14)",
  the wheel on Linux, macOS and Windows, "Lint and test", "Build the docs" and
  "TruffleHog secret scan". G-2 is resolved: `just test` with coverage ran on
  Linux and on Python 3.14, and the badge CI wrote equals the committed one.
- **R49.** The user's first run on the corrected code, at `717ec12`:
  `pydelity data/imnci.pdf -d pydelity-output/real-0.6.0b/default/imnci -y`,
  from a copy of `real-0.6.0/default/imnci` with `schema/`,
  `schema_proposed.json` and `schema_notes.json` deleted. Before it, the PDF's
  SHA-256 and the settings matched all 11 earlier default runs. `run.json`:
  `completed`, no warning; survey, extraction (94 pages), page breaks (93) and
  assembly `reused` at no cost; the schema step one `proposer` request, 521,386
  input tokens (all a cache write), 16,462 output tokens, $2.94 (the earlier
  run's was $3.07). `schema_notes.json`: all ten checks passed on the first
  attempt; 207 of 207 sections mapped, the 13 top-level ones to
  `/properties/parts/items` and the rest to
  `/$defs/section/properties/subsections/items`; `before_first_heading` mapped
  to `/properties/cover`; no entry in `parts`; no issue. No two sections share a
  heading path, so the `heading` key tells siblings apart. `report.html`'s
  Domain schema section shows the source, "207 mapped, 0 left out", "Before the
  first heading: mapped", "0 placed on their own", "0 issues" and "no verifier
  ran". The schema: `cover` (title, subtitle, date, a written logo description,
  `other_text`), `parts` keyed by `heading`, and a recursive `section` with
  `blocks`, `classification_rows` (condition, signs, classify_as, treatment),
  `tables`, `figures`, `footnotes` and `form_fields`, all keyed by `"position"`,
  plus `other_text` and `subsections` keyed by `heading`. Every key field is
  printed: Q-2's made-up keys are gone. The earlier proposal had ten domain
  arrays (classification charts, immunization schedules, follow-up care, age
  band recommendations, recording forms, growth references and others), several
  keyed by fields the model wrote, such as a figure's `description` (Q-3).
- **R50.** The user's second run, at `717ec12`:
  `pydelity data/caps_english_hl_grade_3_fs.pdf -d pydelity-output/real-0.6.0b/default/caps_english_hl_grade_3_fs -y`,
  set up as R49's. `run.json`: `completed`, no warning; the four earlier steps
  `reused` (142 pages, 141 breaks) at no cost; the schema step two `proposer`
  requests, the first 672,174 input tokens (cache write) and 17,137 output,
  $3.70, the second sent back by a check and answered from the cache (672,170
  read) with 10,238 output, $0.42; $4.12 in all (the earlier run's was $3.60).
  The kept answer passed all ten checks; the notes record two attempts but not
  which check the first answer failed. 78 of 78 sections mapped, none left out;
  `before_first_heading` to `/properties/publication`; one part,
  `u-p0027-002` (the skills overview table, PDF pages 28 to 35, inside "DAILY
  PROGRAMME: GRADE R"), to `/properties/skills_overview/items`; no issue. Both
  of Q-1's unreached places on CAPS, the cover and the skills overview, are now
  reached. No two sections share a heading path, and the 50 sections mapped to
  the flat `policy_sections` array, keyed by `heading`, have 50 different
  headings. `report.html` shows "78 mapped, 0 left out", "1 placed on its own",
  the part's row with its path, "0 issues" and "no verifier ran". The schema
  models the curriculum, not the outline: `publication`, `foreword`,
  `contents_entries`, `policy_sections` (keyed by `heading`, with a
  `parent_heading`), `grade_r_daily_programme`, `skills_overview` (keyed by
  `skill_area` and `grade`), `grade_plans` (keyed by `grade`), `glossary`
  (entries keyed by `term`). A `GradePlan` holds contact times, `resources`
  (keyed by `category`) and `term_requirements`, keyed by `term` and
  `skill_area`; a `TermRequirement` holds `content_groups` (keyed by
  `"position"`, each a `heading`, a `subheading`, `guidance` and `items`, the
  bulleted statements as verbatim strings) and its informal and formal
  assessment. Against KGForEdGlobal's hierarchy (`kgs.as` in
  `config_english_curriculum.json`, read only): Grade is `GradePlan.grade`; Term
  and Skill Area are one record, `TermRequirement`, keyed by both, not two
  nested levels; Sub-strand is a content group's `heading` or `subheading`;
  Skill is a string of a content group's `items`, not an object with a key.
  Grade R's outline has its terms and skill areas as headings, which map to
  `term_requirements`; Grades 1 to 3's outline has none, so their tables sit in
  each grade's section, mapped to `grade_plans`, which reaches
  `TermRequirement`; projection would read the term and skill area from each
  table's banner, as KGForEdGlobal's instructions do. Every key field is printed
  (Q-2). The earlier proposal had `guidance_sections`,
  `instructional_time_tables`, `language_time_allocation` and
  `assessment_requirements` where this one has `policy_sections`.
- **R51.** The user's third run, at `717ec12`:
  `pydelity data/afrikaans_math_grade_1_term_1.pdf -d pydelity-output/real-0.6.0b/default/afrikaans_math_grade_1_term_1 -y`,
  set up as R49's. `run.json`: `completed`, no error; the four earlier steps
  `reused` (257 pages, 256 breaks) at no cost; the schema step one `proposer`
  request, 825,625 input tokens (822,539 a cache write, 3,082 a cache read),
  26,840 output tokens, $4.65 (the earlier run's was $4.59). No review entry
  from the schema step. `schema_notes.json`: all ten checks passed on the first
  attempt; 213 of 216 sections mapped, three left out with reasons (the
  contents page and two blank "Onderwysersnotas" pages); `before_first_heading`
  to `/properties/publication`; 32 parts, 27 to
  `/properties/classroom_resources_checklist/items` and 5 to
  `/properties/publication`; no issue. `report.html` shows "213 mapped, 3 left
  out", "32 placed on their own", "0 issues" and "no verifier ran". The schema
  models the guide: `publication`, `guide_sections` (keyed by `heading`),
  `support_materials` (`name`), `classroom_resources_checklist`
  (`name_afrikaans`), `weekly_timetables` and `term_plans` (`title`),
  `week_overviews` (`title`, one record per language, with the lesson plan
  keyed by `day`), `daily_lessons` (`"position"`, with photo sequences, teacher
  notes and worksheets), `assessment_plans`, `oral_practical_checklists` and
  `written_assessments` (`title`). Every key field is printed or
  `"position"`; the earlier proposal had eleven keys the model wrote, such as
  `week_number`, `day_number` and `step_number` (Q-2). The 20 week headings
  mapped to `week_overviews` (ten weeks, each in Afrikaans and English) are
  distinct, as are the checklists' and written assessments' titles. Two lesson
  headings repeat ("Getalkombinasies van 5", "Posisie en rigting"), and
  `daily_lessons` is keyed by position, so they stay apart. One change from the
  earlier proposal: lessons no longer nest under their week; a lesson carries
  `week_number` and `day_number` as integers the model writes, not as keys, and
  its heading path names its week.
- **R52.** The user's fourth run, at `717ec12`:
  `pydelity data/gpf_math.pdf -d pydelity-output/real-0.6.0b/default/gpf_math -y`,
  set up as R49's. `run.json`: `completed`, no error; the four earlier steps
  `reused` (183 pages, 182 breaks) at no cost; the schema step one `proposer`
  request, 816,163 input tokens (816,159 a cache write), 8,341 output tokens,
  $4.25 (the earlier run's was $4.30). No review entry from the schema step.
  `schema_notes.json`: all ten checks passed on the first attempt; 48 of 49
  sections mapped, the table of contents left out with a reason;
  `before_first_heading` to `/properties/publication`; three parts, the back
  cover's units on PDF page 182, to `/properties/publication`; no issue.
  `report.html` shows "48 mapped, 1 left out", "3 placed on their own", "0
  issues" and "no verifier ran". The schema follows the framework's own
  tables: `publication`, `narrative_sections` (keyed by `heading`, figures by
  `caption`), `contributor_groups` (`name`), `acronyms` (`acronym`),
  `proficiency_levels` (`level`, Table 1), `gpf_structure` (Table 2,
  subconstructs keyed by `subconstruct_code`, grade marks by `grade` with a
  `mark` enum of `x`, `a` and `see integers`), `key_knowledge_skills` (Table 3,
  keyed by `code`), `meets_descriptors` (Table 4, `"position"`),
  `grade_descriptor_tables` (Table 5, keyed by `grade`, rows by `"position"`)
  and `glossary` (`term`). The one figure in a narrative section, Figure 1 on
  PDF page 8, has a printed caption. Every key field is printed or
  `"position"`; the earlier proposal had nine keys the model wrote, such as
  `grade`, `skill_id` and figures keyed by `description` (Q-2).
- **R53.** The user's fifth run, at `717ec12`:
  `pydelity data/gpf_reading.pdf -d pydelity-output/real-0.6.0b/default/gpf_reading -y`,
  set up as R49's. `run.json`: `completed`, no error; the four earlier steps
  `reused` (194 pages, 193 breaks) at no cost; the schema step one `proposer`
  request, 775,280 input tokens (772,194 a cache write, 3,082 a cache read),
  16,553 output tokens, $4.19 (the earlier run's was $4.25). No review entry
  from the schema step. `schema_notes.json`: all ten checks passed on the first
  attempt; 101 of 102 sections mapped, the table of contents left out with a
  reason; `before_first_heading` to `/properties/publication`; four parts, the
  two units of Table 1 on PDF page 14 (no heading of their own) to
  `/properties/proficiency_levels/items` and two back cover units on page 193
  to `/properties/publication`; no issue. `report.html` shows "101 mapped, 1
  left out", "4 placed on their own", "0 issues" and "no verifier ran". The
  schema follows the framework as GPF math's does (Tables 1 to 5, narrative
  sections, contributors with a `group` enum of the five printed group
  headings, acronyms, glossary), plus its three appendices:
  `listening_examples` (Appendix A, keyed by `heading`), `complexity_grades`
  (Appendix B, features and text types keyed by their printed names, example
  texts by `heading`) and `example_item_sets` (Appendix C, item tables keyed by
  `caption`). Table 5's descriptors are keyed by `code`; each printed code
  carries its level (`C1.1.1_P`, `C1.1.1_M`, `C1.1.1_E`), so codes are distinct
  within a grade. Every Appendix C table has a printed caption, distinct within
  its grade, and no two sections share a heading path. Appendix A's example
  texts map to the grade's `listening_examples` record, which holds them in
  `example_texts`, where Appendix B's map to `example_texts` directly; both
  reach the same place once projection merges by `heading`. Every key field is
  printed or `"position"`, in 30 keyed arrays; the earlier proposal had ten
  arrays keyed by fields the model wrote, such as `grade` and figures by
  `description` (Q-2).
- **R54.** The user's sixth run, at `717ec12`:
  `pydelity data/math_wolof_OA_fixed.pdf -d pydelity-output/real-0.6.0b/default/math_wolof_OA_fixed -y`,
  set up as R49's. `run.json`: `completed`, no error; the four earlier steps
  `reused` (59 pages, 58 breaks) at no cost; the schema step one `proposer`
  request, 219,447 input tokens (216,361 a cache write, 3,082 a cache read),
  9,292 output tokens, $1.27 (the earlier run's was $1.24). No review entry
  from the schema step. `schema_notes.json`: all ten checks passed on the first
  attempt; 56 of 59 sections mapped, the three "PLANIFICATION DES
  APPRENTISSAGES" headings left out as part headings with no content of their
  own; `before_first_heading` to `/properties/cover`; no part; no issue.
  `report.html` shows "56 mapped, 3 left out", "0 placed on their own", "0
  issues" and "no verifier ran". The schema models the bilingual framework:
  `cover`, `competence_framework` (cycle and stage competences, each in Wolof
  and French), `basic_competences` (Tableau 1, keyed by `domain_label`),
  `domains` (keyed by `domain_name`, with `stage_objectives` keyed by
  `palier`), `planning_tables` (Tableaux 2 and 3, keyed by `caption`, rows by
  `period_label`) and `punctual_learning_tables` (Tableaux 4 to 27, keyed by
  `caption`, rows by `"position"`). The keys hold on the printed text: paliers
  are numbered 1 to 6 across CE1 and CE2 within each domain, so `palier` is
  distinct; all 27 tables carry distinct printed captions; the 29 first cells
  of each planning table ("Palier 1", "Semaine 1" and so on) are distinct.
  Every key field is printed or `"position"`; the earlier proposal had two
  keys the model wrote, `palier_number` and a row `sequence` (Q-2).
- **R55.** The user's last five default runs, at `717ec12`, on
  `tests/fixtures/pdfs/` into `pydelity-output/real-0.6.0b/default/<stem>`, set
  up as R49's. Each `run.json`: `completed`, no error, no warning, the earlier
  steps `reused` (the gazette's one page has `page_breaks` `skipped`), no
  review entry from the schema step, "no verifier ran" in `report.html`, no
  issue in `schema_notes.json`. Each sends the PDF by upload.
  - `bls_navigating_slides` (16 pages): one request, $0.38 (earlier $0.29).
    Ten checks passed on the first attempt; 28 of 28 sections mapped;
    `before_first_heading` null, correctly, since the first unit is the title
    slide's heading; six parts, the callout boxes of example questions on six
    slides, to `detail_slides`' `example_questions`. The schema: title slide,
    division overview, subject areas holding overview slides and their detail
    slides (keyed by printed `title`), programs (`name`), program and
    presenter contacts (`name`); "Where do I start?" maps to the root
    `other_text`.
  - `irs_form_w9` (6 pages): one request, $0.47 (earlier $0.46). Ten checks
    passed on the first attempt; 24 of 24 sections mapped;
    `before_first_heading` to `/properties/form_info`; 16 parts: four tables
    without headings of their own (the line 3a rules, the payment exemption
    chart, the two name and number tables) to their arrays, and twelve running
    header lines to `form_info`. The schema: `form_info`, `taxpayer_form`
    (lines 1 to 7, a `line_3a_tax_classification` enum of the printed boxes,
    Parts I and II, the certification statements keyed by `marker`),
    `instruction_sections` (keyed by `heading`; its 19 headings are distinct),
    `line_3a_classification_rules`, `line_4_exemption_codes` and
    `name_and_number_guide`, keyed by printed first cells, which do not repeat
    within their tables.
  - `irs_pub1_arabic` (2 pages, right to left) and
    `irs_pub1_chinese_simplified` (2 pages): one request each, $0.21 and
    $0.16 (earlier $0.19 and $0.17). Ten checks passed on the first attempt;
    24 of 24 sections mapped; `before_first_heading` null, correctly, since
    the first unit of each is the title heading; three parts, the mission
    statement box and the footer, to the mission statement and the
    publication. Both schemas have English property names and printed values:
    publication, the bill of rights (rights keyed by their printed number),
    the mission statement and the examinations, appeals, collections and
    refunds topics keyed by `heading`; Arabic adds `tax_information` keyed by
    resource `name`.
  - `japan_official_gazette_2019_extra_9` (1 page): two requests, the second
    sent back by a check, $0.16 in all (earlier also two, $0.14). The kept
    answer passed all ten checks; as on CAPS (R50), the notes record two
    attempts but not which check the first answer failed, since a kept
    answer's checks record only its own failures (`SchemaCheckResult`, as the
    design defines it). 5 of 5 sections mapped; `before_first_heading` to
    `/properties/issue`; five parts, the four promulgation lines before the
    first heading to the order's `promulgation` and the closing signatures to
    its `signatories`. The schema: the issue's masthead, `cabinet_orders`
    keyed by `order_number` (政令第百四十三号) with countersignatories keyed
    by `title` and `name`, and `notices` keyed by `notice_number` with the
    announced era names keyed by `era_name`.
  - Keys: every key field in the five schemas is printed or `"position"`. The
    earlier proposals had four keys the model wrote, on the slides
    (`slide_number`), Arabic (`number`) and Chinese (`number`,
    `document_type`) (Q-2).

Earlier passes, kept for history:

- **R31 to R39**, at `7b63b8c`: R31, R33, R34 and R35 still apply, since the
  code and the generated pages they read are unchanged. R32 is superseded by R41
  and R42, R36 and R37 by R43 and R44 for the passages fixed since, R38 by R46
  and R39 by R47. Their full text is in this report at `2b74146`.
- **R11 to R30**, at `6523399` and the user's real runs at `d982010`:
  superseded, as the last pass recorded. They remain the evidence for Q-1, Q-2,
  F-004, F-005 and L11. Their full text is in this report at `951e3ce`.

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
- **Reassessment:** Resolved at `6523399` (R13 there). Still resolved at
  `50c33be`: the code behind it is unchanged since `087c63b`, and Tester's
  `overwrite` cases pass (R41).

### F-004 — The report shows an empty cell for a section mapped to the schema's root

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** `src/pydelity/report/html.py` `_schema_section`, the rows of
  the Sections table, at `d982010`. Design **Report** and decision 11. Then
  `AC-041`, now `AC-068`.
- **Failure case:** the user's default run of `irs_pub1_arabic.pdf` (R19). The
  proposer mapped the top section to `""`, the whole schema, and `report.html`
  showed that row with an empty "Schema path or reason" cell. Other runs (R22,
  R23, R24, R30) had such rows too.
- **Impact:** the reader could not tell a section mapped to the whole schema
  from one with no path and no reason.
- **Evidence:** the Arabic `report.html` row and `schema_notes.json`
  (`"path": ""`, `"reason": null`); no test mapped a section to `""`.
- **Smallest correction:** show a root mapping as `_schema_place` names it ("the
  root", as code), and cover it with a report case.
- **Reassessment:** Resolved at `7b63b8c` (R33 there). Still resolved at
  `50c33be`: `report/html.py` and its tests are unchanged and pass (R41).

### F-005 — The report does not say whether the domain schema's verifier ran or what it did

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** scope section 7 and design **Report** at `d982010`;
  `src/pydelity/report/html.py` `_schema_section`. Then `AC-056` with `AC-041`
  and `AC-059`, now `AC-069`.
- **Failure case:** the user's verifier runs (R21). The CAPS and Arabic reports'
  Domain schema sections read the same as the default runs', with nothing about
  the review.
- **Impact:** a reader could not tell a reviewed schema from one never reviewed,
  nor that the schema in use was the verifier's correction.
- **Evidence:** both runs' `schema_notes.json` had `verified: true` and the
  answer record's `verification`; their reports had no line for it.
- **Smallest correction:** the design adds the verifier's result to the section,
  Developer shows it as the other steps word theirs, Tester covers off, passed
  and corrected, Documenter describes it.
- **Reassessment:** Resolved at `7b63b8c` (R33 there). Still resolved at
  `50c33be`: the code, its tests and the three guides describing it are
  unchanged, and the tests pass (R41).

New material findings in this pass: none.

## Questions, Limitations, and Later Dependencies

- **G-1 (`AC-054` to `AC-057`): resolved.** All 11 default runs on the
  corrected code are made and read (R49 to R55), and on 2026-12-05 the user
  accepted every one: CAPS as close enough to KGForEdGlobal's levels (Q-4),
  imnci after examples of its outline-shaped schema (Q-3), then Afrikaans, GPF
  math, GPF reading, Wolof math and the five test PDFs. That covers `AC-054`'s
  document kinds (Arabic, Chinese and Japanese, the W-9, the slides, CAPS) and
  `AC-055`. The user then decided that no more runs are needed, so the
  verifier, user schema and edited proposal runs were not made again on the
  corrected code, as the scope's assumptions had planned. `AC-056` and
  `AC-057` rest on the runs of 2026-12-04 at `d982010`: the verifier on CAPS
  and Arabic (R21), a user schema that fails and one that passes on CAPS
  (R22), and an edited W-9 proposal (R23). The issues the user raised from
  them, F-005 (the report did not say whether the verifier ran) and Q-2 (keys
  the document does not print, with either key form allowed in a user schema
  or an edit), are fixed and verified by tests (R40 to R47), not by a new real
  run. `Active Work.BlockedOn` is cleared.
- **G-2 (`AC-043`, `AC-044` on Linux and Windows, `AC-079`): resolved** (R48).
- **Q-3 (`AC-054`, `AC-055`): settled.** On 2026-12-05, after examples of the
  differences (the immunization schedule as a table of string rows, follow-up
  care as labeled blocks, classification rows without the row color), the user
  accepted the imnci run. As first recorded: the imnci
  proposal is a tree of the document's headings (`parts` and `subsections` of
  one `section` type) with general content arrays, where the earlier proposal
  modelled the booklet's subject matter (charts by condition, schedules by age,
  follow-up care, recording forms). The scope lets the model choose the record
  types and gives Grade, Term, Skill Area, Sub-strand and Skill as the example
  for a curriculum. Only `classification_rows` names a record of the subject
  here. Every check passes and nothing in the code forces this shape, so it is
  not a defect on its own. One possible reason: mapping every section and
  reaching every record type is easiest with a schema that copies the outline.
  CAPS (R50) does not repeat it: its schema models grades, terms, skill areas
  and their content under the same rules, so the imnci shape is the model's
  reading of that booklet, not one the checks force. Q-3 now concerns imnci
  alone.
- **Q-4 (`AC-055`): settled.** On 2026-12-05 the user accepted the CAPS run as
  close enough. As first recorded: how the CAPS
  proposal holds KGForEdGlobal's five levels (R50). Grade, and Sub-strand as a
  content group's `heading` or `subheading`, have their own places. Term and
  Skill Area share one record keyed by both, so an adapter groups by `term` to
  get the Term level. Each Skill is a verbatim string in a list, told apart by
  its place, as the brief's adapter allows for "unkeyed leaves". Whether this
  matches the hierarchy closely enough is the user's call under `AC-055`.
- **Q-1, Q-2 (`AC-054`, `AC-055`) and L11 (`AC-038`): settled** by the user's
  rework of 2026-12-04, as the last pass recorded. Whether models reach every
  record type and pick printed keys on real documents is for G-1's runs.
- **L13: resolved** (R43). **L14: resolved** (R44).
- **L15 (non-material), `AC-076`:** in the handoff notes, the restored sentences
  on the CAPS excerpt's verifier run (no heading unit, seen on 2026-12-01) and
  on every item, list entry and table row being in one place sit in a list
  introduced by "The user accepted the 2026-12-02 runs". The list already holds
  findings from both days and names the date where the two differ, the
  sentences match the old text, and nothing projection or a later run needs
  depends on which day each was seen.
- **L6 (non-material), `AC-050`:** `reference/schema-checks.md` still says every
  proposed schema has a root `other_text`, while a kept proposal still lacking
  it after the retries is used and listed. Unchanged; the guide states the
  exception.
- **L9 (non-material), `AC-047`:** the pull request's squash commit needs a
  non-breaking `feat:` title, such as "feat: propose or check a domain schema
  for the document", for release-please to open 0.6.0. Set at merge, after
  sign-off.
- **L16 (non-material), `AC-053`:** the handoff notes' real-run costs for step
  5 are those of the first runs of 2026-12-04, before the fixes, where step 4's
  line gives its accepted runs. The accepted runs of 2026-12-05 cost within a
  few cents of them ($0.16 to $0.47 on the five test PDFs, $1.27 to $4.65 on 59
  to 257 pages, $4.12 on CAPS Grade 3 with one retry), and the notes describe
  the cycle, its release, its records, the user decisions and the work pushed
  later as `AC-053` asks. Not recorded: that the verifier, user schema and
  edited proposal last ran with real models before the key and reach fixes.
  Projection's cycle makes its own real runs, so nothing it relies on is
  missing.
- The implementation review's limitations L1 to L6, L8 to L10 and L12 stand as
  it recorded them, non-material. Its L11 is resolved (R40).

## Progress and Conclusion

- Done this pass, at `50c33be`: inputs reconciled with the last pass's
  identities and the rework's records; every current AC accounted for, the new
  `AC-075` to `AC-080` included; F-003, F-004 and F-005 rechecked; L13 and L14
  resolved; R40 to R47.
- After this pass: the user opened pull request 38, whose CI resolves G-2 (R48),
  and made the first default runs on the corrected code, imnci (R49), raising
  Q-3, and CAPS (R50), raising Q-4. The user accepted CAPS, settling Q-4, then
  imnci after examples of Q-3's differences, settling Q-3. The user accepted
  the third run, Afrikaans (R51), the fourth, GPF math (R52), and the fifth,
  GPF reading (R53), and the sixth, Wolof math (R54). The five test PDF runs
  (R55) are read. The user runs the rest one at a time, each read
  before the next.
- Then the user accepted the five test PDF runs and decided that no more runs
  are needed, which resolves G-1 with `AC-056` and `AC-057` resting on R21 to
  R23. Nothing outside `.standards/` has changed since `50c33be` (`git diff
  --stat 50c33be -- . ':!.standards'` is empty at `717ec12` and in the working
  tree), so every identity and check above still applies.
- Gate: passes. Status `COMPLETE`. No open finding, no open gap, no blocking
  question; every current AC and relevant technical criterion has current
  evidence. Next: Synchronizer. The two gaps as first recorded, now resolved:
  - **G-1:** with the user's own keys and real Anthropic models, on the code at
    `d639806` or later (`src/` is the same through `50c33be`): copy the earlier
    run folders into a new folder (such as `pydelity-output/real-0.6.0b/`) and,
    in each copy, delete `schema_proposed.json`, `schema_notes.json` and
    `schema/` (an old `schema_proposed.json` would otherwise count as an edit
    and be mapped). Then run with default settings on `irs_pub1_arabic`
    (two-column right to left), `irs_pub1_chinese_simplified` or the Japanese
    gazette, `irs_form_w9`, `bls_navigating_slides` and
    `caps_english_hl_grade_3_fs` (compared with KGForEdGlobal's Grade, Term,
    Skill Area, Sub-strand and Skill); once with `inputs/schema-verify.yaml`;
    once with `--schema` (such as `inputs/caps_user_schema.json`); and once with
    an edit of a proposal the corrected code made (such as the W-9's). The
    earlier steps are reused at no cost; the earlier runs' prices put this set
    at about $9, or $12 with the verifier on CAPS, and more if the new checks
    send proposals back. Then review the schemas, notes, review lists and
    reports and accept them or raise issues.
  - **G-2:** open a pull request for `tz6/step5` into `main` (a draft is
    enough) and leave it open until CI finishes on `50c33be` or a later head
    that this review then reads, or let Reviewer open it.
- Next action: none for Reviewer unless Synchronizer finds that an assessed
  input changed.
- Summary: the final review passes. The coverage work and the doc fixes hold
  up, CI passed on pull request 38, and nothing is wrong. You made the 11
  default runs again on the corrected code and accepted each one. Every
  schema passed all ten checks, nine on the first answer and CAPS and the
  Japanese gazette after one retry. Every key is now printed text or
  position, where the earlier runs had 51 keys the model wrote. The covers,
  boxes and tables without a heading of their own are placed. Most schemas
  model their document's subject; imnci's copies its headings, which you
  accepted. You chose not to repeat the verifier, user schema and edited
  proposal runs: they rest on the runs of 2026-12-04, whose two issues are
  fixed and tested. The handoff notes still give the first runs' costs, which
  the accepted runs match within a few cents (L16, not material).
