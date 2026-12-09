---
title: Fill the domain schema
description:
  Fill the domain schema with the PDF's content in domain.json, see what nothing
  cites in the coverage report, and choose when projection runs.
---

Projection is the step after the domain schema. It fills the domain schema with
the content of `document.json` and writes `domain.json`, which a program can
read without `document.json`. Each object in it says which places in the
document its content came from, with their pages. Projection also writes a
coverage report, `domain_coverage.json`. It lists the content that nothing in
`domain.json` cites, the answers sent back because a copied string did not match
the document, and the fields that two answers gave different values.

Projection sends the document's text, not the PDF. The model names the places it
copies, and pydelity copies their text. If you turn on projection's verifier, a
second request reviews each answer and can correct it.

## Run it

Unless you end the run earlier, every run goes on to projection once the domain
schema is made:

```sh
pydelity document.pdf
```

Projection fills the schema from the notes made for the current `document.json`.
When the document's printed text has changed since the notes were made, the
domain schema runs again first.

In Python, `aproject()` runs every step projection needs first, like
`apropose_schema()`, and returns the contents of `domain.json`:

```python
import pydelity

domain = await pydelity.aproject("document.pdf")
print(domain.value)
```

Outside async code, use `pydelity.project()`. Both return `None` when a page has
no current page file, as `assemble()` does.

## What you get

The step writes three things to the output folder:

- `domain.json`: the domain schema filled with the document's content, and the
  places each object and copied string came from.
- `domain_coverage.json`: the coverage report.
- `projection/`: the model's answers, one file per window, as
  `projection/window-<16 hex digits>.json`.

For the two-page tax form whose proposal
[Make the domain schema](../domain-schema/) shows, `value` holds the form's
numbered lines and its table of dependents. Shortened to its first two lines, it
reads:

```json
{
  "lines": [
    {
      "number": "1.",
      "prompt": "Name (If a joint return of husband and wife, use first names and middle initials of both)"
    },
    {
      "number": "2.",
      "prompt": "Your social security number (Husband's if joint return)"
    }
  ],
  "dependents": [],
  "other_text": []
}
```

No window gave any dependent or other text. The schema requires both lists, so
each gets its empty value, `[]`. After the merge, each property that the schema
requires and no answer gave gets the first of `null`, `[]` or an object of such
empty values that the schema allows there. A property that allows none of them
stays missing.

`value` holds only what the schema describes. Beside it, `objects` gives each
object's ID, its key path, its place in `value` as a JSON Pointer, its schema
node and the places it cites:

```json
{
  "citations": [{ "pages": [0], "place": "u-p0000-003" }],
  "id": "[\"lines\",{\"number\":\"1.\"}]",
  "key_path": ["lines", { "number": "1." }],
  "pointer": "/lines/0",
  "schema_path": "/properties/lines/items"
}
```

The ID is the key path as JSON. It holds each property name from the root and,
for an item of an array, the values of the fields the array's `x-key` names. The
same inputs give the same IDs, so a program can match objects across runs. An
item told apart by the places it cites, as in an array keyed by `"position"`, is
named by its earliest identifying place, as `{"$place": "u-p0042-003/r2"}`. Its
identifying places are the places it cites that no other item of its array in
the same answer cites. When two items of one array get the same ID, each gets
`"$n"`, its position among them from 1. Pages count from 0, as in every pydelity
file.

A place is a unit of the reading flow in `document.json`, or a list entry, table
row or table cell within one. A unit is named by its ID, such as `u-p0003-007`,
a list entry by its ID, such as `u-p0003-007.2`, a row as `u-p0003-007/r2` and a
cell as `u-p0003-007/r2/c1`. Rows and cells count from 0.

`strings` lists each string copied word for word, the ones the schema marks with
`"x-verbatim": true`, with the places it copies. When a string copies the whole
printed text of one place, `whole` is `true`. Then `plain`, `translation` and
`translation_plain` hold the plain version and translation that `document.json`
has for that text, or `null` where it has none. A string that copies part of a
text gets `null` for all three. The line numbers above are part of each line's
printed prompt, so they get none:

```json
{
  "citations": [{ "pages": [0], "place": "u-p0000-003" }],
  "plain": null,
  "pointer": "/lines/0/number",
  "translation": null,
  "translation_plain": null,
  "whole": false
}
```

`report.html` shows the same in its Projection section: the number of windows,
objects, copied strings, uncited places and review issues, what the verifier
did, the filled domain, a table of the windows with their checks and answer
files, a table of the objects with their schema nodes, cited places and pages,
the uncited places by section, the answers sent back for a copied string, and
any conflicts. Cited places link to their unit cards. See the
[domain.json reference](../../reference/domain-json/).

## The coverage report

`domain_coverage.json` lists, section by section, each place of the reading flow
whose content nothing in `domain.json` cites. A place counts as cited when a
value cites it or a place that holds it, so a cited table row covers its cells.
Each listed place gives its text, its pages and one of four reasons:

- `left_out`: the notes leave its section, unit or box out, and `entry_reason`
  gives their reason
- `not_placed`: no entry of the notes places it
- `unknown_path`: its entry's `path` names no node of the domain schema
- `uncited`: it was sent to be filled, in the `window` named, and nothing cites
  it

In the tax form, nothing cites the total exemptions line in the dependents'
section:

```json
{
  "entry_reason": null,
  "pages": [1],
  "path": "/properties/dependents/items",
  "place": "u-p0001-007",
  "reason": "uncited",
  "text": "15. TOTAL EXEMPTIONS FROM ITEMS 12, 13, AND 14 ABOVE",
  "window": "section:u-p0001-005"
}
```

The report lists a whole unit when nothing in it is cited. Otherwise it lists
the unit's uncited list entries, or for a table, its uncited rows and the
uncited cells of a row that has a cited cell. Places with no printed text are
left out.

The report also lists, in `verbatim_retries`, each answer sent back because a
copied string differed from the text it cites, and in `conflicts`, each field
that two answers gave different values. See the
[domain_coverage.json reference](../../reference/domain-coverage-json/).

## Check the domain schema first

With the pause on, a run in which the domain schema asked for a new proposal or
mapping stops before projection. Its summary ends like this:

```text
Paused after the domain schema wrote a new proposal. Check schema_proposed.json, schema_notes.json and report.html, then run pydelity again to fill the domain schema, or pass --no-pause (pause=False in Python) to run every step at once.
```

Check the schema and where the notes put the document's content, edit
`schema_proposed.json` if you want, then run the same command again. A run whose
domain schema reused its notes goes on to projection without stopping. So does a
run in which the domain schema's verifier only reviewed a saved answer. A pause
earlier in the run stops it before projection too. `aproject()` never pauses.

## Stop at the domain schema

To skip projection, use `--schema-only` (`-so`), `schema_only: true` in a config
file or `schema_only=True` in Python:

```sh
pydelity document.pdf --schema-only
```

The run then ends once the domain schema is made. Its cost estimate leaves
projection out. A later run without the setting goes on to projection and reuses
the rest. With `document_only` on as well, the run ends once `document.json` is
written. `aproject()` ignores both settings.

## Choose the model

Projection uses `anthropic:claude-opus-5-5` at effort `high` unless you choose
another model. The `model` setting (`--model`) chooses the model for every step.
To use a different model for projection only, set `advanced.projection.model` in
a config file:

```yaml
advanced:
  projection:
    model: openai:gpt-6.2-astra
    effort: medium
```

The same model fills each window and, with the verifier on, reviews each answer.
Projection sends no PDF, so its model need not read PDFs. See
[Choose a model](../models-and-providers/#choose-a-model).

## Tell the model about your PDF

Describe what is particular about your PDF in your own words in
`advanced.projection.instructions`, such as which content belongs in which
record, or which printed text a value should copy. pydelity adds your text to
projection's requests and to its verifier's:

```yaml
advanced:
  projection:
    instructions: >-
      Each numbered line of the form is one record. Copy its number as printed.
```

These instructions go to projection only.

## What is sent

Projection makes one request per window. Each unit of the reading flow goes
where the notes' most specific entry in `schema_notes.json` puts it, as
[Make the domain schema](../domain-schema/#what-you-get) describes. A window
holds the units that one entry places, such as a section, the text before the
first heading, or a unit or box placed on its own. Units of the same section
whose entries place them inside that entry's node join its window. So when the
notes place a section at a record and a part of it at one of the record's
fields, one window holds the whole record, its key included. Units that the
notes leave out, or that no entry places, are not sent. Neither is page
furniture. A window with more than 60,000 printed characters is cut into chunks
at unit boundaries, one request each. Windows don't depend on each other, so
their requests run at the same time, up to
`advanced.projection.concurrent_requests` (8 by default).

Each request carries pydelity's instructions, your
`advanced.projection.instructions`, the answer form and the window's text. The
window's text starts with its ID. Then come the JSON Pointer of the schema node
it fills, its section's heading path, its context and its units in reading
order. The context is the headings above its units that it does not hold. When
the window's node is inside an array's items and none of its units is in a
section placed at those items, the context also holds the headings of the
nearest such sections before and after it. So an answer can cite where the key
of the record that holds the window's content is printed:

```text
Projection window section:u-p0000-001.
The schema node to fill: "/properties/lines/items"
The section's heading path: ["1040A U.S. Individual Income Tax Return (Less than $10,000 total income)"]
The window's context, the headings above its units and those of the records around it, one per line:
none
The window's units in reading order, one per line:
{"unit": "u-p0000-001", "kind": "text", "role": "heading", "label": "Heading", "pages": [0], "text": "1040A U.S. Individual Income Tax Return (Less than $10,000 total income)"}
{"unit": "u-p0000-002", "kind": "text", "role": "heading", "label": "Heading", "pages": [0], "section": "u-p0000-001", "text": "1965"}
{"unit": "u-p0000-003", "kind": "field", "role": "body", "label": "Form item", "pages": [0], "section": "u-p0000-001", "prompt": "1. Name (If a joint return of husband and wife, use first names and middle initials of both)"}
```

Each unit is one line of JSON with its ID, kind, role, label, pages and printed
content. A unit that the notes put at another node than its window's gives that
node's JSON Pointer as `node`. Each list entry, table row and cell carries its
place. The text is the text as printed. The request holds no PDF, page images,
plain versions, translations, figure descriptions or LaTeX of formulas. So new
plain versions or translations don't change what is sent.

The answer form is the domain schema rewritten for the model. Each object gets a
citation property, `$cites`, that lists the places its values come from. Each
string marked `"x-verbatim": true` becomes a choice of `{"copy": "<place>"}`,
for the whole printed text of one place, or
`{"quote": "<text>", "from": ["<place>", ...]}`, for part of the places' text.
Annotations whose names start with `x-` are left out. Your schema file and the
notes stay as they are. The model's answer for the first window gives line 1
like this:

```json
{
  "$cites": ["u-p0000-003"],
  "number": { "quote": "1.", "from": ["u-p0000-003"] },
  "prompt": {
    "quote": "Name (If a joint return of husband and wife, use first names and middle initials of both)",
    "from": ["u-p0000-003"]
  }
}
```

pydelity turns each copy into its place's printed text and keeps each quote as
given. `value` in `domain.json` holds no citation property, copy or quote.

Each answer is the domain's root object, with the window's content at the
window's schema node. Above that node, it gives only the way down: each
enclosing object's citations, the property that leads down, and in an item of an
array keyed by fields, those fields. pydelity merges all the answers into one
tree, so no request waits for another.

## How an answer is checked

Code checks every answer with four checks, in this order:

- `shape`: every value fits the answer form, with its types, `enum`, properties,
  items, `anyOf` and the copy and quote forms. `required` doesn't hold, since a
  window gives only what it prints and the merge completes each record. Each
  item of an array keyed by fields still gives those fields.
- `places`: every place the answer names exists in `document.json` and is in the
  window or its context.
- `citations`: every object at the window's schema node or inside it cites at
  least one place, and so does every item of an array whose items are told apart
  by the places they cite.
- `verbatim`: a copy names a place that prints one text, and a quote is word for
  word in the printed lines of the places it cites.

The `verbatim` check compares the texts after Unicode NFC normalization, with
all whitespace left out. When that doesn't match, it also leaves out one list
marker followed by whitespace at the start of each line. A list marker is one
that `document.json` records, or one dash, punctuation mark or symbol, such as
`-`, `*` or `•`. Brackets and currency signs are not markers. So a quote may
keep a list entry's marker or leave it out, and may be a leading number such as
`3.1` of `3.1 GRADE R`. Case and other punctuation count.

An answer that fails a check goes back to the model with every failure listed,
up to `advanced.projection.check_retries` times (2 by default). Then the last
answer is used, and each failure goes on the review list with `projection` as
its step. The JSON Pointer in the message locates the value in the answer:

```text
  projection: verbatim: at /lines/3/prompt, the quote "Check one: (a) Single" is not word for word in the printed lines of its places, ["4. Check one: a. Single"]. Quote the text as printed, or cite the places it comes from
```

An answer that cites none of its window's units, or any place inside them, is
not sent back. It goes on the review list as a `window_uncited` issue, and the
coverage report lists the window's units that no other answer cites. In the tax
form, the model gave no dependents for the dependents' section:

```text
  projection: window_uncited: the answer for section:u-p0001-005 cites no place in the window's 7 units
```

Projection's verifier is off by default. Turn it on with `verify` (`--verify`)
for every step, or with `advanced.projection.verify` for projection only. It
reviews each window's answer, and its correction is used when it passes every
check. Otherwise the answer is used, and each problem the verifier found goes on
the review list. Each review sends the window's text again with the answer, so
the verifier costs about as much as projection's own requests, or more. Turning
it on later reviews the saved answers and asks for no new ones. See
[Review answers with a verifier](../verifiers/).

## How the answers are merged

pydelity merges the answers in window order and decides no content:

- Objects at the same place in the tree are one object, and their properties
  merge.
- In an array whose `x-key` names fields, items whose key fields are equal are
  one item. Text keys are compared after Unicode NFC normalization, with each
  run of whitespace as one space and none at the ends. The array's items are
  told apart this way only when every schema node that describes the array gives
  the same `x-key`, such as when the record holding it fits several `anyOf`
  choices.
- The items of any other array, such as one keyed by `"position"`, are told
  apart by their identifying places. Items from different windows whose
  identifying places overlap, such as the same table row, are one item. Items
  from one answer stay apart.
- Two lists of plain values, with no objects in them, are combined: the earlier
  list, then each value of the later one that it doesn't already hold.
- `null` and a value for one field are one value, and the value is kept.
- When two answers give one field different values, the earliest window's value
  is kept. A `values_differ` issue on the review list names the object, the
  field and each value with its window and citations, and the coverage report
  lists it under `conflicts`.
- The items of each array follow the reading order of the places they cite.

Then each required property that no answer gave gets its empty value, and
`value` is checked against the domain schema. Each part that doesn't fit is a
`domain_invalid` issue, and `domain.json` is written anyway. The tax form's
proposal requires each line's `prompt`, a string that can't be empty. If a
window gave line 1 with only its number, the run would list:

```text
  projection: domain_invalid: at /lines/0, the object has no "prompt"
```

This check also gives each object its schema node, `schema_path`.

The key fields of a record must be printed in the window or its context.
Otherwise each window may give the record a different key, and it stays two
records. See the [projection checks](../../reference/projection-checks/) for
each rule in full.

## Answers are saved

Each window's answer is saved in `projection/` as soon as it is accepted. The
next run reuses it while these are unchanged: the window's printed text, its
units' nodes and its context, the schema node it fills and its heading path, the
answer form, projection's model, `check_retries`, `effort`, `max_output_tokens`
and instructions, and the projection instructions built into pydelity, which a
newer release may change. An edit to the schema or the notes changes the answer
form or the windows, and the windows it affects ask again. New plain versions or
translations change nothing that is sent. The next run copies them into
`domain.json`'s `strings` with no request. `domain.json` and the coverage report
are reused as they are when nothing they depend on changed. Otherwise they are
merged again from the saved answers.

When an `overwrite` run reaches projection, it empties `projection/` and asks
again. With the pause on, an `overwrite` run pauses after its new survey and
doesn't reach projection, so add `--no-pause` (`pause=False` in Python).

Projection's requests stream, so `advanced.projection.request_timeout_seconds`
(3,600 by default) limits each wait for the next part of the answer, not the
whole answer. A request fails, and the run stops, only when no usable answer
comes back: the model refuses, its answer runs out of output tokens, or the
provider keeps returning errors. The run then raises a `ProjectionError` or a
`ProviderError`, and the command exits with code 1:

```text
Projection window section:u-p0000-001, projector: the model used all 128,000 output tokens before finishing its answer. Raise advanced.projection.max_output_tokens, or lower advanced.projection.effort.
```

The other windows' requests stop too. Answers already saved in `projection/`
stay, so the next run asks only for the windows that have none. Each request
holds `advanced.projection.max_output_tokens` (128,000 by default) output tokens
against `max_cost` until its answer comes back. See
[Set a spending limit](../costs/#set-a-spending-limit).
