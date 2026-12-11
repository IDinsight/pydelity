<!-- STANDARDS
Artifact: ARCHITECTURE
Cycle: add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb
-->

# Technical Design: notebook walkthrough, matching script and PyPI organization publishing

## Context

Scope:
`.standards/docs/scope/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`.
Project context: `.standards/CONTEXT.md`. Design mode: feature.

- The public API in `src/pydelity/api.py` already has an async function for
  every step (`asurvey`, `aextract`, `averify_breaks`, `aassemble`,
  `atranslate`, `apropose_schema`, `aproject`) plus `aestimate`, which calls no
  model and needs no key. Each step function runs any earlier step it needs and
  reuses saved results whose inputs are unchanged. None of them pauses, and each
  writes ledger lines to `cost.jsonl`. Every step's default model is
  `anthropic:claude-opus-5-5` (`src/pydelity/providers/profiles.py`), so a run
  with default settings needs only `ANTHROPIC_API_KEY`.
- `arun` runs the steps with one call. `document_only=True` ends the run after
  assembly, or after translation when `translate_to` is set. `schema_only=True`
  ends it after the domain schema. `pause=False` runs without pausing. It writes
  `run.json` and `report.html` and returns a `RunResult`, whose `record.status`
  (`completed`, `paused` and others) and `record.steps[].status` (`completed`,
  `reused`, `skipped` and others) show what ran. `max_cost` is unset by default,
  so a call that does not set it has no spending limit.
- Every function except `load` takes `pdf`, `config` and `**settings`, and the
  step functions also take `allow_over_max_cost`. Before any work, each checks
  its settings with `resolve_config` in `src/pydelity/config/loading.py`
  (through `_resolve`), which rejects unknown names and invalid values. The
  settings are `Config` and `AdvancedConfig` in
  `src/pydelity/config/schemas.py`. Each step's own settings sit under
  `advanced.<step>` (`survey`, `extraction`, `page_breaks`, `assembly`,
  `translation`, `schema`, `projection`): `model` (all but the survey, which
  takes the top-level `model`), `effort`, `instructions`, `verify`,
  `check_retries`, a concurrency setting (`concurrent_pages`,
  `concurrent_breaks` or `concurrent_requests`, which the survey and the domain
  schema lack), `request_timeout_seconds` and `max_output_tokens`. Settings
  particular to one step include `pages` and
  `advanced.extraction.neighbor_pages` for page extraction,
  `advanced.assembly.keep_page_furniture` and `plain_text` for assembly,
  `translate_to` for translation, `schema` for the domain schema and `languages`
  for the survey. `schema` must name an existing file when the settings are
  checked.
- pydelity reads no settings from environment variables apart from the two API
  keys, and the provider SDKs read `ANTHROPIC_BASE_URL` and `OPENAI_BASE_URL`.
  The output folder defaults to `pydelity-output/<PDF stem>/` under the current
  folder, and `.gitignore` ignores `pydelity-output/` anywhere in the tree.
- `tests/fixtures/mock_providers.py` is the stand-in server. The
  `mock_providers` fixture in `tests/conftest.py` starts it and sets both base
  URLs and a placeholder for both keys with `monkeypatch`. The `canned_answers`
  fixture gives a consistent set of answers for every step (survey, pages,
  breaks, assembly, schema proposal, projection) for
  `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf`, the only PDF that has
  them. The stand-in writes translations itself.
- `scripts/smoke_installed_wheel.py` is the nearest analogue for a script: one
  walk through every step against the stand-in, checked by its request log.
- Earlier in this cycle, Developer added `examples/walkthrough.ipynb` (one
  section per step, the cost estimate and the cost from the ledger) and the
  `ipykernel`, `nbclient` and `nbformat` dev pins, and Tester added
  `tests/examples/test_walkthrough.py` (a kernel run with `nbclient` checked
  against one walk's 11 requests, a call-order check and a committed-file
  check). They passed full verification and the implementation review. The user
  then added the options parts, the one-call runs, the script and lint coverage
  for `examples/`. This revision extends that work. While Developer wrote the
  script, the user asked that it parse its command line with typer, as
  pydelity's own command does, instead of `argparse`.
- typer is one of pydelity's runtime dependencies (`typer>=0.29.1`, locked at
  0.29.2, which brings rich), so every environment with pydelity installed has
  it. `src/pydelity/cli.py` builds its command as a module-level
  `typer.Typer(add_completion=False, context_settings={"help_option_names": ["-h", "--help"]}, pretty_exceptions_show_locals=False)`,
  with a comment that tracebacks hide locals because they can hold API keys. Its
  command function carries `@app.command(help=...)`, declares the PDF as
  `Annotated[..., typer.Argument(help=..., show_default=False)]`, and is run by
  calling the app. typer 0.29.2 runs sync command functions only.
- `just test` runs `pytest` over `tests/` in parallel. CI runs `just test` on
  Python 3.13 and 3.14, on Linux only.
- The `lint-python` recipe and the `ruff-check`, `ruff-format`, `ty` and
  `interrogate` hooks run Ruff (check with fixes, then format), ty and
  interrogate on `scripts src tests` only. The hooks fire only for files of type
  `python`, which a notebook is not. CI's "Lint and test" job runs every hook,
  then `just lint`, then `git diff --exit-code`, so a fix or reformat of a
  committed file fails it.
- Given a folder, Ruff 0.17.6 reads `.py` files and the code cells of `.ipynb`
  files, ty 0.0.109 type-checks both, and interrogate 1.7.0 reads `.py` files
  only and exits 1 when a folder holds none. On `examples/` today, Ruff reports
  one unsorted import block in the notebook, and ty reports 29 errors in it of
  two kinds: `**SETTINGS`, inferred as `dict[str, bool | str]`, does not fit the
  functions' `config` and `allow_over_max_cost` parameters, and results typed
  `X | None` are used without a `None` check. In a scratch run, annotating the
  mapping as `dict[str, Any]` cleared the first kind, and a `[tool.ty.src]`
  `exclude` kept a notebook out of `ty check <folder>` while ty still checked
  the `.py` file beside it.
- `release.yml` publishes with `pypa/gh-action-pypi-publish` in the `pypi`
  environment and names no PyPI account. PyPI identifies a GitHub trusted
  publisher by repository owner, repository name, workflow file name and
  environment. PyPI's docs do not say what happens to a project's publishers or
  collaborators when it moves into an organization (project context, **Known
  Unknowns**).
- The user chose, during this design, that the notebook's and the script's
  one-call runs reuse the results the step-by-step walk saved, so they add no
  cost.
- No project reference exists under `.standards/project-references/`.

## Decision

1. **One notebook, `examples/walkthrough.ipynb`**, in nbformat 4. It calls the
   async step functions in pipeline order with top-level `await`, one section
   per step, and displays a short, readable summary of each result. All step
   calls use pydelity's default models and one shared settings mapping that sets
   `translate_to` and nothing that would stop a step from producing output. It
   reads its PDF from one path variable that is relative to `examples/` and
   points at `../tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf`. Before the
   first model call it shows `aestimate` for the whole walkthrough. Each step
   section ends with a collapsed options part (decision 7), and two sections
   after projection show the one-call runs (decision 8).
2. **A pytest test runs the notebook in a real Jupyter kernel** with `nbclient`.
   It lives in `tests/examples/test_walkthrough.py`, so `just test`, and so CI's
   "Lint and test", runs it with no change to the `justfile` or the workflows.
   The test starts the stand-in through the existing fixtures. The kernel
   inherits the test's environment, so its requests go to the stand-in. The test
   runs the kernel in a temporary copy of the repository layout, so the
   notebook's relative PDF path resolves and its output folder lands in a
   temporary folder, not in the working tree.
3. **The same test module checks the committed file**: no outputs, no execution
   counts, and a valid nbformat 4 notebook. This keeps AC-004 true after someone
   runs the notebook and commits it by mistake, with no new git hook.
4. **Dev dependencies**: `ipykernel`, `nbclient` and `nbformat`, as exact pins
   in the `dev` group, in alphabetical order. This revision adds none, since the
   new checks need only the standard library (`ast`, `inspect`, `subprocess`).
   Runtime dependencies do not change.
5. **The PyPI move needs no change to `release.yml`, `pyproject.toml` or the
   README.** Moving the project changes none of the four values that identify
   the trusted publisher, the upload goes to the project by name, and the
   environment URL `https://pypi.org/project/pydelity/` stays valid. Package
   metadata cannot name a PyPI organization. All the organization work is in
   `releases.md`, which Documenter owns.
6. **Ownership**: Developer builds the notebook, the script, the dev
   dependencies and the lint changes (AC-001, AC-002, AC-005, AC-007, AC-013,
   AC-017, AC-018, AC-022, AC-024 to AC-026, AC-028 and AC-030). Tester owns
   `tests/examples/test_walkthrough.py` and builds its checks from the **Test
   harness** contract (AC-003, AC-004, AC-006, AC-019, AC-020, AC-023 and the
   parity check for AC-022). Documenter changes `releases.md`, the README and
   the docs site (AC-008 to AC-012, AC-014 and AC-021). The user's live runs of
   the notebook and the script (AC-015, AC-027) take place during Documenting,
   and the documentation record holds their records.
7. **Each options part is an HTML `<details>` block in a Markdown cell**, the
   last cell of its step section. JupyterLab, Notebook 7, VS Code, GitHub and
   nbviewer show it collapsed until the reader opens it, and Markdown never
   runs, so its examples are shown and not run (AC-025). It describes each
   option and shows how to pass it in fenced `python` blocks that call the
   step's async function.
8. **The one-call runs call `arun` in the walk's output folder** (the user's
   choice). The first, for the survey through assembly, is
   `arun(PDF, pause=False, document_only=True)` with no `translate_to`, so it
   ends after assembly. Its section says how to stop after another step:
   `document_only=True` with `translate_to` ends after translation,
   `schema_only=True` ends after the domain schema, and `asurvey`, `aextract` or
   `averify_breaks` stop after their own step, since each step function runs the
   steps before it. The second, for every step, is `arun(PDF, **SETTINGS)`,
   which has `pause=False` and sets no `max_cost`. Both find every result the
   walk saved, reuse it, send no request and add no cost. Their sections say so
   and say that on a new PDF or output folder the same call runs each step. The
   cost estimate therefore still covers what the notebook spends.
9. **The options check runs each shown call's arguments through pydelity's own
   settings check.** The test reads the options parts, parses each example call,
   binds its arguments to the named function's signature, and passes the keyword
   arguments that are not named parameters to `resolve_config` with the
   walkthrough's PDF. That is the check every function runs before any work, so
   the test fails when a function, a parameter or a setting is renamed or
   removed, or when a setting stops accepting the value shown, without running a
   step or sending a request.
10. **A script, `examples/walkthrough.py`**, makes the notebook code cells'
    pydelity calls in one async function, in the same order, with the same
    `SETTINGS` mapping, and prints each result. It uses the async functions, not
    the sync ones, so its calls are the notebook's calls and a test can compare
    the two. Its one command-line argument is an optional PDF path, which
    defaults to the fixture PDF found relative to the script file, so it runs
    from any folder. Its output folder is pydelity's default under the current
    folder, as in the notebook. It imports pydelity, typer and the standard
    library.
11. **The same test module checks the script.** One test runs the committed
    script in a subprocess on the test interpreter against the stand-in. Another
    compares its calls and settings with the notebook's.
12. **`just lint` and the hooks check `examples/` with the tools and rules the
    rest of the Python gets.** `lint-python` and the four Python hooks add
    `examples` to the folders they pass to Ruff, ty and interrogate. Naming the
    folder, not the files, also covers any later Python file there. Ruff then
    lints, fixes and formats the script and the notebook's code cells under the
    project's one Ruff configuration, unchanged. A new `[tool.ty.src]` table in
    `pyproject.toml` excludes `examples/*.ipynb`, so ty checks the script and
    skips the notebook (the user's choice) wherever ty runs: the recipe, the
    hook or an editor. interrogate reads `.py` files only, so it checks the
    script's docstrings and never the notebook. The workflows do not change,
    since "Lint and test" already runs the hooks and `just lint` and fails on
    any change they make.
13. **The script passes its type checks without suppressions.** Its `SETTINGS`
    is annotated `dict[str, Any]`, because ty rejects unpacking the bare
    literal's inferred `dict[str, bool | str]` into the functions' typed
    parameters. Where a result it displays is typed `X | None`, the script
    checks for `None` and raises an error that names what is missing. It uses no
    `assert`, which Ruff's S101 rejects outside `tests/`, and no `# noqa`,
    `# type: ignore` or `# ty: ignore` comment. The notebook needs neither
    change, since ty does not check it.
14. **The script's command line is a typer app built the way pydelity's own
    command builds its app** (the user's choice). A module-level `typer.Typer`
    takes the same three settings as `src/pydelity/cli.py`: no shell-completion
    options, `-h` as well as `--help`, and tracebacks without local variables,
    since a traceback from inside pydelity can pass through frames that hold a
    provider client and its key. One sync command function, decorated with
    `@app.command(help=...)`, takes the PDF argument and runs the async function
    with `asyncio.run`, since typer 0.29.2 does not run async commands. The
    script calls the app under `if __name__ == "__main__":`. typer adds no
    dependency, since pydelity already requires it.

## Acceptance Coverage

- `AC-001`: `examples/walkthrough.ipynb` with one section per step, in pipeline
  order. Each section calls that step's async function and displays what it
  returned (see **Interfaces and Contracts**).
- `AC-002`: The notebook's opening Markdown and cells, before the survey
  section: what to install, `ANTHROPIC_API_KEY` set as `[API_KEY]`, the
  committed PDF and how to change the path variable, and `aestimate` covering
  every step the notebook runs. The one-call runs reuse the walk's results
  (decision 8), so the estimate covers them too.
- `AC-003`: The kernel-based test in `tests/examples/test_walkthrough.py`. It
  runs the committed notebook unchanged in a temporary layout, with only the
  stand-in's environment variables, the one-call sections included.
- `AC-004`: The committed-file check in the same test module.
- `AC-005`: The notebook's content rules (**Interfaces and Contracts**), plus
  the existing `detect-secrets` and `detect-private-key` hooks, which scan
  `.ipynb` files.
- `AC-006`: The same test, collected by `just test` from `tests/`. The stand-in
  environment and the request-log check keep requests off real providers.
- `AC-007`: The `dev` group pins and the lock file. This revision adds no
  package. `[project] dependencies` is unchanged.
- `AC-008`, `AC-009`: No architectural impact. Documenter writes them in
  `docs/src/content/docs/contributing/releases.md` from the publisher values
  under **Interfaces and Contracts**.
- `AC-010`: No architectural impact. Documenter backs each claim with a
  `docs.pypi.org` page or the user's confirmation, recorded in the documentation
  record, and states nothing that neither settles. The unsettled facts are the
  ones listed under **Known Unknowns** in the project context.
- `AC-011`: Decision 5: `release.yml`, `pyproject.toml` and the README already
  agree with organization ownership and name no individual account, so they stay
  as they are. Documenter makes `releases.md` agree and keeps its publisher
  table equal to the values under **Interfaces and Contracts**.
- `AC-012`: No architectural impact. Documenter updates the README ("Settings"
  and "From Python") and the docs site (`guides/configuration.md`,
  `guides/python.md`) to name and link `examples/walkthrough.ipynb`.
- `AC-013`: Developer's and Tester's changes keep every hook, `just lint`,
  `just test`, `just build` and the wheel smoke test passing, with the hooks and
  `just lint` now covering `examples/` (decision 12). The notebook and the
  script are outside `src/`, so the wheel and the smoke test do not change.
- `AC-014`: No architectural impact. Documenter's changes keep the hooks,
  `just lint` and `just docs-build` passing.
- `AC-015`: No architectural impact on the run itself, which the user performs
  during Documenting after the implementation review passes. The notebook's
  closing section shows what the walkthrough cost, to support the record.
  Documenter keeps the record (the PDFs, provider and model, each run's outcome
  and cost) in `.standards/docs/documentation/<Active Work.Id>.md`, where the
  final-deliverable review reads it. A failed cell routes to its owner as the
  scope describes.
- `AC-017`: Decision 8: the "survey through assembly" section's `arun` call with
  `pause=False` and `document_only=True`, its displayed result, and its Markdown
  on stopping after another step.
- `AC-018`: Decision 8: the "every step" section's `arun(PDF, **SETTINGS)` call,
  with `pause=False`, `translate_to` and no spending limit, and its displayed
  result.
- `AC-019`: Decision 9: the options check in
  `tests/examples/test_walkthrough.py`, which `just test` collects.
- `AC-020`: Decision 11: the script test in the same module, collected by
  `just test`. The stand-in environment and the request-log check keep requests
  off real providers.
- `AC-021`: No architectural impact. Documenter updates the same README and docs
  site places as for AC-012 to list and link `examples/walkthrough.py`.
- `AC-022`: Decisions 10 and 14 and the script contract under **Interfaces and
  Contracts**. The parity check keeps the script's calls and settings equal to
  the notebook's.
- `AC-023`: The script test, which runs the committed script with no arguments
  and only the stand-in's environment variables.
- `AC-024`: The script's content rules, plus `detect-secrets` and
  `detect-private-key`, which scan `.py` files anywhere in the tree. Decision
  14's traceback setting keeps an error from printing local variables.
- `AC-025`: Decision 7 and the options part contract under **Interfaces and
  Contracts**.
- `AC-026`: The script's module docstring (script contract).
- `AC-027`: No architectural impact on the run itself, which the user performs
  during Documenting after the implementation review passes. The script writes
  to `pydelity-output/<PDF stem>/` under the folder it runs in, so a run from a
  folder with no saved results for those PDFs sends every step's requests. A run
  from `examples/` after the notebook ran there on the same PDF would reuse the
  notebook's results. Documenter keeps the record next to AC-015's. A failure
  routes to its owner as the scope describes.
- `AC-028`: Decisions 12 and 13 and the lint contract under **Interfaces and
  Contracts**. CI's `git diff --exit-code` step after `just lint` already fails
  when a fix or reformat changes a committed file.
- `AC-030`: Decision 12. Ruff's check with fixes and its format run on the
  notebook's code cells. The `[tool.ty.src]` exclude, and interrogate reading
  `.py` files only, keep type and docstring checks off it.

## Components

- `examples/walkthrough.ipynb` (existing, modified): the user-facing
  walkthrough. It sits outside `src/`, so the wheel does not include it.
- `examples/walkthrough.py` (new): the command-line version of the walkthrough,
  also outside the wheel.
- `tests/examples/test_walkthrough.py` (existing, Tester's, modified by Tester):
  the notebook's kernel run, committed-file check and call-order check, plus the
  options check, the script run and the parity check.
  `tests/examples/__init__.py` stays as it is.
- `justfile` `lint-python`, the four Python hooks in `.pre-commit-config.yaml`
  and a new `[tool.ty.src]` table in `pyproject.toml` (existing, modified): lint
  coverage for `examples/`.
- `tests/conftest.py` (existing): `mock_providers`, `canned_answers` and
  `pdf_path` fixtures, used as they are.
- `pyproject.toml` `[dependency-groups] dev` and `uv.lock`: the three pins
  already added. This revision does not change them.
- `coverage_badge.svg`: rewritten by `just test` if coverage moves, and
  committed with the change, as CI requires.

## Interfaces and Contracts

**Notebook content.**

- Order: an introduction; setup (install, API key, PDF, settings); the cost
  estimate; the survey; page extraction; page-break verification; assembly;
  translation; the domain schema; projection; the survey through assembly with
  one call; every step with one call; what the walkthrough cost. Each step
  section holds its explanation, its code cell and its options part, in that
  order. Headings name each step or run and do not number it.
- Installation and the key are described in Markdown only. No code cell installs
  packages, prompts for input, or reads, prints or stores a key. Markdown shows
  a key only as `[API_KEY]`.
- The PDF path is one variable in one cell. Changing that cell is the only edit
  needed to run another PDF (AC-015).
- One settings mapping, `SETTINGS`, is passed unchanged to `aestimate`, to every
  step call and to the every-step `arun` call. It sets `translate_to` (a BCP-47
  tag) and `pause=False`, so the estimate covers every step. It sets nothing
  that keeps a step from producing output: no `pages`, `document_only` or
  `schema_only`, and no `model`, so the defaults apply and only
  `ANTHROPIC_API_KEY` is needed. The survey-through-assembly call passes
  `pause=False` and `document_only=True` itself, without `SETTINGS`, since
  `translate_to` would carry it on through translation.
- Each step section's code cell ends by displaying a short summary of that
  step's return value, not the full JSON. Calls use the async functions only,
  since the sync versions raise `RuntimeError` in Jupyter.
- Each one-call section's code cell displays the run's status, each step's name
  and status, and a short summary of what the run produced: the document for the
  survey through assembly, and the document, the domain and where `run.json` and
  `report.html` are for every step.
- The closing section shows the walkthrough's total cost from the output
  folder's ledger, through `pydelity.load(...).ledger`.
- Metadata: `kernelspec` name `python3` and `language_info` name `python`, with
  no machine-specific values. No cell outputs and every `execution_count`
  `null`.
- Plain American English, with no development-process references (scope
  constraints).

**Options parts.**

- One Markdown cell per step section, the section's last cell. Its source starts
  with `<details>` and ends with `</details>`, with a `<summary>` that names the
  step, and blank lines around the Markdown inside so viewers render it. No code
  cell belongs to an options part.
- Content comes from `Config` and `AdvancedConfig` in
  `src/pydelity/config/schemas.py`. For each step: its model (the top-level
  `model` for the survey, `advanced.<step>.model` for the others), `effort`,
  `instructions` and its verifier (the top-level `verify`, which applies to
  every step, and `advanced.<step>.verify`); the settings particular to the step
  (see **Context**); and `check_retries`, its concurrency setting,
  `request_timeout_seconds` and `max_output_tokens` where the step has them.
  Each option gets a sentence or two on what it does, drawn from the setting's
  docstring, and how to pass it, as a top-level keyword or under
  `advanced={"<step>": {...}}`.
- Examples are fenced blocks tagged `python`. Each block holds one or more calls
  `await pydelity.<the section's step function>(PDF, ...)`. `PDF` is the only
  positional argument, and every keyword value is a Python literal, with no
  variable and no `**SETTINGS`, so the check can read each value as shown. A
  `schema` value names a file path, such as `my_schema.json`.

**Script.**

- `examples/walkthrough.py`, run as `python walkthrough.py [PDF]` in an
  environment where pydelity is installed. It imports pydelity, typer and the
  standard library.
- Command line: one optional positional argument, the PDF's path, declared as
  `Annotated[Path, typer.Argument(help=..., show_default=False)]` on the command
  function. With no argument, the PDF is
  `../tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` resolved from the
  script's own folder (`__file__`). The argument's help says the default is the
  1965 IRS form in the pydelity repository, and the help shows no
  machine-specific path. `-h` and `--help` print the usage, the argument and the
  docstring's summary line, which the command's `help=` gives, so typer does not
  show the command function's own docstring. typer checks nothing about the
  path; pydelity's own check reports a missing or unreadable PDF. The script
  reads no other argument or option, and no environment variable apart from the
  API keys and the provider SDKs' base URLs.
- typer app:
  `typer.Typer(add_completion=False, context_settings={"help_option_names": ["-h", "--help"]}, pretty_exceptions_show_locals=False)`
  at module level, with a comment on why locals stay hidden, and the app called
  under `if __name__ == "__main__":` (decision 14).
- Structure: every pydelity call sits in one async function, in walk order. The
  sync command function only runs it with `asyncio.run` on the parsed path.
  Function names are Developer's choice.
- Calls: the notebook code cells' pydelity calls, in the same order, with the
  same keyword arguments and an identical `SETTINGS` literal. The PDF passed is
  the parsed path. The closing cost reads `pydelity-output/<PDF stem>` under the
  current folder, as the notebook's does.
- Output: for each call, a heading line that names the step or run, then its
  summary on standard output, the estimate's figures and the closing cost table
  included. Its display code may differ from the notebook's.
- Errors: the script catches none, so a pydelity error ends it with typer's
  traceback, without local variables, and a non-zero exit status. A command line
  typer rejects, such as two arguments, ends with typer's usage error.
- Module docstring: what the script does, how to run it, that it needs
  `ANTHROPIC_API_KEY` (shown as `[API_KEY]`), how to run it on another PDF, and
  that `walkthrough.ipynb` holds the explanations and each step's options. Plain
  American English, with no development-process references.
- Types: `SETTINGS: dict[str, Any]` and explicit `None` checks on results typed
  `X | None` (decision 13).

**Lint coverage.**

- `justfile` `lint-python`: `ruff check --fix`, `ruff format`, `ty check` and
  `interrogate`, each on `examples scripts src tests`, in that alphabetical
  order. The recipe's comment stays accurate.
- `pyproject.toml`: a `[tool.ty.src]` table with
  `exclude = ["examples/*.ipynb"]` and a comment saying Ruff lints and formats
  the walkthrough notebook but ty does not check it. It sits between
  `[tool.setuptools.packages.find]` and `[tool.uv]`, keeping the tables
  alphabetical. The Ruff and interrogate settings do not change: no per-file
  ignore for `examples/`, and the `tests/**` ignores do not reach it.
- `.pre-commit-config.yaml`: the `ruff-check` and `ruff-format` hooks take
  `files: ^(examples|scripts|src|tests)/` and `types_or: [jupyter, python]` in
  place of `types: [python]`. The `ty` and `interrogate` hooks add `examples` to
  their entries and to `files`, and keep `types: [python]`, since neither checks
  the notebook. Comments that name `scripts/`, `src/` and `tests/` name
  `examples/` too.
- No file in `examples/` carries a `# noqa`, `# type: ignore` or `# ty: ignore`
  comment.
- Ruff's notebook checks cover code cells only. Markdown cells, the options
  parts' `python` blocks included, stay outside them, and the options check
  covers those blocks.
- The script and the notebook are committed as Ruff leaves them, so `just lint`
  on them changes nothing. In the notebook that includes the import-block
  headings from the project's isort settings (`# Standard Library`,
  `# Package Library` and so on).

**Test harness.**

- Stand-in: `mock_providers(**canned_answers("irs_form_1040a_1965_scan.pdf"))`.
  The test process's environment then holds only the stand-in's base URLs and
  the placeholder keys, which overwrite any real ones. Kernels and subprocesses
  inherit it.
- Notebook run, as before. The layout is a temporary folder holding `examples/`
  (the kernel's working folder) and
  `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` copied from the repository.
  The notebook is read from `examples/walkthrough.ipynb` and run as read, with
  no edits, parameters or injected cells, on an ipykernel kernel that uses the
  test session's own interpreter (`sys.executable`). `nbclient` runs it with
  errors not allowed and bounded per-cell and kernel-startup timeouts, and the
  outputs are never written back. The expected calls are `aestimate`, the seven
  step functions in order, `arun` twice and `load`.
- Options check: reads the committed notebook, takes each Markdown cell that
  holds `<details>`, extracts its `python` blocks and parses them with top-level
  `await` allowed. For each `pydelity.<name>(...)` call, the name must be a
  pydelity function, the arguments must bind to its signature, and the keyword
  arguments other than its named parameters must pass
  `resolve_config(pdf=<fixture PDF>, settings=...)`. It runs in a temporary
  working folder where each `schema` value shown exists as a placeholder file.
  It sends no request.
- Script run: runs `examples/walkthrough.py` from the repository with
  `sys.executable`, no arguments, a temporary working folder and a bounded
  timeout.
- Parity check: reads both files without running them and compares their
  pydelity calls, by function and keyword arguments in order, and the dict
  literals they assign to `SETTINGS`, leaving out the script's annotation.

**Release values** (for Documenter, from `release.yml` and `git remote -v`):
owner `IDinsight`, repository `pydelity`, workflow `release.yml`, environment
`pypi`. The project URL is `https://pypi.org/project/pydelity/` and the
organization URL is `https://pypi.org/org/IDinsight/`.

## Data and Control Flow

Notebook test run: the fixtures start the stand-in and set the environment, then
the test builds the temporary layout and starts the kernel. The kernel runs the
cells top to bottom. `aestimate` reads the PDF and calls no model. `asurvey`
uploads the PDF and asks the stand-in. Each later step call finds the earlier
results in `examples/pydelity-output/irs_form_1040a_1965_scan/` under the
temporary folder, reuses them, and sends only its own step's requests. The two
`arun` calls then find every result saved, reuse it, write `run.json` and
`report.html` and send nothing. The closing cell reads the ledger. The test then
checks the request log, shuts the kernel down, and the fixtures stop the
stand-in.

Script test run: the same fixtures, then the script runs in a subprocess from a
temporary working folder, on the repository's fixture PDF. It makes the same
calls in the same order, so the stand-in sees the same single walk, and its
results land in `pydelity-output/irs_form_1040a_1965_scan/` under the temporary
folder.

User runs: the same cells and calls, with the user's environment (a real
`ANTHROPIC_API_KEY`, no base URLs) and the user's PDF path or argument. The
notebook's outputs go to `examples/pydelity-output/<stem>/`, and the script's to
`pydelity-output/<stem>/` under the folder it runs in. git ignores both. Cell
outputs stay in the user's working copy and are not committed.

Lint run: Ruff collects `examples/walkthrough.py` and the notebook's code cells
with the other folders' files, fixes what it can, then formats them. ty collects
`examples/walkthrough.py` and skips the notebook, which matches the exclude.
interrogate collects `examples/walkthrough.py` only. The hooks run the same
commands when a matching file changes, and CI runs both, then fails on any
change to the tree.

## Technical Acceptance Criteria

- `AC-001`: The notebook's code calls `asurvey`, `aextract`, `averify_breaks`,
  `aassemble`, `atranslate`, `apropose_schema` and `aproject` in that order,
  each in its own section, and each section displays that call's result.
- `AC-002`: `aestimate` runs before the first cell that calls a model, with the
  same settings as the step calls, and its displayed figure covers every step
  the notebook runs.
- `AC-003`, `AC-006`: Running the committed notebook in an ipykernel kernel on
  the test interpreter, in the temporary layout and with the stand-in's
  environment, finishes every cell without an error. The stand-in receives one
  walk's requests: each step's requests once, none repeated by a later call.
- `AC-003`, `AC-006`: The test fails when any cell raises, when a cell runs past
  its timeout, or when the request log differs from one walk.
- `AC-004`: A test reads the committed file and fails when any code cell has
  outputs or a non-null `execution_count`, or when nbformat 4 validation fails.
- `AC-005`: No code cell installs, prompts for or prints anything secret.
  `detect-secrets` passes with the notebook added and without a new baseline
  entry for it.
- `AC-006`: The kernel's environment holds the stand-in's base URLs and the
  placeholder keys only, and no real key.
- `AC-007`: `ipykernel`, `nbclient` and `nbformat` appear as `==` pins in the
  `dev` group only. `[project] dependencies` is byte-for-byte unchanged.
- `AC-013`: The notebook and script tests add no just recipe, workflow step,
  pytest marker or setting. They pass under `pytest-xdist` and
  `pytest-randomly`, and leave nothing behind in the working tree.
- `AC-017`: After projection, the notebook's code calls `arun` with
  `pause=False` and `document_only=True` and without `translate_to`. Against the
  stand-in, its record's status is `completed`, its steps run from the survey
  through assembly and no further, and the cell prints that. The section's
  Markdown names how to stop after each other step.
- `AC-018`: The next code cell calls `arun` with `SETTINGS` and with no
  `max_cost`, `allow_over_max_cost` or `config`. Against the stand-in, its
  record's status is `completed`, its steps run from the survey through
  translation to projection, and the cell prints that.
- `AC-017`, `AC-018`: Both `arun` calls send no request, so the notebook run's
  request log stays one walk.
- `AC-019`: The options check fails when an example call names a function that
  pydelity no longer has, passes an argument the function's signature rejects,
  or passes a setting or value that `resolve_config` rejects. It runs under
  `just test` and sends no request.
- `AC-020`, `AC-023`: Running the committed script with no arguments, on the
  test interpreter, from a temporary working folder and with the stand-in's
  environment, exits with status 0, prints output under every call's heading,
  and sends the stand-in one walk's requests.
- `AC-020`, `AC-023`: The test fails when the script exits with a non-zero
  status, runs past its timeout, or sends a request log that differs from one
  walk.
- `AC-022`: The parity check fails when the script's pydelity calls differ from
  the notebook code cells' calls in function, order or keyword arguments, or
  when the two `SETTINGS` literals differ. Given a PDF path, the script runs on
  that PDF, and given none, on the fixture PDF.
- `AC-024`: The script reads, prints and stores no key. `detect-secrets` passes
  with the script added and without a new baseline entry for it.
- `AC-025`: Each of the seven step sections ends with exactly one options part,
  which opens with `<details>`, holds no code cell, and calls only its section's
  step function. Each part covers the step's model, `effort`, `instructions` and
  verifier, the settings particular to the step, and `check_retries`, its
  concurrency setting, `request_timeout_seconds` and `max_output_tokens` where
  the step's settings have them.
- `AC-026`: The script's module docstring names `walkthrough.ipynb` as the place
  for the explanations and each step's options.
- `AC-028`: `just lint` runs Ruff's check with fixes, Ruff's format, ty and
  interrogate on `examples/`, under the configuration `scripts/`, `src/` and
  `tests/` use, with no exclusion, per-file ignore or suppression comment for
  any `.py` file there. On the committed tree it exits 0, and
  `git diff --exit-code` after it shows no change.
- `AC-030`: The same run checks, fixes and formats the notebook's code cells
  with Ruff under that configuration, without the `tests/**` ignores. ty and
  interrogate do not read the notebook. On the committed notebook Ruff reports
  nothing and rewrites nothing.
- `AC-028`, `AC-030`: The `ruff-check`, `ruff-format`, `ty` and `interrogate`
  hooks cover the same folders and file types as `lint-python`, and
  `uv run prek run --all-files` passes.

## Build Plan

1. `MODIFY` `examples/walkthrough.ipynb`: add the two one-call sections after
   projection and update the prose that says the notebook never calls a function
   that pauses.
2. `MODIFY` `examples/walkthrough.ipynb`: add an options part to each step
   section.
3. `CREATE` `examples/walkthrough.py` from the notebook's final calls, with
   decision 13's types and decision 14's typer command line.
4. `MODIFY` `justfile` (`lint-python`), `.pre-commit-config.yaml` (the four
   Python hooks) and `pyproject.toml` (`[tool.ty.src]`), then
   `examples/walkthrough.ipynb` and `examples/walkthrough.py` until `just lint`
   reports nothing and changes nothing.
5. Strip the notebook's outputs and execution counts after each run. Run every
   hook, `just lint`, `just build` and the smoke test, and run the notebook and
   the script against the stand-in as uncommitted self-checks.
6. Testing (Tester, not Developer): `MODIFY`
   `tests/examples/test_walkthrough.py` for `arun` in the expected calls, the
   options check, the script run and the parity check, then run `just test`.
   `MODIFY` `coverage_badge.svg` if `just test` rewrites it.
7. Documenting (Documenter, not Developer): `releases.md`, the README and the
   docs site, for the notebook and the script. The user's live runs of both take
   place in this phase.

Step 3 depends on steps 1 and 2, since the script copies the notebook's final
calls. Step 4 depends on step 3, since interrogate exits 1 on a folder with no
`.py` file. Steps 1 and 2 change the calls the existing notebook test expects,
so its call-order check fails until Tester updates it in step 6.

## Risks and Follow-up

- Nothing stops working. No pydelity setting, function, output or file format
  changes.
- The kernel and the script's subprocess add a few seconds to `just test`. If CI
  time becomes a problem, the tests can move to a recipe of their own later.
- Coverage's `patch = ["subprocess"]` setting may measure the kernel and the
  script's process, which can move the coverage figure and so
  `coverage_badge.svg`. Developer commits whatever badge `just test` writes.
- Links to the notebook and the script on `main` can point at code newer than
  the latest PyPI release. Documenter decides how the README and docs link to
  them, as they do for `examples/config.*` today.
- The stand-in has answers for one PDF only, so `just test` proves the notebook
  and the script run on that PDF and its canned answers. The user's live runs
  (AC-015, AC-027) cover real PDFs and real models.
- The one-call runs reuse the walk's results, in the tests and in the live runs
  alike. Neither shows `arun` sending requests. If pydelity's reuse rules change
  so that `arun` redoes a step, the request-log checks fail, which is the
  intended signal.
- The options check proves that pydelity still accepts each option and value,
  not that the option still does what the notebook says.
- The notebook and the script each hold their own display code. The parity check
  covers calls and settings only, so a display change in one is not caught in
  the other.
- ty does not check the notebook (the user's choice), so a type error in a cell,
  such as an unchecked `None`, shows only when the cell runs. The parity check
  keeps the script's calls and settings equal to the notebook's, so ty's check
  of the script covers the same calls.
- Ruff writes a notebook back as JSON when it fixes or formats it. If its JSON
  layout differed from the committed file's, `just lint` would change the file
  with no code finding and CI's diff step would fail. Committing the notebook as
  Ruff leaves it avoids that.
- `just lint` and the hooks now fail on a Python file in `examples/` that breaks
  a Ruff rule or a type check, as AC-028 and AC-030 intend. Nothing outside
  `examples/` is checked differently.
- The script relies on typer staying one of pydelity's runtime dependencies. A
  change that drops it from pydelity would also drop it from `uv.lock`, so ty's
  check of the script and the script test fail in that change.
- Whether the trusted publisher survives the move is unknown. AC-009 covers it
  with a check-and-re-add instruction instead of a claim.

## Alternatives

- **Run the one-call calls in new output folders**, so they send every step's
  requests: it shows `arun` doing the work, but a live run then costs about 2.5
  times one walk, and the estimate no longer covers it. The user chose reuse.
- **`aassemble` for the survey through assembly**: it is also one call that runs
  the steps before its own, but in the walk's folder it repeats the assembly
  section's call and returns no run record. `arun` shows the record and pairs
  with the every-step call.
- **Collapsed headings or hidden code cells for the options parts**: JupyterLab
  keeps heading collapse in its own metadata, which other viewers ignore, and
  code cells would run under "Run all". Rejected for `<details>`.
- **Check the options with `pydelity.estimate`**: it is public and sends no
  request, but it checks `pages` against the PDF and reads the `schema` file's
  content, so every example would have to fit the two-page fixture and the test
  would need a valid schema. Rejected for `resolve_config`.
- **Sync functions in the script**: simpler for script users, but they are
  different calls from the notebook's, and AC-022 asks for the same calls.
- **`argparse` for the script's command line** (the earlier design): standard
  library only, but a second way of parsing a command line beside pydelity's
  own. The user chose typer.
- **`typer.run(function)`**: shorter, but it builds a default app that cannot
  take the three settings pydelity's command sets, so tracebacks would depend on
  typer's default for local variables. Rejected for a `typer.Typer` app.
- **An async command function**: typer 0.29.2 does not await one, so the command
  stays sync and calls `asyncio.run`.
- **A separate test module for the script**: the parity check reads both files,
  so one module keeps the walkthrough's checks together.
- **Execute the code cells in-process with `exec`** and top-level await compiled
  in: lighter, but not a real Jupyter kernel, so IPython's `await`, display and
  running event loop would not be exercised. Rejected.
- **`nbmake` or `papermill`**: `nbmake` makes notebooks pytest items but gives
  no clean way to start the stand-in with its answers and set the working
  folder. `papermill` adds parameter injection, which AC-003 forbids. Rejected
  for `nbclient` in a plain test.
- **Strip outputs with an `nbstripout` git hook**: it adds a hook dependency and
  rewrites files on commit. A read-only test of the committed file is enough.
- **Name the script in the ty and interrogate commands** instead of excluding
  the notebook: a later script in `examples/` would go unchecked, and the hooks
  run their entries without a shell, so a glob cannot stand in. Rejected for the
  folder and the exclude.
- **ty's `--exclude` option** in the recipe and the hook: both would repeat it,
  and ty in an editor would still check the notebook. Rejected for
  `[tool.ty.src]`.
- **`nbqa`**: it runs other tools on notebooks, but Ruff reads notebooks itself
  and ty is not to check this one, so it would add a dependency for nothing.
- **Leave the hooks as they are**: CI would still catch every problem through
  `just lint`, but a commit that breaks a Ruff rule in `examples/` would pass
  locally and fail only in CI.
- **Read the PDF path from an environment variable**: it would let the notebook
  test avoid the temporary layout, but it adds code users must read past.
  Copying the PDF into a temporary layout keeps the notebook plain.
