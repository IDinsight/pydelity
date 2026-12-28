---
title: page_breaks/<NNNN>-<NNNN>.json
description: Every field of a verdict file, page_breaks/<NNNN>-<NNNN>.json.
sidebar:
  order: 7
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

The contents of `page_breaks/<NNNN>-<NNNN>.json`: one break's verdict.

## `page_breaks/<NNNN>-<NNNN>.json`

The contents of `page_breaks/<NNNN>-<NNNN>.json`: one break's verdict.

- `checks` (list of objects ([`checks[]`](#checks)); required): The result of
  each check on the kept verdict, in the order the checks run.
- `earlier_page_index` (integer; required): The page before the break (0-based).
- `fingerprint` (string; required): Fingerprint of the first prepared request or
  the local no-content inputs.
- `hints` (list of objects ([`hints[]`](#hints)); required): Each hint's
  differences on the kept verdict, in the order the hints run, whether or not
  the review list shows them.
- `inputs` (object ([`inputs`](#inputs)); required): What the verdict depends
  on.
- `issues` (list of objects ([`issues[]`](#issues)); required): The break's
  review issues, in this order: checks still failing on the kept verdict, hint
  differences, each box in two forms that either verdict records, and each way
  the verifier's verdict differs from the kept verdict. Hint differences are
  listed unless the verifier's verdict matches the kept verdict, so on a break
  no verifier judged every one is listed. The `hints` list keeps them either
  way. Boxes in two forms are always listed.
- `judged_at` (date and time (ISO 8601); required): When the verdict file was
  written (UTC).
- `judgment` (one of `model`, `no_content`; required): How the verdict was made:
  `model` when a model judged the break, or `no_content` when a page of the
  break has no content items, so nothing can continue and no request was made.
- `later_page_index` (integer; required): The page after the break (0-based):
  `earlier_page_index` plus 1.
- `pydelity_version` (string; required): The pydelity version that wrote the
  file.
- `schema_version` (string; required): The version of this file's schema,
  `"MAJOR.MINOR"`.
- `verdict` (object ([`verdict`](#verdict)); required): The kept verdict, always
  the judge's.
- `verification` (object ([`verification`](#verification)) or null; required):
  The verifier's second judgment of the break; `None` when no verifier judged
  it.

## `checks[]`

The result of one check on a verdict for the break.

- `attempts` (integer; required): How many verdicts were checked: 1 plus the
  retries used.
- `failures` (list of objects ([`checks[].failures[]`](#checksfailures));
  required): The problems the check found in the verdict. A review issue made
  from a failure on the kept verdict names its item by ID in `item_id`.
- `name` (one of `ids`, `continues`, `duplicates`, `joins`, `caption_links`,
  `furniture`, `header_rows`, `repeats`, `markers`; required): The check.
- `passed` (boolean; required): Whether the verdict passed: `failures` is empty.

## `hints[]`

How the break's kept verdict compares with one hint.

- `differences` (list of objects ([`checks[].failures[]`](#checksfailures));
  required): Where the kept verdict differs from what the survey found; empty
  when it agrees. A review issue made from a difference names its item by ID in
  `item_id`.
- `name` (`start_markers`; required): The hint.

## `inputs`

The request settings, context and both page files used for publication.

- `context` (object ([`inputs.context`](#inputscontext)); required): What the
  break's requests are made from besides its two pages.
- `earlier` (object ([`inputs.earlier`](#inputsearlier)); required): The page
  before the break and its page file.
- `later` (object ([`inputs.earlier`](#inputsearlier)); required): The page
  after the break and its page file.
- `model` (string; required): The model, as `<provider>:<model-id>`.
- `pdf_sha256` (string; required): The PDF's SHA-256 hex digest.
- `prompt_version` (integer; required): The version of page-break verification's
  prompts.
- `rendering` (object ([`inputs.rendering`](#inputsrendering)); required): How
  the page images were made.
- `settings` (object ([`inputs.settings`](#inputssettings)); required): The
  page-break verification settings used.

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

## `verdict`

A verdict on one break: whether content continues across it, and how.

- `caption_links` (list of objects
  ([`verdict.caption_links[]`](#verdictcaption_links)); required): Each caption
  on one page that names a table or figure on the other page. A link joins no
  text and does not count toward `continues`. Empty when there is none.
- `containers` (list of objects ([`verdict.containers[]`](#verdictcontainers));
  required): Each bordered or shaded box that continues across the break, also
  when the content inside it starts a new unit on the later page; empty when
  none does.
- `continues` (boolean; required): Whether any content carries on from the
  earlier page to the later page.
- `mismatched_boxes` (list of objects
  ([`verdict.mismatched_boxes[]`](#verdictmismatched_boxes)); required): Each
  box or table that carries on across the break as a table item on one page and
  a container on the other, named by the table's item ID on its page and the
  container's ID on the other. No piece joins such a box's content. Empty when
  there is none.
- `pieces` (list of objects ([`verdict.pieces[]`](#verdictpieces)); required):
  Each piece of content that carries on across the break; empty when nothing
  continues.
- `reason` (string; required): Why, in a sentence or two, quoting the text that
  decides it.

## `verification`

The verifier's second judgment of the break, compared with the kept verdict.

- `attempts` (integer; required): How many verdicts the verifier gave: 1 plus
  the retries used.
- `checks` (list of objects ([`checks[]`](#checks)); required): The result of
  each check on the verifier's verdict, in the order the checks run. Its
  failures are not review issues.
- `differences` (list of objects ([`checks[].failures[]`](#checksfailures));
  required): Each way the verifier's verdict differs from the kept verdict, each
  a `verdicts_differ` review issue; empty when the two verdicts match.
- `verdict` (object ([`verdict`](#verdict)); required): The verifier's verdict,
  as accepted.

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

What a break's requests are made from besides its two pages.

- `continuation_notes` (list of strings; required): The survey's notes on how
  content continues from one page to the next.
- `instructions` (string or null; required): The user's page-break verification
  instructions, if any.
- `page_count` (integer; required): The PDF's number of pages.
- `start_markers` (list of objects
  ([`inputs.context.start_markers[]`](#inputscontextstart_markers)); required):
  The survey's start markers: text that marks where a new unit of content
  starts.

## `inputs.earlier`

One page of a break and the page file the verdict was made from.

- `page_file_sha256` (string; required): `sha256:` digest of the page file's
  bytes, as written.
- `page_index` (integer; required): The page (0-based).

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

The page-break verification settings a verdict depends on.

- `check_retries` (integer; required): How many times a model could answer again
  after failing the checks.
- `effort` (one of `low`, `medium`, `high`; required): How hard the models
  thought before answering.
- `max_output_tokens` (integer; required): The most tokens one model answer
  could contain, thinking included.

## `verdict.caption_links[]`

A caption on one page of a break that names tables or figures on the other.

- `caption` (string; required): The ID of the caption item, on either page.
- `items` (list of strings; required): The IDs of the tables and figures on the
  other page that the caption names, in reading order.

## `verdict.containers[]`

A bordered or shaded box that continues across the break.

- `earlier` (string; required): The box's container ID on the earlier page.
- `later` (string; required): The box's container ID on the later page.

## `verdict.mismatched_boxes[]`

A box that is a table on one page of a break and a container on the other.

- `earlier` (string; required): On the earlier page, the table's item ID or the
  box's container ID.
- `later` (string; required): On the later page, the table's item ID or the
  box's container ID.

## `verdict.pieces[]`

A piece of content that carries on from the earlier page to the later page.

- `cell_joins` (list of (one of `space`, `no_space`, `dehyphenate`, `newline`,
  `repeat` or null) or null; required): For `merge_split_row`, one value per
  cell of the later page's merged row (its first row after the repeated header
  rows), in the row's cell order: how that cell's text joins the text of the
  cell above it on the earlier page (`space`, `no_space` or `dehyphenate`),
  `newline` when the earlier cell's text ends with a finished line and the later
  cell's text starts a new line, such as a new bullet or sub-heading, `repeat`
  when the later cell only repeats the earlier cell's text, such as a row label
  printed again, so that the text is kept once, or null when either cell has no
  text. A cell that `continuing_cells` names as a later cell gets null, since
  its continuing cell says how it joins. Null for every other join.
- `continuing_cells` (list of objects
  ([`verdict.pieces[].continuing_cells[]`](#verdictpiecescontinuing_cells)) or
  null; required): For `append_rows` and `merge_split_row`, each cell of the
  earlier page's table that goes on past the break and covers rows on the later
  page, such as a label that spans the rows beside it. Empty when no cell goes
  on. The first row after the break is still a new row, or the split row's
  continuation, as the join says. Null for every other join.
- `earlier_entry` (string or null; required): The ID of the list entry the piece
  ends in on the earlier page. Only `continue_entry` sets it. Null when that
  piece ends in a text item, and null for every other join.
- `earlier_item` (string; required): The ID of the item where the piece ends on
  the earlier page.
- `join` (one of `continue_text`, `continue_entry`, `new_entry`, `append_rows`,
  `merge_split_row`; required): How the piece joins across the break.
- `later_entry` (string or null; required): The ID of the list entry the piece
  starts in on the later page. Only `continue_entry` sets it. Null when that
  piece starts in a text item, and null for every other join.
- `later_item` (string; required): The ID of the item where the piece starts on
  the later page.
- `level_change` (integer or null; required): For `new_entry`, how many levels
  deeper the later page's first entry sits than the entry the piece ends in on
  the earlier page, counting a text item the piece ends in as level 0. It is 1
  for a sub-list under that entry, 0 for the next entry of the same list, and -1
  or less for an entry that goes back out to a list further out. Null for every
  other join.
- `markers` (list of objects
  ([`verdict.pieces[].markers[]`](#verdictpiecesmarkers)); required): Words or
  symbols on the continued unit on the later page that say it continues; empty
  when there are none.
- `repeated_header_rows` (integer or null; required): For `append_rows` and
  `merge_split_row`, how many rows at the top of the later page's table repeat
  the earlier table's header, 0 when none do; null for every other join.
- `repeated_items` (list of strings; required): The IDs of items on the later
  page, before the continued unit, that repeat what the earlier page printed for
  it, such as a repeated title; empty when there are none.
- `text_join` (one of `space`, `no_space`, `dehyphenate`, `newline`, `repeat` or
  null; required): For `continue_text` and `continue_entry`, how the two pieces
  of text join: `space`, `no_space` or `dehyphenate`, or `newline` between code
  items. Null for every other join.

## `inputs.context.start_markers[]`

Text that marks where a new unit of content starts.

- `description` (string; required): What starts where the text appears.
- `text` (string; required): The text, as printed.

## `verdict.pieces[].continuing_cells[]`

A cell of the earlier page's table that goes on past the break.

- `earlier_cell` (integer; required): The cell's position in its row of the
  earlier page's table, from 0.
- `earlier_row` (integer; required): The position of the cell's row in the
  earlier page's table, from 0. The rows the cell spans reach that table's last
  row.
- `later_cell` (integer or null; required): The position, from 0, of the cell
  under it in the later page's table's first row after the repeated header rows,
  or null when that row has no cell under it.
- `text_join` (one of `space`, `no_space`, `dehyphenate`, `newline`, `repeat` or
  null; required): How the later cell's text joins the earlier cell's text, with
  the values of `cell_joins`: `space`, `no_space`, `dehyphenate`, `newline`, or
  `repeat` when the later cell only repeats the earlier cell's text, so that the
  text is kept once. Null when either cell has no text, or when there is no
  later cell.

## `verdict.pieces[].markers[]`

Words or symbols on the continued unit that say it continues.

- `cell` (integer or null; required): When a table cell carries the marker, the
  cell's position in its row, from 0; null otherwise.
- `item` (string; required): The ID of the item on the later page that carries
  the marker.
- `row` (integer or null; required): When a table cell carries the marker, the
  row's position among the table's rows, from 0; null otherwise.
- `text` (string; required): The marker, as printed.
