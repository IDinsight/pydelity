<!-- STANDARDS
Artifact: REVIEW
Cycle: survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8`
`ReviewKind`: `IMPLEMENTATION` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, no recovery, no
  outstanding obligations, `BlockedOn: NONE`. Current acceptance set `AC-001` to
  `AC-022`, none retired.
- Contract (SHA-256, first 16 hex digits):
  - Scope `.standards/docs/scope/<id>.md`: `d6681f173515781d`.
  - Design `.standards/docs/specs/<id>.md`: `7e3a89d3bb1e7e36`.
  - Plan `.standards/docs/development/<id>.md`: `36f9e5b372cfcc03`
    (`COMPLETE`, `AFTER_IMPLEMENTATION`, `Current Increment: NONE`, DEV-001 to
    DEV-005 `DONE`).
  - Verification report `.standards/docs/verification/<id>.md`:
    `217d218a1a240afc` (`COMPLETE`, `FULL`, target `NONE`).
  - Context `.standards/CONTEXT.md`: `2b1de2d3b51542e9`.
- Range: baseline `4910257` (0.3.0 code on `main`; `7b4808c` adds only the
  release) to `6d79a76` on `tz6/step4`, clean tree. Implementation in `f5932e8`
  (DEV-001), `e7c9d17` (DEV-002), `6864664` (DEV-003), `5d13aac` (DEV-004),
  `6619d2b` (DEV-005); Tester's test changes in `6d79a76`, whose
  `git diff 6619d2b 6d79a76 -- tests` hashes to `4fce8f137151d370`, the identity
  the verification report records for its uncommitted test changes. No
  untracked, staged or deleted content.
- Source assessed: `src/pydelity/surveying/{validators,prompts,agents,llm,schemas}.py`,
  `src/pydelity/review.py`, `src/pydelity/config/schemas.py`,
  `src/pydelity/extracting/{extraction,prompts,llm,schemas}.py`,
  `src/pydelity/costs/budget.py`, `src/pydelity/pipeline/runner.py`,
  `scripts/generate_reference_docs.py`, `examples/config.{json,yaml}` and the six
  regenerated reference pages. Unchanged boundaries read: `_extract_page`
  neighbor rendering, `_content` ordering, `request_sizes`,
  `providers/ledger_model.py` image counting, the runner's pause after a new
  survey, `.github/workflows/ci.yml`.
- Tests assessed: the nine changed files under `tests/` and the fixtures they
  use.
- Environment: macOS arm64, uv-managed CPython 3.13 (`.venv`) and 3.14
  (`UV_PROJECT_ENVIRONMENT=$TMPDIR/venv-py314-rev`), `uv.lock` unchanged.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Excluded: guides, README and `artifacts/next_cycle_inputs.md` (Documenter's,
  not yet changed); real model runs (the user's, `AC-020`, `AC-021`).
- Session: opened by a fresh `/reviewer` invocation; this conversation holds no
  scoping, design, implementation, test or documentation authoring. The client
  gives no session metadata, so freshness is not machine-certified. This review
  ran on Claude Opus 5.5; the models that produced the work are not recorded, so
  whether a different model reviewed is unknown.

## Contract and Evidence Assessment

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| `AC-001` and its criterion (fails exactly when artifacts and no `artifact` role; at most one failure) | `check_artifact_label` (`surveying/validators.py`); Tester V0, S1–S4 and control `no_c8` | Supported. Reads only `answer.artifacts` and label roles, returns one failure or none. The `other` label is appended after the checks (S1 profile). |
| `AC-022` and its criterion (both survey system messages hold the rule) | `surveying/prompts.py` `_RULES`; Tester S5, S2–S3, control `no_survey_rule` | Supported. One shared sentence, no document, label or language named. |
| `AC-002` | `CHECKS` registration; existing `retry_message`; Tester S2–S4; runner pause logic | Supported. Sent back with the C8 message, kept after retries with its review issue. The run continues to the pause every new survey gets (`pause: True`), so "the run goes on" holds. |
| `AC-003` | Existing verifier validator and `_kept_answer` over `CHECKS`; Tester S1 | Supported. Correction failing C8 is sent back, not kept; the surveyor's `artifact` label reaches `page_context`. |
| `AC-004` and criterion (`artifact_label` last in `CHECKS` and `SurveyCheckName`, no other list) | `review.py`, `validators.py`; Tester S4; reference pages | Supported. |
| `AC-005` and criterion | `_LABELS_HEADING`; Tester E3, control `old_labels_heading`; Reviewer diagnostic | Supported. Once in each prompt, after the rules, before the first label. |
| `AC-006` and criterion | `ExtractionConfig.neighbor_pages` (`ge=0, le=2`, default 1); Tester C1–C3 | Supported. Out-of-range values raise the settings error naming the path before any request. |
| `AC-007` and criterion | `_neighbor_indexes`, `_neighbors`, `_content`, `_extract_page`; Tester E1–E2, E4–E5, doctests; Reviewer diagnostic | Supported. Neighbors from `i − N` to `i + N` inside the PDF, page order, independent of `pages`; at 0 only the page's image; at 1 identical to 0.3.0. |
| `AC-008` and criterion | `_rules`, `_images_line`, `neighbor_label`; Tester E1–E2, E4–E5; Reviewer diagnostic | Supported. No paragraph at 0, 0.3.0 paragraph at 1, two-page paragraph at 2; images line agrees with carried images on every page of 1- to 6-page PDFs. The one-form rule's "neighboring page" at 0 is kept by design and scope and describes no image. |
| `AC-009` and criterion | `PageContext.neighbor_pages` inside `PageInputs`; Tester R1, control `context_ignores_setting` | Supported. |
| `AC-010` and criterion | `request_sizes_before_survey`, both runner call sites, `request_sizes`, ledger image count; Tester B1–B2, controls `fixed_neighbors`, `run_path_at_one`, EE 8 | Supported. Spend control counts the images each real request carries, so it follows the setting with no change. After-survey sizes at 0 and 2 rest on Tester's executed scratch check and the unchanged `1 + len(page.neighbors)` over neighbors that E4–E5 verify; sufficient. |
| `AC-011` and criterion | `examples/config.{json,yaml}`; reused example-config test | Supported. |
| `AC-012` | Tester scenario list; `_no_provider_access` | Supported. Every listed case has a test; both providers mocked. |
| `AC-013` | Reviewer re-run of tests on 3.13 and 3.14, doctests, `just lint`, `prek run --all-files`; Tester EE 10 | Supported locally: every command CI's lint-and-test and 3.14 jobs run passes, and `.github` and the ruleset are unchanged. Later dependency: the GitHub run itself (see below). |
| `AC-014` | none yet | Permitted later dependency, Documenter. |
| `AC-015` | Docstrings and reference pages (Reviewer grep); guides unchanged | Docstrings and reference pages supported. Guides permitted later dependency, Documenter (`guides/page-extraction.md:42`, `guides/models-and-providers.md:69`). |
| `AC-016` | `just lint` leaves no change; reference pages read | Reference pages supported. README and guide examples permitted later dependency, Documenter. |
| `AC-017` | none yet | Permitted later dependency, Documenter. |
| `AC-018` | Tester EE 11 (build, `twine check --strict`, smoke 13/13) | Supported. Reused: `6d79a76` changed only tests and STANDARDS records, not packaging inputs. |
| `AC-019` | Tester EE 10 (manifest, release config) | Setup supported by inspection. Release PR permitted later dependency, after sign-off and merge. |
| `AC-020`, `AC-021` | none | Permitted later dependencies, user. |

Developer self-checks, Tester's formal tests and controls, and Reviewer
diagnostics agree. No compatibility code was added for 0.3.0 outputs:
`PageContext.neighbor_pages` is required with no default, and no fallback,
alias or migration exists.

## Checks and Results

All from the repository root at `6d79a76`, clean tree. `uv` commands ran outside
the sandbox, which denies writes to uv's cache (`Operation not permitted` under
`~/.cache/uv`).

1. `node .standards/bin/check.mjs`: "STANDARDS check passed."
2. `uv run --locked pytest tests --numprocesses auto -q -p no:cacheprovider`
   (3.13): 292 passed, exit 0.
3. `uv run --locked pytest --doctest-modules src -q -p no:cacheprovider`: 42
   passed, 1 skipped, exit 0.
4. `just lint`: exit 0; `git status` empty afterwards, so the reference pages
   match the code.
5. `uv run --locked prek run --all-files`: every hook passed, exit 0 (CI's "Run
   every git hook" step).
6. `UV_PROJECT_ENVIRONMENT=$TMPDIR/venv-py314-rev uv run --locked --python 3.14
   pytest tests --numprocesses auto -q -p no:cacheprovider`: 292 passed, exit 0.
7. Scratch `$TMPDIR/rev/rev_check.py`, not in the repository: for counts 0–2,
   PDFs of 1–6 pages and every page, the images line names the images each
   request carries; the paragraph is present exactly when the count is above 0
   and holds the two-page sentence at 2; the label sentence appears once in both
   system messages; neighbor labels read "The page"/"Two pages" by distance with
   "page index" in lower case. At count 1, both prompts' system messages equal
   `4910257`'s apart from the label sentence, user messages and neighbor labels
   are equal. 0 problems.
8. Scratch `$TMPDIR/rev/rev_zero.py`: at count 0 the only sentence mentioning
   another page is the Containers one-form rule.
9. Inspection: `grep` of the added lines under `src`, `scripts`, `examples` and
   `docs` for process wording (versions, DEV/AC IDs, cycle, dates): none.

Not rerun: the wheel build and smoke test (Tester EE 11, reused as above) and
the GitHub CI run (no pull request exists).

## Findings

**No material findings.**

## Questions, Limitations, and Later Dependencies

No blocking question.

Later dependencies, permitted at this stage, each under its AC:

| AC | Owner | Evidence still required |
| --- | --- | --- |
| `AC-013` | User, then final Reviewer | The pull request to `main` runs CI's "Lint and test", 3.14 tests and wheel jobs, and they pass. |
| `AC-014` | Documenter | Guides describe C8, that it can send the survey's or its verifier's answer back, and what is listed when a final answer still fails it. |
| `AC-015` | Documenter | Guides describe `neighbor_pages` as the AC lists, and the two guide lines above no longer say a request shows only the page before and after. |
| `AC-016` | Documenter | README and docs commands and code examples match 0.4.0. |
| `AC-017` | Documenter | `artifacts/next_cycle_inputs.md` updated as the AC lists. |
| `AC-019` | Release after sign-off and merge | release-please opens the 0.4.0 pull request (`v0.4.0`). |
| `AC-020` | User | Real Anthropic runs at default settings reviewed and accepted, on new output folders or with `--overwrite`. |
| `AC-021` | User | Real Anthropic page extraction at a `neighbor_pages` other than 1, with spend against the estimate, reviewed and accepted. |

Limitations, not material under the major-issues-only bar, as the design
records them: a model-given label with role `artifact` that the profile later
drops passes C8; the pre-survey text allowance is a few hundred characters off
at 0 and 2; at 2 a page is rendered for up to five requests and neighbors'
rotations stay outside the fingerprint.

## Progress and Conclusion

- Done: every current AC and technical criterion accounted for; source, tests,
  fixtures, generated pages and examples inspected; diagnostics above run.
- The implementation review gate passes. The remaining items are later-role
  dependencies, not present-phase gaps.
- Plain summary: the furniture-label check, its survey rule, the new label
  sentence and the `neighbor_pages` setting behave as the scope and design say,
  on both Python versions, and the tests catch each change being undone. The
  guides, the release and the user's real runs are still to come.
- Next: hand off to Documenter.
