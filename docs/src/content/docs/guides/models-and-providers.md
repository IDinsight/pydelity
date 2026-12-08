---
title: Models and providers
description:
  Choose an Anthropic or OpenAI model for each step, and learn what pydelity
  sends, how long the provider keeps your PDF and what happens when a request
  fails.
---

pydelity works with models from Anthropic and OpenAI. You pick one with the
`model` setting, written as `<provider>:<model-id>`.

## Choose a model

Every step uses `anthropic:claude-opus-5-5` by default. To use an OpenAI model,
name it with the `openai:` prefix:

```sh
pydelity document.pdf --model openai:gpt-6.2-astra
```

```python
import pydelity

result = await pydelity.arun("document.pdf", model="openai:gpt-6.2-astra")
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

Each provider needs its own API key: `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`. A
run that uses both providers needs both keys. See
[Set your API key](../../start/install/#set-your-api-key).

## What is sent to the provider

For the survey, pydelity sends the provider:

- the PDF itself
- pydelity's instructions for the survey
- a plain-text summary of what it measured in the PDF, and the repeated lines it
  found, given as hints that the PDF itself overrides
- your `languages` and `advanced.survey.instructions`, if you set them

With the survey's verifier on, a second request sends the same PDF again, with
the survey's answer, the checks it still fails and its differences from the
measured facts.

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
  fields, if it has any, with their stored values
- your `advanced.extraction.instructions`, if you set them
- with page extraction's verifier on, a second request with the extraction to
  review, the checks it still fails and its differences from the hints

Page extraction doesn't send the PDF. Of the text stored in the PDF, it sends
only the page's repeated lines and its form fields' values. The verifier's
request also quotes the stored lines that a text difference is about.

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
the checks it still fails.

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
same PDF and text again, with the answer and the checks it still fails. See
[What is sent](../domain-schema/#what-is-sent).

For projection, each request carries pydelity's instructions, your
`advanced.projection.instructions`, if you set them, the answer form that
pydelity makes from the domain schema, and the text of one window of
`document.json`: a section, the text before the first heading, or a unit or box
the notes place on their own, with the text as printed. Projection sends no
image and no PDF. With projection's verifier on, a second request sends the same
text again, with the answer and the checks it still fails. See
[What is sent](../projection/#what-is-sent).

No request asks a model to change its answer to match a hint. Run with
`--verbose` to see the text sent with the survey.

## How long the provider keeps your PDF

pydelity uploads the PDF to your provider account's file storage once for the
survey, then points each survey request at the upload. It records the upload in
`uploads.json` in the output folder, and later runs reuse it while at least an
hour is left before it expires. Assembly's outline request points at an upload
to assembly's provider, so it reuses the survey's upload when both use the same
provider, and uploads the PDF to the other provider when they don't. The domain
schema's requests do the same with the domain schema's provider. Page
extraction, page-break verification and assembly's other requests send their
page images inside each request and upload nothing, and translation and
projection send only text.

By default the provider keeps the PDF for as long as it allows:

| Provider  | Kept by default       | `expiry_hours` can be |
| --------- | --------------------- | --------------------- |
| Anthropic | 2,160 hours (90 days) | 1 to 2,160            |
| OpenAI    | 720 hours (30 days)   | 1 to 720              |

To keep it for less time, set `advanced.uploads.expiry_hours` in a config file:

```yaml
advanced:
  uploads:
    # Delete the uploaded PDF from the provider after one day.
    expiry_hours: 24
```

A shorter time means later runs upload the PDF again more often. To remove an
upload sooner, delete it in your provider's console or through its files API,
using the `file_id` in `uploads.json`. Uploads count toward your organization's
file storage with the provider.

If the upload fails, pydelity warns you and sends the PDF inside each request of
that step instead. Two upload errors stop the run, because the request would
fail the same way: an invalid API key, and a PDF the provider rejects as too
large.

## Large PDFs

pydelity doesn't check a PDF's size or page count against the model's limits,
because those limits change. It sends the PDF and, if the provider rejects it,
shows the provider's error. The command exits with code 1. In Python, the error
is a `ProviderError`, with the provider's own message in `provider_message`.

A rejected request reports no usage, so it adds nothing to `cost.jsonl`. Check
your provider's documentation for its current limits on PDF size and pages.

Page extraction sends up to three page images in each request, or up to five
with `advanced.extraction.neighbor_pages` set to 2, and page-break verification
sends two. Each image is sized to fit both providers' image limits, so the PDF's
length doesn't matter there. Assembly's outline request carries the whole PDF,
as the survey does. The domain schema's request carries the whole PDF and the
evidence pack, which grows with the document's text, so both together must fit
in the model's context window. A chain request carries one image for each page
the chain spans, so a table or list that runs over many pages makes a large
request, which the provider can reject. Projection sends text only, and cuts a
window of more than 60,000 printed characters into chunks at unit boundaries,
one request each.

## Failed requests and retries

When a request fails for a temporary reason, such as a dropped connection, a
timeout, a rate limit or a server error, the provider's SDK tries it again.
`advanced.provider_retries` sets how many times, from 0 to 10. The default is 2.
After the last retry, the run fails with a `ProviderError`.

Assembly's, the domain schema's and projection's requests stream, so the
provider sends each answer in parts as the model writes it. A streamed request
that fails after its answer has started is not tried again. The run stops with a
`ProviderError` that says the answer stopped part way, and the next run asks for
that answer again.

How long pydelity waits for one request is set per step:
`advanced.survey.request_timeout_seconds` (900 seconds by default, which leaves
room for a long PDF), `advanced.extraction.request_timeout_seconds` (600 seconds
by default, for one page), `advanced.page_breaks.request_timeout_seconds` (600
seconds by default, for one break), `advanced.assembly.request_timeout_seconds`
(3,600 seconds by default), `advanced.translation.request_timeout_seconds` (600
seconds by default, for one batch of texts),
`advanced.schema.request_timeout_seconds` (3,600 seconds by default) and
`advanced.projection.request_timeout_seconds` (3,600 seconds by default).

For assembly's, the domain schema's and projection's streamed requests, the
timeout limits each wait for the provider to connect, take the request or send
the next part of the answer, not the time the whole answer takes. The model
sends nothing while it thinks, so one wait can last as long as its thinking. The
default is the time Anthropic's SDK expects an answer of 128,000 tokens to take.
If a slower model times out while it thinks, raise
`advanced.assembly.request_timeout_seconds`,
`advanced.schema.request_timeout_seconds` or
`advanced.projection.request_timeout_seconds`.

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
used, so it is missing from `cost.jsonl`. With retries, each timed-out attempt
can add cost of this kind. The same goes for requests still in flight when a run
stops. An assembly, domain schema or projection request that stops after its
answer has started is recorded in `cost.jsonl` with the tokens the provider
reported until then, and the provider may bill more. If you see timeouts, check
your provider's usage page.

## When the survey fails

The survey itself can fail even when every request succeeds:

- The model refuses to answer.
- The answer runs out of output tokens. Raising
  `advanced.survey.max_output_tokens` can help.
- The model never gives an answer in the form pydelity expects.

The same goes for the survey's verifier, when it is on. These raise a
`SurveyError` in Python, and the command exits with code 1, with no new
`pdf_survey.json` saved. An answer that is well formed but fails one of the
[survey checks](../../reference/survey-checks/) is not a failure. pydelity sends
it back to the model with the problems listed, up to
`advanced.survey.check_retries` times, then keeps the last answer and adds each
remaining problem to the review list. A difference from the measured facts is
never sent back and never fails the survey.

## When page extraction fails

A page fails in the same three ways: the model refuses, its answer runs out of
output tokens (raise `advanced.extraction.max_output_tokens`, which includes the
model's thinking), or it never gives an answer in the form pydelity expects. A
provider error that lasts through the retries fails the page too.

When a page fails, the run stops: pages still in progress are canceled and no
new page starts. The command shows the error, which names the page, and exits
with code 1. In Python, the error is an `ExtractionError` or a `ProviderError`.
Page files already written stay saved, and the next run extracts only the pages
that don't have one.

An answer that fails one of the
[page extraction checks](../../reference/extraction-checks/) is not a failure.
pydelity sends it back up to `advanced.extraction.check_retries` times, then
keeps the last answer and puts what is still wrong on the review list. A
difference from the page's hints is never sent back and never fails a page. See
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
pydelity sends it back up to `advanced.page_breaks.check_retries` times, then
keeps the last verdict and puts what is still wrong on the review list. A
difference from the survey's start markers is never sent back and never fails a
break. See [How a verdict is checked](../page-breaks/#how-a-verdict-is-checked).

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
sends it back up to `advanced.assembly.check_retries` times. Then a chain stays
split, and the outline, a decision or a batch of plain versions is used with
what is still wrong on the review list. See
[How an answer is checked](../assembly/#how-an-answer-is-checked).

Assembly also fails, with an `AssemblyError`, when the assembled document would
leave out, add or repeat a piece of a page file. The error names those pieces.

## When translation fails

A translation request fails in the same ways, and the run stops with a
`ProviderError` or a `TranslationError`. A `TranslationError` names the
request's role (`translator`, `simplifier` or `verifier`) and its batch. Raise
`advanced.translation.max_output_tokens` if a batch runs out of output tokens.
`document.json` keeps what assembly wrote, and the answers already saved in
`translation/` stay for the next run. A batch that fails the
[translation checks](../../reference/translation-checks/) is sent back up to
`advanced.translation.check_retries` times, then used with what is still wrong
on the review list.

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
pydelity sends it back up to `advanced.schema.check_retries` times, then uses it
with what is still wrong on the review list. A schema of yours, or an edited
`schema_proposed.json`, that fails its checks stops the run before any request,
with a `ConfigError` and exit code 2. See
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
`advanced.projection.check_retries` times, then uses it with what is still wrong
on the review list. See [Fill the domain schema](../projection/).
