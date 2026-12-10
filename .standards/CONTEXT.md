# Project Context

## Project Baseline

- pydelity is a Python library and `pydelity` command that reads a PDF with
  Anthropic or OpenAI models (through pydantic-ai) and writes structured JSON in
  seven steps: the survey, page extraction, page-break verification, assembly
  (`document.json`), optional translation, the domain schema
  (`schema_proposed.json`, `schema_notes.json`) and projection (`domain.json`,
  `domain_coverage.json`). Each step has an opt-in verifier.
- Version 0.7.0, released to PyPI as `pydelity` (tags `v0.1.0` to `v0.7.0`). The
  GitHub repository is `IDinsight/pydelity` (`git remote -v`), and the docs site
  is `https://idinsight.github.io/pydelity/`.
- The branch `tz6/examples` is `main` at `79d09b1` (release 0.7.0) plus one
  commit, `37f7dfc`, that installs STANDARDS. No project file differs from
  `main`.
- `examples/` holds only `config.json` and `config.yaml`: every setting at its
  default, `pdf` set to `document.pdf`, and a placeholder price under
  `advanced.models`. The repository has no notebook (`.ipynb`) anywhere, and
  `uv.lock` has no Jupyter package (ipykernel, nbformat, nbclient, nbconvert,
  papermill or IPython).

## Stack and Tooling

- Python 3.13 or 3.14 (`requires-python = ">=3.13"`, `.python-version` 3.13).
  setuptools 77 or later builds a `src/` layout package with an SPDX `license`.
- uv manages the environment (`[tool.uv] required-version = ">=0.8.1"`; CI and
  the release workflow pin uv `0.13.8` by hand). The project installs as a
  strict editable install, so the environment sees only files a wheel would
  hold.
- Dev tools are exact pins in the `dev` dependency group: coverage, detect-
  secrets, interrogate, prek, pytest (with pytest-cov, pytest-randomly,
  pytest-xdist), Ruff, rust-just, twine, ty and zizmor. Runtime dependencies are
  minimum versions (genai-prices, langcodes, loguru, pydantic, pydantic-ai-slim
  with anthropic and openai, pydantic-settings, PyMuPDF 2.1+, typer).
- just runs every task (`justfile`); prek runs the git hooks
  (`.pre-commit-config.yaml`). The docs site is Astro Starlight under `docs/`,
  built with pnpm on Node `24.22.3` (kept by hand).
- Releases use release-please (`release-please-config.json`, Python release
  type, `v` tags, `uv.lock` updated as an extra file) and a `Release` workflow
  that publishes with PyPI Trusted Publishing.

## Structure and Boundaries

- `src/pydelity/__init__.py` — the public API: async functions `ameasure`,
  `aestimate`, `asurvey`, `aextract`, `averify_breaks`, `aassemble`,
  `atranslate`, `apropose_schema`, `aproject`, `arun`; their sync versions
  without the `a`; `load`; result models and the `PydelityError` family.
- `src/pydelity/api.py` — those functions. Every function except `load` takes
  the PDF, an optional `config` (file, `Config` or mapping) and settings as
  keyword arguments.
- `src/pydelity/<step>/` — one package per step (`surveying`, `extracting`,
  `verifying`, `assembling`, `translating`, `proposing`, `projecting`), each
  with `agents.py`, `llm.py`, `prompts.py`, `schemas.py` and `validators.py`.
  `pipeline/runner.py` runs them in order.
- `examples/` — user-facing example files; linked from `README.md` ("Settings")
  and `docs/src/content/docs/guides/configuration.md`, which both describe the
  folder as holding one config file per format.
- `tests/fixtures/` — public-domain test PDFs (`pdfs/`, each under 500 KB, with
  licenses and hashes in `pdfs/SOURCES.md`), saved model answers per step for
  `irs_form_1040a_1965_scan.pdf`, and `mock_providers.py`, a stand-in Anthropic
  and OpenAI server. Fixtures are not in the wheel.
- `.github/workflows/release.yml` — builds and publishes to PyPI.
  `.github/workflows/release-please.yml` — the release pull request, tag and
  GitHub release. `.github/workflows/ci.yml` and `docs.yml` — checks and the
  docs site.
- `docs/src/content/docs/contributing/releases.md` — the release process and the
  one-time settings outside the repository, PyPI Trusted Publishing included.
- `pyproject.toml` `[project]` — package metadata: `authors` and `maintainers`
  are `IDinsight DSEM <dsem@idinsight.org>`, and `[project.urls]` points to the
  GitHub repository, its issues and the docs site. No field names a PyPI
  organization or account.

## Nearest Analogues

- `scripts/smoke_installed_wheel.py` (`_RUN_CHECK`, `_LOAD_CHECK`) — runs every
  step from the survey to projection through the installed Python API and the
  command, on `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` (2 scanned
  pages), against `tests/fixtures/mock_providers.py` by setting
  `ANTHROPIC_BASE_URL` and `OPENAI_BASE_URL`, so no request reaches a provider.
  It is the only end-to-end walk through every step in the repository. It runs
  as a standard-library script, not a notebook, and its results are checked
  rather than shown.
- `docs/src/content/docs/guides/python.md` — the user-facing Python walkthrough:
  one section per step (`aextract`, `averify_breaks`, `aassemble`, `atranslate`,
  `apropose_schema`, `aproject`), plus `ameasure`/`aestimate`, `load`, settings,
  errors, warnings and logs, with code written for a Jupyter cell (top-level
  `await`). Nothing executes these snippets.
- `docs/src/content/docs/start/first-survey.md` — the command-line walkthrough
  of every step, with the pause between steps.
- `README.md` "From Python" — one `arun` example that reads every part of the
  result.
- `tests/pydelity/config/test_loading.py` (`_EXAMPLES`) — the only test of
  `examples/`: it reads `config.json` and `config.yaml` and checks them against
  the settings models.
- For the release work: `.github/workflows/release.yml` together with the "One-
  time settings" section of `releases.md`.

## Commands

- `just install` — create `.venv` from `uv.lock` and install the prek hook.
- `just lint` — regenerate the reference pages, then Markdown (Prettier,
  markdownlint), Python (Ruff, ty, interrogate on `scripts src tests`) and
  workflow (zizmor) checks.
- `just test` — the tests in parallel, then the doctests in `src/`, then the
  coverage report and `coverage_badge.svg`.
- `just build` — fresh `dist/`, `uv build`, `twine check --strict`, and the
  512-character limit on the package description.
- `python scripts/smoke_installed_wheel.py` — after `just build`, install the
  wheel in a fresh environment and run every step against the stand-in.
- `just docs-build` — build the docs site and check its links.
  `just docs-reference` — regenerate reference pages from the code.
- `uv run prek run --all-files` — every git hook.
- No established command runs, executes, lints or strips a notebook. The
  `Release` workflow cannot be run locally.

## Conventions and Constraints

- `pyproject.toml` keeps tables, keys and order-free lists in alphabetical order
  (its header comment); `justfile` recipes are alphabetical after `default`.
- Pins Dependabot cannot update carry a "Kept by hand" comment. Workflow actions
  are pinned by commit SHA with a version comment; workflows start from
  `permissions: {}` or read-only and grant per job; checkouts use
  `persist-credentials: false`; zizmor runs with `--persona=auditor` and must
  pass, online in CI.
- Every workflow and config file explains itself in plain comments. Docs and
  comments are plain American English; Markdown is wrapped at 80 columns by
  Prettier and linted by markdownlint (`.markdownlint-cli2.yaml`).
- Hooks that apply to any file type: `check-added-large-files` (500 KB),
  `detect-secrets` against `.secrets.baseline`, `detect-private-key`,
  `end-of-file-fixer`, `mixed-line-ending` and `trailing-whitespace`. Ruff, ty
  and interrogate cover only `scripts/`, `src/` and `tests/`, so nothing lints
  Python in `examples/`.
- CI fails when `just lint` changes a file or leaves an untracked reference
  page, and when `coverage_badge.svg` differs from what `just test` writes.
- Versions and `CHANGELOG.md` are never edited by hand; release-please derives
  them from Conventional Commit messages (the squash-merge title). `docs:`,
  `fix:`, `perf:`, `revert:` and `deps:` make a patch release, `feat:` a minor
  one; `chore:`, `ci:`, `build:` and `test:` make none.
- API keys come only from `ANTHROPIC_API_KEY` and `OPENAI_API_KEY`; pydelity
  does not read `.env` files. Docs show keys as `[API_KEY]`.
- In Jupyter, the sync functions raise `RuntimeError` because an event loop is
  running; the async functions work with top-level `await`. Python functions
  never prompt: they spend unless the run could exceed `max_cost`, which raises
  `BudgetExceededError` unless `allow_over_max_cost=True`.
- STANDARDS is reset or uninstalled before a branch merges to `main` (protocol
  **Branches and merges**; `artifacts/next_cycle_inputs.md`), so repository
  tooling must not depend on `.standards/` or the skill folders.
- The user's standing preferences from earlier cycles: no backwards
  compatibility, aliases or legacy paths unless asked; no process notes
  (decision dates, cycle or step IDs) in shipped files; offer the simpler design
  first; commit messages carry no co-author trailer; work deferred to later goes
  under "Pushed to later steps" in `artifacts/next_cycle_inputs.md`.

## External Systems and Data

- PyPI project `pydelity`. The `publish` job of `release.yml` runs in the GitHub
  environment `pypi` (URL `https://pypi.org/project/pydelity/`) with job-level
  `id-token: write`, and uploads `dist/` with `pypa/gh-action-pypi-publish`
  v1.14.3 (pinned by SHA, no inputs set). No PyPI token exists in the repository
  or its secrets.
- `releases.md` documents the trusted publisher as owner `IDinsight`, repository
  `pydelity`, workflow `release.yml`, environment `pypi`, added by "an owner of
  the `pydelity` project" under the project's **Publishing** settings. It does
  not mention a PyPI organization, and says the 0.0.1 placeholder that reserved
  the name is yanked.
- PyPI organization `IDinsight` (`https://pypi.org/org/IDinsight/`). The user is
  an owner there and moves the project and changes PyPI settings on pypi.org
  themselves (user input, this cycle's request).
- PyPI's docs (organization accounts, its FAQ, and the Trusted Publishers pages,
  read 2026-12-10) identify a GitHub publisher by repository owner, repository
  name, workflow filename and an optional, recommended environment. They do not
  say what happens to a project's roles or trusted publishers when it moves into
  an organization, who may move it, or that package metadata ties a project to
  an organization.
- GitHub settings outside the repository: environments `pypi`, `release-please`
  (secret `RELEASE_PLEASE_TOKEN_PYDELITY`) and `github-pages`, and a branch
  ruleset that requires the check "Lint and test" (per `releases.md` and
  `ci.yml`).
- Model providers: Anthropic and OpenAI APIs. The provider SDKs read
  `ANTHROPIC_BASE_URL` and `OPENAI_BASE_URL`, which the stand-in uses.

## Testing and Verification Baseline

- `tests/` with pytest (`--strict-config`, `--strict-markers`, random order,
  `xfail_strict`); tests import the installed package, not `src/`. The marker
  `costs-money` marks tests that call a paid provider.
- CI (`ci.yml`): hooks and `just lint` plus `just test` on Python 3.13,
  `just test` on 3.14, and `just build` plus the wheel smoke test on Linux,
  macOS and Windows; the "Lint and test" gate job requires all of them.
- Nothing in CI or `just test` executes code in `examples/`; only the config
  files are loaded by `test_loading.py`. Docs code snippets are not executed.
- The release path is checked only by zizmor and by `just build` in the build
  job; the publish step runs only on a published GitHub release.

## Relevant Existing Behavior

- `arun` with `pause` on (the default) stops with status `paused` after a step
  writes new output (a new survey, page files, verdict files, an assembly that
  asked the model, new translations, a new domain schema), so the next call goes
  on; `pause=False` runs every step. `arun` writes `run.json`, `report.html` and
  `cost.jsonl` and returns a `RunResult` (`record`, `facts`, `survey`, `pages`,
  `breaks`, `document`, `schema_notes`, `domain`, `domain_coverage`, `ledger`,
  `output_dir`).
- The single-step functions run any earlier step they need, never pause and
  write no `run.json` or report. `ameasure` and `aestimate` need no API key and
  call no model. `load` reads an output folder without calling a model.
- Results go to `pydelity-output/<pdf stem>/` by default (git-ignored), and
  later runs reuse saved results whose inputs are unchanged.
- Release flow: a push to `main` updates the release pull request; merging it
  tags `vX.Y.Z` and creates a GitHub release; the `Release` workflow checks the
  tag against `uv version --short`, runs `just build`, and the `publish` job
  uploads to PyPI. The tag also publishes the docs site through `docs.yml`.

## Known Unknowns

- Who owns the PyPI project today, which trusted publishers it has, and whether
  they and its collaborators carry over when the project moves into the
  `IDinsight` organization. The repository cannot show this, and PyPI's docs
  read here do not say. It decides what `releases.md` should tell an owner to
  check or re-add after the move; the user can confirm on pypi.org.
- The current settings of the GitHub `pypi` environment (allowed tags, required
  reviewers) are not visible from the repository.

## Evidence

- `pyproject.toml`, `justfile`, `.python-version`, `uv.lock` — stack, metadata,
  commands, dev group without Jupyter packages.
- `.github/workflows/release.yml`, `release-please.yml`, `ci.yml`, `docs.yml`,
  `release-please-config.json`, `.release-please-manifest.json` — release and CI
  behavior.
- `docs/src/content/docs/contributing/releases.md`,
  `contributing/development.md`, `contributing/docs-site.md` — release, dev and
  docs process.
- `src/pydelity/__init__.py`, `src/pydelity/api.py` (`arun`, `_resolve`) —
  public API and behavior.
- `README.md`, `docs/src/content/docs/guides/python.md`,
  `start/first-survey.md`, `start/install.md`, `guides/configuration.md` —
  user-facing walkthroughs and the description of `examples/`.
- `scripts/smoke_installed_wheel.py`, `tests/fixtures/mock_providers.py`,
  `tests/fixtures/pdfs/SOURCES.md`, `tests/pydelity/config/test_loading.py` —
  end-to-end analogue, stand-in provider, fixture PDFs, examples test.
- `.pre-commit-config.yaml`, `.markdownlint-cli2.yaml`, `.prettierignore`,
  `.gitignore` — hooks and file rules.
- `git remote -v`, `git log`, `git tag --list 'v*'`, `git show --stat HEAD` —
  repository, release tags and branch state.
- PyPI docs at `docs.pypi.org/organization-accounts/` (and its FAQ) and
  `docs.pypi.org/trusted-publishers/` (overview, adding and using a publisher) —
  Trusted Publishing fields and what the docs leave unsaid.
- The cycle request in `.standards/STATE.md` — the PyPI organization URL, the
  user's ownership and who does the PyPI-side steps.
