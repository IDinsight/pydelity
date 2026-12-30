---
title: Models and providers
description:
  Choose an Anthropic, Google Gemini or OpenAI model for each step, and learn
  what pydelity sends, how long the provider keeps your PDF and what happens
  when a request fails.
---

pydelity works with models from Anthropic, Google (Gemini) and OpenAI. You pick
one with the `model` setting, written as `<provider>:<model-id>`.

## Choose a model

Every step uses `anthropic:claude-opus-5-5` by default. To use an OpenAI model,
name it with the `openai:` prefix. To use a Gemini model, name it with the
`google:` prefix:

```sh
pydelity document.pdf --model openai:gpt-6.2-astra
pydelity document.pdf --model google:gemini-4-neon
```

```python
import pydelity

result = await pydelity.arun("document.pdf", model="google:gemini-4-neon")
```

`model` sets the model for every step. To use a different model for page
extraction, page-break verification, assembly, translation, the domain schema or
projection only, set `advanced.extraction.model`, `advanced.page_breaks.model`,
`advanced.assembly.model`, `advanced.translation.model`, `advanced.schema.model`
or `advanced.projection.model` in a config file or from Python. That step then
uses it in place of `model`, and the other steps still use `model`:

```yaml
model: anthropic:claude-opus-5-5
advanced:
  extraction:
    model: openai:gpt-6.2-astra
```

pydelity sends the model ID to the provider exactly as you give it. It keeps no
list of models, so you can use any model ID your provider accepts. The survey's
model must read PDFs, page extraction's and page-break verification's must read
images, assembly's must read both, and the domain schema's must read PDFs.
Translation and projection send only text. Every step's model must support the
`effort` setting (`advanced.survey.effort`, `advanced.extraction.effort`,
`advanced.page_breaks.effort`, `advanced.assembly.effort`,
`advanced.translation.effort`, `advanced.schema.effort` and
`advanced.projection.effort`). An older model that doesn't fails with the
provider's error.

Each provider needs its own API key: `ANTHROPIC_API_KEY`, `GOOGLE_API_KEY` or
`OPENAI_API_KEY`. A run that uses more than one provider needs each one's key.
See [Set your API key](../../start/install/#set-your-api-key).

### Gemini models

The Gemini models known to work with every step are `gemini-4-neon`,
`gemini-4-carbon` and `gemini-4-hydrogen`:

```yaml
model: google:gemini-4-neon
advanced:
  translation:
    model: google:gemini-4-hydrogen
```

pydelity reaches Gemini models through Google's Gemini API, with the key in
`GOOGLE_API_KEY`. It doesn't read `GEMINI_API_KEY`, and it doesn't use Vertex
AI. A Gemini model always thinks before it answers, and pydelity sends each
step's `effort` as Gemini's thinking level of the same name: `low`, `medium` or
`high`.

Other Gemini model IDs are sent as given too. Most steps allow 128,000 output
tokens by default. A model that gives fewer in one answer, such as a Gemini 3
model, needs each of those steps' `max_output_tokens` lowered to that model's
maximum.

## What is sent to the provider

The survey, assembly's outline and the domain schema send the original PDF file,
with everything stored in it, to their step's provider. This includes text under
a black box, hidden layers and form values that the pages don't show. It holds
whether recovery of concealed content is on or off. pydelity removes nothing
from the PDF, so take out anything your provider must not receive before you run
it. See
[Covered and concealed content](../page-extraction/#covered-and-concealed-content).

For the survey, pydelity sends the provider:

- the PDF itself
- pydelity's instructions for the survey
- a plain-text summary of what it measured in the PDF, and the repeated lines it
  found, given as hints that the PDF itself overrides
- your `languages` and `advanced.survey.instructions`, if you set them

With the survey's verifier on, a second request sends the same PDF again, with
the survey's answer, the checks it still fails and its differences from the
measured facts. When a request with the whole PDF is too long for the model, the
survey sends the PDF in page ranges instead. See [Large PDFs](#large-pdfs).

For page extraction, each request extracts one page and carries:

- an image of the page, turned upright, and how far it was turned
- images of the neighboring pages the PDF has, by default the page before and
  the page after, each turned upright, with a line that names each one and says
  it is for context only. `advanced.extraction.neighbor_pages` sets how many
  pages on each side, from 0 to 2. See
  [Choose the neighboring pages](../page-extraction/#choose-the-neighboring-pages).
- pydelity's instructions for page extraction, with the labels the survey found
- hints about the page, which the image overrides: the writing direction the
  survey found, the page's repeated lines with their stored text and what the
  survey found each one to be, such as page furniture, and its fillable form
  fields, if it has any, with the values that show on the page
- the stored lines that show on the page as a spelling guide, when its stored
  text is readable and `advanced.extraction.spelling_guide` is on. See
  [The spelling guide](../page-extraction/#the-spelling-guide).
- your `advanced.extraction.instructions`, if you set them
- with recovery on, a second image of the page that shows covered content, when
  pydelity can make one
- with page extraction's verifier on, a second request with the extraction to
  review, the checks it still fails, its differences from the hints, and copies
  of the page with the answer's boxes outlined and numbered

Page extraction doesn't send the PDF. Of the text stored in the PDF, it sends
only text that shows on the page: its repeated lines, its form fields' values
and, with the spelling guide, its stored lines. The verifier's request also
quotes the stored lines that a text difference is about.

For page-break verification, each request carries one break:

- an image of each of the break's two pages, turned upright
- each page's items as page extraction recorded them, with their IDs, boxes and
  content, and its writing direction and column order
- pydelity's instructions for page-break verification
- the survey's notes on how content continues across pages and its start
  markers, as hints that the pages override
- your `advanced.page_breaks.instructions`, if you set them
- with page-break verification's verifier on, the same request sent a second
  time, with nothing from the first verdict

Page-break verification sends neither the PDF nor any text stored in it.

For assembly, each request is one of four kinds:

- a decision, at a break whose two verdicts differ: the break's request as
  page-break verification sends it, with both verdicts
- a chain of items that the verdicts link across pages: an image of each of the
  chain's pages, turned upright, the chain's items on them with their IDs, boxes
  and content, and what each verdict says about them
- the outline: the whole PDF, with the heading units, the contents-page units,
  the PDF's bookmarks and the survey's profile as hints that the PDF overrides
- plain versions: a batch of the document's texts, each with its language

Each carries pydelity's instructions for assembly and your
`advanced.assembly.instructions`, if you set them. Only the outline's request
carries the PDF, and none sends the text stored in the PDF. With assembly's
verifier on, a second request sends the same request again with the answer and
the checks it still fails. When a chain's request is too long for the model, the
chain is joined in windows of pages. When the outline's request is too long, it
goes again with every unit of the document in place of the PDF. See
[Large PDFs](#large-pdfs).

For translation, each request carries a batch of the document's texts in reading
order, each with its language, pydelity's instructions and your
`advanced.translation.instructions`, if you set them. A second kind of request
asks for the plain versions of a batch of translations. Translation sends no
image and no PDF. With translation's verifier on, a second request sends the
same request again with the answer.

For the domain schema, the one request carries the whole PDF, pydelity's
instructions, your `advanced.schema.instructions`, if you set them, and an
evidence pack that pydelity makes from `document.json`: the outline's sections,
the units in reading order and the page furniture, with the text as printed and
no plain versions or translations. A mapping to a schema of yours also carries
the schema. With the domain schema's verifier on, a second request sends the
same PDF and text again, with the answer and the checks it still fails. When a
request with the PDF is too long for the model, it goes again with the same text
and no PDF. See [What is sent](../domain-schema/#what-is-sent) and
[Large PDFs](#large-pdfs).

For projection, each request carries pydelity's instructions, your
`advanced.projection.instructions`, if you set them, the answer form that
pydelity makes from the domain schema, and the text of one window of
`document.json`, with the text as printed. A window is a top-level section of
the outline, or the text before the first heading, with the headings above it
and the page furniture printed on its pages. Projection sends no image and no
PDF. With projection's verifier on, a second request sends the same text again,
with the answer and the checks it still fails. See
[What is sent](../projection/#what-is-sent).

With the `styles` setting on, page extraction's instructions also ask for the
styles printed in the page's text and the colors printed behind its table cells
and boxes, and the verifier's request lists how the answer's styles and colors
differ from what pydelity measured on the page. The requests for plain versions
and translations, the domain schema's evidence pack and projection's windows
show each styled stretch of text with its styles, and the color behind each
table cell and box. No other request carries styles or colors. With `styles`
off, the default, no request mentions them. See
[Styles and fills](../page-extraction/#styles-and-fills).

No request asks a model to change its answer to match a hint. `summary` in
`pdf_facts.json` holds the measurements sent with the survey.

With recovery on, content that page extraction recovers from under covered areas
becomes part of the page files. Every later step then sends it to its provider
like any other text.

## How long the provider keeps your PDF

pydelity uploads the PDF to your provider account's file storage once for the
survey, then points each survey request at the upload. It records the upload in
`uploads.json` in the output folder, and later runs reuse it while at least an
hour is left before it expires. Assembly's outline request points at an upload
to assembly's provider, so it reuses the survey's upload when both use the same
provider, and uploads the PDF to the other provider when they don't. The domain
schema's requests do the same with the domain schema's provider. When the survey
reads the PDF in page ranges, it uploads a PDF of each range's pages too, named
after the PDF and the range's page indexes, such as
`document-pages-0000-0049.pdf`. `uploads.json` doesn't list these. Page
extraction, page-break verification and assembly's other requests send their
page images inside each request and upload nothing, and translation and
projection send only text.

By default the provider keeps the PDF for as long as it allows:

| Provider  | Kept by default       | `expiry_hours` can be |
| --------- | --------------------- | --------------------- |
| Anthropic | 2,160 hours (90 days) | 1 to 2,160            |
| Google    | 48 hours (2 days)     | 48 only               |
| OpenAI    | 720 hours (30 days)   | 1 to 720              |

To keep it for less time, set `advanced.uploads.expiry_hours` in a config file:

```yaml
advanced:
  uploads:
    # Delete the uploaded PDF from the provider after one day.
    expiry_hours: 24
```

A shorter time means later runs upload the PDF again more often. pydelity checks
`expiry_hours` against the survey's provider, and a value outside the range
above stops the run before anything is sent, with an error that names
`advanced.uploads.expiry_hours`. Google deletes every upload after 48 hours and
takes no other time, so an upload to Google is kept 48 hours whatever
`expiry_hours` says. To remove an upload sooner, delete it in your provider's
console or through its files API, using the `file_id` in `uploads.json`. Find
the uploads of page ranges by their names. For Google, `file_id` is the file's
URI. Uploads count toward your organization's file storage with the provider.

Google prepares each uploaded file before a request can use it. pydelity waits
for that, for up to the step's `request_timeout_seconds`.

If the upload fails, or Google can't prepare the file in that time, pydelity
warns you and sends the PDF inside each request of that step instead. Two upload
errors stop the run, because the request would fail the same way: an invalid API
key, and a PDF the provider rejects as too large.

## Large PDFs

pydelity doesn't check a PDF's size or page count against the model's limits,
because those limits change. It sends each request as it is. When the provider
rejects a request because it is longer than the model's context window, the step
sends it in smaller parts or as text, and the run goes on:

- **The survey** reads the PDF in page ranges. It cuts the pages into two
  ranges, the first one page longer when the count is odd, and asks about each
  in turn. Each request carries a PDF of only its range's pages, and each range
  still too long is cut in two again. Every page reaches the model as a PDF
  page, whether or not the PDF stores its text. A range after the first also
  gets the earlier ranges' answer about the whole document, such as its labels,
  its languages and which repeated lines are page furniture, so that the model
  keeps them the same. pydelity joins the answers into one `pdf_survey.json`,
  each range's regions and page ranges on its own pages only.
- **A chain** is joined in windows of pages that share one page, such as pages 1
  to 3 and 3 to 4 of a chain across pages 1 to 4, one request each, in reading
  order. Each window still too long is cut in two again. Every page of the chain
  reaches the model as an image, and each break between two pages lies inside
  one window. A window after the first also gets the units of the earlier
  windows that go on into its first page, and gives each of them again whole,
  with its pages added. Each window's answer is checked with the units before
  it. When one still fails a check after its retries, or doesn't join the chain,
  no later window is asked and the chain stays split. pydelity then checks the
  joined chain as it checks any chain.
- **The outline, the domain schema's proposal or mapping, and the verifier of
  either** go again with the document's text in place of the PDF. The outline's
  request then lists every unit of `document.json` in reading order, and the
  domain schema's request carries its evidence pack, which already holds every
  unit's printed text. The model no longer sees how the pages look, and sees
  figures only by their printed text and description. Each answer or review made
  this way puts a `pages_as_text` issue on the review list.

With a step's verifier on, it reviews each range's or window's answer before the
next one is asked. When only the survey verifier's request is too long, it
reviews the survey's answer in page ranges, cut from that answer the same way.
The verifier of the outline or the domain schema sends its text form as its
step's request does.

With `--verbose`, the log has a line for each request that was too long and what
the step does instead:

```text
blank.pdf: the survey's request with the whole PDF is too long for the survey model, anthropic:claude-opus-5-5, so the PDF is surveyed in page ranges
blank.pdf: surveying pages 1 to 2 (indexes 0 to 1)
blank.pdf: surveying pages 3 to 4 (indexes 2 to 3)
Chain u-p0000-002 across pages 1 to 4, joiner: the request is too long for the assembly model, anthropic:claude-opus-5-5, so its pages are cut into two windows that share a page
Outline, outliner: the request with the PDF is too long for the assembly model, anthropic:claude-opus-5-5, so it goes again with the document's text in place of the PDF
```

The review list names each request that sent the text in place of the PDF, with
its step, its role and the pages it saw as text, which are all of the PDF's
pages:

```text
  assembly: pages_as_text: the outliner saw pages 1 to 4 as text, not as PDF pages, because the request with the PDF was longer than the model's context window
  schema: pages_as_text: the proposer saw pages 1 to 4 as text, not as PDF pages, because the request with the PDF was longer than the model's context window
```

A range's answer that gives a region or a page range outside its own pages is
kept on its own pages only, and each such problem goes on the review list with
`survey` as its step, such as
`regions: a region is on page index 0, but this request's page indexes are 2-3`.
`pdf_survey.json` lists each range in `ranges`, and a chain's answer file in
`assembly/` lists each window in `windows`. `report.html` shows the survey's
page ranges and a row for each chain window. See
[pdf_survey.json](../outputs/#pdf_surveyjson).

Some runs still stop with an error, and the command exits with code 1:

- When the text alone is too long for the outline, the domain schema or the
  verifier of either, the run stops with an `AssemblyError` or a `SchemaError`
  such as this one:

  ```text
  Outline, outliner: the document's text is too long for one request to the assembly model, anthropic:claude-opus-5-5, even with no PDF. Set advanced.assembly.model to a model with a larger context window.
  ```

  The domain schema's message names `advanced.schema.model`.

- When the request for one page of the survey or its verifier, or for a window
  of two pages of a chain, is still too long, the run stops with the provider's
  error, a `ProviderError`. Its message adds that one page is the smallest range
  the survey can send and that you can set `model` to a model with a larger
  context window, or that two pages are the smallest window of a chain and that
  you can set `advanced.assembly.model`.
- When a request from assembly's verifier about a chain or a window of its pages
  is too long, the run stops with the provider's error, a `ProviderError`.
- Other requests are not split. These are the requests of page extraction,
  page-break verification, assembly's decisions and plain versions, translation
  and projection, and their verifiers. Page extraction sends up to three page
  images in each request, or up to five with
  `advanced.extraction.neighbor_pages` set to 2, and page-break verification
  sends two. Each image is sized to fit Anthropic's and OpenAI's image limits.
  Google states no limit on an image's size. Projection sends text only, and
  cuts a top-level section with more printed characters than half of
  `advanced.projection.max_output_tokens` into several windows, one request
  each. If a provider rejects one of these requests as too long, the run stops
  with a `ProviderError`. Choose a model with a larger context window for that
  step, with its own setting, such as `advanced.translation.model`.
- pydelity sends a request in parts or as text only when the provider says that
  it is longer than the model's context window. A PDF the provider rejects for
  its file size or its page count stops the run with a `ProviderError`, with the
  provider's own message in `provider_message`. Check your provider's
  documentation for its current limits on PDF size and pages.

A rejected request reports no usage, so it adds nothing to `cost.jsonl`. Each
range, window or text request is held to `max_cost` on its own before it is
sent, and `cost.jsonl` names a range's pages or a window's page indexes in its
`target`. The cost estimate prices the whole PDF and every page image, and names
the possible split as a reason the request count can grow. When a request is cut
or sent as text, pydelity estimates the smaller requests again and checks
`max_cost` before it sends them. A rerun with unchanged inputs reuses the
survey, the chains, the outline and the domain schema made this way, and asks
the model nothing for them. Ranges and windows are not saved one by one, so a
run that stops part way through them asks for all of them again.

## Failed requests and retries

When a request fails for a temporary reason, such as a dropped connection, a
timeout, a rate limit or a server error, the provider's SDK tries it again.
`advanced.provider_retries` sets how many times, from 0 to 10. The default is 2.
After the last retry, the run fails with a `ProviderError`.

Every step's requests stream except page-break verification's, so the provider
sends each answer in parts as the model writes it. A streamed request that fails
after its answer has started is not tried again. The run stops with a
`ProviderError` that says the answer stopped part way, and the next run asks for
that answer again.

What this page says the next run reuses holds with `overwrite` off. A run with
`overwrite` on redoes and pays for every step, so turn it off to continue after
a failure. See
[After a run that stopped or failed](../reruns/#after-a-run-that-stopped-or-failed).

How long pydelity waits for one request is set per step, with each step's
`request_timeout_seconds`, such as
`advanced.extraction.request_timeout_seconds`. The default is 3,600 seconds for
every step except page-break verification, whose default is 600 seconds, for one
break.

For a streamed request, the timeout limits each wait for the provider to
connect, take the request or send the next part of the answer, not the time the
whole answer takes. The model sends nothing while it thinks, so one wait can
last as long as its thinking. The default of 3,600 seconds is the time
Anthropic's SDK expects an answer of 128,000 tokens to take. If a slower model
times out while it thinks, raise that step's `request_timeout_seconds`.

Page extraction sends up to 8 pages' requests at the same time
(`advanced.extraction.concurrent_pages`), page-break verification up to 8
breaks' requests (`advanced.page_breaks.concurrent_breaks`), and assembly,
translation and projection up to 8 requests each
(`advanced.assembly.concurrent_requests`,
`advanced.translation.concurrent_requests` and
`advanced.projection.concurrent_requests`). The domain schema sends one request
at a time. If your provider account has low rate limits, runs can fail with
rate-limit errors after the retries. Lower these settings to send fewer requests
at once.

A request that times out on pydelity's side may still finish at the provider,
and the provider may still bill it. pydelity never sees what such a request
used, so it has no line in `cost.jsonl`. With retries, each timed-out attempt
can add cost of this kind. The same goes for requests still in flight when a run
stops. pydelity keeps such a request in `cost_state.json` with an unknown cost,
and later runs with `max_cost` set then ask before they send more. See
[Requests with an unknown cost](../costs/#requests-with-an-unknown-cost). A
streamed request that stops after its answer has started is recorded in
`cost.jsonl` with the tokens the provider reported until then, and the provider
may bill more. If you see timeouts, check your provider's usage page.

An SDK retry repeats the same request. It is separate from a check retry, which
sends an answer back to the model with its problems listed.

## When an answer fails a check

pydelity checks each answer in code before it uses it. Each step's checks
reference, such as the
[page extraction checks](../../reference/extraction-checks/), lists them. An
answer that fails a check goes back to the model with its failures listed, up to
the step's `check_retries` times (2 by default), such as
`advanced.extraction.check_retries`.

Some failures are strict. A strict failure breaks the answer's own form or what
its request gave it, such as a reference to an item the answer doesn't have, a
box outside the page or a value that isn't a number. Some answer always passes
such a check, whatever the document prints. The other failures rest on a rule
about what documents usually print or how they lay it out, and the document can
show that the rule doesn't fit. Code can't foresee every layout, and the model
sees the document, so the model has the final say on these failures.

The message that sends an answer back lists two groups of failures. The model
must fix each strict failure. It checks each other failure against what it sees,
such as the page image, the two pages of a break, the PDF or the window's text.
It fixes the failure where it is a mistake, and gives that part of its answer
again where what it sees shows the answer is right. A failure that is not strict
and was already on the model's previous answer isn't listed again.

pydelity then decides about each answer in this order:

1. An answer that passes every check is used.
2. An answer at the last allowed attempt is kept.
3. An answer whose failures are all not strict, each one also on the model's
   previous answer, is kept with no further request, even with retries left. Two
   failures are the same when the same check found them about the same item.
4. Any other answer goes back to the model.

So a strict failure goes back each time while retries remain, even when the
model gives it again. An answer with a new failure goes back too.

Each check a kept answer still fails goes on the review list. The issue's
`left_because` says why the answer was kept:

- `model_kept`: the failure is not strict, and the model gave it again after
  being told about it.
- `retries_ran_out`: any other failure. The answer was kept because no retries
  were left.
- `rechecked`: pydelity found the failure later, when it checked a saved answer
  again. A strict failure found this way sends the request once more. A failure
  that already used up its retries isn't asked about again.

`report.html` shows "(kept as the model gave it)" or "(kept with no retries
left)" after the issue's message, or says that the failure was found on a local
recheck. Each failure in the answer's saved checks, such as a page file's
`checks`, has the same `left_because`. A hint difference never sends an answer
back, so its `left_because` is `null`.

These failures are not strict:

| Step                    | Check           | Failure that is not strict                                                                                                                                   |
| ----------------------- | --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Page extraction         | `content`       | A table with no text in any cell, and a table row that is one cell across every column holding a heading line followed by lines that start with list markers |
| Page extraction         | `boxes`         | Two items with the same box                                                                                                                                  |
| Page extraction         | `containers`    | An item or container outside its container's box                                                                                                             |
| Page extraction         | `captions`      | A caption that names no item on its page and sets no `caption_of_page`                                                                                       |
| Page-break verification | `caption_links` | A caption link that disagrees with page extraction's `caption_of_page`                                                                                       |
| Page-break verification | `joins`         | A `level_change` that goes back out too far                                                                                                                  |
| Page-break verification | `joins`         | A `continue_entry` piece that starts in a list entry with its own number or bullet                                                                           |
| Page-break verification | `header_rows`   | A repeated header row that matches no row of the earlier table                                                                                               |
| Page-break verification | `repeats`       | A repeated item, or a `repeat` cell, whose text matches no text on the earlier page                                                                          |
| Page-break verification | `markers`       | A continuation marker that isn't in the text that carries it                                                                                                 |
| Domain schema           | `enums`         | An enum value that isn't printed in the document                                                                                                             |
| Domain schema           | `reach`         | A record type that no entry reaches                                                                                                                          |
| Projection              | `shape`         | A record that lacks a key field, or a required property that only its window can give                                                                        |

Every other failure is strict. Every failure of the survey, assembly and
translation is strict, so their answers go back until they pass or retries run
out. Each checks reference also names the failures that are not strict under
their check.

A verifier's correction follows the same rule. A correction whose failures are
all not strict, each one also on the verifier's previous correction, isn't sent
back again. A correction that still fails a check isn't used, and the step keeps
its own answer. See
[What the verifier changes](../verifiers/#what-the-verifier-changes).

## When the survey fails

The survey itself can fail even when every request succeeds:

- The model refuses to answer.
- The answer runs out of output tokens. Lower `advanced.survey.effort` so that
  the model thinks less. With the default model,
  `advanced.survey.max_output_tokens` is already the most it gives.
- The model never gives an answer in the form pydelity expects.

The same goes for the survey's verifier, when it is on. These raise a
`SurveyError` in Python, and the command exits with code 1, with no new
`pdf_survey.json` saved. An answer that is well formed but fails one of the
[survey checks](../../reference/survey-checks/) is not a failure. pydelity sends
it back to the model with the problems listed, up to
`advanced.survey.check_retries` times, then keeps the last answer and adds each
remaining problem to the review list. Every survey failure is strict. See
[When an answer fails a check](#when-an-answer-fails-a-check). A difference from
the measured facts is never sent back and never fails the survey.

## When page extraction fails

A page fails in the same three ways: the model refuses, its answer runs out of
output tokens (lower `advanced.extraction.effort`, since
`advanced.extraction.max_output_tokens` is already the most the default model
gives), or it never gives an answer in the form pydelity expects. A provider
error that lasts through the retries fails the page too.

When a page fails, the run stops: pages still in progress are canceled and no
new page starts. The command shows the error, which names the page, and exits
with code 1. In Python, the error is an `ExtractionError` or a `ProviderError`.
Page files already written stay saved, and the next run extracts only the pages
that don't have one.

An answer that fails one of the
[page extraction checks](../../reference/extraction-checks/) is not a failure.
pydelity sends it back up to `advanced.extraction.check_retries` times, under
the rule in [When an answer fails a check](#when-an-answer-fails-a-check), and
puts what the kept answer still gets wrong on the review list. A difference from
the page's hints is never sent back and never fails a page. See
[How a page is checked](../page-extraction/#how-a-page-is-checked).

## When page-break verification fails

A page break fails in the same ways: the model refuses, its answer runs out of
output tokens (raise `advanced.page_breaks.max_output_tokens`, or lower
`advanced.page_breaks.effort`), or it never gives a verdict in the form pydelity
expects. A provider error that lasts through the retries fails the break too.

When a break fails, the run stops: breaks still in progress are canceled and no
new break starts. The command shows the error and exits with code 1. In Python,
the error is a `PageBreakError` or a `ProviderError`. A `PageBreakError` names
the break's two pages and the request that failed: `judge` for the request that
judges the break, or `verifier`. A `ProviderError` names the step, the page
before the break and the request. Verdict files already written stay saved, and
the next run judges only the breaks that don't have one. When only the
verifier's request failed, the break's first verdict is already saved, so the
next run with the verifier on asks only for the second judgment.

A verdict that fails one of the
[page-break checks](../../reference/page-break-checks/) is not a failure.
pydelity sends it back up to `advanced.page_breaks.check_retries` times, under
the rule in [When an answer fails a check](#when-an-answer-fails-a-check), and
puts what the kept verdict still gets wrong on the review list. A difference
from the survey's start markers is never sent back and never fails a break. See
[How a verdict is checked](../page-breaks/#how-a-verdict-is-checked).

## When assembly fails

An assembly request fails in the same ways: the model refuses, its answer runs
out of output tokens, or it never gives an answer in the form pydelity expects.
A provider error that lasts through the retries fails it too. When an answer
runs out of output tokens, lower `advanced.assembly.effort` so that the model
thinks less. The error also suggests raising
`advanced.assembly.max_output_tokens`, which helps only with a model that gives
more output tokens in one answer than the setting. With the default model, the
default is already the most it gives. See
[Choose the model](../assembly/#choose-the-model).

When a request fails, the run stops: requests still in progress are canceled and
no new one starts. The command shows the error and exits with code 1. In Python,
the error is an `AssemblyError` or a `ProviderError`. An `AssemblyError` names
the request's role (`arbiter`, `joiner`, `outliner`, `simplifier` or `verifier`)
and what it was about: a break, a chain, the outline or a batch of texts. No
`document.json` is written, and an earlier one stays as it was. The answers
already saved in `assembly/` stay, and the next run asks only for the rest.

An answer that fails one of the
[assembly checks](../../reference/assembly-checks/) is not a failure. pydelity
sends it back up to `advanced.assembly.check_retries` times. Every assembly
failure is strict. Then a chain stays split, and the outline, a decision or a
batch of plain versions is used with what is still wrong on the review list. See
[How an answer is checked](../assembly/#how-an-answer-is-checked).

Assembly also fails, with an `AssemblyError`, when the assembled document would
leave out, add or repeat a piece of a page file. The error names those pieces.

## When translation fails

A translation request fails in the same ways, and the run stops with a
`ProviderError` or a `TranslationError`. A `TranslationError` names the
request's role (`translator`, `simplifier` or `verifier`) and its batch. If a
batch runs out of output tokens, lower `advanced.translation.effort`. With the
default model, `advanced.translation.max_output_tokens` is already the most it
gives. `document.json` keeps what assembly wrote, and the answers already saved
in `translation/` stay for the next run. A batch that fails the
[translation checks](../../reference/translation-checks/) is sent back up to
`advanced.translation.check_retries` times, then used with what is still wrong
on the review list. Every translation failure is strict.

## When the domain schema fails

A domain schema request fails in the same ways, and the run stops with a
`ProviderError` or a `SchemaError`. A `SchemaError` names the request's role:
`proposer`, `mapper` or `verifier`. When an answer runs out of output tokens,
lower `advanced.schema.effort` so that the model thinks less. With the default
model, `advanced.schema.max_output_tokens` is already the most it gives. A
proposed schema that holds `NaN` or an infinity at its last allowed attempt
can't be saved as JSON, so it fails with a `SchemaError` too. The command shows
the error and exits with code 1. Without `overwrite`, `schema_proposed.json` and
`schema_notes.json` stay as they were, and an answer already saved in `schema/`
stays for the next run.

A proposal or mapping that fails the
[domain schema checks](../../reference/schema-checks/) is not a failure.
pydelity sends it back up to `advanced.schema.check_retries` times, under the
rule in [When an answer fails a check](#when-an-answer-fails-a-check), then uses
the kept answer with what is still wrong on the review list. A schema of yours,
or an edited `schema_proposed.json`, that fails its checks stops the run before
any request, with a `ConfigError` and exit code 2. See
[Make the domain schema](../domain-schema/).

## When projection fails

A projection request fails in the same ways, and the run stops with a
`ProviderError` or a `ProjectionError`. A `ProjectionError` names the window and
the request's role, `projector` or `verifier`:

```text
Projection window section:u-p0000-001, projector: the model used all 128,000 output tokens before finishing its answer. Raise advanced.projection.max_output_tokens, or lower advanced.projection.effort.
```

With the default model, `advanced.projection.max_output_tokens` is already the
most it gives, so lower `advanced.projection.effort` so that the model thinks
less. The command shows the error and exits with code 1. The windows' answers
already saved in `projection/` stay for the next run, and `domain.json` and
`domain_coverage.json` stay as they were.

An answer that fails the [projection checks](../../reference/projection-checks/)
is not a failure. pydelity sends it back up to
`advanced.projection.check_retries` times, under the rule in
[When an answer fails a check](#when-an-answer-fails-a-check), then uses the
kept answer with what is still wrong on the review list. See
[Fill the domain schema](../projection/).
