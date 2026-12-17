<!-- STANDARDS
Artifact: DOCUMENTATION
Cycle: fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb
-->

# Documentation Record

`Cycle`: `fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb`
`Status`: `COMPLETE` `Collaboration`: `AUTONOMOUS` `Target`: `ACTIVE_CHANGE`
`Target Detail`: `fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb`
`User Style`: `tony`

## Assessed Inputs and Boundary

- Cycle `STANDARD`, policy `FULL_DELIVERABLE`, entry `FORWARD` from
  `REVIEWING_IMPLEMENTATION`; recovery inactive, no outstanding obligations,
  `BlockedOn` `NONE`. Collaboration, target and style: no saved record existed,
  so new work. AUTONOMOUS and ACTIVE_CHANGE are the defaults; the user selected
  user style `tony` in the invocation.
- Contract (git blob, first 12): scope `de9ecaf46325`, architecture
  `b726f2c0e1f2`, development plan `7e9524421932`, verification report
  `d8e71a83026b`, implementation review `c3595a246ee4`, `.standards/CONTEXT.md`
  `e424dd34f19f`. Current ACs: `AC-001` to `AC-011`, `AC-013`, `AC-014`,
  `AC-016` to `AC-024`, `AC-026` to `AC-032`. Retired (history only): `AC-012`,
  `AC-015`, `AC-025`.
- Range: `35cc3d2` (design committed) to HEAD `6644744`, working tree clean at
  start. `src/` at HEAD equals `db90d62`; `tests/` and the generated reference
  pages equal `799be6c`. Commits after `799be6c` change only `.standards/`.
- Behavior inspected in source at HEAD: `extracting/prompts.py` (`Captions.`
  paragraph, role line, `_review` point 5), `extracting/extraction.py` (`_item`
  keeps `caption_of_page` only for captions), `verifying/prompts.py`
  (`new_entry` bullet, `Roles.`, `Nested lists.`, `Captions across the break.`,
  `item_line`), `verifying/validators.py` (`check_joins`, `_new_entry_problems`,
  `check_caption_links`, `_caption_link_problems`, `compare_verdicts`,
  `_caption_link_differences`), `assembling/chains.py` (`apply_verdict`,
  `_piece_problem`, `level_shifts`, `_piece_shift`, `_shift_problem`,
  `link_captions`), `assembling/prompts.py` (`_OUTLINE_RULES`, chain `Slots.`),
  `assembling/assembly.py` (`_plan_chains`, `_join_units`), `report/html.py`
  (item meta, break card, piece entry, unit meta).
- Edited documents, pre-edit → saved identity (git blob, first 12):
  `artifacts/decisions_and_backlog.md` `720c4bd84807` → `0585bf6aa795`; under
  `docs/src/content/docs/guides/`: `page-extraction.md` `d1f7bf007ea9` →
  `541edeb6538a`, `page-breaks.md` `bbe6d85fe5ed` → `2c0f8794b02c`,
  `assembly.md` `74942d5c1c41` → `345b5e2bf040`, `outputs.md` `641adb8dda65` →
  `f93fe10ed9df`.
- Generated reference pages (unchanged at HEAD, under
  `docs/src/content/docs/reference/`): `page-json.md` `7cd80acf0138`,
  `page-break-json.md` `5a8aef05ad88`, `page-break-checks.md` `b3c2a83bb6c7`,
  `extraction-checks.md` `a5d1d0966b45`, `document-json.md` `7d43a419eefb`,
  `assembly-checks.md` `0d8b692e7fbb`. Source: code docstrings through
  `scripts/generate_reference_docs.py` (`just docs-reference`); not edited by
  hand.
- Editing boundary: the guides under `docs/src/content/docs/guides/` and the
  decisions file. No source, docstring, test or configuration change was needed.
  Other guides (`projection.md`, `domain-schema.md`, `verifiers.md`,
  `reruns.md`, `python.md`), `README.md`, `faq.md` and `start/` were searched
  for captions, list levels and page-break joins and need no change.
  `CHANGELOG.md` is written by release-please.
- Styles: `styles/universal.md`, user style `tony` (plain language, no
  development-process terms in shipped docs, American English, no compatibility
  notes), `styles/python.md` (docstrings read, not edited). Project references:
  `NONE` (`.standards/project-references/documenter/` does not exist).
- This record and `STATE.md` are coordination, not deliverable inputs.

## Documentation Work and Evidence

Audience: pydelity users who run the pipeline and read its outputs, and
maintainers who read the decisions file.

- **Section titles that name their table or figure** (`AC-001`, `AC-002`,
  `AC-003`, `AC-004`; design Decision 1). `guides/page-extraction.md`, "What you
  get": a section title is a heading with `caption_of` null even when its
  section holds only the table or figure it names; a line that only names a
  nearby item stays a caption. `guides/assembly.md`, "The outline": such a
  heading is a node, and `left_out` holds titles of a box or of a table or
  figure inside a section; the section-path paragraph says a table or figure
  sits in the section of the title above it. Matches `_RULES_LAST`,
  `_OUTLINE_RULES` and `section_paths`.
- **Captions across a break** (`AC-005`, `AC-006`, `AC-007`, `AC-008`, `AC-009`,
  `AC-010`; Decision 2). `guides/page-extraction.md`: `caption_of_page` and its
  relation to `caption_of`, and the check that only a caption names an item on a
  neighboring page. `guides/page-breaks.md`: `caption_links` in "What you get",
  new section "Captions across a break" (rules, link is not a piece, the
  `caption_links` check's strict and non-strict failures), the checks paragraph,
  and comparison of links in "Judge each break twice", also when neither verdict
  continues. `guides/assembly.md`: `caption_of` order (own page first, then
  linked items) and skipped caption links in the `verdict_not_applied` list.
  `guides/outputs.md` (`AC-010`, `AC-017`): the report's item meta, break-card
  caption links and unit caption links. Matches `check_captions`,
  `check_caption_links`, `compare_verdicts`, `_caption_links`, `link_captions`
  and `report/html.py`.
- **Nested lists across a break** (`AC-011`, `AC-013`, `AC-014`, `AC-027`,
  `AC-028`, `AC-029`, `AC-030`, `AC-031`; Decision 3). `guides/page-breaks.md`:
  `level_change` field, new section "Lists across a break" (per-page levels,
  sub-list rule, entries that go back out, `continue_entry` keeps depth, the
  `joins` failures and their strictness). `guides/assembly.md`: entry `level` in
  "What you get" and new section "Lists across pages" (how code moves levels
  break by break, markers and text unchanged, worked example, the chain model
  decides no level, limits: within-page relative levels, a move not applied, a
  split chain). `guides/outputs.md`: the piece's level change on the break card.
  Matches `level_shifts`, `_piece_shift`, `_shift_problem`, `_answer_entry`,
  `_new_entry_problems` and the chain prompt's `Slots.` sentence.
- **One role per piece** (`AC-014`, `AC-030`, `AC-031`, `AC-024`; Decision 4).
  `guides/page-breaks.md`: sentence in "What you get", new section "Roles across
  a break", and the checks paragraph. `guides/assembly.md`: the two-role piece
  in the `verdict_not_applied` list. Matches `VERDICT_RULES` `Roles.`,
  `_join_role_problems` and `_piece_problem`.
- **Reference pages** (`AC-032`). The generated pages describe
  `caption_of_page`, `caption_links`, `CaptionLink`, `level_change`,
  `Unit.caption_of`, `UnitEntry.level`, the `caption_links` check, the role rule
  in `joins` and the comparison fields. Regenerating them at the final content
  changes no byte, so they match the code. Their wording agrees with the guides.
- **Decisions file** (`AC-026`). The three items under **Open issues** are
  removed, and the section says there are none. New **Rules and decisions**
  subsection "Section titles, captions and lists across page breaks" records the
  user's choices of 2026-12-17 (either-order caption links, the nested-list
  coverage, entries going back to their list's depth, the same-role rule over
  headings-only) and the design choices the architecture lists (titles are
  headings, links are not pieces, per-piece `level_change` summed by code,
  strict role failure), each with what was rejected. **Postponed work**: the
  existing item on pages that do not follow each other now covers captions and
  sub-lists, and a new "From the Machakos county cycle" item records within-page
  list levels (the scope's non-goal and the design's risk).
- **No documentation needed**: `AC-016` (no change to which providers or
  settings users choose), `AC-018` (lint, tests and badge are maintainer checks
  with Tester and Reviewer evidence), `AC-019`, `AC-020`, `AC-021`, `AC-022`,
  `AC-023` (acceptance-run evidence on a git-ignored PDF; the guides use a
  generic example instead), `AC-024` beyond the role rule above.

## Checks and Applicability

- `just lint` in the repository root, outside the sandbox because the sandbox
  blocked uv's cache in `~/.cache/uv` (first attempt failed with "Operation not
  permitted"), macOS, Python 3.13.9 (`.venv`), Node 23.10.0, final content:
  exit 0. It regenerated the reference pages (no change from HEAD), formatted
  Markdown with Prettier (no further change), passed markdownlint-cli2, ruff,
  ruff format, ty, interrogate (100%), zizmor (no findings) and
  `.standards/bin/check.mjs`. Establishes that the reference pages match the
  code and the edited Markdown is formatted and lint-clean.
- `just docs-build` (same environment, outside the sandbox): `astro build` built
  44 pages, and `check-links` reported "Checked local links and fragments in 44
  HTML pages." with exit 0. Establishes that every new anchor
  (`#captions-across-a-break`, `#lists-across-a-break`, `#roles-across-a-break`,
  `#lists-across-pages`) and cross-guide link resolves.
- Scan of every added guide line for process terms and style (cycle, AC/DEV/F
  IDs, dates, the Machakos name, "annex", semicolons, "exactly", "simply",
  "ever", "wins over", "trips", British spellings): no match.
- Inspection: each guide statement above was compared with the source listed
  under Assessed Inputs. Saved files were reread with `git diff` after
  formatting.
- Not run: `just test` (no code, docstring or test changed; Reviewer's and
  Tester's runs on the same `src/` and `tests/` still apply). No real model run
  (none needed for documentation).

## Discrepancies, Dependencies, and Remaining Work

`NONE`.

Considered and not recorded as postponed work: Tester saw two kept non-strict
`caption_links` issues where page extraction flagged source lines under
continued tables with `before`. The design expects that cost, and no owner
deferred it. The guides describe the non-strict failure generally.

Final Reviewer and Synchronizer assess this record and the documents next; that
is their work, not claimed here.

## Resume and Conclusion

- Full Documenter gate passed for the active change. Saved identities above were
  rechecked after the last formatting run.
- Blocking question: `NONE`.
- Handoff: `FORWARD` to `REVIEWING_FINAL`, Reviewer kind `FINAL_DELIVERABLE`.
  Documentation completion is not cycle completion or sign-off.
