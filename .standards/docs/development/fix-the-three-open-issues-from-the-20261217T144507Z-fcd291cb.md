<!-- STANDARDS
Artifact: DEVELOPMENT
Cycle: fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb
-->

# Development Plan

`Cycle`: `fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb` `Mode`:
`STEPWISE` `User Style`: `tony` `User Style Locked`: `true` `Status`: `COMPLETE`
`Verification Cadence`: `AFTER_IMPLEMENTATION` `Current Increment`: `NONE`

## Implementation Contract

- `Scope`:
  `.standards/docs/scope/fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb.md`
- `Architecture`:
  `.standards/docs/specs/fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb.md`
- `Request`: Fix the three open issues from the Machakos county run: a section
  title that names its table or figure is labeled a heading and heads its own
  section; a caption links to its table or figure across a page break; a nested
  list keeps its depth across a page break.

## Build Steps

### DEV-001 — A section title that names its table or figure heads its own section

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-001`, `AC-002`,
`AC-003`, `AC-004`

**Goal**

Page extraction labels a line that titles a section and names the one table or
figure under it as a heading, and the outline makes that heading a node, so the
table or figure gets a `section_path` that ends at it (Decision 1).

**Affected Area**

- `src/pydelity/extracting/prompts.py`: the `Captions.` paragraph of
  `_RULES_LAST` gains the heading sentence and keeps the caption rule for a line
  that only names a nearby item; `_review` point 5 adds "a section title given
  as a caption".
- `src/pydelity/assembling/prompts.py`: the `Left out.` rule of `_OUTLINE_RULES`
  says a heading unit that titles a section is a node even when its section
  holds only the table or figure it names.
- `src/pydelity/extracting/extraction.py`: `_EXTRACTOR_ALLOWANCE_CHARS` and
  `_VERIFIER_ALLOWANCE_CHARS` only if the measured request sizes pass them.

**Expected Outcome**

Both page prompts (extractor and verifier, through `_rules`) and the outline's
instructions hold the new wording, which names no document type, language,
script or printed word. `check_headings`, `section_paths`, the evidence pack and
projection's windows are unchanged. Run: a scratch script prints the changed
paragraphs from the extractor's, verifier's and outline's instructions, then
runs the fixture PDF `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` through
assembly on the stand-in provider with scratch answers in which a heading names
the table under it and the outline makes it a node, and prints that table unit's
`section_path`. No spending.

**Self-Check**

The scratch run above; `ruff check`, `ruff format --check`, `ty check`,
`interrogate`, the doctests in `src`; the request sizes against the allowances;
the full test suite (expect the same results as before, since no answer class
changes).

Evidence (2026-12-17, working directory the repository root, on `35cc3d2` plus
this step's changes to `src/pydelity/extracting/prompts.py` and
`src/pydelity/assembling/prompts.py`; the editable install links to `src`).

- Changes: the `Captions.` paragraph of `_RULES_LAST` adds that a line that
  titles a section of the document, in its run of sections beside or under other
  headings, is a heading even when all its section holds is one table or figure
  it names, that such a heading sets `caption_of` to null, and that a line that
  only names a nearby item inside a section, such as a numbered table or figure
  title or a source line, is a caption. `_review` point 5 adds "a section title
  given as a caption". `_OUTLINE_RULES`' `Left out.` rule gives "the title of a
  table or figure inside a section" as its example and puts a heading unit that
  titles a section in nodes even when its section holds only the table or figure
  it names. Both outline forms share `_OUTLINE_RULES`.
- Scratch run (`dev001_section_titles.py` in the session scratchpad, the
  stand-in with the fixture answers for `irs_form_1040a_1965_scan.pdf`,
  `document_only`, no spending): prints the new paragraphs from `_RULES_LAST`
  (both page models get it through `_rules`), the verifier's point 5 and the
  outline's `Left out.` rule in both forms. With page 1's title "14. DEPENDENTS
  OTHER THAN THOSE CLAIMED IN ITEM 13." given as a caption of its table, as in
  the Machakos run, the outline has one node and the table `u-p0001-006` has
  `section_path` `["u-p0000-001"]`. With the title a heading that the outline
  makes a node, the table has `["u-p0000-001", "u-p0001-005"]`, ending at its
  title. Run before the change, the two runs gave the same units and paths.
- Request sizes on the stand-in (Anthropic, fixture profile, no spelling guide):
  extractor 19,057 characters, under `_EXTRACTOR_ALLOWANCE_CHARS` (24,000);
  verifier 22,776 without the extraction it reviews, under
  `_VERIFIER_ALLOWANCE_CHARS` (28,000). Allowances unchanged.
- `ruff check` and `ruff format --check` over `examples scripts src tests`,
  `ty check examples scripts src tests`, `interrogate src` (100%): passed.
- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`: 619
  passed, 71 warnings, as on `35cc3d2` before the change. Doctests
  (`pytest --doctest-modules src`): 124 passed, 1 skipped.

---

### DEV-002 — Page extraction flags a caption whose table or figure is on the page before or after

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-005`

**Goal**

A caption can say its item is on the neighboring page with `caption_of_page`,
and page extraction's checks accept that (Decision 2, page extraction part).

**Affected Area**

- `src/pydelity/extracting/schemas.py`: `caption_of_page`
  (`Literal["before", "after"] | None`, required, no default) on `AnswerItem`
  and `Item`, after `caption_of`.
- `src/pydelity/extracting/prompts.py`: the role line for captions and the
  `Captions.` paragraph say when to set it, and that such a caption leaves
  `caption_of` null or lists only the items it also names on its own page.
- `src/pydelity/extracting/extraction.py`: `_item` copies the value to the page
  file, on a caption only.
- `src/pydelity/extracting/validators.py`: `check_captions` and
  `_caption_problems`. A non-caption that sets `caption_of_page` is a strict
  failure. A caption with neither `caption_of` items nor `caption_of_page` is
  the existing non-strict failure, and its message names both fields. A caption
  with only `caption_of_page` passes.
- The allowances in `extraction.py` if the measured sizes pass them.

**Expected Outcome**

A page answer whose caption sets `caption_of_page` `after` and `caption_of` null
gives a page file with that flag and no `captions` failure; a body item that
sets it gives a strict `captions` failure. Run: a scratch script runs page
extraction on the fixture PDF against the stand-in, with a scratch copy of the
fixture page answers that gives every item the new field and one caption the
flag, on `openai:gpt-6.2-astra`, `anthropic:claude-opus-5-5` and
`google:gemini-4-neon`, and prints the caption items of each page file and the
`captions` check results; with `check_retries` 0, a body item with the flag
gives the strict failure. No spending.

**Self-Check**

The scratch runs above; `ruff`, `ty`, `interrogate`, the doctests in `src`; the
full test suite, where tests that use the canned page answers or build answers
and page files by hand fail until Tester gives them the new field, and the same
suite in a scratch copy of `tests/` whose canned page answers set
`caption_of_page` to null; the reference page generator in a scratch copy.

Evidence (2026-12-17, working directory the repository root, on `3df7b89`
(DEV-001) plus this step's changes).

- Changes: `extracting/schemas.py`: `caption_of_page`
  (`Literal["before", "after"] | None`, required, no default) on `AnswerItem`
  and `Item`, after `caption_of`, and `AnswerItem.caption_of`'s docstring says
  it lists items on this page and is null for a caption that names only a table
  or figure on the page before or after. `extracting/prompts.py`: the caption
  role reads "the caption of a specific item next to it, or of a table or figure
  on the page before or after", and the `Captions.` paragraph says when to set
  `caption_of_page`, with a title that ends the page and names the chart that
  starts the next and a source line that starts the page and names the table
  that ends the previous one as examples (reading order, no direction).
  `extracting/extraction.py`: `_item` copies the flag for a caption and gives
  `None` to any other item, so a kept answer whose body item sets it keeps no
  flag in the page file. `extracting/validators.py`: `check_captions` gives a
  strict failure for each of `caption_of` and `caption_of_page` that a
  non-caption sets; `_caption_problems` passes a caption with no `caption_of`
  and a flag, and the non-strict message for a caption with neither names both
  fields. A doctest covers the flagged caption.
- Scratch run (`dev002_caption_of_page.py` in the session scratchpad, the
  stand-in with the fixture answers for `irs_form_1040a_1965_scan.pdf`, every
  item given `caption_of_page` null, a `Caption` label added to the survey and a
  caption `c1` at the end of page 0 that names the table opening page 1,
  `check_retries` 0, no spending): on `openai:gpt-6.2-astra`,
  `anthropic:claude-opus-5-5` and `google:gemini-4-neon`, page 0's `p0000-021`
  has role `caption`, `caption_of` `None`, `caption_of_page` `after`, and
  `captions` passes on both pages. With `c1` given role body: one strict failure
  "item 'c1' sets caption_of_page but its role is body; only captions set it",
  and the page file's item has `caption_of_page` `None`. With neither field: one
  non-strict failure naming both fields.
- Request sizes on the stand-in (Anthropic, fixture profile, no spelling guide):
  extractor 19,991 characters (allowance 24,000), verifier 23,710 without the
  extraction it reviews (allowance 28,000). Allowances unchanged.
- `ruff check`, `ruff format --check`, `ty check` over
  `examples scripts src tests`, `interrogate src` (100%): passed. Doctests: 124
  passed, 1 skipped.
- Full suite
  (`pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`): 240
  passed, 379 failed. Each failure is an answer or page file without
  `caption_of_page`: the canned page answers the stand-in serves, which every
  run through page extraction uses, and answers and page files built by hand.
- Scratch copy of `tests/` (`make_scratch_tests.py` in the session scratchpad:
  the canned page answers and each `"caption_of"` key or `caption_of=` keyword
  in the test helpers get `caption_of_page` null): 616 passed, 3 failed.
  `test_captions_check_needs_each_caption_to_name_a_non_caption_item` expects
  the old message for a caption that names nothing, which now names both fields.
  `test_report_draws_extracted_items_numbered_with_links_from_their_issues` and
  `test_a_header_cell_spanning_into_the_body_keeps_each_body_cell_in_its_column`
  write page answers on one line, which the scratch rewrite misses, so they
  still lack the field.
- Reference pages regenerated in a scratch copy: `page-json.md` lists
  `caption_of_page` on the answer item and the page file item, with its new
  `caption_of` description, and `extraction-checks.md` gives the new `captions`
  rule. No other page changes beyond Prettier's wrapping.

---

### DEV-003 — Page-break verdicts link a caption to its table or figure across the break

`Status`: `DONE` `Depends On`: `DEV-002` `Acceptance`: `AC-008`, `AC-009`,
`AC-006`, `AC-007`

**Goal**

The judge, the verifier and assembly's decision model can give caption links,
and code checks and compares them (Decision 2, page-break part).

**Affected Area**

- `src/pydelity/verifying/schemas.py`: `CaptionLink` (`caption`, `items`) and
  `BreakVerdict.caption_links`.
- `src/pydelity/verifying/prompts.py`: the `Captions across the break.`
  paragraph in `VERDICT_RULES`; `item_line` adds `caption_of_page`, which the
  chain request's item lines then also show.
- `src/pydelity/verifying/validators.py`: `check_caption_links`, registered as
  `caption_links` in `CHECKS` after `joins`, with the strict and non-strict
  failures of Decision 2; `compare_verdicts` compares links before its early
  returns, pairing them by caption ID (`field: "caption_links"`).
- `src/pydelity/review.py`: `caption_links` in `BreakCheckName` after `joins`.
- `src/pydelity/verifying/verification.py`: `no_content` verdicts get empty
  links; `_INSTRUCTIONS_ALLOWANCE_CHARS` if the measured size passes it.
- `src/pydelity/report/html.py`: the doctest that builds a `BreakVerdict` gets
  the new field so the doctests still run.

**Expected Outcome**

A verdict that links a caption ending the earlier page to a figure opening the
later page passes every check; a link to an item on the caption's own page, a
caption that is not a caption, an item that is not a table or figure, or a
caption in two links fails strictly; a link whose caption's flag does not point
across the break, and a flagged caption no link names, fail non-strictly. Two
verdicts that differ only in links give a `verdicts_differ` difference even when
neither continues. Run: a scratch script runs the checks and the comparison on
hand-built verdicts against two scratch page files and prints the failures, then
runs page-break verification on the fixture PDF against the stand-in with a
scratch break answer holding a link, on the three providers, and prints the
verdict file's links and checks. No spending.

**Self-Check**

The scratch runs above; `ruff`, `ty`, `interrogate`, the doctests in `src`; the
full test suite and the scratch copy of `tests/` with the canned break answers
also given empty `caption_links`; the reference page generator in a scratch copy
(`page-break-checks.md` lists `caption_links`).

**Evidence**

Evidence (2026-12-17, working directory the repository root, on `5d0a2f2`
(DEV-002) plus this step's changes).

- Changes: `verifying/schemas.py`: `CaptionLink` (`caption: str`,
  `items: list[str]`) and `BreakVerdict.caption_links`, first in field order,
  required; the module docstring says links are kept apart from pieces.
  `verifying/prompts.py`: the `Captions across the break.` paragraph after
  `Boxes in two forms.` (both directions in reading-order terms, page furniture
  between does not count, the flag can be wrong, no link for a caption that
  names nothing on the other page, a link joins no text and is not a piece);
  `item_line` adds `caption_of_page` after `caption_of`. `review.py`:
  `caption_links` in `BreakCheckName` after `joins`. `verifying/validators.py`:
  `check_caption_links` in `CHECKS` after `joins`, with private helpers
  `_caption_link_problems`, `_linked_caption_problems`, `_linked_item_problems`,
  `_unlinked_caption_problems`, `_caption_link_differences` and `_linked`;
  `compare_verdicts` adds link differences after the piece differences, also on
  its two early returns; `_difference` takes a `CaptionLink` and names its
  caption as the `item`; `caption_links` in `_VerdictField`; module and
  `compare_verdicts` docstrings updated. `verifying/verification.py`:
  `no_content` verdicts get `caption_links=[]`. `report/html.py`: the doctest's
  verdict gets `caption_links=[]`.
- Request sizes: the rule adds 711 characters to `VERDICT_RULES` and the field
  806 to the verdict format, so the largest real-survey instructions measured
  before (18,053) now measure 19,570: `_INSTRUCTIONS_ALLOWANCE_CHARS` goes from
  19,000 to 20,000. Each item line gains 25 characters (`caption_of_page` null).
  The 1965 scan's break pages measure 6,841 and 4,578 characters (were 6,341 and
  4,303), 5,710 a page on average, under `_PAGE_ALLOWANCE_CHARS` (6,000,
  unchanged; its comment now gives 5,710). The real runs behind that allowance
  are not on this machine, so their pages were not measured again. The decision
  model gets the paragraph through `VERDICT_RULES` in its instructions, whose
  size the assembly estimate measures.
- Scratch run (`dev003_caption_links.py` in the session scratchpad: the
  stand-in, `irs_form_1040a_1965_scan.pdf`, the DEV-002 page answers with
  caption `p0000-021` flagged `after`, scratch break answers; no spending):
  - On `openai:gpt-6.2-astra`, `anthropic:claude-opus-5-5` and
    `google:gemini-4-neon`, the link `p0000-021` to `[p0001-006]` (the
    dependents table) is kept and `caption_links` passes; the judge request
    holds the rule, and the caption's item line shows
    `"caption_of_page": "after"`.
  - No link, `check_retries` 1: the non-strict failure "p0000-021, on the page
    before the break, is a caption with caption_of_page after, but no caption
    link names it..." goes back once; the second verdict is kept and its review
    issue has `left_because` `model_kept`.
  - Wrong links, `check_retries` 0: eight strict failures covering each rule (an
    item named twice, a text item, an item on the caption's page, a link with no
    items, a caption with role body, an ID on neither page, a caption in two
    links), with `p0000-001` failing both the same-page and the kind rule.
  - Verifier on, giving no link while the judge links (both say nothing
    continues): one `verdicts_differ` difference, "caption p0000-021 is linked
    to [p0001-006] in the kept verdict and to nothing in the verifier's", with
    `field` `caption_links` and `item` `p0000-021`.
- `ruff check` and `ruff format --check` over `src tests`, `ty check src`,
  `interrogate src` (100%): passed. Doctests: 125 passed, 1 skipped.
- Full suite
  (`pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`): 231
  passed, 388 failed: DEV-002's 379 plus 9 verdicts built by hand or served by
  the stand-in without `caption_links`.
- Scratch copy of `tests/` (`make_scratch_tests.py` now also gives the canned
  break answers and each dict with a `"continues"` key `caption_links: []`): 616
  passed, 3 failed, the same three as DEV-002.
- Reference pages regenerated in a scratch copy: `page-break-checks.md` gives
  the `caption_links` check and the comparison of links; `page-break-json.md`
  and `document-json.md` give `caption_links` and `CaptionLink`; the pages that
  list check names add `caption_links`. Documenter commits them with DEV-002's.

---

### DEV-004 — Page-break verdicts give the depth change of a new list entry

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-014`, `AC-030`, `AC-031`

**Goal**

A `new_entry` piece states how many levels deeper the later page's first entry
sits, and code checks and compares it (Decision 3, page-break part).

**Affected Area**

- `src/pydelity/verifying/schemas.py`: `ContinuingPiece.level_change`
  (`int | None`, no bounds) and the `Join` comment.
- `src/pydelity/verifying/prompts.py`: the `new_entry` bullet sets
  `level_change`; a `Nested lists.` paragraph on page-local levels, a sub-list
  under a lead-in (level change 1), entries after the break keeping the depth of
  the list they continue, and `continue_entry` keeping the entry's depth.
- `src/pydelity/verifying/validators.py`: `level_change` in `_JOIN_ONLY_FIELDS`
  and `_JOIN_FIELDS["new_entry"]`; a `new_entry` rule in `_JOIN_RULES` that
  fails a value above 1 strictly and a value below minus the earlier end's depth
  non-strictly, unless the earlier item is the first item of its page that is
  not page furniture; `_pair_differences` compares `level_change`
  (`field: "level_change"`).
- `src/pydelity/report/html.py`: the doctest's `ContinuingPiece` gets the new
  field.

**Expected Outcome**

On scratch page files shaped like Machakos pages 9 and 10 (a list whose last
entry ends with a lead-in, then a list of four entries at level 0), a
`new_entry` with `level_change` 1 passes `joins`; null on `new_entry` or a value
on another join fails strictly; 2 fails strictly; -3 after an entry at level 1
fails non-strictly, and passes when that list opens its page. Paired pieces that
differ only in `level_change` give a `verdicts_differ` difference. Run: a
scratch script that prints these check and comparison results. No spending.

**Self-Check**

The scratch run above; a stand-in page-break run on the three providers with a
scratch break answer holding a `new_entry` piece; `ruff`, `ty`, `interrogate`,
the doctests in `src`; the full test suite and the scratch copy of `tests/` with
the canned break answers also given `level_change`; the reference page generator
in a scratch copy.

**Evidence**

Evidence (2026-12-17, working directory the repository root, on `5d0a2f2`
(DEV-002) plus DEV-003's and this step's changes, none committed).

- Changes: `verifying/schemas.py`: `ContinuingPiece.level_change` (`int | None`,
  required, no bounds), after `later_item`, and the `Join` comment.
  `verifying/prompts.py`: the `new_entry` bullet says to set `level_change` (1
  for a sub-list, 0 for the next entry, -1 or less going back out, a text item
  counted as level 0); a `Nested lists.` paragraph after `When text carries on.`
  (page-local levels from 0, a list that opens the later page under an entry
  ending with a lead-in to it is `new_entry` with level change 1, entries
  carrying on a nested list keep its depth, `continue_entry` keeps the entry's
  depth); the existing lead-in sentence is unchanged. `verifying/validators.py`:
  `level_change` in `_JOIN_ONLY_FIELDS` and `_JOIN_FIELDS["new_entry"]`;
  `_new_entry_problems` in `_JOIN_RULES` (moved after it, since the rule sorts
  after `_merge_split_row_problems`): above 1 strict, below minus the earlier
  end's depth non-strict unless the earlier item is the first non-furniture item
  of its page; `_pair_differences` compares it as `level_change` when the joins
  match; `_VerdictField`, the module, `check_joins` and `_pair_differences`
  docstrings updated. `report/html.py`: the doctest's piece gets
  `level_change=None`.
- Request sizes: since DEV-002 the rules have grown 1,753 characters and the
  verdict format 1,295 (this step 1,042 and 489), so the largest real-survey
  instructions measure 21,101: `_INSTRUCTIONS_ALLOWANCE_CHARS` goes from 20,000
  to 22,000. Item lines do not change, so `_PAGE_ALLOWANCE_CHARS` stays.
- Scratch run (`dev004_level_change.py` in the session scratchpad: the stand-in,
  `irs_form_1040a_1965_scan.pdf`, page answers with a list ending page 0 in the
  lead-in "Deductions are claimed under these headings:" (`p0000-021`) and a
  list of four level-0 entries opening page 1 (`p0001-001`), a `List` label in
  the survey; no spending):
  - On `openai:gpt-6.2-astra`, `anthropic:claude-opus-5-5` and
    `google:gemini-4-neon`, the verdict's `new_entry` piece keeps `level_change`
    1, `joins` passes, and the judge request holds the `Nested lists.` paragraph
    and the `new_entry` sentence.
  - On those page files: `level_change` 1 passes every check; null on
    `new_entry` gives "uses new_entry, so level_change must be set" (strict); 0
    on `continue_entry` gives "uses continue_entry, so level_change must be
    null" (strict, with the existing non-strict marked-entry failure); 2 gives
    the strict at-most-1 failure; -3 after an entry at level 1 gives the
    non-strict failure naming level 1 and a bound of -1; -1 there passes; -3
    passes when that list opens its page.
  - Comparison of two verdicts differing only in `level_change` (1 and 0): one
    `verdicts_differ` difference, "in piece 1 (p0000-021 to p0001-001), the
    level change is 1 in the kept verdict and 0 in the verifier's", with `field`
    `level_change`.
- `ruff check` and `ruff format --check` over `src tests`, `ty check src`,
  `interrogate src` (100%): passed. Doctests: 125 passed, 1 skipped.
- Full suite
  (`pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`): 231
  passed, 388 failed, the same tests as after DEV-003; the hand-built pieces
  without `level_change` sit in tests that already fail on the earlier fields.
- Scratch copy of `tests/` (`make_scratch_tests.py` now also gives each piece in
  the canned break answers and each dict with a `"later_item"` key
  `level_change`, 0 for `new_entry` and null otherwise): 616 passed, 3 failed,
  the same three as DEV-002.
- Reference pages regenerated in a scratch copy: `page-break-json.md` and
  `document-json.md` give `level_change`, and `page-break-checks.md` gives the
  new `joins` rules and the non-strict depth failure.

---

### DEV-005 — document.json links a caption to its table or figure across a page break

`Status`: `DONE` `Depends On`: `DEV-003` `Acceptance`: `AC-006`, `AC-007`,
`AC-009`, `AC-010`

**Goal**

Assembly keeps each caption link it can apply and adds the linked units to the
caption unit's `caption_of`, in either direction, without moving or joining
anything (Decision 2, assembly part).

**Affected Area**

- `src/pydelity/assembling/chains.py`: `BreakLinks` holds the kept links;
  `apply_verdict` keeps a link only when every strict rule holds and lists any
  other as `verdict_not_applied`; `link_captions` takes the links and gives the
  caption's unit the units of the linked items after those from its first item's
  `caption_of`, each once. `find_chains` does not see links.
- `src/pydelity/assembling/assembly.py`: passes the links to `link_captions`.
- `src/pydelity/assembling/schemas.py`: the `Unit.caption_of` docstring covers
  links across a break.

**Expected Outcome**

With a caption ending page 0 linked to a table opening page 1, and on another
run a figure ending page 0 linked to a source line opening page 1,
`document.json` gives the caption's unit a `caption_of` naming the other unit;
units, pieces, text, reading order and `section_path` are as without the link; a
link that names a page-furniture item is skipped with `verdict_not_applied`;
projection's window lines show the link as they show an on-page one. Run: a
scratch script runs the fixture PDF through projection on the stand-in with
scratch page, break and assembly answers and prints the caption units, the
skipped-link issue and the window line. No spending.

**Self-Check**

The scratch runs above; `ruff`, `ty`, `interrogate`, the doctests in `src`; the
full test suite and the scratch copy of `tests/`; the reference page generator
in a scratch copy.

**Evidence**

Evidence (2026-12-17, working directory the repository root, on `5d0a2f2`
(DEV-002) plus DEV-003's, DEV-004's and this step's changes, none committed).

- Changes: `assembling/chains.py`: `BreakLinks.caption_links`; `apply_verdict`
  keeps a link through `_caption_links`, which skips with a
  `verdict_not_applied` issue (first problem found) a link whose caption is not
  an item on either page, does not have role caption or is the caption of an
  earlier kept link, or that names no item, an item twice, or an item that is
  not a table or figure on the other page or is page furniture
  (`_caption_link_problem`, `_caption_link_item_problem`); `link_captions` takes
  `links` and gives a caption's unit the units of its first item's `caption_of`,
  then those of each kept link whose caption the unit holds, each once.
  `find_chains` reads only pieces, so it does not see links.
  `assembling/assembly.py`: `_join_units` takes `links` and passes them on, from
  `plan.links` and from `_plan_chains`. `assembling/schemas.py`: the
  `Unit.caption_of` docstring covers links across a break.
- Scratch run (`dev005_caption_links.py` in the session scratchpad, from the
  scratch copy's fixtures, `pydelity.run` through projection on the stand-in,
  `check_retries` 0 for extraction and page breaks; no spending):
  - Caption `c1` ending page 0 (`p0000-021`) linked to the dependents table on
    page 1 (`p0001-006`), on `openai:gpt-6.2-astra`, `anthropic:claude-opus-5-5`
    and `google:gemini-4-neon`: the run completes, `u-p0000-021` has
    `caption_of` `['u-p0001-006']`, and the projector's and proposer's requests
    show it on the unit's line.
  - Figure `g1` ending page 0 (`p0000-021`) and a source line opening page 1
    (`p0001-001`, `caption_of_page` `before`) linked to it (openai):
    `u-p0001-001` has `caption_of` `['u-p0000-021']`, shown the same way.
  - A link from `c1` to a figure with role artifact on page 1 (`p0001-012`):
    `caption_of` stays null and `document.json` lists "pages 1 and 2:
    verdict_not_applied: in the kept verdict, caption_links[0] names p0001-012,
    which is page furniture, so assembly skips it".
  - In each case, every unit's ID, pieces, reading order, section path and text
    match a run of the same answers without the link.
- `ruff check` and `ruff format --check` over `src tests`, `ty check src`,
  `interrogate src` (100%): passed. Doctests: 125 passed, 1 skipped.
- Full suite
  (`pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`): 231
  passed, 388 failed, the same tests as after DEV-003 and DEV-004.
- Scratch copy of `tests/`: 616 passed, 3 failed, the same three as DEV-002.
- Reference pages regenerated in a scratch copy: `document-json.md` gives the
  new `caption_of` description; `assembly-checks.md` is unchanged, since
  `verdict_not_applied` already covers any verdict value assembly skips.

---

### DEV-006 — Assembly keeps a nested list's depth across page breaks

`Status`: `DONE` `Depends On`: `DEV-004` `Acceptance`: `AC-011`, `AC-027`,
`AC-028`, `AC-029`, `AC-013`, `AC-031`

**Goal**

Assembly gives each list item a level shift from the kept `new_entry` and
`continue_entry` pieces, in break order, and builds each entry at its page level
plus its item's shift (Decision 3, assembly part).

**Affected Area**

- `src/pydelity/assembling/chains.py`: a function that computes each list item's
  shift from the links in break order with the formulas of Decision 3, leaving
  shift 0 and adding a `verdict_not_applied` issue to the break when a level
  change above 1 or a shift below level 0 cannot apply; `ChainContext` carries
  its items' shifts; `_answer_entry` adds the first source's shift. Marker and
  text still come from the sources.
- `src/pydelity/assembling/assembly.py`: computes the shifts after every
  `apply_verdict` and before `chain_context`.
- `src/pydelity/assembling/prompts.py`: `_break_text` adds each piece's
  `level_change`; the chain prompt's `Slots.` sentence says the program sets an
  entry's level from its first source and the depth changes.
- `src/pydelity/assembling/schemas.py`: the `UnitEntry.level` docstring.

**Expected Outcome**

On a three-page scratch PDF made from a fixture PDF (scratch only), with scratch
answers where entry 10 ends page 0 with a lead-in, its sub-list i. to iv. opens
page 1 at level 0 followed by entry 11, and the sub-list's entry v. opens page
2: `document.json` holds one list unit with i. to iv. at level 1, entry 11 at
level 0 and v. at level 1, each with the marker and text of its page file; a
`new_entry` with `level_change` 0 between same-level lists keeps page levels; a
`level_change` of 2 is listed as `verdict_not_applied` and keeps page levels.
Run: a scratch script runs assembly on the stand-in and prints the entries and
issues. No spending.

**Self-Check**

The scratch runs above; `ruff`, `ty`, `interrogate`, the doctests in `src`; the
full test suite and the scratch copy of `tests/`; the reference page generator
in a scratch copy.

**Evidence**

Evidence (2026-12-17, working directory the repository root, on `5d0a2f2`
(DEV-002) plus DEV-003's to DEV-005's and this step's changes, none committed).

- Changes: `assembling/chains.py`: `level_shifts(links, *, pages)` returns each
  list item's shift (only the items whose levels move) and the links with a
  `verdict_not_applied` issue added per piece whose depth cannot apply; it takes
  the breaks in order, uses the first piece that starts in an item, and works
  each shift out in `_piece_shift` (the formulas of Decision 3; 0 for other
  joins, a `continue_entry` from a text item, and a `new_entry` with no
  `level_change`) and checks it in `_shift_problem` (a `level_change` above 1,
  or an entry below level 0). `ChainContext.shifts` (also cut down in a window's
  `through` context); `chain_context` takes `shifts`; `_answer_entry` gives an
  entry its first source's level plus its item's shift, and the marker and text
  as before. `assembling/assembly.py`: `_plan_chains` runs `level_shifts` after
  every `apply_verdict` and before `merge_containers` and `chain_context`, and
  keeps the links it returns, so the new issues reach `document.json`.
  `assembling/prompts.py`: `_break_text` gives each piece's `level_change`; the
  `Slots.` sentence says the program sets an entry's level from its first
  source's level and the pieces' `level_change`. `assembling/schemas.py`: the
  `UnitEntry.level` docstring.
- Scratch run (`dev006_list_depth.py` in the session scratchpad: a blank
  three-page PDF written in a temporary folder, one list item per page,
  `pydelity.assemble` on the stand-in with `openai:gpt-6.2-astra`, one chain
  answer giving one slot per entry; no spending):
  - nested (page 0 "9." and the lead-in "10. ... as follows:" at level 0; page 1
    "i." to "iv." at level 0; page 2 "v." at level 1 and "11." at level 0;
    `new_entry` with `level_change` 1, then 0): one list unit with 9 and 10 at
    level 0, i. to v. at level 1, 11 at level 0, each marker and text as its
    page gives it.
  - runs_on (page 2 gives only "v." and "vi.", at level 0): v. and vi. at
    level 1.
  - split_entry (iv. cut by the break, its rest opening page 2 at level 1 there,
    `continue_entry`): the joined entry "loans taken before the start of the
    year" at level 1, then 11 at level 0.
  - flat (11. to 13. at level 0 after 9 and 10, `level_change` 0): every entry
    at level 0, as the pages give them.
  - too_deep (`level_change` 2 at break 0): i. to iv. keep level 0, with "pages
    1 and 2: verdict_not_applied: in the kept verdict, pieces[0] has
    level_change 2, but an entry sits at most one level below the entry before
    it, so assembly keeps the levels of p0001-001 as its page gives them". The
    next break's shift (-1) would then put 11 below level 0, so it is skipped
    with a second issue and page 2 keeps its levels too.
  - Each chain request shows the pieces' `level_change` values.
- `ruff check` and `ruff format --check` over `src tests`, `ty check src`,
  `interrogate src` (100%): passed. Doctests: 125 passed, 1 skipped.
- Full suite
  (`pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`): 231
  passed, 388 failed, the same tests as after DEV-003.
- Scratch copy of `tests/`: 616 passed, 3 failed, the same three as DEV-002.
- Reference pages regenerated in a scratch copy: `document-json.md` gives the
  new `UnitEntry.level` description.

---

### DEV-007 — report.html shows cross-page caption flags, caption links and depth changes

`Status`: `DONE` `Depends On`: `DEV-002`, `DEV-005`, `DEV-006` `Acceptance`:
`AC-017`

**Goal**

The report shows an item's `caption_of_page`, a break card's caption links under
their own heading and each piece's `level_change`, and units show cross-break
links and shifted levels as they show on-page ones.

**Affected Area**

`src/pydelity/report/html.py`: the item meta, the break card and the piece
display.

**Expected Outcome**

`report.html` builds from the scratch output folders of DEV-005 and DEV-006 and
shows the flag on the caption item, the link in the break card, the piece's
level change, the caption unit's `caption_of` and the shifted entry levels. Run:
build the report from those folders and open it. No spending.

**Self-Check**

The report build above; `ruff`, `ty`, `interrogate`, the doctests in `src`; the
full test suite and the scratch copy of `tests/`; before the handoff, `ruff`,
`ty`, `interrogate` and the doctests on Python 3.13 and 3.14.

**Evidence**

Evidence (2026-12-17, working directory the repository root, on `09a8b83`
(DEV-006) plus this step's change, not committed).

- Changes, all in `report/html.py`: an item's meta adds "caption of a table or
  figure on the page before" (or "after") when `caption_of_page` is set. A break
  card lists `caption link N: CAPTION on page X names ITEMS on page Y` under a
  "Caption links" heading, between "Boxes in two forms" and "Reason" ("None."
  when the verdict has none), and its figure caption mentions caption links.
  `_break_labels` takes the earlier page's item IDs and boxes a link's caption
  and its items, on whichever page each is, with "caption link N". A piece shows
  a "Level change" line when `level_change` is set. Units already showed
  `caption_of` and each entry's `level`, so cross-break links and shifted levels
  show with no change there.
- Report build (`dev007_report.py` in the session scratchpad: the DEV-005 and
  DEV-006 cases run with `pydelity.run` on the stand-in into kept folders under
  `$TMPDIR/dev007`, with `openai:gpt-6.2-astra`; no spending; each run completed
  and wrote `report.html`):
  - caption_before: item p0000-021 reads "caption of a table or figure on the
    page after"; the break card lists "caption link 1: p0000-021 on page 1 names
    p0001-006 on page 2" and boxes the caption at the foot of page 1 and the
    table on page 2 with "caption link 1"; unit u-p0000-021 reads "caption of
    u-p0001-006".
  - figure_before: item p0001-001 reads "caption of a table or figure on the
    page before"; the card lists "caption link 1: p0001-001 on page 2 names
    p0000-021 on page 1" and boxes the figure on page 1 and the source line on
    page 2; unit u-p0001-001 reads "caption of u-p0000-021".
  - nested: the pieces show "Level change" 1 and 0; the page items show i. to
    iv. at level 0, and the document's list unit shows 9 and 10 at level 0, i.
    to v. at level 1 and 11 at level 0. Each card shows "Caption links: None."
  - too_deep: the pieces show "Level change" 2 and 0, and the list unit keeps
    the page levels.
- On Python 3.13 (`.venv`) and 3.14.10 (a scratch environment built with
  `uv sync --frozen --all-groups`): `ruff check` and `ruff format --check` over
  `src`, `ty check src`, `interrogate src` (100%): passed. Doctests in `src`:
  125 passed, 1 skipped.
- Full suite
  (`pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`) on 3.13:
  231 passed, 388 failed, the same tests as after DEV-003; each fails on a
  canned or hand-built answer without the new fields.
- Scratch copy of `tests/`, rebuilt from the current tests: 616 passed, 3 failed
  on both 3.13 and 3.14, the same three as DEV-002:
  `test_captions_check_needs_each_caption_to_name_a_non_caption_item` (the
  captions check's message changed in DEV-002) and two `test_html.py` tests
  whose one-line answers the scratch rewrite misses (`items.N.caption_of_page`
  field required).
- Reference pages regenerated in a scratch copy: no change from this step. The
  cycle's changes there are `caption_of_page`, `caption_links` with its check
  name, `level_change`, and the new `Unit.caption_of` and `UnitEntry.level`
  descriptions.

---

### DEV-008 — A page-break piece joins only items of one role

`Status`: `DONE` `Depends On`: `DEV-004`, `DEV-006` `Acceptance`: `AC-014`,
`AC-030`, `AC-031`, `AC-024`

**Goal**

Every model that decides a verdict is told that a piece joins two items of the
same role, `joins` fails a piece between two roles strictly, and assembly skips
such a piece, so a heading that ends a page stays a heading and the list that
opens the next page stays in its section (Decision 4, build step 6).

**Affected Area**

- `src/pydelity/verifying/prompts.py`: a `Roles.` paragraph in `VERDICT_RULES`
  after the `Joins.` list. It says a piece's two ends have the same role; a
  heading carries on only into a heading, by `continue_text`, and is never a
  list entry, even when numbered or lettered like one; content that opens the
  page after the break under an item of another role, such as a list under a
  heading, gets no piece and follows that item in reading order; caption links
  are not pieces. It names no document type, language or printed word. The
  judge, the verifier and the decision model (`arbiter_instructions`) all get it
  through `VERDICT_RULES`.
- `src/pydelity/verifying/validators.py`: `check_joins` adds a role rule for
  every piece (a private helper beside `_join_kind_problems`): when both ends
  are items, neither is page furniture and their roles differ, one strict
  `joins` failure naming both items and roles. Page furniture stays with
  `furniture`, so it fails once. Docstrings of `check_joins` and the module.
- `src/pydelity/assembling/chains.py`: `_piece_problem` skips a piece whose ends
  have different roles, after its per-end checks, as `verdict_not_applied`, so a
  skipped `new_entry` gives no level shift. Docstrings of `_piece_problem` and
  `apply_verdict`. A helper keeps McCabe complexity at 10 or less if needed.
- `src/pydelity/verifying/verification.py`: `_INSTRUCTIONS_ALLOWANCE_CHARS` only
  if the measured instructions pass it (largest measured 21,101, allowance
  22,000).

**Expected Outcome**

On scratch page files shaped like Machakos break 74-75 (a heading "i) ..." ends
page 0, a list of bullets at level 0 opens page 1): a `new_entry` piece from the
heading to the list, `level_change` 1, gives one strict `joins` failure naming
both roles; `continue_text` between two headings passes; a `continue_text` from
a footnote to body text fails; a piece with an end in page furniture fails only
`furniture`; a caption link from a caption to a table on the other page still
passes. Through assembly on the stand-in with that piece kept (`check_retries`
0): `document.json` lists the piece as `verdict_not_applied`, the heading is a
unit of its own with role `heading`, and the list is a separate unit with its
page levels and the heading's unit in its `section_path` when the outline makes
the heading a node. Run: a scratch script that runs these checks and page-break
verification and assembly on the stand-in with the fixture PDF
`tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` and scratch answers, on
`openai:gpt-6.2-astra`, `anthropic:claude-opus-5-5` and `google:gemini-4-neon`,
and prints the failures, the judge request's `Roles.` paragraph, the issues and
the units. No spending.

**Self-Check**

The scratch run above; the instructions sizes against the allowance on the local
runs' surveys; `ruff check`, `ruff format --check`, `ty check`, `interrogate`
and the doctests in `src` on Python 3.13 and 3.14; the full test suite, where a
test whose canned or hand-built verdict joins two roles would now fail and is
named for Tester; the reference page generator in a scratch copy
(`page-break-checks.md` gives the role rule).

**Evidence**

Evidence (2026-12-17, working directory the repository root, on `e364e22` plus
this step's changes, not committed).

- Changes: `verifying/prompts.py`: a `Roles.` paragraph in `VERDICT_RULES` after
  the `Joins.` list (663 characters). It says both ends of a piece have the same
  role; a heading carries on only into a heading, by `continue_text`, and is
  never a list entry, even when numbered or lettered like one; content that
  opens the page after the break under an item of another role gets no piece and
  follows that item in reading order; a caption carries on only into a caption
  and a footnote only into a footnote; caption links are not pieces. Role names
  come from `ItemRole`. `verifying/validators.py`: `_join_role_problems`, called
  by `check_joins` after `_join_kind_problems`, gives one strict `joins` failure
  when both ends are items, neither is page furniture, and their roles differ;
  module and `check_joins` docstrings. `assembling/chains.py`: `_piece_problem`
  skips such a piece after its per-end checks with a `verdict_not_applied` issue
  (`field` `pieces[N]`, `item` the earlier item); `_piece_problem` and
  `apply_verdict` docstrings. `verifying/verification.py`:
  `_INSTRUCTIONS_ALLOWANCE_CHARS` from 22,000 to 29,000 (see sizes below).
- Scratch run (`dev008_one_role.py` in the session scratchpad: the stand-in,
  `irs_form_1040a_1965_scan.pdf`, the fixture page answers with a caption
  `p0000-021` flagged `after` and the heading "i) Industrial Deepening and
  Special Economic Zone (SEZ) Development" (`p0000-022`) ending page 0, and a
  list of four bullets at level 0 (`p0001-001`) opening page 1; a verdict with
  `new_entry` `p0000-022` to `p0001-001`, `level_change` 1, and a caption link
  `p0000-021` to the table `p0001-007`; `check_retries` 0; an outline answer
  that makes the heading a node under `u-p0000-001`; no spending):
  - On `openai:gpt-6.2-astra`, `anthropic:claude-opus-5-5` and
    `google:gemini-4-neon`: `joins` fails with one strict failure "piece 1
    (p0000-022 to p0001-001) ends in p0000-022, a heading item, and starts in
    p0001-001, a body item, but a piece joins items of one role..."; the judge
    request holds the `Roles.` paragraph; `caption_links` passes.
  - Assembly on each provider: `document.json` lists "pages 1 and 2:
    verdict_not_applied: in the kept verdict, pieces[0] ends in p0000-022, a
    heading item, and starts in p0001-001, a body item, but a piece joins items
    of one role, so assembly skips the piece". `u-p0000-022` is a text unit with
    role `heading` on page 0 alone; `u-p0001-001` is a list unit on page 1 with
    levels `[0, 0, 0, 0]` and `section_path` `["u-p0000-001", "u-p0000-022"]`;
    the caption unit `u-p0000-021` has `caption_of` `["u-p0001-007"]`.
  - Hand-built verdicts on those page files, all with the caption link:
    `continue_text` from the heading to a heading copied to the top of page 1
    passes every check; from the heading given role footnote to body text
    (`p0001-011` copied to the top of page 1) gives the strict role failure;
    from the heading given role artifact gives only the `furniture` failure;
    from body text to body text passes; from the heading to body text gives the
    strict role failure.
  - The decision model's instructions (`arbiter_instructions(None)`) hold the
    `Roles.` paragraph.
- Sizes (`dev008_sizes.py` in the session scratchpad: `judge_instructions` with
  no user instructions plus `json.dumps(BreakVerdict.model_json_schema())`, the
  measure `request_sizes_before_pages` uses once the survey exists, on the 46
  surveys under `pydelity-output/` that still load; 4 older ones do not): the
  largest, `mobayes`, measures 28,618 now and 27,955 on `e364e22`, with the
  verdict format at 9,864. The figures DEV-003 and DEV-004 recorded (18,053 and
  21,101) do not reproduce with this measure, so the allowance was already below
  the largest real survey before this step. It goes to 29,000, with its comment
  giving 28,618. `_PAGE_ALLOWANCE_CHARS` stays, since item lines do not change.
- On Python 3.13 (`.venv`): `ruff check` and `ruff format --check` over
  `examples scripts src tests`, `ty check examples scripts src tests`,
  `interrogate src` (100%): passed. Doctests in `src`: 125 passed, 1 skipped.
- On Python 3.14.10 (the scratch environment `/private/tmp/claude-501/venv314`,
  with `PYTHONPATH=src` so it runs this tree): `ruff check`,
  `ruff format --check`, `ty check`, `interrogate` over `src`: passed. Doctests:
  125 passed, 1 skipped.
- Full suite
  (`pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`): on 3.13,
  648 passed, 1 failed. On 3.14, 647 passed, 2 failed. The second 3.14 failure,
  `tests/pydelity/test_package.py::test_package_loads_from_installed_tree_not_src`,
  comes from the `PYTHONPATH=src` override; that file passes on 3.14 without it
  (4 passed). The failure on both versions is for Tester:
  `tests/pydelity/verifying/test_validators.py::test_a_box_only_the_verifier_records_is_listed_after_the_kept_boxes`
  builds a `continue_text` piece from `p0005-001`, a heading ("Reading"), to
  `p0006-003`, body text, and expects no `joins` failure. Under Decision 4 that
  piece is a strict failure.
- Reference pages generated in scratch copies from `e364e22` and from this step
  (`scripts/generate_reference_docs.py`): only `page-break-checks.md` differs.
  Its `joins` rule now says both ends of every piece have the same role and
  leaves an end in page furniture to `furniture`.

---

## Plan Notes

- Names. The plan's approval covers these names from the technical design, each
  created in the step shown: `caption_of_page` on `AnswerItem` and `Item`
  (DEV-002); `CaptionLink` with `caption` and `items`, `BreakVerdict`'s
  `caption_links`, the `caption_links` check in `BreakCheckName` and the
  `caption_links` field of a `verdicts_differ` difference (DEV-003);
  `ContinuingPiece`'s `level_change` and the `level_change` field of a
  `verdicts_differ` difference (DEV-004). No setting, file, folder, hint or
  review issue is added. Private code names, such as the function that computes
  shifts, are local choices.
- Tests and canned answers are Tester's. From DEV-002 on, tests that use the
  canned answers in `tests/fixtures/` or build answers, page files or verdicts
  by hand fail until Tester gives them the new fields. Each step records the
  full suite's results and those of a scratch copy of `tests/` whose canned
  answers get the new fields as null or empty, naming any failure that is not a
  missing field. `examples/` and `scripts/` are updated with the step that
  breaks them.
- The generated reference pages are rebuilt in a scratch copy as a self-check.
  Documenter regenerates and commits them with the guides (`AC-032`), and Tester
  commits the coverage badge (`AC-018`), as in the previous cycle.
- The Machakos acceptance run (`AC-019` to `AC-024`) is not a Developer step. It
  needs the user's go-ahead and records its spend.
- Steps run in numeric order. DEV-001 and DEV-002 edit the same paragraph, and
  DEV-003 and DEV-004 the same files.
- Recovery frame 1 (from `TESTING`, owner `ARCHITECTING`, "Machakos acceptance
  run: at break 74-75 a heading ended a new_entry piece, so assembly made it a
  list entry and it lost its section; the design does not settle whether a
  heading may end a new_entry."): Architect added Decision 4 and build step 6
  and set `RerunThrough: DEVELOPING`. Developer reruns as a downstream rerun.
  DEV-008 is new behavior, so the plan went back to `PROPOSED`; the user
  approved it on 2026-12-17. DEV-001 to DEV-007 stay `DONE`: Decision 4 changes
  none of their outcomes, and Decision 3's note that a heading never leads into
  a sub-list rests on DEV-008's `Roles.` paragraph and check, not on DEV-004's
  `Nested lists.` paragraph. With DEV-008 done and the full gate passed,
  Developer popped the frame and resumed `TESTING`. Tester needs to update
  `test_a_box_only_the_verifier_records_is_listed_after_the_kept_boxes` (DEV-008
  evidence), and the generated `page-break-checks.md` changes with the role
  rule. The acceptance run that `AC-019` to `AC-024` need after this correction
  is not a Developer step.
- Project references loaded: `NONE` (`.standards/project-references/developer/`
  does not exist).
