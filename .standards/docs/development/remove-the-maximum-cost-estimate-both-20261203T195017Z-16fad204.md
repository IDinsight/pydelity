<!-- STANDARDS
Artifact: DEVELOPMENT
Cycle: remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204
-->

# Development Plan

`Cycle`: `remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204`
`Mode`: `AUTONOMOUS` `User Style`: `tony` `User Style Locked`: `true`
`Status`: `COMPLETE` `Verification Cadence`: `AFTER_IMPLEMENTATION`
`Current Increment`: `NONE`

## Implementation Contract

- `Scope`:
  `.standards/docs/scope/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
- `Architecture`:
  `.standards/docs/specs/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
- `Request`: Remove the maximum cost estimate (`max_usd`, its calculation and
  the "at most $Y" in each priced estimate line), keeping the expected cost, the
  request count and the `max_cost` spend limit as in 0.5.0. Ships as 0.5.1
  (`fix:`), not marked breaking.

## Build Steps

### DEV-001 — The estimate and its log lines have no maximum cost

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`:
`AC-001, AC-002, AC-003, AC-004, AC-005, AC-006, AC-007`

**Goal**

Remove `max_usd` and every calculation that serves only it, in one change so
the package keeps building, with the docstrings and comments of the files the
change touches.

**Affected Area**

- `src/pydelity/costs/schemas.py`: delete `StepEstimate.max_usd` and
  `CostEstimate.max_usd`; `StepEstimate.verifier` names only `expected_usd` and
  `requests_max`; `CostEstimate`'s class docstring describes the run's likely
  cost. `over_max_cost` and `MaxCostWarning.projected_usd` text stays.
- `src/pydelity/costs/budget.py`: each `estimate_*` drops its `maximum` list and
  the `priced` pair, and sets `expected_usd=_sum_or_none(expected)`.
  `estimate_survey`'s reused branch drops `max_usd=Decimal(0)`. `estimate_run`
  drops its sum. `estimate_assembly` takes `possible_decisions: int` and counts
  it in `requests_max` as
  `(len(asked) + len(reviewed) + possible_decisions * (1 + int(verify))) * attempts`,
  with `asked`/`reviewed` built from the other sizes only. Docstrings lose "The
  maximum is ...", "Both ignore prompt caching, so they overestimate" (reworded
  for the expected cost alone), "and maximum" in Returns and the parameter text
  on possible chains and decisions. The `TYPICAL_PDF_TOKENS_PER_PAGE` comment
  loses its last clause. The module docstring and `SpendGuard` text stay word
  for word.
- `src/pydelity/assembling/assembly.py`: delete
  `decision_request_sizes_before_verdicts`, `_JUDGMENT_CHARS` and the then
  unused `arbiter_instructions` import.
- `src/pydelity/pipeline/runner.py`: `_assembly_before_verdicts` passes the
  number of breaks (`len(facts.facts.pages) - 1`) when
  `config.verify_page_breaks` is on, otherwise `0`; `_planned_estimate` passes
  `0`; the import of the deleted function goes. `_log_estimate` picks the
  unpriced line on `step.expected_usd is None` and drops "at most {maximum}"
  from the priced line. The module docstring and `_assembly_before_verdicts`'
  Returns say a possible decision counts in the request count.

**Expected Outcome**

`pydelity.estimate(...)` returns a `CostEstimate` whose `model_dump()` and each
step's dump have no `max_usd`, with every other value equal to 0.5.0's for the
same input. A CLI run logs priced lines as
`<Step> cost estimate: about $X (<amount>up to R requests to <model>)` and the
unpriced, reused and spend lines unchanged. `git grep -n max_usd -- src examples
scripts` finds nothing. `ledger_model.py`, `cli.py`, `errors.py`, `SpendGuard`,
`_over_message`, `_stopped_error` and `MaxCostWarning` are unchanged.

**Self-Check**

- `uv run ruff check src`, `uv run ruff format --check src`, `uv run ty check`.
- `git grep -n -E 'max_usd|decision_request_sizes_before_verdicts|_JUDGMENT_CHARS' -- src examples scripts`
  finds nothing; `git diff --stat` shows no change to `ledger_model.py`,
  `cli.py` or `errors.py`.
- Compare against 0.5.0: run `pydelity.estimate` on fixture PDFs
  (`tests/fixtures/pdfs/caps_english_hl_pages_28_35.pdf`,
  `irs_w9_instructions.pdf`) with the verifiers on and off, once with this
  branch's `src` and once with `src` from `1f47420` extracted to the scratchpad
  and put first on `PYTHONPATH`, and check every field but `max_usd` matches,
  `requests_max` included.
- Run the CLI on a fixture PDF into a scratch output folder with input that is
  not a terminal, so it logs the estimate and stops at the question with nothing
  sent; check the priced line's text. The unpriced line's text does not change
  and its condition loses only `or step.max_usd is None`; check it by reading
  the diff.
- `KEEP_GOING=1 just test`: record the failures. Expected failures are only the
  Tester-owned tests that read `max_usd` or pass a list for
  `possible_decisions` (`tests/pydelity/costs/test_budget.py`,
  `tests/pydelity/test_cli.py`); they are not edited.

Results, on the working tree over `3ce978c` with DEV-001's edits to
`costs/schemas.py`, `costs/budget.py`, `assembling/assembly.py` and
`pipeline/runner.py`, run from the repository root. The sandbox cannot write
uv's cache, so the tools ran from `.venv/bin` instead of `uv run`; the
environment is the one `uv.lock` installs, and the strict editable install
links `src/` files, so the edits are what was run.

- `.venv/bin/ruff check src`: all checks passed.
  `.venv/bin/ruff format --check src`: 76 files already formatted.
  `.venv/bin/ty check src`: all checks passed. `.venv/bin/ty check` (with
  tests): 40 diagnostics, all in `tests/pydelity/costs/test_budget.py` (38) and
  `tests/pydelity/test_cli.py` (2), reading `max_usd` or passing
  `possible_decisions=[]`.
- `git grep -n -E 'max_usd|decision_request_sizes_before_verdicts|_JUDGMENT_CHARS' -- src examples scripts`:
  no match. `git diff --quiet 1f47420 -- src/pydelity/providers/ledger_model.py src/pydelity/cli.py src/pydelity/errors.py`:
  no difference. The `costs/budget.py` diff touches only the
  `TYPICAL_PDF_TOKENS_PER_PAGE` comment and the `estimate_*` functions, so
  `SpendGuard`, `_over_message`, `_stopped_error` and the module docstring are
  unchanged. `MaxCostWarning` is unchanged in `costs/schemas.py`.
- 0.5.0 comparison: `src/` of `1f47420` extracted with `git archive` to the
  scratchpad. A script called `pydelity.estimate` for 72 cases: the PDFs
  `caps_english_hl_pages_28_35.pdf`, `irs_w9_instructions.pdf` and
  `irs_form_w9.pdf` from `tests/fixtures/pdfs/`, `verify` off and on,
  `translate_to` unset and `fr`, `plain_text` on and off, and the default
  model, `openai:gpt-5.2` and the unpriced `anthropic:claude-no-such-model`,
  each into a new output folder with `pause=False`. It ran once with this
  branch and once with the 0.5.0 `src` first on `PYTHONPATH`. Every 0.5.0
  estimate had `max_usd` and none from this branch did; with `max_usd` removed
  from the 0.5.0 dumps, all 72 `model_dump(mode="json")` results were equal (48
  priced, 24 unpriced; survey, extraction, page breaks and assembly before the
  verdicts in each, translation in 36, with and without verifiers).
- CLI:
  `ANTHROPIC_API_KEY=placeholder-not-a-key .venv/bin/pydelity tests/fixtures/pdfs/caps_english_hl_pages_28_35.pdf -d <scratch>/out --no-pause --verify < /dev/null`
  logged
  `Survey with its verifier cost estimate: about $0.84 (up to 6 requests to anthropic:claude-opus-5-5)`,
  `Extraction with its verifier cost estimate: about $2.63 (8 pages, up to 48 requests to anthropic:claude-opus-5-5)`,
  `Page-break verification with its verifier cost estimate: about $2.19 (7 breaks, up to 42 requests to anthropic:claude-opus-5-5)`,
  `Assembly with its verifier cost estimate: about $0.87 (up to 108 requests to anthropic:claude-opus-5-5)`
  and `Spent so far in this output folder: $0.00; max_cost: not set`, then
  stopped at the question (exit 3) with no `cost.jsonl`. The placeholder key
  passes the key check, which comes before the estimate; no request was sent.
  With `-m anthropic:claude-no-such-model` on `irs_form_w9.pdf`, each step
  logged `... cost estimate: unknown, no price is known for anthropic:claude-no-such-model (at most N requests)`.
- `.venv/bin/pytest --numprocesses auto -q -p no:cacheprovider`: 12 failed, 417
  passed. The failures are 11 tests in `tests/pydelity/costs/test_budget.py`
  and `test_a_request_that_would_go_over_max_cost_asks_before_it_is_sent` in
  `tests/pydelity/test_cli.py`: 8 `StepEstimate` and 3 `CostEstimate`
  `AttributeError`s on `max_usd`, and one `TypeError` from
  `possible_decisions=[]`. `.venv/bin/pytest --doctest-modules src -q -p no:cacheprovider`:
  52 passed, 1 skipped.
- Not covered here: estimates with saved output, where `_planned_estimate`
  passes `possible_decisions=0`; that path's only change is `[]` to `0`.

**Implementation Notes**

- A PDF with no pages is rejected when it is opened (`utils/pdf.py`), so the
  break count needs no floor at `0`.
- `_PAGE_ALLOWANCE_CHARS`' comment now names only chains, since the deleted
  decision sizing was its other user.

---

### DEV-002 — The remaining docstrings, the example config and the reference pages describe no maximum

`Status`: `DONE` `Depends On`: `DEV-001` `Acceptance`: `AC-007, AC-008`

**Goal**

Bring the docstrings and comments outside DEV-001's files, and the reference
pages generated from all of them, in line with the estimate.

**Affected Area**

- `src/pydelity/api.py`: `aestimate` and `estimate` Returns say "The expected
  cost" instead of "The expected and largest cost".
- `src/pydelity/config/schemas.py`: `AssemblyConfig.max_output_tokens` keeps
  only "The spend held against ``max_cost`` counts this many output tokens for
  each of assembly's requests."
- `examples/config.yaml`: the same sentence in the comment on
  `advanced.assembly.max_output_tokens`.
- Generated by `just lint` (through `just docs-reference`):
  `docs/src/content/docs/reference/cost-jsonl.md`, `python-api.md`,
  `configuration.md`.

**Expected Outcome**

The reference pages show no `max_usd` and no estimate maximum; the per-request
text ("checked against its own maximum", "the request's maximum") stays. A
second `just lint` changes no file.

**Self-Check**

- `just lint`, then `git status` to see what it rewrote, then `just lint` again
  and `git status --porcelain` shows nothing new.
- `git grep -n -E "max_usd|cost estimate's maximum|largest cost|likely and maximum" -- src examples docs/src/content/docs/reference`
  finds nothing.
- `just docs-build` builds the site with its links checked (the hand-written
  pages still mention the maximum until the documentation phase; this only
  checks the build).

Results, on the working tree over `3ce978c` with DEV-001's edits plus
DEV-002's to `src/pydelity/api.py`, `src/pydelity/config/schemas.py` and
`examples/config.yaml`, run from the repository root. The `just` recipes ran
outside the sandbox, because `uv run` cannot write uv's cache inside it.

- `just lint`: `docs-reference` regenerated
  `docs/src/content/docs/reference/configuration.md`, `cost-jsonl.md` and
  `python-api.md`; `lint-markdown` and the ruff steps passed; `lint-python`
  then failed at `ty check scripts src tests` with the 40 diagnostics in
  `tests/pydelity/costs/test_budget.py` and `tests/pydelity/test_cli.py` listed
  under DEV-001, so `interrogate` and `lint-workflows` did not run in it.
  `uv run --locked interrogate scripts src tests`: passed, 100.0%.
  `uv run --locked zizmor --persona=auditor .`: no findings.
- A second `just lint` (exit 1 at the same `ty` step) left `git diff`
  identical (same `shasum` before and after), so the regenerated pages and the
  formatting are stable.
- The page diff removes `max_usd` from **Cost estimate** and `steps[]` in
  `cost-jsonl.md`, the "and maximum" wording from `CostEstimate`'s description
  there and in `python-api.md`, "The expected and largest cost" from
  `estimate`/`aestimate` Returns, the maximum clause from
  `TYPICAL_PDF_TOKENS_PER_PAGE`, and "The cost estimate's maximum" from
  `advanced.assembly.max_output_tokens` in `configuration.md`. The per-request
  sentence "Each request is still checked against its own maximum before it is
  sent." stays in `cost-jsonl.md`.
- `git grep -n -E "max_usd|cost estimate's maximum|largest cost|likely and maximum|maximum cost|and the maximum" -- src examples scripts docs/src/content/docs/reference`:
  no match.
- `just docs-build`: 37 pages built; "Checked local links and fragments in 37
  HTML pages", exit 0.
- After DEV-002, `.venv/bin/pytest --numprocesses auto -q -p no:cacheprovider`:
  the same 12 failures as under DEV-001 and 417 passed, including
  `tests/pydelity/config/test_loading.py`. Doctests: 52 passed, 1 skipped.

---

## Plan Notes

- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist).
- Hand-written docs (`docs/src/content/docs/guides/`, `start/`, `faq.md`) and
  `artifacts/next_cycle_inputs.md` are Documenter's (`AC-009` to `AC-015`) and
  are not changed here.
- Tests are Tester's and were not edited. The 12 failing tests and 40 `ty`
  diagnostics listed under DEV-001 come only from `max_usd` and the list form of
  `possible_decisions`, as the design's **Risks and Follow-up** expects. The
  two tests that set `max_cost` to `estimate.max_usd * 2` need another basis
  that keeps `max_cost` above the expected cost and the first request's own
  bound. CI's `just lint` and `ty` steps fail until those tests are updated.
- For Tester: the comparison script and the 0.5.0 source used under DEV-001
  were in the session scratchpad and are not kept; the method is recorded there
  so it can be repeated (`git archive 1f47420 src` and `PYTHONPATH`).
- Implementation claim: every current approved step is done. `AC-001` to
  `AC-008` are implemented; `AC-009` to `AC-015` belong to the documentation
  phase.
