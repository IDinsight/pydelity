<!-- STANDARDS
Artifact: REVIEW
Cycle: investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b`
`ReviewKind`: `FINAL_DELIVERABLE` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

Current pass (second final review, after recovery frame 1 closed):

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Entry by `RESUME` from `DOCUMENTING`: frame 1 (`From`
  `REVIEWING_FINAL`, `Owner` `SCOPING`, `ResumeAt` `REVIEWING_FINAL`,
  `RerunThrough` `DOCUMENTING`) popped at its boundary. Recovery inactive, no
  outstanding obligations, `BlockedOn: NONE`, `PendingVerificationCadence` and
  `BaselineReconciliation` `NONE`. `STATE.md` at entry: blob `d10173f895a5`.
- Scope
  `.standards/docs/scope/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `ced38a81134f`): current acceptance set `AC-001` to `AC-049` without
  `AC-024` and `AC-025`, which are retired (replaced by `AC-046` and `AC-047`).
  New since the first pass: `AC-044` to `AC-049`; the Goal, Non-goals and work
  items 2, 6 and 7 name issues 24 to 27. Technical design
  `.standards/docs/specs/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `56db3d07e1fb`). Development plan (blob `9c29b2f74f26`, `COMPLETE`,
  `AFTER_IMPLEMENTATION`, `Current Increment: NONE`, `DEV-001` to `DEV-024` all
  `DONE`). Verification report (blob `32ceb1c3e0fd`, `REVERIFY`, `COMPLETE`,
  `Assessment Purpose: FULL`). Implementation review
  `.standards/docs/reviews/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b/implementation.md`
  (blob `9750fdb14a82`, `COMPLETE`, later dependencies `AC-037`, `AC-043`,
  `AC-048` on Documenter). Documentation record
  `.standards/docs/documentation/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (blob `925409b37b7b`, `COMPLETE`). Context `.standards/CONTEXT.md` (blob
  `3fb5c1416883`, unchanged). `artifacts/issues_to_fix.md` (blob
  `8d91ea469653`). This report before this pass: blob `5d2bb831ce5e`.
- Repository: `HEAD` `1e372fd` on `tz6/issues-to-fix`, clean apart from this
  report. Cycle range `e36f414..HEAD`, as the other records use it. Since the
  first pass (`210159a`): `62599b9`, `e8e7eb5`, `f88cb38` (code, `DEV-022` to
  `DEV-024`), `139eff8` (tests), `1e372fd` (three guides), and the scope,
  design, issues-file and workflow-record commits. No file under `src/`,
  `tests/`, `scripts/`, `examples/`, `pyproject.toml`, `uv.lock` or `justfile`
  changed after `139eff8`, the content Tester and implementation Reviewer
  assessed (`git diff --stat 139eff8..HEAD`, empty for those paths).
- Code read in this pass (blob prefixes): `extracting/prompts.py` `1b15f88433cd`
  (`_SPELLING_GUIDE`, `_HINTS_WITH_GUIDE`, `_page_text`, `_rules(guided=…)`,
  `extract_page`, `verify_page`), `extracting/llm.py` `07a8b2ae86a0` (both
  callers), `extracting/text_layer.py` `guide_lines`, `extracting/extraction.py`
  `9f0b2bd3c4aa` (`request_sizes`, `_guide_chars`), `proposing/prompts.py`
  `ebdb16edca04` ("Text printed more than once", "Table rows"),
  `projecting/prompts.py` `082cc577f062` (`_TABLE_ROWS`), `projecting/agents.py`
  `95e19a51e898`, `providers/factory.py` `630966d8e9ff`, and every
  `structured_output(` call in `src/pydelity`. Tests read:
  `tests/pydelity/extracting/test_extraction.py` `dd1f8a0bb7ef` and
  `tests/pydelity/projecting/test_projection.py` `6b30ff72c0dc` (the `139eff8`
  changes).
- Guides read against that code: `guides/page-extraction.md` `72c5cc04fff9`,
  `guides/domain-schema.md` `b4597e105ff2`, `guides/projection.md`
  `57625cf27d12`; and, for statements the new code could make wrong, `costs.md`,
  `models-and-providers.md`, `faq.md`, `configuration.md`, `reruns.md`.
- Saved run read without any provider request (gitignored):
  `pydelity-output/ci_wolof_weeks_12_13_gpt`, the user's own run, whose
  projection ran from 21:39 to 21:41 UTC on 2026-12-15, after `f88cb38` (20:55
  UTC).
- Environment: macOS (Darwin 27.2, arm64), Python 3.13.9 in the repository's
  `.venv` (from the unchanged `uv.lock`), pydantic-ai 2.69.0, uv with
  `UV_CACHE_DIR=$TMPDIR/uv-cache` and `--offline`, Node with the existing
  `docs/node_modules`.
- Project references loaded: `NONE` (`.standards/project-references/` is
  absent). User style `tony` loaded from
  `.standards/user-styles/reviewer/tony.md`.
- Included: the three code commits and their callers, the two test changes, the
  three guide changes and every guide statement about the guide's rules, the
  estimate, output formats and table rows; F-001 and F-002 against the corrected
  contract. Excluded from fresh reading: code unchanged since the first pass,
  whose reads and the reruns below still apply.
- Session visibility: this chat holds none of the authoring conversations the
  agent can see. Client session and model metadata are not available, so
  freshness and model independence are not certified.

First pass (on `210159a`), kept for history: scope `9ed5f961132e`, design
`2c38c0b971ea`, plan `85b1badf1b44`, verification `d35c89c79acd`, implementation
review `45d7af681427`, documentation `dd80a2a0deea`; result `BLOCKED` with F-001
and F-002, routed to `SCOPING` as frame 1.

## Contract and Evidence Assessment

Tester evidence is the verification report's Acceptance Evidence table, run on
`f88cb38` plus the tests now committed unchanged in `139eff8`. Documenter
evidence is the documentation record. Reviewer diagnostics are under Checks and
Results.

| Obligation / criterion                                               | Assessed evidence                                                                                                                                      | Current disposition                                    |
| -------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------ |
| AC-001 / probe agreement                                             | Tester test; `outputs.md` read against the rule in the first pass; both unchanged                                                                      | Supported                                              |
| AC-002, AC-003 / survey prompt                                       | Tester inspection; no setting or output of their own, so no guide text needed                                                                          | Supported                                              |
| AC-004, AC-005 / spelling guide                                      | Tester tests; `_SPELLING_GUIDE` read; `page-extraction.md` "The spelling guide"                                                                        | Supported                                              |
| AC-044 / symbols the stored text lacks                               | Tester test (fails before `62599b9`); sentence read in `_SPELLING_GUIDE`; guide text matches                                                           | Supported. Resolves F-002's first part                 |
| AC-006 / guide setting                                               | Tester tests; `configuration.md`, `reruns.md`, `costs.md`, `faq.md`                                                                                    | Supported                                              |
| AC-045 / guide-off rules without lines                               | Tester tests (unit, and an OpenAI run of a page rated `none`); `_rules(guided=bool(guide))` and both `llm.py` callers read; guide text matches         | Supported. Resolves F-002's second part                |
| AC-007, AC-008, AC-009, AC-010 / notation                            | Tester tests and inspection; "Notation and ruby"; `_RULES_LAST` unchanged                                                                              | Supported                                              |
| AC-011, AC-012, AC-013, AC-014, AC-015 / extraction checks and hints | Tester tests; guides read against the code in the first pass; both unchanged                                                                           | Supported                                              |
| AC-016, AC-017, AC-018 / caption lists                               | Tester tests; `page-extraction.md`, `assembly.md`                                                                                                      | Supported                                              |
| AC-019, AC-020 / page breaks                                         | Tester tests; `page-breaks.md`                                                                                                                         | Supported                                              |
| AC-021, AC-022, AC-023, AC-026, AC-027 / schema                      | Tester tests and inspection; `DEV-023` changed no sentence of these rules; `domain-schema.md`, `outputs.md`                                            | Supported                                              |
| AC-046 / schema table rows                                           | Tester executed inspection; "Table rows" read beside `_TABLE_ROWS`; `domain-schema.md` table-row bullet and its link to projection's "What is sent"    | Supported. Resolves F-001                              |
| AC-047 / whole-text field                                            | Tester executed inspection; "Text printed more than once" read; `domain-schema.md`                                                                     | Supported                                              |
| AC-028, AC-029 / merge order                                         | Tester tests; `projection.md`                                                                                                                          | Supported                                              |
| AC-030 / window-own `required`                                       | Tester tests; implementation review F-001 and F-002 resolved; projection validators unchanged                                                          | Supported                                              |
| AC-031, AC-032 / projection prompt                                   | Tester inspection; `_TABLE_ROWS` unchanged; `projection.md` "What is sent"                                                                             | Supported                                              |
| AC-033, AC-034, AC-035 / coverage                                    | Tester tests; `projection.md`, `command-line.md`                                                                                                       | Supported                                              |
| AC-049 / projection output on OpenAI                                 | Tester test on the request bodies; `structured_output` and both projection agents read; implementation review's strict-mode scan; the user's saved run | Supported                                              |
| AC-036 / no regressions                                              | Tester `just lint` and `just test`; Reviewer reruns on `1e372fd` (below)                                                                               | Supported                                              |
| AC-037 / user guides                                                 | Documentation record; first-pass reads; the three changed guides read again                                                                            | Supported. Implementation review's dependency resolved |
| AC-038, AC-039, AC-040, AC-041, AC-042 / retry rule                  | Tester tests; non-strict sites matched to `models-and-providers.md` in the first pass; `DEV-022` to `DEV-024` add no check and change no strictness    | Supported                                              |
| AC-043 / retry rule in the guides                                    | Documentation record; `models-and-providers.md`; step guides now say "with its failures listed"                                                        | Supported. Implementation review's dependency resolved |
| AC-048 / changed rules in the guides                                 | Documentation record; `page-extraction.md`, `domain-schema.md`, `projection.md` read against the code                                                  | Supported. Implementation review's dependency resolved |
| Constraints: versions, compatibility, process words, tony            | Grep of lines added since `210159a` under `src`, `scripts`, `docs`, `examples`; `structured_output`'s new keyword read                                 | Supported: no version change, no compatibility code    |

Retired `AC-024` and `AC-025` are history only.

What the new and changed rows rest on:

- `AC-044`: `_SPELLING_GUIDE` says "Write every symbol the image shows. A symbol
  the stored text lacks, such as a check box, an arrow or a star drawn as a
  graphic, is still written, with the character the image shows." It comes after
  the rule that the guide decides a symbol's character and that the image
  decides how many, so `AC-005` still holds. `page-extraction.md` gives the same
  rule in the same order.
- `AC-045`: `extract_page` and `verify_page` build their rules from
  `bool(guide)`, and both callers in `extracting/llm.py` (`:320`, `:391`) pass
  `guide_lines(page_text, context=context)` for the same page, which is empty
  unless the setting is on, the page is rated `good`, and a line survives
  sanitizing. So a page's two requests always get the same form. Tester's test
  compares whole system messages with the setting-off ones. `page-extraction.md`
  says a page that sends no guide lines with the guide on gets the guide-off
  instructions, which matches. `request_sizes` sizes a page with the guide's
  rules only when `_guide_chars` counts its text, so the guide text "the guide's
  lines and its rules add to each request's size" matches.
- `AC-046`: the proposal's "Table rows" adds "A row whose only cell spans the
  whole table, such as a group label, stays one cell." after the repeat rule and
  asks for "each of these rules, the full-width row included" in the rows' or
  cells' description. `_TABLE_ROWS` ends with the same sentence word for word.
  `domain-schema.md` states it and links to `projection.md#what-is-sent`, where
  the projection text says the same.
- `AC-047`: the whole-text paragraph names "a table cell or a figure's text" and
  lines that alternate between languages; `domain-schema.md` matches.
- `AC-049`: `structured_output(model, output_type, *, strict=None)` passes
  `strict` to `NativeOutput` and ignores it for prompted output. Only the
  projector's and the projection verifier's calls pass `strict=False`; the
  eleven other calls pass nothing, so their requests are unchanged. The default
  `None` is pydantic-ai's own default, not a fallback for older calls, so it is
  not compatibility code. No guide describes how a step asks for its answer's
  format, so the Documenter's no-change outcome is right.

## Checks and Results

All from the repository root on `1e372fd` with a clean tree, 2026-12-15, unless
noted.

- `node .standards/bin/check.mjs` at entry: "STANDARDS check passed.", exit 0.
- `.venv/bin/pytest --numprocesses auto -q -p no:cacheprovider`: 584 passed,
  exit 0. `.venv/bin/pytest -q -p no:cacheprovider --doctest-modules src`: 100
  passed, 1 skipped. Coverage and the badge were not written; Tester's
  `just test` covers those.
- `.venv/bin/ruff check --no-fix examples scripts src tests`: "All checks
  passed!". `ruff format --check`: 154 files already formatted. `ty check`: "All
  checks passed!". `interrogate --generate-badge "$TMPDIR" …`: passed, 100.0%,
  badge written outside the repository.
- `uv run --locked --offline python scripts/generate_reference_docs.py`: "Wrote
  21 reference pages". Then
  `uv run --locked --offline prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  (outside the sandbox, which blocks `~/.cache/prek`): exit 0, after which
  `git status --short` is empty. So the reference pages match the code.
  `prek run markdownlint-cli2 --all-files` (outside the sandbox): Passed.
- `docs/`: `pnpm run build`: 44 pages built. `pnpm run check-links`: "Checked
  local links and fragments in 44 HTML pages.", exit 0, so the new
  `../projection/#what-is-sent` link resolves. `pnpm install` not run.
- Grep of the lines added since `210159a` under `src`, `scripts`, `docs` and
  `examples` for `PROMPT_VERSION`, `PROBE_VERSION`, `schema_version`, step and
  acceptance IDs, `STANDARDS`, the issues file, issue numbers, "backward",
  "legacy", "deprecat", "alias" and British spellings: no match. Grep of the
  guides for "every failure listed", the old whole-cell wording and any
  description of strict or native output: no match.
- Saved run `ci_wolof_weeks_12_13_gpt` (`run.json`): projection on
  `openai:gpt-6.2-astra`, status `completed`, 57 requests, `error` null, 57
  window files; earlier steps reused. Issue 27 was a failure on every OpenAI
  model before the first answer, so this real run supports `AC-049`'s intent. It
  is the user's run, not acceptance evidence; the scope keeps real runs outside
  acceptance.
- Not run: the wheel build, `scripts/smoke_installed_wheel.py` and Python 3.14,
  which CI runs. No packaging, dependency or entry-point file changed in the
  cycle since the implementation review that ran on it, so this is not material
  here. No request to a provider.
- Superseded: the first pass's runs on `210159a` (581 passed; lint, reference
  pages, docs build clean), replaced by the runs above. Its saved-run symbol
  counts stay as the evidence behind F-002's history.

## Findings

No material findings in this pass. The two findings from the first pass are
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
- **Reassessment:** resolved. Scoper retired `AC-024` for `AC-046`, which adds
  that a row whose only cell spans the whole table stays one cell, as `AC-032`
  says (scope blob `ced38a81134f`). The proposal's "Table rows" now ends its
  rules with the same sentence `_TABLE_ROWS` uses, word for word, as the
  exception to the repeat rule, and asks for the full-width row in the
  description (`proposing/prompts.py` blob `ebdb16edca04`); `_TABLE_ROWS` is
  unchanged. Tester's executed inspection shows the sentence in both forms of
  the proposal prompt. `domain-schema.md` (blob `b4597e105ff2`) and
  `projection.md` state one rule. Whether models now follow it on real tables is
  the user's real-run check, outside acceptance.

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
- **Reassessment:** resolved. Scoper added `AC-044` (every symbol the image
  shows is written, also one the stored text lacks) and `AC-045` (a request with
  no guide lines gets the guide-off rules). The guide paragraph now holds that
  rule, and the rules follow the lines a request sends, not the setting
  (`extracting/prompts.py` blob `1b15f88433cd`); Tester's two new tests fail
  before `62599b9` and pass now; `page-extraction.md` (blob `72c5cc04fff9`)
  states both rules. Not shown: whether models now keep the symbols on the issue
  PDFs. No extraction has run since the change (the one later saved run reused
  its pages), and that check is the user's real run, which the scope keeps
  outside acceptance. The text hints still cannot list a dropped symbol; the
  design records this as a known risk, and the scope asks for no check of it.

## Questions, Limitations, and Later Dependencies

- First-pass question on issue 25: settled. Scoper took it into the cycle as
  `AC-047`, which retires `AC-025`; supported above.
- First-pass note on "every failure listed" in `domain-schema.md` and
  `projection.md`: fixed by the Documenter ("with its failures listed").
- Real-run behavior for issues 24 to 26 (symbols kept, full-width rows as one
  cell, whole-text fields used) is not shown by any check here. Not material:
  the scope makes acceptance need no provider request and leaves the issues'
  checks to the user after review; every condition is about prompt text, code
  paths and guides, which the evidence covers.
- `request_sizes`' guide sizing has no test, as Tester and implementation review
  record. Not material: it is a cost-estimate detail, not an acceptance
  condition, and the code matches the design and the guide.
- A page rated `none` reruns when the setting changes, though its requests are
  the same either way. Not material: `AC-006` puts the setting in the page's
  fingerprint, and the guide's "changing it extracts every selected page again"
  is still accurate.
- Not run by Reviewer: wheel build, installed-wheel smoke test, Python 3.14. Not
  material, as under Checks and Results.
- Later dependencies: `NONE`. The implementation review's `AC-037`, `AC-043` and
  `AC-048` are resolved by the Documenter's guides, checked above.
- Blocking user question: `NONE`.

## Progress and Conclusion

- First pass (on `210159a`): raised F-001 and F-002, both `SCOPING`, and routed
  them as recovery frame 1. Scoper added `AC-044` to `AC-049` (`367a468`),
  Architect build steps 12 to 14 (`6135156`), Developer `DEV-022` to `DEV-024`
  (`62599b9`, `e8e7eb5`, `f88cb38`), Tester reverified in full (`139eff8`),
  implementation review passed (`e820786`), and Documenter updated three guides
  (`1e372fd`), where the frame popped and resumed here.
- This pass: compared every input with the identities the other records assessed
  and with this report's first pass; reconciled the whole current acceptance
  set, including six new and two retired IDs; read the three code commits, their
  callers, the two test changes and the three guide changes; checked the
  full-width row rule across both prompts and both guides; reran the suite,
  doctests, ruff, `ty`, interrogate, reference pages, markdownlint, the docs
  build and the link check; read the user's post-fix OpenAI projection run.
  Rechecked F-001 and F-002 against the corrected contract: both resolved.
- Full Verification Boundary: the plan is `COMPLETE` with all 24 steps `DONE`
  and `Current Increment: NONE`, and the verification report is `COMPLETE` with
  `Assessment Purpose: FULL` for the source and tests that `HEAD` still holds.
- Gate: passes. No open finding, material gap, later dependency or blocking
  question. Every current acceptance condition and technical criterion has
  current evidence. Next: forward handoff to `SYNCHRONIZING`.
- Summary: the work can move on to synchronization. The two problems the first
  final review found are fixed. The schema and projection prompts now give one
  rule for a table row whose only cell spans the whole table, and the spelling
  guide tells the model to write symbols the stored text lacks and is left out
  of pages that send no stored lines. Figure text split by language gets a
  whole-text field, and projection now runs on OpenAI models, as the user's own
  run after the fix shows. The guides say all of this, and every test and check
  passes. Not checked here: whether models now keep the symbols on the real
  PDFs, which only the user's runs can show. Passing this review does not finish
  the cycle; synchronization and the user's sign-off come next.
