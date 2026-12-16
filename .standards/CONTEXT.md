# Project Context

## Project Baseline

- pydelity 0.8.0 is an MIT Python library and CLI (`pydelity`) that turns any
  PDF into structured JSON through model-driven steps, each in its own folder
  under `src/pydelity/`: survey (`surveying/`), page extraction (`extracting/`),
  page-break verification (`verifying/`), assembly into `document.json`
  (`assembling/`), optional translation (`translating/`), the domain schema
  (`proposing/`) and projection into `domain.json` (`projecting/`), driven by
  `pipeline/runner.py` and exposed through `api.py` and `cli.py`.
- This cycle's request is issue 15 (keep text styles and fills) and a Gemini
  provider, both described under **Next cycle** in
  `artifacts/decisions_and_backlog.md`. That file's **Rules and decisions** are
  the user's standing rules and still apply; its **Postponed work** is out of
  scope except the issue 27 item on providers that take the answer schema
  natively.
- No step records text style today, and Anthropic and OpenAI are the only
  providers. Gemini 4 Neon exists as `gemini-4-neon` (see **External Systems and
  Data**).
- 585 tests pass on the current tree (see **Testing and Verification
  Baseline**).

## Stack and Tooling

- Python 3.13 and 3.14 only (`requires-python = ">=3.13"`, CI runs both).
- Runtime dependencies in `pyproject.toml` are minimum versions:
  `pydantic-ai-slim[anthropic,openai]>=2.69.0` (locked 2.69.0),
  `genai-prices>=0.2.4` (locked 0.2.5), `pydantic`, `pydantic-settings[yaml]`,
  `pymupdf>=2.1` (PyMuPDF 2.x, AGPL accepted), `typer`, `loguru`, `langcodes`. A
  new runtime dependency's minimum is its latest stable release on the day it is
  added.
- The `google` extra of `pydantic-ai-slim` is not installed: the dev environment
  has no `google-genai` SDK (`.venv/.../site-packages/google` holds only
  protobuf).
- uv manages the environment (`uv.lock`, strict editable install); dev tools are
  pinned in the `dev` dependency group (ruff, ty, interrogate at 100% docstring
  coverage, pytest with xdist and randomly, coverage, prek, zizmor, twine,
  rust-just).
- Docs site: Astro/Starlight under `docs/` (pnpm). Reference pages under
  `docs/src/content/docs/reference/` are generated from code by
  `scripts/generate_reference_docs.py`.
- Releases come from release-please; a pull request's squash title is the
  Conventional Commit it reads. This cycle's release is one minor `feat:`, not
  marked breaking.

## Structure and Boundaries

- `src/pydelity/providers/` — everything provider-specific:
  - `profiles.py`: `ProviderName = Literal["anthropic", "openai"]`,
    `ProviderProfile` (effort settings, image limits and patch size, image
    detail, upload expiry range, upload purpose, output mode, PDF tokens per
    page, PDF transports), `PROFILES`, `ModelChoice`, `parse_model` (splits
    `<provider>:<model-id>` and rejects other providers), and the `DEFAULT_*`
    models (all `anthropic:claude-opus-5-5`). `Effort` is `low|medium|high`;
    Anthropic maps it to `anthropic_effort` plus adaptive thinking, OpenAI to
    `openai_reasoning_effort`.
  - `factory.py`: `_sdk_client` builds `AsyncAnthropic`/`AsyncOpenAI` with the
    key from `read_api_key`, `provider_retries` and the step's timeout;
    `_provider_model` wraps it in `AnthropicModel` or `OpenAIResponsesModel`;
    `build_model` sets `max_tokens` and wraps the model in `LedgerModel`.
    `output_mode(model)` looks up `PROFILES.get(model.system)`: `prompted` for a
    profile set to prompted, otherwise native when pydantic-ai's model profile
    has `supports_json_schema_output`. `structured_output` returns
    `NativeOutput(strict=...)` or `PromptedOutput`.
  - `uploads.py`: `_client`, `_upload` (Anthropic `files.upload` with
    `expires_in_seconds`; OpenAI `files.create` with `expires_after` and purpose
    `user_data`), `_upload_or_fall_back` (stops on 401/413, otherwise falls back
    to `BinaryContent` in each request), `PdfAttachment.uploaded` (pydantic-ai
    `UploadedFile` with `provider_name`), reuse while at least an hour is left
    (`REUSE_MIN_REMAINING`), records in `uploads.json`.
  - `ledger_model.py`: `LedgerModel` guards `max_cost`, prices usage
    (`cache_read_tokens`, `cache_write_tokens`), writes `cost.jsonl`, and turns
    pydantic-ai's `ModelContextWindowExceededError` into
    `ProviderError(context_window_exceeded=True)`, which drives the page-range
    and text-in-place-of-PDF fallbacks.
  - `schemas.py`: `Upload.provider: ProviderName`.
- Provider names also appear outside `providers/`:
  - `config/loading.py`: `_API_KEY_VARIABLES` and `read_api_key` (an
    `anthropic`/else-`openai` branch over `ProviderEnv`); `uploads.expiry_hours`
    is checked against the survey model's provider profile.
  - `config/schemas.py`: `ProviderEnv` (`anthropic_api_key`, `openai_api_key`);
    every `model` setting is validated by `_check_model_setting` →
    `parse_model`; the `Config.model` docstring names the two providers.
  - `costs/pricing.py`: `calc_price(usage, model_id, provider_id=provider)` from
    `genai-prices`; `advanced.models` (`ModelPrices`) overrides it.
  - `extracting/llm.py`, `verifying/llm.py`, `assembling/llm.py`: Anthropic-only
    `anthropic_cache_instructions` settings; `CachePoint` markers in every
    step's messages; images sent as `BinaryContent` with the profile's
    `image_detail` (OpenAI `original`).
  - `extracting/rendering.py`: `_fits_every_provider` and `_upright_zoom` size
    every page image to fit every profile in `PROFILES`. Only
    `RENDERING_SETTINGS` (JPEG quality 90, at most 300 DPI) is in the page
    fingerprint, not the pixel size, so a new profile with smaller limits would
    change every page image for every provider without changing a fingerprint.
    Letter pages render about 1688×2184 px today.
- Issue 15's text path, step by step:
  - Page extraction answer and page file (`extracting/schemas.py`): text sits in
    `AnswerItem.text`, `AnswerEntry.text` (with `marker`, `level`),
    `TableCell.text` (with `row_span`, `col_span`; `Table` and `TableCell` are
    shared by the answer and the page file), `FieldContent.prompt`, `value` and
    `options: list[str]`, `AnswerFigure.text` and the model-written
    `description`. `AnswerContainer`/`Container` (boxes) hold no text and no
    fill. Every field is required with no default; unknown fields are ignored on
    load. Item IDs are `p{page:04d}-{n:03d}`, entry IDs `"{item}.{n}"` from 1,
    containers `p0003-c01` (`extraction.py:_page_items`, `_item`).
  - Text layer (`extracting/text_layer.py:read_lines`,
    `surveying/probe.py:_lines`): `page.get_text("dict", flags=TEXT_FLAGS)` and
    joins span texts per line, discarding each span's `flags`, `color`, `font`
    and `size`. No code reads drawings (`get_drawings`) or fill colors. Stored
    text quality (`good`/`none`/`garbled`) is measured by code
    (`probe.py:_text_facts`, `GARBLED_SHARE = 0.1`) and gates the spelling guide
    (`guide_lines`).
  - Extraction prompt (`extracting/prompts.py`): no rule mentions bold, italic,
    underline or color; the only style word is that a caption is a caption "even
    when it is bold". The verifier receives the whole answer as JSON, so new
    answer fields reach it.
  - Assembly (`assembling/schemas.py`): `Text` has `text`, `language`, `plain`,
    `translation`, `translation_plain`, all plain strings, used by `Unit.text`,
    `UnitEntry.text`, `UnitCell.text` (with `sources`, `figures`),
    `UnitField.prompt`, `value`, `options`, `UnitFigure.text` and `description`.
    `DocumentContainer` has no fill. Joins (`assembling/chains.py:_joined_text`,
    `_join`, `_SEPARATORS`, `_HYPHENS`) strip whitespace at each seam, insert
    `" "`, `""` or `"\n"`, or remove one hyphen for `dehyphenate`, so a joined
    text is not a plain concatenation of its sources' texts. Cell joins across
    pages come from `ChainContext.joins`/`_cell_joins` (`continuing_cells`,
    `merge_split_row`). `map_texts` and `unit_texts` visit every `Text` in a
    fixed order.
  - Continuation markers are strings, not offsets: `ContinuationMarker`
    (`verifying/schemas.py`) and `MarkerRecord` (`assembling/schemas.py`); the
    marker text stays inside the unit's text.
  - Plain versions and translations (`assembling/prompts.py:plain_request`,
    `translating/prompts.py:translation_request`) send one JSON line
    `{"id","language","text"}` per text and get back whole strings (`PlainText`,
    `TranslatedText`). Their reuse keys (`assembly.py:_plain_key`,
    `translation.py:_key`) hash only text, language and settings. No alignment
    between a text and its plain version or translation exists.
  - Domain schema (`proposing/prompts.py:evidence_pack`) builds the pack's unit
    lines with `assembling/prompts.py:unit_line`/`_content` (text only: no plain
    versions, translations or sources). `ProposalInputs.evidence_sha256` is in
    the proposal fingerprint.
  - Projection (`projecting/prompts.py:_unit_line`, `_content`, `_cell`) sends
    `text.text` with `place` IDs. `places.py:Place` holds the printed texts that
    `copy`/`quote` values cite (`u-p0003-007`, `.2`, `/r2`, `/r2/c1`).
    `DomainString` (`projecting/schemas.py`) carries `citations`, `pointer`,
    `whole`, `plain`, `translation`, `translation_plain`; the last three only
    when the value copies one whole text (`merging.py:_resolve`,
    `_string_record`).
  - HTML report (`report/html.py`): page items via `_item_content`,
    `_item_table`, `_entries_list`, `_field_content`, `_figure_content`; boxes
    via `_item_box`, `_container_box`, `_box_style`; units via `_unit_content`,
    `_unit_table`, `_unit_entries`, `_unit_field`, `_unit_figure`,
    `_unit_plain`, `_unit_translation`, `_text_attributes` (writes
    `dir`/`lang`). Every string goes through `_escape`; styles live in
    `report/report.css`.

## Nearest Analogues

- Issue 15: `Figure.description_language` is the closest optional per-item
  annotation carried from the page answer to `document.json`: answer field →
  `extraction._item` → page file → `chains._figure` sets the description
  `Text.language` → translation reads it. Tests:
  `tests/pydelity/extracting/test_extraction.py`
  (`test_a_page_file_whose_figure_has_no_description_language_is_extracted_again`,
  and the figure `cell` test beside it) and
  `tests/pydelity/translating/test_translation.py`
  (`test_a_figure_s_description_in_another_language_is_translated_and_its_text_is_not`).
  Figure `cell` → `UnitCell.figures` and `continuing_cells` are the analogues
  for per-cell data that must survive cross-page joins
  (`tests/pydelity/assembling/test_chains.py`,
  `tests/pydelity/verifying/test_validators.py`). Unlike these, style runs carry
  character offsets that every join, plain version and translation would have to
  keep aligned.
- Gemini: the OpenAI provider is the analogue for a second-class provider added
  beside Anthropic: its `ProviderProfile` entry, its `_sdk_client` and
  `_provider_model` branches, its upload branch in `uploads.py`, its key in
  `_API_KEY_VARIABLES`/`ProviderEnv`, its stand-in endpoints in
  `tests/fixtures/mock_providers.py`, and its entry in
  `scripts/smoke_installed_wheel.py` (`_MODELS`). OpenAI's native output with
  `strict=False` for free-form fields (projection's `WindowAnswer.value`, the
  domain schema's proposal) is the analogue for issue 27's native-schema check.

## Commands

- `just install` — `uv sync --locked` and install the git hooks.
- `just lint` — regenerate reference docs, format and lint Markdown, then
  `ruff check --fix`, `ruff format`, `ty check` and `interrogate` over
  `examples scripts src tests`, then zizmor. CI fails if lint changes any file.
- `just test` — pytest in parallel, then the docstring examples in `src/`, then
  the coverage report and `coverage_badge.svg` (CI fails if the badge is stale).
  `KEEP_GOING=1 just test` runs everything and writes failures to
  `.cache/test-errors`.
- `just docs-reference` — regenerate the reference pages; `just docs-build` —
  build the docs site and check links.
- `just build` — build wheel and sdist and check metadata (description at most
  512 characters); CI also runs `scripts/smoke_installed_wheel.py`.
- In this sandbox `uv run` cannot write its cache under `~/.cache/uv`;
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider` runs
  the tests without touching the coverage badge.

## Conventions and Constraints

- The user's standing rules in `artifacts/decisions_and_backlog.md` **Rules and
  decisions** apply, notably: document-type agnostic code, prompts and defaults;
  code's measurements of the PDF are hints that never send an answer back, and
  checks test only the answer's own consistency and hard limits, under the
  final-say rule; each check sits in Pydantic classes, `<step>/validators.py` or
  the step's verifier; one structured-output mode per model for every request;
  no per-model limits kept or checked; PDF transport by upload with in-request
  fallback; an async `a`-prefixed twin for every function that measures,
  estimates or runs; PyMuPDF calls on `PdfWorker`.
- No backwards compatibility: no aliases, migrations, fallbacks or kept
  defaults. `PROBE_VERSION`, every `PROMPT_VERSION` (all 1) and every output
  `schema_version` (1, or `"1.0"`) stay at their first value even when prompts
  or fields change, so real runs after a change use new output folders or
  `--overwrite`. A page file missing a required field loads as damaged and is
  extracted again.
- Names of settings, CLI options, fields, hints, review issues, files and
  folders are the user's to approve before the build step that creates them;
  this cycle's request repeats that for every new setting, CLI option, field,
  hint, review issue or file. Every CLI option has a short form.
- Shipped code, config, docstrings and docs never mention the development
  process (dates, DEV/AC IDs, cycles, STANDARDS roles, KGForEdGlobal, numbered
  steps).
- Real runs spend the user's API keys and need the user's go-ahead first;
  automated tests mock every model call and make no network calls to providers.
  Failure paths a provider cannot produce on demand use fault injection in
  scratch scripts, never in pydelity code.
- Developer works `STEPWISE` unless the user asks for `AUTONOMOUS`; the user
  makes the commits; commit messages carry no AI attribution trailer.
- pyproject tables, keys and order-free lists, and `justfile` recipes, are kept
  alphabetical. Modules put constants first, then private classes and functions
  before public ones. American English; plain-language docstrings and comments.
- STANDARDS is not installed on every branch, `main` included: scripts, recipes,
  hooks and CI must work without `.standards/`.
- `.template.env` already declares `GOOGLE_API_KEY=` beside `ANTHROPIC_API_KEY`
  and `OPENAI_API_KEY`; `scripts/check_env_template.py` (the env-template-sync
  hook) checks that `.env` and `.template.env` declare the same names. pydelity
  reads keys from the environment only, never from `.env`.

## External Systems and Data

- Anthropic (Messages API, Files API) and OpenAI (Responses API, Files API),
  reached through pydantic-ai 2.69.0 models on SDK clients pydelity builds. The
  SDKs honor `ANTHROPIC_BASE_URL` and `OPENAI_BASE_URL`, which the tests point
  at the stand-in server.
- Output folder files that this cycle's work touches: `pdf_facts.json`,
  `pages/NNNN.json`, `document.json`, `schema_proposed.json`,
  `schema_notes.json`, `domain.json`, `uploads.json`, `cost.jsonl`; their
  reference pages are generated into `docs/src/content/docs/reference/`.
- Google Gemini, established on 2026-12-15 from Google's docs
  (`aistudio.google.com/docs/models`, `/docs/changelog`,
  `/docs/structured-output`, `/docs/thinking`, `/docs/document-processing`,
  `/docs/files`, `/docs/caching`, `/docs/long-decode`, `/docs/media-resolution`)
  and the installed packages:
  - Gemini 4 Neon exists: model ID `gemini-4-neon`, stable (GA 2026-11-18), paid
    tier only. Input and output share a 1,048,576-token window; output is 65,536
    tokens by default and up to 1,048,576 with long decode (Gemini 4 only,
    turned on by a `max_output_tokens` above 65,536).
  - Other current text models: `gemini-4-carbon`, `gemini-4-hydrogen` (stable),
    `gemini-4-argon` (deprecated, routed to Carbon after 2026-12-15),
    `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite`,
    `gemini-3.1-flash-lite` (stable), `gemini-3.1-pro-preview`,
    `gemini-3-flash-preview` (preview).
  - pydantic-ai-slim 2.69.0 (released 2026-11-17, a day before Neon) has
    `GoogleModel` (`models/google.py`, `generateContent` only) with
    `GoogleProvider` (Gemini API, name `google`) and `GoogleCloudProvider`
    (Vertex, name `google-cloud`). `GoogleModel.system` is the provider's name.
    Its `google` extra requires `google-genai>=2.30.0,<3` (newest that fits:
    2.34.0); google-genai is now 3.10.0. `infer_model` accepts `google:` and
    `google-cloud:` and rejects `google-gla:`, `google-vertex:` and `gemini:`.
    `GoogleProvider` reads `GOOGLE_API_KEY`, then `GEMINI_API_KEY`.
  - 2.69.0's known-model list has `gemini-4-argon`, `-carbon`, `-hydrogen`,
    `gemini-3.8-flash` and others but not `gemini-4-neon`; model names are
    `str`, so the ID is still sent. Neon support (its thinking levels) arrived
    in pydantic-ai 2.71.0 (2026-11-18); the newest pydantic-ai-slim is 2.81.0,
    requiring `google-genai>=2.34.0,<4`.
  - Structured output in 2.69.0: `NativeOutput` sends `response_json_schema`
    with JSON mode; `PromptedOutput` sends JSON mode with no schema;
    `GoogleJsonSchemaTransformer` (`profiles/google.py`) keeps `$defs`/`$ref`,
    `anyOf` and `additionalProperties` and leaves `{}` and untyped properties
    alone. Google's docs do not say whether `response_json_schema` accepts a
    free-form value (`{}`), and google-genai's docstring says a sub-schema with
    `$ref` may carry no other non-`$` keyword. Large or deeply nested schemas
    get HTTP 400 `INVALID_ARGUMENT`, with no numbers given.
  - Thinking: 2.69.0 has `google_thinking_config` and the shared `thinking`
    setting (`'minimal'`…`'max'` snapped to the model's levels). It does not
    know Neon's levels and falls back to MINIMAL/LOW/MEDIUM/HIGH, so
    `thinking=False`/`'minimal'` would send MINIMAL, which Google rejects on
    Neon (HTTP 400), and `'xhigh'` would snap to HIGH. Google documents Neon and
    Hydrogen as low/medium/high/xhigh (default high), Carbon, Argon and
    `gemini-3.8-flash` as low/medium/high (default medium); Gemini 3 and 4
    cannot turn thinking off, and `thinking_budget` returns 400 on Gemini 4.
    Thinking tokens count toward `max_output_tokens` and bill as output.
  - Images: up to 3,600 per request; no per-image pixel limit is stated. Image
    tokens on Gemini 3 and 4 follow `media_resolution` (280, 560, 1,120 default,
    2,240), not a patch grid. Inline request data limits differ between Google's
    pages (20 MB vs 100 MB, 50 MB for PDFs).
  - PDFs: at most 50 MB and 1,000 pages; about 280/560/1,120 tokens per page at
    low/medium (default)/high media resolution on Gemini 3 and 4, with embedded
    text extracted at no extra charge.
  - Files API: 2 GB per file (50 MB for PDFs), 20 GB per project; every upload
    is deleted after 48 hours, with no expiry setting. 2.69.0 sends an upload by
    `UploadedFile(provider_name='google', file_id=<files URI>)` as `file_data`,
    or a `DocumentUrl` only when it starts with
    `https://generativelanguage.googleapis.com/v1beta/files`; it has no upload
    helper, so uploading goes through google-genai's `client.files.upload`.
  - Streaming: `request_stream` uses `generate_content_stream`; `max_tokens`
    becomes `max_output_tokens`; the provider's default HTTP timeout is 20
    minutes. 2.69.0 maps Gemini's context-window `INVALID_ARGUMENT` to
    `ModelContextWindowExceededError` (`_model_errors.py`).
  - Caching: implicit only on Gemini 4 (at least 4,096 input tokens, cached
    reads 95% off); explicit caching is not supported on Gemini 4. 2.69.0
    ignores `CachePoint`, reports cached reads as `cache_read_tokens` and never
    reports `cache_write_tokens`. From 2027-01-12 Gemini 4 cache writes cost
    1.25× input.
  - genai-prices 0.2.5 prices 46 `google` Gemini IDs, including `gemini-4-neon`
    ($3 input, $15 output, $0.15 cache read per million tokens),
    `gemini-4-carbon`/`-argon` ($4/$20) and `gemini-4-hydrogen` ($1.5/$7.5); the
    2027 cache-write rate is not in it.

## Testing and Verification Baseline

- 585 tests pass in about 42 s
  (`.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`,
  2026-12-16 UTC, on commit `a7c73ad`).
- `tests/fixtures/mock_providers.py` (`MockProviders`) is a loopback stand-in
  for Anthropic (`/v1/messages`, `/v1/files`) and OpenAI (`/v1/responses`,
  `/v1/files`), with streaming, refusals, output-limit replies, context-window
  400s, expired uploads (404) and injected faults. It has no Google endpoints.
  `tests/conftest.py` sets dummy keys and base URLs for both providers on every
  test (`_PROVIDER_VARIABLES`, `_no_provider_access`).
- Builders that write every page item, cell and entry field by hand:
  `tests/pydelity/conftest.py` (`page_answer`, `page_item`, `table`, `piece`),
  `tests/pydelity/extracting/conftest.py:answer_item`,
  `tests/pydelity/verifying/conftest.py` (`page_file`, `page_item`). A new
  required answer field breaks every hand-written answer until these change.
- Canned answers for the 1965 IRS scan live under `tests/fixtures/*_answers/`;
  only `extraction_answers/irs_form_1040a_1965_scan.json` holds page text (31
  items, one table of 18 cells, no containers).
- Test PDFs are real public documents under 500 KB in `tests/fixtures/pdfs/`
  (`SOURCES.md`). The PDFs that issue 15's check names (IMNCI and others) are
  the user's real-run PDFs, not test fixtures.
- Tests marked `costs-money` call a paid provider; none run by default.

## Relevant Existing Behavior

- Text comparisons that styles must not disturb:
  - Extraction hints (`text_dropped`, `text_added`, `text_outside_box` in
    `extracting/validators.py`) compare the answer with the text layer through
    `text_layer.comparison_form` (NFKC, casefold, letters/marks/digits only) and
    trigrams.
  - Page-break checks (`verifying/validators.py:check_markers` and the repeat
    comparisons) use the same `comparison_form`.
  - The domain schema's `check_enums` compares enum values with printed texts
    through `_comparable` (NFKC, casefold, whitespace collapsed).
  - Projection's verbatim checks (`projecting/validators.py:_verbatim_problem`,
    `_quote_problem`) match quotes against places' lines in
    `places.whitespace_free_form` (NFC, no whitespace, case and punctuation
    kept) or projection's own `comparison_form`; inline marks in text would
    break these.
- Literal asterisks are printed content (IMNCI footnote marks, Afrikaans math's
  "EAT\*"); text is transcribed exactly as printed.
- On OpenAI, page extraction's `PageAnswer` and its verdict are strict native
  output (pydantic-ai finds them strict-compatible); projection's projector and
  verifier and the domain schema use native output with `strict=False`.
  Anthropic uses prompted output everywhere.
- Fingerprints: a page file is reused while `PageInputs` (context, model, PDF
  hash, prompt version, rendering, settings) matches; every later step hashes
  page-file bytes, `document.json` bytes, the evidence pack or window text, so a
  change in extracted content reruns everything downstream. Plain-version and
  translation keys hash only text and language.
- Default output limits: extraction, survey, page breaks and translation 32,000
  tokens unstreamed; assembly and the domain schema 128,000 streamed.

## Known Unknowns

- Whether bold, italic or color carries meaning in the test PDFs beyond IMNCI
  (GPF math, Pulaar, GPF reading and CAPS English have many italic spans) has
  not been checked; issue 15 says so.
- How the span `flags`/`color` PyMuPDF reports, and the fills `get_drawings`
  reports, line up with the model's items on real pages has not been measured.
- Whether Gemini's `response_json_schema` accepts pydelity's answer schemas
  (projection's free-form `WindowAnswer.value`, the domain schema's free-form
  proposal, the size of `PageAnswer`) is not documented; only a request can
  settle it.
- Google's image-understanding and input-methods pages give different inline
  request size limits (20 MB vs 100 MB).

## Evidence

- `artifacts/decisions_and_backlog.md` — standing rules, postponed work, and the
  next cycle's two items.
- `pyproject.toml`, `uv.lock`, `justfile`, `.github/workflows/ci.yml`,
  `.template.env`, `scripts/check_env_template.py`,
  `scripts/generate_reference_docs.py`, `scripts/smoke_installed_wheel.py` —
  stack, commands and CI.
- `src/pydelity/providers/{profiles,factory,uploads,ledger_model,schemas}.py`,
  `src/pydelity/config/{loading,schemas}.py`, `src/pydelity/costs/pricing.py`,
  `src/pydelity/extracting/rendering.py` — provider wiring.
- `src/pydelity/extracting/{schemas,prompts,text_layer,validators,extraction}.py`,
  `src/pydelity/surveying/probe.py`,
  `src/pydelity/assembling/{schemas,chains,prompts,assembly}.py`,
  `src/pydelity/verifying/{schemas,validators}.py`, `src/pydelity/translating/`,
  `src/pydelity/proposing/{prompts,validators,schemas}.py`,
  `src/pydelity/projecting/{prompts,places,validators,merging,schemas}.py`,
  `src/pydelity/report/html.py` — the text path issue 15 touches.
- `tests/conftest.py`, `tests/fixtures/mock_providers.py`, the builders named
  above, and the baseline test run — testing baseline.
- `.venv/lib/python3.13/site-packages/pydantic_ai/` (`models/google.py`,
  `providers/google.py`, `profiles/google.py`, `models/_known_model_names.py`,
  `_model_errors.py`, `_utils.py`), its `METADATA`, `genai_prices/data.py`, and
  the Google pages named under **External Systems and Data** — Gemini facts.
