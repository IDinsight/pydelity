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
| AC-001 to AC-030, AC-033, AC-034, AC-036 to AC-041, AC-058 to AC-060, with their technical criteria | Verification report rows; implementation review rows, probes 1 to 9; R11 (only `_EDITED_WAYS_ON` changed), R12 (486 tests pass)                                                                                                                                                                           | Supported. Implementation review findings [F-001](implementation.md#F-001) and [F-002](implementation.md#F-002) stay resolved.                                                                                                                                    |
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
| AC-054, AC-055, AC-056, AC-057                                                                      | No real run of the domain schema exists (R18)                                                                                                                                                                                                                                                             | Gap G-1. The user's real runs and acceptance.                                                                                                                                                                                                                     |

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

No new material findings in this pass.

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
  acceptance and any issues, which route to their owners.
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
- No other later dependency: the implementation review's dependencies on
  Documenter (`AC-046`, `AC-048` to `AC-053`) stay resolved under their ACs
  above, and `AC-047`'s release follows sign-off as the scope says.

## Progress and Conclusion

- Done this pass, at `6523399`: inputs reconciled with the last pass's
  identities; F-003 rechecked against both of R9's cases on the corrected code
  and docs and resolved; L1 to L8 rechecked; G-2 resolved by pull request 36's
  CI; R11 to R18; every current AC accounted for above.
- Gate: does not pass. Status `BLOCKED`. No open finding. Gap G-1 (`AC-054` to
  `AC-057`) has no evidence and waits on the user's real runs.
- Next action: when the user reports the runs, compare every input with the
  identities above, read each run folder against the code, record the user's
  acceptance or route each issue to its owner, then reassess this gate.
- Summary: the fix for the `--overwrite` advice works. The error and the docs
  now say `--overwrite --no-pause`, and following that advice replaces the file.
  The code, tests, generated pages, docs site and release setup are in order.
  The cycle still can't move on, because no real run of the domain schema exists
  yet, and the scope makes your review of real runs part of done. Before you
  merge, give pull request 36 a `feat:` title so that the 0.6.0 release starts.
