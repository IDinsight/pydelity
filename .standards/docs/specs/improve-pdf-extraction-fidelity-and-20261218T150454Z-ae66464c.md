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
- `AC-003` — Permission resolution against one immutable PDF snapshot.
- `AC-004` — One disclosure in the log and report, safe diagnostics.
- `AC-005` — Attributable visible paint, separate results and guarded reads.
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
  independent non-text content.
- `AC-021` — Shared coverage output and review rendering.
- `AC-022` — Dependency floors and lock.
- `AC-023` — Provider request contract across steps and reviewers.
- `AC-024` — Requested versus returned model pricing.
- `AC-025` — Response ledger, independent receipts and unresolved spend.
- `AC-026` — Independent pricing basis for the saved usage. Tester owns the
  comparison.
- `AC-027` — Conditional request counts, scope of consent and reservations.
- `AC-028` — Input identity, publication, candidate and verifier reuse.
- `AC-029` — Hints, retries, verdicts and safe correction selection.
- `AC-030`, `AC-031` — Source positions, joins, whole texts and direct
  replacements.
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
  the output location before planning. The runner owns publication, pauses,
  spend confirmation and report inputs.
- `surveying/` and `extracting/text_layer.py` limit measured evidence.
  `extracting/rendering.py` owns images on `PdfWorker`. `extracting/` owns the
  page answer, boxes and readings.
- `verifying/` carries page facts across adjacent breaks. `assembling/chains.py`
  resolves sources and links. Assembly owns the outline, containers and
  canonical texts. `translating/` still works on whole texts.
- `proposing/` and `projecting/` share the description of a unit and its
  relationships. Projection owns window membership, citations, merging and
  coverage. `review.py` and `report/` consume those results.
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
- Acquire one immutable snapshot per call before output changes. Derive size,
  page count, digest, facts, worker inputs, renders, crops, report images,
  uploads, inline bytes, ranges, break and chain views from it. Give workers
  separate handles over the same bytes. Keep MuPDF work on `PdfWorker`. A path
  reopened for any consumer must yield a buffer verified against the snapshot
  before use, even on equal page counts. Never check a path and then reopen it
  unchecked. Fail closed on mismatch and exclude unproven uploads and artifacts.
  Release the snapshot on every exit. Measurement, survey, estimate and load
  never make a concealed view.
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
- Before any cleanup, write or spend, compare PDF, schema and configuration
  inputs against all intended destinations and replacement directories,
  including root files and temporary paths. Check resolved paths, existing file
  identity, hard links, symlinks and platform aliases. Reject colliding inputs
  without touching them. Protect the editable proposal in place under the
  selection rules below. Recheck at replacement. Delete only proven generated
  files from this output, using validated ownership records and exact asset or
  interrupted-write identities. A name pattern, directory, extension, temporary
  suffix or missing or foreign manifest grants no ownership. Leave uncertain
  files intact. Refuse an unsafe replacement.
- `RunResult.output_dir` names the selected result directory. For inspection,
  sync-only `load` defaults to ordinary results. Select saved authorized results
  with `recover_obscured=<digest>` on the root or matching result directory.
  Require matching recorded mode and hash even when passed a child path
  directly. A missing or inconsistent binding never falls through to another
  result. Measurement and survey alone need no recovery switch.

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

Keep `JsonValue` for domain data and both existing provider output modes.
`projecting/agents.py` currently sees typed values after JSON decoding. Require
the complete structured text of **each** projector and window verifier attempt
at the provider adapter boundary. In the installed PydanticAI path, prompted
Anthropic, prompted Gemini and native OpenAI Responses deliver text parts. Join
the final deltas of that output in order and apply the same permitted fence
handling before validation. Bind the raw capture to that attempt alone. Validate
from it before any lossy conversion can determine the answer, correction, retry
or saved result. A reconstructed dictionary, partial stream or re-encoded typed
value cannot establish this. If the adapter lacks the required representation,
fail that output safely. This guarantee begins at the text the adapter actually
receives.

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
  answer files, domain publication and inspection.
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
5. Reconcile identically on startup, after failures, in `load`, estimates and
   before dispatch. Read-only calls derive the same result without repairs. Only
   proof of the matching response, a definitive no-response outcome or
   restoration of the affected history clears the corresponding uncertainty.
   Preserve gaps across later appends, binding changes, restarts and grants. No
   inference from a later higher total or the passage of time.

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
  the named contingencies, including changes to provisional reuse, corrections,
  disagreements, splits, ranges and transport or context fallbacks. Show
  affected models even for provisional zero counts. A yes authorizes those
  branches of this invocation only. `--yes` accepts the same plan and the
  existing limit override. A Python execution call authorizes the same selected
  work, without prompting. An estimate authorizes nothing.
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

- Bind derived caches to the PDF and effective permission in the selected
  directory. Include page evidence settings, ordered neighbor identities and
  rotations, relevant filtered hints, render parameters and supplement identity
  in page validity. Preflight authorized candidates locally. On reuse, recompute
  the evidence identity before trusting a saved page. Keep only digests and
  dimensions of additional images. Estimate without generating hidden views by
  using matching saved evidence inputs and count an uncertain page as pending.
  Include explicit proof of the visibility filter, snapshot binding and lossless
  decoder in the respective input fingerprints. Bind each to the actual rules,
  including the checks applied to the kept result. Recompute locally where safe.
  Withhold affected entries and their dependents if proof is absent. Revalidate
  the survey and its review against effective facts. A change to `measured_at`
  alone cannot invalidate either.
- Use actual serialized requests for changed evidence, including the pack,
  projection context, window membership, answer form, instructions, effective
  model and output settings. Hash stable prompt content where a version alone
  would miss changes. Keep the existing PDF versus text fallback distinction. A
  verifier's identity includes the proposal it saw and its own rules. Avoid
  self-reference to a corrected answer. Fingerprint only locally available
  markers. Account for actual piece paths, relationship conflicts, wording and
  review rules where used. Pricing overrides, concurrency and the cost limit
  alone never invalidate a reading.
- Keep survey and page re-extraction for previously unreviewed results when
  verification becomes required. For breaks retain the first judgment and ask
  independently for the second. For assembly, translation, proposal, mapping and
  projection review matching saved answers that lack the required review.
  Turning review off accepts an otherwise current reviewed answer. Never reuse a
  review for changed evidence.
- A changed page file invalidates adjacent breaks and affected decisions, chains
  and document inputs. Keep unaffected answers by their own inputs. Regenerate
  downstream facts from the kept results. Whole-text variants stay out of pack
  and projection requests. Variant changes can require a local merge without
  another projection call. A changed mapping or correction must update dependent
  windows and merged results even when the original request fingerprint is
  unchanged. Preserve review identity, issues and source language evidence
  alongside every retained translation and both plain versions, even after
  reassembly. Restore current unresolved objections with those variants and
  remove them on resolution or replacement.
- Preserve proposal selection by canonical content against trusted kept
  proposals. Supplied schemas win. Require reliable PDF and permission binding
  before automatic adoption or replacement. Missing, corrupt or ambiguous
  provenance leaves the file untouched and blocks implicit use, including in
  estimates and mapping. Require explicit safe schema selection or deliberate
  overwrite reaching schema. Never take overwrite as permission to replace a
  supplied input. Protect same-PDF edits across switches and invalidations.
- Apply the same strict UTF-8 parser rejecting duplicate decoded names and the
  same schema validation and canonical comparison at selection, estimate, before
  dependent spend, on publication and on read. Harmless formatting and key order
  do not matter. If the editable source changes, preserve the edit, stop
  dependent dispatch, withhold stale results and replan from the current source.
  Check again before presenting a result or report.
- Publish a small atomic `current.json` per result directory with the PDF
  digest, permission, effective step input fingerprints and hashes of current
  outputs. Record dependencies including the actual kept answers or their
  hashes, schema content and ordered windows. Serialize updates through one
  writer per run so concurrent page completions cannot lose entries. Withdraw
  proven old HTML before a source or dependent change, while the prior binding
  still identifies it. Publish report assets before new HTML. Suspend affected
  entries before preparation, refusal or replacement, including on survey reuse.
  Keep private candidates in the same binding until successful replacement or
  explicit discard. A failed start, declined spend or change back to earlier
  settings can reuse intact paid inputs after full revalidation. Estimates never
  change visibility or cleanup state.
- Persist old and intended new hashes, dependencies and review identities before
  replacing a file. After interruption compare actual bytes against both.
  Recover a fully written candidate only when its entire recorded dependency set
  validates. Never publish a failed operation on mere path existence. Neither
  side matching means unavailable. Commit each completed page or answer
  independently and domain and coverage as a pair after both atomic writes.
  Rebuild a stale pair locally when answers still match.
- Use the same currentness checks in step APIs, full runs, `load`, review and
  reports. Never promote a file by path or PDF hash alone. Load matching
  unselected pages too. Hide stale dependent results, including old review or
  report references during a pause or failure. Record partial progress. Missing,
  damaged or mixed bindings cannot authorize reads. Standalone steps must update
  currentness even when they write no `run.json`. Keep the normal running,
  paused, stopped, interrupted, failed and completed outcomes.

### Decisions and corrections

Keep shape validation, strict consistency checks and model review distinct. Use
`RetryRule` for new and repeated failures within `check_retries`. Strict
failures keep retrying within that budget. Repeated non-strict decisions can
stand. Hints, including `images_dropped`, visibility uncertainty and measured
box differences, have no retry authority. Retain unresolved checks on a usable
answer. Only a complete correction passing its checks can displace it. Keep
refusal, exhaustion, unusable output and provider errors distinct. No post-merge
retry.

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
  Permission, spend and the disclosure agree across entry points. All PDF
  consumers use one verified snapshot. Covered true and false states cannot be
  distinguished through hints, comparisons, retry output or stale inputs.
  Supported visible controls keep their evidence.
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
  unchanged resume incurs no paid requests. A changed or interrupted run exposes
  only valid results, protects all inputs and edits and can restore intact paid
  candidates on return to matching inputs.
- `AC-029`, `AC-030`, `AC-031` — A hint alone cannot displace an answer. Invalid
  corrections leave usable originals intact. The decision and correction
  invariants hold in styled and unstyled paths with unchanged version values and
  comments. Duplicate names and lossy numbers cannot become saved values or
  corrupt rejected verdicts. Kept joins, options, captions, style offsets,
  whole-text variants and objections retain their source relationships.
- `AC-032`, `AC-033` — The four comparisons can distinguish missing inputs from
  different answers and expose verification, token, cache and cost differences
  offline. Preserve the Python 3.13 and 3.14, Windows, CLI, sync and async
  boundaries and existing lint, type, test and packaging gates.
- `AC-034` — The report and saved records tie the selected PDF and pages to
  actual verifier choices, unresolved issues and spend. Live comparisons require
  explicit document and spend approval, Claude Opus 5.5 only, plus separate
  recovery permission when relevant. All other provider evidence stays offline.

## Build Plan

Developer first reconciles the suspended assignment and presents the full
revised plan and names as `PROPOSED` for explicit approval. The existing
dependency floors, lock and marked views stand. Recheck their integration. The
following is the corrective dependency order. Code paths are relative to
`src/pydelity/`.

1. Gate control visibility and invalidate unsafe evidence together in MODIFY
   `surveying/`, MODIFY `extracting/` and MODIFY `pipeline/`. Keep diagnostic
   filtering in MODIFY `utils/` early. Preserve the survey interruption controls
   through each publication change.
2. Bind PDF consumers in MODIFY `utils/` and MODIFY `providers/`. Protect
   inputs, proposal selection and ownership before asset cleanup, report
   withdrawal and schema freshness in MODIFY `pipeline/`, MODIFY `proposing/`,
   MODIFY `extracting/` and MODIFY `report/`.
3. Establish root accounting in MODIFY `costs/` and MODIFY `providers/` before
   integrating conditional planning, holds and confirmation in MODIFY
   `pipeline/`, MODIFY `api.py` and MODIFY `cli.py`. Keep candidates before
   invalidation and replacement. Reconcile refusal, visible-only progress and
   resumed work with these contracts.
4. Make retained answers safe. Restore source membership, field and join checks,
   caption and picture links and piece ancestry across MODIFY `extracting/`,
   MODIFY `verifying/` and MODIFY `assembling/`. Change document readers with
   the writer. Resolve whole-text eligibility, blank corrections and retained
   review metadata with MODIFY `translating/`.
5. Carry the same evidence through MODIFY `proposing/` and MODIFY `projecting/`.
   Establish raw input safety with MODIFY `providers/` before numeric identity.
   Establish positions before styles, merge and coverage. Align branch checks,
   grouping, ordering and IDs before assigning support and conflicts. Publish
   together with their consumers in MODIFY `pipeline/` and MODIFY `report/`.
6. Reconcile actual plans with estimates, requests, reuse, spend and inspection
   across all seven steps. Re-establish affected evidence before independent
   full verification and implementation review. Earlier evidence alone cannot
   validate the changed contracts.

Keep outputs isolated. Only approved public PDFs under 500 KB qualify as
fixtures. Use offline stand-ins. Do not alter the reports, source PDFs or saved
runs. This design grants no implementation, live call or recovery of concealed
content.

## Risks and Follow-up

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
- The receipt index grows linearly with requests and costs a synchronized
  replacement at admission and settlement. The one-run-per-root constraint
  remains. A crash between intent and send can leave conservative uncertainty.
  Loss of all independent evidence, coordinated edits and provider activity
  never reported to the application cannot be reconstructed.
- Conditional work can cost more than first shown. A new invocation is required
  outside the approved scope. More metadata can change windows and cache hits.
  Local revalidation or re-merge alone incurs no model request. A stable input
  snapshot can retain a PDF's worth of storage during a call.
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
