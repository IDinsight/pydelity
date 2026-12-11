<!-- STANDARDS
Artifact: REVIEW
Cycle: add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb`
`ReviewKind`: `FINAL_DELIVERABLE` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, policy `FULL_DELIVERABLE`, project mode `BROWNFIELD`.
  Entered on a `FORWARD` handoff from `DOCUMENTING`. Recovery and outstanding
  obligations inactive, `BlockedOn` `NONE`, `PendingVerificationCadence` and
  `BaselineReconciliation` `NONE`.
- Contract, SHA-256: scope
  `.standards/docs/scope/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  `f5298820…f59b`; design
  `.standards/docs/specs/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  `7964a250…4e23` (decisions 1 to 14); context `.standards/CONTEXT.md`
  `55a584d8…1851`. Current IDs: `AC-001` to `AC-015`, `AC-017` to `AC-028` and
  `AC-030`. Retired `AC-016` and `AC-029` are history only.
- Owner records, SHA-256: plan
  `.standards/docs/development/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  `66459e40…291f` (`COMPLETE`); verification report
  `.standards/docs/verification/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  `ce484165…f036` (`COMPLETE`, `FULL`); implementation review
  `.standards/docs/reviews/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb/implementation.md`
  `009ec4be…e720` (`COMPLETE`, no findings); documentation record
  `.standards/docs/documentation/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
  `e2efef1c…2e06` (`COMPLETE`). Each matches the identities the later records
  cite.
- Range: `main` (merge base `79d09b1`) to `tz6/examples` at `648f757`, clean
  tree apart from this report. Project files, SHA-256:
  `examples/walkthrough.ipynb` `0f323743…8578`, `examples/walkthrough.py`
  `d8d43402…22bb`, `tests/examples/test_walkthrough.py` `04be4741…608e`,
  `justfile` `4ecf53a2…939a`, `.pre-commit-config.yaml` `5a8f9c24…20ba`,
  `pyproject.toml` `b83494a2…85bc`, `uv.lock` `500bf4bf…23bd`, `.gitignore`
  `e8843ab0…f801`, `.github/workflows/release.yml` `c397d28f…d312` (unchanged
  against `main`), `README.md` `73a93612…ebf0`,
  `docs/src/content/docs/guides/python.md` `d2d55f1e…c90c`,
  `guides/configuration.md` `fcbe37b4…402a`, `contributing/releases.md`
  `0e1b0a30…f9c7`, `contributing/development.md` `50e7d93f…0907`, `faq.md`
  `a0fd0155…78a4`. The docs and examples hashes equal the documentation
  record's. Its shortened endings for `releases.md` and `faq.md` are mistyped,
  but the leading digits match, so the content is the same.
- Changes since the implementation review (`e0911b2` to `648f757`, outside
  `.standards/`): the six Markdown files above and one prose line each in the
  notebook (cell 1) and the script's docstring ("Python 3.13 or later" to "3.13
  or 3.14"). No code cell, function, test, configuration or workflow changed, so
  the review's code conclusions still apply; the reruns below confirm them on
  the current content.
- Live-run evidence: the git-ignored output folders
  `examples/pydelity-output/irs_form_1040a_1965_scan/` and
  `pydelity-output/caps_english_hl_pages_28_35/`, read for `cost.jsonl`,
  `run.json` and file times only, not the PDFs' content.
- PyPI's documentation, read 2026-12-11 by a fetch agent from this session
  (public pages, no user data sent): `organization-accounts/`,
  `roles-entities/`, `org-acc-faq/`, `actions/org-actions/`,
  `trusted-publishers/adding-a-publisher/`, `using-a-publisher/`.
- Environment: macOS arm64, `.venv` Python 3.13 from `uv.lock`, pydelity 0.7.0.
- Project references loaded: `NONE` (no `.standards/project-references/`).
- User style `tony` (backwards compatibility): the changed docs and files add no
  compatibility notes, aliases or fallbacks, and the contract asks for none.
- Session: this chat was opened with the Reviewer invocation and holds no
  scoping, design, context, implementation, test or documentation authoring
  history. The client gives no metadata to certify that. This review ran on
  Claude Opus 5.5; the records do not say which models produced the work, so
  whether a different model reviewed it is unknown.

## Contract and Evidence Assessment

| Obligation / criterion                           | Assessed evidence                                                                                                          | Current disposition                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| ------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `AC-001`, `AC-017`, `AC-018`, `AC-025`           | Cell outline of the current notebook; Tester S2 to S4; implementation review; Reviewer rerun                               | Supported. 37 cells: one section per step in pipeline order, each with its async call and a `<details>` options part, then the two `arun` sections and the cost. Only cell 1's prose changed since the review that assessed them.                                                                                                                                                                                                                                                                |
| `AC-002`                                         | Cells 0 to 9; `.standards/docs/documentation/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md#DOC-001` | Supported. Install, key as `[API_KEY]`, the committed PDF and how to change `PDF`, then `aestimate`. "Python 3.13 or 3.14" now matches the README and the install guide.                                                                                                                                                                                                                                                                                                                         |
| `AC-003`, `AC-004`, `AC-006`                     | Tester S1 and S3; Reviewer `pytest tests/examples` and `just test`                                                         | Supported on the current notebook: the kernel run and the committed-file check passed.                                                                                                                                                                                                                                                                                                                                                                                                           |
| `AC-005`, `AC-024`                               | `detect-secrets` and `detect-private-key` in Reviewer `prek`; Reviewer scan of the diff                                    | Supported. Both hooks passed; no key, process reference or British spelling in the added lines of `README.md`, `docs/` or `examples/`.                                                                                                                                                                                                                                                                                                                                                           |
| `AC-007`                                         | `pyproject.toml` and `uv.lock` unchanged since the implementation review                                                   | Supported; the review's evidence still applies.                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `AC-008`                                         | `releases.md` **The PyPI project** and **PyPI Trusted Publishing**                                                         | Supported. It says the project belongs to the IDinsight organization, links `https://pypi.org/org/IDinsight/`, and gives the path Your projects → Manage → Publishing for adding the publisher.                                                                                                                                                                                                                                                                                                  |
| `AC-009`                                         | `releases.md` **After moving the project into the organization**                                                           | Supported. Item 1 names owner `IDinsight`, repository `pydelity`, workflow `release.yml`, environment `pypi`, and says to add it again if missing. Item 2 covers the collaborators.                                                                                                                                                                                                                                                                                                              |
| `AC-010`                                         | Each claim against PyPI's pages (fetch agent)                                                                              | Supported. Organization owners manage projects; teams and users can be project collaborators; Maintainer uploads releases; project Owner manages the project and collaborators (`roles-entities/`). The navigation path, the owner field as the repository owner, and the environment as optional but strongly recommended (`adding-a-publisher/`). None of the six pages says what a move does to publishers or collaborators, which is what the doc says. Nothing unsettled is stated as fact. |
| `AC-011`                                         | `release.yml`, `pyproject.toml`, `README.md`, `releases.md`; `git remote -v`                                               | Supported. `release.yml` names no account; `authors` and `maintainers` are `IDinsight DSEM`; the README says nothing about who publishes; `releases.md` names no person. Its table equals `release.yml`, the `pypi` environment and `IDinsight/pydelity`.                                                                                                                                                                                                                                        |
| `AC-012`, `AC-021`                               | `grep` for `examples` over `README.md` and `docs/src/content/docs`                                                         | Supported. The two places that describe `examples/` (README **Settings**, `configuration.md`) list the notebook and the script beside the config files. The README's "From Python" part (under **Run it**) and `python.md` **Walk through every step** link both. Each statement there matches the files: the two-page 1965 form (`run.json` `page_count` 2), the `PDF` variable, the optional argument, `ANTHROPIC_API_KEY`.                                                                    |
| `AC-013`                                         | Reviewer `prek`, `just lint`, `just test`, `just build`, smoke test                                                        | Supported on macOS, Python 3.13. Linux and Python 3.14 run in CI only.                                                                                                                                                                                                                                                                                                                                                                                                                           |
| `AC-014`                                         | Reviewer `prek`, `just lint`, `just docs-build`                                                                            | Supported. All exit 0; the link check covered 44 pages, the new `#walk-through-every-step` fragments included. External links not checked (see Limitations).                                                                                                                                                                                                                                                                                                                                     |
| `AC-015`                                         | Documentation record **Live Runs**; `examples/pydelity-output/irs_form_1040a_1965_scan/`                                   | Supported. See below the table.                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `AC-019`, `AC-020`, `AC-022`, `AC-023`, `AC-026` | Tester S4 to S7; script docstring; Reviewer rerun                                                                          | Supported on the current files: the options, parity and script-run tests passed. The docstring still points to `walkthrough.ipynb` and says how to run the script, which key to set and how to use another PDF.                                                                                                                                                                                                                                                                                  |
| `AC-027`                                         | Documentation record **Live Runs**; `pydelity-output/caps_english_hl_pages_28_35/`                                         | Supported. See below the table.                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `AC-028`, `AC-030`                               | Reviewer `just lint` and `prek`                                                                                            | Supported. Ruff passed with 152 files left unchanged, ty passed, interrogate 100%, and no tracked file changed.                                                                                                                                                                                                                                                                                                                                                                                  |

**`AC-015`, the notebook run.** The record names the PDF
(`irs_form_1040a_1965_scan.pdf`, a repository fixture), the provider and model
and the cost per step. The output folder agrees. `cost.jsonl` holds 10 lines,
all `anthropic` `claude-opus-5-5`, from 16:42:00Z to 16:50:15Z, with every step
present and a total of $1.05907. That matches the record's figures, and no line
predates this run, so it started with no saved results. `run.json`, written by
the every-step `arun` cell at 16:50:20Z, has status `completed`, no error, all
seven steps `reused`, `translate_to` `fr`, `pause` false and no `max_cost`, as
`SETTINGS` sets. The cells after translation have no saved output, because the
user closed the notebook before saving. Their success rests on the user's
statement that every cell ran without an issue, backed by the files they wrote.
The run copy was restored and the committed notebook equals the reviewed hash,
so no output was committed.

**`AC-027`, the script run.** The record names the PDF
(`caps_english_hl_pages_28_35.pdf`, an 8-page repository fixture), run from the
repository root as `uv run python examples/walkthrough.py <PDF>`. `cost.jsonl`
holds 27 lines, all `anthropic` `claude-opus-5-5`, from 16:53:55Z to 16:59:30Z,
with requests for all seven steps and a total of $3.553432, matching the record.
So every step sent its requests to the live model, with no saved results. Its
`run.json` has status `completed` and no error. The printed output was not
shared; the user's statement and the files support the outcome. Both output
folders match `.gitignore`'s `pydelity-output/`, and `git ls-files` lists none
of their files.

**One PDF per run.** `AC-015` and `AC-027` say "real PDFs of their choosing" but
also "changing only the PDF it points at" and "the PDF it runs on", so each run
uses one PDF. The user chose a different real PDF for each run. This meets the
conditions as worded.

Tester's formal evidence for the supported rows stands. Documenter's checks were
read as claims and rerun here. Reviewer runs are diagnostics.

## Checks and Results

All from the repository root on `tz6/examples` at `648f757`, tree clean apart
from this report, 2026-12-11.

- `node .standards/bin/check.mjs` at the start: passed.
- `shasum -a 256` of the contract, records and project files: equal to the
  identities above.
- `.venv/bin/python -m pytest tests/examples -p no:cacheprovider -q`
  (sandboxed): 7 passed.
- Outside the agent sandbox, which blocks `~/.cache/uv` (`uv run` inside it
  failed with `Operation not permitted`):
  - `uv run --locked just lint`: exit 0. Prettier and markdownlint passed, Ruff
    all passed and 152 files left unchanged, ty passed, interrogate 100%, zizmor
    no findings.
  - `uv run --locked prek run --all-files`: exit 0, all 18 hooks passed,
    `detect-secrets` and `detect-private-key` included.
  - `uv run --locked just docs-build`: exit 0; "Checked local links and
    fragments in 44 HTML pages".
  - `uv run --locked just test`: exit 0; 557 passed (seed 2187520889), 84
    doctests passed and 1 skipped, coverage 95%.
  - `uv run --locked just build`: exit 0; `twine check` passed for the wheel and
    sdist, so the changed README still renders as the package description.
  - `.venv/bin/python scripts/smoke_installed_wheel.py`: exit 0, 13 of 13.
  - `git status --short` after each: only this report. `coverage_badge.svg`
    unchanged.
- Live-run folders: a Python read of each `cost.jsonl` (lines, step, provider,
  model, `cost_usd`, `timestamp`) and `run.json` (status, error, steps,
  settings, `pdf.page_count`, cost). Figures as in the table notes.
- `git diff main HEAD -- README.md docs examples`, added lines searched for
  `AC-`, `DEV-`, `DOC-`, `cycle`, `standards`, numbered steps, key patterns and
  British spellings: no match.
- Not run: Linux and Python 3.14 (CI only); external links (GitHub
  `blob/main/examples/...`, `pypi.org`) and how GitHub and the docs site render
  the new text, since the files reach `main` only at merge.
- Reused: the implementation review's code conclusions and Tester's controlled
  failures, since no code cell, function, test or configuration changed after
  them.

## Findings

**No material findings.**

## Questions, Limitations, and Later Dependencies

- Live-run output not fully shared: the notebook's saved copy stops at the
  translation cell, and the script's printed output was not shared. Not
  material: the user ran both and confirmed each finished without an issue, as
  the scope asks, and the ledgers and `run.json` files show every model-calling
  step and the every-step `arun` call completing. The cells with no file trace
  (the first `arun` and the closing cost) read saved results and send nothing,
  and the same cells ran in Tester's kernel run and this review's rerun.
- External links not checked: the GitHub links to `examples/` on `main` resolve
  only after the branch merges, and the design leaves that choice to Documenter.
  `python.md` tells readers that `main` can be ahead of a release. The PyPI URLs
  come from the request and `release.yml`, and the PyPI docs pages were read.
- Linux and Python 3.14 not run here. Not material: CI's "Lint and test" runs
  the hooks, `just lint` and `just test` on both before merge, and nothing in
  the change is platform-specific.
- Whether the trusted publisher survives the move is still unknown (context
  **Known Unknowns**). `AC-009` turns it into a check for the owner after the
  move, which is what the scope asks for.
- Later dependencies: `NONE`. The implementation review's dependencies (`AC-008`
  to `AC-012`, `AC-014`, `AC-021` on Documenter; `AC-015`, `AC-027` on the
  user's runs) are resolved by the evidence above.
- No blocking user question.

## Progress and Conclusion

- Every current AC has a supported disposition on the current content. Retired
  `AC-016` and `AC-029` are history only. The implementation review's
  conclusions still hold, and the docs, the live-run records and the repository
  checks are consistent with the scope, the design and each other.
- The final-deliverable review gate passes. No finding, gap or open dependency
  remains.
- Plain summary: the notebook, the script, their tests, the lint coverage and
  the docs do what was asked, and the user's live runs are recorded and match
  their output files. Next is synchronization, a final check that these records
  still match the work, before the user decides on sign-off. This does not
  finish the cycle.
