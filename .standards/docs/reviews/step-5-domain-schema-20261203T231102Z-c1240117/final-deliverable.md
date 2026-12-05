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
| AC-001 to AC-011, AC-013 to AC-019, AC-023, AC-025, AC-027 to AC-030, AC-033, AC-034, AC-036, AC-037, AC-039, AC-040, AC-058, AC-059 | Verification report; implementation review; the last pass's R31 to R33; R41                                            | Supported.                                                                                                                                                                                                                |
| AC-031, AC-060, AC-061                                                                                                               | Verification report; implementation review; R41                                                                        | Supported. F-003 stays resolved.                                                                                                                                                                                          |
| AC-062, AC-063, AC-064, AC-065, AC-067, AC-072, AC-073, AC-074                                                                       | Verification report; implementation review and its probes 10 to 15; R41                                                | Supported in code and tests. Whether models give useful entries and printed keys on real documents is G-1 (`AC-054` to `AC-057`).                                                                                         |
| AC-068, AC-069                                                                                                                       | Verification report; the last pass's R33; R41                                                                          | Supported. F-004 and F-005 stay resolved.                                                                                                                                                                                 |
| AC-038, AC-070                                                                                                                       | Verification report; the last pass's R34                                                                               | Supported.                                                                                                                                                                                                                |
| AC-042                                                                                                                               | Verification report; R41 (495 pass, 61 examples)                                                                       | Supported.                                                                                                                                                                                                                |
| AC-043, AC-044 on Linux and Windows                                                                                                  | R46                                                                                                                    | Gap G-2, narrowed: CI passed on `2b74146`, whose `src/` and tests are today's, but no CI run uses the current workflow and test recipe.                                                                                   |
| AC-044 on macOS, AC-045                                                                                                              | Verification report: smoke 13 of 13, `uv build`, `twine check --strict` on `b0d3e40`; R40 (no code change since)       | Supported. The 0.6.0-numbered artifacts come from the release.                                                                                                                                                            |
| AC-046                                                                                                                               | `README.md` lines 1 to 40; `pyproject.toml` (only the `dev` group and the coverage settings changed)                   | Supported.                                                                                                                                                                                                                |
| AC-047                                                                                                                               | Release files unchanged; `ci.yml` changed only in `lint-and-test`                                                      | Supported for release readiness. L9 stands: the pull request's squash title must be a `feat:` title.                                                                                                                      |
| AC-048, AC-049, AC-050, AC-051, AC-071                                                                                               | Documentation record; the last pass's R35 and R36; R42, R43                                                            | Supported. L13 resolved.                                                                                                                                                                                                  |
| AC-075                                                                                                                               | R43                                                                                                                    | Supported. Each of the five statements now matches the code.                                                                                                                                                              |
| AC-052, AC-053                                                                                                                       | Documentation record; the last pass's R37; R44                                                                         | Supported. The cycle's entry names the coverage report and badge.                                                                                                                                                         |
| AC-076                                                                                                                               | R44                                                                                                                    | Supported. L14 resolved.                                                                                                                                                                                                  |
| AC-077                                                                                                                               | Verification report (AC-077 row, passing and failing runs in both modes); implementation review's probes; R41          | Supported. One report over both sessions, 83 module rows, then the total; no minimum anywhere.                                                                                                                            |
| AC-078                                                                                                                               | Verification report (AC-078 row); R41; R45 (README)                                                                    | Supported. `just test` writes the committed bytes; the README shows the badge on the line before the docstring badge, so the two render side by side.                                                                     |
| AC-079                                                                                                                               | Verification report (the step run in a scratch clone); implementation review; `ci.yml` read (R45); R46                 | Supported locally. Part of G-2: the step has not run on GitHub.                                                                                                                                                           |
| AC-080                                                                                                                               | R45                                                                                                                    | Supported.                                                                                                                                                                                                                |
| AC-054, AC-055, AC-056, AC-057                                                                                                       | None on the corrected code (R47)                                                                                       | Gap G-1: the scope rests acceptance on the user's review of real runs, made again on the corrected code.                                                                                                                  |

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

- **G-1 (`AC-054` to `AC-057`): open, blocking.** No real run uses the corrected
  code (R47). The scope rests acceptance on the user's review of real Anthropic
  runs made again on the corrected code. Required user action: see **Progress
  and Conclusion**. Recorded in `Active Work.BlockedOn`.
- **G-2 (`AC-043`, `AC-044` on Linux and Windows, `AC-079`): open, blocking,
  narrowed.** CI passed on `2b74146` for today's code and tests (R46). What
  remains is a CI run of the current workflow and test recipe: `just test` with
  coverage on Linux and on Python 3.14, and the badge step, whose figure must
  match the committed 95%. Required user action: see **Progress and
  Conclusion**. Recorded in `Active Work.BlockedOn`.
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
- **After G-1:** each earlier cycle's handoff notes record its accepted real
  runs. Once the user accepts the new runs, Reviewer checks whether `AC-053`
  ("describes this cycle as it does the earlier ones") needs their outcomes
  recorded, which would be Documenter's.
- The implementation review's limitations L1 to L6, L8 to L10 and L12 stand as
  it recorded them, non-material. Its L11 is resolved (R40).

## Progress and Conclusion

- Done this pass, at `50c33be`: inputs reconciled with the last pass's
  identities and the rework's records; every current AC accounted for, the new
  `AC-075` to `AC-080` included; F-003, F-004 and F-005 rechecked; L13 and L14
  resolved; R40 to R47.
- Gate: does not pass. Status `BLOCKED`. No open finding. Two evidence gaps
  remain, both needing the user, recorded in `Active Work.BlockedOn`:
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
- Next action: when the user reports, read each new run folder (`run.json`,
  `cost.jsonl`, `schema_notes.json`, `schema_proposed.json`, `schema/`,
  `report.html`) against the code, as R19 to R30 did; read the pull request's
  CI; record the user's acceptance or route the issues they raise; then recheck
  these inputs and apply the gate.
- Summary: the coverage work and the doc fixes hold up. `just test` prints one
  coverage table and a 95% total, writes the badge, and leaves the badge alone
  when a test fails; CI is set to fail a pull request whose badge is out of
  date. The five wording slips are fixed, and the handoff notes have back the
  details the trim dropped, now correct. Nothing new is wrong. Two things are
  still missing before this review can pass: real runs on the corrected code,
  which only you can make and accept, and one CI run on the current commit,
  which needs an open pull request. The last CI run, on `2b74146`, passed but
  came before the coverage changes.
