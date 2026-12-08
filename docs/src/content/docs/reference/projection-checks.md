---
title: Projection checks
description:
  How projection places the document's content in windows, the checks every
  answer goes through, how the answers are merged, and projection's review
  issues.
sidebar:
  order: 21
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

Projection fills the domain schema in one request per window, and each answer,
from the model or in a verifier's correction, goes through four checks. While
retries remain (`advanced.projection.check_retries`), an answer that fails a
check is sent back to the model with every failure listed. The answer given at
the last allowed attempt is used as it is, and each check it still fails becomes
a review issue. Code then merges the answers into `domain.json` and checks the
result against the domain schema. What the merge cannot settle, and each part of
the result that does not fit the schema, also becomes a review issue. None of
these stops the run.

While projection's verifier is on (`advanced.projection.verify`, or `verify`),
it reviews each window's answer no verifier has reviewed, the saved ones
included. Its correction is used in place of the answer when it passes every
check. Otherwise the answer is used.

Every review issue of projection has `projection` as its `step` and no page or
item. It is listed in `domain.json`'s `issues` and in `run.json`'s `review`.
`domain_coverage.json` also lists each answer sent back for a `verbatim` failure
and each `values_differ` issue.

## Places and windows

A place is a unit of the reading flow, or a list entry, table row or table cell
within one. A unit is named by its ID (`u-p0003-007`), a list entry by its ID
(`u-p0003-007.2`), a table row as `<unit id>/r<row>` and a table cell as
`<unit id>/r<row>/c<cell>`. Rows count from 0 in the table's rows, and a cell is
its position in its row's list of cells, from 0.

Each unit of the reading flow goes where the most specific entry of
`schema_notes.json` puts it. The units one entry places make up one window,
which one request fills. A window too long for one request is cut into chunks at
unit boundaries. A window's context is the headings above its units that it does
not hold, which its request gives too, so that an answer can cite where the key
of a record holding the window's content is printed. Page furniture outside the
reading flow is never sent.

- `WINDOW_CHARS` = `60000`: The most printed characters a window holds before it
  is cut into chunks. A unit longer than this is a chunk by itself.

## The answer form

The answer form is the domain schema in use, rewritten for the model. Code makes
it from a deep copy of the schema, so the schema itself never changes:

- Each object node gains the citation property, a list of the places its values
  come from, in `properties` and in `required`. An object node is one whose
  `type` includes `object`, or one with no `type` that has `properties`,
  `required` or `additionalProperties`, `anyOf` choices and `$defs` entries
  included. The property's name is `$cites`, or when the schema names a property
  `$cites`, the first of `$cites2`, `$cites3` and so on that it does not name.
- Each string copied word for word (a node with `"x-verbatim": true`) becomes a
  choice of `{"copy": "<place>"}`, whose value is that place's printed text, or
  `{"quote": "<text>", "from": ["<place>", ...]}` for part of the places' text.
  The node's other types, such as `null`, stay. An `enum` on such a node applies
  to the text the copy or quote gives, so its values are written in the node's
  `description`.
- Each array with `x-key` gets a sentence in its `description` that names the
  fields its items are told apart by, or says that they are told apart by the
  places they cite.
- Every annotation whose name starts with `x-` is removed. Every other keyword,
  `$ref` and `$defs` stays, so recursion and `anyOf` reach the model as written.

## How an answer is read

The checks, the merge and the validation of `domain.json` walk a value with the
domain schema in use in one way:

- A value's nodes are the node it sits at, each node its `$ref` leads to, and
  the chosen choices of each `anyOf` among them, each with its own `$ref` chain
  and `anyOf` in turn. The value is checked against the keywords of each of its
  nodes. A property of an object is walked with every node that the object's
  nodes name it with in `properties`, and an item of an array with its nodes'
  `items`. A value that no node describes fits any value.
- An `anyOf` choice fits when walking the value with that choice alone finds
  nothing wrong, and every choice that fits is chosen. When none fits, the
  closest choice is chosen. Among the choices whose `type` along their `$ref`
  chain admits the value's JSON type, it is the one whose walk finds the fewest
  problems, the earliest when tied. When no choice admits it, one problem says
  that the value fits none of the choices.
- Where one of a value's nodes is a string copied word for word, a JSON object
  is a copy or a quote. Every other JSON object is a record. A record's citation
  property holds its own citations and is never checked against `properties`,
  `required` or `additionalProperties`. Its schema node is the innermost object
  node of the earliest chosen choice that has one, else the last object node
  along its `$ref` chain, else none.
- An array's keys come from the first `x-key` among its nodes.
- An answer holds the domain's root object. Its target is the outermost value
  one of whose nodes is the schema node the window's path names, and a value is
  at or below the target when it, or a value that holds it, is that value.
- Keyword values outside the accepted subset, such as an unknown type name, are
  ignored, so walking never raises.

## Checks

Every answer and every verifier correction gets four checks, in this order:

### `shape`

Every value fits its nodes in the answer form (types, `enum`, `properties` with
`additionalProperties: false`, `items`, `anyOf`, `$ref`, and the copy and quote
forms). `required` holds at or below the target. Above it, a record that is an
item of an array keyed by fields needs only its key fields.

### `places`

Every place the answer names, in a citation, a copy or a quote's `from`, is in
`document.json` and in the window or its context.

### `citations`

Every record at or below the target, and every record that is an item of an
array keyed by position, cites at least one place.

### `verbatim`

A copy names a place with exactly one printed text. A quote is not empty in the
comparison form, and in that form it is part of the text of the places it comes
from, joined by line breaks in reading order.

Each check returns every failure it finds, so one retry message can name them
all. A failure's message starts with its check's name. Its `details` give the
`window`'s ID, the JSON Pointer of the value in the answer as `pointer`, and the
`places` it is about when there are any.

### Comparison form

A quote and the text of its places are compared in this form: the text after
Unicode NFC normalization, with the leading whitespace of each line dropped,
then one list marker followed by whitespace at the start of the line, then every
whitespace character. A marker is a list entry's marker that `document.json`
records or one character of Unicode category `Pd`, `Po`, `Sm` or `So`. Case is
kept.

## How the answers are merged

Code merges the answers in window order and decides no content:

- Each value is read as the walk of the answer with the schema finds it. Each
  record becomes an object, its citation property removed and kept as its own
  citations. Each copy resolves to its place's printed text and each quote to
  its `quote`. A copy of a place that is not in `document.json`, and an object
  given for a verbatim string that is neither a copy nor a quote, resolve to
  `null`. Places that are not in `document.json` are dropped from citations.
- Objects at the same location merge property by property.
- Two arrays at one location merge item by item when either holds a record, and
  so do the items of one array, whatever schema node describes the items. An
  item that is not a record stays an item of its own.
- The records of an array keyed by fields merge when their key fields are equal.
  A string key compares in key form: NFC, each run of whitespace as one space,
  and no whitespace at the ends. Other values compare as JSON.
- The records of an array keyed by position or with no usable `x-key`, and the
  records of an array keyed by fields that lack a key field, merge when their
  own citations (their citation property and their own verbatim strings) share a
  place, within and across answers, and through other records.
- `null` and another value at one location are one value. The other value is
  kept, and no conflict is listed.
- Any other two values at one location are one value when they are equal as
  JSON. Otherwise the earliest window's value is kept, and a `values_differ`
  issue names the object, the property and each value with its window and
  citations.
- Each array whose items carry citations is sorted by each item's earliest
  citation in reading order. Items with none keep their order, after the others.

Each object's ID is its key path as JSON with sorted keys and no spaces: each
property name from the root, and for an array item, its key fields in key form,
`{"$place": <its earliest own citation>}` for an item told apart by the places
it cites, or `{"$index": <n>}` for one that cites none. The merged value is then
validated against the domain schema, and each problem is a `domain_invalid`
issue. The merge never raises on an answer that fails its checks.

## Other review issues

### `values_differ`

Two or more answers gave different values for one field, and the earliest
window's value is kept. Its `details` hold the `object`'s ID, the field's
`pointer` in `domain.json`'s `value`, its `property` and each of the `values`
with its `window` and `citations`, the kept one first.

### `domain_invalid`

A part of `domain.json`'s `value` that does not fit the domain schema in use.
Every keyword of the accepted subset is checked, `required` everywhere, with
annotations whose names start with `x-` ignored. Each verbatim string is a
string here, so its `enum` is checked too. Its `details` hold the `pointer` of
the value in `value` and the `schema_path` of the schema node it fails.
`domain.json` is written anyway.

### `verifier`

A problem projection's verifier found in a window's answer whose correction is
not used, because it gave none or its correction failed a check. Its `details`
hold the answer `file` in `projection/`, the answer's `kind`, which is `window`,
the `window`'s ID, and the `ref` the problem names: a JSON Pointer into the
answer's value, which is `""` for the root, a place, or `null` when the problem
is about nothing in particular.
