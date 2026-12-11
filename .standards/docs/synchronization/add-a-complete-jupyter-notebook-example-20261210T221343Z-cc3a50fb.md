<!-- STANDARDS
Artifact: SYNCHRONIZATION
Cycle: add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb
-->

# Synchronization Record

`Cycle`: `add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb`
`Status`: `COMPLETE` `User Style`: `NONE`

## Assessed Inputs

- Workflow context: cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`,
  project mode `BROWNFIELD`. Entered on a `FORWARD` handoff from
  `REVIEWING_FINAL`. Recovery and outstanding obligations inactive; `BlockedOn`,
  `PendingVerificationCadence` and `BaselineReconciliation` all `NONE`.
- Contract, SHA-256, each equal to the identities in the final review, the
  documentation record and the implementation review:
  - Scope
    `.standards/docs/scope/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
    `f5298820…f59b`. Current IDs: `AC-001` to `AC-015`, `AC-017` to `AC-028` and
    `AC-030`. Retired `AC-016` and `AC-029` are history only.
  - Design
    `.standards/docs/specs/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
    `7964a250…4e23` (decisions 1 to 14, **Acceptance Coverage**, **Technical
    Acceptance Criteria**).
  - Context `.standards/CONTEXT.md` `55a584d8…1851`, unchanged since `051dcaa`.
    It describes the baseline before this cycle (for example, `examples/`
    holding only the config files); that is the planned change, not stale
    context.
- Owner records, SHA-256, all with matching `Artifact`, `Cycle` and, for the
  reviews, `ReviewKind`:
  - Plan
    `.standards/docs/development/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
    `66459e40…291f`: `COMPLETE`, `AFTER_IMPLEMENTATION`,
    `Current Increment: NONE`, DEV-001 to DEV-006 `DONE`.
  - Verification report
    `.standards/docs/verification/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
    `ce484165…f036`: `COMPLETE`, `REVERIFY`, `FULL`, target `NONE`.
  - Implementation review
    `.standards/docs/reviews/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb/implementation.md`
    `009ec4be…e720`: `COMPLETE`, `IMPLEMENTATION`, no findings.
  - Documentation record
    `.standards/docs/documentation/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md`
    `e2efef1c…2e06`: `COMPLETE`,
    `.standards/docs/documentation/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md#DOC-001`
    `RESOLVED`.
  - Final review
    `.standards/docs/reviews/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb/final-deliverable.md`
    `41b94ed7…8d15`: `COMPLETE`, `FINAL_DELIVERABLE`, no findings.
- Range: `main` (merge base `79d09b1`) to `tz6/examples` at `bc1c050`. Working
  tree clean before this record: no staged, unstaged or untracked file
  (`git status --short` empty). The basis is the branch's merge base with
  `main`, which every owner record also uses.
- Deliverable files, SHA-256, each equal to the final review's identities:
  `examples/walkthrough.ipynb` `0f323743…8578`, `examples/walkthrough.py`
  `d8d43402…22bb`, `tests/examples/test_walkthrough.py` `04be4741…608e`,
  `tests/examples/__init__.py` (empty), `justfile` `4ecf53a2…939a`,
  `.pre-commit-config.yaml` `5a8f9c24…20ba`, `pyproject.toml` `b83494a2…85bc`,
  `uv.lock` `500bf4bf…23bd`, `.gitignore` `e8843ab0…f801`, `README.md`
  `73a93612…ebf0`, `docs/src/content/docs/guides/python.md` `d2d55f1e…c90c`,
  `guides/configuration.md` `fcbe37b4…402a`, `contributing/releases.md`
  `0e1b0a30…f9c7`, `contributing/development.md` `50e7d93f…0907`, `faq.md`
  `a0fd0155…78a4`. `.github/` unchanged against `main` (`release.yml`
  `c397d28f…d312`); no change to `src/` or `tests/fixtures/`.
- Changes between assessments, outside `.standards/`:
  - Implementation review (`e0911b2`) to `208f05a`: the six Markdown files above
    and one prose line each in the notebook (cell 1) and the script's docstring
    ("Python 3.13 or later" to "3.13 or 3.14",
    `.standards/docs/documentation/add-a-complete-jupyter-notebook-example-20261210T221343Z-cc3a50fb.md#DOC-001`).
    No code cell, function, test, configuration or workflow changed.
  - `208f05a` to `bc1c050`: none. `648f757` added the documentation record and
    `STATE.md`; `bc1c050` added the final review and `STATE.md`.
- Live-run evidence: the git-ignored folders
  `examples/pydelity-output/irs_form_1040a_1965_scan/` and
  `pydelity-output/caps_english_hl_pages_28_35/`, read for `cost.jsonl` and
  `run.json` only.
- Excluded, with reason: the STANDARDS installation (`.standards/`, the skill
  folders, `.claude/settings.json`, `.codex/hooks.json`, `AGENTS.md`,
  `CLAUDE.md`) and the cycle records are workflow tooling, not the deliverable;
  the scope says `.standards/` and the skill folders are removed before the
  branch merges. This record and the `STATE.md` transition are this role's own
  writes.
- Environment: macOS arm64, `.venv` Python 3.13 from `uv.lock`.
- Project references loaded: `NONE` (no `.standards/project-references/`).

## Completion and Evidence References

- `AC-001`, `AC-002`, `AC-003`, `AC-004`, `AC-005`, `AC-006`, `AC-007`,
  `AC-013`, `AC-017`, `AC-018`, `AC-019`, `AC-020`, `AC-022`, `AC-023`,
  `AC-024`, `AC-025`, `AC-026`, `AC-028`, `AC-030`: Tester's **Acceptance
  Evidence** (verified on notebook `fda4dfe0` and script `f04e5465`), the
  implementation review's table, and the final review's table and reruns on the
  current notebook `0f323743` and script `d8d43402`. Still applicable: the only
  change after Tester and the implementation review is the one prose line in
  each file, and the final review reran `tests/examples`, `just lint`,
  `just test`, `prek`, `just build` and the smoke test on the current content.
  Tests, configuration and `uv.lock` are hash-equal to what Tester verified.
- `AC-008`, `AC-009`, `AC-010`, `AC-011`: the documentation record **Release
  docs for the IDinsight PyPI organization**, claim by claim for `AC-010`, and
  the final review's rows for each, which checked the claims against PyPI's
  pages and `release.yml`. `releases.md` is unchanged since both assessed it.
- `AC-012`, `AC-021`: documentation record **Where users find the notebook and
  the script** and the final review's rows. This record's own `grep` over
  `README.md` and `docs/src/content/docs` found two places that describe
  `examples/` (README **Settings**, `configuration.md` **Start from an example
  file**); both list the notebook and the script beside the config files. The
  README's "From Python" text and `python.md` **Walk through every step** link
  both files.
- `AC-014`: documentation record **Checks and Applicability** and the final
  review's `prek`, `just lint` and `just docs-build` runs on the current docs.
- `AC-015`, `AC-027`: documentation record **Live Runs** and the final review's
  notes under its table. This record's read of the two ledgers agrees with both:
  - Notebook folder: 10 requests, all `anthropic` `claude-opus-5-5`, every step
    present, 16:42:00Z to 16:50:15Z, total $1.05907; `run.json` status
    `completed`, no error.
  - Script folder: 27 requests, same provider and model, every step present,
    16:53:55Z to 16:59:30Z, total $3.553432; `run.json` status `completed`, no
    error.
  - Both folders match `.gitignore`'s `pydelity-output/`, and `git ls-files`
    lists none of their files, so no run output is committed.
- Technical acceptance criteria: each is tied to one of the ACs above in the
  design's **Technical Acceptance Criteria**, and the verification report and
  implementation review account for each under the same IDs. None changed after
  those assessments.
- Earlier pending dependencies: the verification report and implementation
  review left `AC-008` to `AC-012`, `AC-014` and `AC-021` pending on Documenter
  and `AC-015` and `AC-027` pending on the user's runs. The documentation record
  supplies that evidence under the same IDs, and the final review assessed it
  with no later dependency left.
- Reconciliation checks run here, all from the repository root, 2026-12-11:
  - `node .standards/bin/check.mjs`: passed, before this record and again before
    the handoff.
  - `shasum -a 256` of the contract, the five owner records and the 15
    deliverable files: results as under **Assessed Inputs**.
  - `git status --short` (empty), `git log main..HEAD`, `git diff --stat` for
    `648f757..HEAD`, `e0911b2..HEAD` and `208f05a..HEAD` outside `.standards/`,
    `git diff e0911b2 HEAD -- examples/` (the two prose lines), and
    `git diff --quiet main HEAD -- .github/` (no change).
  - `grep -rn examples README.md docs/src/content/docs`: results as under
    `AC-012`, `AC-021`.
  - `.venv/bin/python -I` read of both `cost.jsonl` and `run.json` files:
    results as under `AC-015`, `AC-027`.
  - `git check-ignore -v` and `git ls-files` on both output folders.
- Not rerun here: the test, lint, hook, build and docs-build suites. The final
  review ran each on content hash-equal to today's, with the same `uv.lock`, so
  its results still apply.

## Discrepancies and Dispositions

NONE

## Limitations and Remaining Work

- Non-material: the documentation record's shortened SHA-256 endings for
  `contributing/releases.md` (`…c9f7`) and `faq.md` (`…a178`) are mistyped; the
  files end `…f9c7` and `…78a4`. The leading digits match, and `git diff` shows
  no change to either file since `208f05a`, where the record says Documenter's
  assessed content was committed. The final review noted the same. The assessed
  content is today's, so no correction is needed for applicability.
- Carried from the final review, none blocking: Linux and Python 3.14 run in CI
  only; external links to `main` resolve only after the merge; the live runs'
  later cells and the script's printed output rest on the user's statement plus
  the files they wrote; whether PyPI keeps the trusted publisher after the move
  stays unknown, and `releases.md` turns it into a check for the owner.
- Remaining work: none in this cycle. Moving the project on pypi.org and
  publishing a release are the user's, outside this cycle (scope non-goals).
- Blocking question: `NONE`.

## Resume and Synchronization Conclusion

- The work can go to user sign-off. Every record names the current cycle, every
  assessed identity matches the files on `tz6/examples` at `bc1c050`, and every
  current AC and technical criterion has current evidence that still applies.
  The implementation and final review conclusions hold for this content.
- The full Synchronizer gate passed. Recovery is inactive, so no return is
  needed; the next state is `AWAITING_USER_SIGNOFF`.
- If inputs change before sign-off, compare them with the identities above. A
  change to the notebook, the script, the tests, configuration or the docs needs
  reassessment by their owners before sign-off.
- Readiness is not user acceptance. The user decides on sign-off, rework or
  cancellation.
