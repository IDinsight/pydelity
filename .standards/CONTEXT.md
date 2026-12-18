# Project Context

## Project Baseline

pydelity 0.10.0 is a typed Python library and CLI for turning arbitrary PDFs
into page files, a connected document and a populated, document-specific JSON
Schema with provenance. This brownfield baseline pairs the code at `66d4bf6`
with the nine open issues in the local `graveyard/decisions_and_backlog.md`. The
proposed approaches remain investigation leads.

The saved runs establish concrete outcomes. The code establishes which evidence
could reach a model. A missing input is reproducible even when the model
sometimes infers the right answer. A single answer cannot establish a failure
rate or the effect of changing a prompt or enabling verification.

## Stack and Tooling

- `pyproject.toml`, `uv.lock` and `.python-version` define a setuptools build,
  strict editable install and locked uv toolchain. Metadata permits Python
  ≥3.13. The supported and CI-tested versions are 3.13 and 3.14. Windows
  installation and use matter. PyMuPDF 2.x (locked 2.1) has platform wheel
  limits and an accepted AGPL license. The project is MIT.
- Typer, Pydantic v2, pydantic-settings, PydanticAI with Anthropic, Google and
  OpenAI extras, genai-prices, langcodes and loguru. Runtime dependencies have
  minimum versions, dev tools are pinned. Ruff uses 88 columns and NumPy
  docstrings, ty checks types and interrogate requires full docstring coverage.
  Markdown uses Prettier and markdownlint.
- `.github/workflows/` covers CI, TruffleHog, docs, release-please and package
  publication. `docs/src/content/docs/` has guides and generated reference
  material. `examples/` includes the walkthrough. Tooling also runs on branches
  without STANDARDS.

## Structure and Boundaries

Paths below are relative to `src/pydelity/` unless otherwise specified.

- `__init__.py`, `api.py` and `cli.py` expose async operations with synchronous
  wrappers and sync-only `load`. `config/loading.py` merges keyword arguments or
  CLI options over one optional JSON/YAML file over `config/schemas.py`
  defaults. Only the PDF is required. Page selections are one-based, persisted
  indexes zero-based.
- `pipeline/runner.py` (`_steps`, `_document_steps`, `run_estimate`, `load_run`)
  coordinates planning, pauses, spend checks, reuse, review and reporting. By
  default a run resumes, pauses for inspection after new work at defined
  boundaries, makes plain versions, and has styles, translation and verification
  off. `advanced.<step>.verify` overrides global `verify`. Step APIs run
  prerequisites without pauses. Partial extraction still surveys the whole PDF.
  Breaks and assembly require current files for every page.
- `surveying/` measures the PDF and builds the survey profile. `extracting/`
  reads pages. `verifying/` judges adjacent page breaks. `assembling/` builds
  `document.json`. `translating/` can add translations to it. `proposing/`
  proposes or maps a schema. `projecting/` fills it and reports coverage. Each
  step separates prompts, agents, transport, schemas and checks from
  orchestration. `review.py` and `report/` expose issues to users.

## Nearest Analogues

Test paths here are relative to `tests/pydelity/`.

- `extracting/rendering.py` and `extracting/llm.py:_content` already handle
  multiple labeled images, orientation and provider detail.
  `extracting/test_rendering.py`, `test_text_layer.py` and `test_extraction.py`
  cover worker isolation, grid alignment, crops, neighbors, guides, correction
  and reuse. `report/html.py:_item_box` and `_container_box` draw numbered HTML
  overlays on separately rendered displayed pages after extraction.
  `report/test_html.py` covers positioning, escaping, issue links and coverage.
- `verifying/prompts.py:item_line` retains field metadata and figure links.
  `assembling/test_chains.py` exercises placed and offered pictures, source
  cells in joined tables, continuing containers and section paths.
  `assembling/test_assembly.py` covers outline omissions, both outline forms and
  split chains. `verifying/test_verification.py` and `assembling/test_reruns.py`
  cover adjacent invalidation and independent answer reuse.
- `proposing/test_domain_schema.py` covers nested box mappings, verified
  proposals, edited schemas and style evidence. `projecting/test_projection.py`
  covers specific placement, heading context, position keys, window cuts, cited
  figures with missing descriptions, corrections and fills. Its
  `test_coverage_lists_a_cell_no_copy_cites_and_a_line_quoted_only_in_part`
  establishes the whole-table safeguard.
  `test_a_value_at_another_node_than_its_unit_s_is_kept_where_the_answer_puts_it`
  establishes that routing guidance does not enforce semantic placement.

## Commands

- `just install` syncs the locked environment and installs hooks. `just lint`
  regenerates reference docs, formats and checks code, Markdown and workflows.
  `just test` runs randomized parallel pytest, separate source doctests and
  branch coverage, then writes the badge. These recipes can change files.
- `just docs-reference` runs `scripts/generate_reference_docs.py`.
  `just docs-build` installs locked pnpm dependencies, builds the Astro site and
  checks links. `just build` replaces `dist/`, builds and checks distributions.
  CI also smoke-tests the installed wheel.
- `node .standards/bin/check.mjs` checks workflow consistency. It does not
  assess extraction quality.

## Conventions and Constraints

- The decisions file and saved request govern this work. Keep logic, prompts and
  outputs independent of PDF type, language, writing direction and provider.
  Document knowledge comes from the profile and step instructions. Models decide
  meaning, roles, links, order, grouping and schema. Code prepares evidence,
  checks consistency, copies content and tracks provenance. Measurements and
  survey hints may be wrong. Differences alone never retry or fail work.
- `utils/check_retries.py:RetryRule` retries strict and new failures within the
  check budget (normally two retries). Repeated non-strict decisions can stand.
  A final usable answer retains unresolved failures for review. Unusable output,
  refusal, token exhaustion and provider errors are distinct failure paths. An
  optional verifier uses the same step model and instructions for the step's
  work. Failed corrections do not displace the original. A break verifier
  independently judges the break without the first verdict.
- Keep printed content, continuation notes, same-role joins, caption links,
  nesting and each figure's independent identity. The preceding heading governs
  tables and figures in reading order. The document title may or may not head
  the outline. Styles and fills share one opt-in. Code derives offsets from
  exact pieces. Plain and translated variants attach to whole texts. User and
  edited schemas remain authoritative. Proposal names and descriptions default
  to English, enums and value keys come from print. A model may use position
  when no printed key distinguishes records.
- Pre-public policy explicitly allows incompatible outputs without aliases,
  migrations or legacy defaults. `PROBE_VERSION` and step `PROMPT_VERSION` stay
  at 1, `schema_versions.py` constants at `1.0`, including when version comments
  suggest bumping. A prompt-only or coverage-only change can therefore reuse old
  results. Fresh output folders or intentional overwrite are the recorded
  practice. Overwrite reaching schema can replace an edited proposal.
- User approval precedes introducing names for settings, flags, hints, issues,
  fields and paths. CLI options have short forms. Keep shipped material free of
  development history. New runtime dependencies start at the latest stable
  release when added. Conventional Commit squash titles drive releases. No AI
  attribution. Postponed work remains separate absent a real dependency. No live
  model calls without explicit approval.

## External Systems and Data

- `providers/factory.py` and `providers/profiles.py` pass provider-qualified IDs
  through. Step overrides take precedence over the global model and defaults
  (Claude Opus 5.5). Anthropic and Gemini API use prompted output. OpenAI
  Responses uses native output where supported, otherwise prompted.
  `projecting/agents.py` sets `strict=False` for both free-form outputs. No
  local model catalog, prices or per-model limit checks. SDK retries and
  timeouts are separate from answer checks.
- Survey, outline and schema normally send the original PDF, including to their
  verifiers. `providers/uploads.py:attach_pdf` reuses eligible `uploads.json`
  records by provider and hash. Recoverable upload failures fall back to inline
  PDF. A different step provider may receive a separate copy. Context overflow
  already has specific fallbacks for survey ranges, overlapping chain windows,
  and outline or schema text without the PDF
  (`assembling/llm.py:run_with_pdf_or_text`). Upload size rejection is a
  different failure. No general fallback makes arbitrarily long text fit.
- Page images travel inline. Provider uploads, prompt caches and local resume
  files have separate lifetimes. PDF transport elsewhere does not establish
  permission to expose obscured pixels in a page request. Stored lines, form
  hints, figure crops, answers, verifier problems, reviews and the local HTML
  report can contain document data. The saved runs and decisions file are
  gitignored, separate from approved test fixtures.

## Testing and Verification Baseline

- `tests/conftest.py` isolates credentials, endpoints and working folders.
  `tests/fixtures/mock_providers.py` supplies local SDK responses and request
  inspection. Self-checks use stand-ins or PydanticAI test models. Approved real
  public fixture PDFs are under 500 KB each with provenance in
  `tests/fixtures/pdfs/SOURCES.md`. Prior acceptance involved user review of
  real runs. Provider choice, spend approval and whether to retain the
  major-only review bar are user decisions for this cycle.
- Under `tests/pydelity/`, `providers/test_ledger_model.py` exercises Gemini
  across steps and verifiers, `providers/test_uploads.py` file handling,
  `assembling/test_assembly.py` mixed-provider streaming and
  `projecting/test_projection.py` OpenAI non-strict output.
  `costs/test_budget.py` covers overrides, unknown prices, images, cache reads,
  verifiers and concurrent reservations. `test_cli.py` checks estimate lines and
  prompts. `test_context_window.py`, `pipeline/test_runner.py` and `test_api.py`
  cover fallback, damage, reuse, style toggles and stale outputs. The OpenAI
  stand-in reports zero cache reads and writes. Existing provider examples using
  6.2 do not establish 6.3 billing.

## Relevant Existing Behavior

### Page evidence and persistence

`extracting/extraction.py:_extract_page` builds one `PageInput`. Both extraction
agents get the same upright JPEG and neighboring images (default one on either
side, configurable zero to two), with page labels, direction, rotation, repeated
lines, non-button widget hints, optional spelling guide and the survey's label
vocabulary. Neighbors are explicitly context only. A cache point follows the
images. `extracting/prompts.py:verify_page` adds the full proposed answer,
remaining failures and hint differences. `_kept_answer` accepts only a
correction passing all checks. Only then does `_page_items` resolve model refs
to positional IDs, convert grid boxes to displayed points and materialize
styles. `_write_page` writes rendered figure crops and the page JSON atomically
per file.

`PdfWorker` serializes PyMuPDF on one worker thread. `_render_upright`
composites the displayed page with the survey turn, fitting all provider
profiles up to 300 DPI. Breaks and chains share this rendering. Crops use a
separate clipped 200 DPI PNG with a 12 pt margin. `page_inputs` fingerprints PDF
hash, page context, model, settings, rendering and prompt version. Damaged
files, missing crops and enabling verification on unreviewed pages cause
re-extraction. Changed page bytes affect adjacent breaks and document reuse.
`request_sizes_before_survey` and `request_sizes` provide one image count shared
by extractor and verifier in `costs/budget.py:estimate_extraction`. They assume
identical image counts. More images also affect retries, cache prefixes,
concurrent memory, provider limits and request reservations.

### 1. Separately drawn overlays

All ten `handwritten` pages paint a 1240 × 1754 scan then opaque gray text, with
no annotation objects. The seven stored characters on each page are the
watermark. The probe calls that layer good, so it can enter the guide, yet
indexes 0–8 have `text_layer_mismatch`. Local pixel comparison found dark scan
pixels hidden under gray in both the contact table and the crossing answer.
Index 0 also has a slightly skewed placement extending outside the displayed
page. The backlog reports missing digits in all six numbers and a shortened
email. All six phone and email pairs in `p0000-007` match the corresponding
domain values exactly, propagating the extraction.

`extracting/text_layer.py:read_page_text` retains image rectangles for hints,
without sending embedded image bytes or paint order. The prompt makes the
visible image authoritative and forbids completing unseen text. Disabling
annotations would leave this overlay in place. A raw image can bypass
transforms, clipping, masks, later annotations or intentional concealment. No
inspected evidence path establishes intent or safe disclosure from image size,
repetition, paint order or absence of redaction annotations. Scans with changes
baked into the pixels have no analogous separate layer.

### 2. Box visibility

`check_boxes` checks four coordinates, positive extents and grid bounds with
five units of tolerance, plus non-strict identical item boxes.
`check_containers` checks references, cycles and containment.
`check_text_outside_box` is a hint for matching text items only and requires a
comparable layer (at least half the answer trigrams found). No check measures
the ink extent of a scanned table. In `handwritten`, `p0002-003` starts at y
601.2 pt, about 46 pt below the title. `p0007-024` ends at y 716.5 pt above the
last entries. Both passed the box checks. Verification was off.

The verifier already judges placement from numeric boxes and the unmarked image.
Its refs precede saved IDs. The answer grid is 0–1000 on each upright axis,
whereas `grid_box_to_points` inverse-rotates, clamps and rounds for the
displayed page. Malformed lengths can become full-page fallback boxes on save. A
visual comparison is sensitive to both rotations, overlaps, illegible labels,
invalid or duplicate refs, extra occlusion and preserving the unmarked source.
The HTML overlay never reaches the verifier.

### 3. Handwriting crossing boundaries

`_RULES_TEXT` asks for exact symbols, separate cells in reading order, visible
spans and null blanks. `AnswerTableCell` has text, spans and optional styling,
without a separate reading sequence across cells. `_table_problems` checks grid
consistency. `check_reading_order` compares item positions as a hint. Neither
can tell how a sentence traverses a rule. The overlay also crosses this answer.

In `handwritten`, `p0001-002` row 7 becomes `u-p0000-013/r12` after joining
pages. All three cell texts survive unchanged. The `written_answer` quote cites
`c1` and `c2` and includes the unchecked alternative, while both option booleans
survive correctly. `assembling/chains.py:check_atoms` accounts for each cell,
entry or whole item. Joins use references and separators, preserving kept text
except boundary whitespace. A chain that fails its checks stays split.
Projection checks quotes against printed lines in place order. Once strokes are
transcribed in cell order there is no independent line order to recover
downstream. The split is a model decision. Treating crossing writing as a merged
grid risks losing distinct marks, empty cells, spans and source citations.

### Schema and projection evidence

`proposing/prompts.py:evidence_pack` serializes outline nodes, document boxes,
flow and furniture with `assembling/prompts.py:unit_line`. Proposal, mapping and
their verifiers use the same pack. `printed` excludes generated descriptions and
LaTeX. `proposing/validators.py` checks proposals for supported structure,
printed keys and enums, verbatim fields, mapping and reach. Explicit schemas and
recognized edits are validated and mapped without rewriting their fields.
`schema_notes.json` records sections, parts and before-first-heading placement.

`projecting/places.py:make_windows` groups placed units by top-level section or
preamble. It cuts at headings and then between units using printed characters up
to half the output-token setting, never splitting one unit. Metadata and
descriptions do not count toward this cut. Context adds ancestor headings of the
first flow unit and furniture on represented pages. Separate furniture is placed
only by its own or a box entry, deduplicated by path and normalized text.
`projecting/prompts.py:window_request` sends JSON lines and a shared
schema-derived answer form. `projecting/llm.py:verify_window` gets the same
lines and form plus answer and failures. Neither sees PDF, crops, full notes,
translations or plain variants.

`answer_form` works on a copy, introducing a collision-free citation property
and copy/quote alternatives. `run_projection_checks` checks shape, places in the
window or context, non-root object citations and verbatim matches. Required
fields depend on record locality and shared headings. Node guidance is not a
semantic constraint. `projecting/merging.py` merges in window order by keys or
identifying citations across windows, preserves distinct same-answer records,
reports conflicts and validates the final value. Broader citations can affect
identity, order, provenance and shared fills even if text stays the same.

### 4. Figures inside table cells

`extracting/validators.py:_figure_cell_problem` validates a same-page table ref
and zero-based row and cell-list indexes, excluding positions covered by spans.
`images_dropped` deliberately remains a hint comparing image centers against
table and figure boxes. `assembling/chains.py:_placed_cells`, `_table` and
`_answer_table` carry valid placements to `UnitCell.figures` through copied or
joined sources. Chains can additionally assign offered unplaced pictures.
Figures remain independent units. The relationship is stored on the cell, with
no reverse link on `UnitFigure`.

The schema pack includes those IDs, though proposal rules exclude bookkeeping
IDs as domain fields. `projecting/prompts.py:_cell` sends place, text, spans and
optional styles/fill without the IDs. In `imnci` index 59, `u-p0059-002` row 1
links 2, 3, 3, 2 and 2 figures. All 13 units were together in
`section:u-p0050-001`. The proposed row schema holds cells without a figure
relationship. The domain has the table followed by 12 individually cited figure
blocks under `/sections/11/subsections/6/blocks`. The schema choice and the
request omission are separate limitations. Elsewhere a figure may fall outside a
table's window or placement. A referenced ID alone does not make a place
citable. Expanded domain columns can differ from source cell indexes.

### 5. Headings outside the outline

`assembling/prompts.py:_OUTLINE_RULES` and
`assembling/validators.py:check_headings` account for heading units once across
nodes and reasoned `outline.left_out`. `_outline_issues` reports omissions. A
heading left out remains content, distinct from `DocumentFile.left_out` repeats,
unmatched navigation and a section excluded by schema notes.
`assembling/chains.py:section_paths` gives a node its ancestors and subsequent
non-nodes the current path. `proposing/prompts.py:_outline_lines` lists nodes
and parents, omitting exclusion reasons. Only nodes require section entries and
cannot be parts. An omitted heading can have its own part.

Projection lines give role, immediate section if any, and placement when
applicable, without explicit membership or reasons. In `imnci` there are 192
nodes and 151 reasoned exclusions. Matching omitted IDs to verbatim heading
citations found 24 distinct section or subsection headings plus three block
headings. The latter illustrate why any use of that text is not itself an error.
The schema can legitimately organize content differently, including headings for
lists or tables.

### 6. Nested boxes

`assembling/chains.py:merge_containers` follows explicit break links, retaining
piece boxes and pages, and the first member's label, fill and mapped parent. A
joined unit uses its first item's container. The schema pack has parent, label,
pages and optional fill, without piece geometry.
`projecting/places.py:_unit_entry` routes an outline node by section, other
units by own part, nearest mapped enclosing box, then section or preamble.
`_box_entry` and `_box_holders` guard cycles. Holders inform fill resolution.
`projecting/prompts.py:_unit_line` shows only immediate container ID and
optional fill. Boxes are not citation places.

In `imnci` 90 of 182 containers are nested, holding 419 flow units directly.
`c-p0055-c01` spans indexes 55–56. `u-p0055-017` sits in child `c-p0055-c03`.
The subsequent `u-p0056-001` is excluded as a continuation title. Thus table
`u-p0056-002` belongs physically to the outer container but already has section
path ending in `u-p0055-017`. The domain places it under that heading and then
the continuation title. Both headings and the table share one window. Box
nesting and outline ancestry convey different information. Neither a page break
nor leaving a box resets the outline.

### 7. Coverage without words

- `document_places` creates unit, entry, row and cell places. `printed_texts`
  omits descriptions, checked state and non-text metadata.
  `projecting/merging.py:_resolve` distinguishes copies and quotes. Only whole
  single texts inherit plain and translated variants. `_object_citations`
  combines explicit references with direct verbatim citations and can fall back
  to children. An output object's citations do not prove which scalar a place
  supplied.
- `merge_answers` counts verbatim citations and object citations outside
  `_in_tables`. This deliberately excludes even exact record-level row and cell
  citations. `coverage_sections` and `_uncited` descend into touched parents,
  stop at covered places and skip untouched places with no texts.
  `_partly_cited` searches normalized words (letters, marks, numbers, ignoring
  entry markers) across cited strings and numbers for related places. Booleans
  contribute no words. Symbols can have text but no words. An ancestor quote may
  cover descendants without establishing every mark. Blank cells, missing
  figures and nonverbatim values are distinct cases.
- `handwritten` lists five uncited rows. Three are `u-p0001-004/r5`,
  `u-p0001-004/r7` and `u-p0004-004/r2`. Each of the 17 cell citations has a
  matching boolean, none enters the covering set. The other two rows are
  separate findings. All 60 description-only `imnci` figures have object
  citations. Removing their IDs only from the in-memory covering set still
  produced zero listed sections. The same run includes a field with no printed
  text and 61 textless cells.
- `projecting/schemas.py:CoveragePlace` distinguishes `left_out`, `not_placed`,
  `unknown_path`, `uncited` and `partly_cited`. Coverage follows flow
  placements. `projecting/projection.py:_section_uncited` excludes intentional
  schema omissions from review issues. `_window_uncited` separately checks
  whether an answer cites any own unit or part. These diagnostics feed the
  domain, coverage file, run review, public loader and
  `report/html.py:_coverage_tables`. They do not retry the model or prove
  semantic accuracy.

### 8. Form field types

`surveying/probe.py:_form_field` measures widgets. Extraction sends
positive-area non-button hints. `check_form_fields` compares names, counts and
values or states, without certifying type. `FieldItemType` distinguishes text,
checkbox, radio, choice and signature. A missing checked state for either mark
type fails content checks. Page files, break lines and
`assembling/chains.py:_field` preserve the type. Both
`assembling/prompts.py:_field_content` and
`projecting/prompts.py:_field_content` omit it and the fillable name, retaining
available prompt, value, options, checked flag and optional styling. The former
also serves outline text fallback.

`get_photo` has no PDF widgets. Index 6 nevertheless has two model-identified
signatures, both labeled `form_field`. `u-p0006-008` becomes a generic field at
`/annexure_1/blocks/19` and `u-p0006-011` supplies
`/annexure_1/declaration/signature_prompt`. The `get_photo_astra` and
`get_photo_gemini` page files also identify two signatures but differ in
text-field count. Those folders lack complete run records. The omission is
systematic, downstream inference varies. Checked state alone cannot express
single versus multiple selection. A type is metadata, without guaranteed printed
text or a destination in a supplied schema.

### 9. Astra and cost tracking

- `pyproject.toml` floors are
  `pydantic-ai-slim[anthropic,google,openai]>=2.81.0` and `genai-prices>=0.2.4`.
  Lock and local installation have 2.81.0 and 0.3.0. The installed
  `pydantic_ai/profiles/openai.py` gives 6.3 Astra generic schema support but
  lacks the specific reasoning and explicit cache breakpoint profile seen for
  6.2. The upstream releases identify
  [PydanticAI 2.82.0 model support](https://github.com/pydantic/pydantic-ai/releases/tag/v2.82.0)
  and
  [genai-prices 0.4.0 pricing](https://github.com/pydantic/genai-prices/releases/tag/v0.4.0).
  The [profile change](https://github.com/pydantic/pydantic-ai/pull/17394) also
  affects instruction placement and cache behavior. Existing request-body
  assumptions in mocks and mixed-provider settings are sensitive to library
  changes.
- `costs/pricing.py:price_usage` prices estimates by requested model using
  bundled data, with optional cache reads and no cache writes. `price_response`
  uses PydanticAI `response.cost()` with returned model and usage. Explicit
  `advanced.models` rates take precedence in both, including zero cache prices.
  `providers/ledger_model.py` records responses including retries and closed
  partial streams in `cost.jsonl`. `pipeline/runner.py:_estimate_cost` warns on
  unknown pending prices. `_cost` and `costs/ledger.py` count unknowns
  separately and sum known charges only. Existing ledger entries do not reprice
  on resume.
- `handwritten_indic_astra` matched `data/handwritten_indic.pdf`. All 14
  responses over six steps have null prices and sources, with `unpriced_model`,
  empty by-step spend and zero total. Local lookup and offline pricing of their
  counts also yielded unknown. The other three main logs cite genai-prices 0.4.0
  for Anthropic, so their environments cannot be inferred from this lock.
- The ledger totals 183,945 input tokens including 9,758 reads and 137,061
  writes, plus 12,942 output. Maximum request input was 22,564. Under
  [OpenAI Standard pricing](https://developers.openai.com/api/docs/models/gpt-6.3-astra)
  with 30-minute writes,
  [the upstream rates](https://github.com/pydantic/genai-prices/pull/1054) imply
  about USD 2.1892 across those counts. This is an offline comparison
  conditional on tier and retention. The ledger cannot establish the invoice.
  Rates can change with context length per request.
- `costs/budget.py:SpendGuard` considers prior folder spend and concurrent
  reservations. Unknown projected cost triggers the configured limit decision.
  CLI asks before spending and at most once to exceed a limit. Python needs
  explicit allowance. There is no default cap. `LedgerModel._upper_bound`
  estimates message, schema, PDF, image and previous response tokens plus
  maximum output. It shares the no-write pricing assumption, so it is not an
  exact billing ceiling. Projection assumes shared prefix reads after the
  initial concurrency group. Schema and early estimates deliberately approximate
  text and PDF sizes. Cache charges, retries and extra evidence can change spend
  independently of model price availability.

### Reuse across evidence changes

`proposing/domain_schema.py:plan_schema` keys answers on serialized pack hash,
model, settings, instructions, styles, prompt version, PDF or text form and
applicable schema hash. `projecting/projection.py:plan_projection` keys windows
on the user body excluding its first identifying line, answer form hash, model,
settings, instructions, styles and prompt version. Schema and projection can
review saved unverified answers. Their text hashes exclude plain versions and
translations. Projection estimates measure serialized windows once available,
whereas splitting uses printed characters. Changes outside the serialized
evidence can leave requests reusable.

Domain reuse depends on document bytes, notes fingerprint and ordered window
fingerprints. Coverage carries the domain fingerprint.
`pipeline/runner.py:_load_schema_notes` recomputes the pack hash and
`_load_domain` checks the linked document, notes and coverage. Evidence changes
can therefore invalidate downstream loads or paid work. A change to coverage
logic alone need not invalidate the saved pair.

## Known Unknowns

No inspected artifact establishes safe intent for arbitrary concealment, the
response to alternate evidence, or whether changed evidence alone would alter
any given domain schema or placement. The four full runs have no verification,
styles or translation. They cannot establish those outcomes or provider parity
after a dependency change. No live calls, upgrade or formal test run formed part
of this baseline.

## Evidence

- `AGENTS.md`, `graveyard/decisions_and_backlog.md`, `CHANGELOG.md`,
  `pyproject.toml`, `justfile`, `.github/workflows/ci.yml` and
  `docs/src/content/docs/guides/` (especially `models-and-providers.md`,
  `reruns.md`, `projection.md` and `costs.md`) ground choices and public
  behavior. Code and tests above establish current execution.
- Local source hashes matched `run.json` in
  `pydelity-output/{handwritten,handwritten_indic_astra,imnci,get_photo}/`. PDF
  display, paint order and placement were checked locally against page files.
  Rebuilding the four evidence packs and 26 projection window bodies matched
  stored hashes. Merging saved answers in memory reproduced each `domain.json`
  value and `domain_coverage.json` section list. The hashes cover
  application-level evidence, without establishing the provider's final
  rendering.
