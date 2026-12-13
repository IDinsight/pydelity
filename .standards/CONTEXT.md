# Project Context

## Project Baseline

- pydelity is a Python library and CLI (`pydelity <pdf>`) that turns a PDF into
  structured JSON with Anthropic or OpenAI models, in seven steps: survey
  (`pdf_survey.json`, `pdf_facts.json`), page extraction (`pages/NNNN.json`,
  `figures/`), page-break verification (`page_breaks/NNNN-NNNN.json`), assembly
  (`document.json`), optional translation, the domain schema
  (`schema_proposed.json`, `schema_notes.json`) and projection (`domain.json`,
  `domain_coverage.json`). Each step has an opt-in verifier. Every run writes
  `run.json`, `cost.jsonl` and `report.html`.
- Released version is 0.7.1 (`pyproject.toml`, `.release-please-manifest.json`,
  tag `v0.7.1`). No commit since `v0.7.1` touches `src/`, `tests/` or
  `pyproject.toml`; the branch `tz6/issues-to-fix` adds only
  `artifacts/issues_to_fix.md`. 0.7.0 added projection; 0.7.1 was docs only.
- The cycle's input is `artifacts/issues_to_fix.md`: 23 issues found in real
  runs, each with what was seen, a cause citing `file:line`, a proposed fix, any
  workaround, tests and a check. Every cited cause holds against the code; the
  issue-by-issue record, with drifted lines and extra facts, is under **Relevant
  Existing Behavior**.

## Stack and Tooling

- Python `>=3.13`; CI tests 3.13 and 3.14. Packaging with setuptools (`src/`
  layout), environments and locking with uv (`uv.lock`), tasks with `just`
  (`justfile`), git hooks with prek (`.pre-commit-config.yaml`).
- Runtime dependencies (minimum versions in `pyproject.toml`): pydantic,
  `pydantic-ai-slim[anthropic,openai]>=2.69.0`, `pydantic-settings[yaml]`,
  `pymupdf>=2.1` (AGPL, accepted), typer, loguru, langcodes, genai-prices.
- Dev tools pinned in `[dependency-groups].dev`: pytest (with pytest-xdist,
  pytest-randomly, pytest-cov), Ruff (lint and format, NumPy docstrings, McCabe
  10), ty, interrogate at 100% (every module, class and function, private and
  nested included, needs a docstring), zizmor, twine.
- Docs site: Astro in `docs/` with pnpm. Reference pages in
  `docs/src/content/docs/reference/` are generated from Pydantic models, field
  docstrings, check docstrings and constants by
  `scripts/generate_reference_docs.py`; CI fails when a generated page is stale
  or uncommitted. Guides live in `docs/src/content/docs/guides/`.

## Structure and Boundaries

- `src/pydelity/<step>/` — one folder per step, named with an "-ing" word:
  `surveying/`, `extracting/`, `verifying/` (page breaks), `assembling/`,
  `translating/`, `proposing/` (domain schema), `projecting/`. Each holds
  `agents.py`, `llm.py`, `prompts.py`, `schemas.py`, `validators.py` and the
  step's own module (`survey.py`, `extraction.py`, `verification.py`,
  `assembly.py`, `translation.py`, `domain_schema.py`, `projection.py`).
  `surveying/probe.py` measures PDF facts; `extracting/text_layer.py` reads and
  normalizes stored text; `assembling/chains.py` joins pieces across breaks;
  `projecting/merging.py` merges window answers.
- `src/pydelity/review.py` — every check, hint and issue name per step
  (`StepName`, `*CheckName`, `*HintName`, `*IssueName`).
- `src/pydelity/config/schemas.py` — `Config` and `advanced.<step>` settings
  (`SurveyConfig`, `ExtractionConfig`, `PageBreaksConfig`, `AssemblyConfig`,
  `TranslationConfig`, `SchemaConfig`, `ProjectionConfig`), each with
  `instructions`, `check_retries`, `model`, `effort`, `verify` and limits.
- `src/pydelity/schema_versions.py` — `schema_version` of every output file, all
  `"1.0"`.
- `src/pydelity/pipeline/runner.py`, `api.py`, `cli.py` — the run, the Python
  API (each function with an `a`-prefixed async twin) and the Typer CLI.
- `src/pydelity/report/html.py` — `report.html`.
- `artifacts/` — `design_brief.md` (history for steps 1–5),
  `next_cycle_inputs.md` (design rules, user decisions, risks, pushed-later
  work), `issues_to_fix.md` (this cycle's input), `user-styles/` (identical
  copies of `.standards/user-styles/`).

## Nearest Analogues

- Prompt-rule wording tests:
  `tests/pydelity/surveying/test_survey.py::test_both_survey_prompts_state_the_furniture_label_rule`
  and
  `tests/pydelity/extracting/test_extraction.py::test_both_page_prompts_say_an_item_s_kind_follows_the_rules_not_a_label`
  build both prompts (request and verifier) and assert a rule's text. No test
  asserts any `PROMPT_VERSION`.
- Extraction check that sends a page back: `_table_problems`
  (`extracting/validators.py:800`), reached from `check_content` through
  `_item_content_problems`; tested by
  `test_validators.py::test_content_check_finds_wrong_fields_for_the_kind_and_bad_table_grids`.
- Extraction hints, listed but never sent back: `check_text_dropped`
  (`extracting/validators.py:1520`), `check_form_fields` (`:1191`) and
  `images_dropped`, registered in `HINTS` (`:1564`). The user chose a hint over
  a retrying check for `images_dropped` (`next_cycle_inputs.md`).
- Page-break checks: `_continue_entry_problems` (`verifying/validators.py:670`)
  and `_join_field_problems` (`:1555`), tested in
  `tests/pydelity/verifying/test_validators.py` (for example
  `test_a_join_that_breaks_its_rules_fails_the_joins_check`).
- Projection checks: `run_projection_checks` (`projecting/validators.py:1757`:
  `shape`, `places`, `citations`, `verbatim`) retry through `ModelRetry`
  (`projecting/agents.py:190`) up to `advanced.projection.check_retries`.
  Post-merge issues (`values_differ`, `domain_invalid`, `window_uncited`) never
  send anything back. Merge tests are in
  `tests/pydelity/projecting/test_projection.py`.
- Domain schema checks: `run_proposal_checks` (`proposing/validators.py:1940`:
  keywords, keys, printed_keys, verbatim, enums, other_text, sections, parts,
  paths, reach); all may send a proposal back. The schema step and projection
  have no hints today; the survey and page extraction do (`SurveyHintName`,
  extraction `HINTS`).
- Survey probe text numbers: `_choose_text_numbers` (`surveying/probe.py:294`),
  tested in `tests/pydelity/surveying/test_probe.py`
  (`test_bookmarks_and_printed_page_numbers_are_read`,
  `test_a_damaged_page_label_tree_counts_as_no_labels`).

## Commands

- `just install` — create `.venv` from `uv.lock` and install the git hooks.
- `just lint` — regenerate the reference pages, then Markdown (Prettier,
  markdownlint), Python (`ruff check --fix`, `ruff format`, `ty check`,
  `interrogate`) and workflow (zizmor) linting. `just lint-python` runs only the
  Python part; `just docs-reference` only regenerates the reference pages.
- `just test` — pytest in parallel, then doctest examples in `src/`, then the
  coverage report; it rewrites `coverage_badge.svg`, which CI requires to be
  committed when it changes. `KEEP_GOING=1 just test` runs everything and writes
  failures to `.cache/test-errors`. A single file:
  `uv run --locked pytest tests/pydelity/<step>/test_<name>.py`.
- `just build` — wheel and sdist with metadata checks; CI also runs
  `scripts/smoke_installed_wheel.py` against a stand-in provider.
- Real runs: `pydelity <pdf> [--pages ...] [--overwrite] [--verbose]` with a
  config file holding `advanced.<step>.instructions`. They call paid provider
  APIs with the user's keys: the user must approve each one before it runs.

## Conventions and Constraints

- Design rules in `artifacts/next_cycle_inputs.md` ("Design rules"), which the
  user set and which still hold unless scoping changes them:
  - Document-type agnostic: no prompt, field or default may assume a document
    type, language or writing direction; no per-document config or word lists.
    Document-specific knowledge comes only from the survey's profile and each
    step's `instructions`.
  - Code's PDF measurements are hints. A hint compares the answer with what code
    measured and never sends an answer back or fails a run; it goes on the
    review list. A check tests the answer's own consistency and hard limits and
    may send it back within `check_retries`; a final failing answer is kept and
    listed. A run stops only on an unusable answer or a provider error.
  - Stored text is evidence, never the answer. Page extraction sends no stored
    text beyond the page's repeated lines and form field values. The extraction
    system prompt says the image alone decides what the text is
    (`extracting/prompts.py:220`–`222`), and
    `test_extraction.py::test_each_page_request_sends_its_page_between_its_neighbors_and_own_instructions`
    asserts no stored text lines are sent. Issue 2's proposed spelling guide,
    issue 3's stored-symbol option and issue 15's code-filled styles would
    change this rule; that is a scoping decision.
  - Each check sits where it can be enforced: Pydantic for shape,
    `<step>/validators.py` for what code decides, the verifier for what code
    cannot judge.
  - No backwards compatibility: no aliases, migrations or legacy defaults.
    "`PROBE_VERSION`, each `PROMPT_VERSION` and every output `schema_version`
    stay at their first value", so real runs after a change use new output
    folders or `--overwrite`.
  - Names of settings, CLI options, files and folders need the user's approval
    before the build step that creates them. Every CLI option has a short form.
  - Shipped code, config, docstrings and docs never mention the development
    process (dates, DEV/AC IDs, cycles, roles, KGForEdGlobal, numbered steps).
- The version rule conflicts with the code's own comments and docstring, as the
  user flagged for issue 22:
  - Each `PROMPT_VERSION` comment says to increase it whenever the prompt text
    changes (`extracting/prompts.py:244`, `assembling/prompts.py:278`,
    `surveying/prompts.py:162`, `verifying/prompts.py:53`); `projecting` and
    `proposing` say only that fingerprints cover it. `PROBE_VERSION`'s comment
    (`surveying/probe.py:118`) says to increase it when a measurement rule
    changes.
  - `schema_versions.py`'s docstring says adding fields raises the minor version
    and removing, renaming or redefining one raises the major version. Issue 22
    redefines `caption_of` in the page file and `document.json`.
  - All are at 1 or `"1.0"` today. Which rule holds for this cycle is a scoping
    decision.
- `pyproject.toml`: tables, keys and order-free lists stay alphabetical.
- Commit messages are Conventional Commits; a pull request's squash title is the
  release-please commit. No `Co-Authored-By` or other AI attribution
  (`next_cycle_inputs.md`, "Platform, release and repo").
- STANDARDS is not installed on every branch, `main` included: scripts, `just`
  recipes, hooks and CI must work without `.standards/`.
- Test PDFs are real public documents the user approves, each under 500 KB,
  described in `tests/fixtures/pdfs/SOURCES.md` with size and SHA-256.
- Working mode recorded in `next_cycle_inputs.md` ("Working with the user"):
  Developer works STEPWISE, lists files before each build step and waits, ends
  each step with the next step's plan, does not edit tests, and the user makes
  the commits. Self-checks use the stand-in provider and PydanticAI test models.

## External Systems and Data

- Providers: Anthropic (prompted structured output) and OpenAI (native output
  where supported), through PydanticAI; PDF uploads via each provider's file API
  recorded in `uploads.json`; every request priced into `cost.jsonl` (`costs/`).
  Agents named in `cost.jsonl` include `surveyor`, `extractor`, `judge`,
  `arbiter`, `joiner`, `outliner`, `simplifier`, `translator`, `proposer`,
  `mapper`, `projector` and `verifier`.
- Reuse: each output has a fingerprint over its inputs, the step's model,
  settings, instructions and `PROMPT_VERSION`, so a changed input reruns its own
  outputs and everything downstream. Fingerprints hold version numbers, not
  prompt text or code. A reused page file keeps the checks and hints saved with
  it (`extracting/extraction.py:766`), and projection returns its saved
  `domain.json` and coverage unless they are deleted (`projecting/projection.py`
  `make_projection`). So with the versions at 1, a prompt, check, hint, probe or
  merge change shows on a saved run only after `--overwrite`, a new output
  folder, or deleting that step's outputs. Deleting `domain.json` and
  `domain_coverage.json` re-merges from saved window answers with no request.
  Prompt versions: `surveying/prompts.py:164`, `extracting/prompts.py:246`,
  `verifying/prompts.py:56`, `assembling/prompts.py:281`,
  `translating/prompts.py:25`, `proposing/prompts.py:173`,
  `projecting/prompts.py:204`; `surveying/probe.py:120` holds `PROBE_VERSION`.
- Evidence for this cycle (gitignored, local only): PDFs in `data/` (8: the
  Afrikaans maths guide, CAPS English HL Grade 3, GPF maths, GPF reading, the
  Pulaar teacher's guide, IMNCI, Wolof maths, MoBayes) and
  `tests/fixtures/pdfs/` (10, tracked). Saved runs in
  `pydelity-output/<pdf name>/`, with older copies `caps_..._v1`, `_v2`,
  `imnci_v1` and `gpf_math_codes`. Per-PDF configs in
  `pydelity-output/<name>_config.yaml` hold `advanced.<step>.instructions` for
  these steps:
  - `afrikaans_config.yaml`: assembly, extraction, schema, survey
  - `caps_english_config.yaml`: extraction, projection
  - `gpf_math_config.yaml`: extraction
  - `gpf_reading_config.yaml`: schema
  - `imnci_config.yaml`: assembly, extraction, schema
  - `mobayes_config.yaml`: extraction, projection, survey
  - `pulaar_config.yaml`: assembly, extraction, projection, schema, survey
  - `wolof_math_config.yaml`: projection, schema

  Some of these instructions are the issues' workarounds, so a run made with
  them does not show the issue.

## Testing and Verification Baseline

- Tests in `tests/pydelity/<step>/` mirror the package, plus `test_api.py`,
  `test_cli.py`, `test_context_window.py`, `test_package.py` and
  `tests/examples/test_walkthrough.py`. Every model call is mocked; no test
  reaches a provider. The `costs-money` marker is defined and used by no test.
- `tests/fixtures/mock_providers.py` is a stand-in Anthropic and OpenAI server
  that routes answers by request text: `Page index <i> (`,
  `Page break between page indexes <i> and`,
  `Chain <unit id> across page indexes`,
  `Break to decide between page indexes <i> and`,
  `Outline of the document's headings.`, `Plain versions, batch`,
  `Translation into <tag>, batch`, `Domain schema proposal.`,
  `Domain schema mapping.`, `Projection window <id>.` and the verifier texts.
  Only `irs_form_1040a_1965_scan` has canned answer files (one per step under
  `tests/fixtures/*_answers/`).
- CI ("Lint and test", required on `main`): prek hooks, `just lint`, a check
  that nothing changed, `just test` on 3.13 and 3.14, the coverage-badge check,
  and the wheel build and smoke test on Linux, macOS and Windows.

## Relevant Existing Behavior

- Pushed-later items in `next_cycle_inputs.md` that the issues overlap, none
  built in the code:
  - "Snapping boxes to measured text (page extraction)" and "Two box rules for
    the page prompt" overlap issue 19. No box snapping exists in `src/`.
  - "Judging each page's stored text (page extraction)" overlaps issues 2 and 8.
    Today the probe rates each page's text `none`, `good` or `garbled`
    (`surveying/schemas.py:73`), and the text hints skip a page with no text
    layer, a garbled one, or one where fewer than half the answer's trigrams are
    found (`extracting/validators.py:1609`–`1631`, `_FOUND_SHARE = 0.5`).
  - "A stage that fixes review issues after each step" overlaps the issues that
    propose review hints. No such stage exists.
- `artifacts/next_cycle_inputs.md` is current only up to 0.6.0 except for
  "Pushed to later steps". The 0.7.0 commit (`47addd5`) changed only that
  section. Still stale: the title ("inputs for projection (step 6)"), the cycle
  list (ends at step 5), "What step 6 builds on", "Pipeline outcomes for step
  6", the agent list and stand-in routes (no `projector` or projection route),
  and the questions to ask "for step 6". No projection user decisions are
  recorded there. Under "Pushed to later steps", the pause after the domain
  schema, the projection settings, chain windows and the long-PDF survey are
  built in 0.7.0 (`ProjectionConfig`, `assembling/llm.py` `join_in_windows`,
  `ProviderError.context_window_exceeded`) but still listed. The projection
  cycle's records live only in git history (pull request 42's branch).
- Issue causes against the code (paths under `src/pydelity/`). Every cause
  holds; only the differences from the issue text and facts it leaves out are
  listed. Tests named are the nearest existing ones; "no test" means none covers
  the case.
  - **1** (projection merge): holds. `_emit` sorts at
    `projecting/merging.py:644` via `_sorted` (`:1477`); `_ordering_unit`
    (`:1143`) returns `(1, ())` for any `_Plain` (null, number, bool) or nested
    array, and for an object or string with no places, before reading a null's
    holder citations. Cited items key on the reading position of the unit
    holding their earliest ordering place, so every cell of one table shares a
    key and keeps list order only through the stable sort. "Merge order" is not
    stored; it is the list order when `_sorted` runs. The docstring rule is at
    `:61`–`62`. The `_combined` example holds (`:400`): the second given null
    matches the first appended one; duplicates already in the kept array
    survive. No test has a null or uncited item inside an array.
  - **2** (hooked letters): holds. `comparison_form` is at
    `extracting/text_layer.py:137` (line 39 is `_KEPT_CATEGORIES`); hyphen and
    en dash are both `Pd` and drop out. `_page_text`
    (`extracting/prompts.py:361`) sends the page index, direction and rotation,
    repeated lines with the survey's stored text and non-button form fields;
    neighboring page images go too (`neighbor_pages` 1). `_FOUND_SHARE = 0.5`
    (`extracting/validators.py:83`), `_MIN_TRIGRAMS = 3`. No config switch
    exists near it. `PageContext.text_quality` is read only by the hints.
  - **3** (circle as O): holds as for 2. `comparison_form` also drops `So`, so ○
    and 🔾 vanish from the comparison while an answer's "O" becomes "o".
  - **4** (notation): holds. `extracting/prompts.py:146`–`149` says transcribe
    exactly; no rule mentions superscripts, subscripts or symbols. `latex` is
    allowed only on formula items (`extracting/validators.py:97`). NFKC turns
    "8²" into "82", so hints still match.
  - **5** (two box forms): holds. The cited `extracting/validators.py:1371` is
    the `CHECKS` dict; the table check is `_table_problems` (`:800`), which
    checks rows, spans, equal widths, `header_rows` and empty tables, never what
    a cell's text holds. Prompt rule at `extracting/prompts.py:193`–`199`.
  - **6** (required field): holds. `shape` leaves `required` to the merge
    (`projecting/validators.py:38`; code `_required_problems` `:1124`, `:1158`).
    `empty_values` (`:1660`, helper `_empty_value` `:811`) tries null, `[]`,
    then empty objects, never a string. `domain_invalid` is built at
    `projecting/merging.py:1773`; nothing after the merge sends a window back.
  - **7** (bulleted cell): holds (`projecting/prompts.py:146`; quote marker rule
    `:190`–`198`; `_drop_marker` `projecting/validators.py:724` drops a marker
    at every line start, cells included). No test checks the projection prompt
    text.
  - **8** (doubled lines): holds. `read_lines` (`extracting/text_layer.py:165`)
    joins pieces of one visual line and drops blank lines, nothing else;
    `_unmatched` (`extracting/validators.py:829`) uses a multiset difference. No
    test has a doubled line. No version constant covers `text_layer.py`.
  - **9** (paired languages): holds (`proposing/prompts.py:507`–`511`; merge by
    identifying places in `projecting/merging.py` `_identify` `:818`,
    `_place_group` `:1201`). Windows are one per top-level outline section (or
    `before_first_heading`), cut before subsection headings when over half of
    `max_output_tokens` (`projecting/places.py` `make_windows` `:795`,
    `_top_section` `:604`, `_cut` `:315`).
  - **10** (left-out section): holds; wording at
    `proposing/prompts.py:129`–`130`. `_entry_problem`
    (`proposing/validators.py:403`) rejects only a missing, doubled or blank
    reason. A left-out section shows only as `left_out` in
    `domain_coverage.json`.
  - **11** (empty cells, spans): holds. No schema prompt rule or check covers
    cells; `_cell` sends `col_span`/`row_span`
    (`projecting/prompts.py:227`–`228`) with no rule; projection has no
    row-width check; a verbatim copy or quote cannot be empty
    (`projecting/validators.py` `_verbatim_problem` `:1362`, `_quote_problem`
    `:1052`).
  - **12** (coverage): holds (`projecting/merging.py:1558`). A record's own
    citations cover every row and cell of a table it cites.
    `CoveragePlace.reason` is `left_out`, `not_placed`, `unknown_path` or
    `uncited` (`projecting/schemas.py:49`); no "partly covered" exists.
  - **13** (mixed-language cell): holds; the quote rule is `_quote_problem` at
    `projecting/validators.py:1027` (code `:1060`–`1066`). Nothing checks a
    value's language.
  - **14** (survey page numbers): holds. `_number_candidates`
    (`surveying/probe.py:887`, bands `BAND_SHARE = 0.1`) and
    `_choose_text_numbers` (`:294`): candidates group by
    `(style, value − index)` with no minimum agreement, so a lone page keeps its
    candidate. Behind `PROBE_VERSION` (`:120`), which feeds the facts and survey
    fingerprints.
  - **15** (formatting): holds. No style field on extraction or assembly models;
    `text_layer.py:110` and `probe.py:821` keep only each span's text;
    `get_drawings` is never called. No test exists.
  - **16** (form prompts): holds (`proposing/prompts.py:479`–`481`;
    `check_sections` `:1600`, `check_reach` `:1514`, `check_parts` `:1343`;
    `_window_uncited` `projecting/projection.py:600` returns nothing once any
    place in the window is cited).
  - **17** (paragraphs and lists split): holds; prompt text starts at
    `proposing/prompts.py:478`. Each array is sorted alone (`_sorted`).
  - **18** (lead-in merged into entry): holds (`verifying/prompts.py:89`–`91`,
    `:124`–`134`; `_continue_entry_problems` `verifying/validators.py:670`;
    `_answer_entry` marker from first source `assembling/chains.py:303`–`307`).
    No test covers a text-to-entry join.
  - **19** (boxes, crops, regions): holds. Boxes are only scaled and clamped
    (`extracting/extraction.py:736` `_points_box`); `_box_problem`
    (`extracting/validators.py:232`) checks order and range; `_crop_box`
    (`extraction.py:217`) and `_render_crop` (`extracting/rendering.py:101`) add
    no margin. Survey regions: `surveying/prompts.py:108`–`110`,
    `_region_failures` (`surveying/validators.py:373`); only the report reads
    them (`report/html.py:1892`, `:1964`). No per-character or per-word boxes
    exist; the finest boxed unit is a probe line (`surveying/probe.py`
    `line_boxes` `:1613`).
  - **20** (hidden signature field): holds; the filter is at
    `extracting/validators.py:1191` (a hint) and in `_page_text`.
    `FormField.bbox` (`surveying/schemas.py:153`) is in points; the probe
    applies no size filter. The gazette's `Signature1` box was read as
    `[0, 842, 0, 842]`.
  - **21** (continuation notes): holds, except that the page-index sentence is
    in the general `_CONVENTIONS` paragraph (`surveying/prompts.py:25`–`28`),
    not beside one field. Notes are free `list[str]` and no check reads them.
    `survey_hints` (`verifying/prompts.py:528`) is also used by assembly
    (`assembling/prompts.py:767`).
  - **22** (`caption_of`): holds. Readers: `extracting/extraction.py:443`,
    `extracting/validators.py:1010`, `verifying/prompts.py:367`,
    `assembling/chains.py:3151`, `assembling/prompts.py:1170`,
    `projecting/prompts.py:412`, `report/html.py:1560`, `:2975`; writers the
    issue leaves out: `assembling/chains.py:412`, `:996`. The type shows in
    `AnswerItem`, `Item`, the verifier's corrected items, `Unit`, the generated
    `page-json.md` and `document-json.md`, and the hand-written
    `guides/assembly.md`. The verifying and projecting prompts also send
    `caption_of`, beside the two `PROMPT_VERSION`s the issue names. No test
    covers `link_captions` or a non-null caption in the later prompts or report.
  - **23** (`new_entry` retries): holds, with two qualifiers. Besides the
    general null rule (`verifying/prompts.py:101`–`102`), the "Pieces" paragraph
    (`:81`–`83`) tells the model to set `earlier_entry`/`later_entry` whenever
    an end is a list entry, for every join. A `new_entry` may also end in a text
    item (`:93`–`94`). `_join_field_problems` is at
    `verifying/validators.py:1555`. A verdict file keeps only the accepted
    verdict's failures (`verifying/llm.py:279`).
- Settled by the user, not to reopen: tables and figures stay under the heading
  before them in reading order; whether the document title heads the whole
  outline varies by run and both outlines are fine; for issue 22, `caption_of`
  becomes a list of refs, not a caption pointing at a box.

## Known Unknowns

- The issues' "Seen" counts and saved-run facts were not recounted; they rest on
  the saved outputs in `pydelity-output/`. PDF facts the issues state, such as
  issue 3's doubled circles and issue 4's superscripts stored as plain digits,
  were not checked; issue 20's signature box was.
- Issue 23's cause is inferred, since rejected first verdicts are not saved. The
  "Pieces" paragraph makes it likelier, but only a verbose real run would show
  it, and real runs need the user's approval.
- Which providers this cycle's real runs use, and whether reviews keep the
  "major issues only" bar, are open: `next_cycle_inputs.md` asks both for each
  step.

## Evidence

- `git log v0.7.1..HEAD -- src tests pyproject.toml` (empty) — code unchanged
  since 0.7.1.
- `git show 47addd5 -- artifacts/next_cycle_inputs.md` — the 0.7.0 edits to the
  inputs file.
- `grep -rn "^PROMPT_VERSION\|^PROBE_VERSION" src/pydelity` and
  `src/pydelity/schema_versions.py` — version constants and their comments.
- `pyproject.toml`, `justfile`, `.github/workflows/ci.yml`,
  `docs/src/content/docs/contributing/development.md` — tooling and commands.
- `tests/fixtures/mock_providers.py`, `tests/fixtures/pdfs/SOURCES.md` — test
  stand-ins and fixtures.
- `pydelity-output/*_config.yaml` — which steps carry instructions per PDF.
- `src/pydelity/` at the paths cited per issue above — read against each issue's
  cause; key lines re-read for issues 1, 5, 10 and 23.
