# Project Context

## Project Baseline

- pydelity is an MIT-licensed Python library and CLI (`pydelity`) that turns a
  PDF into structured JSON with model calls through PydanticAI (Anthropic and
  OpenAI). Version 0.6.0 is released; branch `tz6/step6` is `main` at 0.6.0 plus
  the STANDARDS install commit `73c1122`.
- Built pipeline, in run order: survey (`pdf_survey.json`), page extraction
  (`pages/NNNN.json`), page-break verification (`page_breaks/NNNN-NNNN.json`),
  assembly (`document.json`), optional translation (into `document.json`), and
  the domain schema (`schema_proposed.json`, `schema_notes.json`, answer files
  in `schema/`). Every step writes `run.json`, `cost.jsonl` and `report.html`
  through the runner.
- Projection does not exist yet: no `projecting/` package, no `domain.json`, no
  coverage report and no code, docs or tests that mention projection. The domain
  schema is the last step.
- Workflow inputs for this cycle: `artifacts/next_cycle_inputs.md` (newer; holds
  user decisions, design rules, risks, observations and **Pushed to later
  steps**) and `artifacts/design_brief.md` (older; its "Step 6 (projection)
  design points", terminology and E18–E21 are the projection-specific parts).
  Where they disagree, `next_cycle_inputs.md` wins, and the brief's step 1–5
  points are history. Neither file holds acceptance conditions.
- Projection items pushed from earlier steps (`next_cycle_inputs.md`, **Pushed
  to later steps**): a pause after the domain schema before projection (and the
  estimate's matching rule); sending the domain schema to a provider as an
  output schema (strip or keep `x-` annotations, add citation fields, OpenAI
  strict-mode rewrite; Anthropic's native output rejects recursion and `anyOf`
  beside `type`, both allowed by the subset); placing each unit by the notes'
  most-specific-entry rule and keying `"x-key": "position"` arrays by the
  `document.json` places they cite; and the standard per-step settings
  (`advanced.<step>.model`, `effort`, `verify`, `instructions`).
- The outcome first scoped for projection (`next_cycle_inputs.md`, **Pipeline
  outcomes for step 6**): `domain.json` validates against the schema,
  `x-verbatim` strings match their cited items, cited IDs exist, objects get
  stable IDs from their key paths, arrays follow document order, conflicting
  values go on the review list, and a coverage report lists uncited content
  items, verbatim retries and merge conflicts. This is input for Scoper, not an
  accepted scope.

## Stack and Tooling

- Python `>=3.13` (`.python-version` 3.13; CI tests 3.13 and 3.14), src layout
  (`src/pydelity`), setuptools build, uv with a committed `uv.lock` and a strict
  editable install.
- Runtime dependencies (minimum versions in `pyproject.toml`): `genai-prices`,
  `langcodes`, `loguru`, `pydantic`, `pydantic-ai-slim[anthropic,openai]>=2.69`,
  `pydantic-settings[yaml]`, `pymupdf>=2.1`, `typer`. There is no JSON Schema
  validation library; the domain schema's checks validate the accepted keyword
  subset in code (`proposing/validators.py`).
- Dev tools pinned in the `dev` dependency group: pytest (+ pytest-cov,
  pytest-randomly, pytest-xdist), ruff, ty, interrogate, coverage, prek,
  detect-secrets, twine, zizmor, rust-just.
- Docs site: Astro Starlight under `docs/` (pnpm, Node 24.22.3 pinned by hand in
  hooks and `docs.yml`).
- Default model for every step, including the domain schema:
  `anthropic:claude-opus-5-5` (`providers/profiles.py`, `DEFAULT_*_MODEL`).
  Structured output: prompted on Anthropic, native on OpenAI where supported
  (`providers/factory.py::structured_output`).

## Structure and Boundaries

- `src/pydelity/<step>ing/` — one package per step (`surveying`, `extracting`,
  `verifying`, `assembling`, `translating`, `proposing`), each with `agents.py`,
  `llm.py`, `prompts.py`, `schemas.py`, `validators.py` beside the step module.
  Projection's package name per the inputs is `projecting/`.
- `src/pydelity/proposing/` — the domain schema step, projection's input
  producer: `domain_schema.py` (`resolve_schema_source`, `plan_schema`,
  `make_schema`, `SchemaPlan`, `SchemaSource`, file names
  `SCHEMA_NOTES_FILE_NAME`, `SCHEMA_PROPOSED_FILE_NAME`, `SCHEMA_FOLDER_NAME`),
  `schemas.py` (`SchemaNotesFile`, `SectionNote`, `PartNote`,
  `BeforeFirstHeadingAnswer`, answer files), `validators.py`
  (`ACCEPTED_KEYWORDS`, `OTHER_TEXT_SCHEMA`, `POSITION_KEY`, schema-node walking
  with `$ref` following, `check_*`, `canonical_sha256`), `prompts.py`
  (`evidence_pack`, `heading_paths`, `EvidencePack`, `PROMPT_VERSION = 1`).
- `src/pydelity/assembling/schemas.py` — `DocumentFile` (projection's main
  input): `units` (reading flow), `furniture`, `outline` (`OutlineNode` with
  `unit`/`parent`), `containers` (`DocumentContainer`), `decisions`, `left_out`,
  `markers`, `issues`, `assembly`, `translation`, `page_count`, `pdf_sha256`.
  `Unit` has `id`, `kind`, `role`, `label`, `pages`, `pieces` (`UnitPiece`:
  `item`, `page_index`, `bbox`, `container`, `entries`), `container`,
  `caption_of`, `section_path`, `section_path_text`, `joined`, `latex` and one
  content field: `text`, `entries` (`UnitEntry` with `id`, `level`, `marker`,
  `sources`, `text`), `table` (`UnitTable` of `UnitCell` with spans, `sources`,
  `figures`, `text`), `figure`, or `field`. Every string is a `Text` (`text`,
  `language`, `plain`, `translation`, `translation_plain`); `Source` gives
  `item`, `page_index`, `entry`, `row`, `cell`.
- `src/pydelity/assembling/llm.py` — shared request machinery the domain schema
  reuses: `StepModel` (step name and `concurrent_requests` derived from the
  settings class; the domain schema sends one request at a time), `run_agent`
  (streams for assembly and schema, maps refusals and token exhaustion to the
  step's error type), `run_with_pdf` (attaches the PDF by upload with inline
  fallback).
- `src/pydelity/pipeline/runner.py` — step sequencing (`_steps`,
  `_document_steps`, `_schema`), pause rules, the one-time cost estimate and
  spend question (`_ask_*_model`, `_estimate_cost`, `*_ahead`,
  `*_before_document`, `_planned_*_estimate`), review list assembly (`_review`),
  `run_pipeline`, per-step entry points (`run_schema_step` and others),
  `load_run` and `_load_schema_notes`. Step names: `survey`, `extraction`,
  `page_breaks`, `assembly`, `translation`, `schema` (`_TITLES`).
- `src/pydelity/pipeline/schemas.py` — `RunRecord`, `StepRecord`, `RunResult`
  (has `document` and `schema_notes`; nothing for projection yet).
- `src/pydelity/config/schemas.py` — `Config`, `AdvancedConfig`, one config
  class per step (`SchemaConfig` is the nearest), `Config.<step>_model` and
  `Config.verify_<step>` properties, `document_only`, `pause`, `verify`.
- `src/pydelity/costs/budget.py` — estimate constants and `estimate_<step>`
  functions (`estimate_schema`), `SpendGuard` and the `max_cost` check.
- `src/pydelity/review.py` — `StepName`, per-step check, hint and issue name
  literals, `IssueName`, `CheckFailure`, `ReviewIssue`; names here are part of
  the `run.json` contract.
- `src/pydelity/api.py` and `src/pydelity/__init__.py` — public sync/async pairs
  (`propose_schema`/`apropose_schema`, `run`/`arun`, …), `load`, and exported
  types and errors. `src/pydelity/cli.py` — one Typer command with long and
  short options.
- `src/pydelity/report/html.py` — `report.html`, with a domain schema section
  (`_schema_section`) and per-step issue placement.
- `src/pydelity/errors.py` — one error per step (`SchemaError`, `AssemblyError`,
  …), `ConfigError`, `ProviderError`, `OutputError`, `ExitCode`.
- `src/pydelity/schema_versions.py` — one `*_SCHEMA_VERSION` per output file.
- `scripts/generate_reference_docs.py` — generates
  `docs/src/content/docs/reference/` (per-file pages such as
  `schema-notes-json`, check pages such as `schema_checks_page`, CLI,
  configuration, Python API).
- `/Users/tzz/Projects/private/idi/KGForEdGlobal` — read-only reference. Its own
  projection is `backend/src/kgfeg/entries/create_kgs.py` (steps 3–9); its CAPS
  KG config `examples/funda_wande/config_english_curriculum.json` (E16) covers
  CAPS PDF pages 35–135 and is an expected hierarchy, not a parity target. It
  targets pydantic-ai 1.63.0 and PyMuPDF 1.26.7, so ported code needs updating.

## Nearest Analogues

- `proposing/` (the domain schema) — the closest step: reads `document.json`,
  makes one streamed request per document with the PDF attached, checks the
  answer in an output validator with `ModelRetry` up to `check_retries`, keeps
  the final answer with its failures listed, saves each accepted answer under
  `schema/` by fingerprint (`utils/answers.py`), writes outputs atomically
  (`utils/files.py`), reuses outputs whose fingerprint matches, supports an
  opt-in verifier whose correction is kept only when it passes every check
  (`assembling/agents.py::create_verifier_agent`), and turns kept failures and
  verifier problems into `ReviewIssue`s with `step="schema"`. Tests:
  `tests/pydelity/proposing/test_domain_schema.py` (requests, retries, both
  providers, sources, reuse, verifier) and `test_validators.py`. Projection
  differs in making many requests per document (windows), so it needs
  concurrency like assembly's.
- `assembling/` and `translating/` — the analogues for many concurrent requests
  per document: an `asyncio.Semaphore` of `concurrent_requests`
  (`assembling/assembly.py`), per-answer fingerprints and answer files so a
  rerun asks only about what changed, and batching. Translation shows a step
  that adds to an existing output's text without rerunning upstream steps.
- `assembling/assembly.py` "model points, code copies" — chain answers name page
  content by reference (`p0003-007`, `p0003-007.2`, `p0003-007/r2/c1`) and code
  copies text from page files. The brief's "pointer mode" for projection is the
  same idea.
- `proposing/prompts.py::evidence_pack` and `heading_paths` — render
  `document.json` as one JSON line per section, box, unit and furniture piece
  (texts as printed only), and give each outline section its printed heading
  path; `next_cycle_inputs.md` says projection's windows may build on them.

## Commands

- `just install` — `uv sync --locked` and install git hooks (prek).
- `just test` — pytest in parallel (xdist, random order, `--exitfirst`), then
  doctests in `src/`, then coverage report and `coverage_badge.svg`;
  `KEEP_GOING=1 just test` runs everything and writes `.cache/test-errors`.
  Rerun one order with `uv run pytest --randomly-seed=<seed>`.
- `just lint` — regenerate reference docs (`just docs-reference`), Prettier and
  markdownlint on Markdown, `ruff check --fix`, `ruff format`, `ty check` and
  `interrogate` on `scripts src tests`, and `zizmor` on workflows.
- `just docs-reference` —
  `uv run --locked python scripts/generate_reference_docs.py`.
- `just docs-build` — build the docs site and check its links.
- `just build` — build wheel and sdist, `twine check --strict`, and fail when
  the package description exceeds 512 characters.
- `node .standards/bin/check.mjs` — STANDARDS runtime check (only while
  STANDARDS is installed on the branch).

## Conventions and Constraints

- Document-type agnostic: no core logic, prompt, output field or default may
  assume a document type, language or writing direction; no hand-written
  per-document config, domain Pydantic class or language-specific word list.
  Document knowledge comes only from the survey's profile, the domain schema and
  each step's `instructions` (`next_cycle_inputs.md`, **Design rules**).
- Model decides, code keeps the books: code gathers inputs, checks answers and
  records provenance; the model points and code copies text where possible.
- Checks versus hints: hints compare with measured or surveyed facts, never send
  an answer back, and go on the review list unless a verifier accepted the
  answer; checks test the answer's own consistency and hard limits, may send it
  back within `check_retries`, and a final failing answer is kept and listed. A
  run stops only on an unusable answer (no valid format within retries, a
  refusal, used-up output tokens) or a provider error after retries.
- Each check sits where it can be enforced: Pydantic classes for shape,
  `<step>/validators.py` for code-decidable checks, the step's verifier for the
  rest. A verifier is a second request to the step's own model, on all of the
  step's work or none, and may return a full correction kept only when it passes
  every check.
- One structured-output mode per model (prompted on Anthropic, native on OpenAI
  where supported). No per-model limits are kept or checked; the provider
  enforces its own.
- Every Python function that measures, estimates or runs has an `a`-prefixed
  async twin; `load` stays sync. The CLI asks once before spending (`--yes`);
  Python never asks and uses `allow_over_max_cost`.
- PDF transport: provider file upload reused via `uploads.json`, inline only
  when the upload path fails.
- PyMuPDF is not thread-safe; steps call it on a worker thread (`PdfWorker`).
- No backwards compatibility: no aliases, deprecations, migrations or defaults
  for old files. `PROMPT_VERSION`s, `PROBE_VERSION` and every output
  `schema_version` stay at their first value (1 or `"1.0"`) even when content
  changes.
- Names of settings, CLI options, files and folders need the user's approval
  before the build step that creates them. Steps are folders named with an
  "-ing" word; outputs, logs and estimates name a step with a noun. Every CLI
  option has a short form; there is no `--quiet`.
- Shipped code, config, docstrings and docs never mention the development
  process (dates, DEV/AC IDs, cycles, STANDARDS roles, KGForEdGlobal, numbered
  steps such as "step 6").
- A new step adds its name to `StepName` and its check and issue names to
  `review.py`, names its agents in `cost.jsonl` (existing: `surveyor`,
  `extractor`, `judge`, `arbiter`, `joiner`, `outliner`, `simplifier`,
  `translator`, `proposer`, `mapper`, `verifier`), adds its estimate to
  `costs/budget.py`, its settings under `advanced.<step>`, a pause before it
  when it follows a step, its guide (docs sidebar in `docs/astro.config.mjs`)
  and its generated reference pages, and is named in `missing_page_files`'
  message and `RunResult`.
- Code style (repository-enforced): ruff with the rule families in
  `pyproject.toml`, max complexity 10, NumPy docstrings, 100% docstring coverage
  (interrogate, private and nested included), import sections with
  `# Standard Library` / `# Third Party Library` / `# Package Library` headings,
  `ty` type checking. `pyproject.toml` tables, keys and order-free lists stay
  alphabetical (its header comment); justfile recipes are alphabetical. Modules
  put constants first, then private definitions before public ones. Output
  models subclass a `_Output` base with `use_attribute_docstrings=True`; config
  models forbid extra keys.
- Further code conventions are in the user styles under
  `.standards/user-styles/<role>/tony.md` (copies in `artifacts/user-styles/`);
  each role loads its own only when the user selects it.
- Release: release-please reads the squash-merge title as a Conventional Commit
  (`feat:` minor, `fix:` patch). Commit messages carry no `Co-Authored-By` or
  other AI attribution. A new runtime dependency's minimum is its latest stable
  release on the day it is added.
- STANDARDS is not on every branch (`main` included), so scripts, recipes, hooks
  and CI must work without `.standards/`. STANDARDS is uninstalled before each
  merge to `main`.
- Working agreement from the inputs: Developer works `STEPWISE`, lists files
  before each build step and waits for review, ends each report with the next
  step's plan; the user makes commits; Developer does not edit tests. Real runs
  use the user's keys only with their go-ahead and record spend; fault injection
  lives in scratch scripts, never in pydelity code.

## External Systems and Data

- Providers: Anthropic and OpenAI through PydanticAI models wrapped in
  `LedgerModel` (`providers/ledger_model.py`), which records each request in
  `cost.jsonl` with `agent` and `target`. API keys come from environment
  variables (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY` via `ProviderEnv`); base URLs
  from `ANTHROPIC_BASE_URL`/`OPENAI_BASE_URL`.
- `schema_notes.json` (`SchemaNotesFile`, version `"1.0"`) — projection's second
  input: `domain_schema` (every annotation kept), `schema_source`
  (`proposed`/`edited`/`user`), `schema_file`, entries `sections`
  (`SectionNote`: `unit`, `heading_path`, `path` or `reason`),
  `before_first_heading`, `parts` (`PartNote`: `id`, `pages`, `heading_path`,
  `path`), `checks`, `issues`, `answer`, `verified`, `inputs` (with
  `evidence_sha256`) and `fingerprint`. Its docstring states the placement rule
  (own `parts` entry, else innermost box with an entry, else section, else
  `before_first_heading`). `load_run` returns notes only when
  `inputs.evidence_sha256` matches `evidence_pack(document).sha256`.
- Domain schema subset: `type`, `properties`, `required`, `additionalProperties`
  (only `false`), `items`, `enum`, `anyOf`, `$ref` (`#` or `#/$defs/<name>`),
  `$defs` (root only), `description`, plus `x-` annotations passed through
  untouched. `x-key` sits on every array of objects as a list of required item
  fields or `"position"`; `x-verbatim: true` only on strings. Proposals hold a
  root `other_text` array (`OTHER_TEXT_SCHEMA`); user schemas need not, and may
  use that name for another shape. Self-referencing `$ref` and `anyOf` beside
  `type` are allowed. The saved schema has no citation fields.
- IDs: items `p<NNNN>-<nnn>`, list entries `<item>.<k>`, containers
  `p<NNNN>-c<nn>`, units `u-` plus earliest item ID, unit entries
  `<unit id>.<k>` (such as `u-p0003-007.2`). IDs follow reading-order position
  and can change when a page is extracted again. Boxes are `[x0, y0, x1, y1]`
  points, origin top left. Page furniture has role `artifact`, contents pages
  `navigation`; captions name their target in `caption_of`.
- `extracting/text_layer.py` normalizes stored text for comparison (NFKC,
  case-folded, letters/marks/digits, character trigrams);
  `proposing/validators.py::_comparable` (NFKC, case fold, collapsed whitespace)
  is the enum comparison form.

## Testing and Verification Baseline

- Tests under `tests/pydelity/<package>/`, mirroring `src/pydelity/`; shared
  fixtures in `tests/conftest.py` and `tests/pydelity/conftest.py`. Every test
  runs with dummy API keys and base URLs pointed at a closed port; the
  `mock_providers` fixture starts `tests/fixtures/mock_providers.py`, a stand-in
  Anthropic and OpenAI server (streaming included) that routes canned answers by
  request text (for example `Domain schema proposal.` and
  `Domain schema mapping.`), and can inject refusals, output-limit stops and
  HTTP errors.
- Canned answers exist only for `irs_form_1040a_1965_scan` (one file per step
  under `tests/fixtures/*_answers/`, `schema_answers/` for the domain schema); a
  new step needs canned answers for the PDFs it tests. Without one, the stand-in
  proposes a schema holding only `other_text` with every section mapped to it.
  Continuations across breaks are in `irs_w9_instructions.pdf` and
  `caps_english_hl_pages_28_35.pdf`. Test PDFs are approved real documents under
  500 KB, listed in `tests/fixtures/pdfs/SOURCES.md`.
- Marker `costs-money` exists for tests calling a paid API; strict config and
  markers; `xfail_strict`. Doctests in `src/` run as a separate session.
- CI (`.github/workflows/ci.yml`): `just install`, prek on all files,
  `just lint` then fail on any changed or untracked generated reference page,
  `just test` and fail when `coverage_badge.svg` changes, `just build` and a
  wheel smoke test (`scripts/smoke_installed_wheel.py`). "Lint and test" and
  "TruffleHog secret scan" are required on `main`.
- Acceptance pattern so far: the user's review of real runs on PDFs of their
  choice, cost reported without a target; later steps accepted on Anthropic runs
  with mocked tests proving OpenAI requests work.

## Relevant Existing Behavior

- Run order and stopping: `run_pipeline` runs every step by default;
  `document_only` ends after `document.json` (translated when `translate_to` is
  set). The domain schema's source is resolved before `run.json` is written and
  before any request. With `pause` on, a run stops before the domain schema when
  assembly asked for a decision, chain or outline, or translation made new
  translations; there is no pause after the domain schema today, and the
  estimate's "pause before a step" rule has no case after it.
- `_steps` builds the step list ending with `schema`; `_document_steps` runs
  assembly, translation and the schema; `_schema` skips when there is no current
  `document.json`. The step that makes the run's first request makes the single
  estimate, covering every following step that runs without a pause.
- Domain schema reuse: notes reused when fingerprint, source and schema file
  match, `overwrite` is off and the verifier state fits; otherwise a saved
  answer with a matching fingerprint is written out again with no request. An
  edited `schema_proposed.json` becomes the user's schema (`edited`); a user or
  edited schema failing `keywords`, `keys` or `verbatim` raises `ConfigError`
  before any request. `overwrite` removes pydelity's own `schema_proposed.json`
  and empties `schema/` before asking.
- Domain schema requests stream with `max_output_tokens` 128,000 and
  `request_timeout_seconds` 3,600 by default; `max_cost` holds each request's
  input plus `max_output_tokens` of output until its answer is recorded.
- Schemas and notes are not guaranteed clean: a proposal still failing checks is
  kept and listed; user schemas may key by unprinted fields, leave record types
  unreached and lack `other_text`. `document.json` is not guaranteed clean
  either (`chain_split`, `verdict_not_applied`, null plain versions or
  translations, faults kept from page files and verdicts); read `issues` and
  `checks` rather than assume the shape.
- `RunResult.schema_notes` is the last output a run returns; `load` returns
  `document` and `schema_notes` only when they match the upstream files.
- `report.html` lists review issues per step and has a domain schema section
  (source, schema, where the content goes); `run.json` lists every step's review
  issues.

## Known Unknowns

- Which providers step 6's acceptance runs use, and whether its reviews keep the
  major-issues-only bar; `next_cycle_inputs.md` says to ask the user (Scoper's
  question).
- No real answer near 128,000 output tokens has been measured, so how long a
  streamed answer of that size takes is unknown; relevant if projection streams
  large answers.
- Real-run cost and size data for anything like projection exist only from
  KGForEdGlobal (E18, E21: about 55–60 windows on CAPS); pydelity has no
  measurement.

## Evidence

- `artifacts/next_cycle_inputs.md`, `artifacts/design_brief.md` — request
  inputs, decisions, design rules, risks and pushed items.
- `pyproject.toml`, `justfile`, `.python-version`, `.github/workflows/ci.yml`,
  `docs/astro.config.mjs` — stack, commands, CI and docs structure.
- `src/pydelity/proposing/{domain_schema,schemas,validators,prompts,llm,agents}.py`
  — the domain schema step and `schema_notes.json`.
- `src/pydelity/assembling/{schemas,llm}.py` — `document.json` and shared
  request machinery.
- `src/pydelity/pipeline/{runner,schemas}.py`, `src/pydelity/config/schemas.py`,
  `src/pydelity/costs/budget.py`, `src/pydelity/review.py`,
  `src/pydelity/api.py`, `src/pydelity/__init__.py`, `src/pydelity/cli.py`,
  `src/pydelity/errors.py`, `src/pydelity/schema_versions.py`,
  `src/pydelity/providers/{factory,profiles}.py`, `src/pydelity/report/html.py`
  — wiring a new step touches.
- `tests/conftest.py`, `tests/fixtures/mock_providers.py`,
  `tests/pydelity/proposing/` — test approach.
- `scripts/generate_reference_docs.py` — generated reference pages.
- `git log` (`edc0852` step 5 merge, `de7781d` release 0.6.0, `73c1122`
  STANDARDS install) — branch baseline.
- Grep of `src/`, `docs/` and `README.md` for `projection`, `domain.json` and
  `coverage report` — no existing projection code or docs.
