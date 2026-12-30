---
title: Your first run
description:
  Run pydelity on a PDF from the command line, check the survey, extract the
  pages, verify the page breaks, assemble the document, make the domain schema,
  fill it and find the results.
---

This page follows one PDF from the command line through the survey, page
extraction, page-break verification, assembly, the domain schema and projection.
Set your API key as described in [Install pydelity](../install/). If you're
using `uvx`, replace `pydelity` with `uvx pydelity` in each command below.

## Run the survey

Open a terminal in the folder that holds your PDF and run:

```sh
pydelity document.pdf
```

If you know which languages the PDF is in, say so with `--language` (or `-l`),
once per language. The tags are BCP-47 language tags, such as `en` for English
or `ar` for Arabic:

```sh
pydelity document.pdf -l en -l ar
```

## Answer the cost question

pydelity first opens and measures the PDF. Then it estimates what the model
requests will cost and asks before sending anything. For a 2-page scanned tax
form, the output included these lines:

```text
19:43:42 | INFO     | Survey cost estimate: about $0.25 (3 planned requests to anthropic:claude-opus-5-5, conditional)
19:43:42 | INFO     | A missing upload can require resending the PDF and repeating the request.
19:43:42 | INFO     | Requests that exceed the context window can split into page ranges.
19:43:42 | INFO     | Expected cost of pending requests is about $0.25.
19:43:42 | INFO     | Spent so far in this output folder: $0.00; max_cost: not set
This includes the conditional work shown for this run. Go ahead with the model requests? [y/N]:
```

The estimate gives a likely cost and counts the requests the survey plans,
including each time an answer could be sent back to fix problems. `conditional`
means the count can grow, for the reasons on the lines below it. A step whose
count can't grow says `up to` and the most requests it could send. The likely
cost is a rough guide, and real costs can differ.

- Type `y` and press Enter to go ahead.
- Press Enter, or type `n`, to stop. Nothing is sent and nothing is spent. The
  measured facts are saved, and the next run reuses them.

To skip the question, for example in a script, add `--yes`. To cap what a PDF
may cost, see [Control costs](../../guides/costs/).

The output also starts with a notice that recovery of concealed content is off.
The survey still sends the original PDF, with anything hidden in it, to the
provider. pydelity doesn't find or remove redactions, so read
[Covered and concealed content](../../guides/page-extraction/#covered-and-concealed-content)
before you run a PDF that has any.

## Wait for the survey

The model reads the whole PDF in one request. That can take a few minutes for a
long PDF. When the PDF is too long for one request to the model, the survey
reads it in page ranges instead and joins the answers. pydelity checks the
answer, and if it fails a check, sends it back with the problems listed, up to
two more times. Add `--verbose` to see each step as it happens. See
[Large PDFs](../../guides/models-and-providers/#large-pdfs).

## Check the survey

When the survey is done, the run stops before page extraction and says so:

```text
Paused after the new survey. Check pdf_survey.json and report.html, then run pydelity again to extract the pages, or pass --no-pause (pause=False in Python) to run every step at once.
```

The results go to `pydelity-output/<PDF name>/` in the current folder, so
`document.pdf` gives `pydelity-output/document/`. To choose another folder, use
`--output-dir`.

Open `report.html` in a browser. It shows the run and its cost, the review
issues, the survey's results, the measured facts and each page with the model's
regions and any form fields drawn on it. Page extraction relies on the survey's
rotation, writing direction and labels for every page, and every later step
builds on the page files. A mistake here can reach all of them, so check the
survey and the review issues before you go on.
[Read the outputs](../../guides/outputs/) explains what to look for.

## Extract the pages

Run the same command again:

```sh
pydelity document.pdf
```

pydelity reuses the survey, estimates page extraction and asks again. For the
same form:

```text
19:43:46 | INFO     | Extraction cost estimate: about $0.32 (2 pages, up to 6 requests to anthropic:claude-opus-5-5)
```

It also shows what the folder has spent so far, then asks the same question.

Each page takes one request to read it, and the request count includes each time
a page's answer could be sent back. To extract only some pages, add `--pages`,
such as `--pages 1-5,8`. To run every step in one go next time, add
`--no-pause`. [Extract pages](../../guides/page-extraction/) covers both.

To have a verifier, a second request to the same model, review the survey and
each page against the PDF, judge each page break a second time and review each
of assembly's answers, add `--verify`. It adds about as much again to each
step's cost. See [Review answers with a verifier](../../guides/verifiers/).

pydelity extracts up to 8 pages at the same time. When page extraction is done,
the run stops again, before page-break verification:

```text
Paused after page extraction wrote new page files. Check pages/ and report.html, then run pydelity again to verify the page breaks, or pass --no-pause (pause=False in Python) to run every step at once.
```

Reload `report.html`. Each extracted page now shows its items as numbered boxes
in reading order, beside a list of the items with their content. Compare them
with the PDF before you go on. Later steps work from these items, so text that
is missing here is missing from everything after it.

## Verify the page breaks

Run the same command a third time:

```sh
pydelity document.pdf
```

pydelity reuses the survey and the page files, estimates page-break verification
and asks again. Page-break verification looks at each pair of pages that follow
each other and decides whether content, such as a sentence, a list or a table,
carries on from one page to the next, and how the two parts join. It needs a
page file for every page of the PDF, so if you extracted only some pages, it
skips this step and says which pages are missing. See
[Verify page breaks](../../guides/page-breaks/).

When the run ends, it prints a summary: how the run ended, what each step did
and cost, how many review issues each check found, where the first 10 are, and
the files it wrote. It stops before assembly:

```text
Paused after page-break verification wrote new verdict files. Check page_breaks/ and report.html, then run pydelity again to assemble the document, or pass --no-pause (pause=False in Python) to run every step at once.
```

Reload `report.html`. Below the pages, each page break now has a card with its
two pages side by side, the items the verdict joins marked on them and the
verdict beside them. Assembly joins what the verdicts link, so check them before
you go on.

## Assemble the document

Run the same command a fourth time:

```sh
pydelity document.pdf
```

pydelity reuses the survey, the page files and the verdicts, estimates assembly
and asks again. For the same form:

```text
19:43:52 | INFO     | Assembly cost estimate: about $0.10 (6 planned requests to anthropic:claude-opus-5-5, conditional)
```

Assembly joins the pages into `document.json`, the whole PDF as one document in
reading order. A model joins each paragraph, list or table that a verdict links
across a page break, nests the headings into an outline and writes a plain
version of each text. Code copies the text from the page files and checks each
answer. See [Assemble the document](../../guides/assembly/).

When assembly is done, the run stops again, before the domain schema:

```text
Paused after assembly wrote a new document. Check document.json and report.html, then run pydelity again to make the domain schema, or pass --no-pause (pause=False in Python) to run every step at once.
```

Reload `report.html`. Its Document section shows the outline and each unit in
reading order, with its plain version. The domain schema is made from this
document, so check it before you go on.

## Translate the document

To add a translation of each text to `document.json`, name a language with
`--translate-to`, here French:

```sh
pydelity document.pdf --translate-to fr
```

pydelity reuses the document and translates it, after its own estimate:

```text
19:43:54 | INFO     | Translation cost estimate: about $0.20 (6 planned requests to anthropic:claude-opus-5-5, conditional)
```

If you add `--translate-to` on the run that assembles the document, that run
stops after assembly when assembly asked the model to decide a break, join a
chain or make the outline, so you can check the document before you pay to
translate it. For this form, whose headings need an outline, it stops. A run
that made new translations stops again, before the domain schema. See
[Translate the document](../../guides/translation/).

## Make the domain schema

Run the same command again, a fifth time, or a sixth with `--translate-to fr` if
you translated:

```sh
pydelity document.pdf
```

pydelity reuses the document, estimates the domain schema and asks again:

```text
19:43:56 | INFO     | Domain schema cost estimate: about $0.37 (3 planned requests to anthropic:claude-opus-5-5, conditional)
```

The model reads the PDF and the document and proposes a JSON Schema for the
PDF's content: the kinds of record it holds and their fields. pydelity saves it
as `schema_proposed.json`. `schema_notes.json` says where the document's content
goes in the schema: each section of the outline, the text before the first
heading, and each table, list or box that goes somewhere other than its section.
You can edit `schema_proposed.json`, and later runs without `--overwrite` keep
your edit, or give your own schema with `--schema`. To stop once `document.json`
is written, add `--document-only`. See
[Make the domain schema](../../guides/domain-schema/).

When the domain schema is done, the run stops again, before projection:

```text
Paused after the domain schema wrote a new proposal. Check schema_proposed.json, schema_notes.json and report.html, then run pydelity again to fill the domain schema, or pass --no-pause (pause=False in Python) to run every step at once.
```

Reload `report.html`. Its Domain schema section shows the schema and where the
document's content goes in it. Projection fills this schema, so check it, and
edit `schema_proposed.json` if you want, before you go on.

## Fill the domain schema

Run the same command again:

```sh
pydelity document.pdf
```

pydelity reuses the schema, estimates projection and asks again:

```text
19:43:58 | INFO     | Projection cost estimate: about $0.11 (up to 3 requests to anthropic:claude-opus-5-5)
```

Projection sends the document's text, one top-level section at a time, and the
model fills the schema with it. It copies or quotes the printed text and cites
the places each value comes from. pydelity writes the result to `domain.json`,
with the places and pages each object came from. `domain_coverage.json` lists
the content of `document.json` that `domain.json` leaves out or holds only in
part. To stop once the domain schema is made, add `--schema-only`. See
[Fill the domain schema](../../guides/projection/).

## Find the results

The output folder now holds:

| File                   | What it holds                                                                      |
| ---------------------- | ---------------------------------------------------------------------------------- |
| `report.html`          | The results as a page to open in a browser                                         |
| `document.json`        | The whole PDF as one document in reading order                                     |
| `pages/`               | One page file per extracted page, such as `pages/0000.json`                        |
| `page_breaks/`         | One verdict file per page break, such as `page_breaks/0000-0001.json`              |
| `assembly/`            | Assembly's model answers, which later runs reuse                                   |
| `translation/`         | Translation's model answers, when you translate                                    |
| `schema_proposed.json` | The domain schema the model proposed, which you can edit                           |
| `schema_notes.json`    | Where the document's content goes in the domain schema                             |
| `schema/`              | The domain schema's model answers, which later runs reuse                          |
| `domain.json`          | The domain schema filled with the document's content                               |
| `domain_coverage.json` | The content of `document.json` that `domain.json` leaves out or holds only in part |
| `projection/`          | Projection's model answers, which later runs reuse                                 |
| `figures/`             | An image of each figure the pages hold                                             |
| `pdf_facts.json`       | What pydelity measured in the PDF before calling a model                           |
| `pdf_survey.json`      | The survey's checked answer: page numbers, rotation, regions                       |
| `run.json`             | How the run went, its settings, cost, warnings and review issues                   |
| `cost.jsonl`           | One line per model response, with its tokens and cost                              |
| `cost_state.json`      | Each model request sent and whether its cost is known                              |
| `current.json`         | Which files hold current results. Don't edit or delete it                          |
| `uploads.json`         | The PDF's upload to the provider, so later runs can reuse it                       |
| `report/`              | The page images the report shows                                                   |

Reload `report.html`. Its Document section shows the outline and each unit in
reading order, with its plain version and translation, its Domain schema section
shows the schema and where the document's content goes in it, and its Projection
section shows the filled domain and the content it leaves out. Start with the
review issues. Each one links to its page, item, page break or unit.

A short review list, or none, doesn't mean that the results are right. Where
accuracy matters, compare the extracted text, the citations and the review
issues with the original PDF. See
[Check the results against the PDF](../../guides/outputs/#check-the-results-against-the-pdf).
[Read the outputs](../../guides/outputs/) explains each file.

## Run it again

Running the same command again reuses the survey, every page file, every
verdict, `document.json`, the domain schema and `domain.json` and costs nothing,
as long as the PDF and the settings that affect them are unchanged. If a run
stops partway, the same command goes on from what was saved. Don't add
`--overwrite` for this, since it pays for every step again.
[Rerun and resume](../../guides/reruns/) explains when pydelity redoes a step, a
page, a page break or an answer.

## Next

- [Extract pages](../../guides/page-extraction/)
- [Verify page breaks](../../guides/page-breaks/)
- [Assemble the document](../../guides/assembly/)
- [Translate the document](../../guides/translation/)
- [Make the domain schema](../../guides/domain-schema/)
- [Fill the domain schema](../../guides/projection/)
- [Use pydelity from Python](../../guides/python/)
- [Keep settings in a file](../../guides/configuration/)
