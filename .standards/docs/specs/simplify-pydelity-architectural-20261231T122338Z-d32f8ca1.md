<!-- STANDARDS
Artifact: ARCHITECTURE
Cycle: simplify-pydelity-architectural-20261231T122338Z-d32f8ca1
-->

# Technical Design

## Context

The useful unit of reuse is a paid answer. A page can change, a break can still
show exactly the same evidence, and the document can need rebuilding even when
neither model has more work. A single “valid file” flag cannot express those
outcomes.

Use the released source at `86e174a` and `.standards/CONTEXT.md` sections 1–5 as
the comparison. In this design **user** refers to settled decisions in
`graveyard/decisions_and_backlog.md`, the current scope and the four verdict
decisions in the active request. **Guide** refers to
`docs/src/content/docs/guides/`, in particular `reruns.md`, `outputs.md`,
`page-extraction.md`, `projection.md` and `costs.md`. **Design** identifies a
choice of mechanism. Where a design choice affects observable behavior, the
scope protects the behavior too. No Postponed item is needed.

One public operation has stable inputs and exclusive use of its output folder. A
pause ends it. A later operation, even on a copy, starts with no trusted memory.
Several operations on different roots and several page requests within one
operation can overlap.

## Decision

Give the runner the order of work, each step the decision about its answers and
results, and the folder writer the decision about bytes and publication. File
readers never invoke planners. Drive estimation, reuse, execution and inspection
from the same step decisions, carrying the selected values forward. Keep the
separate evidence required to compare what a model actually saw, recover a
replacement and account for a charge.

Replace the private index in one cutover. For page breaks, use one
interpretation of each verdict for checking and assembly. A verdict can need
correction and still contain usable links. The user approved the four rules in
[Page-break verdicts](#page-break-verdicts) and their specified effects only.
Keep all other guarantees. None of the eight trade-offs below is approved.

### Trade-offs for the user

These are estimates of **net production lines saved by relaxing a guarantee**,
relative to keeping it. The basis is the affected definitions at `86e174a`,
excluding blanks, comments and docstrings like the audit. Ranges discount code
still needed for other purposes. They overlap each other and the simplifications
below. Use them to compare choices only.

1. **Hidden content stays out of hints.** The page extraction guide promises
   this. Passing ordinary extracted text and field values through could expose
   covered digits or a concealed consent choice to a model even with recovery
   off. About **1,200–1,600 lines** of the 1,883 in `visibility.py` might go,
   leaving basic extraction and layout. **Keep.** This is the largest cut and a
   privacy loss. Sending the original PDF in other steps gives no permission to
   expose hidden values here.
2. **Coverage identifies missing characters, signs and marks.** This was a
   design choice published in projection and the output fields. Crediting a
   whole cited place could hide a dropped minus sign, an unchecked box or one
   cell of a row. About **400–650 lines** of roughly 866 for matching and
   settling evidence in `support.py` could go. Citation validity and merge
   provenance would remain. **Keep.** Users rely on the gaps to find omissions.
3. **Damaged spending files explain what was lost and what came back.** The user
   requires caution, the costs guide exposes incomplete accounting and
   unresolved attempts, and the detailed reconstruction is a design choice. A
   permanent incomplete warning after damage could lose a known amount or keep
   asking for approval after restoration. About **120–200 lines** of roughly 306
   for gaps, fragments, restoration and shortfalls in `costs/accounting.py`
   could go. Independent witnesses, edit detection and the spending stop would
   still be needed. **Keep.** A user should be able to reconcile a bill after
   restoring a file.
4. **Every durably saved page survives a kill.** The user and rerun guide
   protect paid work. Committing only after renaming could charge again for the
   last completed answer or leave an unrecognized file requiring manual cleanup.
   About **90–150 lines** of roughly 175 for replacement and survivor selection
   could go. Safe temporary writes, ownership and paired visibility remain.
   **Keep.** The saving is small compared with an unpredictable repeat bill.
5. **An in-place schema edit survives pauses and is distinguished from another
   PDF's proposal.** The user requires this. Requiring a separate supplied file
   for edits would make an edited proposal stop the run until moved. About
   **80–140 lines** from 222 in the index and 85 in proposal selection could go.
   Generating schemas and protecting supplied files remain. **Keep.**
   Concentrating the decision in one place removes much of the burden.
6. **Reruns compare actual page images and hints.** The user requires matching
   the actual request. Trusting the PDF and a rendering recipe could reuse
   readings after a renderer or measurement change. About **35–70 lines** from
   53 for view comparison and 138 of related preparation and proof could go.
   First sends and reviews still need evidence. Rendering took roughly 1.4
   seconds of the audit's 1.75-second 20-page rerun. That bounds the rendering
   time this could save. **Keep.** Share each rendering within the call.
7. **An exhausted strict failure costs nothing on the next identical run.** The
   user requires this. Asking again on every strict failure would repeatedly
   bill for a stubborn reading. About **40–60 lines** from 52 handling strict
   identities and exhaustion plus their callers could go. Live retries remain.
   **Keep.** A small record bounds repeat charges.
8. **A standalone step removes the old report.** The rerun guide promises this.
   Leaving the HTML could show a previous document or spend beside new results.
   Only **10–25 lines** are plausible. Withdrawal itself takes 16 of roughly 110
   report and asset lines in `current.py`. Asset ownership and safe replacement
   remain. **Keep.** There is little independent saving.

## Acceptance Coverage

- `AC-001` — The contracts below identify the source, failure and protecting
  evidence for each area and the disposition of its mechanisms.
- `AC-002` — Alternatives compare the cost and risk of keeping, replacing and
  dropping those mechanisms.
- `AC-003` — The separate list above compares eight possible savings. The build
  retains all eight protections.
- `AC-004` — The folder index, source binding and schema decision each have one
  owner.
- `AC-005` — Explicit operation inputs and the import direction below replace
  session lookups and calls back into steps.
- `AC-006` — Checked values last through one call. Only the current format is
  read.
- `AC-007` — Page evidence shares paint decisions, controls and renders by
  recipe.
- `AC-008` — One resolved answer feeds validation, merge and coverage.
- `AC-009` — A common selection rule and one ordered run serve each entry point.
  Judging and assembly share marker and box rules.
- `AC-010` — Structured jobs and one spending history feed the public views.
- `AC-011` — The failure attached to each retained distinction belongs beside
  its implementation.
- `AC-012` — The comparison includes the whole package, index, open operation
  and repeat work.
- `AC-013` — The offline comparison uses the release for all outputs except the
  approved effects on verdict checks, review and dependent results.
- `AC-014` — All three adapters keep the same requests except where the approved
  rules change retry feedback, review or downstream evidence.
- `AC-015` — Selective reconstruction preserves paid work except where the
  approved rules introduce a strict failure or change a required request.
- `AC-016` — Each producer keeps its own exhaustion evidence. The new strict
  failures follow the existing retry and review rules.
- `AC-017` — Destination checks and proposal provenance govern replacement.
- `AC-018` — Per-PDF permission, isolated folders and conservative visibility
  govern evidence.
- `AC-019` — Character ownership is settled after merging. Only invalid
  attribution can fail a check.
- `AC-020` — Admission, reservation, settlement and reconciliation share one job
  and history.
- `AC-021` — Measurements only supply hints. Semantic decisions stay with the
  models.
- `AC-022` — The user settled marker locations, furniture, misfiled container
  pairs and competing links. The contract below records each choice.
- `AC-023` — Resource limits use the audit's cases and measurement boundaries.
- `AC-024` — Failure boundaries below define required permanent offline
  protection. Tester establishes its effectiveness.
- `AC-025` — Existing package, platform and quality gates remain with
  development and verification.
- `AC-026` — The approved run uses the same accounting, report and reuse path.
  Approval and live evidence belong to later work.
- `AC-027` — The index cutover, verdict checks, retry costs and assembly
  outcomes determine the documentation work.

## Components

Source paths below are under `src/pydelity/` and test paths under
`tests/pydelity/`.

- `api.py` and `cli.py` keep the 52 public names, signatures, settings,
  defaults, prompts for approval, progress, summaries and errors.
  `pipeline/runner.py` owns one operation. Keep the ordered seven steps and
  their existing shared entry points. Select an endpoint for a standalone call.
  Pass the checked source, relevant options, typed prerequisites, saved
  candidates and, where needed, a writer, PDF worker or approved sender
  explicitly. No ambient session, grant, execution or fallback flag. Logging
  context may still route warnings.
- The runner calls step planners. Each returns its selected typed values with
  provenance, necessary local work and outstanding requests or conditional
  estimates. Retain one decision per effective input until consumed or
  superseded. Pass the selected objects directly into the next step. Keep the
  runner's results, forecasts and progress local. A planner needs neither the
  runner nor provider access. Step validators, renderers and local builders own
  content. Keep the two unrelated replays separate. Assembly rebuilds joins.
  Extraction can draw an authorized second image.
- `pipeline/current.py` owns the folder's checked entries, reservations for
  destinations, withdrawal and durable publication. It takes serialized results
  with their direct links and proofs from the owning step. Remove step imports,
  replay dispatch, budget and provider knowledge, the 51-field `_Session`, its
  plan caches and no-session branches. `utils/files.py` handles paths, decoding
  and operating-system writes. It never calls publication.
- `utils/answers.py` owns selection, `utils/check_retries.py` owns failure
  identity and disposition, and `utils/fingerprints.py` owns request data and
  proofs. Each step supplies its typed outcome and evidence in request order.
  Remove file-name dispatch over step JSON in shared answer code. The page
  decoder supplies the coordinate proof. Move its proof type down with the other
  request data so neither providers nor shared selection imports
  `extracting.agents`.
- The sender consumes jobs from the spending guard. Provider adapters know
  transport and decoding. Accounting consumes attempts, receipts, rows and the
  checked run summary supplied by the runner. None reads a step or the open
  folder through a global.
- Use top-level imports down these boundaries. Keep helpers private to the
  owner. Give genuinely shared operations and types narrow module interfaces
  without adding package exports. Remove cross-module private calls, including
  through module attributes. Allow the CLI to import `__version__` because that
  name is part of the public API. Preserve any type spelling that affects a
  provider schema by keeping the definition and its use together. No forwarding
  modules or dynamic imports. Developer chooses local names and placement within
  these boundaries. This design uses existing file and field names. Get user
  approval before introducing any new setting, option, field, hint, review
  issue, file or folder name.

## Interfaces and Contracts

### Saved work

**User and rerun guide.** Decide separately whether bytes may be replaced, an
answer may be reused and a result may be shown. The distinctions prevent
deleting an input, repaying for work after refusal and showing an earlier
reading after a change.

**Design.** Use strict `current.json` with the following existing names. Reject
unknown shapes, duplicate keys, invalid digests, ambiguous paths, impossible
groups and inconsistent membership. A missing index is acceptable for a fresh
destination with no managed work to adopt. Protect unrelated files there.
Neither overwrite nor an apparently valid result authorizes reconstructing a
missing index.

- `pdf_sha256` and `recover_obscured` bind the folder. A name in `owned_files`
  is a confined relative path. Its value is the one written digest for ownership
  alone, or a record containing that `sha256` once and the evidence needed for
  that kind. An ownership-only entry can never supply a result.
- `outputs` is a sorted unique subset of record names selected for inspection.
  Withdrawal removes membership. A step can examine its own hidden complete
  records after checking binding and bytes. Only that step may admit a candidate
  for reuse. No duplicate `candidates` map. Discard unnecessary proofs when
  reuse is forbidden. Keep the issuing PDF for a withdrawn run's accounting, the
  issuing binding and canonical digest for a proposal, and the document's links
  to retained plain versions with those records. These survive for distinct
  purposes, never to publish a hidden result.
- `dependencies` on a record lists direct prerequisite paths for withdrawal. Its
  `fingerprint` binds the issuing source, path, bytes, logical input or image
  recipe and ordered name/value pairs for those prerequisites. Recompute from
  selected inputs using the same canonical ordering on read and write. Keep the
  logical input fingerprint in the payload distinct from this publication proof.
  Use exact parent bytes unless the contract below projects a smaller input.
  This single commitment to earlier inputs avoids storing each parent's hash
  again. Verify the required names and typed links against the step's rule.
  Published `inputs` stay self-describing for consumers outside the folder.
  Ordered `requests` bind historical outcomes independently. Failing a
  publication link can require rebuilding a file while leaving its producer
  usable.
- `pending_writes` maps exact temporary names to `file` and `intended`, the
  proposed record. The old record stays in `owned_files` until commit. A pending
  destination cannot be selected. Accept only a valid temporary name for that
  destination and one intent per destination. This is the only time two possible
  contents need proof. Remove `replacements`, paired old/new hash tuples and
  parallel retained maps.

Preflight the root, child, index, journal, inputs including config, supplied and
editable schema, and known write and cleanup paths before effects. Check new
destinations when known, before dependent spending. Reject escapes, ambiguous
aliases, unsafe symlinks, junctions and hard links, including aliases of
protected inputs and temporary names. Use file identity only to detect a
collision now. Never bind a copy to an inode, location or time. Keep Windows
replacement errors visible.

Read and hash a needed file once per call. Keep the checked value and digest,
release raw bytes after decoding, and update or invalidate that entry on our own
writes and deletions. Hash the exact serialized bytes once. Remove the seven
post-plan rereads, repeated destination comparisons, same-render checks and
branches for unreleased major versions. Continue strict current schema
validation. Translate expected input, parse and filesystem failures at their
boundary. A programmer error must surface instead of triggering a paid refresh.

**Damage.** Missing outputs can be regenerated. Changed bytes never authorize
reuse or cleanup. Follow the guide's repair policy only for recorded replaceable
outputs. Warn and reconstruct local JSON, refresh affected survey, pages or
judgments and refresh unusable managed upload metadata. Stop on changed private
answer files or crops before paying for their replacement. Leave edited report
files alone and suppress an unsafe report. Refuse unrecognized destinations.
Inspection preserves named errors for unreadable or malformed selected content
and missing required figure images and withholds mismatches and dependents,
including survey and pages without facts. Spending remains independently
readable.

**Schema.** `proposing/domain_schema.py` resolves the source once when
applicable, including before spending on a run that would use an invalid edit.
Validate strict JSON and the existing schema rules. Compare canonical content
ignoring spacing and key order. A supplied schema wins, even through an alias,
and is protected from replacement. Preserve restrictions on schemas from
recovered folders. Without a supplied schema, absence or a proven generated copy
allows proposal. Bind the canonical digest to the issuing PDF, mode, path and
written byte digest. A canonically changed file with proven ownership under this
binding is an edit. An unchanged generated proposal from a different PDF
requires a fresh proposal. On resume refuse an ambiguous, foreign or unusable
edit before sending. Never infer ownership from a saved answer. Only overwrite
reaching the schema step without a supplied schema can replace an edit, even if
later work fails. A pause before then protects it. Carry `user`, `edited` or
`proposed` and the canonical digest into planning and notes. Record a local
dependency only for a local source, including an explicitly selected local file.
Inspection checks it against the notes. For an independent schema, verify the
recorded choice and schema in the notes without following an external path.

**Evidence.** `test_api.py` covers copies and damage, `pipeline/test_runner.py`
and `assembling/test_reruns.py` cover reuse, and
`proposing/test_domain_schema.py` and `test_cli.py` cover edits and pauses.
Valid substitutions, cross-binding mistakes and process deaths need lasting
evidence. The earlier interruption scripts are unavailable.

### Visible evidence

**User and page extraction guide.** An ordinary page prompt, spelling guide,
comparison and survey form facts can use only displayed evidence. No measurement
determines meaning, forces a retry or fails the run. This protection does not
sanitize an original PDF sent for survey, outline or schema.

**Design.** On `PdfWorker`, compute display evidence on demand once per source
and page. Share ordinary filtered blocks between survey, furniture lines and
extraction while retaining their different line grouping. Keep compact text and
point geometry for later rotation and grid conversion. Share the per-widget
result, including unknown, between field filtering and facts. Separate aggregate
counts, including eligible independent transparent OCR regions away from
controls, from any text or field hint. Keep `TEXT_IGNORE_ACTUALTEXT` to exclude
substituted strings. Only collect styles when needed for good text. Different
flags can regroup spans, so reuse visibility decisions and omission positions
with a distinct styled extraction. Never mutate a shared block or pass MuPDF
objects off the worker.

Share clip, mask, opacity and callback error handling, including field and
filtered text devices. Preserve the following independent decisions.

- Replay in paint order with glyph identity and fill/stroke grouping. Track
  path, image and text clips, transparency groups, soft masks, tiles, shading
  and optional content. A covered glyph can sit behind contrasting ink. Keep the
  five-point cover test, reject ambiguous overlap and require glyph contrast on
  the displayed page. White on white can pass paint tests alone. Sample at 144
  dpi and retry only unresolved eligible glyphs at 200 within existing limits.
  Replay without omitted glyphs when needed so hidden characters cannot change a
  visible line or ligature.
- Isolate field appearances by widget, subtract their matched glyphs from page
  text and exclude covered, uncertain, password and overlapping fields. The
  stored value can disagree with the drawn appearance. For checkbox and radio
  state, compare both distinct, isolated appearances to the displayed grayscale
  region with the existing resource, size and contrast guards. A covered mark
  can leave a visible border. The separate contents pass excludes annotations
  when checking isolation.
- Graphics need drawing sequence, stroke and exposed area after covers. A glyph
  sample could accept an obscured rule or discard a visible part of a fill. Keep
  these area checks, with the same clipping primitives.
- A failed common text pass withholds page text. A local appearance failure
  loses that field, failed graphics lose graphics, and uncertain controls lose
  the affected states, all states if enumeration fails. Never fall back to
  unfiltered values. Preserve image-only operation.

Share immutable encoded views by source, page, rotation, scale, format and
actual recipe. Compare and send the same upright image, including its uses as
neighbor, break and join evidence. Separate thumbnails, crops, supplements and
marked sheets carry different pixels or permissions. Retain compressed bytes
only through the last possible consumer, discard pixmaps immediately and persist
no new cache. On a new rerun remeasure the required evidence and compare the
actual bytes and hints. Persisted probe facts still use the existing PDF and
measurement fingerprint.

**Evidence.** `utils/test_visibility.py`, `surveying/test_probe.py`, extraction,
API and CLI cases protect basic filtering and separation. Covered controls,
masks, both non-path clips, shading, tiles and hidden layers need permanent
coverage.

### Coverage evidence

**Projection guide and output contract.** A citation can identify a source
without explaining any printed character. Keep evidence until the winning value
and final JSON Pointer are known. Ambiguous matches must leave a gap. The
particular intermediate types are design choices.

**Design.** Give each distinct answer, window, schema choice, places and style
setting one `AnswerWalk`. Keep resolved passages, choices, record boundaries,
identifying places, validated explicit contributions and cited places together.
Share them between checks, selection, merge and uncited reporting. Keep raw
window citations including valid explicit references separate from inferred
support. Infer once for selected values. Still check local required fields, keys
after resolution and the final merged shape because each sees different values.

Validate the answer form's actual `$supports` name. A pointer addresses a direct
nonblank scalar, including escaped keys and canonical array indices, outside
nested records and malformed or verbatim forms. Record claimed pointers before
checking entries so a bad claim cannot silently earn inferred credit. Check
qualifier combinations, visible leaves, zero-based occurrences, checked state
and picture links. Keep shape and place failures distinct. Explicit attribution
is checkable. Missing coverage alone never enters retry logic.

Compute component ranges, word spans and numeric marks once per distinct leaf or
value and interpretation, restricting fragment matches to their source span.
Share offsets and numeric boundaries between numbers and strings. Keep the
amount-specific separator and dash rules. Carry only evidence whose ownership
can still change alongside fixed `CoverageSupport`.

- Copy, quote, explicit value and inferred record keep their published basis.
  Require ordered unique sources and exact printed prefixes. A row quote can
  account for its cells. A row citation alone cannot. Retain readings crossing
  cells beside their cells.
- Word positions and multiplicity keep `100` from covering `10` in `10 100`. Use
  whole case-sensitive matches. Credit only positions common to ambiguous
  quotations unless an occurrence is identified. Preserve consumed positions in
  the value so two matches cannot spend one occurrence twice.
- Numeric claims need exact magnitude, sign, exponent, grouping and separator
  evidence. `125` cannot cover `1.25`. For `2.500`, `2500` leaves the dot and
  `2.5` leaves everything. Keep unmatched currency, minus, scale and unit marks
  visible. No locale guessing.
- Track marks separately so a boolean cannot cover words or several possible
  ticks. Unchecked is evidence too. Keep field prompt, value, options and state
  distinct. Require independent picture and containing-cell link evidence.
- Partial spans across boundaries must recombine with all their parts after
  selection. Preserve combining sequences and original offsets through
  normalization so a box cannot lose its stroke. Fixed ranges need no
  speculative matching.
- Merge in reading order using compatible `x-key` fields, otherwise identifying
  places, excluding shared furniture. Never coalesce items from one answer.
  Preserve one-to-one list matches, verbatim origins, null handling and
  equal-value support. Keep the earlier winner on conflict. Retain losing
  citations for the conflict and review only. Settle surviving spans at final
  pointers, then derive the five existing gap reasons, exclusions, review and
  report from the same result.

**Evidence.** `projecting/test_projection.py` protects the published examples
and merging. Explicit attributions, mark positions, split words and numeric
fragments need stronger permanent evidence. Historical random comparisons cannot
protect future changes.

### Answers, planning and inspection

**User, rerun and verifier guides.** Reuse the original submission and its
review independently. The same visible output can have different evidence,
attempts or inputs. The step supplies the same typed checks, proposal and
ordered parts for a new or saved outcome. Use one shared rule.

1. Match source, target, actual prepared producer request and recorded outcome.
   Bind the prompt digest, ordered non-reconstructible evidence, attempts, typed
   answer and terminal retry evidence together. Each step supplies the
   comparison inputs, such as survey range and prefix, chain bounds, page
   rotation and neighbors, or projection form and retry history. Keep decoder,
   transport, measurement and source proof where the normalized answer cannot
   establish raw coordinates, duplicate keys, exact numbers, cut bytes or
   streaming behavior. Bind the producer to what its request showed. For
   example, a new page file hash cannot invalidate a judgment of unchanged
   evidence. Keep the review's proposal digest separate from the producer proof
   so a changed review does not invalidate the producer. Reject missing, extra,
   reordered or misbound proof for the affected invocation. Keep no response
   archive.
2. Recheck the original under today's rules. Live strict failures and new
   non-strict failures use the existing retry allowance. Repeated non-strict
   decisions stand. Save strict occurrences only from the producer's actual
   final allowed attempt, before local normalization. Compare a multiset of
   check, condition, page and stable failure details. Any current occurrence
   without a matching saved one is new. Rechecking a file never earns
   exhaustion.
3. Match a review to its own prepared request including the exact proposal and
   evidence shown. Use a whole correction only when every current check passes,
   even if the original now fails. A matching rejected or unsuccessful
   correction leaves an eligible original, diagnostics and review intact.
   Without a usable correction a new strict occurrence requires a fresh
   producer. Otherwise ask only for a required missing or changed review. First
   enabling review on an unreviewed survey or page repeats both calls. Disabling
   review preserves matching reviewed work. The two break judgments are
   independent producers. Neither sees the other.
4. Build the result once from the selected outcome. Return proof with the typed
   outcome instead of matching completions through a session map. Share agent
   configuration, result construction and retry sequencing. Keep step-specific
   output schemas, check order and message formats. Feedback reflects the
   failures actually found.

**Evidence.** `utils/test_check_retries.py`, `extracting/test_extraction.py`,
`verifying/test_verification.py`, assembly reruns, translation and projection
cases cover live selection and reuse. New and exhausted saved failures, changed
reviews and mismatched proof need permanent protection.

### Page-break verdicts

**Approved under `AC-022`.** For one `BreakVerdict` and its two `PageFile`
values, `verifying/validators.py` resolves each marker location and box ID once.
It identifies tables, their roles, containers and the partners named on each
page. Retain the original fields, positions and occurrences for diagnostics.
Share these facts through a narrow module interface with `assembling/chains.py`.
Remove its duplicate marker and box checks. Keep the facts local to the
operation. The verdict rules need no new prompt, answer schema, saved record or
review name.

1. **Continuation marker.** The item must exist on the later page. Either both
   `row` and `cell` are null or together they identify a real cell in that
   item's table. Either coordinate alone is a strict `ids` failure. In 0.11.0 a
   row alone could pass by matching across the row. Remove that search. Compare
   printed text only at a valid location, keeping `markers` non-strict. If the
   location remains invalid on a usable piece, skip only the marker record. Keep
   the piece and its text as printed.
2. **Page furniture.** In `mismatched_boxes`, a table with role `artifact`
   paired with a container on either side now causes a strict `furniture`
   failure on the table's page. Assembly still skips the link, even with
   `keep_page_furniture` on. That setting controls placement only. A valid table
   and container remain eligible for the chain model. Their difference in form
   alone costs no retry.
3. **Misfiled containers.** Two containers in `mismatched_boxes` still trigger a
   strict `ids` failure. If unambiguous after retries, apply the pair as if
   listed in `containers`. Merge the boxes, leave their text separate and retain
   the failure. Two tables, unknown IDs and other wrong kinds remain unusable as
   box links.
4. **Competing links.** Within one break, examine `containers` and
   `mismatched_boxes` together, including pairs in the same field. Keep the
   strict `duplicates` checks on the original occurrences. For application, an
   identical pair repeated within or across fields is one link. Before any merge
   or chain construction, mark every endpoint with more than one distinct
   partner on the opposite page. Skip every link touching a marked endpoint,
   even a correctly filed one. Apply each remaining usable pair once. Given A–X,
   A–Y, B–Y and C–Z, only C–Z survives in any order. A link from X across the
   next break is independent.

**Judging and review.** Check both independent judgments, the assembly arbiter's
decision and any correction to it separately, on fresh work and on reuse. Use
each step's existing retry allowance. Accept a correction only if the whole
answer passes. Keep the existing `verdicts_differ` comparison. A difference in
markers or boxes alone never sends a break to the arbiter. Keep the second
judgment's failures in its record, the first judgment's outstanding failures on
the review list and the existing `box_forms_differ` listings from both. A
listing alone never triggers a retry.

**Application.** Use the first judgment unless the existing arbitration path
selects a decision. Never pool links across answers. Box links still apply
independently of `continues`. Keep failures of the selected decision in assembly
review. For each skipped marker or link, issue `verdict_not_applied` with the
original field position, IDs, pages and source verdict. An applied pair retains
any filing or duplicate failure without a skip issue. Derive `BreakLinks`
without rewriting the model's answer. Preserve independent pieces, caption links
and repeats. Keep chain, cross-window and document-wide atom checks and repeats
needed by linked cells or captions.

**Evidence.** `verifying/test_validators.py` covers box forms and duplicate IDs.
`assembling/test_chains.py` covers markers, continuing containers and boxes in
two forms. The same verdict needs permanent evidence from checking through
application, including exhausted retries and reuse.

### Requests and spending

**User and costs guide.** Keep the approved scope, current forecast, in-flight
reservations and observed spend distinct. An estimate cannot prove a response or
authorize arbitrary growth.

**Design.** One immutable job identifies step, agent and typed target. Use the
actual page or earlier break index, inclusive range, chain unit and window
bounds, batch number, total and text identity, or projection window ID as
applicable. Bind common run, source, model and selection once at approval.
Enrich that job with size, price, invocation and actual request proof as they
become known. Derive existing display labels and ledger targets at the edge.
Never parse them. Use enumerated reasons for **all** growth, including
decisions, revisions after corrections, splits and transport changes. Render the
existing sentences from those reasons.

- The private plan holds the priced work. Keep the approved bounds immutable and
  only the remaining work mutable. Generate public step and total summaries from
  it, with independent copies only at mutable public boundaries. Preserve
  upstream prices, Decimal arithmetic and rounding, context and cache
  assumptions, token estimates, typical cost apart from retry-inclusive request
  count, conditional reasons, unpriced work and revised estimates. No displayed
  dollar maximum. Forecast unknown inputs with the existing step-specific
  proxies. Keep the user's assembly estimate range of half to one and a half
  times measured cost. A forecast with no target cannot be sent.
- Bind approval to the disclosed plan. Revisions may replace pending work only
  within its models, targets, reviews, fixed bounds and disclosed reasons. Keep
  counts already used and completed invocations. Split ranges or overlapping
  chain windows only from a started eligible parent. Replace just its affected
  work and reviews. Preserve siblings and later costs on nested splits,
  repricing and fallback. Authorize missing-upload retries and PDF-to-text
  fallback only for the corresponding job. Refuse out-of-plan sends.
- Prepare offline without credentials. Compare the actual adapter preparation
  once per send against the approved invocation, including provider and model,
  instructions, ordered messages and attachments, output mode and schema,
  effective generation settings, streaming, retry sequence and feedback. Hash
  each immutable part once. Verify provenance of images and PDF ranges,
  including actual cut and upload identity. Reuse compatible uploads with at
  least an hour left. Preserve provider-specific native or prompted delivery.
  Keep a final cancellation, attempt and grant check after waits, including
  before upload. Remove repeated signature building and comparison of stable
  settings.
- One guard serializes decisions and journal updates per operation. Release the
  lock while awaiting the provider. No worker holds the folder writer while
  awaiting a spending decision. Before spending, check prior spending plus the
  likely plan. Before each send replace that job's forecast with its full
  reservation, including history and output limit, and add confirmed spending,
  other holds and remaining likely work. Unknown prices, unresolved attempts and
  incomplete history count as possible overruns. Preserve CLI consent,
  noninteractive refusal, `--yes`, Python errors and explicit override. An
  overrun grant covers only this plan and can cover initial consent. Refusal
  stops dispatch and cancels in-flight work. Keep holds through settlement.
- Persist an open attempt in `cost_state.json` before sending. Append and sync
  one `cost.jsonl` row per response, including failed validations and usage from
  an opened stream on exit. Then persist the receipt with exact row hash and
  amount. A definite rejection closes without charge. Timeout or cancellation
  without a response leaves an unresolved attempt. Wait for settlement writes on
  cancellation. Never resend to repair accounting.
- Reconcile once on open by attempt ID, checking order, uniqueness, run, step,
  exact bytes and amounts. A row settles a matching open attempt. An open
  attempt without a complete row stays unresolved. Preserve torn final fragment
  proof durably before any tail repair. Missing rows retain receipt amounts
  separately. Orphan rows count once with a gap. A checked `run.json` supplies
  lower bounds when both records fall short, even after withdrawal. Clear only
  losses explained by matching restored evidence, including exact fragment
  prefixes and the same run and step. Later charges cannot erase a folder
  shortfall. Interior damage or a changed receipted row stops with `OutputError`
  as in the rerun guide. Leave the conflicting sentence in the costs guide
  outside this change.
- Fold reconciled responses once into folder, run, step and item totals. Update
  that same history as rows arrive. Derive progress, estimates, inspection,
  `run.json` and report from it. Keep missing, unresolved and unpriced amounts
  distinct from confirmed spend. Remove the separate charge list, global ledger
  lock and unused `Ledger.spent_usd` and `Ledger.unpriced_requests`.

**Evidence.** `costs/test_budget.py`, `providers/test_ledger_model.py`,
context-window and CLI cases cover dispatch and limits. Missing, torn, restored
and changed records, unresolved counts, nested revisions and cancellation
require lasting evidence.

## Data and Control Flow

### Open and choose work

1. Resolve settings once. Apply a direct recovery choice before validating that
   config grant, including an explicit veto. Otherwise accept only off or the
   matching PDF digest. Read one immutable PDF snapshot, compute its SHA-256 and
   use fresh handles on the worker for operations such as range cuts. Keep
   existing notices without logging content. Spending, verification, overwrite,
   a saved flag and a directory name grant no recovery permission.
2. Keep measurement and standalone survey neutral. Select the ordinary root or
   `recovered/<sha256>/`. The root owns uploads and spending across modes and
   PDF changes. Only matching neutral facts and survey can serve both
   selections. Prefer the selected snapshot, copy checked neutral prerequisites
   from the root when needed and populate missing root files only where safe
   with matching facts. Do not replace ordinary work with recovered work. Keep
   schema, answers, figures and reports separate. Check permission at drawing
   and at dispatch. Only an authorized target can have a supplement after its
   ordinary view, never a neighbor. Record absence and failure distinctly. An
   estimate can use the saved status. A real rerun must check it again. Keep the
   verifier's view order, labels and legend. Make marked copies of the clean
   target from the submitted reading.
3. Preflight and resolve interrupted writes under their issuing binding before
   any switch. For an unselected root handle only shared work. Warn on a
   different PDF. Drop old eligibility and membership, retaining only safe
   ownership, proposal origin and spending proof. Reconcile spending before
   replacing evidence. Keep checked binding and ledger independent of step
   success.
4. Follow the selected endpoint, page selection, pause rules, language,
   `document_only` and `schema_only`. Forecast only reachable steps. Use one
   runner function for the repeated work of revising estimates, getting
   approval, opening the sender and recording step progress. Keep selection,
   local reconstruction, withdrawal and publication in explicit step order. Each
   step supplies the work after it knows its inputs. A completely local step
   needs no sender. Revisit only decisions whose inputs changed. Preserve
   independent page and break concurrency. A new survey suspends unchecked
   pages. Selecting fewer pages leaves the others' files intact. Count selected
   pages for extraction progress and all confirmed pages for the report. On
   overwrite only newly extracted pages count. Keep standalone results limited
   to the confirmed selection. Breaks and assembly require all pages. A single
   page needs no judgment. Preserve the existing pause points after new work and
   the non-pausing standalone paths.
5. Estimate uses the same decisions without publishing, repairing, requesting
   credentials, sending or rendering a supplement. Show the existing conditional
   recovery qualification. Synchronous `load` takes only recorded selections,
   matching digest required even from a recovered child. Use saved inputs and
   proven historical evidence instead of opening the source PDF. Apply step
   checks and deterministic reconstruction once, in order, with no writes,
   pending promotion or new requests. Withhold anything that needs a request or
   no longer describes the selected files. Remove the duplicate `_load_*`
   relationship pass.

### What invalidates a result

Use the input lists in `guides/reruns.md`. Include effective instructions,
model, generation and check settings, versions and exact ordered evidence in
request comparisons. Pure scheduling, delivery timeouts and spending changes
cause no refresh.

- Facts depend on PDF content and probe recipe. Survey uses the measured facts
  digest excluding incidental file naming. A page binds the survey through its
  relevant context, including rotation, direction, labels, languages and
  repeated lines. It also consumes measured facts, hints, neighbor views and
  target images. Check crops against its geometry and recipe. Recover missing
  crops locally before publishing the page. A change outside a page's context
  can leave its evidence intact.
- A break depends on the exact bytes of both page files for publication and on
  their displayed items, containers, images and continuation context for a
  judgment. Recheck each matching answer before reuse. Distinguish a missing
  marker coordinate from an invalid position, and a furniture box link from a
  piece ending in furniture, even on the same item. Keep existing failure
  identities for unchanged cases. Only a matching terminal occurrence can cover
  each strict failure. A new one requires a fresh request for that producer
  under the existing budget and retry limits unless a matching, fully valid
  correction covers the answer. Each independent judgment can be reused when the
  other needs replacing.
- Match an arbiter request against the actual judgments and evidence shown. Once
  the effective verdict is known, rebuild links and issues locally before
  grouping containers and planning chains. Reuse a chain answer only against its
  actual evidence, including preceding windows. A grouping change alone cannot
  reopen a judgment. Rebuild the document from all exact page and verdict links,
  selected assembly answers, survey profile and bookmarks. Ask for outline or
  wording again only where their requests change.
- Reuse plain and translated variants by proven text, style, language and
  request. Retain matching existing variants when disabled. Use a withdrawn
  document only as a source of proven variants. A translation-only change can
  refresh the document link on notes and domain strings locally. Schema uses the
  printed evidence pack, PDF and selected schema. Projection uses the actual
  window, headings, furniture, answer form and settings. Only changed windows
  cost money.
- Publish domain and coverage together. Domain records document, notes, answer
  links and coverage bytes in its commitment. Coverage identifies the domain by
  its existing logical fingerprint. This avoids duplicating all links or hashing
  a cycle. Check both directions. A run summary binds its reported selection,
  the manifest binds its images and HTML binds the summary and manifest.

### Publish and resume

Withdraw affected names and their transitive dependents together before changed
results could be shown, including before a refusal or pause. Retain eligible
answers privately. Remove the proven old HTML before changing its inputs,
including standalone work. Protect the assets of an unrecognized report. On
overwrite retire only applicable proven work as each step is reached, including
its private answers before its first request. Preserve unrelated files, other
modes, uploads, spending and unreached edits.

Serialize folder commits within the operation. Accept completed independent
answers as they arrive. Save a reviewed survey or page after review, other
producers before review. Save a ranged survey or windowed chain only on
completion. Finish crops before page publication and clean up only obsolete
owned crops. Commit a document at the end of assembly or translation. Publish
proposal and notes only with the schema answer, and the domain pair only with
all window answers.

1. Serialize and hash the new content. Stage each file exclusively beside its
   destination, flush and sync. Atomically save the compact index with intended
   writes, old records hidden and affected dependents withdrawn. Use the
   existing atomic file primitive for the index itself, without recursive
   indexing. Serialize one replacement group at a time per folder. Publication
   consumes the specific entries selected by the step. If our own writes
   supersede an entry, invalidate that selection.
2. Replace destinations atomically. Commit the resulting records, clear pending
   entries and publish all still-proven selections in one atomic index
   replacement. Sync directory changes where supported. Normally this needs two
   index saves for a replacement group. Batch earlier withdrawals and
   membership-only changes separately where visibility requires it. Skip
   unchanged writes. Identical bytes with different proven inputs still need the
   new record. Keep any producer awaiting required review hidden.
3. On interruption, a surviving temporary file cannot prove installation. Remove
   only a recorded matching remnant, after resolving its status durably. A
   missing temporary file and matching destination can prove the intended side
   under the original binding. Check the previous side independently. For equal
   bytes the runner asks the owning step to prefer complete proof over partial
   proof, then the installed side on a tie. Keep each document with its own
   variant links. If neither side matches, never adopt the file. Preserve a
   proven producer even when its review or old dependency links no longer match.
   Never guess about untracked temporary files.
4. For domain and coverage choose a complete intended pair or a complete
   previous pair. After only one of two required renames, retain ownership of
   each proven file and withhold both results. Rebuild from the saved window
   answers. A second interruption during recovery must leave either the same
   pending evidence or the resolved index.
5. Await outstanding writes on cancellation. If a commit is uncertain, stop
   writes to that folder until reopen. A status update cannot overwrite recovery
   evidence. Full runs finalize the existing status, costs and warnings even on
   ordinary failures. Publish report assets and manifest before HTML and retract
   an interrupted installation. Standalone steps write neither summary nor
   report.

## Technical Acceptance Criteria

- `AC-001`, `AC-002`, `AC-003` — Every retained mechanism has a source, a
  distinct failure and an evidence boundary. Costs of possible concessions stay
  separate from the unconditional design.
- `AC-004`, `AC-005`, `AC-006` — One binding, checked entry per path, step
  decision per effective input and selection per folder. No runtime import
  cycles, function-local imports, cross-module private implementation calls or
  implicit operation state. No guards solely for concurrent edits or old
  formats.
- `AC-007`, `AC-018` — Equal measurement and rendering needs share results for
  one call. No hidden content reaches ordinary hints. No supplement, selection
  or inspection escapes the authorized binding.
- `AC-008`, `AC-019` — One resolution per distinct answer supplies checks and
  attribution. Every distinction in context section 3 preserves its
  counterexample through conflicts, final support, gaps and review. Coverage
  never changes request count.
- `AC-009`, `AC-015`, `AC-016` — Inspection, preview and execution agree for the
  same available evidence. Preserve every answer that the rerun guide permits
  after refusal, interruption or review changes. The only exceptions to 0.11.0
  reuse are new strict failures under the approved rules and requests whose
  inputs those rules change. Apply the same correction and exhaustion rules
  throughout. A local recheck cannot spend or grant exhaustion. An unchanged
  rerun of completed work sends zero, including after exhaustion.
- `AC-010`, `AC-020` — Each send has one authorized target, live reservation and
  durable attempt. Every response has one charge or unpriced entry. Incomplete
  history remains visible and affects limits. Growth and retries cannot discard
  pending exposure. All cost views agree.
- `AC-011`, `AC-021` — Explain surviving exceptions where enforced, naming the
  wrong result. Keep semantic choices with models. No document type, language,
  writing direction or provider determines a core rule.
- `AC-009`, `AC-022` — The same pages and verdict give the same marker and box
  decisions in fresh checks, saved checks and assembly. A malformed marker
  leaves its usable piece intact. No furniture link applies. A misfiled
  container pair can join only the boxes. Neither field nor input order can
  choose a winner among competing links. Each skipped value is traceable to its
  source. Printed content stays verbatim unless a valid repeat accounts for it.
- `AC-012` — Compare like operations under the audit's counting rules across the
  entire package. Baselines include 57,831 code lines, 102,391 total, the
  53-module cycle, 341 shared private names, 12 local imports, 51 session fields
  and the planning and traversal counts in context. Count replacement state and
  indirect calls too. Require net reductions in code, persisted and live state,
  coupling and repeat work. Explain each area without improvement.
- `AC-023` — Keep first run, unchanged rerun and load within measurement noise
  or faster. Compare identical blank `document_only` runs at 5, 20 and 40 pages,
  including index rewrites (60, 180, 340) and bytes (0.8, 8.9, 32.8 MB), all
  writes including accounting, and fixture page passes. The 20-page time
  references are 15.3, 1.75 and 0.32 seconds respectively. Use paired release
  measurements to distinguish machine variation. Bytes and measurements cannot
  increase.
- `AC-013`, `AC-014` — Compare public behavior, page through report, and actual
  request content and order within each invocation on Anthropic, Google and
  OpenAI against 0.11.0 with the same approved fixtures, inputs and stand-in
  answers. Trace each substantive difference to a specific approved marker or
  box rule. Allow only its check and review outcomes, retries, changed grouping
  and results or requests that depend on those changes. Unaffected work must
  match, including initial prompts, schemas, evidence and hints for the same
  inputs. Distinguish incidental run identifiers, times and paths from content
  and linkage. Preserve probe and prompt versions at 1 and output versions at
  `"1.0"`.
- `AC-017` — No action, including cleanup, repair or overwrite, changes a
  protected input or unowned file. Only the specified schema transition can
  replace an edit.
- `AC-024` — Every changed guarantee has permanent offline evidence sensitive to
  its deliberate violation, including the gaps identified above. Cover item and
  cell markers, each single coordinate, furniture on either page with either
  placement setting, valid and misfiled pairs, repeated and competing links
  within and across fields, and independent links on the same and adjacent
  breaks. Include correction, exhaustion, selective refresh and unchanged reuse.
  Only made-up or approved fixture PDFs with stand-ins may exercise recovery
  without separate permission. Leave user PDFs and saved runs untouched.
- `AC-025` — Preserve Python 3.13 and 3.14 suite, doctest, lint, typing,
  docstring, docs and package build gates and Windows installation and use.
- `AC-026` — Only after user approval of documents and spend, one Claude Opus
  5.5 check must leave comparable pages and readings, matching ledger, summary
  and report costs, and an unchanged rerun with no sends. No other live calls.
- `AC-027` — Affected README, guide and reference text agrees on verdict checks,
  possible extra requests, what assembly applies or lists for review, and the
  fresh-folder requirement.

## Build Plan

1. Establish shared job, request proof, typed outcome and retry contracts
   together with their producers and consumers. MODIFY `utils/fingerprints.py`,
   MODIFY `utils/answers.py`, MODIFY `utils/check_retries.py`, MODIFY
   `costs/schemas.py` and MODIFY `providers/ledger_model.py`. Break the decoder
   dependency first. Keep the existing on-disk representation until the single
   cutover.
2. Use those contracts for step selection, estimates and local reconstruction.
   MODIFY `surveying/`, MODIFY `extracting/`, MODIFY `verifying/`, MODIFY
   `assembling/`, MODIFY `translating/`, MODIFY `proposing/` and MODIFY
   `projecting/` at those boundaries. Change verdict checks, saved selection,
   arbitration and application together so they cannot disagree during the
   cutover. Remove the duplicate marker and box rules in the same change.
   Independently, MODIFY `utils/visibility.py` with its consumers and share
   projection resolution between validation and merge.
3. Replace grant, dispatch and history handling together. MODIFY
   `costs/budget.py`, MODIFY `costs/accounting.py`, MODIFY `costs/ledger.py` and
   MODIFY `providers/`. Pass the guard and journal from the runner. This needs
   the job contract and can proceed independently of evidence work.
4. The critical integration depends on the step decisions and explicit
   accounting inputs. Cut over all readers, writers, cleanup, inspection and
   reporting together. MODIFY `pipeline/current.py`, MODIFY
   `pipeline/runner.py`, MODIFY `utils/files.py`, MODIFY `utils/pdf.py`, MODIFY
   `api.py`, MODIFY `report/` and update affected step callers. Retire session
   access, reverse imports, old index shape and duplicate planning in the same
   change. No dual reader or temporary adapter survives.
5. Carry permanent offline protection with each change. Compare the integrated
   package and resources with the release, remove remaining duplication and
   align affected documentation before the final gates. Later verification owns
   the approved live evidence.

## Risks and Follow-up

- **What stops working.** The new `current.json` replaces the 0.11.0 layout
  outright. Old folders cannot be loaded, estimated against or resumed by the
  new reader, even with overwrite. Private session helpers and their imports
  disappear. No aliases, migrations, version switches or legacy defaults. Keep
  each folder with its writing version. Use a fresh output folder for the new
  version. This can repeat paid work and starts a separate spending history.
  Roll back with 0.11.0 and its original folder, never by mixing files.
- **Verdict changes.** A marker with only a row or a furniture table paired with
  a container can now cause extra paid requests, including when a saved answer
  first fails the new check. Retry limits, reservations and `max_cost` still
  apply. Boxes that competing links previously joined may stay separate. This
  can change chain requests, the document and downstream evidence. The four
  decisions grant no permission to spend.
- A kill before a durable answer, during an unfinished survey range series or
  chain, or during a billable request can still cost money. No local witness
  detects a complete rollback of every spending file together. Exclusive use and
  stable inputs remain required.
- Sharing compressed images can raise peak memory on long documents. Track
  retained bytes with page passes and release by last use. Aggregate index and
  checkpoint writes can still grow quadratically. No new store or scaling
  target.

## Alternatives

- **Publication.** Leaving the index alone retains competing copies and up to
  three saves per replacement. A directory scan or embedded inputs alone cannot
  prove ownership or the side of a rename. A database still has to coordinate
  public file renames. One index with pending intent removes the parallel maps
  and an extra save. Its risk is premature publication, addressed by selecting
  only complete proven sides.
- **Schema and protection.** Leaving proposal checks in both the writer and
  schema step risks two choices on a pause or a PDF switch. A byte comparison
  alone mistakes formatting for an edit. One canonical decision plus
  written-byte and issuer proof removes separate stale, link and rebind
  decisions. Preflight replaces repeated alias checks only because paths stay
  stable. Late destinations still need checking.
- **Planning.** Keeping session lookups hides which inputs drive reuse. A
  generic dependency runner would move the step rules into registrations.
  Explicit ordered decisions remove callbacks, replays on read and repeated step
  wrappers. To avoid reusing stale work after correction, retain a plan only for
  its selected prerequisite values, effective settings and evidence, including
  the outcome of any review.
- **Answers.** Leaving each review matcher and correction rule with its caller
  risks different live and saved choices. A single hash of the selected answer
  loses the original when a correction fails. One selector removes the repeated
  match, recheck and copy sequences while keeping separate invocation records. A
  generic callback for every step variation would obscure the independent second
  judgment.
- **Verdicts.** Separate checks let a row pass judging only to lose its marker
  in assembly. Rejecting a whole verdict loses valid pieces. Applying every link
  can merge unrelated boxes, and taking the first lets list order decide
  meaning. One shared interpretation removes the duplicate lookups and row
  search while keeping retries and partial application independent.
- **Evidence.** Separate measurements repeat costly work. One flattened text or
  raster pass loses attribution under covers. A persistent image cache adds
  storage and invalidation. Share within the call and retain different pixel and
  paint tests. Distinct recipes and immutable results prevent accidental
  cross-use.
- **Projection.** Rewalking preserves isolation but lets checks and merge
  resolve a place differently. Early conversion to ranges loses multiplicity and
  credits losers. One shared resolution removes repeated walks and parsing.
  Deferred settlement costs memory only for evidence still relevant to merging.
- **Spending.** Keeping separate jobs and display strings lets wording change
  approval. Trusting only the plan misses adapter drift. A single ledger loses
  open attempts and missing rows. Typed identity, one independent send
  comparison and one reconciliation remove repeated signatures and totals while
  retaining the independent witnesses. Incorrect attribution on splits or
  restoration is the main risk, bounded by parent and attempt identities.
