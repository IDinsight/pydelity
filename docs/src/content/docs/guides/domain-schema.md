---
title: Make the domain schema
description:
  Have the model propose a JSON Schema for the PDF's content, edit it or give
  your own, and see what is sent and how each answer is checked.
---

The domain schema is the step after assembly, or after translation when
`translate_to` is set. It makes a JSON Schema for the PDF's content: the kinds
of record the document holds and their fields. It also says, for each section of
`document.json`'s outline, which part of the schema the section's content fills,
or why the section is left out.

With no schema of yours, the model proposes one. With your own schema, pydelity
checks it and the model maps the outline to it. If you turn on the domain
schema's verifier, a second request reviews each answer and can correct it.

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
- `schema_notes.json`: the schema in use, where it came from, each section of
  the outline with its place in the schema or the reason it is left out, the
  checks on the model's answer, and the step's review issues.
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

Each section in `schema_notes.json` names its heading unit in `document.json`,
the printed headings from the top of the outline down to it, and the JSON
Pointer of the schema node its content fills:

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

A section left out has `path` set to `null` and a `reason`. `report.html` shows
the same in its Domain schema section: where the schema came from, the schema,
each section's place in it, and the model's answer. See the
[schema_notes.json reference](../../reference/schema-notes-json/).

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

To skip the domain schema, use `--document-only` (`-do`), `document_only: true`
in a config file or `document_only=True` in Python:

```sh
pydelity document.pdf --document-only
```

The run then ends once `document.json` is written, and translated when
`translate_to` is set. Its cost estimate leaves the domain schema out. A later
run without the setting goes on to the domain schema and reuses the rest.

## Edit the proposed schema

Open `schema_proposed.json` in an editor, change it and save it. The next run
sees that the file is no longer the schema pydelity proposed and uses it as your
schema. It checks the file before any request, then the model maps the outline
to it. Its summary line names the schema as edited:

```text
schema completed (edited schema; 2 sections mapped, 0 left out; 0 issues)
```

The report gives the source as "edited by you in schema_proposed.json". pydelity
never writes to an edited file, so your edit stays through later runs, also when
the document changes. To drop your edit, delete the file. The next run writes
the proposal again, with no request when its answer is still saved in `schema/`.
To replace your edit with a new proposal, rerun with `--overwrite --no-pause`
(`overwrite=True, pause=False` in Python), which redoes every step. With the
pause on, an `overwrite` run redoes the survey and pauses there, before the
domain schema, so your edit stays. See
[Redo everything](../reruns/#redo-everything).

pydelity tells its own file from an edit by comparing the file with the schema
kept from each proposal saved in `schema/`, apart from spacing and key order.
That is the verifier's correction when it was used, and otherwise the model's
schema. A file that matches none of them is an edit. So a file in which you undo
the verifier's correction by hand is an edit too.

This comparison has limits:

- If you set the file back by hand to an earlier proposal still saved in
  `schema/`, pydelity takes it for its own file and replaces it with the
  proposal for the current inputs. To keep an earlier proposal, copy it to
  another file and set `schema` to that file.
- Deleting `schema/`, or a proposal's answer file in it, leaves nothing to
  compare with. An unedited `schema_proposed.json` then counts as an edit from
  then on. Delete the file too, or rerun with `--overwrite --no-pause`.
- If a run is killed while it writes the verifier's correction of a saved
  proposal, the file can keep the model's schema. The next run then maps it as
  your edit and says so. Delete the file to get the correction back with no
  request.

An edited file that is not valid JSON, or that fails a check, stops every run
that includes the domain schema before anything is sent. The command exits with
code 2:

```text
The domain schema in /path/to/pydelity-output/document/schema_proposed.json cannot be used:
- not valid JSON at line 35, column 13: Expecting ':' delimiter
pydelity keeps an edited schema_proposed.json as your schema and never replaces it. To go on, fix the file, delete it to drop your edit, or rerun with overwrite and the pause off (--overwrite --no-pause), which redoes every step.
```

Deleting the file costs nothing when the proposal is still saved in `schema/`.
`--overwrite --no-pause` pays for every step again.

## Use your own schema

Name a JSON file with `--schema` (`-s`), `schema` in a config file or
`schema="my_schema.json"` in Python:

```sh
pydelity document.pdf --schema my_schema.json
```

A path in a config file is relative to the config file. pydelity checks the file
before any request, then the model maps the outline to it. pydelity never writes
to your file. While `schema` is set, the domain schema doesn't use
`schema_proposed.json`, and an `overwrite` run removes it only if pydelity wrote
it. The summary line names the schema as yours:

```text
schema completed (user schema; 2 sections mapped, 0 left out; 0 issues)
```

### Write a schema

A domain schema uses a small part of JSON Schema that both providers accept.
This schema for a school report passes every check:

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
    }
  },
  "required": ["grades"],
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
- Give every array of objects `x-key`: the item fields that identify one object
  in the array, at least one, each a property of the items and in their
  `required`. No other node has `x-key`.
- Put `"x-verbatim": true` on each string copied word for word from the
  document. It goes only on a node whose `type` is `"string"`, or `"string"` and
  `"null"`.
- Annotations whose names start with `x-`, such as `x-units` above, are kept as
  they are. pydelity reads only `x-key` and `x-verbatim`.

Your schema need not have an `other_text` property. pydelity asks for one at the
root of every proposal, an array of objects with the `text` as printed and its
`kind`, for text that fits none of the record types. A proposal that still lacks
it after the retries is used, and the failure goes on the review list. Your
schema gets only the `keywords`, `keys` and `verbatim` checks, so its enum
values need not be printed in the document.

A file that breaks the rules stops the run before anything is sent, with its
problems listed, and the command exits with code 2:

```text
The domain schema in /path/to/bad_schema.json cannot be used:
- keywords: at the root, "title" is not an accepted keyword. Use only "$defs", "$ref", "additionalProperties", "anyOf", "description", "enum", "items", "properties", "required", "type", and annotations whose names start with "x-"
- keys: at /properties/grades, the array of objects has no "x-key". Add "x-key" with the item fields that identify an object in the array, each in the items' "required"
- verbatim: at /properties/score, "x-verbatim" is only for strings: a "type" of "string", or of "string" and "null"
```

A file that isn't valid JSON, repeats a name in an object, or whose top level
isn't an object gets only that problem listed, because the other checks don't
run on it. Fix it, and the next run lists any others. In Python, the error is a
`ConfigError`. See the [domain schema checks](../../reference/schema-checks/)
for each rule in full.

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
pack from `document.json`. It lists the outline's sections, then every unit of
the reading flow in reading order, then the page furniture, each with its ID,
kind, role, label, pages, section and content. The text is the text as printed.
The pack holds no plain versions, translations, positions on the page or model
answers.

The mapping request, for a schema of yours, carries the same PDF and evidence
pack and your schema. Its answer gives each section of the outline its place in
the schema, or a reason to leave it out, and never changes the schema.

The PDF goes as an upload to the domain schema's provider. The step reuses the
survey's upload, recorded in `uploads.json`, when both use the same provider.
The request must fit in the model's context window: the PDF and the evidence
pack together. If the provider rejects it as too large, the run stops with a
`ProviderError`. See
[What is sent to the provider](../models-and-providers/#what-is-sent-to-the-provider).

## How an answer is checked

Code checks every proposal with seven checks, in this order:

- `keywords`, `keys` and `verbatim`: the rules for writing a schema above
- `enums`: every string in an `enum` is printed in the document
- `other_text`: the root has `other_text`, and every `other_text` has its schema
- `sections`: each section of the outline is given once, with a path or a reason
- `paths`: each section's path is the JSON Pointer of a schema node

A mapping gets the `sections` and `paths` checks. The `enums` check compares
text after Unicode NFKC normalization and case folding, with each run of
whitespace made one space, and passes a value that is part of one printed text.
So `Term 1` passes inside `Term 10`.

An answer that fails a check goes back to the model with every failure listed,
up to `advanced.schema.check_retries` times (2 by default). Then the last answer
is used, and each failure goes on the review list with `schema` as its step:

```text
  schema: enums: at /properties/dependents/items/properties/relationship, the enum value "Daughter" is not printed in the document. Copy each enum value word for word from text printed in the document
```

See the [domain schema checks](../../reference/schema-checks/) reference.

The domain schema's verifier is off by default. Turn it on with `verify`
(`--verify`) for every step, or with `advanced.schema.verify` for the domain
schema only. It reviews each proposal or mapping, and its correction is used
when it passes every check. Otherwise the answer is used, and each problem the
verifier found goes on the review list. The verifier's request carries the PDF
again, so it about doubles the step's cost. Turning it on later reviews the
saved answer and asks for no new one. See
[Review answers with a verifier](../verifiers/).

## Answers are saved

Each answer is saved in `schema/` as soon as it is accepted. The next run reuses
it while the evidence pack, the PDF, the domain schema's model, `check_retries`,
`effort`, `max_output_tokens` and instructions are unchanged, and for a mapping,
the schema. New translations or plain versions don't change the evidence pack,
so they don't ask again. A document assembled again with other content does.
`schema_notes.json` is reused as it is when it matches, and a damaged one is
written again from the saved answer.

When an `overwrite` run reaches the domain schema, the step removes its own
`schema_proposed.json`, empties `schema/` and asks again. An edited
`schema_proposed.json` stays until the new proposal replaces it, so an
`overwrite` run that fails keeps your edit. With the pause on, an `overwrite`
run pauses after its new survey and doesn't reach the domain schema, so add
`--no-pause` (`pause=False` in Python).

The domain schema sends one request at a time. Its requests stream, so
`advanced.schema.request_timeout_seconds` (3,600 by default) limits each wait
for the next part of the answer, not the whole answer. A request fails, and the
run stops, only when no usable answer comes back: the model refuses, its answer
runs out of output tokens, or the provider keeps returning errors. The run then
raises a `SchemaError` or a `ProviderError`, and the command exits with code 1.
See
[When the domain schema fails](../models-and-providers/#when-the-domain-schema-fails).
