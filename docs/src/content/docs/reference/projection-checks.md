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

A place is a unit of the reading flow or of the page furniture, or a list entry,
table row or table cell within one. A unit is named by its ID (`u-p0003-007`), a
list entry by its ID (`u-p0003-007.2`), a table row as `<unit id>/r<row>` and a
table cell as `<unit id>/r<row>/c<cell>`. Rows count from 0 in the table's rows,
and a cell is its position in its row's list of cells, from 0. A place's printed
lines are its printed texts with each list entry's starting with its marker and
a space, when `document.json` records one. Quotes are checked against them. A
unit of page furniture sorts just before the first unit of the reading flow
printed on its first page or a later one, so a page's header sorts at the start
of that page's content.

Each unit of the reading flow goes where the most specific entry of
`schema_notes.json` puts it. A unit of page furniture is sent only when its own
entry or the entry of a box holding it puts it at a schema node, and only once
for each printed text at each node (`place_furniture`). Its section is where its
page broke, not what it labels, so its section's entry does not place it. One
request fills each window. A unit's window is that of its window entry: among
the entries that place units of its section, the one with the shortest path that
holds the path of the unit's own entry. So a part entry inside a record that its
section's entry places joins that entry's window, and one window holds the whole
record, its key included. Each unit whose own entry gives another path than its
window's is sent with that path, its node. A window too long for one request is
cut into chunks at unit boundaries.

A window's context is what its request gives besides its units, so that an
answer can cite where a value or the key of a record holding the window's
content is printed:

- the headings above its units that it does not hold; - the headings of the
  nearest records before and after it in each array whose items hold its node,
  when none of its units belongs to a record section of that array, and always
  for an array whose items are told apart by key fields; - the page furniture
  printed on its units' pages.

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
- An array node is a node whose `type` includes `array`, or a node with no
  `type` that has `items`. An array's items are told apart by key fields when
  all of its array nodes give the same `x-key` and it lists field names.
  Otherwise they are told apart by places. So when a record fits several `anyOf`
  choices that key one of its arrays differently, or only one of which keys it,
  the array's items are told apart by places.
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
forms). `required` does not hold in an answer in general, since a window gives
only what it holds and the merge completes each record. Every record that is an
item of an array told apart by key fields gives those fields, above, at or below
the target. Above the target the answer gives no content: a string, number,
boolean, copy or quote there fails, unless it is in a record's citations or a
key field. The record that holds the target, the nearest record above it, such
as the record that holds the list the window fills, may also take a copy or a
quote of the window's heading units in another of its properties. A record
further up may not. When the answer gives no value at the target, as for a
window that holds only a heading, each record with a property leading to the
node the window fills holds it. In a window not cut into chunks, a record only
the window gives (an item at or below the target of an array told apart by
places, or a record inside one) has each property its nodes require that has no
empty value. Under `anyOf`, it needs only what one kind it fits requires, found
by a walk of its own that leaves the answer's kinds as they are.

### `places`

Every place the answer names, in a citation, a copy or a quote's `from`, is in
`document.json` and in the window or its context.

### `citations`

Every record at or below the target, and every record that is an item of an
array told apart by places, cites at least one place. A record above every
target that is an item of an array told apart by places also cites one of the
window's record headings for that array, when the window has any: the heading of
the record the window's content belongs to.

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
- Objects at the same location merge property by property.
- Two arrays at one location merge item by item when either holds a record,
  whatever schema node describes the items. An item that is not a record stays
  an item of its own. Two arrays that hold no record are combined: the kept
  array's items, then each of the other's items that equals none already kept,
  as JSON and, for a verbatim string, by the places it cites. `[]` adds nothing,
  and arrays never conflict.
- The arrays merged at one location are told apart by key fields only when each
  one that holds a record is told apart by the same key fields in its answer's
  walk. Otherwise all their items, the kept ones included, are told apart by
  places from then on. An array that holds no record does not change this.
- The records of an array told apart by key fields are one item when their key
  fields are equal, within and across answers. A string key compares in key
  form: NFC, each run of whitespace as one space, and no whitespace at the ends.
  Other values compare as JSON.
- The records of any other array, and the records of an array told apart by key
  fields that lack a key field, are told apart by places. An item's own places
  are its citations and its verbatim strings'. For an item at or below its
  answer's target, the places that can identify it are those in the units of its
  window's entry, every chunk of it. For an item above the target, they are the
  window's record headings for its array that it cites, when the window has any
  for that array, and otherwise those in the units of the window's entry and in
  the heading units of the window's context. A place of page furniture never
  identifies an item. Its identifying places are those of its own places that
  can identify it and that no other item of the array in its answer has among
  its own. So a record at its window's target is told apart by its own heading
  and content, not by a chapter heading it cites from the context, and a record
  above the target joins its record by that record's heading, not by another
  heading it also cites. Items of one answer never merge. Going through the
  items in order, the kept ones first, an item joins the first group whose
  identifying places overlap its own and that holds no item from a window it
  came from, else it starts a group. An item with no identifying place merges
  with nothing.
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
  answer that gave it or an item merged into it, its own places there that can
  identify it (by the rule above, for records and verbatim strings alike), and
  the places of page furniture among that window entry's units that it cites.
  Its ordering unit is the earliest unit, in reading order, that holds one of
  them, or with none, the earliest unit that holds one of its citations. Each
  array is sorted, stably from its merge order, by its items' ordering units.
  Items with no citation go last, in merge order. So items that start in one
  unit, such as the entries of a table of contents printed in two columns or the
  rows of one table, keep the order the model gave, and an item never moves for
  a heading it copies from the context or for a page tab its window does not
  hold.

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

### `verifier`

A problem projection's verifier found in a window's answer whose correction is
not used, because it gave none or its correction failed a check. Its `details`
hold the answer `file` in `projection/`, the answer's `kind`, which is `window`,
the `window`'s ID, and the `ref` the problem names: a JSON Pointer into the
answer's value, which is `""` for the root, a place, or `null` when the problem
is about nothing in particular.
