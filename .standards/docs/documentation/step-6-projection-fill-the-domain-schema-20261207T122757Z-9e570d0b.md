<!-- STANDARDS
Artifact: DOCUMENTATION
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
-->

# Documentation Record

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b`
`Status`: `COMPLETE` `Collaboration`: `AUTONOMOUS` `Target`: `ACTIVE_CHANGE`
`Target Detail`:
`step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b`
`User Style`: `tony`

## Assessed Inputs and Boundary

- Workflow: `STANDARD`, `FULL_DELIVERABLE`, Brownfield, entered from
  `REVIEWING_IMPLEMENTATION` with a FORWARD handoff ("AC-031 and AC-032 pending
  Documenter, AC-037 pending the user's real runs"). No recovery frame and no
  outstanding obligation.
- Inputs, as git blob IDs (first 12 hex digits), unchanged from entry to the
  gate check:
  - scope `.standards/docs/scope/<cycle>.md` `f395c36de2b8`
  - spec `.standards/docs/specs/<cycle>.md` `3d5cc8cd714c` (**Docs**: the three
    generated pages, the regenerated CLI, configuration and Python API pages,
    the guide in the sidebar, and projection wherever README and docs list the
    steps)
  - plan `.standards/docs/development/<cycle>.md` `a8c84a100398` (assigns the
    reference pages, guide, sidebar and README to Documenter, "including the
    generator script's new pages")
  - verification `.standards/docs/verification/<cycle>.md` `d2f6470afea5`
  - implementation review `.standards/docs/reviews/<cycle>/implementation.md`
    `27346f8c8cd1`
  - `.standards/CONTEXT.md` `f1ed59cd42a7`
- Code inspected for behavior: `src/pydelity/projecting/` (places, prompts,
  validators, merging, agents, schemas, projection), `pipeline/runner.py`
  (pause, estimate, `missing_page_files`, `load_run`, `run_projection_step`),
  `pipeline/schemas.py` (`RunResult.domain`, `domain_coverage`),
  `costs/budget.py` (`estimate_projection`), `report/html.py`
  (`_projection_section`, `_projection_place`), `review.py`, `errors.py`,
  `api.py` (`aproject`, `project`, `load`), `examples/config.yaml`.
- Baseline: `main` merge-base `477d215`.
  `git diff 477d215 HEAD -- docs README.md` is empty, so the branch had changed
  no docs before this role. HEAD `27db0d2`, clean tree at entry.
- Pre-edit identities of the files changed here: README `4e49ebc0c70f`,
  `docs/astro.config.mjs` `d9fb2dd94c83`, `scripts/generate_reference_docs.py`
  `34ec503f2bf4`. The other docs pages are as committed at `27db0d2`.
- Editing boundary: prose, guides, docstrings and comments, and the
  generated-docs source. The generator's page list counts as documentation
  source because the plan assigns the new pages to Documenter. Not changed:
  behavior, tests, `pyproject.toml`, `examples/`, CLI help strings.
- Styles: `.claude/skills/documenter/styles/universal.md`, `styles/python.md`,
  user style `.standards/user-styles/documenter/tony.md`.
- Project references: `NONE` (`.standards/project-references/` does not exist).
- Examples come from a no-cost stand-in: the CLI on
  `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` with the committed canned
  answers and `tests/fixtures/mock_providers.py`, run by scratch scripts outside
  the repository. Its earlier-step outputs match what the docs already showed
  (domain schema estimate $0.36).

## Documentation Work and Evidence

Saved identities are git blob IDs after `just lint`.

**Generated reference pages (AC-031).** Audience: users looking up exact fields,
settings and checks.

- `scripts/generate_reference_docs.py` `3335cec93466`: makes `domain-json`
  (`DomainFile`) and `domain-coverage-json` (`DomainCoverageFile`) as model
  pages, and `projection-checks` from the docstrings of `projecting/places.py`,
  `prompts.py`, `validators.py` and `merging.py` with hand-written sections on
  merge issues and the verifier. Reference sidebar renumbered 1 to 21. Code
  names that leaked into the text (`place_units`, `make_windows`, `walk_answer`,
  `markers`) are replaced through `_CHECK_REFERENCES`.
- New: `reference/domain-json.md` `259a1222f718` (shows the nullable
  `objects[].schema_path` the review named), `reference/domain-coverage-json.md`
  `3185dd231467`, `reference/projection-checks.md` `eb90eb69825a`.
- Regenerated with projection content: `cli.md` `41db70834b3e`
  (`--schema-only`/`-so`), `configuration.md` `1c3014c2ea4e` (`schema_only`,
  `advanced.projection`), `python-api.md` `ad0c10a77e3d` (`aproject`, `project`,
  `RunResult.domain`, `domain_coverage`, `ProjectionError`), `run-json.md`
  `da42865cf427`, `cost-jsonl.md` `9b0d4c1108fc`, `document-json.md`
  `b2132d3b3cea`, `schema-notes-json.md` `8350668d7405`, `page-json.md`
  `ccec4a6b8e56`, `page-break-json.md` `f302462f584c`, `pdf-survey-json.md`
  `c4d16d61fe00`. Sidebar order only: `assembly-checks.md`,
  `extraction-checks.md`, `page-break-checks.md`, `schema-checks.md`,
  `survey-checks.md`, `translation-checks.md`, `uploads-json.md`.
- Docstrings corrected where generated text was wrong or unclear (prose only,
  checked against the code): `projecting/places.py` `40ed3a62d5bb` (window
  context, against `_context()`), `projecting/schemas.py` `a5e978502438`
  (`DomainFile`: `value` is not claimed to validate; `MergeConflict.object`;
  `CoveragePlace.place`), `assembling/schemas.py` `bdbfb96ac323`
  (`AnswerProblem.ref` names a JSON Pointer or a place), `api.py` `ad753624041b`
  (`load()` lists `project`, `domain.json` and `domain_coverage.json` as
  `load_run` reads them), `pipeline/runner.py` `426c0d64ca6e` (module docstring
  adds projection to the run, the pause, the missing-page rule, the step
  functions, the estimate and `paused`).

**Projection guide and sidebar (AC-032).** Audience: users running pydelity.

- `guides/projection.md` `a4cd20064824`, titled "Fill the domain schema": how to
  run it (CLI, `aproject`), which notes it fills from, what `domain.json` and
  the coverage report hold with real values from the tax form, the pause before
  projection, ending a run before it (`--schema-only`, `-so`), the model,
  instructions, what is sent (windows of up to 60,000 printed characters, a real
  request text, the answer form), the four checks and the comparison rule, the
  verifier, merge rules, reuse, `overwrite`, timeouts and a real
  `ProjectionError` message.
- `docs/astro.config.mjs` `734a0fa55a0e`: `guides/projection` after
  `guides/domain-schema` in the sidebar, and the site description.

**README and docs wherever they describe the steps (AC-032).**

- `README.md` `71b68eb39e03`: intro, a Projection bullet, verifiers, the sixth
  run, `--schema-only`, the Python example (`result.domain`, `domain_coverage`;
  run against a loaded stand-in folder), learn-more lists.
- `index.md` `298c4586253f`: description, Projection bullet, verifiers,
  quickstart steps 13 and 14, `--schema-only`, next-step links.
- `start/first-survey.md` `967147da6989`: the pause after the domain schema with
  its real message, a "Fill the domain schema" section with the real estimate
  line, results table rows, report and reuse text, Next list.
- `guides/configuration.md` `361d3529d34b`: the eight `advanced.projection`
  rows, longer answers, `schema_only`.
- `guides/command-line.md` `c66a501ae464`: "Six runs or one", the
  `--schema-only` example, real verbose lines, summary part and issue line, exit
  code 1, saved answers.
- `guides/python.md` `c65fba8bc8a0`: `aproject` row, sync and reuse lists, the
  pause, eleven `RunResult` parts, a "Fill the domain schema" section (example
  run against the stand-in output), `schema_only`, estimate rules, `load`,
  concurrency, `ProjectionError`.
- `guides/verifiers.md` `2b184bda2d45`: projection's verifier, its estimate
  (real $0.46 line), report line, log line, `domain.json` fields, agents,
  turning it on later (stand-in run confirmed it asks only for reviews),
  failures.
- `guides/models-and-providers.md` `29db25399210`: model and effort settings,
  text-only requests, what is sent, window size, streaming, timeouts,
  concurrency, partial-stream cost, a "When projection fails" section.
- `guides/costs.md` `b2b45d59309b`: projection's estimate line and how it is
  counted (before and after the notes: $0.09 and $0.21 on the stand-in), the
  pause rules, `max_cost` holds, the `projector` agent and window `target`
  (checked in `cost.jsonl`), ways to spend less.
- `guides/reruns.md` `9ff63161245b`: projection's reuse inputs (checked against
  `WindowInputs`), the summary line, pages, `overwrite`, stopped runs.
- `guides/outputs.md` `85c4b6ec9b89`: files table, the report's Projection
  section (from `_projection_section`), `run.json` status and steps, the
  `missing_page_files` row, review order and "What projection found" (checked
  against real `run.json` issues), a `domain.json` section.
- `guides/assembly.md` `af89ebde258e`, `guides/page-breaks.md` `bc7ef206f048`:
  run counts and the `missing_page_files` message as the code builds it with
  projection.
- `guides/domain-schema.md` `069d03f0d820`: projection follows, the pause after
  the domain schema, `--document-only` skips both, `--schema-only`.
- `faq.md` `173e8badd85b`: an "About projection" section (what it gives, why a
  run stops after the domain schema, how to skip it) and projection in the
  verifier, data, cost, reuse and stopped-run answers.
- `contributing/development.md` `81b5029af716`: the wheel smoke test runs
  projection (checked in `scripts/smoke_installed_wheel.py`).
- No change needed: `guides/translation.md` (its one mention is translation's
  own pause), `guides/page-extraction.md`, `start/install.md`, `need-help.md`;
  `AGENTS.md` and `CLAUDE.md` hold no step list.

**Other ACs.** These are behavior, tests and gates. Their owner evidence is in
the verification report and implementation review. The docs above describe the
behavior and add no requirement.

- AC-001, AC-002, AC-003, AC-004, AC-005, AC-006, AC-007: what is sent and what
  `domain.json` holds, described in the guide's "What is sent" and "What you
  get", `reference/domain-json.md` and `reference/projection-checks.md`.
- AC-008, AC-026: reuse, described in the guide's "Answers are saved" and
  `guides/reruns.md`.
- AC-009, AC-010, AC-011, AC-012: object IDs, merging and order, described in
  the guide's "How the answers are merged" and `reference/projection-checks.md`.
- AC-013, AC-014: the coverage report, described in the guide's "The coverage
  report" and `reference/domain-coverage-json.md`.
- AC-015, AC-019, AC-021: providers, model and instructions, described in the
  guide and `guides/models-and-providers.md`.
- AC-016, AC-017: when a run stops, described in the guide and
  `guides/models-and-providers.md` ("When projection fails").
- AC-018: which notes projection fills from, described in the guide's "Run it".
- AC-020: the verifier, described in the guide and `guides/verifiers.md`.
- AC-022, AC-023: the pause and `schema_only`, described in the guide,
  `guides/command-line.md`, `guides/domain-schema.md` and the walkthrough.
- AC-024, AC-025: estimate and `max_cost`, described in `guides/costs.md`.
- AC-027, AC-028, AC-029, AC-030: Python, CLI, `run.json` and the report,
  described in `guides/python.md`, `guides/command-line.md` and
  `guides/outputs.md`, and in the regenerated reference pages.
- AC-033, AC-035: tests and neutrality, no documentation impact.
- AC-034: owner evidence in the verification report. This role's `just lint`,
  `just test` and `just docs-build` runs are under Checks.
- AC-036: the added prose was searched for process terms (see Checks).
- AC-037: the user's real runs at sign-off, no documentation impact.

## Checks and Applicability

All commands ran in the repository root on macOS with `.venv` (Python 3.13), on
the working tree described above, unsandboxed where `prek` or `pnpm` needed to
write outside it.

- `just lint` (docs-reference, prettier and markdownlint, ruff check, ruff
  format, ty, interrogate, zizmor). First run: ruff E501 on a `DomainFile`
  docstring line written here; wrapped. Second run: exit 0, every hook passed,
  STANDARDS check passed, interrogate 100%. It left two Tester- and
  Reviewer-owned STANDARDS files unformatted with a warning, as before.
- Stale-page check, as CI runs it: `git diff` and the untracked files' hashes
  saved, `just lint` run again, both compared. Exit 0 and nothing changed, so
  the generated pages in the working tree match the code. They are not committed
  yet. CI's check passes once they are committed together.
- `just docs-build` (pnpm install, build, check-links), run again after the last
  guide edit, with `just lint-markdown` passing: exit 0, 44 pages built,
  including `/guides/projection/`, `/reference/domain-json/`,
  `/reference/domain-coverage-json/` and `/reference/projection-checks/`, and
  "Checked local links and fragments in 44 HTML pages." The build log has two
  Starlight warnings (`i18n` collection, `404` entry) from content config that
  this work did not touch.
- `.venv/bin/pytest --doctest-modules src/pydelity/api.py src/pydelity/pipeline/runner.py src/pydelity/projecting src/pydelity/assembling/schemas.py -q -p no:randomly --no-cov`:
  11 passed.
- `git diff -- src/`: every changed line is docstring prose.
- Python examples: the README's and the Python guide's `domain` and
  `domain_coverage` lines ran against `pydelity.load` on a stand-in output
  folder and printed objects, strings and "14 objects, 18 uncited places".
- Process and style search of every added line in `README.md`, `docs/src`,
  `scripts` and `src`, and of the new pages: no `AC-`, `DEV-`, `DOC-`, cycle,
  step number, STANDARDS, "exactly", "simply", "ever", "wins over", "trips",
  semicolon contrast or British spelling in prose. One generated "exactly one
  printed text" stays, since it states a count.
- `just test`, after every edit above: exit 0. 516 tests passed, then the
  docstring examples in `src/` (72 passed, 1 skipped), total coverage 95%.
  `coverage_badge.svg` and `interrogate_badge.svg` are unchanged.

## Discrepancies, Dependencies, and Remaining Work

- Discrepancies: `NONE`.
- Non-blocking observation for the user and Developer: the package description
  in `pyproject.toml` (line 51), which PyPI shows, lists the steps up to the
  domain schema and not projection. AC-032 covers the README and docs, and
  `pyproject.toml` is configuration outside this role's boundary, so it does not
  block this gate.
- Reassessment dependency: final review of this documentation is Reviewer's.
  AC-037 stays with the user's real runs at sign-off.

## Resume and Conclusion

- Gate: inputs rechecked unchanged, every surface above saved and inspected,
  every check passed, no discrepancy or Documenter obligation open. The full
  Documenter gate is complete for the active change. This is not cycle
  completion or sign-off.
- The changes are uncommitted. The generated pages, guide and docs must be
  committed together for CI's stale-page check.
- Handoff: forward to `REVIEWING_FINAL` (final deliverable review).
- Blocking question: `NONE`.
