---
title: domain.json
description: Every field of domain.json.
sidebar:
  order: 10
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

The contents of `domain.json`.

`value` is the domain schema filled with the document's content, each required
property no answer gave holding the empty value its schema allows. Each part of
it that does not fit the schema is a `domain_invalid` review issue. Beside it,
`objects` and `strings` give each object's identity and citations and each
verbatim string's citations, by JSON Pointer into `value`.

## `domain.json`

The contents of `domain.json`.

- `answers` (list of objects ([`answers[]`](#answers)); required): The answer
  for each window, in window order: its file, checks and the verifier's outcome.
- `domain_schema` (map of string to any JSON value; required): The domain schema
  filled, as `schema_notes.json` holds it.
- `fingerprint` (string; required): `sha256:` fingerprint of `inputs`.
- `inputs` (object ([`inputs`](#inputs)); required): What `domain.json` depends
  on.
- `issues` (list of objects ([`issues[]`](#issues)); required): Projection's
  review issues: each check a kept answer still fails, each problem the verifier
  found whose correction was not kept, each kept answer that cites none of its
  window's units, each field that answers gave different values, each part of
  `value` that fails validation, and each section whose content `value` cites in
  part or not at all.
- `objects` (list of objects ([`objects[]`](#objects)); required): Each object
  in `value`, in pre-order.
- `projected_at` (date and time (ISO 8601); required): When `domain.json` was
  written (UTC).
- `pydelity_version` (string; required): The pydelity version that wrote the
  file.
- `schema_source` (one of `proposed`, `edited`, `user`; required): Where the
  domain schema came from, as `schema_notes.json` gives it.
- `schema_version` (string; required): The version of this file's schema,
  `"MAJOR.MINOR"`.
- `strings` (list of objects ([`strings[]`](#strings)); required): Each verbatim
  string in `value`, in pre-order.
- `translation_language` (string or null; required): The language of the
  translations in `strings`, as a BCP-47 tag; `None` when `document.json` holds
  no translations.
- `value` (any JSON value; required): The domain schema filled with the
  document's content; `None` when no answer fills anything.
- `verified` (boolean; required): Whether the verifier reviewed every window's
  answer.

## `answers[]`

A model answer that an output file was built from.

- `checks` (list of (objects ([`answers[].checks[]`](#answerschecks)) or object
  ([`answers[].checks[]` (BreakCheckResult)](#answerschecks-breakcheckresult))
  or object
  ([`answers[].checks[]` (SchemaCheckResult)](#answerschecks-schemacheckresult))
  or object
  ([`answers[].checks[]` (TranslationCheckResult)](#answerschecks-translationcheckresult))
  or object
  ([`answers[].checks[]` (ProjectionCheckResult)](#answerschecks-projectioncheckresult)));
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
- `verification` (object ([`answers[].verification`](#answersverification)) or
  object
  ([`answers[].verification` (VerifierOutcome)](#answersverification-verifieroutcome))
  or null; required): What the step's verifier made of the answer, or `None`
  when no verifier reviewed it.

## `inputs`

What `domain.json` depends on, which its fingerprint covers.

- `document_sha256` (string; required): `sha256:` and the hex digest of
  `document.json`'s bytes.
- `instructions` (string or null; required): The user's projection instructions,
  including when no window was sent.
- `model` (string; required): The effective projection model in
  provider:model-id form.
- `notes_fingerprint` (string; required): The `fingerprint` of the
  `schema_notes.json` filled.
- `prompt_version` (integer; required): The version of projection's prompts.
- `settings` (object ([`inputs.settings`](#inputssettings)); required): The
  settings used to cut windows and prepare each request.
- `windows` (list of strings; required): The fingerprint of each window's answer
  file, in window order.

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

## `objects[]`

An object in `domain.json`'s `value`, with its identity and citations.

- `citations` (list of objects ([`objects[].citations[]`](#objectscitations));
  required): The places the object's content came from, in reading order: its
  own, those of its verbatim strings, or, when it has none, those of the objects
  inside it.
- `id` (string; required): The key path as compact Unicode JSON with sorted
  keys. The root has ID `[]`. A grade might have ID
  `["grades",{"grade":"Grade 3"}]`.
- `key_path` (list of (string or map of string to any JSON value or list of (map
  of string to any JSON value or integer)); required): Literal property names
  and one segment per array item from the root.

  An item's base holds its normalized key fields, its earliest identifying or
  own place as `{"$place": place}`, or its zero-based final index as
  `{"$index": index}`. Repeated bases include a one-based `$n` in final order.
  If that would overwrite a field or match another base, each occurrence uses
  `[base, ordinal]` as one segment instead.

- `pointer` (string; required): The JSON Pointer of the object in `value`, `""`
  for the root.
- `schema_path` (string or null; required): The JSON Pointer of the object's
  domain schema node, after following `$ref`, such as `""` for the root, or
  `None` when no object node of the schema describes it.

## `strings[]`

A verbatim string in `domain.json`'s `value`, with its citations and styles.

- `citations` (list of objects ([`objects[].citations[]`](#objectscitations));
  required): The places whose printed text the string copies, in reading order.
- `fill` (string or null; required): The innermost common cell's fill, or the
  common box's fill as `#rrggbb` when its cited pieces agree. Absent or
  ambiguous fills are null.
- `plain` (string or null; required): The plain version of the copied text, as
  `document.json` holds it, when the string copies a whole text; else `None`.
- `plain_styles` (list of objects
  ([`strings[].plain_styles[]`](#stringsplain_styles)); required): The runs of
  `plain`, as `document.json` holds them; empty when `plain` is `None` or has no
  style.
- `pointer` (string; required): The JSON Pointer of the string in `value`.
- `styles` (list of objects
  ([`strings[].plain_styles[]`](#stringsplain_styles)); required): The string's
  runs. A copy takes them from its place's texts, and a quote from the printed
  characters it matches. Empty when it has no style or a quote matches none.
- `translation` (string or null; required): The translation of the copied text,
  as `document.json` holds it, when the string copies a whole text; else `None`.
- `translation_plain` (string or null; required): The plain version of that
  translation, as `document.json` holds it, when the string copies a whole text;
  else `None`.
- `translation_plain_styles` (list of objects
  ([`strings[].plain_styles[]`](#stringsplain_styles)); required): The runs of
  `translation_plain`, as `document.json` holds them; empty when it is `None` or
  has no style.
- `translation_styles` (list of objects
  ([`strings[].plain_styles[]`](#stringsplain_styles)); required): The runs of
  `translation`, as `document.json` holds them; empty when it is `None` or has
  no style.
- `whole` (boolean; required): Whether the string copies the whole printed text
  of one place.

## `answers[].checks[]`

The result of one of assembly's checks on a model answer.

- `attempts` (integer; required): How many answers were checked: 1 plus the
  retries used.
- `failures` (list of objects
  ([`answers[].checks[].failures[]`](#answerschecksfailures)); required): The
  problems the check found in the answer.
- `name` (one of `references`, `kinds`, `coverage`, `verdict_joins`, `tree`,
  `order`, `headings`, `navigation`, `plain_versions`; required): The check.
- `passed` (boolean; required): Whether the answer passed: `failures` is empty.

## `answers[].checks[]` (BreakCheckResult)

The result of one check on a verdict for the break.

- `attempts` (integer; required): How many verdicts were checked: 1 plus the
  retries used.
- `failures` (list of objects
  ([`answers[].checks[].failures[]`](#answerschecksfailures)); required): The
  problems the check found in the verdict. A review issue made from a failure on
  the kept verdict names its item by ID in `item_id`.
- `name` (one of `ids`, `continues`, `duplicates`, `joins`, `caption_links`,
  `furniture`, `header_rows`, `repeats`, `markers`; required): The check.
- `passed` (boolean; required): Whether the verdict passed: `failures` is empty.

## `answers[].checks[]` (SchemaCheckResult)

The result of one of the domain schema's checks on a model answer.

- `attempts` (integer; required): How many answers were checked: 1 plus the
  retries used.
- `failures` (list of objects
  ([`answers[].checks[].failures[]`](#answerschecksfailures)); required): The
  problems the check found in the answer.
- `name` (one of `keywords`, `keys`, `printed_keys`, `verbatim`, `enums`,
  `other_text`, `sections`, `parts`, `paths`, `reach`; required): The check.
- `passed` (boolean; required): Whether the answer passed: `failures` is empty.

## `answers[].checks[]` (TranslationCheckResult)

The result of one of translation's checks on a model answer.

- `attempts` (integer; required): How many answers were checked: 1 plus the
  retries used.
- `failures` (list of objects
  ([`answers[].checks[].failures[]`](#answerschecksfailures)); required): The
  problems the check found in the answer.
- `name` (one of `translations`, `plain_versions`; required): The check.
- `passed` (boolean; required): Whether the answer passed: `failures` is empty.

## `answers[].checks[]` (ProjectionCheckResult)

The result of one of projection's checks on a model answer.

- `attempts` (integer; required): How many answers were checked: 1 plus the
  retries used.
- `failures` (list of objects
  ([`answers[].checks[].failures[]`](#answerschecksfailures)); required): The
  problems the check found in the answer.
- `name` (one of `shape`, `places`, `citations`, `verbatim`; required): The
  check.
- `passed` (boolean; required): Whether the answer passed: `failures` is empty.

## `answers[].verification`

A failed window review whose correction could not be decoded safely.

- `attempts` (integer; required): How many verdicts the verifier gave: 1 plus
  the retries its correction used.
- `correction_applied` (boolean; required): Whether the verifier's correction is
  used in place of the answer.
- `correction_failures` (list of (objects
  ([`answers[].checks[]`](#answerschecks)) or object
  ([`answers[].checks[]` (BreakCheckResult)](#answerschecks-breakcheckresult))
  or object
  ([`answers[].checks[]` (SchemaCheckResult)](#answerschecks-schemacheckresult))
  or object
  ([`answers[].checks[]` (TranslationCheckResult)](#answerschecks-translationcheckresult))
  or object
  ([`answers[].checks[]` (ProjectionCheckResult)](#answerschecks-projectioncheckresult)));
  required): The checks a correction that is not used still failed; empty when
  it is used or there is none.
- `passed` (boolean; required): Whether the verifier passed the answer.
- `problems` (list of objects
  ([`answers[].verification.problems[]`](#answersverificationproblems));
  required): The problems the verifier found. A partial batch lists only
  problems relevant to the texts in use. The answer file keeps the full verdict.
- `rejected_correction` (object
  ([`answers[].verification.rejected_correction`](#answersverificationrejected_correction));
  required): The reason and location of the first error in the proposed
  correction.

## `answers[].verification` (VerifierOutcome)

What the verifier made of a model answer that an output file was built from.

- `attempts` (integer; required): How many verdicts the verifier gave: 1 plus
  the retries its correction used.
- `correction_applied` (boolean; required): Whether the verifier's correction is
  used in place of the answer.
- `correction_failures` (list of (objects
  ([`answers[].checks[]`](#answerschecks)) or object
  ([`answers[].checks[]` (BreakCheckResult)](#answerschecks-breakcheckresult))
  or object
  ([`answers[].checks[]` (SchemaCheckResult)](#answerschecks-schemacheckresult))
  or object
  ([`answers[].checks[]` (TranslationCheckResult)](#answerschecks-translationcheckresult))
  or object
  ([`answers[].checks[]` (ProjectionCheckResult)](#answerschecks-projectioncheckresult)));
  required): The checks a correction that is not used still failed; empty when
  it is used or there is none.
- `passed` (boolean; required): Whether the verifier passed the answer.
- `problems` (list of objects
  ([`answers[].verification.problems[]`](#answersverificationproblems));
  required): The problems the verifier found. A partial batch lists only
  problems relevant to the texts in use. The answer file keeps the full verdict.

## `inputs.settings`

The projection settings its answers depend on.

- `check_retries` (integer; required): How many times a model could answer again
  after failing the checks.
- `effort` (one of `low`, `medium`, `high`; required): How hard the model
  thought before answering.
- `max_output_tokens` (integer; required): The most tokens one model answer
  could contain, thinking included.

## `objects[].citations[]`

A place in `document.json` that a value came from, with its pages.

- `pages` (list of integers; required): The pages the place is printed on
  (0-based), in order.
- `place` (string; required): The place: a unit's ID, such as `u-p0003-007`, a
  list entry's ID, such as `u-p0003-007.2`, a table row, such as
  `u-p0003-007/r2`, or a table cell, such as `u-p0003-007/r2/c1`. Rows and cells
  count from 0.

## `strings[].plain_styles[]`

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

## `answers[].checks[].failures[]`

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

## `answers[].verification.problems[]`

A problem the verifier found in a model answer.

- `description` (string; required): What is wrong and where, so that a person
  can find it.
- `ref` (string or null; required): What the problem is about, as the request
  names it: an item, list entry, row, cell, unit, box or text ID,
  `before_first_heading`, a JSON Pointer into the answer, or a place; null when
  it is about none in particular.

## `answers[].verification.rejected_correction`

Describe an unreadable correction without retaining its keys or values.

- `location` (string; required):
- `reason` (one of `a field name is repeated`, `a fraction loses precision`,
  `a number exceeds the finite range`, `a number is not finite`,
  `an integer exceeds the supported size`,
  `the correction cannot be saved and read unchanged`; required):
