---
title: domain_coverage.json
description: Every field of domain_coverage.json, the coverage report.
sidebar:
  order: 11
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

The contents of `domain_coverage.json`.

The report compares the values in `domain.json` with the reading flow of
`document.json`. `support` lists the parts that a value accounts for, and
`sections` the parts that none does. It does not compare either file with the
PDF, so text that page extraction left out is not listed.

## `domain_coverage.json`

The contents of `domain_coverage.json`.

- `conflicts` (list of objects ([`conflicts[]`](#conflicts)); required): Each
  field that answers gave different values, as the `values_differ` review issues
  name them.
- `domain_fingerprint` (string; required): The `fingerprint` of the
  `domain.json` this report describes.
- `pydelity_version` (string; required): The pydelity version that wrote the
  file.
- `schema_version` (string; required): The version of this file's schema,
  `"MAJOR.MINOR"`.
- `sections` (list of objects ([`sections[]`](#sections)); required): Each
  section with parts that no value accounts for, in reading order, then the text
  before the first heading.
- `support` (list of objects ([`support[]`](#support)); required): Each part of
  the reading flow that a value or record in `domain.json` accounts for.
- `verbatim_retries` (list of objects
  ([`verbatim_retries[]`](#verbatim_retries)); required): Each answer sent back
  because a verbatim string differed from its cited text, in window order.

## `conflicts[]`

A field that two or more answers gave different values.

- `object` (string; required): The ID of the object holding the field, as
  `domain.json`'s `objects` give it.
- `pointer` (string; required): The JSON Pointer of the field in `domain.json`'s
  `value`.
- `property` (string or null; required): The field's property name; `None` when
  the conflict is about the root.
- `values` (list of objects ([`conflicts[].values[]`](#conflictsvalues));
  required): Each value given, the kept one first.

## `sections[]`

The listed places of one section, or of the text before the first heading.

- `heading_path` (list of strings; required): The printed headings from the top
  level of the outline down to the section; empty for the text before the first
  heading.
- `places` (list of objects ([`sections[].places[]`](#sectionsplaces));
  required): The parts of the section's places that no value accounts for, in
  reading order.
- `unit` (string or null; required): The ID of the section's heading unit;
  `None` for the text before the first heading.

## `support[]`

A value or record in `domain.json` that accounts for one part of a place.

- `pages` (list of integers; required): The pages the place is printed on
  (0-based), in order.
- `place` (string; required): The place: a unit's ID, such as `u-p0003-007`, a
  list entry's ID, such as `u-p0003-007.2`, a table row, such as
  `u-p0003-007/r2`, or a table cell, such as `u-p0003-007/r2/c1`. Rows and cells
  count from 0.
- `cell` (string or null; default `null`): For `figure_link`, the table cell
  that holds the picture; else `None`.
- `component` (one of `text`, `prompt`, `value`, `options`, `mark`, `checked`,
  `figure`, `figure_link`; required): What the part is: `text` for words and
  numbers, `mark` for a printed symbol, `prompt`, `value` or `options` for a
  form field's texts, `checked` for the state of a checkbox or radio button,
  `figure` for a picture, or `figure_link` for a picture's link to the table
  cell that holds it.
- `end` (integer or null; default `null`): The offset just after the part's last
  character in the place's printed text; `None` for a part that is not text.
- `start` (integer or null; default `null`): The offset of the part's first
  character in the place's printed text, from 0; `None` for a part that is not
  text.
- `basis` (one of `copy`, `quote`, `value`, `record`; required): How the part is
  accounted for. `copy`: the value copies the place's whole text. `quote`: the
  value quotes these characters. `value`: the answer names the place as the
  value's source. `record`: the value was matched to a place its record cites.
- `pointer` (string; required): The JSON Pointer of the value or record in
  `domain.json`'s `value`.

## `verbatim_retries[]`

An answer sent back because a verbatim string differed from its cited text.

- `agent` (one of `projector`, `verifier`; required): Whose answer was sent
  back: the projector's, or the verifier's correction.
- `attempt` (integer; required): Which of the agent's answers for the window it
  was, from 1.
- `failures` (list of objects
  ([`verbatim_retries[].failures[]`](#verbatim_retriesfailures)); required): The
  `verbatim` check's problems with the answer.
- `window` (string; required): The window the answer was for.

## `conflicts[].values[]`

One of the values that answers gave for a field.

- `citations` (list of objects
  ([`conflicts[].values[].citations[]`](#conflictsvaluescitations)); required):
  The places the value came from, in reading order.
- `value` (any JSON value; required): The value, with each verbatim string as
  its text.
- `window` (string; required): The first window to give this alternative. A kept
  array or record can include items or fields from later windows.

## `sections[].places[]`

One part of a place that no value in `domain.json` accounts for.

- `pages` (list of integers; required): The pages the place is printed on
  (0-based), in order.
- `place` (string; required): The place: a unit's ID, such as `u-p0003-007`, a
  list entry's ID, such as `u-p0003-007.2`, a table row, such as
  `u-p0003-007/r2`, or a table cell, such as `u-p0003-007/r2/c1`. Rows and cells
  count from 0.
- `cell` (string or null; default `null`): For `figure_link`, the table cell
  that holds the picture; else `None`.
- `component` (one of `text`, `prompt`, `value`, `options`, `mark`, `checked`,
  `figure`, `figure_link`; required): What the part is: `text` for words and
  numbers, `mark` for a printed symbol, `prompt`, `value` or `options` for a
  form field's texts, `checked` for the state of a checkbox or radio button,
  `figure` for a picture, or `figure_link` for a picture's link to the table
  cell that holds it.
- `end` (integer or null; default `null`): The offset just after the part's last
  character in the place's printed text; `None` for a part that is not text.
- `start` (integer or null; default `null`): The offset of the part's first
  character in the place's printed text, from 0; `None` for a part that is not
  text.
- `destinations` (list of objects
  ([`sections[].places[].destinations[]`](#sectionsplacesdestinations));
  required): Each piece's route when placement failed or the pieces disagree.
- `entry_reason` (string or null; required): For a place left out, the reason
  its entry in the notes gives; else `None`.
- `path` (string or null; required): The domain schema path its entry in the
  notes gives; `None` for a place left out or not placed.
- `reason` (one of `left_out`, `not_placed`, `unknown_path`, `uncited`,
  `partly_cited`; required): Why the part is missing. `left_out`: the notes
  leave the place out. `not_placed`: no entry of the notes places it, or its
  pieces lead to different places. `unknown_path`: its entry names no node of
  the domain schema. `uncited`: it was sent to be filled and no value covers any
  part of the place. `partly_cited`: it was sent to be filled and values cover
  other parts of the place.
- `text` (string; required): The place's whole printed text.
- `window` (string or null; required): The window a place was sent in to be
  filled; `None` for a place left out, not placed or with an unknown path.

## `verbatim_retries[].failures[]`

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

## `conflicts[].values[].citations[]`

A place in `document.json` that a value came from, with its pages.

- `pages` (list of integers; required): The pages the place is printed on
  (0-based), in order.
- `place` (string; required): The place: a unit's ID, such as `u-p0003-007`, a
  list entry's ID, such as `u-p0003-007.2`, a table row, such as
  `u-p0003-007/r2`, or a table cell, such as `u-p0003-007/r2/c1`. Rows and cells
  count from 0.

## `sections[].places[].destinations[]`

The mapping decision for one piece of an unplaced unit.

- `page_index` (integer; required): The page the piece is on (0-based).
- `path` (string or null; required): The domain schema path its entry in the
  notes gives, or `None` when it has no entry or the entry leaves it out.
- `reason` (string or null; required): Why the piece is left out or has no
  place, when a reason is known.
- `status` (one of `placed`, `left_out`, `not_placed`, `unknown_path`;
  required): Whether the notes place the piece, leave it out, give it no place
  or name a path that is not in the domain schema.
