---
title: pydelity
description:
  Survey any PDF, extract each page's content, verify its page breaks, assemble
  it into one document, translate it, make a JSON Schema for its content and
  fill it with Anthropic, Google Gemini or OpenAI models, as faithful,
  structured JSON.
---

pydelity turns PDFs into structured JSON with Anthropic, Google Gemini or OpenAI
models. It works in steps:

- **The survey** reads the whole PDF and records how its pages are laid out:
  page numbers, rotation, writing direction, languages and the lines that repeat
  on many pages, such as headers and footers.
- **Page extraction** reads each page you select and lists everything on it in
  reading order: headings, paragraphs, lists, tables, figures, form fields and
  more, each with its position on the page.
- **Page-break verification** looks at each pair of pages that follow each other
  and decides whether content carries on across the break, such as a sentence, a
  list or a table, and how the two parts join.
- **Assembly** joins the pages into one document, `document.json`, in reading
  order. It joins what the page-break verdicts link, such as a paragraph or
  table that runs over a page break, nests the headings into an outline and
  gives each text a plain version without the marks and notation that annotate
  it.
- **Translation**, when you ask for it, adds a translation of each text to
  `document.json`.
- **The domain schema** proposes a JSON Schema for the PDF's content, the kinds
  of record it holds and their fields, and says where the document's content
  goes in it. Give your own schema instead, and pydelity checks it and maps the
  document to it.
- **Projection** fills the domain schema with the document's content in
  `domain.json`. Each object in it cites the places in `document.json`, and the
  pages, that its content came from. A coverage report lists the content that
  `domain.json` leaves out or holds only in part.

Each step has an optional verifier, a second request to the same model. For the
survey and page extraction, it reviews the step's answer against the PDF and may
correct it. For page-break verification, it judges each break a second time
without seeing the first verdict, and each way the two verdicts differ goes on
the review list. For assembly, translation, the domain schema and projection, it
reviews each answer and may correct it. Verifiers are off unless you turn them
on, because each one adds cost. Every step keeps a list of things for a person
to review.

## Check what you rely on

The model decides what the content means, how it is grouped, its reading order
and its schema. Code prepares what the model sees, keeps the text and sources of
the answers it accepts, and checks that they are consistent. It can't tell
whether the model read the PDF correctly.

- Two runs with the same PDF and settings can give different results. The
  survey's decisions affect every step after it.
- What pydelity measures in the PDF is a hint for the model, and a verifier is a
  second chance to find mistakes. Neither guarantees a correct result.
- A coverage report with no gaps compares `domain.json` with `document.json`
  only. Content that page extraction missed never shows in it.

Where accuracy matters, compare the original PDF with the extracted content, the
citations and the review issues. See
[How far to trust the results](guides/outputs/#how-far-to-trust-the-results).

## Quickstart

1. [Install uv](https://docs.astral.sh/uv/getting-started/installation/) if you
   don't already have it. uv can run pydelity without a permanent installation.

2. Set your Anthropic API key, replacing `[API_KEY]` with your own key:

   ```sh
   export ANTHROPIC_API_KEY="[API_KEY]"
   ```

   In Windows PowerShell, run `$env:ANTHROPIC_API_KEY = "[API_KEY]"` instead.

3. In the folder that holds your PDF, run the survey:

   ```sh
   uvx pydelity document.pdf
   ```

   pydelity measures the PDF, shows what the survey will likely cost and asks
   before sending anything. Type `y` and press Enter to go ahead. When the
   survey is done, the run stops so you can check it.

4. Open `pydelity-output/document/report.html` in a browser to check the
   survey's results and the issues to review.

5. Run the same command again to extract the pages. pydelity reuses the survey,
   shows what page extraction will likely cost and asks again.

6. Reload `report.html` to see each page with its items drawn on it.

7. Run the same command a third time to verify the page breaks. pydelity reuses
   the survey and the page files, shows what page-break verification will likely
   cost and asks again.

8. Reload `report.html` to see each page break's verdict beside its two pages.

9. Run the same command a fourth time to assemble the document. pydelity reuses
   the earlier steps' outputs, shows what assembly will likely cost and asks
   again. It writes `pydelity-output/document/document.json` and, when the model
   decided how content joins or made the outline, stops so you can check it.

10. Reload `report.html` to see the document's units in reading order, its
    outline and its plain versions.

11. Run the same command a fifth time to make the domain schema. pydelity reuses
    the document, shows what the domain schema will likely cost and asks again.
    It writes `schema_proposed.json`, a JSON Schema for the PDF's content, and
    `schema_notes.json`, and stops so you can check them.

12. Reload `report.html` to see the schema and where the document's content goes
    in it.

13. Run the same command a sixth time to fill the domain schema. pydelity reuses
    the schema, shows what projection will likely cost and asks again. It writes
    `domain.json`, the schema filled with the document's content, and
    `domain_coverage.json`, which lists the content that `domain.json` leaves
    out or holds only in part.

14. Reload `report.html` to see the filled domain, the places each object cites
    and the content it leaves out.

To translate the document too, add `--translate-to` and a language tag, such as
`uvx pydelity document.pdf --translate-to fr`. To use your own schema, add
`--schema` and its file. To stop once `document.json` is written, add
`--document-only`, and to stop once the domain schema is made, add
`--schema-only`. To run every step at once, add `--no-pause`.

See [Install pydelity](start/install/) for other ways to install and the
platforms PyMuPDF doesn't support, and [Your first run](start/first-survey/) for
a walkthrough.

## Find your next step

- [Install pydelity](start/install/): install it on Windows, macOS or Linux and
  set an API key.
- [Your first run](start/first-survey/): follow a PDF from the command line
  through the survey, page extraction, page-break verification, assembly, the
  domain schema and projection to the report.
- Guides: keep [settings](guides/configuration/) in a file, use the
  [command line](guides/command-line/) or [Python](guides/python/),
  [extract pages](guides/page-extraction/),
  [verify page breaks](guides/page-breaks/),
  [assemble the document](guides/assembly/),
  [translate it](guides/translation/),
  [make the domain schema](guides/domain-schema/),
  [fill it](guides/projection/), turn on [verifiers](guides/verifiers/), choose
  [models](guides/models-and-providers/), control [costs](guides/costs/), rerun
  and resume [runs](guides/reruns/), and read the
  [output files](guides/outputs/).
- [Reference](reference/configuration/): look up exact setting names, files and
  fields.
- [FAQ](faq/): get short answers to common questions, including what each step
  gives you.
- [Need Help?](need-help/): ask a question, report a bug or suggest an
  improvement.
