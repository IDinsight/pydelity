---
title: Control costs
description:
  See what a run will cost before it starts, set a spending limit and find what
  each run spent.
---

Each step sends your PDF, its pages or its text to a paid model. pydelity shows
what it expects to spend before it starts, lets you set a limit and records what
every request cost.

## The estimate

Before any model request, pydelity estimates each step the run will do. For a
2-page scanned form, the survey's estimate looked like this:

```text
Survey cost estimate: about $0.24 (up to 3 requests to anthropic:claude-opus-5-5)
Spent so far in this output folder: $0.00; max_cost: not set
```

on the next run, page extraction's:

```text
Extraction cost estimate: about $0.27 (2 pages, up to 6 requests to anthropic:claude-opus-5-5)
```

and, on the run after that, page-break verification's, for the form's one break:

```text
Page-break verification cost estimate: about $0.15 (1 break, up to 3 requests to anthropic:claude-opus-5-5)
```

then assembly's:

```text
Assembly cost estimate: about $0.10 (up to 6 requests to anthropic:claude-opus-5-5)
```

and, with `--translate-to fr`, translation's:

```text
Translation cost estimate: about $0.20 (up to 6 requests to anthropic:claude-opus-5-5)
```

then the domain schema's:

```text
Domain schema cost estimate: about $0.36 (up to 3 requests to anthropic:claude-opus-5-5)
```

and last, on the run after that, projection's:

```text
Projection cost estimate: about $0.09 (up to 3 requests to anthropic:claude-opus-5-5)
```

- **About** is the likely cost. For the survey, that is one request with an
  answer of typical length. For page extraction, it is one request to read each
  page, with an answer that grows with how much text the page holds. For
  page-break verification, it is one request for each break, with an answer of
  typical length. For assembly, it is one request for each decision and each
  chain, one for the outline and one for each batch of plain versions, each with
  an answer of typical length. For translation, it is one request for each batch
  of texts and one for each batch of their plain versions. For the domain
  schema, it is one request for the proposal or the mapping, with an answer of
  typical length. For projection, it is one request for each window, with an
  answer that grows with how much text the window holds. A step whose verifier
  is on adds the verifier's requests, and its line names it, such as
  `Extraction with its verifier cost estimate`. For the same form, that about
  doubled each step's likely cost. See
  [Review answers with a verifier](../verifiers/#what-a-verifier-costs). The
  likely cost counts answers of typical length, so it changes with a step's
  `max_output_tokens` only when the setting is lower than that.
- **Up to N requests** is the most requests the step could send, counting every
  check retry of each request and, when it is on, the verifier's requests. A
  provider's own retries of a failed request aren't counted. An answer that
  passes its checks needs no retry, so a step often sends fewer.

The survey's estimate counts the PDF's pages and the text sent with it. Page
extraction's counts each page's image, the images of the neighboring pages its
requests show (`advanced.extraction.neighbor_pages`), and the text sent with
each page, the stored characters of a page that gets a
[spelling guide](../page-extraction/#the-spelling-guide) included, for the pages
that will be extracted: the selected pages without a saved page file that still
fits, or every selected page with `overwrite`. Page-break verification's counts
two page images and both pages' items for each break that will be judged: the
breaks without a saved verdict that still fits, or every break with `overwrite`.
With the verifier on, a break whose saved verdict has no second judgment counts
only the verifier's request. A break where a page has no content items needs no
request and costs nothing.

Assembly's estimate counts the requests with no saved answer to reuse: each
decision and chain with its page images, the outline with the whole PDF, and the
texts to send for their plain versions. Once the verdicts exist, it counts each
chain they link. Before the page files and verdicts exist, it can't tell which
breaks carry content across, so it counts a possible chain across each break's
two pages. Most breaks join nothing, so the likely cost counts a quarter of each
possible chain's cost, and the request count includes each possible chain. It
also counts each page's stored text for the plain versions then. The outline's
PDF counts 3,000 tokens a page, or the provider's own figure when that is lower.
The survey's estimate uses the provider's figure. With page-break verification's
verifier on and before the verdicts exist, assembly's request count also
includes a decision at each break, since any break's two judgments could differ.
The likely cost counts none of these decisions. Once the verdicts exist, the
estimate counts a decision only at each break whose two judgments differ.

Translation's estimate counts the texts with no saved translation. When assembly
will write a new `document.json` and the estimate is made before it does,
translation's estimate counts every page's stored text instead, so it can be
higher than what translation sends. The estimate is made before then by
`aestimate` or `estimate`, by an earlier step of the run that sends requests, or
by assembly before its first request. When assembly makes `document.json` again
from saved answers alone, it sends no request and makes no estimate. Translation
then makes its estimate from the new `document.json` and counts only the texts
with no saved translation.

The domain schema's estimate counts the whole PDF, at 3,000 tokens a page or the
provider's own figure when that is lower, and the evidence pack made from
`document.json`. When assembly will write a new `document.json` and the estimate
is made before it does, it counts every page's stored text in place of the
evidence pack. A mapping's typical answer is shorter than a proposal's, so
mapping the document to a schema of yours costs less. For the form above, the
estimate was about $0.12 for a mapping. A saved answer that will be reused costs
nothing.

The domain schema's estimate can come out lower or higher than what the step
pays. Anthropic bills the step's input as a cache write, which costs more than
the plain input the estimate prices. The PDF and the evidence pack can also take
more or fewer tokens than the estimate counts, and a check retry or a longer
answer adds to the cost.

Projection's estimate counts each window with no saved answer: its text, the
answer form and pydelity's instructions, with an answer of one output token for
each printed character of the window, plus 1,000. Every window sends the
instructions and the answer form alike, so the provider serves them from its
prompt cache once the first requests have run. The estimate prices them as plain
input for the first `advanced.projection.concurrent_requests` windows, and at
the model's cache-read price for the others. Before `schema_notes.json` exists,
it can't tell which windows the notes will make, so it splits the document's
printed text, or every page's stored text before `document.json` exists, into
windows of a typical size, and counts an answer form of typical size when the
domain schema will propose one. For the form above, the first run with
`--no-pause` estimated projection at about $0.07, and the run after the domain
schema at about $0.09. Anthropic bills the shared part as a cache write the
first time, which costs more than the plain input the estimate prices, and an
answer can take more or fewer tokens than the estimate counts. So the estimate
can come out lower or higher than what the step pays.

Where an estimate counts a page's stored text, a scanned page with little stored
text gets only a small allowance, so the estimate can be low. Each estimate is a
rough guide, and real costs can differ.

The estimate doesn't know whether a request will be too long for the model's
context window. It prices the survey's, the outline's and the domain schema's
requests with the whole PDF and each chain's request with all its page images,
even when the run then reads the PDF in page ranges, joins a chain in windows of
pages or sends the document's text in place of the PDF. See
[Large PDFs](../models-and-providers/#large-pdfs).

The estimate covers only the steps the run will reach. A run that pauses after
the survey shows only the survey's estimate, and a run that pauses after page
extraction leaves page-break verification and the steps after it out. A run in
which a page will have no current page file leaves out page-break verification
and assembly, and a PDF with one page leaves out page-break verification. A run
that will pause after page-break verification leaves out assembly. A run that
will pause after assembly leaves out translation, the domain schema and
projection, and a run that will pause after translation leaves out the domain
schema and projection. A run that will pause after the domain schema, because it
makes a new proposal or mapping, leaves out projection. Translation is in the
estimate only while `translate_to` is set, the domain schema only while
`document_only` is off, and projection only while `document_only` and
`schema_only` are off. With `--no-pause`, the first run shows every step's
estimate.

To see the estimate without running anything, use Python. No API key is needed:

```python
import pydelity

# pause=False includes page extraction, even before a survey exists.
estimate = await pydelity.aestimate("document.pdf", pause=False, pages="1-10")
print(estimate.expected_usd)
for step in estimate.steps:
    print(step.name, step.expected_usd, step.requests_max)
```

A step whose saved output would be reused costs nothing, and the estimate says
so.

## The question

On the command line, pydelity asks before it spends anything:

```text
Go ahead with the model requests? [y/N]:
```

It asks once per run, for every step the run will do. Answering no, or just
pressing Enter, stops the run with exit code 3. Nothing is sent, and the
measured facts are kept for next time. `--yes` answers yes for you.

Python functions never ask. They go ahead unless `max_cost` would stop them.

## Set a spending limit

`max_cost` is the most, in US dollars, that the model requests in one output
folder may cost. It counts every run in that folder, not only the current one,
so a run that is resumed or redone adds to the same total.

```sh
pydelity document.pdf --max-cost 5
```

```yaml
# In a config file
max_cost: 5
```

pydelity checks the limit before the run spends anything, and again before each
model request:

- **Before the run**, it adds the estimate's likely cost to what the folder has
  spent so far.
- **Before each request**, it adds the most that request could cost to what has
  been spent and to the most that the requests still in progress could cost.
  This holds when several pages are extracted, several breaks judged or several
  of assembly's, translation's or projection's requests sent at the same time.
  The most a request could cost counts an answer of its step's
  `max_output_tokens`, 128,000 tokens for each of assembly's, the domain
  schema's and projection's requests by default, so during those steps a run can
  count as possibly over `max_cost` while its spend is still far below it. A
  page range of the survey, a window of a chain's pages and a request sent with
  the document's text in place of the PDF are each checked on their own, with
  what they carry.

When the run could go over the limit, pydelity warns you and then:

| Where                              | What happens                                                  |
| ---------------------------------- | ------------------------------------------------------------- |
| Command line                       | Asks `Go ahead, even though this run could go over max_cost?` |
| Command line with `--yes`          | Goes ahead after the warning                                  |
| Python                             | Raises `BudgetExceededError` before sending the request       |
| Python, `allow_over_max_cost=True` | Goes ahead after the warning                                  |

Because the first check uses the likely cost, a run can pass it and still reach
the question partway through, before the request that could go over. Once you
allow it, the rest of the run goes ahead without asking again. If you say no,
the run stops and sends no more requests. Requests already in progress when you
answer are canceled, and the provider may still bill them, as
[What a run spent](#what-a-run-spent) explains. Pages already extracted,
verdicts already written and answers already saved stay saved. Run it again to
continue: the saved files are reused, and the spend so far still counts toward
`max_cost`.

```python
import pydelity

try:
    result = await pydelity.arun("document.pdf", max_cost=2, pause=False)
except pydelity.BudgetExceededError:
    # Decided to spend more after all: go ahead past max_cost, with a warning.
    result = await pydelity.arun(
        "document.pdf", max_cost=2, pause=False, allow_over_max_cost=True
    )
```

## What a run spent

pydelity writes one line to `cost.jsonl` in the output folder for each model
response, with its tokens and cost. Each line names its step and the `agent`
that made the request: `surveyor` for the survey's own requests, `extractor` for
the requests that read a page, `judge` for the requests that judge a page break,
`arbiter` for assembly's decisions, `joiner` for its chains, `outliner` for its
outline, `simplifier` for plain versions in assembly and translation,
`translator` for translations, `proposer` for a proposed domain schema, `mapper`
for a mapping of the document to a schema of yours, `projector` for projection's
requests, and `verifier` for a verifier's requests in any step. Page
extraction's lines also name the page, and page-break verification's lines name
the page before the break in `page_index`. Assembly's, translation's and
projection's lines name what the request was about in `target`: a chain's unit
ID, such as `u-p0003-007`, a batch, such as `batch 2`, or a window, such as
`section:u-p0000-001`. A chain joined in windows of pages adds the window's page
indexes, such as `u-p0003-007, page indexes 3 to 5`, and a survey read in page
ranges names each range's pages, such as `pages 1 to 2 (indexes 0 to 1)`. A
decision's line names the page before its break in `page_index`. Lines from
every run in the folder stay in the file, so it is the folder's full spending
record.

`run.json` sums it up under `cost`:

- `run_usd`: what this run spent
- `by_step`: this run's spend by step, `survey`, `extraction`, `page_breaks`,
  `assembly`, `translation`, `schema` and `projection`, each with its verifier's
  requests included
- `output_folder_usd`: what every run in the folder has spent
- `unpriced_requests`: this run's requests with no known price

The command's closing summary and `report.html` show the same figures. With
`--verbose`, the command also prints what each page and each page break cost as
it finishes. The [cost.jsonl reference](../../reference/cost-jsonl/) lists every
field.

The ledger only knows what the provider reported. A request that timed out on
pydelity's side, or that was still in progress when the run stopped, may still
have been billed, with no line in `cost.jsonl`. An assembly request that stopped
after its answer had started has a line with the tokens the provider reported
until then. See
[Failed requests and retries](../models-and-providers/#failed-requests-and-retries).

## Prices

pydelity looks up model prices in the
[genai-prices](https://github.com/pydantic/genai-prices) package, which is
updated as providers change their prices. Each line of `cost.jsonl` records
where its price came from.

If genai-prices has no price for your model, pydelity warns you, records the
requests without a cost and counts them in `unpriced_requests`. With `max_cost`
set, a run on an unpriced model always counts as possibly over the limit,
because its cost can't be known.

To set a price yourself, add it under `advanced.models`, in US dollars per
million tokens:

```yaml
advanced:
  models:
    "openai:gpt-6.2-astra":
      input_usd_per_mtok: 1.25
      output_usd_per_mtok: 10.0
      # Optional. Each defaults to the input price.
      cache_read_usd_per_mtok: 0.125
      cache_write_usd_per_mtok: null
```

These numbers are only an example. Use your provider's current prices. A price
set here replaces the one pydelity would look up for that model, whichever step
uses it. A cache price of `0` counts as free.

## Spend less

- Reuse what you have. Running the same command again costs nothing, and a
  stopped run picks up where it left off. See [Rerun and resume](../reruns/).
- Keep the pause on and check the survey before paying for page extraction. A
  wrong survey makes every page that depends on it wrong. In the same way, check
  the page files before paying for page-break verification, the verdicts before
  paying for assembly, the document before paying for translation and the domain
  schema, and the domain schema before paying for projection.
- Skip the domain schema with `--document-only` when you need only
  `document.json`, or skip projection with `--schema-only` when you need only
  the schema.
- Extract only the pages you need with `pages`, or try a few pages first, such
  as `--pages 1-3`, before the rest.
- Lower `effort` under `advanced.survey`, `advanced.extraction`,
  `advanced.page_breaks`, `advanced.assembly`, `advanced.translation`,
  `advanced.schema` or `advanced.projection` to `medium` or `low`. The model
  thinks less, which costs less and can make the answer less reliable.
- Lower `check_retries` to send fewer answers back to the model. Problems left
  in the last answer go on the review list instead.
- Show fewer neighboring pages. Each one adds a full-size image to every page
  extraction request, its verifier's included. For a PDF whose pages stand
  alone, set `advanced.extraction.neighbor_pages` to `0`. See
  [Choose the neighboring pages](../page-extraction/#choose-the-neighboring-pages).
- Leave the verifiers off, which is the default, or turn on only the one you
  need with `advanced.survey.verify`, `advanced.extraction.verify`,
  `advanced.page_breaks.verify`, `advanced.assembly.verify`,
  `advanced.translation.verify`, `advanced.schema.verify` or
  `advanced.projection.verify`. The survey's and the domain schema's verifiers
  send the whole PDF again, and page-break verification's and projection's send
  each request's text again.
- Turn plain versions off with `--no-plain-text` if you don't need them. For the
  form above, that lowered assembly's estimate to about $0.06 and translation's
  to about $0.17.
- Try a cheaper model for one step, such as `advanced.extraction.model`,
  `advanced.assembly.model`, `advanced.translation.model`,
  `advanced.schema.model` or `advanced.projection.model`. Compare the estimates
  first with `pydelity.aestimate`.
