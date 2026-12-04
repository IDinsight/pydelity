<!-- STANDARDS
Artifact: REVIEW
Cycle: step-5-domain-schema-20261203T231102Z-c1240117
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `step-5-domain-schema-20261203T231102Z-c1240117` `ReviewKind`:
`FINAL_DELIVERABLE` `Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

- Entry: `REVIEWING_FINAL`, cycle mode `STANDARD`, completion policy
  `FULL_DELIVERABLE`, project mode `BROWNFIELD`. `Handoff.Kind: FORWARD` from
  `DOCUMENTING`; recovery inactive, no outstanding obligations,
  `BlockedOn: NONE`, `BaselineReconciliation` and `PendingVerificationCadence`
  `NONE`. `node .standards/bin/check.mjs` passed at entry.
- HEAD `0893e63` (= `origin/tz6/step5`), clean working tree. Baseline `ef8fe81`
  (the STANDARDS install on `478c814`, `v0.5.1`). The implementation review's
  last pass assessed `9a68c51`; since then `5bed8a9` (its report and `STATE.md`)
  and `0893e63` (docs, README, `next_cycle_inputs.md`, `docs/astro.config.mjs`,
  the `LedgerEntry.agent` docstring in `src/pydelity/costs/schemas.py`, the
  documentation record, `STATE.md`).
- Input identities, SHA-256 (first 16 hex digits): scope `438834fa9c1a54a5`,
  design `b356423f29cb50d2`, plan `4e372aeb99d7886c`, verification
  `32281ad1ccf9a0e1`, implementation review `2c9612637e6d7473`, documentation
  record `626316379e817c84`, `.standards/CONTEXT.md` `448c1eaa06ef8cf9`,
  `README.md` `cbd776f607d6a3bc`, `artifacts/next_cycle_inputs.md`
  `a2f260cd7c807b14`, `pyproject.toml` `31d91fb54c0ad9c9`,
  `docs/astro.config.mjs` `3e7c166d052a7584`, `src/pydelity/costs/schemas.py`
  `e0c86eb702060341`. Git trees (first 12 hex digits): `src` `1cf45894647e`,
  `tests` `61c6bbbf676f`, `scripts` `a27fee662297`, `examples` `dd0d5b2d53e8`,
  `.github` `704d53b0d000`, `docs/src/content/docs` `aa6ce93a64fc`.
- Project references loaded: `NONE`.
- Session: this conversation was opened by a `/reviewer` invocation and holds no
  authoring history. Reviewer model: Claude Opus 5.5; the authoring models are
  not recorded.

## Contract and Evidence Assessment

Tester's results are formal evidence; Reviewer checks (R1 to R8 under **Checks
and Results**) are diagnostics. The source and tests are the implementation
review's assessed content apart from one docstring (R1), so its code and test
conclusions, and the design's technical acceptance criteria it checked under
each AC, still apply.

| Obligation / criterion                                                                              | Assessed evidence                                                                                                                                   | Current disposition                                                                                                                                                                                                                                                                                                                                                            |
| --------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| AC-001 to AC-030, AC-033, AC-034, AC-036 to AC-041, AC-058 to AC-060, with their technical criteria | Verification report rows; implementation review rows and probes 1 to 8; R1 (no code change since), R2 (482 tests pass)                              | Supported. Implementation review findings [F-001](implementation.md#F-001) and [F-002](implementation.md#F-002) are resolved and stay resolved, since `src/pydelity/proposing/` is unchanged.                                                                                                                                                                                  |
| AC-031, AC-061                                                                                      | As above; R9                                                                                                                                        | Finding F-003: with the default pause, `overwrite` never reaches the step, so the error's third way on and the docs' advice do not replace the file. Everything else under these ACs is supported as above.                                                                                                                                                                    |
| AC-042                                                                                              | Verification report; R2                                                                                                                             | Supported.                                                                                                                                                                                                                                                                                                                                                                     |
| AC-043                                                                                              | `.github/` unchanged from `ef8fe81` (R1); no pull request and no CI run for `tz6/step5` (R7)                                                        | Gap G-2. CI runs only on a pull request to `main`, so nothing yet runs this code on Python 3.14 or under the required checks.                                                                                                                                                                                                                                                  |
| AC-044                                                                                              | Verification report: smoke 13 of 13 on macOS at `88263f7`; R7                                                                                       | Gap G-2 for Linux and Windows: CI's smoke job has not run on this code.                                                                                                                                                                                                                                                                                                        |
| AC-045                                                                                              | Verification report: `uv build`, `twine check --strict`, clean-venv install at `88263f7`; `pyproject.toml` and `uv.lock` unchanged since (R1)       | Supported for release readiness, as the scope limits in-cycle evidence. The 0.6.0-numbered artifacts come from the release.                                                                                                                                                                                                                                                    |
| AC-046                                                                                              | `pyproject.toml` description and keywords (R5); `README.md` lines 5 to 39                                                                           | Supported. The README and the description name every step, the domain schema included, and the optional verifier for each.                                                                                                                                                                                                                                                     |
| AC-047                                                                                              | `.release-please-manifest.json` `0.5.1`, `release-please-config.json` (`release-type: python`), `.github/`, `uv.lock` unchanged (R6)                | Supported for release readiness. A non-breaking `feat:` squash title moves 0.5.1 to 0.6.0, as `feat:` moved 0.4.0 to 0.5.0 (pull request 31). The release itself follows sign-off and merge.                                                                                                                                                                                   |
| AC-048                                                                                              | R10; `guides/domain-schema.md`, `python.md`, `command-line.md`, `configuration.md`, `costs.md`, `reruns.md`, `verifiers.md`, `outputs.md`, `faq.md` | Finding F-003: the guide and FAQ tell the user to drop an edit with `overwrite`, which does not work with the pause on. The rest is supported: running, reading both files, editing, a user schema, `document_only`, model, effort, instructions, verifier, review issues, report, spend and reruns. The Python guide leads with `apropose_schema`. L1 to L8 are non-material. |
| AC-049                                                                                              | R10; `guides/domain-schema.md` "Write a schema"                                                                                                     | Supported. Keywords, `x-key`, `x-verbatim`, other `x-` annotations, the three checks and the optional `other_text` match the code; the example passes and the broken example's messages are the code's, word for word.                                                                                                                                                         |
| AC-050                                                                                              | R3; reference pages read for every new setting, option, function, `schema_notes.json` field, check and `run.json`/`cost.jsonl` change               | Supported.                                                                                                                                                                                                                                                                                                                                                                     |
| AC-051                                                                                              | R10; R4                                                                                                                                             | Supported apart from F-003's advice and the non-material L1 to L3. Every command, option and Python example matches 0.6.0's code.                                                                                                                                                                                                                                              |
| AC-052                                                                                              | `artifacts/next_cycle_inputs.md` lines 31 to 34 and **Loose ends**; R8                                                                              | Supported. `2b8131a` holds the 0.5.1 cycle `SIGNED_OFF` and is the parent of pull request 33's head `50e912f` (STANDARDS uninstalled); PyPI's latest is 0.5.1; the 0.5.1 loose end is replaced by the 0.6.0 release-please check.                                                                                                                                              |
| AC-053                                                                                              | `artifacts/next_cycle_inputs.md` diff in `0893e63`                                                                                                  | Supported. A step 5 entry in the same form as the others; a block of this cycle's decisions; "What step 6 builds on" with `schema_notes.json`; **Pushed to later steps** adds the pause after the domain schema and the output-schema transport for projection, drops the stop-after-`document.json` entry and the domain schema from per-step settings.                       |
| AC-054, AC-055, AC-056, AC-057                                                                      | No real run of the domain schema exists: no `schema_notes.json` under `pydelity-output/` (R7)                                                       | Gap G-1. The user's real runs and acceptance.                                                                                                                                                                                                                                                                                                                                  |

Retired `AC-032` and `AC-035` are history only.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on 2026-12-04 at `0893e63`,
clean tree apart from this report:

- **R1.**
  `git diff --stat 9a68c51 0893e63 -- src tests scripts examples pyproject.toml uv.lock .github docs/package.json`:
  only `src/pydelity/costs/schemas.py`, the `LedgerEntry.agent` docstring (prose
  only, now naming every step's agents). `git diff --stat ef8fe81 HEAD` shows
  `.github/`, `uv.lock`, the release-please files and `docs/package.json`
  unchanged from the baseline.
- **R2.** `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 482
  passed, 70 warnings (the existing `missing_page_files` warnings).
  `--doctest-modules src`: 58 passed, 1 skipped. `ruff check`,
  `ruff format --check` and `ty check` on `scripts src tests`: passed. The
  editable install in `.venv` links to `src/`
  (`build/__editable__.../pydelity/*` are symlinks), so the tests ran the
  committed source. macOS, Python 3.13.9.
- **R3.** `git archive HEAD` into a scratch folder, then
  `.venv/bin/python scripts/generate_reference_docs.py` and
  `.venv/bin/prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  there (outside the sandbox, which blocks prek's cache): 18 pages written and
  formatted, no file changed, and `diff -r` against the repo's
  `docs/src/content/docs/reference/` shows them identical.
- **R4.** In `docs/`, `pnpm run build` (40 pages) and `pnpm run check-links`
  ("Checked local links and fragments in 40 HTML pages."), exit 0, with the
  installed `node_modules`, as Documenter's check 4 notes.
  `prek run markdownlint-cli2 --all-files`: Passed.
- **R5.** `git diff ef8fe81 HEAD -- pyproject.toml`: the description names the
  domain schema ("propose a domain schema for it or check and map yours") and
  the JSON Schema output; keywords add "JSON Schema"; the classifiers name no
  step. Version stays `0.5.1` for release-please to raise.
- **R6.** `.release-please-manifest.json` is `{".": "0.5.1"}`;
  `release-please-config.json` uses `release-type: python` with `uv.lock` as an
  extra file. `.github/workflows/release-please.yml` runs on push to `main`;
  `release.yml` on a published release; `docs.yml` on `v*` tags.
- **R7.** `gh pr list --head tz6/step5 --state all` and
  `gh run list --branch tz6/step5` (outside the sandbox, which fails GitHub's
  TLS check): no pull request and no run. `.github/workflows/ci.yml` and
  `trufflehog-pr.yml` run on `pull_request` to `main` (and `ci.yml` on push to
  `main`), so the branch push started nothing. `pydelity-output/` holds six
  folders from earlier steps' runs with `document.json` and no
  `schema_notes.json`, `schema_proposed.json` or `schema/`.
- **R8.**
  `git ls-remote origin refs/pull/33/head refs/pull/34/head refs/tags/v0.5.1`:
  `50e912f`, `db1debb`, `478c814`; `git log 50e912f` shows `2b8131a` (the
  sign-off) as its parent; `git show 2b8131a:.standards/STATE.md` is
  `SIGNED_OFF`. PyPI's JSON API gives 0.5.1, uploaded 2026-12-03T22:58:36.
- **R9.** Probe file `probe_final.py` in the session scratchpad, run with
  `PYTHONPATH=. .venv/bin/pytest -p tests.conftest -p no:cacheprovider -q -s --rootdir . <scratchpad>/probe_final.py`,
  using the suite's `canned_answers`, `mock_providers`, `pdf_path`, `_SCAN`,
  `_edit_proposed` and `_model_agents` on `irs_form_1040a_1965_scan.pdf`, no
  network; 2 passed, tree unchanged. (a) After a `pause=False` run, broken JSON
  written to `schema_proposed.json`: a run stops with `ConfigError` naming the
  three ways on; `run(..., overwrite=True)` with the default pause ends
  `paused`, survey `completed`, every later step `skipped`, one `surveyor`
  request, file bytes unchanged; the next run raises `ConfigError` again and
  sends nothing. (b) After a valid edit, `overwrite=True` with the default pause
  sends one `surveyor` request, pauses and leaves the edit; the next run sends
  one `mapper` request with source `edited`. `grep` of
  `tests/pydelity/proposing/test_domain_schema.py`: every `overwrite=True` line
  also passes `pause=False`.
- **R10.** Docs read against the code by three read-only general-purpose
  subagents (the domain schema guide and its reference pages; the README, start
  pages, Python, command-line and configuration guides and their reference
  pages; the cost, rerun, output, verifier, provider, assembly, page-break and
  translation guides, FAQ and development page). They confirmed every option and
  short form, setting and default, exit code, quoted message (pause lines,
  estimate lines, summary lines, review lines, the user-schema and not-JSON
  errors, run with the code's pure functions), example schema (the school report
  passes `check_user_schema`), Python attribute path, async-first order, agent
  name and estimate request count (3 for a proposal, 6 with the verifier,
  recomputed as about $0.36, $0.79 and $0.12 on two pages). Reviewer checked
  each discrepancy they raised against the code: F-003 and L1 to L8.
- Not run: CI (no pull request), real model runs (the user's), the docs site's
  dependencies from the lockfile (CI does it).

## Findings

### F-003 — "Rerun with overwrite" does not replace an edited or broken `schema_proposed.json` while the pause is on

`Severity`: `P2` `Status`: `OPEN` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design `b356423f29cb50d2`, **Schema source** (the `ConfigError`
  for an edited `schema_proposed.json` "gives the three ways on: fix the file,
  delete it to drop the edit, or rerun with `overwrite`") and decision 2 with
  the `AC-031`, `AC-060` and `AC-061` technical criteria, which rest on
  `overwrite` replacing an edit and never consider the pause. Implemented as
  designed: `src/pydelity/proposing/domain_schema.py` lines 126 to 130
  (`_EDITED_WAYS_ON`), `resolve_schema_source` (lines 1204 to 1206) and
  `make_schema` (removal and replacement only inside the step);
  `src/pydelity/pipeline/runner.py` lines 3229 to 3233 (with `pause` on, a run
  that made a new survey stops after it, and `overwrite` always redoes the
  survey). Repeated in the docs: `guides/domain-schema.md` lines 137 to 138,
  154, 167 and 357 to 359, `faq.md` lines 185 to 187. `pause` is on by default.
  `AC-031`, `AC-061`, `AC-048`; `AC-057` relies on it.
- **Failure case:** (a) The user's edit breaks `schema_proposed.json`'s JSON.
  `pydelity doc.pdf` stops with exit code 2, and the error says to "rerun with
  overwrite (--overwrite/-o)". `pydelity doc.pdf -o` pays for a new survey,
  pauses after it with the domain schema `skipped`, and leaves the file as it
  is. The next `pydelity doc.pdf`, as the pause message advises ("Leave
  --overwrite off next time"), stops with the same error and sends nothing. Each
  further `-o` pays for another survey and ends the same way. (b) A valid edit:
  `pydelity doc.pdf -o` pays for a survey and pauses; the next run maps the edit
  (`mapper`, source `edited`) instead of proposing afresh. Only
  `--overwrite --no-pause`, `pause: false` or `propose_schema(overwrite=True)`
  replaces the file.
- **Impact:** The remedy the run-stopping error gives, and the one the guide and
  FAQ give for dropping an edit, fails with default settings. A user who follows
  it pays for a survey on each attempt and gets the same failed run, or pays for
  a mapping of the edit they meant to replace. `AC-031`'s "Only `overwrite`, or
  deleting the file, makes the step propose afresh" holds only with the pause
  off.
- **Evidence:** Reviewer probe R9 reproduced (a) and (b) on the stand-in. Every
  test that runs `overwrite` in `tests/pydelity/proposing/test_domain_schema.py`
  also passes `pause=False` (R9), so none covers the default. Two read-only
  subagents found this independently; Reviewer confirmed it in the code and by
  R9. `guides/reruns.md` lines 198 to 202 say an `overwrite` run with the pause
  on redoes only the survey, but the error, the domain schema guide and the FAQ
  do not.
- **Smallest correction:** Architect decides how the way on from an edited or
  broken `schema_proposed.json` works with the pause on, so that the error's
  advice and the docs replace the file when followed with default settings.
  Naming `--overwrite --no-pause` (and `pause=False`) in the error and the docs
  is the simplest option; having an `overwrite` run set the file aside before it
  pauses is another, but it conflicts with decision 2's "an `overwrite` run that
  fails keeps your edit". The choice is Architect's. Developer then implements
  it, Tester covers `overwrite` with the pause on for (a) and (b), and
  Documenter corrects the guide, the FAQ and any page that gives the remedy.

## Questions, Limitations, and Later Dependencies

- **G-1 (`AC-054` to `AC-057`): open.** No real run of the domain schema exists
  (R7), and the scope rests acceptance on the user's review of real Anthropic
  runs. Consequence: this gate cannot pass. Required user action: with the
  user's own keys and go-ahead, run every step through the domain schema with
  default settings on PDFs covering a two-column right-to-left document, a
  Chinese or Japanese document, a tax or fillable form, a slide deck or
  image-heavy PDF, and CAPS Grade 3 (`data/caps_english_hl_grade_3_fs.pdf`,
  compared with KGForEdGlobal's CAPS hierarchy); run the step with the verifier
  on; run it with a user schema and with an edited proposal; review the schemas,
  notes, review lists and reports, and accept them or raise issues. Next check:
  Reviewer reads each run folder (`run.json`, `cost.jsonl`, `schema_notes.json`,
  `schema_proposed.json`, `schema/`, the report) against the code for defects,
  then records the user's acceptance.
- **G-2 (`AC-043`, `AC-044` on Linux and Windows): open.** CI runs only on a
  pull request to `main`, and `tz6/step5` has none (R7), so no run shows the
  tests passing on Python 3.14, the required checks passing, or the wheel smoke
  test on Linux and Windows for this code. Step 4's final review rested the same
  conditions on CI of its pull request (pull request 30). Consequence: this gate
  cannot pass. Required user action: open a pull request from `tz6/step5` to
  `main` (a draft is enough), or have Reviewer open one. Next check: read the CI
  run's jobs and results for the reviewed head.
- **L1 (non-material), `AC-051`:** `start/first-survey.md` line 200 says "Run
  the same command a fifth time, with `--translate-to fr` if you translated",
  but after the "Translate the document" run (the fifth) the domain schema run
  is the sixth, as `guides/command-line.md` lines 69 to 71 says. The command
  shown is right and works on either path; only the ordinal is off.
- **L2 (non-material), `AC-051`:** `README.md` lines 115 to 116 and `index.md`
  step 9 say the fourth run writes `document.json` "and stops so you can check
  it". `_document_steps` (`runner.py` lines 1456 to 1460) pauses only when
  assembly asked for a decision, chain or outline, so a PDF with no headings and
  nothing carried across a break goes straight on to the domain schema. The
  run's estimate then includes the domain schema line and the CLI asks before
  any request, so nothing is spent unseen; `guides/command-line.md` and
  `guides/python.md` state the condition.
- **L3 (non-material):** `guides/command-line.md` lines 208 to 215 says "Two
  failures come before that" and then names three. The third, a failing user or
  edited schema, comes after `_prepare_folder` (`runner.py` line 4092), so the
  folder is created or cleaned of temporary files before it; what the page says
  about it (no `run.json` or report, exit code 2, before the survey) is right.
- **L4 (non-material):** `README.md` lines 124 to 125, "If you edit
  `schema_proposed.json`, later runs keep your edit and use it", leaves out that
  `overwrite` replaces the edit. `guides/domain-schema.md` lines 137 to 138 says
  so, and `overwrite` is described everywhere as redoing every step.
- **L5 (non-material):** `guides/assembly.md` lines 156 to 160 say a new PDF
  takes five runs and do not name the second pause, after new translations, when
  `translate_to` is set (six runs, as `guides/command-line.md` says).
- **L6 (non-material):** `guides/domain-schema.md` lines 239 to 241 and the
  generated `reference/schema-checks.md` line 57 say a proposal always has a
  root `other_text`. A final proposal still failing the `other_text` check is
  kept and listed (`AC-017`), as the guide's "How an answer is checked" says.
- **L7 (non-material):** `guides/domain-schema.md` lines 245 to 246 say a
  failing schema file stops the run "with every problem listed".
  `read_schema_file` stops at a repeated name or a top level that is not an
  object before `keywords`, `keys` and `verbatim` run, so those problems show on
  the next run, as the design's **Reading a schema file** says.
- **L8 (non-material):** `guides/domain-schema.md` line 181 says pydelity
  doesn't read `schema_proposed.json` while `schema` is set, and
  `guides/reruns.md` lines 130 to 131 say it never replaces an edit unless
  `overwrite` is used. An `overwrite` run with `schema` set reads the file and
  removes it when pydelity wrote it (the implementation review's
  [F-001](implementation.md#F-001) fix), and a file set back to an earlier saved
  proposal is replaced (that review's L4, stated in the guide's limits).
- No other later dependency: the implementation review's dependencies on
  Documenter (`AC-046`, `AC-048` to `AC-053`) are resolved under their ACs
  above, and `AC-047`'s release follows sign-off as the scope says.

## Progress and Conclusion

- Done this assessment, at `0893e63`: inputs identified; R1 to R10; every
  current AC accounted for above; the report's domain schema section escapes
  every string from the model or the user's schema (`_schema_section`,
  `_schema_place`, `_unit_link`, `_table`).
- Gate: does not pass. Status `BLOCKED`. F-003 (P2, `ARCHITECTURE`, owner
  Architect) is open, and gaps G-1 (`AC-054` to `AC-057`, the user's real runs)
  and G-2 (`AC-043`, `AC-044` on Linux and Windows, CI on a pull request) have
  no evidence. L1 to L8 are non-material and stay recorded.
- Routing: F-003 goes to `ARCHITECTING` as a `FAILURE` handoff, pushing recovery
  frame 1 (`From` and `ResumeAt` `REVIEWING_FINAL`, `RerunThrough: NONE`).
  Architect decides the correction and plans the reruns. G-1 and G-2 are not
  routed: they wait on the user and are asked for when this review resumes,
  since the real runs should use the corrected code for `AC-057`.
- Next action, when the frame returns here: compare every input with the
  identities above, recheck F-003 against R9's two cases on the corrected code
  and docs, reconcile any changed AC, then record `Active Work.BlockedOn` and
  ask the user for the pull request (G-2) and the real runs (G-1).
- Summary: the code, tests, generated pages, docs build, release setup and
  handoff notes are in order, with one exception. When an edited
  `schema_proposed.json` is broken, the error tells the user to rerun with
  `--overwrite`, and the guide and FAQ give the same advice for dropping an
  edit. With the pause on, which is the default, that run redoes only the survey
  and stops, so the file stays as it was and the next run fails the same way.
  Each try pays for a new survey. Architect decides the fix, likely naming
  `--overwrite --no-pause` in the error and the docs, then Developer, Tester and
  Documenter follow. Not yet shown: CI on Python 3.14, Linux and Windows, and
  your real runs.
