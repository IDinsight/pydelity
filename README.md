# pydelity

[![Test coverage](https://raw.githubusercontent.com/IDinsight/pydelity/main/coverage_badge.svg)](https://coverage.readthedocs.io/)
[![Docstring coverage](https://raw.githubusercontent.com/IDinsight/pydelity/main/interrogate_badge.svg)](https://interrogate.readthedocs.io/)

pydelity reads a PDF with Anthropic, Google Gemini or OpenAI models and turns it
into one structured JSON document in reading order, a JSON Schema for its
content, and that schema filled with the content. It works in steps:

- **The survey** records how the PDF's pages are laid out: page numbers,
  rotation, writing direction, languages and the lines that repeat on many
  pages, such as headers and footers.
- **Page extraction** lists everything on each page you select in reading order:
  headings, paragraphs, lists, tables, formulas, figures and form fields, each
  with its position on the page.
- **Page-break verification** looks at each pair of pages that follow each other
  and decides whether content carries on across the break, such as a sentence, a
  list or a table, and how the two parts join.
- **Assembly** joins the pages into `document.json`, the whole PDF as one
  document. It joins each paragraph, list or table that runs over a page break,
  nests the headings into an outline and gives each text a plain version without
  the marks and notation that annotate it. The model says how the content joins,
  and code copies the text from the pages, so the text stays as page extraction
  read it.
- **Translation**, when you ask for it, adds a translation of each text to
  `document.json`.
- **The domain schema** proposes a JSON Schema for the PDF's content, the kinds
  of record it holds and their fields, and says where the document's content
  goes in it. You can edit the proposal, or give your own schema, and pydelity
  checks it and maps the document to it.
- **Projection** fills the domain schema with the document's content in
  `domain.json`, which a program can read on its own. Each object in it cites
  the places in `document.json`, and the pages, that its content came from. The
  model names the text to copy, and code copies it. A coverage report lists the
  content that `domain.json` leaves out or holds only in part.

Each step has an optional verifier, a second request to the same model. For the
survey and page extraction, it reviews the step's answer against the PDF and may
correct it. For page-break verification, it judges each break a second time
without seeing the first verdict, and each way the two verdicts differ goes on
the review list. For assembly, translation, the domain schema and projection, it
reviews each answer and may correct it. Verifiers are off unless you turn them
on, because each one adds cost.

pydelity saves the results as JSON, with a list of things a person should check,
and an HTML report you can open in a browser.

The model decides what the content means, how it is grouped, its reading order
and its schema. Code keeps the text and sources of the answers it accepts and
checks that they are consistent. It can't tell whether the model read the PDF
correctly, and two runs with the same settings can differ. Verifiers and an
empty coverage report don't guarantee a complete or correct result either. Where
accuracy matters, compare the original PDF with the extracted content, the
citations and the review issues. See
[How far to trust the results](https://idinsight.github.io/pydelity/guides/outputs/#how-far-to-trust-the-results).

pydelity sends the original PDF to the model's provider, with anything hidden in
it. It doesn't find or remove redactions, so take out content the provider must
not receive before you run it. See
[Covered and concealed content](https://idinsight.github.io/pydelity/guides/page-extraction/#covered-and-concealed-content).

- Docs: <https://idinsight.github.io/pydelity/>
- Source code: <https://github.com/IDinsight/pydelity>

## Quick start

If you have [uv](https://docs.astral.sh/uv/getting-started/installation/), you
can try pydelity without installing it permanently, cloning the repository or
creating a virtual environment.

[Set an API key](#set-an-api-key), then run:

```sh
uvx pydelity document.pdf
```

uv downloads pydelity and its dependencies automatically. pydelity estimates the
cost and asks before sending anything to the model.

Open `pydelity-output/document/report.html` to see the results. Run the same
command again to continue to the next step.

If you encounter a Python compatibility error, specify Python 3.13 explicitly:

```sh
uvx --python 3.13 pydelity document.pdf
```

You can use `uvx pydelity` anywhere this guide uses the `pydelity` command. See
[Run it](#run-it) for the available options.

## Install

pydelity needs Python 3.13 or 3.14 on Windows, macOS or Linux. On a Mac, Python
3.14 needs macOS 14 or later. Python 3.15 isn't supported yet, because a library
PyMuPDF needs has no Python 3.15 release.

To use the `pydelity` command anywhere, install it with
[uv](https://docs.astral.sh/uv/getting-started/installation/), which downloads
Python 3.13 if you don't have it:

```sh
uv tool install --python 3.13 pydelity
```

To use it from Python, install it into your project's environment instead, for
example with `pip install pydelity` or `uv add pydelity`, in an environment that
runs Python 3.13 or 3.14.

pydelity is MIT-licensed. It uses [PyMuPDF](https://pymupdf.readthedocs.io/) to
read PDFs, which is licensed under the AGPL-3.0 or a commercial license from
Artifex. Check that this fits how you plan to use and share your own code.

## Set an API key

pydelity reads the API key from an environment variable: `ANTHROPIC_API_KEY` for
Anthropic models (the default), `GOOGLE_API_KEY` for Google Gemini models or
`OPENAI_API_KEY` for OpenAI models. It does not read `.env` files.

```sh
# macOS and Linux
export ANTHROPIC_API_KEY="[API_KEY]"
```

```powershell
# Windows PowerShell
$env:ANTHROPIC_API_KEY = "[API_KEY]"
```

Replace `[API_KEY]` with your own key. These commands set the key for the
current terminal only.
[Install pydelity](https://idinsight.github.io/pydelity/start/install/) shows
how to keep it set.

## Run it

```sh
pydelity document.pdf
```

pydelity measures the PDF, shows what the survey will likely cost and asks
before it sends anything to the model. When the survey is done, the run stops so
you can check it before paying for page extraction. The results go to
`pydelity-output/document/` in the current folder. Open `report.html` there to
see them.

Then run the same command again to extract the pages. It reuses the survey and
asks before spending again. When page extraction is done, the run stops again so
you can check the pages:

```sh
pydelity document.pdf
```

Run it a third time to verify the page breaks. It reuses the survey and the page
files, asks again and stops so you can check the verdicts:

```sh
pydelity document.pdf
```

Run it a fourth time to assemble the document. It writes `document.json` and,
when the model decided how content joins or made the outline, stops so you can
check it:

```sh
pydelity document.pdf
```

Run it a fifth time to make the domain schema. It writes `schema_proposed.json`,
a JSON Schema for the PDF's content, and `schema_notes.json`, which says where
the document's content goes in it, and stops so you can check them. If you edit
`schema_proposed.json`, later runs keep your edit and use it, until you delete
the file or rerun every page with `--overwrite --no-pause`:

```sh
pydelity document.pdf
```

Run it a sixth time to fill the domain schema. It writes `domain.json`, the
schema filled with the document's content, and `domain_coverage.json`, which
lists the content that `domain.json` leaves out or holds only in part:

```sh
pydelity document.pdf
```

To translate the document too, name a language with `--translate-to`. The
document is translated before the domain schema is made:

```sh
pydelity document.pdf --translate-to fr
```

To use your own domain schema, add `--schema my_schema.json`. To stop once
`document.json` is written, add `--document-only`. To stop once the domain
schema is made, add `--schema-only`. To extract only some pages, add
`--pages 1-5,8`. Page-break verification, assembly, the domain schema and
projection need every page extracted, so they wait until each page has a page
file. To run every step without stopping, add `--no-pause`. To have a verifier
check each step's answer, at extra cost, add `--verify`. To stop making plain
versions, add `--no-plain-text`. The plain versions `document.json` already
holds are kept. Run `pydelity --help` for the options.

From Python:

```python
import asyncio

import pydelity


async def main() -> None:
    # Python doesn't ask before spending. pydelity.aestimate(...) shows the
    # likely cost first, with no API key needed.
    result = await pydelity.arun("document.pdf", languages=["en"], pause=False)

    # Each page's items, in reading order.
    for page in result.pages:
        for item in page.items:
            print(item.id, item.kind, item.text)

    # Each page break's verdict: whether content carries on to the next page.
    for page_break in result.breaks:
        print(page_break.earlier_page_index, page_break.verdict.continues)

    # The document's units in reading order, with each text's plain version.
    if result.document is not None:
        for unit in result.document.units:
            if unit.text is not None:
                print(unit.id, unit.kind, unit.text.text, unit.text.plain)

    # The domain schema, and where the document's content goes in it.
    if result.schema_notes is not None:
        print(result.schema_notes.domain_schema)
        for section in result.schema_notes.sections:
            # path is None for a section left out, and "" for the schema's root.
            place = section.reason if section.path is None else section.path
            print(section.heading_path, place)
        # Each unit or box that goes somewhere other than its section.
        for part in result.schema_notes.parts:
            print(part.id, part.path)

    # The domain schema filled with the document's content, and the places each
    # object came from.
    if result.domain is not None:
        print(result.domain.value)
        for entry in result.domain.objects:
            print(entry.id, [citation.place for citation in entry.citations])

    # The content domain.json leaves out or holds only in part, by section,
    # and why.
    if result.domain_coverage is not None:
        for section in result.domain_coverage.sections:
            for place in section.places:
                print(section.heading_path, place.place, place.reason)

    # Each issue is something a person should check.
    for issue in result.record.review:
        print(issue.step, issue.page_index, issue.message)


asyncio.run(main())
```

In Jupyter, `await pydelity.arun(...)` works directly in a cell. Each async
function also has a sync version, named without the `a`, such as
`pydelity.run(...)`.

For a longer example, the
[walkthrough notebook](https://github.com/IDinsight/pydelity/blob/main/examples/walkthrough.ipynb)
runs every step on a sample PDF, one function at a time and then with `arun`,
prints what each step returns and lists the other options each step takes.
[`walkthrough.py`](https://github.com/IDinsight/pydelity/blob/main/examples/walkthrough.py)
makes the same calls from the command line, such as
`python walkthrough.py document.pdf`.

## Settings

You can keep settings in a JSON or YAML file and pass it with
`pydelity --config config.yaml`. The
[`examples/`](https://github.com/IDinsight/pydelity/tree/main/examples) folder
has a config file in each format, `config.json` and `config.yaml`, beside the
walkthrough notebook and script. Each config file sets `pdf`, which has no
default, to `document.pdf`, lists every other setting at its default value, and
holds a placeholder price under `advanced.models` to change or remove. Copy one
and change what you need.

## Learn more

- [Your first run](https://idinsight.github.io/pydelity/start/first-survey/)
  walks through the survey, page extraction, page-break verification, assembly,
  the domain schema, projection and the output files.
- The [guides](https://idinsight.github.io/pydelity/guides/configuration/) cover
  settings, the command line, Python, page extraction, page-break verification,
  assembly, translation, the domain schema, projection, verifiers, models,
  costs, reruns and outputs.
- The [reference](https://idinsight.github.io/pydelity/reference/configuration/)
  lists every setting, option, function and output field.
- [Contributing](https://idinsight.github.io/pydelity/contributing/development/)
  covers local development, the docs site and releases.
