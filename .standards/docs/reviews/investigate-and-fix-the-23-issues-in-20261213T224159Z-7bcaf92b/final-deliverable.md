<!-- STANDARDS
Artifact: REVIEW
Cycle: investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b`
`ReviewKind`: `FINAL_DELIVERABLE` `Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Entry after a `FORWARD` from `DOCUMENTING`. Recovery inactive,
  no outstanding obligations, `BlockedOn: NONE`. `STATE.md` at entry: blob
  `3a2e2472dbe3`.
- Scope
  `.standards/docs/scope/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `9ed5f961132e`): current acceptance set `AC-001` to `AC-043`, none
  retired. Technical design
  `.standards/docs/specs/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `2c38c0b971ea`). Development plan (blob `85b1badf1b44`, `COMPLETE`,
  `DEV-001` to `DEV-021` `DONE`, `Current Increment: NONE`). Verification report
  (blob `d35c89c79acd`, `COMPLETE`, `Assessment Purpose: FULL`). Implementation
  review
  `.standards/docs/reviews/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b/implementation.md`
  (blob `45d7af681427`, `COMPLETE`). Documentation record
  `.standards/docs/documentation/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `dd80a2a0deea`, `COMPLETE`). Context `.standards/CONTEXT.md` (blob
  `3fb5c1416883`). Each blob except the documentation record is the one the
  implementation review and the documentation record assessed.
- Repository: `HEAD` `210159a` on `tz6/issues-to-fix`, clean apart from this
  report. Cycle range `e36f414..HEAD`, as the implementation review uses it.
  Since the implementation review's commit `e7cb408`, the changes are: `cc18c9e`
  (the user added issues 24 to 26 to `artifacts/issues_to_fix.md`, blob
  `d196b3366090`) and `210159a` (13 hand-written guides under
  `docs/src/content/docs/`, the documentation record, `STATE.md`, and a prose
  change to the `_issue_place` docstring in `src/pydelity/pipeline/runner.py`,
  blob `c3dd07ef589f`). No other file under `src/`, `tests/`, `scripts/`,
  `examples/`, `pyproject.toml`, `uv.lock` or `justfile` changed.
- Prompt sources read for the findings: `src/pydelity/extracting/prompts.py`
  (blob `33e4ab06c4db`), `src/pydelity/proposing/prompts.py` (blob
  `d6c0e4d6e328`), `src/pydelity/projecting/prompts.py` (blob `082cc577f062`).
- Saved runs read, without any provider request (gitignored, under
  `pydelity-output/`): `irs_form_1040_1950`, `irs_form_1040_1950_fixes`,
  `irs_form_1040_1950_fixes_run2`, `irs_form_1040a_1965_scan`,
  `irs_form_1040a_1965_scan_fixes`, `afrikaans_math_grade_1_term_1_fixes` (run
  `20261215T184217Z-5d38392e`). PDF
  `tests/fixtures/pdfs/irs_form_1040_1950.pdf`.
- Environment: macOS (Darwin 27.2, arm64), uv 0.13.8, Python 3.13.9 from
  `uv.lock`, `UV_CACHE_DIR=$TMPDIR/uv-cache`, `--offline`; Node with the
  existing `docs/node_modules`.
- Project references loaded: `NONE` (`.standards/project-references/` is
  absent). User style `tony` loaded from
  `.standards/user-styles/reviewer/tony.md`.
- Included: every hand-written guide change and the docstring change, read
  against the code; the retry rule (`utils/check_retries.py`) in full; every
  non-strict failure site in the seven steps' validators; the guide, notation,
  crop and `text_outside_box` code; `_issue_place`; `_left_out_issues`;
  `_marked_entry_problem`; `coverage_sections` and the projection summary; the
  issues the user recorded after implementation review. Excluded: the code the
  implementation review read and that has not changed since, beyond rerunning
  the suite and checks. Its reads still apply because that code is unchanged.
- Session visibility: this chat holds none of the authoring conversations the
  agent can see. Client session and model metadata are not available, so
  freshness and model independence are not certified.

## Contract and Evidence Assessment

Tester evidence is the verification report's Acceptance Evidence table.
Documenter evidence is the documentation record. Reviewer diagnostics are under
Checks and Results.

| Obligation / criterion                                           | Assessed evidence                                                                                                                                   | Current disposition                                                                                                                                                         |
| ---------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AC-001 / probe agreement                                         | Tester test; `outputs.md` page-number paragraph read against the rule                                                                               | Supported                                                                                                                                                                   |
| AC-002, AC-003 / survey prompt                                   | Tester inspection; no user-facing setting or output, so no guide change needed                                                                      | Supported                                                                                                                                                                   |
| AC-004, AC-005 / spelling guide                                  | Tester tests and inspection; `_SPELLING_GUIDE`, `guide_lines`, `_guide_line`, `_text_facts` read; `page-extraction.md` "The spelling guide" matches | The rules say what the conditions list. Supported as worded. The guide makes extraction drop printed symbols that the stored text lacks: F-002                              |
| AC-006 / guide setting                                           | Tester tests; `configuration.md`, `reruns.md`, `costs.md`, `faq.md`                                                                                 | Supported. F-002 also bears on the default                                                                                                                                  |
| AC-007, AC-008, AC-009, AC-010 / notation                        | Tester tests and inspection; "Notation and ruby" section matches the prompt                                                                         | Supported                                                                                                                                                                   |
| AC-011, AC-012, AC-013, AC-014, AC-015 / extraction checks/hints | Tester tests; crop margin (`crop_margin_pt=12`) and `check_text_outside_box` read against the guides                                                | Supported                                                                                                                                                                   |
| AC-016, AC-017, AC-018 / caption lists                           | Tester tests; `page-extraction.md`, `assembly.md`                                                                                                   | Supported                                                                                                                                                                   |
| AC-019, AC-020 / page breaks                                     | Tester tests; `_marked_entry_problem` read against `page-breaks.md`                                                                                 | Supported                                                                                                                                                                   |
| AC-021, AC-022, AC-023, AC-025, AC-026, AC-027 / schema          | Tester tests and inspection; `_left_out_issues` read against `domain-schema.md` and `outputs.md`                                                    | Supported                                                                                                                                                                   |
| AC-024 / schema table rows                                       | Tester inspection; `proposing/prompts.py` "Table rows" paragraph; saved Afrikaans run                                                               | Finding F-001: the rule contradicts AC-032 for a row whose only cell spans the whole table                                                                                  |
| AC-028, AC-029 / merge order                                     | Tester tests; `projection.md`                                                                                                                       | Supported                                                                                                                                                                   |
| AC-030 / window-own `required`                                   | Tester tests; implementation review F-001 and F-002 resolved; `projection.md` and the strictness table                                              | Supported                                                                                                                                                                   |
| AC-031 / bulleted strings                                        | Tester inspection; `projection.md`                                                                                                                  | Supported                                                                                                                                                                   |
| AC-032 / projection table rows                                   | Tester inspection; `projecting/prompts.py` `_TABLE_ROWS`; saved Afrikaans run                                                                       | Finding F-001: the full-width exception contradicts AC-024                                                                                                                  |
| AC-033, AC-034, AC-035 / coverage                                | Tester tests; `coverage_sections`, `_projection_summary`, `_issue_place` read against `projection.md` and `command-line.md`                         | Supported                                                                                                                                                                   |
| AC-036 / no regressions                                          | Reviewer reruns on `210159a` (below)                                                                                                                | Supported for the commands this condition names. The real-run regression in F-002 is outside them                                                                           |
| AC-037 / user guides                                             | Documentation record; each guide change read against the code                                                                                       | Supported for the current behavior. The guides repeat F-001's two rules (`domain-schema.md`, `projection.md`), so its correction needs a guide update                       |
| AC-038, AC-039, AC-040, AC-041, AC-042 / retry rule              | Tester tests; `check_retries.py` and every non-strict site read against `models-and-providers.md`, `verifiers.md`, `outputs.md`                     | Supported. The table of non-strict failures matches the code: survey differences and every hint are never sent back, and assembly and translation set no non-strict failure |
| AC-043 / retry rule in the guides                                | Documentation record; `models-and-providers.md` "When an answer fails a check" read against `check_retries.py` and `report/html.py`                 | Supported                                                                                                                                                                   |
| Constraints: versions, compatibility, process words              | Implementation review's grep, no source change since; added doc lines grepped for IDs, roles, dates and British spellings                           | Supported                                                                                                                                                                   |

The implementation review's earlier later dependencies, `AC-037` and `AC-043`,
are now resolved by the Documenter's guides, checked above.

## Checks and Results

All from the repository root on `210159a`, 2026-12-15, unless noted.

- `node .standards/bin/check.mjs`: "STANDARDS check passed.", exit 0, at entry.
- `uv run --locked --offline pytest --numprocesses auto -q -p no:cacheprovider`:
  581 passed, exit 0.
  `uv run --locked --offline pytest -q -p no:cacheprovider --doctest-modules src`:
  100 passed, 1 skipped, exit 0. Coverage and the badge were not written.
- `.venv/bin/ruff check examples scripts src tests`: "All checks passed!".
  `ruff format --check` on the same paths: 154 files already formatted.
  `.venv/bin/ty check examples scripts src tests`: "All checks passed!".
  `.venv/bin/interrogate --generate-badge "$TMPDIR" examples scripts src tests`:
  passed, 100.0%. The venv's tools match `uv.lock`; `uv run` was not used for
  them only to stay offline.
- `uv run --locked --offline python scripts/generate_reference_docs.py`: "Wrote
  21 reference pages", exit 0. Then
  `uv run --locked --offline prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  (outside the sandbox, which blocks `~/.cache/prek`): 21 files formatted, exit
  0, after which `git status` shows no change under `docs/`. So the reference
  pages match the code. `prek run markdownlint-cli2 --all-files`: Passed.
- `docs/`: `pnpm run build`: 44 pages built, exit 0. `pnpm run check-links`:
  "Checked local links and fragments in 44 HTML pages.", exit 0. `pnpm install`
  not run; the existing `node_modules` served.
- Saved-run symbol counts (occurrences in each run's `pages/*.json`):
  - `irs_form_1040_1950` (before the guide): ☐ 40, → 3, ☆ 1.
  - `irs_form_1040_1950_fixes` (`spelling_guide: true` on every page file): ☐ 0,
    → 0, ☆ 0.
  - `irs_form_1040_1950_fixes_run2` (`spelling_guide: true`): ☐ 0, → 0, ☆ 1.
  - `irs_form_1040a_1965_scan`: ▶ 15, ◀ 1. `irs_form_1040a_1965_scan_fixes`
    (`spelling_guide: true`): ▶ 5, ◀ 0.
- Stored text of `tests/fixtures/pdfs/irs_form_1040_1950.pdf` (`pymupdf`
  `get_text`, every page): no ☐, □, →, ☆ or ▶, while "Enter total here" and
  "Yes" are stored. So the symbols are on the page image only.
- Saved run `afrikaans_math_grade_1_term_1_fixes`: `schema_proposed.json`'s
  cells description says "A cell covered by a spanning cell repeats that cell's
  text." `domain.json` holds `["MONDELING"]` once and
  `["ORAL", "ORAL", "ORAL", "ORAL", "ORAL", "ORAL"]` once.
- Not run: the wheel build, `scripts/smoke_installed_wheel.py` and Python 3.14,
  which CI runs. No packaging, dependency or entry-point file changed since the
  implementation review, so this is not material for this gate. No real run was
  made, since real runs spend the user's API keys.

## Findings

### F-001 — The schema and projection rules for a full-width table row contradict each other

`Severity`: `P2` `Status`: `OPEN` `Owner`: `SCOPER` `FailureType`: `SCOPING`

- **Reference:** scope (blob `9ed5f961132e`), `AC-024` and `AC-032`;
  `src/pydelity/proposing/prompts.py:539-544` (blob `d6c0e4d6e328`, added in
  `ff2f1c3`); `src/pydelity/projecting/prompts.py:194-201` (`_TABLE_ROWS`, blob
  `082cc577f062`, added in `e194b13`); recorded by the user as issue 26 in
  `artifacts/issues_to_fix.md` (blob `d196b3366090`).
- **Failure case:** a table has a row whose only cell spans all its columns,
  such as a title or group label. `AC-024` makes the schema prompt say that a
  cell covered by a spanning cell repeats that cell's text, and tells the model
  to write that into the cells' description. `AC-032` makes the projection
  prompt say that such a row stays one cell. Projection gets both. In the saved
  Afrikaans run, one window gave `["MONDELING"]` and another gave the same kind
  of row as six copies of "ORAL".
- **Impact:** two tables of the same kind in one `domain.json` come out in
  different shapes. A reader that takes the first cell as a column's value, such
  as a time slot, gets the label in one table and a one-cell row in the other.
  No text is lost.
- **Evidence:** the two prompt paragraphs as quoted above, both added in this
  cycle; the saved run's schema description and `domain.json` counts under
  Checks and Results. Both acceptance conditions are met as worded, so this is a
  contradiction in the contract, not an implementation slip.
- **Smallest correction:** Scoper settles one rule for a row whose only cell
  spans the whole table, with the user, and states it in `AC-024` and `AC-032`
  alike. Downstream work then follows: the design, the two prompts, their tests,
  and `domain-schema.md` and `projection.md`, which repeat both rules today.
- **Reassessment:** not yet.

### F-002 — The spelling guide makes extraction drop printed symbols the stored text lacks

`Severity`: `P2` `Status`: `OPEN` `Owner`: `SCOPER` `FailureType`: `SCOPING`

- **Reference:** scope (blob `9ed5f961132e`), work item 2's intent ("letter for
  letter and symbol for symbol"), the Goal ("stop runs from losing ... printed
  content"), `AC-004`, `AC-005`, `AC-006`; `src/pydelity/extracting/prompts.py`
  `_SPELLING_GUIDE` (`:246-255`) and `_rules` (`:495-498`, blob `33e4ab06c4db`);
  recorded by the user as issue 24 in `artifacts/issues_to_fix.md`.
- **Failure case:** a page with readable stored text prints symbols that its
  stored text does not hold, such as check boxes, arrows or stars drawn as
  graphics. With the guide on, which is the default, the model leaves them out.
  On the 1950 Form 1040, both guide-on runs lost every ☐ and →, and one also
  lost the ☆, where the run before the guide kept them all.
- **Impact:** printed content that 0.7.1 kept is now lost by default, on forms
  where the boxes carry meaning ("Yes ☐ No ☐"). The text hints cannot show the
  loss, because their comparison keeps only letters, marks and numbers, so
  nothing on the review list points to it.
- **Evidence:** saved-run counts and the PDF's stored text under Checks and
  Results; the run files record `spelling_guide: true`. The rules the scope asks
  for are all present: the image decides content and how many symbols there are,
  and stored text the image does not show is never copied. None covers a symbol
  the image shows that the stored lines lack. Fact: the drop is in two of two
  guide-on runs of this PDF. Uncertain: why the model drops them (it gives no
  reasons), and whether the scan's loss (▶ 15 to 5, ◀ 1 to 0, one run, no guide
  lines sent) comes from the guide paragraphs, which `_rules` sends whenever the
  setting is on, or from ordinary variance.
- **Smallest correction:** Scoper decides with the user how the guide's rules
  handle a symbol the image shows and the stored text lacks (issue 24 proposes
  saying it is always written), and whether a page that gets no guide lines also
  gets no guide paragraphs. Or the user keeps the current behavior and Scoper
  records it as a known limit outside this cycle.
- **Reassessment:** not yet.

## Questions, Limitations, and Later Dependencies

- Issue 25 (`artifacts/issues_to_fix.md`): figure text that alternates two
  languages has no field that can hold it, and issue 13's own check fails on the
  run without instructions. This is not a finding against this cycle. `AC-025`
  covers table cells on purpose, the cycle did not cause the limit, and the
  saved run made before it hit the same limit. Whether to widen the rule now is
  a scope decision. Scoper can put it to the user with F-001 and F-002, since
  all three were recorded together and touch the same prompts.
- Not material: `domain-schema.md` and `projection.md` still say an answer "goes
  back to the model with every failure listed". On a second send-back the
  message leaves out a non-strict failure it already listed, as
  `models-and-providers.md` states correctly and both guides link to. Documenter
  may tidy it when the guides change for F-001.
- Not material: the docstring change in `runner.py` is prose only and matches
  `_issue_place`.
- Later dependencies: none. `AC-037` and `AC-043` are resolved.
- No blocking user question for Reviewer. The decisions F-001 and F-002 need
  belong to Scoper, who asks the user.

## Progress and Conclusion

- Done: compared every input with the identities the implementation review and
  the documentation record assessed; read every guide change and the docstring
  against the code; reran the suite, doctests, lint, types, docstring coverage,
  reference pages, Markdown lint, the docs build and link check; confirmed
  issues 24 and 26 from saved runs and the shipped prompts.
- Gate: does not pass. F-001 and F-002 are open. Routed both to `SCOPING` as one
  `SCOPING` failure (recovery frame 1, `ResumeAt: REVIEWING_FINAL`).
- Next on resume: recheck F-001 and F-002 against the corrected scope and every
  rerun it plans, reconcile the full acceptance inventory, rerun the checks,
  then apply the gate again.
- Summary: the work can't go to sign-off yet. The code, tests and guides agree
  with each other and every check passes. Two problems the user found in real
  runs after implementation review come from this cycle's own changes. The
  schema and projection prompts give opposite rules for a full-width table row,
  so two tables of one kind come out in different shapes. The spelling guide, on
  by default, makes extraction drop check boxes and arrows that 0.7.1 kept. Both
  need a scope decision, which Scoper takes to the user: fix them in this cycle,
  or record them as known limits for a later one.
