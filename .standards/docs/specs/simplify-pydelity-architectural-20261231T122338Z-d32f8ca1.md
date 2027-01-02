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
`graveyard/decisions_and_backlog.md`, the current scope and the approved verdict
and `load` decisions in the active request. **Guide** refers to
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
[Page-break verdicts](#page-break-verdicts) and their specified effects. The
user also approved one change to `load` under `AC-013`. Report a malformed
projection file by name so callers can tell corruption from missing or stale
work. Keep all other guarantees. None of the eight trade-offs below is approved.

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
- `AC-013` — Compare public behavior and outputs with the release offline. Allow
  only the approved verdict effects and the `OutputError` for malformed
  projection files described under Damage.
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
- `AC-024` — Permanent offline evidence covers the failure boundaries below,
  including the distinction between malformed and missing or stale projection
  files. Tester establishes its effectiveness.
- `AC-025` — Existing package, platform and quality gates remain with
  development and verification.
- `AC-026` — The approved run uses the same accounting, report and reuse path.
  Approval and live evidence belong to later work.
- `AC-027` — Cover the index cutover, verdict checks, retry costs and assembly
  outcomes. Align the Python reference with the inspection rules under Damage.

## Components

Source paths below are under `src/pydelity/` and test paths under
`tests/pydelity/`.

- `api.py` and `cli.py` keep the 52 public names, signatures, settings,
  defaults, prompts for approval, progress, summaries and errors except when
  `load` finds a malformed `domain.json` or `domain_coverage.json`.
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
- `pipeline/current.py` owns checked entries, destination reservations,
  withdrawal and durable publication. Steps supply paths, serialized results,
  direct links and proofs. Save and retire private answers through the same
  writer. Remove step imports, replay dispatch, budget and provider knowledge,
  the 51-field `_Session`, its plan caches and no-session branches.
- `utils/files.py` handles paths, including `answer_file_name`, decoding and
  operating-system writes. It never calls publication.
- `utils/answers.py` selects answers in memory. Remove both imports between it
  and `pipeline/current.py`. `utils/check_retries.py` owns failure identity and
  disposition. `utils/fingerprints.py` owns request data, shared proof types and
  outcome hashing. Steps supply typed outcomes and evidence in request order,
  including measurement and page coordinate proofs. Neither selection nor the
  sender imports a step, dispatches on a file name or consults the folder.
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

Locate a private answer by step folder, kind and the first 16 hex digits of the
payload's logical `fingerprint`. Using the index's publication proof here would
give a different name. Match full fingerprints for reuse at the level of each
invocation. Use recorded paths and verified ownership for cleanup.

Preflight the root, child, index, journal, inputs including config and schemas,
and known write and cleanup paths before any changes or spending. Check new
destinations when known, before dependent spending. If an outline or schema
producer falls back to text, its step checks the alternate answer path before
sending. A review keeps its producer's path even when only the review falls
back. Reject escapes, unsafe links, junctions, hard links and aliases between
destinations, temporary names and protected inputs. A supplied alias of the
local proposal makes it an input only. Use file identity to detect collisions
now. Never bind a copy to an inode, location or time. Keep Windows replacement
errors visible.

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

In 0.11.0, `load` silently omits both projection outputs when either is
malformed. The user approved a named error in this case as an exception to
`AC-013` for read-only inspection alone.

- Once the document and schema notes are current, inspect only the pair selected
  in `current.json`. Ignore withdrawn, pending and untracked files. If
  `current_projection` cannot return the pair, the runner applies its existing
  readability check to each present file using the bytes already read.
- Raise `OutputError` naming `domain.json` or `domain_coverage.json` without
  quoting the file's contents if it fails UTF-8 decoding, JSON parsing or
  validation against `DomainFile` or `DomainCoverageFile`, respectively. This
  error takes precedence even if the other file is missing or stale. A
  `domain_invalid` review issue concerns the extracted value and does not make
  the file malformed.
- Otherwise, if either file is missing or well-formed but stale, return `None`
  for both `domain` and `domain_coverage`. This includes a mismatch in bytes,
  inputs, links or reconstructed results. Keep the current document and notes.
  Never expose half a pair.

Keep all other inspection rules. Omit a page with a missing or changed figure
image and keep other current pages and the verdicts between them. Withhold the
survey and pages without facts, the document without all its pages and verdicts,
and notes that depend on a malformed or mismatched local `schema_proposed.json`.
Withhold dependent results and any run record listing unavailable notes or
domain data. These omissions leave accounting available.

Keep named `OutputError` for malformed selected run, facts, survey, page,
verdict, document and schema notes files. Preserve existing folder, binding,
path, read and accounting errors. Inspection never repairs files. Estimates,
reuse and repair are unchanged. A later run can still recut a missing image or
rebuild the pair from valid saved work without another request.

**Schema.** `proposing/domain_schema.py` resolves the source once, before
spending on a run that needs it. A supplied schema wins even through an alias.
Accept a schema from a recovered folder only within the authorized child. On
resume without a supplied schema, identify generated content before applying the
input checks. A generated answer can have outstanding failures. Require strict
JSON and the existing schema checks for supplied schemas and edits.

- Bind the generated canonical digest to the issuing PDF, mode, path and exact
  written digest. Ignore spacing and key order. A missing file or an unchanged
  generated copy allows proposal. A different PDF needs a fresh proposal. A
  change to this binding's proven canonical content is an edit. On resume refuse
  ambiguous, foreign or unusable edits before sending. Never infer ownership
  from a saved answer.
- Bind the notes to `user`, `edited` or `proposed`, the canonical digest and
  whether the source is local. A local dependency checks the selected input
  against the notes even without an entry in `outputs`. It confers no ownership
  and never changes the recorded write digest. For an independent schema inspect
  the saved choice and content without following an external path.
- On overwrite, only at schema entry, remove an intact generated proposal unless
  supplied as input. Keep an edit through a pause or failed request. Only a new
  proposal installed on overwrite without a supplied schema replaces the edit. A
  later failure does not restore it.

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

**Design.** In one `PdfWorker` call, look up a measurement or image and compute
and retain it only if absent. Otherwise adjacent requests can both miss the same
page. Share immutable results only across steps of this operation. Keep native
objects on the worker and close each handle there after queued work, even on
cancellation. Independent workers can overlap. Suppress MuPDF messages until the
last overlapping call exits, then restore the prior display settings. These
messages can print document data outside the logger.

Compute display evidence on demand once per source and page. Share ordinary
filtered blocks across survey, furniture lines and extraction, preserving each
grouping. Keep compact text and point geometry for rotation and grid conversion.
Share each widget result, including unknown, between filtering and facts. Keep
aggregate counts separate from text and field hints. Counts can include eligible
independent transparent OCR regions away from controls. Keep
`TEXT_IGNORE_ACTUALTEXT` to exclude substituted strings. Collect styles only
when needed for good text. Different flags can regroup spans, so reuse
visibility decisions and omission positions with a distinct styled extraction.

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
- Distinguish a failed common text pass from a successful, empty result. Failure
  withholds both text and aggregate text counts. Never recover them from the raw
  layer. With uncertain control geometry count only filtered lines. Limit a
  field failure to that field only when its extent is known. Withhold uncertain
  control states, all states if enumeration fails. A failed graphics pass
  withholds only graphics. Keep unchecked distinct from unknown. Preserve
  image-only operation.

Compare and send the same encoded upright view when source, page, rotation,
scale, format and recipe match, including neighbor, break and join uses. Keep
thumbnails separate. Match crops by geometry and marked verifier sheets by the
submitted reading as well as the clean image. Even a retained supplement
requires permission for that target. Discard pixmaps immediately and compressed
bytes after their last possible use. Persist no new cache. On rerun remeasure
required evidence and compare actual bytes and hints. Saved probe facts still
use the PDF and measurement fingerprint.

**Evidence.** `utils/test_visibility.py`, `surveying/test_probe.py`,
`extracting/test_rendering.py`, API and CLI cases protect basic filtering and
separation. Concurrent reuse, covered controls, masks, both non-path clips,
shading, tiles and hidden layers need permanent coverage.

### Coverage evidence

**Projection guide and output contract.** A citation can identify a source
without explaining any printed character. Keep evidence until the winning value
and final JSON Pointer are known. Ambiguous matches must leave a gap. The
particular intermediate types are design choices.

**Design.** Resolve each distinct answer once against its window's allowed
places, schema and style setting. Pass its `AnswerWalk` from checks through
selection to merge. A correction has its own walk. Preserve property order,
record boundaries, branch choices, passages and identifying places. Local
required fields can change the closest branch for a partial record or ancestor.
Rescore for diagnostics only, keeping the original sources for merging. Adding
styles cannot change validation.

Derive `window_uncited` from the selected walk before merging. Count raw
citations and valid explicit contributions to the window's own units or their
parts. Context alone does not count. Remove the extra walk and attribution pass
for this issue. Infer support once within each selected record, while the other
claims still constrain attribution. A mark claimed by a losing value cannot pass
to another boolean.

Use the answer form's actual `$supports` name. A non-array there fails the shape
check and blocks inference for that record. Omission is valid. Reserve each
claimed pointer before validating its entry so a bad claim cannot earn inferred
credit. Allow only direct nonblank scalars outside nested records and malformed
or verbatim forms, respecting escaped keys and canonical array indices. Check
qualifiers, visible leaves, zero-based occurrences, checked state and picture
links. Distinguish shape and place failures. Gaps alone never trigger retries.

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
- Merge in window order. Check keys on each resolved answer. Group array records
  only once all contributors are known. A later window can rule out an earlier
  `x-key`. Without a common usable key, use places unique among siblings,
  excluding furniture. Never coalesce items from one answer. Keep one-to-one
  list matches, verbatim origins, null handling and the earlier winner on
  conflict. Use `same_json` for ordinary values. It equates `1` with `1.0` and
  distinguishes both from `true`. Combine equal values' support.
- After ordering, fill missing required properties and validate the merged
  shape. Settle surviving spans at final pointers. Keep losing citations for
  conflicts and review only. A losing value can prevent `window_uncited` yet
  leave a gap. Derive `section_uncited` from final gaps excluding `left_out`.
  Keep all five reasons in coverage.

**Evidence.** `projecting/test_projection.py` protects the published examples
and merging. Explicit attributions, mark positions, split words and numeric
fragments need stronger permanent evidence. Historical random comparisons cannot
protect future changes.

### Answers, planning and inspection

**User, rerun and verifier guides.** Check each invocation once per effective
input. Several calls can contribute to one result and one answer can supply many
texts. Shared selection returns the checked outcome, proof and unmatched strict
failures. The step decides which work they affect.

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
   so a changed review does not invalidate the producer. Verify the original
   attachment and transport proof offline. Check live file IDs and expiry when
   sending. Renewing an upload cannot invalidate a paid answer. Reject missing,
   extra, reordered or misbound proof for the affected invocation. Keep no
   response archive.
2. Within a live invocation keep a usable answer when it passes, reaches the
   retry limit or repeats only non-strict failures. Otherwise send back all
   strict failures and just the non-strict ones absent from the preceding
   checked answer. Compare check, page and full canonical details. A format
   retry consumes an attempt without replacing the previous checked answer.
   Reset the comparison on each new invocation.
3. Recheck saved originals under today's rules. Only the producer's final
   allowed attempt establishes strict exhaustion, before normalization. Match
   each current strict occurrence to at most one unused saved occurrence by
   check, condition, page and stable details. Reuse each saved diagnostic mark
   at most once. A label such as `retries_ran_out` cannot prove exhaustion. Mark
   new local findings `rechecked`.
4. Match a review against its actual request, including the exact proposal,
   displayed failures and evidence. Accept a whole correction only if every
   current check passes, even when the original now fails. Otherwise keep the
   eligible original, matching review and diagnostics. Refresh work affected by
   new strict failures unless a valid correction covers it. For eligible work
   request only a required missing or changed review. First enabling review on
   an unreviewed survey or page repeats both calls. Disabling review retains
   matching reviews.
5. Build the result once from the selection. Carry proof with the typed outcome.
   Remove session lookups and share agent configuration, result construction and
   retry sequencing. Keep step-specific output schemas, check order and message
   formats.

**Evidence.** `utils/test_check_retries.py`, `extracting/test_extraction.py`,
`verifying/test_verification.py`, `test_context_window.py`, assembly reruns,
translation and projection cases cover live selection and reuse. New and
exhausted failures, changed reviews, mismatched proof and partial reuse within
saved answers need permanent protection.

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
answer passes. Keep `verdicts_differ` unchanged. Differences in markers or boxes
alone never trigger arbitration. The `start_markers` hint uses the submitted
marker's item and, for a table, its row, even if assembly cannot place it. Keep
the second judgment's failures in its record, the first judgment's outstanding
failures on the review list and the existing `box_forms_differ` listings from
both. Neither a hint nor a listing triggers a retry.

**Application.** Use the first judgment unless the existing arbitration path
selects a decision. Never pool links across answers. Box links still apply
independently of `continues`. Keep failures of the selected decision in assembly
review. For each skipped marker or link, issue `verdict_not_applied` with the
original field position, IDs, pages and source verdict. Check all occurrences
before applying a pair once. An unambiguous valid `mismatched_boxes` link still
applies if also misfiled in `containers`. Keep the failures without a skip issue
for the applied pair. Preserve the selected verdict in chain `inputs.verdicts`.
Derive `BreakLinks` for assembly and chain prompts from the applicable values.
Preserve independent pieces, caption links and repeats. Keep chain, cross-window
and document-wide atom checks and repeats needed by linked cells or captions.

**Evidence.** `verifying/test_validators.py` covers box forms and duplicate IDs.
`assembling/test_chains.py` covers markers, continuing containers and boxes in
two forms. The same verdict needs permanent evidence from checking through
application, including exhausted retries and reuse.

### Requests and spending

**User and costs guide.** Keep the approved scope, current forecast, in-flight
reservations and observed spend distinct. An estimate cannot prove a response or
authorize arbitrary growth.

**Design.** Identify each job by its step, agent and typed target. Keep that
identity fixed. Use the actual page or earlier break index, inclusive range,
chain unit and window bounds, batch number, total and text identity, or
projection window ID as applicable. Bind run, source, requested model and
selection once at approval. Count one send per model request at the adapter. The
SDK's internal retries under `provider_retries` share its reservation and
durable attempt. A format or check retry starts a new send. Derive display
labels and ledger targets at the edge. Never parse them. Render the existing
reasons for growth from enumerated values, including decisions, revisions after
corrections, splits and transport changes.

- One private plan holds the priced work. Keep approved bounds immutable and
  update only remaining work. Derive public step and total summaries from that
  plan. Copy only at mutable public boundaries. Preserve token, context and
  cache assumptions, step-specific proxies, conditional reasons, unpriced work
  and revised estimates. Separate likely cost from the retry-inclusive count.
  Show no dollar maximum. Keep assembly estimates within half to one and a half
  times the measured spend of the 2026-12-01 default runs, both before pages
  exist and after verdicts. A forecast without a target cannot be sent.
- Use `costs/pricing.py` for estimates, reservations and charges. Estimate and
  reserve for the requested model. Price the response using the reported model
  and actual usage, including cache reads and writes. In both cases explicit
  rates for the requested model in `advanced.models` override installed prices.
  Record `model` and `response_model` separately. Unmeasured usage or an
  interrupted answer without usage stays unpriced even with explicit rates. Keep
  Decimal arithmetic. Round each ledger charge to six decimal places and never
  reprice saved rows.
- Before the first spending decision, check destinations and API keys for all
  planned requests through the next pause or endpoint. If the plan includes
  extraction, a missing extraction key stops the run before it pays for the
  survey. Require a key for conditional work only when a revision adds a
  request. Local work needs none.
- A correction to a saved decision can remove the last new chain request and the
  pause before translation. Disclose steps reachable only after a correction as
  conditional. Before checking `max_cost`, update the forecast to include all
  remaining work through the revised pause or endpoint.
- Bind approval to the disclosed models, targets, reviews, bounds and reasons.
  Revisions preserve counts already used and completed invocations. Split ranges
  or overlapping chain windows only from a started eligible parent. Replace just
  its affected work and reviews. Preserve siblings on nested splits, repricing
  and fallback. Authorize missing-upload retries and PDF-to-text fallback only
  for the corresponding job. Refuse out-of-plan sends.
- Prepare offline without credentials. Compare the adapter's final request once
  per send against the approved invocation. Include provider, model,
  instructions, ordered messages and attachments, output mode and schema,
  effective generation settings, streaming, retry sequence and feedback. Hash
  each immutable part once. Send that same immutable payload. Check provenance
  of images and PDF ranges, including actual cut and upload identity. Reuse
  compatible uploads with at least an hour left. Preserve provider-specific
  native or prompted delivery. After waits, including the attempt write, check
  cancellation, grant and attempt before dispatch. Check authorization before
  uploading too.
- One guard serializes decisions and journal updates per operation. Release the
  lock while awaiting the provider. No worker holds the folder writer while
  awaiting a spending decision. Before spending, check prior spending plus the
  likely plan. Before each send replace that job's forecast with its full
  reservation, including history and output limit, and add confirmed spending,
  other holds and remaining likely work. Unknown prices, unresolved attempts and
  incomplete history count as possible overruns. Preserve CLI consent,
  noninteractive refusal, `--yes`, Python errors and explicit override. An
  overrun grant covers only this plan and can cover initial consent. Refusal
  stops dispatch and cancels in-flight work. Account for intervening settlements
  before dispatch. Until settlement, count a live attempt once through its hold.
- Persist an open attempt in `cost_state.json` before sending. Append and sync
  one `cost.jsonl` row per response, including answers that fail validation.
  Settle a stream on exit with the final reported usage. If the provider stops
  midstream, record any response with parts or usage once. Fail without retrying
  or saving a reusable answer. Opening a stream alone cannot settle an attempt.
  Persist the receipt with the exact row hash and amount only after sync. Close
  known unsent requests and definite rejections without charge. An uncertain
  send with no response stays unresolved and stops new sends for this operation.
  Await settlement on cancellation.
- Reconcile on open by attempt ID, checking order, uniqueness, run, step, exact
  bytes and amounts. A row settles a matching open attempt. An open attempt
  without a complete row stays unresolved. Preserve torn final fragment proof
  durably before any tail repair. Missing rows retain receipt amounts
  separately. Orphan rows count once with a gap. A checked `run.json` supplies
  lower bounds when both records fall short, even after withdrawal. Persist
  unexplained losses before replacing that witness. Clear only gaps explained by
  matching restored evidence, including exact fragment prefixes and the same run
  and step. Later charges cannot erase a folder shortfall. Interior damage or a
  changed receipted row stops with `OutputError` as in the rerun guide. Leave
  the conflicting sentence in the costs guide outside this change.
- On an uncertain journal write, block new sends. Before appending any other
  in-flight response, reconcile the durable files again to establish the end of
  the last complete row. Never append the same response twice or resend to
  repair accounting.
- Fold reconciled rows once into folder, run and step totals. Update them as
  responses arrive. Derive estimates, inspection, `run.json` and report from
  that history. Keep missing, unresolved and unpriced amounts distinct from
  confirmed spend. Survey progress uses this run's step total. For page and
  break progress, keep only this run's response count, known spend and unpriced
  count by step and page index until reported. Remove the separate charge list,
  global ledger lock and unused `Ledger.spent_usd` and
  `Ledger.unpriced_requests`.

**Evidence.** `costs/test_budget.py`, `providers/test_ledger_model.py`,
`assembling/test_reruns.py`, context-window and CLI cases cover limits, retries
and interrupted streams. Missing, torn, restored and changed records, unresolved
counts, nested revisions and cancellation require lasting evidence.

## Data and Control Flow

### Open and choose work

1. Resolve settings once. A direct recovery choice, including a veto, overrides
   the config grant before its validation. Otherwise accept only off or a
   matching digest. Read one immutable PDF snapshot, compute its SHA-256 and use
   fresh worker handles for range cuts. Validate requested pages against the
   snapshot before binding, creating a folder or repairing the ledger. Both
   measurement and standalone survey ignore page selection and stay neutral.
   Keep notices free of content. Spending, verification, overwrite, a saved flag
   and a directory name grant no recovery permission.
2. Select the ordinary root or `recovered/<sha256>/` and preflight the paths.
   Resolve pending writes in memory under the issuing binding. Check the prior
   run and reconcile spending before replacing evidence. When switching the
   selected folder to another PDF, warn, drop old eligibility and membership,
   and retain safe ownership, proposal origin and spending proof. The root owns
   uploads and spending across modes and PDFs. Using these from a child leaves
   the root's ordinary binding, results and unrelated pending writes intact,
   even for another PDF.
3. Share only matching neutral facts and survey. Prefer the selected snapshot.
   Copy checked neutral prerequisites from the root when needed. Fill missing
   root files only for a fresh or matching root with consistent facts. Withdraw
   dependents and the old report in that folder before repairing a prerequisite.
   Keep schema, answers, figures and reports separate. Check permission at
   drawing and dispatch. Only an authorized target can have a supplement after
   its ordinary view, never a neighbor. Record absence and failure distinctly.
   An estimate can use saved status. A real rerun must check it again. Keep the
   verifier's view order, labels and legend. Use the submitted reading to mark
   copies of the clean target.
4. Forecast only work reachable under the endpoint, selection, language,
   `document_only` and `schema_only`. Use one runner function to revise
   estimates, get approval, open the sender when needed and record progress.
   Keep selection, local reconstruction, withdrawal and publication in step
   order. Each step supplies work when its inputs are known. Revisit only
   decisions whose inputs changed. Preserve independent page and break
   concurrency.
5. A new survey suspends unchecked pages. Leave unselected pages untouched.
   Count them only if already current without a request, rewrite or crop repair,
   even in estimates. Confirm selected pages after any required publication.
   Count selected pages for extraction progress and all confirmed pages for the
   report. Limit standalone results to the confirmed selection. On overwrite
   only newly extracted pages count. Breaks and assembly require all pages. A
   single page needs no judgment.
6. Use the same pause rules for estimates and execution. Only full runs with
   `pause` on and a next step can pause. Stop after a new survey, a new or
   rewritten page file with all pages current, or a new or rewritten verdict.
   Include local rewrites, excluding crop repair alone. Later steps pause only
   when asking for new decisions, chains, outlines, translations, schema
   proposals or mappings. Reviews of saved answers and requests for plain
   versions alone do not pause those steps.
7. Estimate uses the same candidates as resume. Resolve pending work in memory,
   check local writes and use the digest of the page bytes a selected rewrite
   would publish. Never write, repair, draw crops or supplements, require
   credentials or send requests. Show the conditional recovery qualification.
   Synchronous `load` takes only recorded selections, matching digest required
   even from a recovered child. Use saved inputs and proven historical evidence
   instead of opening the source PDF. Apply step checks and deterministic
   reconstruction once, in order, with no writes, pending promotion or new
   requests. Apply the error rules under Damage. Withhold anything that needs a
   request or no longer describes the selected files. Remove the duplicate
   `_load_*` relationship pass.

### What invalidates a result

Use the input lists in `guides/reruns.md`. Include effective instructions,
model, generation and check settings, versions and exact ordered evidence in
request comparisons. Pure scheduling, delivery timeouts and spending changes
cause no refresh.

- Facts depend on PDF content and probe recipe. Survey uses the measured facts
  digest excluding incidental file naming. Keep each producer's bounds and
  attempt history even when its review splits. Rebuild clipped proposals in page
  order. Start from the original and carry forward the fields kept after each
  cut. Reconsider later calls only where their inputs change. Corrections can
  cover a newly failing original only if every part has a matching applied
  correction and the combined answer passes the original checks.
- A page uses the relevant survey context, including rotation, direction,
  labels, languages and repeated lines, plus measured facts, hints, neighbor
  views and target images. A missing or stale crop blocks publication without
  invalidating the paid reading. Verify each crop's owned bytes and match its
  recipe to the selected page's geometry and rendering settings. Recut only
  missing crops and intact owned crops with stale recipes locally, even after a
  crash between replacing a crop and replacing its page.
- Publish breaks against both page files' exact bytes. If either page has no
  items outside page furniture, derive `no_content` locally with zero attempts,
  even with verification on. Otherwise match each independent judgment to the
  displayed items, containers, clean target images and continuation context.
  Neither sees or corrects the other. Keep the eligible one if the other needs
  replacing. Distinguish a missing marker coordinate from an invalid position,
  and a furniture box link from a piece ending in furniture. Preserve other
  failure identities.
- A retained second judgment can disagree with a refreshed first even with
  verification now off. Disclose potential arbitration in the estimate. Count a
  new decision request only when `verdicts_differ` applies and no eligible
  answer matches the judgments and evidence shown. Provisional joins can inform
  estimates. Resolve decisions and required reviews before dispatching chain
  requests or publishing joins. Rebuild links and issues locally. A grouping
  change alone cannot reopen a judgment.
- Chain windows share one boundary page. The next prompt includes only the
  earlier units reaching that page. Checks cover the entire prefix. Among
  compatible saved cuts prefer a complete result, then the furthest checked
  prefix. After a change, match later windows again before paying. Stop if the
  selected answer declines the join or still fails a check. Either outcome or a
  failed whole-chain check leaves every item separate with `chain_split`.
  Passing the final check cannot erase a window failure.
- Rebuild the document from exact page and verdict links, selected assembly
  answers, survey profile and bookmarks. Reuse the outline by the evidence
  shown. A document without heading units needs no outline request.
- Validate plain versions and translations by batch and reuse by text. A review
  keeps the whole original batch, IDs, numbering and proposal even for one
  surviving text. Unless a whole correction passes, exclude each submitted ID
  with a new strict failure. Exclude the batch if such a failure has no matching
  ID. Share eligible texts by step, kind, content, runs, language evidence and
  effective settings. Prefer a usable value, then a matching review, then the
  newest answer. A null plain version copies the source and styles. A missing
  value after exhaustion stays listed without another charge. Batch only
  outstanding texts in first-use order.
- Retain proven variants when disabled. A withdrawn document can supply only
  proven variants. Bind plain versions of translations to both source and styled
  translation. Translation alone can refresh links and domain strings locally.
  Rebind notes only if the original request and schema still match and
  reconstruction gives identical notes, including issues. Schema uses the
  printed evidence pack, PDF and selected schema. Projection uses the actual
  window, headings, furniture, answer form and settings.
- Reconstruct domain and coverage once from the selected document, notes and
  ordered answers, even with zero windows. Preserve input property order.
  Canonical JSON sorts keys but projection emits strings in traversal order. For
  reuse compare both outputs, including types and list order, ignoring only the
  top-level `projected_at` and `pydelity_version`. Preserve these on an intact
  matching file when repairing its partner. Select, withdraw and publish both
  together. Bind document, notes, answer links and coverage bytes in the domain
  record. Check coverage's logical domain fingerprint too. This avoids duplicate
  links and a hash cycle.
- Bind the run summary to its selection, the manifest to its images and HTML to
  the summary and manifest.

### Publish and resume

Withdraw affected names and their transitive dependents together before changed
results could be shown, including before a refusal or pause. Retain eligible
answers privately. Remove the proven old HTML before changing its inputs,
including standalone work. Protect the assets of an unrecognized report. On
overwrite retire only applicable proven work as each step is reached, including
its private answers before its first request. Preserve unrelated files, other
modes, uploads, spending and unreached edits.

Serialize folder commits. Save a survey or page after any required review. Save
other producers before review, including the first break judgment before
requesting the second. Keep incomplete results private. Publish locally resolved
breaks before asking for the others. Save a ranged survey only when complete.
Save a windowed chain on a completed join or a terminal split, never on
interruption halfway through. Finish crops before page publication and clean up
only obsolete owned crops. Commit a document at the end of assembly or
translation, proposal and notes only with the schema answer, and the domain pair
only with all window answers.

1. Under the writer lock, bind publication to the exact checked records the step
   selected, including their request proof. The same path and digest can
   identify two different reviews. If a write supersedes a selection, reconsider
   only affected work. Publish a dependent only with its checked prerequisites
   already current or committed with it.
2. When the intended bytes match the checked bytes and recorded ownership digest
   of every destination under this binding, change only the index. Verify the
   new record independently, including any new request, review or terminal retry
   evidence. Commit the new record and all membership changes together in one
   atomic index update. A crash leaves the previous record or the new one. Never
   infer new proof from matching bytes or create a pending rename for a file
   that will stay in place. Skip the save when the index is unchanged.
3. Otherwise stage, flush and sync each replacement exclusively beside its
   destination. Stage both domain and coverage if either needs replacement. Save
   one atomic index with intended writes, old records hidden and dependents
   withdrawn. Replace destinations atomically. Commit the records, clear pending
   entries and publish still-proven selections together in the second index
   save. Keep producers awaiting required review hidden. Use the existing atomic
   file primitive for the index itself. Sync directory changes where supported.
   Serialize groups per folder, preserving unrelated pending work.
4. On interruption, the writer checks both sides under the issuing binding.
   Consider the intended side only for a recorded, staged write whose temporary
   name is gone and whose destination matches. A surviving remnant, even one
   that changed, cannot prove installation. Check the previous bytes
   independently. The runner passes matching candidates to the owning step for
   validation. Keep each document with its own variant links. Preserve a proven
   producer privately if its review or old links fail. Adopt nothing if neither
   side matches.
5. Accept domain and coverage only as a complete intended or complete previous
   pair. If neither survives, keep proven ownership, withhold both and rebuild
   from window answers. Resolve pending entries durably before deleting any
   matching remnants. A second crash must never turn cleanup into proof of a
   rename. Leave changed and untracked remnants alone.
6. Await outstanding writes on cancellation. If a commit is uncertain, stop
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
- `AC-007`, `AC-018` — Overlapping consumers of the same measurement or view
  compute it once per operation. Independent calls share neither in-memory
  results nor permission. Cancellation cannot expose another worker's native
  messages. A failed text pass cannot expose raw text or counts. No hidden
  content reaches ordinary hints. No supplement, selection or inspection escapes
  the authorized binding. Shared spending or uploads cannot switch the ordinary
  folder to the child's PDF.
- `AC-008`, `AC-019` — One resolution per distinct answer supplies checks,
  attribution and window citations. Local diagnostics cannot reassign sources.
  Window completion order cannot change grouping, conflicts or support. Keep
  every distinction in context section 3 through final pointers, gaps and
  review. Coverage never changes request count.
- `AC-009`, `AC-015`, `AC-016` — Inspection, preview and execution agree on what
  is current given the same evidence. An unselected page needing even a local
  repair cannot complete the set for breaks or assembly. Preserve every answer
  the rerun guide permits after refusal, interruption or review changes. The
  only exceptions to 0.11.0 reuse are new strict failures under the approved
  rules and requests whose inputs those rules change. Use the same correction
  and exhaustion rules throughout. Preserve eligible texts in a partially usable
  batch, unaffected survey ranges and matching chain windows. A local recheck
  cannot spend or grant exhaustion. An interrupted save of identical bytes
  preserves one complete record with its own review and retry evidence. An
  unchanged rerun of completed work sends zero, including after exhaustion or
  upload expiry.
- `AC-010`, `AC-020` — Estimates and execution agree on pauses for the same
  outcomes. Corrections cannot authorize undisclosed work. If any initially
  planned request lacks a key, send nothing. Each send has one authorized
  target, live reservation and durable attempt. Two SDK retries followed by
  success count as one request. A check retry needs a fresh reservation. Each
  response has one charge or unpriced entry, including an interrupted answer. A
  different reported model cannot change the approved job. An unpriced response
  counts as a possible overrun even when the estimate was zero. Incomplete
  history remains visible and affects limits. An uncertain journal write stops
  new sends without counting a response twice. Growth and retries cannot discard
  pending exposure. All cost views agree for the same run or folder. Progress
  excludes prior runs.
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
- `AC-013`, `AC-014` — An out-of-range selection stops operations that use it
  before any write or send. Compare public behavior, page through report, and
  actual request content and order within each invocation on Anthropic, Google
  and OpenAI against 0.11.0 with the same approved fixtures, inputs and stand-in
  answers. Apart from the `load` exception below, trace each substantive
  difference to a specific approved marker or box rule. Allow only its check and
  review outcomes, retries, changed grouping and results or requests that depend
  on those changes. Unaffected work must match, including initial prompts,
  schemas, evidence and hints for the same inputs. Distinguish incidental run
  identifiers, times and paths from content and linkage. Preserve probe and
  prompt versions at 1 and output versions at `"1.0"`.
- `AC-013` — Each version reads its own folder. For a malformed selected
  `domain.json` or `domain_coverage.json`, `load` must raise `OutputError`
  naming that file. In all other cases under Damage, preserve the partial result
  or error from 0.11.0. Inspection never writes or spends money.
- `AC-017` — No action, including cleanup, repair or overwrite, changes a
  protected input or unowned file. Selecting a local schema grants no write
  access. Only the specified schema transition can replace an edit.
- `AC-024` — Every changed guarantee has permanent offline evidence sensitive to
  its deliberate violation, including the gaps identified above. Cover item and
  cell markers, each single coordinate, furniture on either page with either
  placement setting, valid and misfiled pairs, repeated and competing links
  within and across fields, and independent links on the same and adjacent
  breaks. Include correction, exhaustion, selective refresh and unchanged reuse.
  Only made-up or approved fixture PDFs with stand-ins may exercise recovery
  without separate permission. Leave user PDFs and saved runs untouched.
- `AC-024` — For each projection file, distinguish malformed content from a
  missing or well-formed but stale file. Cover a malformed file with a missing
  partner. A partial result never includes half a pair. A rerun can still
  rebuild the pair from valid saved answers without a request.
- `AC-025` — Preserve Python 3.13 and 3.14 suite, doctest, lint, typing,
  docstring, docs and package build gates and Windows installation and use.
- `AC-026` — Only after user approval of documents and spend, one Claude Opus
  5.5 check must leave comparable pages and readings, matching ledger, summary
  and report costs, and an unchanged rerun with no sends. No other live calls.
- `AC-027` — The README, guides and reference agree on all changed behavior,
  including verdict checks, possible extra requests, what assembly applies or
  lists for review, and the fresh-folder requirement. The `load` docstring and
  generated Python reference name both projection files under `OutputError` and
  explain when `load` omits the pair or a page with a missing image.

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
   `pipeline/runner.py`, MODIFY `utils/answers.py`, MODIFY `utils/files.py`,
   MODIFY `utils/pdf.py`, MODIFY `api.py`, MODIFY `report/` and update affected
   step callers. Apply the named projection errors at the runner's inspection
   boundary. Move answer naming, saving and cleanup with their callers. Retire
   session access, reverse imports, old index shape and duplicate planning in
   the same change. No dual reader or temporary adapter survives.
5. Carry permanent offline protection with each change. Compare the integrated
   package and resources with the release, remove remaining duplication and
   align affected documentation before the final gates. Later verification owns
   the approved live evidence.

## Risks and Follow-up

- **What stops working.** The new `current.json` replaces the 0.11.0 layout
  outright. Old folders cannot be loaded, estimated against or resumed by the
  new reader, even with overwrite. Direct imports of session helpers and of
  `answer_file_name`, `save_answer` and `clear_answers` from `utils.answers`
  break. No aliases, migrations, version switches or legacy defaults. Keep each
  folder with its writing version. Use a fresh output folder for the new
  version. This can repeat paid work and starts a separate spending history.
  Roll back with 0.11.0 and its original folder, never by mixing files.
- **Malformed projection files.** Callers that relied on a partial result when a
  selected projection file was malformed now get `OutputError`. They receive no
  `RunResult` from that call. The files and spending history stay intact.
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
  three saves per replacement. Scanning cannot establish ownership. A database
  still has to coordinate public file renames. One index removes parallel maps.
  Rewriting identical bytes for a different review would leave only the
  temporary name to distinguish the two sides. An atomic index update removes
  that ambiguity. Reserve pending writes for actual file replacements.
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
- **Answers.** Separate matchers can disagree on corrections. A single hash of
  the selected answer loses the original when a correction fails. Rejecting a
  file as a whole can discard a valid second judgment or repeat a paid batch.
  Share proof matching, correction checks and the remaining strict failures.
  Keep the choice of affected work with each step.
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
