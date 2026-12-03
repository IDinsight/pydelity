# Project Context

## Project Baseline

- pydelity is a Python library and CLI (`pydelity`) that runs a PDF through
  Anthropic or OpenAI models in steps: survey, page extraction, page-break
  verification, assembly into `document.json`, and optional translation. Each
  step can have an opt-in verifier. Output goes to one output folder as JSON
  files, `run.json`, `report.html` and a cost ledger `cost.jsonl`.
- Baseline is version 0.5.0: assembly and translation merged through pull
  request 31 (`06be310`), released through pull request 32 (`73be7ed`, tag
  `v0.5.0`), then dependency updates through pull requests 26–29 (`1f47420`).
  Branch `tz6/max-cost-removal` adds only the STANDARDS install (`07fd86d`) and
  this cycle's `STATE.md`. No other work for this cycle is in the repository.
- Before each model request, pydelity shows a cost estimate per step and the CLI
  asks once before spending. The estimate has two money figures, the expected
  ("about") and the maximum ("at most"), plus a request count ("up to N
  requests"). The `max_cost` spend limit is a separate mechanism (see **Relevant
  Existing Behavior**).
- The next planned feature is step 5, the domain schema. Its notes are in
  `artifacts/next_cycle_inputs.md`. The active request leaves step 5 out of
  scope.

## Stack and Tooling

- Python `>=3.13` (`.python-version`; CI also tests 3.14). Package built with
  setuptools from `src/`. Runtime dependencies in `pyproject.toml`
  `[project].dependencies`: `pydantic-ai-slim[anthropic,openai]`, `genai-prices`
  (model prices), `pydantic`, `pydantic-settings[yaml]`, `pymupdf>=2.1`,
  `typer`, `loguru`, `langcodes`.
- uv with `uv.lock` for the environment. Dev tools pinned in
  `[dependency-groups].dev`: pytest (+ xdist, randomly, cov), ruff, ty,
  interrogate (100% docstring coverage), prek (git hooks), rust-just, twine,
  zizmor, detect-secrets.
- Docs site: Astro/Starlight in `docs/` with pnpm (`docs/package.json`,
  `docs/pnpm-lock.yaml`), versioned per release tag.
- Releases: release-please (`release-please-config.json`,
  `.release-please-manifest.json` at `0.5.0`). The version in `pyproject.toml`
  is bumped by release pull requests only.

## Structure and Boundaries

- `src/pydelity/costs/` — the ledger (`ledger.py`), prices (`pricing.py`), the
  cost records (`schemas.py`: `StepEstimate`, `CostEstimate`, `LedgerEntry`,
  `MaxCostWarning`), and the estimate functions plus the spend guard
  (`budget.py`). This is the center of the requested change.
- `src/pydelity/pipeline/runner.py` — builds each step's estimate
  (`_survey_estimate`, `_breaks_estimate`, `_assembly_estimate`,
  `_assembly_before_verdicts`, `_planned_estimate`, `_translation_estimate`,
  `_planned_translation_estimate`), adds them up (`_estimate_cost`), logs the
  estimate lines (`_log_estimate`), and runs the plan check
  (`_ask_before_spending`). `run_estimate` backs `estimate`/`aestimate`. The
  module docstring describes what the estimate counts, the maximum included.
- `src/pydelity/providers/ledger_model.py` — `LedgerModel` wraps every model.
  Before each request it computes that request's highest possible cost
  (`_upper_bound`) and holds it with `SpendGuard.reserve`, then records the
  response to `cost.jsonl`.
- `src/pydelity/api.py` — public functions (`run`/`arun`, `estimate`/
  `aestimate`, `survey`, `extract`, `verify_breaks`, `assemble`, `translate` and
  async forms) and their NumPy docstrings, which the reference docs are
  generated from. `src/pydelity/__init__.py` exports `CostEstimate`.
- `src/pydelity/cli.py` — Typer CLI: `_confirm_spend` (the "Go ahead with the
  model requests?" question) and `_decide_over_max_cost` (the over-`max_cost`
  question); `--yes` answers both.
- `src/pydelity/assembling/assembly.py` — request-size helpers for assembly's
  estimate, including `decision_request_sizes_before_verdicts`.
- `src/pydelity/config/schemas.py` — every setting, including `max_cost`
  (`Config`, line ~496) and each step's `max_output_tokens`. Field docstrings
  become the configuration reference page.
- `scripts/generate_reference_docs.py` — generates
  `docs/src/content/docs/reference/*.md` from the code (settings, CLI, Python
  API, output files, cost estimate models and constants).
- `docs/src/content/docs/guides/` and `start/`, `faq.md` — hand-written guides.
- `examples/config.json`, `examples/config.yaml` — example config files users
  copy; their comments repeat setting docstrings by hand.
- `artifacts/next_cycle_inputs.md` — the project's notes for later cycles
  (decisions, observations, loose ends, "Pushed to later steps").
  `artifacts/design_brief.md` is the original brief; for steps 1–4 it is
  history.

## Nearest Analogues

- `src/pydelity/costs/budget.py` `estimate_survey` / `estimate_extraction` /
  `estimate_page_breaks` / `estimate_assembly` / `estimate_translation` — each
  builds two parallel lists, `expected` and `maximum`, and returns a
  `StepEstimate` with `expected_usd`, `max_usd` and `requests_max`. A step's
  `expected_usd` and `max_usd` are both set to `None` unless both are priced
  (`priced = expected_usd is not None and max_usd is not None`). `estimate_run`
  sums `expected_usd` and `max_usd` over steps that are not reused. These
  functions show the pattern the change edits in place.
- `tests/pydelity/costs/test_budget.py` — the cost tests (estimates, the spend
  guard, `max_cost` stops). Tests run against the mock providers in
  `tests/fixtures/mock_providers.py` and the fixture PDFs in
  `tests/fixtures/pdfs/`; none calls a paid API unless marked `costs-money`.

## Commands

- `just install` — create the dev environment from `uv.lock` and install hooks.
- `just test` — run the tests in parallel (`pytest --numprocesses auto`), then
  the doctests in `src/` in a separate session; `KEEP_GOING=1` runs all and
  writes failures to `.cache/test-errors`.
- `just lint` — regenerate the reference pages (`just docs-reference`), then
  `lint-markdown` (Prettier + markdownlint), `lint-python` (ruff fix/format, ty,
  interrogate) and `lint-workflows` (zizmor). It rewrites files.
- `just docs-reference` — regenerate `docs/src/content/docs/reference/*.md`
  only.
- `just docs-build` — build the docs site and check its links.
- `just build` — build wheel and sdist and check them with twine.
- CI (`.github/workflows/ci.yml`) runs the hooks, `just lint` and fails if any
  file changed or appeared, then `just test` on 3.13 and 3.14, and builds the
  wheel with a smoke test on Linux, macOS and Windows.

## Conventions and Constraints

- No backwards compatibility while pydelity has no public users: no aliases,
  deprecation warnings, migrations or compatibility fields
  (`artifacts/next_cycle_inputs.md`, **User decisions**; also the user's
  standing instruction). Removed settings, options, functions and fields are
  removed outright, and what stops working is listed as a risk.
- Such removals are not marked breaking: no `feat!:` and no `BREAKING CHANGE:`
  footer, because release-please has no `bump-minor-pre-major` and a breaking
  commit on 0.x would propose 1.0.0 (the user's standing instruction). For this
  cycle the user confirmed on 2026-12-03 that no breaking change is needed
  (`Active Work.Request`).
- `PROBE_VERSION`, each `PROMPT_VERSION` and every output `schema_version` stay
  at their first value (`artifacts/next_cycle_inputs.md`, **User decisions**),
  although `src/pydelity/schema_versions.py`'s docstring says a removal raises
  the major version. `CostEstimate` and `StepEstimate` are not written to any
  output file in any case: they are returned by `estimate`/`aestimate`, passed
  to the CLI's confirmation callback, and logged. `cost.jsonl` lines
  (`LedgerEntry`) do not hold estimate fields.
- Code conventions are the user's styles, kept in
  `artifacts/user-styles/<role>/ tony.md` (identical copies in
  `.standards/user-styles/<role>/tony.md`). Among them: NumPy docstrings,
  private names before public ones in each module, keyword arguments in
  alphabetical order, McCabe complexity at most 10, plain language in comments
  and docstrings, American English.
- `pyproject.toml` tables, keys and order-free lists, and justfile recipes, stay
  in alphabetical order (comment at the top of `pyproject.toml`).
- Shipped code and docs carry no process notes (cycle IDs, `AC-`/`DEV-` IDs,
  decision dates).
- Release type comes from the squash-merge title
  (`docs/src/content/docs/contributing/releases.md`): `fix:`/`docs:` → patch,
  `feat:` → minor, and other types such as `chore:` none. Each cycle decides its
  own release (`artifacts/next_cycle_inputs.md`, **User decisions**). STANDARDS
  is uninstalled before each merge to `main`, so cycle records live only in
  branch history.
- Work moved to a later step is listed under "Pushed to later steps" at the
  bottom of `artifacts/next_cycle_inputs.md`.

## External Systems and Data

- Model providers: Anthropic and OpenAI through PydanticAI. Per-provider token
  figures used by estimates (`image_tokens`, `pdf_tokens_per_page`) are in
  `src/pydelity/providers/profiles.py`.
- Prices come from the `genai-prices` package, or from `advanced.models` in the
  settings (`costs/pricing.py`). An unpriced model gives `None` costs.
- API keys are read from the environment (names in `.template.env`).
  `estimate`/`aestimate` need no key.

## Testing and Verification Baseline

- Tests import the installed package (strict editable install), run in random
  order (pytest-randomly) and in parallel. `--strict-config`, `--strict-markers`
  and `xfail_strict` are on.
- Tests that read the maximum or the request count:
  - `tests/pydelity/costs/test_budget.py` — about 40 references to `max_usd` and
    `requests_max`, including
    `test_a_possible_chain_counts_at_a_quarter_expected_and_in_full_at_most`,
    which asserts a possible chain's maximum and request count equal a chain's.
  - `test_a_request_that_would_go_over_max_cost_stops_before_it_is_sent` in
    `test_budget.py` and the matching CLI test in `tests/pydelity/test_cli.py`
    (~line 240) use `estimate.max_usd * 2` as the `max_cost` value. They need
    another basis if `max_usd` goes.
  - `tests/pydelity/verifying/test_verification.py` (~line 847) asserts a step's
    `requests_max`.
- `tests/pydelity/config/test_loading.py`
  `test_example_config_holds_every_setting_at_its_default` checks the example
  configs hold exactly the settings at their defaults; it does not check their
  comments.
- CI's "fail if the lint recipes changed any file" step catches reference pages
  not regenerated after a docstring or model change.

## Relevant Existing Behavior

- The estimate line before a run, from `_log_estimate` in `runner.py`:
  `"<Step> cost estimate: about $X, at most $Y (<N pages|breaks, >up to R requests to <model>)"`,
  or, when unpriced,
  `"... unknown, no price is known for <model> (at most R requests)"`. A step
  with its verifier on is named `"<Step> with its verifier"`. A following line
  reports the folder's spend and `max_cost`.
- `StepEstimate` fields: `breaks`, `expected_usd`, `max_usd`, `model`, `name`,
  `pages`, `requests_max`, `reused`, `verifier`. The `verifier` docstring names
  `expected_usd`, `max_usd` and `requests_max`. `CostEstimate` fields:
  `expected_usd`, `max_cost`, `max_usd`, `over_max_cost`, `priced`, `spent_usd`,
  `steps`, `warnings`; its class docstring says "likely and maximum cost".
- What the maximum counts: every check retry of each agent that runs, each with
  the step's `max_output_tokens` of output and earlier answers added to its
  input (128,000 tokens for assembly, 32,000 for the others by default).
  Assembly's maximum also counts every possible chain in full and, before the
  verdicts exist with page-break verification's verifier on, a possible decision
  at each break. `possible_decisions` and
  `decision_request_sizes_before_verdicts` feed only the maximum and
  `requests_max`, never the expected cost.
- `requests_max` ("up to N requests", "at most N requests") is the number of
  requests counted in the maximum (first attempt plus check retries for each
  agent), provider retries aside.
- The `max_cost` spend limit does not use `StepEstimate.max_usd` or
  `CostEstimate.max_usd`:
  - The plan check (`_ask_before_spending`, `estimate_run`'s `over_max_cost`)
    uses the expected cost: folder spend plus `expected_usd` over `max_cost`, or
    an unpriced model.
  - The per-request check uses `LedgerModel._upper_bound`: the request's own
    input plus its `max_tokens` of output, priced. `SpendGuard.reserve` holds
    that bound while the request runs, so concurrent requests are checked
    together. A failed check warns (`max_cost_exceeded`, details in
    `MaxCostWarning`), asks once per run (CLI) or raises `BudgetExceededError`
    (Python, unless `allow_over_max_cost=True`).
  - `costs/budget.py`'s module docstring, `SpendGuard`, and the costs guide
    describe this as "highest possible cost". It is the same idea as the
    estimate's maximum, but per request and computed separately.
- Where the maximum is described or shown today:
  - Code docstrings: `costs/schemas.py`, `costs/budget.py` (`estimate_*`
    docstrings "the maximum is ..."), `pipeline/runner.py` (module docstring and
    `_assembly_before_verdicts`), `api.py` `aestimate`/`estimate` ("The expected
    and largest cost"), `config/schemas.py` `AssemblyConfig.max_output_tokens`
    ("The cost estimate's maximum and the spend held against `max_cost`...").
  - Generated reference pages: `reference/cost-jsonl.md` (Cost estimate and
    `steps[]` sections), `reference/python-api.md`,
    `reference/configuration.md`.
  - Hand-written docs: `guides/costs.md` (example lines, the "At most" bullet,
    the assembly paragraphs, the Python example printing `max_usd`),
    `guides/verifiers.md` ("What a verifier costs" example lines),
    `guides/python.md` (example printing `max_usd`, `max_usd` is `None`
    sentence), `guides/assembly.md` (`max_output_tokens` paragraph),
    `start/first-survey.md` (example log lines), `faq.md` ("How much does a run
    cost?").
  - `examples/config.yaml` comment on `advanced.assembly.max_output_tokens`.
  - `artifacts/next_cycle_inputs.md` observations on assembly's maximum (~lines
    485–492) and the estimate heuristic (~lines 509–527).
  - `CHANGELOG.md` is generated by release-please and holds no maximum text.

## Known Unknowns

- The step 4 cycle's records commit is not in this clone: `tz6/step4` is not a
  local or remote-tracking branch, and pull request 31 was squash-merged.
  `artifacts/next_cycle_inputs.md` still says step 4 is "for release as 0.5.0"
  with its records "in the last commit of branch `tz6/step4`". Filling in that
  entry needs the commit from `git fetch origin pull/31/head` or the user.
- The CAPS Grade 3 assembly result that "Loose ends" asks to add is not in this
  repository; it lives in step 4's final review records at that commit.

## Evidence

- `.standards/STATE.md` — active request, baseline commits and open decisions
  for Scoper.
- `git log --oneline`, `git show --stat 06be310`, `git tag --list` — baseline
  and branch contents.
- `src/pydelity/costs/schemas.py`, `src/pydelity/costs/budget.py` — estimate
  records, estimate functions, `estimate_run`, `SpendGuard`.
- `src/pydelity/pipeline/runner.py` `_log_estimate`, `_ask_before_spending`,
  `_estimate_cost`, `_assembly_before_verdicts` — display, plan check, wiring.
- `src/pydelity/providers/ledger_model.py` `_upper_bound` and its `reserve`
  calls — the per-request bound.
- `src/pydelity/cli.py` `_confirm_spend`, `_decide_over_max_cost` — CLI
  questions.
- `git grep -n -E 'max_usd|requests_max|at most'` over `src`, `tests`, `docs`,
  `examples`, `artifacts` — every place the maximum appears.
- `justfile`, `pyproject.toml`, `.github/workflows/ci.yml` — commands, tooling
  and CI checks.
- `scripts/generate_reference_docs.py` — which docs are generated.
- `docs/src/content/docs/contributing/releases.md`, `release-please-config.json`
  — how releases are chosen.
- `artifacts/next_cycle_inputs.md` — project decisions (no backwards
  compatibility, versions kept at their first value, release rules), 0.5.0
  entry, "Loose ends", "Pushed to later steps".
- `artifacts/user-styles/developer/tony.md` — code conventions.
