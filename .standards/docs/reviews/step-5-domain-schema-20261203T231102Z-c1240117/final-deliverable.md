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
  from `DOCUMENTING`. Recovery frame 1 of the user's rework of 2026-12-04
  (`Owner` `SCOPING`, `RerunThrough` `DOCUMENTING`) reached its boundary at
  `c27c3d0` and was popped. Before this review started, the user's rework of
  2026-12-05 (trim `artifacts/next_cycle_inputs.md`) pushed a new frame 1
  (`Owner` `DOCUMENTING`, `RerunThrough` `NONE`), which Documenter popped at
  `7b63b8c`. Recovery inactive, no outstanding obligations, `BlockedOn: NONE` at
  entry, `BaselineReconciliation` and `PendingVerificationCadence` `NONE`.
  `node .standards/bin/check.mjs` passed at entry.
- HEAD `7b63b8c` (= `origin/tz6/step5`), clean tree. Baseline `ef8fe81` (the
  STANDARDS install on `478c814`, `v0.5.1`). The last pass assessed `6523399`
  and then the user's real runs at `d982010`. Since then: `951e3ce` (this
  report, the route to Scoper), `127ba33` and `54a1801` (scope), `2e94f4e` and
  `fde8a44` (design), `e9dfb98` (plan), `461f34e`, `06d71f5`, `c88b5b5`,
  `1f75ef0` and `d639806` (source), `1839201` and `613d0a3` (tests and the
  verification report), `b251709`, `571e2e7` and `b24185b` (the implementation
  review), `c27c3d0` (README, ten docs pages, docstrings, the regenerated
  reference pages, `next_cycle_inputs.md`, the documentation record) and
  `7b63b8c` (the trim of `next_cycle_inputs.md`).
- Input identities, SHA-256 (first 16 hex digits): scope `956c74b3ee8e32d6`,
  design `d0e1d1683ef4bd8b`, plan `e66fc228ab7f24e2` (`COMPLETE`, every step
  `DONE`, cadence `AFTER_IMPLEMENTATION`, `Current Increment: NONE`),
  verification report `dacc5e1ed5a95f2c` (`REVERIFY`, `COMPLETE`, `FULL`, target
  `NONE`), implementation review `7d9e39804b5039c8` (`COMPLETE`), documentation
  record `cdd58ab40e60173f` (`COMPLETE`), `.standards/CONTEXT.md`
  `448c1eaa06ef8cf9` (unchanged), `README.md` `616dfd229df36bc8`,
  `artifacts/next_cycle_inputs.md` `40d1cb4e35648bc1`, `pyproject.toml`
  `31d91fb54c0ad9c9` (unchanged), `uv.lock` `f986a4fdceff0ecf` (unchanged since
  `6523399`). Git trees (first 12 hex digits): `src` `79e03530490b`, `tests`
  `5a9e21b16c91`, `scripts` `dfe8e681e093`, `examples` `dd0d5b2d53e8`
  (unchanged), `.github` `704d53b0d000` (unchanged), `docs/src/content/docs`
  `5fa68548615c`.
- Current acceptance set: `AC-001` to `AC-011`, `AC-013` to `AC-019`, `AC-023`,
  `AC-025`, `AC-027` to `AC-031`, `AC-033`, `AC-034`, `AC-036` to `AC-040`,
  `AC-042` to `AC-065`, `AC-067` to `AC-074`. Retired since the last pass:
  `AC-012`, `AC-020`, `AC-021`, `AC-022`, `AC-024`, `AC-026`, `AC-041`,
  `AC-066`, with `AC-032` and `AC-035` from before.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Inspected in depth this pass: the scope's rework (items 2, 3, 7, 10 and 11,
  the non-goals and assumptions); the design's decisions 11, 17 and 23, the
  technical criteria for `AC-068` to `AC-070`, and the risk on output folders
  from earlier builds; `_schema_section`, `_schema_entry`, `_schema_path`,
  `_answers_verifier` and `_schema_place` in `src/pydelity/report/html.py`
  against this report's F-004 and F-005; `estimate_schema`'s docstring; every
  source change since the implementation review's pass at `613d0a3`; the
  implementation review's sixth pass; the documentation record and its three
  reruns. Two read-only helper agents read the changed docs against the code and
  the trimmed handoff notes against the version before; this pass checked each
  of their claims before relying on it (R36, R37).
- Session: this conversation was opened by a `/reviewer` invocation and holds no
  authoring history. Reviewer model: Claude Opus 5.5; the authoring models are
  not recorded.

## Contract and Evidence Assessment

Tester's results are formal evidence; Reviewer checks (R31 onward under **Checks
and Results**) are diagnostics. Since the implementation review's pass at
`613d0a3` the source changed only in docstrings (R31), so its code and test
conclusions, and the technical criteria it checked under each AC, still apply.

| Obligation / criterion                                                                                                               | Assessed evidence                                                                                                                      | Current disposition                                                                                                                                                            |
| ------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| AC-001 to AC-011, AC-013 to AC-019, AC-023, AC-025, AC-027 to AC-030, AC-033, AC-034, AC-036, AC-037, AC-039, AC-040, AC-058, AC-059 | Verification report rows; implementation review sixth pass and probes 10 to 15; R31, R32                                               | Supported.                                                                                                                                                                     |
| AC-031, AC-060, AC-061                                                                                                               | Verification report; implementation review (the functions behind them unchanged since `087c63b`); the last pass's R13; R32             | Supported. F-003 stays resolved.                                                                                                                                               |
| AC-062, AC-063, AC-064, AC-065, AC-067, AC-072, AC-073, AC-074                                                                       | Verification report; implementation review rows and probes 10 to 15 on the 11 real documents' `document.json`; R32                     | Supported in code and tests. Whether models give useful entries and printed keys on real documents is G-1 (`AC-054` to `AC-057`).                                              |
| AC-068                                                                                                                               | Verification report (report test, cover and box test, box place test); R33                                                             | Supported. F-004 resolved.                                                                                                                                                     |
| AC-069                                                                                                                               | Verification report; R33                                                                                                               | Supported. F-005 resolved.                                                                                                                                                     |
| AC-038, AC-070                                                                                                                       | Verification report; `costs/budget.py` lines 877 to 885 (R34)                                                                          | Supported. The docstring says the estimate "can come out lower or higher than what the step pays" and no longer says it overestimates; the counting and pricing are unchanged. |
| AC-042                                                                                                                               | Verification report; R32 (495 pass)                                                                                                    | Supported.                                                                                                                                                                     |
| AC-043, AC-044 on Linux and Windows                                                                                                  | R38                                                                                                                                    | Gap G-2: no CI run on the reviewed head. Pull request 36 is closed at `d982010`, and CI runs only on pull requests to `main`.                                                  |
| AC-044 on macOS, AC-045                                                                                                              | Verification report: smoke 13 of 13, `uv build`, `twine check --strict`, clean-venv install, on `d639806`; R31 (docstrings only since) | Supported. The 0.6.0-numbered artifacts come from the release.                                                                                                                 |
| AC-046                                                                                                                               | `pyproject.toml` unchanged; `README.md` lines 5 to 39                                                                                  | Supported. The README's intro names the domain schema, the edit, the user schema and its verifier.                                                                             |
| AC-047                                                                                                                               | Release files, `.github/`, `uv.lock` unchanged                                                                                         | Supported for release readiness. L9 stands: the pull request's squash title must be a `feat:` title.                                                                           |
| AC-048, AC-049, AC-050, AC-051, AC-071                                                                                               | Documentation record; R35, R36                                                                                                         | Supported. L13 lists five small wording slips, none of which leads a reader to a wrong command, setting or result.                                                             |
| AC-052, AC-053                                                                                                                       | Documentation record; R37                                                                                                              | Supported. L14 lists details the user's trim dropped, and one sentence it got wrong, all about earlier steps' runs.                                                            |
| AC-054, AC-055, AC-056, AC-057                                                                                                       | None on the corrected code (R39)                                                                                                       | Gap G-1: the scope rests acceptance on the user's review of real runs, and the code the earlier runs used has changed.                                                         |

Retired `AC-012`, `AC-020`, `AC-021`, `AC-022`, `AC-024`, `AC-026`, `AC-032`,
`AC-035`, `AC-041` and `AC-066` are history only.

## Checks and Results

This pass, from `/Users/tzz/Projects/private/idi/pydelity` on 2026-12-05 at
`7b63b8c`, clean tree apart from this report, macOS (Darwin 25.6.0), Python
3.13.9 in `.venv`:

- **R31.** `git diff 613d0a3 7b63b8c -- src scripts tests`: six source files
  changed, `api.py`, `assembling/schemas.py`, `config/schemas.py`,
  `costs/budget.py`, `proposing/schemas.py` and `review.py`. A scratch script
  compared each file's AST at both commits with every docstring and string
  statement blanked: all six equal, so the changes are prose only, as the
  documentation record says. Their SHA-256 match the record.
- **R32.** `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 495
  passed, 70 warnings (the existing `missing_page_files` warnings), exit 0.
  `--doctest-modules src`: 61 passed, 1 skipped. `ruff check`,
  `ruff format --check`, `ty check` on `scripts src tests`: passed.
  `interrogate scripts src tests`: 100%.
- **R33.** `report/html.py` read against F-004 and F-005. `_schema_entry` shows
  a path through `_schema_path`, which renders `""` as `the root` in code (line
  2205); a left-out entry shows `left out:` and its reason. Every row of the
  entries table (the text before the first heading, each section, each unit or
  box) goes through `_schema_entry`, so no row's cell is empty. The facts above
  the table gain a "Verifier" line: `no verifier ran` when the notes have no
  answer record, else `_answers_verifier` on it, which counts reviewed, passed,
  corrected and listed for review, so a pass, a used correction and problems
  without a used correction read differently (design decision 23 and the
  `AC-069` criterion). Tester's report tests cover the root, the three verifier
  outcomes and no verifier.
- **R34.** `estimate_schema`'s docstring in `costs/budget.py` (lines 877 to
  885): it prices the input as plain input "where a provider can charge it as a
  cache write" and counts the text and the PDF at typical rates, "so it can come
  out lower or higher than what the step pays". `grep -i` of `docs/` and
  `README.md` for "overestimat", "errs high" and "can be higher": none left for
  the domain schema.
- **R35.** `git archive HEAD` into a scratch git repository, then
  `.venv/bin/python scripts/generate_reference_docs.py` (18 pages) and
  `.venv/bin/prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  there (outside the sandbox, which blocks prek's log under `~/.cache`). The
  scratch tree stayed clean and `diff -r` against
  `docs/src/content/docs/reference/` finds only an empty, untracked `.claude/`
  folder of the editor's: the committed pages are what the generator makes. In
  `docs/`, `pnpm run build` (40 pages) and `pnpm run check-links` ("Checked
  local links and fragments in 40 HTML pages."), exit 0, with the installed
  `node_modules`. `prek run markdownlint-cli2 --all-files`: Passed. SHA-256 of
  `README.md`, the ten changed pages, the eight regenerated pages and the six
  docstring files match the documentation record's newest identities.
  `reference/schema-notes-json.md` names `""` as the root (L10 resolved).
- **R36.** A read-only helper agent read every passage of `README.md` and the
  ten hand-written pages changed since `6523399` against `proposing/`,
  `report/html.py`, `pipeline/runner.py`, `costs/budget.py` and `api.py`, with
  small `.venv/bin/python` snippets and no model request. This pass checked each
  claim it raised against the files. Accurate: the ten checks, their order and
  which run on proposals, mappings and user schemas; `sections`, `parts`,
  `paths` and `reach` as described, including what a record type is and that
  `""` reaches none; both `x-key` forms; the three kinds of entry and their
  fields; the report's counts, entries table, `the root` and Verifier line; the
  summary lines; the evidence pack's order; the estimate's wording. The guide's
  school-report schema passes `check_user_schema` and `printed_keys`; its broken
  example gives the three lines the guide prints, word for word. Confirmed
  slips, all small (L13): `guides/domain-schema.md` lines 123 to 125 say a unit
  goes where "the innermost box holding it" puts it, leaving out "that has an
  entry", which the instructions (`prompts.py` lines 125 to 127) and the
  generated `reference/schema-notes-json.md` both state; lines 388 and 389 say a
  key field can't be `null` and has `x-verbatim` or an `enum`, leaving out that
  it needs a `type` (`validators.py` line 925); line 103 lists a unit's kinds
  without `code` and `formula`; line 239 says the school-report schema "passes
  every check", meaning the three a user schema gets; `guides/command-line.md`
  lines 127 to 129, unchanged, describe the summary's domain schema part without
  the "units and boxes placed on their own" count the example above them shows.
  Not checked: the guide's $0.12 mapping estimate, the answer file's hash and
  the quoted part entry, which the documentation record took from stand-in runs.
- **R37.** A second read-only helper agent compared `next_cycle_inputs.md` at
  `c27c3d0` and `7b63b8c`; this pass checked each claim against both versions.
  `AC-052` holds: lines 31 to 34 give 0.5.1's pull requests 33 and 34 and
  records at `2b8131a`, and **Loose ends** has no 0.5.1 publish entry. `AC-053`
  holds: the cycle's entry (lines 35 to 37); the step 5 decisions on the three
  kinds of entry and `""` (100 to 112), both key forms (84 to 93),
  `printed_keys` and `reach` on proposals only, boxes in the pack (62) and the
  estimate erring both ways (776 to 783); projection keying position-form items
  by the places it cites (505 to 507, 1145 to 1150); **Pushed to later steps**
  with the pause after the domain schema (1130 to 1136) and the `--schema` help
  text (1175 to 1179), and no entry this cycle completed. Every bold
  cross-reference points to a section that holds what it promises. Confirmed
  losses and one error, all about earlier steps' runs (L14): line 1020 now says
  0.4.0 ran `neighbor_pages` "0 and 2 on the CAPS excerpt and the slides", where
  the old text had 2 on the CAPS excerpt only; the trim dropped the accepted
  CAPS Grade 3 step 4 run's folder
  (`real-0.5.0b/extra/caps_english_hl_grade_3_128k/`, 1,680 units) and that
  `..._split_rows/` has no `document.json`, the commits behind the older
  real-run folders (`a5882e1`, `18ed378`, `c5fdd7a`, `91d6d0c`), that no real
  run has set `max_cost`, that every item, list entry and table row was in one
  place, and that the CAPS excerpt's verifier run had no heading unit.
  `pydelity-output/real-0.5.0b/` is not in this checkout.
- **R38.** `gh pr list --head tz6/step5 --state all`,
  `gh run list --branch tz6/step5` (outside the sandbox, which fails GitHub's
  TLS check) and `.github/workflows/*.yml`. Pull request 36 is closed, head
  `d982010`; 35 is closed too; no pull request is open for `tz6/step5`. `ci.yml`
  and `trufflehog-pr.yml` run on pull requests to `main` and pushes to `main`
  only, so `7b63b8c` has no CI run. The last runs are on `d982010` (CI, Docs and
  TruffleHog, all success), before the rework's source changes.
- **R39.** `pydelity-output/` and `pydelity-output/real-0.6.0/` hold the folders
  the last pass read (latest change 2026-12-04 18:23). No `schema_notes.json` is
  newer than `src/pydelity/proposing/prompts.py`: no real run uses the corrected
  code. The user's inputs still serve: `check_user_schema` passes
  `inputs/caps_user_schema.json` and gives `inputs/caps_user_schema_bad.json`'s
  three problems, now with the two `x-key` forms named;
  `inputs/schema-verify.yaml` turns on only the domain schema's verifier.

Earlier passes, kept for history:

- **R11 to R18**, at `6523399`: superseded by R31 to R35 and R38 where they
  overlap. R5, R6 and R8 (release files unchanged) still apply.
- **R19 to R30**, the user's real runs at `d982010` on the code before the
  rework (11 default proposals, two verifier runs, user schema runs, edited
  proposal runs, reuse and a second CAPS proposal): superseded for acceptance,
  since the rework changes the evidence pack, the instructions, the checks, the
  notes and the report. They remain the evidence for Q-1, Q-2, F-004, F-005 and
  L11 below. Their full text is in this report at `951e3ce`.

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
- **Reassessment:** Resolved at `6523399` (R13 there): the error and the docs
  name `--overwrite --no-pause`, and following it replaces the file on the CLI,
  in Python and from `propose_schema`. Still resolved at `7b63b8c`:
  `_EDITED_WAYS_ON` and the functions behind it are unchanged since `087c63b`,
  Tester's `overwrite` cases pass (R32), and the guide's error example still
  matches the string.

### F-004 — The report shows an empty cell for a section mapped to the schema's root

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** `src/pydelity/report/html.py` `_schema_section`, the rows of
  the Sections table (`section.path if section.path is not None else ...`), at
  `d982010`. Design **Report** and decision 11. Then `AC-041`, now `AC-068`.
- **Failure case:** the user's default run of `irs_pub1_arabic.pdf` (R19). The
  proposer mapped the top section (`u-p0000-002`) to `""`, the whole schema, and
  `report.html` showed that row with an empty "Schema path or reason" cell. The
  CAPS user schema run (R22), the edited W-9 run (R23), imnci (R24) and the
  Wolof framework (R30) had such rows too.
- **Impact:** the reader could not tell a section mapped to the whole schema
  from one with no path and no reason.
- **Evidence:** the Arabic `report.html` row and `schema_notes.json`
  (`"path": ""`, `"reason": null`); no test mapped a section to `""`.
- **Smallest correction:** show a root mapping as `_schema_place` names it ("the
  root", as code), and cover it with a report case.
- **Reassessment:** Resolved at `7b63b8c`. The scope's `AC-068` now asks for it
  ("A path to the schema's root shows as the root, never as an empty cell").
  `_schema_entry` and `_schema_path` show `""` as `the root` in code for every
  kind of entry (R33); Tester's report test maps an entry to `""`; the
  implementation review's probe 13 renders it. The guide and
  `reference/schema-notes-json.md` name `""` as the root (R35).

### F-005 — The report does not say whether the domain schema's verifier ran or what it did

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** scope section 7 and design **Report** at `d982010`, which
  listed the section's contents without the verifier;
  `src/pydelity/report/html.py` `_schema_section`. Then `AC-056` with `AC-041`
  and `AC-059`, now `AC-069`.
- **Failure case:** the user's verifier runs (R21). The CAPS and Arabic reports'
  Domain schema sections read the same as the default runs', with nothing about
  the review, while every other step's section says what its verifier did.
- **Impact:** a reader could not tell a reviewed schema from one never reviewed,
  nor that the schema in use was the verifier's correction.
- **Evidence:** both runs' `schema_notes.json` had `verified: true` and the
  answer record's `verification`; their reports had no line for it.
- **Smallest correction:** the design adds the verifier's result to the section,
  Developer shows it as the other steps word theirs, Tester covers off, passed
  and corrected, Documenter describes it.
- **Reassessment:** Resolved at `7b63b8c`. The scope's `AC-069` and design
  decision 23 add it; the section's "Verifier" line says `no verifier ran` or
  counts reviewed, passed, corrected and listed (R33); Tester's report tests
  cover each outcome; `guides/verifiers.md`, `guides/outputs.md` and
  `guides/domain-schema.md` describe it with the text a stand-in run printed
  (documentation record).

New material findings in this pass: none.

## Questions, Limitations, and Later Dependencies

- **G-1 (`AC-054` to `AC-057`): open, blocking.** No real run uses the corrected
  code (R39). The scope rests acceptance on the user's review of real Anthropic
  runs and says they are made again on the corrected code. Required user action:
  see **Progress and Conclusion**.
- **G-2 (`AC-043`, `AC-044` on Linux and Windows): open, blocking.** No CI run
  on the reviewed head (R38). Required user action: see **Progress and
  Conclusion**.
- **Q-1 (`AC-054`, `AC-055`): settled by the user's rework of 2026-12-04.** The
  notes now place the text before the first heading and any unit or box that
  fills a different place (`AC-062`, `AC-063`, `AC-067`), and `reach` checks
  that every record type of a proposal is reached (`AC-065`). Whether models
  reach CAPS's cover and skills overview, the W-9's code tables and GPF
  reading's Table 1 is for G-1's runs.
- **Q-2 (`AC-054`, `AC-055`): settled by the user's rework of 2026-12-04.**
  Every `x-key` of a proposal is printed fields (not null, with `x-verbatim` or
  an enum) or `"position"` (`AC-072`, `AC-073`), and projection keys
  position-form items by the places it cites (scope assumption). Whether models
  pick printed keys where the document prints them is for G-1's runs.
- **L11 (`AC-038`): settled.** The user chose to keep the counting and correct
  the wording (`AC-070`, `AC-071`): `estimate_schema`'s docstring (R34) and
  `guides/costs.md`.
- **L6 (non-material), `AC-050`:** `reference/schema-checks.md` still says every
  proposed schema has a root `other_text`, while a kept proposal still lacking
  it after the retries is used and listed. Unchanged; the guide states the
  exception.
- **L9 (non-material), `AC-047`:** the pull request's squash commit needs a
  non-breaking `feat:` title, such as "feat: propose or check a domain schema
  for the document", for release-please to open 0.6.0. Set at merge, after
  sign-off.
- **L10: resolved.** `reference/schema-notes-json.md` and the guide name `""` as
  the root (R35).
- **L12:** raised to F-005, now resolved.
- **L13 (non-material), `AC-048`, `AC-049`, `AC-051`:** the five wording slips
  in R36. None changes what a user runs, sets or gets: the box rule is stated in
  full in the instructions the model follows and in the generated reference
  page, `printed_keys` runs only on the model's proposals, and the others leave
  out a detail the same page shows. Documenter can correct them on any later
  pass.
- **L14 (non-material), `AC-053` and the user's trim:** the losses and the
  `neighbor_pages` error in R37. `AC-052`, `AC-053` and this cycle's decisions
  hold. The dropped details describe step 4's and 0.4.0's real runs, and the
  folders they name are not in this checkout. If the user wants them back, it is
  a rework for Documenter. The user asked for L13 and L14 to be fixed in this
  cycle (**Progress and Conclusion**).
- **After G-1:** each earlier cycle's handoff notes record its accepted real
  runs (such as "From step 4's extra runs"). Once the user accepts the new runs,
  Reviewer checks whether `AC-053` ("describes this cycle as it does the earlier
  ones") needs their outcomes recorded, which would be Documenter's.
- The implementation review's limitations L1 to L6, L8 and L9 stand as it
  recorded them, non-material.

## Progress and Conclusion

- Done this pass, at `7b63b8c`: inputs reconciled with the last pass's
  identities and the rework's records; every current AC accounted for; F-003
  rechecked, F-004 and F-005 resolved; Q-1, Q-2 and L11 settled; R31 to R39.
- Gate: does not pass. Status `BLOCKED`. No open finding. Two evidence gaps
  remain, both needing the user, recorded in `Active Work.BlockedOn` until the
  user's rework below:
  - **G-1:** with the user's own keys and real Anthropic models, on the code at
    `7b63b8c` or later: copy the earlier run folders into a new folder (such as
    `pydelity-output/real-0.6.0b/`) and, in each copy, delete
    `schema_proposed.json`, `schema_notes.json` and `schema/` (design risk
    "Output folders from this cycle's earlier builds stop being reused": an old
    `schema_proposed.json` would otherwise count as an edit and be mapped). Then
    run with default settings on `irs_pub1_arabic` (two-column right to left),
    `irs_pub1_chinese_simplified` or the Japanese gazette, `irs_form_w9`,
    `bls_navigating_slides` and `caps_english_hl_grade_3_fs` (compared with
    KGForEdGlobal's Grade, Term, Skill Area, Sub-strand and Skill); once with
    `inputs/schema-verify.yaml`; once with `--schema` (such as
    `inputs/caps_user_schema.json`, which still passes; a schema with a list of
    grades at its root would map all four grades); and once with an edit of a
    proposal the corrected code made (such as the W-9's). The earlier steps are
    reused at no cost; the earlier runs' prices put this set at about $9, or $12
    with the verifier on CAPS, and more if the new checks send proposals back.
    Then review the schemas, notes, review lists and reports and accept them or
    raise issues.
  - **G-2:** open a draft pull request for `tz6/step5` into `main` (or let
    Reviewer open it), so CI runs on the reviewed head: Python 3.13 and 3.14,
    the wheel on Linux, macOS and Windows, and TruffleHog.
- Next action: when the user reports the runs, read each new folder (`run.json`,
  `cost.jsonl`, `schema_notes.json`, `schema_proposed.json`, `schema/`,
  `report.html`) against the code, as R19 to R30 did; read the pull request's
  CI; record the user's acceptance or route the issues they raise; then recheck
  these inputs and apply the gate.
- Summary: the rework's code, tests and docs hold up. The report now shows a
  section mapped to the whole schema as "the root" and says what the verifier
  did, so both report findings are closed. The new checks for unreached record
  types and made-up keys, and the notes' new entries, are in and tested. The
  estimate's wording now says it can come out lower or higher. The docs match
  the code apart from five small wording slips, and the handoff notes keep what
  projection needs; the trim dropped some details of earlier steps' runs, which
  you can ask to restore. Two things are left before this review can pass: real
  runs on the corrected code, which only you can make and accept, and a CI run
  on the current branch, which needs an open pull request.
- The user's decision of 2026-12-05, after this pass: fix L13's five wording
  slips and L14's handoff-note error and losses in this cycle, and have
  `just test` also report test coverage for the test suite and the docstring
  examples. `Active Work.Request` records the rework. The coverage request adds
  an obligation the scope does not hold (its constraint keeps the repo setup as
  it is unless the work needs a change), so the earliest owner it invalidates is
  Scoper.
- Routing: `USER_REWORK` to `SCOPING` (`FailureType: SCOPING`), recovery frame 1
  (`From` and `ResumeAt` `REVIEWING_FINAL`, `RerunThrough` `NONE`). Scoper, as
  the frame's owner, settles the coverage request with the user and plans the
  rerun, which carries L13 and L14 to Documenter. `BlockedOn` is cleared; G-1
  and G-2 stay open here and are raised again when the frame returns.
- For the resumed review: the rework names no change under `src/`, so real runs
  made on `7b63b8c`'s source while it goes on stay valid evidence for G-1 if the
  source is still the same when this review resumes. G-2 needs CI on the head
  this review then reads.
