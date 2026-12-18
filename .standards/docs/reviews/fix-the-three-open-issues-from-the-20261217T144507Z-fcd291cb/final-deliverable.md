<!-- STANDARDS
Artifact: REVIEW
Cycle: fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb`
`ReviewKind`: `FINAL_DELIVERABLE` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Entry: `FORWARD` from `DOCUMENTING`, recovery inactive, no
  outstanding obligations, `BlockedOn` `NONE`, `PendingVerificationCadence` and
  `BaselineReconciliation` `NONE`.
- Contract and records (git blob, first 12 characters): scope `de9ecaf46325`,
  architecture `b726f2c0e1f2`, development plan `7e9524421932` (`COMPLETE`),
  verification report `d8e71a83026b` (`COMPLETE`, `FULL`), implementation review
  `c3595a246ee4` (`COMPLETE`), documentation record `c87606d5d2e6`
  (`COMPLETE`), `.standards/CONTEXT.md` `e424dd34f19f`. Each matches the
  identity the later records recorded for it.
- Current acceptance set: `AC-001` to `AC-011`, `AC-013`, `AC-014`, `AC-016` to
  `AC-024`, `AC-026` to `AC-032`. Retired and not assessed as obligations:
  `AC-012`, `AC-015`, `AC-025`.
- Range: HEAD `29d73d2`, working tree clean at start apart from this report.
  Since the implementation review's HEAD `452d29c`, the only changes outside
  `.standards/` are the four guides and the decisions file (`29d73d2`). `src/`,
  `tests/`, the generated reference pages, `pyproject.toml`, `uv.lock`,
  `justfile`, `scripts/`, `examples/` and `.github/` are unchanged, so `src/`
  still equals `db90d62` and `tests/` and the reference pages `799be6c`.
- Documents assessed (git blob, first 12): `artifacts/decisions_and_backlog.md`
  `0585bf6aa795`; under `docs/src/content/docs/guides/`: `page-extraction.md`
  `541edeb6538a`, `page-breaks.md` `2c0f8794b02c`, `assembly.md`
  `345b5e2bf040`, `outputs.md` `f93fe10ed9df`. Reference pages under
  `docs/src/content/docs/reference/`: `page-json.md` `7cd80acf0138`,
  `page-break-json.md` `5a8aef05ad88`, `page-break-checks.md` `b3c2a83bb6c7`,
  `extraction-checks.md` `a5d1d0966b45`, `document-json.md` `7d43a419eefb`,
  `assembly-checks.md` `0d8b692e7fbb`. All match the documentation record.
- Source read to check the guides: `extracting/prompts.py` (`_RULES_LAST`
  `Captions.` paragraph), `extracting/validators.py` (`check_captions`),
  `extracting/extraction.py` (`_item`), `verifying/prompts.py` (`Roles.`,
  `Nested lists.`, `Captions across the break.`), `verifying/validators.py`
  (`_caption_link_problems`, `check_caption_links`, `_join_role_problems`,
  `_new_entry_problems`, `_caption_link_differences`, `compare_verdicts`),
  `assembling/prompts.py` (`_OUTLINE_RULES`), `assembling/chains.py`
  (`_caption_link_item_problem`, `_caption_link_problem`, `_caption_links`,
  `_piece_shift`, `_shift_problem`, `level_shifts`, `link_captions`),
  `report/html.py` (item meta, break card, break labels, piece lines, unit
  meta).
- Acceptance run evidence reused from the verification report and the
  implementation review: `pydelity-output/machakos_county_2026_cfsp_fixes2/`
  (run `20261217T230935Z-b51c3b42`, git-ignored, this machine only). Not
  re-inspected here, since nothing it depends on changed.
- Environment: macOS, Python 3.13.9 in `.venv` (editable install), Node and
  pnpm from `docs/node_modules`.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Session: a fresh conversation with no authoring history for this cycle's
  artifacts. The authoring sessions' model metadata is not available, so no
  model comparison is claimed.

## Contract and Evidence Assessment

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001, AC-002, AC-003, AC-004 / Decision 1 | Implementation review rows for these IDs; verification report (`COMPLETE`, `FULL`); prompts and `_OUTLINE_RULES` reread here | Supported. Source, tests and evidence unchanged since that review. |
| AC-005, AC-006, AC-007, AC-008, AC-009, AC-010 / Decision 2, Readers | Implementation review rows; verification report; `check_captions`, `check_caption_links`, `compare_verdicts`, `_caption_links`, `link_captions` reread here | Supported. Unchanged since that review. |
| AC-011, AC-013, AC-014, AC-027, AC-028, AC-029, AC-030, AC-031 / Decisions 3 and 4 | Implementation review rows; verification report; `_new_entry_problems`, `_join_role_problems`, `_piece_shift`, `_shift_problem`, `level_shifts` reread here | Supported. Unchanged since that review. |
| AC-016, AC-017, AC-018 | Implementation review rows (provider tests, report test, lint and tests on 3.13 and 3.14, badge); Reviewer test run below | Supported. The suite passes again on HEAD with the same count; dependencies, configuration and badge unchanged. |
| AC-019, AC-020, AC-021, AC-022, AC-023, AC-024 | Verification report and implementation review checks of run `20261217T230935Z-b51c3b42`, with the user's recorded review and acceptance | Supported. The run's source equals HEAD's `src/`, and nothing it depends on changed. |
| AC-032 / guides: section titles | `page-extraction.md` "What you get" heading paragraph; `assembly.md` "The outline" and section-path sentence | Supported. Matches `_RULES_LAST` (heading even when its section holds only the item it names, `caption_of` null, a line that only names a nearby item stays a caption) and `_OUTLINE_RULES` (node, `left_out` for a box title or a table or figure title inside a section). |
| AC-032 / guides: captions across a break | `page-extraction.md` `caption_of_page` paragraph and check sentence; `page-breaks.md` "What you get", "Captions across a break", checks paragraph, "Judge each break twice"; `assembly.md` `caption_of` order and the `verdict_not_applied` bullet; `outputs.md` item meta, break card, unit card | Supported. Each statement matches the rules text, `check_captions` (strict for a non-caption that sets it), `check_caption_links` (strict and non-strict failures), `compare_verdicts` (links compared before the `continues` returns), `_caption_link_problem` (the skip reasons listed), `link_captions` (own-page units first, each unit once) and `report/html.py`. |
| AC-032 / guides: sub-list under the entry before a break, nested depth | `page-breaks.md` `level_change` bullet and "Lists across a break"; `assembly.md` entry `level`, "Lists across pages" with its limits, `verdict_not_applied` bullets | Supported. Matches `Nested lists.`, `_new_entry_problems` (strict above 1, non-strict too far out, skipped when the end opens its page), `_piece_shift`, `_shift_problem` and `level_shifts`. The worked example is generic. |
| AC-032 / guides: one role per piece | `page-breaks.md` "Roles across a break", checks paragraph; `assembly.md` `verdict_not_applied` bullet | Supported. Matches `Roles.` and `_join_role_problems` (strict, furniture left to `furniture`). |
| AC-032 / reference pages match the code | Regenerated in a scratch copy and compared with the committed pages (below); terms present in `page-json.md`, `page-break-json.md`, `page-break-checks.md`, `extraction-checks.md`, `document-json.md` | Supported. Same words in all 21 pages; the only difference is Prettier's line wrapping. |
| AC-026 / decisions file | `artifacts/decisions_and_backlog.md` diff | Supported. **Open issues** lists none; new **Rules and decisions** subsection records the user's choices and the four design choices the architecture names, each with what was rejected; **Postponed work** extends the non-consecutive pages item and adds within-page list levels. |
| Earlier dependencies | Verification report rows AC-032 and AC-026 (`PENDING (Documenter)`); implementation review later dependencies | Resolved by the documentation above under the same IDs. |
| Docs site | `pnpm run build`, `pnpm run check-links` (below) | Supported. Every new anchor and cross-guide link resolves. |

User style `tony` (backwards compatibility): no added guide line mentions older
files, earlier versions, aliases, migrations or fallbacks, and the decisions
file adds no compatibility promise.

## Checks and Results

Run 2026-12-17 in the repository root on HEAD `29d73d2`:

- Read the five document diffs `6644744..29d73d2` and compared each statement
  with the source listed above.
- `git archive HEAD scripts docs/src/content/docs/reference` into
  `$TMPDIR/refcheck`, then `.venv/bin/python -I scripts/generate_reference_docs.py`
  there: exit 0, "Wrote 21 reference pages". Word-by-word comparison with the
  committed pages, ignoring table separator rows and Markdown escapes: 20 pages
  identical, `schema-checks.md` identical once whitespace is removed (Prettier
  wraps a JSON list). Establishes that the reference pages match the code. The
  repository's files were not touched.
- `pnpm run build` in `docs/`: exit 0, 44 pages built. `pnpm run check-links`:
  exit 0, "Checked local links and fragments in 44 HTML pages." `git status`
  afterwards: clean apart from this report.
- `COVERAGE_FILE=$TMPDIR/.coverage .venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`:
  652 passed, 71 warnings, 42 s. Same count as the implementation review.
- Scan of the 229 added guide lines for process terms (the PDF's name, "annex",
  cycle, AC or DEV IDs, dates), compatibility wording, British spellings and
  semicolons: none found.
- Reused without rerunning: Documenter's `just lint` (Prettier, markdownlint,
  ruff, ty, interrogate, zizmor, `check.mjs`) on the same saved documents, whose
  hashes still match; the implementation review's doctest, coverage and lint
  runs and Tester's Python 3.14 runs and acceptance-run checks, since `src/`,
  `tests/`, dependencies and configuration are unchanged since them.

## Findings

**No material findings.**

## Questions, Limitations, and Later Dependencies

- Later dependencies: `NONE`. The two earlier ones (`AC-032`, `AC-026`, owner
  Documenter) are resolved by the evidence above.
- Not material, recorded under the user's major-issues-only rule:
  - The documentation record says the reference pages describe `CaptionLink`.
    They describe its fields under `verdict.caption_links[]` and do not name the
    class. The record's claim is loose; the pages are correct.
  - The decisions file says the contents-page alternative was rejected "since
    no contents entry lists a sub-title". The design's reason is narrower: the
    contents page did not list Annex V's sub-title. The rejection stands either
    way.
  - The assembly guide does not say that when one list item starts two pieces,
    only the first sets its depth (`level_shifts`). No acceptance condition
    needs it.
- No blocking question.

## Progress and Conclusion

- Assessment complete. Inputs were rechecked immediately before this
  conclusion: HEAD `29d73d2`, clean tree apart from this report, every hash as
  listed.
- The final review gate passes: every current AC and technical criterion has
  current evidence, the earlier Documenter dependencies are resolved, the
  documents match the code and build cleanly, and no material finding or gap
  remains.
- Plain-language summary: the work can move on to Synchronizer. The guides now
  explain how pydelity treats a section title that names its table, how it
  links a caption to a table or figure on the next or previous page, and how it
  keeps a nested list's depth across a page break, and what each looks like in
  the outputs and the report. Everything they say matches the code. The
  reference pages match the code, the docs site builds with no broken links,
  the tests still pass, and the decisions file lists no open issues and records
  the new rules. Not rechecked here: the Machakos run itself, which earlier
  reviews checked and which nothing has changed since. Passing this review does
  not finish the cycle.
- Handoff: Synchronizer, `FORWARD`.
