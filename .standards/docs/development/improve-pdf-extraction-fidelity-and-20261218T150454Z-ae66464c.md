<!-- STANDARDS
Artifact: DEVELOPMENT
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Development Plan

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `Mode`:
`STEPWISE` `User Style`: `tony` `User Style Locked`: `true` `Status`:
`IN_PROGRESS` `Verification Cadence`: `AFTER_IMPLEMENTATION`
`Current Increment`: `NONE`

## Implementation Contract

- `Scope`:
  `.standards/docs/scope/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md`
- `Architecture`:
  `.standards/docs/specs/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md`
- `Request`:
  `Preserve PDF evidence through cited domain values across the nine open issues. Bind recovery to explicit PDF permission, show accurate coverage and account for Astra and mixed-provider spend.`

## Build Steps

### DEV-001 — Enable Astra through the upstream packages

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`:
`AC-022, AC-023, AC-024, AC-031, AC-033`

**Goal**

Raise `pydantic-ai-slim[anthropic,google,openai]` to ≥2.82.0 and `genai-prices`
to ≥0.4.0. Regenerate the lock with only the necessary resolution changes. Adapt
existing provider calls where the resolved SDK requires it.

**Affected Area**

`pyproject.toml`, `uv.lock`, `providers/` and affected agent or transport calls.
No new names.

**Expected Outcome**

The locked install recognizes `openai:gpt-6.3-astra` and prices it offline. All
seven steps and their verifiers keep their configured model, instructions,
effort, streaming, detail, cache points and output mode. Preserve prompted
Anthropic and Gemini API, native OpenAI where supported with prompted fallback
and both free-form outputs with `strict=False`.

**Self-Check**

Ran from the repository root on macOS with Python 3.13.9 and uv 0.13.8. Assessed
`46966f1` plus the following uncommitted implementation files, identified by
SHA-256.

- `pyproject.toml` —
  `b1e10d4510b12dbf59261ed859db1d9a1b8669fab7995329504bc66d6e299a7a`
- `uv.lock` — `deeeb0fdfe09fab4cc6e09f233072fb37124cb499c0d2a0c2e0dcc46a2f28943`

`uv lock`, `uv lock --check`, `uv sync --locked` and `uv pip check` passed. The
two new floors resolved to 2.82.0 and 0.4.0 respectively. PydanticAI requires
the matching `pydantic-graph` 2.82.0 and OpenAI ≥3.67.0 and <4. The lock
selected `openai` 3.73.0 in place of 3.53.0. No other package version changed.
No provider code changes were needed.

- `uv run --locked pytest -q -n 4 -m 'not costs-money' tests/pydelity/providers/test_ledger_model.py tests/pydelity/providers/test_uploads.py tests/pydelity/assembling/test_assembly.py::test_every_request_but_page_breaks_streams_with_room_for_the_longest_answer tests/pydelity/projecting/test_projection.py::test_projection_asks_openai_for_its_answers_with_strict_mode_off tests/pydelity/test_context_window.py`
  passed 35 checks. These are included in the full run below.
- `uv run --locked pytest -q -n 4 -m 'not costs-money' --tb=short tests` passed
  652 tests.
  `uv run --locked pytest -q -m 'not costs-money' --doctest-modules src` passed
  125 and skipped the marked `open_pdf` example. Warnings concerned SWIG types
  and partial page selections. `.venv/bin/ruff check --no-cache src` and
  `.venv/bin/ty check src` passed.
- `.venv/bin/python -B -c` inspected installed versions and
  `openai_model_profile("gpt-6.3-astra")`. The profile supports native schema
  output, reasoning effort and prompt cache breakpoints, with no reasoning mode.
  `uv run --locked python -` with the example below printed `0.012` USD and
  `True 7 []`.

```python
from pydelity import estimate
from pydelity.costs.pricing import price_usage

model = "openai:gpt-6.3-astra"
print(price_usage(input_tokens=1000, model=model, output_tokens=100, overrides={}))
cost = estimate(
    model=model,
    pause=False,
    pdf="tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf",
    translate_to="fr",
    verify=True,
)
print(cost.priced, len(cost.steps), cost.warnings)
```

**Implementation Notes**

Additional `uv run --locked python -` checks used temporary directories, dummy
keys, a non-loopback connection guard and `MockProviders` with the scan's canned
answers and a passing survey verdict. No test files changed.

- Ran `estimate`, `run`, `load` and unchanged resume with the example settings,
  medium effort and distinct instructions per step for
  `anthropic:claude-opus-5-5`, `openai:gpt-6.3-astra`, `google:gemini-4-carbon`
  and a mixed run rotating those providers in pipeline order. The survey uses
  the global model. The other steps accept model overrides. Each run completed
  with 20 successful request captures and 20 priced ledger rows covering all
  seven steps and their reviewers. No `unpriced_model` warning. Each unchanged
  rerun sent zero requests.
- Checked instruction isolation, PDF references and upload reuse, image counts
  and OpenAI original detail, effort, streaming except breaks, available timeout
  headers, Anthropic cache controls and Astra explicit breakpoints. Anthropic
  and Gemini used prompted output. Astra used native schemas, with strict mode
  off for both free-form projection outputs. The SDK also chose non-strict
  native schemas for the free-form proposal and its verdict. Checked the
  prompted fallback for a profile lacking native support and Astra inline PDF
  fallback after a simulated upload 503.
- Repeated with the fixture's domain schema supplied separately and its
  remaining proposal fields supplied as the mapping. All three providers
  preserved the schema and reviewed the mapping. Forced Astra context overflow
  first for the mapper alone, then also for its reviewer. Each tried the PDF
  independently and only rejected requests switched to text. Matching
  `pages_as_text` issues were present.
- These are Developer checks of local serialization and simulated usage. No live
  calls, concealed-content recovery or real charges. Actual cache hits, billing,
  Windows and Python 3.14 remain unassessed here. DEV-005 and DEV-006 cover the
  remaining accounting changes and DEV-018 repeats the integration checks after
  evidence changes.

---

### DEV-002 — Bind every run and saved result to one PDF and permission

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`:
`AC-003, AC-004, AC-005, AC-027, AC-028, AC-031, AC-033, AC-034`

**Goal**

Resolve direct consent or denial before reusable configuration. Check the digest
against the opened PDF before schema selection or work. Gate storage,
publication and reads together, including standalone calls.

**Affected Area**

`api.py`, `cli.py`, `config/`, `pipeline/`, `utils/`, step readers and writers,
uploads and `report/html.py`. See Permission and publication in Plan Notes.

**Expected Outcome**

The CLI rejects opposing flags. Sync and async calls honor explicit booleans.
Reusable input accepts only false or a matching 64-hex SHA-256. Log and report
the design's disclosure even on reuse, including the default off notice,
continued original PDF transmission and limits on redaction detection and
sanitization. Only authorized results use the digest subfolder. Keep validated
neutral facts and survey snapshots, original uploads and root spend separate
from derived work. Bind the selected directory, input fingerprints and output
hashes atomically. Reject crossed modes, unsafe paths and recovered schema
inputs on an ordinary run. `load` requires a matching digest for authorized
results. No hidden view is generated yet.

**Self-Check**

- Checked the uncommitted tree over `64b3bd5`. SHA-256 of
  `git diff HEAD -- src/pydelity examples` was
  `f7a4d4e1423e02dcf2345181a1e554b6883a298f44945902eb03fb53739e301b` and of the
  new `src/pydelity/pipeline/current.py` was
  `1891303b3de57902ebecf6e1b0be965b9ba96bda59d5ddd0e1df77cee56f722b`.
- From the repository root, ran
  `uv run --locked pytest -q -n 4 -m 'not costs-money' tests/pydelity/{test_api.py,test_cli.py,config,pipeline/test_runner.py}`.
  108 passed. Five tests in test_api.py need Tester review. Three assert exact
  output listings without current.json and two expect manually altered pages to
  be used or their links followed. Both conflict with the publication contract.
  Restored the existing warning on a different PDF and checked both example
  configurations.
- Ran `uv run --locked python` with a temporary directory, the 1965 1040A scan,
  dummy keys, MockProviders and a non-loopback socket guard. Checked the CLI
  help and both switches, contradictions, --yes, log and HTML notices, both API
  signatures, digest and malformed JSON, YAML and mapping settings, Config,
  direct overrides, mode-local overwrite, matching child and root load, invalid
  bindings, a linked page directory and a recovered schema. The first mode made
  eight local model requests, the other seven and a cached repeat zero. Verified
  output hashes and root spend. No hidden render, live calls or cost. Ruff and
  ty passed on src. The remaining dependency and pair checks follow in DEV-003
  and DEV-004.

---

### DEV-003 — Resume only current pages and decisions

`Status`: `DONE` `Depends On`: `DEV-002` `Acceptance`:
`AC-005, AC-028, AC-029, AC-030, AC-031, AC-034`

**Goal**

Use the same dependency checks for estimates, execution, standalone steps, load
and inspection. Invalidate affected entries before replacement. Serialize
publication of each completed page and answer with the existing atomic file
helpers.

**Affected Area**

`pipeline/runner.py`, `utils/answers.py`, `utils/files.py`,
`utils/fingerprints.py`, survey through translation and report inputs. Reuse the
publication names.

**Expected Outcome**

Track stable prompt content, actual inputs, kept results and each review's
original proposal and rules separately. Recompute neighboring break and affected
assembly dependencies. Require all current pages for joins. Reuse matching
unselected pages. Enabling review repeats survey and extraction, keeps first
break judgments and reviews matching later answers. Disabling it accepts current
reviewed work. Pauses, stops and failures expose only valid progress.

**Self-Check**

- Checked the uncommitted tree over `64b3bd5`. SHA-256 of
  `git diff HEAD -- src/pydelity examples` was
  `27af2224e83b8113ca57fe741ce07bbcee5aa8ac54f2f03bdc94d9e8d6f06937` and of the
  new `src/pydelity/pipeline/current.py` was
  `bf5412959566fa231f63cd16bbffa03c97dbd0d65796a89e563118dfa69c1c0d`.
- Ran
  `uv run --locked pytest -q -n 4 -m 'not costs-money' tests/pydelity/{pipeline/test_runner.py,verifying/test_verification.py,assembling/test_reruns.py,translating/test_translation.py,test_context_window.py}`
  from the root. 79 passed. Also ran Ruff and ty on src. The first focused run
  exposed an early withdrawal during translation estimates, discarded unselected
  pages and a missing damage warning. All three were corrected and rechecked.
- Ran `uv run --locked python` with MockProviders and the 1965 scan. Interrupted
  atomic replacement of page 1 after page 0 completed with changed instructions.
  Load returned failed progress with only page 0 and no dependent results.
  Resume kept its hash. A page subset kept all matching pages. Request count
  stayed at eight after changing price, limit and concurrency. Adding break
  review made only one request. Enabling review then disabling it reused the
  reviewed answers. Checked proposal and review hashes and retained the original
  prompt identity on review-only writes. Used temporary output, dummy keys and a
  non-loopback socket guard. No paid requests or concealed views.
- The publication lock covers cooperating workers of one call. Separate
  processes writing the same folder simultaneously were not exercised. DEV-007
  and DEV-008 still own visible hint filtering and supplemental image preflight.

---

### DEV-004 — Protect schema edits and publish domain and coverage together

`Status`: `DONE` `Depends On`: `DEV-003` `Acceptance`:
`AC-005, AC-017, AC-021, AC-028, AC-030, AC-031`

**Goal**

Carry publication checks through `resolve_schema_source`, `plan_schema`,
`plan_projection`, saved answers and the domain pair. Compare canonical schemas
against kept proposals inside the selected directory.

**Affected Area**

`proposing/domain_schema.py`, `projecting/projection.py`, `pipeline/runner.py`
and report readers. Use the same publication fields.

**Expected Outcome**

Supplied schemas take priority. Ordinary resume maps edits intact even after
invalidation or failed writes. Only explicit overwrite reaching schema may
replace edits. Inputs include PDF versus text, actual pack, mapping, ordered
window contents, forms, answers and corrections. A damaged pair is hidden until
both files are current. Matching independent answers permit local rebuilding,
including changes only to whole-text variants.

**Self-Check**

- Checked the uncommitted tree over `64b3bd5`. SHA-256 of
  `git diff HEAD -- src/pydelity examples` was
  `8015b6eb9ce0573e34ca6d5ff05f5e58fef53bf1ca6fc602fba7498facf2f94c` and of the
  new `src/pydelity/pipeline/current.py` was
  `04ba9ef6ba122ae395652d756324871ee908c57824fd6c25ffa0916826657817`.
- From the repository root, ran
  `uv run --locked pytest -q -n 4 -m 'not costs-money' --tb=short tests/pydelity/{pipeline/test_runner.py,verifying/test_verification.py,assembling/test_reruns.py,translating/test_translation.py,test_context_window.py,proposing/test_domain_schema.py,projecting/test_projection.py} --disable-warnings`.
  157 passed. The earlier schema, projection and context subset passed 89
  checks. A full rerun exposed a lost figure warning, regeneration of all
  thumbnails when one was missing, and a new break judgment after a survey
  pause. Restored per-image checks and retained a judgment for reuse only after
  checking both pages again. The overwrite and pause case resumed with the
  mapper and kept the edit's bytes and modification time.
- Ran `uv run --locked python -` on the 1965 1040A scan with MockProviders,
  dummy keys, temporary directories and a non-loopback connection guard. Changed
  a proposal and interrupted replacement of domain_coverage.json. Neither member
  was visible during the write or after the failure. Resume and a second repair
  of damaged coverage both reused saved answers with zero requests. Enabling
  review called only the mapper and projector verifiers. Adding French
  translation called only the translator and simplifier. Republishing a changed
  mapping with the same request fingerprint hid the old notes and domain,
  changed both fingerprints and made one new projection request. The proposal
  edit stayed intact.
- Rechecked CLI decisions, malformed JSON and YAML settings, root and authorized
  snapshots, invalid bindings and unsafe paths. A matching root survey replaced
  a stale child snapshot without another survey request. A paused survey hid the
  saved pages, judgments and document. The matching resume completed with no
  additional requests. Repeated the interrupted page, review and runtime setting
  checks from DEV-003.
- Ran
  `uv run --locked pytest -q -n 4 -m 'not costs-money' --tb=short --disable-warnings tests`.
  646 passed and six failed. The six failures in `tests/pydelity/test_api.py`
  need Tester review. Three assert directory listings without current.json, two
  expect manually changed page bytes or their links to be used, and one expects
  a survey without its underlying facts. The new contract requires the index and
  hides outputs whose input hashes no longer match. Left the tests unchanged.
- `uv run --locked pytest -q -m 'not costs-money' --doctest-modules src --disable-warnings`
  passed 125 and skipped one. Ruff format and check, ty and interrogate on src
  passed. An offline measure printed a matching PDF digest, false for recovery
  and only pdf_facts.json in outputs. These are Developer checks on macOS with
  Python 3.13.9. No paid requests or concealed views. Cross-process writes to
  one directory remain untested. DEV-007 and DEV-008 cover visible hints and
  authorized supplemental evidence.

---

### DEV-005 — Reconcile each response with recorded spend

`Status`: `PENDING` `Depends On`: `DEV-001, DEV-002` `Acceptance`:
`AC-024, AC-025, AC-026, AC-032, AC-034`

**Goal**

Price estimates by requested model and actual normalized usage by returned model
through `response.cost()`. Preserve requested-setting overrides including zero,
installed source, cache treatment and total-input tiers per request.

**Affected Area**

`costs/pricing.py`, `costs/ledger.py`, `providers/ledger_model.py`, `pipeline/`,
`cli.py` and `report/html.py`. Propose `unpriced_requests` on step records and
`output_folder_unpriced_requests` on run cost. Reuse `unpriced_model`.

**Expected Outcome**

Append once inside the reservation for each response, including retries,
verifiers and final reported partial usage. Round Decimal charges once to six
decimals per line. Reconcile step, run and root totals on load, CLI and HTML.
Distinguish known zero, no calls and unknown entries. Deduplicate warnings for
pending and actual unknowns. Never rewrite historical prices.

**Self-Check**

Check the 14 saved Astra counts in memory with the design's Standard tier and
30-minute write assumptions. Compare requested and returned IDs, 272,000 and
272,001 inputs, free overrides, unknowns and interrupted streams using
stand-ins. Check sums and unchanged source ledger hash. Tester owns the
independent calculation.

---

### DEV-006 — Estimate pending requests and reserve their cost

`Status`: `PENDING` `Depends On`: `DEV-005` `Acceptance`:
`AC-023, AC-024, AC-025, AC-027, AC-028, AC-029`

**Goal**

Carry expected usage and cache assumptions through `price_usage`, step
estimates, CLI confirmation and `SpendGuard`. Keep one expected attempt distinct
from maximum request count including check retries.

**Affected Area**

`costs/budget.py`, `costs/pricing.py`, `costs/schemas.py`,
`providers/ledger_model.py`, `pipeline/runner.py` and `cli.py`. Propose
`cache_assumptions` on estimates. Reuse `cache_write_tokens`.

**Expected Outcome**

Count only pending agents, including review-only calls. Keep rough schema
pricing. Account for cold writes where priced and projection reads only after
the initial concurrent group for each shared prefix. State retention
assumptions. Guard prior root spend, concurrent holds and each request's text,
PDF range, images, tools, schemas, history and maximum output at the highest
applicable input cost. Release holds on every exit. Treat unknown spend as
unknown. Preserve CLI confirmation and one limit decision, explicit Python
allowance and no maximum price display.

**Self-Check**

Run relevant `costs/test_budget.py` and `test_cli.py` checks. Compare a cold
run, changed prefixes and warm resume in stand-ins. Exercise concurrent limits,
prior unknowns, declines, cancellation and retry history. Confirm unsent
requests add no charge.

---

### DEV-007 — Restrict stored hints to visible evidence

`Status`: `PENDING` `Depends On`: `DEV-003, DEV-006` `Acceptance`:
`AC-004, AC-005, AC-007, AC-027, AC-028, AC-029, AC-030, AC-031`

**Goal**

Filter measured spans and form appearances against displayed paint before
deriving facts, guides, comparisons or diagnostics. Drop uncertain hints without
searching for concealed strings. Give original-PDF agents and their verifiers
visible-page instructions.

**Affected Area**

`surveying/probe.py`, `surveying/facts.py`, `extracting/text_layer.py`, prompt
builders in survey, assembly and schema, and their reuse keys. Propose
`utils/visibility.py`. No new hint.

**Expected Outcome**

Hidden, clipped, masked, annotation-covered or uncertain values cannot leak
through repeated lines, spelling, styles, widget hints, checks or reviews.
Independent measurements and safe hints remain. Estimates use the filtered
evidence. The normal render retains visible annotations. No hint can force a
retry.

**Self-Check**

Inspect `measure`, `estimate`, guide and review inputs with `irs_form_w9.pdf`, a
scan and stand-in visibility cases. Run relevant `surveying/test_probe.py` and
`extracting/test_text_layer.py` checks. Confirm unchanged PDF transport and
exclusion of uncertain sample values across retries.

---

### DEV-008 — Supply one aligned view when recovery is authorized

`Status`: `PENDING` `Depends On`: `DEV-007` `Acceptance`:
`AC-003, AC-004, AC-005, AC-006, AC-007, AC-023, AC-027, AC-028, AC-029, AC-032`

**Goal**

On `PdfWorker`, open the exact digest-verified buffer. Replay the target's paint
sequence through MuPDF. Localize changes by painted masks and combine only
unambiguous earlier detail on a copy of the visible surface. Share the same
labeled pair with the extractor and verifier.

**Affected Area**

`extracting/rendering.py`, `extraction.py`, `llm.py`, `prompts.py`,
`schemas.py`, planning and cost helpers. Propose `extracting/replay.py` and the
page input names in Plan Notes.

**Expected Outcome**

Respect placement, clips, rotation, survey turn, masks and visible additions.
Skip unchanged, unsupported or inseparable regions. Never save supplementary
pixels or use them for neighbors, crops, breaks, chains or reports. Fingerprint
ordered neighbors, filtered hints and image identities. Recheck evidence on
reuse and retry transient losses on resume. Estimate without hidden rendering,
counting an uncertain page as pending. Include actual image sizes and labels in
execution.

**Self-Check**

Run `extracting/test_rendering.py` and local paint-operation stand-ins with
known overlap, skew, clipping, baked-in content, ambiguous layers and
substituted bytes. Compare captured requests and output trees with permission
off and on using simulated evidence. Confirm matching view bytes, zero replay on
estimate or load and no lasting degraded cache. Actual source recovery requires
PDF-specific consent.

---

### DEV-009 — Keep invalid geometry and ambiguous references visible

`Status`: `PENDING` `Depends On`: `DEV-003` `Acceptance`:
`AC-008, AC-009, AC-028, AC-029, AC-030`

**Goal**

Share geometric and reference validation across checks, materialization, links,
crop handling and report navigation. Resolve by proposal position before
assigning saved IDs.

**Affected Area**

`extracting/validators.py`, `extraction.py`, page and assembly schemas,
`assembling/chains.py`, loaders, review and HTML. Propose `bbox_valid` on stored
boxes and `kind` and `position` in failure details. Allow null `crop` only for
an invalid figure box.

**Expected Outcome**

Keep tolerance, order and extent checks. A fallback rectangle is marked invalid.
Ambiguous or blank refs cannot select another item, crop, container, caption or
issue target. Preserve valid pieces and show failures in place of false
highlights or invalid images. A missing expected crop still invalidates reuse.

**Self-Check**

Exercise malformed, collapsed, tolerated and duplicate proposals in
`extracting/test_validators.py` and local stand-ins. Inspect saved pages,
document pieces, crop paths, `load` and `report/test_html.py` behavior with and
without review.

---

### DEV-010 — Show the page verifier where each proposal lands

`Status`: `PENDING` `Depends On`: `DEV-008, DEV-009` `Acceptance`:
`AC-008, AC-009, AC-023, AC-027, AC-028, AC-029, AC-032`

**Goal**

Draw item and container outlines on copies of the upright target before
conversion to saved IDs. Pair short labels with an exact legend by kind,
position and ref. Separate collisions using leaders and additional sheets.

**Affected Area**

`extracting/rendering.py`, `llm.py`, `prompts.py`, `extraction.py`, estimates
and review fingerprints. Propose `extracting/overlays.py`. No new saved image
paths.

**Expected Outcome**

Scale the 0–1000 grid once per axis. Clamp only tolerated display edges.
Describe undrawable proposals. Each review retry sees the submitted answer's
sheets after the shared clean evidence. Check corrections afresh and retain a
usable original on failure. Count one expected sheet, answer and legend for
pending review and guard every actual sheet. Unverified pages do no drawing and
incur no sheet cost.

**Self-Check**

Capture both requests using a rotated fixture and overlapping proposals. Check
corner pixels, legend coverage and disabled verification. Compare the saved
misplaced boxes on `handwritten` indexes 2 and 7 against ordinary renders
locally, without recovering content. Compare estimate and reservation inputs.

---

### DEV-011 — Carry crossing handwriting through table joins

`Status`: `PENDING` `Depends On`: `DEV-007, DEV-009` `Acceptance`:
`AC-010, AC-011, AC-023, AC-027, AC-028, AC-029, AC-030`

**Goal**

Add ordered readings to styled and text-only table answers, corrections and
stored tables. Carry valid pieces through break, decision and chain prompts and
reviews. Map source offsets into copied or joined cells with the existing
whitespace and style rules.

**Affected Area**

`extracting/`, `verifying/prompts.py`, `assembling/`, text helpers and request
sizing. Propose `extracting/readings.py` and the reading fields in Plan Notes.
Reuse `content`, `coverage` and `chain_split`.

**Expected Outcome**

Require exact nonempty occurrences in at least two listed cells, legal
separators and disjoint ranges. On exhausted strict failures keep the flagged
physical table without quotable invalid readings. Keep source pages, grid,
blanks, spans, marks and unrelated answers. Preserve valid sequences on split,
drop wholly omitted repeats and split a chain that loses kept pieces. Include
the added forms and evidence in cost and reuse inputs.

**Self-Check**

Use mock styled and unstyled answers with a return to the first cell, repeated
words, invalid overlap, adjacent answers and two states. Inspect page JSON,
break lines, chain windows and `document.json` after joins and splits. Exercise
the `handwritten` index 1 to row 12 layout with stand-in text and
`assembling/test_chains.py`.

---

### DEV-012 — Show outline decisions and physical groups together

`Status`: `PENDING` `Depends On`: `DEV-004, DEV-006, DEV-011` `Acceptance`:
`AC-014, AC-015, AC-017, AC-023, AC-027, AC-028, AC-030, AC-032`

**Goal**

Index assembled evidence once and share deterministic unit descriptions across
proposal, mapping, projection and verification, including PDF and text fallback.
Carry node membership, omissions and ancestry independently of direct box
membership.

**Affected Area**

`assembling/prompts.py`, `proposing/`, `projecting/places.py`,
`projecting/prompts.py` and sizing. Propose `assembling/evidence.py` and the
context names in Plan Notes.

**Expected Outcome**

Expose unknown or conflicting headings, omission reasons, enclosing boxes with
labels, parents, pages and optional fill, and broken or cyclic links safely.
Keep omitted titles usable. Require section mappings only for nodes. A heading
role alone cannot establish a section in an outline-based schema. Preserve
existing placement precedence, context limits, title conventions, caption order
and fills. Metadata grants no citation, printed key or new identity. Hash and
size the actual evidence.

**Self-Check**

Inspect pack and cut window lines for `imnci` indexes 55–56, including
`u-p0056-001`, `u-p0056-002`, `u-p0055-017` and `c-p0055-c01`. Use current-shape
in-memory examples for cycles, preamble and both title conventions. Compare
agent and verifier inputs, routing and print-only checks.

---

### DEV-013 — Retain field types without relying on widgets

`Status`: `PENDING` `Depends On`: `DEV-012` `Acceptance`:
`AC-016, AC-017, AC-023, AC-028, AC-030, AC-032`

**Goal**

Include each assembled `field_type` beside its prompt, options, value and
checked state in the common serializer and window evidence. Explain the
distinction to schema and projection agents and their reviewers.

**Affected Area**

`assembling/prompts.py`, shared evidence, `proposing/prompts.py` and
`projecting/prompts.py`. Reuse `field_type`.

**Expected Outcome**

All five types and false states survive with or without widget hints. Type
metadata can inform a field representation but cannot supply printed text.
Preserve user and edited schemas and the single styles switch.

**Self-Check**

Inspect both `get_photo` index 6 signatures in the pack and window. Contrast
otherwise identical radio and checkbox records with a stand-in. Check text
fallback, review parity, printed enums and output under accommodating and fixed
schemas.

---

### DEV-014 — Keep linked pictures with their cells in projection

`Status`: `PENDING` `Depends On`: `DEV-012` `Acceptance`:
`AC-012, AC-013, AC-017, AC-023, AC-027, AC-028, AC-029, AC-030, AC-032`

**Goal**

Preserve placed and offered links through joins. Index deduplicated edges in
both directions. Request a schema capable of representing independent pictures
within cells. Place both endpoints before cutting indivisible groups and apply
the window allowlist during validation and final resolution.

**Affected Area**

`assembling/chains.py`, shared evidence, `proposing/` and `projecting/`
including `places.py`, `validators.py`, `merging.py` and request sizes. Use the
link names in Plan Notes.

**Expected Outcome**

Schedule each placed picture once with its placed table, preserving source
positions, pages, captions, section and box facts, independent citations and
owner ordering. Keep spans and expanded columns from multiplying pictures. Size
groups once with repeated context. Distinguish missing, competing, excluded and
unplaced endpoints. Keep independently placed figures when tables are absent.
Metadata and unseen IDs supply no value or credit even after retries or reload.

**Self-Check**

Force window cuts around `imnci` index 59. Inspect 2, 3, 3, 2 and 2 links,
twelve independent figures, source order and window costs. Exercise one-sided
placement, expanded spans, conflicting assignments and unseen references in new
and saved stand-in answers.

---

### DEV-015 — Quote a complete crossing answer in reading order

`Status`: `PENDING` `Depends On`: `DEV-011, DEV-014` `Acceptance`:
`AC-006, AC-010, AC-011, AC-017, AC-023, AC-027, AC-028, AC-030, AC-032`

**Goal**

Show assembled readings in schema and window requests and reviews. Extend only
the copied `x-verbatim` answer form with a constrained reading quote. Resolve
the recorded ranges with the same window checks as ordinary citations.

**Affected Area**

Shared evidence, `proposing/prompts.py`, `projecting/prompts.py`,
`validators.py`, `merging.py` and sizing. Use `reading`, `table`, `ordinal`,
`quote` and `from`.

**Expected Outcome**

Require the complete ordered string and exactly the distinct cell places in
first-use order. Emit one value with its pages, citations and sliced styles.
Retain ranges for coverage. The composite gets no whole-text variants. Ordinary
quotes, whole copies and both separate states keep their rules.

**Self-Check**

Project a stand-in joined row with returning fragments and both states. Check
the sentence occurs once without the unchecked option. Reject reordered,
partial, invented and out-of-window readings. Inspect styles, citations,
variants and ordinary copy and quote behavior in
`projecting/test_projection.py`.

---

### DEV-016 — Trace final values to specific source components

`Status`: `PENDING` `Depends On`: `DEV-013, DEV-014, DEV-015` `Acceptance`:
`AC-017, AC-018, AC-019, AC-020, AC-021, AC-023, AC-027, AC-028, AC-030`

**Goal**

Add optional collision-free value attribution to the copied answer form.
Preserve direct, verbatim and inherited origins separately through reading,
combination, conflicts and emission. Record support only for surviving
contributors at final pointers.

**Affected Area**

`projecting/prompts.py`, `validators.py`, `merging.py`, `schemas.py` and
`projection.py`. Propose `projecting/support.py` and the attribution and
coverage names in Plan Notes.

**Expected Outcome**

Validate local JSON Pointers, scalar payloads including false and zero,
fragments, checked states and exact picture edges. Track copy and quote ranges
back to leaves, intersect ambiguous matches and unite split support. Give direct
records credit only for unambiguous surviving payloads. Exclude discarded
values, defaults and inherited or broad citations. Expose `support` in
`domain_coverage.json` without changing schema, record matching, fills or
sorting.

**Self-Check**

Inspect the support list for stand-in mixed text and marks, repeated lines,
partial parent quotes, state-only fields, picture links and conflicting array
items. Try property collisions, escaped pointers, crossed records and invalid
sources. Compare final pointers, order, costs and unchanged user data.

---

### DEV-017 — Report unsupported content consistently

`Status`: `PENDING` `Depends On`: `DEV-016` `Acceptance`:
`AC-012, AC-013, AC-018, AC-019, AC-020, AC-021, AC-029, AC-032, AC-034`

**Goal**

Compare emitted support with each flow leaf's text, individual symbols, field
states, visual content and picture links. Drive coverage, domain issues, `load`,
run review and accessible escaped HTML from one result.

**Affected Area**

`projecting/merging.py`, `projection.py`, `schemas.py`, `review.py`,
`pipeline/runner.py` and `report/html.py`. Reuse `sections`, `section_uncited`,
`window_uncited` and existing gap reasons with the proposed component details.

**Expected Outcome**

Traverse every leaf even under a cited parent. Preserve word and entry-marker
rules, combining marks, repeated symbols and punctuation-only content. Keep
missing links distinct from missing figures and text. Distinguish partial,
absent and unplaced content, unknown paths and deliberate exclusions. Skip empty
cells and actionable issues for exclusions. Show affected pages and cells even
in row summaries. Coverage never retries.

**Self-Check**

Use in-memory current-format projections based on the 17 states in three
`handwritten` rows and 60 description-only `imnci` figures. Remove one support
at a time. Compare JSON, loader, issues and HTML for the same precise gap,
preserve unrelated omissions, and check a broad parent citation, blank cells, a
missing edge and escaped text.

---

### DEV-018 — Reconcile the full run with its estimate and saved work

`Status`: `PENDING` `Depends On`: `DEV-010, DEV-017` `Acceptance`:
`AC-005, AC-006, AC-011, AC-013, AC-021, AC-023, AC-025, AC-027, AC-028, AC-029, AC-030, AC-031, AC-032, AC-033, AC-034`

**Goal**

Finish the early and intermediate planning paths with the changed evidence sizes
and actual pending work. Reconcile pause, interruption and resume decisions with
the final step APIs, confirmation, report and loader.

**Affected Area**

`pipeline/runner.py`, `costs/budget.py`, step planners, `api.py`, `cli.py` and
`report/html.py`. Use the established names.

**Expected Outcome**

Before evidence exists, account for actual neighbors, conditional views, forms,
readings, links, reasons, boxes and support overhead. Refine with serialized
inputs and review-only jobs as they become available. Run and step calls agree
on spend and valid outputs. A warm resume makes no requests. Reports identify
the PDF, selected pages, verification choices, unresolved problems and charges.

**Self-Check**

Compare `estimate` with captured requests before and after each pause, on
changed settings, failed corrections and interrupted resumes. Repeat the
seven-step offline provider matrix with overrides, verification on and off,
translation, styles, PDF fallback and the four local comparisons. Run scoped
Ruff, ty, docstring, existing unpaid pytest, doctest and package checks on
available supported interpreters. Record platform limits and distinguish
deterministic evidence changes from model decisions.

---

## Plan Notes

- The user authorized DEV-002 through DEV-004 together. Restored STEPWISE after
  DEV-004.

- Project references loaded — NONE. Baseline implementation at `66d4bf6` matches
  the source, tests and dependency files at planning HEAD `7c72290`. Use the
  scope and technical design above as the contracts. AC-001 and AC-002 are
  design evidence. Tester owns the independent comparison and formal
  verification under AC-026 and AC-032 through AC-034. Documenter owns AC-035.
- Start with the independent SDK upgrade so later request changes use the
  resolved profiles. Follow the listed order, one approved step per
  continuation. Report how to run each outcome and preview the next change. Run
  focused checks from the repository root with `uv run --locked`, unpaid tests
  under `tests/pydelity/` and stand-ins. Record commands, assessed content,
  results and limitations as each step runs. Use fresh scratch output and only
  approved public fixtures under 500 KB. Keep private comparisons local and
  read-only. Use in-memory inputs for changed shapes without adding legacy
  readers.
- Treat each changed request, its review, sizing, reservation and reuse inputs
  as one change. Preserve strict versus repeated checks, hint-only measurements
  including `images_dropped`, usable originals after failed corrections and
  distinct refusal, exhaustion, unusable output and provider errors. Keep
  versions and their comments unchanged. No aliases, migrations, post-merge
  retries or new model stages.
- Plan and name approval grants no recovery or live requests. The first real
  supplementary render requires explicit permission for that PDF. Live
  acceptance also requires separate approval of the documents and spend, with
  Claude Opus 5.5 only. Until then use simulated paint and request evidence. The
  original PDF can still reach providers with recovery off. No claim about
  improved live readings follows from offline checks.

### Approved names

The user approved the plan, the listed names in each Affected Area and below,
and the tony style before DEV-001. Seek approval for additional names before
introducing them. File paths below are relative to `src/pydelity/` for code and
to the selected result directory for outputs.

#### Permission and publication

- `--recover-obscured` / `-ro` and `--no-recover-obscured` / `-nro`. Use
  `recover_obscured` in JSON, YAML, mapping and Config, and as a keyword on
  estimate, run, extract, verify_breaks, assemble, translate, propose_schema and
  project, including async equivalents and the CLI question path. Omission
  defers to configuration. Direct false vetoes it. Direct true applies to this
  call's PDF only. Sync `load` selects authorized results by digest. Measurement
  and survey alone have no switch.
- Ordinary output stays at the configured root. Authorized output uses
  `recovered/<pdf-sha256>/` under that root. Share root `cost.jsonl` and
  `uploads.json` and retain the neutral prerequisite rules. Propose
  `pipeline/current.py` for publishing and checking `current.json` in each
  result directory.
- Use `pdf_sha256`, `recover_obscured` and `outputs` for the binding and
  per-path entries. Use `fingerprint`, `sha256`, `dependencies`,
  `prompt_sha256`, `proposal_sha256` and `verification_fingerprint` for input,
  output, dependency and review identities. Keep the decision with the PDF hash
  in the run record. Never reuse the record as authorization.

#### Page inputs and readings

- Use `recover_obscured`, `neighbors`, `page_index`, `rotation`, `hints_sha256`
  and `supplement` in page inputs. Use `status`, `sha256`, `width_px` and
  `height_px` for supplementary evidence. Distinguish `off`, `absent`, `present`
  and `failed`. Keep only image metadata. Use existing checks for geometry and
  references.
- Use `readings` with `pieces` holding `row`, `cell`, `text`, `occurrence` and
  `separator`. Use zero-based listed coordinates and occurrence. Allow empty,
  space or newline separators with the first empty. Use `source`, `start`,
  `end`, `styles` and `pages` for resolved provenance and ranges. Use a
  table-local `ordinal` and a `reading` reference with `table` and `ordinal` in
  a constrained quote.

#### Context and links

- Use `outline` with `status`, `parent` and `reason` for `node`, `left_out`,
  `unknown` or `conflict`. Keep `section_path`, `container` and `boxes`
  separate, with `id`, `label`, `pages`, `parent` and optional `fill`. Show a
  broken or cyclic reference via `status`.
- Use `figures` on cells and `cells` on pictures with `place`, `status` and
  `reason` for endpoint context. Retain placement outcomes and distinguish
  `broken` and `conflict` links. Report an unresolved association as a
  `figure_link` component under the existing coverage issue. No new
  domain-schema fields are imposed.

#### Attribution and coverage

- Propose `$supports` beside `$cites`, using the same numeric suffix convention
  on collision. Each entry uses `pointer` and `place` with `text` and
  `occurrence`, `checked` or `cell` as applicable. Strip answer metadata from
  user values.
- Use `support` entries with `place`, `pages`, `component`, `pointer`, `basis`
  and applicable `start`, `end` or `cell`. Bases are `copy`, `quote`, `value`
  and `record`. Identify content with `text`, `prompt`, `value`, `options`,
  `mark`, `checked`, `figure` or `figure_link`. Use the same component and
  applicable range or cell details for gaps in `sections`. Preserve the existing
  placement and exclusion reasons.
