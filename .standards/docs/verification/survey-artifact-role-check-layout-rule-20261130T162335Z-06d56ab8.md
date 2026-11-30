<!-- STANDARDS
Artifact: VERIFICATION
Cycle: survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8
-->

# Verification Report

`Cycle`: `survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8`
`Mode`: `VERIFY` `Status`: `COMPLETE` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Scope `.standards/docs/scope/<id>.md` (SHA-256 `d6681f173515781d`,
  `AC-001`–`AC-022`), design `.standards/docs/specs/<id>.md`
  (`7e3a89d3bb1e7e36`), plan `.standards/docs/development/<id>.md`
  (`36f9e5b372cfcc03`, `COMPLETE`, `AFTER_IMPLEMENTATION`,
  `Current Increment: NONE`, DEV-001 to DEV-005 `DONE`), context
  `.standards/CONTEXT.md` (`2b1de2d3b51542e9`). Current acceptance set:
  `AC-001` to `AC-022`, none retired.
- Implementation: `f5932e8` (DEV-001), `e7c9d17` (DEV-002), `6864664` (DEV-003),
  `5d13aac` (DEV-004), `6619d2b` (DEV-005) on `tz6/step4`, clean tree at
  `6619d2b` when this pass started, pushed to `origin/tz6/step4`. Active-change
  source:
  `src/pydelity/{review.py,config/schemas.py,costs/budget.py,pipeline/runner.py}`,
  `src/pydelity/surveying/{agents,llm,prompts,schemas,validators}.py`,
  `src/pydelity/extracting/{extraction,llm,prompts,schemas}.py`,
  `examples/config.{json,yaml}`, `scripts/generate_reference_docs.py` and six
  regenerated pages under `docs/src/content/docs/reference/`. Of these,
  `costs/budget.py`, `surveying/{agents,llm,schemas}.py` change docstrings only.
- Tests assessed: this pass's uncommitted changes to nine files under `tests/`
  (SHA-256 of `git diff -- tests` at `6619d2b`: `4fce8f137151d370`), listed
  under Resume or Handoff.
- Environment: macOS arm64, uv-managed CPython 3.13.9 (`.venv`) and 3.14.10
  (`UV_PROJECT_ENVIRONMENT=$TMPDIR/venv-py314`), `uv.lock` unchanged.
- Reason: initial full verification after Developer's `FORWARD` handoff.
- Session: this Tester conversation holds no Developer implementation history.
  The client gives no session metadata, so freshness is not machine-certified.
- Purpose `FULL`, target `NONE`.
- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist). Shipped reference loaded: `references/llm-api-testing.md` (the change
  builds survey and page extraction requests).

## Acceptance Evidence

Scenario IDs are defined under Scenario Budget. "EE n" points to Execution
Evidence item n. Every test named passed in EE 3 and EE 4.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001 | V0, S1–S4; inspection of `check_artifact_label` | Verified. An answer or correction listing artifacts with no `artifact` label fails C8 (S1–S4). An answer with no artifacts and no `artifact` label passes every check (V0, and every existing survey test using the default answer). The check reads only `answer.artifacts` and `answer.labels` roles, never names, and returns at most one failure. The `other` label is added to the profile after the checks and has role `body` (S1 profile). Control `no_c8` fails V0 and S1–S4 (EE 6). |
| AC-001 / design: fails exactly when artifacts and no `artifact` role, at most one failure | S4 (one failure with `artifacts: 2`, `proposed`), inspection | Verified. |
| AC-022 | S5, S2–S3 | Verified. The rule sentence is in both the surveyor's and the survey verifier's system message once and in no user message (S5), and in each surveyor request (S2–S3). It names no document, label or language (inspection). Control `no_survey_rule` fails S5, S2 and S3 (EE 6). |
| AC-022 / design: both `system_message`s contain the sentence | S5 | Verified. |
| AC-002 | S2–S3 (Anthropic and OpenAI), S4; inspection of `retry_message` | Verified. A surveyor answer failing C8 is sent back with the C8 message and then kept once it passes (S2–S3). A final answer still failing it is kept, the run pauses for review as for other survey failures, and the failure is listed (S4). `retry_message` lists the failures of every check in `CHECKS` order, so C8's message joins any other failure's. |
| AC-003 | S1 | Verified. A verifier correction dropping the `artifact` label is sent back once and, still failing, is not kept (`correction_applied` false, C8 failed after 2 attempts). The surveyor's `Furniture` label reaches the page context that page extraction builds. |
| AC-004 | S4 | Verified. `pdf_survey.json` lists all eight checks in order with C8 failed, its review issue names `artifact_label`, and `run.json` and `report.html` name it. |
| AC-002–AC-004 / design: `artifact_label` last in `CHECKS` and `SurveyCheckName`, no other list | S4, V0, inspection | Verified. Both end with `artifact_label`. No other survey code path lists check names (`SurveyProblemCategory` lists verifier problem categories). |
| AC-005 | E3 | Verified. Both page prompts contain the sentence once, after the rules and right before the first label line. Control `old_labels_heading` fails E3 (EE 6). |
| AC-006 | C1–C3, EE 7 | Verified. `ExtractionConfig()` and the default give 1; 0, 1 and 2 come through keywords, `config` and JSON and YAML files (C3); -1 by keyword and 3 in a file raise the settings error naming `advanced.extraction.neighbor_pages` before any request or output folder (C1–C2). |
| AC-007 | E4–E5, E1–E2; reused one-page, first/last and default-neighbor tests; `_neighbor_indexes` doctests | Verified. On five pages at 0 (OpenAI) and 2 (Anthropic), each extractor and verifier request carries exactly the pages before and after its own that the PDF has, in page order, each upright with its label and the turn text, and the answer is for its own page only (E4–E5). At 0 a request carries only its own image. At 1 the reused 0.3.0 tests pass unchanged and labels equal 0.3.0's (EE 8). One page at 0 and 2: prompts name only the page's image (E1–E2), and `_neighbor_indexes(neighbor_pages=2, page_count=1, …)` gives `[]` (doctest, EE 3). Neighbors depend on `page_count`, not on `pages` (inspection; reused 0.3.0 test covers unselected neighbors at 1). Controls `fixed_neighbors` and `two_word_one` fail E4–E5 (EE 6). |
| AC-008 | E4–E5, E1–E2, EE 8 | Verified. At 0 the instructions equal the instructions at 1 without the 0.3.0 "Neighboring pages." paragraph. At 2 they hold the two-page paragraph. At 1 they hold the 0.3.0 paragraph and equal 0.3.0's prompts apart from the label sentence (EE 8). The images line matches the images each request carries. |
| AC-009 | R1 | Verified. Page files record `inputs.context.neighbor_pages`; a run at the same value reuses page files, a run at another value extracts the page again with a different fingerprint, and page-break verification treats a file made at another value as not current (no request and the standard warning for a selection, re-extraction for a full run). Control `context_ignores_setting` fails R1 and E4–E5 (EE 6). |
| AC-010 | B1–B2; reused `test_the_extraction_estimate_prices_every_page_image_its_requests_carry`; EE 8 | Verified. Before the survey, the estimate and `run`'s spend control price 5 images at 0 and 19 at 2 on five pages, for the extractor and the verifier, expected and per attempt, and a run whose `max_cost` is too low stops before the survey with the same projection (B1–B2). After the survey, `request_sizes` gives `[1,1,1,1,1]`, `[2,3,3,3,2]` and `[3,4,5,4,3]` at 0, 1 and 2 (EE 8, not a persisted test). Pricing per image is the reused test's. Controls `fixed_neighbors` and `run_path_at_one` fail B1–B2 (EE 6). |
| AC-011 | reused `test_example_config_holds_every_setting_at_its_default` (both files); inspection | Verified. Both example files hold `neighbor_pages` at 1 and load without a settings error. |
| AC-012 | All scenarios above; `tests/conftest.py` `_no_provider_access` | Verified. Each listed case is covered: sent back then passing (S2–S3), still failing (S4), verifier correction dropping the label (S1), no artifacts and no label passing (V0), the sentences (E3, S5), each value at first, middle and last pages (E4–E5 at 0 and 2, reused tests at 1) and on one page (E1–E2, reused one-page test, doctest), out of range (C1–C2), instructions at each value (E1–E2, E4–E5), page files made again (R1) and the estimate at each value (B1–B2, reused test, EE 8). Provider calls go to the stand-in for both providers. Every test runs with dummy keys and closed base URLs. |
| AC-013 | EE 3–5, EE 10 | Verified locally. The suite, doctests and `just lint` pass on 3.13.9 and 3.14.10. `.github/`, `release-please-config.json` and `.release-please-manifest.json` are unchanged from `main`, and ruleset `main` (active, default branch) requires "Lint and test" and "TruffleHog secret scan". CI runs only on pull requests to `main`, and none is open, so no CI run covers `6619d2b` yet. |
| AC-014 | none | Pending Documenter: the guides describe C8, that it can send the survey's or its verifier's answer back, and what is listed when a final answer still fails it. |
| AC-015 | EE 9 | Pending Documenter. `docs/src/content/docs/guides/page-extraction.md:42` and `guides/models-and-providers.md:69` still say a request shows "the page before and the page after". Source docstrings, README, scripts, examples and reference pages have no such wording, "C1 to C7" or "1 to 3" images. |
| AC-016 | EE 4 (`just lint` reference-page check), EE 9 | Partly verified: the generated reference pages match the code and cover `neighbor_pages` (`configuration.md`, `page-json.md`) and `artifact_label` (`pdf-survey-json.md`, `run-json.md` and others). Pending Documenter: README and docs command and code examples match 0.4.0. |
| AC-014–AC-016 / design: no "C1 to C7", one-page-per-side or "1 to 3 images" wording; `just docs-reference` leaves no change | EE 4, EE 9 | Verified for docstrings and reference pages. Pending Documenter for the two guide lines in AC-015. |
| AC-017 | none | Pending Documenter: `artifacts/next_cycle_inputs.md` updated as AC-017 describes. |
| AC-018 | EE 11 | Verified. The wheel and sdist build and pass `twine check --strict`. The smoke script installs the wheel with pip into a fresh environment and passes 13 of 13 checks. |
| AC-019 | EE 10 | Verified by inspection: manifest `0.3.0`, release type `python`, `v` tags, no pre-major bump options, so a `feat:` commit on `main` gives 0.4.0 (`v0.4.0`), and `uv.lock`'s version is an extra file. Pending release after sign-off and merge: release-please opens the 0.4.0 pull request. |
| AC-020 | none | Pending User: real Anthropic runs at default settings reviewed and accepted. |
| AC-021 | none | Pending User: real Anthropic page extraction at a `neighbor_pages` value other than 1, with spend against the estimate, reviewed and accepted. |

## Scenario Budget

Limit: five new or materially expanded scenarios per active-change source file.
No user additions. Each parametrized row counts. Scenarios:

- V0 `surveying/test_validators.py::test_a_well_formed_answer_passes_every_check`
  (stale expectation corrected to eight checks; counted to stay conservative).
- S1 `test_a_verifier_correction_dropping_the_furniture_label_is_not_kept`; S2–S3
  `test_an_answer_listing_furniture_without_its_label_is_sent_back_then_kept`
  (Anthropic, OpenAI); S4
  `test_an_answer_still_listing_furniture_without_its_label_is_kept_and_listed`;
  S5 `test_both_survey_prompts_state_the_furniture_label_rule` (all in
  `surveying/test_survey.py`).
- E1–E2 `test_a_one_page_pdf_s_prompts_name_only_its_own_image_at_any_count` (0,
  2); E3 `test_both_page_prompts_say_an_item_s_kind_follows_the_rules_not_a_label`;
  E4–E5 `test_each_request_shows_the_neighboring_pages_the_setting_asks_for` (0
  OpenAI, 2 Anthropic) (all in `extracting/test_extraction.py`).
- R1 `verifying/test_verification.py::test_a_page_file_made_at_another_neighbor_count_is_extracted_again`.
- C1–C2
  `test_a_neighbor_pages_outside_0_to_2_is_a_settings_error_before_any_request`
  (keyword -1, file 3); C3
  `test_neighbor_pages_takes_0_to_2_from_keywords_config_and_files` (both in
  `config/test_loading.py`).
- B1–B2
  `costs/test_budget.py::test_the_extraction_estimate_before_the_survey_counts_the_neighbor_pages_setting`
  (0, 2).

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `surveying/validators.py` | 0.3.0 check and retry tests | V0, S1, S2, S3, S4 (5 of 5) | NONE |
| `surveying/prompts.py` | 0.3.0 survey prompt tests | S2, S3, S5 (3 of 5) | NONE |
| `review.py` | 0.3.0 review-list tests | S4 (1 of 5) | NONE |
| `extracting/prompts.py` | 0.3.0 page prompt and neighbor tests | E1, E2, E3, E4, E5 (5 of 5) | NONE |
| `extracting/extraction.py` | 0.3.0 neighbor, fingerprint and estimate tests | E4, E5, R1, B1, B2 (5 of 5) | NONE |
| `extracting/llm.py` | 0.3.0 request tests | E4, E5 (2 of 5) | NONE |
| `extracting/schemas.py` | 0.3.0 page file tests | E4, E5, R1 (3 of 5) | NONE |
| `config/schemas.py` | 0.3.0 settings tests | C1, C2, C3 (3 of 5) | NONE |
| `pipeline/runner.py` | 0.3.0 run and estimate tests | B1, B2 (2 of 5) | NONE |
| `examples/config.{json,yaml}` | `test_example_config_holds_every_setting_at_its_default` | none | NONE |
| `scripts/generate_reference_docs.py` | `just lint` reference-page check | none | NONE |
| `costs/budget.py`, `surveying/{agents,llm,schemas}.py` | docstring-only changes | none | NONE |

Fixture corrections, no allocation: `neighbor_pages: 1` added to the page
context fixtures in `tests/pydelity/extracting/conftest.py` and
`tests/pydelity/verifying/conftest.py` (the required field broke 53 tests), and
"C1 to C8" in the `survey_answer` fixture's and `test_validators.py`'s
docstrings. The after-survey estimate at 0 and 2 has no persisted test because
`extraction.py` is at its ceiling. EE 8 executes it once, and the reused
after-survey row at 1 plus E4–E5 cover its parts.

## Execution Evidence

All commands ran from the repo root at `6619d2b` plus this pass's test changes.
`uv` commands ran outside the sandbox, which blocks uv's cache.

1. Baseline before any test change: `uv run --locked pytest tests --numprocesses
   auto -q` gave 223 passed, 53 failed, matching the plan's handoff claim
   (fixtures missing `neighbor_pages`, and the stale seven-check list).
2. After the fixture corrections, before new scenarios: 276 passed.
3. Python 3.13.9, final: `uv run --locked pytest --numprocesses auto -q -p
   no:cacheprovider` gave 292 passed, 0 failed, 70 warnings (third-party
   deprecation warnings). `uv run --locked pytest --doctest-modules src -q -p
   no:cacheprovider` gave 42 passed, 1 skipped.
4. `just lint`, exit 0: reference pages unchanged after regeneration,
   markdownlint, ruff, ty, interrogate 100%, zizmor with no findings, STANDARDS
   check passed.
5. Python 3.14.10: `UV_PROJECT_ENVIRONMENT=$TMPDIR/venv-py314 uv run --locked
   --python 3.14 pytest tests --numprocesses auto -q -p no:cacheprovider` gave
   292 passed. Doctests as in 3 gave 42 passed, 1 skipped.
6. Negative controls, each a run-time patch from a scratch pytest plugin
   (`NC=<control> PYTHONPATH=<scratchpad> uv run --locked pytest -p nc_plugin`,
   no repository file changed). Without a control the 20 selected tests pass.
   - `no_c8` (C8 removed from `CHECKS`): V0, S1, S2, S3, S4 fail; S5 passes.
   - `no_survey_rule` (rule sentence removed): S5, S2, S3 fail.
   - `old_labels_heading` (label sentence removed): E3 fails.
   - `fixed_neighbors` (always one page each side): E4, E5, B1, B2 fail; tests
     at the default pass.
   - `two_word_one` (two-away label worded as next): E5 fails; E4 (no two-away
     page at 0) passes.
   - `context_ignores_setting` (page context always records 1): R1, E4, E5 fail.
   - `run_path_at_one` (`run`'s pre-survey estimate ignores the setting): B1, B2
     fail.
7. Setting bounds: C1–C2 check the exact settings error text and that nothing is
   sent and no output folder is made. Not separately controlled; the field's
   bounds are `ge=0, le=2` (inspection).
8. Scratch checks (`test_scratch_checks.py` in the scratchpad, not persisted):
   at 1, `extract_page` and `verify_page` on 1-, 2- and 5-page contexts (16
   prompt pairs) equal 0.3.0's (`4910257:src/pydelity/extracting/prompts.py`)
   except for the label sentence, and neighbor labels are equal. After a mocked
   survey of five blank pages, `run_estimate`'s `request_sizes` gave
   `[1,1,1,1,1]`, `[2,3,3,3,2]`, `[3,4,5,4,3]` at 0, 1, 2, with no request sent.
   6 passed.
9. Inspection: `grep -rniE "C1 to C7|at most one page on each side|1 to 3
   images|one page on each side|page before and the page after"` over `src`,
   `docs/src`, `README.md`, `scripts` and `examples` finds only the two guide
   lines named under AC-015. `neighbor_pages` is in reference
   `configuration.md` and `page-json.md`; `artifact_label` in `pdf-survey-json.md`,
   `run-json.md`, `page-json.md` and `page-break-json.md`.
10. CI and release: `git diff main --stat -- .github release-please-config.json
    .release-please-manifest.json` is empty. `gh api
    repos/{owner}/{repo}/rulesets/27420482` (outside the sandbox, whose proxy
    failed TLS verification) shows ruleset `main`, active, on the default
    branch, requiring "Lint and test" and "TruffleHog secret scan". No pull
    request exists for `tz6/step4`, so no CI run covers it. Manifest `0.3.0`,
    `pyproject.toml` version `0.3.0`.
11. Package: `uv build --out-dir $TMPDIR/dist-040` built
    `pydelity-0.3.0.tar.gz` and `pydelity-0.3.0-py3-none-any.whl` (the version
    moves to 0.4.0 in the release pull request); `uv run --locked twine check
    --strict` passed both; `uv run --locked python
    scripts/smoke_installed_wheel.py --wheel <wheel>` passed 13 of 13 checks,
    exit 0, macOS arm64.

## Open Findings and Dependencies

No implementation, upstream or verification defect is open, and no blocking user
question is pending.

Later-role dependencies, each resolved under the same AC ID:

| AC | Owner | Evidence still required |
| --- | --- | --- |
| AC-014 | Documenter | The guides describe C8, that it can send the survey's or its verifier's answer back, and what is listed when a final answer still fails. |
| AC-015 | Documenter | The guides describe `neighbor_pages` as AC-015 lists, and `guides/page-extraction.md:42` and `guides/models-and-providers.md:69` no longer say a request shows only the page before and the page after. |
| AC-016 | Documenter | README and docs command and code examples match 0.4.0; reference pages regenerated if the docs change the code. |
| AC-017 | Documenter | `artifacts/next_cycle_inputs.md` updated as AC-017 describes. |
| AC-019 | Release after sign-off and merge | release-please opens the 0.4.0 pull request (tag `v0.4.0`). |
| AC-020 | User | Real Anthropic runs at default settings reviewed and accepted. Runs on the changed prompts need new output folders or `--overwrite`, since `PROMPT_VERSION` stays 1. |
| AC-021 | User | Real Anthropic page extraction at a `neighbor_pages` value other than 1, with spend against the estimate, reviewed and accepted. |

CI on GitHub (AC-013) runs when the pull request to `main` opens.

## Resume or Handoff

Testing is complete. Hand off to Reviewer, review kind `IMPLEMENTATION`.

This pass's test changes, all uncommitted, under `tests/`:

- `conftest.py`: `survey_answer` docstring says C1 to C8.
- `pydelity/extracting/conftest.py`, `pydelity/verifying/conftest.py`: page
  context fixtures carry `neighbor_pages: 1`.
- `pydelity/surveying/test_validators.py`: V0 expects eight checks.
- `pydelity/surveying/test_survey.py`: S1–S5 with `_FURNITURE`,
  `_FURNITURE_RULE` and `_furniture_answer`.
- `pydelity/extracting/test_extraction.py`: E1–E5 with `_boxes_pdf` and the
  wording constants.
- `pydelity/verifying/test_verification.py`: R1.
- `pydelity/config/test_loading.py`: C1–C3.
- `pydelity/costs/test_budget.py`: B1–B2.

Notes for the Reviewer, not routed: the after-survey estimate at 0 and 2 is
executed in EE 8 but not persisted as a test (budget ceiling on
`extraction.py`); and the two stale guide lines under AC-015 are Documenter's.
