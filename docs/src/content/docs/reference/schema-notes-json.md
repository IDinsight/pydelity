---
title: schema_notes.json
description: Every field of schema_notes.json.
sidebar:
  order: 9
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

The contents of `schema_notes.json`.

It holds the domain schema in use, and where the document's content goes in it.
A schema node is named by its JSON Pointer, `""` for the root.

A section's heading goes with its section. Other units use their own entry in
`parts` when present. Otherwise each piece uses the nearest mapped box on its
page. A complete path without a mapped box uses the unit's section or
`before_first_heading`. Furniture outside the reading flow can use only an entry
for itself or a box. All pieces must agree on one destination.

## `schema_notes.json`

The contents of `schema_notes.json`.

- `answer` (object ([`answer`](#answer)) or null; required): The answer the
  notes come from: its file, kind, checks and the verifier's outcome. `None`
  when no request was needed, for a schema the user gave or edited and a
  document with no outline sections and no units in its reading flow.
- `before_first_heading` (object
  ([`before_first_heading`](#before_first_heading)) or null; required): Where
  the text before the first heading goes, with a schema node or a reason, as the
  answer used gives it; `None` when the answer gives none.
- `checks` (list of objects ([`checks[]`](#checks)); required): The result of
  each check on the answer used, in the order the checks run. The failures a
  kept answer still has are in `issues`.
- `domain_schema` (map of string to any JSON value; required): The domain schema
  the entries map, as proposed or as read from its file, every annotation kept.
- `fingerprint` (string; required): `sha256:` fingerprint of `inputs`.
- `inputs` (object ([`inputs`](#inputs)) or object
  ([`inputs` (ProposalInputs)](#inputs-proposalinputs)); required): What the
  notes depend on: a proposal's inputs, or a mapping's, which add the schema's
  hash.
- `issues` (list of objects ([`issues[]`](#issues)); required): The domain
  schema's review issues.
- `parts` (list of objects ([`parts[]`](#parts)); required): Each unit or box
  the answer used gives a place of its own, in its order.
- `pydelity_version` (string; required): The pydelity version that wrote the
  file.
- `schema_file` (string; required): Where the domain schema is:
  `schema_proposed.json` for a proposed or edited schema, or the absolute path
  of the file the user gave.
- `schema_source` (one of `proposed`, `edited`, `user`; required): Where the
  domain schema came from: `proposed` by the model, `edited` by the user in
  `schema_proposed.json`, or given by the `user` with the `schema` setting.
- `schema_version` (string; required): The version of this file's schema,
  `"MAJOR.MINOR"`.
- `sections` (list of objects ([`sections[]`](#sections)); required): Each
  section the answer gives, in its order, with the schema node it goes to or the
  reason it is left out.
- `verified` (boolean; required): Whether the verifier reviewed the answer used.

## `answer`

A model answer that an output file was built from.

- `checks` (list of (objects ([`answer.checks[]`](#answerchecks)) or object
  ([`answer.checks[]` (BreakCheckResult)](#answerchecks-breakcheckresult)) or
  object ([`checks[]`](#checks)) or object
  ([`answer.checks[]` (TranslationCheckResult)](#answerchecks-translationcheckresult))
  or object
  ([`answer.checks[]` (ProjectionCheckResult)](#answerchecks-projectioncheckresult)));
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
- `verification` (object ([`answer.verification`](#answerverification)) or
  object
  ([`answer.verification` (VerifierOutcome)](#answerverification-verifieroutcome))
  or null; required): What the step's verifier made of the answer, or `None`
  when no verifier reviewed it.

## `before_first_heading`

Where the text before the document's first heading goes in the domain schema.

- `path` (string or null; required): The JSON Pointer of the schema node that
  the text fills, such as `/properties/cover`, or `""` for the root; null when
  the text is left out.
- `reason` (string or null; required): Why the text is left out of the schema;
  null when it goes to a schema node.

## `checks[]`

The result of one of the domain schema's checks on a model answer.

- `attempts` (integer; required): How many answers were checked: 1 plus the
  retries used.
- `failures` (list of objects ([`checks[].failures[]`](#checksfailures));
  required): The problems the check found in the answer.
- `name` (one of `keywords`, `keys`, `printed_keys`, `verbatim`, `enums`,
  `other_text`, `sections`, `parts`, `paths`, `reach`; required): The check.
- `passed` (boolean; required): Whether the answer passed: `failures` is empty.

## `inputs`

What a mapping of the document to a given domain schema depends on.

- `evidence_sha256` (string; required): `sha256:` and the hex digest of the
  evidence pack, the text sent with the PDF or alone in the text form, made from
  the part of `document.json` the request reads.
- `instructions` (string or null; required): `advanced.schema.instructions`.
- `model` (string; required): The domain schema model, as
  `<provider>:<model-id>`.
- `pdf_sha256` (string or null; required): The SHA-256 hex digest of the PDF the
  request carried, or null for the text form, which carries the document's text
  in place of the PDF.
- `prompt_version` (integer; required): The version of the domain schema's
  prompts.
- `settings` (object ([`inputs.settings`](#inputssettings)); required): The
  domain schema settings the answer depends on.
- `styles` (boolean; required): Whether the evidence pack gave styles and fills
  and the instructions spoke of them, as `document.json` records the `styles`
  setting.
- `schema_sha256` (string; required): `sha256:` and the hex digest of the
  schema's JSON with its keys sorted, no spaces, and characters outside ASCII
  kept.

## `inputs` (ProposalInputs)

What a proposed domain schema depends on, which its fingerprint covers.

- `evidence_sha256` (string; required): `sha256:` and the hex digest of the
  evidence pack, the text sent with the PDF or alone in the text form, made from
  the part of `document.json` the request reads.
- `instructions` (string or null; required): `advanced.schema.instructions`.
- `model` (string; required): The domain schema model, as
  `<provider>:<model-id>`.
- `pdf_sha256` (string or null; required): The SHA-256 hex digest of the PDF the
  request carried, or null for the text form, which carries the document's text
  in place of the PDF.
- `prompt_version` (integer; required): The version of the domain schema's
  prompts.
- `settings` (object ([`inputs.settings`](#inputssettings)); required): The
  domain schema settings the answer depends on.
- `styles` (boolean; required): Whether the evidence pack gave styles and fills
  and the instructions spoke of them, as `document.json` records the `styles`
  setting.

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

## `parts[]`

A unit or box whose content fills a different place from its section.

- `heading_path` (list of strings or null; required): The printed headings of
  the section the unit or box sits in, from the top level of the outline down. A
  unit's is its `section_path_text`. A box's comes from the first unit of the
  reading flow it holds. When that unit is a section's heading, the box sits in
  that section, and the path ends with the heading. It is empty only for a unit
  or box before the first heading, and null for a box that holds no unit of the
  reading flow or an ID that names nothing.
- `id` (string; required): The ID of the unit or box in `document.json`.
- `pages` (list of integers; required): The pages the unit or box is on
  (0-based), in order; empty for an ID that names nothing.
- `path` (string; required): The JSON Pointer of the schema node that the unit's
  or box's content fills, `""` for the root.

## `sections[]`

One section of the document's outline and where it goes in the domain schema.

- `heading_path` (list of strings; required): The printed headings from the top
  level of the outline down to this section, a heading with no text giving its
  label; empty for an ID that is no section of the outline.
- `path` (string or null; required): The JSON Pointer of the schema node that
  the section's content fills, such as `/properties/grades/items`, or `""` for
  the root; `None` when the section is left out.
- `reason` (string or null; required): Why the section is left out of the
  schema; `None` when it goes to a schema node.
- `unit` (string; required): The ID of the section's heading unit in
  `document.json`.

## `answer.checks[]`

The result of one of assembly's checks on a model answer.

- `attempts` (integer; required): How many answers were checked: 1 plus the
  retries used.
- `failures` (list of objects ([`checks[].failures[]`](#checksfailures));
  required): The problems the check found in the answer.
- `name` (one of `references`, `kinds`, `coverage`, `verdict_joins`, `tree`,
  `order`, `headings`, `navigation`, `plain_versions`; required): The check.
- `passed` (boolean; required): Whether the answer passed: `failures` is empty.

## `answer.checks[]` (BreakCheckResult)

The result of one check on a verdict for the break.

- `attempts` (integer; required): How many verdicts were checked: 1 plus the
  retries used.
- `failures` (list of objects ([`checks[].failures[]`](#checksfailures));
  required): The problems the check found in the verdict. A review issue made
  from a failure on the kept verdict names its item by ID in `item_id`.
- `name` (one of `ids`, `continues`, `duplicates`, `joins`, `caption_links`,
  `furniture`, `header_rows`, `repeats`, `markers`; required): The check.
- `passed` (boolean; required): Whether the verdict passed: `failures` is empty.

## `answer.checks[]` (TranslationCheckResult)

The result of one of translation's checks on a model answer.

- `attempts` (integer; required): How many answers were checked: 1 plus the
  retries used.
- `failures` (list of objects ([`checks[].failures[]`](#checksfailures));
  required): The problems the check found in the answer.
- `name` (one of `translations`, `plain_versions`; required): The check.
- `passed` (boolean; required): Whether the answer passed: `failures` is empty.

## `answer.checks[]` (ProjectionCheckResult)

The result of one of projection's checks on a model answer.

- `attempts` (integer; required): How many answers were checked: 1 plus the
  retries used.
- `failures` (list of objects ([`checks[].failures[]`](#checksfailures));
  required): The problems the check found in the answer.
- `name` (one of `shape`, `places`, `citations`, `verbatim`; required): The
  check.
- `passed` (boolean; required): Whether the answer passed: `failures` is empty.

## `answer.verification`

A failed window review whose correction could not be decoded safely.

- `attempts` (integer; required): How many verdicts the verifier gave: 1 plus
  the retries its correction used.
- `correction_applied` (boolean; required): Whether the verifier's correction is
  used in place of the answer.
- `correction_failures` (list of (objects ([`answer.checks[]`](#answerchecks))
  or object
  ([`answer.checks[]` (BreakCheckResult)](#answerchecks-breakcheckresult)) or
  object ([`checks[]`](#checks)) or object
  ([`answer.checks[]` (TranslationCheckResult)](#answerchecks-translationcheckresult))
  or object
  ([`answer.checks[]` (ProjectionCheckResult)](#answerchecks-projectioncheckresult)));
  required): The checks a correction that is not used still failed; empty when
  it is used or there is none.
- `passed` (boolean; required): Whether the verifier passed the answer.
- `problems` (list of objects
  ([`answer.verification.problems[]`](#answerverificationproblems)); required):
  The problems the verifier found. A partial batch lists only problems relevant
  to the texts in use. The answer file keeps the full verdict.
- `rejected_correction` (object
  ([`answer.verification.rejected_correction`](#answerverificationrejected_correction));
  required): The reason and location of the first error in the proposed
  correction.

## `answer.verification` (VerifierOutcome)

What the verifier made of a model answer that an output file was built from.

- `attempts` (integer; required): How many verdicts the verifier gave: 1 plus
  the retries its correction used.
- `correction_applied` (boolean; required): Whether the verifier's correction is
  used in place of the answer.
- `correction_failures` (list of (objects ([`answer.checks[]`](#answerchecks))
  or object
  ([`answer.checks[]` (BreakCheckResult)](#answerchecks-breakcheckresult)) or
  object ([`checks[]`](#checks)) or object
  ([`answer.checks[]` (TranslationCheckResult)](#answerchecks-translationcheckresult))
  or object
  ([`answer.checks[]` (ProjectionCheckResult)](#answerchecks-projectioncheckresult)));
  required): The checks a correction that is not used still failed; empty when
  it is used or there is none.
- `passed` (boolean; required): Whether the verifier passed the answer.
- `problems` (list of objects
  ([`answer.verification.problems[]`](#answerverificationproblems)); required):
  The problems the verifier found. A partial batch lists only problems relevant
  to the texts in use. The answer file keeps the full verdict.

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

## `inputs.settings`

The domain schema settings its answers depend on.

- `check_retries` (integer; required): How many times a model could answer again
  after failing the checks.
- `effort` (one of `low`, `medium`, `high`; required): How hard the model
  thought before answering.
- `max_output_tokens` (integer; required): The most tokens one model answer
  could contain, thinking included.

## `answer.verification.problems[]`

A problem the verifier found in a model answer.

- `description` (string; required): What is wrong and where, so that a person
  can find it.
- `ref` (string or null; required): What the problem is about, as the request
  names it: an item, list entry, row, cell, unit, box or text ID,
  `before_first_heading`, a JSON Pointer into the answer, or a place; null when
  it is about none in particular.

## `answer.verification.rejected_correction`

Describe an unreadable correction without retaining its keys or values.

- `location` (string; required):
- `reason` (one of `a field name is repeated`, `a fraction loses precision`,
  `a number exceeds the finite range`, `a number is not finite`,
  `an integer exceeds the supported size`,
  `the correction cannot be saved and read unchanged`; required):
