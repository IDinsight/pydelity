---
title: Fill the domain schema
description:
  Fill the domain schema with the document's content in domain.json, see what it
  leaves out in the coverage report, and choose when projection runs.
---

Projection is the step after the domain schema. It fills the domain schema with
the content of `document.json` and writes `domain.json`, which a program can
read without `document.json`. Each object in it says which places in the
document its content came from, with their pages. Projection also writes a
coverage report, `domain_coverage.json`. It lists the printed content that the
values in `domain.json` account for and the content they leave out. It also
lists the answers sent back because a copied string did not match the document,
and the fields that two answers gave different values.

Projection sends the document's text, not the PDF. Anything page extraction
missed or misread is missing or wrong here too, and the coverage report can't
show it. The model names the places it copies, and pydelity copies their text.
If you turn on projection's verifier, a second request reviews each answer and
can correct it.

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

The answer gave no dependent and no other text. The schema requires both lists,
so each gets its empty value, `[]`. After the merge, each property that the
schema requires and no answer gave gets the first of `null`, `[]` or an object
of such empty values that the schema allows there. A property that allows none
of them stays missing.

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

The root object, with the ID `[]`, need not cite a place. When it cites none of
its own, as in the tax form, its citations are those of the objects inside it.

The ID is the key path as JSON. It holds each property name from the root and,
for an item of an array, the values of the fields the array's `x-key` names.
Merging the same answers again gives the same IDs. A new proposal or a new
answer can change field names, grouping and IDs, so compare two independent runs
by their content and cited pages. An item told apart by the places it cites, as
in an array keyed by `"position"`, is named by its earliest identifying place,
as `{"$place": "u-p0042-003/r2"}`. An item with no key fields and no identifying
place is named by its position, as `{"$index": 0}`.
[How the answers are merged](#how-the-answers-are-merged) says which places
identify an item. When two items of one array get the same ID, such as two
records that one answer gives with the same key fields, each gets `"$n"`, its
position among them from 1. Pages count from 0, as in every pydelity file.

A place is a unit of `document.json`, in the reading flow or in the page
furniture, or a list entry, table row or table cell within one. A unit is named
by its ID, such as `u-p0003-007`, a list entry by its ID, such as
`u-p0003-007.2`, a row as `u-p0003-007/r2` and a cell as `u-p0003-007/r2/c1`.
Rows and cells count from 0.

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
  "fill": null,
  "plain": null,
  "plain_styles": [],
  "pointer": "/lines/0/number",
  "styles": [],
  "translation": null,
  "translation_plain": null,
  "translation_plain_styles": [],
  "translation_styles": [],
  "whole": false
}
```

With the `styles` setting on, each string also carries the styles of the printed
characters it copies or quotes, as runs in `styles`, with `start` and `end`
counted in Unicode code points from 0 in the string. A quote takes the styles of
the printed characters it matches. Its `fill` is the color behind the innermost
table cell or box that holds every place it cites, or `null` when that holder
has none. A string that copies a whole text also gets the runs of that text's
plain version and translation, in `plain_styles`, `translation_styles` and
`translation_plain_styles`. A copy of a bold label printed in a red cell, from a
run that also translated the document into French, reads:

```json
{
  "citations": [{ "pages": [9], "place": "u-p0009-014/r0/c1" }],
  "fill": "#f47a94",
  "plain": "LOW STOCK",
  "plain_styles": [
    {
      "bold": true,
      "color": null,
      "end": 9,
      "italic": false,
      "start": 0,
      "strikethrough": false,
      "underline": false
    }
  ],
  "pointer": "/stock_charts/0/rows/0/status",
  "styles": [
    {
      "bold": true,
      "color": null,
      "end": 9,
      "italic": false,
      "start": 0,
      "strikethrough": false,
      "underline": false
    }
  ],
  "translation": "STOCK FAIBLE",
  "translation_plain": "STOCK FAIBLE",
  "translation_plain_styles": [
    {
      "bold": true,
      "color": null,
      "end": 12,
      "italic": false,
      "start": 0,
      "strikethrough": false,
      "underline": false
    }
  ],
  "translation_styles": [
    {
      "bold": true,
      "color": null,
      "end": 12,
      "italic": false,
      "start": 0,
      "strikethrough": false,
      "underline": false
    }
  ],
  "whole": true
}
```

`value` holds only the strings' text. To use a style or fill, read the string
with the same `pointer` in `strings`. With `styles` off, every string has no
runs and no fill.

`report.html` shows the same in its Projection section: the number of windows,
objects, copied strings, missing or excluded components and review issues, what
the verifier did, the filled domain, a table of the windows with their checks
and answer files, a table of the objects with their schema nodes, cited places
and pages, the parts no value accounts for by section, the parts that values do
account for, the answers sent back for a copied string, and any conflicts. Cited
places link to their unit cards. See the
[domain.json reference](../../reference/domain-json/).

## The coverage report

`domain_coverage.json` compares `value` in `domain.json` with each printed part
of the reading flow in `document.json`. A part is covered when a value accounts
for it. A citation alone covers nothing.

An empty list of gaps means that every printed part of `document.json` reached
`domain.json`. It doesn't mean that the PDF was read completely or correctly.
Text that page extraction left out is not in `document.json`, so it never
reaches this report, and a misread word that was copied faithfully counts as
covered. The report also can't tell whether a value sits in the right field.
Where accuracy matters, compare the page files and `domain.json` with the PDF.
See
[Check the results against the PDF](../outputs/#check-the-results-against-the-pdf).

`support` lists the covered parts. Each entry gives the value's or record's JSON
Pointer (`pointer`), the `place`, its pages, the `component`, the characters
covered (`start` and `end`, counted from 0) and how they were covered (`basis`):

- `copy`: the value copies the place's whole text
- `quote`: the value quotes these characters
- `value`: the answer names this place as the value's source in `$supports`
- `record`: pydelity matched the value to a place its record cites

A `component` is one of these:

- `text`: words and numbers
- `mark`: a printed symbol, such as `✓`, `•`, `$` or `|`
- `prompt`, `value` or `options`: a form field's printed texts
- `checked`: the state of a checkbox or radio button, unchecked included
- `figure`: a picture
- `figure_link`: a picture's link to the table cell that holds it

How a value covers text depends on its type:

- A copy covers the place's whole text.
- A quote covers the characters it matches, so a quoted table row covers its
  cells.
- A number, a boolean or an ordinary string covers text only when its record
  cites the text, list entry or cell that prints it. A record that cites a whole
  table or row covers none of its cells this way.
- Numbers are compared by value, so `0,75` matches 0.75. Commas and periods can
  group thousands. Spaces never do.
- An ordinary string covers the words it shares with the place, in the same
  letter case.
- When the matching text occurs twice in a place, it is covered only if the
  answer says which one it used.

Some examples:

| Printed text                    | Value                                       | Listed as a gap         |
| ------------------------------- | ------------------------------------------- | ----------------------- |
| `Name: Rhodes, A.`              | the quote `Rhodes, A.`                      | `Name`                  |
| `Total fee: 250 pesos`          | `250`                                       | `Total fee` and `pesos` |
| `$40`                           | `40`                                        | `$`                     |
| `2.500`                         | `2500`                                      | `.`                     |
| `2.500`                         | `2.5`                                       | the whole text          |
| `3 May 2024`                    | `"2024-05-03"`                              | the whole text          |
| a table cell with `12`          | `12`, from a record that cites only the row | `12`                    |
| an unchecked box                | `false`, from a record that cites the field | the box's printed label |
| `Seeds bought ✓ Tools bought ✗` | two booleans, with citations only           | the whole text          |

A number with one separator and three digits after it, such as `2.500`, can mean
2500 or 2.5. pydelity counts it only as the thousands form, so a correct `2.5`
still shows a gap.

Each section's `places` lists the parts that no value covers. `text` is the
place's whole text, and `start` and `end` give the part, so one place can have
several entries. Each entry has one of five reasons:

- `left_out`: the notes leave its section, unit or box out, and `entry_reason`
  gives their reason
- `not_placed`: no entry of the notes places it, or its pieces lead to different
  places, which `destinations` lists
- `unknown_path`: its entry's `path` names no node of the domain schema
- `uncited`: it was sent to be filled, in the `window` named, and no value
  covers any part of the place
- `partly_cited`: it was sent to be filled, in the `window` named, and values
  cover other parts of the place

In the tax form, no value accounts for the total exemptions line in the
dependents' section:

```json
{
  "cell": null,
  "component": "prompt",
  "destinations": [],
  "end": 52,
  "entry_reason": null,
  "pages": [1],
  "path": "/properties/dependents/items",
  "place": "u-p0001-007",
  "reason": "uncited",
  "start": 0,
  "text": "15. TOTAL EXEMPTIONS FROM ITEMS 12, 13, AND 14 ABOVE",
  "window": "section:u-p0000-001"
}
```

Empty table cells, list entries' own markers and page furniture are not listed.
A symbol inside a text, such as `[X]`, a bullet in a table cell or a row of
leader dots, is listed unless a value copies or quotes it.

A picture in a table cell has two parts, the picture and its link to the cell. A
record that cites both covers them when one of its values equals the picture's
description. When a value describes the picture in other words, the answer has
to name the picture and its cell in `$supports`.

When two answers give one field different values, only the value that is kept
covers text. The text of the other is listed as a gap.

Each section the report lists a place for, other than a place the notes leave
out, is also a `section_uncited` issue on the review list, on the first page of
its first listed place. Nothing is sent back for it. Its `details` give the
section's heading `unit`, its `heading_path`, the listed `places` and their
`pages`, and each gap's component, characters and reason. The run's summary
names the step, page and check, such as `projection, page 2, section_uncited`.
`run.json` and `report.html` hold the message:

```text
  section_uncited: domain_coverage.json lists 12 places of the section '1040A U.S. Individual Income Tax Return (Less than $10,000 total income) > 14. DEPENDENTS OTHER THAN THOSE CLAIMED IN ITEM 13.' on page 2 that domain.json cites in part or not at all
```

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
holds the units sent of one top-level section of the outline, wherever the
reading order puts them, or the units sent before the first heading. So a record
and its parts, such as a chapter with its tables and boxes, go in one request,
whichever schema nodes the notes give them. A picture in a table cell goes in
its table's window. Units that the notes leave out, or that no entry places, are
not sent.

Page furniture, such as a running header, a page tab or a page number, is sent
only when its own entry in `parts`, or the entry of a box that holds it, places
it. Its section's entry doesn't, since a page tab's section is where its page
broke, not what it labels. Of the page furniture placed at one schema node, a
piece whose printed text repeats an earlier one's is not sent again. Pictures,
checkboxes and radio buttons are always sent.

An answer repeats the window's text, so a window holds at most half as many
printed characters as `advanced.projection.max_output_tokens`, 64,000 by
default. A top-level section with more is cut into several windows before the
headings of its sections, and a section with more on its own is cut between its
units. A unit is never cut. Windows don't depend on each other, so their
requests run at the same time, up to `advanced.projection.concurrent_requests`
(8 by default). They are sent, and their answers merged, in the reading order of
each window's first unit of the reading flow.

Each request carries pydelity's instructions, your
`advanced.projection.instructions`, the answer form and the window's text. The
window's text starts with its ID: `section:` and the ID of its top-level
section's heading unit, or `before_first_heading`, with `#1`, `#2` and so on
added when the section is cut. Next, a cut window says which of its section's
windows it is. Then come the boxes that hold its units, its context and its
units in reading order. The context is the headings above the window's first
unit that the window doesn't hold, then the page furniture printed on the
window's pages. So a window that goes on with a section cut in two still has
that section's headings. The tax form has one top-level section, so one window
holds the whole form. Shortened to its first units, its text reads:

```text
Projection window section:u-p0000-001.
Boxes and additional picture ancestry, metadata only.
none
The window's context, the headings above its first unit, then the page furniture printed on its pages, one per line:
none
The window's units in reading order, one per line:
{"unit": "u-p0000-001", "kind": "text", "role": "heading", "label": "Heading", "pages": [0], "text": "1040A U.S. Individual Income Tax Return (Less than $10,000 total income)", "section_path": [], "outline": {"status": "node", "parent": null}, "node": "/properties/lines/items"}
{"unit": "u-p0000-002", "kind": "text", "role": "heading", "label": "Heading", "pages": [0], "section": "u-p0000-001", "text": "1965", "section_path": ["u-p0000-001"], "outline": {"status": "left_out", "reason": "The tax year printed beside the form's title. It heads no section."}, "node": "/properties/lines/items"}
{"unit": "u-p0000-003", "kind": "field", "role": "body", "label": "Form item", "pages": [0], "section": "u-p0000-001", "field_type": "text", "prompt": "1. Name (If a joint return of husband and wife, use first names and middle initials of both)", "section_path": ["u-p0000-001"], "node": "/properties/lines/items"}
```

Each unit is one line of JSON with its ID, kind, role, label, pages, the box and
section it sits in, and its printed content. `node` is the JSON Pointer of the
schema node its entry in the notes gives, left out when that is the root. Each
list entry, table row and cell carries its place. `section_path` lists the
headings above the unit. A heading's `outline` says whether it starts a section
or was left out of the outline, and why. A form field has its `field_type`, and
a checkbox or radio button its state as `checked`. A cell names the pictures in
it, and a picture names its cells. A table lists the handwriting that runs
across its cells in `readings`. A line of page furniture has `artifact` as its
`role`. The text is the text as printed. A figure's line also gives its
description, which says what the figure shows. The description isn't printed
text, so it can fill a field that describes the figure but is never copied or
quoted. The request holds no PDF, page images, plain versions, translations or
LaTeX of formulas. So new plain versions or translations don't change what is
sent.

With the `styles` setting on, each printed text in a line also has its styled
stretches, and each table cell and box the color behind it as `fill`, as in the
domain schema's [evidence pack](../domain-schema/#what-is-sent). The
instructions tell the model to cite the place whose style or fill gives a value,
and that a copy or quote gives only the printed text. So the projector can fill
a field that holds what a style or fill means, such as a level of urgency, from
the color of the row that shows it.

The answer form is the domain schema rewritten for the model. Each object gets a
citation property, `$cites`, that lists the places its values come from. Each
string marked `"x-verbatim": true` becomes a choice of `{"copy": "<place>"}`,
for the whole printed text of one place, or
`{"quote": "<text>", "from": ["<place>", ...]}`, for part of the places' text. A
third choice,
`{"reading": {"table": "<unit>", "ordinal": 0}, "quote": "<text>", "from": ["<cell>", ...]}`,
copies handwriting that runs across table cells. Annotations whose names start
with `x-` are left out. Your schema file and the notes stay as they are. The
model's answer for the first window gives line 1 like this:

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

An object can also carry `$supports`, which says which place or mark gives one
of its values. The model uses it when the citations leave that unclear, as when
one line prints several check marks:

```json
{
  "$cites": ["u-p0001-004"],
  "$supports": [
    {
      "pointer": "/seeds",
      "place": "u-p0001-004",
      "text": "✓",
      "occurrence": 0
    }
  ],
  "seeds": true
}
```

`pointer` is the value's JSON Pointer within the object, and `occurrence` counts
from 0. An entry can also give `checked` for a form field's state, or `cell` for
the table cell that holds a picture. When your schema already has a property
named `$cites` or `$supports`, the answer form uses another name.

pydelity turns each copy into its place's printed text and keeps each quote as
given. `value` in `domain.json` holds none of these forms or properties.

Each answer fills the schema from its root object. Each unit's content goes at
the node its line names, inside the records that hold that node. A window that
goes on with a record from an earlier window, such as a long section cut in two,
gives that record again with its key fields and cites its heading from the
context. pydelity merges all the answers into one tree, so no request waits for
another.

A heading printed above a list or table can have a field of its own on the
object that holds the list or table, as a proposal gives it. See
[Make the domain schema](../domain-schema/#text-printed-more-than-once-and-headings-of-lists-and-tables).
When the notes place the heading inside the list or table and that field is a
string marked `"x-verbatim": true`, the answer copies or quotes the heading in
that field, cites it there, and puts it in no item of the list. A heading field
of another type, which your own schema may have, isn't filled this way.

pydelity's instructions also say how to fill table rows and bulleted text. A
table row given as a list of cells has one cell for every column, left to right,
so each value sits under its own column headers. An empty cell is `null`, never
left out. A cell that spans several columns or rows repeats its text in every
column and row it covers, in header rows and body rows alike, and a row whose
only cell spans the whole table stays one cell. When an array of strings is
filled from a list or from bulleted lines in a table cell, each entry or line is
its own quote. Symbols printed in the text are kept.

## How an answer is checked

Code checks every answer with four checks, in this order:

- `shape`: every value fits the answer form, with its types, `enum`, properties,
  items, `anyOf` and the copy, quote and reading forms, and each `$supports`
  entry names one of its object's own values. `required` doesn't hold, since a
  window gives only what it prints and the merge completes each record. Each
  item of an array keyed by fields still gives those fields. An item of any
  other array that cites one of the window's units or headings gives each
  required property that can't be `null`, `[]` or an empty object, such as a
  required string. An item identified by a heading that another window also
  holds is exempt, since that window can complete it. A missing key field, or a
  missing required property under this rule, is a failure that is not strict, so
  the model can keep its answer where the window's text shows it is right.
- `places`: every place the answer names exists in `document.json` and is in the
  window or its context, page furniture included. A mark or field state named in
  `$supports` is really there.
- `citations`: every object other than the root cites at least one place.
- `verbatim`: a copy names a place that prints one text, and a quote is word for
  word in the printed lines of the places it cites.

The `verbatim` check compares the texts after Unicode NFC normalization, with
all whitespace left out. A quote may give a cited list entry's own marker, the
one `document.json` records, or leave it out. Any other symbol is part of the
text, a bullet printed inside a table cell included. A quote may be a leading
number such as `3.1` of `3.1 GRADE R`. Case and punctuation count. A reading
gives its whole recorded text and names its cells in order.

An answer that repeats a field name, or gives a number that can't be saved
exactly, is sent back too. Gaps in coverage are found after all the answers are
merged, so nothing is sent back for them.

An answer that fails a check goes back to the model with its failures listed, up
to `advanced.projection.check_retries` times (2 by default). An answer that
gives again only `shape` failures that are not strict is kept with no further
request. See
[When an answer fails a check](../models-and-providers/#when-an-answer-fails-a-check).
Each failure of the kept answer goes on the review list with `projection` as its
step. The JSON Pointer in the message in `run.json` locates the value in the
answer:

```text
  verbatim: at /lines/3/prompt, the quote "Check one: (a) Single" is not word for word in the printed lines of its places, ["4. Check one: a. Single"]. Quote the text as printed, or cite the places it comes from
```

An answer that cites none of its window's units, or any place inside them, is
not sent back. It goes on the review list as a `window_uncited` issue, and the
coverage report lists the window's units that no other answer cites. If the
model answered `null` for the tax form's one window, the issue would read:

```text
  window_uncited: the answer for section:u-p0000-001 cites no place in the window's 31 units
```

Projection's verifier is off by default. Turn it on with `verify` (`--verify`)
for every step, or with `advanced.projection.verify` for projection only. It
reviews each window's answer, and its correction is used when it passes every
check. A correction that fails one goes back to the verifier, up to
`advanced.projection.check_retries` times. Otherwise the answer is used, and
each problem the verifier found goes on the review list. Each review sends the
window's text again with the answer, so the verifier costs about as much as
projection's own requests, or more. Turning it on later reviews the saved
answers and asks for no new ones. See
[Review answers with a verifier](../verifiers/).

## How the answers are merged

pydelity merges the answers in window order, which follows the reading order,
and decides no content:

- Objects at the same place in the tree are one object, and their properties
  merge.
- Two items that one answer gives are never one item, since only the model can
  tell two records with the same key fields from one record given twice. Items
  from different answers can be one item, by the rules below.
- In an array whose `x-key` names fields, records from different answers whose
  key fields are equal are one item. Text keys are compared after Unicode NFC
  normalization, with each run of whitespace as one space and none at the ends.
  When one answer gives two records with the same key fields, both are kept. A
  record from a later answer joins the first of them that holds no record of its
  own answer. The array's items are told apart by key fields only when every
  schema node that describes the array gives the same `x-key`, such as when the
  record holding it fits several `anyOf` choices.
- The items of any other array, such as one keyed by `"position"`, are told
  apart by their identifying places. These are the places an item cites in its
  window's units, or among the headings of its window's context, that no other
  item of the array in its answer cites. Page furniture never identifies an
  item, since two records on one page can cite the same page tab. Items from
  different answers whose identifying places overlap, such as the same table
  row, are one item. So a record that a later window goes on with joins the
  earlier window's record through the heading both cite.
- Two lists of plain values, with no objects in them, are combined: the earlier
  list, then each value of the later one that it doesn't already hold. Each
  value of the earlier list matches at most one of the later list's, so an empty
  list and `["a", null, null]` combine to `["a", null, null]`. Two equal strings
  copied word for word are one value only when they come from the same places.
- `null` and a value for one field are one value, and the value is kept.
- When two answers give one field different values, the earliest window's value
  is kept. A `values_differ` issue on the review list names the object, the
  field and each value with its window and citations, and the coverage report
  lists it under `conflicts` and the text of each value that isn't kept as a
  gap.
- The items of each array follow the reading order of the first unit of their
  own window that each cites. A heading of the window's context, or a page tab
  the window doesn't hold, doesn't move an item. Items that start in the same
  unit, such as the rows of one table or the entries of a table of contents
  printed in two columns, keep the order the model gave them, or window order
  when they come from different answers. An item that cites nothing, such as
  `null` for an empty table cell, sorts with the nearest item before it that
  cites something, or with none, with the first item after it that does.

Then each required property that no answer gave gets its empty value, and
`value` is checked against the domain schema. Each part that doesn't fit is a
`domain_invalid` issue, and `domain.json` is written anyway. The tax form's
proposal requires each line's `prompt`, a string that can't be empty. If a
window gave line 1 with only its number, the issue would read:

```text
  domain_invalid: at /lines/0, the object has no "prompt"
```

This check also gives each object its schema node, `schema_path`.

The key fields of a record must be printed in the window or its context.
Otherwise each window may give the record a different key, and it stays two
records. See the [projection checks](../../reference/projection-checks/) for
each rule in full.

## What it costs

Before a run spends anything, its cost estimate counts one request for each
window with no saved answer. Every window sends pydelity's instructions, yours
and the answer form alike, so the provider serves them from its prompt cache
once the first requests have run. The estimate prices them at the model's input
price for the first `advanced.projection.concurrent_requests` windows, and at
its cache-read price for the others. It prices each window's own text at the
input price, and an answer of one output token for each printed character of the
window, plus 1,150, up to `max_output_tokens`. For the tax form, once its notes
were made, the estimate was about $0.11 for up to 3 requests, one window and its
two check retries:

```text
Projection cost estimate: about $0.11 (up to 3 requests to anthropic:claude-opus-5-5)
```

With projection's verifier on, it was about $0.24 for up to 6 requests. See
[Estimate the cost](../costs/#the-estimate).

## Answers are saved

Each window's answer is saved in `projection/` as soon as it is accepted. The
next run reuses it while these are unchanged:

- the PDF, and whether
  [recovery](../page-extraction/#covered-and-concealed-content) is on
- the window's text as sent, with its ID, printed text, figure descriptions,
  context, boxes, outline details and schema nodes
- the answer form
- projection's model, `check_retries`, `effort`, `max_output_tokens` and
  instructions
- the projection instructions built into pydelity, which a newer release may
  change

pydelity also checks each saved answer again. One with a strict failure that
wasn't found before is asked for again.

An edit to the schema or the notes changes the answer form or the windows, and
the windows it affects ask again. A new `max_output_tokens` can cut the windows
differently, and asks again for every window. New plain versions or translations
change nothing that is sent. The next run copies them into `domain.json`'s
`strings` with no request. `domain.json` and the coverage report are reused as
they are when nothing they depend on changed. Otherwise they are merged again
from the saved answers.

When an `overwrite` run reaches projection, it deletes the answer files it wrote
in `projection/` and asks again. With the pause on, an `overwrite` run pauses
after its new survey and doesn't reach projection, so add `--no-pause`
(`pause=False` in Python).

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
stay, so the next run without `overwrite` asks only for the windows that have
none. Each request holds `advanced.projection.max_output_tokens` (128,000 by
default) output tokens against `max_cost` until its answer comes back. See
[Set a spending limit](../costs/#set-a-spending-limit).
