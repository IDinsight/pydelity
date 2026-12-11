<!-- STANDARDS
Artifact: SCOPE
Cycle: add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb
-->

# A notebook walkthrough, a matching script and publishing from the IDinsight PyPI organization

## Goal

Give users one runnable Jupyter notebook in `examples/` that walks through every
pydelity step from Python, so they can see how to use pydelity from start to
finish. For each step it also shows the step's other main options, and it shows
how to run several steps with one call, stopping after a chosen step, and how to
run every step at once. A Python script in `examples/`, run from the command
line, does what the notebook does, for users who work outside Jupyter. pydelity
keeps no backwards compatibility, so the API changes between releases;
`just test` and CI run the notebook and the script, and check the options the
notebook shows, so a change that breaks them fails the build instead of reaching
users. `just lint` lints and formats the script and the notebook like the rest
of the Python code, and type-checks the script but not the notebook. Once the
implementation review has passed the code and tests, the user also runs the
notebook and the script with a live model on real PDFs, and the final review
verifies those runs.

Separately, bring the repository's release setup and docs in line with the
`pydelity` project on PyPI belonging to the IDinsight organization
(<https://pypi.org/org/IDinsight/>), so releases keep publishing after the user
moves the project there and the docs describe the setup as it will be.

## Constraints

- The user moves the project into the organization and changes every setting on
  pypi.org. This work changes only the repository.
- Releases keep publishing from `.github/workflows/release.yml` with PyPI
  Trusted Publishing; no PyPI token is stored anywhere.
- The committed notebook carries no saved outputs (the user's choice).
- `just test` and CI run the notebook and the script against the stand-in
  provider in `tests/fixtures/mock_providers.py`, so no test run calls a paid
  provider (the user's choice).
- The notebook's option examples are shown, not run, and `just test` checks that
  pydelity still accepts them (the user's choice).
- Only the user runs the notebook and the script with a live model, on real PDFs
  they choose; no workflow role calls a paid provider. The user runs them only
  after Developer and Tester have finished and the implementation review has
  found the code and tests sound, and the final-deliverable review verifies the
  runs (the user's choice).
- In Jupyter, pydelity's async functions work with top-level `await`, and the
  sync functions raise `RuntimeError` because an event loop is running.
- API keys come only from `ANTHROPIC_API_KEY` and `OPENAI_API_KEY`. Docs show a
  key as `[API_KEY]`.
- Shipped files, the notebook and the script included, are plain American
  English and carry no development-process references: no step numbers such as
  "step 1", no cycle, `AC-` or `DEV-` IDs and no decision dates.
- Repository conventions stay in force: exact pins in the `dev` dependency
  group, alphabetical `pyproject.toml` tables, keys and lists, workflow rules
  (actions pinned by SHA, least permissions, zizmor with the auditor persona),
  the git hooks, and Markdown formatted by Prettier and linted by markdownlint.
- Repository tooling works without `.standards/` or the skill folders, which are
  removed before the branch merges.
- No backwards compatibility is kept.

## Non-goals

- Changing pydelity's behavior, public API, settings, outputs or runtime
  dependencies.
- Adding the notebook or the script to the installed package.
- Showing every setting, the command line or the config files in the notebook;
  the docs and `examples/config.*` already cover them.
- Repeating the notebook's explanations or its option sections in the script.
- Adding a kind of check that `just lint` does not run today, such as one for
  JSON or YAML files, so `examples/config.json` and `examples/config.yaml` stay
  as `just lint` treats them now.
- Type-checking the notebook (the user's choice) or checking its docstring
  coverage.
- Moving the project, or changing its roles, trusted publishers or other
  settings, on pypi.org, and changing GitHub settings such as the `pypi`
  environment.
- Publishing a release. Whether the next release uploads to the moved project
  shows only when it is published after this work merges.
- Running the docs site's code snippets, which nothing executes today.

## Work

### 1. A notebook that walks through every step

**Intent:** Users see in one place how to run each pydelity step from Python,
what each one produces and which other options it takes, and how to run several
steps or every step with one call.

**Done when:**

- `AC-001`: `examples/` holds one Jupyter notebook with a section for each step
  in pipeline order (the survey, page extraction, page-break verification,
  assembly, translation, the domain schema and projection), each running that
  step through pydelity's Python API and displaying what the step produced.
- `AC-002`: Before its first cell that calls a model, the notebook says what to
  install and how to set the API key in its environment variable, points at a
  public-domain PDF that is in the repository, says how to use another PDF
  instead, and shows what the run is estimated to cost.
- `AC-003`: Run top to bottom against the stand-in provider, the committed
  notebook finishes every cell without an error, unchanged apart from the
  environment variables that point it at the stand-in.
- `AC-004`: The committed notebook holds no cell outputs and no execution
  counts.
- `AC-005`: The notebook holds no API key, token or other secret, and none of
  its text carries a development-process reference.
- `AC-025`: Each step's section in the notebook holds a part that stays
  collapsed until the reader expands it and shows that step's other main
  options: the settings a user would most often change for that step, such as
  its model, effort, instructions and verifier; settings particular to it, such
  as the pages page extraction reads or a schema of your own for the domain
  schema; and the step's retries, concurrency, timeouts and output tokens, where
  the step has them. Each option is shown with what it does and how to pass it
  to the step's function, and these examples are shown, not run.
- `AC-017`: The notebook shows, in a cell that runs, one call that runs several
  steps and stops after a chosen step, with the survey through assembly as its
  example. It displays what that call produced and says how to stop after a
  different step.
- `AC-018`: The notebook shows, in a cell that runs, one call that runs every
  step the walkthrough runs, from the survey through translation to projection,
  without pausing and without a max cost or any other limit on spending, and
  displays what that call produced.

**Depends on:** None.

### 2. The examples stay runnable

**Intent:** A later API change that breaks the notebook, an option it shows or
the script fails CI instead of reaching users.

**Done when:**

- `AC-006`: `just test`, and so CI's "Lint and test" check, runs the committed
  notebook top to bottom against the stand-in provider, sends no request to a
  real provider, and fails when any cell raises an error.
- `AC-007`: The packages needed to run the notebook are exact pins in the `dev`
  dependency group only, and pydelity's runtime dependencies are unchanged.
- `AC-019`: `just test`, and so CI's "Lint and test" check, fails when pydelity
  no longer accepts an option that one of the notebook's option sections shows,
  with the value it shows there.
- `AC-020`: `just test`, and so CI's "Lint and test" check, runs the committed
  script against the stand-in provider, sends no request to a real provider, and
  fails when the script fails.

**Depends on:** 1 and 7.

### 3. Publishing from the IDinsight organization

**Intent:** After the user moves the project into the IDinsight organization on
PyPI, releases keep publishing, and the release docs tell an owner how the
publishing setup works there and what to check after the move.

**Done when:**

- `AC-008`: `docs/src/content/docs/contributing/releases.md` says that the
  `pydelity` project on PyPI belongs to the IDinsight organization, linking
  <https://pypi.org/org/IDinsight/>, and its Trusted Publishing instructions
  describe adding the publisher with the project in that organization.
- `AC-009`: `releases.md` tells an owner what to check on pypi.org after the
  project moves into the organization, including that the trusted publisher with
  owner `IDinsight`, repository `pydelity`, workflow `release.yml` and
  environment `pypi` is still listed, and what to do if it is not.
- `AC-010`: Every claim the docs make about PyPI organization roles, or about
  what moving a project into an organization changes, is backed by PyPI's
  documentation or the user's confirmation; nothing either leaves unsettled is
  stated as fact.
- `AC-011`: Every statement in the repository about who owns or publishes the
  PyPI project, in `release.yml`, `releases.md`, the package metadata and the
  README, agrees with the project belonging to the IDinsight organization and
  names no individual account, and the trusted-publisher values in `releases.md`
  match `release.yml`'s file name, its environment and the GitHub repository.

**Depends on:** None.

### 4. Docs lead to the notebook and the script

**Intent:** The README and the docs describe `examples/` as holding config files
only. Users reading about the Python API should find the notebook and the
script.

**Done when:**

- `AC-012`: Every place in the README and the docs site that describes
  `examples/` lists the notebook as well as the config files, and the README's
  Python section and the docs' Python guide link to the notebook.
- `AC-021`: Every place in the README and the docs site that describes
  `examples/` lists the script as well, and the README's Python section and the
  docs' Python guide link to it.

**Depends on:** 1 and 7.

### 5. The repository's checks pass

**Intent:** The new notebook and script, their checks and the release changes
leave the repository's checks and CI passing.

**Done when:**

- `AC-013`: With this work's changes to code, tests, workflows and
  configuration, every git hook (`uv run prek run --all-files`), `just lint`,
  `just test`, `just build` and the wheel smoke test
  (`scripts/smoke_installed_wheel.py`) pass.
- `AC-014`: With this work's changes to the README and the docs site, every git
  hook, `just lint` and `just docs-build` with its link check pass.

**Depends on:** 1, 2, 3, 4, 7 and 8.

### 6. A live run by the user

**Intent:** The stand-in replays saved answers for one PDF. A run with a live
model on real PDFs shows the notebook and the script work as users will run
them. The user runs them, since it costs money, once the implementation review
has found the code and tests sound, and the final-deliverable review verifies
the records of those runs. A cell or a step of the script that fails in these
runs is a defect for its owner; after the fix passes implementation review
again, the user runs the notebook and the script again.

**Done when:**

- `AC-015`: The user runs the notebook as committed top to bottom with a live
  model on real PDFs of their choosing, changing only the PDF it points at and
  the environment, and every cell finishes without an error and shows that
  step's output. A record of the run, naming the PDFs, the provider and model,
  and each run's outcome and cost, is kept where the final-deliverable review
  can assess it, and the run's outputs are not committed.
- `AC-027`: The user runs the script as committed from the command line with a
  live model on real PDFs of their choosing, changing only the PDF it runs on
  and the environment, with no results saved from an earlier run of those PDFs,
  so every step sends its requests to the live model. It finishes without an
  error and prints each step's output. A record of the run, naming the PDFs, the
  provider and model, and each run's outcome and cost, is kept where the
  final-deliverable review can assess it, and the run's outputs are not
  committed.

**Depends on:** 1, 2 and 7, and an implementation review that has found the code
and tests sound.

### 7. A command-line script that does what the notebook does

**Intent:** Users who work outside Jupyter can run the same walkthrough from the
command line.

**Done when:**

- `AC-022`: `examples/` holds a Python script that a user runs from the command
  line in an environment where pydelity is installed. It makes the same pydelity
  calls as the notebook's code cells, in the same order and with the same
  settings, and prints what each of them produced, the cost estimate included,
  and what the run cost. It runs on the notebook's public-domain PDF unless told
  to use another, so running it on another PDF needs no edit to the script, and
  it says how to run it, which API key to set and how to use another PDF.
- `AC-023`: Run against the stand-in provider, the committed script finishes
  without an error and prints each step's output, unchanged apart from the
  environment variables that point it at the stand-in.
- `AC-024`: The script holds no API key, token or other secret, and none of its
  text carries a development-process reference.
- `AC-026`: The script opens with a module docstring that points to the notebook
  for the explanations and each step's options.

**Depends on:** 1.

### 8. `just lint` covers the examples

**Intent:** The script is held to every check the rest of the Python code gets,
and the notebook to the same lint and format checks, so style drift in either
and type errors in the script, including those a later API change causes, fail
CI instead of reaching users.

**Done when:**

- `AC-028`: `just lint`, and so CI's "Lint and test" check, runs on every
  committed Python file in `examples/`, the script included, each Python check
  it runs on `scripts/`, `src/` and `tests/`: the lint rules with their fixes,
  formatting, type checks and docstring coverage. On the committed files it
  reports no problem and changes nothing.
- `AC-030`: `just lint`, and so CI's "Lint and test" check, runs on the code
  cells of the notebook in `examples/` the lint rules with their fixes and the
  formatting it runs on the Python in `scripts/`, `src/` and `tests/`. On the
  committed notebook it reports no problem and changes nothing.

**Depends on:** 1 and 7.

## Retired Acceptance Identifiers

- `AC-016`: Retired because each step's option section now also shows its
  retries, concurrency, timeouts and output tokens; replaced by `AC-025`.
- `AC-029`: Retired because the notebook is no longer type-checked; replaced by
  `AC-030`.

## Assumptions

- The user moves the project into the organization around the time this work
  merges, so describing the project as part of the organization is accurate once
  it ships.
- PyPI identifies a trusted publisher by repository owner, repository name,
  workflow file and environment, and moving the project changes none of them, so
  `release.yml` may need no change. Whether the project's existing trusted
  publisher and collaborators carry over is not established; the user can
  confirm it on pypi.org.
- The stand-in has saved model answers for one PDF today,
  `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf`.
