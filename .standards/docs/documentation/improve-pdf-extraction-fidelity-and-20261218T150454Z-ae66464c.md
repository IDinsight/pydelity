<!-- STANDARDS
Artifact: DOCUMENTATION
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Documentation Record

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c`
`Status`: `COMPLETE` `Collaboration`: `AUTONOMOUS` `Target`: `ACTIVE_CHANGE`
`Target Detail`: `active cycle, AC-035` `User Style`: `tony`

## Assessed Inputs and Boundary

- **Contract.** `STANDARD`, `FULL_DELIVERABLE`, AC-001 through AC-035, no
  retired IDs. Recovery inactive, no outstanding obligations. SHA-256 prefixes
  of the records read:
  - Scope `3b46a2b06efc5746`, spec `aa5ba83f3892c6d4`, plan `e306b016bd4493b3`,
    verification `ffa13973077cff6e`, implementation review `b643dbb3fde4fa44`
    (**Limits at `42996ec`** and the earlier limits it retains, back to
    `3bf3db2`).
- **Supporting private evidence, read only.**
  `pydelity-output/comparison-42996ec.md` `dcbaa86db67e0b88` and
  `pydelity-output/imnci-variance-42996ec.md` `78805de94cf0d7ff`. They support
  the statements about run-to-run variation, the reach of survey decisions, and
  gaps that coverage can't see. No content of either report or of a private PDF
  is in the documentation.
- **Range.** Behavior is `42996ec`, the reviewed implementation. HEAD is
  `10f10ac`, which adds the review record. The tree was clean at entry. Every
  change below is uncommitted work of this role.
- **Behavior sources.** `src/pydelity`, `scripts/generate_reference_docs.py`,
  `scripts/smoke_installed_wheel.py`, `examples/`, `tests/fixtures/`,
  `docs/astro.config.mjs`, `justfile`, `.github/workflows/ci.yml`.
- **Editing boundary.** Guides, README, example prose and comments, and source
  docstrings. Reference pages only through `just docs-reference` and Prettier.
  No behavior, test, configuration, tooling or directive changed. No new page,
  since a page needs an entry in `docs/astro.config.mjs`.
- **Styles.** Universal, `tony`, Python. Project references `NONE`.
- **Saved outcome**, SHA-256 prefixes:
  - `README.md` `dfec99f4c41b169d`
  - `docs/src/content/docs/faq.md` `337cdceb1e11b46e`
  - `docs/src/content/docs/guides/assembly.md` `e906d931c85b552b`
  - `docs/src/content/docs/guides/command-line.md` `70c68a085299903e`
  - `docs/src/content/docs/guides/configuration.md` `52cc11cd63be2b34`
  - `docs/src/content/docs/guides/costs.md` `5f77eb7f1e9b068c`
  - `docs/src/content/docs/guides/domain-schema.md` `3b66c05633f5c068`
  - `docs/src/content/docs/guides/models-and-providers.md` `f38f5a7ec67024b0`
  - `docs/src/content/docs/guides/outputs.md` `2d88da36d34c77d2`
  - `docs/src/content/docs/guides/page-breaks.md` `a7aa55faee3cbd37`
  - `docs/src/content/docs/guides/page-extraction.md` `bf59f54d04c6b532`
  - `docs/src/content/docs/guides/projection.md` `a1b57dfa4f45eccb`
  - `docs/src/content/docs/guides/python.md` `5cf49e9785d97f8c`
  - `docs/src/content/docs/guides/reruns.md` `3b316103437105a7`
  - `docs/src/content/docs/guides/translation.md` `8d7c587a4ae759e5`
  - `docs/src/content/docs/guides/verifiers.md` `ab68542600fecade`
  - `docs/src/content/docs/index.md` `9e44ce75dd2c4108`
  - `docs/src/content/docs/reference/domain-coverage-json.md` `0bfba1d16e9fe633`
  - `docs/src/content/docs/reference/extraction-checks.md` `d143c957e9e5387e`
  - `docs/src/content/docs/reference/page-json.md` `25ecb3193e3643c0`
  - `docs/src/content/docs/reference/python-api.md` `c4a1d5dbd1bcab41`
  - `docs/src/content/docs/start/first-survey.md` `1256ca3fa2309e45`
  - `docs/src/content/docs/start/install.md` `42ec38fa652eab86`
  - `examples/config.yaml` `9f560280d328dc85`
  - `examples/walkthrough.ipynb` `306b7b74375655da`
  - `src/pydelity/api.py` `f8ecf15432280e7c`
  - `src/pydelity/extracting/validators.py` `0199f4d10fa3cbd3`
  - `src/pydelity/pipeline/schemas.py` `da89f02584888c19`
  - `src/pydelity/projecting/schemas.py` `1614a8f1d29135aa`
  - `src/pydelity/report/html.py` `80ac4bd8f1198573`

## Documentation Work and Evidence

Audience is a person who runs pydelity from the command line, a config file or
Python, and a developer who reads its output files. All rows are saved and
inspected.

### AC-035

| Need                                                                                      | Where                                                                                       | Evidence                                                                                                                          |
| ----------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| Clean install                                                                             | `start/install.md`, README                                                                  | Wheel built and installed in a fresh environment, 19 of 19 stand-in checks. Made before the docstring edits, which change no code |
| First run through all steps                                                               | `start/first-survey.md`, `index.md`                                                         | Stand-in walk W                                                                                                                   |
| CLI options, output, exit codes                                                           | `guides/command-line.md`                                                                    | W, and settings errors S                                                                                                          |
| JSON and YAML configuration                                                               | `guides/configuration.md`, `examples/config.*`                                              | Both files load, agree and match the defaults. S                                                                                  |
| Async and sync Python, errors, `load`                                                     | `guides/python.md`, README                                                                  | 39 Python blocks compile with real names and keywords. Load, coverage and estimate blocks run on W                                |
| Recovery off by default, permission, second image, storage, later providers, reading back | `guides/page-extraction.md` **Covered and concealed content**, linked from every entry page | Source of the permission checks and notices, four permission tests, S. No supplement was made                                     |
| Original PDF sent with recovery off, no redaction or cleaning                             | The same section, `models-and-providers.md`, `assembly.md`, `domain-schema.md`, FAQ, README | Request construction in source, notice text in W                                                                                  |
| Field types, hints, headings, unplaced boxes                                              | `guides/page-extraction.md`, `assembly.md`                                                  | Checks and prompts in source                                                                                                      |
| Citations, support, partial quotes, states, marks, conflicts, gaps, `2.500` (O-4)         | `guides/projection.md`                                                                      | Offline experiments for each row of the example table                                                                             |
| Estimates, conditional counts, cache assumptions, unknown costs, limits                   | `guides/costs.md`, `verifiers.md`                                                           | Offline estimates on the public 1965 1040A. The line that called a conditional count a maximum is gone                            |
| Interruptions, repeated charges, resume, refresh (O-2, O-9, O-12, O-13)                   | `guides/reruns.md`                                                                          | Source, W, and an edited answer file in each of the four answer folders, which stopped the run with nothing sent                  |
| Overwrite risk to an edited schema                                                        | `domain-schema.md`, `reruns.md`, `python.md`                                                | Source and error texts                                                                                                            |
| Column alignment within a joined row (Q-1), fields inside table cells (O-14)              | `assembly.md`, `page-extraction.md`                                                         | Source                                                                                                                            |
| Reference, with O-10                                                                      | 21 generated pages                                                                          | `just docs-reference`. No `ForwardRef` left. Field descriptions added for `domain_coverage.json`                                  |

### Requested explanations

| Point                                               | Main place                                           | Repeated briefly in                                                  |
| --------------------------------------------------- | ---------------------------------------------------- | -------------------------------------------------------------------- |
| Models decide, code prepares, keeps and checks      | `guides/outputs.md` **How far to trust the results** | README, `index.md`, FAQ                                              |
| Runs can differ, and the survey reaches every step  | `outputs.md` **Two runs can differ**                 | README, `index.md`, FAQ, `first-survey.md`, `reruns.md`, walkthrough |
| Measurements are hints, a verifier is a second look | `outputs.md`, `verifiers.md`                         | `index.md`, FAQ                                                      |
| No gaps is not proof of a complete extraction       | `projection.md` **The coverage report**              | `outputs.md`, `index.md`, FAQ, walkthrough, reference                |
| Compare the PDF, text, citations and issues         | `outputs.md` **Check the results against the PDF**   | README, `index.md`, FAQ, `first-survey.md`                           |

### Other acceptance conditions

Their acceptance evidence stays with Tester and Reviewer. This table says only
where a user reads about each one, or why no documentation is needed.

| Condition                      | Documentation                                                                                                                                                                |
| ------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AC-001, AC-002                 | None. They concern how the design was compared and justified.                                                                                                                |
| AC-003                         | `page-extraction.md` **Allow recovery for one PDF**, `configuration.md`, `command-line.md`, `python.md`.                                                                     |
| AC-004                         | The notice is described in `page-extraction.md`, `command-line.md` and `first-survey.md`.                                                                                    |
| AC-005                         | `page-extraction.md`, separate results folder and what recovery off still sends.                                                                                             |
| AC-006, AC-007                 | `page-extraction.md` **What recovery does**, with when no second image can be made. The private examples in the conditions are not published.                                |
| AC-008, AC-009                 | `verifiers.md` and `page-extraction.md`, marked page copies, and **Boxes that can't be placed**.                                                                             |
| AC-010, AC-011                 | `page-extraction.md` on a table's `readings`, `projection.md` on the `reading` form.                                                                                         |
| AC-012, AC-013                 | `assembly.md` on a cell's figures and `unresolved_figures`, `projection.md` on `figure_link`.                                                                                |
| AC-014, AC-015                 | `domain-schema.md` on what the model is sent, `assembly.md` on headings left out, containers and `container_ancestry`.                                                       |
| AC-016                         | `page-extraction.md` on field types, `domain-schema.md` on the evidence sent.                                                                                                |
| AC-017                         | `domain-schema.md` on proposed, edited and supplied schemas, `projection.md` on its checks.                                                                                  |
| AC-018, AC-019, AC-020, AC-021 | `projection.md` **The coverage report**, `outputs.md`, the coverage reference.                                                                                               |
| AC-022                         | None beyond `start/install.md`. The package installs its own dependencies.                                                                                                   |
| AC-023                         | `models-and-providers.md`, one account for all three providers and every step.                                                                                               |
| AC-024, AC-025                 | `costs.md`, prices from the installed package, `accounting`, unknown and missing prices. Both `gpt-6.2-astra`, used in the examples, and `gpt-6.3-astra` have a price there. |
| AC-026                         | None. It is a check against private usage records.                                                                                                                           |
| AC-027                         | `costs.md`, `python.md`, `command-line.md`.                                                                                                                                  |
| AC-028                         | `reruns.md`, `domain-schema.md` on edits.                                                                                                                                    |
| AC-029                         | `models-and-providers.md` on strict and non-strict failures, `verifiers.md` on corrections, `outputs.md` on hints.                                                           |
| AC-030                         | `assembly.md`, `page-breaks.md`, `translation.md`, `projection.md`. The existing accounts of joins, captions, styles and variants were checked and still hold.               |
| AC-031                         | No compatibility or migration note, since none exists. The first run in `first-survey.md` gives only a PDF and a key.                                                        |
| AC-032, AC-033                 | None. They concern test evidence. `start/install.md` keeps the supported platforms.                                                                                          |
| AC-034                         | None. It concerns approved live runs. The guides make no accuracy claim.                                                                                                     |

No change was needed in `contributing/`, `need-help.md` or `AGENTS.md`. The
commands and support routes they describe are unchanged.

## Checks and Applicability

Run on macOS with Python 3.13, provider keys removed from the environment, and
local stand-ins for the providers. Repository root unless noted.

| Check                                                                                                      | Result                                                                    |
| ---------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| `UV_OFFLINE=1 just docs-reference`, then Prettier 3.10.1                                                   | Exit 0, 21 pages. A second run changed nothing                            |
| Prettier `--check` and markdownlint-cli2 0.24.2 on README and the site                                     | Pass, 0 issues                                                            |
| `pnpm run build` and `pnpm run check-links` in `docs/`                                                     | Pass, 44 pages, local links and fragments checked                         |
| `uv run --locked pytest --numprocesses auto`                                                               | 725 passed                                                                |
| `uv run --locked pytest --doctest-modules src`                                                             | 124 passed, 1 skipped                                                     |
| `ruff check`, `ruff format --check`, `ty check`, `interrogate`                                             | Pass, docstrings 100%                                                     |
| `pytest tests/examples`                                                                                    | 7 passed. The notebook has no outputs and its code cells are unchanged    |
| Syntax trees of the five changed source files, docstrings removed                                          | Same as HEAD                                                              |
| JSON schemas of 64 answer and verdict models                                                               | Same as HEAD, so no text sent to a model changed                          |
| All fenced Python, JSON and YAML blocks outside the reference                                              | 39, 15 and 29 parse. Public names and keywords exist                      |
| W: eight CLI runs to a finished translated document, one stand-in provider                                 | Each paused or completed as documented                                    |
| S: invalid settings, both recovery options, another PDF's digest, `--no-recover-obscured` over that digest | Exit codes and text as documented. No folder made before the digest error |
| Six-word runs shared with text in `pydelity-output/`                                                       | Only pydelity's own field names, messages and general wording             |
| `node .standards/bin/check.mjs`, `git diff --check`                                                        | Pass                                                                      |

- `pnpm install --frozen-lockfile`, the first line of `just docs-build`, can't
  run in the sandbox. The packages were already installed from the lock file.
- `just lint-markdown` can't write its log in the sandbox. The same pinned
  Prettier and markdownlint versions ran directly.
- The suite ran after the last source and example edit. Only `guides/reruns.md`
  changed after it, and the site checks ran again.
- Not run: Windows, hosted CI (G-3), links to other sites, live models and the
  recovery of covered content. The stand-ins show what is sent, saved and
  printed. They say nothing about model accuracy, cache hits or bills.

## Discrepancies, Dependencies, and Remaining Work

### DOC-001 — check pages leave out `rechecked`

`Status`: `OPEN` `Owner`: `Developer`

`scripts/generate_reference_docs.py:748,761` holds the opening text of the
generated check pages. It says a kept failure is `model_kept` or
`retries_ran_out`. A failure found while checking a saved answer again is
`rechecked`. The assembly check page also doesn't list `container_ancestry`. The
type would be `IMPLEMENTATION`, since the text is in the generator. AC-035 isn't
affected. The field descriptions of the output files name `rechecked`, and
`models-and-providers.md`, `outputs.md` and `assembly.md` explain both. It is a
small gap under the major-only bar the request sets, so it needs no recovery.

### Limits that don't block

- The command names an unknown top-level setting only as `(settings)`. Python
  names it. `configuration.md` says so.
- The error for an edited answer file doesn't name the file (O-13), and with
  `overwrite` it comes after earlier steps are paid for. `reruns.md` says so.
- Figures in the guides are estimates at the prices in the installed package.
  They change with prices, prompts and models.

## Resume and Conclusion

- No pending edit, blocking question or Documenter-owned obligation.
- The target and the full Documenter gate are complete for the inputs above.
  Normal handoff to `REVIEWING_FINAL`, kind `FINAL_DELIVERABLE`. If a source,
  example or generator file changes, regenerate the reference and repeat the
  checks for the pages that describe it.
