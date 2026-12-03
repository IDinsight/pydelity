<!-- STANDARDS
Artifact: ARCHITECTURE
Cycle: remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204
-->

# Technical Design: Remove the maximum cost estimate

## Context

- Scope:
  `.standards/docs/scope/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`.
  Project context: `.standards/CONTEXT.md`. Baseline 0.5.0 (`06be310`,
  `73be7ed`, `1f47420`).
- The maximum is computed in `src/pydelity/costs/budget.py`. Each `estimate_*`
  function builds two parallel lists of prices, `expected` and `maximum`, and
  sets both `expected_usd` and `max_usd` to `None` unless both sums are known.
  `estimate_run` sums `max_usd` over the steps that send requests. The
  `StepEstimate` and `CostEstimate` records in `src/pydelity/costs/schemas.py`
  carry it, and `_log_estimate` in `src/pydelity/pipeline/runner.py` shows it as
  "at most $Y".
- Assembly's possible decisions before the verdicts exist are sized by
  `decision_request_sizes_before_verdicts` in
  `src/pydelity/assembling/assembly.py`. Their sizes feed only the maximum.
  Their number feeds `requests_max`.
- The `max_cost` spend limit does not read `max_usd`. The check before the run
  uses the expected cost (`estimate_run`'s `over_max_cost`,
  `_ask_before_spending`). The check before each request uses
  `LedgerModel._upper_bound` in `src/pydelity/providers/ledger_model.py` and
  `SpendGuard.reserve`.
- `price_usage` returns `None` only when the model has no price: a price from
  `advanced.models` is always a number, and `genai-prices` raises `LookupError`
  for an unknown model whatever the token counts.
- No project references exist for Architect or for later roles
  (`.standards/project-references/` is absent).
- Constraints that shape the design: no backwards compatibility (the field goes
  with no alias or replacement), a `fix:` release that is not marked breaking,
  and `PROBE_VERSION`, each `PROMPT_VERSION` and every `schema_version`
  unchanged. No output file holds an estimate, so no file format changes.

## Decision

1. **Remove the field.** `max_usd` is deleted from `StepEstimate` and
   `CostEstimate`. No field takes its place. The other fields keep their names,
   types, order and meaning.
2. **Remove the calculation in place.** Each `estimate_*` function drops its
   `maximum` list and computes `expected_usd` as the sum of `expected`, or
   `None` when a price is unknown. The `priced` combination of the two sums
   goes. `estimate_run` drops its sum of `max_usd`. This keeps `expected_usd`
   exactly as in 0.5.0: every function that adds an entry to `maximum` for a
   request also adds one to `expected` for it, and a price is `None` for every
   request of an unpriced model and for none of a priced one. The one exception,
   a possible decision with no other assembly request, never reaches the
   estimate (see **Risks and Follow-up**).
3. **Count possible decisions instead of sizing them.** `estimate_assembly`'s
   `possible_decisions` becomes an `int`: how many decision requests could be
   made before the verdicts exist. It counts in `requests_max` only.
   `decision_request_sizes_before_verdicts` and `_JUDGMENT_CHARS`, which only
   size those requests, are deleted, and so is any import left unused.
4. **Drop "at most $Y" from the priced estimate line.** The unpriced line keeps
   "at most R requests". The reused line and the spend line do not change.
5. **Leave the `max_cost` spend limit alone,** in code and in the text that
   describes its bound for each request.
6. **Docstrings and comments in `src/` and `examples/` change with the code**,
   and the reference pages are regenerated from them. The hand-written docs and
   `artifacts/next_cycle_inputs.md` are changed in the documentation phase.

## Acceptance Coverage

- `AC-001`: Decision 1, the record contracts under **Interfaces and Contracts**.
- `AC-002`: Decisions 2 and 3. The `estimate_*` functions, `estimate_run`,
  `estimate_assembly`'s possible decisions and the deleted sizing function.
- `AC-003`: Decisions 2 and 3, with the `requests_max` and `expected_usd` rules
  under **Interfaces and Contracts**.
- `AC-004`, `AC-005`: Decision 4, the estimate line contract.
- `AC-006`: Decision 5. The listed spend-limit code and text are unchanged.
- `AC-007`: Decision 6, the docstring and comment rule.
- `AC-008`: Decision 6. The reference pages come from
  `scripts/generate_reference_docs.py` through `just lint`.
- `AC-009`: No architectural impact. Documentation phase, using the facts under
  **Data and Control Flow**.
- `AC-010`, `AC-011`, `AC-012`, `AC-013`, `AC-014`, `AC-015`: No architectural
  impact. Documentation phase, from the sources under **Risks and Follow-up**.

## Components

- `src/pydelity/costs/schemas.py`: the estimate records. Loses `max_usd`.
- `src/pydelity/costs/budget.py`: the estimate functions and `estimate_run`.
  Lose the maximum. `SpendGuard` and its helpers do not change.
- `src/pydelity/assembling/assembly.py`: loses the sizing of possible decisions.
- `src/pydelity/pipeline/runner.py`: `_assembly_before_verdicts` passes the
  count of possible decisions, `_planned_estimate` passes `0`, and
  `_log_estimate` drops the maximum.
- Docstrings and comments only: `src/pydelity/api.py`,
  `src/pydelity/config/schemas.py`, `examples/config.yaml`.
- Generated: `docs/src/content/docs/reference/` (`cost-jsonl.md`,
  `python-api.md`, `configuration.md`).
- Unchanged: `src/pydelity/providers/ledger_model.py`, `src/pydelity/cli.py`,
  `src/pydelity/errors.py`, `src/pydelity/costs/pricing.py`,
  `src/pydelity/costs/ledger.py`, `scripts/generate_reference_docs.py`.

## Interfaces and Contracts

- `StepEstimate` fields: `breaks`, `expected_usd`, `model`, `name`, `pages`,
  `requests_max`, `reused`, `verifier`. The `verifier` docstring names only
  `expected_usd` and `requests_max`.
- `CostEstimate` fields: `expected_usd`, `max_cost`, `over_max_cost`, `priced`,
  `spent_usd`, `steps`, `warnings`. Its class docstring calls it the run's
  likely cost, with no maximum.
- A step's `expected_usd` is the sum of its `expected` prices, `None` when any
  is `None`. A reused survey keeps `Decimal(0)`. Every estimating constant, the
  typical answer sizes, `TYPICAL_CHAIN_BREAK_SHARE` and
  `TYPICAL_PDF_TOKENS_PER_PAGE` with its `min` against the provider's
  `pdf_tokens_per_page` included, keeps its value and use.
- `estimate_assembly(..., possible_decisions: int, ...)`: the number of decision
  requests that could be made before the verdicts exist. Each is unanswered, so
  `requests_max` is
  `(len(asked) + len(reviewed) + possible_decisions * (1 + int(verify))) * attempts`,
  where `asked` and `reviewed` come from the other sizes as in 0.5.0. This
  equals 0.5.0's value for the same inputs. `reused` still ignores possible
  decisions.
- The count `_assembly_before_verdicts` passes is the length 0.5.0's
  `decision_request_sizes_before_verdicts` returned: one per break of the PDF
  (`len(facts.pages) - 1` for a PDF of at least one page) when
  `config.verify_page_breaks` is on, otherwise `0`. Developer chooses whether
  the runner computes it or a small function in `assembling/assembly.py` beside
  the chain sizing does.
- Estimate lines, with `_TITLES`, the "with its verifier" name and
  `_amount_text` unchanged:
  - priced:
    `"{name} cost estimate: about {expected} ({amount}up to {requests} requests to {model})"`;
  - no known price, chosen when `step.expected_usd is None`:
    `"{name} cost estimate: unknown, no price is known for {model} (at most {requests} requests)"`;
  - reused and spend lines as in 0.5.0.
- Text that describes the bound held for each request stays word for word:
  `costs/budget.py`'s module docstring, `SpendGuard` and its methods,
  `CostEstimate.over_max_cost` ("checked against its own maximum"),
  `MaxCostWarning.projected_usd` ("the request's maximum"), and
  `ledger_model.py`.
- Docstrings and comments that describe the estimate's maximum lose it:
  `StepEstimate.max_usd` and `CostEstimate.max_usd` go with the fields;
  `CostEstimate`'s class docstring; each `estimate_*` docstring ("The maximum is
  ...", "Both ignore prompt caching, so they overestimate", "expected and
  maximum cost" in Returns, the `possible_chains` and `possible_decisions`
  parameters); the comment on `TYPICAL_PDF_TOKENS_PER_PAGE`; the
  `pipeline/runner.py` module docstring and `_assembly_before_verdicts` ("counts
  in the maximum" becomes the request count); `api.py` `aestimate`/`estimate`
  Returns ("The expected and largest cost" becomes the expected cost);
  `AssemblyConfig.max_output_tokens` and its comment in `examples/config.yaml`,
  which keep only "the spend held against `max_cost` counts this many output
  tokens for each of assembly's requests".

## Data and Control Flow

No flow changes. `run_estimate` and the run build each step's `StepEstimate`,
`estimate_run` adds them into a `CostEstimate`, then `_log_estimate` logs it,
the CLI's `_confirm_spend` or a Python `confirm` callback receives it, and
`estimate`/`aestimate` return it. `_ask_before_spending` checks `over_max_cost`.
Each request then passes `SpendGuard.reserve` with `LedgerModel._upper_bound`.

Facts for the documentation phase, as the code will stand:

- A step's estimate is its expected cost ("about $X") and its request count ("up
  to R requests"). The request count is the first attempt and every check retry
  of each agent that runs, provider retries aside. Before the verdicts exist, it
  also counts a possible chain at each break and, with page-break verification's
  verifier on, a possible decision at each break.
- The expected cost still counts a quarter of each possible chain
  (`TYPICAL_CHAIN_BREAK_SHARE`), still ignores prompt caching, and counts no
  possible decision.
- `max_cost`'s check before each request still holds that request's highest
  possible cost: its input plus `max_output_tokens` of output.
  `max_output_tokens` still bounds each answer and that held spend.
- From Python, the figures are `expected_usd` on the estimate and each step,
  `requests_max` on each step, and `priced`. `expected_usd` is `None` when a
  model has no known price.

## Technical Acceptance Criteria

- `AC-001`: `StepEstimate.model_fields` and `CostEstimate.model_fields` hold
  exactly the fields listed above, and `model_dump()` of an estimate from
  `estimate`, `aestimate` or a run's confirmation has no `max_usd` key.
- `AC-002`: `git grep -n max_usd -- src examples scripts` finds nothing.
  `costs/budget.py` builds no list of retry-by-retry prices with
  `max_output_tokens` of output, and `decision_request_sizes_before_verdicts`
  and `_JUDGMENT_CHARS` no longer exist.
- `AC-003`: For the same PDF, settings, prices and saved output, `estimate`
  gives the same values as 0.5.0 for every remaining field of the estimate and
  of each step, `requests_max` before and after the verdicts included.
- `AC-004`, `AC-005`: The estimate lines match the templates above, character
  for character.
- `AC-006`: `ledger_model.py`, `cli.py` and `errors.py` have no diff against the
  baseline. Neither do `SpendGuard`, `_over_message`, `_stopped_error`,
  `MaxCostWarning`, `estimate_run`'s `over_max_cost` or the per-request text
  listed above.
- `AC-007`: No docstring or comment in `src/` or `examples/` describes a maximum
  cost estimate or names `max_usd`. The per-request text listed above stays.
- `AC-008`: `just lint` changes no file after the change is committed, and the
  generated pages contain no `max_usd` and no estimate maximum.

## Build Plan

1. Remove the field and the calculation together, so the package keeps building:
   MODIFY `src/pydelity/costs/schemas.py`, `src/pydelity/costs/budget.py`,
   `src/pydelity/assembling/assembly.py` and `src/pydelity/pipeline/runner.py`
   (the `possible_decisions` count and `_log_estimate`).
2. Update the remaining docstrings and comments: MODIFY `src/pydelity/api.py`,
   `src/pydelity/config/schemas.py`, `examples/config.yaml`.
3. Run `just lint` to regenerate the reference pages: MODIFY (generated)
   `docs/src/content/docs/reference/cost-jsonl.md`, `python-api.md`,
   `configuration.md`.
4. Self-checks: `just lint` leaves no diff, `ty` and ruff pass, and the tests
   that do not read `max_usd` or call `estimate_assembly` pass. The tests named
   under **Risks and Follow-up** fail until Tester updates them. Developer
   records them and does not edit them.

## Risks and Follow-up

- What stops working: any code reading `StepEstimate.max_usd` or
  `CostEstimate.max_usd` raises `AttributeError`. A `confirm` callback that used
  it fails at the confirmation. `model_dump()` and JSON from an estimate lose
  the `max_usd` key. Code that calls `estimate_assembly` with a list for
  `possible_decisions` gets a type error.
- `estimate_assembly` called directly with possible decisions and no other
  request, for an unpriced model, now gives `expected_usd` `0` instead of
  `None`. The step is reused in both versions, so it is left out of
  `estimate_run` and shown as reused. The pipeline never passes that input,
  since possible decisions and possible chains are both one per break.
- Tester-owned tests that read the removed field or use the old signature:
  `tests/pydelity/costs/test_budget.py` (about 30 reads of `max_usd`, and
  `possible_decisions=[]` at about line 142) and `tests/pydelity/test_cli.py`
  (about line 251). Two tests set `max_cost` to `estimate.max_usd * 2` so that
  the check before the run and the first request pass, but the retry after an
  oversized first answer fails. They need another basis that keeps `max_cost`
  above the expected cost and the first request's own bound.
- Sources for the documentation phase: step 4's records at pull request 31's
  head (`git fetch origin pull/31/head`) for the records commit, the CAPS Grade
  3 result and the user's acceptance of its pages; pull requests 31 and 32, tag
  `v0.5.0`, PyPI and the docs site for the release check. Where they do not hold
  the fact, Documenter asks the user.

## Alternatives

- Keep `possible_decisions` as a list of request sizes and read only its length.
  Rejected: the sizes would be computed for nothing, against `AC-002`.
- Leave `max_usd` on the records as `None`. Rejected: the scope removes the
  field outright, with no fallback.
