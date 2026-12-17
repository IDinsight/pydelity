---
title: Domain schema checks
description:
  The checks every domain schema goes through, the keywords it may use, and the
  domain schema's review issues.
sidebar:
  order: 20
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

A domain schema uses a small part of JSON Schema that every provider accepts, so
code checks every keyword's value itself. Its schema nodes are the JSON objects
at the root, at each value of `properties` and of the root's `$defs`, at
`items`, and at each member of `anyOf`. Each node is named by its JSON Pointer
(RFC 6901), such as `/properties/grades/items`. Property names are not keywords,
so a property named `x-…` is a property. Annotations whose names start with `x-`
are kept as they are, and only `x-key` and `x-verbatim` are checked.

A proposal gets every check, in this order: `keywords`, `keys`, `printed_keys`,
`verbatim`, `enums`, `other_text`, `sections`, `parts`, `paths` and `reach`. A
mapping of the document to a given schema gets `sections`, `parts` and `paths`.
A schema the user gave or edited is read strictly and gets `keywords`, `keys`
and `verbatim`, with no model request. Each check returns every failure it
finds, so one retry message can name them all. A failure's message starts with
its check's name. Its `details` give, where they apply, the `section` (a
section's heading unit ID), the `part` (a unit or box ID),
`before_first_heading` (`true` for the entry for the text before the first
heading) and the `path` (a JSON Pointer) it is about.

A schema the user gave or edited that fails a check stops the run with
`ConfigError` before any request, and the message lists every problem. While
retries remain (`advanced.schema.check_retries`), an answer that fails a check
is sent back to the model with its failures listed. The model must fix each
strict failure. A failure that is not strict, named under its check below, rests
on a rule about what documents usually print or how they lay it out, and the
document can show that the rule does not fit. The model is asked to check each
such failure against the document and to give that part of its answer again
where it was right. An answer whose failures are all not strict, each one also
on the model's previous answer, is kept with no further request. Otherwise the
answer given at the last allowed attempt is kept. On a kept answer, a failure's
`left_because` is `model_kept` when it is not strict and was on the previous
answer, and `retries_ran_out` otherwise. A review issue made from a failure has
the same `left_because`. Each check a kept proposal or mapping still fails
becomes a review issue. A proposed schema that still holds `NaN` or an infinity
at the last attempt is not usable, since JSON cannot hold them, and the run
stops with `SchemaError`.

While the domain schema's verifier is on (`advanced.schema.verify`, or
`verify`), it reviews each proposal or mapping no verifier has reviewed, the
saved ones included. Its correction is used in place of the answer when it
passes every check of the answer's kind. Otherwise the answer is used.

Every review issue of the domain schema has `schema` as its `step` and no item,
and only a `section_left_out` issue has a page. Each is listed in
`schema_notes.json`'s `issues` and in `run.json`'s `review`.

## Accepted keywords

A domain schema uses only the JSON Schema keywords `$defs`, `$ref`,
`additionalProperties`, `anyOf`, `description`, `enum`, `items`, `properties`,
`required` and `type`, and annotations whose names start with `x-`. pydelity
reads two annotations of its own. `x-key` says how the objects in an array of
objects are told apart, either by a list of their fields or, with the string
`"position"`, by where they sit in the document. A proposed schema's key fields
hold values the document prints, as the `printed_keys` check describes. A schema
the user gave or edited may key by any fields its items require. `x-verbatim`
marks a string copied word for word from the document. Other annotations are
kept as they are.

## The `other_text` property

Every proposed schema has an `other_text` property at its root, and a record
type may have one of its own. It holds text that fits none of the schema's
record types. Each has this schema, apart from descriptions and annotations
other than `x-key` and `x-verbatim`.

```json
{
  "type": "array",
  "x-key": ["text"],
  "items": {
    "type": "object",
    "properties": {
      "text": {
        "type": "string",
        "x-verbatim": true
      },
      "kind": {
        "type": "string"
      }
    },
    "required": ["text", "kind"],
    "additionalProperties": false
  }
}
```

## Checks

### `keywords`

Check that the schema uses only the accepted keywords, each with a valid value.

The root is a node whose `type` is `"object"`. A node's keys are the accepted
keywords or annotations whose names start with `x-`. `type` is `array`,
`boolean`, `integer`, `null`, `number`, `object` or `string`, or a non-empty
list of distinct ones. `properties` maps names to nodes. `required` lists
distinct names of the same node's `properties`. `additionalProperties` is
`false`. `items` is a node. `enum` is a non-empty list of distinct strings,
numbers, booleans or null. `anyOf` is a non-empty list of nodes. `$ref` is `#`
or `#/$defs/<name>` naming an entry of the root's `$defs`. `$defs` is at the
root only and maps names to nodes. `description` is a string.

### `keys`

Check that every array of objects has `x-key`, and no other node has it.

An array of objects is a node whose `type` is or includes `array` and whose
`items`, after following each `$ref`, is a node whose `type` is or includes
`object`. Its `x-key` takes one of two forms. A list names the item fields that
identify an object in the array: at least one, each once, each a property of the
items and in their `required`. The string `"position"` says that the items are
told apart by where they sit in the document, such as the lines of a list or the
rows of a table whose columns repeat.

### `printed_keys`

Check that the key fields of a proposed schema hold values the document prints.

For each array of objects whose `x-key` lists fields as `check_keys` accepts
them, each field's node, after following `$ref`, has a `type` that does not
include `null`, no `null` in its `enum`, and `x-verbatim: true` or an `enum`. A
key that holds a number or a text the model makes up, such as a sequence number
or a description, would differ between two models reading the same items. An
array whose items no printed field tells apart takes `"x-key": "position"`
instead.

### `verbatim`

Check that `x-verbatim` is `true`, and only on strings.

`x-verbatim` marks a string that is copied word for word from the document. It
sits only on nodes whose `type` is `"string"`, or a list of `"string"` and
`"null"`.

### `enums`

Check that every enum value is printed in the document.

A string in an `enum` passes when it is part of one printed text: a unit's text,
a list entry, a table cell, the text printed in a figure, or a form field's
prompt, value or option, page furniture included. A figure's description does
not count, since it is not printed. Both are compared after Unicode NFKC
normalization and case folding, with each run of whitespace made one space and
the ends trimmed. Numbers, booleans and null are not compared.

Its failures are not strict.

### `other_text`

Check that the root has `other_text` and every `other_text` has its schema.

`other_text` holds text that fits none of the schema's record types. The root's
`properties` must have it, and a record type may have one of its own. Every
property named `other_text`, at any depth, is an array of objects with `text`
(the text as printed, with `x-verbatim`) and `kind` (what kind of text it is),
both required, no other property, and `x-key` naming `text`. Descriptions, other
annotations, and the order of keys and of `required` do not matter.

### `sections`

Check that each section is given once, and the text before the first heading.

The sections are the distinct heading units of `document.json`'s outline. Every
section given names one of them, and each of them is given once. The text before
the first heading is every unit of the reading flow whose `section_path` is
empty and that is no section's heading, such as a cover, or all the document's
text when the outline has no sections. Its entry, `before_first_heading`, is
given when the document has such text and null otherwise. A section and that
entry each have either the JSON Pointer of the schema node their content fills
or a reason to leave it out, not both, and a reason is not blank.

### `parts`

Check that each unit or box given a place of its own is one, given once.

Each entry in `parts` names a unit of the reading flow, a unit of page
furniture, or a box of `document.json`, and no section's heading unit, since a
heading goes with its section. No unit or box is given twice. Each entry has a
schema path, which the answer's format requires.

### `paths`

Check that each entry's path is the JSON Pointer of a schema node.

The entries are the one for the text before the first heading, the sections and
the units and boxes in `parts`. The schema is the one they map: the proposed
schema, or the schema the user gave or edited.

### `reach`

Check that every record type of a proposed schema is reached by some entry.

A record type is the item node of each array of objects, other than an
`other_text` array's, and each object node among the root's `properties`, other
than `other_text`, such as a cover. It is named by the node it leads to after
following `$ref`. A node leads to the nodes in its `properties`, `items` and
`anyOf`, and to the node its `$ref` names, unless that is `#`. An entry's path
reaches every record type its node leads to, through any number of links, and
every record type that leads to its node, so an entry at a record type, at its
array, inside it, or at a record type that holds it reaches it. Every kind of
entry counts. The root's path, `""`, reaches none, and a path that names no node
reaches none.

Its failures are not strict.

## Reading a schema file

The file the `schema` setting names, or an edited `schema_proposed.json`, is
read before the checks, without being changed. The file is decoded as UTF-8 and
parsed as JSON. `NaN`, `Infinity` and `-Infinity`, which Python's parser
accepts, are not JSON. A file that is not valid JSON gives one problem with the
line and column where the JSON breaks. Valid JSON reads cleanly when no name is
repeated in an object and the top level is an object.

## Other review issues

### `section_left_out`

A section of the outline that the proposal or mapping used leaves out of the
schema, with a null `path`. It never sends an answer back. It is on the review
list before projection runs, so it can be checked before projection's requests.
Its `details` hold the section's heading `unit`, its `heading_path`, the `pages`
of its heading and of every unit whose innermost section it is, and the `reason`
the answer gives. Its page is the first of those pages. The text before the
first heading gets no such issue.

### `verifier`

A problem the domain schema's verifier found in a proposal or mapping whose
correction is not used, because it gave none or its correction failed a check.
Its `details` hold the answer `file` in `schema/`, the answer's `kind`,
`proposal` or `mapping`, and the `ref` the problem names. A `ref` is a section's
heading unit ID, a unit or box ID, `before_first_heading`, or a JSON Pointer,
which is `""` for the root.
