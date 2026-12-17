# Project Context

## Project Baseline

- pydelity is a Python library and CLI (`pydelity`) that runs a PDF through
  model-backed steps: survey, page extraction, page-break verification,
  assembly, translation, domain schema and projection. Each step writes JSON
  outputs into one output folder per PDF (`pydelity-output/<pdf stem>/` by
  default), and a run resumes from what is already there.
- Code on this branch (`tz6/issues-to-fix`) matches `main`'s 0.9.0 code (styles
  and fills, Gemini). The branch was cut at the 0.8.0 release commit
  (`2dd74be`) and carries the styles and Gemini work as separate commits, so
  `pyproject.toml`, `.release-please-manifest.json`, `CHANGELOG.md` and
  `uv.lock` still say 0.8.0. `git diff main HEAD` outside STANDARDS files shows
  only those version files, `AGENTS.md`, `CLAUDE.md` and
  `artifacts/decisions_and_backlog.md`.
- `artifacts/decisions_and_backlog.md` holds the user's standing rules, the
  postponed work and the **Open issues** this cycle addresses. Its **Rules and
  decisions** section binds every role.
- This cycle's three issues were seen in one run on
  `data/machakos_county_2026_cfsp.pdf` (146 pages). Its outputs are in
  `pydelity-output/machakos_county_2026_cfsp/`. Both folders are git-ignored and
  exist only on this machine. The run used pydelity 0.8.0 as installed from this
  branch, default settings (Anthropic `claude-opus-5-5`, effort `high`, no
  verifiers, `styles` off, `neighbor_pages` 1, spelling guide on), and cost
  $57.53.

## Stack and Tooling

- Python 3.13 and 3.14 only (`requires-python = ">=3.13"`, `.python-version`).
  Packaging uses setuptools and the `src/` layout. uv manages the environment
  with a strict editable install (`[tool.uv]` in `pyproject.toml`).
- Runtime: pydantic, pydantic-ai-slim (Anthropic, Google, OpenAI),
  pydantic-settings, PyMuPDF 2.x (`pymupdf>=2.1`), typer, loguru, google-genai,
  genai-prices, langcodes, httpx2.
- Dev tools are pinned in `[dependency-groups] dev`: pytest (with xdist,
  randomly and cov), ruff, ty, interrogate (100% docstring coverage, private and
  nested functions included), prek, zizmor and rust-just. Prettier and
  markdownlint run from `.pre-commit-config.yaml`.
- The docs site is Astro Starlight in `docs/` (pnpm). Reference pages under
  `docs/src/content/docs/reference/` are generated from the code by
  `scripts/generate_reference_docs.py`.

## Structure and Boundaries

- `src/pydelity/<step>ing/`: one folder per step, each with `agents.py`,
  `llm.py`, `prompts.py`, `schemas.py`, `validators.py` and the step's own
  module. Outputs and logs name steps with nouns (`extraction`, `page_breaks`,
  `assembly`, `schema`, `projection`).
- `src/pydelity/extracting/`: page extraction. It writes `pages/<NNNN>.json`
  (page index, 4 digits), with items in reading order. Each item has a `kind`,
  a `role`, a `label`, a `caption_of`, and `entries` (each with a `level`) for a
  list.
- `src/pydelity/verifying/`: page-break verification. It writes
  `page_breaks/<NNNN>-<NNNN>.json`, one per pair of consecutive pages, holding a
  `BreakVerdict` with `continues`, `pieces`, `containers`, `mismatched_boxes`
  and `reason`.
- `src/pydelity/assembling/`: assembly. It builds chains from the verdicts
  (`chains.py`), asks a chain model per chain, a decision model where the two
  verdicts differ, and an outline model once. It writes `assembly/*.json`
  answer files and `document.json`.
- `src/pydelity/proposing/` writes `schema_proposed.json` and
  `schema_notes.json`. `src/pydelity/projecting/` writes `domain.json` and
  `domain_coverage.json`. Both place content by `document.json`'s outline and
  each unit's `section_path`.
- `src/pydelity/review.py` holds the check, hint and issue name literals that
  every step reports. `src/pydelity/schema_versions.py` holds each output's
  `schema_version`. `src/pydelity/report/html.py` renders `report.html` and
  shows `caption_of` for items (l.1595) and units (l.3011).

## Nearest Analogues

- **Issue 1 (a section title that also names a table).**
  - The caption rule is the `Captions.` paragraph of `_RULES_LAST` in
    `src/pydelity/extracting/prompts.py` (l.143–149): "A line that names a
    specific nearby item is a caption even when it is bold, centered or
    numbered; a line that organizes the page's content is a heading." No rule
    covers a line that does both. Both the extractor and the verifier get these
    rules through `_rules`. The verifier's review list (`_review`, point 5)
    names "a caption given as a heading".
  - The outline sees only heading units. `outline_context` in
    `src/pydelity/assembling/chains.py` (l.3371) filters
    `unit.role == ItemRole.HEADING`, and `check_headings` in
    `src/pydelity/assembling/validators.py` (l.1891–1949) fails a node or
    `left_out` entry that names a non-heading unit. It also needs every heading
    unit once in `nodes` or `left_out`.
  - The outline prompt's `_OUTLINE_RULES` (`assembling/prompts.py` l.135–138)
    tells the model to put in `left_out` a heading unit "that heads no section
    of the document, such as the title of a box, a table or a figure". So a
    relabeled title is not certain to reach `nodes`.
  - Contents entries that match no node go in `unmatched` and become
    `contents_unmatched` issues. In the Machakos run, entries
    `u-p0002-009.34`–`.36` (Annex I–III) were reported with reasons such as
    "Annex I title is a table caption on page 105 with no heading unit".
- **Issue 2 (a caption on one page, its figure on the next).**
  - Item `caption_of` names items on its own page only (`PageItem.caption_of`,
    `extracting/schemas.py` l.485–487).
  - `check_captions` (`extracting/validators.py` l.2235) makes a wrong ref a
    strict failure. A caption naming no item is a non-strict failure, "since
    what a caption describes may not be an item on the page".
  - `link_captions` (`assembling/chains.py` l.3215–3241, called at
    `assembling/assembly.py` l.1503) maps a caption unit's first item's
    `caption_of` to the units holding those items. It never looks across pages.
  - `_offered_figures` (`chains.py` l.1372) offers a chain only figures that
    follow its tables on the same page.
  - There is no join for captions or figures (see Issue 3), and
    `VERDICT_RULES` (`verifying/prompts.py` l.104) says "Figures, form fields
    and formulas never carry on."
- **Issue 3 (a sub-list whose lead-in ends the page before).**
  - `type Join` (`verifying/schemas.py` l.44–50) is `continue_text`,
    `continue_entry`, `new_entry`, `append_rows` or `merge_split_row`.
    `ContinuingPiece` (l.222) has `earlier_entry` and `later_entry`, set only
    by `continue_entry`, and no field for a level or nesting.
  - The kinds each join may connect are in `_JOIN_END_KINDS` (l.74) and
    `_JOIN_START_KINDS` (l.105) of `verifying/validators.py`. `continue_entry`
    goes from LIST or TEXT to LIST or TEXT. `new_entry` goes from LIST or TEXT
    to LIST only. `continue_text` goes from CODE or TEXT to CODE or TEXT. The
    table joins go from TABLE to TABLE.
  - `check_joins` (l.2979) runs `_join_field_problems`, `_join_kind_problems`
    and `_JOIN_RULES` (l.1933). `new_entry` has no rule beyond kinds and fields.
    `_marked_entry_problem` (l.1710) is the only non-strict `joins` failure.
  - `VERDICT_RULES` (`verifying/prompts.py` l.60–196) says, at l.135–140, that
    a lead-in "does not carry on into a first entry with its own number". The
    page text sends each entry's `level` and `marker` (`_entry`, l.234–239),
    but no rule uses levels.
  - Assembly never changes a level. `_entries` (`assembling/chains.py` l.781)
    copies `entry.level`, and `_answer_entry` (l.288) takes the slot's first
    source's level and marker. The chain prompt says so at
    `assembling/prompts.py` l.200. `_new_entry_kept`
    (`assembling/validators.py` l.833) and `_piece_join_problems` (l.987)
    check that a chain answer keeps each join's ends.
  - Assembly's decision prompt (`arbiter_instructions`,
    `assembling/prompts.py` l.781) embeds the same `VERDICT_RULES`.
- **Closest tests.**
  - Prompt wording: `tests/pydelity/extracting/test_extraction.py`, for example
    `test_both_page_prompts_say_an_item_s_kind_follows_the_rules_not_a_label`
    (l.1745).
  - Captions: `test_captions_check_needs_each_caption_to_name_a_non_caption_item`
    (`tests/pydelity/extracting/test_validators.py` l.946) and
    `test_a_caption_naming_both_parts_of_a_table_links_each_part_s_unit`
    (`tests/pydelity/assembling/test_assembly.py` l.350).
  - Joins: `tests/pydelity/verifying/test_validators.py` l.509–663 (list joins
    and the lead-in rule), `test_a_list_continues_an_entry_and_starts_a_new_one_across_a_break`
    (`tests/pydelity/assembling/test_chains.py` l.1988, which asserts that
    levels are kept), and
    `test_a_verdict_file_whose_piece_lacks_continuing_cells_is_judged_again`
    (`tests/pydelity/verifying/test_verification.py` l.1052), the precedent for
    adding a verdict field.
  - Outline: `test_an_outline_lists_unmatched_contents_entries_and_left_out_headings`
    (`test_assembly.py` l.1115),
    `test_the_outline_request_carries_the_pdf_headings_contents_and_bookmarks`
    (l.1747) and `test_each_unit_s_section_path_lists_its_headings_with_their_text`
    (`test_chains.py` l.3492). No direct unit tests exist for the outline checks
    or `section_paths`.

## Commands

- `just install`: create `.venv` from `uv.lock` and install the prek hook.
- `just test`: run the tests in parallel and stop at the first failure, then
  the doctests in `src/`, then write `coverage_badge.svg`. Commit the badge when
  it changes, since CI fails on a mismatch. `KEEP_GOING=1 just test` runs
  everything and writes failures to `.cache/test-errors`.
- `uv run --locked pytest <path>`: run selected tests. The tests import the
  installed package, not `src/`.
- `just lint`: regenerate the reference pages (`just docs-reference`), then run
  `lint-markdown` (Prettier and markdownlint), `lint-python` (ruff fix and
  format, ty, interrogate) and `lint-workflows` (zizmor).
- `just docs-build`: build the docs site and check its links (needs pnpm).
- Real runs: `uv run pydelity <pdf>` with the user's keys and only with the
  user's go-ahead. The CLI shows an estimate and asks before spending, and
  `--yes` answers yes.

## Conventions and Constraints

- The rules in `artifacts/decisions_and_backlog.md` apply. Those that bear on
  this cycle:
  - **Settled and not to reopen:** tables and figures stay under the heading
    before them in reading order.
  - **Document-type agnostic:** no prompt, rule, field or default may assume a
    document type, language or writing direction, and there are no per-document
    patterns. "A PDF-specific workaround found in a real run is evidence, not
    the fix."
  - **The model decides how the document fits together, and code keeps the
    books.** Code follows the verdicts' links, copies, checks and records
    provenance. It decides nothing about how text, lists, tables or headings fit
    together. "The model points, and code copies." Assembly never edits a kept
    piece.
  - **Hints and checks.** Code's measurements are hints that never send an
    answer back. Checks test an answer's own consistency and hard limits, and
    may send it back within `check_retries`. After a retry the model has the
    final say, except for strict failures. Each check sits where it can be
    enforced: Pydantic for shape, `<step>/validators.py` for what code can
    decide, and the step's verifier for the rest.
  - **No backwards compatibility.** No aliases, migrations or fallbacks.
    `PROBE_VERSION`, every `PROMPT_VERSION` and every output `schema_version`
    stay at their first value (1, or `"1.0"`) even when prompts or fields
    change, and their code comments stay as they are. The comments at
    `extracting/prompts.py` l.303–305 and in `schema_versions.py` describe
    raising them, but the decisions file's rule governs.
  - **Names.** New setting, field, check, hint, issue, file and folder names
    are the user's to approve before the build step that creates them.
  - **Shipped text never mentions the development process:** no dates, DEV or
    AC IDs, cycles, STANDARDS roles or KGForEdGlobal.
  - **Acceptance runs and reviews.** Acceptance rests on the user's review of
    real runs on PDFs of their choice. The decisions file says to ask the user
    which providers a new cycle's runs use, and whether reviews keep the
    "major issues only" bar.
- Repository conventions: `pyproject.toml` keeps tables, keys and order-free
  lists alphabetical (its first line). Ruff runs with the NumPy docstring
  convention, line length 88 and McCabe complexity 10. Commit messages are
  Conventional Commits with no `Co-Authored-By` trailer. Release-please reads
  the squash-merge title.
- STANDARDS is not on every branch, `main` included, so scripts, recipes, hooks
  and CI must work without `.standards/`.

## External Systems and Data

- Providers: Anthropic, OpenAI and Google Gemini (Gemini API only, reading
  `GOOGLE_API_KEY`), through pydantic-ai, with prompted structured output on
  Anthropic and Google and native output on OpenAI. Assembly's outline and the
  domain schema send the whole PDF through the provider's file API, recorded in
  `uploads.json`.
- Output files the issues touch, all at `schema_version` `"1.0"`:
  - `pages/<NNNN>.json` (`PageFile`, `extracting/schemas.py`).
  - `page_breaks/<NNNN>-<NNNN>.json` (`BreakFile`, `verifying/schemas.py`
    l.335).
  - `document.json` (`DocumentFile`, `assembling/schemas.py` l.1447–1492). Its
    top level has `outline` (`nodes` with `unit` and `parent`, `left_out`,
    `unmatched`) and `units`. Each unit has `role`, `caption_of` (unit IDs),
    `entries`, `pieces`, `section_path` and `section_path_text`.
    `BreakDecision.verdict` (l.481) embeds `BreakVerdict`.
  - `schema_notes.json` and `domain.json`.
- Fingerprints include each step's `PROMPT_VERSION` and inputs, so changed
  inputs make a step run again on resume. The prompt-version values themselves
  stay at 1 (see Conventions).

## Testing and Verification Baseline

- Tests live under `tests/pydelity/<step>ing/` and mirror `src/`. Fixtures are
  in `tests/fixtures/`: `mock_providers.py` is a stand-in provider server, and
  `*_answers/irs_form_1040a_1965_scan.json` hold canned answers per step. Test
  PDFs are in `tests/fixtures/pdfs/` and are real public documents under 500 KB
  that the user approved, listed in `SOURCES.md`.
- No test calls a real provider. Tests run with dummy keys, provider addresses
  pointed at a closed port, and pytest-randomly ordering. The
  `costs-money` marker exists for paid calls.
- `tests/pydelity/verifying/conftest.py` hard-codes `"prompt_version": 1`
  (l.135). `tests/examples/` runs `examples/walkthrough.ipynb` and
  `examples/walkthrough.py` against the stand-in server.
- CI ("Lint and test", `.github/workflows/ci.yml`) runs lint and `just test` on
  Python 3.13 and 3.14, checks the coverage badge, and smoke-tests the
  installed wheel on Linux, macOS and Windows
  (`scripts/smoke_installed_wheel.py`).
- Self-checks use the stand-in provider and PydanticAI test models. Real runs
  need the user's keys and go-ahead, and the spend is recorded.

## Relevant Existing Behavior

- **Section placement.** `section_paths` (`assembling/chains.py` l.3406–3448,
  called at `assembly.py` l.874) puts an outline node under its ancestors, and
  any other unit, captions included, "under the last outline node before it in
  reading order". `in_reading_order` (`chains.py` l.3157) orders by first
  piece's page, then position.
- **Downstream use of sections.** Proposing uses `outline.nodes` and
  `section_path[-1]` (`_section_pages`, `proposing/domain_schema.py`
  l.834–864; `check_sections`, `proposing/validators.py` l.1616). Projection
  uses `section:<section_path[-1]>` (`_unit_entry`, `projecting/places.py`
  l.676–716) and windows by `section_path[0]` (`_top_section`, l.654–673;
  `make_windows`, l.863). Nothing downstream reads role `caption` to decide
  sections. Projection passes `caption_of` into its window lines
  (`projecting/prompts.py` l.517).
- **Outline loophole.** An outline that still fails `check_headings` after
  retries is kept, and `section_paths` does not filter nodes by role. In the
  outline's text form the model sees every unit's ID.
- **What the Machakos run shows:**
  - *Issue 1.* Pages 106–108 each hold a caption item ("Annex I: …" to "Annex
    III: …") with `caption_of` naming the page's table, and a source line also
    labeled caption. Pages 123–125 have the same layout with role heading.
    Page 113's "ii. Development Expenditure" is a heading. Page 118's
    "Development Expenditure" (`p0118-003`) is a caption of `p0118-004`. In
    `document.json`, Annex I–III's tables sit under "4.5 Adherence to Fiscal
    Responsibilities", and Annex V's development table (`u-p0118-004`, pages
    118–122) sits under "i. Recurrent Expenditure". The outline has 150 nodes,
    5 `left_out` entries (`heading_left_out` issues) and 26 `unmatched`
    contents entries (`contents_unmatched` issues).
    `schema_notes.json` has no sections for Annex I–III.
  - *Issue 2.* Page 17's last content item `p0017-005` "Figure 2: East Africa
    Growth Projections" has role body and label `other`. Page 18 opens with the
    chart `p0018-001` and its source caption `p0018-002`. Break 17→18 has
    `continues: false`, and its reason names the caption and the chart. In
    `domain.json` the title is the figure's caption, citing `u-p0017-005`.
  - *Issue 3.* Page 9's last list `p0009-005` has one entry, "10.", whose text
    ends "Specifically, the County Fiscal Strategy Paper desires to;". Page 10
    opens with list `p0010-001`, entries i.–iv., all at level 0. Break 9→10 has
    `continues: false`, and its reason says a lead-in does not carry on into a
    first entry with its own marker. `document.json` keeps them as two list
    units under "1.3 Rationale for the Fiscal Strategy Paper".
- **Docs.** These pages describe the current behavior and would follow any
  change:
  - `docs/src/content/docs/guides/page-extraction.md` (roles l.24, captions
    l.61–64).
  - `guides/page-breaks.md` (the five joins l.26–47; "Only text, code, lists
    and tables continue" l.97–98).
  - `guides/assembly.md` (outline l.412–450; `section_path` and `caption_of`
    l.41–44).
  - Generated reference pages `reference/page-json.md`,
    `reference/page-break-json.md` (piece fields l.320–342),
    `reference/page-break-checks.md`, `reference/document-json.md`,
    `reference/extraction-checks.md` and `reference/assembly-checks.md`.

## Known Unknowns

- Which providers, PDFs and review bar this cycle's acceptance runs use is not
  recorded. The decisions file says to ask the user (for Scoper).
- How often the issue 1 layout labels its title one way or the other across
  runs is unmeasured. The run shows both labels for the same layout in one
  document. Annex VI–VIII came out as headings and were kept as outline nodes.
- Whether page-break verification's verifier or assembly's decision model
  would have treated breaks 9→10 and 17→18 differently is unknown, since
  verifiers were off in this run.

## Evidence

- `artifacts/decisions_and_backlog.md`: rules, the open issues, postponed work.
- `pyproject.toml`, `justfile`,
  `docs/src/content/docs/contributing/development.md`: stack, commands, test
  rules.
- `src/pydelity/extracting/prompts.py`, `extracting/schemas.py`,
  `extracting/validators.py`: caption rule, `caption_of`, list levels.
- `src/pydelity/verifying/schemas.py`, `verifying/prompts.py`,
  `verifying/validators.py`, `verifying/verification.py`: joins, checks,
  verifier comparison.
- `src/pydelity/assembling/chains.py`, `assembling/assembly.py`,
  `assembling/prompts.py`, `assembling/validators.py`,
  `assembling/schemas.py`: outline, sections, captions, entry levels.
- `pydelity-output/machakos_county_2026_cfsp/` (`run.json`, `pages/`,
  `page_breaks/`, `document.json`, `schema_notes.json`, `domain.json`): the
  observed issues.
- `git log --graph`, `git diff --stat main HEAD`: the branch's relation to
  `main`.
