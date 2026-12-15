<!-- STANDARDS
Artifact: ARCHITECTURE
Cycle: investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b
-->

# Technical Design: fix the issues found in real runs

## Context

- Scope:
  `.standards/docs/scope/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (22 issues, `AC-001` to `AC-037`; issue 15 deferred; the rule that the model
  has the final say after a check retry, `AC-038` to `AC-043`; issues 24 to 27,
  `AC-044` to `AC-049`; and issue 25's update and issue 28, `AC-050` to
  `AC-053`). Project context: `.standards/CONTEXT.md`, which confirms every
  cited cause of issues 1 to 23 against the code, unchanged since 0.7.1. Paths
  below are under `src/pydelity/` unless they start with another top folder.
- Issues 24 to 26, issue 25's update and issue 28 come from this cycle's own
  prompt changes, so their causes are planned work, not baseline. Issue 27's
  cause is baseline. The context records the part the design needs, that OpenAI
  gets native structured output where it supports it, and the rest was confirmed
  in the code for this design.
- The causes of issue 25's update and issue 28 were confirmed in the code for
  this design. The sentence "Write every symbol the image shows" is only in
  `_SPELLING_GUIDE` (`extracting/prompts.py`), which `_rules` adds only when a
  request sends guide lines. The Text paragraph and the field line of
  `_RULES_LAST`, which every request gets, name no symbol drawn as a graphic.
  The schema prompt's whole-text sentence (`proposing/prompts.py`) names only a
  table cell and a figure's text as examples. `providers/factory.py`
  `structured_output` returns `NativeOutput(output_type)` with pydantic-ai's
  default `strict=None` for every agent. `NativeOutput` (pydantic-ai 2.69.0)
  takes `strict`, and with `strict=False` the `response_format` it builds
  carries `strict: false`.
- Design mode: cross-cutting. The retry rule must work the same way in every
  agent whose answers the checks run on, across all seven steps. Every issue fix
  extends an existing step in place. The only new module is the shared retry
  rule; no new step or dependency.
- Binding constraints from the scope: every `PROMPT_VERSION`, `PROBE_VERSION`
  and `schema_version` stays at its current value and its comment stays as it
  is; no backwards compatibility; acceptance needs no provider request; rules
  stay document-type agnostic; hints never send an answer back; a check may send
  an answer back within `check_retries`, but an answer that only repeats
  failures the model was told about is kept unless one of them is strict; names
  of new settings, fields, hints, review issues and files need the user's
  approval before the build step that creates them; shipped text never mentions
  the development process; tooling works without `.standards/`.
- Established patterns reused: a check lives in `<step>/validators.py` and may
  send an answer back; a hint compares an answer with what code measured and
  never does; review names are `Literal` types in `review.py`; generated
  reference pages come from model and field docstrings, check docstrings and the
  hand-written entries in `scripts/generate_reference_docs.py`; a run-wide
  extraction setting that changes requests is copied into `PageContext`, like
  `neighbor_pages`, so the page fingerprint covers it.
- No project references exist (`.standards/project-references/` is absent).
- Three projection decisions below were made with the user during development
  and are recorded here as the design: which records the window-own `required`
  rule covers (`AC-030`, as the scope now states), how coverage compares words,
  and the fields `MergedAnswers` gives coverage (`AC-033`, `AC-034`).

## Decision

### Names to approve

These names are proposed. The user approves each before the build step that
creates it; a renamed one replaces the proposal everywhere below.

| What                              | Proposed name                                     | Where it shows                                 |
| --------------------------------- | ------------------------------------------------- | ---------------------------------------------- |
| Setting for the spelling guide    | `advanced.extraction.spelling_guide` (bool, true) | config file, `configuration.md`                |
| Page context field                | `spelling_guide`                                  | page file `inputs.context`                     |
| Crop margin field                 | `crop_margin_pt` (12)                             | page file `inputs.rendering`                   |
| Extraction hint (`AC-014`)        | `text_outside_box`                                | page file `hints`, review list                 |
| Domain schema issue (`AC-023`)    | `section_left_out`                                | `schema_notes.json` `issues`, review list      |
| Coverage reason (`AC-034`)        | `partly_cited`                                    | `domain_coverage.json` `reason`, `report.html` |
| Projection issue (`AC-035`)       | `section_uncited`                                 | `domain.json` `issues`, review list            |
| Strict failure field (`AC-039`)   | `CheckFailure.strict` (bool)                      | every saved check failure                      |
| Mark on a kept failure (`AC-041`) | `left_because`: `model_kept`, `retries_ran_out`   | `CheckFailure`, `ReviewIssue`, `report.html`   |
| Module for the retry rule         | `src/pydelity/utils/check_retries.py`             | source only                                    |

No CLI option is added. `caption_of` keeps its name; its new type is settled.

### Stored text carries boxes and is read once per page

`extracting/text_layer.py` reads each page's stored lines with their boxes. A
stored line is its joined text and its box on the upright image's grid (the grid
the model's boxes use). Reading drops a line whose text and grid box equal a
line already read on the page (`AC-012`). These lines feed the text hints, the
new box hint and the spelling guide, so all three see the same lines. The probe
and its `line_boxes` are unchanged.

### Spelling guide

`advanced.extraction.spelling_guide` (default on) is copied into
`PageContext.spelling_guide`. The guide applies to a page when that field is
true and `PageContext.text_quality` is `good`.

- What decides the rules is whether the request sends guide lines, not the
  setting (`AC-045`). `guide_lines` gives a page's lines, empty when the guide
  does not apply or no line is left after sanitizing. The extractor's and the
  verifier's rules are built from that same list, so one choice covers both
  requests of a page.
- System message (extractor and verifier) for a request that sends guide lines:
  the rules gain the spelling-guide paragraph, and the "Hints" and "Text from
  the image" paragraphs say the guide comes with the page. Since these
  paragraphs now reach only pages that have a guide, they state it as present,
  not as "when its stored text is readable". For a request that sends none, the
  rules are exactly the guide-off rules, with no paragraph that names the guide,
  whatever the setting. So a run's system messages have at most two forms, one
  with the guide and one without.
- User message: on a page the guide applies to, a section after the form fields
  lists the stored lines in stored order, one JSON string per line. On every
  other page no stored line is sent beyond the repeated lines and form field
  values (`AC-006`).
- Lines sent leave out control, private-use, unassigned and replacement
  characters (the probe's "unreadable" set) and write characters of the
  presentation-form blocks (U+FB00–U+FDFF, U+FE70–U+FEFF) in their NFKC form, so
  a copied ligature or shaped Arabic form never reaches the answer.
- Rule precedence the prompt states: the image decides content, order, layout,
  how many symbols there are and which text is raised or lowered; the guide
  decides the letters, digits, punctuation and symbol characters of what the
  image shows; the notation rule decides the form of raised and lowered text, so
  a stored `82` for a printed 8² is still written 8²; stored text that the image
  does not show is never copied. A symbol the stored text holds takes its stored
  character (`AC-005`). A symbol it lacks, such as a check box, arrow or star
  drawn as a graphic, is still written, with the character the image shows
  (`AC-044`). The rule that every symbol the image shows is written is in the
  Text paragraph every page gets (see "Symbols on every page"), so the guide
  paragraph keeps only its sentence on a symbol the stored text lacks.
- The cost estimate counts the guide: for a page it applies to, the page's
  measured `text.chars` is added to the extractor's and verifier's request size,
  before the survey as after it (`facts.pages[i].text.quality` is known before
  the survey). Such a page is also sized with the guide's rules and section
  heading, as its requests will have them; every other page is sized with the
  guide-off rules.

### Symbols on every page (`AC-050`, `AC-051`)

Both are prompt text in `_RULES_LAST` (`extracting/prompts.py`), which the
extractor and the verifier get on every page, with or without guide lines. No
check, field or code path changes.

- The Text paragraph gains the symbol sentence: every symbol the image shows is
  written, with the character the image shows, such as a check box, an arrow, a
  pointer or a star drawn as a graphic. It moves here from `_SPELLING_GUIDE`,
  whose sentence "Write every symbol the image shows" goes, so the rule is
  stated once. The guide paragraph keeps its sentence on a symbol the stored
  text lacks (`AC-044`).
- The field line of the Content paragraph says a field's prompt keeps the
  symbols printed with it, such as a pointer to the entry space.
- "The whole page" keeps "Ignore drawn lines and rules" as it is.

So the guide-off rules (`AC-045`) gain both sentences and still name no guide.
`_rules`, the estimate and the two forms of the system message keep their shape;
only their text changes.

### Notation and ruby in the text hints

The extraction prompt's notation rule (`AC-007` to `AC-009`) is prompt text.
NFKC already maps superscripts and subscripts to plain digits and letters for
comparison. For ruby, the text hints read each answer piece in one of two forms,
chosen like the existing reversed-line rule: the whole piece, or the piece split
at parentheses (ASCII `( )` and full-width `（ ）`, one level, on one line) into
the text outside them joined and each parenthesized part on its own. The form
that shares more runs with the stored lines is used, for each piece, in
`text_added`, `text_dropped`, `comparison_status` and `text_outside_box`. A
piece with no parentheses has one form, so no run is counted twice (`AC-010`).

### Box hint `text_outside_box`

A new extraction hint, registered in `HINTS` after `text_added`, runs only when
`comparison_status` is `compared`.

1. Candidates are items of kind `text`, with their runs in the chosen form.
2. Each stored line with at least `_MIN_TRIGRAMS` runs, read forward or reversed
   as `_layer_trigrams` decides, matches the text items whose runs hold at least
   `_FOUND_SHARE` of its runs. It belongs to the matching item whose box is
   nearest its box's center (distance 0 inside the box; ties to the earlier
   item).
3. For each item with lines, its share is the runs of its lines whose box center
   lies inside its box, with no tolerance, over the runs of all its lines. The
   item is listed when the share is below `_FOUND_SHARE`.

Details give `item_ref` and the share. Items and lines with no match are never
listed.

### Table that holds a box (`AC-011`)

`_table_problems` gains one rule, reported under the existing `content` check: a
table of two or more columns fails when a row is one cell spanning every column
whose text has a line that does not start with a list marker followed directly
by at least two lines that do. A list marker is a one-character mark of Unicode
category `Pd`, `Po`, `Sm` or `So` followed by whitespace, or up to three digits
or one letter followed by `.` or `)`, optionally opened by `(`, then whitespace.
The one-character rule is the one `projecting/validators.py` `_drop_marker`
uses; Developer may share it from one module.

### Figure crops and hidden form fields

- `RenderingSettings.crop_margin_pt` (12 points) widens each figure crop on
  every side before it is clamped to the page (`AC-013`). The item's stored box
  is unchanged. A box with no width or height still crops the whole page.
- `page_context` leaves out a form field whose box has no width or height, so
  neither the request's field list nor `check_form_fields` sees it (`AC-015`).

### `caption_of` becomes a list

| Model                                 | Type                | Holds                                                                       |
| ------------------------------------- | ------------------- | --------------------------------------------------------------------------- |
| `AnswerItem` (verifier's `corrected`) | `list[str] \| None` | refs of the items a caption labels, in reading order; null for non-captions |
| `Item` (page file)                    | `list[str] \| None` | their item IDs; refs not on the page are dropped; null when none remain     |
| `Unit` (`document.json`)              | `list[str] \| None` | IDs of the units holding them, each once; null when no unit holds any       |

- `check_captions` fails a caption whose list is null or empty, names a ref
  twice, or names a ref not on the page, another caption or itself (`AC-017`). A
  non-caption that sets `caption_of` still fails.
- `link_captions` maps every item ID to its unit. The two writers that set
  `caption_of=None` (`assembling/chains.py`) are unchanged.
- The page-break, assembly and projection requests send the list as it is.
  `report.html` links every captioned item or unit (`AC-018`).
- Page file and `document.json` `schema_version` stay `"1.0"`.

### Page breaks (`AC-019`, `AC-020`)

`_continue_entry_problems` adds a `joins` failure when the later end is a list
entry whose `marker` is not blank, whatever the earlier end: a printed number or
bullet starts a new entry, so `continue_entry` would drop it. The prompt's
"Pieces" paragraph and the `earlier_entry` and `later_entry` descriptions say
only `continue_entry` names entries; the `new_entry` line says both stay null.
Assembly's `verdict_joins` reruns these checks, so it follows.

### Domain schema issue `section_left_out` (`AC-023`)

`review.py` gains `SchemaIssueName = Literal["section_left_out"]`, added to
`IssueName`. It is what the scope calls the schema step's hint: an entry on the
review list that never sends an answer back. In `_write_notes`
(`proposing/domain_schema.py`), each kept section with a null `path`, from a
proposal or a mapping, adds one issue after the existing ones.

- `details`: `unit`, `heading_path`, `pages` (sorted page indexes of the heading
  unit and of every unit whose innermost section it is, the rule
  `projecting/places.py` `Placement.section` uses) and `reason`.
- `page_index`: the first of `pages`. Message names the heading, the pages and
  the reason.
- The text before the first heading gets no issue.

### Schema rules for table rows and text split by language (`AC-046`, `AC-052`)

Both are prompt text in the proposal's design rules (`proposing/prompts.py`); no
check, field or code path changes.

- "Table rows" keeps its three rules and adds the full-width row in the
  projection prompt's terms (`_TABLE_ROWS`): a row whose only cell spans the
  whole table, such as a group label, stays one cell. It follows the repeat rule
  as the exception to it, so the two do not conflict. The closing sentence asks
  for every one of these rules, the full-width row named, in the description of
  the rows or their cells. Projection's `_TABLE_ROWS` is unchanged, so the two
  prompts state one rule.
- "Text printed more than once" widens the whole-cell exception to any text a
  record splits by language: wherever a record gives a text one field per
  language, such as a heading, a title, a label, a table cell or a figure's
  text, it also gives a field for the whole text as printed, for text whose
  languages cannot each be copied as one unbroken stretch, such as lines that
  alternate between languages. That field alone may hold more than one language,
  and its description says to fill it only when the fields per language cannot
  hold the text. No other sentence of the paragraph changes.

### Projection merge (`AC-028`, `AC-029`)

- `_sorted`: each item's key is computed in merge order. An item with no
  ordering unit (today's `(1, ())`: a plain value, a nested array, or an object
  or string that cites nothing) takes the key of the nearest item before it that
  has one, else of the first item after it that has one. The stable sort then
  keeps uncited items beside their neighbors. When no item has a key, merge
  order stays.
- `_combined`: a given item is matched only against the kept array's items, each
  kept item at most once. So items one answer gives never merge with each other,
  matching the rule for records.
- The module docstring's ordering and combining rules state the new behavior.

### Projection `shape` and `required` (`AC-030`)

The rule covers only records that no other window's answer can complete. Every
other record carries on into another window and is completed there by the merge:

- the root and every object at a fixed location merge with the object at the
  same pointer in every window's answer;
- an item of an array told apart by key fields joins the items of other windows
  that give the same key;
- an item that cites a heading another window holds in its context may continue
  in that window, as a long section cut into two windows does.

**Shared headings.** `Window.shared_headings` (`projecting/places.py`) holds the
window's units, in reading order, that some window holds in its context, page
furniture left out, since furniture never tells items apart in the merge.
`make_windows` sets it once every window's context is known. `Window` is held in
memory only, so no file changes.

**Own places.** `run_projection_checks` passes to `walk_answer` every place
whose unit (`place.within[0]`, or the place itself for a unit) is in
`window.units` and not in `window.shared_headings`, the rule `_place_failures`
uses for a place's unit. The merge's walks pass `None` and check nothing under
this rule.

**The check.** In an answer, an item of an array told apart by places (`x-key`
`"position"`) whose citation property lists at least one place, all of them own
places, is checked for each `required` property it lacks whose schema nodes have
no empty value (`_empty_value`, the fill's rule, finds none). Each such property
is a non-strict `shape` failure whose message says no other window completes the
item and that the value may come from the window or its context. Properties the
fill completes with `null`, `[]` or an empty object never fail. The root,
fixed-location objects and keyed items are checked for their key fields only, as
before.

**The prompt.** The `_FILLING` paragraph asks an item of an array told apart by
places for every required field when every place it cites is in the window's
units and none is in its context. It does not name shared headings, because the
request does not tell the model which of its headings another window holds.
Every item the check sends back is one the prompt asks to be complete, so the
check never sends back an item the prompt left free. The prompt asks a little
more of an item that cites a shared heading, which the merge completes either
way.

### Coverage (`AC-033` to `AC-035`)

`MergedAnswers` replaces `cited` with the two things coverage needs. Nothing
else read `cited`, so it is not kept:

- `covering`: the places that count toward coverage. Every verbatim string's
  citations, and every record citation that is not a table unit, row or cell. A
  table unit is a unit with `table` in `document.json`; rows and cells are
  places whose ID has `/r`.
- `texts`: each string and number in `value` as text, in pre-order, with the
  places that cite it: a verbatim string by its own citations, any other value
  by its holding record's own citations (`_value_citations`). A number is
  written as `json.dumps` writes it; booleans and nulls hold no text.

`coverage_sections` takes `covering`, `markers` and `texts` in place of `cited`,
and uses `covering` for `_uncited` and `touched`. A place in `covering` is
listed with reason `partly_cited` when one of its words is missing.

**Words.** `comparison_words` (`projecting/validators.py`, beside
`comparison_form`) splits a text into words: NFC, then for each line its leading
whitespace and one list marker at its start dropped (`_drop_marker`), split at
whitespace, each word cut to its characters of Unicode categories `L`, `M` and
`N`, and a word with none left out. Marks stay with letters, so scripts whose
vowel signs are marks keep them. A place's words come from its printed lines. A
citing text's form is its words joined. A word is missing when it is not a
substring of the joined forms, in pre-order, of the texts that cite the place, a
place inside it or a place holding it. Joining lets two quotes that split one
unspaced run cover it. Comparing letters, marks and numbers only means a
punctuation or symbol difference never lists a place: "Rhodes," quoted as
"Rhodes" and "1:" given as `1` are covered. On the saved runs most entries the
punctuation-keeping rule listed differed only in punctuation.

A `partly_cited` place gets `path` and `window` as an `uncited` one does; its
parts are not listed.

`_write_outputs` (`projecting/projection.py`) builds the coverage sections
before `domain.json`, then adds one `section_uncited` issue per section that
lists a place whose reason is not `left_out` (`AC-035`). Left-out content is the
schema's decision and already on the review list.

- `details`: `unit` (null before the first heading), `heading_path`, `places`
  (the listed place IDs) and `pages`.
- `page_index`: the first page of its first listed place. Message names the
  section by its heading path, or the text before the first heading.

`report.html` `_coverage_reason` gains the `partly_cited` wording.

### Projection's answer format on OpenAI (`AC-049`)

`structured_output` (`providers/factory.py`) gains a keyword-only
`strict: bool | None = None`, passed to `NativeOutput` and ignored for prompted
output. The projector's and the projection verifier's agents
(`projecting/agents.py`) pass `strict=False`; every other agent passes nothing
and keeps pydantic-ai's choice, so its request is unchanged. It is needed
because `WindowAnswer.value` is typed as any JSON, since its shape is each PDF's
domain schema. Strict mode cannot describe any JSON, and with strict off OpenAI
takes the empty definition, as it already does for the schema step. Anthropic
keeps prompted output. The answer is still parsed into `WindowAnswer`, and a
response that does not match goes back as a format failure within
`check_retries`, as today.

### The model's final say after a check retry (`AC-038` to `AC-042`)

One rule decides whether a failing answer goes back. It lives in
`utils/check_retries.py`, and every output validator that runs checks calls it
in place of its own `last_attempt` test:

- survey: the survey agent and its verifier (`surveying/agents.py`);
- page extraction: the extractor and its verifier (`extracting/agents.py`);
- page breaks: the break agent, used by the judge, the verifier and assembly's
  arbiter (`verifying/agents.py`);
- assembly: the chain, window, outline and plain-version agents, and the shared
  verifier agent that assembly, translation and the schema use
  (`assembling/agents.py`);
- translation: the translation agent (`translating/agents.py`);
- domain schema: the proposer and the mapper (`proposing/agents.py`);
- projection: the projector and its verifier (`projecting/agents.py`).

The caller (each step's `llm.py`) creates one rule object per agent run, passes
it to the agent factory, and after the run reads the kept answer's failures,
with their marks, from it. A new run (another page, break, chain, batch or
window, or the text form of an outline or schema request after a context-window
error) starts with a new object.

**The same failure.** Two failures are the same when the same check found them,
on the same `page_index`, with equal `details` (compared as canonical JSON).
`details` already names what a failure is about: the answer's item ref on a
page, the IDs of a break's item, entry, row and cell, a survey's proposed value,
a schema's path, section and part, an assembly unit or slot, a projection
window's pointer and places. `page_index` tells apart survey failures whose
`details` are equal on different pages. Two different problems with equal
`details` count as one, as the scope's "same check on the same item" allows.

**The answer before.** The most recent answer of the same run that the checks
ran on. A response that does not match the answer format, and a projector or
proposer answer holding NaN or an infinity (`_NOT_JSON`), are sent back as today
and never compared, so the next answer is compared with the last one the checks
ran on. The first answer of a run has none before it.

**The rule**, for each answer the checks run on:

1. It fails no check: accepted, as today.
2. It is the last allowed attempt: kept, as today.
3. Each of its failures is the same as a failure on the answer before, and none
   is strict: kept, with no further request, whatever retries remain.
4. Otherwise it goes back, and its failures become the ones the next answer is
   compared with.

`check_retries` still caps the requests, and the format and NaN retries share
that cap as today.

**Marks (`AC-041`).** When an answer is kept, each of its failures gets
`left_because`: `model_kept` when it is not strict and the same failure was on
the answer before, and `retries_ran_out` otherwise. A failure on the answer
before was always told to the model: a message lists every new failure, and a
repeated one was listed on an earlier answer. The caller records the marked
failures wherever it records the kept answer's failures today; a caller that
runs the checks again on the kept answer takes the marks from the rule object.

**The message (`AC-040`).** The message that sends an answer back lists the
answer's strict failures, new or repeated, and its failures that are not on the
answer before. A non-strict failure the model repeats is not listed again. Two
groups, each in check order and left out when empty:

1. The strict failures, which the model must fix whatever the document shows.
2. The other listed failures, each to check against what the model sees (the
   page, the two pages, the PDF, the window's text): fix it where it is a
   mistake, and where that shows the answer is right, give that part of the
   answer again as it was.

Each step's `retry_message` keeps its opening line and asks for the whole answer
again; the group wording comes from one helper in `utils/check_retries.py`,
given the step's word for what the model sees. Verifier messages keep their
opening ("Your correction does not pass every check. Give the whole verdict
again") and use the same groups. Projection's `_CHECKED` sentence in the system
prompt says the model will be told what the checks found, not only what to fix.

**Verifiers (`AC-042`).** The rule runs on a verdict's correction as on an
answer, comparing corrections within one verifier run. A verdict with no
correction is accepted as today. A kept correction that still fails a check is
not applied: the step keeps its answer and records the correction's failures,
now marked, where it records them today (such as
`PageVerification.correction_failures`). Page-break verification's verifier
gives a second verdict, not a correction, so the rule runs on it as on the
judge's.

**Strict failures (`AC-039`).** A failure is strict when the answer breaks its
own form or what its request gave it: refs, IDs and places it names, the
profile, the outline, the verdicts, the schema, the texts sent, the page's area
and the PDF's pages. Some answer that passes always exists, whatever the
document shows. A failure is not strict when the check holds the answer to a
rule about what documents usually print or how they lay it out, and what the
model sees can show the rule does not fit. Only these failures are not strict;
every other failure is strict:

| Step          | Check         | Failure that is not strict                                                                   |
| ------------- | ------------- | -------------------------------------------------------------------------------------------- |
| Extraction    | `content`     | A table with no text in any cell                                                             |
| Extraction    | `content`     | A row of one cell spanning every column that holds a heading line and list lines (`AC-011`)  |
| Extraction    | `boxes`       | Two items with the same box                                                                  |
| Extraction    | `containers`  | An item or container outside its container                                                   |
| Extraction    | `captions`    | A caption whose `caption_of` is null or empty                                                |
| Page breaks   | `joins`       | A `continue_entry` piece whose later end is an entry with a marker (`AC-019`)                |
| Page breaks   | `header_rows` | A repeated header row that matches none of the earlier table's rows                          |
| Page breaks   | `repeats`     | A repeated item's text, or a `repeat` cell's text, that matches no text on the earlier page  |
| Page breaks   | `markers`     | A continuation marker that is not in the text that carries it                                |
| Domain schema | `enums`       | An enum value not printed in the document                                                    |
| Domain schema | `reach`       | A record type that no entry reaches                                                          |
| Projection    | `shape`       | A record that lacks a key field, or a required property under the window-own rule (`AC-030`) |

Two consequences follow:

- Every survey, translation, outline and plain-version failure is strict: each
  checks the answer's form against its request.
- Every failure of a chain or window answer is strict too. A chain answer that
  fails a check is not used and the chain stays split, so keeping it early would
  only end its retries.

Projection's `verbatim` and `places` failures stay strict because the projector
sees only the window's text, which is what they compare against. The page-break
failures that rest on the kinds, roles or rows page extraction gave stay strict,
since assembly can apply a verdict only when it fits them.

**Fields and readers.**

- `CheckFailure.strict` is set where each failure is made, through each step's
  `_failure` helper. Helpers that return problems as strings (such as
  `_table_problems`) or `Problem` objects (projection) carry strictness with
  them. A hint difference is never strict.
- `CheckFailure.left_because` and `ReviewIssue.left_because` are null except on
  the failures of a kept answer or correction and the review issues made from
  them. Every place that turns a check failure into a review issue copies it.
- `report.html` shows the mark beside each review issue that has one.
- Log lines say which of the four outcomes each answer had.
- Each check whose failures are not all strict names its non-strict failures in
  its docstring, so the generated check pages show them. Each check page's intro
  in the generator, the agents' module docstrings and each step's
  `check_retries` docstring state the rule.

## Acceptance Coverage

- `AC-001`: `_choose_text_numbers` keeps a candidate only when its
  `(style, offset)` key is found on at least two pages. `agreement` already
  counts pages.
- `AC-002`, `AC-003`: survey prompt text in the rules both survey prompts use.
- `AC-004`, `AC-005`, `AC-006`: spelling guide (setting, context field, system
  rules, user-message section, sanitized lines, estimate).
- `AC-044`: the spelling-guide paragraph's sentence on a symbol the stored text
  lacks, beside the Text paragraph's symbol sentence, which a request with guide
  lines also gets.
- `AC-045`: rules chosen by whether the request sends guide lines; a request
  with none gets the guide-off rules.
- `AC-050`, `AC-051`: the symbol sentence in the Text paragraph and the prompt
  sentence in the field line of `_RULES_LAST`, as under "Symbols on every page".
- `AC-007`, `AC-008`, `AC-009`: a notation paragraph in `_RULES_LAST`, which the
  extractor and verifier both get.
- `AC-010`: NFKC for raised and lowered forms; the parenthesis-split form for
  ruby.
- `AC-011`: the `_table_problems` rule under `content`.
- `AC-012`: stored-line dedupe in `text_layer.py`.
- `AC-013`: `crop_margin_pt` in `_crop_box`.
- `AC-014`: hint `text_outside_box`.
- `AC-015`: `page_context` form-field filter.
- `AC-016`, `AC-017`, `AC-018`: `caption_of` as a list, its check, its link and
  its readers.
- `AC-019`, `AC-020`: the `joins` rule and the page-break prompt and schema
  descriptions.
- `AC-021`, `AC-022`, `AC-026`, `AC-027`, `AC-046`, `AC-052`: schema prompt
  text. `AC-022` goes in the "Sections" entry rule, which proposals and mappings
  share; the others go in the proposal's design rules. `AC-046` and `AC-052` as
  under "Schema rules for table rows and text split by language".
- `AC-023`: issue `section_left_out` in `schema_notes.json`.
- `AC-028`, `AC-029`: `_sorted` and `_combined`, and the module docstring.
- `AC-030`: `Window.shared_headings`, the own places `run_projection_checks`
  passes, the window-own `required` rule for items of arrays told apart by
  places in the answer walk, and `_FILLING`.
- `AC-031`, `AC-032`: projection prompt text (`_VERBATIM` or `_FILLING` for
  `AC-031`; a table-row paragraph for `AC-032`).
- `AC-033`, `AC-034`: `MergedAnswers.covering` and `texts`, the words rule
  (`comparison_words`) and `partly_cited`.
- `AC-035`: issue `section_uncited` in `domain.json`.
- `AC-049`: the `strict` keyword on `structured_output`, set to `False` by the
  projector's and the projection verifier's agents.
- `AC-036`: no architectural impact. Satisfied by Developer and Tester work;
  generated reference pages are regenerated with `just docs-reference`, and the
  generator's hand-written entries cover the new issues.
- `AC-037`: no architectural impact. Documenter's phase; the generated reference
  pages give it the docstrings this design asks for.
- `AC-038`: the rule in `utils/check_retries.py` (the same failure, the answer
  before, rule 3), called from every output validator that runs checks.
- `AC-039`: `CheckFailure.strict`, the table of failures that are not strict,
  and rule 3's "none is strict".
- `AC-040`: the two message groups in each step's `retry_message` and in the
  verifier messages; projection's `_CHECKED`.
- `AC-041`: `left_because` on `CheckFailure` and `ReviewIssue`, set on a kept
  answer's failures and copied to its review issues; `report.html` shows it.
- `AC-042`: the rule in every verifier's output validator; the rule that a
  failing correction is not applied stays.
- `AC-043`: no architectural impact. Documenter's phase; the check docstrings,
  generated check pages and `check_retries` docstrings this design asks for give
  it the rule and the failures that are not strict.
- `AC-048`: no architectural impact. Documenter's phase; the rules it states are
  the ones under "Spelling guide" and "Schema rules for table rows and text
  split by language".
- `AC-053`: no architectural impact. Documenter's phase; the rules it states are
  the ones under "Symbols on every page".

## Components

- `surveying/probe.py`, `surveying/prompts.py`: number agreement; continuation
  note and region rules.
- `extracting/text_layer.py`: stored lines with grid boxes, dedupe, guide line
  sanitizing.
- `extracting/prompts.py`: guide section, guide and notation rules, caption
  rule, symbol and field-prompt rules for every page, rules chosen by the guide
  lines sent; `extracting/llm.py` module docstring on the system message's two
  forms.
- `extracting/validators.py`: table rule, caption list check, parenthesis-split
  form, `text_outside_box`.
- `extracting/extraction.py`, `extracting/schemas.py`,
  `extracting/rendering.py`: context field, form-field filter, crop margin,
  `caption_of` mapping, estimate.
- `config/schemas.py`: the setting.
- `verifying/prompts.py`, `verifying/schemas.py`, `verifying/validators.py`:
  page-break text and the `joins` rule.
- `assembling/chains.py`, `assembling/schemas.py`: caption links.
- `proposing/prompts.py`, `proposing/domain_schema.py`: schema rules and
  `section_left_out`.
- `projecting/places.py`, `projecting/merging.py`, `projecting/validators.py`,
  `projecting/projection.py`, `projecting/prompts.py`, `projecting/schemas.py`:
  shared headings, merge, shape, coverage words, issue, prompt rules.
- `providers/factory.py`, `projecting/agents.py`: the `strict` keyword and
  projection's non-strict native output.
- `review.py`: new names and `ReviewIssue.details` docstring entries;
  `CheckFailure.strict`, `CheckFailure.left_because`,
  `ReviewIssue.left_because`.
- `utils/check_retries.py` (new): the retry rule, its marks and the message
  groups.
- Every step's `agents.py` (output validators) and `llm.py` (one rule object per
  run, the kept answer's marked failures); every `validators.py` (strictness at
  each failure, `retry_message`); every place that turns a check failure into a
  review issue.
- `config/schemas.py`: each `check_retries` docstring.
- `report/html.py`: caption links, `partly_cited` and the `left_because` mark.
- `scripts/generate_reference_docs.py`: entries for `section_left_out` and
  `section_uncited`; each check page's intro states the retry rule.

## Interfaces and Contracts

- `ExtractionConfig.spelling_guide: bool = True`. Docstring: whether page
  extraction's requests send a page's stored text as a spelling guide when its
  text layer is readable; changing it extracts the pages again.
- `PageContext.spelling_guide: bool`, from the setting.
  `PageContext.form_fields` holds only fields with width and height.
- `RenderingSettings.crop_margin_pt: float`; `RENDERING_SETTINGS` sets 12.
- `PageText.lines`: a tuple of stored lines, each its text and its grid box
  `(x0, y0, x1, y1)`. Every reader of `PageText.lines` and `read_lines` uses
  this shape; tests that build `PageText` change with it.
- `extract_page` and `verify_page` take the guide lines (or none) besides the
  context, and build their rules from whether that list is empty. Their
  docstrings, the `extracting/prompts.py` and `extracting/llm.py` module
  docstrings and the rules builder's docstring say the instructions are the same
  for every page of a run that gets a guide, and for every page that gets none.
- `structured_output(model, output_type, *, strict=None)`: `strict` goes to
  `NativeOutput` unchanged; `None` leaves the choice to pydantic-ai. Docstring
  says so.
- `ExtractionHintName` adds `text_outside_box`; `SchemaIssueName` is new and
  joins `IssueName`; `ProjectionIssueName` adds `section_uncited`;
  `UncitedReason` adds `partly_cited`, with `CoveragePlace.reason`,
  `DomainCoverageFile` and the `domain_coverage.json` docstrings saying a table
  row or cell counts as covered only through a copy or quote.
- `caption_of` types as in the table above, with field docstrings to match.
- `Window.shared_headings: tuple[str, ...]`, set by `make_windows`.
- `walk_answer(value, *, own_places=None, schema)`: `own_places` is the window's
  own places, or `None` for the merge's walks.
- `MergedAnswers.covering: frozenset[str]` and
  `MergedAnswers.texts: list[tuple[str, tuple[str, ...]]]`; `MergedAnswers` has
  no `cited`.
  `coverage_sections(document, *, covering, markers, placements, places, texts, windows)`.
- `comparison_words(text, *, markers) -> list[str]`, the words rule under
  Coverage.
- `shared_headings`, `covering`, `texts` and `comparison_words` are source-only
  names, shown in no file, so they are outside the names table, as the
  `walk_answer` parameter is.
- Review issue shapes as given under Decision. Messages start with the name, as
  every review message does.
- `CheckFailure.strict: bool`, required. Docstring: whether the failure goes
  back to the model while retries remain even when the model gives it again,
  because no document makes it right; false for a hint difference.
- `CheckFailure.left_because` and `ReviewIssue.left_because`:
  `Literal["model_kept", "retries_ran_out"] | None`, required, no default.
  `model_kept`: the model gave this failure again after being told about it, so
  its answer was kept. `retries_ran_out`: the answer was kept because no retries
  were left. Null for a hint difference, a failure on an answer that was sent
  back (projection's `sent_back`), and a review issue that does not come from a
  check.
- `utils/check_retries.py`: one object per agent run. Given an answer's failures
  by check and whether this is the last attempt, it returns the failures to send
  back, or none when the answer is accepted or kept; it holds the kept answer's
  marked failures. It also writes the two message groups. Its names are
  Developer's.
- Each step's `retry_message` takes the failures to send back, not every
  failure.

## Data and Control Flow

- Extraction, per page: `read_page_text` (deduped grid-boxed lines) → request
  built from the context and, when the guide applies, the sanitized lines, with
  the guide's rules only when lines are sent → checks (with the table and
  caption rules) → hints (`text_outside_box` included) → page file with
  `caption_of` IDs.
- Assembly: `link_captions` maps each listed item to its unit.
- Domain schema: kept answer → checks → `schema_notes.json` with check issues,
  verifier issues, `pages_as_text`, then `section_left_out` → the run's review
  list, shown when the run pauses before projection.
- Projection: window answers checked (`shape` with the window-own rule) → merge
  (ordering inheritance, per-answer combine) → coverage sections (`covering`,
  `partly_cited`) → `section_uncited` issues → `domain.json` →
  `domain_coverage.json`. A re-merge from saved answers (outputs deleted) runs
  the same path with no request.
- Every agent run with checks: answer → format check (sent back as today on
  failure, not compared) → NaN test where the agent has one (the same) → checks
  → rule: accepted, kept (last attempt), kept (every failure repeated, none
  strict), or sent back with the strict and new failures → the caller records
  the kept answer's marked failures → review issues copy the marks.

## Technical Acceptance Criteria

- `AC-001`: a candidate whose key no other page shares is never chosen, even
  when it is the page's only candidate.
- `AC-004`, `AC-006`: a page whose `text_quality` is `none` or `garbled`, and
  every page with the setting off, gets a user message with no guide section.
- `AC-006`: the setting is in the page fingerprint through `PageContext`.
- `AC-044`: the extractor's and the verifier's rules for a page with guide lines
  say that a symbol the stored text lacks is still written, with the character
  the image shows, naming a check box, an arrow and a star drawn as a graphic.
  The sentence that every symbol the image shows is written appears once in
  those rules, in the Text paragraph.
- `AC-045`: with the setting on, a page whose guide lines are empty (rated
  `none` or `garbled`, or nothing left after sanitizing) gets a system message
  equal to the one with the setting off, for the extractor and the verifier,
  with no paragraph that names the spelling guide.
- `AC-050`: the extractor's and the verifier's rules, with guide lines and
  without, say in the Text paragraph that every symbol the image shows is
  written with the character the image shows, naming a check box, an arrow, a
  pointer and a star drawn as a graphic, and still say to ignore drawn lines and
  rules.
- `AC-051`: the same rules' field line says a field's prompt keeps the symbols
  printed with it, naming a pointer to the entry space.
- `AC-010`: for an answer line holding `X（Y）` and stored lines `X` and `Y`,
  neither text hint lists a difference.
- `AC-012`: dedupe compares text exactly and grid boxes exactly, per page.
- `AC-014`: a text item whose box holds the centers of all its lines is never
  listed; the hint returns nothing when `comparison_status` is not `compared`.
- `AC-016`: refs a caption lists that are not on the page never reach the page
  file; `Unit.caption_of` holds no duplicate.
- `AC-019`: a `continue_entry` piece whose later entry has a blank or null
  marker gets no new failure.
- `AC-023`, `AC-035`: each issue's `step` is `schema` or `projection`, and
  neither sends an answer back.
- `AC-046`: the proposal's rules give the full-width row as an exception to the
  repeat rule and ask for the full-width row in the rows' or cells' description;
  projection's `_TABLE_ROWS` states the same full-width rule.
- `AC-052`: the proposal's rules ask for a whole-text field wherever a record
  splits a text by language, naming a heading, a title, a label, a table cell
  and a figure's text among the examples.
- `AC-028`: an array in which no item has an ordering unit keeps merge order.
- `AC-030`: an item of an array told apart by places, citing only own places and
  lacking a required property with no empty value, gets one non-strict `shape`
  failure for it. The same item citing a shared heading or a context heading,
  the root, a fixed-location object, and a keyed item lacking a required non-key
  property get none. A missing required property with an empty value never fails
  `shape`. The merge's walks and `domain_invalid` are unchanged.
- `AC-033`: a table row or cell cited only by a record's citations counts as
  uncited.
- `AC-034`: a place listed `partly_cited` is not also listed `uncited`, and none
  of its parts are listed. A place whose words differ from its citing texts only
  in punctuation or symbols is not listed; a word with no letter, mark or number
  is never missing.
- `AC-038`: with retries left, an answer whose failures are all non-strict and
  each equal (check, `page_index`, `details`) to one on the answer before is
  returned with no further request; one more failure not on the answer before
  sends it back. A format failure between two answers does not change which
  answer the next is compared with.
- `AC-039`: an answer whose repeated failures include a strict one is sent back
  on every attempt but the last; on the last it is kept.
- `AC-040`: the message holds exactly the answer's strict failures and its
  failures not on the answer before, strict ones first, each group in check
  order; a repeated non-strict failure is not in it.
- `AC-041`: on a kept answer, `left_because` is `model_kept` exactly for the
  non-strict failures that were on the answer before, and `retries_ran_out` for
  every other failure; hint differences and other issues keep null.
- `AC-042`: a verifier run whose second correction repeats only the first's
  non-strict failures ends there, and the step keeps its answer.
- `AC-049`: for a model whose output mode is native, the projector's and the
  projection verifier's agents ask for `NativeOutput` with `strict` false, and
  the `response_format` built for OpenAI carries `strict: false`. Every other
  agent's output request is the same as before, and prompted output is
  unchanged.

## Build Plan

Each step leaves `just lint` and `just test` passing for the code it touches,
regenerated reference pages included. Steps 1 to 9 are independent apart from
step 2 before steps 3 and 4. Steps 10 and 11 come last, so the rule marks every
failure, those steps 3 to 9 add included.

Steps 1 to 11 were built and passed implementation review before issues 24 to 27
were added. Steps 12 to 14 add them; they are independent of each other, and
each changes only prompt text or one agent option, with the tests that assert
the old text.

Steps 12 to 14 were built and passed implementation review before issue 25 was
updated and issue 28 added. Steps 15 and 16 add them; they are independent of
each other, and each changes only prompt text, with the tests that assert the
old text.

1. Survey: probe agreement rule and docstring; continuation and region prompt
   text (`MODIFY surveying/probe.py`, `surveying/prompts.py`).
2. Stored lines: grid-boxed lines, dedupe, every reader of the new shape;
   form-field filter; crop margin (`MODIFY extracting/text_layer.py`,
   `extracting/validators.py`, `extracting/extraction.py`,
   `extracting/schemas.py`, `extracting/rendering.py`). Approve `crop_margin_pt`
   first.
3. Spelling guide and notation: setting, context field, prompts, sanitizing,
   estimate, parenthesis-split form (`MODIFY config/schemas.py`,
   `extracting/prompts.py`, `extracting/llm.py`, `extracting/extraction.py`,
   `extracting/text_layer.py`, `extracting/validators.py`). Approve
   `spelling_guide` first.
4. Extraction checks and hints: table rule and `text_outside_box`
   (`MODIFY extracting/validators.py`, `review.py`; `CANDIDATE` shared marker
   helper in `utils/text.py`). Approve `text_outside_box` first.
5. Captions: every model, check, link, request and report reader in one step,
   since the type crosses steps (`MODIFY extracting/schemas.py`,
   `extracting/prompts.py`, `extracting/validators.py`,
   `extracting/extraction.py`, `assembling/schemas.py`, `assembling/chains.py`,
   `report/html.py`).
6. Page breaks: `joins` rule, prompt and descriptions
   (`MODIFY verifying/validators.py`, `verifying/prompts.py`,
   `verifying/schemas.py`).
7. Domain schema: prompt rules and `section_left_out`
   (`MODIFY proposing/prompts.py`, `proposing/domain_schema.py`, `review.py`,
   `scripts/generate_reference_docs.py`). Approve `section_left_out` first.
8. Projection merge and shape: `_sorted`, `_combined`, docstring,
   `Window.shared_headings`, window-own `required`, `_FILLING` and the `AC-031`,
   `AC-032` prompt rules (`MODIFY projecting/merging.py`,
   `projecting/places.py`, `projecting/validators.py`, `projecting/prompts.py`).
9. Coverage: `covering`, `texts`, `comparison_words`, `partly_cited`,
   `section_uncited`, output order, report wording
   (`MODIFY projecting/merging.py`, `projecting/validators.py`,
   `projecting/projection.py`, `projecting/schemas.py`, `review.py`,
   `report/html.py`, `scripts/generate_reference_docs.py`). Approve
   `partly_cited` and `section_uncited` first.
10. The retry rule, in one step because the new required fields reach every
    failure: `CheckFailure.strict` set at every failure site with the table's
    exceptions; `left_because` on `CheckFailure` and `ReviewIssue`, copied by
    every builder that turns a check failure into a review issue and null in
    every other builder; the rule, marks and message groups; every output
    validator and its caller; each `retry_message` and verifier message;
    `_CHECKED`; log lines (`CREATE utils/check_retries.py`; `MODIFY review.py`,
    every `<step>/agents.py`, `<step>/llm.py` and `<step>/validators.py`, the
    review-issue builders in `extracting/extraction.py`,
    `verifying/validators.py`, `assembling/assembly.py`, `assembling/chains.py`,
    `translating/translation.py`, `proposing/domain_schema.py`,
    `projecting/projection.py`, `projecting/merging.py` and
    `surveying/survey.py`; `projecting/prompts.py`). Approve `strict`,
    `left_because` with its two values, and the module name first.
11. Readers of the rule: the `left_because` mark in `report.html`; check
    docstrings naming their non-strict failures; each check page's intro in the
    generator; each `check_retries` docstring; the agents' module docstrings
    (`MODIFY report/html.py`, `scripts/generate_reference_docs.py`,
    `config/schemas.py`, the checks' `validators.py`, every `<step>/agents.py`).

12. Spelling guide rules: the symbol sentence; rules chosen by the guide lines
    sent, for the extractor and the verifier; the guide-on paragraphs worded for
    a guide that is present; the estimate's rules for a page the guide applies
    to; the docstrings that say the instructions are the same for every page
    (`MODIFY extracting/prompts.py`, `extracting/extraction.py`,
    `extracting/llm.py`).
13. Schema rules: the full-width row in "Table rows" and the whole-text field in
    "Text printed more than once" (`MODIFY proposing/prompts.py`).
14. Projection on OpenAI: the `strict` keyword and its use by the two projection
    agents (`MODIFY providers/factory.py`, `projecting/agents.py`).
15. Symbols on every page: the symbol sentence in the Text paragraph, the guide
    paragraph's "Write every symbol the image shows" removed, and the field
    line's prompt sentence (`MODIFY extracting/prompts.py`).
16. Schema whole-text examples: a heading, a title and a label named in the
    whole-text sentence (`MODIFY proposing/prompts.py`).

## Risks and Follow-up

- What stops working: output folders written by 0.7.1. `PageContext` gains a
  field and `caption_of` changes type, so every saved page file fails to load
  with a `damaged_output` warning and is extracted again, and every later step
  runs again, on the first run of each saved folder. `document.json` files with
  a caption link fail to load too. So the issue checks that expect reuse at no
  cost (issues 1 and 12: delete `domain.json` and `domain_coverage.json`, then
  rerun projection) hold only on a folder made after this change; on a 0.7.1
  folder they cost a full run.
- The versions stay at 1 while prompts, the probe rule and `caption_of` change.
  Their comments and `schema_versions.py`'s docstring say otherwise; the scope
  keeps both as they are.
- The spelling guide on a page that stores right-to-left text in visual order
  shows reversed words. The rule never to copy stored text the image does not
  show covers it; the setting turns the guide off.
- `text_outside_box` may list a correct box when a stored line is joined wrongly
  or a short item repeats elsewhere on the page; it is a hint only.
- `AC-001` removes the printed number of a PDF whose only numbered page is one
  page.
- The window-own `required` rule may add retries where a model splits one
  record's content into records that each lack a required string.
- An item of an array told apart by places that continues into the next window
  but cites none of the headings that window holds in its context is sent back
  for a field the next window prints. The failure is not strict, so the model
  can keep its answer by giving it again.
- After `AC-033`, a table whose cells are projected as numbers or booleans, not
  copies, lists its cells as uncited, and its section gets `section_uncited`.
  After `AC-034`, a unit cited only by a record that keeps none of its words
  lists as `partly_cited`. Both show more coverage entries than 0.7.1.
- Because words keep only letters, marks and numbers, a quote that drops a sign
  such as `%`, `°` or `✓` still covers its place, and a place printed only in
  punctuation or symbols is never `partly_cited`.
- The `joins` rule also fails an entry-to-entry `continue_entry` into a marked
  entry, which the prompt already forbids.
- A left-out text before the first heading gets no `section_left_out` issue.
- `artifacts/next_cycle_inputs.md` still lists box snapping, the two box rules,
  judging each page's stored text, and a stage that fixes review issues as later
  work; this design builds none of them.
- `CheckFailure` gains two required fields, so every saved output that holds a
  check failure fails to load from a 0.7.1 folder, `pdf_survey.json` included:
  on such a folder the whole run is asked again, the survey too.
- The same-failure test is coarse where `details` names only an item, as in page
  extraction (`item_ref`) and assembly (`unit`): a new problem on the same item
  by the same check counts as repeated. Only non-strict failures can be kept
  this way.
- It is cautious where `details` holds names or positions the model chooses:
  extraction refs, projection pointers, assembly unit and slot paths. Renaming
  or reordering makes a repeated failure look new and costs one more request.
- Survey, translation, outline, plain-version and chain answers have no
  non-strict failure, so the rule never keeps them early; only their messages
  change.
- A verifier that stands by a non-strict failure ends its retries early, and its
  correction is not applied.
- A kept answer can now hold a non-strict failure after one retry where 0.7.1
  sent it back until retries ran out; the review list marks each such failure
  `model_kept`.
- A run whose pages differ in text quality now has two system messages for page
  extraction, so a provider caches two prefixes instead of one.
- The symbol sentence, now on every page, scans included, may make a model write
  a symbol for a drawn mark that is not one, such as a decorative rule; the
  image still decides, and the text hints do not compare symbols, so nothing
  lists it.
- A prompt rule makes drawn symbols likelier, not certain. Pointers came and
  went between runs with the same rules, which is why issue 28's check runs each
  form twice.
- A heading that prints both languages on one line, such as "Skriftelike
  assessering • Written assessment", gets only what the wider whole-text rule
  gives (a non-goal). Issue 25's update does not show whether that is enough.
- The full-width row rule says "stays one cell" whatever form a row takes. For a
  record that gives each column its own field, what one cell means is left to
  the description the proposer writes. Projection's `_TABLE_ROWS` covers only
  rows given as lists of cells.
- With strict off, OpenAI no longer holds a projection answer to its format;
  pydantic-ai's parsing and projection's checks still do, and a mismatched
  answer goes back within `check_retries`.
- On saved runs, the prompt changes for issues 24 to 26, issue 25's update and
  issue 28 reach pages and windows only after `--overwrite`, a new output folder
  or deleting the step's outputs, since the versions stay at 1. Issue 27 needs
  none of these, since a run that failed at projection reruns only projection.

## Alternatives

- Store the guide lines in `PageContext`: rejected; it copies each page's stored
  text into its page file, and the PDF's hash already covers it.
- Send windows back after the merge for `domain_invalid` (issue 6's second
  option): a non-goal; the window-own rule catches the same records earlier.
- Move each text item's box onto its stored characters (issue 19): a non-goal;
  the hint only lists.
- A `missing` field naming the words a `partly_cited` place lacks: left out to
  keep the coverage file's shape; the place's `text` is listed.
- Compare words as a set of whole words only: rejected; it marks an unspaced run
  that two quotes split as partly cited, so the citing texts are joined.
- Compare each word in `comparison_form`, punctuation included: rejected; on the
  saved runs most `partly_cited` entries then differed only in punctuation, such
  as "Rhodes," quoted as "Rhodes".
- Keep `MergedAnswers.cited` beside `covering`: rejected; nothing reads it once
  coverage uses `covering`.
- Apply the window-own rule to every record whose citations all lie in the
  window's units: rejected; it sent back the root and fixed-location objects,
  which every window's answer completes (105 failures in one saved run alone),
  and the first window of a record cut in two.
- Tell the model which of its headings another window holds, so the prompt
  matches the check exactly: rejected; it adds to every request for a case the
  merge already completes, and the broader prompt never leads to an answer being
  wrongly sent back.
- Count an answer as repeated only when the whole answer is unchanged: rejected;
  a model that stands by one decision usually changes others, and the scope
  defines a repeat by check and item.
- Add the failure's message to the same-failure test: rejected; messages carry
  values such as counts and coordinates that change while the decision does not,
  and the scope matches by check and item.
- Mark strictness per check: rejected; `content`, `boxes`, `captions`, `joins`
  and `shape` each have strict and non-strict failures.
- Let a model keep a chain answer: rejected; a failing chain answer is never
  used, so keeping it would only leave the chain split sooner.
- Make `strict=False` the default for every agent: rejected; the other answers
  either fit strict mode, which holds OpenAI's answers to their format, or are
  already sent with strict off by pydantic-ai, as the schema step's are, and the
  scope changes projection only.
- Build `NativeOutput` directly in `projecting/agents.py`: rejected; output mode
  is decided in one place, `structured_output`, and the keyword keeps it there.
- Put the symbol sentence in the Notation paragraph: rejected; that paragraph
  decides the form of raised, lowered and math text, and a drawn pointer or
  check box is not notation. The Text paragraph is the rule on what is written.
- Keep the symbol sentence in the guide paragraph and add a copy for pages
  without guide lines: rejected; it states one rule twice, and a request with
  guide lines already gets the Text paragraph.
