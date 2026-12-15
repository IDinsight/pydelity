<!-- STANDARDS
Artifact: SCOPE
Cycle: investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b
-->

# Fix the issues found in real runs

## Goal

Real runs of pydelity 0.7.1 turned up 23 issues, recorded in
`artifacts/issues_to_fix.md`. Each issue gives what was seen, the cause, a
proposed fix, tests and a check. This cycle fixes every issue except 15
(formatting), which moves to a later cycle. The fixes stop runs from losing or
misplacing printed content, stop false review items, and make gaps that do
remain show on the review list before the next step is paid for.

After implementation review the user recorded issues 24 to 27, and this cycle
fixes them too. Runs of this cycle's changes showed that the spelling guide
dropped printed symbols that 0.7.1 kept (24), that figure text alternating
languages has no field that can hold it (25), and that the schema and projection
prompts gave opposite rules for a full-width table row (26). Issue 27 dates from
when projection was added: projection fails on every OpenAI model before its
first answer.

Runs of those fixes showed two more gaps, also fixed in this cycle. The schema
gave the whole-text field only to table cells and its shared bilingual record,
not to the headings, titles and labels it split by language (25). Pages that
send no guide lines, such as scans, got no rule to write symbols drawn as
graphics, so pointers on scanned forms came and went from run to run (28).

During development the user added one rule for every step. When a check sends an
answer back and the model gives the same decision again, its answer is kept,
because the model sees the document and code cannot foresee every layout.

Issues by step: survey 14 and 21; page extraction 2, 3, 4, 5, 8, 19, 20, 22, 24
and 28; page breaks 18 and 23; domain schema 9, 10, 11, 13, 16, 17, 25 and 26;
projection 1, 6, 7, 11, 12, 16 and 27. The design choices settled in scoping are
written into the acceptance conditions below.

## Constraints

- Every `PROMPT_VERSION`, `PROBE_VERSION` and output `schema_version` stays at
  its current value (`1` or `"1.0"`), including where a prompt, a measurement
  rule or a field such as `caption_of` changes. Their code comments stay as they
  are. A saved run shows a change only after `--overwrite`, a new output folder
  or deleting that step's outputs.
- No backwards compatibility is kept. A changed field, setting or output
  replaces the old form outright, with no aliases, migrations or fallbacks.
  Output folders written by 0.7.1 may stop loading.
- Acceptance needs no request to a provider. Tests mock every model call. After
  implementation review, the user runs each issue's "Check" from
  `artifacts/issues_to_fix.md` on the real PDFs and looks for regressions; those
  runs are not acceptance conditions.
- Rules stay document-type agnostic. No prompt rule, field or default may assume
  a document type, language or writing direction. The issues' PDF-specific
  workarounds are evidence, not the fixes.
- Hints never send an answer back. A check may send an answer back within
  `check_retries`. An answer that only repeats failures the model was told about
  is kept unless one of them is strict, and a final failing answer is kept and
  listed. `check_retries` still caps how many times an answer goes back.
- Issue 2 deliberately changes the rule that page extraction sends no stored
  text beyond the repeated lines and form field values. The page image still
  decides content, order, layout and symbols.
- The names of new settings, CLI options, fields, hints, review issues and files
  need the user's approval before they are built. Every CLI option has a short
  form.
- Shipped code, config, docstrings and docs never mention the development
  process (dates, IDs, cycles, roles).
- Scripts, `just` recipes, hooks and CI keep working without `.standards/`.
- Settled before scoping, not to reopen: tables and figures stay under the
  heading before them in reading order; whether the document title heads the
  whole outline varies by run and both outlines are fine.

## Non-goals

- Issue 15: keeping bold, italic, color and fill. It moves to a later cycle.
- Moving each text item's box onto the stored characters of its text (issue 19).
- A hint for words that differ from the stored text by one or two letters (issue
  2's optional hint).
- Code that drops a stored character drawn twice a few points apart (issue 3's
  second option). The image decides how many symbols there are.
- A projection check that a row gives one cell per column (issue 11), and
  sending windows back after the merge (issue 6).
- A schema field for the unbulleted subheadings inside bulleted cells (issue 7's
  related note).
- Letting a field per language take several quotes from one place, and a check
  of a value's language against its field (issue 25's other fix and its cause).
- A rule aimed at a heading that prints both languages on one line, such as
  "Skriftelike assessering • Written assessment", beyond what the wider
  whole-text rule gives (issue 25's open effect).
- Prompted output for projection on OpenAI, and checking other providers that
  take the answer schema natively (issue 27's other fix and its open scope).
- Checking that continuation notes cover every page break, and page-break
  reasons that name printed page numbers (issue 21's related notes).
- Exact edges for the code-block regions in the `mobayes.pdf` survey beyond what
  the new region rule gives.
- A setting that turns off the rule that a repeated answer is kept, or that
  changes which failures are strict.
- Bringing `artifacts/design_brief.md` and `artifacts/next_cycle_inputs.md` up
  to date.

## Work

### 1. Survey

**Intent:** The survey stops taking a lone number for a page number, names pages
in its notes the way later steps read them, and draws region boxes that hold
their content. Issues 14, 21 and the survey part of 19.

**Done when:**

- `AC-001`: A number found in a page's text is kept as its printed page number
  only when its style and offset from the page index match at least one other
  page. A page whose only top-band number matches no other page gets no printed
  number, and pages that print 5, 6 and 7 at the bottom keep them.
- `AC-002`: The survey prompt's rule for continuation notes says to name each
  page by its page index, which starts at 0, never by the number printed on it.
- `AC-003`: The survey prompt tells the model to give each region a box that
  holds all of its content, from its heading to its last line.

**Depends on:** None.

### 2. Page extraction: stored text, symbols and notation

**Intent:** Page extraction writes what the page prints, letter for letter and
symbol for symbol, using the stored text where it can be trusted. Issues 2, 3,
4, 24 and 28.

**Done when:**

- `AC-004`: When the survey rates a page's stored text `good`, the page request
  sends the page's stored lines as a spelling guide. The rules say that the
  image decides content, order and layout; that a word or number the image shows
  uses the stored characters, punctuation such as hyphens included; and that
  stored text not visible on the page is never copied. A page rated `none` or
  `garbled` gets no guide.
- `AC-005`: The guide's rules say that a symbol the image shows takes its stored
  character while the image decides how many there are, so a symbol the stored
  text holds twice is written once.
- `AC-044`: The guide's rules say that every symbol the image shows is written,
  also when the stored text lacks it, such as a check box, arrow or star drawn
  as a graphic.
- `AC-050`: The rules every page gets, with or without guide lines, say that
  every symbol the image shows is written with the character the image shows,
  such as a check box, an arrow, a pointer or a star drawn as a graphic. The
  rule that drawn lines and rules are ignored stays.
- `AC-051`: The extraction prompt's field rule says a field's prompt keeps the
  symbols printed with it, such as a pointer to the entry space.
- `AC-006`: A setting turns the spelling guide off. It is on by default, and
  with it off a page request sends no stored lines beyond the repeated lines and
  form field values.
- `AC-045`: A page request that sends no guide lines, such as for a page rated
  `none` or `garbled`, gets the same rules as with the setting off, with no
  spelling-guide paragraph.
- `AC-007`: The extraction prompt has a notation rule. A raised or lowered
  digit, sign or letter takes its Unicode superscript or subscript form, such as
  8², 10⁻², m³, CO₂ and aₙ, also when it wraps onto the next line. A symbol
  keeps its own character, such as ×, −, ±, √, ≤, °, π and ½, never a look-alike
  letter or a spelled-out word. A formula set apart from the text stays a
  formula item, with its text as printed and its LaTeX.
- `AC-008`: The notation rule says that inline notation with no Unicode form,
  such as a stacked fraction or a root over an expression, is a formula item of
  its own, with its text as printed and its LaTeX, between the text items before
  and after it.
- `AC-009`: The notation rule says that ruby gives its reading in parentheses
  right after the word it sits over, such as 令和（れいわ）, never as a line or
  item of its own.
- `AC-010`: Text written by these rules raises no text hint where the stored
  text holds the same characters in plain form, such as 82 for 8², CO2 for CO₂,
  or the reading on a line of its own.

**Depends on:** None. The survey's text rating exists today.

### 3. Page extraction: checks and hints

**Intent:** A page that breaks the box rule goes back to the model, false hints
stop, and figure crops and text boxes that miss their content show up or get
fixed. Issues 5, 8, 19 and 20.

**Done when:**

- `AC-011`: The page check sends back an answer with a table row made of one
  cell spanning every column whose text holds a heading line followed by lines
  that start with list markers. A table whose bulleted cells sit in a grid of
  several columns passes.
- `AC-012`: When the stored text is read, a line whose text and box equal a line
  already read on the same page is dropped. A page that stores one line twice in
  the same box, with the answer holding it once, gets no `text_dropped` hint. A
  line printed in two places still needs two copies in the answer.
- `AC-013`: A figure is cropped with a margin around its box, so a box a few
  points short of the figure still holds all of it.
- `AC-014`: On a page with stored text, a hint lists each text item whose box
  holds little of the stored text that matches its text. A text item whose box
  holds all of it is not listed, and the pages the text hints skip today are
  skipped.
- `AC-015`: A form field whose box has no width or height is left out of the
  page request's list of fields and of the `form_fields` hint. A visible field
  is still listed and checked.

**Depends on:** None.

### 4. Captions that name several items

**Intent:** A caption can label a table or figure printed in parts, and every
step after page extraction keeps the link to each part. Issue 22.

**Done when:**

- `AC-016`: A caption's `caption_of` is a list of refs in the page answer, the
  page file and the units of `document.json`. The caption rule tells the model
  to list each part when one caption labels a table or figure printed in parts.
- `AC-017`: The caption check passes a caption that names one item or two items
  on the page, and fails one whose list names a ref not on the page, another
  caption or the caption itself.
- `AC-018`: Assembly links each ref a caption lists to its unit, and the
  page-break, assembly and projection requests and `report.html` show every item
  a caption names.

**Depends on:** None.

### 5. Page breaks

**Intent:** A list's lead-in is no longer joined into its first entry, and a
`new_entry` break no longer needs a second request. Issues 18 and 23.

**Done when:**

- `AC-019`: A verdict that joins a text item to a list entry with its own
  marker, such as "1.", fails the `joins` check, and a join to a first entry
  with no marker passes. The page-break prompt says that a printed number or
  bullet starts a new entry, after a lead-in as after another entry.
- `AC-020`: The descriptions of `earlier_entry` and `later_entry` say that only
  `continue_entry` sets them and that they are null for every other join, and
  the prompt's `new_entry` line says to leave both null.

**Depends on:** None.

### 6. Domain schema

**Intent:** Proposals give projection a place for every kind of printed content
and keep it in printed order, state the same table-row rule as projection, and a
left-out section shows before projection is paid for. Issues 9, 10, 11, 13, 16,
17, 25 and 26.

**Done when:**

- `AC-021`: The schema prompt says two languages share one record only when both
  are printed inside one top-level section. When each language has its own
  top-level section, each gets its own record or object.
- `AC-022`: The schema prompt allows leaving out only a section that prints
  nothing worth keeping beyond its heading, such as a blank notes page, or a
  section the instructions ask to leave out.
- `AC-023`: The domain schema step adds one hint to the review list for each
  section the proposal leaves out, naming its heading, its pages and the reason,
  so it shows when the run pauses before projection.
- `AC-046`: The schema prompt says a table row gives one cell per column, left
  to right; an empty cell is null; a cell covered by a spanning cell repeats
  that cell's text; and a row whose only cell spans the whole table stays one
  cell, as the projection prompt says (`AC-032`). It asks for this rule, the
  full-width row included, in the description of the rows or their cells.
- `AC-052`: The schema prompt says that wherever a record gives a text one field
  per language, it also gives a field for the whole text as printed, for text
  whose languages cannot each be copied as one unbroken stretch, such as lines
  that alternate between languages. The rule's examples name a heading, a title
  and a label as well as a table cell and a figure's text.
- `AC-026`: The schema prompt says a form field's printed prompt is content, so
  each fill-in field gets a field for its prompt next to its value.
- `AC-027`: The schema prompt says a section that mixes paragraphs, lists or
  tables keeps them in one array, each item a block with a field for its kind.

**Depends on:** None.

### 7. Projection

**Intent:** Projection keeps each table cell under its own column, splits
bulleted cells, retries a record that misses a required field, and the coverage
report and review list show the text projection leaves out. Projection also runs
on OpenAI models. Issues 1, 6, 7, 11, 12, 16 and 27.

**Done when:**

- `AC-028`: In the merge, an item that cites nothing takes the sort place of the
  item before it in merge order or, when no cited item comes before it, of the
  first cited item after it. A row `[null, copy, null]` keeps its order, and an
  uncited record in the middle of a record array keeps its place. The merging
  module's docstring states the new rule.
- `AC-029`: Merging keeps repeated plain values that one answer gives in an
  array: `[]` and `[a, null, null]` give `[a, null, null]`.
- `AC-030`: The `shape` check applies `required` to a record that no other
  window's answer can complete: an item of an array whose items are told apart
  by the places they cite, when every place it cites is in the window's own
  units and none is a heading that another window holds in its context. A window
  answer with such an item missing a required string is sent back. A record that
  carries on into another window still passes without it: an item that cites
  such a heading, the root, an object at a fixed location and an item of an
  array whose items are told apart by their key fields.
- `AC-031`: The projection prompt says that when an array of strings is filled
  from a place whose lines start with list markers, each line is its own quote,
  without its marker.
- `AC-032`: The projection prompt says each table row gives one cell for every
  column, left to right; an empty cell is null, never left out; a cell that
  spans several columns or rows repeats its text in every column and row it
  covers, in header rows and body rows alike; and a row whose only cell spans
  the whole table stays one cell.
- `AC-033`: Coverage counts a table's rows and cells as covered only when a copy
  or quote cites them, not from a record's own citations. A table a record cites
  whole, with one cell no value cites, lists that cell.
- `AC-034`: Coverage lists a cited place as partly covered when some of its
  words appear in no value that cites it. A cell cited by a quote that holds
  half its words is listed as partly covered.
- `AC-035`: After projection, the review list has one issue for each section
  that has uncited places, naming the section.
- `AC-049`: Built for an OpenAI model, the projector's and the projection
  verifier's agents ask for native structured output that is not strict, as the
  schema step's agent already does, so OpenAI accepts the window answer's
  free-form value. Shown without calling the API.

**Depends on:** None.

### 8. The model's final say after a check retry

**Intent:** Code cannot foresee every PDF layout, and the model sees the
document. When a check sends an answer back and the model stands by its
decision, the answer is kept instead of being sent back until it changes just to
pass the check. Failures that no page could make right stay strict. Which
failures are strict, and how a failure on one answer is matched to the same
failure on the next, are design choices made under these conditions.

**Done when:**

- `AC-038`: In every step that checks answers (survey, page extraction, page
  breaks, assembly, translation, domain schema and projection), an answer that a
  check sent back is kept, with no further retry, when each of its failures was
  already found on the answer before it, by the same check on the same item.
  This holds even when `check_retries` has retries left. An answer with a new
  failure goes back while retries remain.
- `AC-039`: A strict failure, one that no page could make right, goes back even
  when the model repeats it, until `check_retries` runs out. Examples are a ref
  to an item the answer does not have, a box outside the page and a value that
  is not a number. An answer whose repeated failures include a strict one is
  sent back while retries remain.
- `AC-040`: The message that sends an answer back lists each failure that is new
  since the answer before it, and each strict failure. It tells the model to fix
  a problem that is a mistake and, where the document shows the answer is right,
  to give the same answer again. It asks for every strict failure to be fixed.
- `AC-041`: Each review issue for a check failure on a kept answer says whether
  the model kept it or retries ran out. A failure that is not strict and that
  the model gave again after being told about it is marked as kept by the model.
  Every other failure on a kept answer is marked as left when retries ran out.
- `AC-042`: A verifier's correction that a check sent back is not sent back
  again once each of its failures was already found on the correction before it,
  strict failures aside. A correction that still fails a check is not applied.
  The step keeps the answer it had and records the correction's failures, as it
  does today.

**Depends on:** None. The conditions cover the checks that work items 3 to 7
add.

### 9. No regressions

**Intent:** The fixes keep everything else working.

**Done when:**

- `AC-036`: `just lint` and `just test` pass, generated reference pages
  included. Existing tests change only where a fix changes the behavior they
  assert.

**Depends on:** Work items 1–8.

### 10. User documentation

**Intent:** The docs site tells users what changed.

**Done when:**

- `AC-037`: The guides describe the spelling-guide setting, captions that name
  several items, how notation and ruby are written, partly covered places in the
  coverage report, and the new hints and review issue.
- `AC-043`: The guides describe when an answer that a check sent back is kept,
  which failures stay strict, and how the review list marks a failure the model
  kept.
- `AC-048`: The guides state the rules as changed for issues 24 to 26: the
  spelling guide writes a symbol the image shows when the stored text lacks it;
  a page with no guide lines gets the rules used with the guide off; the schema
  and projection steps both keep a row whose only cell spans the whole table as
  one cell; and a record gives a whole-text field for any text it splits by
  language.
- `AC-053`: The guides say that extraction writes every symbol the image shows,
  such as a check box, an arrow, a pointer or a star drawn as a graphic, on
  every page, with or without the spelling guide, and that a form field's prompt
  keeps the symbols printed with it.

**Depends on:** Work items 1–8.

## Retired Acceptance Identifiers

- `AC-024`: Replaced by `AC-046`, which adds that a row whose only cell spans
  the whole table stays one cell, the rule `AC-032` gives projection.
- `AC-025`: Replaced by `AC-047`, which widens the whole-text field from table
  cells to any text a record splits by language, a figure's text included.
- `AC-047`: Replaced by `AC-052`, which names a heading, a title and a label
  among the whole-text rule's examples, so the rule reads as covering every text
  a record splits by language.

## Assumptions

- The causes recorded in `.standards/CONTEXT.md` hold. Issue 23's cause is
  inferred, since rejected first verdicts are not saved, and the causes of
  issues 24, 25's update and 28 are inferred, since the model gives no reasons;
  their fixes are in scope either way.
- The survey's `good` rating is a good enough test that a page's stored text is
  readable for issue 2. The off setting covers fonts that store wrong letters
  and still look readable.
