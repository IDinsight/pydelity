---
title: Make the domain schema
description:
  Have the model propose a JSON Schema for the PDF's content, edit it or give
  your own, and see what is sent and how each answer is checked.
---

The domain schema is the step after assembly, or after translation when
`translate_to` is set. It makes a JSON Schema for the PDF's content: the kinds
of record the document holds and their fields. It also says where the content of
`document.json` goes in the schema. Each section of the outline, and the text
before the first heading, gets the part of the schema it fills or a reason to
leave it out. A table, list or box that fills a different part from its section
gets a place of its own.

With no schema of yours, the model proposes one. Two proposals for the same PDF
can differ in their record types, field names and grouping, also with the same
settings. If a program depends on fixed names, give your own schema or keep an
edited proposal. With your own schema, pydelity checks it and the model maps the
document to it. If you turn on the domain schema's verifier, a second request
reviews each answer and can correct it. Projection, the step after it, fills the
schema with the document's content. See
[Fill the domain schema](../projection/).

## Run it

Unless you turn it off, every run goes on to the domain schema once
`document.json` is written:

```sh
pydelity document.pdf
```

In Python, `apropose_schema()` runs every step the domain schema needs first,
like `aassemble()`, and returns the notes:

```python
import pydelity

notes = await pydelity.apropose_schema("document.pdf")
print(notes.domain_schema)
```

Outside async code, use `pydelity.propose_schema()`. Both return `None` when a
page has no current page file, as `assemble()` does.

## What you get

The step writes three things to the output folder:

- `schema_proposed.json`: the proposed schema alone, ready to open, edit or use
  elsewhere. It is written only for a proposal.
- `schema_notes.json`: the schema in use, where it came from, where the
  document's content goes in it, the checks on the model's answer, and the
  step's review issues.
- `schema/`: the model's answers, as `schema/proposal-<16 hex digits>.json` or
  `schema/mapping-<16 hex digits>.json`.

A proposal for a two-page tax form has a `dependents` property for its table of
dependents, among others:

```json
{
  "dependents": {
    "type": "array",
    "description": "The dependents listed in the form's table.",
    "x-key": ["name"],
    "items": {
      "type": "object",
      "properties": {
        "name": { "type": "string", "x-verbatim": true },
        "relationship": { "type": ["string", "null"], "x-verbatim": true }
      },
      "required": ["name", "relationship"],
      "additionalProperties": false
    }
  }
}
```

`schema_notes.json` places the content with three kinds of entry. They name a
schema node by its JSON Pointer, in which `""` is the root.

Each section in `sections` names its heading unit in `document.json`, the
printed headings from the top of the outline down to it, and the JSON Pointer of
the schema node its content fills:

```json
{
  "heading_path": [
    "1040A U.S. Individual Income Tax Return (Less than $10,000 total income)",
    "14. DEPENDENTS OTHER THAN THOSE CLAIMED IN ITEM 13."
  ],
  "path": "/properties/dependents/items",
  "reason": null,
  "unit": "u-p0001-005"
}
```

A section left out has `path` set to `null` and a `reason`. pydelity's
instructions let the model leave a section out only when it prints nothing worth
keeping beyond its heading, such as a blank page for notes, or when your
instructions ask to leave it out. Text that helps a reader find their way, such
as a table of contents, is worth keeping. Each section a proposal or mapping
leaves out is also a `section_left_out` issue on the review list, on the
section's first page. Its message names the section by its heading path, its
pages and the model's reason. Nothing is sent back for it.

`before_first_heading` places the text before the outline's first heading, such
as a cover or a masthead, with a `path` or a `reason` in the same way. It is
`null` when the document has no such text. When the outline has no sections, it
places all the document's text.

`parts` lists each unit or box whose content fills a different part of the
schema from its section, named by its ID in `document.json`. A unit is a
paragraph, list, table, figure, form field, piece of code or formula. A table or
box without a heading of its own often needs an entry here. pydelity adds the
pages the unit or box is on and the printed headings of the section it sits in.
In this example, a proposal for the tax form sends the declaration that starts
"Under penalties of perjury" to `other_text` rather than with the dependents:

```json
{
  "heading_path": [
    "1040A U.S. Individual Income Tax Return (Less than $10,000 total income)",
    "14. DEPENDENTS OTHER THAN THOSE CLAIMED IN ITEM 13."
  ],
  "id": "u-p0001-010",
  "pages": [1],
  "path": "/properties/other_text"
}
```

A unit goes where the most specific entry puts it. A section's heading goes with
its section. Any other unit goes where its own entry in `parts` puts it, or else
where the innermost box that holds it and has an entry in `parts` puts it, or
else where its section's entry puts it. For a unit before the first heading,
that last entry is `before_first_heading`. A unit whose section is left out goes
nowhere unless it, or a box holding it, has an entry in `parts`.

A unit made from pieces on several pages follows the boxes on each page. When
its pieces lead to different places, or a box link is broken before any entry is
found, the unit isn't placed unless it has an entry of its own. Page furniture
goes only where its own entry or a box's entry puts it.

`report.html` shows the same in its Domain schema section: where the schema came
from, what the verifier did, the schema, a table of every entry with its place
in the schema or the reason it is left out, and the model's answer. See the
[schema_notes.json reference](../../reference/schema-notes-json/).

With the pause on, a run in which the domain schema wrote a new proposal or
mapping then stops before projection, so you can check the schema first. See
[Check the domain schema first](../projection/#check-the-domain-schema-first).

## Text printed more than once, and headings of lists and tables

When the model proposes a schema, pydelity's instructions ask it to give some
printed text a field of its own, so that projection's answers don't have to fill
one field with different texts:

- When the PDF prints the same content in more than one language, each language
  gets its own field for every text printed in it, such as one field per
  language named for its language. This holds for every field, list and record,
  not only for titles, so no field holds the text of two languages. Languages
  share one record only when they are printed inside one top-level section. A
  language printed in a top-level section of its own, such as a chapter printed
  once in each language, gets its own record or object, since projection may
  fill separate sections in separate requests and can't pair their records.
- Where a record gives a text one field per language, such as a heading, a
  title, a label, a table cell or a figure's text, it also gives a field for the
  whole text as printed. It is for text whose languages can't each be copied as
  one unbroken stretch, such as lines that alternate between languages. Only
  that field may hold more than one language, and its description says to fill
  it only when the fields per language can't hold the text.
- When the PDF prints one value in more than one place, the field's description
  says which printed place fills it and whether a printed label before or around
  the value is part of it. The value still has a field in each record type it
  belongs to, such as a label printed on each page of a record and again in an
  overview table.
- A heading printed above a list or table gets a string field marked
  `"x-verbatim": true` on the object that holds the list or table, outside its
  items, so no item has to hold the heading. A heading that already fills a
  field outside the items, such as the title of the record that holds the list,
  gets no second field. A heading whose section prints text of its own before
  its list, table or subsections, such as an introduction, stays the title of a
  record of its own.

The instructions also ask for these:

- A table row gives one cell per column, left to right, so each value sits under
  its column's headers. An empty cell is `null` and is never left out. A cell
  covered by a spanning cell repeats that cell's text. A row whose only cell
  spans the whole table, such as a group label, stays one cell, as
  [projection's instructions](../projection/#what-is-sent) also say. The
  description of the rows or their cells states each of these rules, the
  full-width row included, so that projection fills them this way.
- A section that mixes paragraphs, lists or tables keeps them in one array in
  printed order. Each item is a block with a string field that names its kind,
  such as paragraph, list or table, and fields for its content.
- Handwriting that runs across table cells gets one field for the whole answer
  and separate fields for the printed options and their states. Pictures in
  table cells get records of their own.
- The printed prompt of a form field, such as a numbered line's label or "Sign
  here", is content. Each fill-in field gets a field for its printed prompt next
  to the field for its value, so a blank form keeps its prompts.

The proposal's verifier follows the same rules. The model decides the schema, so
no check tests them. Projection fills a heading's field with the heading's text.
See [What is sent](../projection/#what-is-sent). These rules apply only to a
proposal, since a mapping never changes your own schema.

## Check the document first

With the pause on, a run in which assembly asked the model for a decision, a
chain or the outline stops before the domain schema. Its summary ends like this:

```text
Paused after assembly wrote a new document. Check document.json and report.html, then run pydelity again to make the domain schema, or pass --no-pause (pause=False in Python) to run every step at once.
```

With `translate_to` set, that run stops before translation instead, and a run in
which translation made new translations stops before the domain schema. Check
the document, then run the same command again. To run every step without
stopping, use `--no-pause` (`-np`), `pause: false` in a config file or
`pause=False` in Python. `apropose_schema()` never pauses.

## Stop at document.json

To skip the domain schema and projection, use `--document-only` (`-do`),
`document_only: true` in a config file or `document_only=True` in Python:

```sh
pydelity document.pdf --document-only
```

The run then ends once `document.json` is written, and translated when
`translate_to` is set. Its cost estimate leaves the domain schema and projection
out. A later run without the setting goes on to the domain schema and reuses the
rest. To stop once the domain schema is made instead, use `--schema-only`. See
[Stop at the domain schema](../projection/#stop-at-the-domain-schema).

## Edit the proposed schema

Open `schema_proposed.json` in an editor, change it and save it. The next run
sees that the file is no longer the schema pydelity proposed and uses it as your
schema. It checks the file before any request, then the model maps the document
to it. Its summary line names the schema as edited:

```text
schema completed (edited schema; 2 sections mapped, 0 left out; 0 units and boxes placed on their own; 0 issues)
```

The report gives the source as "edited by you in schema_proposed.json". Runs
without `overwrite` never write to an edited file, so your edit stays through
them, also when the document changes. To drop your edit, delete the file. The
next run writes the proposal again, with no request when its answer is still
saved in `schema/`. To replace your edit with a new proposal, rerun with
`--overwrite --no-pause` (`overwrite=True, pause=False` in Python) and every
page selected. This redoes every step. See
[Redo everything](../reruns/#redo-everything) and, before you do,
[Keep your edit when you use overwrite](#keep-your-edit-when-you-use-overwrite).

pydelity records the last schema it wrote to `schema_proposed.json` in
`current.json`. The file counts as your edit when its content differs from that
record, apart from spacing and key order. Setting the file back to an earlier
proposal, or undoing the verifier's correction, is therefore an edit too.
Deleting `schema/` doesn't turn an unedited file into an edit. The next run asks
for a new proposal and replaces the file.

An edit belongs to the PDF it was made for. If the file was edited and the
folder is then used for another PDF, or `current.json` is missing, the run stops
before any request:

```text
Cannot confirm that schema_proposed.json belongs to this PDF and recovery setting. Select a schema explicitly or choose a separate output folder. Copy schema_proposed.json outside the output folder before using overwrite. With overwrite on and no schema supplied, pydelity replaces any edits when it writes the new proposal, even if a later step fails. To request a new proposal here, use --overwrite --no-pause.
```

To use the file for this PDF, copy it out of the output folder and name the copy
with `--schema`. To get a proposal for this PDF, move the file out and run again
with `overwrite` off. That run reuses any survey and page files that still fit.
If the folder's other results are there but `current.json` is missing,
`--overwrite` can't replace them, so set a new `output_dir`.

To keep an edit safe from `overwrite` and from other PDFs, copy it to a file
outside the output folder and set `schema` to that file. With
[recovery](../page-extraction/#covered-and-concealed-content) on, the step reads
and writes a separate `schema_proposed.json` in `recovered/<SHA-256>/`, so an
edit to one file doesn't change the other.

An edited file that is not valid JSON, or that fails a check, stops a run that
would use it as the schema. Nothing is sent, and the file stays as it was. Runs
with `document_only`, `schema` or `overwrite` set don't read it, so it doesn't
stop them. The command exits with code 2:

```text
The domain schema in /path/to/pydelity-output/document/schema_proposed.json cannot be used: 1 validation problem. Failed checks: keywords.
This run left your edit unchanged. Copy schema_proposed.json outside the output folder before using overwrite. With overwrite on and no schema supplied, pydelity replaces any edits when it writes the new proposal, even if a later step fails. To go on, fix the file, delete it to drop your edit, or rerun with overwrite and the pause off (--overwrite --no-pause), which redoes every step.
```

The command leaves out the details, since they can quote your schema.
[Use your own schema](#use-your-own-schema) shows how to get them.

- **To keep your edit**, fix the file and run again with `overwrite` off.
- **To go back to the proposal**, delete the file, or move it out of the output
  folder if you may want it later. Then run again with `overwrite` off. This
  costs nothing when the proposal is still saved in `schema/` and the document
  hasn't changed.
- **To pay for every step again and get a new proposal**, copy the file out of
  the output folder first. Then rerun with `--overwrite --no-pause` and every
  page selected.

### Keep your edit when you use overwrite

An `overwrite` run that reaches the domain schema writes its new proposal over
your edited `schema_proposed.json` as soon as the proposal is ready. Projection
comes after that. What is in the file when a run ends early depends on where it
ended:

| The `overwrite` run                                             | `schema_proposed.json`      |
| --------------------------------------------------------------- | --------------------------- |
| Paused after its new survey, because the pause is on            | Still holds your edit       |
| Covered only some of the pages                                  | Still holds your edit       |
| Stopped or failed before the new proposal was written           | Still holds your edit       |
| Stopped or failed after the new proposal, such as in projection | Holds the new proposal only |

A run that fails in the domain schema and one that fails in projection both exit
with code 1, so open the file to see what it holds. pydelity keeps no copy of an
edit it replaced.

With `overwrite` on, a new proposal needs every page extracted in the same run.
If `pages` leaves some out, you pay for the survey and the selected pages and
get no new proposal. Leave out `--pages`, and remove `pages` from your config
file or pass `pages=None` in Python. When `pages` is set, both errors above say
this too. If you have already paid for such a run, don't repeat it. Fix the
file, or move it out of the output folder, and run with `overwrite` off and
every page selected. That run reuses the survey and the pages you paid for.

Copy your edit out of the output folder before you use `overwrite`. To go on
using it, name the copy with `--schema`:

```sh
cp pydelity-output/document/schema_proposed.json my_schema.json
pydelity document.pdf --overwrite --no-pause --schema my_schema.json
```

With `schema` set, pydelity asks for no new proposal and changes neither the
copy nor the edited file. You can also leave the first results alone and set a
new `output_dir`.

If the run stops or fails, leave `overwrite` off on the next one. That run uses
the schema you name with `--schema`, or otherwise whatever
`schema_proposed.json` then holds, your edit or the new proposal. If the file
still holds your edit and you want a new proposal, move it out of the output
folder or delete it first. See
[After an overwrite run that stopped or failed](../reruns/#after-an-overwrite-run-that-stopped-or-failed).

## Use your own schema

Name a JSON file with `--schema` (`-s`), `schema` in a config file or
`schema="my_schema.json"` in Python:

```sh
pydelity document.pdf --schema my_schema.json
```

A path in a config file is relative to the config file. pydelity checks the file
before any request, then the model maps the document to it, with the same three
kinds of entry as a proposal. pydelity never writes to your file. While `schema`
is set, the domain schema doesn't use `schema_proposed.json`, and an `overwrite`
run removes it only if pydelity wrote it. The summary line names the schema as
yours:

```text
schema completed (user schema; 2 sections mapped, 0 left out; 0 units and boxes placed on their own; 0 issues)
```

### Write a schema

A domain schema uses a small part of JSON Schema that every provider accepts.
This schema for a school report passes the `keywords`, `keys` and `verbatim`
checks, the ones a user schema gets:

```json
{
  "type": "object",
  "description": "A school's end-of-term report.",
  "properties": {
    "grades": {
      "type": "array",
      "description": "One row of the grades table for each subject and term.",
      "x-key": ["subject", "term"],
      "items": {
        "type": "object",
        "properties": {
          "subject": { "type": "string", "x-verbatim": true },
          "term": { "type": "string", "enum": ["Term 1", "Term 2", "Term 3"] },
          "score": { "type": ["number", "null"], "x-units": "percent" },
          "comment": { "type": ["string", "null"], "x-verbatim": true }
        },
        "required": ["subject", "term", "score"],
        "additionalProperties": false
      }
    },
    "attendance": {
      "type": "array",
      "description": "One row of the attendance table for each week, in the order printed.",
      "x-key": "position",
      "items": {
        "type": "object",
        "properties": {
          "days_present": { "type": "integer" },
          "days_absent": { "type": "integer" }
        },
        "required": ["days_present", "days_absent"],
        "additionalProperties": false
      }
    }
  },
  "required": ["grades", "attendance"],
  "additionalProperties": false
}
```

Follow these rules:

- The root is an object, with `"type": "object"`.
- Use only the keywords `$defs`, `$ref`, `additionalProperties`, `anyOf`,
  `description`, `enum`, `items`, `properties`, `required` and `type`. Other
  keywords, such as `title`, `$schema`, `format`, `pattern`, `const` or
  `minItems`, are refused. Put what they would say in a `description` or an
  annotation instead.
- `additionalProperties` is only `false`. `$ref` is `#` or `#/$defs/<name>`, and
  `$defs` is only at the root. `required` names properties of the same node.
- Give every array of objects `x-key`, which says how its objects are told
  apart. Use a list of the item fields that identify one object in the array, at
  least one, each a property of the items and in their `required`, such as
  `["subject", "term"]` above. When no field tells the objects apart, use the
  string `"position"`: they are told apart by where they sit in the document,
  such as the weeks of the attendance table above. No other node has `x-key`.
- Put `"x-verbatim": true` on each string copied word for word from the
  document. It goes only on a node whose `type` is `"string"`, or `"string"` and
  `"null"`.
- Annotations whose names start with `x-`, such as `x-units` above, are kept as
  they are. pydelity reads only `x-key` and `x-verbatim`.

Your schema need not have an `other_text` property. pydelity asks for one at the
root of every proposal, an array of objects with the `text` as printed and its
`kind`, for text that fits none of the record types. A proposal that still lacks
it after the retries is used, and the failure goes on the review list. Your
schema gets only the `keywords`, `keys` and `verbatim` checks. So its enum
values need not be printed in the document, its key fields can be any fields the
items require, and a record type need not be reached by an entry of the notes.

A file that breaks the rules stops the run before anything is sent, and the
command exits with code 2. It gives the number of problems and the checks that
failed:

```text
The domain schema in /path/to/bad_schema.json cannot be used: 3 validation problems. Failed checks: keywords, keys, verbatim.
```

In Python, the `ConfigError` lists each problem with its place, and a JSON
syntax error with its line and column. `print(error)` for the same file gives:

```text
The domain schema in /path/to/bad_schema.json cannot be used:
- keywords: at the root, "title" is not an accepted keyword. Use only "$defs", "$ref", "additionalProperties", "anyOf", "description", "enum", "items", "properties", "required", "type", and annotations whose names start with "x-"
- keys: at /properties/grades, the array of objects has no "x-key". Give it the item fields that identify an object in the array, each in the items' "required", or "position" when the items are told apart by where they sit in the document
- verbatim: at /properties/score, "x-verbatim" is only for strings: a "type" of "string", or of "string" and "null"
```

A file that isn't valid JSON, repeats a name in an object, or whose top level
isn't an object gets only that problem listed, because the other checks don't
run on it. Fix it, and the next run lists any others. See the
[domain schema checks](../../reference/schema-checks/) for each rule in full.

## Choose the model

The domain schema uses `anthropic:claude-opus-5-5` at effort `high` unless you
choose another model. The `model` setting (`--model`) chooses the model for
every step. To use a different model for the domain schema only, set
`advanced.schema.model` in a config file:

```yaml
advanced:
  schema:
    model: openai:gpt-6.2-astra
    effort: medium
```

The same model proposes or maps and, with the verifier on, reviews each answer.
Every request carries the PDF, so the model must read PDFs. See
[Choose a model](../models-and-providers/#choose-a-model).

## Tell the model about your PDF

Describe what the schema should hold in your own words in
`advanced.schema.instructions`, such as which records to make or a language
other than English for property names and descriptions. pydelity adds your text
to the domain schema's requests and to its verifier's:

```yaml
advanced:
  schema:
    instructions: >-
      Make one record per learning outcome. Keep each outcome's code as printed.
```

These instructions go to the domain schema only.

## What is sent

The proposal request carries the whole PDF, pydelity's instructions, your
`advanced.schema.instructions` and an evidence pack. pydelity makes the evidence
pack from `document.json`. It lists the outline's sections, then the boxes, then
every unit of the reading flow in reading order, then the page furniture, each
with its ID, kind, role, label, pages, section, the boxes around it on each page
and its content. A figure's line names the table cells that show it. The text is
the text as printed. The pack holds no plain versions, translations, positions
on the page or model answers.

With the `styles` setting on, each printed text in the pack also has its styled
stretches, each stretch's characters with only the styles it has, and each table
cell and box has the color printed behind it as `fill`. A row of a stock chart
reads:

```text
{"unit": "u-p0009-014", "kind": "table", "role": "body", "label": "Table", "pages": [9], "container": "c-p0009-c01", "section": "u-p0009-001", "header_rows": 0, "rows": [[{"text": "• Under 10 boxes", "col_span": 1, "row_span": 1, "figures": [], "fill": "#f47a94"}, {"text": "LOW STOCK", "styles": [{"text": "LOW STOCK", "bold": true}], "col_span": 1, "row_span": 1, "figures": [], "fill": "#f47a94"}, {"text": "Order today", "styles": [{"text": "Order today", "bold": true}], "col_span": 1, "row_span": 1, "figures": [], "fill": "#f47a94"}]], "section_path": ["u-p0009-001"], "paths": [{"page_index": 9, "container": "p0009-c01", "boxes": ["c-p0009-c01"], "status": "linked"}]}
```

The instructions then let a proposal give a field to what a style or fill means,
when the text doesn't say it, such as a level of urgency that a row's color
shows. Such a field holds a boolean, the color as `#rrggbb`, or a value the
document prints for it, such as the label a legend gives a color, and its
description says which style or fill it comes from. An enum still lists only
values the document prints as text. With `styles` off, the pack gives no
stretches or fills and the instructions don't mention them.

The mapping request, for a schema of yours, carries the same PDF and evidence
pack and your schema. Its answer gives the same three kinds of entry as a
proposal and never changes the schema.

The PDF goes as an upload to the domain schema's provider. It is the original
file, also when recovery is off, so it still holds any hidden or covered
content. The instructions tell the model to use only what the pages display. See
[Covered and concealed content](../page-extraction/#covered-and-concealed-content).
The step reuses the survey's upload, recorded in `uploads.json`, when both use
the same provider. When the provider rejects a request as longer than the
model's context window, the request goes again with the evidence pack and no
PDF. The pack already holds every unit's printed text, so the model still gets
the whole document's content, but not how its pages look. A `pages_as_text`
issue on the review list names the request's role, `proposer`, `mapper` or
`verifier`, and says that it saw the pages as text. When even the request with
no PDF is too long, the run stops with a `SchemaError`. A PDF the provider
rejects for its file size or page count stops the run with a `ProviderError`.
See [Large PDFs](../models-and-providers/#large-pdfs).

## How an answer is checked

Code checks every proposal with ten checks, in this order:

- `keywords` and `keys`: the rules for writing a schema above
- `printed_keys`: each key field holds a value the document prints. It has a
  `type`, can't be `null`, and has `"x-verbatim": true` or an `enum`. A key the
  model numbers or words itself, such as a sequence number or a figure's
  description, fails, since two readings of the same items could give it
  differently.
- `verbatim`: the rule for `x-verbatim` above
- `enums`: every string in an `enum` is printed in the document
- `other_text`: the root has `other_text`, and every `other_text` has its schema
- `sections`: each section of the outline is given once, with a path or a
  reason, and `before_first_heading` is given when the document has text before
  its first heading, and is `null` otherwise
- `parts`: each entry in `parts` names a unit or box of `document.json` other
  than a section's heading, and none is named twice
- `paths`: each entry's path is the JSON Pointer of a schema node
- `reach`: every record type is reached by an entry. A record type is the
  objects of an array of objects, or an object among the root's properties, such
  as a cover, apart from `other_text`. An entry reaches it when its path is at
  the record type or its array, inside it, or at a record type that holds it. A
  path to the root reaches none.

A mapping gets the `sections`, `parts` and `paths` checks. The `enums` check
compares text after Unicode NFKC normalization and case folding, with each run
of whitespace made one space, and passes a value that is part of one printed
text. So `Term 1` passes inside `Term 10`.

An answer that fails a check goes back to the model with its failures listed, up
to `advanced.schema.check_retries` times (2 by default). The `enums` and `reach`
failures are not strict, so an answer that gives them again, and no other
failure, is kept with no further request. See
[When an answer fails a check](../models-and-providers/#when-an-answer-fails-a-check).
Each failure of the kept answer goes on the review list with `schema` as its
step. The command's summary names the step and the check, such as
`schema, enums`. `issues` in `schema_notes.json`, `run.json` and the report hold
the message:

```text
  enums: at /properties/dependents/items/properties/relationship, the enum value "Daughter" is not printed in the document. Copy each enum value word for word from text printed in the document
```

See the [domain schema checks](../../reference/schema-checks/) reference.

The domain schema's verifier is off by default. Turn it on with `verify`
(`--verify`) for every step, or with `advanced.schema.verify` for the domain
schema only. It reviews each proposal or mapping, and its correction is used
when it passes every check. Otherwise the answer is used, and each problem the
verifier found goes on the review list. The verifier's request carries the PDF
again, so it about doubles the step's cost. Turning it on later reviews the
saved answer and asks for no new one. The report's Domain schema section says
whether a verifier reviewed the answer in use and whether it passed it, its
correction is used, or its problems are on the review list. See
[Review answers with a verifier](../verifiers/).

## Answers are saved

Each answer is saved in `schema/` as soon as it is accepted. The next run reuses
it while the evidence pack, the PDF, the domain schema's model, `check_retries`,
`effort`, `max_output_tokens` and instructions are unchanged, and for a mapping,
the schema. New translations or plain versions don't change the evidence pack,
so they don't ask again. A document assembled again with other content does. An
answer made with the evidence pack and no PDF is saved and reused the same way.
`schema_notes.json` is reused as it is when it matches, and a damaged one is
written again from the saved answer.

When an `overwrite` run reaches the domain schema, the step removes its own
`schema_proposed.json`, deletes the answer files it wrote in `schema/` and asks
again. Unless `schema` is set, an edited `schema_proposed.json` stays only until
the new proposal is written, and a failure after that doesn't bring it back. See
[Keep your edit when you use overwrite](#keep-your-edit-when-you-use-overwrite).
With the pause on, an `overwrite` run pauses after its new survey and doesn't
reach the domain schema, so add `--no-pause` (`pause=False` in Python). It
doesn't reach it with only some pages selected either.

The domain schema sends one request at a time. Its requests stream, so
`advanced.schema.request_timeout_seconds` (3,600 by default) limits each wait
for the next part of the answer, not the whole answer. A request fails, and the
run stops, only when no usable answer comes back: the model refuses, its answer
runs out of output tokens, or the provider keeps returning errors. The run then
raises a `SchemaError` or a `ProviderError`, and the command exits with code 1.
See
[When the domain schema fails](../models-and-providers/#when-the-domain-schema-fails).
