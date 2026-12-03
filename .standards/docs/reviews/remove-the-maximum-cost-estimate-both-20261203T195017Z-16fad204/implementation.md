<!-- STANDARDS
Artifact: REVIEW
Cycle: remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204`
`ReviewKind`: `IMPLEMENTATION` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Current acceptance set: `AC-001` to `AC-015`. The scope has no
  retired IDs.
- Contract, as committed at `2faefec`: scope
  `.standards/docs/scope/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
  (blob `1dd0038782`), design
  `.standards/docs/specs/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
  (blob `1b09a79745`), development plan
  `.standards/docs/development/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
  (blob `1b97b85638`, `COMPLETE`, `AFTER_IMPLEMENTATION`,
  `Current Increment: NONE`), verification report
  `.standards/docs/verification/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
  (blob `1c3c087ee7`, `COMPLETE`, `FULL`), context `.standards/CONTEXT.md`
  (blob `b17dcf2e0d`). These match the identities Tester recorded.
- Range: baseline `1f47420` (0.5.0 plus the dependency updates of pull requests
  26 to 29) to `HEAD` `2faefec` on `tz6/max-cost-removal`. Commits in range:
  `07fd86d` (STANDARDS install), `06161b4`, `95ce164`, `3ce978c` (records),
  `540db89` (the fix), `2faefec` (the tests). The working tree was clean when
  the review started and is clean apart from this report.
- Changed project files: `src/pydelity/costs/schemas.py` (`5fdccc7010`),
  `src/pydelity/costs/budget.py` (`5c860d9e14`),
  `src/pydelity/assembling/assembly.py` (`45382d95e3`),
  `src/pydelity/pipeline/runner.py` (`bdf0f92102`), `src/pydelity/api.py`,
  `src/pydelity/config/schemas.py`, `examples/config.yaml`, the generated
  `docs/src/content/docs/reference/configuration.md`, `cost-jsonl.md` and
  `python-api.md`, and the tests `tests/pydelity/costs/test_budget.py`
  (`a3fe330a6a`) and `tests/pydelity/test_cli.py` (`66e287061d`). The
  verification report calls the test changes uncommitted over `540db89`. They
  are now commit `2faefec`, with the same blobs Tester assessed.
- Unchanged boundaries checked: `src/pydelity/providers/ledger_model.py`,
  `src/pydelity/cli.py`, `src/pydelity/errors.py`,
  `src/pydelity/costs/pricing.py`, `src/pydelity/costs/ledger.py` and
  `scripts/` have no diff against `1f47420`. In `costs/budget.py` the hunks
  touch only the `TYPICAL_PDF_TOKENS_PER_PAGE` comment and the `estimate_*`
  functions, so `SpendGuard`, `_over_message`, `_stopped_error` and the module
  docstring are unchanged. Callers of the changed code: `_assembly_before_verdicts`,
  `_planned_estimate` and `_log_estimate` in `pipeline/runner.py`, and
  `_sizes_before_verdicts` and `chain_request_sizes_before_verdicts` in
  `assembling/assembly.py`, which still serve the possible chains.
- Environment: macOS, Python 3.13.9 from `.venv` (installed from `uv.lock`, a
  strict editable install whose `build/__editable__...` files are symlinks to
  `src/`, checked for the four changed modules), Node for the Markdown step.
- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist).
- Excluded: the hand-written docs outside `reference/` and
  `artifacts/next_cycle_inputs.md`, which belong to Documenter under `AC-009` to
  `AC-015` and still describe the maximum, as planned. The STANDARDS install
  files in the range are framework files, not part of this change.
- Session and model: this review ran in a chat opened with the Reviewer skill
  alone, holding none of the scope, design, implementation, test or
  documentation work. The client gives no session metadata, so freshness is not
  machine-certified. The models that produced the earlier records are not
  recorded, so whether this review used a different model is unknown.

## Contract and Evidence Assessment

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| `AC-001` / design **Interfaces and Contracts**, field lists; no `max_usd` in `model_dump()` from `estimate`, `aestimate` or a run's confirmation | Diff of `costs/schemas.py`; Tester's `test_an_estimate_and_a_run_s_confirmation_hold_no_maximum_cost` (exact key sets for the estimate and each step, and the estimate a run passes to `confirm` equals `estimate()`'s) and `test_async_estimate_gives_what_estimate_gives_and_raises_alike`; R3 | Supported. Both records list exactly the design's fields, and no field holds a maximum cost. |
| `AC-002` / no maximum calculation; `decision_request_sizes_before_verdicts` and `_JUDGMENT_CHARS` gone | Diff of `costs/budget.py`, `assembling/assembly.py`, `pipeline/runner.py`; R4 grep | Supported. Every `maximum` list, the `priced` pair, `estimate_run`'s sum and the `pdf_page_tokens` parameter that only the maximum used are gone. `longest` and `attempts` stay because the expected cost and the request count use them. `_sizes_before_verdicts` stays for the possible chains. |
| `AC-003` / every remaining field equals 0.5.0, `requests_max` before and after the verdicts included | Tester E5 (341 cases, saved output included) and `test_a_possible_decision_counts_in_requests_and_not_in_the_expected_cost`; R5 (36 cases); reading of `estimate_assembly` | Supported. The new count `(len(asked) + len(reviewed) + possible_decisions * (1 + int(verify))) * attempts` equals 0.5.0's, since 0.5.0's possible-decision sizes were always `answered=False` and were reviewed while the verifier was on. `len(facts.facts.pages) - 1` equals the length 0.5.0's sizing function returned. `expected_usd` keeps its 0.5.0 value: every request that added a `maximum` price also added an `expected` one, except possible decisions, which come only with as many possible chains. |
| `AC-004` / priced line template | `_log_estimate` diff; Tester's full-line matches for survey, extraction ("2 pages, "), page-break ("1 break, ") and assembly in `test_a_pdf_alone_runs_the_survey_with_keys_from_the_environment`; Tester E6 (9 CLI cases against 0.5.0) | Supported. The format string is the design's template character for character. |
| `AC-005` / unpriced line | `_log_estimate` diff (condition now `step.expected_usd is None`, text unchanged); `test_an_unpriced_model_s_estimate_line_gives_only_its_request_count` | Supported. |
| `AC-005` / reused-step and spend lines | Diff context: the `step.reused` branch and the spend line are unchanged; sequential CLI test checks the spend line exactly; Tester E6 | Supported. The reused line has inspection evidence only, which is enough for code that is byte-identical to 0.5.0 and comes before the changed condition. |
| `AC-006` / `max_cost` as in 0.5.0 | R6 diff check; hunk list of `costs/budget.py`; Tester E9 (AST comparison) and the two rebased `max_cost` tests, which also pass on 0.5.0 (E7) | Supported. The rebased tests keep what the old ones asserted: the plan check passes, the first request is sent and the check before the retry stops it. |
| `AC-007` / docstrings and comments in `src/` and `examples/` | R4 greps; reading of every changed docstring and comment | Supported. What remains of "maximum", "at most" and "the most" is a setting's bound, a provider's limit, the per-request bound the design keeps (`budget.py` `SpendGuard` text, `CostEstimate.over_max_cost`, `MaxCostWarning.projected_usd`), the unpriced line's request count, or unrelated. |
| `AC-008` / reference pages show no maximum; regeneration changes no file | R2 | Supported. Regenerating and formatting the pages left the tree clean. The pages keep "Each request is still checked against its own maximum". |
| `AC-009` | Hand-written docs still show "at most $X" and `max_usd` (`guides/costs.md`, `guides/python.md`, `guides/verifiers.md`, `guides/assembly.md`, `start/first-survey.md`, `faq.md`) | Permitted later dependency, owner `DOCUMENTER`. Needs those pages changed as `AC-009` says and the docs site built with its links checked. |
| `AC-010`, `AC-011`, `AC-012`, `AC-013`, `AC-014`, `AC-015` | `artifacts/next_cycle_inputs.md` unchanged in range | Permitted later dependency, owner `DOCUMENTER`. Needs the notes updated as each condition says, from the sources the design names. |

Developer self-checks were read as claims and checked against the repository.
Tester's E1 to E9 are the formal evidence. R1 to R6 below are Reviewer
diagnostics that confirm it.

## Checks and Results

All run from the repository root on 2026-12-03 against `2faefec` with a clean
tree.

- R1 `.venv/bin/ruff check scripts src tests`: all checks passed.
  `.venv/bin/ruff format --check scripts src tests`: 124 files already
  formatted. `.venv/bin/ty check scripts src tests`: all checks passed.
  `.venv/bin/interrogate scripts src tests`: passed, 100.0% (it rewrote the
  tracked `interrogate_badge.svg` with identical content).
- R2 `.venv/bin/python scripts/generate_reference_docs.py`, then
  `.venv/bin/prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  (the two steps `just lint` runs for the pages; the second ran outside the
  sandbox because the sandbox blocks prek's cache): 16 pages written and
  formatted, STANDARDS check passed, and `git status --porcelain` was empty
  afterward. So the committed pages are what the code generates.
- R3 `.venv/bin/pytest --numprocesses auto -q -p no:cacheprovider`: 433 passed.
  `.venv/bin/pytest --doctest-modules src -q -p no:cacheprovider`: 52 passed, 1
  skipped.
- R4 `git grep -n -I -E 'max_usd|at most \$|cost estimate.s maximum|largest cost|maximum cost' -- . ':!.standards' ':!.claude' ':!.agents'`:
  hits only in the hand-written docs listed under `AC-009`. A wider grep of
  `src` and `examples` for "maximum", "at most", "largest" and "the most"
  found only the uses listed under `AC-007`. Added lines in `src`, `tests`,
  `examples` and `docs` hold no `AC-`/`DEV-` IDs, cycle IDs or dates, and none
  of the British spellings searched for ("behaviour", "serialis", "cancell",
  "colour").
- R5 0.5.0 spot check: `git archive 1f47420 src` extracted to the session
  scratchpad (not kept). A script called `pydelity.estimate` with placeholder
  API keys and `pause=False` for 36 cases: `caps_english_hl_pages_28_35.pdf`,
  `irs_w9_instructions.pdf` and `irs_form_1040a_1965_scan.pdf`, verifiers off
  and on, the default model, `openai:gpt-5.2` and the unpriced
  `anthropic:claude-no-such-model`, with and without `translate_to: fr`. It ran
  once on this branch and once with the 0.5.0 `src` first on `PYTHONPATH`
  (module paths printed to confirm). All 36 `model_dump(mode="json")` results
  were equal once `max_usd` was dropped from 0.5.0's (24 priced, 12 unpriced;
  assembly `requests_max` values 9, 24, 33, 36 and 108 among them). Every 0.5.0
  estimate and step had `max_usd`, and none on this branch did. This confirms
  Tester's wider E5 and does not replace it.
- R6 `git diff --quiet 1f47420 HEAD -- src/pydelity/providers/ledger_model.py src/pydelity/cli.py src/pydelity/errors.py src/pydelity/costs/pricing.py src/pydelity/costs/ledger.py scripts`:
  no difference.
- `node .standards/bin/check.mjs`: passed at the start of the review and before
  the handoff.

## Findings

No material findings.

Not a finding: in `estimate_assembly`'s docstring
(`src/pydelity/costs/budget.py` line 526) the line "arbiter request per
decision with" is left short by the edit, as Tester noted. It is a line-wrap
matter with no effect on meaning or on the generated pages, which do not
include this function.

## Questions, Limitations, and Later Dependencies

- Later dependencies: `AC-009`, `AC-010`, `AC-011`, `AC-012`, `AC-013`,
  `AC-014` and `AC-015`, owner `DOCUMENTER`, with the evidence their rows above
  name. They are the documentation phase's work under
  the scope and design, not implementation or verification gaps.
- No paid provider was called by Reviewer. Stand-in keys and the test suite's
  mock providers cover the requests, and the estimate sends none.
- The reused-step estimate line has inspection evidence only. Its code is
  unchanged from 0.5.0, so this does not prevent assessing the gate.
- No blocking user question.

## Progress and Conclusion

- Inspection is complete for the changed source, tests, example config and
  generated pages, their callers, and the unchanged spend-limit code. No area
  in scope remains unchecked.
- The gate passes. Every current AC has a disposition: `AC-001` to `AC-008`
  are supported by current Tester evidence that Reviewer checked and
  confirmed, and `AC-009` to `AC-015` are permitted later dependencies on
  Documenter. No finding, assessment gap or obligation of this state remains.
- Plain-language summary: the work can move forward. The maximum cost is gone
  from the estimate, its calculation and the estimate lines, the expected cost
  and request counts are the same as in 0.5.0, and the `max_cost` spend limit is
  untouched. Nothing needs fixing. What remains is the documentation phase: the
  guides, getting-started pages and FAQ still show "at most $X", and the
  project notes still need their 0.5.0 and 0.5.1 updates.
- Next: Documenter, under `FULL_DELIVERABLE`.
