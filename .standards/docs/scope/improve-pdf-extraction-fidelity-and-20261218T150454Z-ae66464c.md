<!-- STANDARDS
Artifact: SCOPE
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# PDF extraction fidelity and GPT-6.3 Astra costs

## Goal

Preserve what the page says and how its parts fit together through to the cited
values in `domain.json`. Make omissions visible and show what extraction costs.
Address the nine Open issues in `graveyard/decisions_and_backlog.md` using the
audit in `.standards/CONTEXT.md` and the user's decision below on authorized
recovery. Examples pair PDFs in `data/` with runs in `pydelity-output/`. Page
indexes start at zero.

## Constraints

- Target Level 3 (internally testable) for the Python library and CLI. Preserve
  established behavior outside the changes below. Keep the PDF as the only
  required input.
- Models decide meaning, order, grouping and schema. Code supplies evidence,
  preserves content and provenance, and checks consistency. Measurements are
  hints. No rules specific to a sample, document type, language, writing
  direction or provider belong in extraction or interpretation.
- No backwards compatibility is kept. Replace changed forms outright. Keep
  probe, prompt and output versions and their comments unchanged. Assess changed
  behavior in fresh output folders or with deliberate overwrite.
- The user approves names for settings, options, fields, hints, review issues,
  files and folders before implementation. Only user-approved public PDFs under
  500 KB qualify as test fixtures. Keep private samples out of fixtures and
  source control.
- Use stand-ins for automated tests and self-checks. Live acceptance runs
  require separate explicit approval of the documents and spend, use only Claude
  Opus 5.5 and record costs. Selection alone grants no permission to send a
  document.
- Raise only major review findings. On target inputs these cause wrong output,
  financial loss, a failed run or loss of a function needed for acceptance
  review. Record lesser issues as limitations. All acceptance conditions still
  apply.

## Non-goals

- No guarantee of perfect transcription or identical model decisions. No
  reconstruction of pixels absent from the source, general PDF sanitization or
  repair of unrelated defects.
- Leave Postponed work out unless a specific outcome below requires it. In
  particular, exclude snapping boxes to stored text, general document splitting,
  post-merge retries and a new repair stage.
- No consumer-specific schemas or adapters, KGForEdGlobal changes, hosted
  service, new web UI, telemetry or production rollout. No retrospective
  repricing of saved runs or invoice reconciliation.

## Work

### 1. Identify where each loss occurs

**Intent:** Target the first point where better evidence or a different decision
can help.

**Done when:**

- `AC-001`: For each issue, the design relates the audited source and saved
  result to the transformations, omissions, safeguards and evidence reaching
  each affected model and verifier. It distinguishes repeatable losses from
  variable readings, deliberate choices and untested assumptions.
- `AC-002`: Each proposed remedy is compared with plausible alternatives against
  the observed failure, including dependencies, disclosure, token and cost
  effects, cache reuse and regression risks. Any necessary Postponed dependency
  is justified against a specific outcome.

**Depends on:** None

### 2. Recover obscured content only with permission

**Intent:** Give the reader control over what extraction can reveal, including
material intentionally covered but still present in the PDF.

**Done when:**

- `AC-003`: Recovery is off by default. Users can explicitly authorize it for
  the selected PDF via a CLI option with a short form, JSON or YAML
  configuration, or a keyword argument to applicable sync and async Python
  functions. Direct options override configuration. Permission to spend or to
  process a different PDF cannot enable recovery.
- `AC-004`: The default log and HTML report explicitly say that recovery of
  intentionally concealed content is off, even when intent is unknown. The
  notice neither discloses hidden values nor claims to detect redactions or
  sanitize the PDF.
- `AC-005`: Without authorization the pipeline neither seeks concealed content
  nor reveals it through new evidence, hints, corrections or downstream reuse. A
  run with recovery off cannot inherit recovered content from cached or saved
  results of an authorized run. Existing whole-PDF uploads remain a separate
  exposure.
- `AC-006`: With authorization, extraction and its verifier can compare the
  rendered page with legible evidence beneath separate overlays, including
  intentional concealment. On `handwritten` index 0 the obscured digits in all
  six phone numbers and the obscured email characters are visible to both.
  Accepted readings reach cited domain values intact.
- `AC-007`: Supplementary evidence respects page placement and orientation,
  preserves visible annotations and excludes unrelated or off-page material.
  When the PDF no longer contains the covered content or it cannot be isolated,
  extraction keeps the visible evidence without inventing a reading.

**Depends on:** 1

### 3. Check proposed boxes against the page

**Intent:** Let the page verifier see that a numerically valid box misses its
content, even on a scan.

**Done when:**

- `AC-008`: With page verification enabled, the verifier sees where each
  proposed item and container lands on the upright page, matched to its answer
  reference, and can inspect the unmarked page. The misplaced heading and short
  table box on `handwritten` indexes 2 and 7 are visible without a text layer.
- `AC-009`: Page rotation, the survey turn and overlapping boxes preserve
  alignment. Malformed boxes and ambiguous references cannot silently point to
  other content or bypass checks. With verification off, the run pays nothing
  for this view.

**Depends on:** 1

### 4. Preserve handwriting across printed boundaries

**Intent:** Keep one answer readable without losing the form around it.

**Done when:**

- `AC-010`: Extraction and its verifier can record a handwritten answer in
  reading order across a printed rule while retaining distinct options, marks,
  blank cells and spans. Separate answers in adjacent cells remain separate.
- `AC-011`: After the table joins across pages, the schema and projection models
  and their verifiers can still follow the writing. For `handwritten` index 1,
  the accepted answer reaches the domain once, quoted in order from its sources,
  with both checkbox states intact and the unchecked option outside the
  sentence.

**Depends on:** 2 for the obscured example

### 5. Keep figures linked to the cells they illustrate

**Intent:** A reader should be able to find a picture from its cell and cite the
picture on its own.

**Done when:**

- `AC-012`: Proposal, mapping, projection and their verifiers see the relevant
  cell-to-figure links. A proposed schema can express the relationship. For
  `imnci` index 59, the populated domain associates 2, 3, 3, 2 and 2 pictures
  with the respective cells, keeping all 12 as independent figures with their
  own citations and pages.
- `AC-013`: Joins, spans, expanded columns and projection window boundaries
  preserve the association without duplicating the figure or allowing citations
  to unseen places. A deliberately excluded figure remains distinct from a
  missing link.

**Depends on:** 1

### 6. Distinguish outline, box and field evidence

**Intent:** Keep section boundaries, physical groups and the meaning of form
controls visible to the models.

**Done when:**

- `AC-014`: Schema proposal, mapping, projection and their verifiers see each
  relevant heading's outline status and assembly's reason for any omission. An
  omitted heading remains usable, including as a table or list title. For a
  schema following the outline, a heading role alone cannot turn an omission
  into a section. The model can organize the same text differently when the
  schema calls for it.
- `AC-015`: The same requests show each relevant box's label, pages, direct
  membership and enclosing chain across pages and windows. On `imnci` indexes
  55–56 the table sits in the outer box even though its section path runs
  through a heading in a child box. Neither hierarchy overrides the other.
- `AC-016`: Text, checkbox, radio, choice and signature types reach those models
  alongside prompts, values, options and states where present, even without
  widgets. Where the schema permits, the domain identifies both signatures on
  `get_photo` index 6 and distinguishes checkboxes from radio buttons with
  identical labels and states.
- `AC-017`: Models choose the representation. Code preserves proposed, edited
  and supplied schemas. A type, reason or generated description cannot
  substitute for printed evidence. Adding context alone cannot change record
  identity or order, make a box citable or weaken verbatim checks.

**Depends on:** 1

### 7. Report what the domain actually covers

**Intent:** Distinguish a copy or quote, a cited representation and missing
content without claiming a citation proves the reading correct.

**Done when:**

- `AC-018`: Coverage distinguishes verbatim support from specific value or
  record citations, including false states, marks and symbols. The 17 cited
  states across the three affected `handwritten` rows no longer produce false
  omissions. Dropping support for one exposes that gap even when the row or
  table is cited.
- `AC-019`: Missing non-text content, including a field with only a state, is
  discoverable. The 60 cited description-only `imnci` figures count as
  represented. Removing support for one exposes its omission independently of
  its cell. Truly empty cells need no citation.
- `AC-020`: A broad table or row citation, a partial quote or an inherited
  reference cannot hide missing cell content or a missing mark beside copied
  text. Partial text, intentional exclusions, missing placement, unknown paths
  and uncited content remain distinguishable.
- `AC-021`: The coverage file, loaded results, review issues and HTML report
  agree on affected places, pages and reasons. Intentional exclusions stay
  distinct from actionable omissions. Coverage alone never triggers a retry.

**Depends on:** 4, 5 and 6

### 8. Support GPT-6.3 Astra and account for spend

**Intent:** Price Astra even when users mix providers or enable optional steps.

**Done when:**

- `AC-022`: `pyproject.toml` requires
  `pydantic-ai-slim[anthropic,google,openai]` at least 2.82.0 and `genai-prices`
  at least 0.4.0. The regenerated `uv.lock` resolves compatible releases. Model
  profiles and default prices stay upstream.
- `AC-023`: Offline checks cover Anthropic, OpenAI including
  `openai:gpt-6.3-astra`, and the Google Gemini API across survey, extraction,
  page breaks, assembly, translation, schema and projection. Step overrides and
  verifiers retain the intended evidence, instructions, PDF transport, caching,
  streaming and provider output modes, including free-form projection.
- `AC-024`: Astra estimates match the requested model's rates for the estimated
  usage. Spend matches the returned model and actual reported usage, including
  cache reads and writes, input, output and applicable context tiers, counted
  once per request. Priced Astra calls have a recorded price source and no
  `unpriced_model` warning.
- `AC-025`: The ledger, step, run and folder totals, CLI and report reconcile
  across retries, verifiers, resumed work and reported partial usage. Explicit
  rates including zero take precedence. Unknown prices still warn and remain
  distinct from free usage.
- `AC-026`: An independent offline calculation against all 14
  `handwritten_indic_astra` usage records agrees with new pricing per request,
  step and total under stated tier and retention assumptions. The original
  ledger stays untouched.

**Depends on:** 1

### 9. Protect run controls, costs and saved work

**Intent:** Show the cost of extra evidence and avoid repeating valid work.

**Done when:**

- `AC-027`: Early and step estimates account for extra text and images,
  verification, cache assumptions and reuse. Request counts allow for check
  retries. The CLI shows expected cost and asks before spending. The optional
  budget accounts for changed inputs, concurrent requests and prior spend.
  Python never prompts and requires explicit permission to exceed the limit.
- `AC-028`: Unchanged current inputs resume without paying again. Changed
  evidence, permissions or settings prevent stale answers and dependent outputs
  from being presented as current. Turning verification on or off respects each
  step's reuse rules. Interrupted work remains resumable, and ordinary resume
  protects schema edits.
- `AC-029`: Measurements, including dropped-image hints, never force retries or
  failure. Strict failures, repeated model decisions and unusable responses keep
  their distinct outcomes. Each optional verifier uses its step's model,
  instructions and relevant evidence. A failed correction cannot displace a
  usable answer.
- `AC-030`: Across the changed paths, kept text, same-role joins, caption links,
  preceding-heading order, both title conventions, source citations, opt-in
  styles and fills, and whole-text plain and translated variants retain their
  established meaning.
- `AC-031`: The PDF alone still suffices. Interpretation stays independent of
  document type, language, writing direction and provider. Changed interfaces
  and outputs replace prior forms without compatibility aliases, fallbacks or
  migrations. Probe, prompt and output version values and comments remain
  unchanged.

**Depends on:** 2–8

### 10. Demonstrate the change and explain its limits

**Intent:** Give users reproducible checks and enough guidance to interpret a
run.

**Done when:**

- `AC-032`: Offline regression evidence compares the changed paths with
  `handwritten`, `imnci`, `get_photo` and `handwritten_indic_astra`, including
  checks with verification on and off. It separates model variability from
  reproducible losses and reports token, caching and spend effects without a
  cost target.
- `AC-033`: Tests cover success, missing evidence, denial of unauthorized
  recovery and failure paths without live calls. Lint, type, test and package
  checks pass for Python 3.13 and 3.14. Windows installation and use, CLI and
  applicable sync and async operations remain supported.
- `AC-034`: For Claude Opus 5.5 runs the user explicitly approves, the user can
  compare readings with the chosen source pages and see verification settings,
  remaining errors and recorded spend. Offline results for other providers stay
  separate.
- `AC-035`: The guides, examples and reference let a user run from a clean
  install, control recovery through all three interfaces, interpret citations
  and coverage, estimate costs and resume or refresh safely. They explain
  original PDF transmission even with recovery off, downstream disclosure and
  saved data when enabled, and overwrite risk to schema edits.

**Depends on:** 9
