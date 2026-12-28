---
title: document.json
description: Every field of document.json.
sidebar:
  order: 8
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

The contents of `document.json`: the whole PDF as one document.

## `document.json`

The contents of `document.json`: the whole PDF as one document.

- `assembly` (object ([`assembly`](#assembly)); required): How the document was
  assembled.
- `containers` (list of objects ([`containers[]`](#containers)); required): The
  document's bordered or shaded boxes, in order of their first page.
- `decisions` (list of objects ([`decisions[]`](#decisions)); required): The
  decisions on breaks whose two judgments differ, in break order.
- `furniture` (list of objects ([`furniture[]`](#furniture)); required): The
  page furniture, such as running headers, footers and page numbers, in reading
  order, outside the reading flow; empty with
  `advanced.assembly.keep_page_furniture`, which places it in `units`.
- `issues` (list of objects ([`issues[]`](#issues)); required): Assembly's
  review issues, then translation's.
- `left_out` (list of objects ([`left_out[]`](#left_out)); required): The pieces
  of page content left out as repeats, in page order.
- `markers` (list of objects ([`markers[]`](#markers)); required): The
  continuation markers, in page order.
- `outline` (object ([`outline`](#outline)); required): The document's headings
  as a tree.
- `page_count` (integer; required): The PDF's number of pages.
- `pdf_sha256` (string; required): The PDF's SHA-256 hex digest.
- `pydelity_version` (string; required): The pydelity version that wrote the
  file.
- `schema_version` (string; required): The version of this file's schema,
  `"MAJOR.MINOR"`.
- `translation` (object ([`translation`](#translation)) or null; required): How
  the translations were made; `None` when the document holds none.
- `units` (list of objects ([`furniture[]`](#furniture)); required): The reading
  flow: the document's units in reading order.
- `unresolved_figures` (list of objects
  ([`unresolved_figures[]`](#unresolved_figures)); required): Picture links
  without a surviving cell, in page reading order.

## `assembly`

How `document.json` was assembled.

- `answers` (list of objects ([`assembly.answers[]`](#assemblyanswers));
  required): The model answers the document was built from, in the order they
  were planned; empty when no model answer was needed.
- `assembled_at` (date and time (ISO 8601); required): When `document.json` was
  assembled (UTC).
- `fingerprint` (string; required): `sha256:` fingerprint of `inputs`; a
  matching file is reused.
- `inputs` (object ([`assembly.inputs`](#assemblyinputs)); required): What
  `document.json` depends on.
- `verified` (boolean; required): Whether assembly's verifier was on and
  reviewed every model answer used.

## `containers[]`

A bordered or shaded box in the document, which can span pages.

- `container` (string or null; required): The direct parent shared by all
  pieces, if established.
- `fill` (string or null; required): The color printed behind its first page
  container as `#rrggbb`, or `None` when it is the page's background.
- `id` (string; required): The container's ID: `c-` and the ID of its first page
  container, such as `c-p0003-c01`.
- `label` (string; required): The label of its first page container.
- `pages` (list of integers; required): The pages it is on (0-based), in order.
- `pieces` (list of objects ([`containers[].pieces[]`](#containerspieces));
  required): Its page containers, in page order.

## `decisions[]`

A decision on a break whose judgments differ, used in place of its verdict.

- `checks` (list of objects ([`decisions[].checks[]`](#decisionschecks));
  required): The result of each page-break check on the decision, in the order
  the checks run.
- `earlier_page_index` (integer; required): The page before the break (0-based).
- `file` (string; required): The answer file that holds the decision, relative
  to the output folder.
- `verdict` (object ([`decisions[].verdict`](#decisionsverdict)); required): The
  decision, with its reason.

## `furniture[]`

One unit of the document: an item, or items joined across pages.

- `caption_of` (list of strings or null; required): For a caption, the IDs of
  the units that hold the items it captions, each once. A split target lists all
  its units in reading order. Each piece's local targets come first, followed by
  the tables and figures linked across page breaks. `None` for other units and
  when no unit holds any of those items.
- `container` (string or null; required): The direct container shared by all
  pieces, if established.
- `entries` (list of objects ([`furniture[].entries[]`](#furnitureentries)) or
  null; required): A list's entries in reading order; `None` for other kinds.
- `field` (object ([`furniture[].field`](#furniturefield)) or null; required): A
  field's content; `None` for other kinds.
- `figure` (object ([`furniture[].figure`](#furniturefigure)) or null;
  required): A figure's content; `None` for other kinds.
- `id` (string; required): The unit's ID: `u-` and the ID of its earliest item,
  such as `u-p0003-007`.
- `joined` (boolean; required): Whether the unit joins items from more than one
  page.
- `kind` (one of `code`, `field`, `figure`, `formula`, `list`, `table`, `text`;
  required): What kind of content the unit holds. A unit made from one item has
  that item's kind, and a unit built from a chain's answer has the kind the
  answer gives it.
- `label` (string; required): The label of its earliest item of the unit's kind,
  or of its earliest item when none has that kind.
- `latex` (string or null; required): A formula in LaTeX; `None` for other
  kinds.
- `pages` (list of integers; required): The pages it was made from (0-based), in
  order.
- `pieces` (list of objects ([`furniture[].pieces[]`](#furniturepieces));
  required): The page items it was made from, in reading order.
- `role` (one of `artifact`, `aside`, `body`, `caption`, `footnote`, `heading`,
  `navigation`; required): The role of its earliest item of the unit's kind, or
  of its earliest item when none has that kind. A table joined across pages
  whose first piece is a heading has its table's role.
- `section_path` (list of strings; required): The IDs of the outline headings it
  sits under, outermost first; empty when it sits under none.
- `section_path_text` (list of strings; required): The printed text of each
  heading in `section_path`, in the same order. A heading with no text gives its
  label, and an ID that names no unit gives an empty string.
- `table` (object ([`furniture[].table`](#furnituretable)) or null; required): A
  table's content; `None` for other kinds.
- `text` (object ([`furniture[].text`](#furnituretext)) or null; required): The
  text of a text, code or formula unit; `None` for other kinds.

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

## `left_out[]`

A piece of page content left out because a page-break verdict names a repeat.

- `cell` (integer or null; required): For a cell, its position in its row, from
  0; `None` otherwise.
- `decided` (boolean; required): Whether a decision named it, rather than the
  break's kept verdict.
- `earlier_page_index` (integer; required): The page before the break whose
  verdict names it (0-based).
- `item` (string; required): The ID of the item it is, or is part of.
- `page_index` (integer; required): The page it is on (0-based).
- `reason` (one of `repeated_item`, `repeated_header_row`, `repeat_cell`;
  required): Why it is left out.
- `row` (integer or null; required): For a table row or a cell, the row's
  position in its table, from 0; `None` otherwise.

## `markers[]`

Words or symbols on a page that say content continues from the page before.

- `cell` (integer or null; required): When a table cell carries the marker, the
  cell's position in its row, from 0; `None` otherwise.
- `earlier_page_index` (integer; required): The page before the break the marker
  is about (0-based).
- `item` (string; required): The ID of the item that carries the marker.
- `page_index` (integer; required): The page the marker is on (0-based).
- `row` (integer or null; required): When a table cell carries the marker, the
  row's position in its table, from 0; `None` otherwise.
- `text` (string; required): The marker, as printed.
- `unit` (string or null; required): The ID of the unit holding the marker. For
  a split item, the marker's cell identifies that unit. `None` when no single
  unit can be identified.

## `outline`

The document's headings as a tree.

- `left_out` (list of objects ([`outline.left_out[]`](#outlineleft_out));
  required): The heading units left out of the outline, each with why.
- `nodes` (list of objects ([`outline.nodes[]`](#outlinenodes)); required): The
  heading units in the outline, in reading order, each with its parent.
- `unmatched` (list of objects ([`outline.unmatched[]`](#outlineunmatched));
  required): The contents-page units, entries and rows and the bookmarks that
  match no heading in the outline, each with why.

## `translation`

How the document's translations were made.

- `answers` (list of objects ([`assembly.answers[]`](#assemblyanswers));
  required): The model answers the translations and their plain versions were
  taken from, including answers for retained wording. Translation batches come
  first, each in the order of its first text. Local copies need no answer.
- `fingerprint` (string or null; required): `sha256:` fingerprint of `inputs`;
  `None` while the translations are held from an earlier run.
- `inputs` (object ([`translation.inputs`](#translationinputs)); required): The
  inputs that produced the translations, including held translations.
- `language` (string; required): The language of the translations, as a BCP-47
  tag.
- `translated_at` (date and time (ISO 8601); required): When the translations
  were made (UTC).
- `verified` (boolean; required): Whether translation's verifier was on and
  reviewed every model answer used.

## `unresolved_figures[]`

A picture whose original cell has no proven destination after assembly.

- `figure` (string; required): The ID of the independent picture unit.
- `source` (object ([`unresolved_figures[].source`](#unresolved_figuressource));
  required): The original page cell, even when its text was left out as a
  repeat.

## `assembly.answers[]`

A model answer that an output file was built from.

- `checks` (list of (objects
  ([`assembly.answers[].checks[]`](#assemblyanswerschecks)) or object
  ([`decisions[].checks[]`](#decisionschecks)) or object
  ([`assembly.answers[].checks[]` (SchemaCheckResult)](#assemblyanswerschecks-schemacheckresult))
  or object
  ([`assembly.answers[].checks[]` (TranslationCheckResult)](#assemblyanswerschecks-translationcheckresult))
  or object
  ([`assembly.answers[].checks[]` (ProjectionCheckResult)](#assemblyanswerschecks-projectioncheckresult)));
  required): The result of each check on the answer used, the verifier's
  correction when it is used, in the order the checks run. A decision is checked
  with page-break verification's checks, a batch of translations with
  translation's, a domain schema's answer with the domain schema's, and a
  window's answer with projection's.
- `file` (string; required): The answer file, relative to the output folder,
  such as `assembly/chain-3f2a9c41d07b8e65.json`,
  `translation/translation-5b07e1c93a2d4f68.json`,
  `schema/proposal-9c2e47b1a0d3f856.json` or
  `projection/window-7d1e0a5c93b2f486.json`.
- `kind` (one of `chain`, `decision`, `outline`, `plain`, `translation`,
  `proposal`, `mapping`, `window`; required): What the answer is about.
- `page_index` (integer or null; required): The first page the answer is about
  (0-based): a chain's first page or the page before a decision's break, or
  `None` when no single page applies.
- `target` (string or null; required): What the answer is about besides its
  page: a chain's unit ID, a window's ID, or `None`, as for a batch of plain
  versions.
- `verification` (object
  ([`assembly.answers[].verification`](#assemblyanswersverification)) or object
  ([`assembly.answers[].verification` (VerifierOutcome)](#assemblyanswersverification-verifieroutcome))
  or null; required): What the step's verifier made of the answer, or `None`
  when no verifier reviewed it.

## `assembly.inputs`

What `document.json` depends on, which its fingerprint covers.

- `bookmarks` (list of objects
  ([`assembly.inputs.bookmarks[]`](#assemblyinputsbookmarks)) or null;
  required): The PDF's bookmarks, from the survey's facts; `None` when they
  could not be read.
- `files` (map of string to string; required): Each page file and verdict file
  assembly read, by its path relative to the output folder, such as
  `pages/0003.json`, with the `sha256:` digest of its bytes.
- `instructions` (string or null; required): The user's assembly instructions,
  if any.
- `keep_page_furniture` (boolean; required): Whether page furniture is placed in
  the reading flow.
- `model` (string; required): The assembly model, as `<provider>:<model-id>`.
- `pdf_sha256` (string; required): The PDF's SHA-256 hex digest.
- `plain_text` (boolean; required): Whether texts get plain versions.
- `profile` (object ([`assembly.inputs.profile`](#assemblyinputsprofile));
  required): The survey's profile of the PDF.
- `prompt_version` (integer; required): The version of assembly's prompts.
- `rendering` (object ([`assembly.inputs.rendering`](#assemblyinputsrendering));
  required): How the page images were made.
- `settings` (object ([`assembly.inputs.settings`](#assemblyinputssettings));
  required): The assembly settings used.
- `styles` (boolean; required): Whether the page files hold styles and fills and
  the plain-version requests ask for styles, from the `styles` setting.

## `containers[].pieces[]`

One page's part of a document container.

- `bbox_valid` (boolean; required): Whether the box identifies a real extent on
  the displayed page.
- `bbox` (list of numbers; required): The container's `[x0, y0, x1, y1]` in
  points on the displayed page.
- `container` (string; required): The container's ID in the page file, such as
  `p0003-c01`.
- `fill` (string or null; required): The background recorded on this page when
  styles are enabled.
- `page_index` (integer; required): The page (0-based).
- `parent` (string or null; required): The enclosing box's ID on this page, when
  identified.
- `status` (one of `root`, `linked`, `broken`; required): The status of this
  page's parent link.

## `decisions[].checks[]`

The result of one check on a verdict for the break.

- `attempts` (integer; required): How many verdicts were checked: 1 plus the
  retries used.
- `failures` (list of objects
  ([`decisions[].checks[].failures[]`](#decisionschecksfailures)); required):
  The problems the check found in the verdict. A review issue made from a
  failure on the kept verdict names its item by ID in `item_id`.
- `name` (one of `ids`, `continues`, `duplicates`, `joins`, `caption_links`,
  `furniture`, `header_rows`, `repeats`, `markers`; required): The check.
- `passed` (boolean; required): Whether the verdict passed: `failures` is empty.

## `decisions[].verdict`

A verdict on one break: whether content continues across it, and how.

- `caption_links` (list of objects
  ([`decisions[].verdict.caption_links[]`](#decisionsverdictcaption_links));
  required): Each caption on one page that names a table or figure on the other
  page. A link joins no text and does not count toward `continues`. Empty when
  there is none.
- `containers` (list of objects
  ([`decisions[].verdict.containers[]`](#decisionsverdictcontainers));
  required): Each bordered or shaded box that continues across the break, also
  when the content inside it starts a new unit on the later page; empty when
  none does.
- `continues` (boolean; required): Whether any content carries on from the
  earlier page to the later page.
- `mismatched_boxes` (list of objects
  ([`decisions[].verdict.mismatched_boxes[]`](#decisionsverdictmismatched_boxes));
  required): Each box or table that carries on across the break as a table item
  on one page and a container on the other, named by the table's item ID on its
  page and the container's ID on the other. No piece joins such a box's content.
  Empty when there is none.
- `pieces` (list of objects
  ([`decisions[].verdict.pieces[]`](#decisionsverdictpieces)); required): Each
  piece of content that carries on across the break; empty when nothing
  continues.
- `reason` (string; required): Why, in a sentence or two, quoting the text that
  decides it.

## `furniture[].entries[]`

One entry of a list unit.

- `id` (string; required): The entry's ID: its unit's ID and its position from
  1, such as `u-p0003-007.2`.
- `level` (integer; required): How deeply the entry is nested: 0 for the top
  level. In a list joined across pages, it is its first source's level on its
  page, moved by the depth changes the page-break verdicts give, so that the
  list keeps its depth across the breaks.
- `marker` (string or null; required): The entry's bullet or number as printed,
  from its first source, or `None`.
- `sources` (list of objects
  ([`unresolved_figures[].source`](#unresolved_figuressource)); required): The
  page entries or text items its text was copied from, in order.
- `text` (object ([`furniture[].text`](#furnituretext)); required): The entry's
  text.

## `furniture[].field`

A form field's content.

- `checked` (boolean or null; required): Whether a checkbox or radio button is
  marked; `None` for other fields.
- `field_type` (one of `text`, `checkbox`, `radio`, `choice`, `signature`;
  required): The field's type.
- `fillable_name` (string or null; required): The name of the PDF's fillable
  form field this is, or `None`.
- `options` (list of objects ([`furniture[].text`](#furnituretext)); required):
  The choices of a choice field; empty for other fields.
- `prompt` (object ([`furniture[].text`](#furnituretext)) or null; required):
  The field's printed label or question, or `None`.
- `value` (object ([`furniture[].text`](#furnituretext)) or null; required): The
  value filled in or written on the field, or `None` when it is empty.

## `furniture[].figure`

A figure's content.

- `crop` (string or null; required): The figure's image, cut from the page: its
  path relative to the output folder, such as `figures/p0003-004.png`.
- `description` (object ([`furniture[].text`](#furnituretext)); required): What
  the figure shows, in the page file's `description_language`. It can differ
  from the language of the text inside the figure.
- `text` (object ([`furniture[].text`](#furnituretext)) or null; required): Any
  text inside the figure, in the item's `language`, or `None`.

## `furniture[].pieces[]`

One page item a unit was made from.

- `bbox_valid` (boolean; required): Whether the box identifies a real extent on
  the displayed page.
- `bbox` (list of numbers; required): The item's `[x0, y0, x1, y1]` in points on
  the displayed page.
- `container` (string or null; required): The ID of the page container the item
  sits inside, or `None`.
- `entries` (list of strings or null; required): For a list item, the IDs of its
  entries the unit holds; `None` for other kinds.
- `item` (string; required): The item's ID in the page file.
- `page_index` (integer; required): The page (0-based).
- `status` (one of `root`, `linked`, `broken`; required): The status of the
  item's link to its enclosing box on this page.

## `furniture[].table`

A table unit's content: rows of cells, with spans as in HTML.

- `header_rows` (integer; required): How many rows at the top are header rows.
- `readings` (list of objects
  ([`furniture[].table.readings[]`](#furnituretablereadings)); required):
- `rows` (list of list of objects
  ([`furniture[].table.rows[][]`](#furnituretablerows)); required): The rows
  from top to bottom, each with its cells in reading order.

## `furniture[].text`

A string of the document's words, with its plain version and translation.

- `language` (string or null; required): The BCP-47 tag of the text's language,
  from the item it was copied from; `None` when page extraction gave none.
- `plain` (string or null; required): The text without the marks and notation
  that annotate it; `None` when no plain version is held.
- `plain_styles` (list of objects
  ([`furniture[].text.plain_styles[]`](#furnituretextplain_styles)); required):
  The runs of `plain`; empty when it is `None` or has no style.
- `source_languages` (list of (string or null); required): The BCP-47 tag of
  each source that contributed nonblank text, in order, including repeated tags
  and `None` for each unknown language.
- `styles` (list of objects
  ([`furniture[].text.plain_styles[]`](#furnituretextplain_styles)); required):
  The runs of `text`; empty when it has no style.
- `text` (string; required): The text as printed.
- `translation` (string or null; required): The text translated into
  `translation.language`; `None` when no translation is held.
- `translation_plain` (string or null; required): The translation's plain
  version; `None` when none is held.
- `translation_plain_styles` (list of objects
  ([`furniture[].text.plain_styles[]`](#furnituretextplain_styles)); required):
  The runs of `translation_plain`; empty when it is `None` or has no style.
- `translation_styles` (list of objects
  ([`furniture[].text.plain_styles[]`](#furnituretextplain_styles)); required):
  The runs of `translation`; empty when it is `None` or has no style.

## `outline.left_out[]`

A heading left out of the outline.

- `reason` (string; required): Why it is left out, such as that it titles a box
  or a table.
- `unit` (string; required): The heading unit's ID.

## `outline.nodes[]`

A heading in the outline.

- `parent` (string or null; required): The ID of the heading unit it sits under,
  or null at the top level.
- `unit` (string; required): The heading unit's ID.

## `outline.unmatched[]`

A contents-page entry or bookmark that matches no heading in the outline.

- `reason` (string; required): Why it matches none.
- `ref` (string; required): A contents-page unit's ID, an entry's ID, a row as
  &lt;unit id&gt;/r&lt;row&gt;, or a bookmark as bookmark-&lt;n&gt;, numbered
  from 0.

## `translation.inputs`

What the translations depend on, which their fingerprint covers.

- `assembly_fingerprint` (string; required): The fingerprint of the assembly the
  translations were made for.
- `instructions` (string or null; required): The user's translation
  instructions, if any.
- `model` (string; required): The translation model, as `<provider>:<model-id>`.
- `plain_text` (boolean; required): Whether translations get plain versions.
- `prompt_version` (integer; required): The version of translation's prompts.
- `settings` (object
  ([`translation.inputs.settings`](#translationinputssettings)); required): The
  translation settings used.
- `styles` (boolean; required): Whether the translation requests sent the texts'
  styles and asked for the translations' styles, from the `styles` setting.
- `translate_to` (string; required): The language translated into, as a BCP-47
  tag.

## `unresolved_figures[].source`

The page content a list entry or table cell was copied from.

- `cell` (integer or null; required): For a table cell, its position in its row,
  from 0; `None` otherwise.
- `entry` (string or null; required): For a list entry, its ID in the page file,
  such as `p0003-007.2`; `None` otherwise.
- `item` (string; required): The item's ID in the page file.
- `page_index` (integer; required): The page (0-based).
- `row` (integer or null; required): For a table cell, the row's position in its
  table, from 0; `None` otherwise.

## `assembly.answers[].checks[]`

The result of one of assembly's checks on a model answer.

- `attempts` (integer; required): How many answers were checked: 1 plus the
  retries used.
- `failures` (list of objects
  ([`decisions[].checks[].failures[]`](#decisionschecksfailures)); required):
  The problems the check found in the answer.
- `name` (one of `references`, `kinds`, `coverage`, `verdict_joins`, `tree`,
  `order`, `headings`, `navigation`, `plain_versions`; required): The check.
- `passed` (boolean; required): Whether the answer passed: `failures` is empty.

## `assembly.answers[].checks[]` (SchemaCheckResult)

The result of one of the domain schema's checks on a model answer.

- `attempts` (integer; required): How many answers were checked: 1 plus the
  retries used.
- `failures` (list of objects
  ([`decisions[].checks[].failures[]`](#decisionschecksfailures)); required):
  The problems the check found in the answer.
- `name` (one of `keywords`, `keys`, `printed_keys`, `verbatim`, `enums`,
  `other_text`, `sections`, `parts`, `paths`, `reach`; required): The check.
- `passed` (boolean; required): Whether the answer passed: `failures` is empty.

## `assembly.answers[].checks[]` (TranslationCheckResult)

The result of one of translation's checks on a model answer.

- `attempts` (integer; required): How many answers were checked: 1 plus the
  retries used.
- `failures` (list of objects
  ([`decisions[].checks[].failures[]`](#decisionschecksfailures)); required):
  The problems the check found in the answer.
- `name` (one of `translations`, `plain_versions`; required): The check.
- `passed` (boolean; required): Whether the answer passed: `failures` is empty.

## `assembly.answers[].checks[]` (ProjectionCheckResult)

The result of one of projection's checks on a model answer.

- `attempts` (integer; required): How many answers were checked: 1 plus the
  retries used.
- `failures` (list of objects
  ([`decisions[].checks[].failures[]`](#decisionschecksfailures)); required):
  The problems the check found in the answer.
- `name` (one of `shape`, `places`, `citations`, `verbatim`; required): The
  check.
- `passed` (boolean; required): Whether the answer passed: `failures` is empty.

## `assembly.answers[].verification`

A failed window review whose correction could not be decoded safely.

- `attempts` (integer; required): How many verdicts the verifier gave: 1 plus
  the retries its correction used.
- `correction_applied` (boolean; required): Whether the verifier's correction is
  used in place of the answer.
- `correction_failures` (list of (objects
  ([`assembly.answers[].checks[]`](#assemblyanswerschecks)) or object
  ([`decisions[].checks[]`](#decisionschecks)) or object
  ([`assembly.answers[].checks[]` (SchemaCheckResult)](#assemblyanswerschecks-schemacheckresult))
  or object
  ([`assembly.answers[].checks[]` (TranslationCheckResult)](#assemblyanswerschecks-translationcheckresult))
  or object
  ([`assembly.answers[].checks[]` (ProjectionCheckResult)](#assemblyanswerschecks-projectioncheckresult)));
  required): The checks a correction that is not used still failed; empty when
  it is used or there is none.
- `passed` (boolean; required): Whether the verifier passed the answer.
- `problems` (list of objects
  ([`assembly.answers[].verification.problems[]`](#assemblyanswersverificationproblems));
  required): The problems the verifier found. A partial batch lists only
  problems relevant to the texts in use. The answer file keeps the full verdict.
- `rejected_correction` (object
  ([`assembly.answers[].verification.rejected_correction`](#assemblyanswersverificationrejected_correction));
  required): The reason and location of the first error in the proposed
  correction.

## `assembly.answers[].verification` (VerifierOutcome)

What the verifier made of a model answer that an output file was built from.

- `attempts` (integer; required): How many verdicts the verifier gave: 1 plus
  the retries its correction used.
- `correction_applied` (boolean; required): Whether the verifier's correction is
  used in place of the answer.
- `correction_failures` (list of (objects
  ([`assembly.answers[].checks[]`](#assemblyanswerschecks)) or object
  ([`decisions[].checks[]`](#decisionschecks)) or object
  ([`assembly.answers[].checks[]` (SchemaCheckResult)](#assemblyanswerschecks-schemacheckresult))
  or object
  ([`assembly.answers[].checks[]` (TranslationCheckResult)](#assemblyanswerschecks-translationcheckresult))
  or object
  ([`assembly.answers[].checks[]` (ProjectionCheckResult)](#assemblyanswerschecks-projectioncheckresult)));
  required): The checks a correction that is not used still failed; empty when
  it is used or there is none.
- `passed` (boolean; required): Whether the verifier passed the answer.
- `problems` (list of objects
  ([`assembly.answers[].verification.problems[]`](#assemblyanswersverificationproblems));
  required): The problems the verifier found. A partial batch lists only
  problems relevant to the texts in use. The answer file keeps the full verdict.

## `assembly.inputs.bookmarks[]`

One entry of the PDF's bookmarks (outline).

- `level` (integer; required): Nesting level, 1 for top-level bookmarks.
- `page_index` (integer or null; required): The page the bookmark points to, or
  `None` when it points nowhere.
- `title` (string; required): The bookmark's title.

## `assembly.inputs.profile`

What later steps depend on: how the PDF's pages are laid out.

- `continuation_notes` (list of strings; required): How content continues from
  one page to the next.
- `labels` (list of objects
  ([`assembly.inputs.profile.labels[]`](#assemblyinputsprofilelabels));
  required): The labels for this PDF's content; always includes `other`.
- `languages` (list of strings; required): BCP-47 tags in standard form: the
  user's languages, then the model's.
- `page_numbering` (list of objects
  ([`assembly.inputs.profile.page_numbering[]`](#assemblyinputsprofilepage_numbering));
  required): How printed page numbers relate to page indexes, by range of pages.
- `rotation` (list of objects
  ([`assembly.inputs.profile.rotation[]`](#assemblyinputsprofilerotation));
  required): The rotation that makes each range of pages upright; other pages
  need none.
- `start_markers` (list of objects
  ([`assembly.inputs.profile.start_markers[]`](#assemblyinputsprofilestart_markers));
  required): Text that marks where a new unit of content starts.
- `writing_direction` (object
  ([`assembly.inputs.profile.writing_direction`](#assemblyinputsprofilewriting_direction));
  required): The writing direction of the pages.

## `assembly.inputs.rendering`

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

## `assembly.inputs.settings`

The assembly settings `document.json` depends on.

- `check_retries` (integer; required): How many times a model could answer again
  after failing the checks.
- `effort` (one of `low`, `medium`, `high`; required): How hard the models
  thought before answering.
- `max_output_tokens` (integer; required): The most tokens one model answer
  could contain, thinking included.

## `decisions[].checks[].failures[]`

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

## `decisions[].verdict.caption_links[]`

A caption on one page of a break that names tables or figures on the other.

- `caption` (string; required): The ID of the caption item, on either page.
- `items` (list of strings; required): The IDs of the tables and figures on the
  other page that the caption names, in reading order.

## `decisions[].verdict.containers[]`

A bordered or shaded box that continues across the break.

- `earlier` (string; required): The box's container ID on the earlier page.
- `later` (string; required): The box's container ID on the later page.

## `decisions[].verdict.mismatched_boxes[]`

A box that is a table on one page of a break and a container on the other.

- `earlier` (string; required): On the earlier page, the table's item ID or the
  box's container ID.
- `later` (string; required): On the later page, the table's item ID or the
  box's container ID.

## `decisions[].verdict.pieces[]`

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
  ([`decisions[].verdict.pieces[].continuing_cells[]`](#decisionsverdictpiecescontinuing_cells))
  or null; required): For `append_rows` and `merge_split_row`, each cell of the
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
  ([`decisions[].verdict.pieces[].markers[]`](#decisionsverdictpiecesmarkers));
  required): Words or symbols on the continued unit on the later page that say
  it continues; empty when there are none.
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

## `furniture[].table.readings[]`

One ordered sequence of ranges, numbered from zero within its table.

- `ordinal` (integer; required):
- `pages` (list of integers; required):
- `pieces` (list of objects
  ([`furniture[].table.readings[].pieces[]`](#furnituretablereadingspieces));
  required):

## `furniture[].table.rows[][]`

One cell of a table unit. A cell covered by another cell's span is left out.

- `col_span` (integer; required): How many columns the cell spans: 1 for one
  column.
- `figures` (list of strings; required): The figure unit IDs in reading order,
  including pictures on repeated labels that a break links to this cell.
- `fill` (string or null; required): The color printed behind its first source
  cell as `#rrggbb`, or `None` when it is the page's background or its first
  source is not a table cell.
- `row_span` (integer; required): How many rows the cell spans: 1 for one row.
- `sources` (list of objects
  ([`unresolved_figures[].source`](#unresolved_figuressource)); required): The
  page cells its text was copied from, in order.
- `text` (object ([`furniture[].text`](#furnituretext)) or null; required): The
  cell's text; `None` when the cell is empty.

## `furniture[].text.plain_styles[]`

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

## `translation.inputs.settings`

The translation settings the translations depend on.

- `check_retries` (integer; required): How many times a model could answer again
  after failing the checks.
- `effort` (one of `low`, `medium`, `high`; required): How hard the models
  thought before answering.
- `max_output_tokens` (integer; required): The most tokens one model answer
  could contain, thinking included.

## `assembly.answers[].verification.problems[]`

A problem the verifier found in a model answer.

- `description` (string; required): What is wrong and where, so that a person
  can find it.
- `ref` (string or null; required): What the problem is about, as the request
  names it: an item, list entry, row, cell, unit, box or text ID,
  `before_first_heading`, a JSON Pointer into the answer, or a place; null when
  it is about none in particular.

## `assembly.answers[].verification.rejected_correction`

Describe an unreadable correction without retaining its keys or values.

- `location` (string; required):
- `reason` (one of `a field name is repeated`, `a fraction loses precision`,
  `a number exceeds the finite range`, `a number is not finite`,
  `an integer exceeds the supported size`,
  `the correction cannot be saved and read unchanged`; required):

## `assembly.inputs.profile.labels[]`

A name for one kind of content in this PDF, with its role and allowed kinds.

- `description` (string; required): What content gets this label.
- `kinds` (list of one of `code`, `field`, `figure`, `formula`, `list`, `table`,
  `text`; required): The kinds of item this label may be given to; at least one.
- `name` (string; required): The label's name, unique in the PDF regardless of
  case.
- `role` (one of `artifact`, `aside`, `body`, `caption`, `footnote`, `heading`,
  `navigation`; required): The role content with this label plays.

## `assembly.inputs.profile.page_numbering[]`

Consecutive pages whose printed numbers follow one style and offset.

- `first_page_index` (integer; required): The first page of the range (0-based).
- `last_page_index` (integer; required): The last page of the range, inclusive.
- `offset` (integer or null; required): The printed number minus the page index,
  or `None` when the pages print no numbers that follow the page index.
- `style` (one of `arabic`, `roman`, `other`, `none`; required): How the numbers
  are written.

## `assembly.inputs.profile.rotation[]`

Consecutive pages whose content needs the same rotation to be upright.

- `degrees` (one of `0`, `90`, `180`, `270`; required): The clockwise rotation
  that makes the displayed page's content upright.
- `first_page_index` (integer; required): The first page of the range (0-based).
- `last_page_index` (integer; required): The last page of the range, inclusive.

## `assembly.inputs.profile.start_markers[]`

Text that marks where a new unit of content starts.

- `description` (string; required): What starts where the text appears.
- `text` (string; required): The text, as printed.

## `assembly.inputs.profile.writing_direction`

The writing direction of the PDF's pages.

- `default` (one of `ltr`, `rtl`, `ttb`; required): The direction of every page
  no range covers.
- `ranges` (list of objects
  ([`assembly.inputs.profile.writing_direction.ranges[]`](#assemblyinputsprofilewriting_directionranges));
  required): Ranges of pages whose direction differs from `default`.

## `decisions[].verdict.pieces[].continuing_cells[]`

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

## `decisions[].verdict.pieces[].markers[]`

Words or symbols on the continued unit that say it continues.

- `cell` (integer or null; required): When a table cell carries the marker, the
  cell's position in its row, from 0; null otherwise.
- `item` (string; required): The ID of the item on the later page that carries
  the marker.
- `row` (integer or null; required): When a table cell carries the marker, the
  row's position among the table's rows, from 0; null otherwise.
- `text` (string; required): The marker, as printed.

## `furniture[].table.readings[].pieces[]`

A page source and the retained range in an assembled cell.

- `cell` (integer; required):
- `end` (integer; required):
- `row` (integer; required):
- `separator` (string; required):
- `source` (object ([`unresolved_figures[].source`](#unresolved_figuressource));
  required):
- `start` (integer; required):
- `styles` (list of objects
  ([`furniture[].text.plain_styles[]`](#furnituretextplain_styles)); required):
- `text` (string; required):

## `assembly.inputs.profile.writing_direction.ranges[]`

Consecutive pages written in one direction.

- `direction` (one of `ltr`, `rtl`, `ttb`; required): The writing direction on
  these pages.
- `first_page_index` (integer; required): The first page of the range (0-based).
- `last_page_index` (integer; required): The last page of the range, inclusive.
