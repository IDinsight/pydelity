<!-- STANDARDS
Artifact: DEVELOPMENT
Cycle: keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec
-->

# Development Plan

`Cycle`: `keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec`
`Mode`: `STEPWISE` `User Style`: `tony` `User Style Locked`: `true` `Status`:
`COMPLETE` `Verification Cadence`: `AFTER_IMPLEMENTATION`
`Current Increment`: `NONE`

## Implementation Contract

- `Scope`:
  `.standards/docs/scope/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec.md`
- `Architecture`:
  `.standards/docs/specs/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec.md`
- `Request`: Keep bold, italic, underline, strikethrough, text color and cell
  and box fills as style runs from page extraction to `domain.json` (issue 15),
  and add Google Gemini as a third provider for every step. Styles and fills are
  off by default, and one top-level setting, also a Python keyword and a CLI
  option, turns them on; changing it extracts pages again.

## Build Steps

### DEV-001 — pydantic-ai with Google support, every existing test still passing

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-018`

**Goal**

Move to the pydantic-ai release that knows Gemini 4 Neon and install the Google
SDK, with Anthropic and OpenAI behaving as before.

**Affected Area**

`pyproject.toml` (`pydantic-ai-slim[anthropic,google,openai]` at its latest
release, `google-genai` at its latest stable release, both checked on PyPI on
the day), `uv.lock`, and any source file whose pydantic-ai import or behavior
changed between 2.69.0 and the new release.

**Expected Outcome**

The lock holds the new pydantic-ai-slim and google-genai, `import google.genai`
works in `.venv`, and the test suite gives the same results as on 2.69.0. Run:
`.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`.

**Self-Check**

Full test suite before and after the upgrade, `ruff check`, `ty check`.

Evidence (2026-12-16, working directory the repository root, on `d892d0b` plus
the uncommitted changes to `pyproject.toml`, `uv.lock` and
`src/pydelity/providers/profiles.py`):

- Before the upgrade, on pydantic-ai-slim 2.69.0:
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider` gave
  585 passed, 71 warnings.
- `UV_CACHE_DIR=$TMPDIR/uv-cache uv lock` and `uv sync --locked`: added
  google-genai 3.10.0, google-auth 2.63.7, pyasn1 0.6.5, pyasn1-modules 0.4.2,
  websockets 17.4, tenacity 9.1.4, distro 1.9.0; updated pydantic-ai-slim and
  pydantic-graph 2.69.0 to 2.81.0 and genai-prices 0.2.5 to 0.3.0. The sync also
  installed cryptography 50.0.2, cffi 2.1.1 and pycparser 3.12, which
  google-auth needs. They were already in `uv.lock` but not installed in
  `.venv`, so the scratch resolve shown to the user before the download did not
  list them. `import google.genai` gives 3.10.0.
- After the upgrade and the fix below, the same test command gave 579 passed, 6
  failed, 71 warnings. The 6 failures all read the old layout of OpenAI request
  bodies, not changed results:
  - `tests/pydelity/extracting/test_extraction.py::test_each_request_shows_the_neighboring_pages_the_setting_asks_for[0-openai]`,
    `::test_each_page_request_sends_its_page_between_its_neighbors_and_own_instructions[openai]`
    and
    `::test_a_page_with_no_text_layer_gets_the_rules_used_with_the_spelling_guide_off`,
    and
    `tests/pydelity/verifying/test_verification.py::test_the_step_s_instructions_reach_only_its_requests_and_rerun_only_it`,
    read the instructions from the top-level `instructions` field or the user
    message from `input[0]`. pydantic-ai 2.81.0 sends the instructions as a
    leading `system` message in `input` on `gpt-6.2-sol` and `gpt-6.2-astra`
    (profile flag `openai_responses_stable_instructions_as_input`), because
    those models bill top-level instructions at the uncached rate on every
    request. The text sent is the same.
  - `tests/pydelity/translating/test_translation.py::test_translation_s_model_setting_chooses_its_model_and_effort`
    and
    `tests/pydelity/projecting/test_projection.py::test_projection_settings_reach_only_its_requests_and_a_change_asks_again`
    expect `reasoning` to equal `{"effort": "low"}`. It is now
    `{"effort": "low", "context": "auto"}`.
- `.venv/bin/python -m pytest -q -p no:cacheprovider --doctest-modules src`: 100
  passed, 1 skipped.
- `ruff check` and `ruff format --check` over `examples scripts src tests`: all
  passed. `ty check examples scripts src tests`: all passed. `interrogate`:
  100%.
- genai-prices 0.3.0 prices `gemini-4-neon` ($3/$15 per million input/output
  tokens), `gemini-4-carbon` ($4/$20), `gemini-4-hydrogen` ($1.5/$7.5),
  `claude-opus-5-5` and `gpt-6.2-astra` with `calc_price` as before.

Limitation: no real OpenAI request was made, so OpenAI's acceptance of
`reasoning.context: "auto"` rests on pydantic-ai's documentation, which says
every reasoning model accepts it and OpenAI treats it like no field. Anthropic
request shapes were checked only through the passing tests.

**Implementation Notes**

- pydantic-ai 2.81.0 sends `reasoning.context: "all_turns"` by default to OpenAI
  models that support it, which lets a check retry use the reasoning of earlier
  answers. `_openai_effort_settings` now sends
  `openai_reasoning_context: "auto"` so OpenAI uses its own default, as on
  2.69.0.
- The instructions moving into `input` on GPT-6.2 models is kept, since it lets
  OpenAI cache them.
- pydantic-ai's first-run banner and update check are already off for every
  pydelity run: `api._resolve` sets `pydantic_ai.BANNER_ENABLED = False`.
- `genai-prices>=0.2.4` in `pyproject.toml` stays as it is. pydantic-ai 2.81.0
  itself requires 0.3.0 or later.

---

### DEV-002 — Gemini models run every step's requests

`Status`: `DONE` `Depends On`: `DEV-001` `Acceptance`: `AC-018`, `AC-019`,
`AC-020`, `AC-022`, `AC-023`, `AC-024`, `AC-025`, `AC-027`

**Goal**

`google:<model-id>` works for `model` and every `advanced.<step>.model`, with
the design's `google` profile, key, client and pricing.

**Affected Area**

`providers/profiles.py` (`ProviderName`, `google` profile with effort to
`thinking_level` LOW/MEDIUM/HIGH, prompted output, no image limits, image and
PDF token figures, 48-hour upload expiry; image-limit fields optional),
`parse_model`; `providers/factory.py` (google-genai `Client` with timeout and
retries, `GoogleModel` with `GoogleProvider`, closed at step end);
`config/schemas.py` (`ProviderEnv.google_api_key`, `Config.model` docstring);
`config/loading.py` (`_API_KEY_VARIABLES`, `read_api_key` by name);
`extracting/rendering.py` (`_fits_every_provider` checks only stated limits);
`cli.py` help text; `pyproject.toml` description; the stand-in's Google model
routes (`generateContent` and its streamed form) in
`tests/fixtures/mock_providers.py`.

**Expected Outcome**

A run with `-m google:gemini-4-neon` against a local stand-in sends each step's
requests with the right `thinking_level`, no `response_json_schema`, no
`MINIMAL` and no thinking budget, writes Gemini prices to `cost.jsonl`, and
stops with the usual missing-key error when `GOOGLE_API_KEY` is unset. Page
images for Anthropic and OpenAI keep their pixel size. Run: a scratch script
that runs pydelity against the stand-in's Google routes, printing each request's
generation config; no spending.

**Self-Check**

Full test suite, `ruff`, `ty`; the scratch run on all three models; a check that
page image sizes for Anthropic and OpenAI are unchanged on the fixture PDFs; a
look at how google-genai's timeout behaves on streamed requests (assembly and
the domain schema).

Evidence (2026-12-16, working directory the repository root, on `1caa0c7` plus
the uncommitted changes listed under Affected Area). The scratch scripts live in
the session's scratchpad, not in the repository. Each runs pydelity in process
against `tests/fixtures/mock_providers.py` on
`tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` with the fixture survey,
page, break, assembly and schema answers, `translate_to="fr"` and `pause=False`.
Google uploads come in DEV-003, so the scripts replace
`pydelity.providers.uploads._upload_or_fall_back` with one that sends the PDF
inside each request; no shipped code is patched.

- A full run completes on `google:gemini-4-neon`, `google:gemini-4-carbon` and
  `google:gemini-4-hydrogen`: 10 Gemini requests each (survey, 2 extractor, 1
  page-break judge, outline and plain versions streamed, translation and its
  plain versions, proposal and projection streamed). Every request's
  `generationConfig` holds `thinkingConfig.thinking_level` and
  `responseMimeType: application/json`, and no request body holds
  `response_json_schema`, `responseJsonSchema`, `responseSchema`, `MINIMAL`,
  `thinking_budget` or `thinkingBudget`. With the defaults every step sends
  `HIGH`; with `advanced.survey.effort` and `advanced.assembly.effort` `low` and
  `advanced.extraction.effort` and `advanced.schema.effort` `medium` on
  Hydrogen, those steps send `LOW` and `MEDIUM` and the rest `HIGH`.
- `cost.jsonl` holds 10 entries per run, each with provider `google`, the model
  ID and `price_source` `genai-prices 0.3.0`. With the stand-in's 3,000 input
  and 600 output tokens a request costs $0.018 on Neon, $0.024 on Carbon and
  $0.009 on Hydrogen, which matches genai-prices' per-million prices.
- Failure paths on the survey, Gemini against Anthropic, same stand-in: with
  `GOOGLE_API_KEY` unset,
  `MissingApiKeyError: GOOGLE_API_KEY is not set; pydelity needs it to use google models`,
  before any request. A refusal and an output-limit reply give the same
  `SurveyError` messages as Anthropic's (the refusal's finish reason reads
  `SAFETY`). A request the stand-in finds too long gives Google's
  `INVALID_ARGUMENT` message, which pydantic-ai maps to
  `context_window_exceeded=True`, and the survey splits and stops as on
  Anthropic. HTTP 503 on every request with `advanced.provider_retries: 1` makes
  2 requests and says "It still failed after 1 retry". HTTP 401 stops with the
  provider's message.
- A dropped stream (assembly's outline, `drop_streams(times=1)`) stops the run
  with "The answer stopped part way. A request is not retried once its answer
  has started.", as on Anthropic and OpenAI. See the open finding below.
- Timeout: without `aiohttp` installed, google-genai sends through httpx with
  the timeout on every read. A local stream that sends a chunk each second for 5
  seconds completes with a 1,500 ms timeout, and a 500 ms timeout stops at the
  first 1-second gap with `ReadTimeout`. So a Gemini step's
  `request_timeout_seconds` bounds each wait for the next part of a streamed
  answer, as on the other providers. pydantic-ai also sends `X-Server-Timeout`,
  the larger of the timeout and 1,200 seconds.
- Page images: `_upright_zoom` with the new check against the old Anthropic and
  OpenAI check gives the same zoom for all 8 page sizes in `tests/fixtures/pdfs`
  and 1,845 synthetic sizes from 36 to 3,983 points, at 0, 90, 180 and 270
  degrees.
- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`: 578
  passed, 7 failed, 71 warnings. Six are DEV-001's. The seventh,
  `tests/pydelity/extracting/test_rendering.py::test_page_image_is_the_largest_every_provider_reads_and_at_most_300_dpi`,
  checks every profile with its own patch-count helper, which divides by
  `image_patch_px`; the `google` profile states no patch size, by design.
  `ty check` reports the same helper (lines 101 and 103) and nothing else.
- Doctests in `src`: 100 passed, 1 skipped. `ruff check` and
  `ruff format --check` over `examples scripts src tests`: passed.
  `ty check src`: passed. `interrogate`: 100%.

Open finding: on the dropped-stream run, asyncio also prints "an error occurred
during closing of asynchronous generator" with a traceback through
google-genai's stream reader (`HTTP11ConnectionByteStream.__aiter__`, "aclose():
asynchronous generator is already running") when the run ends. The run's error
and files are as on the other providers, which print no such traceback. It did
not show with google-genai alone, with pydantic-ai's `run_stream` or
`run(event_stream_handler=...)` alone, or with a canceled google-genai stream,
so its cause is not yet known.

Limitation: until DEV-003, a Gemini run without the scratch replacement fails at
the survey's upload with
`TypeError: GoogleModel is not a model build_model makes`, since
`uploads._client` knows only the Anthropic and OpenAI clients.

---

### DEV-003 — Gemini PDF uploads, reuse, fallback and errors

`Status`: `DONE` `Depends On`: `DEV-002` `Acceptance`: `AC-021`

**Goal**

The survey, assembly's outline and the domain schema upload the PDF with
Gemini's file API and fall back to the PDF inside the request, as on the other
providers.

**Affected Area**

`providers/uploads.py` (`_client`, `_upload` with `client.aio.files.upload` and
the wait for `ACTIVE`, `PdfAttachment.uploaded` with the file URI,
`_provider_error` branch for google-genai's `APIError`, missing-upload
detection); `providers/schemas.py` (`Upload.provider`); the stand-in's Google
upload and `files` routes.

**Expected Outcome**

`uploads.json` records a Google upload with its URI and expiry, a second run
reuses it, a failed or timed-out upload falls back to the PDF inside the
request, and an invalid key or a PDF that is too large stops the run. Run: the
scratch stand-in run twice on one output folder, then with an injected upload
failure; no spending.

**Self-Check**

Full test suite, `ruff`, `ty`, the scratch runs above. Google's status codes for
a missing upload and a too-large PDF confirmed from Google's docs or the SDK
before relying on them.

Evidence (2026-12-16, working directory the repository root, on `96bb83f` plus
the uncommitted changes below). Changed: `providers/uploads.py` (Google client,
upload through `client.aio.files.upload`, a poll of `files.get` each second
while the file is `PROCESSING`, within the step's `request_timeout_seconds`, the
URI and `expirationTime` recorded, fallback on google-genai's `APIError`,
`httpx2.TransportError` and a file Google fails or does not finish processing,
stop on 401, 403, 413 and 400 with reason `API_KEY_INVALID`, Google's missing
upload as 403 or 404 naming the URI's last part); `attach_pdf` and
`replace_missing_upload` take `request_timeout_seconds`, passed by
`surveying/llm.py` and `assembling/llm.py`; the `Upload.file_id` docstring;
`pyproject.toml` and `uv.lock` (`httpx2>=2.18.1`, which also moved `httpcore2`
from 2.16.2 to 2.18.1); the stand-in's Google upload and `files` routes.
`providers/schemas.py` needed no type change, since `Upload.provider` already
takes `ProviderName`.

Facts checked before relying on them: Google's troubleshooting guide gives 404
for a file a request refers to that does not exist, and requests naming an
expired upload get 403 `PERMISSION_DENIED` "You do not have permission to access
the File `<id>` or it may not exist." A PDF over about 50 MB uploads but fails
at the model request with 400 `INVALID_ARGUMENT`, which pydelity reports as a
provider error, as on the other providers; 413 is the upload's own size refusal.
google-genai 3.10.0 starts an upload with `POST upload/<version>/files`, sends
the bytes to the `x-goog-upload-url` it gets back, in 8 MB parts, and reads the
file's state with `GET <version>/files/<id>`; captured against a local server.
Its retries cover the start and the state reads (HTTP 408, 429, 5xx listed
above, `ConnectError` and timeouts), not the bytes, so an upload's connection
error says no retry count.

Scratch script `google_uploads.py`: the survey on `google:gemini-4-neon` against
the stand-in in a fresh folder per case,
`tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf`.

- Upload, record and reuse: one upload (2 pages, 85,909 bytes, display name the
  PDF's name); `uploads.json` holds provider `google`, `file_id`
  `https://generativelanguage.googleapis.com/v1beta/files/<id>` and an expiry 48
  hours out; the survey request names that URI; `run.json` says `upload`. A
  rerun with `overwrite=True` sends one model request naming the same URI and no
  upload, and `uploads.json` is unchanged.
- Missing upload: after `forget_uploads()`, a rerun gets 403 naming the file's
  ID, uploads once more and repeats the request with the new URI:
  `[model 403, upload 200, model 200]`, and `uploads.json` holds the new URI.
- Upload 503 on every try with `advanced.provider_retries: 1`:
  `[upload 503, upload 503, model 200]`, the PDF inside the request as
  `inlineData` `application/pdf`, an `upload_fallback` warning ending "It still
  failed after 1 retry", no `uploads.json`, run paused as usual.
- Stops: 401, 403, 413, and 400 with reason `API_KEY_INVALID` in the error's
  details, each `[upload <status>]` and `ProviderError` with that status,
  `temporary=False`, run `failed`. 400 without that reason falls back.
- Processing: a file `PROCESSING` that turns `ACTIVE` after 1.5 seconds is used
  (run 2.3 s, `upload`). One still `PROCESSING` past
  `advanced.survey.request_timeout_seconds: 3` falls back with "Google was still
  processing the upload after 3 seconds". One that turns `FAILED` with an error
  falls back with "Google could not process the upload (FAILED): `<message>`".
- Connection refused for the bytes: falls back with "All connection attempts
  failed." and no retry count.
- The processing, invalid-key and connection cases patch the stand-in module's
  `_google_file`, `_error` or `google_base_url` inside the script; the stand-in
  itself has no option for them.

`run_gemini.py`, without DEV-002's upload replacement: full runs complete on
`gemini-4-neon`, `gemini-4-carbon` and `gemini-4-hydrogen`, each with one
upload, 3 model requests naming the URI (the survey, assembly's outline and the
domain schema proposal) and 7 without the PDF, `uploads.json` recording the URI,
and the same generation configs and costs as DEV-002.

Open finding from DEV-002, second look: the asyncio "error occurred during
closing of asynchronous generator" traceback no longer shows. Ten dropped-stream
runs on Neon (six with uploads, four with the PDF inside the request, one with
`-X dev`) each stop with the usual `ProviderError` and print no traceback. The
one change in between that touches the stream is httpx2 and httpcore2 2.16.2 to
2.18.1, so that is the likely fix; confirming it would need httpx2 2.16.2, which
is not in the local cache, so the cause stays unconfirmed. Closed for now.

Checks: `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`:
578 passed, 7 failed, the same seven as after DEV-002 (no test calls
`attach_pdf` or `replace_missing_upload` directly). Doctests in `src`: 100
passed, 1 skipped. `ruff check` and `ruff format --check` over
`examples scripts src tests`: passed. `ty check examples scripts src tests`: the
same three diagnostics in `test_rendering.py`'s helper, nothing else.
`interrogate`: 100%.

---

### DEV-004 — CI's installed-wheel smoke check runs a Gemini model

`Status`: `DONE` `Depends On`: `DEV-003` `Acceptance`: `AC-026`

**Goal**

The smoke check runs `google:gemini-4-neon` against the stand-in provider, as it
does for Anthropic and OpenAI.

**Affected Area**

`scripts/smoke_installed_wheel.py` (`_MODELS` and its environment list). The
stand-in's Google routes come from DEV-002 and DEV-003 (see Plan Notes).

**Expected Outcome**

`just build` then the smoke script passes for all three providers. Run:
`just build && .venv/bin/python scripts/smoke_installed_wheel.py`.

**Self-Check**

The smoke script against a freshly built wheel; full test suite.

Evidence (2026-12-16, working directory the repository root, on `c5cace7` plus
the change below). `scripts/smoke_installed_wheel.py`: `_MODELS` gains
`"google": "google:gemini-4-neon"`, `_PROVIDER_VARIABLES` gains `GOOGLE_API_KEY`
and `GOOGLE_GEMINI_BASE_URL`, and the two docstrings that list the providers
name Google. CI's smoke job needs no change, since it runs the script as is.

- `just build`: wheel and sdist built, `twine check --strict` passed, the
  description within 512 characters.
- `.venv/bin/python scripts/smoke_installed_wheel.py`: 19 of 19 checks passed in
  64 seconds, `pydelity --version` and, for `anthropic`, `google` and `openai`
  each, the command and the Python API: exit code 0, every output file loads,
  every step completed, the installed copy imported, and exactly one upload and
  10 model requests, all to the stand-in. pip downloaded the dependencies from
  PyPI with the user's approval, 126 MB in pip's cache. In the session's sandbox
  macOS refused pip's keychain lookup (`OSStatus -26276`), so the run set
  `PIP_USE_DEPRECATED=legacy-certs`, which verifies against pip's bundled
  certificates; CI does not need it.
- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`: 578
  passed, 7 failed, the same seven as after DEV-002. `ruff check`,
  `ruff format --check`: passed. `ty check`: the same three diagnostics in
  `test_rendering.py`'s helper. `interrogate`: 100%.

---

### DEV-005 — The style contract in one module

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-033`, `AC-005`, `AC-008`

**Goal**

One module holds runs, pieces, stretches, colors and styled strings, so every
step uses the same rules.

**Affected Area**

New `src/pydelity/styles.py` (name pending approval): `StyleRun`, `StylePiece`,
pieces to runs, normalizing, runs to stretches for prompts, a styled string with
slice, strip and join (with the separator rule), quote alignment, color parsing
and the color-likeness margin.

**Expected Outcome**

Python calls turn pieces into runs, show runs as stretches, and join styled
strings the way assembly's seams join text. Run: the module's docstring
examples, such as
`.venv/bin/python -c "from pydelity.styles import ...; print(...)"`.

**Self-Check**

The module's docstring examples (`just test` runs them), `ruff`, `ty`,
`interrogate`.

Evidence (2026-12-16, working directory the repository root, on `ac2d96d` plus
the new `src/pydelity/styles.py`, names approved by the user: `StyleRun`,
`StylePiece`, `StyledText` with `slice`, `strip` and `join`, `runs_from_pieces`,
`normalize_runs`, `stretches`, `quote_runs`, `parse_color`, `colors_alike`, and
the private `_COLOR_MARGIN` of 32).

- `PYTHONPATH=src .venv/bin/pytest --doctest-modules src -q -n 0`: 110 passed, 1
  skipped (100 before, plus the module's 10 examples).
- `ruff check src`, `ruff format --check src`, `ty check src`: passed.
  `interrogate src/pydelity/styles.py`: 100%.
- A scratch script of edge cases, all as designed: unstyled and empty pieces
  give no run, touching pieces of one style merge, `#C00000` is stored as
  `#c00000` and `red` is dropped; overlapping runs take the later run's style; a
  join of two bold texts styles the added space, a join of bold and italic
  leaves it plain; dehyphenating two bold halves gives one run over
  `information`; a copy joined by line breaks shifts its runs; a quote with a
  composed `é` aligns with a source holding `e` and a combining accent, and the
  space before an unstyled word stays plain; a quote that does not match gets no
  runs.
- The step's demo, `PYTHONPATH=src .venv/bin/python -c ...`: pieces for
  `URGENTLY` (bold) and an unstyled space before `refer` give
  `[{'text': 'URGENTLY', 'bold': True}]`, and joining `to hospital` with a space
  keeps the one bold stretch.

**Implementation Notes**

Nothing in the steps calls it until DEV-006. Local choices: `StyledText.join` is
a class method over a list of texts, so chain joins (two texts) and copies (a
place's texts joined by line breaks) share it. A separator next to an empty text
has no style. `slice` takes keyword-only `start` and `end` as a Python slice
does, and `strip` takes `leading` and `trailing`. Where runs overlap, the later
one gives the style. `runs_from_pieces` drops a color that is not `#rrggbb`,
which matches keeping no color where the value was invalid. `quote_runs` puts
each character, with the combining marks after it, in NFC form on its own, so a
quote and its source differing only in composed and decomposed accents still
align. Sequences that NFC joins across characters (decomposed Hangul jamo) do
not align and get no runs. The project's editable install links each source file
when it is installed, so a new module is not importable from `.venv` until any
`uv run` rebuilds it. The sandbox cannot reach PyPI for that rebuild, so these
checks put `src` on `PYTHONPATH`.

---

### DEV-006 — Page answers and page files keep styles and fills

`Status`: `DONE` `Depends On`: `DEV-005` `Acceptance`: `AC-033`, `AC-002`,
`AC-003`, `AC-004`, `AC-005`, `AC-007`

**Goal**

The page model gives styles as pieces and fills for cells and boxes, and the
page file stores them as runs and fills.

**Affected Area**

`extracting/schemas.py` (answer classes with pieces, separate answer table, cell
and field classes; page-file classes with runs and fills),
`extracting/prompts.py` (page and verifier rules), `extracting/validators.py`
(`content` and `containers` checks), `extracting/extraction.py` (`_item`,
`_page_items`, dropping invalid styles on a kept failing answer), and any reader
of `Table`, `TableCell` or `FieldContent` that the split touches (`verifying/`,
`assembling/`, `report/html.py`).

**Expected Outcome**

A page answer whose table cell has a pink fill and a bold line gives a page file
with that cell's `fill` and a bold run over the line; a literal asterisk stays
in the text; pieces that do not join to their text fail `content`. Text hints
and page-break checks give the same results with and without styles. The HTML
report still renders. Run: a scratch script that feeds a canned answer through
page extraction on a fixture PDF with a PydanticAI test model and prints the
page file's runs and fills; no spending.

**Self-Check**

Full test suite (tests that build answers by hand fail until Tester updates
them), `ruff`, `ty`, `just lint` for the reference pages, the scratch run, and a
report built from its output.

Evidence (2026-12-16, working directory the repository root, on `ac2d96d` and
the DEV-005 commit, plus this step's changes; `src` on `PYTHONPATH` since the
sandbox cannot rebuild the editable install).

- Changes: `extracting/schemas.py` gains `AnswerField`, `AnswerTable` and
  `AnswerTableCell` for the answer (pieces), `styles` on `AnswerItem`,
  `AnswerEntry`, `AnswerFigure` and `AnswerTableCell`, `fill` on
  `AnswerTableCell` and `AnswerContainer`, `prompt_styles`, `value_styles` and
  `option_styles` on `AnswerField`; `FieldContent`, `Table` and `TableCell` are
  now the page file's only, with runs and fills, and `Item`, `Entry`, `Figure`
  and `Container` gain `styles` or `fill`. `extracting/prompts.py` adds the
  `Styles.` paragraph to the rules both models get and style and fill problems
  to the verifier's review list (under text, tables and containers).
  `extracting/validators.py`: `content` fails on pieces that do not join, pieces
  for a null text, an `option_styles` without one entry per option, a color or
  cell fill not `#rrggbb`; `containers` fails on a box fill not `#rrggbb`; all
  strict. `extracting/extraction.py` turns pieces into runs (`_runs`, `_field`,
  `_table`, `_fill`), keeping no runs for a text whose pieces do not join and
  dropping a color or fill not `#rrggbb`. No reader in `verifying/`,
  `assembling/`, `proposing/`, `projecting/` or `report/` needed a change, since
  they read the page file's classes, which keep their names.
- Scratch run (`styled_pages.py`, the stand-in with the fixture's page answers
  given the new fields, `openai:gpt-6.2-astra`, no spending): page 1's heading
  pieces `1040A` (bold, `#C00000`) give the run `(0, 5)` with `#c00000`; a text
  starting with a printed asterisk and a space keeps the asterisk and gets one
  italic run over it all; field `f1`'s prompt gets a bold run over `1.`; a
  container fill `#D9EAD3` is stored `#d9ead3`; page 2's header cell gets fill
  `#f4b6c2` and a bold run over `(a) NAME.`, the next cell `#fff2cc`; `content`
  and `containers` pass. With `check_retries` 0 and a failing answer kept:
  pieces that join to `1040AU.S. Individual` give no runs and a `content`
  failure quoting both texts; a color `red` gives a failure and no color; a cell
  fill `yellow` and a container fill `green` give failures and `None`; one
  `option_styles` entry for no options fails; a valid run on another item is
  kept.
- The same styled pages through a whole run with the fixture's break, assembly
  and schema answers: status `completed`, `report.html` written and showing the
  cell and heading text, 31 units in `document.json`.
- `scripts/generate_reference_docs.py`, run in a scratch copy: writes 21 pages;
  `page-json.md` lists the runs, fills and the answer's pieces under
  `verification.verdict.corrected`.
- Request sizes before the survey, measured on the stand-in with the fixture's
  five-label profile (instructions, text and answer format, Anthropic, no
  spelling guide): extractor 18,535 characters before and 22,699 after, verifier
  (without the extraction it reviews) 22,306 before and 26,616 after.
  `_EXTRACTOR_ALLOWANCE_CHARS` goes from 20,000 to 24,000 and
  `_VERIFIER_ALLOWANCE_CHARS` from 24,000 to 28,000, rounded up the same way.
- `pytest` (whole suite): 230 passed, 355 failed. Every new failure is a
  `PageAnswer`, `AnswerItem` or `Item` built without the new fields: the fixture
  page answers the stand-in serves, and answers and page files built by hand in
  tests. In a scratch copy of `tests/` whose stand-in fills the new answer
  fields with null: 484 passed, 101 failed, each failure a hand-built
  `AnswerItem`, `Item` or page-file dict, or one of the known failures
  (`test_rendering.py`'s page image test, translation's model setting, the
  page-break step's instructions, projection's settings).
  `test_package_loads_from_installed_tree_not_src` fails only because the checks
  put `src` on `PYTHONPATH`.
- Doctests in `src`: 112 passed, 1 skipped. `ruff check`, `ruff format --check`,
  `ty check src`: passed. `interrogate src`: 100%.

---

### DEV-007 — Style and fill hints on born-digital pages

`Status`: `DONE` `Depends On`: `DEV-006` `Acceptance`: `AC-006`

**Goal**

Code compares the answer's styles and fills with the text layer's span styles
and the page's drawn fills, and lists each difference as a hint.

**Affected Area**

`extracting/text_layer.py` or a sibling module (span styles with
`TEXT_COLLECT_STYLES`, drawn fills, run on `PdfWorker`),
`extracting/validators.py` (`compare_with_hints`), `review.py`
(`ExtractionHintName`).

**Expected Outcome**

On a born-digital page whose answer leaves a bold stretch plain or misses a
fill, the page file's `hints` hold the difference and the review list shows it;
no retry message mentions it, and pages not `compared` get no such hints. Run:
the scratch script from DEV-006 on a fixture page with bold text and drawn
fills, printing the measured spans and fills and the hints; no spending.

**Self-Check**

Full test suite, `ruff`, `ty`, `just lint`, the scratch run, and the measured
spans and fills on the fixture PDFs to set the color margin.

Evidence (2026-12-16, working directory the repository root, on `aabe7db`, plus
this step's changes; `src` on `PYTHONPATH` since the sandbox cannot rebuild the
editable install).

- Changes: `extracting/text_layer.py` reads a page's lines a second time with
  `TEXT_FLAGS | TEXT_COLLECT_STYLES` as `rawdict` (`TEXT_FLAGS` and
  `PROBE_VERSION` unchanged) into `StyledLine`s (box, runs, text), and its
  drawings into `DrawnFill`s (box, color); `PageText` gains `fills` and
  `styled_lines`, both empty unless `text_quality` is `good`. Bold and italic
  come from the span's font flags; color is the span's color when it is not
  alike the page's main text color; underline and strikethrough need PyMuPDF's
  mark and a thin drawn line in the band below the baseline (underline -0.1 to
  0.4 font sizes, strikethrough -0.6 to -0.1) whose ends lie within 2 points of
  the ends of the characters it runs along. Fills leave out shapes 2.5 points
  thick or less, white, and any color of a shape covering 90% of the page.
  `read_lines` and the image boxes now share `_grid_box`, and lines join through
  `_visual_lines`, with the same results. `extracting/validators.py` adds
  `check_styles_differ` and `check_fills_differ` to `HINTS` after
  `images_dropped`; `review.py` adds `styles_differ` and `fills_differ` to
  `ExtractionHintName`. Retry messages come from `run_checks` only, so neither
  hint reaches one; both reach the verifier's prompt and the page file through
  `compare_with_hints`.
- Measured on the fixture PDFs (`measure_styles.py`, `measure_hints.py`):
  PyMuPDF's underline mark alone hits 56 spans in CAPS, 77 in Form 1040 (1950),
  34 in Form W-9 and 63 in the W-9 instructions, and its strikethrough mark 13
  in Form 1040, nearly all table rules, box edges and dashed leaders. With the
  drawn-line rule: CAPS 0 underline runs, Form 1040 4 (dashed leaders over a
  rule, which comparison form drops), Form W-9 5 on two lines that fill their
  column over a rule, the W-9 instructions 31, all on the blue links; no
  strikethrough. Text colors other than the main one: `#a7a9ac`, `#939598`,
  `#ffffff` (CAPS), `#0056a2`, `#000000` on `#231f20` pages (7 characters),
  `#034e7d`. Fills: `#e6e7e8`, `#a7a9ac`, `#d1d3d4` (CAPS), `#dfdfdf` (Form
  1040), `#000000`, `#231f20` (W-9 forms), `#034e7d` (Pub 1), `#f2f2f2` (BLS
  slides). `_COLOR_MARGIN` stays 32: `#999999` read for `#a7a9ac` is alike, and
  the 7 near-black characters are the only colors the margin splits.
- Scratch run (`style_hints.py`, hand-built answers from each page's own stored
  lines, no model calls): CAPS page 4 with pieces copying the measured runs, the
  grade column's cells at `#d1d3d4` and the header box at `#e6e7e8`: no
  difference. With no pieces and no fills: 19 `styles_differ` (the gray header
  `#a7a9ac`, the white footer, each bold heading and "because"), and
  `fills_differ` for the table's four cells and the header box. With the header
  text at `#999999` and the cells at `#ff0000`: only the cells' fill difference.
  W-9 instructions page 3 with no pieces: 32 `styles_differ`, the links as
  "italic and underlined in the text layer but not in the answer and #0056a2 in
  the text layer but the main text color in the answer". The 1965 scan: no
  styled lines, no fills, both hints empty (`no_text_layer`). Each difference
  becomes a review issue with the item's ID and step `extraction`. Each new hint
  takes about as long as `text_outside_box` on the same page (143 and 79 ms
  against 115 ms on CAPS page 4 with 118 items).
- `scripts/generate_reference_docs.py`, run in a scratch copy: writes 21 pages;
  `extraction-checks.md` lists both hints with their docstrings.
- `pytest` (whole suite): 220 passed, 341 failed, 28 errors. In the scratch copy
  of `tests/` from DEV-006 (stand-in filling the new answer fields with null)
  with `fills=(), styled_lines=()` added to every `PageText(...)`: 101 failed,
  the same count as after DEV-006, none naming either hint; without that
  change, 115.
- Doctests in `src`: 122 passed, 1 skipped. `ruff check`, `ruff format --check`,
  `ty check examples scripts src`: passed. `interrogate src`: 100%.
  `markdownlint-cli2` on the changed Markdown: passed.

---

### DEV-008 — `document.json` carries runs and fills through copies and joins

`Status`: `DONE` `Depends On`: `DEV-006` `Acceptance`: `AC-008`, `AC-009`

**Goal**

Every `Text` holding printed text keeps its sources' runs on the same
characters, and cells and boxes keep their fills.

**Affected Area**

`assembling/schemas.py` (`Text.styles`, `UnitCell.fill`,
`DocumentContainer.fill`), `assembling/chains.py` (copying, `_join`,
`_joined_text`, cell joins and `continuing_cells` on styled strings).

**Expected Outcome**

A text joined across a page break keeps each run on its characters after a
stripped space, an added separator or a removed hyphen, and a joined cell or box
keeps its first piece's fill. Run: a scratch script that builds a chain of two
styled page files and prints the joined `Text` and its runs; no spending.

**Self-Check**

Full test suite, `ruff`, `ty`, `just lint`, the scratch run, and the HTML report
on its output.

Evidence (2026-12-16, working directory the repository root, on `d0eb14b`, plus
this step's changes; `src` on `PYTHONPATH` since the sandbox cannot rebuild the
editable install).

- Changes: `assembling/schemas.py` adds `Text.styles` (runs, empty when
  unstyled), `UnitCell.fill` (its first source cell's fill, `None` when the
  first source is not a table cell) and `DocumentContainer.fill` (its first page
  container's fill). `assembling/chains.py`: `_text` and `_optional_text` take
  the runs; items, list entries, table cells, field prompts, values and options,
  and the text inside a figure copy theirs, and a figure's description gets
  none. `ChainContext.text` returns a `StyledText`, and `_join`,
  `_without_blank_lines` and `_joined_text` work on it with `StyledText.strip`,
  `slice` and `join`, so chain slots, cell joins and `continuing_cells` all keep
  runs. `ChainContext.fill` gives a cell reference's fill for an answer's cells;
  copied rows keep fills through `_table`; `merge_containers` copies the first
  page container's fill. `translating/translation.py` gives `_target_text` (a
  translation made a text for its plain version) no runs until translations
  carry styles.
- Scratch run (`styled_joins.py`, the stand-in on blank pages with page answers
  that carry pieces and fills, a verdict and a chain answer per case, no
  spending), each run `completed` with `report.html` written and no issues.
  `The note says urgent car-` with two trailing spaces (bold from `urgent`,
  spaces included) and `ries on, in red.` after two leading spaces (spaces and
  `ries` bold, `red` `#FF0000`) dehyphenate into
  `The note says urgent carries on, in red.` with bold `(14, 28)` over
  `urgent carries` and `#ff0000` at `(36, 39)`; the box across the break,
  `#D9EAD3` then `#FFF2CC`, is one container with fill `#d9ead3`. A list entry
  `Bring the` plus a trailing space (bold `the` and the space) carried on with
  `space` into `form signed` after a leading space gives bold `(6, 14)` over
  `the form` when `form` is bold, and `(6, 9)` over `the` alone when it is not.
  Code `for item in items:` (italic, with its line break) joined by `newline` to
  a later piece starting with two blank lines, then `total += item` indented
  eight spaces (bold `total`), gives the two lines with the indentation kept,
  italic `(0, 18)` and bold `(27, 32)`. A week label `Week 1` (bold, `#F4B6C2`)
  going on past the break into `(cont.)` (bold, `#FFF2CC`) with `space` is one
  cell `Week 1 (cont.)`, bold `(0, 14)`, fill `#f4b6c2`; the copied header row
  keeps `#d9ead3` and its bold `Week`, and an italic `Number` in a copied row
  keeps `(0, 6)`. A field copied whole keeps its prompt's bold `1.`, its value's
  `#0000ff` and its first option's bold, and a figure's underlined `Income`
  keeps `(0, 6)` while its description has none.
- `scripts/generate_reference_docs.py`, run in a scratch copy: writes 21 pages;
  `document-json.md` lists `styles`, `UnitCell.fill` and
  `DocumentContainer.fill`.
- `pytest` (whole suite): 220 passed, 341 failed, 28 errors, the same as after
  DEV-007. In the DEV-007 scratch copy of `tests/`: 484 passed, 101 failed, the
  same tests as after DEV-007. No test builds a `Text`, `UnitCell` or
  `DocumentContainer` by hand.
- Doctests in `src`: 122 passed, 1 skipped. `ruff check`, `ruff format --check`,
  `ty check examples scripts src`: passed. `interrogate src`: 100%.
  `markdownlint-cli2` on the changed Markdown: passed.

---

### DEV-009 — Plain versions keep styles

`Status`: `DONE` `Depends On`: `DEV-008` `Acceptance`: `AC-010`, `AC-012`

**Goal**

Plain-version requests show each text's styled stretches, answers give
`plain_styles` as pieces, and a style change makes the plain version again.

**Affected Area**

`assembling/prompts.py` (`plain_request`), `assembling/schemas.py` (the answer
and `Text.plain_styles`), `assembling/validators.py` (`plain_versions` join
check), `assembling/assembly.py` (`_plain_key` hashes runs).

**Expected Outcome**

A request line shows stretches, a stored plain version has runs inside its text,
and two texts with the same characters and different runs get different keys.
Run: a scratch script that prints a plain-version request and the stored `Text`
from a canned answer; no spending.

**Self-Check**

Full test suite, `ruff`, `ty`, `just lint`, the scratch run.

Evidence (2026-12-16, working directory the repository root, on `6fe24c7`, plus
this step's changes; `src` on `PYTHONPATH` since the sandbox cannot rebuild the
editable install).

- Changes: `assembling/schemas.py` adds `PlainText.plain_styles` (pieces or
  null), `PlainSent.styles` (the runs sent) and `Text.plain_styles` (runs).
  `assembling/prompts.py`: `plain_batches` copies each text's runs into its
  `PlainSent`, `_plain_line` adds `styles` (from `stretches`) to the line of a
  text that has runs, and `simplifier_instructions` describes the stretches and
  asks for `plain_styles`. `assembling/validators.py`: `check_plain_versions`
  fails pieces given for a null plain version and pieces that do not join to the
  plain version. `assembling/assembly.py`: `_plain_key` adds the runs;
  `_plain_index` keeps each answer's runs through `_plain_runs` (none when the
  pieces do not join); `_plain_unit` gives a text the answer's runs, or its own
  runs when the answer is null; with `plain_text` off, `_held_plain` finds a
  held plain version and its runs by text, runs and language (`_held_key`).
  `_PLAIN_PAGE_CHARS` goes from 2,000 to 6,000. `chains._text` and
  `translation._target_text` give `plain_styles=[]`.
- Scratch run (`styled_plain.py`, no spending). A batch of three texts prints
  `{"id": "t1", ..., "styles": [{"text": "two", "bold": true}]}`, a `t2` line
  with `{"text": "page 4", "underline": true, "color": "#0056a2"}`, and an
  unstyled `t3` with no `styles` key. `_plain_key` differs between the same
  characters unstyled, bold and italic, and matches for the same runs. The check
  on a hand-built answer fails `t2` (pieces with a null plain version) and `t3`
  (pieces that do not join) and passes `t1`. On the stand-in (blank page, three
  styled text items, one canned answer, `completed`, one simplifier request, the
  answer file recording each text's runs): `Take two tablets daily.¹` with bold
  `two` gets the plain version `Take two tablets daily.` with bold `(5, 8)`; a
  null answer for `See page 4 for doses.` keeps its own underlined `#0056a2`
  `(4, 10)`; `Do not exceed four.` keeps bold `(0, 6)` over `Do not`. With
  `check_retries` 0 and `t1`'s pieces not joining, `t1` keeps its plain version
  with no runs and a `plain_versions` issue names it. A second run with
  `plain_text` off on the same folder writes no plain record (one after the
  first run), asks nothing, and keeps each plain version with its runs.
- Request sizes: the plain request's instructions and answer format go from
  1,368 to 3,381 characters (`plain_request_sizes` reads them from the prompts).
  Stretches, measured from the fixture PDFs' text layers with bold, italic and
  non-main colors merged per line (`measure_plain_stretches.py`), add a median
  of 548 (BLS slides), 572 (CAPS), 3,200 (Form 1040, 1950), 1,588 (Form W-9),
  1,561 and 770 (Pub 1 Arabic and Chinese) and 1,249 (W-9 instructions)
  characters a page, at most 4,998, and none on the gazette page.
  `_PLAIN_PAGE_CHARS` adds the largest median to the 2,000 before, rounded up to
  6,000.
- `scripts/generate_reference_docs.py`, run in a scratch copy: writes 21 pages;
  `document-json.md` lists `plain_styles`, and `assembly-checks.md` gives the
  join rule under `plain_versions`.
- `pytest` (whole suite, `-n auto`): 220 passed, 341 failed, 28 errors, the same
  as after DEV-008. In a scratch copy of `tests/` from DEV-007 whose stand-in
  also gives `plain_styles` null in its plain replies: 484 passed, 101 failed,
  the same tests as after DEV-008. Without that stand-in change, 313 fail, every
  new failure a run whose plain answer lacks `plain_styles`.
- Doctests in `src`: 122 passed, 1 skipped. `ruff check`, `ruff format --check`,
  `ty check examples scripts src`: passed. `interrogate src`: 100%.
  `markdownlint-cli2` on the changed Markdown: passed.

---

### DEV-010 — Translations keep styles

`Status`: `DONE` `Depends On`: `DEV-009` `Acceptance`: `AC-011`, `AC-012`

**Goal**

Translation requests show stretches, answers give `translation_styles` and the
translation's plain version gives its own, and a text already in the target
language is copied with its runs.

**Affected Area**

`translating/schemas.py`, `translating/prompts.py`, `translating/translation.py`
(copying, `_key` hashes runs), `translating/validators.py`,
`assembling/schemas.py` (`Text.translation_styles`,
`Text.translation_plain_styles`).

**Expected Outcome**

A translated `Text` holds runs inside its translation and its translation's
plain version, and an in-language text keeps its runs. Run: a scratch script
that prints a translation request and the stored `Text` from canned answers; no
spending.

**Self-Check**

Full test suite, `ruff`, `ty`, `just lint`, the scratch run.

Evidence (2026-12-16, working directory the repository root, on `4963625`, plus
this step's changes; `src` on `PYTHONPATH` since the sandbox cannot rebuild the
editable install).

- Changes: `translating/schemas.py` adds `TranslatedText.translation_styles`
  (pieces or null). `assembling/schemas.py` adds `Text.translation_styles` and
  `Text.translation_plain_styles` (runs, empty when none).
  `assembling/prompts.py` makes the line writer public as `text_line`, and
  `translation_request` uses it, so translation request lines show stretches as
  plain-version lines do. `translator_instructions` describes the stretches and
  asks for `translation_styles`. `translating/validators.py`:
  `check_translations` fails pieces that do not join to the translation.
  `translating/translation.py`: `_key` adds the runs; `_translation_index` and
  `_plain_index` keep each answer's runs; `_translation` gives a copied text its
  own runs and a translated one the answer's; a translation's plain version is
  asked for with the translation's runs (`_target_text`) and stored with its
  own; with `plain_text` off, `_held_plain` finds a held plain version and its
  runs by translation and runs (`_held_key`). `_PAGE_CHARS` goes from 2,000 to
  6,000. `styles.runs_from_pieces` takes the text and gives no runs when the
  pieces do not join to it, replacing extraction's `_runs` and assembly's
  `_plain_runs`. `assembly._hold_translations` keeps a held translation only for
  the same text, runs and language, with its runs.
- Scratch run (`styled_translation.py`, no spending). A batch of three texts
  prints `{"id": "t1", ..., "styles": [{"text": "two", "bold": true}]}`, a `t2`
  line with `{"text": "page 4", "underline": true, "color": "#0056a2"}`, and an
  unstyled `t3` with no `styles` key. `_key` differs between the same characters
  unstyled, bold and italic, and matches for the same runs. The check on a
  hand-built answer fails `t3` (pieces that do not join) and passes `t1` and an
  empty list for `t2`. On the stand-in (blank page, two English and one French
  styled text item, `translate_to` `fr`, one canned answer, `completed`, one
  translator request, the answer file recording each text's runs):
  `Prendre deux comprimés par jour.¹` keeps bold `deux`;
  `Voir la page 4 pour les doses.` keeps underlined `#0056a2` `page 4`; the
  French `Ne pas dépasser quatre.` is copied with bold `Ne pas`. With
  `check_retries` 0 and `t1`'s pieces not joining, `t1` keeps its translation
  with no runs and a `translations` issue names it. With `plain_text` on (two
  simplifier requests, assembly's then translation's), all three translations go
  to the plain request with their runs; `Prendre deux comprimés chaque jour.`
  keeps bold `deux`, and a null answer keeps each translation and its runs as
  its plain version. A second run with `plain_text` off on the same folder asks
  nothing, finds three held plain versions, and keeps each with its runs.
- Request sizes: the translation request's instructions and answer format go
  from 1,316 to 3,268 characters (`translation_request_sizes_before_document`
  reads them from the prompts). The stretches a page adds are the ones measured
  for DEV-009, so `_PAGE_CHARS` goes to 6,000 as `_PLAIN_PAGE_CHARS` did.
- `scripts/generate_reference_docs.py`, run in a scratch copy: writes 21 pages;
  `document-json.md` lists `translation_styles` and `translation_plain_styles`,
  and `translation-checks.md` gives the join rule under `translations`.
- `pytest` (whole suite, `-n auto`): 220 passed, 341 failed, 28 errors, the same
  as after DEV-009. In a scratch copy of `tests/` from DEV-009 whose stand-in
  also gives `translation_styles` null in its translation replies: 483 passed,
  102 failed, the same tests as after DEV-009 plus
  `test_a_translation_verifier_correction_that_passes_the_check_is_used`, whose
  hand-built verifier correction lacks `translation_styles`. Without that
  stand-in change, 127 fail, every new failure a run whose translation answer
  lacks `translation_styles`.
- Doctests in `src`: 122 passed, 1 skipped. `ruff check`, `ruff format --check`,
  `ty check examples scripts src`: passed. `interrogate src`: 100%.
  `markdownlint-cli2` on the changed Markdown: passed.

---

### DEV-011 — The domain schema's evidence pack shows styles and fills

`Status`: `DONE` `Depends On`: `DEV-008` `Acceptance`: `AC-013`, `AC-017`

**Goal**

The pack's unit lines show stretches and cell fills, box lines show fills, and
the instructions let a field hold what a style or fill means.

**Affected Area**

`assembling/prompts.py` (`unit_line` option, outline text unchanged),
`proposing/prompts.py` (`evidence_pack`, instructions).

**Expected Outcome**

The evidence pack for a styled `document.json` shows stretches and fills, the
outline request's lines are as before, and `check_enums` gives the same result
with and without styles. Run: a scratch script that prints the evidence pack for
a styled `document.json`; no spending.

**Self-Check**

Full test suite, `ruff`, `ty`, the scratch run.

Evidence (2026-12-16, working directory the repository root, on `d9e0f29`, plus
this step's changes; `src` on `PYTHONPATH` since the sandbox cannot rebuild the
editable install).

- Changes: `assembling/prompts.py`: `unit_line` takes a required keyword
  `styles`. With it on, `_content`, `_cell` and `_field_content` add the
  stretches of each printed text that has runs (`styles` for a unit's text, an
  entry's text, a cell's text and a figure's printed text; `prompt_styles`,
  `value_styles` and `option_styles`, one entry per option and null for an
  option with none, for a form field) and a cell's `fill`, through `_stretches`.
  The outline's text form passes `styles=False`. `proposing/prompts.py`:
  `evidence_pack` passes `styles=True`, `_box_line` adds a box's `fill`,
  `_PACK_FIELDS` describes the stretches and fills, and `proposer_instructions`
  adds a "Styles and fills" paragraph: styles and fills are printed, a field may
  hold a meaning the text does not state (a boolean, a `#rrggbb` string, or a
  value the document prints for it), its description names the style or fill,
  and an enum lists only printed text. `costs/budget.py`:
  `TYPICAL_PACK_CHARS_PER_PAGE` goes from 1,200 to 5,000.
- Scratch run (`styled_pack.py`, no spending). A stand-in run (one page, a box
  filled `#FFF2CC` holding a text with bold red `Urgent:`, a list with an
  underlined word, a table whose header and level cells are filled, and a choice
  field with a bold word in its prompt and an italic option, `plain_text` off,
  `completed`) gives a pack whose box line ends `"fill": "#fff2cc"`, whose text
  line has `"styles": [{"text": "Urgent:", "bold": true, "color": "#c00000"}]`,
  whose second entry has `[{"text": "form", "underline": true}]`, whose cells
  carry `fill` (`#d9d9d9`, `#ff0000`, `#00b050`) and the header's bold stretch,
  and whose field line has `prompt_styles` and
  `"option_styles": [null, [{"text": "Yes", "italic": true}]]`. Unstyled texts
  and unfilled cells add no key. The unit lines with `styles=False` equal the
  pack's lines for the same document with every style and fill removed, and
  match byte for byte what `unit_line` gave at `4963625`
  (`outline_lines_head.py`, run on that commit's `src`). The pack's printed
  texts are the same with and without styles, and `check_enums` on a schema with
  the enum `High`, `Low`, `Urgent`, `Red`, `#FF0000` gives the same two failures
  (`Red`, `#FF0000`) both ways. The pack's SHA-256 differs, so a style change
  proposes the schema again. The pack grows from 1,406 to 1,775 characters.
- Pack size: the stretches a page adds are the ones measured for DEV-009 (a
  median of 548 to 3,200 characters a page across the fixture PDFs); fills add a
  few characters a cell or box. `TYPICAL_PACK_CHARS_PER_PAGE` adds the largest
  median to the 1,200 before, rounded up to 5,000.
- `scripts/generate_reference_docs.py`, run in a scratch copy: writes 21 pages;
  `cost-jsonl.md` gives `TYPICAL_PACK_CHARS_PER_PAGE` as `5000`.
- `pytest` (whole suite, `-n auto`): 220 passed, 341 failed, 28 errors, the same
  as after DEV-010. In the scratch copy of `tests/` from DEV-010: 483 passed,
  102 failed, the same tests. No test calls `unit_line`, `_box_line` or the pack
  constant.
- Doctests in `src`: 122 passed, 1 skipped. `ruff check`, `ruff format --check`,
  `ty check examples scripts src`: passed. `interrogate src`: 100%.
  `markdownlint-cli2` on the changed Markdown: passed.

---

### DEV-012 — Projection's windows show styles and fills

`Status`: `DONE` `Depends On`: `DEV-008` `Acceptance`: `AC-014`, `AC-017`

**Goal**

Each window shows its texts' stretches, each cell's fill and each unit's box
fill, and the instructions let the projector fill a field with what a style or
fill means.

**Affected Area**

`projecting/prompts.py` (`_unit_line`, `_content`, `_cell`, instructions).

**Expected Outcome**

A window's text shows stretches and fills, and the verbatim checks give the same
result with and without styles. Run: a scratch script that prints one window for
a styled `document.json`; no spending.

**Self-Check**

Full test suite, `ruff`, `ty`, the scratch run.

Evidence (2026-12-16, working directory the repository root, on `329b8fd`, plus
this step's changes; `src` on `PYTHONPATH` since the sandbox cannot rebuild the
editable install).

- Changes: `projecting/prompts.py`: `_content`, `_cell` and `_field_content` add
  the stretches of each printed text that has runs, under the evidence pack's
  keys, and a cell's `fill`, through a private `_stretches`. `_unit_line` adds
  `container_fill` after `container` when the unit's box has a fill, from the
  box fills `window_request` now takes as `fills`. `_EVIDENCE` describes the
  stretches, `fill` and `container_fill`; `_FILLING` takes values from the
  printed text "or from the styles and fills printed with it"; a new `_STYLES`
  paragraph ("Styles and fills") follows it in `projector_instructions`, so the
  verifier's instructions hold it too. `projecting/projection.py`: `_box_fills`
  collects each filled box's fill for `plan_projection` and
  `window_request_sizes_before_notes`, and `_WINDOW_TEXT_CHARS_PER_PRINTED_CHAR`
  goes from 4 to 5.
- Scratch run (`styled_window.py` on the `document.json` that `styled_pack.py`
  writes, no model asked). The one window's lines give
  `"container_fill": "#fff2cc"` on every unit in the box, bold red `Urgent:`
  under `styles`, the underlined `form` on the second entry, each cell's `fill`
  beside its `place`, and the field's `prompt_styles` and `option_styles`. For
  the same document with every style and fill removed, the window's text matches
  byte for byte what `window_request` gave at `329b8fd` (`window_head.py`, run
  on that commit's `src`). `run_projection_checks` on an answer that copies a
  cell, quotes `Lowest` from the `Low` cell, gives `urgent` true and a level's
  `color` from its fill gives the same single `verbatim` failure (the quote)
  with and without styles. The window grows from 1,575 to 2,041 characters.
- Window size: stretches add from 0 to 1.6 characters a printed character on the
  fixture PDFs with a text layer, about 0.3 in the middle
  (`measure_window_ratio.py`), so the ratio's middle goes from about 3.8 to 4.1
  and the whole-number constant from 4 to 5. The instructions' added sentences
  are counted from the prompts.
- `scripts/generate_reference_docs.py`, run in a scratch copy: writes 21 pages;
  none names the changed code.
- `pytest` (whole suite, `-n auto`): 220 passed, 341 failed, 28 errors, the same
  as after DEV-011. In the scratch copy of `tests/` from DEV-010: 483 passed,
  102 failed, the same tests. No test calls `window_request` or `_unit_line`.
- Doctests in `src`: 122 passed, 1 skipped. `ruff check`, `ruff format --check`,
  `ty check examples scripts src`: passed. `interrogate src`: 100%.
  `markdownlint-cli2` on the changed Markdown: passed.

---

### DEV-013 — `domain.json` strings carry runs and fills

`Status`: `DONE` `Depends On`: `DEV-010`, `DEV-012` `Acceptance`: `AC-015`,
`AC-016`

**Goal**

Each copied or quoted string carries the runs inside it and the fill of its
innermost cell or box, and a whole-text copy carries its plain and translation
runs.

**Affected Area**

`projecting/schemas.py` (`DomainString` fields), `projecting/merging.py`
(`_resolve`, `_string_record`), `projecting/places.py` if places need styled
texts for alignment.

**Expected Outcome**

A copy's runs match its place's runs once shifted, a quote's runs follow the
aligned characters, a quote that does not align has none, and `fill` names the
innermost holder's fill. Run: a scratch script that merges canned window answers
for a styled `document.json` and prints the strings; no spending.

**Self-Check**

Full test suite, `ruff`, `ty`, `just lint`, the scratch run, and the HTML report
on its output.

Evidence (2026-12-16, working directory the repository root, on `66c3c0c`, plus
this step's changes; `src` on `PYTHONPATH` since the sandbox cannot rebuild the
editable install).

- Changes: `projecting/schemas.py`: `DomainString` gains `fill`, `plain_styles`,
  `styles`, `translation_plain_styles` and `translation_styles`.
  `projecting/places.py`: `Place` gains `holders`, the cell it is, when it is
  one, then the boxes holding its unit, innermost first, each with its fill
  (`_box_holders`, passed through `_unit_places` and `_table_places`).
  `projecting/merging.py`: `_String` gains `runs`. `_resolve` gives a copy the
  runs of its place's texts joined by line breaks (`StyledText.join`), and a
  quote the runs `quote_runs` finds in its places' printed lines
  (`_printed_lines`, in reading order, each line's runs after its list marker).
  `_string_record` writes the runs, the fill of the innermost common holder
  (`_holder_fill`), and a whole text's plain and translation runs. The module
  docstrings of `merging.py`, `places.py` and `schemas.py` describe the rules.
- Scratch merge (`styled_strings.py` on the `document.json` that
  `styled_pack.py` writes, its first text given a plain version and translation
  with bold red runs and its field taken out of the box, no model asked):
  `/notice`, a copy of that text, is whole with fill `#fff2cc`, bold red
  `Urgent:`, and the plain, translation and translation-plain runs; the quote
  `Urgent: take` gets bold red `Urgent:` and a plain space; the quote `the form`
  gets the underlined `form` at `(4, 8)`; the quote `- Bring a pen` and
  `- Bring the form` on two lines, across two entries, gets `form` at
  `(26, 30)`; the quote `High Act now` across two cells of one row has fill
  `#fff2cc` (the box, not either cell); the copy of the three-text field outside
  any box joins `doctor` (bold) and `Yes` (italic) at `(12, 18)` and `(23, 26)`
  with fill `None`; the copy of the `High` cell has fill `#ff0000`; and
  `Lowest`, a quote that fails the check, has no runs and the `Low` cell's fill
  `#00b050`. `_holder_fill` on places with nested boxes gives the outer box's
  fill for units in the inner and outer box, `None` for a unit in an unfilled
  inner box, a cell's own fill, `None` for a place in no box, and `None` with no
  places.
- Whole stand-in run (`styled_domain.py`, the page from `styled_pack.py`, a
  canned proposal and window answer, `plain_text` off): `completed` with
  projection last; `domain.json`'s strings carry the same runs and fills; its
  only issue is `section_uncited`; `report.html` is written (22,948 characters),
  shows the verbatim strings count and the text as plain text.
- `scripts/generate_reference_docs.py`, run in a scratch copy: writes 21 pages;
  `domain-json.md` lists the five new string fields.
- `pytest` (whole suite, `-n auto`): 220 passed, 341 failed, 28 errors, the same
  as after DEV-012. In the scratch copy of `tests/` from DEV-010: 483 passed,
  102 failed, the same tests. No test builds a `Place` or a `DomainString`.
- Doctests in `src`: 122 passed, 1 skipped. `ruff check`, `ruff format --check`,
  `ty check examples scripts src`: passed. `interrogate src`: 100%.
  `markdownlint-cli2` on the changed Markdown: passed.

---

### DEV-014 — The styles setting, and page extraction with it off

`Status`: `DONE` `Depends On`: `DEV-007` `Acceptance`: `AC-039`, `AC-035`,
`AC-036`, `AC-037`

**Goal**

A top-level setting, off by default, chooses whether page extraction asks for,
measures and stores styles and fills. It is set in the config file, as a keyword
of the Python functions, or with a CLI flag, and a page file records it.

**Affected Area**

- `config/schemas.py`: `Config.styles: bool = False`, beside `plain_text` and
  `verify`. `cli.py`: the `--styles` flag with short form `-st`, built like
  `--verify`, and its docstring entry. `api.py` passes `**settings` to `Config`
  already, so only the docstrings that name example settings may change.
  `examples/config.yaml` and `examples/config.json` gain `styles: false`.
- `extracting/schemas.py`: `PageContext.styles` (so `PageInputs` and the page
  fingerprint record it), and the off-mode subclasses of `AnswerContainer`,
  `AnswerEntry`, `AnswerField`, `AnswerFigure`, `AnswerTable`,
  `AnswerTableCell`, `AnswerItem`, `PageAnswer` and `VerifierVerdict`. Each
  re-declares its style and fill fields as hidden (left out of the JSON schema
  and of its own dumps, null, and a value a model sends anyway is dropped) and
  each field holding an answer class with that class's off-mode subclass.
- `extracting/extraction.py`: `_page_context` sets `styles` from `Config`.
- `extracting/prompts.py`: the `Styles.` paragraph and the verifier's style and
  fill review items only with the setting on; the verifier's copy of the answer
  is the answer's own dump, so an off-mode answer shows no style key.
- `extracting/agents.py`, `extracting/llm.py`: the extractor and verifier use
  the styled or off-mode classes by `context.styles`.
- `extracting/text_layer.py`: with the setting off, `read_page_text` makes no
  `TEXT_COLLECT_STYLES` read and no `get_drawings` call, and `fills` and
  `styled_lines` are empty.
- `extracting/validators.py`: `check_styles_differ` and `check_fills_differ`
  run, and appear in `compare_with_hints` and the page file's `hints`, only with
  the setting on.
- The `ty` rule on narrower field overrides is silenced on each re-declared
  field, as the codebase does for `Config.schema`.

**Expected Outcome**

`pydelity --help` lists `--styles, -st`; `Config(pdf=...)` gives `styles` false,
and the config file, `pydelity.extract(..., styles=True)` and `-st` each turn it
on. With it off, no page or verifier request body holds a style or fill key or
the style rules, page files hold empty runs and null fills and no
`styles_differ` or `fills_differ` hint, and no style read or drawing read runs.
With it on, page extraction behaves as after DEV-007. A second run with the
other setting extracts every page again. Run: a scratch script that runs page
extraction against the stand-in on
`tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` and a born-digital fixture
PDF, off then on then off, printing each request body's style keys and rule
paragraphs, the page files' runs, fills and hints, and whether each page was
extracted again; no spending.

**Self-Check**

The scratch run above; `pydelity --help`; the answer schemas of both class
families printed and compared (off has no style or fill property, on is as
before); full test suite (existing tests that build page answers without style
fields may pass again under the default), doctests, `ruff`, `ty`, `interrogate`,
`just lint`'s reference pages in a scratch copy.

Evidence (2026-12-16, working directory the repository root, on `f951e98`, plus
this step's changes; `src` on `PYTHONPATH`).

- Changes: `Config.styles` (default false) with its docstring; `--styles`/`-st`
  in `cli.py`; `styles: false` in both example configs. `extracting/schemas.py`:
  `PageContext.styles`, the hidden-field type and the `TextOnly` classes, each
  keeping its styled class's docstring and field descriptions; the hidden
  `option_styles` becomes one null per option, so a page file whose verdict
  holds a text-only correction still loads. `extracting/prompts.py`: `_review`
  and the split rules give the style and fill sentences only with the setting
  on. `extracting/agents.py` and `extraction.py` (`page_context`,
  `request_sizes`) pick the classes by the setting. `text_layer.py`: no style or
  drawing read when off. `validators.py`: `styles_differ` and `fills_differ`
  only when on.
- Schemas: `TextOnlyVerifierVerdict`'s JSON schema has no `styles`, `color`,
  `fill` (only `fillable_name`) or `StylePiece`; apart from those it matches the
  styled schema. An off-mode answer given style values validates, drops them, is
  a `PageAnswer`, and its own dump has no style key; a `PageVerification` dump
  writes them as null and reloads.
- Scratch run (`switch_run.py`, the 1965 scan, its fixture answers with a bold
  red piece, container fills and cell fills added, OpenAI model): off, on, off
  on one folder. Each switch sent 2 extractor requests again, and the
  fingerprints alternate (`8b23ffc2ce58`/`84cd0d5f075b` off,
  `fd48221b897a`/`0ec61803014f` on). Off: page files record `styles` false, hold
  0 runs and 0 fills, and their hints leave out `styles_differ` and
  `fills_differ`; the extractor requests hold no style key and no style rule.
  On: 2 runs, 18 fills, both hints. Every run stopped at plain versions, which
  DEV-015 covers (the stand-in's plain replies have no `plain_styles`).
- `read_page_text` on page 1 of `caps_english_hl_pages_28_35.pdf`: off makes 0
  drawing reads and 0 style reads (0 fills, 0 styled lines, 94 lines); on makes
  1 of each (4 fills, 94 styled lines).
- `pydelity --help` lists `--styles -st`. Doctests in `src`: 122 passed, 1
  skipped. `ruff check`, `ruff format --check`, `ty check src`: passed.
  `interrogate src`: 100%. `scripts/generate_reference_docs.py` in a scratch
  copy: 21 pages written.
- `pytest` (whole suite, `-n auto`): 313 failed, 28 errors; on `f951e98`'s
  `src`, 342 failed, 28 errors. 35 tests that failed there pass now, since the
  setting is off by default. 5 fail now that passed: they build `PageContext`
  without `styles` in `tests/pydelity/extracting/conftest.py`. One more,
  `test_package_loads_from_installed_tree_not_src`, fails only because `src` is
  on `PYTHONPATH`.

---

### DEV-015 — Assembly, plain versions and translation follow the setting

`Status`: `DONE` `Depends On`: `DEV-010`, `DEV-014` `Acceptance`: `AC-035`,
`AC-036`, `AC-037`

**Goal**

With the setting off, no assembly, plain-version, translation or page-break
request carries styles or fills or asks for them, and `document.json` holds
none. Each of their inputs records holds the setting.

**Affected Area**

- `assembling/schemas.py`: `AssemblyInputs.styles`, `PlainInputs.styles`,
  `TranslationInputs.styles`; off-mode subclasses of `PlainText`, `PlainAnswer`
  and `PlainVerifierVerdict`.
- `assembling/prompts.py`: plain-version request lines without stretches and the
  simplifier's instructions without the style sentences when off; the chain
  request's `continuing_cells` and a chain window's `continued` units dumped
  without style and fill fields in both modes.
- `assembling/assembly.py`, `assembling/agents.py`, `assembling/llm.py`: the
  setting into the inputs records and the class choice; a held plain version
  kept with the setting off is written with no runs.
- `translating/schemas.py`: `TranslationBatchInputs.styles`; off-mode subclasses
  of `TranslatedText`, `TranslationAnswer` and `TranslationVerifierVerdict`.
  `translating/prompts.py`, `translating/translation.py`,
  `translating/agents.py`, `translating/llm.py`: request lines and instructions,
  class choice, inputs records, held versions, as for plain versions.
- `verifying/prompts.py`: page-break verification's `field` dump without style
  and fill fields in both modes.

**Expected Outcome**

With the setting off, a run through translation sends no request whose body
holds `styles`, a `*_styles` key or `fill`, or a sentence about styles or fills,
and `document.json` holds empty runs and null fills. With it on, requests and
`document.json` are as after DEV-010, except that chain and page-break requests
no longer show style and fill fields in their dumps. `assembly/record.json`'s
inputs, each plain answer file's inputs and the translation record's inputs hold
`styles`. Run: a scratch script that runs through translation
(`translate_to="fr"`, `plain_text` on) against the stand-in with the setting off
and on, printing any style key or style sentence found in each request body and
the stored runs and fills; no spending.

**Self-Check**

The scratch run above; full test suite, doctests, `ruff`, `ty`, `interrogate`,
`just lint`'s reference pages in a scratch copy.

Evidence (2026-12-16, working directory the repository root, on `f951e98`, plus
DEV-014's and this step's changes; `src` on `PYTHONPATH`).

- Changes: `styles` in `AssemblyInputs`, `PlainInputs`, `TranslationInputs` and
  `TranslationBatchInputs`. `TextOnlyPlainText`, `TextOnlyPlainAnswer`,
  `TextOnlyPlainVerifierVerdict`, `TextOnlyTranslatedText`,
  `TextOnlyTranslationAnswer` and `TextOnlyTranslationVerifierVerdict` at the
  end of their modules. The hidden-field type and `described` moved from
  `extracting/schemas.py` to `styles.py` (now `Hidden` and `described`), so the
  three step modules share them. `styles.py` also gains `without_styles`, which
  strips style and fill keys from a stored model's dump. `PlainBatch.styles`
  carries the setting from `plain_batches` to `text_line`, the simplifier's and
  translator's instructions (the style sentences, including the shared
  `TEXT_STYLES`, only when on), the agents' answer class, and the verifiers'
  verdict class. A saved answer is shown to its verifier as the request's answer
  format. Assembly and translation write held `plain_styles` and translation
  runs only when on. Request-size estimates pick the answer class by setting.
  `join_window`'s `continued` units and page-break verification's `field` are
  dumped through `without_styles` in both modes. The chain request's
  `continuing_cells` dump needed no change: `ContinuingCell` has no style or
  fill field.
- Whole run through translation (`switch_run.py`, the 1965 scan with the
  enriched page answers, `translate_to="fr"`, OpenAI model), off, on, off on one
  folder. Every run finished. Off: the page-break, simplifier and translator
  requests hold no style key and no style word, and `document.json` holds 0 runs
  and 0 fills. On: the simplifier and translator requests carry stretches and
  the style sentences; `document.json` holds 6 runs and 18 fills. The second off
  run reused the first off run's plain and translation answers (same inputs),
  and the on run made its own.
- Each plain and translation answer file's inputs, and `document.json`'s
  `assembly.inputs` and `translation.inputs`, hold `styles`. There is no
  `assembly/record.json`. The assembly inputs live in `document.json`.
- The assembly and translation verifiers, given saved off-mode answers, show no
  style key.
- Full suite, doctests and lint: see DEV-016's evidence, taken after both steps.

**Correction (recovery frame 1, Tester finding F-1)**

Reopened because its outcome is not met: the plain-version and translation keys
must change with the setting (AC-037, and the design's rule that both keys hash
their inputs record). `_plain_key` in `assembling/assembly.py` and `_key` in
`translating/translation.py` merge the inputs record's dump with a dict whose
`"styles"` entry holds the text's runs, which replaces the record's `styles`
setting. A text with no runs gets the same key with the setting on or off, so a
run reuses plain versions and translations made with the other setting. Fix:
keep the inputs record under its own `"inputs"` entry in both keys, so no entry
of the text can replace one of the record's. Every saved plain and translation
answer's key changes, so a rerun on an older output folder asks for them again.
Self-check: Tester's reproducer
`.venv/bin/python -m pytest -q -p no:cacheprovider -p no:randomly tests/pydelity/pipeline/test_runner.py -k turning_styles`
passes with no test change; an in-process check that both keys differ between
the two settings for a text with no runs and for one with runs; the full suite,
doctests, `ruff`, `ty`, `interrogate`.

Correction evidence (2026-12-16, working directory the repository root, on
`9aa7adb`, which holds Tester's test changes, plus this correction's uncommitted
changes to `src/pydelity/assembling/assembly.py` and
`src/pydelity/translating/translation.py`; no test file changed).

- Change: `_plain_key` and `_key` now fingerprint
  `{"inputs": <inputs record without texts>, "language", "schema_version", "styles": <the text's runs>, "text"}`,
  with a comment saying why the record has its own entry. Their docstrings still
  hold.
- Tester's reproducer (the command above): 1 passed, 15 deselected. It failed
  before the change, with no simplifier or translator request on the second run.
- In-process key check (scratch script
  `/private/tmp/claude-501/s/028183417122/scratchpad/key_check.py`, not kept in
  the repository; it builds `PlainInputs` and `TranslationBatchInputs` with
  `model_construct`): for `_plain_key` with a `PlainInputs`, `_key` with a
  `PlainInputs` and `_key` with a `TranslationBatchInputs` (`translate_to`
  `fr`), the key differs between `styles` false and true for a text with no runs
  and for the same characters with a bold run, and with the setting on the two
  texts still get different keys (AC-012). Exit 0. This also covers the other
  direction Tester named: a run with the setting off no longer finds an answer
  made with it on.
- Full suite,
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`:
  614 passed, 71 warnings. The same suite in random order: 614 passed.
- Doctests,
  `.venv/bin/python -m pytest -q -p no:cacheprovider -p no:randomly --doctest-modules src`:
  123 passed, 1 skipped.
- `ruff check examples scripts src tests`: passed.
  `ruff format --check examples scripts src tests`: 155 files formatted.
  `ty check examples scripts src tests`: passed.
  `interrogate examples scripts src tests`: 100%.
- Limitation: the keys of answers saved in older output folders change, so a
  rerun there asks for plain versions and translations again. Nothing reads the
  old keys.

---

### DEV-016 — The domain schema and projection follow the setting

`Status`: `DONE` `Depends On`: `DEV-013`, `DEV-015` `Acceptance`: `AC-035`,
`AC-036`, `AC-037`

**Goal**

With the setting off, the evidence pack and projection's windows show no
stretches or fills, every instruction leaves styles and fills out, and every
`domain.json` string has empty runs and a null fill.

**Affected Area**

- `proposing/schemas.py`: `ProposalInputs.styles` (so `MappingInputs` holds it).
  `proposing/prompts.py`: `evidence_pack` passes the setting to `unit_line` and
  `_box_line`; the proposer's "Styles and fills" paragraph and `_PACK_FIELDS`'
  style and fill wording only when on, for the proposer, mapper and verifier.
  `proposing/domain_schema.py`: the inputs records.
- `projecting/schemas.py`: `WindowInputs.styles`. `projecting/prompts.py`: no
  stretches, `fill` or `container_fill` when off, and the projector's and
  verifier's instructions without the `_STYLES` paragraph or the style and fill
  wording in `_EVIDENCE` and `_FILLING`. `projecting/projection.py`: the inputs
  record and the box fills. `projecting/merging.py`: no runs or fills resolved
  when off.
- `pipeline/runner.py` only if a step's module cannot reach `Config.styles`.

**Expected Outcome**

With the setting off, a whole run's requests (survey to projection, `verify` on)
hold no style or fill key and no instructions about styles, colors or fills;
page files, `document.json` and `domain.json` hold only empty runs and null
fills, and no page file's hints hold `styles_differ` or `fills_differ`. With it
on, the pack, windows and `domain.json` are as after DEV-013. A run that
switches the setting on an existing output folder extracts every page again and
runs every later step again. Run: a scratch script that runs every step against
the stand-in off, then on, then off on one folder, printing for each request any
style key or style word found, the run lists and fills in each output, and which
steps ran again; no spending.

**Self-Check**

The scratch run above, which also stands as the whole-run check for DEV-014 and
DEV-015; the outline's text form unchanged byte for byte; full test suite,
doctests, `ruff`, `ty`, `interrogate`, `just lint`'s reference pages in a
scratch copy.

Evidence (2026-12-16, working directory the repository root, on `f951e98`, plus
DEV-014 to DEV-016's changes; `src` on `PYTHONPATH`).

- Changes: `ProposalInputs.styles`, set from the evidence pack.
  `EvidencePack.styles`, read from `document.assembly.inputs.styles`, since
  `load_run` builds the pack with no `Config`. `unit_line` and `_box_line` give
  stretches and fills only when on. `_evidence` builds the pack description with
  the style wording only when on. The proposer's styles-and-fills paragraph
  appears only when on, for proposer, mapper and their verifiers.
  `pipeline/runner.py` passes `config.styles` to the size estimate made before
  `document.json` exists (the one runner change). `WindowInputs.styles`.
  Projection's unit lines, cells and fields give stretches, `fill` and
  `container_fill` only when on. The projector's and verifier's instructions
  leave out `_STYLES` and the style wording in the evidence and filling
  paragraphs when off. `merge_answers` and `_string_record` keep runs and fills
  only when on. Projection takes the setting from `document.json`, and the
  estimate made before it exists takes it from `Config`.
- Prompt equality: off-mode instructions and requests are byte-identical to
  `aabe7db^` (before this cycle), and on-mode ones to `f951e98`. This covers the
  simplifier and translator, the page extractor and verifier (8 contexts each),
  projector and projection verifier, and proposer and mapper (PDF and text
  forms). The outline's text form still calls `unit_line` with styles off,
  untouched since `f951e98`. Its requests hold the same two baseline words in
  both modes ("style": "none" of page numbering, "the filer fills in").
- Whole run, every step with `verify` on and `translate_to="fr"`, off, on, off
  on one folder, OpenAI model (`$S/out6`). Every run finished. Off: no request
  holds a style or fill key. The style words left are baseline wording, checked
  in the samples: "the JSON Schema your answer fills" and "You fill a JSON
  Schema" in the projector, "one unbroken stretch" and "A later step fills the
  schema" in the proposer, "even when it is bold" in the page rules, and page
  numbering "styles" in the outliner and verifiers. On: every step's requests
  carry styles and fills. Page files 2 runs and 18 fills on, none off;
  `document.json` 6 runs and 18 fills on, none off.
- `domain.json` in that run had 0 runs and 0 fills even on, because the
  fixture's projection answer cites none of the styled units (`u-p0000-001`,
  `u-p0001-005`) or the filled table (`u-p0001-006`). With a projection answer
  that quotes the bold red heading from `u-p0000-001` and "(b) Relationship"
  from the pink cell `u-p0001-006/r0/c1` (`switch_run_cite.py`), on, off, on:
  `domain.json` holds 2 runs and 1 fill, then 0 and 0, then 2 and 1.
- The same off, on, off run on `google:gemini-4-neon` (verify on, French): every
  run finished, the same pattern of keys and words, `domain.json` 4 runs and 1
  fill on (with the translation runs), 0 and 0 off. Each switch extracted both
  pages again, and the steps after them ran again. The last off run sent only
  extractor and page-verifier requests, reusing every later answer from the
  first off run.
- The window file's and the proposal file's inputs record `styles`.
- `pytest tests --continue-on-collection-errors`: 96 failed, 17 errors, 465
  passed. Compared with the run after DEV-014, no test fails now that passed
  then except two in `tests/pydelity/proposing/test_domain_schema.py`
  (`test_the_instructions_leave_furniture_out_of_the_text_before_any_heading`,
  `test_the_proposer_s_text_form_holds_both_rules_and_the_mapper_s_holds_neither`).
  Both call `proposer_instructions(None)` without the now-required `styles`
  keyword.
  `test_page_image_is_the_largest_every_provider_reads_and_at_most_300_dpi`
  fails as it did on `f951e98`: its `_fits` helper divides by the Google
  profile's `image_patch_px`, which is `None`.
- Doctests in `src`: 123 passed, 1 skipped.
  `ruff check src examples scripts tests`, `ruff format --check`,
  `ty check src examples scripts`: passed. `interrogate src`: 100%.
  `pydelity --help` lists `--styles -st`. `scripts/generate_reference_docs.py`
  in a scratch copy: 21 pages written. The configuration, CLI, Python API and
  output reference pages change, which is Documenter's to review.

---

### DEV-017 — One matcher gives each stored line one answer text at most

`Status`: `DONE` `Depends On`: `DEV-007` `Acceptance`: `AC-006`

**Goal**

Both hints match a stored line with one answer text at most. A line that two or
more texts hold equally well, with their items' boxes equally near it, counts
for none of them, so a word printed in several cells of one table measures no
cell.

**Affected Area**

`extracting/validators.py`: `_best_text` drops its tie-break by earlier text and
gives no text on a full tie. `check_fills_differ`, `_cell_fill_phrases` and
`_cell_fills` match the page's styled lines through `_best_text` over the same
answer texts `check_styles_differ` lists (`_compared_texts`), in place of each
cell's own share test, and a cell's measured fill is the one under most of the
lines matched to it, the first on a tie, as built. The docstrings of both hints
and of `_best_text` change with the rule.

**Expected Outcome**

On IMNCI's pages 8 and 27, recomputed from the saved page files in
`pydelity-output/imnci_styles_anthropic`, no `fills_differ` names the
`SOME\nDEHYDRATION`, `NO\nDEHYDRATION` or `No dehydration` cells or page 8's
pneumonia cell, and `styles_differ` no longer names the
`YOUNG INFANT MUST BE CALM` words in the Look list or `SEVERE` and `INFECTION`
in the signs cells. The bold superscript `a` after `37.5°C` and `35.5°C` is
still named. Page 8's white Ask and Look box still differs until DEV-018. Run: a
scratch script that rebuilds each page's answer from its page file (runs back to
pieces), reads the page's text layer with `read_page_text`, and prints both
hints and, for each stored line, the text it matched or none; no spending.

**Self-Check**

The scratch run above, before and after the change; full test suite, doctests,
`ruff`, `ty`, `interrogate`, and the reference pages in a scratch copy.

Evidence (2026-12-16, working directory the repository root, on `a968f99` plus
this step's change to `src/pydelity/extracting/validators.py`).

- Changes: `_best_text` picks the largest share, then the nearest item box, and
  gives no text when two or more texts tie on both; the tie-break by earlier
  text is gone. `_answer_texts` and `_line_matches` list the answer's texts and
  match each styled line once, and both hints use them. `check_fills_differ` now
  matches `page_text.styled_lines` (it read `page_text.lines` with each cell's
  own share test), and `_cell_fill_phrases` and `_cell_fills` take the lines
  matched with each cell. `_compared_texts` lists the texts the design names:
  the item's text (formula items included, which it used to leave out), entries,
  cells, the figure's text, and the field's prompt, value and options.
  Docstrings of `_best_text`, `_compared_texts` and both hints follow the rule;
  `_best_text` gains doctests for a tie and a match.
- Scratch run (`page_hints.py` in the session scratchpad, not kept: rebuilds
  each answer from its page file, runs back to pieces and boxes back to the
  grid, reads the page with `read_page_text`, and prints both hints and each
  styled line's match), `data/imnci.pdf` with
  `pydelity-output/imnci_styles_anthropic`, pages 8 and 27, no model requests.
  Before, it gives the saved run's hints exactly: page 8 `styles_differ` for
  `infant` and `young` (Look list), `Severe`, the two `ᵃ` and `Infection`,
  `fills_differ` for row 4, cell 1 (`#ffff00` against `#fb7998`) and box `c02`;
  page 27 `SEVERE\nDEHYDRATION` bold only in the answer and three cell fills
  against `#fb7998`. After: page 8 keeps the two true `ᵃ` differences and the
  white box `c02` (DEV-018's); page 27 has no hint. 69 of the two pages' 208
  styled lines match no text, among them both
  `• Fast breathing (≥60 bpm) and infant is` lines, every `DEHYDRATION`,
  `SEVERE` and `INFECTION` line, `YOUNG` and `INFANT` (the note and the Look
  list both hold them, and the note lies inside the list's box), and treatments
  printed in several rows, such as
  `► Give first dose IM Ampicillin and Gentamicin`. Those go unchecked, as the
  design accepts.
- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`:
  615 passed. Doctests in `src`: 124 passed, 1 skipped. `ruff check`,
  `ruff format --check`, `ty check` over `examples scripts src tests`: passed.
  `interrogate`: 100%.
- `scripts/generate_reference_docs.py` in a scratch copy, before and after: only
  `extraction-checks.md` changes, in the `styles_differ` and `fills_differ`
  paragraphs, with no internal function names.

---

### DEV-018 — White is never a fill

`Status`: `DONE` `Depends On`: `DEV-017` `Acceptance`: `AC-002`, `AC-004`,
`AC-006`

**Goal**

A fill of white is stored as null, the page prompt and the answer format say
that white and the page's background are null, and a white shape drawn on a
colored one measures as no fill.

**Affected Area**

- `styles.py`: `parse_fill`, which reads a fill as `parse_color` does and gives
  null for `#ffffff`, used by page extraction and both fill comparisons.
- `extracting/extraction.py`: `_fill` gives way to `parse_fill`, so `_item` and
  `_page_items` store a cell's or box's `#ffffff` as null.
- `extracting/text_layer.py`: `_fills` keeps white shapes and shapes of a
  background's color with no color, so they still hide what is drawn behind
  them. `DrawnFill.color` becomes `str | None`. Module and function docstrings.
- `extracting/validators.py`: a cell is left unmeasured only when the shape that
  holds the whole table has a color; the answer's fills are read with
  `parse_fill`; hint docstrings.
- `extracting/prompts.py`: the fill rule gives null for white and for the page's
  background, even inside a colored box (on-mode text only).
- `extracting/schemas.py`: the `fill` descriptions of `AnswerTableCell` and
  `AnswerContainer` say the same.

**Expected Outcome**

Recomputed as in DEV-017, page 8's white Ask and Look box (`c2`) gives no
`fills_differ`, whether the answer gives it `#ffffff` or null. A page file built
from an answer whose cells and boxes give `#ffffff` holds null fills. The
on-mode extractor and verifier instructions carry the new fill rule, and the
off-mode instructions stay byte-identical to `bd18366`. Run: the DEV-017 script,
plus a stand-in run on a fixture PDF whose canned answer gives `#ffffff` fills,
printing the page file's fills; no spending.

**Self-Check**

The scratch runs above; the off-mode instructions compared byte for byte with
`bd18366`; full test suite, doctests, `ruff`, `ty`, `interrogate`, and the
reference pages in a scratch copy.

Evidence (2026-12-16, working directory the repository root, on `e8bb06f` plus
this step's changes to `src/pydelity/styles.py` and, under
`src/pydelity/extracting/`, `extraction.py`, `text_layer.py`, `validators.py`,
`prompts.py` and `schemas.py`).

- Changes: `parse_fill` in `styles.py` reads a fill as `parse_color` does and
  gives null for white, with doctests; `extraction._fill` is gone and both of
  its callers use `parse_fill`. `_fills` keeps every shape that does not cover
  nearly the whole page and gives a white or background-colored one no color, so
  `DrawnFill.color` is `str | None`. `fills_differ` reads the answer's fills
  with `parse_fill` and leaves a cell unmeasured only when the shape behind the
  whole table has a color. The on-mode fill rule in `prompts.py` and the
  `AnswerTableCell.fill` and `AnswerContainer.fill` descriptions give null for
  white and the page's background, even inside a colored one; the page file's
  `TableCell.fill` and `Container.fill` descriptions say white is stored as
  null. Module and hint docstrings follow.
- Scratch run (`page_hints.py`, as in DEV-017), `data/imnci.pdf`, pages 8 and
  27, no model requests. With `pydelity-output/imnci_styles_anthropic`: page 8
  keeps only the two true `ᵃ` differences, and box `c02` gives no
  `fills_differ`, since the shape that covers it is white and now has no color
  (10 of page 8's 27 filled shapes have none); page 27 has no hint. With
  `pydelity-output/imnci_styles_openai`: page 8 has no hint; page 27 has one
  false `styles_differ` (see Plan Notes). With
  `pydelity-output/imnci_styles_gemini`: page 27's `fills_differ` for box `c03`
  (no fill in the answer, `#b2b2b2` drawn) is a true difference: the Classify
  DIARRHOEA column is printed grey, and Gemini gave it `#ffffff`.
- Stand-in run (`white_fills.py` in the session scratchpad, not kept):
  `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` through `pydelity.extract`
  with `styles=True`, `verify=False` and the mock providers, each page's canned
  answer giving its table cells `#FFFFFF`, `#ffffff`, `#F4B6C2` and null in turn
  and two boxes `#FFFFFF` and `#D9EAD3`. Both page files hold box fills
  `[null, "#d9ead3"]`; page 2's 18 cells hold `null, null, "#f4b6c2", null` in
  turn; neither page file holds `#ffffff`. Page 1 has no table.
- Instructions and answer formats (`prompt_dump.py` in the session scratchpad,
  not kept): the extractor's and verifier's instructions, with and without a
  spelling guide, and the answer and verdict JSON schemas, written by `bd18366`
  and by this step. With `styles` off, the output is byte-identical. With it on,
  only the fill sentence of the styles paragraph (four times) and the two answer
  `fill` descriptions (twice each) change.
- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`:
  615 passed. Doctests in `src`: 124 passed, 1 skipped. `ruff check`,
  `ruff format --check`, `ty check` over `examples scripts src tests`: passed.
  `interrogate`: 100%.
- `scripts/generate_reference_docs.py` in a scratch copy, DEV-017 against this
  step: `page-json.md` (the four `fill` descriptions), `extraction-checks.md`
  (the `fills_differ` paragraph and the text-layer paragraph) and
  `page-break-checks.md` (the same text-layer paragraph) change.

---

### DEV-019 — Underlines PyMuPDF leaves unmarked

`Status`: `DONE` `Depends On`: `DEV-007` `Acceptance`: `AC-006`

**Goal**

A thin drawn line under or through text, with its ends at the text's ends,
underlines or strikes that text when PyMuPDF marks the span so, or when nothing
else is drawn at the line's ends.

**Affected Area**

`extracting/text_layer.py`: the page's drawings also give the ends of every
drawn segment and the corners of every shape; `_ruled_chars` takes a character
when its span carries PyMuPDF's mark, or when no other segment end or shape
corner lies within `_LONE_END_REACH` (1.5 points) of either end of the drawn
line, its own shape left out. The band and `_LINE_END_REACH` rules stay as
built. The module docstring and the docstrings of `_line_styles`, `_ruled_chars`
and `check_styles_differ` change with the rule.

**Expected Outcome**

On IMNCI's page 53 the texts underlined with thin filled rectangles, the header
the model missed included, measure as underlined, as does the one on page 82. No
mid-word piece of a table rule on mobayes and no box edge on IMNCI's page 50
measures as an underline or strikethrough, and marked underlines that meet other
drawings on gpf_math and cfsp_2026 still count. Run: a scratch script that reads
every page of `data/imnci.pdf`, `data/mobayes.pdf`, `data/gpf_math.pdf` and
`data/cfsp_2026.pdf` with `read_page_text` and prints each underlined or struck
stretch, before and after the change, then the hints of IMNCI's pages 53 and 82
recomputed from `pydelity-output/imnci_gemini`'s page files; no spending.

**Self-Check**

The scratch run above, with every changed stretch checked against the rendered
page; full test suite, doctests, `ruff`, `ty`, `interrogate`, and the reference
pages in a scratch copy.

Evidence (2026-12-16, working directory the repository root, on `e8bb06f` plus
DEV-018's changes and this step's changes to
`src/pydelity/extracting/text_layer.py` and the `check_styles_differ` docstring
in `src/pydelity/extracting/validators.py`).

- Changes: `_drawn_lines` also collects the ends of every drawn segment and
  curve and the corners of every rectangle and four-sided shape, each with the
  number of its drawn item, and gives each thin line a fourth value, whether it
  is drawn alone. `_alone` tells, with the points sorted by x, whether a point
  of another item lies within `_LONE_END_REACH` (1.5 points) of either end of
  the line; the line's own item is left out, not its whole drawing, so a table
  rule drawn in one path with the rules it meets still meets their ends.
  `_ruled_chars` rules a character in the band when its span is marked or the
  line is drawn alone. The band and `_LINE_END_REACH` rules are unchanged. The
  module docstring and those of `_drawn_lines`, `_line_styles`, `_ruled_chars`
  and `check_styles_differ` follow.
- Scratch run (`ruled_stretches.py` in the session scratchpad, not kept: reads
  every page with `read_page_text`, styles on, and prints each underlined or
  struck stretch with its line), `data/imnci.pdf`, `data/mobayes.pdf`,
  `data/gpf_math.pdf` and `data/cfsp_2026.pdf`, no model requests, about 13
  seconds before and after. Before: 1,220 stretches (IMNCI 27, mobayes 16,
  gpf_math 1,173, cfsp_2026 4), no strikethrough. After: 1,229, and the only
  change is 9 added underlines, 8 on IMNCI page 53 (`in months & times per day`,
  three `enriched`, `Enrich the food by adding some oil or butter every time`,
  `Infant formula:` and `Cow’s milk`) and
  `OUTPATIENT MANAGEMENT OF UNCOMPLICATED SAM` on page 82. Each is underlined on
  the page rendered at 110 dpi. No stretch is lost on gpf_math or cfsp_2026, and
  mobayes and IMNCI page 50 gain none. Mobayes keeps the marked stretches it had
  before on pages 1, 8, 19, 28, 29 and 35.
- Hints of IMNCI pages 53 and 82 recomputed from `pydelity-output/imnci_gemini`
  (`page_hints.py`, as in DEV-017). Before: page 53 has four false
  `styles_differ` (items `010`, `015`, `019` and `022`: the answer's correct
  underlines on `enriched`, `Enrich the food…`, `Infant formula` and
  `Cow’s milk`), page 82 one (the title). After: those five are gone. Page 53
  gains one false `styles_differ` from the matcher, not the underline rule (see
  Plan Notes). Page 82's `fills_differ` for box `c01` (`#f2f2f2` in the answer,
  no drawn fill: the box is white inside a grey frame) is there before and
  after.
- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`:
  615 passed. Doctests in `src`: 124 passed, 1 skipped. `ruff check`,
  `ruff format --check`, `ty check` over `examples scripts src tests`: passed.
  `interrogate`: 100%.
- `scripts/generate_reference_docs.py` in a scratch copy, DEV-018 against this
  step: `extraction-checks.md` (the text-layer paragraph and the `styles_differ`
  paragraph) and `page-break-checks.md` (the same text-layer paragraph) change.

---

### DEV-020 — The survey, page extraction and translation stream with 128,000 output tokens

`Status`: `DONE` `Depends On`: `DEV-001` `Acceptance`: `AC-018`

**Goal**

The survey's, page extraction's and translation's requests, their verifiers'
included, stream as assembly's do, with `max_output_tokens` 128,000 and
`request_timeout_seconds` 3,600 by default. Page-break verification keeps 32,000
and 600 seconds and does not stream.

**Affected Area**

- `config/schemas.py`: the two defaults of `SurveyConfig`, `ExtractionConfig`
  and `TranslationConfig`, with docstrings worded as assembly's (each wait for
  the next part of a streamed answer, and the spend held against `max_cost`).
- `providers/factory.py`: `ignore_events`, moved from `assembling/llm.py`'s
  `_ignore_events`, so the three steps share the handler that makes pydantic-ai
  stream.
- `assembling/llm.py`: `run_agent` streams every step's requests, translation's
  included, and its docstring says so.
- `extracting/llm.py`: `_run` streams the extractor's and verifier's requests.
- `surveying/llm.py`: `_run_agent` streams the surveyor's and verifier's
  requests.
- `artifacts/decisions_and_backlog.md`: the rule that says translation's and the
  earlier steps' limits stay at 32,000 and do not stream gives the user's
  2026-12-16 decision instead.

**Expected Outcome**

A whole run against the stand-in, `verify` on and `translate_to="fr"`, on each
of the three providers: every survey, extractor, page verifier, translator and
translation verifier request is streamed (`"stream": true`, or Gemini's
`:streamGenerateContent`) and asks for 128,000 output tokens; page-break
requests are not streamed and ask for 32,000. Run: a scratch script that makes
that run and prints, for each request, its step, whether it streamed and its
output-token limit; no spending.

**Self-Check**

The scratch run above; full test suite, doctests, `ruff`, `ty`, `interrogate`,
and the reference pages in a scratch copy.

Evidence (2026-12-16, working directory the repository root, on `7ffd9d8` plus
this step's changes to `src/pydelity/config/schemas.py`,
`src/pydelity/providers/factory.py`, `src/pydelity/assembling/llm.py`,
`src/pydelity/extracting/llm.py`, `src/pydelity/surveying/llm.py`,
`examples/config.yaml`, `examples/config.json` and
`artifacts/decisions_and_backlog.md`).

- Changes: `SurveyConfig`, `ExtractionConfig` and `TranslationConfig` default
  `max_output_tokens` to 128,000 and `request_timeout_seconds` to 3,600, with
  docstrings worded as assembly's. `ignore_events` moved from
  `assembling/llm.py` to `providers/factory.py`. `run_agent` passes it for every
  step, translation included; the extraction `_run` and the survey `_run_agent`
  pass it too. Page-break verification (`verifying/llm.py`) is unchanged. Module
  docstrings of the three runners and `run_agent`'s docstring say every request
  streams. Both example configs hold the new defaults and comments, which the
  example-config test needs. In `artifacts/decisions_and_backlog.md`, the rule
  that kept the earlier steps and translation at 32,000 unstreamed gives the
  2026-12-16 decision.
- Stand-in run (`test_scratch_stream_limits.py` in a scratch copy of `tests/` in
  the session scratchpad, not kept): `pydelity.run` on a blank two-page PDF with
  `verify` on and `translate_to="fr"`, with `model` set to
  `anthropic:claude-opus-5-5`, `openai:gpt-6.2-astra` and `google:gemini-4-neon`
  in turn, no model requests leave the machine. On each provider, the surveyor,
  the survey verifier, both extractors and page verifiers, the translator and
  its verifier, and every assembly, schema and projection request stream (Gemini
  through `:streamGenerateContent`) with 128,000 output tokens and a
  3,600-second timeout. Both page-break requests are unstreamed with 32,000
  tokens and 600 seconds. In a copy of the stand-in that also records Gemini's
  `X-Server-Timeout`, Gemini's streamed requests ask for 3,600; its page-break
  requests ask for 1,200, PydanticAI's floor for Google's server deadline, as
  before this step.
- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`:
  610 passed, 5 failed. Each failure asserts the old limits (see Plan Notes).
  Doctests in `src`: 124 passed, 1 skipped. `ruff check`, `ruff format --check`,
  `ty check` over `examples scripts src tests`: passed. `interrogate`: 100%.
- `scripts/generate_reference_docs.py` in a scratch copy, DEV-019 against this
  step: only `configuration.md` changes, in the six descriptions and defaults.

---

### DEV-021 — Near-black colors count as alike

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-006`

**Goal**

Two colors whose red, green and blue values are all 48 or less are alike, so a
page that prints text in two blacks, such as `#000000` and `#212721`, stores no
color run for either, and an answer that gives that text no color gets no
`styles_differ` for it. Pale yellow `#fff2cc` and pale green `#d9ead3` stay
apart, and so do dark navy, dark green and greys from `#3f3f3f` up.

**Affected Area**

`src/pydelity/styles.py`: a private constant `_NEAR_BLACK = 48` beside
`_COLOR_MARGIN`, with a comment giving its reason; `colors_alike` gives `True`
when both colors are near-black or no channel differs by more than
`_COLOR_MARGIN`, its docstring and doctests (`#000000` and `#212721` alike,
`#000000` and `#002434` not); the module docstring's sentence on alike colors.
`colors_alike` already serves all three comparisons the design names (a span's
color with the page's main text color in `extracting/text_layer.py`, and the
answer's text color and fill with the measured ones through `_colors_differ` in
`extracting/validators.py`), so neither caller changes. The docstrings in those
modules that describe alike colors are checked and follow if they name the
margin alone.

**Expected Outcome**

With styles on, `read_page_text` on `data/gpf_reading.pdf` pages 16 and 17,
which print text in both `#000000` and `#212721`, stores no line with a color
run for either. Over every page of the 11 PDFs in `data/` and the fixture PDFs,
the only color runs that go away are those whose color and the page's main text
color are both near-black, and no other run changes. `styles_differ` on
`gpf_reading` pages 6, 7, 16 and 17, with answers rebuilt from the page files in
`pydelity-output/gpf_reading` (made before styles, so their text has no styles),
names no near-black color. Run: a scratch script that reads those pages with
`read_page_text` and prints each stored color run, before and after; no model
requests.

**Self-Check**

The scratch runs above, before and after the change; full test suite, doctests,
`ruff`, `ty`, `interrogate`, and the reference pages in a scratch copy.

Evidence (2026-12-16, working directory the repository root, on `4effed4` plus
this step's change to `src/pydelity/styles.py`).

- Changes: `_NEAR_BLACK = 48` beside `_COLOR_MARGIN`, with a comment giving its
  reason. `colors_alike` gives `True` when no red, green or blue value of either
  color is above 48, and otherwise applies the margin as before. Its docstring
  says so and gains doctests: `#000000` and `#212721` alike, `#000000` and
  `#002434` not; the `#fff2cc` and `#d9ead3` doctest still gives `False`. The
  module docstring's sentence on alike colors names near-black. Neither caller
  changes, and no docstring in `extracting/` names the margin alone.
- Scratch run (`near_black.py` in the session scratchpad, not kept: reads every
  page of the 11 PDFs in `data/` and the 11 fixture PDFs, 1,444 pages, with
  `read_page_text`, styles on and quality `good`, and saves each page's styled
  lines, main text color and fill count), before and after, no model requests,
  about 57 seconds each. Before: 13,896 lines with a color run; after: 11,503.
  3,547 runs lost their color: `#212721` on pages whose main color is `#000000`
  (gpf_math, gpf_reading), `#000000` on pages whose main color is `#212721`
  (gpf_reading) and `#000000` on pages whose main color is `#231f20`
  (`irs_w9_instructions.pdf` and its rotated copy). Every other line's text, box
  and runs, and every page's main color and fill count, are unchanged (each
  before run with a near-black color on a near-black page, recolored to none and
  normalized, gives the after runs exactly).
- `gpf_reading` pages 16 and 17 (indexes 15 and 16) store 17 and 6 lines with a
  near-black color run before and none after. Pages 6 and 7 store 31 and 14 such
  lines before and after. Their main text color is blue `#0067a5` (3,189 and
  1,874 characters), they print no `#212721`, and their `#000000` runs cover
  only spaces, so the design's rule rightly leaves them. Spaces are not compared
  by `styles_differ`. The plan's expected outcome named pages 6 and 7 from the
  review's counts; it now names pages 16 and 17, which mix the two blacks.
- Black runs left after the change all lie on pages whose main text color is not
  near-black: 337 runs over spaces only and 1,582 over text (gpf_math 1,151,
  `guide_enseignant_lecture_tome1_ci_pulaar` 370, `ci_wolof_weeks_12_13` 53 and
  a few on 3 other PDFs, 52 pages in all, with main colors such as `#8d2846` and
  `#40ad49`). The page's main color is the color of most of its characters, as
  the design states, so black text there stays a colored stretch.
- `styles_differ` on `gpf_reading` pages 6, 7, 16 and 17, with answers rebuilt
  from `pydelity-output/gpf_reading`'s page files (no styles or fills, refs and
  grid boxes from the saved items): before, 2 differences name a near-black
  color, both "`#000000` in the text layer but the main text color in the
  answer" (item `p0015-002`, the "An “x” means there are global proficiency
  descriptors" paragraph, and item `p0016-001`, cell `expressions` of row 1);
  after, none. The other differences are the bold, underline and blue the
  rebuilt answers leave out.
- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`:
  618 passed. Doctests in `src`: 124 passed, 1 skipped. `ruff check`,
  `ruff format --check` (155 files), `ty check` over
  `examples scripts src tests`: passed. `interrogate`: 100%.
- `scripts/generate_reference_docs.py` in a scratch copy, `4effed4`'s `src`
  against this step: all 21 reference pages identical.

---

### DEV-022 — OCR'd scans get no style or fill hints

`Status`: `DONE` `Depends On`: `DEV-021` `Acceptance`: `AC-006`

**Goal**

A page counts as born-digital for the two style hints when more than half of its
text layer's characters, whitespace left out, are drawn, meaning PyMuPDF marks
their span `FZ_STEXT_FILLED` or `FZ_STEXT_STROKED` in `char_flags`. A page that
is not, such as a scan with an invisible OCR text layer, keeps no styled lines
and reads no drawings, and both `styles_differ` and `fills_differ` give nothing
for it, even when the answer gives styles and fills. Every other hint, and both
hints on born-digital pages, stay as they are.

**Affected Area**

- `src/pydelity/extracting/text_layer.py`: `read_page_text` reads the page's
  blocks with `_STYLE_FLAGS` once, when styles are on and the text quality is
  `good`, and counts drawn characters in them (a private `_DRAWN` mask of the
  two PyMuPDF marks and a private `_mostly_drawn(blocks)`). Only a page that is
  mostly drawn has its drawings read and its styled lines and fills built.
  `_styled_lines` takes those blocks in place of reading them again. `PageText`
  gains `measured: bool`, whether the page's styles and fills were measured. The
  module docstring, `read_page_text`'s and the `fills` and `styled_lines` field
  docstrings change with the rule.
- `src/pydelity/extracting/validators.py`: `check_styles_differ` and
  `check_fills_differ` return nothing when `page_text.measured` is false, so a
  page that was not measured is told from a page with no drawn fills; their
  docstrings say so.

No prompt, setting, output field, hint or file changes.

**Expected Outcome**

A scratch PDF made with PyMuPDF from IMNCI page 27: the page rendered as an
image, with its stored lines written over it invisibly (render mode 3), as OCR
tools write them. Read with styles on and quality `good`, that page gives
`measured` false, no styled lines and no fills, and both hints give nothing for
the saved Anthropic answer of page 27 in
`pydelity-output/imnci_styles_anthropic`, whose cells and boxes give fills. The
born-digital page 27 gives `measured` true and its hints as after DEV-021. Over
every page of the 11 PDFs in `data/` and the fixture PDFs, read with styles on
and quality `good`, every page with text is measured and its styled lines and
fills equal DEV-021's. Run: a scratch script that builds the OCR'd page, reads
both pages and prints `measured`, the counts of styled lines and fills, and both
hints; no model requests.

**Self-Check**

The scratch runs above; full test suite, doctests, `ruff`, `ty`, `interrogate`,
and the reference pages in a scratch copy. Tests that build `PageText` need
`measured` and fail until Tester gives it (see Plan Notes).

Evidence (2026-12-16, working directory the repository root, on `4effed4` plus
DEV-021's change and this step's changes to
`src/pydelity/extracting/text_layer.py` and
`src/pydelity/extracting/validators.py`).

- Changes: `_DRAWN` is `FZ_STEXT_FILLED | FZ_STEXT_STROKED`, with a comment.
  `_mostly_drawn(blocks)` counts the characters that are not whitespace and
  those in spans marked `_DRAWN`, and gives whether more than half are drawn
  (`False` for a page with none). `read_page_text` reads the blocks with
  `_STYLE_FLAGS` once when styles are on and the text quality is `good` (no
  blocks otherwise), sets `measured` from `_mostly_drawn`, and reads drawings,
  styled lines and fills only when measured. `_styled_lines(blocks, *, context,
  drawings, page)` takes those blocks. `PageText.measured` sits between `lines`
  and `styled_lines`. `check_styles_differ` and `check_fills_differ` return
  nothing when `page_text.measured` is false, before `comparison_status`. The
  module docstring, `read_page_text`'s, the three `PageText` field docstrings
  and both hints' docstrings say so.
- Scratch run (`ocr_pages.py` in the session scratchpad, not kept), no model
  requests, about 3 seconds. It builds two OCR'd copies of IMNCI page 27: the
  page rendered at 150 dpi with each stored span written over it in render mode
  3 (Helvetica), and the page rendered at 300 dpi and OCR'd by the local
  tesseract through PyMuPDF's `pdfocr_tobytes`. It also OCRs pages 20 and 40
  with tesseract. Page 27's answer is rebuilt from
  `pydelity-output/imnci_styles_anthropic/pages/0026.json` (10 items, 5 with
  styles, 19 cells and boxes with a fill, runs turned back to pieces); pages 20
  and 40 use `pydelity-output/imnci_gemini`'s page files. Each page is read with
  its saved context (styles on, quality `good`).

  | Page | Drawn characters | Before: hints | After: `measured`, styled lines, fills, hints |
  | --- | --- | --- | --- |
  | 27 born-digital | 1,991 of 1,991 | none | true, 101, 32, none |
  | 27 render mode 3 | 0 of 1,991 | 9 `styles_differ`, 4 `fills_differ` (`compared`) | false, 0, 0, none |
  | 27 tesseract | 0 of 500 | none (`text_layer_mismatch`) | false, 0, 0, none |
  | 20 born-digital | 1,606 of 1,606 | 1 `fills_differ` | true, 76, 37, the same 1 `fills_differ` |
  | 20 tesseract | 0 of 1,443 | 10 `styles_differ`, 1 `fills_differ` (`compared`) | false, 0, 0, none |
  | 40 born-digital | 12 of 12 | none | true, 3, 0, none |
  | 40 tesseract | 0 of 10 | none | false, 0, 0, none |

  Page 20's remaining `fills_differ` (box `c03`, no fill in the answer, `#b2b2b2`
  drawn) is a true difference: the Classify column is printed grey and the
  `imnci_gemini` answer gave it `#ffffff`, as DEV-018 found on page 27.
- Sweep (`near_black.py runs`, as in DEV-021, now also saving `measured`), all
  1,444 pages of the 11 PDFs in `data/` and the 11 fixture PDFs, styles on and
  quality `good`, about 57 seconds: 1,292 pages measured, 152 not. None of the
  152 has a character that is not whitespace. Against DEV-021's sweep, every
  page's main color, styled lines and runs are identical. One page changes: a
  `caps_english_hl_grade_3_fs.pdf` page with no text loses its 2 fills, since a
  page with no characters is not measured. A real run gives such a page quality
  `none`, which was never measured.
- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`:
  583 passed, 10 failed, 28 errors. All 38 are
  `TypeError: PageText.__init__() missing 1 required positional argument: 'measured'`
  from the 11 `PageText(...)` constructions in tests (see Plan Notes). The same
  suite in a scratch copy of `tests/`, with `measured=True` added to each of the
  11 constructions and the repository's `src`, gives 618 passed.
- Doctests in `src`: 124 passed, 1 skipped. `ruff check`, `ruff format --check`
  (155 files) and `interrogate` (100%) pass. `ty check examples scripts src tests`
  gives 11 diagnostics, each `missing-argument` for `measured` at one of those 11
  constructions; on the scratch copy it passes.
- `scripts/generate_reference_docs.py` in a scratch copy, DEV-021 against this
  step: `extraction-checks.md` (the `styles_differ` and `fills_differ`
  paragraphs and the text-layer paragraph) and `page-break-checks.md` (the same
  text-layer paragraph) change.

---

## Plan Notes

- Project references loaded: `NONE` (the folder does not exist).
- Two independent tracks: Gemini (DEV-001 to DEV-004) and styles (DEV-005 to
  DEV-013). The plan runs Gemini first, since DEV-001 changes the dependency
  every later step's self-check runs on.
- Before each step, Developer lists the files it will create or change and the
  new names it proposes (fields, hints, classes, files), and waits for the
  user's approval. Names already approved: the model prefix `google` and the key
  variable `GOOGLE_API_KEY`. Proposed names from the design: `styles`,
  `prompt_styles`, `value_styles`, `option_styles`, `plain_styles`,
  `translation_styles`, `translation_plain_styles`, `fill`, the run fields
  `start`, `end`, `bold`, `italic`, `underline`, `strikethrough`, `color`, the
  hints `styles_differ` and `fills_differ`, and `src/pydelity/styles.py`.
- The stand-in's Google endpoints in `tests/fixtures/mock_providers.py` are a
  test fixture, which Tester owns unless the user decides otherwise. The user
  approved the plan with Developer writing them, since the shipped smoke script
  imports the stand-in and Developer's self-checks need it. Tester owns them
  after that. At DEV-002's go-ahead the user moved them earlier: DEV-002 writes
  the Google model routes and DEV-003 the upload and `files` routes, so no
  scratch stand-in is needed, and DEV-004 adds only the smoke check's entry.
- Names approved at DEV-002's go-ahead: `ProviderEnv.google_api_key`.
- Names approved at DEV-005's go-ahead: `src/pydelity/styles.py`, `StyleRun`,
  `StylePiece`, `StyledText` (`slice`, `strip`, `join`), `runs_from_pieces`,
  `normalize_runs`, `stretches`, `quote_runs`, `parse_color`, `colors_alike`. At
  DEV-006's go-ahead: `AnswerTable`, `AnswerTableCell`, `AnswerField`, and the
  fields `styles`, `fill`, `prompt_styles`, `value_styles` and `option_styles`.
- For Tester, from DEV-006: the page answers in
  `tests/fixtures/extraction_answers/` and the answers, page files and page-file
  dicts built in tests need `styles`, `fill`, `prompt_styles`, `value_styles`
  and `option_styles` (null or empty for unstyled text). An empty pieces list
  counts as no styles, like null, in the checks and in conversion.
- Decided by the user during DEV-003: google-genai raises connection errors and
  timeouts as `httpx2` exceptions, not as its own `APIError`, so pydelity
  declares `httpx2>=2.18.1` (its latest stable release on 2026-12-16) and
  catches `httpx2.TransportError` beside `google.genai.errors.APIError`, so a
  Gemini upload falls back on them as the other providers' uploads do. The user
  approved the download of httpx2 2.18.1 with it.
- DEV-002 added `MockProviders.google_base_url` to the stand-in, beside
  `anthropic_base_url` and `openai_base_url`, and `environment()` now sets
  `GOOGLE_API_KEY` and `GOOGLE_GEMINI_BASE_URL`. The stand-in takes any Gemini
  API version in the path, since pydantic-ai calls `v1beta` and plain
  google-genai calls `v1`.
- DEV-003's stand-in Google uploads, for Tester: the request that starts an
  upload takes upload faults; the bytes request is logged as the one upload
  request, with `fields` `display_name` and `mime_type`, and the file is
  `ACTIVE` at once; `GET <version>/files/<id>` answers from the files held, 403
  for one it does not hold, and is not logged. A model request naming a missing
  Google file gets 403 with Google's message. Model requests name the file as
  `fileData.file_uri`, which `RecordedRequest.file_ids` reads. The stand-in has
  no option for a file that stays `PROCESSING` or turns `FAILED`, or for an
  error's `API_KEY_INVALID` reason; DEV-003's scratch checks patched them. Any
  such option is a new name and needs the user's approval.
- For Documenter: the generated
  `docs/src/content/docs/reference/uploads-json.md` still gives `file_id` as
  "The provider's ID for the file."; `just docs-reference` brings in the Google
  URI wording from `Upload.file_id`. Since DEV-006 it also brings in
  `page-json.md`'s runs and fills and the `content` and `containers` check
  wording.
- For Tester: google-genai retries HTTP 408, 429, 500, 502, 503, 504 and 529 and
  connection errors, not 409 or other 5xx, and ignores `retry-after-ms`. It
  waits about 1 second, then doubles, with up to 1 second of jitter, so a
  stand-in test that makes Gemini retry takes seconds.
- Decided by the user during DEV-007: a span PyMuPDF marks as underlined or
  struck through counts only when a thin drawn line under or through it ends
  within 2 points of the ends of the text it runs along, since the mark alone
  fell on table rules, box edges and dashed leaders in the fixture PDFs. Text
  that fills its cell over a rule can still count. Both differences stay hints
  (`AC-006`): the user weighed a non-strict check the model could overrule on
  retry and kept hints, since each retry costs a page request and a wrong
  measurement can talk the model into a wrong answer.
- DEV-007's local choices: a fill counts as missing only when exactly white or
  exactly a background's color, so light grays such as `#e6e7e8` stay fills; a
  cell whose matched lines sit on a fill behind the whole table is not compared,
  since either reading is right; a style difference names up to five stretches
  and a fill difference up to five cells, then how many more.
- For Tester (DEV-007): `PageText` now needs `fills` and `styled_lines`
  (`conftest.py`'s `no_page_text` and each `PageText(...)` in tests), and
  `compare_with_hints` and the page file's `hints` have nine hints, ending with
  `styles_differ` and `fills_differ`.
- For Documenter (DEV-007): the guides that list the extraction hints
  (verifiers, page extraction, outputs) need the two new ones;
  `just docs-reference` brings them into `extraction-checks.md` and the `check`
  lists.
- For Tester (DEV-008): `Text` needs `styles`, and `UnitCell` and
  `DocumentContainer` need `fill`, in any hand-built `document.json` data.
- For Documenter (DEV-008): the guides that describe `document.json`'s `Text`,
  cells and containers (assembly, outputs) need `styles` and `fill`;
  `just docs-reference` brings them into `document-json.md`.
- DEV-009's local choices: with `plain_text` off, a held plain version is kept
  only for the same text, runs and language, so a change of style drops it as a
  change of text does; a plain piece's color that is not `#rrggbb` is dropped,
  as `runs_from_pieces` does for page answers, and fails no check, since the
  design names only the join rule for plain versions; `PLAIN_BATCH_CHARS` still
  counts text only. `PlainSent.key`'s docstring names the runs once
  translation's keys hash them too (DEV-010).
- For Tester (DEV-009): the stand-in's plain replies and canned plain answers
  need `plain_styles`; `PlainSent` needs `styles` and `Text` needs
  `plain_styles`; every saved plain answer's key changes, so a rerun on an older
  output folder asks for plain versions again.
- For Documenter (DEV-009): the assembly guide's plain versions (request lines
  with stretches, `plain_styles`, the join rule, `plain_text` off keeping plain
  versions by text, runs and language); `just docs-reference` brings
  `plain_styles` into `document-json.md` and the join rule into
  `assembly-checks.md`.
- DEV-010's local choices: `runs_from_pieces` checks the join itself and takes
  the text, so extraction, plain versions and translations share one rule
  (pieces that do not join give no runs) in place of two private copies;
  assembly's line writer is public as `text_line`, shared by both requests; with
  `plain_text` off, a translation's held plain version is kept only for the same
  translation and runs; a held translation is kept only for the same text, runs
  and language; `_PAGE_CHARS` rises to 6,000 as `_PLAIN_PAGE_CHARS` did;
  translation batches still count text only against `PLAIN_BATCH_CHARS`.
- For Tester (DEV-010): the stand-in's translation replies, canned translation
  answers and verifier corrections need `translation_styles`; `Text` needs
  `translation_styles` and `translation_plain_styles`; `runs_from_pieces` now
  takes `text`; every saved translation answer's key changes, so a rerun on an
  older output folder asks for translations again.
- For Documenter (DEV-010): the translation guide (request lines with stretches,
  `translation_styles`, the join rule, a copied text keeping its runs, a
  translation's plain version sent with its runs, `plain_text` off keeping plain
  versions by translation and runs); `just docs-reference` brings the new fields
  into `document-json.md` and the join rule into `translation-checks.md`.
- DEV-011's local choices: the pack's keys for stretches reuse the page answer's
  names (`styles`, `prompt_styles`, `value_styles`, `option_styles`) and a key
  is left out when its text has no runs, as request lines do; a figure's
  description gets no stretches, since it is not printed; the proposer's
  instructions also ask that a field holding a style's or fill's meaning say
  which one in its description, so projection can fill it; the mapper's
  instructions describe the stretches and fills through `_PACK_FIELDS` and get
  no "Styles and fills" paragraph, since the mapper makes no fields.
- For Tester (DEV-011): `unit_line` now needs `styles`; the pack's lines for a
  styled `document.json` carry stretches and fills; the outline's text form is
  unchanged.
- For Documenter (DEV-011): the domain schema guide (what the evidence pack
  shows, and that a field may hold what a style or fill means);
  `just docs-reference` brings `TYPICAL_PACK_CHARS_PER_PAGE` into
  `cost-jsonl.md`.
- DEV-012's local choices: `container_fill` is the fill of the box the unit sits
  in, not of an outer box; the window keys reuse the evidence pack's; the
  projector's instructions tell it to cite the place whose style or fill gives a
  value, and that a copy or quote gives only printed text.
- For Tester (DEV-012): `window_request` now needs `fills`; a styled
  `document.json` gives windows with stretches, `fill` and `container_fill`;
  every window's text hash changes for a styled document, so its answer is asked
  for again.
- For Documenter (DEV-012): the projection guide (what a window shows, and that
  a field may take its value from a style or fill).
- DEV-013's local choices: a quote is matched only under the whitespace-free
  form, as the design names, so a quote that passes the `verbatim` check only in
  its comparison form (list markers dropped inside it) has no runs; a list
  entry's marker in the printed lines has no style; a copy of a place with
  several texts, such as a form field, joins their runs as the copy joins the
  texts; a place's holders are the cell it is and the boxes holding its unit, so
  a row or a whole table has only boxes.
- Names approved at the go-aheads of DEV-007 to DEV-013: the hints
  `styles_differ` and `fills_differ`; `PlainText.plain_styles`,
  `PlainSent.styles` and `Text.plain_styles`;
  `TranslatedText.translation_styles`, `Text.translation_styles` and
  `Text.translation_plain_styles`; `unit_line`'s `styles` and the evidence
  pack's keys; the window key `container_fill`; and `DomainString.fill`,
  `styles`, `plain_styles`, `translation_styles` and `translation_plain_styles`.
- For Tester (DEV-013): `DomainString` needs the five new fields and `Place`
  needs `holders` in any hand-built data; `domain.json`'s strings carry runs and
  fills.
- For Documenter (DEV-013): the projection and outputs guides (a string's runs
  and fill, and a whole text's plain and translation runs);
  `just docs-reference` brings the fields into `domain-json.md`.
- Developer does not edit tests. Tests of replaced contracts (hand-built
  answers, page files and `Text` objects) fail until Tester updates them.
- First handoff to Tester, before the setting was added. Every step was `DONE`,
  each with its evidence above. The whole suite gave 220 passed, 341 failed and
  28 errors with the tests as they were, every failure a test of a contract this
  cycle replaced (the Tester notes per step list them: page answers and files,
  `Text` and its new fields, the stand-in's plain and translation replies, which
  need `plain_styles` and `translation_styles`, hand-built verifier corrections,
  `runs_from_pieces`'s `text`). Without `-n auto`, pytest stops at a collection
  error in `test_text_layer.py`, which builds `PageText` without `fills` and
  `styled_lines`. The scratch scripts named in the evidence were in the
  session's scratch folder and may be gone; each run is described in full above.
  No real run has been made: `AC-028` and `AC-029` need the user's go-ahead,
  since they spend the user's API keys.
- No step spends the user's API keys. `AC-028` and `AC-029` are real runs for
  verification and acceptance, each with the user's go-ahead. `AC-030` to
  `AC-032` are documentation, owned by Documenter.
- Recovery rerun (frame 1: Scoper owns it, `ResumeAt` `TESTING`, `RerunThrough`
  `DEVELOPING`). During testing the user asked for a switch that turns styled
  text extraction off. The scope adds `AC-035` to `AC-039` and the design adds
  build steps 9 to 11, which DEV-014 to DEV-016 follow. DEV-001 to DEV-013 stay
  `DONE`: their outcomes hold with the setting on, which is what each describes.
  New steps make a material change, so the plan went back to `PROPOSED`. The
  user asked for `AUTONOMOUS` mode at this rerun. When DEV-016 is done and
  Developer's full gate passes, Developer pops frame 1 and resumes `TESTING`.
- Names approved by the user for DEV-014 to DEV-016, with the plan: the setting
  `styles` (`Config.styles`, `styles: true` in the config file, `styles=True` in
  Python), the CLI flag `--styles` with short form `-st`, and the `styles` field
  of `PageContext`, `AssemblyInputs`, `PlainInputs`, `TranslationInputs`,
  `TranslationBatchInputs`, `ProposalInputs` and `WindowInputs`. The off-mode
  answer classes are new names too. Each class name becomes a `$defs` key in the
  answer schema that every off-mode request sends (checked with pydantic 2.14: a
  `title` in `model_config` does not change it), so names such as
  `UnstyledAnswerItem` would put the word "styled" in requests that are meant to
  carry nothing about styles. Developer proposes the prefix `TextOnly`
  (`TextOnlyAnswerContainer`, `TextOnlyAnswerEntry`, `TextOnlyAnswerField`,
  `TextOnlyAnswerFigure`, `TextOnlyAnswerTable`, `TextOnlyAnswerTableCell`,
  `TextOnlyAnswerItem`, `TextOnlyPageAnswer`, `TextOnlyVerifierVerdict`,
  `TextOnlyPlainText`, `TextOnlyPlainAnswer`, `TextOnlyPlainVerifierVerdict`,
  `TextOnlyTranslatedText`, `TextOnlyTranslationAnswer`,
  `TextOnlyTranslationVerifierVerdict`), each in the module of the class it
  extends. The user approved the `TextOnly` prefix.
- Checked for DEV-014 (pydantic 2.14.4): a hidden field typed
  `SkipJsonSchema[None]` alone rejects a value the model sends ("Input should be
  None"), so the hidden fields also drop any value before validation, as the
  design asks. With that, an off-mode answer is an instance of the styled class,
  its own dump leaves the hidden fields out, and a record field typed by the
  styled class dumps them as null.
- Second handoff to Tester, at the end of the recovery rerun. DEV-001 to DEV-016
  are `DONE`, each with its evidence above. With the setting off by default,
  many tests of the styled contract now need `styles=True` (a config setting, a
  `PageContext`, or an inputs record) to test what they meant to. Tests that
  build `PageContext`, `AssemblyInputs`, `PlainInputs`, `TranslationInputs`,
  `TranslationBatchInputs`, `ProposalInputs`, `WindowInputs` or `PlainBatch`
  must give `styles`. Tests that call `proposer_instructions`,
  `mapper_instructions`, `projector_instructions`, `simplifier_instructions` or
  `translator_instructions` must give `styles`. With the setting on, the
  stand-in's plain and translation replies need `plain_styles` and
  `translation_styles` (the scratch harness added them). Off mode needs no
  change there. The new behavior to cover is `AC-035` to `AC-037` and `AC-039`;
  `AC-038` is documentation.
- Recovery frame 1 (`IMPLEMENTATION`, owner Developer, `ResumeAt` `TESTING`):
  Tester's finding F-1 in
  `.standards/docs/verification/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec.md`.
  DEV-015 is reopened for the key fix, within its approved intent, so no new
  approval of the plan is needed. The other steps stay `DONE`: the four
  fingerprints that merge a whole inputs record add only `schema_version`, which
  no inputs record holds. The user switched the mode to `STEPWISE` for this
  recovery and kept the locked style `tony`. When the correction passes and the
  full gate holds, no rerun is needed: Developer pops frame 1 and resumes
  `TESTING`.
- Third handoff to Tester, at the end of recovery frame 1. DEV-001 to DEV-016
  are `DONE`; DEV-015's correction and its evidence are under DEV-015. Only the
  two key functions changed, so Tester's suspended full assessment resumes with
  the implementation now on `9aa7adb` plus that correction. The unrun checks
  from the verification report remain: the AC-026 smoke run (a PyPI download)
  and the AC-028 and AC-029 real runs, each needing the user's go-ahead.
- Recovery rerun (frame 1: Architect owns it, `ResumeAt` `TESTING`,
  `RerunThrough` `DEVELOPING`). Tester's F-2 and F-3 in
  `.standards/docs/verification/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec.md`
  went to Architect, whose design revision (`bd18366`) adds build step 12: one
  matcher for both hints, white as no fill, underlines PyMuPDF leaves unmarked,
  and the survey's, page extraction's and translation's 128,000 streamed output
  tokens with a 3,600-second wait. DEV-017 to DEV-020 follow it. DEV-001 to
  DEV-016 stay `DONE`: DEV-007's hints and DEV-006's fill copying are corrected
  by the new steps rather than reopened, since the rules they built to changed.
  The new steps are a material change, so the plan went back to `PROPOSED`. Mode
  stays `STEPWISE` and the locked style `tony`. When DEV-020 is done and the
  full gate holds, Developer pops frame 1 and resumes `TESTING`.
- New names for DEV-017 to DEV-020, approved by the user with the plan:
  `parse_fill` in `pydelity/styles.py` (replacing `extraction._fill`), the
  private constant `_LONE_END_REACH` in `extracting/text_layer.py`, and
  `ignore_events` in `providers/factory.py` (the moved `_ignore_events`). No
  setting, CLI option, field, hint, review issue or file is added or renamed.
- DEV-017's local choice: `fills_differ` matches the page's styled lines, as
  `styles_differ` does, and a cell still counts only lines whose center lies in
  its table's box, as built, so a line matched to a cell but printed outside its
  table measures nothing.
- For Tester and Reviewer (DEV-018): one false `styles_differ` remains on IMNCI
  page 27 of `pydelity-output/imnci_styles_openai`, recomputed without model
  requests. The figure's text holds `DIARRHOEA` twice, first bold italic in
  `Classify DIARRHOEA` and later bold. The stored bold `DIARRHOEA` line inside
  the figure matches the figure's text, which the design now lists, and the
  as-built alignment within that text places it on the first `DIARRHOEA`, so the
  hint says italic only in the answer. A line whose words a text holds twice can
  be placed on the wrong copy; the plan does not change the alignment.
- DEV-018's Gemini result: page 27's `fills_differ` for box `c03` in
  `pydelity-output/imnci_styles_gemini` is a true difference, also given before
  this step. The Classify DIARRHOEA column is printed grey (`#b2b2b2`) with
  white arrows on it, and Gemini gave the box `#ffffff`, now stored as null.
- For Tester and Reviewer (DEV-019): one false `styles_differ` appears on IMNCI
  page 53 of `pydelity-output/imnci_gemini` once the header's underline is
  measured. The stored line `in months & times per day` runs across two header
  cells, `Age\nin months` and `Approx. amount\n& times per day`, and neither
  holds half its runs of three characters. Entry 10 of item `010`,
  `Give Vitamin A supplements from the age of 6 months, 2 times per year.`,
  holds 10 of its 17, so the line is matched there and the hint says `months`
  and `times per` are underlined in the text layer but not in the answer. The
  header is underlined and the model left it plain, so the measurement is right
  and the text it is matched with is wrong. A short line split across cells can
  match an unrelated text that shares half its words; the plan does not change
  the matcher.
- For Tester (DEV-020): five tests assert the limits this step changed, and
  fail. `test_assembly_requests_stream_with_room_for_the_longest_answer` (both
  parameters) expects the earlier steps and translation unstreamed at 32,000.
  `test_an_assembly_answer_cut_off_part_way_is_recorded_and_asked_again_next_run`
  (both parameters) drops every streamed answer part way, which now stops the
  survey before the joiner is asked. In
  `test_the_survey_verifier_s_highest_cost_counts_the_pdf_and_stops_it_unsent`,
  the survey verifier's highest cost now counts 128,000 output tokens, so the
  `projected - pdf_usd <= max_cost` margin no longer holds.
- For Documenter (DEV-020): `guides/configuration.md` lists 32,000 for
  extraction, the survey and translation; `guides/models-and-providers.md` says
  only assembly, the domain schema and projection stream and gives the survey's
  900 seconds. `just docs-reference` brings the new defaults into
  `configuration.md`.
- Fourth handoff to Tester, at the end of recovery frame 1 (Architect's, for
  Tester's F-2 and F-3). DEV-017 to DEV-020 are `DONE` on `7ffd9d8` plus
  DEV-020's changes, with evidence under each step. Known limitations for Tester
  and Reviewer: the false `styles_differ` on IMNCI page 27
  (`imnci_styles_openai`) and page 53 (`imnci_gemini`) above, from the as-built
  matcher. The unrun checks from the verification report remain, each needing
  the user's go-ahead for real runs; the design keeps the AC-029 `imnci_gemini`
  run as made.
- Recovery rerun (frame 1: Architect owns it, from `REVIEWING_IMPLEMENTATION`,
  `ResumeAt` `REVIEWING_IMPLEMENTATION`, `RerunThrough` `TESTING`). Reviewer's
  findings
  `.standards/docs/reviews/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec/implementation.md#F-001`
  (two near-black text colors read as a colored stretch) and
  `.standards/docs/reviews/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec/implementation.md#F-002`
  (style and fill hints on OCR'd scans) went to Architect, whose design revision
  (`4effed4`) adds build step 13. DEV-021 and DEV-022 follow it. DEV-001 to
  DEV-020 stay `DONE`: the new steps add rules to the hints DEV-007, DEV-017 and
  DEV-019 built rather than undo what those steps describe. The new steps are a
  material change, so the plan went back to `PROPOSED`. Mode stays `STEPWISE`
  and the locked style `tony`. When DEV-022 is done and the full gate holds,
  Developer hands off forward to `TESTING` with frame 1 kept; the frame's owner
  set `RerunThrough` to `TESTING`, so Tester's gate closes it.
- New names for DEV-021 and DEV-022, approved by the user with the plan: the
  private constant `_NEAR_BLACK` in `pydelity/styles.py`; the field
  `PageText.measured`, the private constant `_DRAWN` and the private function
  `_mostly_drawn` in `extracting/text_layer.py`. No setting, CLI option, output
  field, hint, review issue or file is added or renamed. `PageText` is internal
  and is not written to any output file.
- For Tester (DEV-022): every `PageText(...)` in tests (`conftest.py`'s
  `no_page_text`, `test_validators.py`, `test_text_layer.py`,
  `test_extraction.py`) needs `measured`, and the hint tests that expect
  `styles_differ` or `fills_differ` need `measured=True`.
- Fifth handoff to Tester, in the rerun for recovery frame 1 (Architect's, for
  Reviewer's
  `.standards/docs/reviews/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec/implementation.md#F-001`
  and
  `.standards/docs/reviews/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec/implementation.md#F-002`).
  DEV-021 and DEV-022 are `DONE` on `4effed4` plus their uncommitted changes to
  `src/pydelity/styles.py`, `src/pydelity/extracting/text_layer.py` and
  `src/pydelity/extracting/validators.py`, with evidence under each step.
  DEV-001 to DEV-020 are unchanged. Tester's gate is the frame's
  `RerunThrough`, so Tester pops frame 1 and resumes `REVIEWING_IMPLEMENTATION`.
  The 11 `PageText(...)` constructions in tests need `measured` (38 tests fail
  and `ty` reports 11 diagnostics until then). The design's new technical
  acceptance criteria for `AC-006` are the near-black rule on `gpf_reading` and
  empty hints on a mostly invisible page; `ocr_pages.py`'s render-mode-3 page is
  one way to build such a page without an OCR engine. No real run is needed for
  build step 13, as the design says. Known limits from earlier handoffs stand:
  the false `styles_differ` on IMNCI page 27 (`imnci_styles_openai`) and page 53
  (`imnci_gemini`) from the as-built matcher.
