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
check is sent back to the model with its failures listed. The model must fix
each strict failure. A failure that is not strict, named under its check below,
rests on a rule about what documents usually print or how they lay it out, and
the window's text can show that the rule does not fit. The model is asked to
check each such failure against the window's text and to give that part of its
answer again where it was right. An answer whose failures are all not strict,
each one also on the model's previous answer, is kept with no further request.
Otherwise the answer given at the last allowed attempt is kept. On a kept
answer, a failure's `left_because` is `model_kept` when it is not strict and was
on the previous answer, and `retries_ran_out` otherwise. A review issue made
from a failure has the same `left_because`. Each check the kept answer still
fails becomes a review issue. Code then merges the answers into `domain.json`
and checks the result against the domain schema. What the merge cannot settle,
and each part of the result that does not fit the schema, also becomes a review
issue. None of these stops the run.

While projection's verifier is on (`advanced.projection.verify`, or `verify`),
it reviews each window's answer no verifier has reviewed, the saved ones
included. Its correction is used in place of the answer when it passes every
check. Otherwise the answer is used.

Every review issue of projection has `projection` as its `step` and no page or
item. It is listed in `domain.json`'s `issues` and in `run.json`'s `review`.
`domain_coverage.json` also lists each answer sent back for a `verbatim` failure
and each `values_differ` issue.

## Places and windows

A place is a unit of the reading flow or of the page furniture, or a list entry,
table row or table cell within one. A unit is named by its ID (`u-p0003-007`), a
list entry by its ID (`u-p0003-007.2`), a table row as `<unit id>/r<row>` and a
table cell as `<unit id>/r<row>/c<cell>`. Rows count from 0 in the table's rows,
and a cell is its position in its row's list of cells, from 0. A place's printed
lines are its printed texts with each list entry's starting with its marker and
a space, when `document.json` records one. Quotes are checked against them. A
place's holders are the table cell it is, when it is one, then the boxes that
hold its unit, innermost first, each with its fill. A unit of page furniture
sorts just before the first unit of the reading flow printed on its first page
or a later one, so a page's header sorts at the start of that page's content.

Each unit of the reading flow goes where the most specific entry of
`schema_notes.json` puts it. A unit of page furniture is sent only when its own
entry or the entry of a box holding it puts it at a schema node, and only once
for each printed text at each node. Its section is where its page broke, not
what it labels, so its section's entry does not place it.

One request fills each window. A window holds the units sent of one top-level
section of the outline, wherever the reading order puts them, or the units sent
before the first heading. When they hold more printed characters than the size
limit, half of `advanced.projection.max_output_tokens`, they are cut before a
section's heading, and a section over the limit on its own is cut between units.
A unit is never cut. Every window's answer fills the domain schema from its
root, and each unit goes at the schema node its own entry gives.

Windows are sent, and their answers merged, in the reading order of their first
unit of the reading flow. A window that holds only page furniture goes by its
first unit. Page furniture sorts at the start of its page, so a window that
holds a page's footer would otherwise go before the windows whose text that page
prints first.

A window's context is what its request gives besides its units:

- The headings above its first unit of the reading flow that it does not hold,
  so that a window that continues a record has the record's heading.
- The page furniture printed on its units' pages, which a value may come from.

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
- An array node is a node whose `type` includes `array`, or a node with no
  `type` that has `items`. An array's items are told apart by key fields when
  all of its array nodes give the same `x-key` and it lists field names.
  Otherwise they are told apart by places. So when a record fits several `anyOf`
  choices that key one of its arrays differently, or only one of which keys it,
  the array's items are told apart by places.
- An answer holds the domain's root object, filled from one window. Keyword
  values outside the accepted subset, such as an unknown type name, are ignored,
  so walking never raises.

## Checks

Every answer and every verifier correction gets four checks, in this order:

### `shape`

Every value fits its nodes in the answer form (types, `enum`, `properties` with
`additionalProperties: false`, `items`, `anyOf`, `$ref`, and the copy and quote
forms). `required` does not hold in an answer, since a window gives only what it
holds and the merge completes each record, with two exceptions. Every record
that is an item of an array told apart by key fields gives those fields. An item
of an array told apart by places that cites places, all in the window's own
units and none in a heading that another window holds in its context, gives each
property its nodes require that has no empty value (see `empty_values`), since
no other window's item can join it. A property missing under either exception
gives a failure that is not strict. The others are strict.

### `places`

Every place the answer names, in a citation, a copy or a quote's `from`, is in
`document.json` and in the window or its context.

### `citations`

Every record other than the root cites at least one place.

### `verbatim`

A copy names a place with exactly one printed text. A quote is not empty in the
whitespace-free form, and it is part of the printed lines of the places it comes
from, joined by line breaks in reading order, in that form or in the comparison
form. So a quote may keep a list entry's marker, leave it out or be the marker
alone, and may be a leading number such as `3.1` of `3.1 GRADE R`.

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
  Each record remembers the windows whose answers gave it.
- Each verbatim string keeps the styles of the characters it copies, as runs. A
  copy's runs are its place's texts' runs, moved to where each text starts in
  the copy, and each line break between two texts takes their style when both
  have the same one. A quote's characters other than whitespace are matched with
  the printed lines of its places, in reading order, as the `verbatim` check
  compares them without whitespace, and each takes the style of the character it
  matches (`pydelity.styles.quote_runs`). Whitespace in the quote takes the
  style of the characters on both sides of it when the two have the same style.
  A quote that matches nothing there, such as one kept after failing the check,
  has no runs. A string's fill is the fill of the innermost table cell or box
  that holds every place it cites, or `None` when that holder has none or no box
  holds them all. A string that copies a whole text also gets the runs of that
  text's plain version, translation and translation's plain version. When
  `document.json` was made with the `styles` setting off, every string has no
  runs and no fill.
- Objects at the same location merge property by property.
- Two arrays at one location merge item by item when either holds a record,
  whatever schema node describes the items. An item that is not a record stays
  an item of its own. Two arrays that hold no record are combined: the kept
  array's items, then each of the other's items that equals no kept item not yet
  matched, as JSON and, for a verbatim string, by the places it cites. Each kept
  item matches at most one of the other's items, and the other's items never
  match each other, so `[]` and `[a, null, null]` combine to `[a, null, null]`.
  Arrays never conflict.
- The arrays merged at one location are told apart by key fields only when each
  one that holds a record is told apart by the same key fields in its answer's
  walk. Otherwise all their items, the kept ones included, are told apart by
  places from then on. An array that holds no record does not change this.
- Items that one answer gives are never one item, whatever tells them apart,
  since the model gave them apart. So the items of an answer's array join
  nothing until another answer gives the same array.
- The records of an array told apart by key fields are one item when their key
  fields are equal and they come from different answers. Going through the items
  in order, the kept ones first, a record joins the first group whose key fields
  equal its own and that holds no item from a window it came from, else it
  starts a group. So two records one answer gives with equal key fields stay
  two, and a later answer's record with those key fields joins the first of
  them. A string key compares in key form: NFC, each run of whitespace as one
  space, and no whitespace at the ends. Other values compare as JSON.
- The records of any other array, and the records of an array told apart by key
  fields that lack a key field, are told apart by places. An item's own places
  are its citations and its verbatim strings'. The places that can identify it
  are those in its window's units and in the heading units of its window's
  context. A place of page furniture never identifies an item. Its identifying
  places are those of its own places that can identify it and that no other item
  of the array in its answer has among its own. So a record continued in a later
  window joins the earlier window's record through the heading both cite, a unit
  of the earlier window and context of the later one. Going through the items in
  order, the kept ones first, an item joins the first group whose identifying
  places overlap its own and that holds no item from a window it came from, else
  it starts a group. An item with no identifying place merges with nothing.
- `null` and another value at one location are one value. The other value is
  kept, and no conflict is listed.
- Any other two values at one location are one value when they are equal as
  JSON. Otherwise the earliest window's value is kept, and a `values_differ`
  issue names the object, the property and each value with its window and
  citations.
- After the merge, each property a record needs and no answer gave gets the
  empty value its schema allows, which cites nothing. When no answer fills
  anything, the value is the root's empty value, or `null`.
- An array's merge order is the order its items first appear: answers in window
  order, each answer's items in the order it gives them, and an item merged into
  an earlier one at that one's place. An item's ordering places are, for each
  answer that gave it or an item merged into it, its own places there that lie
  in that window's units, page furniture included, for records and verbatim
  strings alike. Its ordering unit is the earliest unit, in reading order, that
  holds one of them, or with none, the earliest unit that holds one of its
  citations. An item's sort key is its ordering unit's position. An item with no
  ordering unit, such as `null`, a plain value or a record that cites nothing,
  takes the key of the nearest item before it in merge order that has one, or
  with none before it, of the first item after it that has one. Each array is
  sorted, stably from its merge order, by its items' sort keys, so an item with
  no ordering unit stays beside its neighbors, and an array in which no item has
  an ordering unit keeps its merge order. So items that start in one unit, such
  as the entries of a table of contents printed in two columns or the cells of
  one table row, keep the order the model gave, and an item never moves for a
  heading it copies from the context or for a page tab its window does not hold.

Each object's ID is its key path as JSON with sorted keys and no spaces: each
property name from the root, and for an array item, its key fields in key form,
`{"$place": <its earliest identifying place>}` for an item told apart by places,
or `{"$place": <its earliest own place>}` when it has no identifying place, or
`{"$index": <n>}` for one with no place. Items of one array with the same key
object each get `"$n"`, their position among them from 1. The filled value is
then validated against the domain schema, and each problem is a `domain_invalid`
issue. Each object's schema node comes from that validation, where `required`
holds. The merge never raises on an answer that fails its checks.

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

### `window_uncited`

The answer used for a window cites none of the window's units, or any place
inside them. A `null` answer is listed too. The answer is not sent back for
this. Its `details` hold the `window`'s ID and the window's units as `places`.
The coverage report also lists each of these units that no other answer cites,
as `uncited`.

### `section_uncited`

A section of the outline, or the text before the first heading, for which the
coverage report lists a place that `domain.json` cites in part or not at all.
Places the notes leave out are not counted, since the domain schema chose to
leave them out. Nothing is sent back for this. Its `details` hold the section's
heading `unit`, `null` for the text before the first heading, its
`heading_path`, and the IDs and sorted page indexes of the places listed
(`places`, `pages`). The issue is on the first page of its first listed place. A
re-merge from the saved answers writes these issues again, with no request.

### `verifier`

A problem projection's verifier found in a window's answer whose correction is
not used, because it gave none or its correction failed a check. Its `details`
hold the answer `file` in `projection/`, the answer's `kind`, which is `window`,
the `window`'s ID, and the `ref` the problem names: a JSON Pointer into the
answer's value, which is `""` for the root, a place, or `null` when the problem
is about nothing in particular.
