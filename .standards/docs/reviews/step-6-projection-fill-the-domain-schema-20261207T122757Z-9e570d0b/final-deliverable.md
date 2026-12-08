<!-- STANDARDS
Artifact: REVIEW
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `ReviewKind`: `FINAL_DELIVERABLE`
`Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Entered from `DOCUMENTING` by a FORWARD handoff. Recovery and
  outstanding obligations inactive. Current acceptance set: AC-001 to AC-037,
  no retired IDs.
- Inputs, as git blob IDs (first 12 hex digits) at HEAD `e7ac1c3`:
  - scope `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `f395c36de2b8`
  - design `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `3d5cc8cd714c`
  - plan `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `a8c84a100398` (`COMPLETE`)
  - verification `.standards/docs/verification/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `d2f6470afea5` (`COMPLETE`, `FULL`)
  - implementation review `.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md`
    `27346f8c8cd1` (`COMPLETE`, no open findings)
  - documentation record `.standards/docs/documentation/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `fbf0248b15b0` (`COMPLETE`)
  - context `.standards/CONTEXT.md` `f1ed59cd42a7`
- Range: `main...HEAD`, merge base `477d215`, HEAD `e7ac1c3` on `tz6/step6`,
  clean tree. The implementation review assessed `291a2cd`. Since then:
  `27db0d2` (implementation review and `STATE.md` only) and `e7ac1c3`
  (Documenter's work, now committed: 39 docs and README files, the reference
  generator, and docstrings in five source files).
- Source changed since `291a2cd`: `api.py`, `pipeline/runner.py`,
  `projecting/places.py` (docstrings only, Python AST otherwise identical),
  `assembling/schemas.py` and `projecting/schemas.py` (field docstrings only).
  No test, dependency, configuration, `examples/` or workflow change.
- Docs assessed: `guides/projection.md` `a4cd20064824` in full; the diffs of
  `README.md` `71b68eb39e03`, `scripts/generate_reference_docs.py`
  `3335cec93466` (hand-written sections of `projection-checks` in full),
  `docs/astro.config.mjs`, `guides/costs.md`, `guides/python.md`,
  `guides/outputs.md` and `faq.md`; the other changed guides by search for
  option names, defaults and step lists. The generated reference pages were
  checked by regenerating them.
- Existing local run folders: `pydelity-output/*/run.json` were written by
  0.5.1 and end at the domain schema; `pydelity-output/real-0.6.0b/default/`
  holds earlier real runs. No folder holds a `domain.json`.
- User style `.standards/user-styles/reviewer/tony.md` `f522cb51e7db`: no
  backwards compatibility. No compatibility code was added by the docs work.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Session: this chat began with the Reviewer invocation and holds no authoring
  history; no helper agent was used. The authoring sessions' models are not
  known.
- The scope's review rule applies: a finding must make the delivered output
  wrong, lose money, fail a run, or break a function the acceptance review
  relies on, on input the release targets. Smaller problems are limitations.

## Contract and Evidence Assessment

"Tests" are Tester's formal evidence. "Diagnostics" are this review's runs (see
**Checks and Results**). The implementation review's conclusions for AC-001 to
AC-030 and AC-033 to AC-036 still apply: since `291a2cd` only docstrings
changed, and the full suite, lint, build and wheel smoke test pass again on
`e7ac1c3`.

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001 to AC-012 filling, citations, verbatim, merge | Verification report; implementation review (its five findings, `implementation.md#F-001` to `implementation.md#F-005`, resolved); suite on `e7ac1c3`; guide text checked against `places.py`, `validators.py`, `merging.py`, `projecting/schemas.py` | Supported. The guide's placement, answer form, four checks, comparison rule, key form, `null` and conflict rules match the code |
| AC-013, AC-014 coverage report | Same; `CoveragePlace`, `UncitedReason` | Supported. Docs list the four reasons the code gives (`unknown_path` included) |
| AC-015 to AC-018 any schema, imperfect inputs, stops, fresh notes | Same | Supported |
| AC-019 to AC-026 settings, verifier, pause, `schema_only`, estimate, `max_cost`, reuse | Same; `ProjectionConfig` defaults, `_document_steps`, `schema_asked`, `_log_pause`, `estimate_projection`, `window_request_sizes_before_notes`, `WindowInputs` | Supported. The documented defaults (2 retries, 8 requests, `high`, 128,000 tokens, 3,600 s), the pause message, the pause rule (a verifier-only review does not pause) and the reuse inputs match the code |
| AC-027 to AC-030 Python, CLI, `run.json`, `cost.jsonl`, report | Same; `RunResult` (11 fields, `domain`, `domain_coverage`), `aproject`/`project`/`ProjectionError` exported, `--schema-only`/`-so`, `projector` agent | Supported |
| AC-031 reference pages | Diagnostics: `just lint` regenerated 21 pages and left the tree unchanged, so CI's `git diff --exit-code` after `just lint` passes; `domain-json`, `domain-coverage-json`, `projection-checks` built; hand-written `projection-checks` text matches the issue `details` in `merging.py` and `projection.py` | Supported. Earlier permitted dependency resolved |
| AC-032 guide, sidebar, README, docs | Diagnostics: `just docs-build` exit 0, 44 pages, links checked, `/guides/projection/` in the sidebar; guide read in full and checked against code; README and guides list projection with the other steps | Supported. Earlier permitted dependency resolved |
| AC-033 mocked providers | Tests; suite on `e7ac1c3` | Supported |
| AC-034 quality gates | Diagnostics on `e7ac1c3`: `just lint`, `just test` (516 passed; doctests 72 passed, 1 skipped; 95%), `just build`, wheel smoke test (13 of 13), `prek` (18 hooks); `coverage_badge.svg` and tree unchanged | Supported. CI's Python 3.14 job not run here |
| AC-035 neutrality | Implementation review; docs' only document names are worked examples (the tax form) | Supported |
| AC-036 no process terms | Search of every added line in `README.md`, `docs`, `scripts`, `src` since `291a2cd` | Supported, no match |
| AC-037 real runs accepted by the user | None. No real run includes projection | **Material gap**, needs the user (see below) |

Technical acceptance criteria: unchanged since the implementation review, which
found them all held; the docstring-only changes do not affect them. **Docs**
(design): the three generated pages, the regenerated CLI, configuration and
Python API pages, the guide in the sidebar and projection in README and docs
are present and checked.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on HEAD `e7ac1c3`, clean
tree, macOS, Python 3.13.9 from `.venv`, on 2026-12-08. The `just` recipes and
`prek` ran outside the agent's sandbox, because `uv` and `prek` write to
`~/.cache`.

- `node .standards/bin/check.mjs`: passed.
- `just lint`: exit 0. 21 reference pages regenerated and formatted, ruff, ty,
  interrogate (100%), markdownlint and zizmor passed. `git status --porcelain`
  afterward: empty, so the committed pages match the code. Prettier left the
  implementation review and verification report unformatted with a warning, as
  before.
- `just test`: exit 0. 516 passed; doctests 72 passed, 1 skipped; total
  coverage 95%. Tree unchanged afterward (badge current).
- `just docs-build`: exit 0. 44 pages built, "Checked local links and fragments
  in 44 HTML pages." Two Starlight warnings (`i18n` collection) from content
  config this work did not touch.
- `just build`: exit 0, `twine check --strict` passed (README renders),
  description length check passed.
- `.venv/bin/python scripts/smoke_installed_wheel.py --wheel dist/pydelity-0.6.0-py3-none-any.whl`:
  exit 0, 13 of 13.
- `uv run --locked prek run --all-files --show-diff-on-failure`: exit 0, all
  hooks passed, tree unchanged.
- Source change check: an AST comparison with docstrings removed shows
  `api.py`, `pipeline/runner.py` and `projecting/places.py` unchanged; the two
  schema files differ only in attribute docstrings (read in full).
- `RunResult.model_fields`: 11 fields, including `domain` and
  `domain_coverage`; `pydelity.aproject`, `project` and `ProjectionError`
  exist.
- Not run: CI's Python 3.14 job (no Python 3.14 here); real providers.
- Reused: the implementation review's reproducers and probes on `291a2cd`,
  still valid because no code path changed.

## Findings

No material findings.

## Questions, Limitations, and Later Dependencies

- **AC-037, material gap (blocks this gate).** The scope rests acceptance on
  the user's review of real runs with projection, on Anthropic models, covering
  a two-column right-to-left PDF, a Chinese or Japanese PDF, a tax or fillable
  form, a slide deck or image-heavy PDF, and CAPS, with each run's estimate and
  spend reported, and the user's acceptance. Earlier phases left it "pending at
  sign-off", but the protocol forbids sign-off readiness while any AC lacks
  evidence, and this gate cannot pass with it unresolved. No role can produce
  it: real runs use the user's API keys only with their go-ahead, and the
  acceptance is the user's. Required: the run folders (with `run.json`,
  `cost.jsonl`, `domain.json`, `domain_coverage.json`) on the current code, the
  estimate and spend of each, and the user's stated acceptance. Recorded in
  `Active Work.BlockedOn`. Next check: confirm the five kinds are covered, that
  each run completed projection on Anthropic models on HEAD `e7ac1c3` or
  docs-only successors, read the estimate and spend from each folder, and
  record the user's acceptance.
- Limitations, not findings under the scope's rule:
  - `AnswerProblem.ref`'s docstring (`assembling/schemas.py`) is a field
    description with `use_attribute_docstrings`, so the new wording reaches
    every verifier's answer format sent to the model. It is accurate (it now
    names JSON Pointers and places, which projection's verifier uses), no
    fingerprint includes the answer format, and the suite passes. It changes
    prompt text without a test showing model behavior.
  - `pyproject.toml`'s description, which PyPI shows, lists the steps up to the
    domain schema and not projection (Documenter's note). AC-032 covers README
    and docs only; owner Developer if the user wants it changed.
  - `guides/outputs.md` says projection's issues give `details.window` and
    `details.pointer`; `values_differ` keeps windows inside `details.values`,
    and `domain_invalid` has no window. The reference page gives each issue's
    exact `details`.
  - The guide's "one punctuation mark or symbol" as a list marker: the code
    takes categories `Pd`, `Po`, `Sm` and `So` only, not brackets, quotes or
    currency signs. The reference page states the categories.
  - Example estimates and messages come from Documenter's stand-in runs; they
    were not rerun here.
- Permitted later dependencies: `NONE`. AC-031 and AC-032 are resolved.

## Progress and Conclusion

- Assessment complete for AC-001 to AC-036: supported, with no material
  finding. The documentation matches the code it describes, the generated pages
  are current, and every CI-equivalent check except Python 3.14 passes on
  `e7ac1c3`.
- Gate: not passed. AC-037 has no evidence. Status `BLOCKED` on the user's
  real runs and acceptance, persisted in `Active Work.BlockedOn`.
- Next action on resume: compare inputs with the identities above, then assess
  the real-run evidence the user gives for AC-037, record it here, clear
  `BlockedOn`, and if nothing else changed, mark this report `COMPLETE` and
  hand off to `SYNCHRONIZING`.
- Plain-language summary: the work is in good shape but cannot move on yet.
  The code is unchanged since the last review apart from wording in
  docstrings, every test and check CI runs passes, and the new guide and
  reference pages describe what the code does. The one thing missing is the
  acceptance the scope asks for: real runs with projection on your own PDFs and
  API key, with their estimates and spend, and your judgment that the output is
  right. Only you can give that. Passing this review would still not finish the
  cycle; synchronization and sign-off follow.
