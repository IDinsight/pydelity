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

- Workflow: `STANDARD`, `FULL_DELIVERABLE`, Brownfield. This pass is a rerun in
  recovery frame 1 (from `REVIEWING_FINAL`, owner `ARCHITECTING`, `ResumeAt`
  `REVIEWING_FINAL`, `RerunThrough` `DOCUMENTING`), entered with a FORWARD
  handoff from `REVIEWING_IMPLEMENTATION`. No outstanding obligation.
- The first pass (committed as `e7ac1c3`) documented projection for the scope
  and design of that time. Its conclusion no longer held: the scope added AC-038
  and AC-041 to AC-050 and retired AC-037, AC-039 and AC-040, the design changed
  projection's rules
  (`.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-001`
  to `#F-005`), and the code changed in `e7ac1c3..34428ce`. Every page that pass
  touched was checked again against the current code.
- Inputs at HEAD `34428ce`, as git blob IDs (first 12 hex digits), unchanged
  from the start of this pass to the gate check:
  - scope `.standards/docs/scope/<cycle>.md` `482815d293b4`
  - design `.standards/docs/specs/<cycle>.md` `f3ab1cedc2d2`
  - plan `.standards/docs/development/<cycle>.md` `09308c5c9549`
  - verification `.standards/docs/verification/<cycle>.md` `07ef9563bc34`
  - implementation review `.standards/docs/reviews/<cycle>/implementation.md`
    `321e0fb45eb2` (permitted later dependencies for Documenter: fix the
    generator for the `places.py` docstring, regenerate the pages, update the
    guide for the corrected rules, describe requests too long for the context
    window, including a range's off-range failures)
  - final review `.standards/docs/reviews/<cycle>/final-deliverable.md`
    `8a8aa1a5cbca`
    (`.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-001`
    to `#F-005`, and its limitations on `outputs.md` and the list-marker
    wording)
  - `.standards/CONTEXT.md` `f1ed59cd42a7`
  - user style `.standards/user-styles/documenter/tony.md` `fe0837c6a97b`
- Code inspected for behavior: `projecting/` (`places.py`, `prompts.py`,
  `validators.py`, `merging.py`, `projection.py`, `schemas.py`),
  `surveying/survey.py` (ranges, range issues, stop), `assembling/llm.py` (chain
  windows, `run_with_pdf_or_text`, stops), `proposing/` (text form),
  `providers/` (`ModelContextWindowExceededError`,
  `ProviderError.context_window_exceeded`), `costs/` (ledger targets, holds,
  estimate), `report/html.py` (range and chain window rows), `config/schemas.py`
  (the `*_model` properties).
- Baseline: `main` merge-base `477d215`. This pass's changes are the uncommitted
  working tree on top of `34428ce`.
- Editing boundary: prose, guides, docstrings and the generated-docs source.
  Changed in `src/`: one docstring. Not changed: behavior, tests,
  `pyproject.toml`, `examples/`, error messages.
- Styles: `.claude/skills/documenter/styles/universal.md`, `styles/python.md`,
  user style `tony`. Project references: `NONE`.
- Examples come from no-cost stand-in runs with the committed canned answers and
  `tests/fixtures/mock_providers.py`, run by scratch tests outside the
  repository:
  - the CLI with `--no-pause --verbose` on
    `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf`: the projection request
    text, `domain.json` (`value` with `"other_text": []`, objects, strings), the
    `window_uncited` issue, the coverage entries and the summary line, which
    still reads "2 windows, 2 asked, 0 reused; 14 objects; 18 uncited places; 1
    issue";
  - `pydelity.estimate` on that output folder with the saved answers removed:
    projection about $0.21, up to 6 requests, as the docs already said;
  - `validate_value` on the proposed schema with a line missing its `prompt`:
    `domain_invalid: at /lines/0, the object has no "prompt"`;
  - the verbatim example checked against the message built in
    `validators.py:1079` and `comparison_form`;
  - the `long_pdf` fixture with mocked context-window rejections: the log lines,
    `pages_as_text` review lines, ledger targets, the report's "Page ranges" and
    "chain window" rows, the range failure message and the AC-042 stop message.

## Documentation Work and Evidence

Saved identities are git blob IDs after the last `just lint`.

**Generated reference pages (AC-031).** Audience: users looking up exact fields,
settings and checks.

- `scripts/generate_reference_docs.py` `e9e2ddafaed7`: reads the four paragraphs
  of `places.py`'s docstring after the place names (window rule, context,
  holding), so the page builds again. Adds a `window_uncited` section and maps
  the `(empty_values)` code name away.
- `src/pydelity/costs/schemas.py` `4d7dda493af4`: the `LedgerEntry.target`
  docstring names the survey's range targets, a chain window's target and
  projection's window ID (prose only, checked against the ledger lines of the
  stand-in runs).
- Regenerated: `projection-checks.md` `83f532e186de` (windows by record, `node`,
  context, `required` not held in answers, the fill, identifying places and
  `$n`, combined lists, the key-field rule, quotes with markers, `schema_path`
  from validation, `window_uncited`), `domain-json.md` `3c81f8161c8e`,
  `pdf-survey-json.md` `eaca74dd241c` (`ranges`), `schema-notes-json.md`
  `06d1aea12a48` (nullable `pdf_sha256`, text form), `cost-jsonl.md`
  `f35002ef78e6`, `run-json.md` `8f4c7d20e282`, `document-json.md`
  `0596ad4b784d`, `page-json.md` `3485bf374bd7`, `page-break-json.md`
  `52c999350ff1` (the review check lists).

**Projection guide (AC-032).** `guides/projection.md` `7b6d6ebfcce8`, checked
against the regenerated reference page and the code:

- What you get: `value` with `"other_text": []` and the fill rule; IDs by
  earliest identifying place, with `"$n"` for ties
  (`.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-001`,
  `.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-003`).
- What is sent: windows by record, so a record split over entries is one window;
  the context with the headings of the records around a window; `node` on unit
  lines; the real request text
  (`.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-005`).
- Checks: `shape` doesn't hold `required` but keyed items give their key fields;
  `places` accepts the context; `citations` covers every item told apart by
  places; `verbatim` with markers and leading numbers, and a list marker as a
  dash, punctuation mark or symbol, not brackets or currency signs
  (`.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-002`,
  and the final review's limitation); the real verbatim message;
  `window_uncited` with the real issue line.
- Merge: the key-field rule when every node agrees on `x-key`, identifying
  places, items of one answer kept apart, combined lists of plain values
  (`.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/final-deliverable.md#F-004`),
  the fill, and a real `domain_invalid` example in place of the `other_text` one
  the fill removed.
- Reuse: the window's text, its units' nodes and its context.

**Other pages for the corrected rules (AC-032).**

- `guides/command-line.md` `8112eef53aae`: the example projection issue is now
  the real `window_uncited` line, since the `domain_invalid` one no longer
  occurs.
- `guides/reruns.md` `dde4a7260dff`: projection's reuse inputs.
- `guides/outputs.md` `15405cd4038f`: projection issue details per issue (final
  review limitation), `window_uncited`.
- `faq.md` `08cbdad7c5a9`: projection sends one window at a time, such as a
  section, with the headings around it.
- Checked, no change needed: `README.md`, `index.md` and `start/first-survey.md`
  describe projection without the changed rules; the summary lines in
  `command-line.md` and `reruns.md` and the $0.09 and $0.21 estimates match the
  stand-in runs.

**Requests too long for the context window (AC-044, for AC-041 to AC-043 and
AC-047 to AC-049).** Audience: users with long PDFs.

- `guides/models-and-providers.md` `33aeaca05ea0`: "Large PDFs" is the main
  explanation: survey ranges, chain windows, the text form for the outline and
  the domain schema, verifiers, the real `--verbose` lines and `pages_as_text`
  review lines, a range's off-range failure, `ranges` and `windows`, the report,
  the cases that still stop (the AC-042 message), costs, `max_cost`, the
  estimate and reuse. "What is sent to the provider" and the upload section
  mention ranges, windows and the text form.
- `guides/assembly.md` `18a2062630f0`: chain windows, the outline's text form;
  the old sentence that a long chain could be rejected is gone.
- `guides/domain-schema.md` `6b70584058ba`: the text form in place of "the run
  stops", and reuse of text-form answers.
- `guides/verifiers.md` `0185a621fc66`: the survey verifier in ranges, chain
  window reviews, the outline and domain schema verifiers' text form.
- `guides/outputs.md`: the report's range and chain window rows, range failures
  and `pages_as_text` on the review list, `pdf_survey.json`'s `ranges` and
  `verification`.
- `guides/costs.md` `4ace8dec0a40`: range and window targets, `projection` in
  `by_step`, `max_cost` holds, the estimate not knowing about splits.
- `guides/python.md` `7d008983ee7e`: `AssemblyError` and `SchemaError` when the
  text is too long, `ProviderError.context_window_exceeded`.
- `guides/reruns.md`: ranges and windows are not saved one by one.
- `start/first-survey.md` `48317e6423ca`: one sentence on page ranges.
- `faq.md`: range uploads, what is sent for a long PDF, and "What if my PDF is
  too long for the model?".
- No page still says a request too long for the model stops the run when the
  text fits: every "too long" and "context window" line in the guides, FAQ and
  README was read.

**AC dispositions.** Current ACs: AC-001 to AC-036, AC-038, AC-041 to AC-050.
Retired: AC-037 (replaced by AC-038), AC-039 (by AC-047 and AC-048), AC-040 (by
AC-049). Owner evidence for behavior and tests is in the verification report and
the implementation review.

- AC-031, AC-032, AC-044: this role's, evidence above and under Checks.
- AC-001 (record windows, nothing outside the reading flow sent), AC-002
  (`domain.json`'s value, the fill), AC-003 (citations and pages), AC-004 (no
  PDF sent), AC-005 (verbatim strings), AC-006 (`strings`' plain versions and
  translations), AC-007 (the answer form): the guide's "What is sent", "What you
  get" and checks, `reference/domain-json.md`, `reference/projection-checks.md`.
- AC-008, AC-026 (reuse): the guide's "Answers are saved", `guides/reruns.md`.
- AC-009 (IDs), AC-010 (merge, combined lists, `null`), AC-011 (items told apart
  by places), AC-012 (order): the guide's merge section and
  `reference/projection-checks.md`, now with the corrected rules.
- AC-013, AC-014 (coverage): the guide's coverage section and
  `reference/domain-coverage-json.md`, with `window_uncited`'s units.
- AC-015 (Anthropic and OpenAI providers), AC-019 (model and effort), AC-021
  (instructions): the guide's model and instructions sections and
  `guides/models-and-providers.md`.
- AC-016, AC-017 (when a run stops, saved answers kept): the guide's last
  section and `guides/models-and-providers.md`.
- AC-018 (which notes are filled from): the guide's "Run it".
- AC-020 (verifier): the guide and `guides/verifiers.md`.
- AC-022 (pause), AC-023 (`schema_only`): the guide, `guides/command-line.md`,
  `guides/domain-schema.md` and the walkthrough.
- AC-024 (estimate), AC-025 (`max_cost`): `guides/costs.md`; the $0.09 and $0.21
  estimates rechecked.
- AC-027 (Python), AC-028 (CLI), AC-029 (`run.json` and `cost.jsonl`), AC-030
  (report): `guides/python.md`, `guides/command-line.md`, `guides/outputs.md`,
  `guides/costs.md` and the regenerated reference pages, rechecked where this
  pass's changes touch them.
- AC-041 (`pages_as_text` on the review list), AC-042 (the stop when the text is
  too long), AC-043 (`max_cost` and reuse), AC-047 (survey ranges), AC-048 (text
  form), AC-049 (chain windows): described under AC-044 above.
- AC-033, AC-035, AC-045, AC-050: tests, neutrality and prompt classes; no
  documentation impact. AC-050 changes no text a request sends.
- AC-034: owner evidence in the verification report; this role's `just lint`,
  `just test` and `just docs-build` runs are under Checks.
- AC-036: the added lines were searched for process terms (see Checks).
- AC-038, AC-046: the user's real runs at sign-off; no documentation impact.

## Checks and Applicability

All commands ran in the repository root on macOS with `.venv` (Python 3.13), on
the working tree described above. `just lint`, `just test` and `just docs-build`
ran unsandboxed, since `uv` and `pnpm` write caches outside the repository.

- `just lint` (docs-reference, prettier and markdownlint, STANDARDS check, ruff
  check, ruff format, ty, interrogate, zizmor): exit 0. It regenerated
  `cost-jsonl.md` for the `target` docstring. STANDARDS check passed,
  interrogate 100%, zizmor no findings.
- Stale-page check, as CI runs it: hashes of `git diff` and `git status` saved,
  `just lint` run again (exit 0), hashes compared: unchanged. The generated
  pages match the code; they must be committed with the code they come from.
- `just docs-build` (pnpm install, build, check-links): exit 0, 44 pages built,
  "Checked local links and fragments in 44 HTML pages", which covers the
  `#large-pdfs`, `#pdf_surveyjson` and projection guide anchors.
- `just test`: exit 0. 534 tests passed, then the docstring examples in `src/`
  (87 passed, 1 skipped), total coverage 95%. `coverage_badge.svg` and
  `interrogate_badge.svg` unchanged.
- `git diff -- src/`: one docstring, prose only.
- Process and style search of every added line in `README.md`, `docs/src`,
  `scripts` and `src`: no `AC-`, `DEV-`, `DOC-`, STANDARDS, recovery, role
  names, "wins over", semicolon contrasts, em dashes or British spellings. Hits
  for lowercase after a colon are real program output in `text` blocks.

## Discrepancies, Dependencies, and Remaining Work

- Discrepancies: `NONE`.
- Non-blocking observations, owner Developer:
  - The stop messages in `assembling/llm.py:429-430` and `:1486-1487` and
    `surveying/survey.py:518-519` say "Set survey_model", "assembly_model" or
    "schema_model". Those are `Config` properties, not settings a user can set.
    The docs name the real settings, `model` or `advanced.<step>.model`, and
    quote the messages only up to that sentence, so the docs are correct and the
    gate is not blocked. Changing the messages is behavior, outside this role.
  - `pyproject.toml`'s description, which PyPI shows, still lists the steps up
    to the domain schema and not projection. AC-032 covers the README and docs.
- The implementation review's limitations (verifier cut hiding off-PDF failures,
  chain windows stopping after a failing window, bridging records, and the
  others) are behavior as built; the guides describe what the code does and do
  not promise more.
- Reassessment dependency: final review of this documentation is Reviewer's.
  AC-038 and AC-046 stay with the user's real runs at sign-off.

## Resume and Conclusion

- Gate: inputs rechecked unchanged at HEAD `34428ce`, every surface above saved
  and read back, every check passed, no discrepancy or Documenter obligation
  open. The full Documenter gate is complete for the active change. This is not
  cycle completion or sign-off.
- The changes are uncommitted. The generated pages, the docstring and the guides
  must be committed together for CI's stale-page check.
- Handoff: Documenter is frame 1's `RerunThrough`, so the frame is popped and
  the workflow resumes at `REVIEWING_FINAL` (final deliverable review).
- Blocking question: `NONE`.
