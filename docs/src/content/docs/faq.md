---
title: Frequently Asked Questions
description: Short answers to common questions about using pydelity.
---

Short answers to questions people often ask. Each answer links to the page with
the full details.

## About the survey

### What does a survey give me?

Before calling a model, pydelity measures the PDF itself: its text layer, the
angle of its text, printed page numbers, bookmarks, form fields and the lines
that repeat across pages. These measured facts are saved on their own, so you
keep them even if you stop before the model is called.

The model then reads the whole PDF and answers:

- which pages carry which printed page numbers, and in which numbering style
- which pages need turning to read upright
- which way the text runs (left to right, right to left or top to bottom)
- which languages the PDF is in
- which repeated lines are headers, footers and other page furniture, and which
  are part of the content
- what kinds of regions the pages hold, such as headings, tables and figures

pydelity checks the answer and keeps a list of anything a person should look at,
such as a page where the model's page number differs from the one printed on it.
All of this goes into an output folder, with an HTML report that shows each page
with the model's regions drawn on it. See
[Read the outputs](../guides/outputs/).

### Why does pydelity keep the model's answer when it disagrees with what it measured?

The model sees the pages, so it's usually the better reader. The measurements
can go wrong, for example by taking numbers in a table for page numbers, so
pydelity gives them to the model as hints only. Where the model's page number or
rotation differs from what pydelity measured, pydelity keeps the model's answer
and puts the page on the review list, so a person can decide. It never sends the
answer back to make it match. When the survey's verifier is on and accepts the
answer, the difference stays off the list. Page extraction treats its
measurements the same way. See
[The review list](../guides/outputs/#the-review-list).

### What should I check in the results?

Open `report.html` in the output folder and start with the review issues. They
are the pages and answers that pydelity couldn't settle by itself. Then compare
the parts you rely on with the original PDF: the extracted text, the tables and
the places each value in `domain.json` cites. See
[Check the results against the PDF](../guides/outputs/#check-the-results-against-the-pdf).

### Are the results right if there are no review issues?

Not always. The model decides what the content means, how it is grouped, its
reading order and its schema. Code checks that the answers are consistent, and
can't tell whether the model read the PDF correctly. A misread word that is
consistent everywhere raises no issue. A verifier is another chance to find such
mistakes, and it can miss them too. See
[How far to trust the results](../guides/outputs/#how-far-to-trust-the-results).

### Why did two runs of the same PDF give different results?

The model reads the PDF anew in each independent run, so labels, grouping,
reading order and field names can change even with the same settings. A
difference in the survey carries into every later step. Running the same command
again in the same output folder reuses the saved results. To keep field names
fixed, give your own schema with `--schema`. See
[Two runs can differ](../guides/outputs/#two-runs-can-differ).

## About page extraction

### Does pydelity extract the text of each page?

Yes. After the survey, page extraction reads each page you select and lists its
content in reading order: headings, paragraphs, lists, tables, formulas, code,
figures and form fields, each with its box on the page. Text is transcribed as
printed, in its own script, without translating it. Each page goes into its own
file in `pages/`. See [Extract pages](../guides/page-extraction/).

### Why did my run stop after the survey?

By default, a run that makes a new survey stops before page extraction, so you
can check the survey before paying for page extraction. Run the same command
again to extract the pages, or add `--no-pause` to run every step at once. See
[Check the survey first](../guides/page-extraction/#check-the-survey-first).

### Can I extract only some pages?

Yes. Set `pages`, such as `--pages 1-5,8`. Pages are numbered from 1, as a PDF
viewer shows them. The survey still reads the whole PDF, and page-break
verification needs a page file for every page, so it waits until every page is
extracted. See [Choose the pages](../guides/page-extraction/#choose-the-pages).

### Does pydelity read the text stored in the PDF?

The models read each page's text from an image of the page. pydelity sends the
stored text of the page's repeated lines and its form fields' values as hints.
When a page's stored text is readable, it also sends the page's stored lines as
a spelling guide. The image decides what the page holds and in what order, and
the guide decides which letter, digit or symbol each character is. Turn the
guide off with `advanced.extraction.spelling_guide`. pydelity also compares the
model's reading with the stored text, where it reads well, to catch dropped or
added lines. Stored text can be wrong, for example with Arabic letters out of
order or broken ligatures, so the model's reading is kept and each difference
goes on the review list. See
[The spelling guide](../guides/page-extraction/#the-spelling-guide) and
[Text compared with the PDF's stored text](../guides/page-extraction/#text-compared-with-the-pdfs-stored-text).

## About page-break verification

### What does page-break verification give me?

For each break between two pages that follow each other, a verdict on whether
content carries on across it, such as a sentence, a list entry or a table, and
how the two parts join: with a space, with no space or by removing a hyphen, and
for a table, how many header rows the next page repeats. The verdict names the
items by their IDs in the page files, and assembly uses it to join the pages
into one document. Each verdict goes into its own file in `page_breaks/`. See
[Verify page breaks](../guides/page-breaks/).

### Why did my run stop after page extraction?

By default, a run in which page extraction writes new page files stops before
page-break verification, so you can check the pages before paying for verdicts
on them. Run the same command again to verify the page breaks, or add
`--no-pause` to run every step at once. See
[Check the page files first](../guides/page-breaks/#check-the-page-files-first).

### Why were my page breaks not verified?

Page-break verification runs only when every page of the PDF has a current page
file. If you set `pages` and some other page has no page file from an earlier
run, pydelity extracts the pages you selected, warns you which pages are missing
and skips page-break verification. Run again without `pages`, or with pages that
include the missing ones. A PDF with one page has no page breaks. See
[Every page needs a page file](../guides/page-breaks/#every-page-needs-a-page-file).

## About assembly

### What does assembly give me?

`document.json`, the whole PDF as one document in reading order. A paragraph,
list or table that runs over a page break becomes one unit, and a table header
printed again on each page is kept once. Each unit keeps the page items it was
made from, with their pages and boxes. The headings form an outline, and each
unit lists the headings it sits under in `section_path` and `section_path_text`.
Page furniture, such as running headers and page numbers, is kept apart from the
reading flow. See [Assemble the document](../guides/assembly/).

### Why did my run stop after page-break verification?

By default, a run in which page-break verification writes new verdict files
stops before assembly, so you can check the verdicts before paying for assembly.
Run the same command again to assemble the document, or add `--no-pause` to run
every step at once. See
[Check the verdicts first](../guides/assembly/#check-the-verdicts-first).

### Does the model change the text when it joins the pages?

No. Assembly's model says which pieces of page content join and how, by their
IDs, and never types out the text. Code copies the text from the page files and
joins it as the page-break verdicts say, with a space, with no space, by
removing a line-end hyphen or on a new line. See
[How the pages are joined](../guides/assembly/#how-the-pages-are-joined).

### What is a plain version?

The same text without the marks and notation that annotate it, such as
`Digraphs that make the f sound` for `Digraphs that make the /f/ sound`. Every
text in `document.json` keeps the text as printed and gets its plain version
beside it, in `plain`. Describe a notation to drop or keep in
`advanced.assembly.instructions`. To turn plain versions off, use
`--no-plain-text`, `plain_text: false` in a config file or `plain_text=False` in
Python. The plain versions `document.json` already holds are kept. See
[Plain versions](../guides/assembly/#plain-versions).

## About translation

### Can pydelity translate the document?

Yes. Set `translate_to` to a language tag, such as `--translate-to fr`. Each
text in `document.json` then gets its translation beside it, in `translation`,
and the translation's plain version in `translation_plain`. Text already in that
language is copied as its translation, not translated. Translation is off by
default. See [Translate the document](../guides/translation/).

### What happens to the translations when I turn translation off?

They stay. A run without `translate_to` keeps the translations `document.json`
holds for each text that has not changed. A run with another language replaces
them with translations into that language. See
[Change the language or turn it off](../guides/translation/#change-the-language-or-turn-it-off).

## About the domain schema

### What does the domain schema give me?

A JSON Schema for the PDF's content, in `schema_proposed.json`: the kinds of
record the document holds, such as a table's rows or a form's lines, and their
fields. `schema_notes.json` says, for each section of the document's outline and
for the text before the first heading, which part of the schema its content
fills, or why it is left out, and gives a table, list or box its own place when
it fills a different part from its section. The model proposes the schema from
the PDF and `document.json`, and code checks it, for example that every enum
value is printed in the document. See
[Make the domain schema](../guides/domain-schema/).

### Can I change the proposed schema?

Yes. Edit `schema_proposed.json` and run again. pydelity sees the edit, checks
the file and maps the document to your version. Runs without `--overwrite` keep
the edit. Delete the file, or rerun every page with `--overwrite --no-pause`, to
get a proposal again. Deleting it costs nothing when the proposal is still
saved. `--overwrite --no-pause` pays for every step and can replace the edit
even if the run then fails, so copy the file out of the output folder first if
you want to keep it. With only some pages selected, it costs money and gives no
new proposal. See
[Edit the proposed schema](../guides/domain-schema/#edit-the-proposed-schema).

### Can I use my own schema?

Yes. Pass `--schema my_schema.json`. pydelity checks it before any request and
the model maps the document to it. It must use only the JSON Schema keywords
pydelity accepts, give every array of objects an `x-key` (its key fields, or
`"position"`) and put `x-verbatim` only on strings. It need not have
`other_text`. See
[Use your own schema](../guides/domain-schema/#use-your-own-schema).

### Why did my run stop after assembly or translation?

By default, a run in which assembly asked the model for a decision, a chain or
the outline stops before the domain schema, or before translation when
`translate_to` is set, so you can check the document first. A run in which
translation made new translations stops before the domain schema too. Run the
same command again to go on, or add `--no-pause` to run every step at once. See
[Check the document first](../guides/domain-schema/#check-the-document-first).

### Can I skip the domain schema?

Yes. Add `--document-only` (`document_only: true` in a config file,
`document_only=True` in Python). The run then ends once `document.json` is
written. See
[Stop at document.json](../guides/domain-schema/#stop-at-documentjson).

## About projection

### What does projection give me?

The domain schema filled with the document's content, in `domain.json`. The
model copies or quotes the printed text for each string the schema marks
`x-verbatim`, and each object cites the places in `document.json`, and the
pages, that its content came from. Code checks each answer, for example that a
quote is word for word in the text of its places. `domain_coverage.json` lists
the content that `domain.json` leaves out or holds only in part, section by
section, and why. See [Fill the domain schema](../guides/projection/).

### Does an empty coverage report mean nothing is missing?

No. The coverage report compares `domain.json` with `document.json`. Text that
page extraction missed is in neither, so it never shows as a gap. The report
also doesn't check that a value is right or in the right field. Compare the
extracted pages with the PDF too. See
[The coverage report](../guides/projection/#the-coverage-report).

### Why did my run stop after the domain schema?

By default, a run in which the domain schema wrote a new proposal or mapping
stops before projection, so you can check the schema first. Projection fills the
schema you have, so a change to it later asks the model again. Run the same
command again to go on, or add `--no-pause` to run every step at once. See
[Check the domain schema first](../guides/projection/#check-the-domain-schema-first).

### Can I skip projection?

Yes. Add `--schema-only` (`schema_only: true` in a config file,
`schema_only=True` in Python). The run then ends once the domain schema is made.
See
[Stop at the domain schema](../guides/projection/#stop-at-the-domain-schema).

## Verifiers

### Can pydelity double-check the model's answers?

Yes, if you turn on the verifiers with `--verify` (`verify: true` in a config
file, `verify=True` in Python). A verifier is a second request to the same
model. The survey's and page extraction's verifiers review the step's answer
against the PDF and may correct it. They look for mistakes code can't find, such
as a label that doesn't fit, a missed item or a wrong reading order. Page-break
verification's verifier judges each page break a second time without seeing the
first verdict, and each way the two verdicts differ goes on the review list.
Assembly's, translation's, the domain schema's and projection's verifiers review
each of their answers and may correct them. Verifiers are off by default because
each one adds cost. The survey's and the domain schema's verifiers send the
whole PDF again, page extraction's adds a request for every page, page-break
verification's a request for every page break, and assembly's, translation's and
projection's a request for every answer. Without them, every difference from
what pydelity measured goes on the review list. See
[Review answers with a verifier](../guides/verifiers/).

## Models and your data

### Which models can I use?

Anthropic, Google Gemini and OpenAI models that read PDFs and images and support
the `effort` setting. The default for every step is `anthropic:claude-opus-5-5`.
To use another model, give its ID with the provider in front, such as
`openai:gpt-6.2-astra` or `google:gemini-4-neon`. pydelity keeps no list of
models, so any model ID your provider accepts works. The Gemini models known to
work are `gemini-4-neon`, `gemini-4-carbon` and `gemini-4-hydrogen`, with your
key in `GOOGLE_API_KEY`. See
[Choose a model](../guides/models-and-providers/#choose-a-model).

### Does pydelity remove hidden or redacted content before sending the PDF?

No. pydelity doesn't find or remove redactions. The survey, assembly's outline
and the domain schema send the original PDF, with anything hidden in it, even
when recovery of concealed content is off. Remove content your provider must not
receive before you run pydelity.

Recovery is off by default. `--recover-obscured` turns it on for one run of one
PDF. Content that page extraction then reads from under a covered area goes to
the later steps' providers and into the output files and the report. See
[Covered and concealed content](../guides/page-extraction/#covered-and-concealed-content).

### What does pydelity send to the provider?

For the survey: the PDF, pydelity's instructions, a plain-text summary of what
it measured, and your `languages` and `advanced.survey.instructions` if you set
them. For page extraction: an image of each page, with images of its neighboring
pages for context (by default the page before and the page after), pydelity's
instructions, your `advanced.extraction.instructions` if you set them, and these
hints: the survey's results for that page, the page's repeated lines with their
stored text, and its fillable form fields with the values that show on the page.
With recovery on, it can also get a second image of the page. When the page's
stored text is readable, it also gets the page's stored lines as a spelling
guide. For page-break verification: images of the two pages of each break, their
items as page extraction recorded them, pydelity's instructions, the survey's
notes on how content continues across pages and its markers of where new units
of content start, and your `advanced.page_breaks.instructions` if you set them.
The survey's and page extraction's verifiers, when they are on, also get the
step's answer to review, the checks it still fails and its differences from the
hints. Page extraction's also gets copies of the page with the answer's boxes
drawn on it. Page-break verification's verifier gets the same request as the
first judgment, sent again. For assembly: images of the pages of each chain of
items that runs across pages, with those items and the verdicts, the whole PDF
for the outline with the headings, contents pages, bookmarks and the survey's
profile as hints, the document's texts for their plain versions, and your
`advanced.assembly.instructions` if you set them. For translation: the
document's texts and your `advanced.translation.instructions` if you set them.
For the domain schema: the whole PDF, the document's outline, units and page
furniture with their text as printed, your schema when you give one, and your
`advanced.schema.instructions` if you set them. For projection: the domain
schema, one window of the document's text as printed at a time, such as a
top-level section of the outline, with the headings above it and the page
furniture printed on its pages, and your `advanced.projection.instructions` if
you set them. When a request with the whole PDF is too long for the model, the
survey sends the PDF in page ranges, and the outline and the domain schema send
the document's text in its place. With the `styles` setting on, page
extraction's instructions also ask for the text's styles and the colors behind
table cells and boxes, and the requests for plain versions and translations, the
domain schema and projection show the styles and colors found. Only send a PDF
that you're allowed to share with your provider. See
[What is sent to the provider](../guides/models-and-providers/#what-is-sent-to-the-provider).

### What if my PDF is too long for the model?

The run goes on in most cases. When the provider rejects a request as longer
than the model's context window, the survey reads the PDF in page ranges, a
chain of content across many pages is joined in windows of pages, and assembly's
outline and the domain schema send the document's text in place of the PDF. The
review list says which requests saw the pages as text.

The run stops with an error in these cases:

- The document's text alone is too long for one request of the outline, the
  domain schema or the verifier of either.
- A request about one page of the survey, from the survey or its verifier, is
  still too long.
- A request about a window of two pages of a chain is still too long.
- A request from assembly's verifier about a chain is too long.
- A request that pydelity doesn't split is too long. These are the requests of
  page extraction, page-break verification, assembly's decisions and plain
  versions, translation and projection, and their verifiers.
- The provider rejects the PDF for its file size or its page count.

When a request is too long for the model's context window, set the step's model
to one with a larger context window. Use `model` for the survey, and the step's
own setting for the other steps, such as `advanced.assembly.model`. When the
provider rejects the PDF for its size or page count, check your provider's
limits. See [Large PDFs](../guides/models-and-providers/#large-pdfs).

### How long does the provider keep my PDF?

pydelity uploads the PDF to your provider account's file storage for the survey,
and for assembly's outline and the domain schema when they use another provider.
When the survey reads the PDF in page ranges, it uploads a PDF of each range's
pages too. By default Anthropic keeps an upload for 90 days and OpenAI for 30
days. Set `advanced.uploads.expiry_hours` to keep it for less time. Google keeps
an upload for 48 hours, and that can't be changed. Page extraction, page-break
verification and assembly's other requests send page images inside each request,
and translation and projection send only text. See
[How long the provider keeps your PDF](../guides/models-and-providers/#how-long-the-provider-keeps-your-pdf).

### Can I use pydelity without an API key?

Partly. Measuring a PDF, estimating the cost and reading an output folder work
without a key: in Python, use `ameasure`, `aestimate` and `load`. On the command
line, a run without a key still measures the PDF and saves `pdf_facts.json`,
then stops with exit code 2. See
[Check a PDF before you spend](../guides/python/#check-a-pdf-before-you-spend).

## Costs

### How much does a run cost?

It depends on the model and the PDF. Before spending anything, pydelity
estimates a likely cost for each step it will run. For a 6-page form with the
default model, the survey was about $0.41. Page extraction makes one request per
page, each with up to three page images by default, so its cost grows with the
number of pages you select. `advanced.extraction.neighbor_pages` changes how
many neighboring pages each request shows. See
[Choose the neighboring pages](../guides/page-extraction/#choose-the-neighboring-pages).
Page-break verification makes one request per page break, each with two page
images. Assembly makes one request per chain of items that runs across pages,
one for the outline and one per batch of texts for plain versions. It also makes
one for each page break whose two judgments differ. Translation makes one
request per batch of texts and, while `plain_text` is on, one per batch of
translations for their plain versions. The domain schema makes one request with
the whole PDF. For a 2-page form, its estimate was about $0.37. Projection makes
one request per window, such as a top-level section of the outline, and its
estimate for the same form was about $0.10. Turning on the verifiers adds a
request for the survey, each page, each page break and each of assembly's,
translation's, the domain schema's and projection's answers, which about doubles
the cost. On the command line pydelity then asks whether to go ahead. In Python,
`pydelity.aestimate` shows the estimate without an API key. See
[The estimate](../guides/costs/#the-estimate).

### Does running it again cost money again?

Usually not, if nothing that shapes the results has changed. pydelity reuses the
saved survey and page files and makes no model request. Each run with
`--overwrite` redoes and pays for every step, so leave it off to continue a run
that failed. Changing the survey's model, `languages`,
`advanced.survey.instructions`, or `advanced.survey.effort`, `check_retries` or
`max_output_tokens` runs the survey again at full cost. Other settings, such as
`max_cost` or `advanced.survey.request_timeout_seconds`, keep the saved survey.
A page is extracted again only when something it depends on changes, and a page
break is judged again only when one of its two page files or something else it
depends on changes. Turning the survey's or page extraction's verifier on redoes
the saved outputs that no verifier reviewed. Turning page-break verification's
verifier on keeps each saved verdict and asks only for its second judgment.
Assembly, translation, the domain schema and projection save each model answer,
and a run asks again only about what changed. New translations or plain versions
don't make the domain schema or projection ask again. See
[What gets reused](../guides/reruns/#what-gets-reused).

### How do I cap what a PDF can cost?

Set `max_cost`. It counts everything spent in the output folder, across runs.
When a run could go over it, or an earlier request's cost is unknown, the
command warns you and asks whether to continue. With `--yes`, it continues after
the warning. In Python, the run raises `BudgetExceededError` unless you pass
`allow_over_max_cost=True`. See
[Set a spending limit](../guides/costs/#set-a-spending-limit).

## Running pydelity

### Does it work on Windows?

Yes. pydelity runs on Windows, macOS and Linux with Python 3.13 or 3.14 (see
[Check your Python](../start/install/#check-your-python)). A few platforms have
no ready-built PyMuPDF 2 package, among them Intel Macs and Windows on ARM. See
[Check your platform](../start/install/#check-your-platform).

### Can I run it in a script, without the cost question?

Yes. Add `--yes` to skip the question, `--no-pause` to run every step in one go,
and use the exit code to tell how the run ended. See
[Run it in a script](../guides/command-line/#run-it-in-a-script) and
[Exit codes](../guides/command-line/#exit-codes).

### Can I use it in Jupyter?

Yes. pydelity's Python functions are async, and `await pydelity.arun(...)` works
directly in a notebook cell. The sync versions, such as `pydelity.run`, raise
`RuntimeError` there. See [Async and sync](../guides/python/#async-and-sync).
The [walkthrough notebook](../guides/python/#walk-through-every-step) runs every
step this way.

### A run stopped partway. Is my work lost?

No. `run.json` records how the run ended and why, and anything already finished
stays saved, including every page file, verdict file and model answer of
assembly, translation, the domain schema and projection written before the run
stopped. To continue, run the same command again without `--overwrite`, and with
`overwrite: false` if your config file turns it on. pydelity redoes only what is
missing. With `overwrite` on, it redoes and pays for every step again. A request
that was still open when the run stopped may be billed and sent again. See
[After a run that stopped or failed](../guides/reruns/#after-a-run-that-stopped-or-failed).

### Can I run pydelity on several PDFs at once?

Yes, as long as each PDF has its own output folder, which is the default. Don't
start two runs on the same output folder at once, because pydelity doesn't
detect it and the runs can overwrite each other's files. See
[One PDF per folder, one run at a time](../guides/reruns/#one-pdf-per-folder-one-run-at-a-time).

## License

### What license does pydelity use?

pydelity is MIT-licensed. PyMuPDF, which it depends on, is licensed under the
AGPL-3.0 or a commercial license from Artifex. See
[License](../start/install/#license).
