<!-- STANDARDS
Artifact: SCOPE
Cycle: add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb
-->

# A notebook walkthrough and publishing from the IDinsight PyPI organization

## Goal

Give users one runnable Jupyter notebook in `examples/` that walks through every
pydelity step from Python, so they can see how to use pydelity from start to
finish. pydelity keeps no backwards compatibility, so the API changes between
releases; `just test` and CI run the notebook so a change that breaks it fails
the build instead of reaching users. Once the implementation review has passed
the code and tests, the user also runs it with a live model on real PDFs, and
the final review verifies that run.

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
- `just test` and CI run the notebook against the stand-in provider in
  `tests/fixtures/mock_providers.py`, so no test run calls a paid provider (the
  user's choice).
- Only the user runs the notebook with a live model, on real PDFs they choose;
  no workflow role calls a paid provider. The user runs it only after Developer
  and Tester have finished and the implementation review has found the code and
  tests sound, and the final-deliverable review verifies the run (the user's
  choice).
- In Jupyter, pydelity's async functions work with top-level `await`, and the
  sync functions raise `RuntimeError` because an event loop is running.
- API keys come only from `ANTHROPIC_API_KEY` and `OPENAI_API_KEY`. Docs show a
  key as `[API_KEY]`.
- Shipped files, the notebook included, are plain American English and carry no
  development-process references: no step numbers such as "step 1", no cycle,
  `AC-` or `DEV-` IDs and no decision dates.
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
- Adding the notebook to the installed package.
- Showing every setting, the verifiers, the command line or the config files in
  the notebook; the docs and `examples/config.*` already cover them.
- Moving the project, or changing its roles, trusted publishers or other
  settings, on pypi.org, and changing GitHub settings such as the `pypi`
  environment.
- Publishing a release. Whether the next release uploads to the moved project
  shows only when it is published after this work merges.
- Running the docs site's code snippets, which nothing executes today.

## Work

### 1. A notebook that walks through every step

**Intent:** Users see in one place how to run each pydelity step from Python and
what each one produces.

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

**Depends on:** None.

### 2. The notebook stays runnable

**Intent:** A later API change that breaks the notebook fails CI instead of
reaching users.

**Done when:**

- `AC-006`: `just test`, and so CI's "Lint and test" check, runs the committed
  notebook top to bottom against the stand-in provider, sends no request to a
  real provider, and fails when any cell raises an error.
- `AC-007`: The packages needed to run the notebook are exact pins in the `dev`
  dependency group only, and pydelity's runtime dependencies are unchanged.

**Depends on:** 1.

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

### 4. Docs lead to the notebook

**Intent:** The README and the docs describe `examples/` as holding config files
only. Users reading about the Python API should find the notebook.

**Done when:**

- `AC-012`: Every place in the README and the docs site that describes
  `examples/` lists the notebook as well as the config files, and the README's
  Python section and the docs' Python guide link to the notebook.

**Depends on:** 1.

### 5. The repository's checks pass

**Intent:** The new notebook, its check and the release changes leave the
repository's checks and CI passing.

**Done when:**

- `AC-013`: With this work's changes to code, tests, workflows and
  configuration, every git hook (`uv run prek run --all-files`), `just lint`,
  `just test`, `just build` and the wheel smoke test
  (`scripts/smoke_installed_wheel.py`) pass.
- `AC-014`: With this work's changes to the README and the docs site, every git
  hook, `just lint` and `just docs-build` with its link check pass.

**Depends on:** 1, 2, 3 and 4.

### 6. A live run by the user

**Intent:** The stand-in replays saved answers for one PDF. A run with a live
model on real PDFs shows the walkthrough works as users will run it. The user
runs it, since it costs money, once the implementation review has found the code
and tests sound, and the final-deliverable review verifies the record of that
run. A cell that fails in this run is a defect for its owner; after the fix
passes implementation review again, the user runs the notebook again.

**Done when:**

- `AC-015`: The user runs the notebook as committed top to bottom with a live
  model on real PDFs of their choosing, changing only the PDF it points at and
  the environment, and every cell finishes without an error and shows that
  step's output. A record of the run, naming the PDFs, the provider and model,
  and each run's outcome and cost, is kept where the final-deliverable review
  can assess it, and the run's outputs are not committed.

**Depends on:** 1 and 2, and an implementation review that has found the code
and tests sound.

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
