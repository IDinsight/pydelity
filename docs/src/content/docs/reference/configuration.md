---
title: Configuration
description: Every setting pydelity reads, with its type, default and meaning.
sidebar:
  order: 1
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

Settings come from the command's options, from a JSON or YAML config file
(`--config`), or from keyword arguments to the Python functions. Options and
keyword arguments win over the file, and the file wins over the defaults.
Settings under `advanced` are set in the file or as an `advanced` mapping in
Python.

## Top-level settings

All the settings for a pydelity run.

- `advanced` (object ([`advanced`](#advanced))): Settings most runs never need
  to change.
- `document_only` (boolean; default `false`): Whether to end the run once
  `document.json` is written, and translated when `translate_to` is set, with no
  domain schema.
- `languages` (list of strings; default `[]`): The PDF's languages as BCP-47
  tags such as `en` or `ar`, in standard form.
- `max_cost` (number or null; more than 0; default `null`): The most the output
  folder's model requests may cost, in US dollars.
- `model` (string or null; default `null`): The model for every step, as
  `<provider>:<model-id>`; each step's default if unset.

  The provider is `anthropic`, `google` or `openai`, and the model ID is sent to
  the provider as given.

- `output_dir` (path or null; default `null`): The output folder;
  `pydelity-output/<PDF name>` in the current folder if unset.
- `overwrite` (boolean; default `false`): Whether to redo steps whose outputs
  could be reused.
- `pages` (string or null; default `null`): The pages to extract, numbered from
  1 as a PDF viewer shows them, such as `1-5,8`; every page if unset. The survey
  always reads every page.

  Page-break verification and assembly run only when every page has an
  up-to-date page file, from this run or an earlier one.

- `pause` (boolean; default `true`): Whether to stop after a step that wrote new
  output, so it can be checked before the next step is paid for. After assembly,
  only a new decision, chain or outline stops the run before translation and the
  domain schema, not new plain versions or reviews alone. After translation,
  only new translations stop the run before the domain schema.
- `pdf` (path; required): The PDF to process.
- `plain_text` (boolean; default `true`): Whether each text in `document.json`
  gets a plain version beside it: its words without the marks and notation that
  annotate them. The text itself stays as printed. Turning it off keeps the
  plain versions `document.json` already holds for text that has not changed.
- `recover_obscured` (`False` or string; default `false`): Permit recovery only
  for the PDF with this SHA-256 digest.
- `schema` (path or null; default `null`): A JSON file holding your own domain
  schema, the JSON Schema for this PDF's content. With it set, pydelity checks
  the schema and maps the document to it instead of proposing a schema, and
  never writes to the file. If unset, the domain schema is proposed.
- `schema_only` (boolean; default `false`): Whether to end the run once the
  domain schema is made, with no projection. With `document_only` also set, the
  run ends once `document.json` is written.
- `styles` (boolean; default `false`): Whether page extraction gives the styles
  printed in the text (bold, italics, underline, strikethrough and text color)
  and the colors printed behind table cells and boxes, and the later steps keep
  them through `document.json` and `domain.json`. Changing it extracts the pages
  again, and every later step runs again.
- `translate_to` (string or null; default `null`): The language to translate
  `document.json`'s text into, as a BCP-47 tag such as `fr`, in standard form;
  no translation if unset. Turning it off keeps the translations `document.json`
  already holds for text that has not changed.
- `verify` (boolean; default `false`): Whether a verifier checks each step's
  answer.

  For the survey and page extraction, the verifier is a second request to the
  step's model, which checks the answer against the PDF and may correct it. For
  page-break verification, it judges each page break a second time without
  seeing the first verdict, and each way the two verdicts differ is a review
  issue. For assembly, it is a second request about each decision, chain,
  outline and batch of plain versions, for translation, about each batch of
  translations and of their plain versions, and for the domain schema, about the
  proposal or the mapping. It checks the answer against the same request and may
  correct it. Each verifier request adds cost.

## `advanced`

Settings most runs never need to change.

- `assembly` (object ([`advanced.assembly`](#advancedassembly))): Settings for
  assembly.
- `extraction` (object ([`advanced.extraction`](#advancedextraction))): Settings
  for page extraction.
- `models` (map of string to object
  ([`advanced.models.<provider>:<model-id>`](#advancedmodelsprovidermodel-id));
  default `{}`): Prices for models, by `<provider>:<model-id>`.
- `page_breaks` (object ([`advanced.page_breaks`](#advancedpage_breaks))):
  Settings for page-break verification.
- `projection` (object ([`advanced.projection`](#advancedprojection))): Settings
  for projection.
- `provider_retries` (integer; at least 0; at most 10; default `2`): How many
  times a request to the provider is retried after a temporary failure.
- `schema` (object ([`advanced.schema`](#advancedschema))): Settings for the
  domain schema.
- `survey` (object ([`advanced.survey`](#advancedsurvey))): Settings for the
  survey step.
- `translation` (object ([`advanced.translation`](#advancedtranslation))):
  Settings for translation.
- `uploads` (object ([`advanced.uploads`](#advanceduploads))): Settings for PDFs
  uploaded to the provider.

## `advanced.assembly`

Settings for assembly, which writes `document.json`.

- `check_retries` (integer; at least 0; at most 5; default `2`): How many times
  a model may answer again after failing assembly's checks. A decision on a
  break is kept sooner, with no further request, when each of its failures is
  not strict and was on the model's previous decision. Every failure of a chain
  answer, the outline or plain versions is strict.
- `concurrent_requests` (integer; at least 1; at most 32; default `8`): How many
  of assembly's requests run at the same time.
- `effort` (one of `low`, `medium`, `high`; default `"high"`): How hard the
  model thinks before answering.
- `instructions` (string or null; default `null`): What is particular, different
  or nuanced about this PDF, in your own words, for assembly's model and its
  verifier, such as how its content carries on across pages, how its headings
  nest, or what else its plain versions should leave out. Blank text counts as
  unset.
- `keep_page_furniture` (boolean; default `false`): Whether page furniture, such
  as running headers, footers and page numbers, goes into the reading flow where
  page extraction placed it. Otherwise `document.json` keeps it apart from the
  reading flow.
- `max_output_tokens` (integer; more than 0; default `128000`): The most tokens
  one of assembly's answers may contain, thinking included. The default is the
  most that assembly's default model gives in one answer. A model that allows
  fewer needs this lowered to that model's maximum. The spend held against
  `max_cost` counts this many output tokens for each of assembly's requests.
- `model` (string or null; default `null`): The model for assembly, as
  `<provider>:<model-id>`; `model`, or else assembly's default, if unset.
- `request_timeout_seconds` (number; more than 0; default `3600`): How long to
  wait, in seconds, for each part of one of assembly's requests. Assembly's
  requests stream, so this limits each wait for the provider to connect, to take
  the request or to send the next part of the answer, not the time the whole
  answer takes. The model sends nothing while it thinks, so one wait can last as
  long as its thinking.
- `verify` (boolean or null; default `null`): Whether a verifier reviews each of
  assembly's answers; `verify` if unset.

## `advanced.extraction`

Settings for page extraction.

- `check_retries` (integer; at least 0; at most 5; default `2`): How many times
  a model may answer again after failing page extraction's checks. An answer is
  kept sooner, with no further request, when each of its failures is not strict
  and was on the model's previous answer.
- `concurrent_pages` (integer; at least 1; at most 32; default `8`): How many
  pages are extracted at the same time.
- `effort` (one of `low`, `medium`, `high`; default `"high"`): How hard the
  model thinks before answering.
- `instructions` (string or null; default `null`): What is particular, different
  or nuanced about this PDF, in your own words, for page extraction's model and
  its verifier. Blank text counts as unset.
- `max_output_tokens` (integer; more than 0; default `128000`): The most tokens
  one of page extraction's answers may contain, thinking included. The default
  is the most that page extraction's default model gives in one answer. A model
  that allows fewer needs this lowered to that model's maximum. The spend held
  against `max_cost` counts this many output tokens for each of page
  extraction's requests.
- `model` (string or null; default `null`): The model for page extraction, as
  `<provider>:<model-id>`; `model`, or else page extraction's default, if unset.
- `neighbor_pages` (integer; at least 0; at most 2; default `1`): How many pages
  before the page and how many after it each page extraction request shows for
  context, from 0 to 2. At 0 a request shows only its own page. Changing it
  makes page extraction extract the pages again.
- `request_timeout_seconds` (number; more than 0; default `3600`): How long to
  wait, in seconds, for each part of one of page extraction's requests. Page
  extraction's requests stream, so this limits each wait for the provider to
  connect, to take the request or to send the next part of the answer, not the
  time the whole answer takes. The model sends nothing while it thinks, so one
  wait can last as long as its thinking.
- `spelling_guide` (boolean; default `true`): Whether page extraction's requests
  send a page's stored text as a spelling guide when the page's text layer is
  readable. The page image still decides what the text is. Changing it makes
  page extraction extract the pages again.
- `verify` (boolean or null; default `null`): Whether a verifier reviews each
  page's extraction; `verify` if unset.

## `advanced.models.<provider>:<model-id>`

Prices for one model, in US dollars per million tokens.

- `cache_read_usd_per_mtok` (number or null; at least 0; default `null`): Price
  of input tokens read from the prompt cache; the input price if unset.
- `cache_write_usd_per_mtok` (number or null; at least 0; default `null`): Price
  of input tokens written to the prompt cache; the input price if unset.
- `input_usd_per_mtok` (number; at least 0; required): Price of input tokens.
- `output_usd_per_mtok` (number; at least 0; required): Price of output tokens.

## `advanced.page_breaks`

Settings for page-break verification.

- `check_retries` (integer; at least 0; at most 5; default `2`): How many times
  a model may answer again after failing page-break verification's checks. A
  verdict is kept sooner, with no further request, when each of its failures is
  not strict and was on the model's previous verdict.
- `concurrent_breaks` (integer; at least 1; at most 32; default `8`): How many
  page breaks are judged at the same time.
- `effort` (one of `low`, `medium`, `high`; default `"high"`): How hard the
  model thinks before answering.
- `instructions` (string or null; default `null`): What is particular, different
  or nuanced about this PDF's page breaks, in your own words, for page-break
  verification's model and its verifier. Blank text counts as unset.
- `max_output_tokens` (integer; more than 0; default `32000`): The most tokens
  one model answer may contain, thinking included.
- `model` (string or null; default `null`): The model for page-break
  verification, as `<provider>:<model-id>`; `model`, or else page-break
  verification's default, if unset.
- `request_timeout_seconds` (number; more than 0; default `600`): How long to
  wait for one model request before it counts as failed.
- `verify` (boolean or null; default `null`): Whether a verifier judges each
  page break a second time, without seeing the first verdict, so the two
  verdicts can be compared; `verify` if unset.

## `advanced.projection`

Settings for projection, which fills the domain schema in `domain.json`.

- `check_retries` (integer; at least 0; at most 5; default `2`): How many times
  a model may answer again after failing projection's checks. An answer is kept
  sooner, with no further request, when each of its failures is not strict and
  was on the model's previous answer.
- `concurrent_requests` (integer; at least 1; at most 32; default `8`): How many
  of projection's requests run at the same time.
- `effort` (one of `low`, `medium`, `high`; default `"high"`): How hard the
  model thinks before answering.
- `instructions` (string or null; default `null`): What is particular, different
  or nuanced about this PDF, in your own words, for projection's model and its
  verifier, such as which content belongs in which record, or which printed text
  a value should copy. Blank text counts as unset.
- `max_output_tokens` (integer; more than 0; default `128000`): The most tokens
  one of projection's answers may contain, thinking included. The default is the
  most that projection's default model gives in one answer. A model that allows
  fewer needs this lowered to that model's maximum. The spend held against
  `max_cost` counts this many output tokens for each of projection's requests. A
  window of the document holds at most half this many printed characters, unless
  one unit alone holds more, so a lower value sends more, smaller windows.
- `model` (string or null; default `null`): The model for projection, as
  `<provider>:<model-id>`; `model`, or else projection's default, if unset.
- `request_timeout_seconds` (number; more than 0; default `3600`): How long to
  wait, in seconds, for each part of one of projection's requests. Projection's
  requests stream, so this limits each wait for the provider to connect, to take
  the request or to send the next part of the answer, not the time the whole
  answer takes. The model sends nothing while it thinks, so one wait can last as
  long as its thinking.
- `verify` (boolean or null; default `null`): Whether a verifier reviews each of
  projection's answers; `verify` if unset.

## `advanced.schema`

Settings for the domain schema, the JSON Schema for the PDF's content.

- `check_retries` (integer; at least 0; at most 5; default `2`): How many times
  a model may answer again after failing the domain schema's checks. An answer
  is kept sooner, with no further request, when each of its failures is not
  strict and was on the model's previous answer.
- `effort` (one of `low`, `medium`, `high`; default `"high"`): How hard the
  model thinks before answering.
- `instructions` (string or null; default `null`): What is particular, different
  or nuanced about this PDF, in your own words, for the domain schema's model
  and its verifier, such as which records the schema should hold, or a language
  other than English for its property names and descriptions. Blank text counts
  as unset.
- `max_output_tokens` (integer; more than 0; default `128000`): The most tokens
  one of the domain schema's answers may contain, thinking included. The default
  is the most that the domain schema's default model gives in one answer. A
  model that allows fewer needs this lowered to that model's maximum. The spend
  held against `max_cost` counts this many output tokens for each of the domain
  schema's requests.
- `model` (string or null; default `null`): The model for the domain schema, as
  `<provider>:<model-id>`; `model`, or else the domain schema's default, if
  unset.
- `request_timeout_seconds` (number; more than 0; default `3600`): How long to
  wait, in seconds, for each part of one of the domain schema's requests. Its
  requests stream, so this limits each wait for the provider to connect, to take
  the request or to send the next part of the answer, not the time the whole
  answer takes. The model sends nothing while it thinks, so one wait can last as
  long as its thinking.
- `verify` (boolean or null; default `null`): Whether a verifier reviews each of
  the domain schema's answers; `verify` if unset.

## `advanced.survey`

Settings for the survey step.

- `check_retries` (integer; at least 0; at most 5; default `2`): How many times
  the model may answer again after failing the survey's checks. Every survey
  failure is strict, so a failing answer goes back until it passes or these
  retries run out.
- `effort` (one of `low`, `medium`, `high`; default `"high"`): How hard the
  model thinks before answering.
- `instructions` (string or null; default `null`): What is particular, different
  or nuanced about this PDF, in your own words, for the survey's model and its
  verifier. Blank text counts as unset.
- `max_output_tokens` (integer; more than 0; default `128000`): The most tokens
  one of the survey's answers may contain, thinking included. The default is the
  most that the survey's default model gives in one answer. A model that allows
  fewer needs this lowered to that model's maximum. The spend held against
  `max_cost` counts this many output tokens for each of the survey's requests.
- `request_timeout_seconds` (number; more than 0; default `3600`): How long to
  wait, in seconds, for each part of one of the survey's requests. The survey's
  requests stream, so this limits each wait for the provider to connect, to take
  the request or to send the next part of the answer, not the time the whole
  answer takes. The model sends nothing while it thinks, so one wait can last as
  long as its thinking.
- `verify` (boolean or null; default `null`): Whether a verifier reviews the
  survey's answer; `verify` if unset.

## `advanced.translation`

Settings for translation, which adds translations to `document.json`.

- `check_retries` (integer; at least 0; at most 5; default `2`): How many times
  a model may answer again after failing translation's checks. Every translation
  failure is strict, so a failing answer goes back until it passes or these
  retries run out.
- `concurrent_requests` (integer; at least 1; at most 32; default `8`): How many
  of translation's requests run at the same time.
- `effort` (one of `low`, `medium`, `high`; default `"high"`): How hard the
  model thinks before answering.
- `instructions` (string or null; default `null`): What is particular, different
  or nuanced about this PDF, in your own words, for translation's model and its
  verifier, such as terms to keep untranslated, or what else the plain versions
  of translations should leave out. Blank text counts as unset.
- `max_output_tokens` (integer; more than 0; default `128000`): The most tokens
  one of translation's answers may contain, thinking included. The default is
  the most that translation's default model gives in one answer. A model that
  allows fewer needs this lowered to that model's maximum. The spend held
  against `max_cost` counts this many output tokens for each of translation's
  requests.
- `model` (string or null; default `null`): The model for translation, as
  `<provider>:<model-id>`; `model`, or else translation's default, if unset.
- `request_timeout_seconds` (number; more than 0; default `3600`): How long to
  wait, in seconds, for each part of one of translation's requests.
  Translation's requests stream, so this limits each wait for the provider to
  connect, to take the request or to send the next part of the answer, not the
  time the whole answer takes. The model sends nothing while it thinks, so one
  wait can last as long as its thinking.
- `verify` (boolean or null; default `null`): Whether a verifier reviews each of
  translation's answers; `verify` if unset.

## `advanced.uploads`

Settings for PDFs uploaded to the provider.

- `expiry_hours` (integer or null; at least 1; default `null`): How long the
  provider keeps an uploaded PDF; the provider's maximum if unset.
