<!-- STANDARDS
Artifact: DEVELOPMENT
Cycle: investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b
-->

# Development Plan

`Cycle`: `investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b`
`Mode`: `STEPWISE` `User Style`: `tony` `User Style Locked`: `false` `Status`:
`PROPOSED` `Verification Cadence`: `AFTER_IMPLEMENTATION` `Current Increment`:
`NONE`

## Implementation Contract

- `Scope`:
  `.standards/docs/scope/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
- `Architecture`:
  `.standards/docs/specs/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
- `Request`: fix 22 of the 23 issues in `artifacts/issues_to_fix.md` (all but
  issue 15), as scoped in `AC-001` to `AC-037` and designed in the technical
  design. Paths below are under `src/pydelity/` unless they start with another
  top folder.

## Build Steps

### DEV-001 — Survey: printed page numbers need agreement; note and region rules

`Status`: `PENDING` `Depends On`: `NONE` `Acceptance`: `AC-001, AC-002, AC-003`

**Goal**

The probe keeps a number from a page's text as its printed page number only when
another page shares its style and offset, and the survey prompts name pages by
page index in continuation notes and ask for region boxes that hold all their
content.

**Affected Area**

`surveying/probe.py` (`_choose_text_numbers` and its docstring),
`surveying/prompts.py` (the conventions paragraph's continuation-note rule and
the region rule both survey prompts use).

**Expected Outcome**

A candidate whose `(style, offset)` key no other page shares is never chosen,
even as a page's only candidate; pages that print 5, 6 and 7 at the bottom keep
them. Both survey prompts (request and verifier) state the page-index rule for
continuation notes and the whole-content region box rule. `PROBE_VERSION` and
`PROMPT_VERSION` stay at 1.

**Self-Check**

`uv run --locked pytest tests/pydelity/surveying`; `just lint-python`; the probe
on fixture PDFs with printed page numbers, printing each page's printed number;
both survey prompts printed and the new rules read. Grep changed shipped files
for process words.

### DEV-002 — Stored lines carry grid boxes and are read once per page

`Status`: `PENDING` `Depends On`: `NONE` `Acceptance`: `AC-012`

**Goal**

`read_page_text` returns each stored line with its box on the upright image's
grid and drops a line whose text and grid box equal a line already read on the
page. Every reader uses the new shape.

**Affected Area**

`extracting/text_layer.py` (`read_lines`, `PageText.lines`, module docstring),
`extracting/validators.py` (text hints and `comparison_status` read each line's
text), `extracting/extraction.py` (`comparison_status` call).

**Expected Outcome**

`PageText.lines` is a tuple of `(text, (x0, y0, x1, y1))` pairs in stored order.
A page that stores one line twice in the same box gets it once, so an answer
holding it once gets no `text_dropped` hint. A line printed in two places still
counts twice. Text hint results on other pages are unchanged. The probe and its
`line_boxes` are unchanged.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting`; `just lint-python`;
`read_page_text` on a fixture PDF page, printing lines and boxes. Existing tests
that build `PageText` with plain strings are expected to fail on the new shape
and are listed for Tester.

### DEV-003 — Hidden form fields left out; figure crops get a margin

`Status`: `PENDING` `Depends On`: `NONE` `Acceptance`: `AC-013, AC-015`

**Goal**

`page_context` leaves out a form field whose box has no width or height, and
each figure crop is widened by `crop_margin_pt` on every side before it is
clamped to the page.

**Affected Area**

`extracting/extraction.py` (`page_context`, `_crop_box`),
`extracting/schemas.py` (`RenderingSettings.crop_margin_pt`),
`extracting/rendering.py` (`RENDERING_SETTINGS` sets 12).

**Expected Outcome**

A zero-size field is absent from `PageContext.form_fields`, so neither the page
request's field list nor the `form_fields` hint sees it; visible fields are
still listed and checked. A figure box a few points short of the figure crops
the whole figure; the item's stored box is unchanged; a box with no width or
height still crops the whole page. Page files show
`inputs.rendering.crop_margin_pt`.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting`; `just lint-python`;
`just docs-reference` (page file reference gains the field); `page_context` on a
fixture form PDF listing its fields; a crop box computed for a sample figure
box.

### DEV-004 — Notation rule and ruby-aware text hints

`Status`: `PENDING` `Depends On`: `DEV-002` `Acceptance`:
`AC-007, AC-008, AC-009, AC-010`

**Goal**

The extraction prompt gains a notation paragraph in `_RULES_LAST`, and the text
hints read each answer piece in whichever of two forms shares more runs with the
stored lines: the whole piece, or the piece split at one level of parentheses on
one line (ASCII and full-width).

**Affected Area**

`extracting/prompts.py` (`_RULES_LAST`), `extracting/validators.py`
(`text_added`, `text_dropped`, `comparison_status` and their helpers).

**Expected Outcome**

Both page prompts (extractor and verifier) state the raised and lowered forms
(8², 10⁻², m³, CO₂, aₙ, also across a wrap), symbol characters (×, −, ±, √, ≤,
°, π, ½), set-apart and inline formulas with no Unicode form as formula items
with text and LaTeX, and ruby as a parenthesized reading after its word. An
answer line `X（Y）` against stored lines `X` and `Y` gets no text hint, nor
does 8² against a stored 82 or CO₂ against CO2. A piece with no parentheses
counts once, as today.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting`; `just lint-python`; both
prompts printed and the notation paragraph read; the text hints run on a small
built answer and page text with ruby and superscripts, showing no differences.

### DEV-005 — Spelling guide

`Status`: `PENDING` `Depends On`: `DEV-002, DEV-004` `Acceptance`:
`AC-004, AC-005, AC-006`

**Goal**

`advanced.extraction.spelling_guide` (default on), copied into
`PageContext.spelling_guide`, makes a page whose survey text rating is `good`
send its sanitized stored lines as a spelling guide, with the guide rules in the
system message of the extractor and verifier.

**Affected Area**

`config/schemas.py` (`ExtractionConfig.spelling_guide`), `extracting/schemas.py`
(`PageContext.spelling_guide`), `extracting/extraction.py` (`page_context`,
`request_sizes`, `request_sizes_before_survey` and its callers),
`extracting/prompts.py` (`extract_page`, `verify_page`, system paragraphs, the
guide section after the form fields), `extracting/llm.py` (passes the guide
lines), `extracting/text_layer.py` (guide line sanitizing: unreadable characters
out, presentation forms in NFKC).

**Expected Outcome**

With the setting on, the system message holds the spelling-guide paragraph and
the "Hints" and "Text from the image" paragraphs mention the guide; the rule
precedence is image, then guide letters, then notation form; stored text the
image does not show is never copied; a symbol takes its stored character while
the image decides how many. A `good` page's user message lists its stored lines,
one JSON string per line, after the form fields. A `none` or `garbled` page, and
every page with the setting off, sends no stored lines beyond repeated lines and
form field values. The setting is in the page fingerprint through `PageContext`.
The cost estimate adds `text.chars` to the extractor and verifier request sizes
for a page the guide applies to, before and after the survey.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting tests/pydelity/config tests/pydelity/test_api.py tests/pydelity/test_cli.py`;
`just lint-python`; `just docs-reference` (configuration and page file
references); the prompts of a fixture page printed with the setting on and off.
The existing test that asserts no stored text lines are sent is expected to fail
and is listed for Tester.

### DEV-006 — A table whose row holds a heading and list fails the content check

`Status`: `PENDING` `Depends On`: `NONE` `Acceptance`: `AC-011`

**Goal**

`_table_problems` fails a table of two or more columns with a row of one cell
spanning every column whose text has a non-marker line followed directly by at
least two lines that start with list markers. The one-character marker rule is
shared with projection's `_drop_marker`.

**Affected Area**

`extracting/validators.py` (`_table_problems`), `utils/text.py` (shared marker
helper), `projecting/validators.py` (`_drop_marker` uses it).

**Expected Outcome**

Such an answer is sent back under the existing `content` check with a message
naming the row. A table whose bulleted cells sit in a grid of several columns
passes. Projection's marker dropping behaves as before.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting tests/pydelity/projecting tests/pydelity/utils`;
`just lint-python`; `just docs-reference` (check docstrings); `run_checks` on a
built answer with a boxed table and one with a bulleted grid.

### DEV-007 — Hint `text_outside_box`

`Status`: `PENDING` `Depends On`: `DEV-002, DEV-004` `Acceptance`: `AC-014`

**Goal**

A new extraction hint, after `text_added` in `HINTS`, lists each text item whose
box holds less than half the runs of the stored lines that match it.

**Affected Area**

`extracting/validators.py` (new hint, `HINTS`), `review.py`
(`ExtractionHintName`).

**Expected Outcome**

On a `compared` page, each stored line of at least `_MIN_TRIGRAMS` runs is
matched to the text items holding at least `_FOUND_SHARE` of its runs and given
to the one whose box is nearest its center; an item is listed with `item_ref`
and its share when the share of its lines' runs centered inside its box is below
`_FOUND_SHARE`. An item whose box holds all its lines' centers is never listed,
and the hint returns nothing when `comparison_status` is not `compared`. The
difference goes on the review list and never sends an answer back.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting`; `just lint-python`;
`just docs-reference`; the hint run on a built answer with one box that misses
its line and one that holds it.

### DEV-008 — `caption_of` lists refs

`Status`: `PENDING` `Depends On`: `NONE` `Acceptance`: `AC-016, AC-017, AC-018`

**Goal**

A caption's `caption_of` is a list in the page answer, the page file and the
units of `document.json`, and every check, link, request and report reader
handles the list.

**Affected Area**

`extracting/schemas.py` (`AnswerItem`, `Item`), `extracting/prompts.py` (caption
rule), `extracting/validators.py` (`check_captions`), `extracting/extraction.py`
(`_item` mapping), `assembling/schemas.py` (`Unit`), `assembling/chains.py`
(`link_captions`), `verifying/prompts.py`, `assembling/prompts.py`,
`projecting/prompts.py` (send the list as it is), `report/html.py` (links every
captioned item or unit).

**Expected Outcome**

The caption rule asks the model to list each part of a table or figure printed
in parts. `check_captions` passes a caption naming one or two items on the page
and fails a null or empty list, a repeated ref, or a ref not on the page,
another caption or itself; a non-caption with `caption_of` still fails. The page
file keeps only refs on the page as item IDs, null when none remain.
`Unit.caption_of` holds each unit once, null when no unit holds any. Requests
and `report.html` show every item a caption names. `schema_version` stays
`"1.0"`.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting tests/pydelity/assembling tests/pydelity/verifying tests/pydelity/projecting tests/pydelity/report`;
`just lint-python`; `just docs-reference`; the caption check on built answers;
`link_captions` on a built two-part caption.

### DEV-009 — Page breaks: a marked entry starts a new entry

`Status`: `PENDING` `Depends On`: `NONE` `Acceptance`: `AC-019, AC-020`

**Goal**

`_continue_entry_problems` fails `joins` when the later end is a list entry with
a non-blank marker, and the page-break prompt and the `earlier_entry` and
`later_entry` descriptions say only `continue_entry` sets them.

**Affected Area**

`verifying/validators.py`, `verifying/prompts.py` ("Pieces" paragraph, the
`new_entry` line, the marker rule), `verifying/schemas.py` (field descriptions).

**Expected Outcome**

A verdict joining a text item to an entry marked "1." fails `joins`; a join to a
first entry with a blank or null marker gets no new failure. The prompt says a
printed number or bullet starts a new entry after a lead-in as after another
entry, and that `new_entry` leaves both entry fields null. Assembly's
`verdict_joins` follows.

**Self-Check**

`uv run --locked pytest tests/pydelity/verifying tests/pydelity/assembling`;
`just lint-python`; `just docs-reference`; the checks run on a built verdict;
the prompt printed.

### DEV-010 — Domain schema prompt rules

`Status`: `PENDING` `Depends On`: `NONE` `Acceptance`:
`AC-021, AC-022, AC-024, AC-025, AC-026, AC-027`

**Goal**

The schema prompts state the rules for paired languages, left-out sections,
table rows, whole-cell fields, form prompts and mixed blocks.

**Affected Area**

`proposing/prompts.py` (`AC-022` in the "Sections" entry rule that proposals and
mappings share; the others in the proposal's design rules).

**Expected Outcome**

Printed prompts hold: two languages share a record only inside one top-level
section; leave out only a section with nothing worth keeping beyond its heading
or one the instructions ask to leave out; a row gives one cell per column, left
to right, null for empty, a spanned cell repeated; a per-language cell also gets
a whole-cell field; a fill-in field gets a field for its printed prompt; a
section mixing paragraphs, lists or tables keeps them in one array of blocks
with a kind field.

**Self-Check**

`uv run --locked pytest tests/pydelity/proposing`; `just lint-python`; the
proposal and mapping prompts printed for a fixture document.

### DEV-011 — Domain schema issue `section_left_out`

`Status`: `PENDING` `Depends On`: `NONE` `Acceptance`: `AC-023`

**Goal**

`_write_notes` adds one `section_left_out` issue for each kept section with a
null `path`, so it shows on the review list when the run pauses before
projection.

**Affected Area**

`review.py` (`SchemaIssueName`, `IssueName`, `ReviewIssue.details` docstring),
`proposing/domain_schema.py` (`_write_notes`),
`scripts/generate_reference_docs.py` (hand-written entry).

**Expected Outcome**

Each issue has `step` `schema`, `details` `unit`, `heading_path`, `pages`
(sorted, by the rule `Placement.section` uses) and `reason`, `page_index` the
first page, and a message starting with the name that gives the heading, pages
and reason. The text before the first heading gets none. Nothing is sent back.

**Self-Check**

`uv run --locked pytest tests/pydelity/proposing`; `just lint-python`;
`just docs-reference`; `_write_notes` on a built answer with a left-out section,
showing the issue in `schema_notes.json`.

### DEV-012 — Projection merge keeps uncited items and repeated values in place

`Status`: `PENDING` `Depends On`: `NONE` `Acceptance`: `AC-028, AC-029`

**Goal**

`_sorted` gives an item with no ordering unit the key of the nearest keyed item
before it, else the first after it; `_combined` matches given items only against
kept items, each at most once. The module docstring states both rules.

**Affected Area**

`projecting/merging.py` (`_sorted`, `_combined`, module docstring).

**Expected Outcome**

A row `[null, copy, null]` keeps its order; an uncited record in the middle of a
record array keeps its place; an array in which no item has a key keeps merge
order. `[]` and `[a, null, null]` merge to `[a, null, null]`.

**Self-Check**

`uv run --locked pytest tests/pydelity/projecting`; `just lint-python`;
`merge_answers` on built window answers for both cases.

### DEV-013 — Records held in one window give every required field

`Status`: `PENDING` `Depends On`: `NONE` `Acceptance`: `AC-030`

**Goal**

`walk_answer` takes the places in the window's own units, and the `shape` check
fails a record whose citations all lie in them and which lacks a `required`
property with no empty value. The `_FILLING` paragraph says so.

**Affected Area**

`projecting/validators.py` (`walk_answer`, `run_projection_checks`),
`projecting/prompts.py` (`_FILLING`).

**Expected Outcome**

A window answer with such a record missing a required string is sent back under
`shape`; a record that carries on into another window still passes; a missing
property that `null`, `[]` or an empty object completes never fails. The merge's
walks and `domain_invalid` are unchanged.

**Self-Check**

`uv run --locked pytest tests/pydelity/projecting`; `just lint-python`;
`just docs-reference`; `run_projection_checks` on a built window answer.

### DEV-014 — Projection prompt rules for bulleted strings and table rows

`Status`: `PENDING` `Depends On`: `NONE` `Acceptance`: `AC-031, AC-032`

**Goal**

The projection prompt says lines that start with list markers fill an array of
strings one quote per line without the marker, and states the table row rule.

**Affected Area**

`projecting/prompts.py` (`_VERBATIM` or `_FILLING`; a table-row paragraph).

**Expected Outcome**

The printed prompt holds both rules: one cell per column, left to right, null
for empty, never left out; a spanning cell repeated in every column and row it
covers, header and body rows alike; a row whose only cell spans the table stays
one cell.

**Self-Check**

`uv run --locked pytest tests/pydelity/projecting`; `just lint-python`; the
projection prompt printed for a fixture window.

### DEV-015 — Coverage counts table cells through copies and quotes; `partly_cited`

`Status`: `PENDING` `Depends On`: `DEV-012` `Acceptance`: `AC-033, AC-034`

**Goal**

`merge_answers` also returns the covering places and the texts that cite each
place, and `coverage_sections` uses them: table units, rows and cells count only
through a copy or quote, and a covered place missing one of its words is listed
`partly_cited`.

**Affected Area**

`projecting/merging.py` (`MergedAnswers`, `merge_answers`, `coverage_sections`),
`projecting/schemas.py` (`UncitedReason`, `CoveragePlace.reason`,
`DomainCoverageFile` docstrings), `projecting/projection.py` (passes the new
fields), `report/html.py` (`_coverage_reason`).

**Expected Outcome**

A table a record cites whole, with one cell no value cites, lists that cell. A
cell cited by a quote holding half its words lists as `partly_cited` with `path`
and `window`, not also `uncited`, and none of its parts are listed. Two quotes
that split one unspaced run cover it. `report.html` gives the `partly_cited`
wording.

**Self-Check**

`uv run --locked pytest tests/pydelity/projecting tests/pydelity/report`;
`just lint-python`; `just docs-reference`; coverage built from saved or built
window answers, showing the new entries.

### DEV-016 — Projection issue `section_uncited`

`Status`: `PENDING` `Depends On`: `DEV-015` `Acceptance`: `AC-035`

**Goal**

`_write_outputs` builds the coverage sections before `domain.json` and adds one
`section_uncited` issue per section listing a place whose reason is not
`left_out`.

**Affected Area**

`review.py` (`ProjectionIssueName`, `ReviewIssue.details` docstring),
`projecting/projection.py` (`_write_outputs`),
`scripts/generate_reference_docs.py` (hand-written entry).

**Expected Outcome**

Each issue has `step` `projection`, `details` `unit` (null before the first
heading), `heading_path`, `places` and `pages`, `page_index` the first page of
its first listed place, and a message naming the section by its heading path or
the text before the first heading. Nothing is sent back. A re-merge from saved
window answers writes them with no request.

**Self-Check**

`uv run --locked pytest tests/pydelity/projecting tests/pydelity/pipeline`;
`just lint-python`; `just docs-reference`; a projection re-merge on built
answers showing the issue in `domain.json`.

### DEV-017 — Whole-tree lint and test pass

`Status`: `PENDING` `Depends On`:
`DEV-001, DEV-002, DEV-003, DEV-004, DEV-005, DEV-006, DEV-007, DEV-008, DEV-009, DEV-010, DEV-011, DEV-012, DEV-013, DEV-014, DEV-015, DEV-016`
`Acceptance`: `AC-036`

**Goal**

The whole tree passes `just lint` with regenerated reference pages, and
`KEEP_GOING=1 just test` runs every test, so the failures left are only tests
that assert behavior this cycle replaces.

**Affected Area**

Generated pages in `docs/src/content/docs/reference/`; no new code unless the
whole-tree run finds a defect in this cycle's changes.

**Expected Outcome**

`just lint` passes with no generated page stale. Each remaining test failure is
traced to a replaced behavior and listed, with its file and the step that
changed the behavior, for Tester. The smoke script's stand-in requests still
match. No shipped file mentions the development process.

**Self-Check**

`just lint`; `KEEP_GOING=1 just test` with `.cache/test-errors` read; a grep of
changed shipped files for process words; `git diff --stat`.

## Plan Notes

- Names to approve before the step that creates them (from the design's table):
  `advanced.extraction.spelling_guide` and `PageContext.spelling_guide`
  (DEV-005), `crop_margin_pt` (DEV-003), `text_outside_box` (DEV-007),
  `section_left_out` (DEV-011), `partly_cited` (DEV-015), `section_uncited`
  (DEV-016). A renamed one replaces the proposal in its step.
- `AC-037` (user guides) is Documenter's work; no Developer step. The generated
  reference pages carry the docstrings the design asks for.
- Every `PROMPT_VERSION`, `PROBE_VERSION` and `schema_version` stays at its
  current value, with its comment unchanged.
- Developer does not edit tests. Existing tests that assert replaced behavior
  (the `PageText` shape, `caption_of` as a string, no stored text in page
  requests, and any others a step finds) fail in self-checks; each step lists
  them for Tester.
- No step sends a model request. Real runs on the issue PDFs happen after
  implementation review and only with the user's approval.
- Project references loaded: `NONE` (`.standards/project-references/` is
  absent).
- Suspended assignment: before approval, the user asked to add a new requirement
  (the model keeps its answer when it gives the same decision after a check
  retry), routed to `SCOPING` as rework. This plan was never approved and no
  code changed. On return, reconcile it against the revised scope and design,
  add steps for the new requirement, and present it again as `PROPOSED` with the
  user style still unlocked.
