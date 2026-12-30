---
title: pdf_survey.json
description: Every field of pdf_survey.json.
sidebar:
  order: 5
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

The contents of `pdf_survey.json`: the checked survey of one PDF.

## `pdf_survey.json`

The contents of `pdf_survey.json`: the checked survey of one PDF.

- `checks` (list of objects ([`checks[]`](#checks)); required): The result of
  each check on the kept answer, C1 to C8 in order: the survey's answer, or the
  verifier's correction when it was kept.
- `facts` (object ([`facts`](#facts)); required): A copy of the measured facts
  the survey used.
- `fingerprint` (string; required): `sha256:` fingerprint of the producer
  inputs. Each range and review also needs a matching request record.
- `hints` (list of objects ([`hints[]`](#hints)); required): Each hint's
  differences on the kept answer, `rotation_differs` then `page_number_differs`,
  whether or not the review list shows them.
- `inputs` (object ([`inputs`](#inputs)); required): What the survey was made
  from.
- `issues` (list of objects ([`issues[]`](#issues)); required): The review list:
  each failure still on the kept answer; for a survey in ranges, each failure of
  a range's regions, rotation, page numbering or writing-direction checks not
  listed yet, such as a region the range's answer put outside its pages, which
  the kept answer leaves out; then its hint differences, unless the verifier
  passed the answer or its correction was kept, or for a survey in ranges, the
  range that holds the difference's page; then the verifier's problems, when its
  correction was not kept. The `hints` list keeps every hint difference either
  way.
- `originals` (list of objects ([`originals[]`](#originals)); required): One
  original per surveyor request in page order, even if reviews split.
- `profile` (object ([`profile`](#profile)); required): How the PDF's pages are
  laid out, for later steps.
- `proposal` (object ([`proposal`](#proposal)); required): The rest of the
  model's answer.
- `ranges` (list of objects ([`ranges[]`](#ranges)); required): Each range of
  pages the survey asked about, or the verifier reviewed, in order. Empty when
  every request carried the whole PDF. `checks`, `hints`, `profile` and
  `proposal` describe the combined answer, which joins each range's regions and
  page ranges on its own pages.
- `schema_version` (string; required): The version of this file's schema,
  `"MAJOR.MINOR"`.
- `verification` (object ([`verification`](#verification)) or null; required):
  The verifier's review of the whole PDF's answer; `None` when no verifier
  reviewed the survey, or when it reviewed the survey in ranges, whose entries
  in `ranges` hold the reviews.

## `checks[]`

The result of one check on the accepted answer.

- `attempts` (integer; required): How many model answers were checked: 1 plus
  the retries used.
- `failures` (list of objects ([`checks[].failures[]`](#checksfailures));
  required): The problems the check found in the accepted answer.
- `name` (one of `labels`, `regions`, `rotation`, `page_numbering`, `artifacts`,
  `writing_direction`, `languages`, `artifact_label`; required): The check.
- `passed` (boolean; required): Whether the accepted answer passed: `failures`
  is empty.

## `facts`

Everything the probe measured.

- `bookmarks` (list of objects ([`facts.bookmarks[]`](#factsbookmarks)) or null;
  required): The bookmarks (outline).
- `form` (object ([`facts.form`](#factsform)) or null; required): Which kinds of
  form the PDF holds.
- `form_fields` (list of objects ([`facts.form_fields[]`](#factsform_fields)) or
  null; required): The interactive form fields.
- `page_numbering` (list of objects
  ([`facts.page_numbering[]`](#factspage_numbering)); required): Ranges of pages
  whose printed numbers follow their indexes.
- `pages` (list of objects ([`facts.pages[]`](#factspages)); required): What was
  measured on each page.
- `probe_errors` (list of objects
  ([`facts.probe_errors[]`](#factsprobe_errors)); required): The facts that
  could not be read.
- `repeated_lines` (list of objects
  ([`facts.repeated_lines[]`](#factsrepeated_lines)); required): Lines that
  repeat across pages, most frequent first.
- `repeated_lines_truncated` (boolean; required): Whether more repeated lines
  were found than are kept.
- `structure` (object ([`facts.structure`](#factsstructure)) or null; required):
  What the structure tags cover.

## `hints[]`

How the kept answer compares with one hint.

- `differences` (list of objects ([`checks[].failures[]`](#checksfailures));
  required): Where the kept answer differs from what the probe measured; empty
  when it agrees.
- `name` (one of `rotation_differs`, `page_number_differs`; required): The hint.

## `inputs`

What a survey was made from.

- `facts_fingerprint` (string; required): The fingerprint of the
  `pdf_facts.json` the survey used.
- `instructions` (string or null; required): The user's survey instructions
  (`advanced.survey.instructions`), if any.
- `languages` (list of strings; required): The user's languages, in standard
  form.
- `model` (string; required): The model, as `<provider>:<model-id>`.
- `page_count` (integer; required): The PDF's number of pages.
- `pdf_bytes` (integer; required): The PDF's size in bytes.
- `pdf_name` (string; required): The PDF's file name.
- `pdf_sha256` (string; required): The PDF's SHA-256 hex digest.
- `prompt_sha256` (string; required): Hash of the survey messages and review
  rules.
- `prompt_version` (integer; required): The version of the survey prompt.
- `settings` (object ([`inputs.settings`](#inputssettings)); required): The
  survey settings used.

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

## `originals[]`

One surveyor answer before any clipping, joining or correction.

- `answer` (object ([`originals[].answer`](#originalsanswer)); required): The
  full answer about the pages sent to the surveyor.
- `attempts` (integer; at least 1; required): The number of surveyor answers,
  including format retries.
- `checks` (list of objects ([`checks[]`](#checks)); required): All checks on
  the submitted answer with their original retry decisions.
- `first_page_index` (integer; at least 0; required): The first page sent,
  counting from zero.
- `last_page_index` (integer; at least 0; required): The last page sent,
  inclusive.

## `profile`

What later steps depend on: how the PDF's pages are laid out.

- `continuation_notes` (list of strings; required): How content continues from
  one page to the next.
- `labels` (list of objects ([`profile.labels[]`](#profilelabels)); required):
  The labels for this PDF's content; always includes `other`.
- `languages` (list of strings; required): BCP-47 tags in standard form: the
  user's languages, then the model's.
- `page_numbering` (list of objects
  ([`profile.page_numbering[]`](#profilepage_numbering)); required): How printed
  page numbers relate to page indexes, by range of pages.
- `rotation` (list of objects ([`profile.rotation[]`](#profilerotation));
  required): The rotation that makes each range of pages upright; other pages
  need none.
- `start_markers` (list of objects
  ([`profile.start_markers[]`](#profilestart_markers)); required): Text that
  marks where a new unit of content starts.
- `writing_direction` (object
  ([`profile.writing_direction`](#profilewriting_direction)); required): The
  writing direction of the pages.

## `proposal`

The model's answer that is not part of the profile.

- `artifacts` (list of objects ([`proposal.artifacts[]`](#proposalartifacts));
  required): Page furniture, with the repeated lines it accounts for.
- `non_artifact_lines` (list of objects
  ([`proposal.non_artifact_lines[]`](#proposalnon_artifact_lines)); required):
  Repeated lines that are content rather than page furniture.
- `notes` (list of strings; required): Anything else the model noticed about the
  layout.
- `regions` (list of objects ([`proposal.regions[]`](#proposalregions));
  required): Areas of single pages the model labeled.

## `ranges[]`

One range of pages that the survey asked about, or reviewed, on its own.

- `attempts` (integer; required): How many answers the model that gave the
  range's kept answer gave: the surveyor's for the range, or for the larger
  range or whole PDF the range was cut from for the verifier, and the verifier's
  when its correction was kept.
- `checks` (list of objects ([`checks[]`](#checks)); required): The result of
  each check on the range's kept answer, C1 to C8 in order, with its page-tied
  fields inside the range and its other fields checked with the survey of the
  earlier ranges.
- `first_page_index` (integer; required): The range's first page (0-based).
- `last_page_index` (integer; required): The range's last page, inclusive.
- `verification` (object ([`verification`](#verification)) or null; required):
  The verifier's review of the range's answer; `None` when the verifier is off.

## `verification`

The verifier's review of the survey.

- `attempts` (integer; required): How many verdicts the verifier gave: 1 plus
  the retries its correction used.
- `correction_applied` (boolean; required): Whether the verifier's corrected
  answer replaced the survey's answer. A correction replaces it when it passes
  every check.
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

## `facts.bookmarks[]`

One entry of the PDF's bookmarks (outline).

- `level` (integer; required): Nesting level, 1 for top-level bookmarks.
- `page_index` (integer or null; required): The page the bookmark points to, or
  `None` when it points nowhere.
- `title` (string; required): The bookmark's title.

## `facts.form`

Which kinds of form the PDF holds.

- `has_acroform` (boolean; required): Whether the PDF has an AcroForm
  (interactive form) dictionary.
- `has_xfa` (boolean; required): Whether the form also carries an XFA form.

## `facts.form_fields[]`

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

## `facts.page_numbering[]`

Consecutive measured pages whose printed numbers follow their page indexes.

- `first_page_index` (integer; required): The first page of the range.
- `last_page_index` (integer; required): The last page of the range, inclusive.
- `offset` (integer; required): The printed number minus the page index, the
  same on every page measured.
- `pages_measured` (integer; required): How many pages in the range have a
  printed number.
- `style` (one of `arabic`, `roman`; required): How the numbers are written.

## `facts.pages[]`

What the probe measured on one page.

- `direction` (object ([`facts.pages[].direction`](#factspagesdirection));
  required): The writing direction.
- `height_pt` (number; required): The displayed page's height in points.
- `index` (integer; required): The page's index.
- `orientation` (object ([`facts.pages[].orientation`](#factspagesorientation));
  required): Which way the text runs.
- `printed_number` (object
  ([`facts.pages[].printed_number`](#factspagesprinted_number)) or null;
  required): The page number printed on the page, if one was found.
- `rotation_attribute` (integer; required): The page's rotation attribute in
  degrees, clockwise.
- `text` (object ([`facts.pages[].text`](#factspagestext)); required): The text
  layer.
- `width_pt` (number; required): The displayed page's width in points.

## `facts.probe_errors[]`

A fact the probe could not read, because reading it failed.

- `fact` (one of `bookmarks`, `form`, `structure`; required): Which fact could
  not be read.
- `message` (string; required): What went wrong.

## `facts.repeated_lines[]`

A line that repeats across pages, such as a running header or footer.

- `band` (one of `top`, `bottom`, `middle`; required): Where the line usually
  sits on its pages.
- `id` (string; required): The line's identifier, `R1`, `R2` and so on, most
  frequent first.
- `normalized` (string; required): The form lines are compared in: Unicode NFKC,
  case-folded, whitespace collapsed, each run of digits written as `#`.
- `pages` (list of integers; required): The pages the line appears on.
- `text` (string; required): The line as printed where it first appears.

## `facts.structure`

What the PDF's structure tags (the tagged-PDF tree) cover.

- `element_count` (integer; required): How many structure elements the tree has
  (up to the probe's cap).
- `marked` (boolean; required): Whether the PDF declares itself a tagged PDF.
- `pages_with_tagged_content` (integer; required): How many pages have content
  linked to the tree.
- `quality` (one of `none`, `poor`, `partial`, `good`; required): `none` without
  a tree; `poor` with only grouping elements or very few; `partial` when tagged
  content covers too few of the pages with text; `good` otherwise.
- `tagged` (boolean; required): Whether the PDF has a structure tree.
- `truncated` (boolean; required): Whether the probe stopped counting at its
  element cap.
- `type_counts` (map of string to integer; required): Elements by standard type,
  after the tree's role map is applied.

## `inputs.settings`

The survey settings a survey's result depends on.

- `check_retries` (integer; required): How many times the model could answer
  again after failing the checks.
- `effort` (one of `low`, `medium`, `high`; required): How hard the model
  thought before answering.
- `max_output_tokens` (integer; required): The most tokens one model answer
  could contain, thinking included.

## `originals[].answer`

The model's answer to the survey: the profile and the rest of the proposal.

- `artifacts` (list of objects ([`proposal.artifacts[]`](#proposalartifacts));
  required): Page furniture. Every measured repeated line ID appears exactly
  once, here or in `non_artifact_lines`.
- `continuation_notes` (list of strings; required): How content continues from
  one page to the next, such as text or tables that run across a page break.
- `labels` (list of objects ([`profile.labels[]`](#profilelabels)); required):
  Names for the kinds of content in this PDF, each with one role.
- `languages` (list of strings; required): BCP-47 tags of the languages the
  PDF's text is written in; at least one.
- `non_artifact_lines` (list of objects
  ([`proposal.non_artifact_lines[]`](#proposalnon_artifact_lines)); required):
  Measured repeated lines that are content rather than page furniture.
- `notes` (list of strings; required): Anything else about the layout that later
  steps should know.
- `page_numbering` (list of objects
  ([`profile.page_numbering[]`](#profilepage_numbering)); required): Ranges of
  pages with their printed page numbers' style and offset.
- `regions` (list of objects
  ([`originals[].answer.regions[]`](#originalsanswerregions)); required): Areas
  of single pages worth labeling.
- `rotation` (list of objects ([`profile.rotation[]`](#profilerotation));
  required): Ranges of pages whose content is not upright; other pages need no
  rotation.
- `start_markers` (list of objects
  ([`profile.start_markers[]`](#profilestart_markers)); required): Text that
  marks where a new unit of content starts.
- `writing_direction` (object
  ([`profile.writing_direction`](#profilewriting_direction)); required): The
  writing direction of the pages.

## `profile.labels[]`

A name for one kind of content in this PDF, with its role and allowed kinds.

- `description` (string; required): What content gets this label.
- `kinds` (list of one of `code`, `field`, `figure`, `formula`, `list`, `table`,
  `text`; required): The kinds of item this label may be given to; at least one.
- `name` (string; required): The label's name, unique in the PDF regardless of
  case.
- `role` (one of `artifact`, `aside`, `body`, `caption`, `footnote`, `heading`,
  `navigation`; required): The role content with this label plays.

## `profile.page_numbering[]`

Consecutive pages whose printed numbers follow one style and offset.

- `first_page_index` (integer; required): The first page of the range (0-based).
- `last_page_index` (integer; required): The last page of the range, inclusive.
- `offset` (integer or null; required): The printed number minus the page index,
  or `None` when the pages print no numbers that follow the page index.
- `style` (one of `arabic`, `roman`, `other`, `none`; required): How the numbers
  are written.

## `profile.rotation[]`

Consecutive pages whose content needs the same rotation to be upright.

- `degrees` (one of `0`, `90`, `180`, `270`; required): The clockwise rotation
  that makes the displayed page's content upright.
- `first_page_index` (integer; required): The first page of the range (0-based).
- `last_page_index` (integer; required): The last page of the range, inclusive.

## `profile.start_markers[]`

Text that marks where a new unit of content starts.

- `description` (string; required): What starts where the text appears.
- `text` (string; required): The text, as printed.

## `profile.writing_direction`

The writing direction of the PDF's pages.

- `default` (one of `ltr`, `rtl`, `ttb`; required): The direction of every page
  no range covers.
- `ranges` (list of objects
  ([`profile.writing_direction.ranges[]`](#profilewriting_directionranges));
  required): Ranges of pages whose direction differs from `default`.

## `proposal.artifacts[]`

Page furniture the model identified, such as a running header or a stamp.

- `description` (string; required): What the artifact is, in a few words.
- `id` (string; required): The artifact's identifier, such as `A1`.
- `position` (one of `top`, `bottom`, `left`, `right`, `middle`; required):
  Where the artifact sits on the displayed page.
- `repeated_line_ids` (list of strings; required): The IDs of the measured
  repeated lines (`R1`, `R2` and so on) that are this artifact; empty when no
  repeated line is.

## `proposal.non_artifact_lines[]`

A measured repeated line that is not page furniture.

- `reason` (string; required): Why the line is content rather than page
  furniture.
- `repeated_line_id` (string; required): The repeated line's ID, such as `R3`.

## `proposal.regions[]`

An area of one page the model labeled, with its box in points.

- `bbox` (list of 4 numbers; required): The area on the displayed page, as
  `[x0, y0, x1, y1]` in points.
- `label` (string; required): The label of the area's content.
- `note` (string; required): Why the area is worth marking; may be empty.
- `page_index` (integer; required): The page (0-based).

## `verification.verdict`

The verifier's verdict on the survey.

- `corrected` (object ([`originals[].answer`](#originalsanswer)) or null;
  required): The whole survey answer again with the problems fixed; null when
  the survey passed or cannot be corrected.
- `passed` (boolean; required): Whether the survey is faithful to the PDF, with
  nothing to fix.
- `problems` (list of objects
  ([`verification.verdict.problems[]`](#verificationverdictproblems));
  required): The problems found; empty when the survey passed.

## `facts.pages[].direction`

The writing direction measured on a page.

- `inline` (one of `ltr`, `rtl`, `mixed`, `none`; required): `rtl` or `ltr` when
  right-to-left or left-to-right letters reach the dominant share of the page's
  letters, `mixed` when neither does, `none` without letters.
- `vertical_share` (number; required): The share of the page's characters on
  lines in vertical writing mode.

## `facts.pages[].orientation`

Which way the text runs on the displayed page.

- `chars_by_angle` (map of string to integer; required): Characters on
  horizontal-mode lines, by baseline angle (`"0"`, `"90"`, `"180"`, `"270"`,
  counterclockwise on the displayed page).
- `confident` (boolean; required): Whether there are enough characters and the
  dominant angle has a large enough share for the measurement to be relied on.
- `dominant` (one of `0`, `90`, `180`, `270` or null; required): The angle most
  characters run at, or `None` without horizontal text.

## `facts.pages[].printed_number`

The page number printed on a page, or its page label.

- `source` (one of `page_label`, `text`; required): `page_label` from the PDF's
  page labels, or `text` from a line near the top or bottom of the page.
- `style` (one of `arabic`, `roman`, `label`; required): `arabic` or `roman`
  numerals, or `label` for any other page label.
- `text` (string; required): The number or label as printed.
- `value` (integer or null; required): The number's value, or `None` for a label
  that is not a number.

## `facts.pages[].text`

How much text a page's text layer holds, and whether it is readable.

- `chars` (integer; required): Characters other than whitespace.
- `control_chars` (integer; required): Control characters among them.
- `private_use_chars` (integer; required): Private-use characters among them.
- `quality` (one of `none`, `good`, `garbled`; required): `none` without
  characters; `garbled` when control, private-use, unassigned and replacement
  characters reach the garbled share; `good` otherwise.
- `replacement_chars` (integer; required): Replacement characters (U+FFFD) among
  them, for glyphs with no known character.
- `unassigned_chars` (integer; required): Characters Unicode does not assign,
  among them.

## `originals[].answer.regions[]`

An area of one page the model labels, with its box as page fractions.

- `bbox` (object
  ([`originals[].answer.regions[].bbox`](#originalsanswerregionsbbox));
  required): The area on the displayed page.
- `label` (string; required): The label of the area's content.
- `note` (string; required): Why the area is worth marking; may be empty.
- `page_index` (integer; required): The page (0-based).

## `profile.writing_direction.ranges[]`

Consecutive pages written in one direction.

- `direction` (one of `ltr`, `rtl`, `ttb`; required): The writing direction on
  these pages.
- `first_page_index` (integer; required): The first page of the range (0-based).
- `last_page_index` (integer; required): The last page of the range, inclusive.

## `verification.verdict.problems[]`

A problem the verifier found in the survey.

- `category` (one of `labels`, `languages`, `writing_direction`, `rotation`,
  `page_numbering`, `artifacts`, `regions`, `continuation`, `start_markers`,
  `other`; required): What part of the survey the problem is about.
- `description` (string; required): What is wrong and where, quoting the text
  concerned, so that a person can find it.
- `page_index` (integer or null; required): The page the problem is about
  (0-based); null when it is about the whole PDF or several pages.

## `originals[].answer.regions[].bbox`

A box on the displayed page, in fractions of its size from the top left.

- `x0` (number; required): The left edge, from 0 (the page's left) to 1 (its
  right).
- `x1` (number; required): The right edge.
- `y0` (number; required): The top edge, from 0 (the page's top) to 1 (its
  bottom).
- `y1` (number; required): The bottom edge.
