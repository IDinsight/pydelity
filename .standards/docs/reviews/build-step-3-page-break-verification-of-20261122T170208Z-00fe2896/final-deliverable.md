<!-- STANDARDS
Artifact: REVIEW
Cycle: build-step-3-page-break-verification-of-20261122T170208Z-00fe2896
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `build-step-3-page-break-verification-of-20261122T170208Z-00fe2896`
`ReviewKind`: `FINAL_DELIVERABLE` `Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

This is the second pass of final review. It resumed on 2026-11-28 after the
user's rework, when recovery frame 1 (`Owner: SCOPING`,
`ResumeAt: REVIEWING_FINAL`, `RerunThrough: DOCUMENTING`) was popped. Recovery
is now inactive. The first pass (2026-11-22 to 2026-11-28, scope
`c0f8b54a9851b32c`, HEAD `1a0cae1`) is superseded. Its full text is in git as
`bef0daacb0a35a8b` (committed in `53e978d`), and **Progress and Conclusion**
says what carries over.

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`.
- Current acceptance set: `AC-001` to `AC-024`, `AC-027`, `AC-028`, `AC-031` to
  `AC-035`, `AC-037` to `AC-049`, `AC-052` to `AC-062`. Retired: `AC-025`,
  `AC-026`, `AC-029`, `AC-030`, `AC-036`, `AC-050`, `AC-051`. The design's
  technical acceptance criteria use the same IDs.
- Records, by the first 16 hex digits of their SHA-256. Each matches what the
  documentation record and the implementation review assessed:
  - scope `f8655478af2060c8`
  - design `5bd367355f1a64b8`
  - plan `9c6b306b3aa87eef` (`COMPLETE`, DEV-001 to DEV-016 `DONE`)
  - context `0e940ffe605aecff`
  - verification report `e790084c2a16150a` (`COMPLETE`, `FULL`, `NONE`)
  - implementation review `858aa293e3809cf8` (`COMPLETE`, no findings)
  - documentation record `27085c81f6cda33b` (`COMPLETE`)
- Change: `main...HEAD` on `tz6/pipeline-step-3`, merge base `7dc2cba` (0.2.0),
  HEAD `9dbe230`, clean tree. `origin/tz6/pipeline-step-3` is also at `9dbe230`.
  - Since `b8a31b7`, where the implementation review reran the suite, only
    `ac3ca0d` and `9dbe230` were added. They change the README, 12 docs-site
    pages, `artifacts/next_cycle_inputs.md` and STANDARDS records. Nothing under
    `src/`, `scripts/`, `tests/`, `examples/`, `pyproject.toml`, `uv.lock`,
    `.github/` or the release-please files changed.
  - Every doc file the documentation record lists matches its hash there,
    including `guides/page-breaks.md` `cb0fba35c84642a9`, `guides/verifiers.md`
    `7f18778927af53b3`, `README.md` `619edeafa74b140c`,
    `artifacts/next_cycle_inputs.md` `f0233d83dc53f540` and the seven reference
    pages it names.
- Source read to check the docs: `verifying/verification.py` (`_judge_break`,
  `_needs_verifier`, `_verified_file`, `_verifier_outcome`, `plan_breaks`,
  `request_sizes`, `verify_breaks`), `verifying/validators.py`
  (`check_start_markers`, `_start_has_marker`, `_start_text`,
  `compare_verdicts`, `_pair_pieces`, `_pair_differences`, `_cell_join_values`,
  `_difference`, `_continues_difference`, `_piece_difference`, `_point`,
  `review_issues`), `verifying/schemas.py` (`TextJoin`, `ContinuingPiece`),
  `report/html.py` `_break_verifier_text`, `config/schemas.py` (`verify`
  fields), `examples/config.yaml`, the CLI help.
- Docs read: the whole diff `b8a31b7..HEAD` of every changed doc, plus a search
  of all docs for wording left from the reviewing page-break verifier.
- Project references: `NONE` (`.standards/project-references/` does not exist).
- Session: this conversation holds no authoring history for any record or file
  under review. The client gives no metadata on the models that wrote them.
- PR and CI state, read with `gh` on 2026-11-28 (C17): pull request 16 is
  closed, with head `d2e8cca`. No open pull request exists for the branch, and
  no check run exists for `9dbe230`.
- Real runs: `pydelity-output/` holds no run made after the rework. The newest
  are the ten pre-rework Anthropic runs in `real-0.3.0/anthropic/`, written
  before 10:10 on 2026-11-28. The rework's code commits came later.

## Contract and Evidence Assessment

Formal evidence is Tester's (the verification report). Implementation evidence
is the implementation review's, on code that has not changed since, with the
suite rerun here (C13). Documentation evidence is Documenter's record plus this
review's reading and checks. Reviewer diagnostics are under **Checks and
Results**.

| Obligation                     | Assessed evidence                                                                                                                                                                                                                                                                                                                                                                                              | Current disposition                                            |
| ------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| AC-001, AC-002, AC-003, AC-004 | Verification report and implementation review, unchanged code. Docs: `page-breaks.md` ("Check the page files first", "Every page needs a page file"), `command-line.md`, `first-survey.md`, unchanged by the rework. C18 shows the pause after each step and the next run going on.                                                                                                                            | Supported                                                      |
| AC-005, AC-006, AC-007, AC-008 | As above. Docs: `python.md`, `outputs.md`, `page-breaks.md` model section, which now says the verifier judges a second time.                                                                                                                                                                                                                                                                                   | Supported                                                      |
| AC-009, AC-010                 | As above. `examples/config.yaml` comments describe the second judgment. The example-config test passes (C13).                                                                                                                                                                                                                                                                                                  | Supported                                                      |
| AC-011, AC-012, AC-013, AC-014 | As above. Docs: `page-breaks.md` "What you get", `outputs.md` "Verdict files". Join values match `ContinuingPiece` and the reference page.                                                                                                                                                                                                                                                                     | Supported                                                      |
| AC-052                         | As above. `page-breaks.md` says `new_entry` can end in a text item when page extraction read the list's earlier part as text, and `continue_entry` covers a text item carrying on in a list entry.                                                                                                                                                                                                             | Supported                                                      |
| AC-053                         | As above. `page-breaks.md` lists `repeat` and `null` for `cell_joins`, as `ContinuingPiece.cell_joins` says. The checks list includes the `repeat` cell check.                                                                                                                                                                                                                                                 | Supported                                                      |
| AC-054                         | Prompt rule read by the implementation review. `page-breaks.md` "How a break is judged" states it and says code cannot check it in every language.                                                                                                                                                                                                                                                             | Supported (prompt rule, as designed)                           |
| AC-015, AC-016, AC-017, AC-018 | As above, unchanged by the rework.                                                                                                                                                                                                                                                                                                                                                                             | Supported                                                      |
| AC-019, AC-020, AC-021, AC-022 | As above, unchanged by the rework.                                                                                                                                                                                                                                                                                                                                                                             | Supported                                                      |
| AC-023, AC-024                 | As above. `page-breaks.md` "How a verdict is checked".                                                                                                                                                                                                                                                                                                                                                         | Supported                                                      |
| AC-055, AC-056                 | As above. `page-breaks.md`, `outputs.md` and `verifiers.md` say `start_markers` skips `append_rows` pieces and pieces with a continuation marker at their start, and that a hint difference stays off the list only when the verifier ran and its verdict matches. This matches `check_start_markers` and `review_issues`.                                                                                     | Supported                                                      |
| AC-027, AC-028                 | As above. C18: with the verifier off the break line ends `no verifier`. `configuration.md` and `config/schemas.py` describe `advanced.page_breaks.verify`.                                                                                                                                                                                                                                                     | Supported                                                      |
| AC-057, AC-058, AC-059         | As above. "Judge each break twice" in `page-breaks.md`, `verifiers.md`, `outputs.md` and `models-and-providers.md` match `_judge_break`, `compare_verdicts` and `BreakVerification`. C18: `verifier agrees`, `its verdict matches`, a `continues` difference listed as `verdicts_differ`, the first verdict kept, and the second verdict's failed `joins` check saved in `verification.checks` and not listed. | Supported                                                      |
| AC-031                         | As above. C18 shows the `verdicts_differ` issue in the CLI summary with the step, both pages and the item.                                                                                                                                                                                                                                                                                                     | Supported                                                      |
| AC-032, AC-033, AC-034, AC-035 | As above. `costs.md` and `verifiers.md` quote estimates that C18 reproduces exactly: $0.23 / $4.81 for extraction, $0.14 / $2.49 for one break, $0.28 / $4.97 with the verifier. `cost.jsonl` agents are `judge` and `verifier` (C18).                                                                                                                                                                         | Supported                                                      |
| AC-060                         | As above. C18: turning the page-break verifier on over a saved folder logs the "judges it now" line, estimates only the verifier's request, makes 1 request and keeps the judge's verdict. The next run makes none. `reruns.md`, `verifiers.md`, `costs.md` and the FAQ say so.                                                                                                                                | Supported                                                      |
| AC-037, AC-038, AC-039         | As above. `models-and-providers.md` and `page-breaks.md` say a failed verifier request leaves the first verdict saved. C18 shows the report's verifier lines.                                                                                                                                                                                                                                                  | Supported                                                      |
| AC-040                         | Tester's scenario allocation, read by the implementation review. C13: 262 passed.                                                                                                                                                                                                                                                                                                                              | Supported                                                      |
| AC-041                         | `.github/` unchanged from `main`. Tester read the ruleset and ran Python 3.14 on unchanged code.                                                                                                                                                                                                                                                                                                               | Supported                                                      |
| AC-042                         | Tester's macOS wheel smoke run on `e1d8cb9`, whose source and scripts match HEAD. No Linux or Windows run on the reworked code (C17).                                                                                                                                                                                                                                                                          | Gap G-1                                                        |
| AC-043                         | C16: wheel and sdist rebuilt with the current README, `twine check --strict` passes. Tester's clean-install run on `e1d8cb9` still applies, because only the README changed in the package since.                                                                                                                                                                                                              | Supported                                                      |
| AC-044                         | `pyproject.toml` description and classifiers (Tester). The README names the three steps and each step's verifier, with the page-break verifier as a second judgment.                                                                                                                                                                                                                                           | Supported                                                      |
| AC-045                         | Release config and the `0.2.0` manifest unchanged from `main`. The scope limits in-cycle evidence to release readiness.                                                                                                                                                                                                                                                                                        | Supported for release readiness. The release PR follows merge. |
| AC-046                         | The guides cover running the step, the every-page rule, verdict files, the second judgment and its differences, the review list, the report, model, instructions, verifier, spend, resume and rerun. `python.md` leads with async functions. C14 and C15.                                                                                                                                                      | Supported                                                      |
| AC-047                         | C14: the generator rewrites all 13 reference pages, and after formatting they are byte-identical to HEAD.                                                                                                                                                                                                                                                                                                      | Supported                                                      |
| AC-048                         | C18 for the quoted CLI lines and estimates. Documenter's run of the `averify_breaks` example. The README quick start matches the CLI.                                                                                                                                                                                                                                                                          | Supported                                                      |
| AC-049                         | `next_cycle_inputs.md` "Pushed to later steps" adds the `repeat` cell and the differing-verdicts entries for assembly. The step 3 entries the cycle completes are gone.                                                                                                                                                                                                                                        | Supported. See L4 for the stale title.                         |
| AC-061, AC-062                 | No real run on the reworked code. The ten Anthropic runs of 2026-11-28 used the earlier verdict rules and reviewing verifier, so they do not count (C12, superseded).                                                                                                                                                                                                                                          | Gap G-2                                                        |

The implementation review's later dependencies are resolved as follows: AC-044,
AC-046, AC-047, AC-048 and AC-049 by the documentation above. AC-042, AC-061 and
AC-062 remain open as G-1 and G-2.

## Checks and Results

This pass, from the repository root on 2026-11-28, macOS arm64, Python 3.13.9 in
`.venv`, on HEAD `9dbe230` with a clean tree. The tree was clean after every
check.

- **C13.**
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`: 262
  passed, exit 0, in 11.5 s. Same count as Tester and the implementation review.
  `pytest -q --doctest-modules src`: 40 passed, 1 skipped.
- **C14.** `.venv/bin/python scripts/generate_reference_docs.py` wrote all 13
  reference pages. Prettier 3.10.1 (the pinned hook binary) `--write` on them,
  then `git status`: no change.
- **C15.** `pnpm run build` in `docs/`: 32 pages built. `pnpm run check-links`:
  "Checked local links and fragments in 32 HTML pages", exit 0. Prettier 3.10.1
  `--check` on every tracked Markdown file but `CHANGELOG.md`: all pass.
  `markdownlint-cli2` from the hook env: 243 files, 0 issues.
- **C16.** `.venv/bin/ruff check`, `ruff format --check` (101 files) and
  `ty check` on `scripts src tests`: all pass.
  `UV_CACHE_DIR=$TMPDIR/uvcache uv build --out-dir <scratch>`, then
  `.venv/bin/python -m twine check --strict`: `pydelity-0.2.0-py3-none-any.whl`
  and `pydelity-0.2.0.tar.gz` PASSED. This covers the changed README as the long
  description.
- **C17.** `gh pr list --head tz6/pipeline-step-3 --state all`,
  `gh api repos/IDinsight/pydelity/branches/tz6/pipeline-step-3` and
  `gh api .../commits/9dbe230.../check-runs`, outside the sandbox because `gh`'s
  TLS check fails inside it: pull request 16 closed at head `d2e8cca`, remote
  branch at `9dbe230`, no check runs.
- **C18.** A scratch script (not kept) started
  `tests/fixtures/mock_providers.py` with the fixture survey, page and break
  answers and ran `.venv/bin/pydelity` on `irs_form_1040a_1965_scan.pdf` with no
  real API key. The page-break verifier was turned on through a config file with
  `advanced.page_breaks.verify: true`, since the stand-in has no survey verdicts
  for the global `--verify`.
  - Paused runs 1 and 2 printed the survey estimate (about $0.24, at most $2.53)
    and the extraction estimate (about $0.23, at most $4.81) that `costs.md`
    quotes.
  - Run 3 printed the page-break estimate (about $0.14, at most $2.49, 1 break,
    up to 3 requests), then `nothing continues, 0 review issues, no verifier`,
    with 1 request.
  - Run 4, with the page-break verifier on over the same folder, logged
    `no verifier judged it, so the verifier judges it now and the judge's verdict is kept`,
    estimated only the verifier's request ($0.14 / $2.49), made 1 request and
    ended `verifier agrees`. The verdict file's `verification` holds `attempts`,
    `checks`, `differences` and `verdict`. `cost.jsonl` holds a `judge` and a
    `verifier` line. The report shows `its verdict matches`.
  - Run 5 reused everything with 0 requests.
  - A fresh folder with the verifier on and a second answer that says content
    continues: the estimate was
    `Page-break verification with its verifier cost estimate: about $0.28, at most $4.97 (1 break, up to 6 requests …)`,
    as `verifiers.md` quotes. It made 4 requests (the judge's, then the
    verifier's with 2 retries). The kept verdict says nothing continues. The one
    difference is `continues`, listed once as `verdicts_differ` in the CLI
    summary with the item and both pages. The verifier's failed `joins` check is
    in `verification.checks` and not on the review list. The report shows
    `its verdict differs in 1 place`.
- **C19.** Greps of the 249 lines the rework added to the docs and README: no
  DEV or AC IDs, KGForEdGlobal, STANDARDS, dates or step numbers, no British
  spellings, no compatibility wording and no semicolons in prose. A search of
  all docs for the reviewing verifier's wording (`corrected the verdict`,
  `correction_applied`, `passed the verdict` and similar) finds it only where
  the survey's and page extraction's verifiers are meant.
- **C20.** A planning aid for G-2, not evidence. A scratch script copied each
  `real-0.3.0/anthropic/default/<pdf>` folder without its `page_breaks/` and
  asked `pydelity.aestimate` offline, with no request. Surveys and page files
  are reused. Judging the 29 breaks again costs about $4.07 (slides $2.02, CAPS
  $0.97, W-9 $0.79, Arabic $0.15, Chinese $0.15). With only the page-break
  verifier on it costs about $8.15. The CAPS page files in the `default` folder
  are the ones extracted right (first pass, R-2).
- **C21.** `node .standards/bin/check.mjs`: passed before this pass and after
  this report and `STATE.md` were written.
- Reused without rerunning: Tester's Python 3.14 run, clean-install smoke test
  on macOS and the macOS wheel run on `e1d8cb9`, and Documenter's run of the
  `averify_breaks` example. They still apply because the code, scripts, examples
  and packaging inputs they ran are unchanged, apart from the README.

First pass (superseded, kept as history; full text in `53e978d`):

- C1 to C11 ran on `acee8e2` and `1a0cae1`, before the rework. C10 showed
  `Wheel install` passing on all three systems on `1a0cae1`. The rework changed
  the code since, so none of them is evidence now.
- C12 read the user's ten Anthropic runs of 2026-11-28 in
  `pydelity-output/real-0.3.0/anthropic/{default,verify}/`: all completed,
  $12.28 in all, 53 of 58 verdicts right. Issues R-1 to R-4 led to the rework.
  R-2 was a step 2 page-file fault in the `verify` CAPS folder, now recorded in
  `next_cycle_inputs.md`. Those runs used the earlier verdict rules and the
  reviewing verifier, so they cannot accept the reworked step.

## Findings

No material findings.

## Questions, Limitations, and Later Dependencies

Gaps that block this gate: G-1 and G-2. Both need the user.

- **G-1, `AC-042`: no Linux or Windows wheel run on the reworked code
  (reopened).** The first pass closed it with CI on pull request 16 at
  `1a0cae1`. The rework changed `src/` since, and pull request 16 is closed at
  `d2e8cca`. CI runs only on a pull request to `main` (or a push to `main`).
  - Owner: the user. Opening a pull request is outward-facing. A draft is
    enough, and the scope still keeps the merge until after sign-off and Project
    Uninstallation. Reviewer can open the draft if the user says so.
  - Needed: `Wheel install` passing on `ubuntu-latest` and `windows-latest` (and
    `macos-latest`) on a head whose content matches `9dbe230` outside
    `.standards/`.
  - Next check: read the check runs for that head and compare its content with
    the identities above.
- **G-2, `AC-061` and `AC-062`: no accepted real runs of the reworked step.**
  - `AC-061`: the user runs all three steps with default settings and real
    Anthropic models on PDFs covering a two-column right-to-left document, a
    Chinese or Japanese document, a tax or fillable form, a slide deck or
    image-heavy PDF, and CAPS, reviews verdicts, review lists and reports, and
    accepts them, with every issue raised resolved.
  - `AC-062`: the same with page-break verification's verifier on, reviewing the
    kept verdicts and the differences between the two judgments.
  - Owner: the user. An issue they raise goes to its owner first.
  - Planning note, not a requirement. Earlier verdict files still match under
    `PROMPT_VERSION` 1 (implementation review L11), so the runs need folders
    without them. Copying each `real-0.3.0/anthropic/default/<pdf>` folder to a
    new folder and deleting `page_breaks/` in the copy keeps the surveys and
    page files and judges only the breaks, for about $4.07 (C20). For `AC-062`,
    the cheapest way is to copy the folders from that run once reviewed and
    rerun them with `advanced.page_breaks.verify: true` in a config file. Each
    break then keeps its first verdict and gets only the second judgment, for
    about $4.07 more, and this also exercises `AC-060` on real data. The global
    `--verify` would also turn on the survey's and page extraction's verifiers
    and redo those steps, at more cost. Starting from the `default` folders
    avoids R-2's faulty CAPS page file.
  - Next check: record which PDFs ran, with the verifier off and on, and the
    user's acceptance or issues. If the user shares the folders, read verdicts,
    differences, review lists and reports as supporting evidence, as C12 did,
    and recheck that the inputs above are unchanged.

`Active Work.BlockedOn` holds both user actions.

Limitations (not findings). Under the scope's major-issues-only bar, none makes
delivered output wrong, loses money, fails a run or breaks a function the
acceptance review relies on.

- First pass L1 (`continue_entry` wording), L2 (the FAQ leaving out start
  markers) and L3 (`python.md` on which error names the break): resolved.
  `page-breaks.md`, `faq.md` and `python.md` now say it right (read in this
  pass).
- **L4, partly resolved.** The `next_cycle_inputs.md` loose end now asks to
  check the 0.3.0 release pull request from the `0.2.0` manifest. The file's
  title still says it holds inputs for step 3. `AC-049` covers only "Pushed to
  later steps", and the next cycle's start should refresh the title.
- **L5 (new).** `outputs.md` names `details.field`, `kept`, `verifier`, `item`
  and `entry` for a `verdicts_differ` issue, but not `details.cell`, which a
  per-cell `cell_joins` difference adds. The generated reference page describes
  the details, and the message names the cell.
- The implementation review's L1 to L5, L7 to L9 and L11 stand as recorded
  there. `next_cycle_inputs.md` records the ones that later steps need.

## Progress and Conclusion

- Superseded: the first pass's conclusions on `AC-001` to `AC-051`. The rework
  changed the verdict format, the prompt, the hint and the verifier, and retired
  seven ACs, so each current AC was assessed again against current content. What
  carries over is history only: C12's reading of the pre-rework runs, which
  explains the rework, and its limitations, rechecked above.
- Done in this pass: every input reconciled with the earlier records, and none
  changed. Every changed doc read against the code. The suite, doctests, static
  checks, reference regeneration, docs build, link check, formatting, lint and
  package check rerun. The quoted CLI lines and estimates checked against a
  stand-in run. PR and CI state read.
- The gate does not pass. No material finding is open. G-1 and G-2 are open, and
  both need the user. Final review cannot pass with open evidence gaps.
- Status `BLOCKED`. The workflow stays in `REVIEWING_FINAL`, with
  `Active Work.BlockedOn` set.
- Next, when the user acts: for G-1, read the CI on the new pull request's head.
  For G-2, read the new real runs and record the user's acceptance or issues.
  Recheck the inputs above, rerun C13 and C21 if anything changed, then mark
  this report `COMPLETE` and hand off to Synchronizer.

Plain-language summary: final review can't finish yet, but nothing in the work
needs fixing. The reworked docs match what the code does. Tests, the docs build,
link check, lint and the package check all pass, and every command line the docs
quote came out the same in a test run. Two things are missing, and both are
yours. First, the reworked code hasn't been tested on Linux and Windows. That
happens when a pull request is open, so open a draft one, or ask me to. Second,
the reworked step hasn't had real runs. The earlier ten runs used the old rules
and don't count. Judging the 29 breaks again from copies of the earlier folders
costs about $4 with the verifier off and about $4 more to add the second
judgment.
