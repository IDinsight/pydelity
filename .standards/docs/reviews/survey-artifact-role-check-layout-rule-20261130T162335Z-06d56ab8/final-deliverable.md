<!-- STANDARDS
Artifact: REVIEW
Cycle: survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8`
`ReviewKind`: `FINAL_DELIVERABLE` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

First pass, 2026-11-30, HEAD `a5882e1` on `tz6/step4`, clean tree apart from
this report, equal to `origin/tz6/step4` and to draft pull request 23's head.

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, recovery
  inactive, no outstanding obligations, `PendingVerificationCadence: NONE`,
  `BaselineReconciliation: NONE`. Current acceptance set `AC-001` to `AC-022`,
  none retired.
- Records, by the first 16 hex digits of their SHA-256, `<id>` the cycle ID.
  Each matches the documentation record's list:
  - scope `.standards/docs/scope/<id>.md` `d6681f173515781d`
  - design `.standards/docs/specs/<id>.md` `7e3a89d3bb1e7e36`
  - plan `.standards/docs/development/<id>.md` `36f9e5b372cfcc03` (`COMPLETE`)
  - verification report `.standards/docs/verification/<id>.md`
    `217d218a1a240afc` (`COMPLETE`, `FULL`, target `NONE`)
  - implementation review `.standards/docs/reviews/<id>/implementation.md`
    `c3f8c9b695061187` (`COMPLETE`, no material findings)
  - context `.standards/CONTEXT.md` `2b1de2d3b51542e9`
  - documentation record `.standards/docs/documentation/<id>.md`
    `75f6ffc95aecd8d7` (`COMPLETE`, as committed in `a5882e1`)
- Range: baseline `4910257` (0.3.0 code on `main`; `7b4808c` adds only the
  release) to `a5882e1`. Since the implementation review's `6d79a76`, only
  `25c4b50` (that review) and `a5882e1` (docs, `artifacts/next_cycle_inputs.md`,
  the documentation record, `STATE.md`) changed. `git diff --stat 6d79a76
  a5882e1` over `src`, `tests`, `scripts`, `examples`, `pyproject.toml`,
  `uv.lock`, `.github`, `README.md`, the reference pages and the release-please
  files is empty, so the code, tests, examples and generated pages are what the
  implementation review and Tester assessed.
- Docs assessed, each matching the documentation record's hash:
  `guides/page-extraction.md` `a6064669706957d5`, `guides/outputs.md`
  `c17540d5c176a2d6`, `guides/models-and-providers.md` `47f7f5ca322692cc`,
  `guides/costs.md` `d02bdb5777355821`, `guides/configuration.md`
  `252713cd69cac1d7`, `guides/reruns.md` `b2431fd58916b53f`,
  `guides/verifiers.md` `0e37e8c3b3c23afb`, `guides/page-breaks.md`
  `ede7d279a879c1f9`, `faq.md` `c3c597a282a5826c`,
  `artifacts/next_cycle_inputs.md` `42452d7166e01a8f`. Unchanged and checked:
  `README.md` `619edeafa74b140c`, `index.md` `df6c9af2751bcb2b`,
  `start/first-survey.md` `98398b4854229874`, `guides/python.md`
  `5d1abd060c15a670`, `guides/command-line.md` `4157ba376a838dd8`, and the
  reference pages `survey-checks.md`, `configuration.md`, `page-json.md`.
- Source read for the docs' claims: `extracting/validators.py`
  (`unmatched_labels`), `surveying/survey.py` (`_saved_survey` reuse),
  `surveying/schemas.py` (`Artifact`), `surveying/prompts.py` (the rule),
  `extracting/prompts.py` (`_images_line`), `extracting/extraction.py` (module
  and `plan_pages` docstrings), `pydelity.arun` and `pydelity.aestimate`
  signatures.
- Pull request 23 (draft, `tz6/step4` into `main`, head `a5882e1`): CI state
  read with `gh`. Its diff also holds the STANDARDS installation (`.agents/`,
  `.claude/`, `.codex/`, `.standards/`), which the protocol removes by reset or
  uninstallation before merging.
- Real runs, at first read: none on this cycle's code. The newest folder under
  `pydelity-output/` was `gpf-math-0.3.0-nbr/` (2026-11-29 18:37 local), before
  `f5932e8`, the cycle's first code commit (2026-11-30 12:18 local).
- Real runs, on resume the same day: the user ran the commands this review gave
  on HEAD `a5882e1` with the tree unchanged (only this report and `STATE.md`
  modified), between 18:54 and 19:06 UTC, into `pydelity-output/real-0.4.0/`:
  `default/<pdf>` for the five acceptance PDFs and the Japanese gazette,
  `neighbors-0/` (CAPS excerpt, slides) and `neighbors-2/` (CAPS excerpt) each
  starting from a copy of the default run's `pdf_survey.json`, and
  `verify/japan_official_gazette_2019_extra_9`, with terminal output in
  `logs/`. Read in R9 to R12. For comparison: `real-0.3.0-nbr/anthropic/default/`
  (0.3.0, one page on each side) and the earlier gazette runs.
- Project references: `NONE` (`.standards/project-references/reviewer/` does
  not exist).
- Session: opened by a fresh `/reviewer` invocation. This conversation holds no
  scoping, design, implementation, test or documentation authoring. The client
  gives no session metadata, so freshness is not machine-certified. This review
  runs on Claude Opus 5.5; the models that wrote the work are not recorded.

## Contract and Evidence Assessment

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| `AC-001`, `AC-022` and their criteria | Implementation review rows, Tester V0, S1–S5 with controls; code unchanged since (range above) | Supported. Reused: nothing they rest on changed. |
| `AC-002`, `AC-003`, `AC-004` and criterion | Implementation review rows, Tester S1–S4; code unchanged | Supported. Reused as above. |
| `AC-005` and criterion | Implementation review row, Tester E3; code unchanged | Supported. Reused as above. No user doc describes prompt text, so none was needed; `next_cycle_inputs.md` records the sentence. |
| `AC-006` | Implementation review row, Tester C1–C3; R2 (setting values and error re-run here) | Supported. |
| `AC-007`, `AC-008` and criteria | Implementation review rows, Tester E1–E2, E4–E5, scratch EE 8; code unchanged | Supported. Reused as above. |
| `AC-009` and criterion | Tester R1; code unchanged | Supported. Reused as above. |
| `AC-010` and criterion | Tester B1–B2, EE 8; R2 (estimates at 0, 1, 2 re-run here) | Supported. |
| `AC-011` and criterion | Reused example-config test; `examples/config.{json,yaml}` hold `neighbor_pages: 1` | Supported. |
| `AC-012` | Tester scenario list; suite re-run here (R3) | Supported. |
| `AC-013` | Pull request 23 at `a5882e1` (R4); local suite and lint (R1, R3) | Supported. CI passes on HEAD on 3.13 and 3.14, and "Lint and test" and "TruffleHog secret scan" pass. `.github/` and the ruleset inputs are unchanged from `main` (Tester EE 10, still applicable). The implementation review's later dependency is resolved. |
| `AC-014` | `guides/outputs.md` "The review list", `guides/page-extraction.md` "Check the survey first", reference `survey-checks.md` C8 | Supported. What it checks (artifacts listed, no label with role `artifact`, `other` never counts), that a failing answer goes back and a failing verifier correction goes back and is not kept, and that a kept failing answer gets an `artifact_label` issue whose `details` hold the artifact count and the labels' roles, all match `check_artifact_label`, `_kept_answer` and `unmatched_labels`. |
| `AC-015` | `guides/page-extraction.md` "Choose the neighboring pages" and "How a page is read", `costs.md`, `models-and-providers.md`, `reruns.md`, `verifiers.md`, `page-breaks.md`, `faq.md`, `configuration.md`; wording sweep (R5) | Supported. Values, default, what a request shows at each value and at the PDF's edges, unselected neighbors still shown, the verifier's same images, cost, up to 3 or 5 images, no CLI option, the settings error and re-extraction all match the code. No docs page, reference page or docstring says a request shows at most one page on each side. The implementation review's later dependency is resolved. |
| `AC-016` | Reference pages unchanged by `just lint` (R1); quoted CLI estimates and the new Python form re-run (R2); docs build and link check (R1) | Supported. Every quoted estimate line re-run here matches, including the corrected $10.67. The new Python example's `advanced=` keyword passes through `**settings`, as the other guides' examples do. The implementation review's later dependency is resolved. |
| `AC-017` | `artifacts/next_cycle_inputs.md` diff read in full against the code | Supported. Both entries are gone from "Pushed to later steps" and their content that still matters sits under Risks and Observations. "User decisions" holds the check-not-hint choice, version numbers kept at 1, the setting's range, default, sides, no CLI option and page-file field, Anthropic-only runs and the review bar. Claims checked: a 0.3.0 page file lacks the required field and loads as damaged; a 0.3.0 `pdf_survey.json` is reused as saved (`_saved_survey` compares only the fingerprint) with no `artifact_label` result; neighbor labels keep "page index" lower case. The scope's non-goals are recorded as limits, not deferred work, as the scope frames them. |
| `AC-018` | CI `Wheel install` on ubuntu, macOS and Windows at `a5882e1` (R4); Tester EE 11 | Supported. |
| `AC-019` | Manifest `0.3.0`, `pyproject.toml` `0.3.0`, release-please files unchanged from `main` (R6); Tester EE 10 | Supported for release readiness, which the scope limits in-cycle evidence to. Release-please opening 0.4.0 happens after sign-off and merge. See L1 on the merge title. |
| `AC-020` | Real runs `real-0.4.0/default/` and `verify/` (R9, R10, R12) | Supported. The user accepted the runs on 2026-11-30 ("Accept the runs"), closing G-1. All six default runs complete every step. Every survey passes all eight checks first time, `artifact_label` last, and has a label with role `artifact`; the verifier run's survey verifier passes the answer. No run lists `no_matching_label`. Review lists match or are shorter than 0.3.0's for the same PDFs. |
| `AC-021` | Real runs `real-0.4.0/neighbors-0/` and `neighbors-2/` (R9, R11, R12) | Supported. The user accepted the runs on 2026-11-30 ("Accept the runs"), closing G-1. Page files record 0 or 2; each request's input tokens match the images the setting asks for; the CAPS text is the same at 0, 1 and 2; spend is below each estimate and rises with the count. |

Tester's formal tests and controls, the implementation review's diagnostics and
this review's re-runs agree. Rows marked "reused" rest on evidence whose code,
tests and contract have not changed since it was taken.

## Checks and Results

All from the repository root on macOS arm64 at `a5882e1`, on 2026-11-30. `uv`
and `gh` ran outside the sandbox, which blocks uv's cache and fails TLS
verification for `api.github.com`.

- **R1.** `node .standards/bin/check.mjs`: "STANDARDS check passed." `just lint`,
  exit 0: STANDARDS check, markdownlint, ruff, `ty check`, interrogate 100% and
  zizmor pass; `git status` afterwards lists only this report, so the reference
  pages match the code. In `docs/`, `pnpm run build`: 32 pages, exit 0;
  `pnpm run check-links`: "Checked local links and fragments in 32 HTML pages.",
  exit 0. The built `guides/page-extraction/` holds the
  `choose-the-neighboring-pages` anchor, and `guides/outputs/` and
  `guides/page-extraction/` hold `artifact_label`.
- **R2.** Scratch `<scratchpad>/rev/est_check.py`, not in the repository, run
  with `.venv/bin/python`. It started `MockProviders` with the 1040A scan's
  canned answers and ran `.venv/bin/pydelity` on the scan three times, no spend:
  - survey "about $0.24, at most $2.53", extraction "about $0.27, at most
    $4.94", both as `first-survey.md`, `costs.md` and `verifiers.md` quote;
  - with `advanced.extraction.verify` in a config file, extraction with its
    verifier "about $0.54, at most $10.67", as `verifiers.md` now quotes.
  - `pydelity.aestimate` on the CAPS excerpt with
    `advanced={"extraction": {"neighbor_pages": N}}`, the docs' Python form:
    extraction expected $1.11, $1.38, $1.61 at 0, 1, 2. At 3 it raises
    `ConfigError` naming `advanced.extraction.neighbor_pages`.
- **R3.** `uv run --locked pytest tests --numprocesses auto -q -p
  no:cacheprovider` (3.13): 292 passed. Doctests: 42 passed, 1 skipped.
- **R4.** `gh pr view 23`: head `a5882e1`, draft, open. "Lint and test (Python
  3.13)", "Lint and test", "Test (Python 3.14)", "Wheel install" on
  macos-latest, ubuntu-latest and windows-latest, "Build the docs" and
  "TruffleHog secret scan" all succeeded; "Publish to GitHub Pages" skipped, as
  on a pull request.
- **R5.** `grep -rniE` over `README.md`, `docs/src/content/docs`, `src`,
  `scripts` and `examples` for "C1 to C7", "seven checks", "one page on each
  side", "1 to 3 images", "page before and the page after", "pages before and
  after it" and "three page images": every hit says "by default", names the
  setting, or gives the count (`extraction.py` module and `plan_pages`
  docstrings, `_images_line`).
- **R6.** `git diff --stat 7b4808c a5882e1` over the release-please files,
  `.github`, `pyproject.toml` and `uv.lock`: empty. Manifest `0.3.0`.
- **R7.** Real-run search: `find pydelity-output -newermt "2026-11-30 12:00"`
  finds nothing.
- **R8.** Planning aid, not evidence: `pydelity.aestimate` (no key, no spend)
  for a full default run gives the Japanese gazette about $0.33 (at most $4.86)
  and the CAPS excerpt about $2.90 (at most $41.01); the CAPS excerpt's whole
  run is about $2.63 at `neighbor_pages` 0 and $3.13 at 2.

- **R9.** Scratch `<scratchpad>/rev/runs.py`, not in the repository, over every
  `real-0.4.0` folder: `run.json` steps, `pdf_survey.json` checks, labels,
  artifacts and verification, the review list, each page file's
  `inputs.context.neighbor_pages`, and `cost.jsonl` by step and agent.
  - Default runs: all `completed`, survey, extraction and page-break
    verification each `completed` (page breaks `skipped` on the one-page
    gazette). Every survey lists 2 to 4 artifacts and has a label with role
    `artifact` (gazette: `running_header` and `masthead`); all eight checks pass
    on attempt 1. Review lists: slides `text_dropped` 4 (the footer line on four
    slides), W-9 `text_added` 1, Arabic `text_dropped` 12 and `text_added` 10,
    gazette `form_fields` 1, `text_dropped` 1, `text_added` 6, CAPS and Chinese
    none. No `no_matching_label` anywhere. Every page file records
    `neighbor_pages` 1.
  - Neighbor runs: survey `reused`, extraction `completed`, then the pause after
    page extraction. Page files record 0 (CAPS 8, slides 16) or 2 (CAPS 8).
    `run.json` `settings` records the value. Review lists: slides `text_dropped`
    4, CAPS none at either value.
  - Verifier run (gazette): survey verifier `passed`, no correction; extraction
    and its verifier ran; review list empty.
- **R10.** Against 0.3.0 (`real-0.3.0-nbr/anthropic/default/`, one page each
  side): same statuses; review lists equal (Arabic, CAPS, Chinese) or shorter
  (slides lose `reading_order` 1, W-9 `text_added` 6 to 1). Gazette counts equal
  the `real-hints` Anthropic runs; the first `real/anthropic` run, with no
  `artifact` label and 3 `no_matching_label` issues, is the case C8 now
  catches. Extraction requests rose from check retries: slides 20 to 27, W-9 6
  to 7, Arabic and Chinese 2 to 3; extraction spend $1.65 to $1.84 on the slides.
- **R11.** Neighbors: extractor input tokens per request on the CAPS excerpt are
  about 10,400 for every page at 0; 15,300 at the ends and 20,200 inside at 1;
  20,200, 25,000 and 29,900 by distance from the ends at 2. That is about
  4,800 tokens per page image, and the counts match 1, 2 or 3, and 3, 4 or 5
  images per request as `AC-007` and `AC-010` expect. Slides at 0: about 10,200
  per request, against 15,200 and 20,000 at 1. Order-insensitive comparison of
  item and cell text: the CAPS excerpt is identical on every page at 0, 1 and
  2, each page one table with the same five items, as in 0.3.0. Slides at 0
  differ from 1 on three slides, only in line breaks and how contact lines are
  grouped.
- **R12.** Spend against the printed estimate (logs and `cost.jsonl`):
  - default: slides $3.11 (estimate $5.46), W-9 $2.16 ($2.44), CAPS $1.73
    ($2.90), Arabic $0.90 ($0.78), Chinese $0.69 ($0.72), gazette $0.21 ($0.32);
    total $8.80 against $12.62. The Arabic run's extraction, $0.66 against
    $0.37, has one retry.
  - CAPS extraction at 0, 1, 2: $0.61, $0.96, $1.20 against $1.08, $1.38,
    $1.59. Slides extraction at 0: $0.97 against $1.90 (at 1: $1.84 against
    $2.53).
  - gazette with verifiers: $0.36 against $0.64.
  - All runs: $11.94. No `max_cost` was set; spend control was not exercised.

Not run: the docs site's deployment and the release (after merge, outside
in-cycle evidence by the scope).

## Findings

**No material findings.**

## Questions, Limitations, and Later Dependencies

- **G-1, `AC-020` and `AC-021`: closed.** The user accepted the runs on
  2026-11-30 ("Accept the runs") and raised no issue. What follows is the
  reading the acceptance rests on.
- G-1 on resume, before the user's call: the runs exist and are read; waiting on
  the user's acceptance. R9 to R12 read them as the next check below asks, and Reviewer
  finds nothing to raise: every run completes, every survey has its furniture
  label and passes C8 first time, no `no_matching_label` issue appears, page
  files record the setting, each request carries the images the setting asks
  for, the CAPS excerpt's content is the same at 0, 1 and 2, and spend stays
  under the estimate except the Arabic run's extraction (a recorded risk:
  estimates count too few tokens for non-Latin text). `AC-020` and `AC-021`
  accept the runs only once the user accepts them or every issue the user raises
  is resolved. `Active Work.BlockedOn` holds this question.
- **L3 (observations from the runs, non-blocking, no AC behind them).**
  - No survey left out the furniture label, so no real run sent an answer back
    for C8. The send-back and review-list paths rest on Tester's mocked tests
    (S1 to S4). The gazette, whose first Anthropic survey had no `artifact`
    label, kept it in both 0.4.0 runs.
  - Check retries on page extraction rose on the slides (4 retries in 0.3.0, 11
    at 1 and 3 at 0 in 0.4.0, from the same instructions), adding about $0.19
    to the default run. The logs at INFO level do not say which checks failed,
    so the cause is unknown. The kept answers pass every check and the review
    list is shorter than 0.3.0's.
  - The CAPS excerpt is one table per page at every setting, so these runs do
    not show the neighbors' or the label sentence's effect on boxes in two
    forms; the scope makes no claim about that.
  - Extraction spend on the CAPS excerpt rose $0.35 from 0 to 1 and $0.24 from
    1 to 2 (edge pages carry fewer neighbors, and caching cuts repeated text).
- G-1 as it stood before the runs, kept as history: no real run on this cycle's
  code. Every other AC had current evidence.
  - Owner: the user. An issue the user raises goes to its owner first, and the
    ACs accept the runs only with every raised issue resolved.
  - Needed, with real Anthropic models, in new output folders or with
    `--overwrite` (each `PROMPT_VERSION` stays 1, and a 0.3.0 survey would be
    reused without the new rule or check):
    - `AC-020`: the survey, page extraction and page-break verification with
      default settings, on PDFs of the user's choice, with their outputs,
      review lists and HTML reports reviewed and accepted.
    - `AC-021`: page extraction at `neighbor_pages` 0 or 2 (or both) on PDFs of
      the user's choice, with page files, review lists, HTML reports and the
      spend against the estimate reviewed and accepted.
  - Next check, once the runs exist: each `pdf_survey.json` lists eight checks
    with `artifact_label` last; where a survey lists artifacts, a label has role
    `artifact` or the issue is listed; no `no_matching_label` issue for page
    furniture where the survey has the label; page files record
    `inputs.context.neighbor_pages` at the value used; the page files and review
    lists at 0 or 2 against the default run on the same PDF; `cost.jsonl` spend
    against the printed estimate. Then ask the user to accept
    the runs or raise issues.
  - Planning note, not a requirement: the gazette and the whole CAPS PDF with
    verifiers are where the survey dropped the furniture label before
    (`next_cycle_inputs.md`). The CAPS excerpt's tables and boxes cross pages,
    so it shows the neighbors' effect. R8 gives rough costs.
- **L1: the merge title decides AC-019's release.** Pull request 23's title is
  "Tz6/step4". The scope says the cycle reaches `main` as one non-breaking
  `feat:` commit, the squash-merged pull request's title. A merge under a title
  that is not a `feat:` Conventional Commit would not make release-please open
  0.4.0. Not a defect in any record: the merge happens after sign-off and
  STANDARDS removal, and its title is the user's to set.
- **L2:** design limitations stand as recorded and are not material under the
  major-issues bar: a dropped `artifact` label passes C8; the pre-survey text
  allowance is a few hundred characters off at 0 and 2; at 2 a page renders up
  to five times and neighbors' rotations stay outside the fingerprint.
- Earlier later dependencies, now resolved: `AC-013` (R4), `AC-014`, `AC-015`,
  `AC-016`, `AC-017` (rows above). `AC-019`'s release itself stays after merge,
  as the scope limits in-cycle evidence to readiness.

No gap or blocking question remains. `Active Work.BlockedOn` is `NONE`.

## Progress and Conclusion

- Done on the user's call (2026-11-30): the user accepted the runs, so G-1 is
  closed and `AC-020` and `AC-021` are supported. Before closing, HEAD,
  `origin/tz6/step4` and pull request 23's head were still `a5882e1`, only this
  report and `STATE.md` had changed in the tree, every record hash under
  **Assessed Inputs and Scope** still matched, and no file under
  `pydelity-output/real-0.4.0/` had changed after the last run's log.
- The gate passes. No material finding or assessment gap remains, every current
  AC and technical criterion has current evidence, every earlier later-role
  dependency is resolved (`AC-019`'s release itself follows sign-off and merge,
  outside in-cycle evidence by the scope), and no question or obligation owned
  by this review is open. Status `COMPLETE`.
- Next: hand off to Synchronizer (normal forward route, `FULL_DELIVERABLE`).
- Plain summary at close: the final review passes. The code, tests, docs,
  planning notes and your real runs all hold up, and you accepted the runs.
  Synchronizer comes next. Before merging, remember L1: the squash-merge title
  must be a `feat:` commit for release-please to open 0.4.0.

Resume-pass progress, kept as history:

- Done on resume (2026-11-30): HEAD, `origin/tz6/step4` and pull request 23's
  head are still `a5882e1`, with only this report and `STATE.md` changed, so
  every assessed input still matches. The user's runs read (R9 to R12), with
  nothing to raise and the observations in L3.
- Still blocked: `AC-020` and `AC-021` wait on the user's acceptance of the
  runs (G-1). On acceptance: close G-1, recheck the inputs, set `COMPLETE`,
  clear `BlockedOn` and hand off to Synchronizer. On an issue: route it to its
  owner.
- Plain summary on resume: the runs look good. Every run finished, every survey
  kept its furniture label and passed the new check, nothing was labeled
  `other` for want of a label, the setting showed exactly the pages it should,
  and the CAPS text came out the same at 0, 1 and 2. You spent $11.94 against
  estimates of about $17.83. The review needs your acceptance of the runs to
  pass.

First-pass progress, kept as history:

- Done: every input reconciled against the documentation record; the docs and
  `next_cycle_inputs.md` diffs read in full against the code; every current AC
  and technical criterion accounted for; R1 to R8 run.
- The gate does not pass yet. No material finding is established, and the code,
  tests, docs and notes hold up. `AC-020` and `AC-021` need the user's real
  runs and acceptance (G-1). Status `BLOCKED`.
- Next: when the user reports the runs, read them as G-1's next check says,
  recheck that HEAD and the inputs above are unchanged, then ask the user to
  accept the runs or raise issues. If accepted, close G-1, set this report
  `COMPLETE`, clear `BlockedOn` and hand off to Synchronizer.
- Plain summary: nothing is wrong with the work. The new check, the label
  sentence and the `neighbor_pages` setting match the scope, the docs describe
  them accurately, the quoted costs are right, and CI passes on pull request
  23. The one thing missing is the real runs the scope asks you to do and
  accept, so this review waits on them.
