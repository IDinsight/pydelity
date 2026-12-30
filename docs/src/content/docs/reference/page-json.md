---
title: pages/<NNNN>.json
description: Every field of a page file, pages/<NNNN>.json.
sidebar:
  order: 6
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

The contents of `pages/<NNNN>.json`: one page's items, checks and hints.

## `pages/<NNNN>.json`

The contents of `pages/<NNNN>.json`: one page's items, checks and hints.

- `checks` (list of objects ([`checks[]`](#checks)); required): The result of
  each check on the kept answer, in the order the checks run.
- `column_order` (one of `left_to_right`, `right_to_left` or null; required): On
  a page written top to bottom, the order its columns are read in; `None` on
  other pages.
- `containers` (list of objects ([`containers[]`](#containers)); required): The
  bordered or shaded boxes on the page.
- `extracted_at` (date and time (ISO 8601); required): When the page file was
  written (UTC).
- `fingerprint` (string; required): `sha256:` fingerprint of `inputs`; a
  matching file is reused.
- `height_pt` (number; required): The displayed page's height in points.
- `hints` (list of objects ([`hints[]`](#hints)); required): Each hint's
  differences on the kept answer, in the order the hints run, whether or not the
  review list shows them.
- `image` (object ([`image`](#image)); required): The size of the page image the
  models were sent.
- `inputs` (object ([`inputs`](#inputs)); required): What the page's extraction
  depends on.
- `issues` (list of objects ([`issues[]`](#issues)); required): The page's
  review issues: checks still failing on the kept answer, hint differences,
  content no label fits, and verifier problems that were not corrected. Hint
  differences are listed unless the verifier passed the page or its correction
  was kept, so on a page no verifier reviewed every one is listed. The `hints`
  list keeps them either way.
- `items` (list of objects ([`items[]`](#items)); required): The page's items,
  in reading order.
- `original` (object ([`original`](#original)); required): The extractor's
  answer, even when a correction supplied the page's items.
- `page_index` (integer; required): The page (0-based).
- `page_number` (integer; required): The page's number from 1, as a PDF viewer
  shows it.
- `pydelity_version` (string; required): The pydelity version that wrote the
  file.
- `rotation` (one of `0`, `90`, `180`, `270`; required): The clockwise rotation
  applied to make the page upright for the models.
- `schema_version` (string; required): The version of this file's schema,
  `"MAJOR.MINOR"`.
- `text_comparison` (one of `compared`, `no_text_layer`, `garbled_text_layer`,
  `text_layer_mismatch`; required): Whether the items' text was compared with
  the page's text layer, and if not, why.
- `verification` (object ([`verification`](#verification)) or null; required):
  The verifier's review; `None` when no verifier reviewed the page.
- `width_pt` (number; required): The displayed page's width in points.
- `writing_direction` (one of `ltr`, `rtl`, `ttb`; required): The page's writing
  direction.

## `checks[]`

The result of one check on a page answer.

- `attempts` (integer; required): How many answers were checked: 1 plus the
  retries used.
- `failures` (list of objects ([`checks[].failures[]`](#checksfailures));
  required): The problems the check found in the answer. A review issue made
  from a failure names its item by ID in `item_id`.
- `name` (one of `labels`, `content`, `languages`, `boxes`, `containers`,
  `captions`; required): The check.
- `passed` (boolean; required): Whether the check found no failures.

## `containers[]`

A bordered or shaded box on the page that holds items.

- `bbox_valid` (boolean; required): Whether the box identifies a real extent on
  the displayed page.
- `bbox` (list of numbers; required): The box's `[x0, y0, x1, y1]` in points on
  the displayed page.
- `container` (string or null; required): The ID of the container this box sits
  inside, or `None`.
- `container_status` (one of `root`, `linked`, `broken`; required): Whether the
  parent is absent, identified or unresolved on this page.
- `fill` (string or null; required): The color printed behind the box as
  `#rrggbb`, or `None` when it is white or the page's background.
- `id` (string; required): The container's ID, such as `p0003-c01`: the page
  index and its position among the page's containers.
- `label` (string; required): The container's label from the profile.

## `hints[]`

How the page's kept answer compares with one hint.

- `differences` (list of objects ([`checks[].failures[]`](#checksfailures));
  required): Where the kept answer differs from what code measured or the survey
  found; empty when it agrees. A review issue made from a difference names its
  item by ID in `item_id`.
- `name` (one of `reading_order`, `artifacts`, `form_fields`, `text_dropped`,
  `text_added`, `text_outside_box`, `images_dropped`, `styles_differ`,
  `fills_differ`; required): The hint.

## `image`

The size of the page image the models were sent.

- `height_px` (integer; required): Its height in pixels.
- `width_px` (integer; required): Its width in pixels.

## `inputs`

Keep the inputs used to produce the page and its original figures.

- `context` (object ([`inputs.context`](#inputscontext)); required): The page's
  context.
- `hints_sha256` (string; required):
- `neighbors` (list of objects ([`inputs.neighbors[]`](#inputsneighbors));
  required):
- `recover_obscured` (boolean; required):
- `supplement` (object ([`inputs.supplement`](#inputssupplement)); required):
- `model` (string; required): The model, as `<provider>:<model-id>`.
- `pdf_sha256` (string; required): The PDF's SHA-256 hex digest.
- `prompt_version` (integer; required): The version of the extraction and
  verifier prompts.
- `rendering` (object ([`inputs.rendering`](#inputsrendering)); required): How
  the page and figures were first rendered. The page fingerprint excludes crop
  settings. Rebuilt figures have their own current records.
- `settings` (object ([`inputs.settings`](#inputssettings)); required): The page
  extraction settings used.

## `issues[]`

A problem a person should review.

- `check` (one of `references`, `kinds`, `coverage`, `verdict_joins`, `tree`,
  `order`, `headings`, `navigation`, `plain_versions` or one of `chain_split`,
  `container_ancestry`, `contents_unmatched`, `heading_left_out`,
  `verdict_not_applied` or one of `ids`, `continues`, `duplicates`, `joins`,
  `caption_links`, `furniture`, `header_rows`, `repeats`, `markers` or
  `verdicts_differ` or `start_markers` or `box_forms_differ` or one of `labels`,
  `content`, `languages`, `boxes`, `containers`, `captions` or one of
  `reading_order`, `artifacts`, `form_fields`, `text_dropped`, `text_added`,
  `text_outside_box`, `images_dropped`, `styles_differ`, `fills_differ` or
  `no_matching_label` or one of `shape`, `places`, `citations`, `verbatim` or
  one of `values_differ`, `domain_invalid`, `window_uncited`, `section_uncited`
  or one of `keywords`, `keys`, `printed_keys`, `verbatim`, `enums`,
  `other_text`, `sections`, `parts`, `paths`, `reach` or `section_left_out` or
  one of `labels`, `regions`, `rotation`, `page_numbering`, `artifacts`,
  `writing_direction`, `languages`, `artifact_label` or one of
  `rotation_differs`, `page_number_differs` or `pages_as_text` or one of
  `translations`, `plain_versions` or `verifier`; required): What found the
  problem: a check, a hint or another source. `step` says whose, since two steps
  can have checks and hints of the same name.
- `details` (map of string to any value; required): The values the problem is
  about. A survey hint gives values such as `{"measured": 90, "profile": 0}`,
  and a check gives its failure's `details`, such as `{"item_ref": "t3"}` on a
  page, `{"item": "p0004-002"}` on a page break,
  `{"path": "/properties/grades", "section": "u-p0002-001"}` in the domain
  schema, or `{"pointer": "/grades/0", "window": "section:u-p0002-001"}` in
  projection. A `no_matching_label` issue gives the `kind` and `role` that no
  label fits, with the items' refs and IDs (`item_refs`, `item_ids`). A
  `verifier` issue gives the problem's `category`, with its `item_ref` on a
  page. A `verdicts_differ` issue gives the difference's `details`, with the
  `field`, the `kept` and `verifier` values, and the `item`, `entry` and `cell`
  where they apply. A `box_forms_differ` issue gives the box's ID on the page
  before the break and on the page after it (`earlier`, `later`), and the
  `verdict` that records it, `kept` or `verifier`. A `pages_as_text` issue gives
  the `agent` whose request carried the document's text in place of the PDF and
  the first and last page indexes it covers (`pages`). A `section_left_out`
  issue gives the section's heading `unit`, its `heading_path`, the sorted page
  indexes of its heading and content (`pages`) and the `reason` the answer gives
  for leaving it out. A `section_uncited` issue gives the section's heading
  `unit`, `None` for the text before the first heading, its `heading_path`, and
  the IDs and sorted page indexes of the places the coverage report lists for
  it, other than those left out (`places`, `pages`).
- `item_id` (string or null; required): The item the problem is about, or `None`
  when no single item applies.
- `left_because` (one of `model_kept`, `rechecked`, `retries_ran_out` or null;
  required): Why the kept answer still has the check failure this issue comes
  from, as the failure's `left_because` gives it. `None` for an issue that does
  not come from a check failure on a kept answer.
- `message` (string; required): What is wrong.
- `page_index` (integer or null; required): The page the problem is on, or
  `None` when no single page applies. For page-break verification, it is the
  page before the break.
- `step` (one of `survey`, `extraction`, `page_breaks`, `assembly`,
  `translation`, `schema`, `projection`; required): The step whose check found
  the problem.

## `items[]`

One item on the page, in the page file.

- `bbox_valid` (boolean; required): Whether the box identifies a real extent on
  the displayed page.
- `bbox` (list of numbers; required): The item's `[x0, y0, x1, y1]` in points on
  the displayed page.
- `caption_of` (list of strings or null; required): For a caption, the IDs of
  the items it captions on the page, in reading order; `None` for other items,
  and for a caption whose answer named none of the page's items.
- `caption_of_page` (one of `before`, `after` or null; required): For a caption
  that names a table or figure on the page before or after, the page that item
  is on: `"before"` or `"after"`; `None` for other captions and other items.
- `container` (string or null; required): The ID of the container the item sits
  inside, or `None`.
- `container_status` (one of `root`, `linked`, `broken`; required): Whether the
  enclosing box is absent, identified or unresolved.
- `entries` (list of objects ([`items[].entries[]`](#itemsentries)) or null;
  required): A list's entries in reading order; `None` for other kinds.
- `field` (object ([`items[].field`](#itemsfield)) or null; required): A field's
  content; `None` for other kinds.
- `figure` (object ([`items[].figure`](#itemsfigure)) or null; required): A
  figure's content; `None` for other kinds.
- `id` (string; required): The item's ID, such as `p0003-007`: the page index
  and its position in reading order from 1. The same extraction always gives the
  same IDs.
- `kind` (one of `code`, `field`, `figure`, `formula`, `list`, `table`, `text`;
  required): What kind of content the item holds.
- `label` (string; required): The item's label from the profile.
- `language` (string or null; required): The BCP-47 tag of the item's text, in
  standard form; `None` when the item has no text.
- `latex` (string or null; required): A formula in LaTeX; `None` for other
  kinds.
- `role` (one of `artifact`, `aside`, `body`, `caption`, `footnote`, `heading`,
  `navigation`; required): The role the item plays on the page.
- `styles` (list of objects ([`items[].styles[]`](#itemsstyles)); required): The
  runs of `text`; empty when it is `None` or has no style.
- `table` (object ([`items[].table`](#itemstable)) or null; required): A table's
  content; `None` for other kinds.
- `text` (string or null; required): The text of a text, code or formula item,
  as printed; `None` for other kinds.

## `original`

The extractor's accepted answer before review and page ID assignment.

- `answer` (object ([`original.answer`](#originalanswer)) or object
  ([`original.answer` (TextOnlyPageAnswer)](#originalanswer-textonlypageanswer));
  required): The unmodified proposal with the extractor's refs and grid
  coordinates.
- `attempts` (integer; at least 1; required): The number of extractor answers,
  including format retries.
- `checks` (list of objects ([`checks[]`](#checks)); required): All checks on
  that proposal with their original retry decisions.

## `verification`

The verifier's review of the page's extraction.

- `attempts` (integer; required): How many verdicts the verifier gave: 1 plus
  the retries its correction used.
- `correction_applied` (boolean; required): Whether the verifier's corrected
  extraction replaced the extraction model's. A correction replaces it when it
  passes every check, whatever its hint differences.
- `correction_failures` (list of objects ([`checks[]`](#checks)); required): The
  checks a correction that was not applied still failed; empty when it was
  applied or there was none.
- `verdict` (object ([`verification.verdict`](#verificationverdict)); required):
  The verdict as the verifier gave it.

## `checks[].failures[]`

A problem a check found in a model's answer, or a difference from a hint.

- `details` (map of string to any value; required): The values the problem is
  about. A survey check gives the proposed value and, where it applies, what it
  was checked against, such as `{"proposed": 9, "page_count": 6}`, and a survey
  hint gives the measured value and the profile's, such as
  `{"measured": 90, "profile": 0}`. A page extraction check or hint gives the
  ref that the model's answer gave the item or container, or `None` when no
  single one applies, such as `{"item_ref": "t3"}`. That ref comes from the
  answer, and the page file's items have IDs instead. The `text_outside_box`
  hint also gives the `share` of the item's matched stored text whose center
  lies inside the item's box, such as `{"item_ref": "t3", "share": 0.2}`. A
  page-break verification check or hint gives the IDs of the item, list entry or
  container it is about, and the row and cell of a table cell, such as
  `{"item": "p0004-002"}` or `{"cell": 1, "item": "p0004-002", "row": 0}`. A
  difference between two verdicts for the same break gives the `field` that
  differs, each verdict's value as `kept` and `verifier`, the `item` and `entry`
  where the piece ends on the earlier page, and the `cell` of a cell join, such
  as
  `{"entry": "p0004-002.3", "field": "join", "item": "p0004-002", "kept": "continue_entry", "verifier": "new_entry"}`.
  A domain schema check gives, where they apply, the JSON Pointer of the schema
  node it is about as `path`, the heading unit's ID of the outline section it is
  about as `section`, the ID of the unit or box it is about as `part`, and
  `before_first_heading` as `true` for the entry for the text before the first
  heading, such as `{"path": "/properties/grades"}` or
  `{"path": "/properties/grades/items", "section": "u-p0002-001"}`. A projection
  check gives the ID of the window it is about as `window`, the JSON Pointer of
  the value in the answer as `pointer` and, where it applies, the places it is
  about as `places`, such as
  `{"places": ["u-p0003-007.2"], "pointer": "/grades/0", "window": "section:u-p0002-001"}`.
- `left_because` (one of `model_kept`, `rechecked`, `retries_ran_out` or null;
  required): Why this failure remains. `model_kept` records a repeated
  non-strict failure. `retries_ran_out` records a failure kept at the retry
  limit. `rechecked` identifies a finding from a local check on retained work.
  Hints, verdict differences and failures sent back to the model use `None`.
- `message` (string; required): What is wrong or differs, starting with the name
  of the check, hint or comparison.
- `page_index` (integer or null; required): The page the problem is on, or
  `None` when no single page applies.
- `strict` (boolean; required): Whether the failure goes back to the model while
  retries remain even when the model gives it again, because no document makes
  it right. False for a hint difference and a difference between two verdicts.

## `inputs.context`

What one page's requests are made from and its answers are checked against.

- `form_fields` (list of objects
  ([`inputs.context.form_fields[]`](#inputscontextform_fields)); required): The
  PDF's fillable form fields on the page, with boxes in points on the displayed
  page; empty when there are none or the form could not be read. A field whose
  box has no width or height, such as a hidden signature field, is left out.
- `height_pt` (number; required): The displayed page's height in points.
- `instructions` (string or null; required): The user's page extraction
  instructions, if any.
- `labels` (list of objects ([`inputs.context.labels[]`](#inputscontextlabels));
  required): The profile's labels.
- `languages` (list of strings; required): The profile's languages, as BCP-47
  tags in standard form.
- `neighbor_pages` (integer; required): The most pages before and the most pages
  after the page that its requests show, from
  `advanced.extraction.neighbor_pages`.
- `page_count` (integer; required): The PDF's number of pages.
- `page_index` (integer; required): The page (0-based).
- `repeated_lines` (list of objects
  ([`inputs.context.repeated_lines[]`](#inputscontextrepeated_lines));
  required): The repeated lines that appear on the page.
- `rotation` (one of `0`, `90`, `180`, `270`; required): The clockwise rotation,
  from the profile, that makes the page upright.
- `rotation_attribute` (integer; required): The page's rotation attribute in the
  PDF, in degrees.
- `spelling_guide` (boolean; required): Whether the page's requests send its
  stored text as a spelling guide when its text layer is readable
  (`text_quality` is `good`), from `advanced.extraction.spelling_guide`.
- `styles` (boolean; required): Whether the page's requests ask for the styles
  printed in its text and the fills of its table cells and boxes, and code
  compares them with the text layer, from the `styles` setting.
- `text_quality` (one of `none`, `good`, `garbled`; required): Whether the
  page's text layer is readable, as measured.
- `width_pt` (number; required): The displayed page's width in points.
- `writing_direction` (one of `ltr`, `rtl`, `ttb`; required): The page's writing
  direction, from the profile.

## `inputs.neighbors[]`

A page near the page to extract, which its requests show for context only.

- `page_index` (integer; required):
- `rotation` (one of `0`, `90`, `180`, `270`; required):

## `inputs.supplement`

Identify the supplementary page evidence without storing its pixels.

- `status` (one of `off`, `absent`, `present`, `failed`; required):
- `sha256` (string or null; required):
- `width_px` (integer or null; required):
- `height_px` (integer or null; required):

## `inputs.rendering`

How page images and figure crops are made.

- `crop_dpi` (integer; required): The resolution of figure crops, in dots per
  inch.
- `crop_margin_pt` (number; required): How far each figure crop reaches beyond
  the figure's box on every side, in points on the displayed page, so a box a
  little short of its figure still crops all of it. The crop stops at the page's
  edges, and the item's box is not changed.
- `jpeg_quality` (integer; required): The JPEG quality of page images, from 0
  to 100.
- `max_dpi` (integer; required): The highest resolution of a page image, in dots
  per inch.

## `inputs.settings`

The page extraction settings a page's result depends on.

- `check_retries` (integer; required): How many times a model could answer again
  after failing the checks.
- `effort` (one of `low`, `medium`, `high`; required): How hard the models
  thought before answering.
- `max_output_tokens` (integer; required): The most tokens one model answer
  could contain, thinking included.

## `items[].entries[]`

One item of a list.

- `id` (string; required): The entry's ID: its list's ID and its position in the
  list from 1, such as `p0003-007.2`.
- `level` (integer; required): How deeply the entry is nested: 0 for the top
  level.
- `marker` (string or null; required): The entry's bullet or number as printed,
  or `None`.
- `styles` (list of objects ([`items[].styles[]`](#itemsstyles)); required): The
  runs of the entry's text; empty when it has no style.
- `text` (string; required): The entry's text as printed.

## `items[].field`

A form field: a place on a form for a value, a mark or a signature.

- `checked` (boolean or null; required): Whether a checkbox or radio button is
  marked; `None` for other fields.
- `field_type` (one of `text`, `checkbox`, `radio`, `choice`, `signature`;
  required): The field's type.
- `fillable_name` (string or null; required): The name of the PDF's fillable
  form field this is; `None` on a form that is only printed or scanned.
- `option_styles` (list of list of objects ([`items[].styles[]`](#itemsstyles));
  required): The runs of each option, one list per option in the order of
  `options`.
- `options` (list of strings; required): The choices of a choice field, as
  printed; empty for other fields.
- `prompt` (string or null; required): The field's printed label or question,
  such as `Name`, or `None`.
- `prompt_styles` (list of objects ([`items[].styles[]`](#itemsstyles));
  required): The runs of the prompt; empty when it is `None` or has no style.
- `value` (string or null; required): The value filled in or written on the
  field, as it appears; `None` when it is empty.
- `value_styles` (list of objects ([`items[].styles[]`](#itemsstyles));
  required): The runs of the value; empty when it is `None` or has no style.

## `items[].figure`

A picture, chart, diagram, photo or other image.

- `cell` (object ([`items[].figure.cell`](#itemsfigurecell)) or null; required):
  The table cell the figure is shown inside, or `None` when the answer gives no
  cell or the link failed the content check.
- `crop` (string or null; required): The figure's image, cut from the page: its
  path relative to the output folder, such as `figures/p0003-004.png`.
- `description` (string; required): What the figure shows.
- `description_language` (string; required): The BCP-47 tag of the description's
  language, in standard form when it is a valid tag and as the model gave it
  otherwise. It can differ from the item's `language`, which is the language of
  the text printed inside the figure.
- `styles` (list of objects ([`items[].styles[]`](#itemsstyles)); required): The
  runs of the figure's text; empty when it is `None` or has no style.
- `text` (string or null; required): Any text inside the figure, as printed, or
  `None`.

## `items[].styles[]`

A stretch of a text printed in one style, by its place in the text.

- `bold` (boolean; required): Whether the stretch is bold.
- `color` (string or null; required): The stretch's text color as `#rrggbb`, or
  `None` when it is the page's ordinary text color.
- `end` (integer; required): Where the stretch ends: the index of the first
  character after it, counted in Unicode code points from 0.
- `italic` (boolean; required): Whether the stretch is italic.
- `start` (integer; required): Where the stretch starts: the index of its first
  character, counted in Unicode code points from 0.
- `strikethrough` (boolean; required): Whether the stretch is struck through.
- `underline` (boolean; required): Whether the stretch is underlined.

## `items[].table`

A table: rows of cells, with spans as in HTML.

- `header_rows` (integer; required): How many rows at the top are header rows.
- `readings` (list of objects
  ([`items[].table.readings[]`](#itemstablereadings)); required):
- `rows` (list of list of objects ([`items[].table.rows[][]`](#itemstablerows));
  required): The rows from top to bottom, each with its cells in reading order.

## `original.answer`

The model's reading of one page: its items in reading order.

- `column_order` (one of `left_to_right`, `right_to_left` or null; required): On
  a page written top to bottom, the order its columns are read in; null on other
  pages.
- `containers` (list of objects
  ([`original.answer.containers[]`](#originalanswercontainers)); required): The
  bordered or shaded boxes on the page; empty when there are none.
- `items` (list of objects ([`original.answer.items[]`](#originalansweritems));
  required): Every item on the page, in reading order.

## `original.answer` (TextOnlyPageAnswer)

The model's reading of one page: its items in reading order.

- `column_order` (one of `left_to_right`, `right_to_left` or null; required): On
  a page written top to bottom, the order its columns are read in; null on other
  pages.
- `containers` (list of objects
  ([`original.answer.containers[]` (TextOnlyAnswerContainer)](#originalanswercontainers-textonlyanswercontainer));
  required): The bordered or shaded boxes on the page; empty when there are
  none.
- `items` (list of objects
  ([`original.answer.items[]` (TextOnlyAnswerItem)](#originalansweritems-textonlyansweritem));
  required): Every item on the page, in reading order.

## `verification.verdict`

The verifier's verdict on one page's extraction.

- `corrected` (object ([`original.answer`](#originalanswer)) or null; required):
  The whole page extracted again with the problems fixed; null when the
  extraction passed or cannot be corrected.
- `passed` (boolean; required): Whether the extraction is faithful to the page,
  with nothing to fix.
- `problems` (list of objects
  ([`verification.verdict.problems[]`](#verificationverdictproblems));
  required): The problems found; empty when the extraction passed.

## `inputs.context.form_fields[]`

One interactive form field.

- `bbox` (list of 4 numbers; required): The field's box on the displayed page.
- `checked` (boolean or null; required): Whether a checkbox or radio button is
  on; `None` for other fields.
- `name` (string; required): The field's fully qualified name.
- `options` (list of strings; required): The choices of a combobox or listbox;
  empty for other fields.
- `page_index` (integer; required): The page the field is on.
- `type` (one of `text`, `checkbox`, `radio`, `combobox`, `listbox`,
  `signature`, `button`; required): The field's type.
- `value` (string or null; required): The field's current value, if it has one.

## `inputs.context.labels[]`

A name for one kind of content in this PDF, with its role and allowed kinds.

- `description` (string; required): What content gets this label.
- `kinds` (list of one of `code`, `field`, `figure`, `formula`, `list`, `table`,
  `text`; required): The kinds of item this label may be given to; at least one.
- `name` (string; required): The label's name, unique in the PDF regardless of
  case.
- `role` (one of `artifact`, `aside`, `body`, `caption`, `footnote`, `heading`,
  `navigation`; required): The role content with this label plays.

## `inputs.context.repeated_lines[]`

A repeated line that appears on the page, with what the survey decided it is.

- `id` (string; required): The line's ID in `pdf_facts.json`, such as `R1`.
- `normalized` (string; required): The form the line is compared in: Unicode
  NFKC, case-folded, whitespace collapsed, each run of digits written as `#`.
- `text` (string; required): The line as printed where it first appears in the
  PDF.
- `use` (one of `artifact`, `content`, `unclassified`; required): Whether the
  survey decided the line is page furniture (`artifact`), content (`content`),
  or neither (`unclassified`).

## `items[].figure.cell`

The table cell a figure is shown inside.

- `cell` (integer; required): The cell's position in its row, from 0, counting
  the cells the row lists.
- `row` (integer; required): The row's position in the table, from 0.
- `table` (string; required): The table item's ID, such as `p0003-007`.

## `items[].table.readings[]`

A checked sequence of fragments of the physical cells.

- `pieces` (list of objects
  ([`items[].table.readings[].pieces[]`](#itemstablereadingspieces)); required):

## `items[].table.rows[][]`

One cell of a table. A cell covered by another cell's span is left out.

- `col_span` (integer; required): How many columns the cell spans: 1 for one
  column.
- `fill` (string or null; required): The color printed behind the cell as
  `#rrggbb`, or `None` when it is white or the page's background.
- `row_span` (integer; required): How many rows the cell spans: 1 for one row.
- `styles` (list of objects ([`items[].styles[]`](#itemsstyles)); required): The
  runs of the cell's text; empty when it is `None` or has no style.
- `text` (string or null; required): The cell's text as printed; `None` when the
  cell is empty.

## `original.answer.containers[]`

A bordered or shaded box on the page that holds items.

- `box` (list of integers; required): The box's `[x0, y0, x1, y1]` on the 0-1000
  grid of the page image.
- `container` (string or null; required): The ref of the container this box sits
  inside, or null.
- `fill` (string or null; required): The color printed behind the box as
  `#rrggbb`; null when it is white or the page's background, even for a white
  box inside a colored one.
- `label` (string; required): A label from the profile for the box.
- `ref` (string; required): A short name of your own for the box, unique on the
  page, such as `c1`.

## `original.answer.items[]`

One item on the page, such as a paragraph, a heading, a list or a table.

- `box` (list of integers; required): The item's `[x0, y0, x1, y1]` on the
  0-1000 grid of the page image.
- `caption_of` (list of strings or null; required): For a caption, the refs of
  the items on this page it captions, in reading order, such as each part of a
  table printed in parts; null for every other item, and for a caption that
  names only a table or figure on the page before or after.
- `caption_of_page` (one of `before`, `after` or null; required): For a caption
  that names a table or figure on the page before or after this one, the page
  that item is on: `before` or `after`; null for every other caption and every
  other item.
- `container` (string or null; required): The ref of the container the item sits
  inside, or null.
- `entries` (list of objects
  ([`original.answer.items[].entries[]`](#originalansweritemsentries)) or null;
  required): A list's entries in reading order; null for other kinds.
- `field` (object ([`original.answer.items[].field`](#originalansweritemsfield))
  or null; required): A field's content; null for other kinds.
- `figure` (object
  ([`original.answer.items[].figure`](#originalansweritemsfigure)) or null;
  required): A figure's content; null for other kinds.
- `kind` (one of `code`, `field`, `figure`, `formula`, `list`, `table`, `text`;
  required): What kind of content the item holds.
- `label` (string; required): A label from the profile whose role and kinds
  match the item.
- `language` (string or null; required): The BCP-47 tag of the language of the
  item's text, such as `en` or `ar`; null when the item has no text.
- `latex` (string or null; required): A formula in LaTeX; null for other kinds.
- `ref` (string; required): A short name of your own for the item, unique on the
  page, such as `t1`.
- `role` (one of `artifact`, `aside`, `body`, `caption`, `footnote`, `heading`,
  `navigation`; required): The role the item plays on the page.
- `styles` (list of objects
  ([`original.answer.items[].styles[]`](#originalansweritemsstyles)) or null;
  required): The styles printed in text, as pieces that join to it; null when
  text is null or no stretch of it is styled.
- `table` (object ([`original.answer.items[].table`](#originalansweritemstable))
  or null; required): A table's content; null for other kinds.
- `text` (string or null; required): The text of a text, code or formula item,
  as printed; null for other kinds.

## `original.answer.containers[]` (TextOnlyAnswerContainer)

A bordered or shaded box on the page that holds items.

- `box` (list of integers; required): The box's `[x0, y0, x1, y1]` on the 0-1000
  grid of the page image.
- `container` (string or null; required): The ref of the container this box sits
  inside, or null.
- `fill` (null; default `null`):
- `label` (string; required): A label from the profile for the box.
- `ref` (string; required): A short name of your own for the box, unique on the
  page, such as `c1`.

## `original.answer.items[]` (TextOnlyAnswerItem)

One item on the page, such as a paragraph, a heading, a list or a table.

- `box` (list of integers; required): The item's `[x0, y0, x1, y1]` on the
  0-1000 grid of the page image.
- `caption_of` (list of strings or null; required): For a caption, the refs of
  the items on this page it captions, in reading order, such as each part of a
  table printed in parts; null for every other item, and for a caption that
  names only a table or figure on the page before or after.
- `caption_of_page` (one of `before`, `after` or null; required): For a caption
  that names a table or figure on the page before or after this one, the page
  that item is on: `before` or `after`; null for every other caption and every
  other item.
- `container` (string or null; required): The ref of the container the item sits
  inside, or null.
- `entries` (list of objects
  ([`original.answer.items[].entries[]` (TextOnlyAnswerEntry)](#originalansweritemsentries-textonlyanswerentry))
  or null; required): A list's entries in reading order; null for other kinds.
- `field` (object
  ([`original.answer.items[].field` (TextOnlyAnswerField)](#originalansweritemsfield-textonlyanswerfield))
  or null; required): A field's content; null for other kinds.
- `figure` (object
  ([`original.answer.items[].figure` (TextOnlyAnswerFigure)](#originalansweritemsfigure-textonlyanswerfigure))
  or null; required): A figure's content; null for other kinds.
- `kind` (one of `code`, `field`, `figure`, `formula`, `list`, `table`, `text`;
  required): What kind of content the item holds.
- `label` (string; required): A label from the profile whose role and kinds
  match the item.
- `language` (string or null; required): The BCP-47 tag of the language of the
  item's text, such as `en` or `ar`; null when the item has no text.
- `latex` (string or null; required): A formula in LaTeX; null for other kinds.
- `ref` (string; required): A short name of your own for the item, unique on the
  page, such as `t1`.
- `role` (one of `artifact`, `aside`, `body`, `caption`, `footnote`, `heading`,
  `navigation`; required): The role the item plays on the page.
- `styles` (null; default `null`):
- `table` (object
  ([`original.answer.items[].table` (TextOnlyAnswerTable)](#originalansweritemstable-textonlyanswertable))
  or null; required): A table's content; null for other kinds.
- `text` (string or null; required): The text of a text, code or formula item,
  as printed; null for other kinds.

## `verification.verdict.problems[]`

A problem the verifier found in the extraction.

- `category` (one of `missing`, `extra`, `merged`, `split`, `kind_or_role`,
  `label`, `reading_order`, `box`, `text`, `table`, `field`, `container`,
  `caption`, `other`; required): What kind of problem it is.
- `description` (string; required): What is wrong and where, so that a person
  can find it.
- `item_ref` (string or null; required): The ref of the item or container the
  problem is about; null when it is about no single one, such as a missing item.

## `items[].table.readings[].pieces[]`

A fragment with half-open offsets in the cell and styles in the fragment.

- `cell` (integer; required):
- `occurrence` (integer; required):
- `row` (integer; required):
- `separator` (string; required):
- `text` (string; required):
- `end` (integer; required):
- `start` (integer; required):
- `styles` (list of objects ([`items[].styles[]`](#itemsstyles)); required):

## `original.answer.items[].entries[]`

One item of a list.

- `level` (integer; required): How deeply the entry is nested: 0 for the top
  level.
- `marker` (string or null; required): The entry's bullet or number as printed,
  such as `3.` or `b)`; null when there is none.
- `styles` (list of objects
  ([`original.answer.items[].styles[]`](#originalansweritemsstyles)) or null;
  required): The styles printed in the entry's text, as pieces that join to it;
  null when no stretch of it is styled.
- `text` (string; required): The entry's text as printed.

## `original.answer.items[].field`

A form field: a place on a form for a value, a mark or a signature.

- `checked` (boolean or null; required): Whether a checkbox or radio button is
  marked; null for other fields.
- `field_type` (one of `text`, `checkbox`, `radio`, `choice`, `signature`;
  required): The field's type.
- `fillable_name` (string or null; required): The name of the PDF's fillable
  form field this is, as listed with the page; null on a form that is only
  printed or scanned.
- `option_styles` (list of (list of objects
  ([`original.answer.items[].styles[]`](#originalansweritemsstyles)) or null);
  required): The styles printed in each option, one entry per option in the
  order of options: null for an option with no styled stretch, else its pieces.
- `options` (list of strings; required): The choices of a choice field, as
  printed; empty for other fields.
- `prompt` (string or null; required): The field's printed label or question,
  such as `Name`; null when it has none.
- `prompt_styles` (list of objects
  ([`original.answer.items[].styles[]`](#originalansweritemsstyles)) or null;
  required): The styles printed in the prompt, as pieces that join to it; null
  when the prompt is null or no stretch of it is styled.
- `value` (string or null; required): The value filled in or written on the
  field, as it appears; null when it is empty.
- `value_styles` (list of objects
  ([`original.answer.items[].styles[]`](#originalansweritemsstyles)) or null;
  required): The styles printed in the value, as pieces that join to it; null
  when the value is null or no stretch of it is styled.

## `original.answer.items[].figure`

A picture, chart, diagram, photo or other image on the page.

- `cell` (object
  ([`original.answer.items[].figure.cell`](#originalansweritemsfigurecell)) or
  object
  ([`original.answer.items[].figure.cell` (_MistypedFigureCell)](#originalansweritemsfigurecell-_mistypedfigurecell))
  or null; required): The table cell the figure is shown inside, or null when no
  table cell shows it.
- `description` (string; required): What the figure shows, in the language of
  the page's text.
- `description_language` (string; required): The BCP-47 tag of the language the
  description is written in, such as `en` or `ar`. It can differ from the item's
  language, which is the language of the text printed inside the figure.
- `styles` (list of objects
  ([`original.answer.items[].styles[]`](#originalansweritemsstyles)) or null;
  required): The styles printed in the figure's text, as pieces that join to it;
  null when the text is null or no stretch of it is styled.
- `text` (string or null; required): Any text inside the figure, as printed;
  null when there is none.

## `original.answer.items[].styles[]`

A stretch of a text printed in one style.

- `bold` (boolean; required): Whether the stretch is printed in bold.
- `color` (string or null; required): The stretch's text color as `#rrggbb` when
  it differs from the page's ordinary text color, else null.
- `italic` (boolean; required): Whether the stretch is printed in italics.
- `strikethrough` (boolean; required): Whether the stretch is struck through.
- `text` (string; required): The stretch's characters as printed. The pieces of
  a text, joined in order, give the text.
- `underline` (boolean; required): Whether the stretch is underlined.

## `original.answer.items[].table`

A table: rows of cells, with spans as in HTML.

- `header_rows` (integer; required): How many rows at the top are header rows.
- `readings` (list of objects
  ([`original.answer.items[].table.readings[]`](#originalansweritemstablereadings));
  required): Crossing answers, empty for ordinary tables.
- `rows` (list of list of objects
  ([`original.answer.items[].table.rows[][]`](#originalansweritemstablerows));
  required): The rows from top to bottom, each with its cells in reading order.

## `original.answer.items[].entries[]` (TextOnlyAnswerEntry)

One item of a list.

- `level` (integer; required): How deeply the entry is nested: 0 for the top
  level.
- `marker` (string or null; required): The entry's bullet or number as printed,
  such as `3.` or `b)`; null when there is none.
- `styles` (null; default `null`):
- `text` (string; required): The entry's text as printed.

## `original.answer.items[].field` (TextOnlyAnswerField)

A form field: a place on a form for a value, a mark or a signature.

- `checked` (boolean or null; required): Whether a checkbox or radio button is
  marked; null for other fields.
- `field_type` (one of `text`, `checkbox`, `radio`, `choice`, `signature`;
  required): The field's type.
- `fillable_name` (string or null; required): The name of the PDF's fillable
  form field this is, as listed with the page; null on a form that is only
  printed or scanned.
- `option_styles` (list of (list of objects
  ([`original.answer.items[].styles[]`](#originalansweritemsstyles)) or null);
  default `[]`):
- `options` (list of strings; required): The choices of a choice field, as
  printed; empty for other fields.
- `prompt` (string or null; required): The field's printed label or question,
  such as `Name`; null when it has none.
- `prompt_styles` (null; default `null`):
- `value` (string or null; required): The value filled in or written on the
  field, as it appears; null when it is empty.
- `value_styles` (null; default `null`):

## `original.answer.items[].figure` (TextOnlyAnswerFigure)

A picture, chart, diagram, photo or other image on the page.

- `cell` (object
  ([`original.answer.items[].figure.cell`](#originalansweritemsfigurecell)) or
  object
  ([`original.answer.items[].figure.cell` (_MistypedFigureCell)](#originalansweritemsfigurecell-_mistypedfigurecell))
  or null; required): The table cell the figure is shown inside, or null when no
  table cell shows it.
- `description` (string; required): What the figure shows, in the language of
  the page's text.
- `description_language` (string; required): The BCP-47 tag of the language the
  description is written in, such as `en` or `ar`. It can differ from the item's
  language, which is the language of the text printed inside the figure.
- `styles` (null; default `null`):
- `text` (string or null; required): Any text inside the figure, as printed;
  null when there is none.

## `original.answer.items[].table` (TextOnlyAnswerTable)

A table: rows of cells, with spans as in HTML.

- `header_rows` (integer; required): How many rows at the top are header rows.
- `readings` (list of objects
  ([`original.answer.items[].table.readings[]`](#originalansweritemstablereadings));
  required): Crossing answers, empty for ordinary tables.
- `rows` (list of list of objects
  ([`original.answer.items[].table.rows[][]` (TextOnlyAnswerTableCell)](#originalansweritemstablerows-textonlyanswertablecell));
  required): The rows from top to bottom, each with its cells in reading order.

## `original.answer.items[].figure.cell`

The table cell a figure is shown inside.

- `cell` (integer; required): The cell's position in its row, from 0, counting
  the cells the row lists.
- `row` (integer; required): The row's position in the table, from 0.
- `table` (string; required): The ref of the table item.

## `original.answer.items[].figure.cell` (_MistypedFigureCell)

Retain Boolean coordinates for the content check on a proposed link.

- `cell` (integer or boolean; required):
- `row` (integer or boolean; required):
- `table` (string; required):

## `original.answer.items[].table.readings[]`

One continuous handwritten answer crossing a printed boundary.

- `pieces` (list of objects
  ([`original.answer.items[].table.readings[].pieces[]`](#originalansweritemstablereadingspieces));
  required):

## `original.answer.items[].table.rows[][]`

One cell of a table. A cell covered by another cell's span is left out.

- `col_span` (integer; required): How many columns the cell spans: 1 for one
  column.
- `fill` (string or null; required): The color printed behind the cell as
  `#rrggbb`; null when it is white or the page's background, even for a white
  cell inside a colored box.
- `row_span` (integer; required): How many rows the cell spans: 1 for one row.
- `styles` (list of objects
  ([`original.answer.items[].styles[]`](#originalansweritemsstyles)) or null;
  required): The styles printed in the cell's text, as pieces that join to it;
  null when the text is null or no stretch of it is styled.
- `text` (string or null; required): The cell's text as printed; null when the
  cell is empty.

## `original.answer.items[].table.rows[][]` (TextOnlyAnswerTableCell)

One cell of a table. A cell covered by another cell's span is left out.

- `col_span` (integer; required): How many columns the cell spans: 1 for one
  column.
- `fill` (null; default `null`):
- `row_span` (integer; required): How many rows the cell spans: 1 for one row.
- `styles` (null; default `null`):
- `text` (string or null; required): The cell's text as printed; null when the
  cell is empty.

## `original.answer.items[].table.readings[].pieces[]`

A literal fragment in a listed cell, in reading order.

- `cell` (integer; required):
- `occurrence` (integer; required):
- `row` (integer; required):
- `separator` (string; required):
- `text` (string; required):
