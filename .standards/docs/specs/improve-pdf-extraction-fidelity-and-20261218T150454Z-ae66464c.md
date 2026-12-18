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

The design uses the Auditor's source and saved-run pairs under `data/` and
`pydelity-output/`. Indexes start at zero. The four full runs had verification,
styles and translation off. They establish the inputs and recorded decisions in
those runs. Better evidence can make another reading possible. Its effect on a
live model remains unknown.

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

Use the current provider adapters, upstream profiles and prices, and the
existing ledger. Add no recovery service, repair pass, new model role or
Postponed dependency. The following choices address the first place each loss
occurs.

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
   ink on these scans. The reviewer currently gets numbers and an unmarked
   image, while the report draws boxes only after refs have become saved IDs.
   Draw the proposal at review time. A correction remains a model decision.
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
- `AC-003` — Permission resolution at the public boundary.
- `AC-004` — One disclosure in the log and report.
- `AC-005` — Visibility filtering, separate saved results and guarded reads.
- `AC-006`, `AC-007` — Paired page views and bounded replay of actual paint
  operations.
- `AC-008`, `AC-009` — Upright verifier overlays with an unambiguous legend.
- `AC-010`, `AC-011` — Ordered fragments, join provenance and a constrained
  quote.
- `AC-012`, `AC-013` — Cell links, ownership of placed figures and source-local
  citations.
- `AC-014` — Outline membership and omission reasons.
- `AC-015` — Physical ancestry independent of section paths.
- `AC-016` — Field metadata from assembled units.
- `AC-017` — Separate printed text, metadata and schema authority.
- `AC-018`, `AC-019`, `AC-020` — Per-source support after merge, including
  independent non-text content.
- `AC-021` — Shared coverage output and review rendering.
- `AC-022` — Dependency floors and lock.
- `AC-023` — Provider request contract across steps and reviewers.
- `AC-024` — Requested versus returned model pricing.
- `AC-025` — Ledger, aggregation and unknown costs.
- `AC-026` — Independent pricing basis for the saved usage. Tester owns the
  comparison.
- `AC-027` — Request sizes, expected costs and reservations.
- `AC-028` — Input identity, publication and verifier reuse.
- `AC-029` — Hints, retries, verdicts and correction selection.
- `AC-030`, `AC-031` — Unchanged pipeline invariants and direct replacements.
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
  estimates, reservations and ledger totals.

## Interfaces and Contracts

All new names below are proposals for user approval before the build step that
introduces them. Developer includes the complete list for that step, including
any further fields, hints, issues or paths. The behavior is fixed. Local helper
names, module splits, drawing primitives, wording and equivalent internal
representations are implementation details.

### Permission and saved results

- Propose `--recover-obscured` / `-ro` and `--no-recover-obscured` / `-nro` as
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
- Bind authorized rendering to the same bytes that were hashed. Open an
  immutable snapshot on the worker or verify the digest of the exact buffer
  opened there. Fail closed on substitution. No concealed view is made during
  measurement, survey, estimate or load.
- Log the effective choice at normal verbosity before reuse or requests, even on
  a fully cached run. Show it in every generated HTML report. The default notice
  says “Recovery of intentionally concealed content is off. Some steps still
  send the original PDF to their providers.” State that pydelity neither
  identifies redactions nor sanitizes the PDF. When enabled, explain that
  covered material, even deliberate concealment, can reach other step providers,
  caches, files and the report. Never quote recovered values in the notice,
  diagnostics or debug settings.
- Keep the configured output folder as the root. Ordinary results stay at the
  root. Put authorized results under `recovered/<pdf-sha256>/`. The root
  `cost.jsonl` covers both and `uploads.json` can reuse only the unchanged
  original by provider, digest and expiry. Facts and survey are neutral
  prerequisites made under identical visible-only rules. Produce them at the
  root before extraction, validating the PDF and survey inputs on every reuse.
  An authorized run can use its own valid snapshots or snapshot the matching
  root facts and survey without paying again. Never import anything from the
  recovered tree into an ordinary run.
- Resolve the result directory before any scan for edits, estimates, saved work,
  report assets or cleanup. Confine every subsequent path, including relative
  crop and answer links, to that directory except the explicit root resources
  and independent user inputs. No recursive discovery across modes, symlink
  escape or treating a recovered directory as ordinary input. Reject a known
  recovered proposal supplied as a schema to an off run. Overwrite affects only
  the selected results and never erases spend. Changing mode leaves the other
  mode's edits intact.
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
of the supplement and its digest with the page inputs. Absence after a transient
render failure must not permanently validate a degraded cache entry. Normal
rendering and provider failures keep their existing error behavior.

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
- Send each unit's direct `container` plus a deduplicated dictionary of
  referenced boxes and all their ancestors, including context units and parents
  absent on the current page. Give ID, label, full pages, parent and opt-in
  fill. Direct membership is the inverse of the unit's container, never inferred
  from a heading. Preserve merged box identity across pages. Bound walks by
  visited IDs and expose broken or cyclic links without fabricating parents.
  Keep section lookup, own part, nearest mapped enclosing box and section or
  preamble precedence as in `_unit_entry`. Boxes and metadata alone confer no
  citation, shared-heading status, ordering position or fill inheritance.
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
  description and printed text.

Ask the proposer to provide for independently citable picture records associated
with the illustrated cell, for instance an array inside a cell object that can
hold pictures without text. Mapping must respect the supplied structure. A
picture belongs once at its source cell, even when a span's text repeats across
expanded columns. Other positions may refer to the same relationship without
repeating the picture. Keep IDs in provenance. No bookkeeping fields are
injected into a domain schema.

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
Preserve locality checks, key fields, position identity, distinct items in one
answer, conflict handling and stable ordering by original units. New metadata
and support annotations never enter `_identify` or array sort keys.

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

1. Inventory each flow unit's own content once. Use real cell and entry places
   for their content. Keep fields' printed components and checked states
   separate. A figure has a visual component independent of its printed text. A
   description is generated. A linked picture also needs evidence of its
   association, independent of the cell's text. A blank with no content needs
   none. Retain the existing furniture boundary.
2. Track exact source ranges for valid copies and quotes. Use the current
   whitespace, normalization and entry-marker rules and map matches back through
   line boundaries to contributing leaves. A parent copy still requires one
   text. Credit only matched ranges of a parent quote. For ambiguous repeated
   text credit only ranges common to every valid match unless a narrower source
   resolves it. Union supported ranges so split quotes can cover one continuous
   text. Preserve word comparison for partial text and account separately for
   visible symbols, including symbol-only strings, repeated marks and marks
   beside words. Track Unicode symbols with their combining characters,
   punctuation-only content and exact mark fragments identified by the model.
   Keep ordinary punctuation within words under the existing comparison. Never
   infer a mark's meaning from its glyph.
3. Credit a specific value citation as represented. Credit a direct record
   citation to a single content place when that record has its own surviving
   payload for it. For example, a label copy and a single direct boolean with
   one explicitly cited mark cell support the label and the state separately. A
   record citing a description-only figure and carrying its description can
   represent the picture. A lone cited state with a direct false value counts.
   An empty record, a label copy alone or a child's citation does not represent
   a state. Require a value-specific attribution for ambiguous pairings or a
   residual mark in mixed content. A record citation alone cannot cover missing
   words. For nonverbatim strings and numbers credit matching source text only
   within the specifically cited leaf. Distinguish this from verbatim support.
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

`LedgerModel` records one line for each returned response, including check
retries, verifiers and the last cumulative usage of a closed partial stream.
Never sum successive snapshots or add unreported SDK attempts. Append inside the
reservation, even on interruption when usage is available. Preserve the request
target and run ID. Keep Decimal arithmetic, round once to six USD decimals per
line and sum those lines by step, run and root. Distinguish a known zero, a
known subtotal with unknown entries, and reuse with no request in the CLI,
loader and report. Retain historical prices and unknown counts without rewriting
earlier rows.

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
   Include each pending reviewer, including verifier-only work. Use expected
   one-attempt cost and a separate request count of one plus the applicable
   check retries per pending agent invocation, apart from SDK retries. Reuse
   contributes neither requests nor spend. Keep estimates approximate and show
   no maximum cost.
4. Preserve rough schema input pricing and the projection shared-prefix read
   assumption after the initial concurrent group, separately for distinct
   prefixes. Assume no read discount for unseen or changed prefixes. For other
   explicit cache points estimate cold writes on the eligible prefix where
   priced, ordinary input otherwise. State assumed read, write and retention
   treatment alongside estimates. No cache hit is guaranteed. Preserve the
   ordinary page evidence prefix between retries and put the answer-specific
   marked views after shared evidence. Provider caches never authorize local
   reuse.
5. Before spending, show the expected amounts and retain CLI confirmation. For a
   configured limit check prior root spend plus the pending estimate, then
   reserve under the shared lock per request. Include text, actual images, PDF
   pages or range, tools, instructions, answer schemas, history and maximum
   output. For estimated input reserve the greatest applicable cost among
   ordinary, read and write cases, with no assumed discount. Include concurrent
   holds and release on every exit. Unknown prior or pending charges make the
   projected total unknown. Use the existing over-limit decision, at most once
   per run, with explicit Python allowance and no Python prompt. Token counts
   remain estimates. A reservation cannot guarantee an invoice ceiling.

### Reuse and publication

- Bind derived caches to the PDF and effective permission in the selected
  directory. Include page evidence settings, ordered neighbor identities and
  rotations, relevant filtered hints, render parameters and supplement identity
  in page validity. Preflight authorized candidates locally. On reuse, recompute
  the evidence identity before trusting a saved page. Keep only digests and
  dimensions of additional images. Estimate without generating hidden views by
  using matching saved evidence inputs and count an uncertain page as pending.
- Use actual serialized requests for changed evidence, including the pack,
  projection context, window membership, answer form, instructions, effective
  model and output settings. Hash stable prompt content where a version alone
  would miss changes. Keep the existing PDF versus text fallback distinction. A
  verifier's identity includes the proposal it saw and its own rules. Avoid
  self-reference to a corrected answer. Pricing overrides, concurrency and the
  cost limit alone never invalidate a reading.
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
  unchanged.
- Preserve proposal selection by canonical content against saved kept proposals.
  Supplied schemas win. Validate and map edits without changing them. Only a
  deliberate overwrite reaching schema may replace an edit. No ordinary cache
  invalidation, failed write or cross-mode lookup may reinterpret an edit as
  disposable.
- Publish a small atomic `current.json` per result directory with the PDF
  digest, permission, effective step input fingerprints and hashes of current
  outputs. Record dependencies including the actual kept answers or their
  hashes, schema content and ordered windows. Serialize updates through one
  writer per run so concurrent page completions cannot lose entries. Invalidate
  affected entries before replacement. Publish each completed page or answer
  independently and the domain and coverage as a pair after both atomic writes.
  Preserve the existing independent answer files for recovery after
  interruption. Rebuild a stale pair locally when the answers still match.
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

Preserve printed pieces and continuation notes, same-role joins, nested list
depth, caption links without moving units, preceding-heading order and either
title convention. Keep the single styles and fills switch, exact piece offsets
and existing common-holder rules. Whole-text plain and translated variants
attach only to a complete single source text. The PDF remains the sole required
input. No language, direction, page pattern or provider determines meaning.

## Technical Acceptance Criteria

- `AC-003`, `AC-004`, `AC-005` — A reused configuration with a different PDF
  cannot grant recovery. Direct denial, ordinary startup, partial reruns and
  load cannot surface a prior authorized answer, issue, schema edit or image.
  Permission, spend and the disclosure agree across entry points.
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
  child `c-p0055-c03`. Neither hierarchy rewrites the other.
- `AC-016`, `AC-017` — All five field types remain distinguishable in both
  request families and reviews. An accommodating schema retains both `get_photo`
  signatures. Metadata alone supplies no printed key, verbatim text, position
  identity or new citable place.
- `AC-018`, `AC-019`, `AC-020`, `AC-021` — The 17 direct states in
  `u-p0001-004/r5`, `u-p0001-004/r7` and `u-p0004-004/r2` and the 60 cited
  description-only pictures have specific support. Removing any one exposes that
  gap. An unsupported state-only field, residual symbol or unquoted cell remains
  visible across machine and human outputs. A truly blank cell creates no
  obligation.
- `AC-022`, `AC-023` — The locked environment meets both floors. Across each
  step, overrides and reviews retain the specified evidence, transport, output
  mode, caching and streaming on all three providers, including
  `openai:gpt-6.3-astra`.
- `AC-024`, `AC-025`, `AC-026` — Per-request rates, tier boundaries, rounding,
  explicit zero, unknowns, retries and partial usage reconcile to ledger totals.
  All 14 rows can be compared independently by request, step and sum under the
  stated assumptions. No priced Astra response generates the unknown-model
  warning.
- `AC-027`, `AC-028` — Expected charges reflect pending work and added evidence.
  Requests cannot bypass active reservations or a declined decision. An
  unchanged resume incurs no paid requests. A changed or interrupted run exposes
  only valid results and preserves ordinary schema edits.
- `AC-029`, `AC-030`, `AC-031` — A hint alone cannot displace an answer. Invalid
  corrections leave usable originals intact. The decision and correction
  invariants hold in styled and unstyled paths with unchanged version values and
  comments.
- `AC-032`, `AC-033` — The four comparisons can distinguish missing inputs from
  different answers and expose verification, token, cache and cost differences
  offline. Preserve the Python 3.13 and 3.14, Windows, CLI, sync and async
  boundaries and existing lint, type, test and packaging gates.
- `AC-034` — The report and saved records tie the selected PDF and pages to
  actual verifier choices, unresolved issues and spend. Live comparisons require
  explicit document and spend approval, Claude Opus 5.5 only, plus separate
  recovery permission when relevant. All other provider evidence stays offline.

## Build Plan

1. Obtain name approval before each affected implementation step. Establish
   permission, storage selection and publication together in MODIFY
   `src/pydelity/config/`, MODIFY `src/pydelity/api.py`, MODIFY
   `src/pydelity/cli.py` and MODIFY `src/pydelity/pipeline/`. Gate readers as
   well as writers.
2. In parallel with the evidence contracts, change MODIFY `pyproject.toml` and
   MODIFY `uv.lock` together. Reconcile MODIFY `src/pydelity/providers/` and
   MODIFY `src/pydelity/costs/` with the upstream SDK and pricing behavior
   before integrating new request sizes.
3. Integrate visibility, replay, verifier images, request accounting and
   persistence in MODIFY `src/pydelity/surveying/` and MODIFY
   `src/pydelity/extracting/`. Carry new readings through MODIFY
   `src/pydelity/verifying/` and MODIFY `src/pydelity/assembling/` in the same
   contract change.
4. Build shared evidence from the assembled sources. Update MODIFY
   `src/pydelity/proposing/` and MODIFY `src/pydelity/projecting/` together,
   including answer forms, fingerprints, window planning, citation validation
   and merge.
5. Finish support and coverage with their readers in MODIFY
   `src/pydelity/projecting/`, MODIFY `src/pydelity/pipeline/runner.py` and
   MODIFY `src/pydelity/report/`. Reconcile estimates, interruption and resume
   across the complete path.

Permission isolation precedes any recovered output. Stable page sources precede
window ownership, which precedes coverage. The dependency upgrade can proceed
independently until request integration. Keep private runs local. Only
user-approved public PDFs under 500 KB qualify as fixtures. Self-checks and
automated tests use stand-ins.

## Risks and Follow-up

- Changed answer shapes, page and document tables, cached inputs, output paths,
  coverage and loader contracts replace their predecessors outright. Earlier
  files, saved answers, calls and consumers assuming the old layout may fail. No
  aliases, migrations, legacy defaults or fallback readers. Leave
  `PROBE_VERSION`, every `PROMPT_VERSION`, output versions and their comments
  unchanged. Use fresh output folders or deliberate overwrite for comparisons.
  Overwrite reaching schema can destroy an edited proposal.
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
  as billing. The offline provider checks guard that dependency without spending
  on live calls.
