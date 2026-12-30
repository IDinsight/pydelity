---
title: Python API
description: The functions, classes and errors the pydelity package exports.
sidebar:
  order: 3
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

`import pydelity` gives these functions and classes. `assemble`, `estimate`,
`extract`, `measure`, `project`, `propose_schema`, `run`, `survey`, `translate`
and `verify_breaks` also have async forms, named with an `a` prefix, to await in
code that runs an event loop.

## Functions

### `assemble`

```python
def assemble(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> DocumentFile | None
```

Assemble a PDF as one document (the sync version of `aassemble`).

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the run could
  exceed `max_cost`. If false, such a run raises `BudgetExceededError` instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name. They override `config`.

**Returns**

- `DocumentFile | None`: The document, or `None` when a page has no current page
  file.

**Raises**

- `AssemblyError`: If a verdict file is missing, damaged or out of date, the
  model refuses, runs out of output tokens, or never gives a usable answer for a
  chain, or the assembled document does not hold every piece of page content
  once.
- `BudgetExceededError`: If the run could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, or `pages` naming a page past the PDF's last page.
- `ExtractionError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a page.
- `MissingApiKeyError`: If the API key of a step's provider is not set.
- `PageBreakError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a break.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `RuntimeError`: If called while an event loop is running, as in Jupyter or
  async code. Use `await pydelity.aassemble(...)` there instead.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the survey's model refuses, runs out of output tokens, or
  never gives an answer that matches the survey's answer format.

### `aassemble`

```python
async def aassemble(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> DocumentFile | None
```

Assemble a PDF as one document in reading order, running earlier steps first.

The survey, the page files and the verdict files are reused when their inputs
are unchanged, and otherwise made, as `averify_breaks` makes them. Then the page
files and verdicts are assembled into `document.json`, which is reused when its
inputs are unchanged. Every page of the PDF needs a current page file, so with
`pages` set, the document is assembled only when each other page has a page file
that page extraction would reuse. Otherwise a warning names the pages without
one, and nothing is assembled. It never pauses, writes no `run.json` and no
report, and does not prompt for input.

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the run could
  exceed `max_cost`. If false, such a run raises `BudgetExceededError` instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name, such as `verify=True` or
  `advanced={"assembly": {"keep_page_furniture": True}}`. They override
  `config`.

**Returns**

- `DocumentFile | None`: The document, or `None` when a page has no current page
  file.

**Raises**

- `AssemblyError`: If a verdict file is missing, damaged or out of date, the
  model refuses, runs out of output tokens, or never gives a usable answer for a
  chain, or the assembled document does not hold every piece of page content
  once.
- `BudgetExceededError`: If the run could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, or `pages` naming a page past the PDF's last page.
- `ExtractionError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a page.
- `MissingApiKeyError`: If the API key of a step's provider is not set.
- `PageBreakError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a break.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the survey's model refuses, runs out of output tokens, or
  never gives an answer that matches the survey's answer format.

### `estimate`

```python
def estimate(
    pdf: str | PathLike[str] | None = None,
    *,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> CostEstimate
```

Estimate what a run on a PDF would cost (the sync version of `aestimate`).

Each step lists its `planned_requests`, including check retries. If more
invocations are possible, `requests_max` is `None`. The `conditions` list
explains what can change. The estimate does not authorize spending.

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name. They override `config`.

**Returns**

- `CostEstimate`: The expected cost, the folder's accounting and whether pending
  work requires a decision under `max_cost`, including when history is
  incomplete.

**Raises**

- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, or `pages` naming a page past the PDF's last page. Also before
  any request, naming the file and each problem, when the `schema` file or an
  edited `schema_proposed.json` is not valid JSON or fails a check.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `RuntimeError`: If called while an event loop is running, as in Jupyter or
  async code. Use `await pydelity.aestimate(...)` there instead.

### `aestimate`

```python
async def aestimate(
    pdf: str | PathLike[str] | None = None,
    *,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> CostEstimate
```

Estimate what a run on a PDF would cost, writing nothing and calling no model.

Estimate the steps the run can reach with these settings and pauses. Check saved
answers and reviews separately. If only an independent break judgment is
missing, use the first judgment to estimate assembly until the second is
available. A disagreement can change which requests follow. Use the measured
pages to size requests whose inputs are still unknown. No API key is needed.

Each step's `planned_requests` includes check retries for each producer and
reviewer. Its `requests_max` is `None` when the listed `conditions` can add
work, even when the current count is zero. A saved answer that fails a strict
check for the first time may need another request and review. Expected cost
prices first attempts. The estimate authorizes no spending.

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name, such as `model="openai:gpt-6.2-astra"`. They
  override `config`.

**Returns**

- `CostEstimate`: The expected cost, the folder's accounting and whether pending
  work requires a decision under `max_cost`, including when history is
  incomplete.

**Raises**

- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, or `pages` naming a page past the PDF's last page. Also before
  any request, naming the file and each problem, when the `schema` file or an
  edited `schema_proposed.json` is not valid JSON or fails a check.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.

### `extract`

```python
def extract(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> list[PageFile]
```

Extract a PDF's selected pages (the sync version of `aextract`).

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the run could
  exceed `max_cost`. If false, such a run raises `BudgetExceededError` instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name. They override `config`.

**Returns**

- `list[PageFile]`: The selected pages' page files, in page order.

**Raises**

- `BudgetExceededError`: If the run could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, or `pages` naming a page past the PDF's last page.
- `ExtractionError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a page.
- `MissingApiKeyError`: If the API key of a step's provider is not set.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `RuntimeError`: If called while an event loop is running, as in Jupyter or
  async code. Use `await pydelity.aextract(...)` there instead.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the survey's model refuses, runs out of output tokens, or
  never gives an answer that matches the survey's answer format.

### `aextract`

```python
async def aextract(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> list[PageFile]
```

Extract a PDF's selected pages, running or reusing the survey first.

The survey saved in `pdf_survey.json` is reused when its inputs are unchanged;
otherwise the survey runs. Then each selected page's page file is reused when
its inputs are unchanged, and the other pages are extracted, several at a time,
and saved in `pages/`, with figure images in `figures/`. It never pauses, writes
no `run.json` and no report, and does not prompt for input.

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the run could
  exceed `max_cost`. If false, such a run raises `BudgetExceededError` instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name, such as `pages="1-5,8"` or
  `advanced={"extraction": {"concurrent_pages": 4}}`. They override `config`.

**Returns**

- `list[PageFile]`: The selected pages' page files, in page order.

**Raises**

- `BudgetExceededError`: If the run could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, or `pages` naming a page past the PDF's last page.
- `ExtractionError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a page.
- `MissingApiKeyError`: If the API key of a step's provider is not set.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the survey's model refuses, runs out of output tokens, or
  never gives an answer that matches the survey's answer format.

### `load`

```python
def load(
    output_dir: str | PathLike[str],
    *,
    recover_obscured: str | None = None,
) -> RunResult
```

Read an output folder back as Python objects.

It calls no model, needs no API key and writes nothing, so it works anywhere,
including in a running event loop. It checks the published results against their
recorded inputs. It withholds results and dependent records when that evidence
is incomplete or a new request is needed. Use `estimate` with the PDF and
intended settings to check what a new run would reuse.

**Parameters**

- `output_dir`: The output folder of an earlier `run`, `project`,
  `propose_schema`, `assemble`, `verify_breaks`, `extract`, `survey` or
  `measure`.
- `recover_obscured`: The matching SHA-256 to read authorized results from the
  root or child.

**Returns**

- `RunResult`: The folder's accounting is available even without `run.json`. The
  ledger lists confirmed responses only. Missing amounts and unresolved attempts
  appear separately in `accounting`. The result includes `run.json`,
  `pdf_facts.json`, `pdf_survey.json`, `cost.jsonl`, the page files in `pages/`
  made from the PDF in `pdf_facts.json`, in page order, the verdict files in
  `page_breaks/` made from that PDF and from two of those page files as written,
  in break order, `document.json` when it was made from that PDF and from every
  page file and verdict file returned, as written, `schema_notes.json` when it
  was made from that document's evidence pack, and `domain.json` and
  `domain_coverage.json` when the domain was made from that `document.json` as
  written and from those notes, and the coverage report describes that domain. A
  part is `None`, or empty, when its files are absent; the pages, verdicts,
  document, notes, domain and coverage report are empty or `None` without
  `pdf_facts.json`.

**Raises**

- `OutputError`: If the folder does not exist, holds none of those files, or
  holds one that is not valid JSON, does not match its schema or has another
  major schema version, verdict files, `document.json`, `schema_notes.json`,
  `domain.json` and `domain_coverage.json` included, or a page file of the
  folder's PDF names a figure image that is missing.

### `measure`

```python
def measure(
    pdf: str | PathLike[str] | None = None,
    *,
    config: ConfigSource | None = None,
    **settings: object,
) -> PdfFacts
```

Measure a PDF and save `pdf_facts.json` (the sync version of `ameasure`).

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `**settings`: Settings by name. They override `config`.

**Returns**

- `PdfFacts`: The facts, as saved in `pdf_facts.json`.

**Raises**

- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `RuntimeError`: If called while an event loop is running, as in Jupyter or
  async code. Use `await pydelity.ameasure(...)` there instead.

### `ameasure`

```python
async def ameasure(
    pdf: str | PathLike[str] | None = None,
    *,
    config: ConfigSource | None = None,
    **settings: object,
) -> PdfFacts
```

Measure a PDF and save `pdf_facts.json`, or reuse the saved facts.

No API key is needed and no model is called. Only the `pdf`, `output_dir` and
`overwrite` settings matter, though every setting is checked.

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `**settings`: Settings by name, such as `output_dir="out/w9"`. They override
  `config`.

**Returns**

- `PdfFacts`: The facts, as saved in `pdf_facts.json`.

**Raises**

- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.

### `project`

```python
def project(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> DomainFile | None
```

Fill a PDF's domain schema (the sync version of `aproject`).

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the run could
  exceed `max_cost`. If false, such a run raises `BudgetExceededError` instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name. They override `config`.

**Returns**

- `DomainFile | None`: The filled domain, or `None` when a page has no current
  page file.

**Raises**

- `AssemblyError`: If a verdict file is missing, damaged or out of date, the
  model refuses, runs out of output tokens, or never gives a usable answer for a
  chain, or the assembled document does not hold every piece of page content
  once.
- `BudgetExceededError`: If the run could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, or `pages` naming a page past the PDF's last page. Also before
  any request, naming the file and each problem, when the `schema` file or an
  edited `schema_proposed.json` is not valid JSON or fails a check.
- `ExtractionError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a page.
- `MissingApiKeyError`: If the API key of a step's provider is not set.
- `PageBreakError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a break.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProjectionError`: If projection's model refuses, runs out of output tokens,
  or never gives a usable answer for a window.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `RuntimeError`: If called while an event loop is running, as in Jupyter or
  async code. Use `await pydelity.aproject(...)` there instead.
- `SchemaError`: If the domain schema's model refuses, runs out of output
  tokens, or never gives a usable answer.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the survey's model refuses, runs out of output tokens, or
  never gives an answer that matches the survey's answer format.
- `TranslationError`: If `translate_to` is set and the model refuses, runs out
  of output tokens, or never gives a usable answer for a batch of texts or
  translations.

### `aproject`

```python
async def aproject(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> DomainFile | None
```

Fill the domain schema with a PDF's content, running earlier steps first.

The steps up to the domain schema run or are reused as `apropose_schema` runs
them. Then projection fills the domain schema from `document.json`. The text of
each top-level section of the outline, and the text before the first heading, is
filled in its own request, a window, cut in parts when it is long. The model
copies or quotes the printed text and cites the places each value comes from.
Each window's answer is saved in `projection/`, the answers merged in
`domain.json`, and the content `domain.json` leaves out or holds only in part is
listed in `domain_coverage.json`. A window's answer is reused when its printed
text, the schema, the notes and projection's settings are unchanged, so a run
after an interruption asks only for the windows with no saved answer.
`document_only` and `schema_only` are ignored. With `pages` set, nothing is
filled unless the document is assembled, as in `aassemble`. It never pauses,
writes no `run.json` and no report, and does not prompt for input.

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the run could
  exceed `max_cost`. If false, such a run raises `BudgetExceededError` instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name, such as `schema="my_schema.json"` or
  `advanced={"projection": {"verify": True}}`. They override `config`.

**Returns**

- `DomainFile | None`: The filled domain, or `None` when a page has no current
  page file.

**Raises**

- `AssemblyError`: If a verdict file is missing, damaged or out of date, the
  model refuses, runs out of output tokens, or never gives a usable answer for a
  chain, or the assembled document does not hold every piece of page content
  once.
- `BudgetExceededError`: If the run could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, or `pages` naming a page past the PDF's last page. Also before
  any request, naming the file and each problem, when the `schema` file or an
  edited `schema_proposed.json` is not valid JSON or fails a check.
- `ExtractionError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a page.
- `MissingApiKeyError`: If the API key of a step's provider is not set.
- `PageBreakError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a break.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProjectionError`: If projection's model refuses, runs out of output tokens,
  or never gives a usable answer for a window.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `SchemaError`: If the domain schema's model refuses, runs out of output
  tokens, or never gives a usable answer.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the survey's model refuses, runs out of output tokens, or
  never gives an answer that matches the survey's answer format.
- `TranslationError`: If `translate_to` is set and the model refuses, runs out
  of output tokens, or never gives a usable answer for a batch of texts or
  translations.

### `propose_schema`

```python
def propose_schema(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> SchemaNotesFile | None
```

Propose a PDF's domain schema (the sync version of `apropose_schema`).

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the run could
  exceed `max_cost`. If false, such a run raises `BudgetExceededError` instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name. They override `config`.

**Returns**

- `SchemaNotesFile | None`: The domain schema's notes, which hold the schema, or
  `None` when a page has no current page file.

**Raises**

- `AssemblyError`: If a verdict file is missing, damaged or out of date, the
  model refuses, runs out of output tokens, or never gives a usable answer for a
  chain, or the assembled document does not hold every piece of page content
  once.
- `BudgetExceededError`: If the run could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, or `pages` naming a page past the PDF's last page. Also before
  any request, naming the file and each problem, when the `schema` file or an
  edited `schema_proposed.json` is not valid JSON or fails a check.
- `ExtractionError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a page.
- `MissingApiKeyError`: If the API key of a step's provider is not set.
- `PageBreakError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a break.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `RuntimeError`: If called while an event loop is running, as in Jupyter or
  async code. Use `await pydelity.apropose_schema(...)` there instead.
- `SchemaError`: If the domain schema's model refuses, runs out of output
  tokens, or never gives a usable answer.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the survey's model refuses, runs out of output tokens, or
  never gives an answer that matches the survey's answer format.
- `TranslationError`: If `translate_to` is set and the model refuses, runs out
  of output tokens, or never gives a usable answer for a batch of texts or
  translations.

### `apropose_schema`

```python
async def apropose_schema(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> SchemaNotesFile | None
```

Propose a domain schema for a PDF's content, running earlier steps first.

The survey, the page files, the verdict files and `document.json` are reused
when their inputs are unchanged, and otherwise made, as `aassemble` makes them,
and so are the translations when `translate_to` is set, as `atranslate` makes
them. Then the model proposes a JSON Schema for the document's content from the
PDF and the document, and says which part of the schema each section of the
document's outline and the text before its first heading fill, or why they are
left out, and which part each unit or box fills when it differs from its
section's. The proposal is saved in `schema/`, the schema in
`schema_proposed.json`, and the notes in `schema_notes.json`. With `schema` set,
or after you edit `schema_proposed.json`, that schema is checked before any
request, and the model maps the document to it instead. The file named in
`schema` is never written. The answer and the notes are reused when the
document's content, the PDF, the schema and the domain schema's settings are
unchanged. With `pages` set, nothing is proposed unless the document is
assembled, as in `aassemble`. It never pauses, writes no `run.json` and no
report, and does not prompt for input.

An edited `schema_proposed.json` stays as it is while `overwrite` is off or
`schema` is set. With `overwrite` on and no `schema`, the edit is not used, and
the new proposal replaces it even when `pause` is on. To keep the edit, copy it
to a file outside the output folder first. A new proposal with `overwrite` also
needs every page extracted in the same call. With only some pages selected, the
call pays for the survey and those pages, returns `None` and leaves the edit in
place. Pass `pages=None` if the config file sets `pages`.

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the run could
  exceed `max_cost`. If false, such a run raises `BudgetExceededError` instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name, such as `schema="my_schema.json"` or
  `advanced={"schema": {"instructions": "One record per learning outcome."}}`.
  They override `config`.

**Returns**

- `SchemaNotesFile | None`: The domain schema's notes, which hold the schema, or
  `None` when a page has no current page file.

**Raises**

- `AssemblyError`: If a verdict file is missing, damaged or out of date, the
  model refuses, runs out of output tokens, or never gives a usable answer for a
  chain, or the assembled document does not hold every piece of page content
  once.
- `BudgetExceededError`: If the run could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, or `pages` naming a page past the PDF's last page. Also before
  any request, naming the file and each problem, when the `schema` file or an
  edited `schema_proposed.json` is not valid JSON or fails a check.
- `ExtractionError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a page.
- `MissingApiKeyError`: If the API key of a step's provider is not set.
- `PageBreakError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a break.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `SchemaError`: If the domain schema's model refuses, runs out of output
  tokens, or never gives a usable answer.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the survey's model refuses, runs out of output tokens, or
  never gives an answer that matches the survey's answer format.
- `TranslationError`: If `translate_to` is set and the model refuses, runs out
  of output tokens, or never gives a usable answer for a batch of texts or
  translations.

### `run`

```python
def run(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> RunResult
```

Run pydelity on a PDF (the sync version of `arun`).

**Parameters**

- `pdf`: The PDF to process. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the run could
  exceed `max_cost`. If false, such a run raises `BudgetExceededError` instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name, such as `model="openai:gpt-6.2-astra"`,
  `pages="1-5"`, `pause=False` or `advanced={"survey": {"effort": "medium"}}`.
  They override `config`.

**Returns**

- `RunResult`: The run's record, facts, survey, selected pages' page files,
  verdict files, document, domain schema notes, filled domain, coverage report
  and the output folder's ledger and accounting, including any unresolved
  charges.

**Raises**

- `AssemblyError`: If a verdict file is missing, damaged or out of date, the
  model refuses, runs out of output tokens, or never gives a usable answer for a
  chain, or the assembled document does not hold every piece of page content
  once.
- `BudgetExceededError`: If the run could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, or `pages` naming a page past the PDF's last page. Also before
  any request, naming the file and each problem, when the `schema` file or an
  edited `schema_proposed.json` is not valid JSON or fails a check.
- `ExtractionError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a page.
- `MissingApiKeyError`: If the API key of a step's provider is not set.
- `PageBreakError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a break.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProjectionError`: If projection's model refuses, runs out of output tokens,
  or never gives a usable answer for a window.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `RuntimeError`: If called while an event loop is running, as in Jupyter or
  async code. Use `await pydelity.arun(...)` there instead.
- `SchemaError`: If the domain schema's model refuses, runs out of output
  tokens, or never gives a usable answer.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the model refuses, runs out of output tokens, or never gives
  an answer that matches the survey's answer format.
- `TranslationError`: If the model refuses, runs out of output tokens, or never
  gives a usable answer for a batch of texts or translations.

### `arun`

```python
async def arun(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> RunResult
```

Run pydelity on a PDF.

The run validates the settings, opens the PDF and measures it, or reuses the
facts saved in `pdf_facts.json` in the output folder. It then reuses the survey
saved in `pdf_survey.json` when its inputs are unchanged. Otherwise it checks
the providers' API keys and the cost estimate against `max_cost`, uploads the
PDF (or reuses its upload from `uploads.json`), asks the model to survey it and
saves `pdf_survey.json`. Page extraction then reuses or writes a page file in
`pages/` for each selected page. When every page of the PDF has a current page
file, page-break verification then reuses or writes a verdict file in
`page_breaks/` for each break between two pages, and assembly reuses or writes
`document.json`, the whole PDF as one document in reading order. A PDF of one
page has no breaks and is assembled. While `translate_to` is set, translation
then adds each text's translation to `document.json`, or reuses the saved
translations. Then, unless `document_only` is on, the domain schema proposes a
JSON Schema for the document's content, or maps the document to your `schema` or
an edited `schema_proposed.json`, as `apropose_schema` does; a schema of yours
is checked before any request. Last, unless `document_only` or `schema_only` is
on, projection fills the domain schema and writes `domain.json` and
`domain_coverage.json`, as `aproject` does. With `pause` on, the default, a run
that made a new survey or wrote new page files or verdict files ends there with
status `paused`, so that output can be checked before the next step is paid for,
and the next run goes on. A run also pauses before translation and the later
steps when assembly asked the model for a decision, a chain or the outline,
before the domain schema when translation asked for new translations, and before
projection when the domain schema asked for a proposal or a mapping. The run is
recorded in `run.json` and `report.html`, also when it fails, stops or pauses,
and does not prompt for input.

**Parameters**

- `pdf`: The PDF to process. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the run could
  exceed `max_cost`. If false, such a run raises `BudgetExceededError` instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name, such as `model="openai:gpt-6.2-astra"`,
  `pages="1-5"`, `pause=False` or `advanced={"survey": {"effort": "medium"}}`.
  They override `config`.

**Returns**

- `RunResult`: The run's record, facts, survey, selected pages' page files,
  verdict files, document, domain schema notes, filled domain, coverage report
  and the output folder's ledger and accounting, including any unresolved
  charges.

**Raises**

- `AssemblyError`: If a verdict file is missing, damaged or out of date, the
  model refuses, runs out of output tokens, or never gives a usable answer for a
  chain, or the assembled document does not hold every piece of page content
  once.
- `BudgetExceededError`: If the run could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, or `pages` naming a page past the PDF's last page. Also before
  any request, naming the file and each problem, when the `schema` file or an
  edited `schema_proposed.json` is not valid JSON or fails a check.
- `ExtractionError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a page.
- `MissingApiKeyError`: If the API key of a step's provider is not set.
- `PageBreakError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a break.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProjectionError`: If projection's model refuses, runs out of output tokens,
  or never gives a usable answer for a window.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `SchemaError`: If the domain schema's model refuses, runs out of output
  tokens, or never gives a usable answer.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the model refuses, runs out of output tokens, or never gives
  an answer that matches the survey's answer format.
- `TranslationError`: If the model refuses, runs out of output tokens, or never
  gives a usable answer for a batch of texts or translations.

### `survey`

```python
def survey(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    **settings: object,
) -> PdfSurvey
```

Run the survey step alone (the sync version of `asurvey`).

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the survey
  could exceed `max_cost`. If false, such a survey raises `BudgetExceededError`
  instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `**settings`: Settings by name. They override `config`.

**Returns**

- `PdfSurvey`: The survey, as saved in `pdf_survey.json`.

**Raises**

- `BudgetExceededError`: If the survey could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read.
- `MissingApiKeyError`: If the selected provider's API key is not set.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `RuntimeError`: If called while an event loop is running, as in Jupyter or
  async code. Use `await pydelity.asurvey(...)` there instead.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the model refuses, runs out of output tokens, or never gives
  an answer that matches the survey's answer format.

### `asurvey`

```python
async def asurvey(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    **settings: object,
) -> PdfSurvey
```

Run the survey step alone and save `pdf_survey.json`, or reuse the saved one.

It writes `pdf_facts.json`, `pdf_survey.json` and the ledger lines of its
requests, but no `run.json` and no report. It does not prompt for input.

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the survey
  could exceed `max_cost`. If false, such a survey raises `BudgetExceededError`
  instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `**settings`: Settings by name, such as `model="openai:gpt-6.2-astra"`. They
  override `config`.

**Returns**

- `PdfSurvey`: The survey, as saved in `pdf_survey.json`.

**Raises**

- `BudgetExceededError`: If the survey could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read.
- `MissingApiKeyError`: If the selected provider's API key is not set.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the model refuses, runs out of output tokens, or never gives
  an answer that matches the survey's answer format.

### `translate`

```python
def translate(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> DocumentFile | None
```

Translate a PDF's assembled text (the sync version of `atranslate`).

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the run could
  exceed `max_cost`. If false, such a run raises `BudgetExceededError` instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name. They override `config`.

**Returns**

- `DocumentFile | None`: The document with its translations, or `None` when a
  page has no current page file.

**Raises**

- `AssemblyError`: If a verdict file is missing, damaged or out of date, the
  model refuses, runs out of output tokens, or never gives a usable answer for a
  chain, or the assembled document does not hold every piece of page content
  once.
- `BudgetExceededError`: If the run could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, `translate_to` not being set, or `pages` naming a page past
  the PDF's last page.
- `ExtractionError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a page.
- `MissingApiKeyError`: If the API key of a step's provider is not set.
- `PageBreakError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a break.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `RuntimeError`: If called while an event loop is running, as in Jupyter or
  async code. Use `await pydelity.atranslate(...)` there instead.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the survey's model refuses, runs out of output tokens, or
  never gives an answer that matches the survey's answer format.
- `TranslationError`: If the model refuses, runs out of output tokens, or never
  gives a usable answer for a batch of texts or translations.

### `atranslate`

```python
async def atranslate(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> DocumentFile | None
```

Translate a PDF's assembled text, running earlier steps first.

The survey, the page files, the verdict files and `document.json` are reused
when their inputs are unchanged, and otherwise made, as `aassemble` makes them.
Then each text of `document.json` gets its translation into the language
`translate_to` names and, while `plain_text` is on, the translation's plain
version. A text already in that language is copied as its translation. The
translations are reused when their inputs are unchanged, and a text's
translation is reused while the text and translation's settings are unchanged.
With `pages` set, nothing is translated unless the document is assembled, as in
`aassemble`. It never pauses, writes no `run.json` and no report, and does not
prompt for input.

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the run could
  exceed `max_cost`. If false, such a run raises `BudgetExceededError` instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name, such as `translate_to="fr"` or
  `advanced={"translation": {"instructions": "Keep product names."}}`. They
  override `config`.

**Returns**

- `DocumentFile | None`: The document with its translations, or `None` when a
  page has no current page file.

**Raises**

- `AssemblyError`: If a verdict file is missing, damaged or out of date, the
  model refuses, runs out of output tokens, or never gives a usable answer for a
  chain, or the assembled document does not hold every piece of page content
  once.
- `BudgetExceededError`: If the run could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, `translate_to` not being set, or `pages` naming a page past
  the PDF's last page.
- `ExtractionError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a page.
- `MissingApiKeyError`: If the API key of a step's provider is not set.
- `PageBreakError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a break.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the survey's model refuses, runs out of output tokens, or
  never gives an answer that matches the survey's answer format.
- `TranslationError`: If the model refuses, runs out of output tokens, or never
  gives a usable answer for a batch of texts or translations.

### `verify_breaks`

```python
def verify_breaks(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> list[BreakFile]
```

Verify the breaks between a PDF's pages (the sync version of `averify_breaks`).

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the run could
  exceed `max_cost`. If false, such a run raises `BudgetExceededError` instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name. They override `config`.

**Returns**

- `list[BreakFile]`: Every break's verdict file, in break order, or none when
  the PDF has one page or a page has no current page file.

**Raises**

- `BudgetExceededError`: If the run could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, or `pages` naming a page past the PDF's last page.
- `ExtractionError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a page.
- `MissingApiKeyError`: If the API key of a step's provider is not set.
- `PageBreakError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a break.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `RuntimeError`: If called while an event loop is running, as in Jupyter or
  async code. Use `await pydelity.averify_breaks(...)` there instead.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the survey's model refuses, runs out of output tokens, or
  never gives an answer that matches the survey's answer format.

### `averify_breaks`

```python
async def averify_breaks(
    pdf: str | PathLike[str] | None = None,
    *,
    allow_over_max_cost: bool = False,
    config: ConfigSource | None = None,
    recover_obscured: bool | None = None,
    **settings: object,
) -> list[BreakFile]
```

Verify the breaks between a PDF's pages, running or reusing earlier steps first.

The survey and the selected pages' page files are reused when their inputs are
unchanged, and otherwise made, as `aextract` makes them. Then each break between
two consecutive pages gets a verdict on whether content continues across it and
how it joins. A verdict file in `page_breaks/` is reused when its inputs are
unchanged, and the other breaks are judged, several at a time. Every page of the
PDF needs a current page file, so with `pages` set, the breaks are judged only
when each other page has a page file that page extraction would reuse. Otherwise
a warning names the pages without one, and no break is judged. It never pauses,
writes no `run.json` and no report, and does not prompt for input.

**Parameters**

- `pdf`: The PDF. Overrides a `pdf` in `config`.
- `allow_over_max_cost`: Whether to continue, with a warning, when the run could
  exceed `max_cost`. If false, such a run raises `BudgetExceededError` instead.
- `config`: A JSON or YAML config file, a `pydelity.config.schemas.Config`, or a
  mapping of settings.
- `recover_obscured`: Allow or deny recovery of intentionally concealed content
  for this PDF. Omit to use the configured digest. The default is off.
- `**settings`: Settings by name, such as `verify=True` or
  `advanced={"page_breaks": {"concurrent_breaks": 4}}`. They override `config`.

**Returns**

- `list[BreakFile]`: Every break's verdict file, in break order, or none when
  the PDF has one page or a page has no current page file.

**Raises**

- `BudgetExceededError`: If the run could go over `max_cost` and
  `allow_over_max_cost` is not set.
- `ConfigError`: Listing every invalid setting, or naming a config file that
  cannot be read, or `pages` naming a page past the PDF's last page.
- `ExtractionError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a page.
- `MissingApiKeyError`: If the API key of a step's provider is not set.
- `PageBreakError`: If a model refuses, runs out of output tokens, or never
  gives a usable answer for a break.
- `PdfError`: If the PDF is empty, password-protected or cannot be opened.
- `ProviderError`: If the provider rejects the upload for an invalid API key or
  as too large, or a request fails after the provider retries.
- `SpendDeclinedError`: If a request falls outside the selected work for this
  call.
- `SurveyError`: If the survey's model refuses, runs out of output tokens, or
  never gives an answer that matches the survey's answer format.

## Classes and errors

- `Accounting`: Output folder accounting, including earlier runs and standalone
  requests.
- `AccountingSummary`: Confirmed responses and separate evidence of possible or
  missing charges.
- `AssemblyError`: Assembly could not get a usable answer, or could not account
  for every piece.
- [`BreakFile`](../page-break-json/): The contents of
  `page_breaks/<NNNN>-<NNNN>.json`: one break's verdict.
- `BudgetExceededError`: A run would go over `max_cost` and the caller did not
  allow it.
- [`Config`](../configuration/): All the settings for a pydelity run.
- `ConfigError`: One or more settings are invalid, or a domain schema the user
  gave is unusable.
- `CostEstimate`: A run's likely cost, estimated before it spends anything.
- [`DocumentFile`](../document-json/): The contents of `document.json`: the
  whole PDF as one document.
- [`DomainCoverageFile`](../domain-coverage-json/): The contents of
  `domain_coverage.json`.
- [`DomainFile`](../domain-json/): The contents of `domain.json`.
- `ExtractionError`: Page extraction could not get a usable answer for a page.
- `MissingApiKeyError`: The API key for the selected model provider is missing
  or empty.
- `OutputError`: An output folder, or a file in it, cannot be read back.
- `PageBreakError`: Page-break verification could not get a usable verdict for a
  page break.
- [`PageFile`](../page-json/): The contents of `pages/<NNNN>.json`: one page's
  items, checks and hints.
- `PdfError`: The PDF is empty, password-protected or cannot be opened.
- [`PdfFacts`](../pdf-facts-json/): The contents of `pdf_facts.json`: the
  measured facts and their summary.
- [`PdfSurvey`](../pdf-survey-json/): The contents of `pdf_survey.json`: the
  checked survey of one PDF.
- `ProjectionError`: Projection could not get a usable answer for a window of
  the document.
- `ProviderError`: A model provider failed or rejected a request after its
  retries.
- `PydelityError`: Base class for every error pydelity raises deliberately.
- `PydelityWarning`: A problem the user should know about that does not stop the
  run.
- [`RunRecord`](../run-json/): The contents of `run.json`: one run on one PDF.
- `RunResult`: What a run left in its output folder, read back as Python
  objects.
- `SchemaError`: The domain schema could not get a usable answer.
- [`SchemaNotesFile`](../schema-notes-json/): The contents of
  `schema_notes.json`.
- `SpendDeclinedError`: A model request was declined or falls outside the plan
  for this invocation.
- `SurveyError`: The survey step could not produce a usable answer.
- `TranslationError`: Translation could not get a usable answer for a batch of
  texts.
