---
title: cost.jsonl
description:
  The fields of cost.jsonl and of the cost estimate, and the figures the
  estimate uses.
sidebar:
  order: 13
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

The output folder's ledger: one JSON object per line, one line for each model
response pydelity received, in the order received.

## cost.jsonl line

One model request that returned a response, as a line of `cost.jsonl`.

- `agent` (string; required): The step's agent that made the request: `surveyor`
  for the survey, `extractor` for page extraction, `judge` for page-break
  verification, `arbiter`, `joiner`, `outliner` or `simplifier` for assembly,
  `translator` or `simplifier` for translation, `proposer` or `mapper` for the
  domain schema, and `verifier` for a verifier's requests in any step.
- `attempt_id` (string; required): The unique dispatch identified by this
  response and its root receipt.
- `cache_read_tokens` (integer; required): Input tokens read from the provider's
  prompt cache (included in `input_tokens`).
- `cache_write_tokens` (integer; required): Input tokens written to the
  provider's prompt cache (included in `input_tokens`).
- `cost_usd` (number or null; required): What the request cost, rounded to 6
  decimals; `None` when no price is known for the model.
- `input_tokens` (integer; required): All input tokens of the request.
- `model` (string; required): The model ID pydelity asked for.
- `output_tokens` (integer; required): Output tokens, thinking included.
- `page_index` (integer or null; required): The page the request was about
  (0-based); for page-break verification, the page before the break; `None` for
  a request about the whole PDF, such as the survey's.
- `price_source` (string or null; required): Where the price came from:
  `genai-prices <version>`, `config` (prices set in `advanced.models`), or
  `None` when unpriced.
- `provider` (string; required): The provider, `anthropic`, `google` or
  `openai`.
- `request` (integer; required): The request's number, from 1, among this run's
  requests by the same step, page, agent and target.
- `response_model` (string or null; required): The model name the provider
  reported, which may carry a date or version.
- `run_id` (string; required): The run that made the request.
- `schema_version` (string; required): The version of this line's schema,
  `"MAJOR.MINOR"`.
- `step` (string; required): The step that made the request, such as `survey`.
- `target` (string or null; required): What the request was about within its
  step and page, when the page does not say: for the survey in page ranges, the
  range's pages, such as `pages 1 to 2 (indexes 0 to 1)`; for assembly, the unit
  ID of a chain's request and of its verifier's, followed for a window of the
  chain's pages by its page indexes, such as `u-p0000-002, page indexes 0 to 2`,
  and `batch <n>` for a batch of plain versions or translations; for projection,
  the window's ID; `None` otherwise.
- `timestamp` (date and time (ISO 8601); required): When the response arrived
  (UTC).

## Cost estimate

A run's likely cost, estimated before it spends anything.

- `accounting` (object ([`accounting`](#accounting)); required): Earlier
  responses and unresolved charges in the shared output folder.
- `cache_assumptions` (list of strings; required): How pending requests count
  cache reads, writes and retention.
- `expected_usd` (number or null; required): The steps' likely cost; `None` when
  a model is unpriced.
- `max_cost` (number or null; required): The `max_cost` setting.
- `over_max_cost` (boolean; required): Whether pending work needs a spending
  decision under `max_cost`. The total can exceed the limit or include unknown
  prior or pending charges.
- `output_folder_unpriced_requests` (integer; required): Earlier responses with
  unknown prices, in addition to the known spend.
- `priced` (boolean; required): Whether every pending request has an estimated
  price.
- `spent_usd` (number; required): The known subtotal of earlier runs in the
  output folder.
- `steps` (list of objects ([`steps[]`](#steps)); required): The estimate for
  each step.
- `warnings` (list of strings; required): Problems with the estimate, such as a
  model with no known price.

## `accounting`

Output folder accounting, including earlier runs and standalone requests.

- `cost_usd` (number; required): Known subtotal of the confirmed responses,
  including zero charges.
- `history_incomplete` (boolean; required): Whether some response history is
  missing or cannot be verified.
- `missing_cost_usd` (number; required): Previously recorded charges for missing
  responses, excluded from the subtotal.
- `missing_responses` (integer; required): How many missing responses can be
  established from surviving records.
- `missing_unpriced_requests` (integer; required): Missing responses previously
  recorded without a known price.
- `requests` (integer; required): Complete, distinct responses in the ledger.
- `unpriced_requests` (integer; required): Confirmed responses without a known
  price.
- `unresolved_attempts` (integer; required): Possible charges with neither a
  confirmed response nor a definitive rejection.
- `by_step` (map of string to object
  ([`accounting.by_step.<key>`](#accountingby_stepkey)); required): Amounts and
  counts for each identifiable step.
- `by_run` (map of string to object
  ([`accounting.by_run.<key>`](#accountingby_runkey)); required): Amounts and
  counts by run ID, with step details within each run.

## `steps[]`

The cost estimate for one step.

- `breaks` (integer or null; required): How many page breaks the step would
  judge, for page-break verification; `None` for the other steps.
- `conditions` (list of strings; required): What could add requests to the
  current plan. Empty for a fixed count.
- `expected_usd` (number or null; required): The likely cost: one request per
  agent that runs (and per page or break, for a step that sends requests about
  each) with a typical answer; `None` when unpriced.
- `model` (string; required): The model, as `<provider>:<model-id>`.
- `name` (string; required): The step, such as `survey`.
- `pages` (integer or null; required): How many pages the step would send
  requests about, for a page step; `None` for a step that reads the whole PDF at
  once, such as the survey.
- `planned_requests` (integer; required): One request plus its allowed check
  retries for each planned invocation. Producers and reviewers count separately.
  Provider retries are excluded.
- `requests_max` (integer or null; required): The planned count when no
  invocations can be added, otherwise `None`.
- `reused` (boolean; required): Whether the step definitely needs no model
  requests.
- `verifier` (boolean; required): Whether the verifier is enabled for planned or
  conditional work.

## `accounting.by_step.<key>`

Confirmed responses and separate evidence of possible or missing charges.

- `cost_usd` (number; required): Known subtotal of the confirmed responses,
  including zero charges.
- `history_incomplete` (boolean; required): Whether some response history is
  missing or cannot be verified.
- `missing_cost_usd` (number; required): Previously recorded charges for missing
  responses, excluded from the subtotal.
- `missing_responses` (integer; required): How many missing responses can be
  established from surviving records.
- `missing_unpriced_requests` (integer; required): Missing responses previously
  recorded without a known price.
- `requests` (integer; required): Complete, distinct responses in the ledger.
- `unpriced_requests` (integer; required): Confirmed responses without a known
  price.
- `unresolved_attempts` (integer; required): Possible charges with neither a
  confirmed response nor a definitive rejection.

## `accounting.by_run.<key>`

Attribute one run's responses and outstanding evidence to its steps.

- `cost_usd` (number; required): Known subtotal of the confirmed responses,
  including zero charges.
- `history_incomplete` (boolean; required): Whether some response history is
  missing or cannot be verified.
- `missing_cost_usd` (number; required): Previously recorded charges for missing
  responses, excluded from the subtotal.
- `missing_responses` (integer; required): How many missing responses can be
  established from surviving records.
- `missing_unpriced_requests` (integer; required): Missing responses previously
  recorded without a known price.
- `requests` (integer; required): Complete, distinct responses in the ledger.
- `unpriced_requests` (integer; required): Confirmed responses without a known
  price.
- `unresolved_attempts` (integer; required): Possible charges with neither a
  confirmed response nor a definitive rejection.
- `by_step` (map of string to object
  ([`accounting.by_step.<key>`](#accountingby_stepkey)); required): Amounts and
  counts for each identifiable step.

## Estimate constants

The figures the cost estimate and the `max_cost` checks use.

- `PROMPT_CHARS_PER_TOKEN` = `4`: Characters of prompt text per input token, for
  the estimate.
- `SUMMARY_LOG_KEY` = `'summary'`: Mark estimates and the run summary for
  display even with progress hidden.
- `TEXT_CHARS_PER_OUTPUT_TOKEN` = `2`: Characters of a page's text layer per
  output token of its extraction, beyond `TYPICAL_PAGE_OUTPUT_TOKENS`, for the
  estimate. The answer repeats the text with an item's fields around it.
- `TYPICAL_BREAK_OUTPUT_TOKENS` = `4000`: The output tokens of a typical
  page-break verdict, thinking included, for the estimate. The judge's and the
  verifier's verdicts are alike.
- `TYPICAL_CHAIN_BREAK_SHARE` = `Decimal('0.25')`: The share of a possible
  chain's cost that assembly's expected cost counts before the verdicts exist,
  when the estimate sizes one chain across each page break. Most breaks join
  nothing. Six real runs with Anthropic's model had 3 chains in 29 breaks, and
  one PDF of mostly running text had 5 chains in 6 breaks.
- `TYPICAL_CHAIN_OUTPUT_TOKENS` = `1000`: The output tokens of a typical chain
  answer, thinking included, for the estimate. Six real runs with Anthropic's
  model gave 130 to 1,370 tokens a chain.
- `TYPICAL_DECISION_OUTPUT_TOKENS` = `4000`: The output tokens of a typical
  decision on a break whose two judgments differ, thinking included, for the
  estimate. A decision is a page-break verdict, so it is set to the same value
  as one.
- `TYPICAL_MAPPING_OUTPUT_TOKENS` = `4000`: The output tokens of a typical
  mapping of the document to a schema the user gave or edited, thinking
  included, for the estimate. It is not measured yet. A mapping holds a schema
  path or a reason for each section and for the text before the first heading,
  and a schema path for each unit or box placed on its own.
- `TYPICAL_OUTLINE_OUTPUT_TOKENS` = `1500`: The output tokens of a typical
  outline, thinking included, for the estimate. Six real runs with Anthropic's
  model gave 200 to 1,480 tokens an outline.
- `TYPICAL_OUTPUT_TOKENS` = `8000`: The output tokens of a typical survey
  answer, thinking included, for the estimate.
- `TYPICAL_PACK_CHARS_PER_PAGE` = `6200`: The characters each page adds to the
  domain schema's evidence pack beyond its text layer, for unit IDs, structure,
  styled stretches and fills, when the pack is sized before `document.json`
  exists. Stretches and fills add a few hundred to a few thousand characters on
  a typical page. Allow for outline reasons, box paths, readings and cell links.
- `TYPICAL_PAGE_OUTPUT_TOKENS` = `4100`: The output tokens of a typical page
  extraction, thinking included, before the page's text is counted, for the
  estimate. Include a short reading and its source coordinates.
- `TYPICAL_PDF_TOKENS_PER_PAGE` = `3000`: The input tokens of a typical PDF page
  in assembly's outline request, for the expected cost. Six real runs with
  Anthropic's model gave about 1,900 to 6,100 tokens a page, 2,700 on average.
  The expected cost uses the provider's `pdf_tokens_per_page` instead when that
  is lower.
- `TYPICAL_PLAIN_OUTPUT_TOKENS` = `1500`: The output tokens of a typical batch
  of plain versions, thinking included, for the estimate of assembly and of
  translation. Most texts need no change and are answered with null. Six real
  runs of assembly with Anthropic's model gave 70 to 1,850 tokens a batch.
- `TYPICAL_PROPOSAL_OUTPUT_TOKENS` = `16000`: The output tokens of a typical
  domain schema proposal, thinking included, for the estimate. It is not
  measured yet. A proposal holds the whole schema and a place for each section.
- `TYPICAL_SURVEY_VERDICT_OUTPUT_TOKENS` = `6000`: The output tokens of a
  typical verdict on the survey, thinking included, for the estimate: three
  quarters of a typical survey answer, as for a page.
- `TYPICAL_TRANSLATION_OUTPUT_TOKENS` = `8000`: The output tokens of a typical
  batch of translations, thinking included, for the estimate. It is not measured
  yet. A batch's answer gives each of its texts again in the other language, so
  it is set to the same value as a survey answer.
- `TYPICAL_VERDICT_OUTPUT_TOKENS` = `3000`: The output tokens of a typical
  verdict on a page, thinking included, for the estimate.
- `TYPICAL_WINDOW_OUTPUT_TOKENS` = `1150`: The output tokens of a window answer
  beyond one per printed character of the window, thinking included, for the
  estimate. An answer repeats the window's printed text inside the schema's
  structure, with the places each value cites. On 11 real documents, windows
  over 10,000 printed characters took from 0.33 to 1.8 output tokens per printed
  character, and small windows more, since an answer's structure costs tokens
  whatever its text. Include several support references with pointers and source
  details.

- `anthropic`: 4,784 image and 3,000 text input tokens per PDF page; uploads
  kept 1 to 2,160 hours.
- `google`: 1,120 image and 0 text input tokens per PDF page; uploads kept 48 to
  48 hours.
- `openai`: 3,000 image and 3,000 text input tokens per PDF page; uploads kept 1
  to 720 hours.
