<!-- STANDARDS
Artifact: REVIEW
Cycle: fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb`
`ReviewKind`: `IMPLEMENTATION` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Entry: `FORWARD` from `TESTING`, recovery inactive, no
  outstanding obligations, `BlockedOn` `NONE`.
- Contract (git blob hashes, first 12 characters): scope `de9ecaf46325`,
  architecture `b726f2c0e1f2`, development plan `7e9524421932` (`COMPLETE`,
  DEV-001 to DEV-008 `DONE`, cadence `AFTER_IMPLEMENTATION`, `Current Increment`
  `NONE`), verification report `d8e71a83026b` (`COMPLETE`, `FULL`, target
  `NONE`), `.standards/CONTEXT.md` `e424dd34f19f`,
  `artifacts/decisions_and_backlog.md` `720c4bd84807`. Scope, design, plan,
  context and decisions file match the identities Tester recorded.
- Current acceptance set: `AC-001` to `AC-011`, `AC-013`, `AC-014`, `AC-016` to
  `AC-024`, `AC-026` to `AC-032`. Retired and not assessed as obligations:
  `AC-012`, `AC-015`, `AC-025`.
- Range: `35cc3d2` (design committed) to HEAD `452d29c`: 14 files under
  `src/pydelity/`, 13 under `tests/`, 9 generated reference pages under
  `docs/src/content/docs/reference/`. `src/` at HEAD equals `db90d62`; `tests/`
  and `docs/` equal `799be6c`; `452d29c` changes only `.standards/`. No change to
  `pyproject.toml`, `uv.lock`, `scripts/`, `examples/`, `justfile` or CI. Working
  tree clean at start, apart from this report.
- Acceptance run: `pydelity-output/machakos_county_2026_cfsp_fixes2/` (run
  `20261217T230935Z-b51c3b42`, git-ignored, this machine only), compared by
  Tester with `machakos_county_2026_cfsp_fixes` and the earlier
  `machakos_county_2026_cfsp`.
- Environment: macOS, Python 3.13.9 in `.venv` (editable install).
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Inspected: the whole source diff, the callers of the changed functions in
  `assembling/assembly.py` (`_plan_chains`, `_with_decisions`, `plan_assembly`,
  `_join_units`), every later reader of `caption_of`, the Gemini end-to-end test,
  and the acceptance run's `run.json`, `document.json`, `domain.json` and the
  break files for 9-10, 17-18 and 74-75. Not re-inspected: every test body (the
  Tester's 18 recorded mutations support their strength), every one of 145 break
  files, and `schema_notes.json` beyond Tester's record.
- Session: a fresh conversation with no authoring history. The authoring
  sessions' model metadata is not available, so no model comparison is claimed.

## Contract and Evidence Assessment

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001, AC-002 / Decision 1 | `extracting/prompts.py` `Captions.` paragraph and `_review` point 5 (both page models get them through `_rules`); Tester's prompt test | Supported. The heading rule and the kept caption rule name no document type, language, script or direction. |
| AC-003 / Decision 1 | `_OUTLINE_RULES` `Left out.` rule, shared by both outline forms; `check_headings` unchanged | Supported. |
| AC-004 / Decision 1 | Existing `section_paths`; acceptance run: tables at 106, 107, 108, 113, 118, 123, 125 end their `section_path` at their own annex or sub-title | Supported. |
| AC-005 / Decision 2 | `AnswerItem` and `Item.caption_of_page`; `check_captions` and `_caption_problems`; `_item` copies the flag only for captions; Tester's validator rows | Supported. A caption with only the flag passes; a non-caption setting it fails strictly. |
| AC-006, AC-007 / Decision 2 | `_caption_links`, `BreakLinks.caption_links`, `link_captions`; Gemini end-to-end test (asserts the caption unit's `caption_of` and the decision's link); chains test for figure then caption | Supported in both directions. |
| AC-008 / Decision 2 | `Captions across the break.` in `VERDICT_RULES` (judge, verifier, decision model); `check_caption_links` strict and non-strict rules; `compare_verdicts` compares links before its early returns | Supported. Each rule in the design is present in code and in Tester's 11 rule rows. |
| AC-009 / Decision 2 | `find_chains` reads only pieces; `link_captions` changes only `caption_of`; furniture link skipped as `verdict_not_applied` | Supported. |
| AC-010 / Readers | Every later reader of `caption_of` (`projecting/prompts.py`, `assembling/prompts.py` outline text form, `report/html.py`) reads `Unit.caption_of` | Supported. |
| AC-011, AC-027, AC-028, AC-029 / Decision 3 | `level_shifts`, `_piece_shift`, `_shift_problem`, `_answer_entry`; four chains list-depth tests with no-issue asserts; acceptance run break 9-10 | Supported. Shifts compose in break order and use the identity of applied pieces, which `apply_verdict` keeps unchanged. |
| AC-013 / Decision 3 | `_answer_entry` changes only the level; marker and text from sources | Supported. |
| AC-014, AC-030 / Decision 3 | `new_entry` bullet and `Nested lists.` paragraph; `_JOIN_FIELDS`, `_new_entry_problems`; `_pair_differences` compares `level_change` | Supported. |
| AC-031 / Decisions 3 and 4 | `level_change` 0 and other joins leave page levels; lead-in rule unchanged; existing tests reused | Supported. |
| AC-014, AC-030, AC-031, AC-024 / Decision 4 | `Roles.` paragraph; `_join_role_problems` (strict, furniture left to `furniture`); `_piece_problem` skips two-role pieces; acceptance run break 74-75 has no piece, `u-p0074-010` is a heading node and `u-p0075-001` sits under it | Supported. |
| AC-016 | Gemini end-to-end; OpenAI and Anthropic tests Tester lists; Tester's schema inspection (no pattern, bound or default; strict-compatible) | Supported. The stand-in does not validate request schemas (Tester limitation, not material: the new fields use the same `Literal \| None`, `int \| None` and object shapes as existing answer fields). |
| AC-017 | `report/html.py` item meta, break card "Caption links", piece "Level change"; Tester's report test | Supported. |
| AC-018 | Reviewer run on 3.13 below; Tester's 3.14 run on the same `src/` and `tests/` | Supported. |
| AC-019 | `run.json`: `completed`, no warnings, `unpriced_requests` 0, $36.26 recorded by step | Supported. Survey and page files reused by the user's choice, as Tester records. |
| AC-020 | `document.json` outline: Annex I to III and Annex VI to VIII (123 to 125; 124's title is printed "Annex VI") top-level like Annex IV; 113 under Annex IV; 118 under Annex V; no `unmatched` entry names an annex | Supported. |
| AC-021 | `document.json` section paths above; `domain.json` `document_sections` 136 to 138 each hold one table, 135 ("4.5") holds none, 143 and 144 hold one table each; user confirmation recorded by Tester | Supported. |
| AC-022 | Break 17-18 links `p0017-005` to `p0018-001`; unit `u-p0017-005` `caption_of` `["u-p0018-001"]` | Supported. |
| AC-023 | Break 9-10 `new_entry` with `level_change` 1; unit `u-p0009-008` on 9 and 10 with entry 10 at level 0 and i. to iv. at level 1 | Supported. |
| AC-024 | User's acceptance of the run on review (2026-12-17), recorded by Tester with the differences it accepts | Supported by the user's recorded review. |
| AC-032 | Reference pages regenerated and committed in `799be6c`; guides not yet updated | Permitted later dependency: Documenter, guides and reference pages checked against the code. |
| AC-026 | `artifacts/decisions_and_backlog.md` unchanged in this cycle | Permitted later dependency: Documenter, decisions file updated. |

User style `tony` (backwards compatibility): the diff adds no alias,
migration, fallback for old files or default kept for old calls. Page files,
verdict files, decision answers and `document.json` gain required fields with
no defaults, as the scope asks.

## Checks and Results

Run 2026-12-17 in the repository root on HEAD `452d29c`, Python 3.13.9
(`.venv`), `COVERAGE_FILE` in `$TMPDIR` so the repository's `.coverage` stayed
untouched:

- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider --cov --cov-report=`:
  652 passed, 71 warnings.
- `.venv/bin/python -m pytest -q --doctest-modules src -p no:cacheprovider --cov --cov-append --cov-report=term`:
  125 passed, 1 skipped; total coverage 95%, matching the committed badge.
- `ruff check examples scripts src tests`: passed. `ruff format --check`: 155
  files already formatted. `ty check examples scripts src tests`: passed.
  `interrogate examples scripts src tests`: 100%. `git status` afterwards shows
  no changed file.
- Diagnostic scripts (scratch, read-only) over the acceptance run's
  `document.json`, `domain.json` and break files 0009-0010, 0017-0018 and
  0074-0075: results as in the table above. `document.json` has no
  `verdict_not_applied` issue.
- Scan of the shipped diff for process mentions (cycle, AC or DEV IDs, dates,
  the Machakos name) and British spellings: none found.
- Reused: Tester's Python 3.14.10 runs (`just test`, `just lint-python`),
  `just docs-reference` with the prettier step, markdownlint and zizmor, and 18
  mutation checks. They ran on the same `src/` (`db90d62`) and `tests/`
  (`799be6c`) as HEAD, and nothing they depend on has changed since, so they
  still apply.

## Findings

**No material findings.**

## Questions, Limitations, and Later Dependencies

- Later dependencies (permitted, owner Documenter): `AC-032` needs the guides
  to describe the four behaviors and the reference pages checked against the
  code; `AC-026` needs `artifacts/decisions_and_backlog.md` updated with the
  open issues removed, the lasting decisions the design lists recorded, and any
  postponed work listed.
- Not material, recorded under the user's major-issues-only rule:
  - A chain whose answer stays split builds its units from single items, so its
    list entries keep page levels and lose a cross-break depth. The design
    accepts this; it happens only after a chain fails every retry, and a
    `chain_split` issue is listed.
  - `level_shifts` gives a `verdict_not_applied` issue for a depth it cannot
    apply while the piece itself still joins the entries. The message says the
    page levels are kept, so the output and the issue agree.
  - The order of `Unit.caption_of` for a caption that names items on both its
    own and the other page is covered by reading `link_captions`, not by a test
    (Tester's limit). No acceptance condition depends on that order.
  - `_INSTRUCTIONS_ALLOWANCE_CHARS` rose from 19,000 to 29,000 after measuring
    the 46 local surveys (largest 28,618, measured by Developer and Tester). It
    feeds the pre-survey cost estimate only and errs high.
  - `run.json` does not record the source commit, so the run's `db90d62` source
    rests on Tester's and the user's record. Survey and page extraction code are
    unchanged since `537863f`, and page-break to projection code matches HEAD.
- No blocking question.

## Progress and Conclusion

- Assessment complete. Inputs were rechecked immediately before this
  conclusion: HEAD `452d29c`, clean tree apart from this report, contract hashes
  as listed.
- The implementation review gate passes: every current AC and technical
  criterion has current evidence or a permitted Documenter dependency, the full
  Developer and Tester gates hold for the current implementation, and no
  material finding or gap remains.
- Plain-language summary: the work can move on to documentation. The three
  fixes do what the scope asks. Annex titles now head their own sections with
  their tables under them, Figure 2's title is linked to its chart on the next
  page, and entry 10's sub-list now sits under it. The break 74-75 problem from
  the first run is gone. Tests, lint and type checks pass, and the review found
  no problem that needs fixing. Still to do: Documenter updates the guides, the
  reference pages and the decisions file. This passes the implementation review
  only; the cycle is not finished.
- Handoff: Documenter, `FORWARD`.
