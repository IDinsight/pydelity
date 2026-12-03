<!-- STANDARDS
Artifact: VERIFICATION
Cycle: remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204
-->

# Verification Report

`Cycle`: `remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204`
`Mode`: `VERIFY` `Status`: `COMPLETE` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Scope
  `.standards/docs/scope/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
  (blob `1dd0038782`), architecture
  `.standards/docs/specs/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
  (blob `1b09a79745`), development plan
  `.standards/docs/development/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
  (blob `1b97b85638`, `COMPLETE`, `AFTER_IMPLEMENTATION`,
  `Current Increment: NONE`), context `.standards/CONTEXT.md` (blob
  `b17dcf2e0d`). Current acceptance set: `AC-001` to `AC-015`; no retired IDs.
- Active change: commit `540db89` over baseline `1f47420`. Source files:
  `src/pydelity/costs/schemas.py` (`5fdccc7010`),
  `src/pydelity/costs/budget.py` (`5c860d9e14`),
  `src/pydelity/assembling/assembly.py` (`45382d95e3`),
  `src/pydelity/pipeline/runner.py` (`bdf0f92102`); docstrings and comments only
  in `src/pydelity/api.py`, `src/pydelity/config/schemas.py`,
  `examples/config.yaml`; regenerated `docs/src/content/docs/reference/`
  (`configuration.md`, `cost-jsonl.md`, `python-api.md`).
- Tester's uncommitted test changes over `540db89`:
  `tests/pydelity/costs/test_budget.py` (blob `a3fe330a6a`) and
  `tests/pydelity/test_cli.py` (blob `66e287061d`). No other tracked file
  differs from `540db89`.
- Environment: macOS, Python 3.13.9 from `.venv` (installed from `uv.lock`,
  strict editable install that links `src/` files), pytest 9.2.0, pydantic
  2.14.4. The sandbox cannot write uv's cache, so `just` recipes ran outside it
  and direct tool runs used `.venv/bin`.
- Reason: initial full verification after Developer's `FORWARD` handoff. This
  Tester chat holds no Developer implementation history; the client gives no
  session metadata, so freshness is not machine-certified.
- Purpose `FULL`, target `NONE`. Developer's claims under `DEV-001` and
  `DEV-002` were checked against the repository and the contract, not adopted.
- Project references loaded: `NONE` (`.standards/project-references/` is
  absent).

## Acceptance Evidence

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| `AC-001` / fields of `StepEstimate` and `CostEstimate` from `estimate`, `aestimate` and a run's confirmation | `test_an_estimate_and_a_run_s_confirmation_hold_no_maximum_cost` (`test_budget.py`); existing `test_async_estimate_gives_what_estimate_gives_and_raises_alike` (`test_api.py`, `aestimate == estimate`); E5 | VERIFIED. `model_dump()` keys of the estimate and of each step equal the design's field lists exactly; the estimate a run passes to `confirm` (through `pydelity.api.arun_with_questions`) equals `estimate()`'s. E5: `model_fields` on this branch match the lists; every one of 341 dumps has no `max_usd`. The test fails against 0.5.0 on `max_usd` (E7). |
| `AC-002` / no maximum calculation; names gone | E8 grep; diff review of `costs/budget.py`; `test_a_possible_decision_counts_in_requests_and_not_in_the_expected_cost` (2 rows) | VERIFIED. `git grep -n -E 'max_usd\|decision_request_sizes_before_verdicts\|_JUDGMENT_CHARS' -- src examples scripts docs/src/content/docs/reference` finds nothing. No `maximum` list or `max_output_tokens`-of-output pricing remains in any `estimate_*`; `longest` now only caps typical answers. Code shared with the expected cost, the request count and `max_cost` is unchanged (E9). |
| `AC-003` / every remaining field equals 0.5.0, `requests_max` before and after verdicts included | E5 comparison (341 cases); `test_a_possible_decision_counts_in_requests_and_not_in_the_expected_cost`; reused `requests_max` assertions in `test_budget.py`, `test_cli.py`, `test_verification.py` | VERIFIED. All 341 `model_dump(mode="json")` results equal 0.5.0's with `max_usd` removed, including saved output after the survey, page files, verdicts and `document.json` (with and without verifiers), mixed per-step verifiers, page subsets, `overwrite`, `max_cost`, changed check retries, and priced and unpriced models. |
| `AC-004` / priced line, no "at most $Y" | Strengthened `test_a_pdf_alone_runs_the_survey_with_keys_from_the_environment` (`test_cli.py`); E6 | VERIFIED. Full-line matches for the survey (no amount), extraction ("2 pages, "), page-break ("1 break, ") and assembly lines: `<Step> cost estimate: about $X (<amount>up to R requests to anthropic:claude-opus-5-5)`. Existing assertions cover `with its verifier` names. E6: CLI lines in 9 cases equal 0.5.0's with only ", at most $Y" removed. The test fails against 0.5.0 on ", at most $2.53" (E7). |
| `AC-005` / unpriced line | `test_an_unpriced_model_s_estimate_line_gives_only_its_request_count` (`test_cli.py`); E6 | VERIFIED. Exact text `Survey cost estimate: unknown, no price is known for anthropic:claude-not-a-real-model-1 (at most 3 requests)`; passes on 0.5.0 too (E7). E6 has unpriced lines for every step, translation included, identical to 0.5.0. |
| `AC-005` / spend line | Strengthened sequential CLI test (resumed run); E6 | VERIFIED. Exact text `Spent so far in this output folder: $0.02; max_cost: not set`; E6 also shows `$0.00`/`$0.25`/`$3.00`/`$10.00` limits identical to 0.5.0. |
| `AC-005` / reused-step line | Inspection; E5 | VERIFIED by inspection with runtime support. The `step.reused` branch of `_log_estimate` and its text are unchanged context in the `540db89` diff and come before the changed condition; `reused` flags equal 0.5.0's in all 341 cases (E5). No CLI case reached this line: a run estimates from its first step that sends requests (35 probe cases over the saved folders printed none on this branch), so no runtime check of its text exists. |
| `AC-006` / `max_cost` as in 0.5.0 | E9; rebased `test_a_request_that_would_go_over_max_cost_stops_before_it_is_sent` (`test_budget.py`) and `test_a_request_that_would_go_over_max_cost_asks_before_it_is_sent` (`test_cli.py`); existing `max_cost` tests in both files | VERIFIED. `git diff --quiet 1f47420` on `ledger_model.py`, `cli.py`, `errors.py`: no difference. AST and docstrings of `SpendGuard`, `_over_message`, `_stopped_error`, `MaxCostWarning`, `_ask_before_spending`, `_estimate_cost`, the `costs/budget.py` module docstring and `estimate_run`'s `over` expression equal 0.5.0's. Plan check, per-request check, `max_cost_exceeded` details, CLI question and `--yes`, and `BudgetExceededError`/`allow_over_max_cost` tests pass; both rebased tests also pass on 0.5.0 (E7). |
| `AC-007` / docstrings and comments in `src/` and `examples/` | E8 wording review | VERIFIED. Every remaining "maximum", "at most", "largest" or "the most" in `src/` and `examples/` is a setting bound, the provider's or model's limit, the per-request bound kept by design (`budget.py` 390/446/476, `CostEstimate.over_max_cost`, `MaxCostWarning.projected_usd`), the unpriced line's request count, or unrelated. `AssemblyConfig.max_output_tokens` and its `examples/config.yaml` comment keep only the spend held. |
| `AC-008` / reference pages | E4 `just lint`; E8 grep | VERIFIED. `just lint` exit 0 and left no tracked file changed, so regeneration is stable; the pages hold no `max_usd` and no estimate maximum; "Each request is still checked against its own maximum" stays in `cost-jsonl.md`. |
| `AC-009` | — | PENDING later role: `DOCUMENTER`. Needs the hand-written docs outside `reference/` changed as `AC-009` says and `just docs-build` with links checked. They still describe the maximum (as planned). |
| `AC-010`, `AC-011`, `AC-012`, `AC-013`, `AC-014`, `AC-015` | — | PENDING later role: `DOCUMENTER`. Need `artifacts/next_cycle_inputs.md` updated as each condition says, with the step 4 records and release checks the design names as sources. |

## Scenario Budget

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `src/pydelity/costs/schemas.py` | `test_async_estimate_gives_what_estimate_gives_and_raises_alike` | 1: `test_an_estimate_and_a_run_s_confirmation_hold_no_maximum_cost` | NONE |
| `src/pydelity/costs/budget.py` | Eleven `test_budget.py` tests edited only to drop the removed field (same scenarios, see below); `max_cost` tests | 2: `test_a_possible_decision_counts_in_requests_and_not_in_the_expected_cost` rows `False` and `True` | NONE |
| `src/pydelity/pipeline/runner.py` | `test_the_estimate_covers_the_later_steps_and_their_verifiers_only_when_they_run` (assembly 9/24 requests before the verdicts); CLI assembly after the verdicts (6 requests); `test_verification.py` break line | 3: priced line format (sequential CLI test, four runs); spend line (same test, resumed run); unpriced line (`test_an_unpriced_model_s_estimate_line_gives_only_its_request_count`) | NONE |
| `src/pydelity/assembling/assembly.py` | `tests/pydelity/assembling/` | 0 (deletion evidenced by grep) | NONE |
| `src/pydelity/api.py`, `src/pydelity/config/schemas.py`, `examples/config.yaml` | — | 0 (docstrings and comments; inspection and `just lint`) | NONE |

Replaced scenarios (existing allocations, old evidence invalid because the
contract removed `max_usd` or the list form of `possible_decisions`):

- `test_a_possible_chain_counts_at_a_quarter_expected_and_in_full_at_most`
  became `..._in_full_in_requests`; it keeps the quarter expected cost and the
  equal request count.
- `test_estimate_writes_nothing_and_a_reusable_survey_costs_nothing`,
  `test_the_estimate_adds_translation_only_with_translate_to_and_its_verifier_when_on`,
  `test_the_estimate_covers_the_later_steps_and_their_verifiers_only_when_they_run`,
  `test_the_estimate_leaves_plain_versions_out_with_plain_text_off`,
  `test_the_extraction_estimate_before_the_survey_counts_the_neighbor_pages_setting`
  (2 rows), `test_the_extraction_estimate_prices_every_page_image_its_requests_carry`
  (2 rows), `test_the_survey_estimate_prices_its_verifier_only_when_it_runs`:
  maximum assertions and docstring text removed; expected-cost and request-count
  assertions kept.
- Both `test_a_request_that_would_go_over_max_cost_*` tests: the basis
  `estimate.max_usd * 2` became prices of $1 per million tokens with
  `max_cost` $1, above the expected cost and the first request's highest
  possible cost, below the first answer's $5. The plan check passing, the first
  request sent and the retry stopped by the `request` check are asserted as
  before.

## Execution Evidence

All from the repository root on 2026-12-03.

- E1 `540db89`, clean tree:
  `.venv/bin/pytest --numprocesses auto -q -p no:cacheprovider`: 12 failed, 417
  passed, as the plan records (tests holding `max_usd` or
  `possible_decisions=[]`). Superseded by E2/E3.
- E2 with the test changes:
  `.venv/bin/pytest --numprocesses auto -q -p no:cacheprovider`: 433 passed.
  `.venv/bin/pytest --doctest-modules src -q -p no:cacheprovider`: 52 passed,
  1 skipped.
- E3 `just test` (outside the sandbox): 433 passed; doctests 52 passed, 1
  skipped; exit 0.
- E4 `just lint` (outside the sandbox): reference pages regenerated,
  markdownlint passed, `ruff check --fix` and `ruff format` (124 files
  unchanged), `ty check scripts src tests` all passed, interrogate 100.0%,
  zizmor no findings, STANDARDS check passed; exit 0. Afterward `git status`
  showed only the two test files and this report, with the test files' hashes
  unchanged.
- E5 0.5.0 comparison (scratch scripts, not kept): `src/` of `1f47420`
  extracted with `git archive` and put first on `PYTHONPATH`; a script called
  `pydelity.estimate` for 341 cases and dumped `model_dump(mode="json")`, once
  per version, on copies of saved output folders. The folders came from a
  scratch pytest module run with the repository's fixtures
  (`-p tests.conftest`, `canned_answers`, `mock_providers`) for
  `irs_form_1040a_1965_scan.pdf`: after `survey`, `extract`, `verify_breaks`,
  `run(pause=False)` and `run(pause=False, verify=True)`. Cases: 4 fixture PDFs
  fresh with verify, `translate_to`, `plain_text`, model (default,
  `openai:gpt-5.2`, unpriced `anthropic:claude-no-such-model`) and `pause`
  varied; each saved folder with verify, translation, plain text and model
  varied plus `overwrite`, `max_cost`, and changed check retries; mixed
  per-step verifiers and `pages` subsets. Each version's module path and field
  lists were printed to confirm which code ran. Result: 341 of 341 equal after
  removing `max_usd` from 0.5.0's dumps (237 priced, 104 unpriced, no errors);
  0.5.0 had `max_usd` in all, this branch in none.
- E6 CLI comparison: `python -m pydelity` with placeholder keys and base URLs
  on a closed port, stdin from `/dev/null`, for 9 cases (fresh PDFs with and
  without pause, verifiers, translation, `max_cost`, unpriced model; the saved
  folders). Every run stopped at the question (exit 3). After removing
  ", at most $Y" from 0.5.0's 20 priced lines and the timestamps, the estimate
  and spend lines are identical; this branch printed no "at most $".
- E7 detection check: the new and changed tests run against the 0.5.0 `src`
  on `PYTHONPATH`: 5 failed (field set holds `max_usd`; priced line had
  ", at most $2.53"; three `TypeError`s from an `int` given for the old list
  parameter), 3 passed (unpriced line and both `max_cost` tests, behavior equal
  in 0.5.0).
- E8 greps and review listed under `AC-002`, `AC-007`, `AC-008`.
- E9 `git diff --quiet 1f47420 -- src/pydelity/providers/ledger_model.py src/pydelity/cli.py src/pydelity/errors.py`:
  no difference. A Python `ast` comparison of the listed functions, classes
  and the module docstring against the 0.5.0 `src`: unchanged.
- Limits: no paid provider was called; the stand-in server and placeholder keys
  cover the requests. The reused-step line's text has inspection evidence only
  (`AC-005` row). Developer's self-checks were not used as evidence.

## Open Findings and Dependencies

- No unresolved defect.
- Later-role dependencies: `AC-009` to `AC-015`, owner `DOCUMENTER`, evidence
  as in their rows.
- Observation for Reviewer, not a verification defect: in `estimate_assembly`'s
  docstring the line "provider's ``pdf_tokens_per_page`` when that is lower.
  The expected cost is one" is followed by a short line, "arbiter request per
  decision with", left by the edit.

## Resume or Handoff

Full verification is complete for `AC-001` to `AC-008`; `AC-009` to `AC-015`
are pending Documenter. The tests changed are in `tests/pydelity/costs/test_budget.py`
and `tests/pydelity/test_cli.py`, uncommitted over `540db89`. Next: Reviewer,
review kind `IMPLEMENTATION`, in a fresh chat. To repeat E5/E6, extract
`git archive 1f47420 src` and run the same `pydelity.estimate` calls or CLI
runs with that `src` first on `PYTHONPATH`.
