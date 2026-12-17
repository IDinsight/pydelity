<!-- STANDARDS
Artifact: ARCHITECTURE
Cycle: fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb
-->

# Technical Design: three fixes from the Machakos county run

## Context

- Scope:
  `.standards/docs/scope/fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb.md`.
  Three bounded fixes (section titles that name their table, captions across a
  break, nested lists across a break), the readers of the changed files, one
  Anthropic acceptance run on the Machakos PDF, and docs. Target maturity is
  Level 3. Design mode: feature.
- Binding rules from `artifacts/decisions_and_backlog.md`: no prompt, rule or
  field assumes a document type, language or writing direction; the model
  decides how the document fits together and code follows its links; a
  non-strict check failure goes back once and the model has the final say, while
  a strict one goes back until `check_retries` runs out; tables and figures stay
  under the heading before them in reading order; the user approves every new
  name before the build step that creates it; no backwards compatibility, and
  every `PROMPT_VERSION`, `PROBE_VERSION` and `schema_version` keeps its first
  value.
- Model answers use only strings, integers, booleans, enums, lists and objects,
  with no patterns or bounds (`verifying/schemas.py` docstring), and every field
  is required and nullable rather than defaulted. Fields stay in alphabetical
  order in each class, as the existing classes keep them.
- Existing behavior this design builds on, from `.standards/CONTEXT.md` and the
  code:
  - Page extraction's caption rule is the `Captions.` paragraph of `_RULES_LAST`
    in `extracting/prompts.py`; `check_captions` in `extracting/validators.py`
    fails a caption that names no item (non-strict) and an item other than a
    caption that sets `caption_of` (strict).
  - Page-break verification's judge, its verifier and assembly's decision model
    all follow `VERDICT_RULES` and answer a `BreakVerdict`, checked by the same
    `CHECKS` in `verifying/validators.py`. `compare_verdicts` decides whether a
    break needs a decision.
  - Assembly's `apply_verdict` keeps the values of each effective verdict it can
    apply and lists the rest as `verdict_not_applied`. `find_chains` links only
    pieces, repeats and boxes. `_answer_entry` takes a chain entry's level and
    marker from its first source. `link_captions` maps a caption unit's first
    item's `caption_of` to units. `section_paths` puts every unit under the last
    outline node before it, and proposing and projection place content by
    `section_path` only.
- No project references exist under `.standards/project-references/architect/`.

## Decision

### 1. A section title that names its table or figure is a heading

- Page extraction labels such a line with role `heading`. The caption rule gains
  a sentence: a line that titles a section of the document, one that sits in the
  document's run of sections beside or under other headings, is a heading even
  when the only content under it is one table or figure and the line names it. A
  line that only names a nearby item inside a section, such as a numbered figure
  or table title or a source line, stays a caption with `caption_of`. The
  wording names no document type, language, script or printed word.
- The heading sets no `caption_of`. The rule that only captions set it stays
  strict. The section's table or figure is linked to its title by sitting under
  it in the outline.
- The verifier's review list (`_review`, point 5) names "a section title given
  as a caption" beside "a caption given as a heading".
- The outline's `Left out.` rule in `_OUTLINE_RULES` says that a heading unit
  that titles a section is a node even when its section holds only the one table
  or figure it names. `left_out` keeps headings that head no section, such as a
  title inside a box or the title of a table or figure inside a section.
- No code change for placement. `check_headings` already accepts any heading
  unit as a node, and `section_paths`, the schema's evidence pack and
  projection's windows already place a table under the last node before it.

### 2. A caption links to its table or figure across a break

- **Page extraction flags the caption.** `AnswerItem` and the page file's `Item`
  gain `caption_of_page` (`"before"`, `"after"` or null): for a caption whose
  table or figure is on the page before or after, which page it is on. Such a
  caption sets it and leaves `caption_of` null, or lists in `caption_of` any
  items it also names on its own page. The role line for captions and the
  `Captions.` paragraph say so. `extraction.py` copies the value to the page
  file.
- **`check_captions` changes.** An item other than a caption that sets
  `caption_of_page` is a strict failure. A caption with neither `caption_of`
  items nor `caption_of_page` is the existing non-strict failure, and its
  message names both fields. A caption with only `caption_of_page` passes.
- **Page-break verification decides the link.** `BreakVerdict` gains
  `caption_links: list[CaptionLink]`. `CaptionLink` has `caption`, the ID of a
  caption item on either page, and `items`, the IDs of the tables and figures on
  the other page that it names, in reading order. A link is not a piece. It sets
  no join, does not count toward `continues`, and `find_chains` never sees it. A
  `no_content` verdict has no links.
- **Rules.** `VERDICT_RULES` gains a `Captions across the break.` paragraph: a
  caption that ends one page and names a table or figure that opens the other,
  or a table or figure that ends one page and whose caption, such as its title
  or source line, opens the other, goes in `caption_links`; a caption that names
  another item, or no item on the other page, gets no link; a link joins no
  text. Page furniture between them does not count. `item_line` adds
  `caption_of_page` to each item's line, so every model that decides a link sees
  the flag. The decision model gets the paragraph through
  `arbiter_instructions`.
- **New check `caption_links`** (added to `BreakCheckName` and `CHECKS` after
  `joins`). Strict failures: the caption or an item names no item on either
  page; the caption and an item are on the same page; the caption's role is not
  `caption`; an item is not a table or figure, or is page furniture; `items` is
  empty or names an item twice; a caption is in two links. Non-strict failures,
  which test the link against the page files' flags: a link whose caption's
  `caption_of_page` does not point across this break (`after` on the earlier
  page, `before` on the later page); and a caption whose flag points across this
  break that no link names.
- **Comparison.** `compare_verdicts` compares `caption_links` before its early
  returns on `continues`, so a difference in links alone sends the break to a
  decision. Links are paired by caption ID. Each link only one verdict gives,
  and each pair whose `items` differ, is one `verdicts_differ` difference with
  `field: "caption_links"`.
- **Assembly.** `apply_verdict` keeps a link only when every rule of the strict
  failures above holds, and lists any other as `verdict_not_applied`.
  `link_captions` gives the unit that holds a kept link's caption item the units
  that hold the link's items, after the units from its first item's
  `caption_of`, each unit once. A link moves no unit and joins no text.

### 3. A nested list keeps its depth across a break

- **The verdict states the depth change.** `ContinuingPiece` gains
  `level_change: int | None`. Only `new_entry` sets it: how many levels deeper
  the later page's first entry sits than the entry the piece ends in on the
  earlier page. It is `1` for a sub-list that opens the later page under the
  last entry before the break, `0` for the next entry of the same list, and `-1`
  or less for an entry that goes back out to a list further out. Every other
  join sets it null. The sub-list case is a `new_entry`, so the chain rule that
  its two ends are neighboring entries of one list unit already holds the parent
  entry and its sub-list in one unit. No new join.
- **Rules.** `VERDICT_RULES` changes in two places. The `new_entry` bullet says
  to set `level_change`. A `Nested lists.` paragraph says that each page's
  levels are that page's own and can start at 0 where the parent entry is on the
  other page; that a list opening the later page under an entry that ends the
  earlier page with a lead-in is a `new_entry` with level change 1; that entries
  after the break keep the depth of the list they continue; and that
  `continue_entry`'s later entry is the same entry, so it keeps that entry's
  depth. The entry with the lead-in has the role of the list under it (Decision
  4), so a heading never leads into a sub-list. The existing lead-in sentence
  for `continue_entry` stays.
- **Checks, in `joins`.** `_JOIN_FIELDS["new_entry"]` holds `level_change`, so
  the existing field rule (strict) needs it set for `new_entry` and null for
  every other join. A `level_change` above 1 is a strict failure, since an entry
  sits at most one level below the entry before it. A `level_change` below minus
  the depth of the earlier end on its page is a non-strict failure, unless the
  earlier item is the first item of its page that is not page furniture, since
  that list may itself carry on from the page before. The earlier end's depth on
  its page is the level of its list item's last entry, or 0 for a text item.
- **Comparison.** `level_change` is a compared field of paired pieces
  (`field: "level_change"`).
- **Assembly applies the depths.** After `apply_verdict` runs on every break,
  code gives each list item a level shift, 0 unless a kept piece starts in it,
  working in break order so the earlier item's shift is known:
  - `new_entry` from a list item `E` to a list item `L`:
    `shift(L) = last_entry(E).level + shift(E) + level_change - first_entry(L).level`.
    From a text item, the earlier end's depth is 0, so
    `shift(L) = level_change - first_entry(L).level`.
  - `continue_entry` whose ends are both list entries:
    `shift(L) = earlier_entry.level + shift(E) - later_entry.level`.
  - Every other piece, a `continue_entry` from a text item included, gives 0.
  - A level change above 1, or a shift that would put any entry of `L` below
    level 0, is not applied: `L` keeps shift 0 and the piece is listed as
    `verdict_not_applied` on its break. `level_change` on a join other than
    `new_entry` is ignored.
- **Entries.** `_answer_entry` gives an entry whose first source is a list entry
  that entry's level plus its item's shift. Marker and text come from the
  sources as today. An entry whose first source is a text item or cell keeps
  level 0. A split chain and a unit made from one item keep page extraction's
  levels, since their units come from `_entries`.
- **Chain request.** `_break_text` adds each piece's `level_change`, and the
  chain prompt's `Slots.` sentence says the program sets an entry's level from
  its first source and the verdicts' depth changes. The chain model decides no
  level.
- Page extraction's list rule does not change. Within one page, entries keep
  their levels relative to each other.

### 4. A piece joins items of one role

In the acceptance run, break 74-75 gave a `new_entry` from the heading "i)
Industrial Deepening and Special Economic Zone (SEZ) Development" to the bullets
that open the next page, with `level_change` 1. Assembly made the heading the
first entry of a list unit, which takes the list's role, so the heading left the
outline and the bullets left its section. The rules allowed it: `new_entry` may
end in a text item, and nothing tested the item's role. The same happens to any
piece between two roles, since a unit has one role, taken from one of its items
(`_answer_unit`): a caption joined into a list loses its link, and footnote or
sidebar text joined into body text becomes main text.

- **The rule.** A piece's two ends have the same role. Page furniture stays out
  of every piece, as today. So a heading carries on only into a heading, by
  `continue_text`, such as a title the break cuts, and a heading is never a list
  entry, even when it is numbered or lettered like one. A caption carries on
  only into a caption, a footnote only into a footnote, and so on. Content that
  opens the later page under an item of another role, such as a list under a
  heading that ends the earlier page, starts there with no piece and sits under
  that heading by reading order, as tables and figures do.
- **What the rule covers.** Only `pieces`. Caption links, repeated items,
  markers, containers and boxes are not pieces and keep their own rules, so a
  caption still links to a table or figure of another role.
- **Rules text.** `VERDICT_RULES` gains a `Roles.` paragraph that says this in
  words that name no document type, language or printed word, and spells out the
  heading case, the one seen in a run. Each item line in the page text already
  gives the item's role.
- **Check, in `joins`.** A piece whose two ends have different roles is a strict
  failure. A piece with an end in page furniture is left to `furniture`, so it
  fails once. Strict because the verdict cannot change page extraction's roles,
  and assembly cannot apply the piece without giving part of a unit the wrong
  role. Page furniture in a piece and a caption link whose caption is not a
  caption are strict for the same reason. No new check name.
- **Comparison.** No change. Pieces are compared as today.
- **Assembly.** `_piece_problem` skips such a piece and lists it once as
  `verdict_not_applied`, as it does a piece that ends or starts in page
  furniture, since a strict failure can stay when `check_retries` runs out. Each
  end then stays in its own unit with its own role, and a skipped `new_entry`
  gives its list no level shift.
- The docstrings of `check_joins`, `_piece_problem` and `apply_verdict` say so.

### Readers and output files

- `document.json`'s classes do not change. `Unit.caption_of` and
  `UnitEntry.level` carry the new links and depths, and their docstrings say so.
  `BreakDecision.verdict` embeds the changed `BreakVerdict`.
- Projection's window lines and the outline's text form already show
  `caption_of` per unit, and proposing reads only `section_path` and the
  outline, so no later step changes.
- `report.html`: an item's meta shows its `caption_of_page`; the break card
  lists the verdict's caption links under their own heading and each piece's
  `level_change`; units show `caption_of` and entry levels as today.

## Acceptance Coverage

- `AC-001`, `AC-002`: Decision 1: the heading rule and the kept caption rule in
  `_RULES_LAST`, which the extractor and its verifier both get through `_rules`,
  and the review list's point 5.
- `AC-003`: Decision 1: the outline's `Left out.` rule; `check_headings`
  unchanged.
- `AC-004`: Existing `section_paths`, proposing and projection behavior, once
  the title is a heading node (Decision 1). No new code.
- `AC-005`: Decision 2: `caption_of_page`, the caption rule and the changed
  `check_captions`.
- `AC-006`, `AC-007`: Decision 2: `CaptionLink` in either direction, kept by
  `apply_verdict` and applied by `link_captions` to `Unit.caption_of`.
- `AC-008`: Decision 2: the `VERDICT_RULES` paragraph (judge, verifier, decision
  model) and the `caption_links` check.
- `AC-009`: Decision 2: links are not pieces, so they join no text and form no
  chain; the rules leave a caption that does not name the item unlinked.
- `AC-010`: Decision 2 and Readers: links land in `Unit.caption_of`, which
  projection's windows and the outline's text form already show.
- `AC-011`, `AC-027`, `AC-028`, `AC-029`: Decision 3: `level_change`, the
  `continue_entry` depth rule and the level shift per list item, composed in
  break order.
- `AC-013`: Decision 3: only levels change; marker and text still come from the
  sources.
- `AC-014`, `AC-030`: Decision 3: the `new_entry` and `Nested lists.` rules for
  every model that decides a verdict, and the `joins` checks on `level_change`.
  Decision 4: the `Roles.` rule and the `joins` check that keep every piece,
  list joins included, between items of one role.
- `AC-031`: Decision 3: a non-nested continuation has `level_change` 0 and a
  shift of 0, other joins keep today's levels, and the non-strict lead-in check
  for `continue_entry` stays. Decision 4: a list that opens a page under a
  heading is a separate list, kept apart with its page levels.
- `AC-016`: Every changed answer class follows the structured-output rule in
  Context; mocked tests on each provider are Tester's evidence.
- `AC-017`: Readers: report changes; the unit view needs none.
- `AC-018`: No architectural impact; Developer's and Tester's `just lint` and
  `just test` on Python 3.13 and 3.14 and the committed coverage badge.
- `AC-019`: No architectural impact; the acceptance run the user approves, in a
  new output folder.
- `AC-024`: Decision 4 keeps every piece between items of one role, so break
  74-75's heading stays an outline node with its bullets under it. Acceptance
  rests on a new run and the user's review.
- `AC-020`, `AC-021`: Decision 1, shown by the acceptance run.
- `AC-022`: Decision 2, shown by the acceptance run.
- `AC-023`: Decision 3, shown by the acceptance run.
- `AC-032`: The new and changed docstrings feed the generated reference pages,
  which `just docs-reference` rebuilds during `just lint`. The guides are
  Documenter's.
- `AC-026`: No architectural impact; Documenter updates
  `artifacts/decisions_and_backlog.md`. Lasting design choices to record:
  section titles are headings rather than captions; cross-break caption links
  are verdict links, not pieces; depth across a break is a per-piece level
  change that code composes; a piece joins only items of the same role, and a
  piece that breaks that rule is a strict failure.

## Components

- `extracting/` (`prompts.py`, `schemas.py`, `extraction.py`, `validators.py`):
  heading and caption rules, `caption_of_page`, `check_captions`.
- `verifying/` (`schemas.py`, `prompts.py`, `validators.py`, `verification.py`):
  `CaptionLink`, `caption_links`, `level_change`, the rules, the role rule, the
  `caption_links` and `joins` checks, `compare_verdicts`, and the empty links of
  `no_content` verdicts.
- `review.py`: `caption_links` in `BreakCheckName`.
- `assembling/` (`chains.py`, `prompts.py`, `schemas.py` docstrings,
  `assembly.py`): keeping links and level changes, skipping a piece that joins
  items of two roles, level shifts, `_answer_entry`, `link_captions`, the chain
  request and the outline rule.
- `report/html.py`: the item, break-card and piece displays.

## Interfaces and Contracts

Proposed names. The user approves each before the build step that creates it.

| Name                            | Where                        | Type                                       |
| ------------------------------- | ---------------------------- | ------------------------------------------ |
| `caption_of_page`               | `AnswerItem`, `Item`         | `Literal["before", "after"] \| None`       |
| `CaptionLink`                   | `verifying/schemas.py` class | object with `caption` and `items`          |
| `CaptionLink.caption`           | caption link                 | `str`, a caption item's ID                 |
| `CaptionLink.items`             | caption link                 | `list[str]`, table and figure IDs          |
| `caption_links`                 | `BreakVerdict`               | `list[CaptionLink]`, empty when none       |
| `level_change`                  | `ContinuingPiece`            | `int \| None`, no schema bounds            |
| `caption_links` (check)         | `BreakCheckName`             | check name; also a `verdicts_differ` field |
| `level_change` (compared field) | `verdicts_differ` `details`  | field value                                |

- No new setting, file, folder, hint or review issue. Skipped values use
  `verdict_not_applied`; differences use `verdicts_differ`. Decision 4 adds no
  name: its failure is part of `joins`.
- Page files, verdict files, decision answer files and `document.json` with
  decisions gain required fields with no defaults. Files written before the
  change no longer load and are made again, as a damaged file is today.

## Data and Control Flow

1. Page extraction labels section titles as headings and flags captions whose
   item is on a neighboring page with `caption_of_page`.
2. Page-break verification sends both page files, flags included, and gets a
   verdict with `caption_links` and, on `new_entry` pieces, `level_change`. The
   checks test both, and each piece's end roles, against the two page files, and
   the verifier's comparison counts differences in either.
3. Assembly takes each break's effective verdict, keeps the pieces, links and
   level changes it can apply, computes each list item's shift in break order,
   joins chains, builds entries at page level plus shift, then links captions,
   makes the outline and gives section paths.
4. Proposing, projection and the report read `document.json` as today.

## Technical Acceptance Criteria

- `AC-001`, `AC-002`: Both page prompts hold the heading rule and keep the
  caption rule for a line that only names a nearby item; neither names a
  document type, language, script or printed word.
- `AC-003`: The outline instructions, PDF and text forms alike, make a heading
  unit that titles a section a node even when its section holds only the table
  or figure it names.
- `AC-005`: `check_captions` gives no failure for a caption with `caption_of`
  null and `caption_of_page` set, and a strict failure for a non-caption that
  sets `caption_of_page`.
- `AC-006`, `AC-007`, `AC-009`: For a kept link, the caption's unit's
  `caption_of` holds the unit of each linked item, in either direction across
  the break. A link changes no unit's pieces, text, reading order or
  `section_path`, and `continues` and `find_chains` ignore links.
- `AC-008`: The `caption_links` check returns the strict and non-strict failures
  listed in Decision 2 and nothing for a consistent link; `compare_verdicts`
  reports a link difference also when neither verdict continues.
- `AC-011`, `AC-027`, `AC-028`, `AC-029`: The shift rules in Decision 3 hold for
  a sub-list after a lead-in, entries that go back out on the same page, a
  sub-list that runs over two or more breaks, and a nested list continued by
  `new_entry` or `continue_entry`, whatever level the later page gives its first
  entry.
- `AC-013`: Entries of a shifted item keep their page file's marker and text.
- `AC-014`, `AC-030`: The `joins` check needs `level_change` on `new_entry`
  only, fails a value above 1 strictly, and fails a value below the earlier
  end's negative depth non-strictly except when the earlier item opens its page.
- `AC-031`: A `new_entry` with `level_change` 0 between lists whose ends share a
  level, and every piece that does not start in a list, leaves page levels as
  they are.
- `AC-014`, `AC-030`, `AC-031`, `AC-024`: The verdict rules hold the role rule
  of Decision 4 for the judge, the verifier and the decision model, and name no
  document type, language or printed word. The `joins` check fails strictly a
  piece whose two ends have different roles, neither of them page furniture, and
  passes `continue_text` between two headings. `apply_verdict` skips such a
  piece as `verdict_not_applied`, so a heading that ends the earlier page stays
  a heading unit of its own, and the list that opens the later page keeps its
  page levels and sits in the heading's section. Caption links between a caption
  and a table or figure still apply.
- `AC-016`: The new answer fields have no pattern, bound or default, and the
  stand-in provider accepts every changed request on Anthropic, OpenAI and
  Gemini.
- `AC-017`: `report.html` builds from a folder with links and shifted entries;
  the unit view shows a cross-break link as it shows an on-page one.
- `AC-032`: The reference pages that `just docs-reference` generates describe
  `caption_of_page`, `caption_links`, `level_change` and the `caption_links`
  check, and match the code.

## Build Plan

1. **Page extraction.** `MODIFY` `src/pydelity/extracting/prompts.py`,
   `schemas.py`, `extraction.py` and `validators.py` for Decisions 1 and 2, with
   their tests and the canned extraction answers in `tests/fixtures/`.
2. **Page-break verification.** `MODIFY` `src/pydelity/verifying/schemas.py`,
   `prompts.py`, `validators.py` and `verification.py`, and
   `src/pydelity/review.py`, for Decisions 2 and 3, with their tests, the canned
   verdicts and `tests/pydelity/verifying/conftest.py`. Depends on step 1 for
   `caption_of_page`.
3. **Assembly.** `MODIFY` `src/pydelity/assembling/chains.py`, `prompts.py`,
   `assembly.py` and the docstrings in `schemas.py`: links, shifts, entries, the
   chain request and the outline rule, with tests and canned answers. Depends on
   step 2.
4. **Report.** `MODIFY` `src/pydelity/report/html.py` and its tests.
5. **Reference pages and checks.** Run `just lint` (which regenerates the
   reference pages under `docs/src/content/docs/reference/`) and `just test` on
   Python 3.13 and 3.14, and commit the coverage badge.

6. **One role per piece (Decision 4).** `MODIFY`
   `src/pydelity/verifying/prompts.py` (`VERDICT_RULES`),
   `src/pydelity/verifying/validators.py` (`check_joins`) and
   `src/pydelity/assembling/chains.py` (`_piece_problem`, `apply_verdict`
   docstring), with their tests. Then repeat step 5's checks. Depends on steps 2
   and 3, which are done.

Steps 1 to 3 are the critical path. Step 4 can follow step 2. The decision
prompt needs no step of its own, since `arbiter_instructions` embeds
`VERDICT_RULES`.

## Risks and Follow-up

- **What stops working (no backwards compatibility).** Page files, verdict files
  and decision answer files from earlier versions lack the new fields and are
  made again, which re-runs page extraction and verification. A `document.json`
  whose `decisions` list is not empty no longer loads. Because the prompt
  versions stay at 1, a run must use a new output folder or `--overwrite`;
  resuming `pydelity-output/machakos_county_2026_cfsp/` would make every page
  again.
- **Labels stay a model call.** Section title against caption is still the page
  model's reading. In the earlier run Figure 2's title had role body, not
  caption; if a run gives it body again, no link can be made (`AC-022`), since a
  link needs a caption.
- **Within-page levels are trusted.** Shifts keep each page's relative levels. A
  page that gives a continuing sub-list and the outer entries after it the same
  level, in one list item, puts those outer entries too deep (`AC-027`). Fixing
  levels within one page is a non-goal.
- **Retry cost.** The non-strict missing-link failure sends a verdict back once
  when page extraction flags a caption whose item is not across that break, such
  as two pages away.
- Every canned answer and stand-in provider answer in `tests/fixtures/` needs
  the new required fields.
- The acceptance run costs about as much as the earlier run's $57.53 and needs
  the user's go-ahead.
- **A new acceptance run after Decision 4.** `AC-019` to `AC-024` need a run
  made with the correction. `PROMPT_VERSION` stays 1 and a break's fingerprint
  covers the prompt version, not the rules text, so resuming
  `pydelity-output/machakos_county_2026_cfsp_fixes/` would reuse its old
  verdicts. The run needs a new output folder or `--overwrite` (the last run
  recorded $60.30). Page extraction does not change, so a run that reuses that
  folder's survey and page files would spend about $40 on page breaks onward;
  whether that meets `AC-019` is for Tester and the user.
- **A role that differs across a break splits content.** If page extraction
  gives one passage different roles on two pages, such as a boxed passage that
  is an aside on one page and body text on the next, the piece fails and the
  passage stays two units at the break, as before cross-page joins. Each such
  break goes back until `check_retries` runs out, at about $0.08 a request in
  the Machakos run. Across the 53 local runs' 3,682 page breaks, 2,353 have
  items of different roles on either side, and the models joined across one only
  at break 74-75. So the rule changes no other saved verdict.
- **The fix depends on page extraction's labels.** If page extraction labels a
  list entry as a heading, no list join can reach it, and its sub-list across
  the break stays a separate list at its page levels, as before this cycle. If
  it labels "i) Industrial Deepening..." as body text in a fresh run, the join
  is legal again and the regression returns, with no check to catch it. In the
  acceptance run, page extraction gave ii) to v) on index 75 role `heading` too,
  so i) is labeled the same way as its siblings. A run that reuses the
  acceptance run's page files keeps those labels.

## Alternatives

- **Keep the title a caption and let the outline take captions the contents page
  lists.** It misses Annex V's sub-title, which no contents entry lists.
- **A heading that also sets `caption_of`.** No acceptance condition needs the
  link, and it would loosen the strict rule that only captions set it.
- **No extraction flag; let a caption name nothing.** The check could not tell a
  cross-page caption from one that forgot its item, and the verdict would have
  no evidence to check a link against.
- **Code links a flagged caption to the nearest table or figure on the next
  page.** Code would decide how the document fits together.
- **A new join for a sub-list.** A level change on `new_entry` covers a
  sub-list, the next entry and a return to an outer list with one field.
- **Per-entry depths in the verdict, or levels from the chain model.** Per-entry
  depths cost more and cannot be checked against two page files when a list
  started further back. The chain model sees every page, but the scope asks for
  depth decisions checked against the two pages of a break, and the chain answer
  would repeat the verdict's decision.
- **A non-strict heading failure, with the model's final say.** If the model
  kept the join, assembly would apply it and take the heading out of the
  outline, the regression the user rejected. If assembly skipped it anyway, the
  model's final say would mean nothing.
- **Keep the heading as its own unit and still nest the list under it.** A
  heading is not a list entry, and the settled rule already puts content under
  the heading before it by reading order.
- **Bar only `new_entry` from headings.** `continue_entry` from a heading takes
  it out of the outline in the same way, and `continue_text` between a heading
  and body text either does that or puts body text into a heading node.
- **Keep headings out of pieces but allow other mixed roles.** A caption joined
  into a list would lose its link, and footnote or sidebar text joined into body
  text would become main text. The same-role rule costs the same code and
  changes no saved verdict (the user's choice).
