<!-- STANDARDS
Artifact: ARCHITECTURE
Cycle: investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b
-->

# Technical Design: fix the issues found in real runs

## Context

- Scope:
  `.standards/docs/scope/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
  (22 issues, `AC-001` to `AC-037`; issue 15 deferred). Project context:
  `.standards/CONTEXT.md`, which confirms every cited cause against the code,
  unchanged since 0.7.1. Paths below are under `src/pydelity/` unless they start
  with another top folder.
- Design mode: feature. Every fix extends an existing step in place; no new
  step, module boundary or dependency.
- Binding constraints from the scope: every `PROMPT_VERSION`, `PROBE_VERSION`
  and `schema_version` stays at its current value and its comment stays as it
  is; no backwards compatibility; acceptance needs no provider request; rules
  stay document-type agnostic; hints never send an answer back; names of new
  settings, fields, hints, review issues and files need the user's approval
  before the build step that creates them; shipped text never mentions the
  development process; tooling works without `.standards/`.
- Established patterns reused: a check lives in `<step>/validators.py` and may
  send an answer back; a hint compares an answer with what code measured and
  never does; review names are `Literal` types in `review.py`; generated
  reference pages come from model and field docstrings, check docstrings and
  the hand-written entries in `scripts/generate_reference_docs.py`; a run-wide
  extraction setting that changes requests is copied into `PageContext`, like
  `neighbor_pages`, so the page fingerprint covers it.
- No project references exist (`.standards/project-references/` is absent).

## Decision

### Names to approve

These names are proposed. The user approves each before the build step that
creates it; a renamed one replaces the proposal everywhere below.

| What                             | Proposed name                                      | Where it shows                                  |
| -------------------------------- | -------------------------------------------------- | ----------------------------------------------- |
| Setting for the spelling guide   | `advanced.extraction.spelling_guide` (bool, true)  | config file, `configuration.md`                 |
| Page context field               | `spelling_guide`                                   | page file `inputs.context`                      |
| Crop margin field                | `crop_margin_pt` (12)                              | page file `inputs.rendering`                    |
| Extraction hint (`AC-014`)       | `text_outside_box`                                 | page file `hints`, review list                  |
| Domain schema issue (`AC-023`)   | `section_left_out`                                 | `schema_notes.json` `issues`, review list       |
| Coverage reason (`AC-034`)       | `partly_cited`                                     | `domain_coverage.json` `reason`, `report.html`  |
| Projection issue (`AC-035`)      | `section_uncited`                                  | `domain.json` `issues`, review list             |

No CLI option is added. `caption_of` keeps its name; its new type is settled.

### Stored text carries boxes and is read once per page

`extracting/text_layer.py` reads each page's stored lines with their boxes. A
stored line is its joined text and its box on the upright image's grid (the
grid the model's boxes use). Reading drops a line whose text and grid box equal
a line already read on the page (`AC-012`). These lines feed the text hints,
the new box hint and the spelling guide, so all three see the same lines. The
probe and its `line_boxes` are unchanged.

### Spelling guide

`advanced.extraction.spelling_guide` (default on) is copied into
`PageContext.spelling_guide`. The guide applies to a page when that field is
true and `PageContext.text_quality` is `good`.

- System message (extractor and verifier, the same for every page of a run):
  with the setting on, the rules gain a spelling-guide paragraph and the
  "Hints" and "Text from the image" paragraphs say the guide may come with the
  page. With it off, the rules are today's.
- User message: on a page the guide applies to, a section after the form
  fields lists the stored lines in stored order, one JSON string per line. On
  every other page no stored line is sent beyond the repeated lines and form
  field values (`AC-006`).
- Lines sent leave out control, private-use, unassigned and replacement
  characters (the probe's "unreadable" set) and write characters of the
  presentation-form blocks (U+FB00–U+FDFF, U+FE70–U+FEFF) in their NFKC form,
  so a copied ligature or shaped Arabic form never reaches the answer.
- Rule precedence the prompt states: the image decides content, order, layout,
  how many symbols there are and which text is raised or lowered; the guide
  decides the letters, digits, punctuation and symbol characters of what the
  image shows; the notation rule decides the form of raised and lowered text,
  so a stored `82` for a printed 8² is still written 8²; stored text that the
  image does not show is never copied.
- The cost estimate counts the guide: for a page it applies to, the page's
  measured `text.chars` is added to the extractor's and verifier's request
  size, before the survey as after it (`facts.pages[i].text.quality` is known
  before the survey).

### Notation and ruby in the text hints

The extraction prompt's notation rule (`AC-007` to `AC-009`) is prompt text.
NFKC already maps superscripts and subscripts to plain digits and letters for
comparison. For ruby, the text hints read each answer piece in one of two
forms, chosen like the existing reversed-line rule: the whole piece, or the
piece split at parentheses (ASCII `( )` and full-width `（ ）`, one level, on
one line) into the text outside them joined and each parenthesized part on its
own. The form that shares more runs with the stored lines is used, for each
piece, in `text_added`, `text_dropped`, `comparison_status` and
`text_outside_box`. A piece with no parentheses has one form, so no run is
counted twice (`AC-010`).

### Box hint `text_outside_box`

A new extraction hint, registered in `HINTS` after `text_added`, runs only when
`comparison_status` is `compared`.

1. Candidates are items of kind `text`, with their runs in the chosen form.
2. Each stored line with at least `_MIN_TRIGRAMS` runs, read forward or
   reversed as `_layer_trigrams` decides, matches the text items whose runs
   hold at least `_FOUND_SHARE` of its runs. It belongs to the matching item
   whose box is nearest its box's center (distance 0 inside the box; ties to
   the earlier item).
3. For each item with lines, its share is the runs of its lines whose box
   center lies inside its box, with no tolerance, over the runs of all its
   lines. The item is listed when the share is below `_FOUND_SHARE`.

Details give `item_ref` and the share. Items and lines with no match are never
listed.

### Table that holds a box (`AC-011`)

`_table_problems` gains one rule, reported under the existing `content` check:
a table of two or more columns fails when a row is one cell spanning every
column whose text has a line that does not start with a list marker followed
directly by at least two lines that do. A list marker is a one-character mark
of Unicode category `Pd`, `Po`, `Sm` or `So` followed by whitespace, or up to
three digits or one letter followed by `.` or `)`, optionally opened by `(`,
then whitespace. The one-character rule is the one `projecting/validators.py`
`_drop_marker` uses; Developer may share it from one module.

### Figure crops and hidden form fields

- `RenderingSettings.crop_margin_pt` (12 points) widens each figure crop on
  every side before it is clamped to the page (`AC-013`). The item's stored box
  is unchanged. A box with no width or height still crops the whole page.
- `page_context` leaves out a form field whose box has no width or height, so
  neither the request's field list nor `check_form_fields` sees it (`AC-015`).

### `caption_of` becomes a list

| Model                                  | Type                | Holds                                                                       |
| -------------------------------------- | ------------------- | --------------------------------------------------------------------------- |
| `AnswerItem` (verifier's `corrected`)  | `list[str] \| None` | refs of the items a caption labels, in reading order; null for non-captions |
| `Item` (page file)                     | `list[str] \| None` | their item IDs; refs not on the page are dropped; null when none remain     |
| `Unit` (`document.json`)               | `list[str] \| None` | IDs of the units holding them, each once; null when no unit holds any       |

- `check_captions` fails a caption whose list is null or empty, names a ref
  twice, or names a ref not on the page, another caption or itself
  (`AC-017`). A non-caption that sets `caption_of` still fails.
- `link_captions` maps every item ID to its unit. The two writers that set
  `caption_of=None` (`assembling/chains.py`) are unchanged.
- The page-break, assembly and projection requests send the list as it is.
  `report.html` links every captioned item or unit (`AC-018`).
- Page file and `document.json` `schema_version` stay `"1.0"`.

### Page breaks (`AC-019`, `AC-020`)

`_continue_entry_problems` adds a `joins` failure when the later end is a list
entry whose `marker` is not blank, whatever the earlier end: a printed number
or bullet starts a new entry, so `continue_entry` would drop it. The prompt's
"Pieces" paragraph and the `earlier_entry` and `later_entry` descriptions say
only `continue_entry` names entries; the `new_entry` line says both stay null.
Assembly's `verdict_joins` reruns these checks, so it follows.

### Domain schema issue `section_left_out` (`AC-023`)

`review.py` gains `SchemaIssueName = Literal["section_left_out"]`, added to
`IssueName`. It is what the scope calls the schema step's hint: an entry on the
review list that never sends an answer back. In `_write_notes`
(`proposing/domain_schema.py`), each kept section with a null `path`, from a
proposal or a mapping, adds one issue after the existing ones.

- `details`: `unit`, `heading_path`, `pages` (sorted page indexes of the
  heading unit and of every unit whose innermost section it is, the rule
  `projecting/places.py` `Placement.section` uses) and `reason`.
- `page_index`: the first of `pages`. Message names the heading, the pages and
  the reason.
- The text before the first heading gets no issue.

### Projection merge (`AC-028`, `AC-029`)

- `_sorted`: each item's key is computed in merge order. An item with no
  ordering unit (today's `(1, ())`: a plain value, a nested array, or an
  object or string that cites nothing) takes the key of the nearest item
  before it that has one, else of the first item after it that has one. The
  stable sort then keeps uncited items beside their neighbors. When no item
  has a key, merge order stays.
- `_combined`: a given item is matched only against the kept array's items,
  each kept item at most once. So items one answer gives never merge with each
  other, matching the rule for records.
- The module docstring's ordering and combining rules state the new behavior.

### Projection `shape` and `required` (`AC-030`)

`walk_answer` takes which places lie in the window's own units (`None` for the
merge's walks). In an answer, a record whose own citations are non-empty and
all in those places is checked for each `required` property it lacks whose
schema nodes have no empty value (`_empty_value` finds none). Each such
property is a `shape` failure. Properties the fill can complete with `null`,
`[]` or an empty object are never sent back. `run_projection_checks` passes
the places of `window.units`. The `_FILLING` prompt paragraph says that a
record whose places all lie in the window's own units cannot be completed by
another window, so it gives every field it requires.

### Coverage (`AC-033` to `AC-035`)

`merge_answers` returns, beside `cited`, what coverage needs:

- `covering`: the places that count toward coverage. Every verbatim string's
  citations, and every record citation that is not a table unit, row or cell.
  A table unit is a unit with `table` in `document.json`; rows and cells are
  places whose ID has `/r`.
- the texts that cite each place: each string and number in `value`, a
  verbatim string by its own citations, any other value by its holding
  record's own citations (`_value_citations`).

`coverage_sections` uses `covering` in place of `cited` for `_uncited` and
`touched`. A place in `covering` is listed with reason `partly_cited` when one
of its words is missing. Its words are its printed lines, each list marker at a
line start dropped (`_drop_marker`), split at whitespace, each word in
projection's `comparison_form`, empty words left out. A word is missing when it
is not a substring of the joined comparison forms, in pre-order, of the texts
that cite the place, a place inside it or a place holding it. Joining lets two
quotes that split one unspaced run cover it. A `partly_cited` place gets
`path` and `window` as an `uncited` one does; its parts are not listed.

`_write_outputs` (`projecting/projection.py`) builds the coverage sections
before `domain.json`, then adds one `section_uncited` issue per section that
lists a place whose reason is not `left_out` (`AC-035`). Left-out content is
the schema's decision and already on the review list.

- `details`: `unit` (null before the first heading), `heading_path`, `places`
  (the listed place IDs) and `pages`.
- `page_index`: the first page of its first listed place. Message names the
  section by its heading path, or the text before the first heading.

`report.html` `_coverage_reason` gains the `partly_cited` wording.

## Acceptance Coverage

- `AC-001`: `_choose_text_numbers` keeps a candidate only when its
  `(style, offset)` key is found on at least two pages. `agreement` already
  counts pages.
- `AC-002`, `AC-003`: survey prompt text in the rules both survey prompts use.
- `AC-004`, `AC-005`, `AC-006`: spelling guide (setting, context field, system
  rules, user-message section, sanitized lines, estimate).
- `AC-007`, `AC-008`, `AC-009`: a notation paragraph in `_RULES_LAST`, which
  the extractor and verifier both get.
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
- `AC-021`, `AC-022`, `AC-024`, `AC-025`, `AC-026`, `AC-027`: schema prompt
  text. `AC-022` goes in the "Sections" entry rule, which proposals and
  mappings share; the others go in the proposal's design rules.
- `AC-023`: issue `section_left_out` in `schema_notes.json`.
- `AC-028`, `AC-029`: `_sorted` and `_combined`, and the module docstring.
- `AC-030`: the window-own `required` rule in the answer walk, and `_FILLING`.
- `AC-031`, `AC-032`: projection prompt text (`_VERBATIM` or `_FILLING` for
  `AC-031`; a table-row paragraph for `AC-032`).
- `AC-033`, `AC-034`: `covering`, the words rule and `partly_cited`.
- `AC-035`: issue `section_uncited` in `domain.json`.
- `AC-036`: no architectural impact. Satisfied by Developer and Tester work;
  generated reference pages are regenerated with `just docs-reference`, and the
  generator's hand-written entries cover the new issues.
- `AC-037`: no architectural impact. Documenter's phase; the generated
  reference pages give it the docstrings this design asks for.

## Components

- `surveying/probe.py`, `surveying/prompts.py`: number agreement; continuation
  note and region rules.
- `extracting/text_layer.py`: stored lines with grid boxes, dedupe, guide line
  sanitizing.
- `extracting/prompts.py`: guide section, guide and notation rules, caption
  rule.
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
- `projecting/merging.py`, `projecting/validators.py`,
  `projecting/projection.py`, `projecting/prompts.py`,
  `projecting/schemas.py`: merge, shape, coverage, issue, prompt rules.
- `review.py`: new names and `ReviewIssue.details` docstring entries.
- `report/html.py`: caption links and `partly_cited`.
- `scripts/generate_reference_docs.py`: entries for `section_left_out` and
  `section_uncited`.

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
  context.
- `ExtractionHintName` adds `text_outside_box`; `SchemaIssueName` is new and
  joins `IssueName`; `ProjectionIssueName` adds `section_uncited`;
  `UncitedReason` adds `partly_cited`, with `CoveragePlace.reason`,
  `DomainCoverageFile` and the `domain_coverage.json` docstrings saying a table
  row or cell counts as covered only through a copy or quote.
- `caption_of` types as in the table above, with field docstrings to match.
- `walk_answer(value, *, schema, own_places=None)`: the parameter name is
  Developer's.
- `MergedAnswers` keeps `cited` and adds the covering places and citing texts;
  `coverage_sections` takes them.
- Review issue shapes as given under Decision. Messages start with the name,
  as every review message does.

## Data and Control Flow

- Extraction, per page: `read_page_text` (deduped grid-boxed lines) → request
  built from the context and, when the guide applies, the sanitized lines →
  checks (with the table and caption rules) → hints (`text_outside_box`
  included) → page file with `caption_of` IDs.
- Assembly: `link_captions` maps each listed item to its unit.
- Domain schema: kept answer → checks → `schema_notes.json` with check issues,
  verifier issues, `pages_as_text`, then `section_left_out` → the run's review
  list, shown when the run pauses before projection.
- Projection: window answers checked (`shape` with the window-own rule) →
  merge (ordering inheritance, per-answer combine) → coverage sections
  (`covering`, `partly_cited`) → `section_uncited` issues → `domain.json` →
  `domain_coverage.json`. A re-merge from saved answers (outputs deleted) runs
  the same path with no request.

## Technical Acceptance Criteria

- `AC-001`: a candidate whose key no other page shares is never chosen, even
  when it is the page's only candidate.
- `AC-004`, `AC-006`: a page whose `text_quality` is `none` or `garbled`, and
  every page with the setting off, gets a user message with no guide section.
- `AC-006`: the setting is in the page fingerprint through `PageContext`.
- `AC-010`: for an answer line holding `X（Y）` and stored lines `X` and `Y`,
  neither text hint lists a difference.
- `AC-012`: dedupe compares text exactly and grid boxes exactly, per page.
- `AC-014`: a text item whose box holds the centers of all its lines is never
  listed; the hint returns nothing when `comparison_status` is not
  `compared`.
- `AC-016`: refs a caption lists that are not on the page never reach the page
  file; `Unit.caption_of` holds no duplicate.
- `AC-019`: a `continue_entry` piece whose later entry has a blank or null
  marker gets no new failure.
- `AC-023`, `AC-035`: each issue's `step` is `schema` or `projection`, and
  neither sends an answer back.
- `AC-028`: an array in which no item has an ordering unit keeps merge order.
- `AC-030`: the merge's walks and `domain_invalid` are unchanged; a missing
  required property with an empty value never fails `shape`.
- `AC-033`: a table row or cell cited only by a record's citations counts as
  uncited.
- `AC-034`: a place listed `partly_cited` is not also listed `uncited`, and
  none of its parts are listed.

## Build Plan

Each step leaves `just lint` and `just test` passing for the code it touches,
regenerated reference pages included. Steps 1 to 9 are independent apart from
step 2 before steps 3 and 4.

1. Survey: probe agreement rule and docstring; continuation and region
   prompt text (`MODIFY surveying/probe.py`, `surveying/prompts.py`).
2. Stored lines: grid-boxed lines, dedupe, every reader of the new shape;
   form-field filter; crop margin (`MODIFY extracting/text_layer.py`,
   `extracting/validators.py`, `extracting/extraction.py`,
   `extracting/schemas.py`, `extracting/rendering.py`). Approve
   `crop_margin_pt` first.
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
   `extracting/extraction.py`, `assembling/schemas.py`,
   `assembling/chains.py`, `report/html.py`).
6. Page breaks: `joins` rule, prompt and descriptions (`MODIFY
   verifying/validators.py`, `verifying/prompts.py`, `verifying/schemas.py`).
7. Domain schema: prompt rules and `section_left_out` (`MODIFY
   proposing/prompts.py`, `proposing/domain_schema.py`, `review.py`,
   `scripts/generate_reference_docs.py`). Approve `section_left_out` first.
8. Projection merge and shape: `_sorted`, `_combined`, docstring, window-own
   `required`, `_FILLING` and the `AC-031`, `AC-032` prompt rules (`MODIFY
   projecting/merging.py`, `projecting/validators.py`,
   `projecting/prompts.py`).
9. Coverage: `covering`, `partly_cited`, `section_uncited`, output order,
   report wording (`MODIFY projecting/merging.py`, `projecting/projection.py`,
   `projecting/schemas.py`, `review.py`, `report/html.py`,
   `scripts/generate_reference_docs.py`). Approve `partly_cited` and
   `section_uncited` first.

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
- `text_outside_box` may list a correct box when a stored line is joined
  wrongly or a short item repeats elsewhere on the page; it is a hint only.
- `AC-001` removes the printed number of a PDF whose only numbered page is one
  page.
- The window-own `required` rule may add retries where a model splits one
  record's content into records that each lack a required string.
- After `AC-033`, a table whose cells are projected as numbers or booleans, not
  copies, lists its cells as uncited, and its section gets `section_uncited`.
  After `AC-034`, a unit cited only by a record that keeps none of its words
  lists as `partly_cited`. Both show more coverage entries than 0.7.1.
- The `joins` rule also fails an entry-to-entry `continue_entry` into a marked
  entry, which the prompt already forbids.
- A left-out text before the first heading gets no `section_left_out` issue.
- `artifacts/next_cycle_inputs.md` still lists box snapping, the two box rules,
  judging each page's stored text, and a stage that fixes review issues as
  later work; this design builds none of them.

## Alternatives

- Store the guide lines in `PageContext`: rejected; it copies each page's
  stored text into its page file, and the PDF's hash already covers it.
- Send windows back after the merge for `domain_invalid` (issue 6's second
  option): a non-goal; the window-own rule catches the same records earlier.
- Move each text item's box onto its stored characters (issue 19): a non-goal;
  the hint only lists.
- A `missing` field naming the words a `partly_cited` place lacks: left out to
  keep the coverage file's shape; the place's `text` is listed.
- Compare words as a set of whole words only: rejected; it marks an unspaced
  run that two quotes split as partly cited, so the citing texts are joined.
