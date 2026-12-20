<!-- STANDARDS
Artifact: DEVELOPMENT
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Development Plan

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `Mode`:
`STEPWISE` `User Style`: `tony` `User Style Locked`: `true` `Status`:
`IN_PROGRESS` `Verification Cadence`: `AFTER_IMPLEMENTATION` `Current Increment`:
`NONE`

## Implementation Contract

- `Scope`:
  `.standards/docs/scope/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md`
- `Architecture`:
  `.standards/docs/specs/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md`
- `Request`:
  `Preserve PDF evidence through cited domain values across the nine open issues. Bind recovery to explicit PDF permission, show accurate coverage and account for Astra and mixed-provider spend. Reconcile all 32 open implementation findings and 27 additional user-requested cases across 18 batches. Preserve resolved controls. Obtain explicit approval for the material plan revision before implementation.`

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

`Status`: `PENDING` `Depends On`: `NONE` `Acceptance`:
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

`Status`: `PENDING` `Depends On`: `DEV-002` `Acceptance`:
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
- Implementation review recovery, frame 1 (see Plan Notes). At `24617c7`, review
  check B with a simulated $0.25 limit reproduced the stopped Spanish run with
  French results. All three files were still in `current.json`. Changed only
  `src/pydelity/pipeline/runner.py` in the package, SHA-256
  `3f03b0422db377861db43c54cfd2c49a5c3afbef59fc3093ceb08588266dec14`. When
  translation cannot reuse the document, the runner now clears its in-memory
  copy and withdraws the published document and dependent pair before model
  setup, estimation or confirmation.
- From the repository root on macOS with Python 3.13.9,
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests/pydelity/{translating,pipeline/test_runner.py,assembling/test_reruns.py,test_api.py,test_cli.py,test_context_window.py,report/test_html.py,costs/test_budget.py}`
  passed 170 tests with 31 warnings. Both
  `.venv/bin/ruff check --no-cache src/pydelity/pipeline/runner.py` and
  `.venv/bin/ruff format --check --no-cache src/pydelity/pipeline/runner.py`
  passed, as did `.venv/bin/ty check src --output-format concise` and
  `git diff --check`.
- Ran `.venv/bin/python -B -c` from the root with the local setup below and
  temporary copies of the French result. A Spanish estimate left the index
  unchanged. Caps of $0.01 and $0.25, declined confirmation and a missing dummy
  API key stopped or failed before any request. Checked the index and `load`
  during confirmation and after each exit. No previous document, domain or
  coverage was current. Reports omitted those sections. A standalone `translate`
  setup failure also withdrew the old run and report. Pages, breaks and
  independent answers stayed intact. Resuming after the $0.25 stop and both
  setup failures requested only translation and simplification. The Spanish
  domain matched its coverage. Repeating Spanish and switching back to French
  made no requests. No live calls, charges or concealed views.
- Second review recovery, frame 1. At `54ec791` the assembly pause with Spanish
  selected kept 36 French translations and their plain versions. Assembly now
  checks the requested language before copying any translation or its styles.
  SHA-256 of `src/pydelity/assembling/assembly.py` is
  `4511daae6a335caf35a2e5f401b86a5a32db45e8728b2b08053bb59b293c2429`. From the
  root on macOS with Python 3.13.9,
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests/pydelity/{assembling,translating,pipeline/test_runner.py,test_api.py,report/test_html.py}`
  passed 190 tests with 30 warnings. Ruff check and format check with
  `--no-cache` on that module and
  `.venv/bin/ty check src --output-format concise` passed.
- Ran `.venv/bin/python -B -` from the root with the local setup below for
  review checks I and J. With new assembly instructions the returned and loaded
  documents matched and kept the original text. French and unset targets kept
  all 36 French translations. Spanish kept no translation record, translated
  text, translated plain text or associated styles. Checked both style lists
  with runs added in memory to the previous document. Estimation left the index
  unchanged. Resume asked only the translator and simplifier for Spanish. After
  projection, repeating Spanish and returning to French sent no requests. No
  live calls or new recovery.
- Third review recovery, frame 1 at `477384a`. From the repository root on
  macOS, ran `.venv/bin/python -B -` with the loopback guard, dummy keys and
  temporary outputs in check A of the
  [implementation review](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md).
  Reproduced K–M before changing source. Rechecking breaks or extraction lost
  all 36 sets of variants in K and the cited translation in L. M showed `Rouge`
  after the instructions changed.
- Repeated G–M on the source identified in Plan Notes. In K, assembly,
  page-break review and changed extraction each kept all 36 plain versions,
  translations and translated plain versions with the options off. Repeats made
  no requests. Re-enabling both options after either upstream change made no
  requests. In L, both plain-text settings preserved the value, citations,
  variants and French language of `/grades/1/note` through reload. In M,
  unchanged instructions kept `Rouge` and resumed without requests. With changed
  instructions, the pause kept `Red` as the source and hid `Rouge` from the
  result, `load` and HTML. Resume sent the new instructions to the translator
  and simplifier and returned `Red`. G–J kept the reviewed schema correction,
  supplied schema and target-language behavior.
- With the same setup, paused twice during extraction and interrupted writes
  before and after document replacement and at index publication. While
  withdrawn, the document and dependent pair stayed unavailable. Each failed
  write resumed with all 36 sets of variants and no requests. Changed or missing
  document bytes, a missing binding, overwrite and the same texts on a different
  PDF supplied no variants. Checked permission separation at bind, inspection, a
  mixed index and a symbolic link. Standalone and async assembly agreed with
  reload. Estimates left the index unchanged.
- Varied the model, instructions, retry settings, review, concurrency, cached
  alternatives and damage to either kind of translation answer. Only current
  values appeared at the pause. Review alone sent only reviews. A damaged answer
  repeated only its own request. A further check found that withholding a
  pending translation could lose its plain version with plain text off.
  Rechecked with `Red`, `Rouge` and a distinct `Rouge plain`, then with styled
  text. An unchanged translation regained its plain version after review,
  repeated assembly and a failed write. A changed source language, translation
  or run, or damaged plain answer, kept that version out. No simplification was
  requested with plain text off.
- Rechecked B with simulated limits of $0.01 and $0.25. Neither stop exposed the
  prior document, domain or coverage. Resume asked only the translator and
  simplifier. Repeating Spanish and returning to French made no requests. An
  edited schema survived page-break review. Used the committed scan and
  generated blank PDFs with local stand-ins. No live model calls, charges or new
  views of concealed content.
- Fourth review recovery, frame 1. From the repository root on Python 3.13.9,
  ran `.venv/bin/python -B -u -` with the temporary folders, dummy keys,
  loopback guard and 1965 scan from check A of the
  [implementation review](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md).
  Reproduced R and S at `3eb6a38`. After the survey changed to 90°, both a
  keyboard interrupt at prompt preparation and cancellation of `arun` left the
  two 0° pages, break, document, schema notes, domain and coverage visible on
  reload. Reusing the survey alone left the mixture visible. Also reproduced a
  stale break after standalone extraction when only the survey's continuation
  notes or start markers changed.
- Repeated R, S and the unchanged profile control U on the source identified in
  Plan Notes. Also failed prompt preparation and ran the survey alone. For both
  orientations, each pause, interruption, failure and standalone replacement hid
  the previous pages, break, document, schema notes, domain and coverage.
  Reusing the survey made no request and kept them hidden. Estimates left the
  index unchanged. Full resume at 90° requested both pages, the break and the
  outline. At 0° it sent nothing. Every repeat sent nothing and the completed
  results matched reload. With only the notes or markers changed, extraction
  reused both pages and reload hid the old verdict. Resume requested the break
  and outline.
- Inspected `load` during survey and index replacement, then interrupted each
  write before and after the rename. Corrected the diagnostic to distinguish
  survey publication from writing the interrupted status. No inspection paired
  the new survey with old pages. Failed writes left the survey unpublished and
  required another survey request. Cancellation after successful publication
  reused the survey. Also interrupted preparation after copying the neutral
  survey into a separate result folder and after replacing a missing root
  survey. Each folder hid its own unchecked pages. A valid ordinary index stayed
  byte-identical during the separate run. Stubbed the supplementary render to
  return absent throughout these folder checks.
- With neighbors off, rotated only the second page and canceled. A simulated USD
  0.01 cap stopped resume without a request. Only the first page loaded.
  Selecting just that page sent nothing. Full resume extracted only the second
  page, mapped the byte-identical edit and retained all 36 plain, translated and
  translated plain versions. With the same orientation the stop retained both
  pages and the break and hid the superseded notes and domain. Repeated K–N and
  P from the review with M's optional record print. The retained variants, cited
  text, language changes, interrupted document writes, damaged document, PDF
  isolation and edit results agreed with the review at `5172d82`. No live calls,
  spend or recovery of concealed content.
- Fifth review recovery. Before editing source, ran `.venv/bin/python -B -u -`
  from the repository root on Python 3.13.9 using the review's check A setup, a
  loopback guard, dummy keys and temporary copies of the French scan run. In Z,
  canceled public `arun` on observing `running`. In AA, raised `RuntimeError` at
  `runner.prepare_prompts`. Both paths reused the survey, sent nothing and
  exposed all six prior results on `load` for Spanish, styles on, zero
  neighbors, a supplied schema with `schema_only` and the unchanged control.
  Only the replacement survey control hid them. Estimates left the index
  unchanged. Resume applied the new inputs and every repeat sent nothing. Survey
  reuse bypassed suspension because no survey was written. The runner published
  new settings before awaiting preparation. At exit the old outputs still agreed
  with each other and the index. Nothing had compared them with the new inputs.
- Repeated both paths on the source in Plan Notes. Used the same five cases in
  each, adding AA's supplied schema to Z. Polled `run.json` at 1 ms for Z. All
  five cancellations and five exceptions recorded only the reused survey, with
  status `interrupted` or `failed` and zero requests. All ten reloads had no
  pages, breaks, document, notes, domain or coverage. The replacement survey
  control made one survey request and hid the same outputs. Estimates left
  `current.json` byte-identical. Both unchanged and replacement controls resumed
  without requests. Spanish needed only translation and simplification, the
  supplied schema only mapping with `user` notes, zero neighbors both pages and
  the break. Styles on produced two styled readings and refreshed dependent
  work. Every completed result equaled `load`. Every repeat sent nothing.
- Using the same setup, called `load` after each `files.replace_bytes` rename of
  `current.json`. Ran unchanged, Spanish, supplied schema, break review on,
  changed schema or projection instructions and zero neighbors. Each running
  record started with all six results hidden. No stale report or split domain
  and coverage appeared. Unchanged execution restored pages, break, French
  document, proposed notes and the pair in that order. All saved JSON except the
  record and index stayed byte-identical. No requests.
- Raised `RuntimeError` separately in `runner.prepare_prompts`, `plan_pages`,
  `plan_breaks`, `plan_assembly`, `plan_translation` (Spanish), `plan_schema`
  (supplied) and `plan_projection` (changed instructions). The first pass
  exposed French text in the Spanish failure report when translation planning
  raised. Kept the assembly out of the report during that check. On repeat, all
  seven failures made zero requests, showed only checked predecessors on reload
  and resumed to results equal to reload. No French marker in HTML through the
  translation failure. Also interrupted Spanish preparation with
  `KeyboardInterrupt` after editing the proposal. The interrupt and standalone
  survey kept the outputs hidden, bytes intact and request count fixed. French
  resume restored the original document and mapped the byte-identical edit. Only
  the mapper and projector ran.
- Related I-12 in `artifacts/issues_to_fix.md` and
  `artifacts/issues_validation.md` reproduced before editing. In A's temporary
  environment used `tests.pydelity.verifying.test_verification` helpers
  `_start`, `_text(3)` and `_NOTHING_CONTINUES` for both pairs on a generated
  three-page PDF. Saved `verify_breaks`, removed `pages/0002.json` in copies and
  ran `run(..., document_only=True, advanced={"page_breaks": settings})` with
  the default pause. All four reloads showed the first judgment. The pause
  skipped break planning and page hashes and survey hints still matched. The
  same correction now restores that judgment only for unchanged inputs.
  Instructions `Look for links.`, model `openai:gpt-6.3-astra` and `verify=True`
  each hid it. In order (unchanged first), break estimates allowed 3, 6, 6 and 9
  requests. Resuming with `verify_breaks` made 1, 2, 2 and 3, keeping the
  matching first reading for review. Both judgments matched reload each time.
  The same publication change addresses this reported case.

**Implementation Notes**

Before publishing run settings, suspend the survey and its results in the
selected folder. Publishing a new or copied survey also suspends its results.
The index keeps byte hashes and dependencies while inspection skips unchecked
files. The planners can still compare saved inputs and answers. Restore the
survey on reuse and the pages after checking their effective inputs. Use the
break planner for adjacent current pages even when extraction can stop early. It
checks continuation notes, start markers, model, instructions and review.
Restore the document after checking assembly and translation, the notes after
schema selection and the domain and coverage together after projection checks.

Withdrawal retains the document's own hash separately from published outputs in
`current.json`. The two possible hashes during replacement cover either side of
the rename. Assembly checks the binding and intact bytes before matching
individual texts, languages and runs. The runner checks translations against the
requested answers and review status before writing assembly. With plain text
off, the index can hold hashes of a source and its withheld pair until
translation finishes. Resume uses only matching saved answers, including the
translation's wording and runs. The index stores no withheld wording.

Run the budget-stop example from the repository root. The mock ledger triggers a
warning. Expect `Before fr`, `stopped None None None`, `Resumed es` and requests
only for `translator` and `simplifier`.

```sh
sed -n '/^# Begin offline translation$/,/^# End offline translation$/p' .standards/docs/development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md | .venv/bin/python -B -
```

```python
# Begin offline translation
import socket
from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import pydelity
import pytest
from tests import conftest as fixtures

connect = socket.socket.connect


def local(sock, address):
    if not isinstance(address, tuple) or address[0] not in ("127.0.0.1", "::1"):
        raise RuntimeError("Only local requests are allowed")
    return connect(sock, address)


with ExitStack() as stack:
    folder = Path(stack.enter_context(TemporaryDirectory()))
    patch = stack.enter_context(pytest.MonkeyPatch.context())
    patch.setattr(socket.socket, "connect", local)
    isolate = contextmanager(fixtures._no_provider_access.__wrapped__)
    stack.enter_context(isolate(patch, folder))
    start = stack.enter_context(contextmanager(fixtures.mock_providers.__wrapped__)(patch))
    name = "irs_form_1040a_1965_scan.pdf"
    pdf = fixtures.pdf_path.__wrapped__()(name)
    mock = start(**fixtures.canned_answers.__wrapped__()(name))
    options = dict(output_dir="out", pause=False)
    pydelity.run(pdf, **options)
    french = pydelity.run(pdf, translate_to="fr", **options)
    print("Before", french.domain.translation_language)
    before = len(mock.requests)
    try:
        pydelity.run(pdf, max_cost="0.25", translate_to="es", **options)
    except pydelity.BudgetExceededError:
        saved = pydelity.load("out")
        print(saved.record.status, saved.document, saved.domain, saved.domain_coverage)
    spanish = pydelity.run(pdf, translate_to="es", **options)
    print("Resumed", spanish.domain.translation_language)
    print("Local requests", [r.agent for r in mock.requests[before:]])
# End offline translation
```

---

### DEV-004 — Protect schema edits and publish domain and coverage together

`Status`: `PENDING` `Depends On`: `DEV-003` `Acceptance`:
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
- Implementation review recovery, frame 1 (see Plan Notes). At `0176965`, review
  check A sent an untouched schema from the first PDF to the mapper as `edited`
  for the second PDF. On a PDF change, `current.json` now drops the old outputs
  and keeps only the canonical schema hash for comparison in the selected
  directory. During replacement, the index can hold up to two hashes under
  `proposal_sha256` outside `outputs`. Either generated file can survive an
  interruption. Publishing the new schema clears those temporary hashes. The
  only package files changed were `src/pydelity/pipeline/current.py` (SHA-256
  `315bdbe6876b58f5c8cfb204e317524a781119c604cadd4a74b0730acba3f850`) and
  `src/pydelity/proposing/domain_schema.py` (SHA-256
  `a595ec111fa6c2fe988717643a230c5bfe7b1772aa75b617b6cec314e358f1b4`).
- From the repository root on macOS with Python 3.13.9,
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests`
  passed 689 tests with 34 warnings.
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --doctest-modules src/pydelity/pipeline/current.py src/pydelity/proposing/domain_schema.py src/pydelity/proposing/validators.py src/pydelity/utils/fingerprints.py --disable-warnings`
  passed 11 with five warnings.
  `.venv/bin/ruff check --no-cache src/pydelity/{pipeline/current.py,proposing/domain_schema.py} && .venv/bin/ruff format --check --no-cache src/pydelity/{pipeline/current.py,proposing/domain_schema.py} && .venv/bin/ty check src --output-format concise`,
  `.venv/bin/interrogate src/pydelity/pipeline/current.py src/pydelity/proposing/domain_schema.py`
  and `git diff --check` passed.
- Ran `.venv/bin/python -B -c` from the root with the local setup below. Check A
  now selects `proposed`. The old description never entered a new proposal
  request. Estimation chose a proposal without changing the index. Checked
  reordered JSON, a pause, a budget stop, measurement, extraction, document-only
  runs, two consecutive PDF changes, a PDF replaced at the same path and
  standalone async proposal. No prior schema, domain or coverage was current
  after a change. Unchanged reruns made zero requests.
- Explicit schemas took priority. Genuine edits before and after a pause
  retained their bytes and modification times. An edit while awaiting a proposal
  stopped replacement and mapped on resume. Invalid JSON stopped before any
  request. The verifier's kept correction counted as generated. Restoring the
  original proposal by hand counted as an edit. A simulated recovery directory
  kept its schema separate from ordinary requests.
- Forced a failure just before replacing the schema. Resume reused the saved
  answer without a request. Failing the index write just after replacement
  initially reproduced the wrong mapping on another PDF. After saving both
  hashes before replacement, full and standalone calls passed that check. These
  checks simulated write failures in one process. No power loss or simultaneous
  writers in separate processes were tested. No live model calls, charges or
  concealed views.
- Second review recovery, frame 1 at `54ec791`. Reproduced review checks G–J
  from the repository root with `.venv/bin/python -B -`, the 1965 scan, local
  stand-ins, temporary output and non-loopback sockets blocked. In G the saved
  correction was ignored and two requests followed. In H and J, loading the
  French pause returned the previous proposal alongside the new schema path. See
  DEV-003 for the language cases.
- The schema comparison now uses the published canonical hash until replacement
  begins, the pending hashes during replacement and the saved kept proposals. A
  pause after assembly or translation checks existing notes through the same
  schema planner as resume. It withdraws mismatched notes and their dependents
  before recording the pause. The proposal file and independent answers stay
  intact.
- Repeated G with the setup above. The interrupted answer and the uninterrupted
  control gave identical corrected notes. Estimate and resume needed zero
  requests. Tested reordered JSON, verification off, standalone proposal and
  interruptions immediately before and after file replacement and during index
  publication. All reused the correction without requests. Publishing cleared
  the temporary hashes. Edits made during interruption and the original restored
  by hand after success both mapped with unchanged bytes and modification times.
  A supplied schema took priority. Removing it restored the saved correction.
  Two synthetic publication indexes kept ordinary and recovered hashes separate.
- Repeated H and J for full and schema-only runs. New and changed-in-place
  supplied schemas, edits, new instructions and new verification requirements
  hid previous notes on pause. Direct results and `load` retained the same new
  document and no stale domain or coverage. Resume mapped the selected schema or
  edit. Verification alone sent only the proposer review. Matching notes
  remained available to `load` and resumed without requests. Checked consecutive
  assembly and translation pauses too. An initial diagnostic reused the socket
  guard variable for file bytes. Reran all cases after correcting the
  diagnostic.
- Reran the DEV-003 and DEV-004 offline examples from the root. The budget stop
  exposed no document or domain pair and the changed PDF got a fresh proposal.
  No live calls, new recovery, power loss or concurrent writers.

**Implementation Notes**

Run this example from the repository root. It uses temporary files and local
stand-ins. Expect a warning about reusing the output folder. The second PDF
pauses with no schema notes. Resume prints `Resumed proposed`,
`Same schema False` and `Schema requests ['proposer']`. The unchanged rerun
makes zero requests.

```sh
sed -n '/^# Begin offline schema change$/,/^# End offline schema change$/p' .standards/docs/development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md | .venv/bin/python -B -
```

```python
# Begin offline schema change
import socket
from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import pydelity
import pytest
from tests import conftest as fixtures
from tests.pydelity import conftest as pages

connect = socket.socket.connect


def local(sock, address):
    if not isinstance(address, tuple) or address[0] not in ("127.0.0.1", "::1"):
        raise RuntimeError("Only local requests are allowed")
    return connect(sock, address)


with ExitStack() as stack:
    folder = Path(stack.enter_context(TemporaryDirectory()))
    patch = stack.enter_context(pytest.MonkeyPatch.context())
    patch.setattr(socket.socket, "connect", local)
    isolate = contextmanager(fixtures._no_provider_access.__wrapped__)
    stack.enter_context(isolate(patch, folder))
    start = stack.enter_context(contextmanager(fixtures.mock_providers.__wrapped__)(patch))
    name = "irs_form_1040a_1965_scan.pdf"
    pdf = fixtures.pdf_path.__wrapped__()(name)
    start(**fixtures.canned_answers.__wrapped__()(name))
    options = dict(output_dir="out", pause=False, schema_only=True)
    first = pydelity.run(pdf, **options)
    print("First PDF", first.schema_notes.schema_source)

    second = fixtures.blank_pdf.__wrapped__()(1)
    item = pages.page_item.__wrapped__()("text", text="Different document")
    mock = start(
        answers=[fixtures.survey_answer.__wrapped__()()],
        page_answers={0: {"extractor": pages.page_answer.__wrapped__()(item)}},
    )
    paused = pydelity.run(second, output_dir="out")
    print("Second PDF", paused.record.status, pydelity.load("out").schema_notes)
    result = pydelity.run(second, **options)
    print("Resumed", result.schema_notes.schema_source)
    same = result.schema_notes.domain_schema == first.schema_notes.domain_schema
    print("Same schema", same)
    agents = [r.agent for r in mock.requests if r.agent in {"proposer", "mapper"}]
    print("Schema requests", agents)
    before = len(mock.requests)
    pydelity.run(second, **options)
    print("Unchanged rerun requests", len(mock.requests) - before)
# End offline schema change
```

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

- Checked the uncommitted tree over `535de6f`. SHA-256 of
  `git diff HEAD -- src/pydelity` was
  `444a428f12764d2ddf01f71cd76116bb6b66e9da4589b29af2e99cb5c3303c73`.
- From the repository root on macOS with Python 3.13.9, ran
  `uv run --locked pytest -q -n 4 -m 'not costs-money' --tb=short --disable-warnings tests/pydelity/{providers/test_ledger_model.py,costs/test_budget.py,pipeline/test_runner.py,test_cli.py,report/test_html.py}`.
  All 103 passed, including retry, CLI and report checks. Ruff and ty passed on
  src.
- Used `uv run --locked python -` to read the 14 rows of
  `pydelity-output/handwritten_indic_astra/cost.jsonl` in memory. SHA-256 before
  and after was
  `7ecec2d0e234e915410d5cbbe475492724d5a0f6c22f45369fb4800ebc7c6d20`.
  Reconstructed RequestUsage and ModelResponse with the actual IDs and four
  token counts. Both pricing paths matched the design's Standard rates with
  30-minute writes on every line. After rounding each response to six decimal
  places in USD the results were survey 0.183210, extraction 0.758501, page
  breaks 0.422102, assembly 0.403858, schema 0.232280, projection 0.189250 and
  total 2.189201. These are offline comparisons. Historical rows are still
  unpriced. Tester owns independent verification.
- With 175,000 reads, 80,000 writes and 1,111 output tokens, 272,000 total input
  cost 1.050440 USD and 272,001 cost 2.078676 USD. Checked differing requested
  and returned IDs, missing usage and zero, explicit and unset cache overrides.
  A canceled local stream reported 118 input tokens and then 201 at close. The
  final 201 counted once under the reservation with the verifier, run and target
  intact. Verified that appending keeps a valid line without its newline and
  discards a damaged tail in temporary copies.
- Used the 1965 1040A scan with MockProviders, temporary directories, dummy keys
  and a non-loopback socket guard. Simulated two unpriced extraction responses
  from a priced request model. One warning and both unknowns appeared alongside
  0.288 USD known spend. A cached run issued no requests and retained the root
  unknowns. Reloading ordinary output after authorized work picked up both
  modes' spend. Zero overrides recorded free responses. No paid calls or
  concealed views.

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

- Checked the uncommitted tree over `535de6f`. SHA-256 of
  `git diff HEAD -- src/pydelity` was
  `376310a838a7510857c63a3ab22cb3354760bf0dfbcc791fff4582add8d4c175`.
- Ran
  `uv run --locked pytest -q -n 4 -m 'not costs-money' --tb=short --disable-warnings tests/pydelity/{providers/test_ledger_model.py,costs/test_budget.py,pipeline/test_runner.py,test_cli.py,report/test_html.py,test_context_window.py,projecting/test_projection.py}`
  from the repository root. 156 passed and one failed.
  `uv run --locked pytest -q -n 4 -m 'not costs-money' --tb=short --disable-warnings tests`
  passed 645 and failed seven. Six are the DEV-004 API expectations. The
  additional failure at `tests/pydelity/costs/test_budget.py:328` asserts an
  exact field set. The estimate now includes `cache_assumptions` and reuses
  `output_folder_unpriced_requests` to identify unknown prior charges beside the
  known subtotal. The confirmation matched the estimate and neither displays a
  maximum price. Left these assertions for Tester.
- With `uv run --locked python -`, used temporary folders, dummy keys,
  MockProviders, a non-loopback socket guard and the 1965 scan. The fresh Astra
  estimate with pause off was 3.1076005 USD and 27 requests including check
  retries. The stand-in answered eight times. Resume estimated and sent zero.
  Adding projection review estimated one attempt plus two allowed check retries
  and asked only the verifier once. Mixed Anthropic, OpenAI and Google with
  translation and verification issued 20 responses over all seven steps, priced
  0.720 USD from simulated usage and resumed free. Loaded JSON and costs
  matched. Direct Python equality differed on two text-only page verdicts
  because the existing loader returns VerifierVerdict instead of the
  TextOnlyVerifierVerdict subclass. Revisit this during final integration.
- Tested equal-length projection prefixes A, B, A, B, A with concurrency two.
  Only the last qualified for a shared read. A separate shared reviewer prefix
  received two cold writes then three reads. Verified write eligibility and
  retention notes across providers, ordinary schema pricing, CLI output and
  counting a saved answer with its checks. Checked maximum input rates for
  ordinary, read and write prices with two images, tool and answer schemas,
  feedback, previous output, PDF ranges and maximum output.
- Prior unknown spend blocked the next run without sending or appending, then
  explicit Python allowance permitted it with one warning. An unchanged resume
  needed no decision. Verified concurrent holds at 1.01 USD against a 1 USD
  limit, cancellation of a held request and cancellation during the decision. No
  hold, duplicate question or charge remained. Rechecked the 14 Astra rows, tier
  boundary and partial stream after the changes.
- Ruff check and format, ty and interrogate passed on src.
  `uv run --locked pytest -q -m 'not costs-money' --doctest-modules src --disable-warnings`
  passed 125 and skipped one. Local checks on macOS and Python 3.13.9 only. No
  live calls, concealed views or real charges. Estimates cannot guarantee cache
  hits or invoice amounts. Later evidence steps add their own image and text
  overhead.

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

- From the repository root at `fa6cc76`, SHA-256 of
  `git diff HEAD -- src/pydelity` was
  `dd4eb42bd90434d296bee2161c12710477643f2facf30238de2f00187d7b73da`. New
  `utils/visibility.py` under that package had SHA-256
  `ec87e02567b48b20793a5c3f200443cae162ac927e35b556b4b034a05b96b2aa`. Ruff check
  and ty passed on src after guarding an orphaned widget page.
- `uv run --offline --locked pytest -q -n 4 -m 'not costs-money' --tb=short --disable-warnings tests/pydelity/{surveying/test_probe.py,extracting/test_text_layer.py,extracting/test_extraction.py}`
  passed 69. Four expectations require Tester review. The two radio group cases
  and the checkbox without an appearance expect undisplayed values or states. A
  drawn underline crosses the ink of a descender in the second example of the
  thin-line test, so the affected span is omitted. Earlier runs exposed lost
  aggregate measurements, touching letters and an unreadable widget suppressing
  other fields. Rechecked after correcting these.
- `PYTHONPATH=src .venv/bin/python -B -` measured and estimated the W-9 and 1965
  1040A scan in temporary folders. Both priced. Used two simulated pages with a
  repeated visible line, invisible and white text, partial clip, password field,
  later rectangle and annotation. The visible line reached extraction and
  review. No sample token from excluded text reached page prompts or saved JSON.
  The local provider saw the original upload, three survey attempts and a survey
  review, then two extractions and reviews. Kept aggregate counts separate,
  filtered the guide before sizing after survey and included the visibility rule
  in facts identity. The ordinary raster includes annotations. A conservative
  filter can lose safe hints and adds local processing. Original PDF
  transmission remains an exposure. Used dummy keys, MockProviders and a
  non-loopback connection guard. No live requests, payments or supplementary
  rendering.
- Recovery frame 1, F-2 and F-3. Checked `src/pydelity/utils/visibility.py` over
  `0c43536` from the repository root on macOS, Python 3.13.9, PyMuPDF 2.1.
  SHA-256 `1f9a9e24d84c75adef92eaf7f22f4a55b8ef6af2b2f3ac80b7787fe6522d116f`.
  Track the characters that share each glyph and the measured position of
  zero-advance marks. Match an adjacent outline to its own fill by the retained
  MuPDF text object and transform. Separate strokes still cover earlier text.
- `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings --tb=short -n 4 tests/pydelity/utils/test_visibility.py tests/pydelity/surveying tests/pydelity/extracting tests/pydelity/costs/test_budget.py tests/pydelity/pipeline/test_runner.py::test_a_rerun_with_unchanged_inputs_reuses_everything tests/pydelity/test_api.py::test_measure_saves_the_facts_with_no_key_and_reuses_them`
  passed 178 with 29 warnings. An earlier run passed 175 and missed a narrow
  outlined letter because the fill alone had too little contrast. Rechecked with
  stroke bounds and final-coordinate rounding. The shorter command
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' tests/pydelity/utils/test_visibility.py`
  passed all three unchanged cases. `.venv/bin/ruff check --no-cache src`,
  `.venv/bin/ruff format --check --no-cache src`,
  `.venv/bin/ty check src --output-format concise` and `git diff --check`
  passed.
- `.venv/bin/python -B -c` compared nonblank spans by origin, font, size and
  characters with the filter at HEAD. No prior span was lost on the ten public
  fixture PDFs. The Arabic fixture went from 40 to 200 of 204, including all 55
  on page one. All 8,870 nonspace characters matched paint. Four spans still
  intersect separate later paint and remain excluded. Read-only counts went from
  7,124 to 7,160 on imnci and stayed at zero on handwritten, handwritten_indic
  and get_photo. These counts do not assess model readings.
- The same interpreter checked both style settings and four page rotations in
  memory. The survey lines retained plain and outlined text while excluding
  clipped, white, invisible, covered and annotated examples. Both page prompts
  received the three Arabic headings. Covering a ligature removed the affected
  span. Covering the bold sample cut the guide from 38 to 22 characters and
  changed the hint and prompt hashes. Unchanged inputs repeated the same hashes.
  No live calls, charges, supplementary rendering or test edits. DEV-016 remains
  pending for F-1 and F-4 before resuming full verification.
- Implementation review recovery, frame 1 (see Plan Notes). At `c78b9d5`, review
  check D printed `True good ['00000'] [True, True]`. The same check now prints
  `True good [] [False, False]`. The only package changes were
  `src/pydelity/utils/visibility.py` (SHA-256
  `b1732976559ea063a984d915e0ab6768068b7483a4630fc8d895e79cf45c31e4`) and
  `src/pydelity/surveying/facts.py` (SHA-256
  `32beca400749b969bf4fa589a1b3a7337369871685945bdd1cf4b4616822fc06`).
- For each uncovered glyph, sample contrast on its fill and paired opaque
  outline in the ordinary rendered page. Ignore mask coverage below 16 of 255.
  If the box has contrast but the glyph falls below the 24-level threshold at
  144 dpi, check the glyph at 200 dpi. Both renders respect the 3,000-pixel
  limit. A single scale lost thin punctuation. Comparing nonblank spans by
  bounds, font, size and text with `c78b9d5` on the ten public fixture PDFs
  found no losses or additions with the two scales. Filtering text-heavy
  fixtures took roughly twice as long locally. Uncertain spans can still be
  omitted. In a synthetic widget both filters omitted an auto-sized value. With
  a 14-point font the visible value survived and the white one stayed out.
- From the repository root on macOS with Python 3.13.9 and PyMuPDF 2.1,
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests`
  passed 689 tests with 34 warnings.
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --doctest-modules src/pydelity/{utils/visibility,surveying/facts,surveying/probe,extracting/text_layer,extracting/extraction}.py --disable-warnings`
  passed 13 with five warnings.
  `.venv/bin/ruff check --no-cache src && .venv/bin/ruff format --check --no-cache src && .venv/bin/ty check src --output-format concise && .venv/bin/interrogate src/pydelity/{utils/visibility,surveying/facts}.py && git diff --check`
  passed. No test edits, live requests, charges or supplemental views.
- Ran `.venv/bin/python -B -c` from the root with in-memory PDFs. Checked white,
  black and cyan backgrounds at four rotations with styles on and off. Plain and
  outlined text survived. Invisible digits over dots, invisible mode, later
  cover and annotation cover stayed out of the survey lines, guide, comparisons
  and both prompts. Checked guide sizes and hashes. A three-page probe dropped
  the invisible repeated line and clipped text and kept the visible header.
  Arabic, Chinese, vertical Japanese and rotated W-9 guides kept their lines
  with either style setting.
- The same interpreter used temporary folders, local provider stand-ins and a
  non-loopback socket guard. Both requests kept the visible line and omitted the
  digits for Claude Opus 5.5, GPT-6.3 Astra and Gemini 4 Neon. With facts and
  page files generated by the previous filter, `load` required refresh and an
  estimate left the index unchanged. Changing only the facts fingerprint
  initially let an interruption after saving the survey expose a stale page.
  Suspend pages before replacing stale facts. Standalone measurement, a survey
  pause and interrupted preflight all returned zero stale pages. Resume checked
  the filtered inputs, repeated only the affected page requests in a two-page
  case and reused the other answer. Unchanged reruns sent no requests. Prior
  facts and surveys require a refresh. Whole-PDF uploads remain a separate
  exposure.

**Implementation Notes**

Run this example from the repository root. It builds a PDF in memory and
constructs both prompts locally for $0. The displayed pixels stay identical.
Only `Visible example` appears in the guide. Both digit checks print `False`.

```sh
sed -n '/^# Begin offline glyph check$/,/^# End offline glyph check$/p' .standards/docs/development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md | .venv/bin/python -B -
```

```python
# Begin offline glyph check
import pymupdf

from pydelity.extracting.prompts import extract_page, verify_page
from pydelity.extracting.schemas import PageAnswer
from pydelity.extracting.text_layer import guide_lines, read_page_text
from pydelity.surveying.probe import _page
from tests.pydelity.extracting.conftest import page_context


def render(page: pymupdf.Page) -> list[bytes]:
    return [
        page.get_pixmap(matrix=pymupdf.Matrix(z, z)).samples
        for z in (1, 2, 200 / 72, 4)
    ]


with pymupdf.open() as pdf:
    page = pdf.new_page(height=160, width=200)
    page.insert_text((30, 32), "Visible example", fontsize=13)
    width = pymupdf.get_text_length("0", fontsize=24)
    for i in range(5):
        page.draw_circle((30 + (i + 0.5) * width, 71.5), 1, fill=(0, 0, 0))
    before = render(page)
    page.insert_text((30, 80), "00000", color=(1, 1, 1), fontsize=24)
    data = pdf.tobytes()

with pymupdf.open(filetype="pdf", stream=data) as pdf:
    page = pdf[0]
    print("Same displayed pixels", before == render(page))
    facts, _ = _page(index=0, label_style=None, page=page)
    context = page_context.__wrapped__()(
        height_pt=160, text_quality=facts.text.quality, width_pt=200
    )
    guide = guide_lines(read_page_text(pdf, context=context), context=context)
    print("Spelling guide", guide)
    answer = PageAnswer(column_order=None, containers=[], items=[])
    extractor = extract_page(context, guide=guide)
    verifier = verify_page(
        context, answer=answer, differences={}, failures={}, guide=guide
    )
    for name, prompt in (("Extractor", extractor), ("Verifier", verifier)):
        print(name, "includes invisible digits", "00000" in prompt.user_message)
# End offline glyph check
```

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

- From the repository root at `fa6cc76`, SHA-256 of
  `git diff HEAD -- src/pydelity` was
  `35ccf757e7d26bafed081d39c94192a5b7765a2ef6c77c7ea3981837508cdb1c`. New
  `extracting/replay.py` had SHA-256
  `8f2d7ed5377dd6eaecf9ab6987d4194d29ee72cf7cf47a886b4f7693c5837557`. Visibility
  unchanged from DEV-007.
- `uv run --offline --locked pytest -q -n 4 -m 'not costs-money' --tb=short --disable-warnings tests/pydelity/{extracting/test_rendering.py,extracting/test_extraction.py,pipeline/test_runner.py}`
  passed 65. Ruff check and ty passed on src.
- `PYTHONPATH=src .venv/bin/python -B -c` with a synthetic MuPDF display list
  exercised 20 combinations of skewed striped or uniform image placement,
  clipped paths, text, competing surfaces, single paint and quarter turns. A
  proofing device first delayed pixel writes. Matched the ordinary device's
  color separations, rechecked raster equality, negative origins and the
  unchanged area outside the clip. Groups with uncertain paint stay visible
  only. Use a local contrast check and actual changed samples. This can miss
  weak contrast and broad uniform areas. Large overlaps can be expensive.
- `PYTHONPATH=src .venv/bin/python -B -` used the 1965 scan with a simulated
  supplement function, temporary folders, dummy keys, MockProviders and a
  non-loopback guard. With review, the ordinary and simulated authorized
  estimates were 2.77842950 and 2.87590950 USD. Each pair shared the clean
  target, neighbor and, when available, identical simulated target bytes.
  Checked hashes, no saved supplementary image, no replay on estimate or load,
  substitution rejection before open, warm reuse after preflight, changed bytes,
  failure, retry and stable absence. No live requests, actual charges or
  supplementary rendering of any PDF. Legibility on the original examples still
  requires separate permission and assessment.
- Recovery frame 1 for F-5, run from the repository root on macOS with Python
  3.13.9 and PyMuPDF 2.1. Only `src/pydelity/extracting/replay.py` changed over
  `30e6af8`, SHA-256
  `664d60adeae5dab1d559ed6cf7143db7f655a83e92543d1cd22856b684c6f0a5`. During
  replay, keep bounds and paint kinds for unchanged candidates inside clips.
  Compare the actual target across each pop and pass unresolved bounds to the
  enclosing clip. Several pending paints share one temporary target copy at pop.
  Overlapping bounds can conservatively exclude uncertain detail.
- `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings --tb=short tests/pydelity/extracting/test_replay.py`
  passed all six unchanged cases after the fix.
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings --tb=short -n 4`
  passed all 685 on repeat with 34 warnings. The first run passed 683 with a
  missing package metadata error in assembly and a subprocess import failure.
  The editable installation changed during that run. Verified the installed
  version and repeated without changing source or tests.
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings --tb=short --doctest-modules src`
  passed 123 with one skip. `.venv/bin/ruff check --no-cache src`,
  `.venv/bin/ruff format --no-cache --check src`,
  `.venv/bin/ty check src --output-format concise`, `git diff --check` and
  `.venv/bin/interrogate --generate-badge <temporary-directory> src` passed.
  Docstring coverage was 100%. The default badge path was read-only.
- In-memory checks with `.venv/bin/python -B -c` covered nine clip and paint
  arrangements at four rotations. Clipped-out and competing covers gave no
  supplement. For the rest each changed sample matched the uncovered scan and
  all covered black stripes returned. Separate text and image mask clips changed
  only painted pixels. The soft mask and transparency group samples stayed
  visible-only.
- With the same interpreter, a synthetic scan under clipped text, temporary
  output, MockProviders and a loopback guard, `pydelity.extract` refreshed a
  simulated cached absence. Both requests sent matching supplementary bytes
  after the clean image, consistent with the new digest. An unchanged rerun sent
  no requests. Recovery off sent only the clean page before verifier markings.
- Under the local rendering authorization in the verification report, checked
  only `data/handwritten.pdf` index 0 through `PdfWorker.supplement` with the
  saved PDF digest and sockets blocked. Status was `present`. The distinct JPEG
  matched its digest and the clean view's 1623 × 2296 dimensions and resolution.
  No private pixels viewed or saved, no transcription, live requests or spend.
  Tester still needs to check legibility and live results.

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

- From the repository root at `fa6cc76`, SHA-256 of
  `git diff HEAD -- src/pydelity` was
  `a58cf02c14f443e2012eb3ac743a3839a3243f98cf103c25da75dd750a78eed4`. New
  `utils/visibility.py` had SHA-256
  `4355ab9878184a24c7b04b596be2048f083945414dac970845018aa0922536bb`. Replay
  unchanged from DEV-008. Ruff check and ty passed on src.
- `uv run --offline --locked pytest -q -n 4 -m 'not costs-money' --tb=short --disable-warnings tests/pydelity/{extracting/test_validators.py,extracting/test_extraction.py,report/test_html.py}`
  passed 90. The invisible OCR case expects comparison of undisplayed text. It
  now has no eligible lines. A first run also lost a visible Japanese phrase.
  Corrected the measured origin for vertical glyph advances and reran. When a
  hint disappears during execution, refresh its fingerprint and proceed without
  it.
- `PYTHONPATH=src .venv/bin/python -B -` with the 1965 scan, temporary outputs,
  dummy keys, MockProviders and non-loopback sockets blocked ran through
  assembly, load and HTML with verification off and on. Tried a reversed box, a
  three-coordinate container, a collapsed figure, a figure reaching -5 and
  repeated and blank refs across both lists. Checked positional issue IDs,
  dropped ambiguous caption and container links, null invalid crop, invalid
  document pieces, report anchors without highlights and exactly one valid PNG.
  A warm run sent no requests. Removing the valid scratch crop invalidated
  reuse. Old outputs without validity flags require regeneration. No live
  requests, payments or supplementary PDF rendering.

---

### DEV-010 — Show the page verifier where each proposal lands

`Status`: `DONE` `Depends On`: `DEV-008, DEV-009` `Acceptance`:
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

- From the repository root on macOS with Python 3.13.9 at `fa6cc76`, SHA-256 of
  `git diff HEAD -- src/pydelity` was
  `82179f6ce8f25e629f2ad9e5dd3abffe1a756241624d876f05132e0e7deb9fb7`. New
  `extracting/overlays.py` had SHA-256
  `34ba9d23c11da7cc5ced7828ddde3cf61f72c8186827a803e8a23cfa769e6ec5`. Replay and
  visibility unchanged from DEV-008 and DEV-009 respectively.
  `.venv/bin/ruff check --no-cache src`,
  `.venv/bin/ruff format --check --no-cache src`,
  `.venv/bin/ty check src --output-format concise` and `git diff --check`
  passed.
  `.venv/bin/interrogate -g "$temporary_directory" --no-color --omit-covered-files src`
  gave 100% with its badge directed to a temporary directory.
- `PYTHONPATH=src .venv/bin/python -B -` with a temporary copy of the 1965 scan
  rotated 90°, a survey turn of 270°, overlapping items and a container, dummy
  keys, MockProviders and a non-loopback guard captured Anthropic, OpenAI and
  Google requests. All three shared the original target and neighbor unchanged.
  Five marked sheets followed the legend on each of three review attempts. All
  four corners matched, including an edge at -5. The verifier identifies
  neighbors by their labels because the final image can be a sheet. Earlier
  checks exposed that ambiguous instruction. A collapsed correction failed three
  times and left the submitted answer intact. Verified warm reuse with review on
  and then off. No drawing when disabled. A separate run with simulated
  supplementary bytes sent three shared images and three sheets per page.
  Checked escaped Unicode, quotes, newlines, blank and repeated refs, a tiny
  valid box, identical boxes and explicit omissions in the legend.
- Measured estimate inputs before and after survey with and without the
  2,200-character allowance. The legend added 550 tokens only for review.
  Checked the submitted answer and one expected sheet in the estimate, and every
  actual image plus retry history in the guard. On the rotated page, Astra's
  three review reservations counted 92,566, 99,006 and 105,368 input tokens.
  Extra sheets can exceed estimated cost.
- `PYTHONPATH=src .venv/bin/python -B -c` compared the two stored boxes with
  ordinary read-only renders of `handwritten` indexes 2 and 7. Checked all eight
  marked corners. At index 2 a dark band starts around 556 pt and the saved box
  starts at 601.19 pt. At index 7 ink continues below 716.54 pt. No private
  output was changed. No real supplementary render, live requests or charges.
  Model corrections and recovery legibility remain unverified.
- `uv run --offline --locked pytest -q -n 4 -m 'not costs-money' --tb=no --disable-warnings tests/pydelity/{extracting/test_extraction.py,extracting/test_rendering.py,providers/test_ledger_model.py,costs/test_budget.py}`
  passed 73 and failed 10. Five check the former request structure, four the
  former image cost and one the previously recorded estimate fields.
- `uv run --offline --locked pytest -q -n 4 -m 'not costs-money' --tb=no --disable-warnings tests`
  passed 571 and failed 81. Includes the seven previously recorded failures,
  nine changed request and cost expectations above and eight visibility
  expectations. These cover three widget cases, a crossed descender, invisible
  OCR and three survey cases expecting eight repeated lines where six now
  qualify. The filter can omit readable hints. The remaining 57 failures use old
  page fixtures. With current fields supplied only to the in-memory fixture
  builders, `pytest.main` on `verifying/test_prompts.py` and
  `verifying/test_validators.py` passed 66. No test or documentation files
  changed. The previously recorded text-only verdict class difference remains
  open for final integration.

**Implementation Notes**

From the repository root,
`uv run --offline --locked pytest -q -m 'not costs-money' tests/pydelity/extracting/test_rendering.py tests/pydelity/extracting/test_extraction.py::test_the_verifier_s_verdict_decides_the_kept_answer_and_its_issues tests/pydelity/report/test_html.py --disable-warnings -p no:cacheprovider`
passed 25 with offline fixtures. This example uses the ordinary scan and its
saved answer without model requests, recovery or output files. It prints
`3 I1 item 1 ref="h1" on sheet 1`.

```sh
uv run --offline --locked python - <<'EXAMPLE'
from pathlib import Path
from pydelity.extracting.overlays import mark_proposals
from pydelity.extracting.rendering import PdfWorker
from pydelity.extracting.schemas import PageAnswer
import asyncio, json
root = Path("tests/fixtures")
name = "irs_form_1040a_1965_scan"
data = json.loads((root / "extraction_answers" / f"{name}.json").read_text())
answer = PageAnswer.model_validate(data["0"]["extractor"])

async def preview():
    async with PdfWorker(root / "pdfs" / f"{name}.pdf") as worker:
        image = await worker.page_image(page_index=0, rotation=0)
        return await worker.call(lambda _: mark_proposals(answer=answer, image=image))

marked = asyncio.run(preview())
print(len(marked.sheets), marked.legend.splitlines()[1])
EXAMPLE
```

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

- Checked the working tree over `ebfd8fd` from the repository root. SHA-256 of
  `git diff HEAD -- src/pydelity` was
  `60b8f10cca8b3a688733e6eedd765be7d279cf467c55f414c59ff6856baa799e`. New
  `extracting/readings.py` had SHA-256
  `cece042414e1824e6d3f5553e33062c2e60cf14b7c8a96af25c97a9fa404188a`. Ruff check
  and format check with `--no-cache`, `.venv/bin/ty check src`,
  `git diff --check` and the workflow check passed.
- `PYTHONPATH=src .venv/bin/python -B -` used temporary blank pages, dummy keys,
  MockProviders and a non-loopback socket guard. A stand-in sequence on page
  index 1 row 7 returned to the second occurrence's cell. Inspected both answer
  and correction schemas, saved pages, break and chain inputs, joined row 12 and
  split row 7, with and without styles. Checked adjacent answers, two marks,
  blanks, invalid separators, missing and repeated ranges. Joined-cell offsets
  changed from 3, 5, 6 to 9, 5, 12. A partial repeat failed coverage. A whole
  repeat needed no second sequence.
- With the same Python command and guard, `pytest.main` on
  `tests/pydelity/assembling/test_chains.py` with
  `-q -m 'not costs-money' --tb=short --disable-warnings -p no:cacheprovider`
  passed 62. Supplied `readings=[]` only in memory to existing stand-in table
  answers. Shipped readers require the new fields. No private PDF or live calls.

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

- From the repository root over `ebfd8fd`, SHA-256 of
  `git diff HEAD -- src/pydelity` was
  `c90517b505ba7e032013adec09d659bce62c1c4f3f117a9cc5cb47cce297af3c`. New
  `assembling/evidence.py` had SHA-256
  `60563655fe480c9b472fc65c327e895773b949123c869e9bbf19937c320f1ffd`. Readings
  unchanged. Repeated the DEV-011 static and workflow checks. All passed.
- `PYTHONPATH=src .venv/bin/python -B -c` read the local imnci document and
  notes without writing. Supplied validity flags and empty readings in memory
  solely for comparison. Inspected 702,748 pack characters and forced 513
  windows at a 300 printed-character limit. Matched all four IDs above, the
  omission reason, parent and both pages of the outer box. Checked deterministic
  serialization, PDF and text request and reviewer rules, preamble and both
  title conventions, missing and duplicate decisions, missing parents and a
  cycle. A changed omission reason changed the pack hash and left printed inputs
  identical. Actual window and pack text feed the existing estimates. DEV-014
  adds joint window sizing. No live quality assessment.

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

- From the repository root over `ebfd8fd`, SHA-256 of
  `git diff HEAD -- src/pydelity` was
  `ca3dba7aa1806f40fa3689ed2547aeb8ad380b95dfb8d99ee9acfa2c542676b1`. New
  `assembling/evidence.py` had SHA-256
  `9d6d2c11f5495a181afae38ce1cd9c4d26e0b6d48f54c29999d07f5c8ab6a61e`. Readings
  unchanged. DEV-011 static and workflow checks passed.
- `PYTHONPATH=src .venv/bin/python -B -c` used the same in-memory inputs for
  get_photo as for imnci above. Verified both index 6 signatures in assembly
  text, pack and cut requests. Exercised all five types with identical labels
  and false states, with styles on and off. Type-only enum checks failed as
  intended. Stand-in values with and without two signature discriminators passed
  projection checks and merged under their respective schemas. Both schemas
  stayed unchanged. The shared rules apply to requests and reviews. No file
  writes to the sample, provider calls or assessment of model choices.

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

- From the repository root over `ebfd8fd`, SHA-256 of
  `git diff HEAD -- src/pydelity` was
  `e81a3448f7394fff7f7701b3069681bb97a8da346fa2a16e50f187eadcec8306`. New
  `assembling/evidence.py` had SHA-256
  `4442d712410fbf161edddce0c62ed8047453615b334d576110a6695d48e28161`. Readings
  unchanged. DEV-011 static and workflow checks passed.
- `PYTHONPATH=src .venv/bin/python -B -c` compared imnci read-only with current
  fields supplied in memory as in DEV-012. At limit 100 the table and 12 unique
  figures shared one request of 9,504 characters, 1,739 printed characters.
  Checked both directions, the five counts, twelve separate records with page 59
  citations, duplicated edges, expanded spans, missing and competing links,
  exclusion reason, unknown path and absent placement on either side. Moving a
  picture before the table and changing its section kept the table's window
  order, the picture's node and non-citable ancestry. Fresh and JSON
  round-tripped unseen copies, mixed quotes and object references failed
  locality and received no value or citation from the unseen place. In the
  displaced simulation all 16 pre-mapping window sizes matched serialized bodies
  (783,552 characters, approximate default projection cost USD 5.3042006).
- Ran the DEV-011 in-memory pytest command on `assembling/test_chains.py`,
  `proposing/test_domain_schema.py` and `projecting/test_projection.py` under
  `tests/pydelity/`. The first run passed 133 and failed seven. Charging
  metadata against the output cut shifted unrelated units in five cases.
  Restored their printed-content cut. Size the indivisible group with its
  pictures and descriptions, and charge repeated context in serialized input.
  All five plus the failed-answer retry and two placed/offered picture cases
  passed on rerun. Two assertions still expect box/container and container_fill
  instead of the approved id/parent and box fill. Left those for Tester. Final
  gap reporting for unresolved edges belongs to DEV-017.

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

- From the repository root over `ebfd8fd`, SHA-256 of
  `git diff HEAD -- src/pydelity` was
  `f921294d7cbdbca0c1fa80a43fae44e574d50b53d045669793fcd41ca6b05c2c`. New
  `assembling/evidence.py` had SHA-256
  `e7516667c6fbb68e101ff4680885bb8e7ae1bdea688e8e7f18fac1721d6c6615`.
  `extracting/readings.py` unchanged from DEV-011. Repeated the static and
  workflow checks there. All passed. Interrogate as in DEV-010 gave 100%.
- `PYTHONPATH=src .venv/bin/python -B -` repeated the simulated two-page join
  from DEV-011. Read the saved document and projected JSON answers against
  joined row 12, with styles on and off. The pack and window agreed. The
  sentence appeared once, preserving true and false separately. Checked
  first-use citation order, original page 1 alone, bold ranges [0, 2) and [7,
  11), no whole-text variants, unchanged schema and ordinary copies and quotes.
  Rejected partial, reordered, invented and out-of-window readings, extra or
  repeated cells, altered spaces and case, invalid ordinals and damaged offsets.
  Invalid reading quotes supplied no value or citations.
- Ran the blank-page example below through proposal, projection and review. All
  three saw the reading. A second simulation gave a partial answer then a
  complete retry. Three partial corrections from the verifier were rejected and
  the complete answer survived. Both runs resumed with zero new requests. The
  current coverage report still flags the first mark-only cell as
  `section_uncited`. The merge retains ranges for DEV-016 and DEV-017.
- The DEV-011 in-memory fixture command on `projecting/test_projection.py` and
  `proposing/test_domain_schema.py` under `tests/pydelity/` passed 76 and failed
  the two old box expectations recorded in DEV-014.
  `PYTHONPATH=src .venv/bin/python -B -m pytest -q -m 'not costs-money' --doctest-modules --tb=short -p no:cacheprovider src/pydelity/projecting/prompts.py src/pydelity/assembling/chains.py src/pydelity/projecting/places.py`
  passed nine. The `answer_form` example still expects no reading choice. Left
  formal tests and documentation for their owners. The DEV-010 full run and open
  text-only verdict class difference remain historical context. No live
  requests, spend, real recovery or supplemental rendering.

**Implementation Notes**

The following checks run from the repository root without model access or
charges. Three existing projection checks passed without fixture changes.

```sh
PYTHONPATH=src .venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  tests/pydelity/projecting/test_projection.py \
  -k 'a_record_cut_into_two_windows or lists_of_values_from_several_windows or each_unit_goes_to_its_most_specific_entry'
```

The example uses temporary files, dummy keys and local providers. It prints
`{'answer': 'go now home', 'yes': True, 'no': False} True`, the two citations
for cells 1 and 2 on page index 0, then `New requests on resume 0`.

```sh
PYTHONPATH=src .venv/bin/python -B - <<'PY'
from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
import socket
import pydelity
from tests import conftest as base
from tests.pydelity import conftest as data
from pydelity.proposing.validators import OTHER_TEXT_SCHEMA

connect = socket.socket.connect

def local(sock, address):
    if isinstance(address, tuple) and address[0] not in ("127.0.0.1", "::1", "localhost"):
        raise AssertionError("External connection")
    return connect(sock, address)

table = data.table.__wrapped__()([["☑ yes", "go go home", "☐ no now"]], header_rows=0)
table["readings"] = [{"pieces": [
    dict(row=0, cell=c, text=t, occurrence=n, separator=s)
    for c, t, n, s in [(1, "go", 1, ""), (2, "now", 0, " "), (1, "home", 0, " ")]
]}]
page = data.page_answer.__wrapped__()(data.page_item.__wrapped__()("table", table=table))
schema = {"type": "object", "additionalProperties": False, "properties": {
    "answer": {"type": ["string", "null"], "x-verbatim": True},
    "yes": {"type": "boolean"}, "no": {"type": "boolean"},
    "other_text": OTHER_TEXT_SCHEMA,
}}
proposal = dict(domain_schema=schema, before_first_heading={"path": "", "reason": None},
                parts=[], sections=[])
unit = "u-p0000-001"
cells = [f"{unit}/r0/c{i}" for i in range(3)]
quote = {"reading": {"table": unit, "ordinal": 0}, "quote": "go now home", "from": cells[1:]}
answer = {"value": {"answer": quote, "yes": True, "no": False, "$cites": [cells[0], cells[2]]}}
with ExitStack() as stack:
    root = Path(stack.enter_context(TemporaryDirectory()))
    patch = stack.enter_context(pytest.MonkeyPatch.context())
    patch.setattr(socket.socket, "connect", local)
    stack.enter_context(contextmanager(base._no_provider_access.__wrapped__)(patch, root))
    start = stack.enter_context(contextmanager(base.mock_providers.__wrapped__)(patch))
    assemble = data.assemble_pdf.__wrapped__(
        base.blank_pdf.__wrapped__(), start, base.survey_answer.__wrapped__()
    )
    config = {"advanced": {"projection": {"verify": True}}}
    mock, document = assemble([page], proposal_answers=[proposal],
        projection_answers={"before_first_heading": answer}, run=config)
    domain = pydelity.load("out").domain
    print(domain.value, domain.verified)
    print([(c.place, c.pages) for c in domain.strings[0].citations])
    sent = len(mock.requests)
    pydelity.run("blank.pdf", config=config | {"output_dir": "out", "pause": False})
    print("New requests on resume", len(mock.requests) - sent)
PY
```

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

- Checked the working tree over `b3c00fe` from the repository root. SHA-256 of
  `git diff HEAD -- src/pydelity` was
  `9197e8d2b8c7193eed8dbe26059632df48f08ff0af0a6cbbef4b6f3f403f7270`. New
  `projecting/support.py` had SHA-256
  `1413e1b9174497ca6120f5f765e734917d7d5e5f6fdc65ca136035701cb16663`. Ran Ruff
  format and check on projecting with --no-cache, ty check src, git diff --check
  and the workflow check. All passed.
- `PYTHONPATH=src .venv/bin/python -B -c` used handwritten and imnci read-only,
  supplying current fields in memory as in DEV-012. Checked escaped pointers,
  false and zero in arrays, two user property collisions, a repeated mark,
  partial parent quotes, repeated cells, combining characters, state-only
  fields, linked and unseen pictures, conflicts and unrelated equal values. Ten
  malformed or out-of-scope variants failed without value credit. Source order
  moved the first of two records to /rows/1 and its support followed. Within one
  unit the existing stable order stayed intact. Before mapping, imnci with its
  saved schema yielded 16 estimated windows, 48,566 shared and 51,229 verifier
  characters, USD 5.4954372 without verification.
- Repeated the DEV-015 example with individual mark attributions for /yes and
  /no. The saved support has the two marks at [0, 1) and three /answer ranges at
  [3, 5), [5, 8) and [6, 10). Loaded values stayed unchanged and resume made
  zero requests. DEV-017 replaces the old gap calculation. No live requests,
  charges or supplemental rendering.
- Recovery frame 1, F-1 and F-4. Checked the working tree over `70510b5` on
  macOS from the repository root. SHA-256 of `git diff HEAD -- src/pydelity` was
  `c7df576f1e8d5eb676bf68a658cc040963624d49d1a24e0546a797bb38a3e82d`. The eight
  checks in the original command in Plan Notes passed unchanged. The grade line
  now reads `partly_cited`. The example in `answer_form` shows `$supports` and
  the reading choice. The form itself is unchanged.
- `.venv/bin/python -B -c` exercised `merge_answers` in memory. Equal scalars,
  paired array items, nested items and matching record keys keep distinct
  contributions. Checked NFC and whitespace key comparisons, first spelling,
  repeated items in one window, escaped pointers and final order after sorting.
  Duplicate sources did not add another entry. A source outside the window and a
  discarded conflict received no credit. False and zero conflicted.
- With sockets blocked, the same interpreter compared the merge at `70510b5`
  with the working tree using saved answers in `pydelity-output/`. Added
  `bbox_valid` and empty `readings` in memory only and matched the rebuilt
  window IDs. All four values equaled the saved values. Objects, strings,
  conflicts, issues and gap counts stayed unchanged. No support was lost or
  duplicated. Across three windows, handwritten went from 518 to 520 supports,
  adding the /issuing_body quote at [0, 34) and the /version copy at [0, 13).
  Copy and quote can describe the same range, which counts once for coverage.
  Totals stayed at 64 for handwritten_indic_astra, 269 for get_photo and 8,245
  for imnci. The 12 unresolved picture links remain visible.
- A temporary run of the grades fixture with the merge and domain fingerprint
  from `70510b5` initially reused stale coverage twice. Included the existing
  coverage schema version in the local domain fingerprint. Repeating the run
  with the corrected code rebuilt both outputs on first resume. Support grew
  from five entries to seven. The next resume kept the new fingerprint. The
  estimate was zero, both saved window files stayed byte-identical, the value
  stayed the same and neither resume sent a request. Used the local stand-ins
  with external connections blocked. Reran the DEV-018 example with
  `.venv/bin/python -B -` and saw five supported ranges, two partly cited cells,
  zero additional estimated USD and zero new requests.
- From the repository root on Python 3.13.9,
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings --tb=short -n 4 tests`
  passed 668 tests with 34 warnings.
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings --tb=short --doctest-modules src -rs`
  passed 123 doctests with one explicit `+SKIP` and five warnings. Repeated in a
  temporary copy of the current source, tests, examples and package inputs with
  `uv sync --offline --locked --python 3.14 --quiet`. Python 3.14.10 with `-n 3`
  for tests and without `-rs` for doctests gave the same totals and 29 and five
  warnings respectively. In that copy,
  `.venv/bin/interrogate --no-color --omit-covered-files src` gave 100%.
  `uv build --offline --quiet` and `.venv/bin/twine check --strict` on the
  resulting wheel and source distribution passed.
- `.venv/bin/ruff format --check --no-cache src`,
  `.venv/bin/ruff check --no-cache src`,
  `.venv/bin/ty check src --output-format concise`, `git diff --check` and
  `node .standards/bin/check.mjs` passed. No Windows run, live requests,
  charges, supplementary rendering or changes to Tester files.
- Implementation review recovery, frame 1 (see Plan Notes). Reproduced check C
  at `8c9b942`. The amount 100 covered all of `10 100`. The same command now
  credits only [3, 6) and leaves [0, 2) missing. The controls `20 100` and `100`
  still give [3, 6) and [0, 3) respectively. All three passed projection checks.
  The matcher compares complete words after NFC and punctuation normalization.
  It counts occurrences across the cited leaf or specific fragment. A mark or
  field boundary cannot make the same scalar occurrence available twice. When a
  word repeats and there are too few matches to locate it, it earns no credit
  without a narrower attribution.
- Checked the working tree over `8c9b942` from the repository root on macOS with
  Python 3.13.9. SHA-256 of `git diff HEAD -- src/pydelity` was
  `03a099ca7678798680f0538a8e32f656415b65a37474cf5495a6affed35a5fe1`. Only
  `src/pydelity/projecting/support.py`, `src/pydelity/projecting/projection.py`
  and `src/pydelity/pipeline/runner.py` changed in the package for this step.
  `git diff --exit-code 24617c7 -- tests` passed.
- `.venv/bin/python -B -c` compared the credited offsets with independently
  counted words for every three-word source and two-word scalar over `0`, `1`,
  `10`, `100`, `00`, `X`, `XX` and `X1`. All 32,768 matched. Also checked 12
  numeric merges, 16 strings and two quote cases. Zero, `1,000`, combining
  characters, Hangul, Chinese and Devanagari kept source offsets. A single 100
  left both copies in `100 ☑ 100` ambiguous. An explicit second occurrence
  credited [6, 9) only. Two quotes covered `abcdef` together. The DEV-018
  example still gave five ranges and two partly cited cells.
- Replayed 26 saved windows in memory with sockets blocked and the same missing
  fields supplied as above. Compared the old and new scalar matchers read-only.
  The four domain values matched disk. Objects, strings, conflicts, issues and
  coverage sections stayed identical. Support counts stayed at 520 for
  handwritten, 64 for handwritten_indic_astra and 269 for get_photo. For imnci,
  8,245 entries became 8,175. All 77 removed record ranges already had copy or
  quote support. Seven new record ranges kept the matching words. These
  comparisons assess the merge of existing answers only.
- The same interpreter used the setup below with the previous matcher and domain
  fingerprint to write a stale pair. Repeated with local stand-ins for Claude
  Opus 5.5, GPT-6.3 Astra and Gemini 4 Neon. `load` required a refresh. The
  estimate left the pair unchanged. The first resume rebuilt the domain and
  coverage from the identical saved window. The value stayed 100. The coverage
  gap, `section_uncited` in the domain and run review, and HTML agreed. The
  second resume kept the new pair byte for byte. The additional estimate and
  request counts were zero. Only the local merge fingerprint includes the new
  rule. Loading a published pair now reads the referenced answers to check it.
- `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests/pydelity/{projecting,report/test_html.py,pipeline/test_runner.py,test_api.py,test_cli.py}`
  passed 156 with 29 warnings.
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests`
  passed 689 with 34 warnings. After clarifying the loader's error docstring,
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings --tb=short --doctest-modules src -rs`
  passed 123 with one explicit `+SKIP` and five warnings.
  `.venv/bin/ruff check --no-cache src && .venv/bin/ruff format --check --no-cache src && .venv/bin/ty check src --output-format concise && .venv/bin/interrogate --no-color --omit-covered-files src && git diff --check`
  passed with 100% docstring coverage. Reran the offline examples in DEV-003,
  DEV-004 and DEV-007. All gave their stated results. No live calls, charges,
  supplemental renders or Windows run.

**Implementation Notes**

From the repository root, use a temporary one-cell table and local stand-ins for
$0. Expect amount 100, support at [3, 6), a `partly_cited` gap at [0, 2), zero
additional estimated USD and zero new requests on resume.

```sh
sed -n '/^# Begin offline scalar coverage$/,/^# End offline scalar coverage$/p' .standards/docs/development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md | .venv/bin/python -B -
```

```python
# Begin offline scalar coverage
import socket
from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
import pydelity
from tests import conftest as base
from tests.pydelity import conftest as data
from pydelity.proposing.validators import OTHER_TEXT_SCHEMA

connect = socket.socket.connect


def local(sock, address):
    if isinstance(address, tuple) and address[0] not in (
        "127.0.0.1",
        "::1",
        "localhost",
    ):
        raise AssertionError("External connection")
    return connect(sock, address)


table = data.table.__wrapped__()([["10 100"]], header_rows=0)
table["readings"] = []
page = data.page_answer.__wrapped__()(
    data.page_item.__wrapped__()("table", table=table)
)
schema = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "amount": {"type": "integer"},
        "other_text": OTHER_TEXT_SCHEMA,
    },
}
proposal = dict(
    before_first_heading={"path": "", "reason": None},
    domain_schema=schema,
    parts=[],
    sections=[],
)
cell = "u-p0000-001/r0/c0"
answer = {"value": {"amount": 100, "$cites": [cell]}}
with ExitStack() as stack:
    root = Path(stack.enter_context(TemporaryDirectory()))
    patch = stack.enter_context(pytest.MonkeyPatch.context())
    patch.setattr(socket.socket, "connect", local)
    stack.enter_context(
        contextmanager(base._no_provider_access.__wrapped__)(patch, root)
    )
    start = stack.enter_context(contextmanager(base.mock_providers.__wrapped__)(patch))
    assemble = data.assemble_pdf.__wrapped__(
        base.blank_pdf.__wrapped__(), start, base.survey_answer.__wrapped__()
    )
    config = {"advanced": {"projection": {"verify": True}}}
    mock, _ = assemble(
        [page],
        proposal_answers=[proposal],
        projection_answers={"before_first_heading": answer},
        run=config,
    )
    result = pydelity.load("out")
    coverage = result.domain_coverage
    spans = [(s.start, s.end) for s in coverage.support if s.place == cell]
    gaps = [
        (g.reason, g.start, g.end)
        for section in coverage.sections
        for g in section.places
        if g.place == cell
    ]
    print("Amount", result.domain.value["amount"])
    print("Supported", spans)
    print("Missing", gaps)
    assert result.domain.value["amount"] == 100
    assert spans == [(3, 6)] and gaps == [("partly_cited", 0, 2)]
    opts = dict(config=config | {"output_dir": "out", "pause": False})
    estimate = pydelity.estimate("blank.pdf", **opts)
    print("Estimated additional USD", estimate.expected_usd)
    assert estimate.expected_usd == 0
    sent = len(mock.requests)
    pydelity.run("blank.pdf", **opts)
    print("New requests on resume", len(mock.requests) - sent)
    assert len(mock.requests) == sent
# End offline scalar coverage
```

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

- From the repository root over `b3c00fe`, SHA-256 of
  `git diff HEAD -- src/pydelity` was
  `72b6114d4440f1f814911db000cd892b6d7a7673a8c36c5b596f62dc0679e5cb`. New
  `projecting/support.py` had SHA-256
  `1b9121fa15c9714118afcc408989210cf84d8672972698def44a2674be64012a`. Repeated
  the DEV-016 static and workflow checks including runner and HTML.
- `PYTHONPATH=src .venv/bin/python -B -c` reassembled the saved projection
  answers in memory with current document fields as in DEV-012. All four domain
  values matched. The 17 mark cells and 60 description-only figures each had
  record support. Removing each one independently exposed its gap. The two other
  handwritten rows still showed four missing components apiece. The imnci
  projection still lacks 12 links on index 59. Three other figures have no
  unambiguous visual support because the description differs. A generated
  description does not supply printed words. Checked Unicode marks with
  combining characters, punctuation alone, duplicate symbols, split quotes,
  state-only fields and all four placement outcomes. Exclusions produced no
  actionable issue.
- `PYTHONPATH=src .venv/bin/python -B -` ran the DEV-015 example with the
  individual attributions from DEV-016, a first cell containing just the mark,
  an additional blank and a cell holding HTML markup. Only the two partial texts
  and the markup cell had gaps. Matched five components across saved and loaded
  JSON, one section issue, run review and escaped HTML. Zero new requests on
  resume. No live calls, costs or supplemental renders.
- With the same command and socket guard, ran pytest.main on
  `tests/pydelity/{projecting/test_projection.py,report/test_html.py}` with
  `-q -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings`.
  With the table builder adapted in memory, 48 passed and 10 failed. Two
  projection assertions expect the old box fill or one summary for a whole row
  instead of both cell IDs. Eight HTML cases used other old answer shapes. With
  readings added only to the stand-in responses in memory, 14 HTML checks passed
  and one still expects the old count and wording. Left the formal tests and
  documentation to their owners.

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

- Assessed the checkout on `tz6/evals` over `b3c00fe` on macOS. SHA-256 of
  `git diff HEAD -- src/pydelity` was
  `5a9991877ad536f702c580ce17468ac1eb24423f3c633ef876d063284eeb991a`. New
  `src/pydelity/projecting/support.py` had SHA-256
  `c5697f73125f79f39c1634726458478f95643ba2d8eb073cd251151ad6b061f6`. Commands
  below ran from the repository root. Used Python 3.13.9 in `.venv` and 3.14.10
  in a temporary UV_PROJECT_ENVIRONMENT. Ran
  `uv sync --offline --locked --python 3.13`. For 3.14 the offline cache lacked
  some locked packages. Used
  `uv sync --locked --python 3.14 --no-install-project`, then
  `uv sync --offline --locked --python 3.14`.
- Ran `python -B -` with the 1965 scan, temporary outputs, dummy API keys,
  MockProviders, a socket guard blocking external connections and empty readings
  added to older table answers only in memory. On both interpreters, rotated
  Astra, Claude Opus 5.5 and Gemini 4 Carbon across all seven steps. Used
  per-step instructions, medium effort, two check retries, French translation,
  plain versions, styles on and off and verification on and off. In each of 12
  combinations the estimate and the confirmation agreed on pending agents and
  expected amounts. Verified the step instructions and providers in the captured
  requests. Each run gave 10 responses without review or 20 with review,
  matching the ledger. Reports identified the PDF and verification settings.
  Returned results equaled loaded results, including text-only verdicts. All
  warm estimates and request counts were zero. The mixed run starting with Astra
  and text-only verification estimated USD 4.300684, including possible joins.
  Simulated usage cost USD 0.672. Requests for an outline and proposal and their
  reviews fell back to text after four simulated context errors. The 20
  successful responses were reusable. Separately forced failed uploads and
  verified inline transport.
- With `PYTHONPATH=src .venv/bin/python -B -` and the same stand-ins, compared
  successive estimates, confirmations and sends with pauses. The seven stages
  made 2, 4, 2, 4, 4, 2 and 2 requests. The next run made none. Sync step calls
  had the same totals and matched the loader. Async step calls reused them all.
  A single-page selection stayed partial until the other page was available. The
  full result and load included both current pages. Standalone extract returned
  the selection.
- A first comparison overestimated downstream requests when only review was
  pending. Estimation now uses the current answers to preview later inputs
  without publishing them. It assumes no correction. Execution replans after
  each actual decision. Enabling review together or separately for breaks,
  assembly, translation, schema and projection estimated and sent 1, 2, 2, 1 and
  1 requests respectively. A changed projection instruction sent two and changed
  concurrency sent none. Cancellation or a provider error during projection
  review left the old domain and coverage unavailable and the saved answer
  reusable. Resume sent just the verifier. A strict failure used three review
  attempts and kept the original value. Checked accepted and rejected text-only
  corrections as well. Dumping a text-only correction directly omitted required
  null style fields. The stored verdict type now supplies them before
  validation.
- Five simulated blank pages at neighbor distances 0, 1 and 2 counted 5, 13 and
  19 shared images. Only verification added five expected sheets. Captured price
  inputs confirmed that each sheet and legend used ordinary input charges after
  the marker. The low budget stopped before any request. Estimates still depend
  on actual sheet counts, decisions, text density, corrections, retries,
  transport and cache behavior.
- `PYTHONPATH=src .venv/bin/python -B -c` repeated the four read-only
  comparisons from DEV-017. All four final values matched. The 17 marks, 60
  figures and 12 unresolved links reproduced. Rechecked normalized and repeated
  quotes and rejected an explicit fragment cutting a symbol off from its
  combining character. The imnci pre-mapping example now estimated USD
  5.5434372. Repriced the 14 saved Astra responses with `price_usage` using
  their recorded usage, totaling USD 2.189201 after per-row rounding. The ledger
  hash still matched DEV-005. The independent calculation remains with Tester.
  These comparisons exercise deterministic processing of saved answers. They
  cannot establish what another model would read.
- Both environments passed `uv pip check --offline`, Ruff format check and Ruff
  check with `--no-cache` on src, `ty check src` and
  `interrogate -g "$scratch" --no-color --omit-covered-files src` at 100%.
  `uv lock --check --offline`, `uv build --offline --out-dir "$scratch/dist"`,
  `twine check` on the wheel and source distribution, isolated wheel installs
  under `uv pip install --offline --no-deps --target` and imports of the new
  module passed. Also checked the Git diff and workflow records.
- On each interpreter, with PYTHONPATH unset,
  `python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests`
  gave 384 passed and 268 failed.
  `python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --doctest-modules src --disable-warnings`
  gave 122 passed, one skipped and one failed. The answer form example still
  expects the old shape. An earlier diagnostic run with src on the path also
  failed the strict installation check. It passed on both installed builds.
- Reran the 268 failures in four local 3.13 processes with
  `.venv/bin/python -B -` and `pytest.main` with the same selection and loopback
  guard. Supplied readings, box validity and page evidence fields only in the
  in-memory fixtures. 237 passed and 31 failed. These include the prior six API
  and one cost field expectations, eight visibility and repeated-line
  expectations, five marked-request shapes, six image and projection cost
  expectations, two box field expectations and three coverage or summary
  expectations. The committed suite remains red. Tester should independently
  check the underlying behaviors and reconcile those assertions, including the
  conservative visibility filter that can omit readable hints. No test, example
  or documentation files changed. No Windows run, live provider use, paid calls
  or real supplementary rendering. No finding here authorizes those calls or
  recovery for a PDF.

**Implementation Notes**

From the repository root, run this example using the command below. It uses a
blank PDF, simulated evidence and local providers. It prints the crossing quote,
both states, five ranges and the two partial cells. The mark-only cell is
covered. Both estimated additional spend and new requests are zero.

```sh
sed -n '/^# Begin offline projection$/,/^# End offline projection$/p' .standards/docs/development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md | uv run --offline --locked python -B -
```

```python
# Begin offline projection
import socket
from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
import pydelity
from tests import conftest as base
from tests.pydelity import conftest as data
from pydelity.proposing.validators import OTHER_TEXT_SCHEMA

connect = socket.socket.connect


def local(sock, address):
    if isinstance(address, tuple) and address[0] not in (
        "127.0.0.1",
        "::1",
        "localhost",
    ):
        raise AssertionError("External connection")
    return connect(sock, address)


table = data.table.__wrapped__()([["☑", "go go home", "☐ no now"]], header_rows=0)
table["readings"] = [
    {
        "pieces": [
            dict(cell=c, occurrence=n, row=0, separator=s, text=t)
            for c, t, n, s in [
                (1, "go", 1, ""),
                (2, "now", 0, " "),
                (1, "home", 0, " "),
            ]
        ]
    }
]
page = data.page_answer.__wrapped__()(
    data.page_item.__wrapped__()("table", table=table)
)
schema = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "answer": {"type": ["string", "null"], "x-verbatim": True},
        "yes": {"type": "boolean"},
        "no": {"type": "boolean"},
        "other_text": OTHER_TEXT_SCHEMA,
    },
}
proposal = dict(
    before_first_heading={"path": "", "reason": None},
    domain_schema=schema,
    parts=[],
    sections=[],
)
unit = "u-p0000-001"
cells = [f"{unit}/r0/c{i}" for i in range(3)]
quote = {
    "reading": {"table": unit, "ordinal": 0},
    "quote": "go now home",
    "from": cells[1:],
}
answer = {
    "value": {"answer": quote, "yes": True, "no": False, "$cites": [cells[0], cells[2]]}
}
answer["value"]["$supports"] = [
    dict(occurrence=0, place=cells[0], pointer="/yes", text="☑"),
    dict(occurrence=0, place=cells[2], pointer="/no", text="☐"),
]
with ExitStack() as stack:
    root = Path(stack.enter_context(TemporaryDirectory()))
    patch = stack.enter_context(pytest.MonkeyPatch.context())
    patch.setattr(socket.socket, "connect", local)
    stack.enter_context(
        contextmanager(base._no_provider_access.__wrapped__)(patch, root)
    )
    start = stack.enter_context(contextmanager(base.mock_providers.__wrapped__)(patch))
    assemble = data.assemble_pdf.__wrapped__(
        base.blank_pdf.__wrapped__(), start, base.survey_answer.__wrapped__()
    )
    config = {"advanced": {"projection": {"verify": True}}}
    mock, _ = assemble(
        [page],
        proposal_answers=[proposal],
        projection_answers={"before_first_heading": answer},
        run=config,
    )
    domain = pydelity.load("out").domain
    print(domain.value, domain.verified)
    print([(c.place, c.pages) for c in domain.strings[0].citations])
    coverage = pydelity.load("out").domain_coverage
    for s in coverage.support:
        print(s.pointer, s.place, s.component, s.basis, s.start, s.end)
    gaps = [(gap.place, gap.reason) for sec in coverage.sections for gap in sec.places]
    print(gaps)
    assert gaps == [(cell, "partly_cited") for cell in cells[1:]]
    assert domain.value["yes"] is True and domain.value["no"] is False
    opts = dict(config=config | {"output_dir": "out", "pause": False})
    estimate = pydelity.estimate("blank.pdf", **opts)
    print("Estimated additional USD", estimate.expected_usd)
    assert estimate.expected_usd == 0
    sent = len(mock.requests)
    pydelity.run("blank.pdf", **opts)
    print("New requests on resume", len(mock.requests) - sent)
    assert len(mock.requests) == sent
# End offline projection
```

---

## Plan Notes

### Suspended Assignment 1

`Recovery Frame`: `2` `Recovery Reason`:
`The requested rework needs design decisions on durable spend uncertainty, request bounds, record IDs and continued box ancestry before Developer can revise the plan.`
`Purpose`: `CORRECTION` `Target`:
`Frame 1. Prevent covered control disclosure first and reconcile all 32 open implementation findings with the 27 additional requested cases in 18 batches.`
`Assessed Inputs`:
`11491c68f0c1b4dfb041f8862bac879f7950419b. Reviewed code 3bf3db2. Incoming SHA-256 prefixes for scope 3b46a2b06efc5746, design f147feb7a3ce38f1, context 3ca8d32462a98cf7, plan ed12444340f22379, verification 36867857342dd76a, implementation review 1efaaa02ad1a5b42, decisions 3ad365ffa85105a0, original catalogue 33af226c65e87237 and validation 2a5630af3517b70b.`
`Next Action`:
`On return to Developer, restore frame 1 and compare the corrected design and affected evidence with these inputs. Revise this plan, split independent outcomes, list new names, present the full proposal and stop for explicit approval. Start with control privacy only after approval.`

#### Scope of this recovery

Developer still owns [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012) through [F-043](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-043) under IMPLEMENTATION. The additional
27 cases are user rework. One nested design decision interrupts this assignment.
No change to finding ownership, full delivery, the major-only review standard or
earlier evidence. The requested outcomes fit the existing acceptance conditions
and audited pipeline. I found no missing baseline fact or change of product
scope that must precede design. No project references loaded (`NONE`).

The user clarified STEPWISE. Keep `tony` locked, AFTER_IMPLEMENTATION and no
increment. This plan is reopened for correction only. Prior self-checks describe
the earlier implementation. They do not establish the corrected outcomes. The
build steps and their earlier dependencies have not yet been materially revised.
Do not execute that graph or ask for approval of these notes. Keep DEV-001
(upstream packages) and DEV-010 (marked verifier views) done. Neither result
was disproved. Recheck both as consumers. The remaining steps have open
problems in the outcomes identified below.

On return, use the [batch notes](#reconciliation-for-resumption), the
[dependency order](#order-to-preserve-when-revising) and the
[current observations](#developer-observations-before-handoff).
[Earlier recoveries](#earlier-recovery-history) and the
[approved names](#approved-names) follow this assignment.

#### Decisions needed from Architect

The Developer skill's Pre-Implementation Sufficiency Gate requires an
established contract for public and saved behavior. The design's allowance for
equivalent internal representations does not determine these choices.

- **Spend after interruption.** I-59 joins [F-016](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-016). Under *Permission and saved
  results* and *Providers and prices*, root `cost.jsonl` holds one row per
  returned response in both modes. `current.json` is per result directory.
  `run.json` can be absent for standalone steps, replaced on startup or hidden
  by a binding change. A response lost before the first byte and a run with no
  response can leave the same ledger. Even a valid prefix can contradict a
  trusted earlier total. Reading other result trees would break isolation.
  Specify what durable evidence may exist at the root, when uncertainty begins
  and clears, how to reconcile an ambiguous append exactly once, and how
  unresolved charges reach inspection, estimates and the guard. Compare
  retaining an independently verifiable boundary with extending the ledger's
  transaction model. A total alone misses a first append failure. A pending
  request is not a returned response. Keep legitimate zero, actual unpriced
  usage, interrupted attempts and missing history distinct. Require no
  reconstruction of arbitrary edits or unreported provider activity.
- **What the user confirms.** [F-039](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-039) with I-44 and I-72 makes the difference
  between a bound and an estimate observable. `costs/schemas.py:52` promises
  the most requests. `guides/costs.md` promises one ordinary confirmation per
  run. *Planning and spending* counts retries per pending invocation. The set
  can grow after that confirmation. Establish how the CLI and Python represent
  the bound and what may proceed when the plan grows. A true conservative
  ceiling can overstate work. A conditional count needs a defined decision
  before extra spend. A second prompt changes the one-confirmation behavior.
  Keep the separate once-per-run limit decision, per-request holds, no maximum
  price and noninteractive Python. Do not assume new consent from a correction.
- **Published identity.** I-29 with [F-031](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-031). Under *Window ownership and
  citations*, respect key fields, local positions and stable order. The public
  `objects[].key_path` contains actual keys, and `id` serializes that path.
  The occurrence member `$n` cannot hold both the user's key and the counter.
  The approved suffix convention for answer metadata applies to `$cites` and
  `$supports`. Decide the collision-safe public encoding and equality across
  nested arrays, unresolved values and numeric spellings. Consider a distinct
  occurrence representation versus a consistently escaped member. Keep IDs
  stable for unaffected inputs. Never reserve user keys or change a schema.
  For I-85 reconcile the earliest-citation fallback in
  `reference/projection-checks.md` with the no-context-movement guarantee in
  `guides/projection.md`. The existing stable neighbor rule is a candidate
  when no local ordering evidence exists. Support remains outside ordering.
- **Ancestry across pages.** [F-033](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-033) with the placement and link work.
  `DocumentContainer.container` has one parent. `ContainerPiece.container`
  identifies the page box itself. No parent for that piece survives in the
  document. *Shared evidence for schema and projection* describes a single
  parent chain and nearest mapped enclosing box. Specify what survives assembly
  and reload and how placement, holder fills and evidence handle a unit spanning
  disagreeing mapped parents. Compare carrying piece relationships in the
  document with using verified page relationships at every consumer. The
  latter changes input dependencies. Preserve the merged ID, visible conflict,
  supported local ancestry and independent outline. Do not split the model's
  group or impose the first parent everywhere.

Also confirm the boundary for I-47, I-48 and I-68 if maintaining exact numeric
tokens would change `JsonValue`, saved verdicts or output modes. A finite
lossless value and rejection of a lossy conversion have different effects on
retries and valid records. No new file, field, setting, option, issue, hint or
other public name is selected here. Bring every additional name back for
explicit approval before building. The earlier approved names below remain
historical authority for their existing uses.

#### Reconciliation for resumption

I checked the review headings and status fields against both catalogues.
Validation retained 79 priority entries including [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011) and I-12. Both are
resolved. The 77 remaining catalogue IDs comprise 50 covered by 32 open
findings and 27 additional P2 cases. Formal priorities are one P0, 29 P1 and
two P2. At catalogue level the original remaining 1 / 40 / 36 becomes
1 / 47 / 29 when the review's P1 priority applies to I-10, I-15, I-20, I-21,
I-25, I-38 and I-63. This is scheduling priority only. Reviewer determines
formal status. The only primary entry for [F-034](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-034) is in batch 7 with both
catalogue IDs, including I-20 from batch 15.

The batch notes identify affected approved outcomes and where further work must
attach. Each open catalogue ID has one primary assignment. A DEV reference locates the
existing behavior to reconcile. It does not expand that step's approved
intent. Where the step lacks the stated behavior, split out a new atomic step
on return. References to review checks identify the reproduction and positive
controls. The observations below distinguish current probes from prior
evidence. Source paths are relative to `src/pydelity/` unless specified.

##### Batch 1 — Visible controls

*What reaches a page request · Reuse and publication*

**[F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012) · P0 · I-01** — DEV-007

AC-005, AC-028, AC-029

AB. `surveying/probe.py` tests ordinary annotations and accepts any nearby
text or an Off appearance. `extracting/extraction.py` and `prompts.py` forward
both states. Require visible paint attributable to that control. Withhold both
states on overlap, clipping, missing or uncertain appearance. Exercise checkboxes and
radio buttons, visible marks and blanks, filtered facts, both agents, retry
evidence, comparisons, review and reused pages. Invalidate unsafe hint inputs
before read, including neutral snapshots and dependents. Keep safe geometry
and advisory behavior.

##### Batch 2 — Resolved interruption controls

*Reuse and publication*

**[F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011) and I-12 · resolved controls only** — DEV-003 · AC-028

Keep the existing suspension and revalidation on survey reuse. Run Z, AA and
AF with matching settings, public cancellation, forced preparation failure,
partial extraction, changed breaks, language, styles, neighbors and supplied
schema. Inspect before resuming. Estimates leave the index intact. Expose only
revalidated pages, matching adjacent breaks and dependents. Restore compatible
paid work with no extra requests. A fresh survey and rotation are separate
controls. No fix assigned or counted here.

##### Batch 3 — PDF identity

*Permission and saved results · Providers and prices*

**[F-013](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-013) · P1 · I-02, I-04, I-64, I-65, I-77** — DEV-002

AC-003, AC-005, AC-007, AC-009, AC-023, AC-028, AC-034

AD. `utils/pdf.py` counts and hashes separate reads. Facts, upload, inline
fallback, range, break and chain workers and `report/images.py` reopen paths.
Restoring the file can conceal the mismatch. Bind size, count, hash and every
consumer to verified bytes, or fail before use. Compare two sizes and counts,
swaps in both directions, same-count replacements and restoration at each
boundary. Inspect upload reuse, JPEGs, ranges, crops, manifest, partial pages
and stable reuse. Exclude tainted cache entries. Keep worker isolation.

##### Batch 4 — Disclosure and input protection

*Permission and saved results · Reuse and publication*

**[F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018) · P1 · I-03** — DEV-007

AC-004, AC-005, AC-029

AE. `utils/check_retries.py` logs full failure messages containing proposed
and source text from `projecting/validators.py` before either ruling. Trace
both debug and ordinary output on retry, success, refusal and exhaustion. Keep
only safe location, counts and outcome in diagnostics. Preserve necessary
correction evidence inside the permitted request. Avoid data-bearing refs and
exception details in logs.

**[F-015](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-015) · P1 · I-37, I-40** — DEV-002

AC-017, AC-028

AC. `pipeline/runner.py` prepares outputs before protecting inputs. A run
record can replace a supplied schema before spending. `utils/answers.py`
clears all direct files on overwrite. Before cleanup, writes or spend, compare
file identities and intended destinations for PDF, schema and config,
including aliases and links. Check a schema at `run.json`, a disposable input
under `schema/`, cap denial, standalone calls, editable proposal and normal
regeneration.

**[F-014](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-014) · P1 · I-76** — DEV-004

AC-005, AC-017, AC-028

AC vs A. Missing `current.json` erases proposal provenance in
`pipeline/current.py`. `proposing/domain_schema.py` treats an unknown file as
edited and can send it to a mapper. Keep ambiguous files intact and require
trustworthy provenance or explicit selection before adoption or replacement.
Contrast missing, corrupt and intact binding on a PDF switch with a genuine
same-PDF edit and supplied schema. Inspect estimates, mapping calls and mode
isolation.

##### Batch 5 — Spend and paid answers

*Providers and prices · Planning and spending · Reuse and publication*

**[F-016](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-016) · P1 · I-05, I-74** — DEV-005

AC-024, AC-025, AC-027, AC-028

AC. `providers/ledger_model.py` prices before append. `costs/ledger.py` skips
a torn tail and drops it at the next append. `costs/budget.py` relies on
parsed rows. Apply the design decision above. Inject failures before bytes,
mid-line, after append and during sync, then restart. Verify one charge or
durable uncertainty, valid unterminated rows, hard interior errors, cumulative
partial streams, retries, concurrency, zero rates, unknowns and no duplicated
charge across CLI, load, report, estimate and guard.

**[F-017](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-017) · P1 · I-09** — DEV-003

AC-027, AC-028

AC. `pipeline/runner.py` invalidates the survey or pages before consent.
`pipeline/current.py` deletes the only reusable binding. Withhold incompatible
outputs immediately but preserve intact private candidates until replacement
or explicit discard. Decline changed survey or verification at USD 0.01.
Inspect during refusal, return to the old settings with no calls, then change
inputs for real. Keep the batch 2 protections.

**[F-019](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-019) · P1 · I-07** — DEV-008

AC-005, AC-007, AC-027, AC-028

AH2 vs AH. `extracting/replay.py` can reject tiling consistently.
`rendering.py` stores failure, `extraction.py` always rejects reuse and
another paid extraction pauses again. Use simulated unavailable, transient and
changing evidence. Ensure identical unisolatable input makes progress on the
visible path or stops before another purchase. Retry transient rendering
locally. Never claim success or render during estimate or denial. No new
recovery authorized.

##### Batch 6 — Malformed retained answers

*Decisions and corrections · Support and coverage*

**[F-022](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-022) · P1 · I-18** — DEV-011

AC-010, AC-028, AC-029

AG. `assembling/chains.py` bounds only excess positive repeated headers. A
retained count of −2 selects a nonexistent row. Check bounds before any join,
indexing or omission, including retained verdicts. Keep usable rows and the
diagnostic. Exercise negative, zero, valid positive, excess and absent rows on
assembly and resume.

**[F-029](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-029) · P1 · I-33** — DEV-016

AC-018, AC-021, AC-028, AC-029

AJ and AK. `projecting/places.py` builds four texts but two leaves on a mixed
table and field. `support.py` indexes them as parallel lists. Associate each
component with its actual source during construction. Keep unmatched content
and the discrepancy visible. Check mixed field, list, table, figure and clean
inputs through merge, first publication and resume. Truncating both lists
would lose evidence.

**[F-030](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-030) · P1 · I-28** — DEV-016

AC-017, AC-028, AC-029

AI, AM and AN. A retained duplicate generated `x-key` makes
`projecting/merging.py` pop the same property twice. Supplied schemas already
reject it. Keep the warning and disable the invalid rule before mutating
contributors. Check two matching items on first load and retry, a valid single
key and supplied-input rejection. Keep items separate without supported
identity. Share the decision with batches 10 and 17.

##### Batch 7 — Tables, lists, payments and picture links

*A reading that crosses cells · Shared evidence for schema and projection · Decisions and corrections*

**[F-023](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-023) · P1 · I-17, I-56, I-60** — DEV-011

AC-010, AC-011, AC-013, AC-029, AC-030

AG. `extracting/validators.py` tests rightmost extent, missing an interior
hole. `assembling/validators.py` checks references and page order but accepts
zero spans and swaps 10 and 90 across rows. Check occupied positions, span
bounds, source row membership and relative order on simple appends before
accepting a replacement. Retain printed blanks, legal expansion, different
widths, splits and crossings. Include I-51 as a duplicate control and
`test_chains.py` column expansion.

**[F-021](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-021) · P1 · I-19** — DEV-014

AC-012, AC-013, AC-019, AC-021

AG. `assembling/chains.py` drops a repeated label and its edge, then exempts
omitted sources. The independently kept picture cannot be offered again. Carry
the link only to an explicit destination. Surface unresolved edges otherwise.
Check later picture on repeated label, joined cells, spans and separate
endpoints. Trace both directions into packs, windows, citations and
missing-link reports.

**[F-034](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-034) · P1 · I-82, I-20** — DEV-014

AC-009, AC-012, AC-013, AC-029, AC-030

AK and AO. `extracting/validators.py` accepts impossible adjacent directions.
`assembling/chains.py` reads local targets only from the first caption piece.
Own both halves here. Validate real page bounds on initial and corrected
answers. Gather local links from all fragments in source order and explicit
cross-page links, deduplicating resolved IDs. Check first, last, single page,
multiple fragments, valid adjacent targets, retained links and unchanged unit
order.

**[F-035](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-035) · P1 · I-62** — DEV-011

AC-029, AC-030

AJ. `assembling/validators.py` counts sources and checks the boundary pair.
`chains.py` takes only the first marker and level from a combined slot.
Protect distinct numbered entries, order and nesting before accepting the
chain. Compare four entries against three after a squash, explicit
continuation, genuine level changes and a sub-list spanning several breaks.
Preserve same-role joins.

**[F-036](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-036) · P1 · I-84** — DEV-011

AC-029, AC-030

AJ. `verifying/validators.py` and `assembling/chains.py` permit omission of a
second 125 after the continuation starts. Enforce the actual start boundary in
checks and application. Even after exhaustion retain impossible repeats with
an issue. Contrast two payments with a valid preceding repeat. Keep similarity
decisions with the model.

##### Batch 8 — Quoted positions and styles

*Window ownership and citations · Support and coverage · Decisions and corrections*

**[F-024](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-024) · P1 · I-22** — DEV-015

AC-011, AC-017, AC-018, AC-020, AC-030

AE. `projecting/validators.py` deduplicates IDs but a row and child revisit
the same positions in `support.py`. The reversed quote passes. Use an ordered
traversal of unique contributing leaf ranges in validation, resolution and
credit. Reject reversal and doubling one occurrence. Keep genuinely repeated
text at distinct places, narrower citations and explicit readings.

**[F-025](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-025) · P1 · I-23, I-79, I-73** — DEV-015

AC-017, AC-020, AC-027, AC-028, AC-029, AC-030

AE. Global markers and symmetric prefix removal admit invented minus,
selection or quantity. `merging.py` gives a partial amount the full signed
variants. `projection.py` hashes unrelated markers. Allow omission only of an
actual marker from a cited entry. Check added signs and ticks, an excluded or
separately projected list, a real printed quantity and marker-only changes
elsewhere. Keep valid substrings with gaps. Attach variants only to a complete
single source and avoid unrelated window retries.

**[F-026](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-026) · P1 · I-26, I-52** — DEV-015

AC-017, AC-030, AC-031

AI and AM. `styles.py` and `projecting/merging.py` search a separate
normalized string. Omitted bullets and composition boundaries lose runs
through the suffix. Use the verified source offsets for runs. Check both
normalization directions, Hangul, Indic vowel signs, accented Latin, both
bullet forms, bold, strike, color, following digits and styles off. Preserve
fills and ambiguity handling.

##### Batch 9 — False coverage

*Support and coverage*

**[F-027](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-027) · P1 · I-31, I-43** — DEV-017

AC-018, AC-020, AC-021

AE. `projecting/support.py` credits an entire source group for a partial
normalized hit and removes numeric punctuation while matching words. Credit
proven positions only. Compare partial and complete combining groups, split
evidence, attached and spaced signs, percent and per mille, moved decimal or
comma, slash and colon via quote, record and explicit support. Keep ordinary
word comparison, no locale assumptions.

**[F-028](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-028) · P1 · I-32, I-36** — DEV-016

AC-018, AC-019, AC-020, AC-021, AC-029

AE. `support.py` grants a boolean a whole fragment as a mark and accepts
blanks as payload even for missing non-text evidence. Check actual mark
boundaries and surviving payload, including picture, cell-link and state
qualifiers. Leave sentences and both amounts visible. Keep real false, zero,
blank properties, empty cells and a mark beside copied words. Separate invalid
attributions from missing coverage.

##### Batch 10 — Record identity and schema choices

*Window ownership and citations · Decisions and corrections*

**[F-031](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-031) · P1 · I-30, I-39, I-75** — DEV-016

AC-017, AC-018, AC-020, AC-030

AI and AN. `projecting/merging.py` treats nested records as plain, compares
numeric JSON spellings and merges before all contributors establish the common
rule. Use original contributors to determine identity before information is
lost. Check flat and nested equal records on distinct pages, identical states
and marks, 1 versus 1.0, booleans, all permutations of mixed branches,
unanimous keys and two items from one answer. Inspect IDs, pointers, order and
actual support.

**[F-032](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-032) · P1 · I-66** — DEV-015

AC-017, AC-029

AI and AN. `projecting/validators.py` trials branches without inherited
`x-verbatim`. A copy accepted under a flat enum fails equivalent `anyOf`.
Preserve inherited copy and quote forms through references and alternatives.
Check both legitimate corrections, missing evidence and unsupported structure.
Validate resolved domain values at the established later boundary. Keep the
intentional I-24 distinction.

##### Batch 11 — Translation and retained warnings

*Reuse and publication · Decisions and corrections*

**[F-020](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-020) · P1 · I-70, I-71** — DEV-003

AC-028, AC-029, AC-030

AF. `assembling/assembly.py` retains wording while clearing answer metadata.
`translating/translation.py` can skip registering the held version for review.
Bind unresolved decisions and provenance to the surviving text and variant.
Check objections for translation and both plain versions, reassembly, off/on,
changed instructions, pauses, load and free resume. Remove stale warnings on
resolution or replacement. Do not reintroduce superseded text.

**[F-037](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-037) · P1 · I-42** — DEV-011

AC-027, AC-028, AC-030, AC-031

AJ. `assembling/chains.py` assigns the first source language.
`translating/translation.py` copies a mixed join as if every part matched.
Consider every nonempty contributing tag for copy eligibility. Check both
orders, compatible scripts, unknown tags, mixed list, text and cell joins and
all-target controls. Translate a mixed unresolved whole once. Account for
changed batches and reuse.

##### Batch 12 — Estimates, ledger integrity and reuse

*Planning and spending · Reuse and publication*

**[F-039](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-039) · P1 · I-10** — DEV-006

AC-025, AC-027, AC-028

AL3. `pipeline/runner.py` confirms once. `costs/budget.py` counts known
invocations. A translation correction changes the pending simplification and
reviews. Apply the agreed request contract before extra work. Check zero and
positive retries, unchanged and corrected variants, changed mapping and
projection, missing override key only when needed, refusal and independent
holds. Include I-11 as the disagreement versus agreement control. No
demonstrated dollar-cap breach.

**[F-042](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-042) · P2 · I-69** — DEV-003

AC-027, AC-028

AK. `surveying/facts.py` changes `measured_at` alone. `pipeline/current.py`
withdraws a survey on the file hash. Revalidate the survey and review using
effective evidence. Check standalone refresh followed by zero requests, a real
evidence change, changed rules and deliberate full overwrite. Never restore
unsafe old visibility facts.

**User rework · P2 · I-59** — DEV-005

AC-025, AC-027

A parseable prefix or absent ledger can contradict the last trustworthy
record. `pipeline/runner.py:_reconcile` overwrites the contrary totals. Check
loss of a whole row and missing file against reliable evidence before refresh.
Preserve uncertainty on restart. Include a fresh folder, valid later appends
and no proof of loss. Share the batch 5 accounting decision.

**User rework · P2 · I-08** — DEV-003

AC-028

`pipeline/current.py:_publish` withdraws the old binding before replacement.
An intact original can become unusable after a failed verifier save. Exercise
both sides of file replacement and index save on a break and downstream
answer. Reuse only validated intact candidates and never publish failed work.
Pair with refusal and interruption.

**User rework · P2 · I-44, I-72** — DEV-006

AC-027

`projecting/projection.py` estimates without mapped furniture.
`assembling/assembly.py` allows one chain per break. Mapping or five actual
continuations add work. Under the same decision as AL3, compare one versus two
windows with a mapped header, four estimated versus ten reviewed chain calls,
zero retries, verification off and warm reuse. Reconcile actual placement and
chains before spend.

##### Batch 13 — Cleanup, reports and schema freshness

*Permission and saved results · Reuse and publication*

**[F-040](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-040) · P1 · I-63** — DEV-002

AC-028, AC-034

AK. `report/images.py` removes all JPEGs when the manifest is unavailable.
`extracting/extraction.py` similarly sweeps page-prefixed PNG crops. Constrain
cleanup to identifiable generated assets after input protection. Check
unrelated JPEG and lookalike PNG survival, matching, missing and foreign
manifests, rewritten page, valid regeneration, interruption and no-cost
resume.

**[F-043](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-043) · P2 · I-13** — DEV-002

AC-028, AC-034

AK. `pipeline/current.py` clears the old index before withdrawal sees the
previous HTML. A standalone measurement leaves stale HTML at its normal path.
Withdraw the owned old report on source switch before replacing bindings.
Compare standalone measurement, new assets interrupted before HTML,
same-source reuse, successful regeneration and reload. Keep unrelated files.

**User rework · P2 · I-55** — DEV-002

AC-017, AC-028

`utils/files.py` matches the temporary suffix alone before schema selection in
`pipeline/runner.py`. Check a non-owned backup with matching suffix, an active
input and a real interrupted temporary output. Combine ownership and alias
checks with batch 4. Preserve ordinary safe cleanup.

**User rework · P2 · I-14, I-45** — DEV-004

AC-017, AC-028

`proposing/domain_schema.py` protects the proposal write but a later edit can
race publication. `pipeline/current.py:_same_schema` accepts UTF-16 and
repeated keys that `proposing/validators.py` rejects. Use consistent strict
parsing and recheck the editable source before spending and publication.
Compare mid-projection edit, malformed or duplicate members, harmless key
reordering and explicit supplied input. Preserve the edit. Estimate, returned
results, reload and report must agree.

##### Batch 14 — Fields, repetitions and explicit joins

*Shared evidence for schema and projection · Decisions and corrections*

**[F-041](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-041) · P1 · I-15** — DEV-013

AC-016, AC-029, AC-030

AK. `extracting/validators.py` checks marked types for missing states but
accepts a checked signature despite `extracting/schemas.py`. Check
type-specific states and choice options on original and corrected answers.
Compare true and false checkbox and radio, genuine signatures, text, choice
and printed controls without widgets. Preserve the good original and visible
issue. No inference of approval.

**User rework · P2 · I-41** — DEV-013

AC-016, AC-029, AC-030

`verifying/validators.py` checks only nonempty item text. A changed checked
state can be omitted without a discrepancy. Expose comparable structural
contradictions. Contrast opposite and equal states before a continuation with
no comparable content. Keep the non-strict repeat policy. Do not classify
images or infer meaning.

**User rework · P2 · I-57** — DEV-013

AC-012, AC-016, AC-017

`projecting/places.py:place_furniture` deduplicates by path and printed text
even when that text is empty. Compare two mapped unlabeled states and
independent pictures at one path. Keep distinct non-text evidence while
preserving genuine repeated printed headers and the existing furniture
coverage boundary.

**User rework · P2 · I-83** — DEV-013

AC-016, AC-027, AC-029, AC-030

`extracting/validators.py:_item_text` omits printed options. Language and line
evidence can be lost and translation can become unnecessary. Exercise options
alone, with a prompt, with a value and without text. Carry tags to the
whole-text translation decision. Compare translated tokens and requests
separately. Keep measurement hints advisory.

**User rework · P2 · I-86** — DEV-011

AC-010, AC-011, AC-029, AC-030

`assembling/validators.py` checks order only within a slot. `chains.py`
applies explicit joins only to neighbors, allowing an unambiguous 1 and 25 to
stay separate. Check adjacent paired sources for an explicit join. Compare 125
with two cells in one- and two-column cases, valid space and newline joins,
ambiguous spans and expansion. Preserve model discretion where pairing is
unclear.

##### Batch 15 — Pictures, captions and physical groups

*Shared evidence for schema and projection · Window ownership and citations*

For captions see the single assignment in batch 7, including the later fragment.

**[F-033](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-033) · P1 · I-21** — DEV-012

AC-014, AC-015, AC-017, AC-028, AC-030

AO2. `assembling/chains.py` retains the first parent. `assembling/evidence.py`
and `projecting/places.py` follow it for the later unit. Apply the ancestry
decision above. Compare separate versus genuinely linked parents, a unit on
the second page and one spanning the break. Inspect mapping, proposal,
projection and reviews, cycle protection, fills, omitted headings, independent
outline and reload. Batch 7 owns all caption targets.

**User rework · P2 · I-16, I-81** — DEV-009

AC-009, AC-012, AC-013, AC-029

`extracting/schemas.py` coerces booleans to indexes.
`extracting/validators.py` checks listed bounds but accepts a figure entirely
outside its proposed table. Check raw boolean versus integer zero, both
coordinates, disjoint valid proposed boxes, corrected box or link, overlap and
invalid geometry. Avoid measurement thresholds, nearest links and silent
reassignment.

**User rework · P2 · I-61** — DEV-014

AC-012, AC-013, AC-029

`assembling/validators.py` checks offered figure kind and prior placement
without connecting its page to its destination. Compare an unchanged earlier
row with a legitimate continuing or spanning cell. Reject only provably
impossible page relationships. Check both independently citable endpoints and
retained valid links.

##### Batch 16 — Wording and numeric safety

*Providers and prices · Decisions and corrections · Reuse and publication*

**[F-038](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-038) · P1 · I-25, I-38** — DEV-003

AC-028, AC-029, AC-030

AO. `translating/validators.py` and `assembling/validators.py` check IDs and
pieces but accept whitespace that erases a usable version. Exercise full
translation and both simplifiers with empty, whitespace, valid replacement,
genuinely empty input and permitted null copy. Preserve originals, issues and
whole-text variants on rejection through reload and resume. Check retries and
both style settings.

**User rework · P2 · I-47, I-48, I-68** — DEV-016

AC-017, AC-028, AC-029, AC-030

`projecting/agents.py` receives decoded `WindowAnswer` or verdict. Duplicate
names and numeric precision may already be lost. `llm.py` rejects infinity but
`projection.py` hashes the whole rejected verdict. Check raw nested
duplicates, 1e400, adjacent integers above 2^53 as integers and with .0,
near-integer decimal and ordinary finite values on answer and review. Preserve
usable originals, finite diagnostics and equal file and fingerprint semantics
on first publication and reuse. Verify where raw text exists per adapter.

##### Batch 17 — Schema, identity and order

*Window ownership and citations · Decisions and corrections*

**User rework · P2 · I-27, I-29, I-58, I-85** — DEV-016

AC-017, AC-018, AC-020, AC-030

`projecting/merging.py` keys failed copies as null, overwrites `$n`, keys
arrays before sorting and falls back to all citations. Different supported
records can merge, split, collide or reverse. Together with batch 10 check
valid null versus unresolved, key 1/1/2 with user `$n`, reversed copies for
equal and unequal codes, and heading-only context versus local order. Check
nested copies, unique IDs, stable ties, pointers and contributors. Keep
support out of identity.

**User rework · P2 · I-53, I-78** — DEV-016

AC-017, AC-027, AC-029, AC-030

`projecting/validators.py` constructs parent and branch defaults separately
and consults only `$cites` for locality. Merge also sees identifying copies
and quotes. Check inherited and branch required arrays inline and via
references, explicit empties and impossible defaults. Correct a partial record
sharing a copied heading with and without a repeated heading citation. Keep
genuine local missing-field checks and avoid needless requests.

##### Batch 18 — Coverage and conflict diagnostics

*Support and coverage*

**User rework · P2 · I-34** — DEV-017

AC-013, AC-019, AC-020, AC-021

`projecting/places.py:_outcome` treats a null path without a reason as
intentional. `merging.py` suppresses a missing edge. Compare missing, blank
and valid reasons, unknown path and no placement. Preserve the warning and
show an actionable picture link when exclusion is unproven. Compare both
endpoints in coverage, review and HTML.

**User rework · P2 · I-35, I-67** — DEV-016

AC-017, AC-018, AC-020, AC-021, AC-029

`projecting/support.py` allows malformed verbatim scalars into inference and
checks explicit fragments independently. A single 10 covers both halves of
1010. Keep unsupported bare strings out of credit. Compare valid copies,
quotes and ordinary scalars. Check one, both and overlapping occurrences, full
values and genuine separate evidence. Count each contributing occurrence once.
Preserve missing digits and the earlier direct citation control.

**User rework · P2 · I-80** — DEV-017

AC-018, AC-021, AC-030

`projecting/merging.py` uses record citations for conflict alternatives
despite more precise value sources. Trace retained and discarded alternatives
to their own verified pages and cells. Compare heading-only, direct and empty
record citations. Review, coverage and HTML must point to the two amounts.
Only the winner contributes final support.

#### Order to preserve when revising

1. Start with batch 1. Make the control filter and invalidation observable
   together. The original DEV-003 and DEV-006 foundations already exist.
   Separate their later corrective work from the prerequisites of DEV-007 in
   the revised graph. Avoid postponing privacy behind unrelated spending work.
   Run the batch 2 controls before changing currentness and after each such
   change.
2. Bind all reads to the source in batch 3. Bring the diagnostic fix forward
   with privacy. Protect inputs and schema selection in batch 4 before cleanup
   and asset work in batch 13. Include P1 image loss now. Put report withdrawal
   and schema freshness at those same publication boundaries.
3. Address batch 5 with batch 12. Durable spend precedes budget admission.
   Candidate retention precedes refusal, failed replacement and identical
   refresh. Reconcile request growth early because [F-039](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-039) is P1. Repeat counts
   after the actual chain, translation and projection planners change.
4. Make retained answers safe in batch 6. Then establish source membership in
   batch 7 with batch 14 fields, repeat constraints, explicit joins and batch
   15 physical relationships. Bring P1 signature, ancestry and both caption
   cases forward. Combine language evidence and retained warnings in batch 11
   with P1 blank corrections from batch 16 before checking whole-text variants.
5. Check raw response safety from batch 16 before relying on numeric equality.
   Establish batch 8 positions before styles and support. Resolve batch 10
   identity, schema alternatives and batch 17 ordering together before
   attributing final pointers. Apply batches 9 and 18 to the surviving
   contributions. Close with DEV-018 across the full dependency chain.

Separate new steps where there are independent exits or checks, especially
pre-write input protection, review retention, list and repeat decisions,
translation eligibility, raw answer handling, grouping and branch validation.
DEV-016 expressly assumed unchanged record matching. It cannot by itself
authorize a new ID format. The notes follow the user's batch numbering.
Allocate new DEV identifiers only while preparing the material revision
against the returned design. Use the protocol ID helper for each. Keep prior
step IDs, history and unaffected evidence.

#### Developer observations before handoff

From the repository root, `git diff --stat 3bf3db2 HEAD` showed only workflow
state and the implementation review. Source and tests match the reviewed
revision. Both catalogue files and the decisions file were read in full. The
observations below are pre-fix Developer diagnostics on Python 3.13.9.
Reproduction labels refer to the implementation review at the recorded hash.

- Used `.venv/bin/python -B -c` with the review's A setup through canned
  answers, a new temporary directory per case, dummy credentials, loopback-only
  sockets and the repository stand-ins. Replayed AB, Z, AA, AF, AG and AL3.
  For AB compared exact positive and negative hint markers rather than
  printing message contents. The covered pair had equal pixels at 72, 144,
  200 and 300 dpi. Both ordinary saved contexts and both agents distinguished
  the two states. The uncovered pair differed visually and each request kept
  its proper state. This isolates the hint channel from original PDF upload.
- Z's four cancellations and AA's six preparation failures withheld all six
  old outputs. The five reused-survey failures made no requests. Resumes
  matched load. The unchanged resume was free. AF re-extracted exactly one
  missing page in each case and restored the first break only with matching
  settings. Retaining nine translations or nine sets of all variants lost the
  verifier objections on the changed run and reload. That is a separate defect.
- AG accepted both grids, swapped two amounts, kept a zero span, dropped the
  repeated label's picture edge and raised `IndexError` for −2 in `_row_drops`.
  AL3 confirmed two requests with retries disabled, charged four simulated
  responses of USD 0.024 each, then reused everything. The historical three-call
  example is not a ceiling. No monetary limit was set.
- Ran the review's AE, AI, AM and AN in memory with the same Python command.
  Both retry outcomes logged synthetic values. The out-of-order parent quote,
  invented markers and partial signed variant passed. The combining slash,
  attached signs, changed scale, attributed flag and blank had no gap.
  Canonical Hangul and Bengali variants and both markerless entries lost styles.
  The numeric split, one nested versus two flat records, two versus three
  records under reversed contributors, repeated-key exception and inherited
  choice rejection all reproduced. Matched spellings, complete marks, a flat
  enum and a single key differentiated the controls.
- Extended the review's `leaf`, `Window`, `run_projection_checks` and
  `merge_answers` examples in memory. Two failed copies merged as one null key.
  User keys 1, 1, 2 produced three pointers but two distinct IDs. Reversing
  copies caused either two identical published array keys or one record for
  different ordered codes. Changing only a local citation to the context
  heading reversed two instructions with unchanged support. Sharing a heading
  by copy allowed merge but the missing-field check still objected. A schema
  repeating its permitted properties in each `anyOf` branch passed all three
  schema screens. Missing details failed shape and final validation while
  supplying both allowed empty arrays passed. A branch missing its own property
  declaration was screened out and supplies no evidence for that case.
- A malformed verbatim string received full scalar support despite a shape
  failure. Two fragments of 10 credited both halves of 1010. Conflict
  alternatives pointed to pages 1 and 3 while the amounts were on 2 and 4.
  A missing exclusion reason still yielded `left_out`. `AnswerFigureCell`
  converted booleans into indexes. Synthetic `merge_containers`, `box_lines`
  and `_box_entry` lost the second parent unless both parents continued.
- `WindowAnswer.model_validate_json` kept only the last duplicate member,
  rounded 9007199254740993.0 down and kept the integer token intact.
  `WindowVerifierVerdict` turned the near-integer into 20.0. For 1e400 its
  serialized correction held null while hashing its JSON-mode dump raised
  `ValueError`. This shows a decoder boundary. It establishes no live provider
  incidence. With in-memory reads, `_same_schema` accepted equivalent UTF-16
  and duplicate-member bytes that `read_schema_file` rejected. Reformatting
  valid JSON passed both.
- Compared `read_ledger`, `_cost` and `_finish_last_line` using mocked text
  and `BytesIO`. Empty input gave zero with no unknowns. A complete row without
  a newline survived. A torn second row warned but had the same subtotal and
  zero unknowns as a lost row. Tail cleanup reduced both to the same prefix.
  Simulated independent readers also let `open_pdf` combine the first size and
  count with the second digest. The cleanup pattern matched a non-owned
  temporary suffix. Automatic approval review declined a combined replay
  involving file deletion and overwrite because the destinations looked
  repository-relative. No part of that command ran. Used non-mutating probes
  and source inspection for those paths. Other observations rely on the
  cited formal or validation controls checked against current code. No new
  supplement rendering, live calls, or full test matrix in this investigation.
- Compared SHA-256 of each local PDF with its saved ordinary facts and run
  record. `handwritten`, `handwritten_indic_astra`, `imnci` and `get_photo`
  matched with 10, 4, 94 and 9 page files respectively. No measured form
  controls in those four baselines. Use synthetic AB for that gap. Retain the
  5 / 6 / 6 cell control, 90 nested boxes among 182, picture counts
  2 / 3 / 3 / 2 / 2, 60 pictures without printed text and two signatures on
  index 6. Recalculated the 14 historical unpriced Astra rows with Decimal,
  the design's per-request tier and 30-minute write assumptions, subtracting
  reads and writes once and rounding per row. Total USD 2.189201. No repricing,
  invoice claim, content logging or writes to the originals.

#### Controls and gates on return

- [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) through [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011) and I-12 stay resolved. Keep A through J, K through N,
  P, R, S, T, U, V, W, X, X2, Z, AA and AF where applicable. Exercise changed
  PDF, permission and edits, invalid or mixed bindings, invisible glyphs,
  10 beside 100, accepted corrections during writes, partial selection, survey
  replacement and rotation, break hints, wording and instruction changes,
  pauses, stops, interruption on both sides of publication and restoration.
  Use synthetic binding controls without concealed rendering. No old grant
  authorizes a new recovery.
- Keep I-11 and I-51 only as duplicate controls. Preserve the answer-form
  versus final enum boundary (I-24), grouped widget hint (I-46), flattened
  named header comparison (I-49) and substring repeat rule (I-50). Contradictory
  configuration (I-54) is unsupported. I-06 needs a supported final Gemini
  response with the missing breakdown. A double alone is insufficient.
  L-01 through L-19 are excluded. Do not discount a proven contract violation
  merely because a similar example is excluded.
- Apply *Decisions and corrections* across all rows. Check originals and
  corrections, retry and exhaustion, repeated non-strict decisions, strict
  failures, unusable output, refusal and provider errors separately. Preserve a
  usable original and diagnostic. No semantic rules, new model stages,
  post-merge retries, or retries for hints or coverage. Keep measurements,
  approvals and evidence local to the permitted PDF. Do not change probe,
  prompt or output versions or comments. No compatibility code, aliases or
  migrations.
- For each revised step include a runnable offline self-check and the first
  observable result. Check both sides of failure, prior versus kept answer,
  actual prompts, affected hashes, tokens, cache assumptions, holds, ledger,
  publication, sync `load` and an unchanged resume. Scope invalidation to actual
  changed inputs and unsafe evidence. Compare model-generated variability
  separately. Repeat metadata may increase tokens or windows. Local validation
  and re-merge alone should cost no requests. Keep rendered evidence out of
  logs. Prevent disclosure from stale facts even with unchanged version fields.
- Recommend independent Tester coverage of each row's failing and working
  controls across CLI, configuration, sync and async calls, verification off,
  on and changed, mixed overrides and all seven steps. Include prompted
  Anthropic and Gemini, native OpenAI including Astra with supported fallback,
  non-strict projection, streaming and ranges. Use temporary outputs, approved
  public fixtures under 500 KB and offline doubles. Check AC-022 through
  AC-026, AC-031 through AC-034, Python 3.13 and 3.14, Windows, lint, typing,
  unpaid tests, doctests, package and installation. Respect existing test
  approvals. Tester owns new tests and verification. Reviewer owns resolution.
  AC-035 stays with Documenter. No rerun boundary is selected in these notes.
- On return, reconcile changed inputs and present the complete material
  revision as PROPOSED with a persisted approval request. Include ordering,
  one primary assignment per case, names, alternatives, costs, risks and
  independent checks. No implementation until explicit approval. Then pause
  after each approved step per STEPWISE unless an assignment gate requires a
  handoff. Retain full verification and fresh independent implementation review.

### Earlier recovery history

- Fifth implementation review recovery, frame 1 at `d4563a3`. Reopened only
  DEV-003 for
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011).
  The defect concerns when the runner exposes saved work. The existing planners,
  edit policy and publication contract still apply. DEV-003 is done. Rechecked
  DEV-004 and DEV-018 as consumers. All 18 steps are done. No change to approved
  intent, dependencies, names, AUTONOMOUS mode or locked tony style. No
  Developer assignment was interrupted. No Developer project references are
  installed.
- On `tz6/evals`, only state, review and the two supplementary reports changed
  between the reviewed `0550db9` and entry. Scope, design, context and incoming
  plan SHA-256 prefixes were `3b46a2b06efc5746`, `f147feb7a3ce38f1`,
  `3ca8d32462a98cf7` and `e7908ae5a0c01586`. The prior verification
  (`10c830d55508460b`) and blocked review (`5177c7bd287b0e86`) remain intact.
  Used the interruption and I-12 entries in `artifacts/issues_to_fix.md`
  (`33af226c65e87237`) and `artifacts/issues_validation.md` (`2a5630af3517b70b`)
  as supplementary evidence. Both files are unchanged.
- SHA-256 of `git diff HEAD -- src/pydelity` on `d4563a3` is
  `d0c8d12853acc15b8418e3e5bf6d33e6acb7f3d187df688aef473b4b76c91b8e`. Prefixes
  for `pipeline/current.py` and `pipeline/runner.py` are `26b6992902f7613e` and
  `d5466f2cfb87b63c`. No test changes. The cumulative test diff from `b749645`
  still hashes to `c8ce6f8c7b28b3a3`.
- See DEV-003 for Z, AA, I-12 and inspection during writes. From the root on
  macOS with Python 3.13.9, repeated A, C and D from the review with
  `.venv/bin/python -B -c` and B, G–N, P, R, S, T, U and W with
  `.venv/bin/python -B -u -` using A's setup and the reassessment blocks.
  Changed PDF proposed its own schema. Both two-number controls left the first
  amount uncovered. Neither ordinary prompt included the invisible digits. Both
  Spanish budget stops hid obsolete results and sent nothing. The saved proposal
  correction resumed without a request. Schema and language changes at pauses,
  six cited-text cases and changed translation instructions agreed with the
  review. All three interrupted document writes resumed with all 36 sets of
  variants at zero requests. Damaged bytes and a different binding yielded no
  variants. P checked permission separation by binding only.
- [F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010)
  controls R and S hid all six results on pause, interrupt, cancellation and
  standalone survey reuse. Resume at 90° requested two pages, the break and
  outline. U and the unchanged cancellation control restored the original
  results with zero requests. Changing continuation notes or start markers alone
  kept both pages and hid the break. Resume requested the break and outline. W's
  simulated USD 0.01 stops made no requests. The same orientation kept both
  pages and the break. Turning only page index 1 with neighbors off kept only
  page 0. Both resumes kept the edited proposal byte for byte and all 36 sets of
  variants. Repeats sent nothing.
- Ran the following in the checkout on 3.13.9 and with a temporary 3.14.10
  environment on the same source. Each passed 694 tests (34 warnings), three
  isolated API and CLI tests (one warning) and 123 doctests (five warnings, one
  skip for `open_pdf` without `report.pdf`). The three isolated checks used an
  absent supplement. Omitted the six replay tests and one test that sends a
  supplemental image. Automatic approval review rejected the batch containing X
  before execution because it requested `recover_obscured=True` without
  permission for that PDF, even with a stub. Ran the ordinary checks separately.
  Direct and copied survey interruption in a recovered folder remain unexercised
  on this source. No live calls, charges, recovery of obscured content or
  changes to private sources or saved runs.

```sh
.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings --ignore=tests/pydelity/extracting/test_replay.py --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
.venv/bin/python -B -c 'import pytest,sys
from pydelity.extracting import rendering
rendering._supplement=lambda *a,**kw:None
sys.exit(pytest.main(sys.argv[1:]))' -q -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings --doctest-modules src
```

- `uv lock --check --offline` passed. Copied `src/pydelity`, `pyproject.toml`,
  `uv.lock`, README and LICENSE into a temporary directory. Ran
  `uv sync --offline --locked --python 3.14 --quiet`, then the commands above
  with that interpreter, checkout tests and copied source doctests.
  `.venv/bin/interrogate src` passed at 100%. Description length 284 of 512.
  `uv build --offline --quiet --python 3.14` and
  `.venv/bin/twine check --strict dist/pydelity-*` passed for wheel and sdist.
  No Windows or CI run. Did not regenerate docs or repository badges.
- From the repository root,
  `.venv/bin/ruff check --no-cache examples scripts src tests`,
  `.venv/bin/ruff format --check --no-cache examples scripts src tests` (167
  files),
  `.venv/bin/ty check examples scripts src tests --output-format concise`,
  `.venv/bin/zizmor --offline --persona=auditor .` and `git diff --check`
  passed. Mixing absolute test paths with the temporary package included 17
  excluded test initializers (99.5%). Confirmed with verbose output. From the
  root,
  `.venv/bin/interrogate -v --omit-covered-files -g <tempdir> examples scripts src tests`
  passed 3,363 of 3,363. `markdownlint-cli2` 0.24.2 found zero issues across 253
  files. The first `node .standards/bin/check.mjs` after writing the results
  flagged bare finding IDs. Replaced them with links or descriptions. The check
  then passed.
- Frame 1 requires independent full verification on the changed source before
  implementation review resumes. Reassess AC-028, including early exits after
  survey reuse, partial page sets, checked results at each pause, reports,
  edits, estimates, review settings, retained answers and survey replacement.
  The earlier full report predates both source changes. Tester owns formal
  evidence. The finding remains open for Reviewer. AC-035 remains with
  Documenter.

- Fourth implementation review recovery, frame 1 at `3eb6a38`. Reopened only
  DEV-003 for
  [F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010).
  DEV-003 is done. Rechecked DEV-018 estimates and resume. All 18 steps are
  done. The approved outcomes, dependencies, names, AUTONOMOUS mode and locked
  tony style are unchanged. Only review and state changed between `5172d82` and
  entry. No Developer assignment was interrupted.
- SHA-256 of `git diff HEAD -- src/pydelity` on `3eb6a38` is
  `d1ac38c98e57f43acf64303705d3c6fdb91c83b1fa8eb260e16175b2ec4a4ad7`. SHA-256
  prefixes for `pipeline/current.py`, `pipeline/runner.py` and
  `surveying/facts.py` are `01d9f253760fde34`, `16297c4b783bdb08` and
  `3dde3d35e3a8d4ce`. Tests unchanged. The cumulative test diff from `b749645`
  still hashes to `c2dfa9c6ec4537b6`.
- From the root on macOS,
  `.venv/bin/ruff check --no-cache examples scripts src tests`,
  `.venv/bin/ruff format --check --no-cache examples scripts src tests`,
  `.venv/bin/ty check examples scripts src tests --output-format concise`,
  `uv lock --check --offline` and `git diff --check` passed. Ran
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests`
  and
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings --doctest-modules src`
  on 3.13.9. Repeated on 3.14.10 using a temporary copy of the package and
  metadata with `uv sync --offline --locked --python 3.14 --quiet`, the
  checkout's tests and the copy's doctests. Each passed 702 tests with 34
  warnings and 123 doctests with five warnings and one marked skip (`open_pdf`
  needs `report.pdf`). In the copy, `.venv/bin/interrogate src` passed at 100%,
  `uv build --offline --quiet --python 3.14` built both distributions and
  `.venv/bin/twine check --strict dist/pydelity-*` passed. No Windows or CI run.
- Survey publication and break inspection changed since full verification. Frame
  1 requires full independent testing before implementation review resumes.
  Reassess R, S and U, changed break hints, snapshots, page selection, costs,
  edits and retained variants on the current files. Reviewer owns the finding.
  AC-035 remains with Documenter.

- Third implementation review recovery, frame 1 at `477384a`. Reopened only
  DEV-003 for
  [F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008)
  and
  [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009).
  DEV-003 is done. Rechecked DEV-018 pauses, estimates, reports and projection.
  All 18 steps are done. The approved outcomes, dependencies, names, AUTONOMOUS
  mode and locked tony style are unchanged. Scope, design, context, plan, source
  and tests matched the reviewed inputs on entry. The prior full verification
  covers source `b749645`.
- SHA-256 of `git diff HEAD -- src/pydelity` on `477384a` is
  `793f5a21b22cd2dfcfef50d1912312dacaca7e90c36b0878caf869490e17494b`. SHA-256
  prefixes for `assembling/assembly.py`, `pipeline/current.py`,
  `pipeline/runner.py` and `translating/translation.py` are `1c8db1884d054bb4`,
  `d6014d1adc295a0e`, `8936dd82607da07d` and `e8a805e7477f1353`. Tests
  unchanged, with `git diff b749645 -- tests` still at `f495f7970d4b648b`.
- From the root on macOS,
  `.venv/bin/ruff check --no-cache examples scripts src tests`,
  `.venv/bin/ruff format --check --no-cache examples scripts src tests`,
  `.venv/bin/ty check examples scripts src tests --output-format concise`,
  `uv lock --check --offline` and `git diff --check` passed. Ran
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests`
  and
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings --doctest-modules src`
  on 3.13.9. Repeated with 3.14.10 using a temporary copy of source and package
  metadata and `uv sync --offline --locked --python 3.14`. Ran the second suite
  against the checkout's tests and its doctests in the copy. Each Python passed
  697 tests with 34 warnings and 123 doctests with five warnings and one marked
  skip (`open_pdf` needs `report.pdf`). In the copy, `.venv/bin/interrogate src`
  passed at 100%, `uv build --offline --quiet --python 3.14` built both
  distributions and `.venv/bin/twine check --strict dist/pydelity-*` passed. No
  Windows or CI run.
- The new publication and translation checks affect the prior evidence. Frame 1
  requires full independent testing before implementation review resumes.
  Reassess K–M and G–J, retained plain versions during review, interruption,
  edits, budgets and PDF and permission isolation against the current files. No
  unfinished Developer assignment was interrupted. Reviewer retains the
  findings. AC-035 remains with Documenter.

- Second implementation review recovery, frame 1 at `54ec791`. Only state and
  review changed from the assessed `603c45e`. The scope, design, context, plan
  and verification hashes matched the review on entry. The user selected
  AUTONOMOUS and retained the locked tony style. Reopened DEV-003 for
  [F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007)
  (language change at the assembly pause), then DEV-004 for
  [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005)
  (saved proposal correction) and
  [F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006)
  (schema inputs at a pause). Both steps are done. Rechecked affected DEV-018
  estimates, resume and publication. Approved outcomes, dependencies and public
  names are unchanged. All 18 steps are done. No live calls or new permission to
  recover content.
- Corrected implementation on `54ec791` has SHA-256
  `d9f8188fbc08bbd9893194f7d7e7a0a8dfbc3e7f8355a6a1b794e939214afd7d` for
  `git diff HEAD -- src/pydelity`. SHA-256 prefixes for
  `assembling/assembly.py`, `pipeline/current.py`, `pipeline/runner.py` and
  `proposing/domain_schema.py` are `4511daae6a335caf`, `3650578a12ce2174`,
  `b5e7226eaf1f9242` and `a23e1aca8c9dc7b2`. Tests unchanged, with
  `git diff 684636c -- tests` still at `579e1cdab7059f9e`.
- From the root on macOS, `.venv/bin/ruff check --no-cache src`,
  `.venv/bin/ruff format --check --no-cache src`,
  `.venv/bin/ty check src --output-format concise`, `.venv/bin/interrogate` on
  those four files (100%) and `git diff --check` passed.
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests`
  passed 693 with 34 warnings on 3.13.9. Repeated with six workers on 3.14.10
  using a temporary copy of `src` and package metadata with
  `uv sync --offline --locked --python 3.14`. All 693 passed with 44 warnings.
  On both,
  `python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings --doctest-modules src`
  passed 123 with one skip and five warnings. Ran the 3.14 doctests in the
  temporary copy. There `uv build --offline --quiet` and
  `twine check --strict dist/pydelity-*` passed for wheel and source archive.
  The first Twine invocation also selected the hidden `.gitignore`, so the
  repeat selected only distributions. No Windows or CI run on these changes.
- The previous verification and review describe earlier source. Changes to
  published results, schema selection and pending requests require full
  independent verification before resuming implementation review. Reassess
  checks G–J, estimates, interruption, genuine edits, reuse and earlier
  regression controls against the current files. Reviewer retains the findings.
  AC-035 remains with Documenter, including the interrupted-write caveat.

- Implementation review recovery, frame 1. The source and tests at `24617c7` and
  the hashes of the scope, design, context, plan and full verification report
  match the reviewed inputs. The four corrections restore approved outcomes in
  dependency order. DEV-003 is done for
  `../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002`
  (withdraw stale translations). DEV-004 is done for
  `../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001`
  (recognize generated proposals across PDFs). DEV-007 is done for
  `../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-004`
  (require visible glyph paint). DEV-016 is done for
  `../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-003`
  (credit distinct source ranges). The first three corrections are in `0176965`,
  `c78b9d5` and `8c9b942`. The last is in the working tree identified in
  DEV-016. All 18 steps are done. The four corrections affect saved results,
  prompts and review evidence. Full independent verification must cover the
  current implementation before returning to implementation review. The earlier
  verification report and review describe the prior inputs. No live model calls
  or additional recovery permissions were approved.

- F-5 recovery from full verification, frame 1. At `30e6af8` the source matched
  `4c83c57` and the committed tests reproduced Tester's digest
  `20f0a57c3f4e26e8`. Scope, design, context and the pre-recovery plan matched
  the
  [verification report](../verification/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md).
  Before the fix the DEV-008 replay command passed five cases and reproduced the
  missing supplement at line 201 of `test_replay.py`. Reopened and completed
  only DEV-008 under the approved plan. Checked verifier evidence and reuse
  through DEV-010 and DEV-018. All 18 steps are done. No intervening phase needs
  a rerun. Tester resumes Suspended Assignment 2 with the changed replay source,
  unchanged tests and pending independent assessment of the authorized page,
  live results and Windows CI.

- Recovery frame 1 returns to full verification. DEV-007 corrected F-2 and F-3
  in `70510b5`. DEV-016 corrected F-1 and F-4 on top of that commit. Rechecked
  the affected hint, coverage and resume behavior through DEV-018. No
  intervening phase needs a rerun. Scope, design and Tester inputs under
  `tests/` are unchanged. Tester resumes Suspended Assignment 1 against the
  current source, including the local refresh of previously merged results.
  These checks are Developer feedback. The independent assessment remains open.

- Recovery frame 1 interrupts full verification. At `0c43536` the source matches
  `1d0b954`. The committed test changes reproduce the Tester input digest
  `208fdc6576a0fc35`. Scope, design, baseline and pre-recovery plan match the
  hashes in the
  [verification report](../verification/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md).
  The four failures reproduced unchanged from the repository root with
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --disable-warnings --tb=short tests/pydelity/utils/test_visibility.py tests/pydelity/projecting/test_projection.py::test_coverage_lists_a_cell_no_copy_cites_and_a_line_quoted_only_in_part --doctest-modules src/pydelity/projecting/prompts.py`
  (four other checks passed). Reopen DEV-007 for F-2 and F-3, then DEV-016 for
  F-1 and F-4. The latter owns both the answer form and support through merge.
  Recheck dependent hints, coverage and integration with the corrections. The
  approved outcomes, dependencies, public names and style are unchanged. Keep
  the other steps and Tester's suspended assignment intact.

- The user authorized DEV-016 through DEV-018 together. Restored STEPWISE after
  DEV-018. Verification remains AFTER_IMPLEMENTATION. All 18 steps were ready
  for independent full verification at the original handoff.

- The user authorized DEV-011 through DEV-015 together. Restored STEPWISE after
  DEV-015. The following batch answers the continuation question.

- The user authorized DEV-007 through DEV-010 together. Restored STEPWISE after
  DEV-010. The next batch answers the continuation question.

- The user authorized DEV-005 and DEV-006 together. Restored STEPWISE after
  DEV-006.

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
