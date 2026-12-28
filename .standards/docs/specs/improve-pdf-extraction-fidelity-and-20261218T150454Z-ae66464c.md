<!-- STANDARDS
Artifact: ARCHITECTURE
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Technical Design

## Context

The
[scope](../scope/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md)
and [project context](../../CONTEXT.md) cover the nine Open issues in
`graveyard/decisions_and_backlog.md`. This is a Level 3 change to the existing
Python library and CLI. The main risk is losing the distinction between what a
page shows, what a model inferred, what a later request can see and what a
citation supports. One example is a row of five unchecked boxes. A table
citation tells us which table the record came from. It tells us nothing about
which five states survived.

The source and saved-run pairs under `data/` and `pydelity-output/` describe the
pre-cycle behavior in _From source to request_. Indexes start at zero. The four
full runs had verification, styles and translation off. Better evidence can make
another reading possible. Its effect on a live model remains unknown.

For the correction to the implementation at `3bf3db2`, use the
[suspended assignment](../development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#suspended-assignment-1)
at `d566d46` for the single mapping of 77 cases to 18 batches, dependencies,
controls and exclusions. The
[implementation review](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md)
governs finding status. `artifacts/issues_to_fix.md` and
`artifacts/issues_validation.md` supply examples. The correction keeps the
scope, baseline and settled decisions. Start with covered controls.

For reuse after Group 7 at `ce69078`, apply
[Suspended Assignment 2](../development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#suspended-assignment-2)
and the strict-failure decision in
[Suspended Assignment 3](../development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#suspended-assignment-3)
with the existing
[primary assignments](../development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#primary-assignments).
The shared risk crosses all seven steps. In projection, `projection_rules` can
reject a request match before `_with_saved` checks it. In assembly and
translation, a document match can skip checks on the answers inside it. In
extraction, a corrected page and a hash of the proposal cannot recover the
original refs. These paths explain how work can be lost or reused unsafely. They
establish no rate of occurrence on users' PDFs. DEV-052 supplies the example of
remapping styles from intact answers without another model call.

The
[suspended full assessment](../verification/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#suspended-assignment-2)
returns two decisions at source `99e9e9b`. T-1 concerns the source positions a
number still represents after JSON normalization. T-4 covers both a complete
restore and a single file restored between calls. The user chose the selected
output folder as the trust boundary. A manual mix-up can be indistinguishable
from an intentional edit.

The current recovery revises the file checks at `d478016`. Checking every
previously read file before each send and write repeats work as the run grows.
The user has ruled out external changes during a call. This supersedes earlier
requirements to detect or tolerate those changes, including in callbacks.

## Decision

Keep the seven steps. Make each step build one description of the evidence it
can use. Its request, verifier, estimate, checks and reuse decision must agree
on that description. Keep three things separate throughout.

- **Permission** binds supplementary evidence and everything derived from it to
  one PDF. The ordinary render remains available in every mode.
- **Source identity** comes from page items, assembled units and their parts. A
  model can relate parts without moving them, changing their text or turning
  contextual metadata into a quotation.
- **Support** describes which retained output uses which source. Compute
  coverage after merging. Keep record matching, placement, validation and
  coverage independent.

Keep the provider adapters, upstream profiles, prices and one ledger row per
response. Track outstanding requests independently so an interruption cannot
turn unknown spend into a free run. Confirm the scope of conditional work up
front. Preserve local box relationships in the assembled document. Decode
projection answers before information can be lost and decide identity from
original contributors before merging. Add no service, repair pass, new model
role or Postponed dependency.

Separate four decisions. Verify the saved bytes and their ownership. Match what
was asked of each model and establish what happened at the boundaries where
information was lost. Check the original and any correction with today's
functions. Build what the user sees from the answers that survive. This replaces
descriptions of implementation behavior in hashes throughout the pipeline. A
changed local check can affect the kept answer, the next request or neither.
Before using a saved original, give a newly strict failure one fresh producer
invocation under normal spending controls. A strict failure already exhausted on
that answer has had its opportunity. A failed correction alone leaves the usable
original in place.

Compare a numeric answer to a complete printed occurrence before assigning
positions. This lets a verifier correct 30 to 3 for `3,0` without erasing
evidence of a missing decimal mark when 30 survives.

Assume one writer per output root. The PDF, settings, schema and saved files
stay unchanged by others throughout a call. On each new call, resolve inputs
afresh. Check the managed results it needs against the selected folder's
`current.json` by relative path and SHA-256. Reuse those decisions until
pydelity changes the relevant data. Keep durable evidence of its own writes so
the next call can recover after an interruption.

### From source to request

1. **Overlays.** The scan on `handwritten` index 0 is painted slightly skewed,
   partly outside the page, then covered with text. The stored seven characters
   describe the overlay. The extractor and its optional reviewer get the
   composite and possibly that spelling guide. Neither can read the covered
   pixels. The six pairs in `p0000-007` survive into the domain as read. A later
   quote check can confirm the wrong transcription faithfully. Supply a second,
   aligned view at extraction only when authorized.
2. **Boxes.** The roughly 46 pt displacement of `p0002-003` and short lower edge
   of `p0007-024` both satisfy the grid checks. The text hint cannot locate the
   ink on these scans. The original reviewer got numbers and an unmarked image,
   while the report drew boxes only after refs had become saved IDs. Draw the
   proposal at review time. A correction remains a model decision.
3. **Crossing writing.** On index 1 the overlay complicates reading, and the
   extractor chose cell order for one answer. The break and chain requests can
   preserve all three cells of `p0001-002` row 7, yet `u-p0000-013/r12` has no
   reading across them. The quote from `c1` and `c2` includes an unchecked
   option despite two correct states. Keep the grid and give the models an
   independent, checked sequence of fragments.
4. **Cell pictures.** On `imnci` index 59, placement checks and assembly already
   deliver twelve IDs on five cells of `u-p0059-002/r1`. The proposal model saw
   them but chose no relationship. Projection drops them even with all thirteen
   units in one window. Give schema design explicit guidance and send the
   relationship with its endpoints to projection.
5. **Headings.** Assembly accounts for 192 outline nodes and 151 reasoned
   omissions on `imnci`. The pack loses the reasons and projection reduces this
   to role and section. The 24 omitted headings used as section titles warrant
   review. The three used as block titles illustrate legitimate reuse. Supply
   the decision independently of the printed heading.
6. **Boxes inside boxes.** Of 182 `imnci` boxes, 90 have parents and directly
   hold 419 units. The pack has parents. Projection uses them in routing but
   shows only an immediate ID. At indexes 55–56 the table's physical group and
   preceding heading differ already in assembly. Both facts must survive a
   window cut.
7. **Coverage.** After projection, `_in_tables` excludes even a record's own
   cell citations and word comparison loses symbols and booleans. The 17
   individual states in three `handwritten` rows are still present. Conversely
   `_uncited` can skip a picture with no printed text regardless of support.
   Resolve both from final, specific evidence without clearing the two other
   rows by association.
8. **Fields.** `get_photo` has no widgets. The page and assembly agree on two
   signatures on index 6. The break request has the types, but both later field
   serializers omit them. `u-p0006-008` becomes generic and `u-p0006-011`
   supplies a signature prompt. The other providers' partial page files show
   variable counts. Preserve the model's type even when no measurement
   corroborates it.
9. **Astra.** The 14 `handwritten_indic_astra` responses span six steps. Both
   model IDs and usage are available, yet the old price lookup returns unknown,
   producing a zero known subtotal. This is reproducible without asking the
   model again. Update both dependencies and account for cache writes and
   context tiers per request.

The schema and projection omissions above affect both ordinary and verifier
requests because they share serializers. None of the four runs establishes how a
verifier would respond.

## Acceptance Coverage

- `AC-001`, `AC-002` — The nine evidence paths above, the contracts below and
  the tradeoffs under Alternatives.
- `AC-003` — Resolve permission from the digest of the selected PDF bytes.
- `AC-004` — One disclosure in the log and report, safe diagnostics.
- `AC-005` — Attributable visible paint, separate results and confined reads.
- `AC-006`, `AC-007` — Paired page views and bounded replay of actual paint
  operations.
- `AC-008`, `AC-009` — Upright verifier overlays with an unambiguous legend.
- `AC-010`, `AC-011` — Ordered fragments, join provenance and a constrained
  quote.
- `AC-012`, `AC-013` — Cell links, ownership of placed figures and source-local
  citations.
- `AC-014` — Outline membership and omission reasons.
- `AC-015` — Per-piece ancestry independent of section paths.
- `AC-016` — Field metadata from assembled units and type-specific states.
- `AC-017` — Schema authority, lossless decoding, identity and local order.
- `AC-018`, `AC-019`, `AC-020` — Per-source support after merge, including
  independent non-text content, exact numeric comparisons and residual marks.
- `AC-021` — Shared coverage output and review rendering.
- `AC-022` — Dependency floors and lock.
- `AC-023` — Provider request contract across steps and reviewers.
- `AC-024` — Requested versus returned model pricing.
- `AC-025` — Response ledger, independent receipts and unresolved spend.
- `AC-026` — Independent pricing basis for the saved usage. Tester owns the
  comparison.
- `AC-027` — Price pending producers and reviewers separately after local work.
  Preserve conditional counts, scope of consent and reservations.
- `AC-028` — File hashes and schema selection on each new call, independent
  request and evidence matching, atomic publication and interruption recovery.
- `AC-029` — Check originals, verdicts and corrections independently. Use actual
  terminal failures to distinguish a new strict failure from exhaustion before
  requesting a replacement.
- `AC-030`, `AC-031` — Rebuild joins, wording, variants, styles and support from
  source positions and kept answers. Replace changed formats directly within the
  existing beta version policy.
- `AC-032` — Request, support and spend records enable offline comparison.
  Tester owns regression evidence.
- `AC-033` — Existing supported platforms, public APIs and provider seams.
  Execution and package evidence belong to Developer and Tester.
- `AC-034` — Saved evidence for approved comparison. Run approval and assessment
  remain separate.
- `AC-035` — **No architectural impact** — Documenter owns the guides, examples
  and reference using these contracts.

## Components

Paths here are relative to `src/pydelity/`.

- `api.py`, `cli.py`, `config/` and `pipeline/runner.py` resolve permission and
  the output location before planning. The runner coordinates publication,
  pauses, spend confirmation and report inputs.
- `utils/fingerprints.py` owns canonical hashing. Each step owns the actual
  request parts, checks and local reconstruction used by its planner. The
  provider adapter supplies the effective request settings. `utils/pdf.py`,
  `utils/visibility.py`, the adapters and `projecting/decoding.py` establish
  evidence only while they can observe it.
- `pipeline/current.py` owns binding, integrity, dependencies and publication.
  It checks paths and ownership, supplies private candidates to step planners
  and admits their checked results. `utils/files.py` owns atomic file writes.
  Keep content rules in the owning step. A file read must never recursively
  invoke the planner that requested it. `utils/answers.py` still checks the
  answer kind, name and full identity.
- `surveying/` and `extracting/text_layer.py` limit measured evidence.
  `extracting/rendering.py` owns images on `PdfWorker`. `extracting/` owns the
  page answer, boxes and readings.
- `verifying/` carries page facts across adjacent breaks. `assembling/chains.py`
  resolves sources and links. Assembly owns the outline, containers and
  canonical texts. `translating/` still works on whole texts.
- `proposing/` and `projecting/` share the description of a unit and its
  relationships. Projection owns window membership, citations, merging and
  coverage. `projecting/support.py` supplies the same numeric matches to
  attribution checks and final coverage. `review.py` and `report/` consume those
  results.
- `providers/` owns transport and response capture. `costs/` owns pricing,
  estimates, reservations and root accounting. `pipeline/runner.py` reconciles
  that accounting before changing any binding or run record.

## Interfaces and Contracts

Retain the
[approved names](../development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#approved-names)
for their existing uses. Every additional name here is a proposal. Developer
must include all new files, fields, settings, options, hints and issues in the
revised plan for explicit approval before implementation. Behavior is fixed.
Local helpers, module splits, drawing primitives, wording and equivalent private
representations remain implementation choices.

### Permission and saved results

- Keep `--recover-obscured` / `-ro` and `--no-recover-obscured` / `-nro` as
  opposing switches. Reject contradictory switches. Use a keyword-only
  `recover_obscured` on sync and async estimate, run, extract, verify_breaks,
  assemble, translate, propose_schema and project, including the CLI's question
  path. Direct true grants permission for the PDF selected in that call only.
  False vetoes configuration. Omission defers to configuration.
- In reusable JSON, YAML, mapping or Config input, `recover_obscured` can be
  false or the exact 64-hex SHA-256 from the PDF facts. Reject blanket true,
  truthy strings and malformed grants. Apply a direct override first. Compare a
  configured digest to the opened bytes before resolving any saved schema or
  requesting anything. A mismatch is a configuration error. Default off. Record
  the effective decision and PDF hash. Never take a grant from output,
  environment, filename, approval to spend, `--yes`, overwrite or verification.
- Read the selected PDF once before changing output. Derive its size and SHA-256
  from the bytes used to count pages. Share that one immutable buffer across
  facts, renders, crops, reports, uploads, inline requests, ranges, break and
  chain views. This gives `PdfWorker` independent handles without repeated file
  reads. Use a fresh reader for each range because copying form fields can
  change a MuPDF document. Release handles and bytes on exit. Add no defensive
  copy. Remove path and handle comparisons around acquisition and repeated
  source hashes at worker, range and report boundaries. Check actual attachments
  and upload references under the transport contract below. Measurement, survey,
  estimate and load never make a concealed view.
- Log the effective choice at normal verbosity before reuse or requests, even on
  a fully cached run. Show it in every generated HTML report. The default notice
  says “Recovery of intentionally concealed content is off. Some steps still
  send the original PDF to their providers.” State that pydelity neither
  identifies redactions nor sanitizes the PDF. When enabled, explain that
  covered material, even deliberate concealment, can reach other step providers,
  caches, files and the report. Never quote recovered values in the notice,
  diagnostics or debug settings. For both retry decisions and all exits, log
  only safe locations, counts, check names and outcomes. Keep data-bearing refs,
  values, source text, failure bodies and raw exceptions out of logs, stderr and
  run errors. Send necessary correction evidence only within its permitted
  request and keep review details within the selected results.
- Keep the configured output folder as the root. Ordinary results stay at the
  root. Put authorized results under `recovered/<pdf-sha256>/`. The root
  `cost.jsonl` and its accounting checkpoint cover both modes. `uploads.json`
  can reuse only the unchanged original by provider, digest and expiry. Facts
  and survey are neutral prerequisites made under identical visible-only rules.
  Produce them at the root before extraction, validating the PDF and survey
  inputs on every reuse. An authorized run can use its own valid snapshots or
  snapshot the matching root facts and survey without paying again. Never import
  anything from the recovered tree into an ordinary run.
- Resolve the result directory before any scan for edits, estimates, saved work,
  report assets or cleanup. Confine every subsequent path, including relative
  crop and answer links, to that directory except the explicit root resources
  and independent user inputs. No recursive discovery across modes, symlink
  escape or treating a recovered directory as ordinary input. Reject a known
  recovered proposal supplied as a schema to an off run. Overwrite affects only
  the selected results and never erases spend. Changing mode leaves the other
  mode's edits intact.
- Before cleanup, writes or spend, check the PDF, supplied schema and settings
  paths against known destinations, including root files and directories subject
  to replacement. Check a newly determined destination before its job and a
  temporary name before creation. Include path components, resolved paths,
  existing file identity, hard links, symlinks and platform aliases. Reject
  collisions without touching inputs. Require independent regular output files.
  Protect the editable proposal under the selection rules below. A name pattern,
  directory, extension or temporary suffix grants no authority.
- `RunResult.output_dir` names the selected result directory. For inspection,
  sync-only `load` defaults to ordinary results. Select saved authorized results
  with `recover_obscured=<digest>` on the root or matching result directory.
  Require matching recorded mode and hash even when passed a child path
  directly. A missing or inconsistent binding never falls through to another
  result. Measurement and survey alone need no recovery switch.

### Output folder as the trust boundary (T-4)

Use the same rule for `load`, estimates, full runs and standalone steps.
Validate `current.json` inside each selected result directory. Check its
structure, mode, PDF binding and confined paths. Treat the ordinary root and
each authorized child separately. Each index governs only its own directory.
Preserve the explicit sharing rules and independent root accounting.

- In `owned_files` map each managed relative path directly to the SHA-256 of the
  exact bytes written. Retain this evidence for safe replacement even after
  withdrawing a result. In `pending_writes` map the exact temporary path to the
  destination `file` and its intended `sha256`. Resolve pending writes under the
  issuing index's PDF and permission before a switch.
- Remove the filesystem `file_id` field. Never persist or compare host paths,
  device numbers, inodes or file times as proof across calls. Use only the
  applicable PDF, mode, relative name, content and source evidence for schema
  and image fingerprints. Provider upload IDs retain their existing meaning. A
  copy, remount, rename or restore requires no detection, metadata refresh or
  separate file.
- On first use in each call, check a saved file's role and hash the bytes read
  against the relevant output, candidate or replacement record. Check files
  needed for safe replacement or cleanup even if their results are no longer
  current. Matching bytes establish integrity. Publication still requires
  current dependencies, requests, checks and any asset recipe. Withhold a
  damaged member and its dependents. Preserve unrelated results. Never search
  another path to fill a gap.
- A missing index grants no ownership of existing files. A malformed or
  conflicting binding cannot authorize reuse or replacement. On a PDF change
  check the old binding first. Retain only the evidence needed to manage proven
  old outputs, distinguish past generated proposals and preserve accounting.
  Never transfer answers or an edit to a different PDF.

### What a saved answer proves

**Request identity.** Fingerprint one logical invocation at a time, including a
second judgment, a reviewer, a range or a chain window. Use the same builders
for planning, dispatch and comparison. Hash finite canonical values and the
actual ordered message parts, preserving text, whitespace, roles, delimiters,
labels, cache points and image order. Hash bytes by content with media type,
size, dimensions and detail where applicable. Hash the complete rendered prompt
even when an existing text digest covers only its body. Keep English that goes
to the model, including schema descriptions, examples and review instructions.

Include the agent, effective provider and requested model, step instructions,
effort, output limit, effective image settings, prompted or native mode,
strictness, the actual output schema for that agent and any answer form shown.
Resolve profiles locally without a client or key. Check the effective settings
and serialized evidence against the plan before sending. Preserve
`check_retries` as an eligibility setting for the invocation. Bind each retry to
that job and account for the actual feedback, history and usage on each send.
Lookup starts with the initial request. Preserve existing safe retry evidence
without reconstructing conversations. A fallback that changes the evidence has
its own identity.

Keep PDF, permission, source and target associations even on text paths. Keep
prices, returned model, timestamps, concurrency, timeouts, SDK retry policy,
upload expiry, spending decisions and unrelated step settings out of request
matching. A reviewer has its own instructions, schema and evidence, including
the exact submitted proposal, rendered failures and any differences actually
shown. The verdict and corrected answer are results. Neither is an input to that
review. Changing review instructions cannot invalidate the producer.

**Saved representation.** The following names and changed meanings are proposed
for approval together. Keep answers in the existing result files with their
evidence in `current.json`. No new setting, service, directory, ownership file
or answer archive.

- Keep `sha256` for the actual file and `dependencies` for its required inputs.
  Keep `fingerprint` for a producer or a local result's inputs. In answer
  directories the filename still derives from the producer key. A reviewer
  change leaves that name stable. For split results use the parent key for
  lookup and check each part separately. If the parent changes, consider
  matching parts only from proven candidates for that source and target.
  Continue to use `proposal_sha256` for schema ownership independently of
  review.
- Propose `requests` on each `_Output`, including candidates and both sides of a
  replacement. This is an ordered list for the model outcomes in that file,
  empty for purely local files. Use `agent`, `target` (including applicable
  bounds), `fingerprint`, `prompt_sha256`, `proposal_sha256`, `evidence` and
  `compatibility` per outcome. Put the reviewer request in its own entry.
  Replace the single output-level prompt and `verification_fingerprint`
  summaries for model work. For local outputs derive the existing `fingerprint`
  from actual dependencies and selected results. This includes schema choice and
  content, ordered source files, kept variants, checks and outcomes where used.
  Keep mutable summaries out of the producer key. Remove folder-wide verifier
  registration and the accumulated proposal list as authorities for a match.
- Store only the evidence needed to compare or reconstruct the request that is
  unavailable from typed inputs. Propose `parts` in `evidence` with `kind`,
  `sha256` and applicable `width_px` and `height_px` for ordered guide,
  difference, legend, image and sheet sections. Include `transport`,
  `pdf_sha256` for the actual attachment, `streamed` and printed batch `number`
  and `total` where used. Use a closed shape per agent. Require the exact roles,
  order, count and bounds implied by the saved results. Do not infer a missing
  review from a summary.
- `compatibility` is a digest over the applicable boundary values below, request
  identity, target, source binding and immutable typed outcome, including
  `evidence`, proposal association and attempts. Bind to the PDF and permission,
  or explicitly neutral origin for shareable evidence. Exclude changeable
  publication links, recalculated checks and the choice to apply a correction.
  Bind each review separately so its replacement preserves the producer's proof.
  Check the enclosing file's byte hash first. Only the producing boundary can
  attest to what it observed. A local rewrite carries that proof unchanged.
  Never manufacture it from a present-day constant, an old filename, a decoded
  value or a successful read.
- Propose `exhausted_strict` on each producer entry in `requests`, including
  each independent break judgment. Bind this compact list to the same
  `compatibility` proof, outside the request fingerprint. Record only strict
  failures on the final usable original that the live `RetryRule` kept on its
  last allowed attempt. Require the recorded attempts and budget to agree with
  that decision. Neither an attempt count nor a `left_because` label alone
  proves exhaustion. An explicit empty list records none. Capture that decision
  before review, normalization or aggregation, including in `surveying/llm.py`
  and for individual chain windows. A later call to `_marked` or `mark_kept`
  cannot supply this evidence. Carry it unchanged through local rewrites and
  review replacement. Replace it with the next producer outcome, without
  accumulating history.
- Identify each such failure by a canonical digest of its check, page and
  structured cause and location within that answer. Use the stable parts of
  `CheckFailure.details`, including the applicable pointer, places or text ID.
  Where one check can fail for different reasons at one location, propose a
  stable `condition` code from the validator for the comparison, for example to
  distinguish blank wording from invalid style runs. Keep it separate from the
  displayed failure and live retry key. Compare the lists by occurrence, so one
  exhausted failure cannot cover two. Exclude display labels, messages, ordering
  of findings and diagnostic decoration. Keep the live non-strict repetition
  rule unchanged.
- Propose `PageFile.original` and `PdfSurvey.originals`. Keep one typed `answer`
  before normalization, `attempts` and original `checks` for each effective
  producer. For survey include `first_page_index` and `last_page_index`, even
  when one producer supplies several review ranges. Preserve the existing
  verdicts and kept public views. A proposal hash cannot undo assigned page IDs,
  a replaced answer, clipping or a joined profile. Other answer files already
  retain originals. Preserve original failure dispositions separately where a
  kept summary describes a correction. Keep this evidence local to its result
  and out of downstream prompts, reports and diagnostics. Add no archive of raw
  responses, intermediate retries, prompts, filtered source text or rendered
  views.
- Persist the effective `instructions`, `model` and `settings` on `DomainInputs`
  so inspection can plan even when there is no first window. Take styles from
  the assembly inputs. Preserve the ordered window identities and both the
  document and notes references.

**Boundaries that cannot be replayed.** Keep simple integer constants at the
owner of each guarantee. All proposed constants start and stay at `1` during
beta. Keep every existing probe, prompt and file version and its comments
unchanged. A version identifies one promise about past processing. Document that
promise and its consumers beside the constant. When version changes are
permitted, change only the affected one if old results cannot establish a
required guarantee. No version per check or release.

- In `utils/pdf.py` keep `SNAPSHOT_VERSION` and the PDF digest in
  `_snapshot_sha256` as evidence of the shared source buffer. Apply
  `PDF_TRANSPORT_VERSION` to `_transport_sha256` only for PDF attachments and
  uploads. Include `PDF_RANGE_VERSION`, source digest, bounds, cutter settings
  and renderer versions only for cuts. Bind the actual cut bytes on send,
  including retries. On reuse compare the verified source and cut inputs against
  the recorded range and its byte digest. Do not require a fresh PDF
  serialization to reproduce incidental file identifiers. A text fallback needs
  no attachment proof.
- In `utils/visibility.py` replace the prose in `VISIBILITY_SHA256` with
  `VISIBILITY_VERSION` and the actual control margin, state count, size and mask
  limits, coverage and contrast thresholds, text flags and sampling DPI. Keep
  PyMuPDF and MuPDF versions. Retain `visibility_sha256` with measured facts and
  applicable page evidence. Bind page views to the snapshot, page, turn, render
  settings, dimensions and actual content. Propose `PAGE_RENDER_VERSION` for
  production of visible, supplementary and marked views where the pixels will no
  longer be available. Apply it only to views used. Keep actual DPI, JPEG
  quality, renderer versions and effective scaling limits. Profile patch limits
  used only for sizing belong in the estimate. A crop-only setting affects the
  crop.
- Preserve `snapshot_sha256` on uploads and report manifests, provider, upload
  identity, dates and expiry, and each asset's own digest. A stale upload blocks
  that handle. Reattach only if a request needs the PDF. Rebuild a stale render
  locally from the verified source. For costly cached report images and crops,
  use `PAGE_RENDER_VERSION` with the actual recipe (including report width and
  quality or crop bounds, margin and DPI) and byte hash. This avoids rasterizing
  every page to check an unchanged asset. Neither operation alone requires a new
  model answer.
- Use `EXTRACTION_DECODER_VERSION` for the integer figure coordinates checked
  before coercion wherever present. At projection retain `decoder_sha256` with
  `PROJECTION_DECODER_VERSION`, actual finite numeric bound and runtime integer
  digit limit. Add `OPENAI_STREAM_VERSION` only for OpenAI Responses streams and
  `PROJECTION_VERDICT_VERSION` only for strict verdict decoding. Preserve
  separate proof for a checked rejection. A typed map cannot reveal lost
  duplicate names, a rounded token or inconsistent completion. A typed boolean
  cannot prove how the verdict was read. A verifier-only gap leaves an intact
  projector usable.
- Remove `checks_sha256`, `_CHECKS_SHA256` and the combined `projection_rules`
  gate. Move both real JSON schemas to their respective request identities.
  Replace the behavior strings in `_DECODER_SHA256`, `_OPENAI_DECODER_SHA256`,
  `_review`, `_wording_checks`, `document_fingerprint` and `_domain_fingerprint`
  with the evidence or local computation specified here. Keep structural field
  names, actual values, canonical content and publication hashes.

### What reaches a page request

**Visible evidence.** Always send the ordinary upright JPEG, including visible
annotations and widgets. Preserve neighbor labels and turns. Neighbors are
visible context only. Keep figure crops, report thumbnails, break images and
chain images on the normal rendering path.

Do not let stored text defeat the switch. Use one conservative visibility filter
before producing repeated lines, spelling guides, form values, text and style
comparisons or their failure details. Match measured spans to actual displayed
paint in page coordinates. Exclude invisible rendering, hidden or clipped
appearances, masked values and spans possibly covered by later opaque paint or
annotations. Drop the affected hint when visibility cannot be established. Use
the same filtered inputs for facts, prompts, comparisons, correction requests
and review. Retain independent counts, geometry and safe hints. A missing
measurement never becomes a failure. Do not extract underlying strings to decide
what to hide.

For a checkbox or radio button require an unambiguous, displayed active
appearance attributable to that widget, including positive evidence for a
visible unchecked control. Indistinguishable displayed appearances cannot
justify different state hints. A stored value, an Off appearance in a
dictionary, nearby text or absence of a visible tick proves neither state.
Account for other widgets as well as page paint and annotations. Withhold
**both** true and false on overlap, clipping, missing appearance or uncertainty.
Never peel back an overlay to perform the check. Keep safe geometry. Neither the
hint nor its absence can force a retry. Require proof of the new filtering at
the facts and page input boundaries before exposing existing results, including
neutral snapshots, correction history, reviews and dependents. A matching PDF or
unchanged version field alone is insufficient.

Survey, outline and schema still receive the original PDF where applicable.
Instruct those agents and their reviewers to use the displayed page and supplied
evidence, never to mine hidden layers. Only an authorized page reading can add
obscured content to later evidence. A full PDF may itself expose information to
a provider. This feature cannot guarantee confidentiality of that upload or of
files a user supplies independently.

**Authorized view.** Use the
[paint sequence](https://pymupdf.readthedocs.io/en/latest/functions.html#Page.get_bboxlog)
to find intersecting earlier and later drawing operations. Bounds identify
candidates only. Replay the page through MuPDF on `PdfWorker` with the original
graphics state. Record the rendered surface immediately before a covering
operation or coherent run of such operations. Use actual painted masks to
localize overlaps. Text, paths, placed images and annotation appearances can
cover earlier content. Do not search for a watermark string, presume intent or
gate on a percentage of page area.

For a placed scan followed by overprint, replay through the placed scan,
preserving its full affine transform, clip, crop, mask and page rotation. Use
the same survey turn, zoom, raster origin, output dimensions, detail and
encoding as the visible view. Keep the earlier pixels at their original
positions. For separate regions, composite the earlier samples onto a copy of
the displayed page only where a later paint hides earlier detail. Include enough
contiguous source around the overlap to keep strokes legible. Keep the original
as the authority on visible additions. Never expose an entire embedded resource,
another placement, inactive content or pixels outside the displayed clip.

Use one supplementary canvas per target page. Combine independent regions. For
successive paints over the same region, retain the last unambiguous earlier
content surface before the covering group. If surfaces cannot be separated
faithfully, leave that region visible-only. Skip uniform backing, unchanged
views and unsupported effects. Never bypass a mask, clipping or transparency
group to force a result. No inpainting. Process and release intermediate
surfaces per page, without storing replay images in the report, on disk or in
the ordinary image cache.

Label the pair and its limits explicitly for the extractor and verifier. They
compare the same bytes, retain real marks, additions and amendments, and use
legible underlying content where obscured. They must neither invent missing
strokes nor transcribe a region twice. Keep the permission, presence or absence
of the supplement and its digest with the page inputs. Keep `off`, `absent` (no
separable content), `failed` and `present` distinct. A supported visible render
can proceed without a supplement on isolation failure. Preserve the diagnostic.
Recheck a failed supplement locally on the next authorized execution. If the
same evidence is still unavailable, reuse the matching visible answer and
continue. A newly available or changed image changes the input. Never buy the
same degraded page on each pause. Normal rendering and provider failures keep
their existing error behavior.

**Proposed boxes.** Only when extraction verification runs, draw on copies of
the exact upright target image. Use each axis's pixel extent divided by 1,000.
Apply neither rotation again. Key short numbered labels to kind, answer position
and exact ref in a text legend. Outline items and containers distinctly without
opaque interiors. Use collision-free label positions with leaders and further
labeled sheets when outlines or labels would obscure one another. Each valid
proposal must be individually identifiable. Keep the clean page and any
authorized view available alongside, and ask for comparison against actual ink
and full extents.

Draw before `_page_items`. Use the same four-coordinate, order, tolerance and
ref checks for drawing and validation. Clamp tolerated edges only for display.
Omit invalid or collapsed outlines and identify them in the legend. Flag empty
or repeated refs across both lists by position. Never bind an ambiguous ref to
the first occurrence in later links, crops or issue navigation. Unresolvable
geometry carries its failure. Where a stored bounding box is required for
downstream arithmetic, mark the existing full-page fallback as invalid. Use a
null crop for an invalid figure box and show the failure in place of the image
or highlight. Only this explicit case can omit an expected crop. The overlay
depicts the submitted proposal, including on a retry of that review. Validate
any complete correction afresh before adopting it.

### A reading that crosses cells

Extend the styled and text-only table answers and their correction forms with
`readings`, an empty list for ordinary tables. Keep the physical rows, listed
cells, spans, nulls, labels, states, text and styles intact. A reading is one
ordered list of `pieces`. Each piece cites the zero-based `row` and `cell` of a
real listed cell, an exact nonempty `text` slice, its zero-based `occurrence`
among matches in that cell, and the `separator` before it (empty, space or
newline, empty on the first). A cell can recur. The model selects just the
continuous writing and its order. Unrelated answers, option labels and marks
remain outside it.

Code resolves exact occurrences in stored character order, derives offsets and
slices styles. Require at least two distinct source cells per crossing, no
reused character ranges, invented separators, missing cells, ambiguous matches
or overlapping readings. These are strict content checks on the answer,
independent of whether a measurement detects handwriting. On exhaustion keep the
physical text and flagged answer, with no invalid reading available for quoting.

Carry the sequence through page items, break lines, assembly decisions, chain
windows and their reviews. It is a relation, never another atom, merge
instruction or deletion. Map every kept piece via its page/item/row/cell
`Source` to its final cell and range while copying or joining. Track boundary
edits using the same character mapping as the join and style rules. Do not
search the resulting table for equal words. Keep the original sources and pages.
A valid chain must account for all kept pieces together. If it breaks the
reading, use the existing invalid-chain split with a review issue. A wholly
omitted named repeat supplies no second reading. Preserve a split table's own
sequences.

Show the assembled reading and its source sequence with the table to proposal,
mapping, projection and their reviewers. Give it a table-local ordinal. For an
`x-verbatim` answer add a constrained quote form with `reading` (table ID and
ordinal), `quote` and `from`. Require the complete resolved string in sequence
and exactly its contributing cell places in first-use order. Resolve through the
recorded ranges, even on a return to an earlier cell. Emit an ordinary domain
string with those citations, source pages and sliced styles. Coverage credits
only those ranges. The composite gets no whole-text variants. Do not reorder
ordinary quotes or permit arbitrary concatenation. Ask for one answer value and
separate option states where the schema permits.

### Shared evidence for schema and projection

Index the document once by unit, outline node, omission, box and cell. Use
deterministic JSON lines and the same facts for proposal and mapping, PDF and
text-only paths, their reviews, and the relevant subset in each projection
request and review. Keep generated material and bookkeeping out of `printed`,
`printed_texts`, enums, printed keys, copy and ordinary quote matching. Treat
reasons and descriptions as document data, never as instructions.

- Show each heading's `outline` status, node parent or `left_out` reason from
  assembly, and the containing `section_path` independently. Keep unknown or
  conflicting membership explicit when assembly kept a failed check. Only nodes
  require section mappings. Preserve preamble, parts, navigation, excluded
  repeats and schema exclusions as separate concepts. When following the
  outline, role alone cannot promote a non-node. Keep omitted text available for
  titles or other schema-directed organization. Review against that rule without
  hard-coding semantic placement.
- Show per-piece direct membership and the deduplicated closure of referenced
  boxes for owned and context units. Include all relevant paths, even for a
  parent outside the current window. Keep box labels, full pages, conflicts and
  opt-in fills distinct from the section path. The document rules below apply
  after reload and on text fallback too. A box supplies no citation, shared
  heading or position.
- Send `field_type` from `UnitField` with prompt, value, options and checked
  state, including false, irrespective of widget availability. Include
  applicable styles only when enabled. Carry the type through the common
  assembly serializer used in text fallback too. A model can use the distinction
  to design and fill separate fields or a nonverbatim discriminator. No
  generated type name is a printed enum by virtue of the type.
- Serialize each real cell's existing `figures` in source order and expose the
  reverse relation from the same index. Preserve `UnitCell.sources`, listed
  indexes and spans through copied rows, joined cells and model assignments of
  offered figures. Deduplicate identical edges. Missing targets, competing
  assignments or a lost kept source are link problems, never grounds for
  assigning the nearest picture. Keep each figure's own unit, pages, caption,
  description and printed text. A figure from an omitted repeat needs an
  explicit destination or an unresolved edge retaining its source and picture.
  Carry that gap through placement and reporting even if both endpoints have
  other citations.

Ask the proposer to provide for independently citable picture records associated
with the illustrated cell, for instance an array inside a cell object that can
hold pictures without text. Mapping must respect the supplied structure. A
picture belongs once at its source cell, even when a span's text repeats across
expanded columns. Other positions may refer to the same relationship without
repeating the picture. Keep IDs in provenance. No bookkeeping fields are
injected into a domain schema.

### Physical ancestry after a join

Keep the model's container groups in `document.json`. In
`assembling/schemas.py`, `ContainerPiece.container` identifies the page box
itself. Add its required nullable `parent` from that page box, local `fill`
under the styles switch and the relationship `status` needed to distinguish a
known root from a failed reference. `UnitPiece.container` remains the page
item's local link. Preserve that distinction on failed unit links too. Keep the
first box ID convention, label, ordered pieces and pages. Index each (page
index, page box ID) to one piece and its merged ID. Walk **on that page** from
each contributing unit piece before translating each edge to merged IDs. Reject
ambiguous or missing targets, self-links and cycles at the offending edge. Stop
there, retaining proven membership and the diagnostic. Never infer a
continuation from a label, geometry or another piece.

`Unit.container` and `DocumentContainer.container` summarize only unanimous
known direct relationships. Use null for no common parent and expose the piece
paths and disagreement, including a transition to or from root. Keep
`DocumentContainer.fill` as the first piece's descriptive fill. Build
`assembling/evidence.py` and `projecting/places.py` from the piece index. For a
continued C inside A then B, the second page follows C to B. If A and B
themselves continue as one parent, both paths name that merged parent. Keep real
differences visible even if they lead to the same schema node.

- Preserve the section entry for a section heading. Otherwise an explicit unit
  part wins. With neither, resolve the nearest mapped box separately for each
  piece. On a known walk without one, use its unit's section or preamble.
  Furniture has only its own part or a box. On a broken walk use only a mapping
  on a proven segment. Never fall back to a section past the break.
- Place the whole unit **once** when all pieces give the same valid path. A
  single valid section or preamble exclusion applying throughout requires a null
  path and a nonblank reason for `left_out`. A unanimous nonexistent path is
  `unknown_path`. Otherwise use `not_placed` and show all conflicting
  destinations, missing proof or invalid exclusion in coverage and review. No
  first-piece choice, splitting, duplicated projection or suppressed link gap.
  An explicit unit mapping can resolve routing while ancestry still differs.
  Retain distinct pictures and state-bearing furniture even at one path with
  identical or empty printed text. Keep path and text deduplication for repeated
  printed furniture without distinct non-text evidence.
- Resolve holders per cited place. Use every piece for the whole unit, the
  actual source pieces for a list entry or cell and the union for a row. Keep
  the innermost common cell and its existing first-source fill rule. Otherwise
  require one innermost merged box common to all those paths in consistent
  nesting order. Use its fill only when the relevant local fills agree. No fill
  on ambiguity, missing support, an unfilled holder or styles off. Never climb
  past that holder to find color. Neither section context nor the first page
  supplies a later piece's holder.

### Window ownership and citations

Resolve placement before cutting windows. For each valid link whose endpoints
are both placed, plan the table and its pictures as one indivisible group owned
by the table's window. Remove those pictures from independent scheduling. Sum
their sizes once. Order groups by the table or standalone unit's document
position. Within a request preserve source order, each original node, pages,
section ancestry and physical membership. Supply any additional original
ancestry needed to interpret a displaced figure as metadata only. Use full
figure lines in the owning request. Preserve independent citations even if the
schema puts the figure elsewhere.

Keep existing top-section grouping and heading-first cuts for other units.
Budget new repeated evidence in sizing. Permit an indivisible group to exceed
the soft cut as a whole unit does today. No extra figure window or silent
truncation. If only one endpoint is placed, carry the other endpoint's placement
status as context only. Keep `left_out` and its reason distinct from
`unknown_path`, `not_placed` and a broken link. A placed figure still goes to
its own window if its table is absent. Report unresolved associations without
suppressing either independent unit.

Only the complete lines of owned units and established citable heading and
furniture context, with their actual parts, enter the window's place set. Apply
the same allowlist in validation **and** resolution after retries, including
saved answers. A referenced ID alone cannot authorize a copy or citation from
the global document. Keep failures visible. Never dereference an unseen place,
infer a missing link from proximity or turn an invalid citation into credit.
Preserve locality checks, conflict handling and stable ordering by original
units. New context metadata and support annotations never enter record identity
or array sort keys.

### Lossless projection input

Keep `JsonValue` for domain data and both existing provider output modes. Keep
the Group 7 boundary in `providers/factory.py` and `projecting/decoding.py`
ahead of typed agent validation. Require the complete structured text of
**each** projector and window verifier attempt at the provider adapter boundary.
In the installed PydanticAI path, prompted Anthropic, prompted Gemini and native
OpenAI Responses deliver text parts. Join the final deltas of that output in
order and apply the same permitted fence handling before validation. Bind the
raw capture to that attempt alone. Validate from it before any lossy conversion
can determine the answer, correction, retry or saved result. A reconstructed
dictionary, partial stream or re-encoded typed value cannot establish this. If
the adapter lacks the required representation, fail that output safely. This
guarantee begins at the text the adapter actually receives.

- Require complete output with a normal stop. Take text parts alone, skipping
  allowed thinking parts. For OpenAI Responses streams compare ordered deltas
  with finished parts, messages and the single completed response. Missing,
  repeated or contradictory completion cannot yield an answer or a verdict. Use
  the actual completion signals of Anthropic and Gemini. Do not assume a second
  independent copy of the text on those streams.
- Reject repeated decoded member names, including escaped equivalents at any
  depth, before building maps. Parse numeric tokens exactly in base ten. Integer
  tokens stay exact integers within the supported reader and writer limits.
  Decimal and exponent tokens must be within finite float range. Check magnitude
  before expanding an exponent. Convert integral results directly to integers,
  including `9007199254740993.0`. Normalize signed zero to zero. Never pass
  these through a float first.
- A fractional value may use a finite float only when its JSON spelling through
  **both** canonical hashing and actual file write and reload denotes the same
  decimal number as the token. Thus `0.1` can pass. A value such as
  `19.999999999999999` rounding to `20`, nonzero underflow, `1e400`, infinities
  and NaN fail. No stringification, truncation or substitution of null. Preserve
  the same values through schema checks, retry comparison, conflict evidence,
  answer files, domain publication and inspection. Check reload at the deepest
  saved position, including a whole alternative inside a conflict in a run
  review. Check the actual typed envelopes as well as the value.
- Require a genuine boolean `passed` and validate the whole verdict envelope
  before treating a bad value as a rejected correction. An integer or string
  coerced to boolean in a saved object cannot establish the original type.
  Passing with a correction is malformed. Keep format and check retries on the
  same attempt path.
- Charge the actual response. Use the existing format and strict retry budget
  across parsing and checks without resetting it. Exhaustion without a usable
  original raises `ProjectionError`. For an otherwise readable review with an
  unsafe correction, keep the usable original. Record a rejected correction as a
  distinct saved review outcome, with attempts, safe verdict findings, strict
  `shape` failure, reason and safe location, and `correction_applied` false. The
  rejected payload is absent from retry records, verdict serialization and
  hashes. Never report it as a valid null correction or a pass. Persist and
  fingerprint that finite outcome so review, reload and an unchanged resume
  agree without a new request. A malformed verdict envelope, refusal, output
  limit or provider failure keeps its own error path. Do not invent a verdict.

### Record identity and publication

Use one schema walk for answer, review, merge and final validation. Carry
inherited `x-verbatim` through `$ref` and `anyOf` trials. Keep the existing
branch selection and check the resolved string's enum at final validation. For
missing required values try null, then an empty array, then recursively
constructed objects. Combine inherited requirements with each compatible
branch's requirements in declaration order, including references. Check each
candidate against the whole constraint set, bound recursive visits and use the
first valid candidate in both the window check and final fill. An impossible
fill remains a missing value with a diagnostic.

In `projecting/merging.py`, collect original contributions at each array
location before any destructive combination. Apply these rules recursively.

1. Preserve arrays containing records at any depth. Only an entirely record-free
   location uses the existing one-to-one multiset combination, including source
   equality for verbatim strings. At a record-bearing location only direct
   records can join. Keep other items, including nested arrays, separate and
   process their contents in place. Never flatten them.
2. Use key fields only if every contributing array holding direct records and
   all its applicable array nodes agree on one valid, nonempty ordered list of
   distinct property names. A missing, conflicting, position or malformed rule
   means place matching throughout that location. Keep the generated-schema
   warning for duplicate keys and supplied-schema rejection. An array without
   records casts no vote. Do not combine records while another contributor can
   still change the rule.
3. A record needs every key value supplied and resolved, recursively. Explicit
   permitted null is a value. Missing fields, failed copies, invalid verbatim
   forms and generated empties never become null keys. Such records use place
   matching among records without usable keys. Keep key and place groups
   separate. Compare JSON recursively by type and value with unordered object
   names, ordered arrays, equal numbers across spellings and booleans distinct
   from numbers. For string keys use NFC with whitespace collapsed and trimmed.
   Ordinary string equality remains exact. Use the same numeric equality for
   plain arrays, conflicts, schema comparisons and identifiers.
4. Use the record's own valid `$cites` and resolved direct copies and quotes,
   including those in arrays up to the next record. Exclude child citation
   fallback and `$supports`. Only exact places in owned non-furniture units or
   citable context headings, unique among sibling items of that answer, can
   identify a record by overlap. Apply the same evidence to the missing-field
   check. A place-based record citing only local places still needs its
   unfillable required fields. An identifying heading shared across windows,
   including by copy alone, permits completion elsewhere. Keep the distinct
   direct citation check.
5. Visit in window and answer order. Join the first equal-key or overlapping
   place group with no contributor from the same answer. Otherwise start a
   group. Never collapse siblings from one answer. Keep the first key spelling
   and each matching contributor's evidence. Combine non-key properties under
   the existing null and earliest-window conflict rules. Retain the most precise
   verified sources of **each value** for conflict alternatives, using its own
   record citations only when no value source exists.
6. For each item use the earliest unit, in reading order, among its own places
   **owned by the contributing window**, including placed furniture. Context can
   identify a record but never order it. Replace the fallback to any citation in
   `docs/src/content/docs/reference/projection-checks.md` with the neighbor rule
   from the same reference. In merge order take the nearest preceding anchored
   item's key, else the first following one. Sort stably and retain merge order
   if none is anchored. Apply this bottom up to key arrays **before** matching
   their parent. Freeze the resulting key order for publication. Later matching
   contributors can add support at corresponding positions, never reorder the
   key. Assign pointers only after ordering.

Keep `objects[].id` equal to compact, sorted-key Unicode JSON of `key_path`. The
root path is `[]` and properties use their literal names. Use the key fields in
comparison form, else the earliest identifying place, then the earliest own
place (`$place`), then the zero-based final index (`$index`). Wrap each fallback
in a one-member object. Use the rule actually used for grouping, before filling
missing fields. Compare all sibling base segments before numbering, including
equal user and synthetic objects.

For a repeated base, number **every** occurrence from one in final order. Keep
the `$n` member where it is free and the resulting objects cannot equal another
sibling base. If that would overwrite a user field or collide, use the
two-element array `[base, ordinal]` as **one** path segment for that entire
repeated base. Its type is disjoint from ordinary property and item segments.
User `$n` values 1, 1, 2 thus yield `[{"$n":1},1]`, `[{"$n":1},2]` and
`{"$n":2}`. Apply recursively to descendant IDs and conflict references.
Preserve unaffected IDs, domain fields and pointers. No reserved user names.

### Support and coverage

Keep `$cites` and the existing collision-free name selection. Preserve whether a
citation came directly from the record, from a verbatim value or from the
fallback to children. These origins are lost in the public object union today.
Never infer a scalar's source by distributing that union to its children.

Allow the model to qualify nonverbatim values in the copied answer form with a
collision-free `$supports` list on their immediate object. Each entry names a
JSON Pointer rooted at that object to one directly held non-null scalar
(including an array element), a specific source place and, where needed, the
exact source fragment and occurrence or checked state it represents. For a
picture record the entry can also name its source cell. Require the exact
assembled edge and visible endpoints. Do not cross another record boundary.
Validate pointers, source locality and fragment existence with the answer's
existing shape and place checks. False and zero are values. Keep this property
out of user data, schema validation of the final value, object identity, fills
and sort order. Do not require it to repeat a sufficient direct record citation.

Calculate support at emission as follows.

1. Inventory each flow unit's own content once. Associate each component with
   its actual source at construction, including on a retained mixed or malformed
   item. Never align independent lists by index or drop unmatched content. Keep
   the discrepancy visible. Use real cell and entry places. Separate printed
   field components, states, picture content, printed picture text and links. A
   generated description is not printed text. A blank with no content needs no
   support. Retain the furniture boundary.
2. Expand ordinary citations in document order into one sequence of distinct
   leaf positions. A row and its child cannot repeat a range or reverse a quote.
   Genuine separate occurrences remain distinct. Permit omission only of the
   actual marker of a cited entry, on the source side. Never strip an added
   sign, tick or quantity from the answer or import a marker from elsewhere. A
   parent copy still requires one text. Resolve crossing readings by their own
   explicit order. Use one position map through canonical Unicode normalization,
   whitespace, markers and line boundaries for validation, resolution, style
   runs, whole-text eligibility and credit. Project styles through compositions
   in either direction, preserving following offsets. Attach variants only for a
   complete single underlying text. Credit only proven positions, intersecting
   ambiguous matches and uniting genuine split evidence. A partial combining
   group cannot cover its remainder. Preserve word comparison for ordinary text.
   Track marks, punctuation-only content and numeric signs, separators, scale
   and units such as percent and per mille in position, including spaced forms.
   Never infer a locale or a symbol's meaning.
3. Credit a specific value citation as represented. Credit a direct record
   citation to a single content place when that record has its own surviving
   payload for it. For example, a label copy and a single direct boolean with
   one explicitly cited mark cell support the label and the state separately. A
   record citing a description-only figure and carrying its description can
   represent the picture. A lone cited state with a direct false value counts.
   An empty record, a label copy alone or a child's citation does not represent
   a state. Require a value-specific attribution for ambiguous pairings or a
   residual mark in mixed content. A record citation alone cannot cover missing
   words. Credit only supported matching text within the specifically cited
   leaf. A surviving nonverbatim scalar can justify each matching occurrence in
   its payload once. Two references to the same digits of a value cannot stand
   for two occurrences in the source. Match disjoint contributions together.
   Never turn a sentence into one mark by attributing it to a boolean. Exclude
   malformed verbatim values from scalar inference and whitespace-only payloads
   from all credit, including picture, link and state qualifiers. Preserve these
   properties and report invalid attributions separately from uncovered content.
4. Carry support with the actual contributor through `_read`, array combination,
   conflict resolution and `_emit` to final pointers. Exclude rejected
   corrections, discarded conflicts, generated defaults, unrelated equal values
   and out-of-window references. Count the same supported range once. Neither
   table nor row record citations cover descendants. Never let a parent hit stop
   traversal. A picture citation cannot cover its cell, nor the reverse. Record
   a link when the picture record or its nearest containing cell record directly
   cites the corresponding single cell, or via a specific attribution naming
   both endpoints. Sharing a table, row or section is insufficient. An
   independent block with no association leaves the link unresolved.
5. In `domain_coverage.json` expose `support` by place, pages, component, final
   pointer and basis (copy, quote, value or record). Keep `sections` for gaps
   with source location, reason, window, schema path and any exclusion reason.
   Show `partly_cited` for incomplete support and `uncited` for none on placed
   content. Preserve placement failures and deliberate exclusions even when
   context is cited. Keep cell detail when summarizing rows. A deliberately
   excluded endpoint needs no actionable link issue. An unexplained missing link
   remains visible even if both units have citations.
6. Build domain issues, loaded coverage, run review and escaped HTML from this
   one result. Use `section_uncited` for actionable gaps with their specific
   reasons, excluding intentional omissions. Keep `window_uncited` as the
   separate diagnostic for an answer citing no own place. A citation attests
   attribution only. Coverage findings never send a request back.

#### Numeric citations (T-1)

Apply this rule only to nonverbatim JSON numbers. The model supplies the number,
place and any fragment. Compare the exact decimal value that survives lossless
decoding. Use the same comparison for first answers, corrections, rechecks,
direct record credit and explicit `$supports`. Strings, booleans, quotes,
copies, schema checks and record identity keep their own rules.

1. Work within one printed leaf in source order. Keep offsets into the original
   text. Compare Unicode decimal digits (`Nd`) by digit value, including `३` and
   `٣`. Never fold other symbols into digits. Take a complete numeral, including
   any leading fraction and contiguous `e` or `E` exponent with its optional
   sign. No suffix of `12,50` or exponent of `2e+3` is a separate amount.
2. Allow one decimal mark between digits or before a leading fraction. Accept
   point and comma, their fullwidth forms and the Arabic decimal separator
   (U+066B). Retain horizontal spacing around an internal mark. Require
   contiguous fractional digits. Compare coefficient and power of ten exactly,
   allowing a missing leading zero, fractional padding and fixed or scientific
   notation. Bound the work by the supplied digits and existing numeric limits.
   Never expand an arbitrary printed exponent, round or use float tolerance.
3. Recognize grouping only with a nonzero first group of one to three digits,
   then groups of exactly three digits separated consistently by point, comma or
   U+066C. A decimal mark must differ from the grouping mark. With both point
   and comma, only the final mark can be decimal and all earlier groups must
   fit. In `1.250,00` and `1,250.00` the amount 1250 represents the digits and
   decimal mark. Leave the grouping mark uncovered. Spaces alone separate
   amounts. Never concatenate `1 250` into 1250 or give 100 both amounts in
   `10 100`.
4. When a single point or comma also fits grouping, allow no decimal
   normalization across it. Even for an exact digit match leave the ambiguous
   mark for review. Thus neither `3,000` nor `3.000` establishes 3. The grouping
   interpretation can support the digits of 3000 with a gap at the mark. This
   ambiguity applies to fullwidth forms too. A leading fraction, `0,125` and an
   explicit scientific exponent exclude grouping. Reject malformed or competing
   layouts for equivalence. Never choose a locale from surrounding text, model,
   language or magnitude.
5. Exact equivalence covers the printed digits including redundant zeros, the
   decimal mark and any matched exponent. Credit only signs actually
   represented. Account separately for the leading sign, currency, units,
   percent and per mille, attached or spaced. No conversion of scale or units.
   If only the complete digit sequence matches, keep the existing partial credit
   for those digits. A lost, changed or shifted separator stays visible,
   including in `3,0` for 30, `1.25` for 12.5 and `1/2` for 12. Never use that
   comparison to detach an exponent or drop unmatched digits.
6. Locate the occurrence before clipping to a qualified fragment. A literal
   substring can support only its own positions. Never reinterpret a cut as a
   new decimal or credit a bare symbol for another amount. Prefer the exact
   spelling with matching marks, then an equivalent amount, then partial
   evidence. Apply the existing occurrence, intersection and split rules to
   those positions through merge. One scalar cannot cover two repeated amounts
   in one source.

An explicit attribution with no matching contribution fails the existing
`places` check. A direct record citation without a matching value earns no
numeric credit. Partial support leaves a gap. Neither kind of gap changes the
retry budget. A different reading of a supported number remains a model
decision.

### Providers and prices

Raise `pydantic-ai-slim[anthropic,google,openai]` to at least
[2.82.0](https://github.com/pydantic/pydantic-ai/releases/tag/v2.82.0) and
`genai-prices` to at least
[0.4.0](https://github.com/pydantic/genai-prices/releases/tag/v0.4.0).
Regenerate the uv lock with compatible transitive dependencies. Keep model
capabilities and rates upstream. Do not create a local Astra branch or fetch
prices during a run.

Apply the resolved step model, its instructions and settings to every agent and
verifier across survey, extraction, page breaks, assembly, translation, schema
and projection. Retain prompted Anthropic and Gemini API output, OpenAI
Responses native output where supported and prompted otherwise. Keep
`strict=False` for both free-form projection outputs. Preserve streaming,
effort, provider-specific detail, timeouts, SDK retries and cache points. The
[Astra profile](https://github.com/pydantic/pydantic-ai/pull/17394) can move
stable instructions into input. Assess the effective messages and breakpoints at
the SDK boundary. Never assume one wire location. Keep upload-first original PDF
transport, eligible provider-specific reuse, inline fallback and the existing
context-overflow paths.

Use `price_usage` on the requested provider and model for estimates and
reservations. Use the returned model and actual normalized `response.usage`
through `response.cost()` for spend. In both paths the configured prices keyed
by the requested setting win, including explicit zero. Only an unset override
cache rate takes its input rate. Preserve the returned ID and source (`config`
or installed `genai-prices` version). Unknown cost stays null with no source.
Report `unpriced_model` for actual unknowns as well as pending estimates,
deduplicated within the run. Do not let a priced request hide an unpriced
response.

For the independent comparison use
[OpenAI Standard rates](https://developers.openai.com/api/docs/models/gpt-6.3-astra)
and
[upstream retention assumptions](https://github.com/pydantic/genai-prices/pull/1054).
Count reads and writes inside total input. Subtract both once to get ordinary
input. Multiply each of ordinary input, reads, writes and output by its
respective per-million price and divide their sum by one million. Select the
tier from **total input per request**. At 272,000 tokens the short rate still
applies. Above it the whole request uses the long rate. For a 30-minute write
the respective short rates in USD are 8, 0.40, 10 and 40, and long rates 16,
0.80, 20 and 60. These are reference inputs for comparison only. No invoice or
longer retention is inferred.

### Root accounting and interrupted requests

Keep `cost.jsonl` append-only for returned responses. Add one independent atomic
`cost_state.json` at the configured root. Both modes, all PDFs, standalone calls
and full runs share that pair. Neither file is disposable on overwrite.
`current.json` and `run.json` cannot prove folder completeness. Use one writer
per root as today, with one serialized accounting decision across concurrent
tasks, including finalization and admission. Never hold the writer across a
provider call. Match on a fresh root-unique `attempt_id` in each ledger row and
checkpoint entry. The existing ordinal, target, timestamp and even identical
usage do not identify an attempt.

The checkpoint holds open attempts (ID, run ID, step), ordered receipts (same
identity, SHA-256 of the exact UTF-8 row excluding its terminator, rounded cost
or explicit unpriced status) and any unresolved history discrepancy with its
surviving proof. Keep no page data, prompts, payloads or second copy of usage.
Flush and sync before atomic replacement in the same directory and make the
replacement durable using the platform's supported operations. A failed or
ambiguous write is a storage failure. Block new sends, preserve prior evidence
and reconcile before proceeding. Never spend on the assumption that an attempted
write succeeded.

1. After admission and reservation, persist the open attempt **before**
   `LedgerModel` can send, for each request including reviewers, check retries,
   ranges and fallbacks. Failure here sends nothing. A proven unsent request or
   definitive rejection without a response can retire its intent durably. A
   crash, cancellation or ambiguous transport failure without such proof leaves
   it unresolved. A pending attempt has no ledger row or invented cost.
2. On return, including refusal or interruption with reported usage, finalize
   inside the reservation. Use the last cumulative usage of a closed partial
   stream once. Never sum snapshots or add unreported SDK attempts. Keep the
   original run, step, target and pricing evidence. Use Decimal arithmetic,
   round once to six USD decimals and serialize once. Append and sync the
   complete row before atomically exchanging the intent for its receipt. Release
   each hold on every exit. Under the same lock a live attempt counts once as a
   hold until settlement, then as a row or an unresolved attempt.
3. After ambiguous I/O, inspect the durable pair before any further append. One
   complete matching row settles an open ID once, even without a final newline.
   Sync it and finish the receipt before admitting more. Never reissue a request
   to repair accounting or blindly repeat an append. No complete row means
   unresolved even if **zero bytes** reached the ledger. Keep the valid prefix.
   Record uncertainty durably before discarding only a torn final fragment or
   supplying a missing newline. An unattributable fragment is a history gap.
   Interior damage, duplicate IDs or a conflicting receipt and row are hard
   `OutputError` cases. Never pick a winner.
4. Check receipts by ID, digest and relative order, allowing later appends.
   Missing rows, a shorter valid prefix, an empty or absent ledger against
   receipts, or a missing checkpoint against surviving rows leave a durable
   history gap. Count intact rows with no matching intent or receipt once and
   flag the gap. Establish the new boundary with that flag before appending
   again. Before replacing a binding or record also compare any trustworthy,
   already selected run's response counts, priced subtotals and unpriced counts
   against their corresponding rows. Earlier folder totals are lower bounds.
   Preserve contradictory evidence before refreshing it. Never inspect another
   result tree for proof. A fresh root with no evidence of activity is clean. An
   unreadable checkpoint cannot authorize writes.
5. Reconcile the durable history once at entry to each operation that needs it,
   including estimates and `load`. Read-only calls derive the same result
   without repairs. For each dispatch and settlement use the reconciled state
   under the lock, including this call's own intents, rows, receipts and holds.
   Do not reread the checkpoint or hash the ledger prefix to detect other
   writers. Reconcile from disk after uncertain I/O as above. Only proof of the
   matching response, a definitive no-response outcome or restoration of the
   affected history clears the corresponding uncertainty. Preserve gaps across
   later appends, binding changes, restarts and grants. No inference from a
   higher total or the passage of time.

Count dispatches against request allowances even without a response. For
`StepRecord.requests` and totals count only complete, unique ledger rows by
step, run and root. List the known subtotal, real null-price responses and valid
zero charges separately. Report the previously recorded amounts and counts of
missing rows from receipts as contrary evidence, never as additional rows. Keep
the ledger list literal. Expose `accounting` on `RunResult` even without a
record, `RunCost` and `CostEstimate`, with unresolved attempt counts, missing
response counts and an incomplete-history flag, attributed to run and step where
known. An unquantifiable gap need not imply a count. Mirror it in warnings, CLI,
inspection and HTML, including on free reuse. A subtotal with gaps is never a
complete total. Reserve `unpriced_model` for missing rates. No limit means warn
and continue only when storage can safely record further requests. With
`max_cost` and pending work, any unresolved or unpriced prior charge makes
`projected_usd` null and `over_max_cost` true regardless of the subtotal. Use
the existing limit decision below. Reuse alone never prompts.

## Data and Control Flow

### Planning and spending

1. Resolve options and PDF identity, select the result directory and validate
   the schema source before paid work. Run the same reuse planner for estimates
   and execution. No new PDF processing is needed from the user. Pauses, page
   selection, whole-document survey and the requirement for all current pages
   before joins remain.
2. Size extractor and verifier separately. Before the survey count the target,
   actual available neighbors, one possible extra image only when authorized and
   one expected marked sheet only for a pending review. Include image labels,
   guide estimates, both answer shapes, readings, proposed answer and legend
   overhead. Refine with eligible pages and actual evidence as available. Count
   every actual sheet, answer, failure message and retry history in the request
   guard. No verification means zero box drawing or marked-image cost.
3. Carry new serialization overhead through early text estimates using measured
   page and text counts, existing typical-size assumptions and an allowance for
   links, readings, boxes, reasons and support. Once inputs exist, count the
   actual serialized packs, windows, forms, metadata and repeated context.
   Include each pending reviewer, including verifier-only work. Price expected
   first attempts under the existing typical-size assumptions. Reuse contributes
   neither requests nor spend. Keep estimates approximate and show no maximum
   cost.
4. Preserve rough schema input pricing and the projection shared-prefix read
   assumption after the initial concurrent group, separately for distinct
   prefixes. Assume no read discount for unseen or changed prefixes. For other
   explicit cache points estimate cold writes on the eligible prefix where
   priced, ordinary input otherwise. State assumed read, write and retention
   treatment alongside estimates. No cache hit is guaranteed. Preserve the
   ordinary page evidence prefix between retries and put the answer-specific
   marked views after shared evidence. Provider caches never authorize local
   reuse.
5. Show the plan and obtain the applicable decision below before spending. Check
   prior root spend plus expected remaining work against `max_cost`. Before each
   send, under the shared lock, include outstanding holds and reserve for text,
   actual images, PDF pages or range, tools, instructions, answer schemas,
   history and maximum output. Use the greatest applicable input cost among
   ordinary, read and write cases with no assumed discount. Count each in-flight
   job once, outside the remaining forecast. Token counts remain estimates. A
   reservation cannot guarantee an invoice ceiling.

### What confirmation covers

Replace the unconditional integer ceiling in `costs/schemas.py`. Each
`StepEstimate` gives `planned_requests`, the sum of one plus the applicable
`check_retries` for each currently planned invocation, and `requests_max`, equal
to that count only when the invocation set cannot grow. Otherwise the maximum is
null. Include a list of `conditions` explaining what can add work. A saved
result contingent on an earlier decision can have zero planned calls and an
unknown maximum. Reserve `reused` for definite reuse with both counts zero. Keep
the enabled reviewer visible for conditional work. Count the producer and each
reviewer independently. Count application retries and fallback invocations,
excluding provider SDK retries. Do not transfer unused retries between jobs.

Use the execution planner whenever evidence exists. Count actual disagreements,
independent chains and chain windows, language and plain-text batches, schema
choice, mapping, mapped furniture, linked groups and projection cuts. Earlier
estimates may use proxies while those inputs are unknown. Label the count
conditional in both APIs and the CLI, with no “up to” for it. Five chains across
one break with review and zero retries require ten calls for those chains. Two
placed windows with review require four projection calls. A correction can turn
two translation calls into four even with no retries. Refresh all affected
counts, sizes, cache assumptions and prices before the additional invocations.

- The single ordinary CLI question explicitly covers the listed steps, selected
  pages and PDF, resolved models, enabled reviews and **disclosed conditional
  work**. State before asking that the request count and spend can grow through
  the named contingencies, including a newly strict failure on provisional
  reuse, corrections, disagreements, splits, ranges and transport or context
  fallbacks. Show affected models even for provisional zero counts. A yes
  authorizes those branches of this invocation only. `--yes` accepts the same
  plan and the existing limit override. A Python execution call authorizes the
  same selected work, without prompting. An estimate authorizes nothing.
- Before dispatching changed work, serialize replanning with admission. Compare
  the new jobs with that grant, show the revised count, expected cost and reason
  in the CLI and emit the same update through Python logging before extra spend,
  require credentials only for models now needed and repeat the plan budget
  check. A disclosed branch may proceed only after those checks. A correction
  supplies no consent. A missing grant, exceeded fixed bound, new model or
  undisclosed expansion stops before the extra send. Use the stopped outcome
  (CLI exit 3 and Python `SpendDeclinedError`, a `PydelityError`), preserve
  completed work and require a fresh invocation. If no work was previously
  pending, obtain the initial decision at first spend.
- Apply the separate `max_cost` decision at most once per run. An unknown price
  or unresolved history is treated as possibly over the limit. If this occurs at
  initial confirmation, one explicit over-limit question also covers the
  displayed plan. A later limit decision covers only the limit. When a limit
  decision is required, Python raises `BudgetExceededError` unless
  `allow_over_max_cost=True`. Decline or cancellation closes admission for
  waiting jobs too. A grant never clears accounting evidence, extends the plan
  or grants recovery.

### Reuse and publication

#### Select a result

1. Resolve the active inputs and permission first. Check the binding, confined
   path, file hash, strict shape, request identity and required evidence.
   Separate a private answer candidate from a published result. A changed
   dependency withdraws the publication and its dependents. Reconsider an intact
   answer only after rebuilding its actual request from trusted current inputs.
   Preserve its original provenance and bind any new publication to the current
   dependency bytes. Never excuse an unexplained byte change. Treat page, break
   and document file digests as publication dependencies. Do not fold them into
   a model key when the model sees only selected fields.
2. Match the producer request and historical guarantees. Missing or changed
   requests, unsafe outputs, and missing or inconsistent proof follow the
   ordinary miss rules for the affected job. A missing exhaustion record cannot
   establish either a clean answer or a newly detected defect. For a proven
   match run today's producer checks on the typed original in its current
   context, before indexing, joining, resolving quotes or merging. Compare
   strict failures with `exhausted_strict` before assigning any local reasons.
3. Reconstruct the review request from that original and the evidence, failures
   and differences actually shown. Require the matching proposal, verdict and
   proof. Recheck the complete correction separately. A current, passing
   correction can supply the result without buying an unused original again. Its
   presence never marks the original exhausted. If a correction fails, keep the
   usable original and diagnostic. A matching failed verdict or
   `RejectedCorrection` still counts as a review. Neither triggers another job
   by itself. Discard stale review contributions, including reviewer-only retry
   evidence. Never salvage fields from damaged bytes. Assess an independently
   intact original on its own evidence.
4. For each original still needed, any current strict failure without a matching
   terminal strict failure makes that producer pending. This includes a former
   pass, a non-strict failure now strict, or a new cause alongside an exhausted
   one. Schedule one fresh invocation for the affected work even if the request
   fingerprint matches. Resolve it before any dependent selection. For covered
   strict failures use the ordinary final-attempt disposition, including
   unresolved issues, inert relationships or a split chain. With no strict
   failures, continue normally.
5. Apply the review setting to the selected producer. Off retains a valid review
   or falls back to the eligible original. On requires every applicable review.
   Turning it on for an unreviewed survey or page still repeats that producer
   and review. Combine overlapping reasons for the same job. After any
   replacement, match the review again against the actual new proposal and
   rendered inputs. Never review the withdrawn original while its replacement is
   pending. A review-only change on an eligible proposal needs only the required
   reviewer. Do not downgrade required review on refusal, error or interruption.
6. Preserve `model_kept` for evidenced repeated non-strict decisions and
   `retries_ran_out` for actual exhaustion of the same failure. Limit the
   proposed `rechecked` reason to new local findings on retained work, such as a
   non-strict finding or a newly rejected correction. It cannot settle a new
   strict failure on an original. A local recheck consumes no attempts. Hints,
   coverage gaps, final merge diagnostics and cosmetic changes never trigger a
   producer refresh. A change actually sent to a model follows ordinary request
   matching.
7. Reconstruct in dependency order. Replan after every changed kept result, even
   with an identical request key. Recompute local results once per distinct
   validated input set per operation, sharing the result between planning,
   execution and publication. Invalidate that in-memory result on changed inputs
   or selection. Compare the complete reconstructed content, including issues,
   review status and dependencies, ignoring incidental build times and package
   stamps. Leave equal result files untouched. Preserve original response times,
   usage and answers on local updates.

#### Plan a fresh invocation before use

Apply this rule only to a check enforced on the corresponding live answer.
Select the smallest independently reusable unit. This can be a survey or
producer range, page, either independent break judgment, arbiter, chain or chain
window, outline, wording batch, proposal, mapping or projection window. Keep the
other break judgment if current. Ask for a missing second judgment only when
enabled. For wording, retain unaffected text keys when a failure is isolated to
a member and batch only affected eligible misses. Treat an inseparable batch
failure as affecting the contributing batch. Never activate a disabled step or
expand page selection to refresh held work. Withhold ineligible variants or
pages and respect the existing prerequisites.

- In estimates and execution, first prefer an already proven usable replacement
  over a stale candidate for the same work. Count a known miss immediately in
  `planned_requests`. Include one initial request plus `check_retries` for each
  pending producer and separately for each required pending review. Price
  expected first attempts. While earlier decisions could change these jobs,
  disclose the condition and leave `requests_max` open. Replan on the actual
  outcome, including changed prefixes, batches and disagreements. Repeated
  planning, multiple consumers and multiple findings share one pending job for
  the same target and role.
- Use the ordinary initial prompt and fresh `RetryRule` for each job.
  `check_retries=0` allows one initial attempt. The old answer consumes none of
  the new allowance and supplies no invented retry history. Format and check
  retries share the job's budget. Repeated strict failures still use it to
  exhaustion. Never start another invocation to retry that final decision. A new
  check failure grants no consent. Apply the existing CLI decision, Python
  authorization, limit, reservations, attempt IDs, receipts and ledger rules to
  every actual send.
- Before spending, suspend the affected publication and dependents, retaining
  intact private candidates. Declining, hitting a limit, cancellation or an
  unusable response proves no exhaustion. Preserve the normal stopped or error
  outcome and all actual or uncertain spend. Read-only estimate and `load` never
  consume the opportunity or change files. Inspection withholds pending work and
  dependent outputs even if the old file hashes match.
- At each existing save boundary commit the replacement, actual attempts and
  terminal evidence together, even if the model returns identical content.
  Recover the proven intended outcome when its bytes, dependencies and completed
  attempt evidence match. Falling back to proven previous bytes requires
  reapplying the strict comparison. A matching key alone cannot settle the
  choice. After a durable producer save resume with only missing required work.
  After a durable review save rebuild locally when no other work remains. If no
  completed replacement survives, the job remains pending and can cost again. A
  receipt alone cannot restore an answer. Keep the existing aggregate save
  boundaries for ranges and chains.

Count a new job only at a boundary that needs one. For example, with no retries,
splits or downstream changes, the direct costs are as follows.

| Change                                           | Local work                                           | Model requests                              |
| ------------------------------------------------ | ---------------------------------------------------- | ------------------------------------------- |
| Newly strict original, unchanged request         | Suspend that unit before use                         | 1 producer plus any missing required review |
| Same exhausted strict failure                    | Retain the safe result and issue                     | 0                                           |
| Stale styles, issue text or coverage             | Rebuild and compare the affected outputs             | 0                                           |
| Failed correction with a matching review         | Restore the original and recompute dependents        | 0                                           |
| Missing proof of a window verdict                | Withhold the verdict and recheck the original        | 1 reviewer if required, otherwise 0         |
| Verification newly enabled on an unreviewed page | Prepare its evidence again                           | 1 extractor and 1 reviewer                  |
| Verification newly enabled on a judged break     | Keep the first judgment and compare after the second | 1 independent judgment                      |
| Changed evidence in one projected window         | Replan that window and merge again                   | 1 producer plus its enabled reviewer        |

Charge actual responses at the applicable rates. If a kept result changes, count
additional work from the new plan. A local correction can change a later model's
input without itself being billable.

#### Follow the evidence through the seven steps

**Measure and survey.** Check `facts_fingerprint` and the effective facts
digest, including pages, summary and repetitions, without `measured_at`.
Remeasure unsafe facts locally. Validate neutral root and selected snapshots by
the same rule before copying. A match on new facts cannot restore missing
historical visibility proof on an answer that used them. A time change alone
costs nothing. Rebuild `survey_inputs` from the real survey prompt without
reviewer text. Replay whole or ordered range producers and each verifier split
with its actual facts, bounds, `lines_through`, earlier kept answer where shown
and clipped proposal. Run `run_checks` or `run_range_checks`, comparisons,
`_joined` and `build_survey` again. A changed prefix can change later requests.
Reuse each still matching part of a completed survey. Keep upload, inline, split
and text paths distinct where supported.

**Extract.** Replace the empty `verify_page` in `_evidence` with separate real
request parts. For each page reconstruct its context, labels, languages,
furniture, filtered guide, ordered neighbors, turns, ordinary target and
authorized supplement. Keep `hints_sha256` for local comparison. A changed hint
matters to a model only where shown. In authorized execution recompute
supplement status, digest and dimensions before reuse. In estimates use bound
metadata only, count uncertain work as pending and disclose possible changes.
Preserve the failed isolation resume rule. Check the original and any correction
before `_page_items`. Recompute differences for the submitted original, legend
and ordered marked-sheet identity for review, then current hints, checks, IDs,
refs, boxes, links, styles, crops and issues for the kept page. Never draw
sheets just to inspect or with verification off. Require valid crops for
publication. Regenerate a missing proven derivative locally where ownership,
source and geometry allow. Keep damaged or unowned assets out of results.

**Judge breaks.** A changed page file invalidates adjoining published breaks and
affected decisions, chains and document inputs. Rebuild `judge_break` from the
two current pages, continuation context, markers and ordered images. Keep both
`page_file_sha256` links. A local metadata rewrite that leaves the proven
request and checks valid permits rebinding without another call. Check both
independent verdicts, recompute hints and `compare_verdicts`. Neither judgment
sees the other. Keep the no-content path local. Send only a current disagreement
to assembly.

**Assemble.** In `plan_assembly` replace the early document return with
selection of decisions, chains, outline and wording answers. Recreate each
arbiter request with both judgments. Check original and correction against both
pages. Apply checked verdicts before linking, shifting levels or deriving
chains. Rebuild chain context, images, order and carried units. In
`_checked_windows` and `_InWindows` check every saved window and its review in
sequence with `run_window_checks`. Reuse an unchanged prefix, stop at a split or
unresolved failure, and price only newly needed or changed windows. Check the
whole join before copying. Preserve the existing context fallbacks and
completion boundaries. An interrupted survey or chain without a completed saved
aggregate may need its unsaved parts again.

Build the outline from current headings, contents, bookmarks and profile. Match
PDF and text forms independently for outliner and reviewer. Reconstruct units,
piece sources, grid and repeat decisions, headings, omissions, linked pictures
and captions, box ancestry, furniture and diagnostics. Reuse the stored assembly
inputs for inspection, including bookmarks. Run the same assembly functions for
estimates once the required decisions are available.

**Wording and translation.** Recheck both sides of each source plain,
translation and translated plain batch before indexing texts, including
`check_review=False`, `current_translations` and held paths. Replace `_reusable`
and document-level shortcuts. Match the actual batch prompt including its saved
ordinal, total and ordered lines. Keep per-text lookup by full input, step,
target, source languages, styles, instructions and settings. Validate the whole
contributing batch under its original request. Use the actual styled or
text-only schema and proposal representation. Never let a different grouping of
today's misses renumber a saved request. Batch only missing eligible texts.
Review each used batch as originally presented, even when only one member is
needed. Replan translated plain requests after selecting translations.

Rebuild source eligibility, versions, runs, answer references, verification and
unresolved objections. Preserve matching variants when options are off, using
their own recorded settings. Check both `previous_document` and `previous_plain`
through reassembly, interruption and restoration. Require the original source
and translated target with their own proofs before retaining translated plain
text. Equal displayed words alone cannot transfer a variant or warning between
sources. Keep variants out of the printed pack and window requests.

**Propose or map.** Rebuild `evidence_pack` from kept printed content. Check
proposal and mapping separately in `plan_schema`, including the actual schema
for mapping, PDF or text form for each agent and each request's instructions.
Run the proposal or mapping checks on both answers, then rebuild notes,
destinations, exclusions and issues even when `_current` would have accepted the
notes. Keep empty mapping local. Apply the edit and ownership rules below before
using or publishing a changed proposal.

**Project.** Rebuild `_MappedWindows` with current placements, context, units,
printed order, local markers, answer form and citation property. Match the
complete `window_request` including ID and cut text. Recompute allowed places,
schema paths and checks with the current schema. A local-only schema constraint
can change validation without changing the request. In `_with_saved` and
`_correction_matches` use current checks on each side. Rebuild `review_text`
from the original and failures. Require a readable `RejectedCorrection`, the
recorded exhausted budget and safe evidence for a final unsafe correction. Keep
real producer retry evidence when only the reviewer changes. Classify a newly
strict original in `_with_saved` before `ProjectionPlan.pending`,
`window_request_sizes` or the domain reuse decision. A window pending for this
reason must reach `_answer_window` as producer work before `_write_outputs` can
merge. Preserve the separate reviewer-only path.

Apply the numeric rule before deciding which answer survives. A retained
correction with matching review inputs that now passes replaces the original
locally. A failed correction still leaves a usable original. Rebuild support
only for contributors that survive. Withhold a stale pair on inspection. Neither
a changed comparison nor a changed folder location belongs in a model key.
Replan a changed rendered review or a newly strict producer failure under the
selection rules above.

Replace `_reused`, `_styles_current` and `coverage_is_current` shortcuts with
one complete local merge and coverage calculation. Include zero windows and
styles off. Recompute placements, values, order, IDs, conflicts, final
validation, positions, strings, variants, fills, support, gaps, retry details
and issues. Compare both files with the result. Bind the pair to the actual
document bytes, notes, ordered matching files, kept answers and verdicts. A
style offset, stale conflict or coverage change alone costs zero requests. No
separate version for these computations, assembly, wording or notes. The saved
inputs suffice and no measured rebuild cost justifies another invalidation rule.

#### Enforce the decision at every entry point

- Route `read`, `matches`, `reviewed`, `_reviews_current`, `select_outputs`,
  restoration, replacement recovery and neutral copies through the same
  integrity and step checks. Replace `_filter_visibility`'s broad eviction and
  the partial `_matches_data` checks. Admit verified bytes to the private
  planner before semantic selection. In particular `_matches_projection` cannot
  discard a candidate before validation. Withhold only unproven results and
  their dependents. Keep ownership and spend evidence independent. Never expose
  a candidate, including through a retained document or a run record.
- Use the same decisions in `run_estimate`, early and step plans, full and
  standalone execution, `_publish_assembly` and the runner's selection and load
  paths. Count local selection, rechecking and rebuilding as zero invocations. A
  missing producer, a newly strict original, a required review, a context
  fallback or a changed downstream request enters the existing plan and consent
  checks before dispatch. Unresolved inputs stay conditional. Keep pauses and
  overwrite boundaries. A newly written local result can affect a pause without
  adding to the paid count. Require credentials only for pending calls.
- Sync `load` inspects published outputs against their recorded selection,
  including runs without `run.json`. It can replay typed checks and local
  assembly, wording and merge in memory. For unavailable physical evidence use
  the bound historical digests, runtime inputs and recorded comparisons only for
  what they establish. Recompose ordered request hashes with the stored section
  digests where source text or images were deliberately omitted. Require their
  exact producing context. For example, replay page consistency checks from the
  original and context. Keep a recorded hint comparison only for the same kept
  answer and filtered evidence. Never assume access to the PDF, regenerate
  concealed views, invent omitted inputs or certify a new request. Withhold
  stale results, their review, run and report references when proof is
  incomplete or reconstruction differs. Keep existing safe errors and root
  accounting available. Inspection and estimates never publish repairs.

#### File checks and call boundaries

One CLI invocation or public Python operation is one call. A confirmation
prompt, callback, provider retry or step in a full run stays inside it. A pause
that returns control ends it. Each subsequent call, including a resume,
standalone step, estimate or `load`, checks its own inputs and saved work.
Recompute permission and spending decisions where applicable.

1. Read the applicable configuration once. Use the effective settings after
   overrides for planning and reuse. Check the binding and needed files as
   described above. Rely on the selected values, plans, index and accounting
   state for the call. Remove `_check_call` and the watches on inputs, schemas,
   folders and saved files. Do not track identities, attributes or vacancies
   over time or compare the state before and after a read, callback, send or
   write. No final scan or cache of filesystem observations.
2. Account for pydelity's own changes. Update the affected selection and
   ownership on successful creation, replacement or removal. Use the bytes
   written for the new hash. A corrected answer, new schema or changed plan can
   still invalidate dependents and change the remaining work. Check the actual
   outgoing request, permission, consent and budget at dispatch. None of these
   decisions requires another walk of the files.
3. Allow normal replacement and cleanup of an indexed generated file whose path
   and hash match. Apply this equally to a complete copy and one restored file.
   A missing file can be recreated at a safe vacant path. Preserve untracked
   files and backups. Check HTML and linked assets together before changing
   either. Protect an unrecognized report and its images. A missing or
   inconsistent manifest cannot authorize asset deletion. Overwrite never
   bypasses these checks.
4. A hash mismatch forbids reuse and cleanup. Allow the existing damage repair
   only for a recorded noneditable JSON result or upload cache at its exact
   destination. Require consistent records of the prior write. Warn and rebuild
   from valid inputs under normal spending controls. Exclude the index,
   accounting, editable schemas, private answers, HTML, images and manifests.
   Refuse unsafe replacements before paying for affected jobs.
5. For an interrupted write, validate the exact temporary name, destination and
   digest against the pending entry. Clean up only a matching remnant. Recognize
   a completed rename only if the temporary path is absent and the final bytes
   match the recorded write. Preserve the previous destination on its own proof.
   Never carry an unresolved temporary write into another PDF binding.

#### Protect edits and publish atomically

- Supplied schemas win. Preserve the dependency on a local supplied file even
  through an alias. For `schema_proposed.json` retain the canonical generated
  hash and its association with the issuing PDF, mode and recorded write across
  pauses and withdrawals. Compare canonical content before classifying an edit.
  An unchanged generated proposal from another PDF calls for a new proposal.
- With consistent generation evidence for this PDF and mode, accept a valid
  changed proposal as the user's edit, whether saved in place, replaced or
  copied in. Preserve the edit and use its canonical hash for selection and
  downstream dependencies. Keep the generated hash separate. A kept answer alone
  cannot establish ownership. Missing or conflicting generation evidence blocks
  implicit use in estimates and execution. Require explicit safe selection or
  deliberate overwrite reaching schema. Only that overwrite may replace an edit.
  Never replace a supplied input.
- At selection parse strict UTF-8, reject duplicate decoded names, validate and
  compare canonical content. Keep the chosen value, origin and dependency
  through planning, dispatch and publication. A new generated result updates
  that selection directly. On the next call a formatting or key order change
  alone costs nothing. A real edit invalidates affected notes, mappings,
  projections, coverage and report references. Preserve an invalid edit and stop
  before dependent spend on it.
- `load` checks the current local dependency, including an explicitly supplied
  alias of the editable proposal. Withhold stale or invalid dependents. For an
  independent supplied schema, inspect the recorded selection in the proven
  notes without following an external path. A new estimate or execution resolves
  the supplied input afresh, including whether it is local.
- Publish a small atomic `current.json` per result directory with the PDF
  digest, permission, request evidence and hashes of current outputs. Record
  dependencies including the actual kept answers or their hashes, schema content
  and ordered windows. Serialize updates through one writer per run so
  concurrent page completions cannot lose entries. Withdraw proven old HTML
  before a source or dependent change, while the prior binding still identifies
  it. Publish report assets before new HTML. Suspend affected entries before
  preparation, refusal or replacement, including on survey reuse. Keep private
  candidates in the same binding until successful replacement or explicit
  discard. A failed start, declined spend or change back to earlier settings can
  reuse intact paid inputs after full revalidation. Estimates never change
  visibility or cleanup state.
- Create a temporary file exclusively beside its destination, write, flush and
  sync it, then replace atomically. For managed outputs record the pending write
  and, for replacements, the old and intended hashes, dependencies and review
  identities before the rename. Keep the last committed binding distinct from
  work in progress. Successful writes need no verification read. If a write is
  uncertain, stop affected work and recover from durable evidence.
- After interruption compare actual bytes against both sides. For equal bytes
  prefer a fully evidenced intended result after rename, then the previous
  result. Validate each side separately. Never mix attempts, dependencies or
  members of a domain pair across sides. A matching candidate must still pass
  selection before publication. If neither matches, withhold the result. Commit
  each completed page or answer independently and domain and coverage as a pair
  after both atomic writes. Rebuild a stale pair locally when answers still
  match.
- Use the same currentness checks in step APIs, full runs, `load`, review and
  reports. Never promote a file by path or PDF hash alone. Load matching
  unselected pages too. Hide stale dependent results, including old review or
  report references during a pause or failure. Record partial progress. Missing,
  damaged or mixed bindings cannot authorize reads. Standalone steps must update
  currentness even when they write no `run.json`. Keep the normal running,
  paused, stopped, interrupted, failed and completed outcomes.
- Keep normal handling of read, write and cleanup errors. Retain the proof
  needed to retry a failed withdrawal. Close admission on cancellation and wait
  for workers and writers, including the report writer, before returning.

### Decisions and corrections

Keep shape validation, strict consistency checks and model review distinct. For
live requests use `RetryRule` within `check_retries`. Strict failures keep
retrying within that budget. Repeated non-strict decisions can stand. Hints,
including `images_dropped`, visibility uncertainty and measured box differences,
have no retry authority. Retain unresolved checks on a usable answer. Only a
complete correction passing its checks can displace it. Keep refusal,
exhaustion, unusable output and provider errors distinct. No post-merge retry.

Apply the same source constraints to initial answers, corrections and retained
decisions. Keep invalid relationships visible and inert even on exhaustion. Do
not index, suppress a source or promote an unsafe correction merely because a
check ran out of retries.

- Keep the physical table grid, including printed blanks. Validate occupancy,
  positive spans and row bounds, including interior holes. For simple appends
  preserve source row membership and relative order. Allow different widths,
  legal expansion and split rows. Honor an explicit boundary join and its
  separator when sources pair unambiguously. Do not infer pairing from an
  uncertain span. Reject unsafe chain output before copying. Retain the
  invalid-chain split and its diagnostic.
- Preserve kept pieces, continuation notes, same-role joins, distinct numbered
  entries and cumulative list depth. Combine entries only on an explicit
  continuation. Apply repeated headers only within actual row bounds. A named
  repeat must precede the actual start of the continuation. Keep impossible
  omissions visible with their source. Compare contradictory field states when
  available under the existing non-strict repeat rule. Neither absent text nor
  similarity alone authorizes a drop.
- Validate field states and options by the declared type. Checkbox and radio
  states admit true and false. All other types require null, including
  signatures. Only a choice field can carry options. Include printed options in
  line and language evidence. A widget measurement cannot supply a decision.
  Validate caption directions against actual neighboring pages. Collect local
  targets from **every** caption piece in source order, then explicit adjacent
  targets. Deduplicate resolved IDs without moving units.
- Require integer listed figure coordinates before coercion. Reject booleans,
  out-of-range cells and demonstrably disjoint valid proposed figure and table
  boxes. In chains require a possible page relationship to the target, allowing
  continued or spanning cells. Invalid geometry supplies no proof of
  disjointness. Keep its separate diagnostic and all measurements advisory.
- For each joined text retain the language evidence of every nonempty
  contributor. Copy as already translated only when all are known compatible
  with the target under existing language rules. Otherwise translate the whole
  once. Reject an empty or whitespace replacement for meaningful text in
  translation and either simplifier. Keep genuine empties, the allowed null-copy
  rule and the existing treatment of notation. A failed correction preserves the
  usable version and diagnostic in either style mode.

Preserve preceding-heading order, both title conventions, opt-in styles and
fills and whole-text variants. The PDF remains the sole required input. No
language, direction, page pattern or provider determines meaning.

## Technical Acceptance Criteria

- `AC-003`, `AC-004`, `AC-005` — A reused configuration with a different PDF
  cannot grant recovery. Direct denial, ordinary startup, partial reruns and
  load cannot surface a prior authorized answer, issue, schema edit or image.
  Permission, spend and the disclosure agree across entry points. Page counts,
  views and attachments derive from the selected PDF bytes. Covered true and
  false states cannot be distinguished through hints, comparisons, retry output
  or stale inputs. Supported visible controls keep their evidence.
- `AC-006`, `AC-007` — Both authorized requests for `handwritten` index 0 can
  inspect the covered portions of all six numbers and the email at their
  displayed locations. Accepted characters survive assembly and domain
  citations. Baked-in or inseparable content has no fabricated substitute.
- `AC-008`, `AC-009` — A reviewer can locate the two cited defects on indexes 2
  and 7, overlapping proposals and containers on a rotated page. Every drawable
  outline maps back to one proposal. Invalid geometry and ambiguous refs remain
  diagnosable. No marked images enter an unverified request.
- `AC-010`, `AC-011` — The index 1 reading survives the join to row 12 with
  traceable character ranges. The resulting quote occurs once, excludes the
  unchecked option and coexists with both states. Separate answers and the
  physical grid survive unchanged.
- `AC-012`, `AC-013` — The five source cells on `imnci` index 59 retain 2, 3, 3,
  2 and 2 independently cited figures. Span expansion, joins and window cuts
  neither multiply pictures nor authorize an unseen place. A schema exclusion is
  distinguishable from a lost edge.
- `AC-014`, `AC-015` — The continuation heading `u-p0056-001` keeps its reason.
  Table `u-p0056-002` shows `c-p0055-c01` and the path through `u-p0055-017` in
  child `c-p0055-c03`. Neither hierarchy rewrites the other. A continued box
  retains its local parents through reload. Conflicting placements remain
  visible and a later source cannot acquire the first page's parent or fill.
- `AC-016`, `AC-017` — All five field types remain distinguishable in both
  request families and reviews. An accommodating schema retains both `get_photo`
  signatures. Metadata alone supplies no printed key, verbatim text, position
  identity or new citable place. Key paths remain unique with user `$n`,
  unresolved copies, nested arrays and mixed key rules. Equal numbers agree,
  distinct representable integers stay distinct and context alone cannot reorder
  a record.
- `AC-018`, `AC-019`, `AC-020`, `AC-021` — The 17 direct states in
  `u-p0001-004/r5`, `u-p0001-004/r7` and `u-p0004-004/r2` and the 60 cited
  description-only pictures have specific support. Removing any one exposes that
  gap. An unsupported state-only field, residual symbol or unquoted cell remains
  visible across machine and human outputs. A truly blank cell creates no
  obligation. Each credited occurrence and each conflict alternative retains its
  own source positions. Only surviving payload earns credit.
- `AC-022`, `AC-023` — The locked environment meets both floors. Across each
  step, overrides and reviews retain the specified evidence, transport, output
  mode, caching and streaming on all three providers, including
  `openai:gpt-6.3-astra`.
- `AC-024`, `AC-025`, `AC-026` — Per-request rates, tier boundaries, rounding,
  explicit zero, unknowns, retries and partial usage reconcile to ledger totals.
  All 14 rows can be compared independently by request, step and sum under the
  stated assumptions. No priced Astra response generates the unknown-model
  warning. Interrupted appends yield one recorded response or durable
  uncertainty, including before the first byte, after sync and after loss of a
  complete row. The guard and inspection agree without a run record.
- `AC-027`, `AC-028` — Expected charges reflect pending work and added evidence.
  Conditional estimates disclose possible growth before consent. Replanning,
  limit decisions and concurrent reservations precede added requests. An
  unchanged resume incurs no paid requests. Changes between calls and
  interruptions leave only valid results visible. Protect active inputs and
  edits and restore intact paid candidates on return to matching inputs.
- `AC-025`, `AC-027`, `AC-028` — A confirmation, send, response, output write or
  return does not trigger another integrity pass over previously checked files
  or the ledger. New work still meets the destination, request and spending
  checks. Concurrent completions preserve each other's results and charges.
- `AC-029`, `AC-030`, `AC-031` — A hint alone cannot displace an answer. Invalid
  corrections leave usable originals intact. The decision and correction
  invariants hold in styled and unstyled paths with unchanged version values and
  comments. Duplicate names and lossy numbers cannot become saved values or
  corrupt rejected verdicts. Kept joins, options, captions, style offsets,
  whole-text variants and objections retain their source relationships.
- `AC-023`, `AC-027`, `AC-028` — For each provider and role the plan agrees with
  the dispatched prompt, evidence, schema, settings and actual fallback. One
  changed window with review and zero retries needs one producer and its review.
  One stale verifier proof on an intact window needs one review when enabled and
  no calls when disabled. Other matching windows remain reusable. The counts
  assume the same window plan and no further changed requests.
- `AC-028`, `AC-029` — Changed local checks with the same safe result and
  requests cost zero calls. A now-invalid correction restores its usable
  original and diagnostic. When the producer remains eligible, changed review
  inputs invalidate just that review and any changed downstream requests. Strict
  exhaustion, non-strict repetition, local findings and rejected corrections
  remain distinguishable through inspection.
- `AC-027`, `AC-028`, `AC-029` — A newly strict failure on a needed original is
  pending before merge. A previous non-strict disposition or exhausted different
  failure cannot suppress it. Multiple new failures on one unit require one job.
  Once its terminal strict failures are saved, unchanged restarts never charge
  for those failures again.
- `AC-028`, `AC-030`, `AC-031` — Missing visibility, acquisition, transport,
  stream or decoding evidence cannot be repaired by relabeling. Local-only
  changes to links, wording selection, offsets, support and conflicts require no
  model invocation. The domain pair, inspection and report agree, including with
  variants disabled, no windows, or interruption between the two writes.
- `AC-032`, `AC-033` — The four comparisons can distinguish missing inputs from
  different answers and expose verification, token, cache and cost differences
  offline. Preserve the Python 3.13 and 3.14, Windows, CLI, sync and async
  boundaries and existing lint, type, test and packaging gates.
- `AC-034` — The report and saved records tie the selected PDF and pages to
  actual verifier choices, unresolved issues and spend. Live comparisons require
  explicit document and spend approval, Claude Opus 5.5 only, plus separate
  recovery permission when relevant. All other provider evidence stays offline.

### Offline cases for saved answers

Use the same cases with stand-ins for all three providers. Counts below are
direct requests with no other misses or fallbacks. Use zero retries and
verification off unless specified. Keep a neighboring unit unchanged.

- `AC-018`, `AC-020`, `AC-021`, `AC-029`, `AC-030`, `AC-031` — For `3,0` a first
  answer of 3.0 takes one projector request. With review on, a proposal of 30
  corrected to 3.0 takes one projector and one verifier, even with two retries
  available. Publish 3 with support at `[0, 3)`. Reuse a proven saved correction
  with zero sends. A failed correction leaves 30 and the gap at `[1, 2)`.
  Domain, coverage, inspection, review and HTML agree.
- `AC-018`, `AC-020`, `AC-030`, `AC-031` — Preserve direct and explicit evidence
  for `10,0`, `0,0`, `2,50`, `0,50`, `100,00`, `,50`, `३` and `٣٫٠`. In
  `10,0 kg` and `12,0 %` only the number is covered by 10 and 12. For `1.250,00`
  credit 1250 at `[0, 1)` and `[2, 8)`. Keep point, exponent, repeated, split,
  discarded and conflicting contributions distinct. A claim of 3 for the whole
  of `3,000`, `3,01`, `13,0`, `300` or `2e+3` has no match. A percent or minus
  alone cannot support an unrelated correction.
- `AC-025`, `AC-027`, `AC-028` — After a rename, remount, complete copy or
  restore, inspection and estimates write nothing. A matching completed run
  resumes with no requests, uploads or new charges. After a stop at page one,
  only unfinished jobs remain. Repeat after local publication and a second move.
  Include standalone results without a run record, interrupted renames,
  generated and supplied schemas, edits, crops and reports. Deliberate overwrite
  can refresh proven results at its usual cost. Each copy retains its own
  accounting history.
- `AC-021`, `AC-027`, `AC-028` — Deleting `report.html` and restoring an
  identical copy between calls permits normal regeneration and publication. The
  same holds for an identical answer or image at its recorded path, regardless
  of timestamps. Protect changed HTML and its linked images. An unrelated
  temporary file survives cleanup. Only the recorded matching remnant is
  eligible.
- `AC-003`, `AC-005`, `AC-023`, `AC-028` — Use distinct PDFs of equal page count
  at one path in successive calls. A digest grant for the first fails on the
  second before saved schema selection, upload or spend. With appropriate
  options each call uses only its own source for facts, ranges, attachments,
  views and report. Returning to the first PDF requires the same checks.
- `AC-023`, `AC-027`, `AC-028` — Change a settings file between estimate and CLI
  execution. Use the new effective options, recompute pending jobs and ask for
  consent on that basis. Changing only the price cannot invalidate an answer or
  reprice earlier responses.
- `AC-003`, `AC-005`, `AC-017`, `AC-028` — Edit the proposal after a pause,
  failure or completed call. A valid edit or copied-in schema in a matching
  folder survives resume and changes dependent selection. Reformatting alone
  keeps reuse. Invalid UTF-8 or duplicate names cannot authorize reuse or spend.
  A missing index, conflicting generation evidence or another PDF's binding
  cannot authorize implicit use of a changed proposal. An unsafe link or active
  input alias at an intended output blocks the affected job before replacement
  or spend.
- `AC-021`, `AC-025`, `AC-028` — After a failed write or process death on either
  side of a rename, resume keeps proven completed work, including when old and
  new outputs have identical bytes. No mixed domain pair or stale report becomes
  current. A failed report removal remains retryable. No writer outlives a
  returned call. A synced response with an outstanding intent counts once, and
  an uncertain attempt remains visible.
- `AC-027`, `AC-028` — A damaged indexed document rebuilds from intact answers
  without new requests. A damaged survey needing a fresh answer enters the
  normal cost and consent checks. An unrecognized file at a pending answer
  destination survives with zero requests for that job.
- `AC-027`, `AC-028`, `AC-029` — Suppose a saved quote `−100` for printed `100`
  first fails a strict verbatim check. This is hypothetical. With the same
  prompt and valid proof, estimate one projector call. Withhold the old domain
  pair on load. A fresh `100` takes one call before merge, then zero on resume.
  A still-invalid reply also takes one call, leaves the failure visible with no
  invented sign credited, and costs zero next time.
- `AC-027`, `AC-028`, `AC-029` — With two retries, plan three producer requests.
  Three strict failures use three. Success on the second attempt uses two. In
  either case the unchanged saved result takes zero. An additional strict cause
  at the same location or a non-strict finding becoming strict qualifies again.
  Reordered or reworded diagnostics, new non-strict findings and advisory hints
  alone take zero.
- `AC-027`, `AC-028`, `AC-029` — With review on, a newly strict original
  replaced by a different proposal takes one producer and one reviewer. Changed
  review inputs alone take one reviewer. A matching correction that now fails
  with the original still valid takes zero and restores the original. A strict
  failure only on the independent second break judgment takes one second
  judgment. An unaffected first judgment survives.
- `AC-027`, `AC-028`, `AC-029` — With review off, two new strict failures on one
  needed chain window take one new answer if the carried prefix and later
  prompts still match. One newly strict translation in a two-text batch takes
  one request for the affected text and zero for the other. With translation
  disabled, withhold the affected variant with zero sends.
- `AC-025`, `AC-027`, `AC-028` — With review on, decline or block the two-job
  window replacement before dispatch. Expect zero sends and both jobs pending.
  Interrupt after saving the replacement window but before review. Expect one
  send before interruption and one reviewer on resume. Interrupt after saving
  that review but before merge. Expect zero further sends. Read-only checks
  change no files. The final ledger records each actual response once.

## Build Plan

Reconcile the completed 82-step plan at `d478016` with the revised call
boundary. The current implementation and full assessment depend on the old rule.
Re-establish both before resuming implementation review. Preserve the
[primary assignments](../development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#primary-assignments),
all 18 batches and 77 mappings, prior controls, exclusions and unaffected
decisions, including numeric support (T-1).

Present the material revision with ordering, affected steps, alternatives,
names, costs, risks, self-checks and independent scenarios as `PROPOSED` with a
persisted request for explicit approval before implementation. Keep `STEPWISE`,
locked Developer `tony`, `AFTER_IMPLEMENTATION`, no increment and
`FULL_DELIVERABLE`.

### Dependency order after approval

Source paths are relative to `src/pydelity/`. Change each shared interface with
its callers. Leave helper names and the order of local edits to Developer.

1. Separate first-use checks and durable publication from observation of later
   filesystem changes (DEV-003, DEV-021–024, DEV-029, DEV-070). In MODIFY
   `pipeline/current.py` and MODIFY `utils/files.py` keep confinement, input
   protection, ownership, pending writes and recovery. Remove the observation
   loop and its callers together. Carry the decision through MODIFY
   `pipeline/runner.py`, CANDIDATE `utils/answers.py` and MODIFY
   `report/images.py`, including withdrawal, cleanup and cancellation.
2. Use the selected inputs throughout (DEV-002, DEV-004, DEV-020, DEV-025,
   DEV-063, DEV-067–068, DEV-079). Simplify acquisition in MODIFY `api.py`,
   MODIFY `config/loading.py` and MODIFY `utils/pdf.py`. Preserve source and
   transport evidence in CANDIDATE `extracting/rendering.py` and MODIFY
   `providers/uploads.py`. Replace schema watches and edit-triggered aborts with
   the selected schema and its origin in MODIFY `proposing/domain_schema.py`,
   MODIFY `proposing/validators.py` and MODIFY `projecting/projection.py`.
3. With the same call boundary, reconcile root spend and update it on each
   durable change (DEV-005, DEV-006, DEV-026–028). In MODIFY `costs/ledger.py`,
   MODIFY `costs/accounting.py`, CANDIDATE `costs/budget.py` and MODIFY
   `providers/ledger_model.py` remove filesystem checks for intervening edits.
   Keep actual request checks, grant and reservation decisions, serialization
   and recovery from ambiguous writes together.
4. Reconcile selection through all seven steps and entry points (DEV-071–082 and
   DEV-018). Re-establish affected evidence through delivery, interruption and
   restart. Preserve the existing provider, pricing, dependency and version
   choices. No new setting, output, file format or compatibility path.

### Evidence to reassess

- Reconcile the
  [verification scenarios](../verification/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md)
  with the revised boundary. In batch 3 retain the mapping of
  [F-013](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-013)
  to I-02, I-04, I-64, I-65 and I-77. Assess source consistency on stable inputs
  and PDF changes between calls. Retire the requirement to handle swaps during
  counting, measurement, confirmation, upload, range, break, chain or report
  work. Keep independent readers for repeated cuts of PDFs with form fields
  (T-2). Reviewer owns the finding's disposition.
- In batch 13 the mid-call edit requirement of I-14 is superseded. Keep I-45 and
  selection, edit and alias cases between calls. Across batches drop
  expectations about in-call changes to metadata or bytes, transient reads, link
  retargeting and identical swaps, including those in earlier T-4 and T-5
  scenarios. Preserve restores, observable conflicts, input protection, actual
  I/O faults, cancellations and killed runs.
- Compare work with multiple completed pages and concurrent requests. Extra
  sends and successful writes must not trigger file checks over the growing set
  of previous results. Distinguish integrity work from request hashing, local
  reconstruction and durable recording. Include planned versus actual requests,
  exhausted failures, consent, spend gaps and interruptions before and after
  replacement. Preserve Tester's limits and independent full gate.
- Compare unchanged, locally changed and request-changing cases on prompted
  Anthropic and Gemini, native OpenAI Responses including Astra and supported
  prompted fallback. Include whole and streamed output, duplicated escaped keys,
  disagreement on completion, malformed verdict flags, lossy numbers, unreadable
  nested reviews and safe rejection. Compare actual paid jobs and evidence with
  verification off, on and changed, zero and positive retries, mixed models,
  both style modes and conditional splits.
- Exercise full and standalone runs, CLI, configuration, sync and async entry
  points, selection changes, neutral snapshots, simulated permission switches,
  changed inputs between calls, rotated neighbors, edits and retained wording.
  Interrupt before and after replacement, after saving a review and between
  domain writes. Compare estimate, decline, failure, return to the prior
  selection, sync `load`, review, report and a disconnected restart. Check
  actual ordered content, file hashes, request counts, tokens, cache
  assumptions, holds and ledger changes separately from variable answers.

Keep outputs isolated. Only approved public PDFs under 500 KB qualify as
fixtures. Use offline stand-ins and synthetic permission evidence. Do not alter
the reports, source PDFs or saved runs. This design grants no live call or
recovery of concealed content.

## Risks and Follow-up

- External changes during a call are unsupported, including while the CLI waits
  for a spending decision. A concurrent editor, sync client or second writer can
  lose an edit, produce inconsistent results or incur charges using the earlier
  selection. There is no guaranteed detection, refusal or rescue. Make changes
  between calls, including after a returned pause.
- Replace the old `current.json` ownership records outright. Indexes storing
  filesystem `file_id` values cannot establish the new contract. No migration or
  fallback reader. Such folders may require a fresh run at full cost.
- Users are responsible for keeping a folder's files together. An identical
  restored file can be replaced or removed as generated output. Putting a
  different file at a managed JSON result path can lead to its replacement
  during repair. A foreign schema copied into an otherwise consistent folder can
  look exactly like an intentional edit and reach the selected provider. Copied
  histories can diverge. Never merge spend across independent root copies.
- Three-place decimals shaped like grouped integers can lose numeric support,
  including `3.000` for 3. Space grouping (`1 250` for 1250) and other
  unrecognized notation do not establish equivalence. A newly invalid explicit
  attribution may require a fresh answer. Exact text remains available through
  ordinary citations where the schema permits.
- Replace changed contracts outright. Older calls, page and answer files,
  verdicts, bindings, documents without piece links, ledger rows without attempt
  IDs and readers expecting an integer ceiling or object-only item segments may
  fail. Unproven hints and raw-answer integrity can require new requests. No
  aliases, migrations, legacy defaults or fallback readers. Leave
  `PROBE_VERSION`, every `PROMPT_VERSION`, output versions and their comments
  unchanged. Use a fresh root for incompatible accounting data. Deliberate
  overwrite can refresh compatible roots and destroy schema edits when reaching
  schema. It never resets or reprices spend. Keep old roots intact for
  inspection with the producing release.
- Replacing unconditional re-extraction for a lost, reproducible crop and
  rejudgment on any page-file rewrite changes rerun behavior. Still withdraw
  affected publications immediately. Without an intact original, safe
  acquisition proof and an exact current request match, no such reuse is
  possible.
- Older `current.json` entries with only combined hashes, surveys and pages
  without originals, domains without planning inputs, and readers limited to the
  old failure reasons can stop working. No conversion. An incompatible binding
  can make all work under it unavailable, even genuine prior passes. A fresh
  root can cost a full run. In a readable binding a missing direct proof costs
  only the affected producer or required review and actual downstream misses. A
  lost file containing both may cost both. Rebuilding derived outputs costs CPU,
  memory and I/O. No live savings rate is known.
- A newly strict check can now cost another invocation on an unchanged prompt. A
  replacement may repeat the failure or change later inputs. Overly broad
  failure identities can hide a new defect. Wording-dependent identities can
  recharge for an exhausted one. Readers missing the bound terminal evidence
  cannot establish reuse by counting ledger rows.
- A version frozen at `1` cannot detect an undocumented change under an
  identical representation. Require evidence of any new historical property at
  its producing boundary. During beta replace an insufficient contract outright
  and assess it with fresh outputs. A digest protects against stale or mixed
  inputs within the binding. It cannot authenticate coordinated rewrites of both
  data and proof.
- Typed proposals retain additional document content in the selected files. Keep
  them subject to the same confinement and disclosure rules. Replaying assembly
  and merge can slow estimates and inspection of large documents. Measure those
  paths before adding persistent local rebuild versions.
- The receipt index grows linearly with requests and costs a synchronized
  replacement at admission and settlement. The one-run-per-root constraint
  remains. A crash between intent and send can leave conservative uncertainty.
  Loss of all independent evidence, coordinated edits and provider activity
  never reported to the application cannot be reconstructed.
- Conditional work can cost more than first shown. A new invocation is required
  outside the approved scope. More metadata can change windows and cache hits.
  Local revalidation or re-merge alone incurs no model request. Sharing the PDF
  bytes retains one PDF in memory for the call. Initial file hashing, local
  revalidation and durable index and receipt writes still scale with the work
  retained.
- Permission cannot recall previous transmissions or remove local files. A
  filtered guide can lose useful spelling or style hints. Complex clipping or
  several overlapping layers can leave an authorized page unreadable. Recovery
  permission for the example PDFs has not been granted by this design.
- Extra views raise memory, token use and cost, particularly on retry. Linked
  groups and longer context can exceed provider limits. No new splitting or
  per-model limits. Provider cache behavior, estimate accuracy and improved
  readings remain uncertain until assessed.
- Specific citations can still be wrong. Ambiguous support can leave gaps for
  review. Fixed schemas may have nowhere to put a link, type or reading.
  Preserve those schemas. Apply the scoped major-only review bar and record
  smaller issues as limitations.

## Alternatives

- **Numbers.** Point-only comparison loses valid corrections. Stripping all
  punctuation or trying both readings of every separator can hide changes of
  scale. Comparing the entire spelling against the selected value keeps
  ambiguous marks visible without a new model step or locale setting.
- **Folder trust.** Persistent filesystem checks reject ordinary restores. A
  second directory record adds a failure point and cannot distinguish an
  intentional schema edit from a file copied over it. The existing index
  supplies the expected paths and hashes. Checking metadata instead of bytes can
  miss a changed file between calls. Rechecking either after callbacks or around
  every write adds repeated work for an unsupported use case. Relying only on
  the last successful run would lose interruption recovery.
- **Reuse.** Descriptive strings, source hashes and a single package version can
  invalidate valid requests on an edit and miss indirect changes. A single
  producer and verifier key makes a review-only change cost both calls. Keeping
  only final values loses failed-correction fallback. Archiving raw responses
  adds sensitive material and still cannot recover missing evidence.
- **Strict checks.** A local diagnostic alone can let a newly rejected value
  disappear during merge without a fresh reading. Asking again for every strict
  failure can repeat the charge indefinitely. Preserve actual exhaustion per
  original and compare before selection.
- **Reconstruction.** A local version on every reducer saves some CPU but
  requires remembering each indirect dependency. Rebuild the cheap derived data
  with the same functions used for fresh work. Use content-bound manifests for
  costly images whose pixels are available and narrow evidence versions where
  historical processing cannot be repeated.
- **Overlay recovery.** Disabling annotations misses page-stream overprint. Raw
  embedded images are cheaper to extract but can bypass placement, clipping and
  masking. Replay costs local work and up to one additional image per authorized
  page request. A permission flag on page files alone leaves cached schemas,
  translations and reports exposed.
- **Box review.** Numbers alone already passed the scan examples. Snapping to
  stored words cannot locate scan ink. Separate sheets cost reviewer tokens but
  leave the source readable and the extraction cache independent of the proposed
  marks.
- **Crossing writing.** A prompt alone cannot validate a later quote against
  interleaved columns. Merging cells sacrifices the grid. Sparse exact pieces
  add answer tokens only where needed and keep the model responsible for order.
- **Figures.** A bare ID across a cut risks unseen citations. Repeating the
  figure as owned content in two windows risks double output. Grouping changes
  some window hashes and size estimates but sends the figure once without new
  crops or PDF disclosure.
- **Outline and boxes.** Filtering omitted headings destroys usable titles.
  Resetting sections on box exit changes settled order. Local ancestry and
  reasons add text to affected requests, less than resending every box and
  heading in every window.
- **Fields.** Widget inference misses the signature example. Mandatory schema
  properties would change user schemas. A short type value travels with the
  existing field and affects only requests containing it.
- **Coverage.** Counting all object references hides missing cells. Counting
  words alone misses marks. Specific support costs some answer tokens and local
  bookkeeping, with no extra model round trip or new source images.
- **Pricing.** A hard-coded Astra rate would duplicate upstream maintenance and
  miss tier or cache changes. Both upgrades affect request serialization as well
  as billing.
- **Accounting.** An intent and completion journal inside the ledger can detect
  failed sends but changes the meaning of a row and loses its own proof on
  truncation. A saved total misses the first interrupted append. Independent
  receipts cost local I/O and protect both boundaries.
- **Consent.** Enumerating every possible chain and window before answers exist
  inflates counts. Asking on each correction breaks one confirmation. Explicit
  conditional approval and a check before expansion preserve that choice without
  promising a ceiling.
- **Identity.** Escaping occurrence names requires coordinating user keys across
  siblings and readers. A typed pair only for collisions keeps user fields
  intact. Reconstructing precise values after typed decoding is too late.
  Arbitrary-precision public numbers would change every JSON consumer.
- **Ancestry.** Reopening verified page files at every consumer couples
  inspection and projection to the complete page tree. Keeping local links in
  the document costs modest space and makes the same evidence available after
  reload.
