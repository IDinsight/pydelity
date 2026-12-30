---
title: Use pydelity from Python
description:
  Call pydelity from scripts and notebooks, read its results as Python objects
  and handle its errors, warnings and logs.
---

`import pydelity` gives you the same steps as the command, without the
questions. Its functions are async, so you `await` them. Every function except
`load` takes the PDF, an optional `config` and settings as keyword arguments,
and `load` takes an output folder. The
[Python API reference](../../reference/python-api/) lists every argument, result
and error.

## Walk through every step

The repository's
[`examples/`](https://github.com/IDinsight/pydelity/tree/main/examples) folder
holds a notebook and a script that run every step on one PDF:

- [`walkthrough.ipynb`](https://github.com/IDinsight/pydelity/blob/main/examples/walkthrough.ipynb)
  estimates the cost, then calls each step's function in turn and prints what it
  returns. It then runs the survey through assembly with one `arun` call, every
  step with another, and shows what the walkthrough cost. Each step's section
  says what the step does and saves, and lists the step's other options, such as
  its model, effort, instructions, verifier, retries, concurrency, timeout and
  output tokens.
- [`walkthrough.py`](https://github.com/IDinsight/pydelity/blob/main/examples/walkthrough.py)
  makes the same calls from the command line and prints each result. Pass it a
  PDF, such as `python walkthrough.py document.pdf`.

In a copy of the repository, both run on a two-page 1965 tax form by default.
With pydelity's default models, both need `ANTHROPIC_API_KEY`. To run the
notebook on another PDF, change its `PDF` variable. The files on `main` follow
the latest code, which can be ahead of the latest release. For the files that
match the version you installed, open them at that version's release tag on
GitHub.

## The functions

| Function          | What it does                                                                                                                  | Needs an API key | Calls a model |
| ----------------- | ----------------------------------------------------------------------------------------------------------------------------- | ---------------- | ------------- |
| `ameasure`        | Measures the PDF and saves `pdf_facts.json`                                                                                   | No               | No            |
| `aestimate`       | Estimates what a run would cost, and writes nothing                                                                           | No               | No            |
| `asurvey`         | Runs the survey and saves `pdf_survey.json`, with no `run.json` or report                                                     | Yes              | Yes           |
| `aextract`        | Runs the survey if needed, then extracts the selected pages, with no `run.json` or report                                     | Yes              | Yes           |
| `averify_breaks`  | Runs the survey and page extraction if needed, then judges every page break, with no `run.json` or report                     | Yes              | Yes           |
| `aassemble`       | Runs the earlier steps if needed, then assembles `document.json`, with no `run.json` or report                                | Yes              | Yes           |
| `atranslate`      | Runs assembly and the steps before it if needed, then translates `document.json`, with no `run.json` or report                | Yes              | Yes           |
| `apropose_schema` | Runs the earlier steps if needed, then proposes the domain schema or maps the document to yours, with no `run.json` or report | Yes              | Yes           |
| `aproject`        | Runs the earlier steps if needed, then fills the domain schema in `domain.json`, with no `run.json` or report                 | Yes              | Yes           |
| `arun`            | Runs everything the command does and returns all of it                                                                        | Yes              | Yes           |
| `load`            | Reads an existing output folder back as Python objects                                                                        | No               | No            |

`ameasure`, `aestimate`, `asurvey`, `aextract`, `averify_breaks`, `aassemble`,
`atranslate`, `apropose_schema`, `aproject` and `arun` reuse saved results the
same way the command does. See [Rerun and resume](../reruns/).

## Async and sync

In Jupyter, `await` works at the top level of a cell, so the examples on this
page run there as they are. In a script, put the calls in an `async def`
function and start it with `asyncio.run`:

```python
import asyncio

import pydelity


async def main() -> None:
    result = await pydelity.arun("document.pdf")
    print(result.record.status)


asyncio.run(main())
```

Each async function also has a sync version, named without the `a`: `measure`,
`estimate`, `survey`, `extract`, `verify_breaks`, `assemble`, `translate`,
`propose_schema`, `project` and `run`. They take the same arguments and return
the same results, for code that doesn't use `async`. They start their own event
loop, so they raise `RuntimeError` where one is already running, as in Jupyter
or inside an `async def` function. `load` has only a sync version, because it
reads files only.

## Run pydelity

```python
import pydelity

result = await pydelity.arun("document.pdf", languages=["en"])

# run.json: how the run went
print(result.record.status)  # "paused" after a step wrote new output
print(result.record.cost.run_usd)

# pdf_survey.json: the survey's checked answer
for numbering in result.survey.profile.page_numbering:
    print(numbering.first_page_index, numbering.last_page_index, numbering.style)

# The review list: things a person should check
for issue in result.record.review:
    print(issue.step, issue.check, issue.page_index, issue.item_id, issue.message)
```

`arun` behaves like the command. A run that makes a new survey stops before page
extraction, with status `paused`, so you can check the survey first. A run in
which page extraction writes new page files stops before page-break verification
in the same way, and a run in which page-break verification writes new verdict
files stops before assembly. A run in which assembly asked the model for a
decision, a chain or the outline stops before translation, or before the domain
schema when `translate_to` is not set, and a run in which translation made new
translations stops before the domain schema. A run in which the domain schema
wrote a new proposal or mapping stops before projection. A paused run returns
normally, and nothing is raised. Call `arun` again to go on to the next step, or
pass `pause=False` to run every step in one call:

```python
import pydelity

result = await pydelity.arun("document.pdf", pause=False, pages="1-5,8")
```

`arun` returns a `RunResult` with twelve parts:

- `record`: the contents of `run.json`
- `facts`: the contents of `pdf_facts.json`
- `survey`: the contents of `pdf_survey.json`
- `pages`: every page file that is current after the run, in page order
- `breaks`: the verdict files of every page break, in break order, or an empty
  list when the run didn't reach page-break verification or skipped it
- `document`: the contents of `document.json`, or `None` when the run didn't
  reach assembly or skipped it
- `schema_notes`: the contents of `schema_notes.json`, or `None` when the run
  didn't reach the domain schema, skipped it or had `document_only` on
- `domain`: the contents of `domain.json`, or `None` when the run didn't reach
  projection, skipped it or had `document_only` or `schema_only` on
- `domain_coverage`: the contents of `domain_coverage.json`, returned with
  `domain`
- `accounting`: what the output folder has spent, with any request whose cost is
  unknown
- `ledger`: the lines of `cost.jsonl`, one per model response
- `output_dir`: the output folder

The Python functions never ask questions, so a call can spend money at once. Set
`max_cost` to limit it. They then raise `BudgetExceededError` before spending
more when the run could go over the limit, or when the cost of an earlier or
pending request is unknown. Pass `allow_over_max_cost=True` to go ahead anyway.
They raise `SpendDeclinedError` before a request that the run's plan doesn't
cover. Call the function again to plan the rest. [Control costs](../costs/)
explains both.

## Extract pages

`aextract` runs page extraction on its own. It reuses a saved survey that still
fits, or runs the survey first, and never pauses. It returns the selected pages'
page files:

```python
import pydelity

pages = await pydelity.aextract("document.pdf", pages="3-4")
for page in pages:
    print(f"Page {page.page_number}: {len(page.items)} items")
    for item in page.items:
        # Each item: its ID, what it is and where it is, in points on the page.
        print(item.id, item.kind, item.role, item.label, item.bbox)
        if item.text is not None:
            print("  ", item.text)
        if item.figure is not None:
            print("   figure image:", item.figure.crop)
```

Like `asurvey`, `aextract` writes no `run.json` and no report. The page files
and figure images go to the output folder as usual. A list item's entries are in
`item.entries`, a table's rows in `item.table.rows`, and a form field's value in
`item.field`. The [page file reference](../../reference/page-json/) lists every
field.

## Verify page breaks

`averify_breaks` runs page-break verification on its own. It reuses a saved
survey and page files that still fit, or runs the survey and extracts the
selected pages first, and never pauses. It returns every break's verdict file,
in break order:

```python
import pydelity

breaks = await pydelity.averify_breaks("document.pdf")
for page_break in breaks:
    verdict = page_break.verdict
    # Page indexes start at 0, so add 1 for the page numbers a PDF viewer shows.
    print(page_break.earlier_page_index + 1, page_break.later_page_index + 1)
    print("  continues:", verdict.continues, "-", verdict.reason)
    for piece in verdict.pieces:
        # Where the piece ends and starts, and how the two parts join.
        print("  ", piece.earlier_item, "->", piece.later_item, piece.join)
        print("     text join:", piece.text_join)
    # verification is None when no verifier judged the break a second time.
    if page_break.verification is not None:
        for difference in page_break.verification.differences:
            print("  differs:", difference.message)
```

Like `aextract`, `averify_breaks` writes no `run.json` and no report. The
verdict files go to `page_breaks/` in the output folder as usual. Every page of
the PDF needs a current page file. With `pages` set, the breaks are judged only
when every other page has one from an earlier run. Otherwise `averify_breaks`
issues a warning that names the pages without one and returns an empty list. It
also returns an empty list for a PDF with one page. See
[Verify page breaks](../page-breaks/), and the
[verdict file reference](../../reference/page-break-json/) for every field.

## Assemble the document

`aassemble` runs assembly on its own. It reuses the saved survey, page files and
verdict files that still fit, or makes them first, and never pauses. It returns
the document, the contents of `document.json`:

```python
import pydelity

document = await pydelity.aassemble("document.pdf")
if document is not None:
    for unit in document.units:
        # Each unit: its ID, what it is and the pages it was made from.
        print(unit.id, unit.kind, unit.role, unit.pages, unit.section_path_text)
        if unit.text is not None:
            print("  ", unit.text.text)
            print("   plain:", unit.text.plain)
        for entry in unit.entries or []:
            print("   -", entry.id, entry.text.text)
    for node in document.outline.nodes:
        print("heading", node.unit, "under", node.parent)
```

A table unit's rows are in `unit.table.rows`, each cell with its `text`, and a
figure's image is in `unit.figure.crop`. `document.furniture` holds the page
furniture and `document.issues` the review issues. Every page of the PDF needs a
current page file. With `pages` set, the document is assembled only when every
other page has one from an earlier run. Otherwise `aassemble` issues a warning
that names the pages without one and returns `None`. See
[Assemble the document](../assembly/), and the
[document.json reference](../../reference/document-json/) for every field.

To turn plain versions off, pass `plain_text=False`. The plain versions the
document already holds are kept.

## Translate the document

`atranslate` translates the document into the language `translate_to` names. It
reuses or makes the document first, as `aassemble` does, and never pauses:

```python
import pydelity

document = await pydelity.atranslate("document.pdf", translate_to="fr")
if document is not None:
    print(document.translation.language)  # "fr"
    for unit in document.units:
        if unit.text is not None:
            print(unit.text.text, "->", unit.text.translation)
```

It raises a `ConfigError` when `translate_to` is not set, and returns `None`
when a page has no current page file, as `aassemble` does. Leaving
`translate_to` unset in a later run keeps the translations the document holds.
See [Translate the document](../translation/).

## Propose the domain schema

`apropose_schema` makes the domain schema. It reuses or makes the document
first, and the translations when `translate_to` is set, as `atranslate` does,
and never pauses. It returns the notes, the contents of `schema_notes.json`:

```python
import pydelity

notes = await pydelity.apropose_schema("document.pdf")
if notes is not None:
    print(notes.schema_source)  # "proposed", "edited" or "user"
    print(notes.domain_schema["properties"].keys())
    for section in notes.sections:
        # Each section of the outline: its heading unit and its place in the
        # schema, or why it is left out.
        print(section.unit, " / ".join(section.heading_path))
        if section.path is None:
            print("  left out:", section.reason)
        else:
            # A path of "" is the schema's root.
            print("  schema path:", section.path or "the root")
    # The text before the first heading, such as a cover. None when there is none.
    before = notes.before_first_heading
    if before is not None:
        place = before.reason if before.path is None else before.path
        print("before the first heading:", place)
    # Each unit or box whose content fills a different part from its section.
    for part in notes.parts:
        print(part.id, part.pages, part.path)
```

To map the document to your own schema, pass `schema="my_schema.json"`. Your
schema, or an edited `schema_proposed.json`, is checked before any request, and
a schema that fails a check raises a `ConfigError` that lists its problems.

To replace an edited `schema_proposed.json` with a new proposal, pass
`overwrite=True` and select every page. `apropose_schema` never pauses, so it
redoes and pays for every step up to the domain schema and replaces the file.
`aproject` does the same and then fills the schema, and the edit is gone even if
projection fails. Copy your edit to a file outside the output folder first if
you want to keep it. With `schema` set to that copy, neither file is changed.
With `arun`, pass `pause=False` too, because an `overwrite` run with the pause
on stops after its new survey.

If your config file sets `pages`, pass `pages=None` along with `overwrite=True`.
With only some pages, the call pays for the survey and those pages, returns
`None` and leaves `schema_proposed.json` as it was. Without `overwrite`,
`apropose_schema` also returns `None` when a page has no current page file, as
`aassemble` does. See [Make the domain schema](../domain-schema/) and the
[schema_notes.json reference](../../reference/schema-notes-json/).

To end `arun` once `document.json` is written, with no domain schema, pass
`document_only=True`.

## Fill the domain schema

`aproject` fills the domain schema with the document's content. It reuses or
makes the domain schema first, as `apropose_schema` does, and never pauses. It
returns the filled domain, the contents of `domain.json`:

```python
import pydelity

domain = await pydelity.aproject("document.pdf")
if domain is not None:
    print(domain.value)  # the domain schema filled with the document's content
    for entry in domain.objects:
        # Each object in the value: its JSON Pointer and the places it cites.
        # Each citation also lists its pages, counted from 0.
        print(entry.pointer, [citation.place for citation in entry.citations])
    for string in domain.strings:
        # Each string that copies or quotes printed text, and the places it copies.
        print(string.pointer, string.whole, [c.place for c in string.citations])
```

Each window's answer is saved in `projection/`, and a later call asks only for
the windows with no saved answer. `aproject` returns `None` when a page has no
current page file, as `aassemble` does. `arun` and `load` also return the
coverage report, the contents of `domain_coverage.json`, as
`result.domain_coverage`. See [Fill the domain schema](../projection/) and the
[domain.json reference](../../reference/domain-json/).

To end `arun` once the domain schema is made, with no projection, pass
`schema_only=True`.

## Pass settings

Settings can come from keyword arguments, a config file or both. Keyword
arguments win, as described in [Settings and config files](../configuration/).

```python
import pydelity

# From a file, with one setting changed.
result = await pydelity.arun(config="report.yaml", output_dir="results/run-2")

# From a dictionary, which is handy when the settings come from your own code.
settings = {"pdf": "document.pdf", "model": "openai:gpt-6.2-astra"}
result = await pydelity.arun(config=settings)

# Settings under `advanced` go in a nested mapping.
result = await pydelity.arun(
    "document.pdf",
    advanced={"extraction": {"instructions": "Each page is a slide with notes."}},
)

# Have a verifier check each step's answer, at extra cost.
result = await pydelity.arun("document.pdf", verify=True)

# Translate the document into Spanish without making plain versions.
result = await pydelity.arun(
    "document.pdf", translate_to="es", plain_text=False, pause=False
)
```

[Review answers with a verifier](../verifiers/) shows how to turn on one step's
verifier only.

`recover_obscured=True` lets page extraction recover content that is covered in
the PDF you pass, for that call only. Read
[Covered and concealed content](../page-extraction/#covered-and-concealed-content)
first, since the recovered content reaches later providers and the output files:

```python
import pydelity

result = await pydelity.arun(
    "document.pdf", recover_obscured=True, pause=False
)

# The recovered results are kept apart, in recovered/<SHA-256>/. To read them
# back, name the PDF by its digest.
digest = result.facts.pdf.sha256
recovered = pydelity.load("pydelity-output/document", recover_obscured=digest)
```

`ameasure` and `asurvey` take no `recover_obscured` argument, since neither step
recovers anything.

## Check a PDF before you spend

`ameasure` and `aestimate` need no API key and call no model:

```python
import pydelity

# Measure the PDF and save pdf_facts.json in its output folder.
facts = await pydelity.ameasure("document.pdf")
print("\n".join(facts.summary))

# Estimate a run with the default model. Nothing is written.
estimate = await pydelity.aestimate("document.pdf", pause=False)
print(estimate.expected_usd)  # likely cost, in USD
for step in estimate.steps:
    # step.verifier says whether the figures include the step's verifier.
    # step.pages counts pages for page extraction, step.breaks page breaks for
    # page-break verification.
    print(step.name, step.verifier, step.pages, step.breaks, step.expected_usd)
    # requests_max is None when the count can grow, and conditions says why.
    print("  ", step.planned_requests, step.requests_max, step.conditions)
```

The estimate covers the steps the run would do, from the survey to projection. A
step the run wouldn't reach is left out. Before a survey exists, a run with the
pause on would stop after the survey, so its estimate covers only the survey.
Pass `pause=False`, as above, to include the later steps. Page-break
verification and assembly are left out when a page would have no current page
file, as can happen with `pages` set. Translation is in the estimate only while
`translate_to` is set, the domain schema only while `document_only` is off, and
projection only while `schema_only` is off too. With the pause on, a run that
would make a new domain schema stops before projection, so projection is left
out. `expected_usd` is `None` when pydelity has no price for the model.

## Read an earlier run

`load` reads an output folder without calling a model or writing anything:

```python
import pydelity

result = pydelity.load("pydelity-output/document")
if result.record is not None:
    print(result.record.status, len(result.record.review))
for page in result.pages:
    # verification is None when no verifier reviewed the page.
    reviewed = page.verification is not None
    print(page.page_index, len(page.items), reviewed)
for page_break in result.breaks:
    print(page_break.earlier_page_index, page_break.verdict.continues)
if result.document is not None:
    print(len(result.document.units), "units")
if result.schema_notes is not None:
    print(result.schema_notes.schema_file, len(result.schema_notes.sections))
if result.domain is not None and result.domain_coverage is not None:
    # A place can be listed once for each of its parts, so count it once. Places
    # that the schema notes leave out on purpose don't count.
    uncited = {
        gap.place
        for section in result.domain_coverage.sections
        for gap in section.places
        if gap.reason != "left_out"
    }
    print(len(result.domain.objects), "objects,", len(uncited), "uncited places")
```

A part is `None`, or an empty list for `pages` and `breaks`, when its files are
missing, so a folder that only `ameasure` wrote still loads. `pages` holds the
page files made from the PDF in `pdf_facts.json`, including pages left from an
earlier, wider `pages` selection. It leaves out page files of another PDF that
ran in the folder, and it is empty when the folder has no `pdf_facts.json` or no
`pdf_survey.json`. `record` is `None` when `run.json` lists schema notes or a
domain that no longer match the other files. `breaks` holds the verdict files,
in break order, made from the page files that `pages` holds. A verdict made from
a page file that has since been replaced is left out. `document` holds
`document.json` only when it was made from every page file and verdict file that
`pages` and `breaks` hold, and is `None` otherwise. `schema_notes` holds
`schema_notes.json` only when it was made from that document, and is `None`
otherwise. `domain` and `domain_coverage` hold `domain.json` and
`domain_coverage.json` only when the domain was made from that document as
written and from those notes, and the coverage report describes that domain.
They are `None` otherwise.

`load` returns what the latest run or step function confirmed as current. After
a call that runs one step only, such as `aextract`, later results can be missing
until the next full run, which reuses them at no cost when nothing changed. The
folder must keep its `current.json`. Without it, `load` raises an `OutputError`.

## Run several PDFs at once

Runs on different output folders can go at the same time, for example with
`asyncio.gather`. Each PDF gets its own output folder by default, named after
the PDF:

```python
import asyncio

import pydelity

results = await asyncio.gather(
    pydelity.arun("form-a.pdf", pause=False),
    pydelity.arun("form-b.pdf", pause=False),
)
for result in results:
    print(result.output_dir, result.record.status)
```

Each run extracts up to `advanced.extraction.concurrent_pages` pages, judges up
to `advanced.page_breaks.concurrent_breaks` page breaks, and sends up to
`advanced.assembly.concurrent_requests`,
`advanced.translation.concurrent_requests` and
`advanced.projection.concurrent_requests` of assembly's, translation's and
projection's requests at once, so two runs together send up to twice as many
requests. The domain schema sends one request at a time. Lower these settings if
your provider account has low rate limits.

Don't start two runs on the same output folder at once. pydelity does not detect
it, and the two runs can overwrite each other's files.

## Errors

Every error pydelity raises on purpose is a `pydelity.PydelityError`, so one
`except` clause catches them all. Each kind also has its own class:

| Error                 | When                                                                                                                                                                                                                      |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ConfigError`         | A setting is invalid, such as a PDF path that doesn't exist, the config file can't be read, or your domain schema or an edited `schema_proposed.json` fails a check                                                       |
| `PdfError`            | The PDF is empty, password-protected or can't be opened                                                                                                                                                                   |
| `MissingApiKeyError`  | The API key for a step's model provider is not set                                                                                                                                                                        |
| `BudgetExceededError` | The run could go over `max_cost`, or a request's cost is unknown while `max_cost` is set, and `allow_over_max_cost` is not set                                                                                            |
| `SpendDeclinedError`  | The run needs a request that its plan doesn't cover                                                                                                                                                                       |
| `ProviderError`       | The provider rejected a request or kept failing after its retries                                                                                                                                                         |
| `SurveyError`         | The survey's model or its verifier refused, ran out of output tokens or never gave a usable answer                                                                                                                        |
| `ExtractionError`     | A page's model or its verifier refused, ran out of output tokens or never gave a usable answer                                                                                                                            |
| `PageBreakError`      | A page break's model or its verifier refused, ran out of output tokens or never gave a usable answer                                                                                                                      |
| `AssemblyError`       | Assembly's model or its verifier refused, ran out of output tokens or never gave a usable answer, the document wouldn't hold every piece of page content once, or the document's text is too long for one outline request |
| `TranslationError`    | Translation's model or its verifier refused, ran out of output tokens or never gave a usable answer                                                                                                                       |
| `SchemaError`         | The domain schema's model or its verifier refused, ran out of output tokens or never gave a usable answer, or the document's text is too long for one request                                                             |
| `ProjectionError`     | Projection's model or its verifier refused, ran out of output tokens or never gave a usable answer for a window                                                                                                           |
| `OutputError`         | The output folder or a file in it can't be read, checked or written safely, such as a damaged `cost.jsonl` or `current.json`, or an answer file you edited                                                                |

```python
import pydelity

try:
    result = await pydelity.arun("document.pdf", max_cost=1, pause=False)
except pydelity.BudgetExceededError as error:
    print("Too expensive:", error)
except pydelity.PydelityError as error:
    print("pydelity failed:", error)
```

`ProviderError` keeps the provider's own message in `provider_message`, and the
HTTP status in `status_code`. `context_window_exceeded` is `True` when the
provider rejected the request as longer than the model's context window and the
step could not cut it into smaller requests. See
[Large PDFs](../models-and-providers/#large-pdfs). An error from page extraction
names the page. A `PageBreakError` names the break, and a `ProviderError` from
page-break verification names the page before the break. An `AssemblyError` or
`TranslationError` names the request's role and what it was about, such as a
chain, the outline or a batch of texts. A `SchemaError` names the request's
role, `proposer`, `mapper` or `verifier`. A `ProjectionError` names the window
and the request's role, `projector` or `verifier`.

Page files, verdict files and model answers written before the error stay saved.
To continue, make the same call with `overwrite` off, and it makes only the ones
still missing. A call with `overwrite=True` redoes and pays for every step each
time. If your config file has `overwrite: true`, pass `overwrite=False`. See
[After a run that stopped or failed](../reruns/#after-a-run-that-stopped-or-failed).

## Warnings

pydelity issues a `pydelity.PydelityWarning` through Python's `warnings` module
for problems that don't stop the run, such as a model with no known price. Each
one is also saved in `run.json` under `warnings`. Use the standard tools to
change how they behave:

```python
import warnings

import pydelity

# Hide pydelity's warnings.
warnings.filterwarnings("ignore", category=pydelity.PydelityWarning)

# Or turn them into errors.
warnings.filterwarnings("error", category=pydelity.PydelityWarning)
```

## Logs

pydelity logs with [loguru](https://loguru.readthedocs.io/) and keeps its log
messages off until you turn them on. Importing it prints nothing.

```python
import sys

from loguru import logger

logger.enable("pydelity")
# loguru prints everything to standard error by default. To see less:
logger.remove()
logger.add(sys.stderr, level="INFO")
```
