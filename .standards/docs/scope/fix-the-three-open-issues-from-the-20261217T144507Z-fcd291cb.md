<!-- STANDARDS
Artifact: SCOPE
Cycle: fix-the-three-open-issues-from-the-20261217T144507Z-fcd291cb
-->

# Fix three problems from the Machakos county run

## Goal

A real run on `data/machakos_county_2026_cfsp.pdf` showed three ways pydelity
puts content in the wrong place or loses the link between two parts of a
document. They are the three items under **Open issues** in
`artifacts/decisions_and_backlog.md`. This work fixes them for any document,
language and writing direction, and uses the Machakos run as evidence.

1. **Section titles that also name a table.** A title that heads a section and
   names the one table or figure under it, such as Annex I's title above its
   table, came out as a caption on some pages and as a heading on others in the
   same run. Captions never reach the outline, so Annex I to III and Annex V's
   "Development Expenditure" sub-title are missing from `document.json`'s
   outline and their tables sit under the section before. `schema_notes.json`
   and `domain.json` carry those wrong sections forward. Once fixed, every such
   title heads its own section and its table or figure sits under it.
2. **A caption and its item on consecutive pages.** Figure 2's title is the last
   line of one page, and its chart opens the next. Nothing links a caption to an
   item on another page, so `document.json` has no link between them. Once
   fixed, `document.json` links a caption to the figure or table it names on the
   page before or after.
3. **A sub-list whose lead-in ends the page before.** Entry 10's lead-in ends
   one page, and its sub-list i. to iv. opens the next at level 0. No join can
   nest it, so the document's one list becomes two. Once fixed, such a sub-list
   joins its list under the entry before the break, and every nested list keeps
   its depth when it goes on across a break.

## Constraints

- The **Rules and decisions** in `artifacts/decisions_and_backlog.md` apply.
  Among them:
  - No prompt, rule, field or default assumes a document type, language or
    writing direction. A workaround found in a real run is evidence, not the
    fix.
  - The model decides how the document fits together, and code keeps the books.
    Code follows the model's links and copies, and assembly never edits a kept
    piece's text.
  - The model has the final say after a check retry, except on strict failures.
    Each check sits in Pydantic classes, `<step>/validators.py` or the step's
    verifier. Code's measurements of the PDF are hints.
  - Target maturity is Level 3.
- Settled and not to reopen: tables and figures stay under the heading before
  them in reading order.
- The user approves every new name before the build step that creates it:
  fields, join types, checks, hints, review issues, files, folders and settings.
- No backwards compatibility is kept. Changed page files, page-break verdicts,
  `document.json` and later outputs replace their old forms with no aliases,
  migrations, fallbacks or kept defaults, and output folders from earlier
  versions may stop loading. `PROBE_VERSION`, every `PROMPT_VERSION` and every
  `schema_version` keep their first values.
- Real runs spend the user's API keys. Each one needs the user's go-ahead first
  and records its spend. Acceptance runs use Anthropic only (the user's choice,
  2026-12-17). Automated tests mock every model call and make no network calls
  to providers.
- Reviews raise only major issues (the user's choice, 2026-12-17). On input the
  release targets, a finding must make the delivered output wrong, lose money,
  fail a run, or break a function that acceptance relies on. Smaller problems
  are recorded as limitations.
- New test PDFs are real public documents the user approves, under 500 KB each.
- Python 3.13 and 3.14. Scripts, `just` recipes, hooks and CI work without
  `.standards/`. Shipped code, config, docstrings and docs never mention the
  development process.

## Non-goals

- A caption and its item, or a lead-in and its sub-list, on pages that do not
  follow each other, such as on either side of a full-page figure or a blank
  page. **Postponed work** already lists content that continues between pages
  that do not follow each other.
- A fix for the Machakos PDF alone, such as an extraction instruction or a
  per-document setting.
- Changing list levels in any case other than a list nested across a page break
  as work item 3 describes, such as a list whose levels page extraction got
  wrong within one page.
- New views in the HTML report beyond showing caption links across a break.
- The other items under **Postponed work**.

## Work

### 1. A title that heads a section and names its table or figure gets its own section

**Intent:** Annex I to III lost their sections, and Annex V's "Development
Expenditure" sub-title lost its own, because page extraction called those titles
captions. Titles with the same layout elsewhere in the run came out as headings.
Every such title needs one label, and that label must let it head its section,
so that the content under it is placed and described under the right section.

**Done when:**

- `AC-001`: The instructions that page extraction and its verifier follow say
  how to label a line that both titles a section of the document and names the
  table or figure under it. Every such line gets the same label, and that label
  lets it head its section in the outline. The wording assumes no document type,
  language or writing direction.
- `AC-002`: Those instructions still have a line that only names a nearby table
  or figure, such as a numbered figure or table title inside a section, labeled
  a caption that links to that item.
- `AC-003`: Assembly's outline instructions have a title labeled under `AC-001`
  placed as a node that heads its section, not left out as the title of a table
  or figure, and the outline's checks accept it as a node.
- `AC-004`: When the outline places such a title as a node, the table or figure
  under it gets a `section_path` that ends at that node, and the domain schema's
  evidence pack and projection's windows place that table or figure under that
  section.

**Depends on:** None.

### 2. A caption and the figure or table it names stay linked across a page break

**Intent:** A caption can end one page while its figure or table opens the next.
A figure or table can also end one page while its caption, such as a source
line, opens the next. `document.json` must link them, so that later steps and
other readers of the file do not have to guess, as projection did in the
Machakos run. This covers figures and tables in either order (the user's choice,
2026-12-17).

**Done when:**

- `AC-005`: Page extraction's instructions have a line that names a figure or
  table on the page before or after labeled a caption. Page extraction's checks
  neither send a page answer back nor list an issue only because a caption's
  item is not on its own page.
- `AC-006`: When a caption ends one page and names the figure or table that
  opens the next, `document.json` links the caption's unit to the unit that
  holds that item, in the same way it links a caption to an item on its own
  page.
- `AC-007`: When a figure or table ends one page and its caption opens the next,
  `document.json` links them in the same way.
- `AC-008`: The instructions of each model that decides such a link say when a
  caption names a figure or table across the break, in wording that assumes no
  document type, language or writing direction. Code checks that each link is
  consistent with the two page files.
- `AC-009`: A caption and a figure or table on consecutive pages that the
  caption does not name stay unlinked. A link across a break joins no text and
  moves no unit out of reading order or into another section.
- `AC-010`: Every later step that shows a unit's caption links to its model,
  such as projection's windows, shows links across a break the same way.

**Depends on:** None.

### 3. Nested lists keep their depth across a page break

**Intent:** A list entry can end a page with a lead-in, such as "Specifically,
the County Fiscal Strategy Paper desires to;", while its sub-list opens the next
page. Page extraction sees no parent entry on that page and gives the sub-list
level 0, and no join can nest it, so `document.json` keeps two lists where the
document prints one. The same loss of depth can happen wherever a nested list
goes on across a break, so this work covers the entries after such a sub-list, a
nested list that runs onto later pages, and a sub-list that starts before a
break (the user's choice, 2026-12-17).

**Done when:**

- `AC-011`: When the last entry of a list before a page break leads into a
  sub-list that opens the next page, `document.json` holds that entry and the
  sub-list in one list unit. The sub-list's entries sit one level below that
  entry and keep their depths relative to each other.
- `AC-027`: Entries on the later page that follow the sub-list go back to the
  depth of the list they continue, whether that is the parent entry's own list
  or a list further out.
- `AC-013`: Every sub-list entry keeps its text and marker exactly as its page
  file gives them.
- `AC-028`: When a sub-list nested under `AC-011` goes on across later page
  breaks, its entries on each later page, and any lists nested in them, keep the
  depth the sub-list was given, whatever levels page extraction gave them on
  their own page.
- `AC-029`: When a nested list starts before a page break and goes on after it,
  its entries after the break, and any lists nested in them, keep the depth of
  the list they continue, whatever levels page extraction gave them on their own
  page.
- `AC-014`: The instructions of each model that decides whether a list that
  opens a page is a sub-list of the last entry before the break say when it is,
  in wording that assumes no document type, language or writing direction. Code
  checks that each such answer is consistent with the two page files.
- `AC-030`: The instructions of each model that decides where entries after a
  break go say how deep entries that continue a nested list sit, in wording that
  assumes no document type, language or writing direction. Code checks that each
  such answer is consistent with the two page files.
- `AC-031`: A list that opens a page and neither is a sub-list of the last entry
  before the break nor continues a nested list, such as the next entry of a list
  that is not nested or a separate list, is joined or kept apart as it is today,
  with the levels page extraction gave it. A lead-in still does not carry on as
  text into a first entry with its own marker.

**Depends on:** None.

### 4. Everything that reads the changed outputs keeps working

**Intent:** The fixes change page files, page-break verdicts and
`document.json`. Every request and every reader of those files must keep
working, on every provider.

**Done when:**

- `AC-016`: Mocked tests show that every changed request works on Anthropic,
  OpenAI and Gemini models.
- `AC-017`: `report.html` builds from an output folder that holds caption links
  across a break and nested sub-lists, and shows a unit's caption links across a
  break as it shows those on one page.
- `AC-018`: `just lint` and `just test` pass on Python 3.13 and 3.14, and the
  coverage badge is current.

**Depends on:** 1 to 3.

### 5. A full Machakos run accepts the work

**Intent:** Acceptance rests on the user's review of a real run of the whole PDF
on Anthropic (the user's choice, 2026-12-17). The run needs the user's go-ahead
and records its spend. The earlier run's outputs in
`pydelity-output/machakos_county_2026_cfsp/` are the baseline it is compared
with.

**Done when:**

- `AC-019`: A run of the whole of `data/machakos_county_2026_cfsp.pdf` with the
  earlier run's settings finishes and records its spend.
- `AC-020`: In that run, the titles of Annex I to III (page indexes 106 to 108)
  and Annex VI to VIII (page indexes 123 to 125) are outline nodes at the same
  level as Annex IV's title, Annex IV's "ii. Development Expenditure" (page
  index 113) and Annex V's "Development Expenditure" (page index 118) are nodes
  under their annexes, and the contents entries for Annex I to III match their
  nodes.
- `AC-021`: In that run, each table under those titles has a `section_path` that
  ends at its own annex or sub-title, so none sits under "4.5 Adherence to
  Fiscal Responsibilities" or Annex V's "i. Recurrent Expenditure", and
  `schema_notes.json` and `domain.json` place those tables under the same
  sections, as the user confirms on review.
- `AC-022`: In that run, `document.json` links "Figure 2: East Africa Growth
  Projections", the last line of page index 17, to the chart that opens page
  index 18.
- `AC-023`: In that run, `document.json` holds entry 10 (page index 9) and its
  sub-list i. to iv. (page index 10) in one list unit, with i. to iv. one level
  below entry 10.
- `AC-024`: The user accepts the run on review. Outside the pages above,
  headings, captions, lists and sections are no worse than in the earlier run.

**Depends on:** 1 to 3.

### 6. The docs and the decisions file describe the new behavior

**Intent:** Users learn from the guides and reference pages how pydelity labels
these titles, links captions across a break and nests sub-lists, and the
project's decision log stays current.

**Done when:**

- `AC-032`: The guides and generated reference pages describe how a title that
  heads a section and names its table or figure is labeled and placed, how
  captions link to figures and tables across a page break, how a sub-list nests
  under the entry before a break, and how a nested list keeps its depth when it
  goes on across a break. The reference pages match the code.
- `AC-026`: `artifacts/decisions_and_backlog.md` no longer lists the three
  issues under **Open issues**, records this cycle's lasting decisions under
  **Rules and decisions**, and lists any work moved out of the cycle under
  **Postponed work**.

**Depends on:** 1 to 5.

## Retired Acceptance Identifiers

- `AC-012`: Retired because it said only that entries after the sub-list are not
  nested under the parent entry. The user asked (2026-12-17) that they go back
  to the depth of the list they continue. Replaced by `AC-027`.
- `AC-015`: Retired because it kept today's levels for every list that opens a
  page and is not a sub-list, which would include a nested list that goes on
  across a break. Replaced by `AC-031`, which leaves those to `AC-028` and
  `AC-029`.
- `AC-025`: Retired because the docs must also describe nested lists keeping
  their depth across a break. Replaced by `AC-032`.

## Assumptions

- The earlier run's settings are Anthropic `claude-opus-5-5`, effort `high`, no
  verifiers, styles off, `neighbor_pages` 1 and the spelling guide on, as
  `.standards/CONTEXT.md` records. With verifiers off, mocked tests alone show
  the changed verifier and decision instructions.
- The acceptance run writes to a new output folder, so the earlier run's outputs
  stay for comparison, and costs about as much as the earlier run's $57.53.
