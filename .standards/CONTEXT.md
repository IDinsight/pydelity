# Project Context

## Project Baseline

- pydelity is a Python library and CLI (`pydelity`) that surveys a PDF, extracts
  its pages and verifies its page breaks with Anthropic or OpenAI models, with
  an optional verifier for each step. It writes `pdf_facts.json`,
  `pdf_survey.json`, `pages/<NNNN>.json`, `page_breaks/<NNNN>-<NNNN>.json`,
  `run.json`, `cost.jsonl`, `uploads.json` and an HTML report, with a review
  list of problems for a person to check.
- The baseline is pydelity 0.3.0 as on `main`: `4910257` (pull request 21, page-
  break verification and neighboring pages) and `7b4808c` (pull request 22,
  release 0.3.0, tag `v0.3.0`). `pyproject.toml` `version` is `0.3.0`.
- Branch `tz6/step4` is `main` plus the STANDARDS installation (`317e57b`).
  Outside `.standards/`, `.claude/`, `.agents/` and `.codex/`, only `AGENTS.md`
  and `CLAUDE.md` differ from `main`, and only by the managed STANDARDS block.
- The step 3 cycle's records are at `5dd1686` (fetched with
  `git fetch origin pull/21/head`) under `.standards/docs/`. Its `src/`, `docs/`
  and `tests/` are identical to `4910257`.
- Three pipeline steps exist (survey, page extraction, page-break verification).
  Assembly and later steps do not exist yet and are out of this cycle's scope.

## Stack and Tooling

- Python `>=3.13`; CI tests 3.13 and 3.14. Packaging with setuptools (`src/`
  layout), environment and lock with uv (`uv.lock`, strict editable install).
- Runtime: pydantic 2, `pydantic-ai-slim[anthropic,openai]>=2.69.0`,
  `pydantic-settings[yaml]`, `pymupdf>=2.1`, typer, loguru, `genai-prices`,
  `langcodes`.
- Dev (dependency group `dev`, exact pins): pytest 9.2 with pytest-randomly,
  pytest-xdist and pytest-cov; ruff (lint and format, NumPy docstrings, McCabe
  10); ty; interrogate at 100% docstring coverage including private and nested
  functions; prek git hooks; `rust-just`; zizmor; detect-secrets; twine.
- Docs: Astro site in `docs/` (pnpm, Node `24.22.3` kept by hand). Reference
  pages in `docs/src/content/docs/reference/` are generated from code by
  `scripts/generate_reference_docs.py` (Pydantic models and field docstrings,
  the Typer command, public functions' NumPy docstrings, cost and check
  constants); CI fails when they are stale or uncommitted.
- Releases: release-please reads the squash-merge title (Conventional Commits).
  `feat:` gives a minor release; `fix:`, `perf:`, `revert:`, `docs:`, `deps:` a
  patch; `chore:`, `test:`, `ci:` none.

## Structure and Boundaries

- `src/pydelity/surveying/` — the survey. `validators.py` holds checks C1–C7
  (`CHECKS`: `labels`, `regions`, `rotation`, `page_numbering`, `artifacts`,
  `writing_direction`, `languages`), the hints (`HINTS`: `rotation_differs`,
  `page_number_differs`), `run_checks`, `retry_message`, `check_results` and
  `review_issues`. `agents.py` enforces the checks in each agent's output
  validator (`ModelRetry` while `retries={"output": check_retries}` remain).
  `llm.py` `ask_verifier` runs `run_checks` on the verifier's `corrected`
  answer. `survey.py` `_kept_answer` keeps the correction only when it passes
  every check, `_labels` builds the profile's labels and appends `_OTHER_LABEL`
  (name `other`, role `body`, every kind), and `build_survey` writes
  `pdf_survey.json`. `prompts.py` has the survey's `PROMPT_VERSION = 1`.
- `src/pydelity/surveying/schemas.py` — `SurveyAnswer` (the model's answer, with
  `artifacts`, `labels`, …), `Profile` (`labels` always ends with `other`),
  `Proposal` (`artifacts`, `non_artifact_lines`, `notes`, `regions`: the answer
  outside the profile), `Label` (`name`, `role: ItemRole`, `kinds`,
  `description`), `ItemRole` (`artifact`, `aside`, `body`, `caption`,
  `footnote`, `heading`, `navigation`), `Artifact` (an artifact may list no
  repeated lines).
- `src/pydelity/review.py` — every step's check, hint and issue names as
  `Literal` types (`SurveyCheckName`, `SurveyHintName`, `ExtractionIssueName` =
  `no_matching_label`, `IssueName`, `StepName`). Its docstring states that the
  check and hint names are part of the `run.json` contract.
- `src/pydelity/extracting/prompts.py` — page extraction's two prompts.
  `_LABELS_HEADING` starts the labels list that `_labels` builds for both the
  extractor's and the verifier's instructions. `_RULES` (shared, also quoted in
  the verifier's instructions) holds the "Neighboring pages." paragraph and the
  Containers paragraph's one-form rule for a box or table that carries on from
  or onto a neighboring page. `_images_line` (the user message's last line),
  `Neighbor` and `neighbor_label` (the text before each neighbor's image) also
  live here. `PROMPT_VERSION = 1`, with the comment "Increase it whenever the
  text of either prompt changes, so a saved page file made with the older
  prompts is made again."
- `src/pydelity/extracting/llm.py` — `_content` builds each request: neighbor
  label and image for pages before, the text, the page's image, neighbor label
  and image for pages after, then one `CachePoint`. `ask_extractor` and
  `ask_verifier` both call it, so the verifier gets the same images.
  `NeighborImage` and `PageInput.neighbors` carry the images.
- `src/pydelity/extracting/extraction.py` — `_neighbor_indexes` (page index ±1,
  kept inside the PDF), `_neighbors` (adds each neighbor's rotation from the
  profile), `PlannedPage.neighbors`, `_extract_page` (renders the page and each
  neighbor with `PdfWorker.page_image`), `page_inputs`, `page_fingerprint`,
  `_reusable_page`, `plan_pages`, `request_sizes` and
  `request_sizes_before_survey` (`_EXTRACTOR_ALLOWANCE_CHARS = 20_000`,
  `_VERIFIER_ALLOWANCE_CHARS = 24_000`).
- `src/pydelity/extracting/schemas.py` — `PageInputs` (`context`, `model`,
  `pdf_sha256`, `prompt_version`, `rendering`, `settings`), which the page
  fingerprint covers; `ExtractionSettings` (`check_retries`, `effort`,
  `max_output_tokens`); `PageContext` (`labels`, `page_count`, `page_index`,
  `rotation`, …); `PageFile`.
- `src/pydelity/costs/budget.py` — `PageRequestSize` (`extractor_chars`,
  `images`, `text_chars`, `verifier_chars`; its docstring says images are "1 to
  3") and `estimate_extraction`, which adds `page.images * image_tokens` to the
  extractor's and the verifier's input.
- `src/pydelity/verifying/verification.py` — `current_pages`: a page file is
  current when page extraction wrote it in this run or `plan_pages` would reuse
  it now. A break's fingerprint covers the bytes of its two page files.
  `src/pydelity/pipeline/runner.py` `_current_page_files` warns
  `missing_page_files` when a page has no current page file.
- `src/pydelity/config/schemas.py` — `ExtractionConfig`
  (`advanced.extraction.*`: `check_retries`, `concurrent_pages`, `effort`,
  `instructions`, `max_output_tokens`, `model`, `request_timeout_seconds`,
  `verify`), `Config`, `ProviderEnv`. Every model has `extra="forbid"` and
  attribute docstrings, which the generated configuration reference reads.
  `config/loading.py` merges keywords (or CLI options) over the JSON or YAML
  config file over defaults.
- `src/pydelity/api.py` — public sync and async (`a`-prefixed) functions; each
  takes `config` and `**settings`, such as
  `advanced={"extraction": {"concurrent_pages": 4}}`, which override the config.
  `src/pydelity/cli.py` exposes no `advanced.*` setting as an option.
- Docs naming the neighboring pages or what reruns a page:
  `docs/src/content/docs/guides/page-extraction.md` (around lines 191–197),
  `guides/costs.md` (around line 46), `guides/reruns.md` (around lines 36–52),
  `guides/page-breaks.md` (around line 295), `guides/configuration.md` (the
  settings table), and the generated `reference/configuration.md`,
  `reference/survey-checks.md`, `reference/extraction-checks.md`,
  `reference/pdf-survey-json.md`, `reference/page-json.md` and
  `reference/run-json.md`.

## Nearest Analogues

- Survey check: `check_artifacts` (C5) and `check_labels` (C1) in
  `surveying/validators.py`, each registered in `CHECKS` and named in
  `SurveyCheckName`; a failure is a `CheckFailure` whose message starts with the
  check's name and whose `details` hold `proposed` values. Tests:
  `tests/pydelity/surveying/test_validators.py` (such as
  `test_artifacts_check_finds_missing_repeated_and_unknown_line_ids`, line 131).
  The shared `survey_answer` fixture (`tests/conftest.py`, line 300) has
  `artifacts: []` and one `body` label; the canned answer
  `tests/fixtures/survey_answers/irs_form_1040a_1965_scan.json` has no artifacts
  and no `artifact` label.
- Survey comparison that never sends an answer back: the hints in `HINTS`,
  listed unless the verifier passed the answer or its correction was kept. Page
  extraction's `no_matching_label` (`ExtractionIssueName`) is the analogue of an
  issue recorded without sending the answer back.
- Integer setting under `advanced.extraction`: `concurrent_pages`
  (`Annotated[int, Field(ge=1, le=32)] = 8`, not in the fingerprint, reruns no
  page) and `check_retries` (`ge=0, le=5`, default 2, copied into
  `ExtractionSettings` and so into the fingerprint). Tests:
  `tests/pydelity/config/test_loading.py` (lines 107 and 135, from a YAML file)
  and `tests/pydelity/extracting/test_extraction.py` (line 1035,
  `concurrent_pages` from Python).
- Prompt text: tests assert substrings of the instructions, such as
  `test_extraction.py` lines 986 and 989 for the "Neighboring pages." paragraph
  and the one-form rule.
- Neighboring pages: `tests/pydelity/extracting/test_extraction.py`
  (`test_each_page_request_sends_its_page_between_its_neighbors_and_own_instructions`,
  line 891, for Anthropic and OpenAI;
  `test_the_first_and_last_pages_show_only_the_neighbor_the_pdf_has`, line 1193;
  `test_a_one_page_pdf_s_requests_carry_only_its_page`, around line 503; helpers
  such as `_page_images`, `_user_text`, `_CONTEXT_ONLY` and `_IMAGES_LINE`, the
  latter matching `_images_line`'s wording) and
  `tests/pydelity/costs/test_budget.py`
  (`test_the_extraction_estimate_prices_every_page_image_its_requests_carry`,
  around line 598). The doctests of `_neighbor_indexes` fix its output for one
  page on each side. `neighbor_label` writes "page index" in lower case so that
  no label matches the stand-in provider's `Page index <i> (` route.

## Commands

- `just install` — create the environment from `uv.lock` and install the git
  hooks.
- `just test` — tests in parallel (`pytest --exitfirst --numprocesses auto`),
  then the doctests in `src/`; `KEEP_GOING=1 just test` runs all and writes
  failures to `.cache/test-errors`.
- `uv run --locked pytest <path>` — one test file; reproduce an order with
  `--randomly-seed=<seed>`.
- `just lint` — regenerate reference pages, then Markdown, Python
  (`ruff check --fix`, `ruff format`, `ty check`, `interrogate`) and workflow
  lint. `just lint-python` and `just docs-reference` run parts of it.
- `just docs-build` — build the docs site and check its links.
- `just build` — build the wheel and sdist and check them with twine.
- Real runs need `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` in the environment and
  the user's go-ahead; tests never call providers.

## Conventions and Constraints

- `artifacts/next_cycle_inputs.md` **User decisions that apply to later steps**
  binds this cycle, including: hints never send an answer back and go on the
  review list unless the verifier passed it or its correction was kept; checks
  may send an answer back within `check_retries`, and a final failing answer is
  kept and listed while the run goes on; each check sits in
  `<step>/validators.py`; document-type agnostic prompts and code; no backwards
  compatibility (no aliases, migrations or defaults kept for old files);
  `PROBE_VERSION`, each `PROMPT_VERSION` and every `schema_version` stay at
  their first value, so real runs after a prompt change use new output folders
  or `--overwrite`, with when to raise them left open; names of settings, CLI
  options, files and folders are the user's to approve; every CLI option has a
  short form; shipped code, config, docstrings and docs never mention the
  development process (dates, DEV or AC IDs, cycles, roles, KGForEdGlobal,
  numbered steps); each cycle decides its own release and merges to `main` after
  sign-off; reviews raised only major issues in the last two cycles, and the
  file says to ask the user whether that bar continues.
- Working with the user (same file): Developer works `STEPWISE`, lists files
  before each build step, stops for a go-ahead and ends each report with the
  next step's plan; the user makes the commits; Developer does not edit tests;
  self-checks use the stand-in provider and PydanticAI test models; real runs
  only with the user's go-ahead, recording the spend.
- Code style (project memory and `artifacts/user-styles/`): tables, keys and
  order-free lists in `pyproject.toml` and the justfile stay alphabetical;
  constants first, then private classes and functions before public ones;
  American English; plain-language docstrings; NumPy docstrings on every
  function, private and nested ones included.
- STANDARDS is not installed on every branch, `main` included; scripts, `just`
  recipes, hooks and CI must work without `.standards/`.
- Test PDFs are real public documents the user approves, under 500 KB each,
  listed in `tests/fixtures/pdfs/SOURCES.md`.
- Commit messages carry no `Co-Authored-By` trailer or other AI attribution.

## External Systems and Data

- Providers: Anthropic (prompted structured output; instructions cached with
  `anthropic_cache_instructions`; a `CachePoint` after the images) and OpenAI
  (native structured output where supported). Image token costs per provider are
  `image_tokens` in `providers/profiles.py`.
- `pdf_survey.json`: `profile` (with `labels`), `proposal` (with `artifacts`),
  `checks` (C1–C7 results on the kept answer), `hints`, `issues`,
  `verification`. `proposal.artifacts` is the kept answer's `artifacts`.
- `pages/<NNNN>.json` (`PageFile`): `inputs` (`PageInputs`), `fingerprint`,
  items, `checks`, `hints`, `issues`, `verification`.
- `cost.jsonl` names agents `surveyor`, `extractor`, `judge` and `verifier`.

## Testing and Verification Baseline

- Tests live in `tests/pydelity/<module>/`, mirroring `src/pydelity/`; shared
  fixtures in `tests/conftest.py`, `tests/pydelity/extracting/conftest.py`.
- `tests/fixtures/mock_providers.py` is a stand-in Anthropic and OpenAI server
  that routes answers by request text (`Page index <i> (` for a page,
  `The extraction to review:` or `The survey answer to review:` for a verifier).
  Only `irs_form_1040a_1965_scan` has canned answer files (`survey_answers/`,
  `extraction_answers/`, `break_answers/`).
- pytest runs with `--strict-config`, `--strict-markers` and `xfail_strict`;
  `costs-money` marks tests that call a paid provider.
- CI (`.github/workflows/ci.yml`): `prek run --all-files`, `just lint` (fails on
  stale generated reference pages), `just test`, `just build` and an
  installed-wheel smoke test (`scripts/smoke_installed_wheel.py`). "Lint and
  test" and "TruffleHog secret scan" are required checks on `main`.
- Acceptance is the user's review of real runs on PDFs of their choice; cost is
  reported with no pass/fail target.

## Relevant Existing Behavior

- Survey checks: each survey and verifier answer runs C1–C7; while retries
  remain, a failing answer is sent back with every failure listed
  (`retry_message`); the last answer is kept and each failure still on the kept
  answer becomes a review issue. No current check relates `proposal.artifacts`
  to the labels' roles. C5 (`artifacts`) checks only that every measured
  repeated line ID appears exactly once in an artifact or in
  `non_artifact_lines`.
- The `other` label that pydelity appends has role `body`, so a profile has a
  label with role `artifact` only when the model gave one. When none exists,
  page extraction labels furniture `other` and records one `no_matching_label`
  issue per role and kind on each page (`extracting/validators.py`).
- Label instructions: `_labels` sends each label as
  `- "<name>" (role <role>; kinds <kinds>): <description>` after
  `_LABELS_HEADING`, in both page extraction prompts. Changing that text changes
  both prompts' instructions.
- Neighboring pages: every extractor and verifier request shows the page before
  and the page after where the PDF has them (first and last pages one, a
  one-page PDF none), whether or not `pages` selects them. Each neighbor is
  rendered like the page itself (full size, same `RENDERING_SETTINGS`), turned
  upright by its own profile rotation, and preceded by `neighbor_label` text.
  The "Neighboring pages." paragraph, `_images_line`, `neighbor_label`, the
  `_content` order and the docstrings of `llm.py`, `prompts.py`,
  `extraction.py`, `budget.py` and `PlannedPage` all describe at most one page
  on each side.
- What makes a saved page file current: a valid file whose fingerprint matches
  `page_fingerprint(page_inputs(...))`, with `overwrite` unset, and holding a
  verifier's review whenever page extraction's verifier is on. The neighbors and
  their rotations are not in `PageInputs`, so they do not change the
  fingerprint. `PROMPT_VERSION` is in it. Page-break verification judges breaks
  only when every page has a current page file, and a page file rewritten with
  new bytes reruns both breaks next to it.
- Cost estimate: each page's requests carry `1 + len(page.neighbors)` images
  after the survey and `1 + len(_neighbor_indexes(...))` before it; the neighbor
  labels' characters count toward the prompt; images are priced at the
  provider's `image_tokens` for the extractor and, when on, the verifier.
- How the neighboring pages came to be (step 3 records at `5dd1686`): the user's
  rework of 2026-11-29 after the whole-CAPS runs added `AC-071` (each extractor
  and verifier request carries the page before and the page after, where the PDF
  has them, upright, for context only), `AC-072` (the one-form rule) and
  `AC-073` (estimate and spend control count every image). The user chose both
  neighbors, full size over quarter size, page order over the own page first,
  and `PROMPT_VERSION` 1 over the recommended 2. No record proposes, defers or
  rejects a configurable neighbor count. Spend control needed no change, since
  `LedgerModel` reserves every image a request carries.
- Recorded measurements: the design predicted a page image at about 4,700 of an
  extractor request's 10,600 input tokens on whole CAPS, so two full-size
  neighbors add about 9,600 tokens (about +60% without verifiers, +75% with).
  Anthropic runs on the changed requests measured page extraction at $4.66
  against $3.35 on the five acceptance PDFs (+39%), and on the whole CAPS PDF
  $18.76 against $11.08 without verifiers (+69%) and $33.07 against $17.78 with
  them (+86%; the extraction verifier's share $13.88 against $6.76). Other PDFs:
  +49%, +79%, +51% (GPF math). The runs used new output folders or
  `--overwrite`, since fingerprints did not change. The neighbors cut the CAPS
  breaks with a box in two forms from 8 to 0 without verifiers and from 13 to 3
  with them; a script found no text copied from a neighbor.
- Recorded limitations at 0.3.0 sign-off (both reviews raised no finding): the
  pre-survey allowance counts about 100 tokens too few for a 12-label profile;
  the neighbors and the one-form rule rest on the models; costs ran above the
  estimate's ratios; each image is rendered for its own request and as a
  neighbor for up to two others; page files saved before 0.3.0 are reused
  without the neighbors.
- Step 3's release and review bar were per-cycle user choices: 0.3.0 "chosen by
  the user for this cycle alone", shipped as one non-breaking `feat:` commit;
  reviews kept the major-issues-only bar after the user confirmed it for that
  cycle.
- Two whole-CAPS surveys described the one-column requirement boxes as tables in
  label descriptions; the Japanese gazette's survey once, and the survey
  verifier in one whole-CAPS run with verifiers (140 `no_matching_label`
  issues), left out the page furniture label.

## Evidence

- `git diff --stat main..HEAD` (excluding STANDARDS paths) and
  `git diff --stat 5dd1686 4910257 -- src docs tests` — branch and record
  baselines.
- `artifacts/next_cycle_inputs.md` — user decisions, risks, observations and the
  two **Pushed to later steps** entries this cycle completes.
- `src/pydelity/surveying/{validators,agents,llm,survey,schemas}.py`,
  `src/pydelity/review.py` — survey checks, retries, kept answer, labels.
- `src/pydelity/extracting/{prompts,llm,extraction,schemas,validators}.py`,
  `src/pydelity/costs/budget.py`, `src/pydelity/verifying/verification.py`,
  `src/pydelity/pipeline/runner.py` — neighbors, fingerprint, currency, cost.
- `src/pydelity/config/{schemas,loading}.py`, `src/pydelity/api.py` — settings.
- `pyproject.toml`, `justfile`, `.pre-commit-config.yaml`,
  `.github/workflows/ci.yml`, `scripts/generate_reference_docs.py` — tooling.
- `docs/src/content/docs/guides/*.md` — user docs naming neighbors and reruns.
- Step 3 records at `5dd1686` under `.standards/docs/` (cycle
  `build-step-3-page-break-verification-of-20261122T170208Z-00fe2896`): scope
  lines 104–140 and 553–588 (`AC-071`–`AC-073`, release, review bar,
  `PROMPT_VERSION`), technical design lines 73–77, 1218–1269 and 1618–1655
  (neighbors, fingerprint, cost prediction), final review lines 683–688 and
  707–796 (measurements) and 1987–2015 (limitation L19), implementation review
  lines 827–844 (L18, L19), verification report lines 701–712 (tests).
