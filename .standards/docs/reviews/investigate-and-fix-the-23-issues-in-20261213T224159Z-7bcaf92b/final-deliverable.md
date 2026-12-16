<!-- STANDARDS
Artifact: REVIEW
Cycle: investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b`
`ReviewKind`: `FINAL_DELIVERABLE` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

Current pass (third final review, a rerun under recovery frame 1):

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Entry by `FORWARD` from `DOCUMENTING`. Recovery active with
  frame 1 (`From` `SYNCHRONIZING`, `Owner` `SCOPING`, `ResumeAt`
  `SYNCHRONIZING`, `RerunThrough` `REVIEWING_FINAL`), which holds the user's
  rework from real runs: issue 25 updated (headings, titles and labels got no
  whole-text field) and issue 28 added (pages with no guide lines got no rule to
  write drawn symbols). This state is the frame's rerun boundary. No outstanding
  obligations, `BlockedOn: NONE`, `PendingVerificationCadence` and
  `BaselineReconciliation` `NONE`. `STATE.md` at entry: blob `3b783f0f3b96`.
- Scope
  `.standards/docs/scope/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `df258a2ff572`): current acceptance set `AC-001` to `AC-053` without
  `AC-024`, `AC-025` and `AC-047`, which are retired (replaced by `AC-046`,
  `AC-047` and `AC-052`). New since the last pass: `AC-050` to `AC-053`.
  Technical design
  `.standards/docs/specs/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `f0d4ae79e2d1`): "Symbols on every page", "Schema rules for table rows
  and text split by language", technical criteria `AC-050` to `AC-052`, and
  `AC-053` with no architectural impact. Development plan (blob `2041023b55e6`,
  `COMPLETE`, `AFTER_IMPLEMENTATION`, `Current Increment: NONE`, `DEV-001` to
  `DEV-026` all `DONE`). Verification report (blob `2aa4f44467ee`, `REVERIFY`,
  `COMPLETE`, `Assessment Purpose: FULL`). Implementation review
  `.standards/docs/reviews/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b/implementation.md`
  (blob `fabb538259ac`, `COMPLETE`, later dependencies `AC-037`, `AC-043`,
  `AC-048`, `AC-053` on Documenter). Documentation record
  `.standards/docs/documentation/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `035b8f46d35d`, `COMPLETE`). Context `.standards/CONTEXT.md` (blob
  `3fb5c1416883`, unchanged). `artifacts/issues_to_fix.md` (blob
  `fbdc2a884e45`). This report before this pass: blob `f083297ebc8c`.
- Repository: `HEAD` `48f732f` on `tz6/issues-to-fix`, clean apart from this
  report. Cycle range `e36f414..HEAD`, as the other records use it. Since the
  implementation review's content (`48ae3e7`): `bcea2ce` (workflow records) and
  `48f732f` (two guides, the documentation record, `STATE.md` and the issues
  file). No file under `src/`, `tests/`, `scripts/`, `examples/`, `.github/`,
  `pyproject.toml`, `uv.lock` or `justfile` changed after `48ae3e7`
  (`git diff 48ae3e7 HEAD --stat` on those paths, empty).
- Code read in this pass (blob prefixes): `extracting/prompts.py` `e8b29feac9ba`
  (`_RULES_LAST`: Text paragraph, field line, "The whole page";
  `_SPELLING_GUIDE`; `_rules`, which adds `_RULES_LAST` for every page and the
  guide paragraphs only when guided), `proposing/prompts.py` `f061faf1142a`
  ("Text printed more than once").
- Guides read against that code: `guides/page-extraction.md` `438bf960ba90`
  ("What you get", "The spelling guide"), `guides/domain-schema.md`
  `774e45922f02` ("Text printed more than once"), and a grep of every guide for
  symbol, check box, pointer, arrow and whole-text wording.
- `artifacts/issues_to_fix.md` at `48f732f`: the user's "After the fix" notes
  for issue 28 and "After the second fix" for issue 25, read as the user's own
  real-run results. The same commit reflowed that file's lines; the wording is
  the user's and the file is outside the deliverable.
- Environment: macOS (Darwin 27.2, arm64), Python 3.13.9 in the repository's
  `.venv` (from the unchanged `uv.lock`), uv with
  `UV_CACHE_DIR=$TMPDIR/uv-cache` and `--offline`, Node with the existing
  `docs/node_modules`.
- Project references loaded: `NONE` (`.standards/project-references/` is
  absent). User style `tony` loaded from
  `.standards/user-styles/reviewer/tony.md`.
- Included: the two guide changes and every guide sentence on symbols, field
  prompts and the whole-text field; the prompt text they describe; the earlier
  passes' conclusions against current content. Excluded from fresh reading: code
  unchanged since the second pass, whose reads and the reruns below still apply.
- Session visibility: this chat holds none of the authoring conversations the
  agent can see. Client session and model metadata are not available, so
  freshness and model independence are not certified.

Second pass (on `1e372fd`), kept for history: scope `ced38a81134f`, design
`56db3d07e1fb`, plan `9c29b2f74f26`, verification `32ceb1c3e0fd`, implementation
review `9750fdb14a82`, documentation `925409b37b7b`; result `COMPLETE`, F-001
and F-002 resolved, forward handoff to `SYNCHRONIZING`.

First pass (on `210159a`), kept for history: scope `9ed5f961132e`, design
`2c38c0b971ea`, plan `85b1badf1b44`, verification `d35c89c79acd`, implementation
review `45d7af681427`, documentation `dd80a2a0deea`; result `BLOCKED` with F-001
and F-002, routed to `SCOPING`.

## Contract and Evidence Assessment

Tester evidence is the verification report's Acceptance Evidence table, run on
`9d2c6d4` plus the test change committed unchanged in `48ae3e7`. Documenter
evidence is the documentation record. Reviewer diagnostics are under Checks and
Results.

| Obligation / criterion                                               | Assessed evidence                                                                                                                           | Current disposition                                    |
| -------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------ |
| AC-001 / probe agreement                                             | Tester test; `outputs.md` read against the rule in the first pass; both unchanged                                                           | Supported                                              |
| AC-002, AC-003 / survey prompt                                       | Tester inspection; no setting or output of their own, so no guide text needed                                                               | Supported                                              |
| AC-004, AC-005 / spelling guide                                      | Tester tests; `_SPELLING_GUIDE` read; `page-extraction.md` "The spelling guide" keeps the character and count rules                         | Supported                                              |
| AC-044 / symbols the stored text lacks                               | Tester test (corrected); guide sentence read in `_SPELLING_GUIDE`; `page-extraction.md` states the same sentence                            | Supported                                              |
| AC-050 / symbols on every page                                       | Tester tests (new and corrected); Text paragraph and "The whole page" read; `_rules` adds `_RULES_LAST` for every page                      | Supported                                              |
| AC-051 / a field's prompt keeps its symbols                          | Tester executed inspection; field line read in `_RULES_LAST`                                                                                | Supported                                              |
| AC-006 / guide setting                                               | Tester tests; `configuration.md`, `reruns.md`, `costs.md`, `faq.md`                                                                         | Supported                                              |
| AC-045 / guide-off rules without lines                               | Tester tests; `_rules(guided=…)` read; `page-extraction.md` guide-off paragraph                                                             | Supported                                              |
| AC-007, AC-008, AC-009, AC-010 / notation                            | Tester tests and inspection; Notation paragraph unchanged; "Notation and ruby"                                                              | Supported                                              |
| AC-011, AC-012, AC-013, AC-014, AC-015 / extraction checks and hints | Tester tests; guides read against the code in the first pass; both unchanged                                                                | Supported                                              |
| AC-016, AC-017, AC-018 / caption lists                               | Tester tests; `page-extraction.md`, `assembly.md`                                                                                           | Supported                                              |
| AC-019, AC-020 / page breaks                                         | Tester tests; `page-breaks.md`                                                                                                              | Supported                                              |
| AC-021, AC-022, AC-023, AC-026, AC-027 / schema                      | Tester tests and inspection; `DEV-026` changed only the whole-text sentence; `domain-schema.md`, `outputs.md`                               | Supported                                              |
| AC-046 / schema table rows                                           | Tester executed inspection; "Table rows" unchanged since the second pass; `domain-schema.md` table-row bullet                               | Supported                                              |
| AC-052 / whole-text field                                            | Tester executed inspection; "Text printed more than once" read; `domain-schema.md` names the same five examples                             | Supported                                              |
| AC-028, AC-029 / merge order                                         | Tester tests; `projection.md`                                                                                                               | Supported                                              |
| AC-030 / window-own `required`                                       | Tester tests; implementation review F-001 and F-002 resolved; projection validators unchanged                                               | Supported                                              |
| AC-031, AC-032 / projection prompt                                   | Tester inspection; `_TABLE_ROWS` unchanged; `projection.md` "What is sent"                                                                  | Supported                                              |
| AC-033, AC-034, AC-035 / coverage                                    | Tester tests; `projection.md`, `command-line.md`                                                                                            | Supported                                              |
| AC-049 / projection output on OpenAI                                 | Tester test on the request bodies; second pass's reads of `structured_output` and both agents; unchanged since                              | Supported                                              |
| AC-036 / no regressions                                              | Tester `just lint` and `just test`; Reviewer reruns on `48f732f` (below)                                                                    | Supported                                              |
| AC-037 / user guides                                                 | Documentation record; earlier reads; the moved symbol sentence leaves the setting's description right                                       | Supported. Implementation review's dependency resolved |
| AC-038, AC-039, AC-040, AC-041, AC-042 / retry rule                  | Tester tests; `DEV-025` and `DEV-026` add no check and change no strictness                                                                 | Supported                                              |
| AC-043 / retry rule in the guides                                    | Documentation record; `models-and-providers.md` unchanged and still accurate                                                                | Supported. Implementation review's dependency resolved |
| AC-048 / changed rules in the guides                                 | Documentation record; `page-extraction.md` (spelling guide, guide-off paragraph), `domain-schema.md`, `projection.md` read against the code | Supported. Implementation review's dependency resolved |
| AC-053 / symbol rules in the guides                                  | Documentation record; `page-extraction.md` "What you get" read against `_RULES_LAST` and `_rules`                                           | Supported. Implementation review's dependency resolved |
| Constraints: versions, compatibility, process words, tony            | Grep of lines added since `bcea2ce` under `docs`, `src`, `scripts`, `examples`; no code change since `48ae3e7`                              | Supported: no version change, no compatibility code    |

Retired `AC-024`, `AC-025` and `AC-047` are history only; `AC-046` and `AC-052`
replace them.

What the new and changed rows rest on:

- `AC-050`: the Text paragraph of `_RULES_LAST` ends "Write every symbol the
  image shows, with the character the image shows, such as a check box, an
  arrow, a pointer or a star drawn as a graphic." `_rules` appends `_RULES_LAST`
  before the guided or unguided paragraph, so every request gets it. "The whole
  page" still says "Ignore drawn lines and rules, such as the line above
  footnotes".
- `AC-051`: the field line ends "The prompt keeps the symbols printed with it,
  such as a pointer to the entry space." before "A choice field lists its
  options."
- `AC-052`: the proposal's whole-text sentence names "a heading, a title, a
  label, a table cell or a figure's text"; the rest of the paragraph is as the
  second pass read it.
- `AC-053`: `page-extraction.md` "What you get" says the instructions ask the
  model to write every symbol the image shows, with the character the image
  shows, naming a check box, an arrow, a pointer and a star drawn as a graphic,
  on every page with or without the spelling guide; that drawn lines and rules
  are left out; and that a field's `prompt` keeps the symbols printed with it,
  such as a pointer to the entry space. Each clause matches the prompt text
  above. "The instructions ask" is accurate, since the prompt asks and the
  model's output can still vary.
- `AC-048` after the move: "The spelling guide" keeps "A symbol the stored text
  lacks, such as a check box, an arrow or a star drawn as a graphic, is still
  written, with the character the image shows.", word for word with
  `_SPELLING_GUIDE`, and drops the every-symbol sentence the code also moved.
  The guide-off paragraph is unchanged and still right: those instructions now
  carry the symbol and field-prompt sentences, which "What you get" states for
  every page. `domain-schema.md` names the same five examples as the prompt.
- No other guide sentence contradicts the new text. The grep finds "symbol" in
  `faq.md` (the guide decides each character, still true on a guided page) and
  `page-extraction.md` "Pictures inside tables" (checkboxes under 18 points left
  out of the image comparison, a different rule); "pointer" elsewhere means a
  JSON Pointer.
- The user's real runs recorded in `artifacts/issues_to_fix.md` after the fixes
  agree with the intent: both forms keep their pointers in two runs each (issue
  28), and headings get a whole-text field, with four single-language texts
  still without one, which the user kept as is (issue 25). These are the user's
  checks, not acceptance evidence.

## Checks and Results

All from the repository root on `48f732f` with a clean tree, 2026-12-15, unless
noted.

- `node .standards/bin/check.mjs` at entry: 4 problems, all in this report
  (`COMPLETE` without `AC-050` to `AC-053`). Fixed by this pass; result before
  handoff under Progress and Conclusion.
- `.venv/bin/pytest --numprocesses auto -q -p no:cacheprovider`: 585 passed, 71
  warnings, exit 0.
  `.venv/bin/pytest -q -p no:cacheprovider --doctest-modules src`: 100 passed, 1
  skipped. Coverage and the badge were not written; Tester's `just test` covers
  those.
- `.venv/bin/ruff check --no-fix examples scripts src tests`: "All checks
  passed!". `ruff format --check`: 154 files already formatted. `ty check`: "All
  checks passed!". `interrogate --generate-badge "$TMPDIR" …`: passed, 100.0%,
  badge written outside the repository.
- `uv run --locked --offline python scripts/generate_reference_docs.py`: "Wrote
  21 reference pages". Then
  `uv run --locked --offline prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  (outside the sandbox, which blocks `~/.cache/prek/prek.log`): "Markdown: 0
  file(s) formatted" on a rerun, and `git status --short` empty, so the
  reference pages match the code. The script's exit 1 came from its closing
  STANDARDS check, which reported only this report's 4 problems.
  `prek run markdownlint-cli2 --all-files` (outside the sandbox): Passed.
- `docs/`: `pnpm run build`: build complete. `pnpm run check-links`: "Checked
  local links and fragments in 44 HTML pages.", so the new `#the-spelling-guide`
  link resolves. `pnpm install` not run.
- Grep of the lines added since `bcea2ce` under `docs`, `src`, `scripts` and
  `examples` for `PROMPT_VERSION`, `PROBE_VERSION`, `schema_version`, step,
  acceptance and finding IDs, `STANDARDS`, the issues file, issue numbers,
  "backward", "legacy", "deprecat", "alias", "wins over" and British spellings:
  no match.
- Not run: the wheel build, `scripts/smoke_installed_wheel.py` and Python 3.14,
  which CI runs. No packaging, dependency or entry-point file changed in the
  cycle since the reviews that ran on it, so this is not material here. No
  request to a provider.
- Superseded: the second pass's runs on `1e372fd` (584 passed; lint, reference
  pages, docs build clean), replaced by the runs above.

## Findings

No material findings in this pass. The two findings from the first pass stay
resolved.

### F-001 — The schema and projection rules for a full-width table row contradict each other

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `SCOPER` `FailureType`: `SCOPING`

- **Reference:** scope (blob `9ed5f961132e`), `AC-024` and `AC-032`;
  `src/pydelity/proposing/prompts.py:539-544` (blob `d6c0e4d6e328`);
  `src/pydelity/projecting/prompts.py:194-201` (`_TABLE_ROWS`, blob
  `082cc577f062`); issue 26 in `artifacts/issues_to_fix.md`.
- **Failure case:** a table row whose only cell spans all columns, such as a
  group label. The schema prompt said a covered cell repeats the spanning cell's
  text; the projection prompt said the row stays one cell. In the saved
  Afrikaans run one window gave `["MONDELING"]` and another six copies of
  "ORAL".
- **Impact:** two tables of one kind came out in different shapes in one
  `domain.json`.
- **Evidence:** the two prompt paragraphs and the saved run, recorded in the
  first pass.
- **Smallest correction:** Scoper settles one rule in both conditions; the
  design, prompts, tests and guides follow.
- **Reassessment:** resolved in the second pass. Scoper retired `AC-024` for
  `AC-046`, which adds that a row whose only cell spans the whole table stays
  one cell, as `AC-032` says. The proposal's "Table rows" ends its rules with
  the same sentence `_TABLE_ROWS` uses, word for word, and both guides state one
  rule. In this pass `DEV-026` changed only the whole-text sentence of the
  proposal prompt, `_TABLE_ROWS` is unchanged, and the guides' table-row text is
  unchanged, so the resolution stands.

### F-002 — The spelling guide makes extraction drop printed symbols the stored text lacks

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `SCOPER` `FailureType`: `SCOPING`

- **Reference:** scope (blob `9ed5f961132e`), work item 2's intent, `AC-004` to
  `AC-006`; `src/pydelity/extracting/prompts.py` `_SPELLING_GUIDE` and `_rules`
  (blob `33e4ab06c4db`); issue 24 in `artifacts/issues_to_fix.md`.
- **Failure case:** with the guide on, two runs of the 1950 Form 1040 lost every
  ☐ and → that the stored text lacks; a scan with no guide lines, which still
  got the guide's paragraphs, lost most ▶.
- **Impact:** printed content that 0.7.1 kept was lost by default, and no hint
  showed it.
- **Evidence:** saved-run symbol counts and the PDF's stored text, recorded in
  the first pass.
- **Smallest correction:** Scoper decides with the user how the guide's rules
  treat a symbol the stored text lacks, and whether a page with no guide lines
  gets the guide's paragraphs.
- **Reassessment:** resolved in the second pass by `AC-044` and `AC-045`. In
  this pass the every-symbol rule moved from the guide paragraph into the Text
  paragraph every page gets (`AC-050`, blob `e8b29feac9ba`), which also covers
  the scans issue 28 describes; the guide paragraph keeps its sentence on a
  symbol the stored text lacks. The user's real runs after the fix kept the
  symbols on both issue PDFs, two runs each, as recorded in the issues file. The
  resolution stands.

## Questions, Limitations, and Later Dependencies

- Real-run behavior varies from run to run, as issue 28 records. The user's runs
  after the fix are their own checks, outside acceptance; every condition is
  about prompt text, code paths and guides, which the evidence covers. Not
  material.
- Issue 25's user note says four single-language texts in the Afrikaans run
  still have no whole-text field, and the user kept that as is. `AC-052` asks
  for prompt text, which is in place; the scope's non-goals leave the rest out.
  Not material.
- On a guided page the Text paragraph says to write a symbol "with the character
  the image shows", while the guide paragraph says the guide decides which
  symbol each character is (`AC-005`). The implementation review records why
  this is not a finding: the scope sets both wordings and the guide paragraph is
  the narrower, later rule. The guides state both as the code does. Not
  material.
- `request_sizes`' guide sizing has no test, as Tester and implementation review
  record. Not material: a cost-estimate detail, not an acceptance condition, and
  `DEV-025` changed only the text it measures.
- `artifacts/issues_to_fix.md` keeps a stray `vvvvvvv` at the end of issue 28's
  "After the fix" note, as the documentation record says. It is the user's file,
  outside the deliverable. Not material.
- Not run by Reviewer: wheel build, installed-wheel smoke test, Python 3.14. Not
  material, as under Checks and Results.
- Later dependencies: `NONE`. The implementation review's `AC-037`, `AC-043`,
  `AC-048` and `AC-053` are resolved by the Documenter's guides, checked above.
- Blocking user question: `NONE`.

## Progress and Conclusion

- First pass (on `210159a`): raised F-001 and F-002, both `SCOPING`, routed as
  an earlier recovery frame 1. Second pass (on `1e372fd`): both resolved, gate
  passed, forward handoff to `SYNCHRONIZING`.
- Current frame 1, opened from `SYNCHRONIZING` for the user's rework: Scoper
  added `AC-050` to `AC-053` and retired `AC-047` for `AC-052` (`42d7564`),
  Architect added build steps 15 and 16 (`8c52c1f`), Developer built `DEV-025`
  and `DEV-026` (`9d2c6d4`), Tester reverified in full (`48ae3e7`),
  implementation review passed (`bcea2ce`), and Documenter updated two guides
  (`48f732f`).
- This pass: compared every input with the identities the other records
  assessed; reconciled the whole current acceptance set, including four new and
  one more retired ID; read the prompt text behind `AC-050` to `AC-052` and how
  `_rules` sends it; read both guide changes and grepped every guide for
  conflicting wording; reran the suite, doctests, ruff, `ty`, interrogate,
  reference pages, markdownlint, the docs build and the link check. No new
  finding.
- Full Verification Boundary: the plan is `COMPLETE` with all 26 steps `DONE`
  and `Current Increment: NONE`, and the verification report is `COMPLETE` with
  `Assessment Purpose: FULL` for the source and tests `HEAD` still holds.
- Inputs rechecked just before marking this report `COMPLETE`: `HEAD` still
  `48f732f`, and nothing but this report changed.
- Gate: passes. No open finding, material gap, later dependency or blocking
  question. Every current acceptance condition and technical criterion has
  current evidence. This state is frame 1's `RerunThrough`, so the next step is
  to pop the frame and resume `SYNCHRONIZING`.
- Summary: the work can go back to synchronization. Every page's instructions
  now ask the model to write symbols drawn as graphics, scans included, and a
  form field's prompt keeps its printed symbols. The schema prompt names
  headings, titles and labels for the whole-text field. The guides say exactly
  this, and every test and check passes. Your own runs after the fix kept the
  pointers on both forms. Not checked here: model output on other PDFs, which
  only real runs show. Passing this review doesn't finish the cycle;
  synchronization and your sign-off come next.
