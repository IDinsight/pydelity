<!-- STANDARDS
Artifact: SCOPE
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
-->

# Projection: fill the domain schema

## Goal

pydelity turns a PDF into `document.json`, then proposes a domain schema for the
document's content, or maps the document to the user's schema, and records in
`schema_notes.json` which part of the schema each section, box and unit fills.
Nothing fills the schema yet.

Projection is the step after the domain schema. It fills the schema with the
document's content and writes `domain.json`, which a program can read without
opening `document.json`. It also writes a coverage report that shows which
content nothing in `domain.json` cites, which copied text needed another try,
and where answers disagreed. Projection works like the steps before it. It runs
from the CLI, the config file and Python, resumes, keeps to the spend controls,
puts its problems on the review list and in `report.html`, and has a guide and
reference pages.

A run must also finish on a PDF too long for one request. The survey, assembly's
outline, the domain schema and their verifiers each send the whole PDF, and a
chain request sends an image of each page it spans. On a long PDF such a request
passes the model's context window and stops the run, as the domain schema did on
a 204-page teacher's guide.

Real runs also show proposed schemas that give some printed text no field of its
own. Text printed in two languages, or a value printed in two places, shares one
field, so the answers that fill it disagree. A heading printed above a list or
table has no field, so projection leaves it uncited or puts it in another field.
The proposal's default instructions give such text its own field, and projection
fills a heading's `x-verbatim` field on the object that holds the list or table.

Last, every step's `prompts.py` module hands over its requests' messages as the
shared `PromptPair` where a request fits that shape.

## Constraints

- Projection reads `document.json` and `schema_notes.json` from the run's output
  folder. The notes hold the schema in use (`domain_schema`), its source
  (`proposed`, `edited` or `user`) and the entries that place each unit
  (`sections`, `before_first_heading` and `parts`). They belong to the
  `document.json` whose evidence pack hash they record.
- Projection fills any schema the accepted keyword subset allows, from any of
  the three sources. Neither input is guaranteed to pass its own checks.
- Document-type agnostic. No core logic, prompt, output field or default may
  assume a document type, language or writing direction. Document knowledge
  comes only from the survey's profile, the domain schema and projection's own
  instructions.
- The established design rules apply. The model decides, and code gathers
  inputs, checks answers and records provenance. A check may send an answer back
  within `check_retries`, and a final answer still failing it is kept and
  listed. A hint never sends an answer back. A run stops only on an unusable
  answer or a provider error after the provider retries. A verifier is a second
  request to the step's own model, on all of the step's work or none, and its
  correction is kept only when it passes every check. Each model gets one
  structured-output mode: prompted on Anthropic, native on OpenAI where the
  model supports it. pydelity keeps and checks no per-model limits.
- Every Python function that runs has an async twin with an `a` prefix, and
  `load` stays sync. The CLI asks once before spending (`--yes` answers yes),
  and Python never asks.
- The user approves the names of settings, CLI options, files and folders before
  the build step that creates them. The step's package is
  `src/pydelity/projecting/`. Every CLI option has a short form, and there is no
  `--quiet`.
- Shipped code, config, docstrings and docs never mention the development
  process: no dates, DEV or AC IDs, cycles, STANDARDS roles, KGForEdGlobal or
  numbered steps.
- No backwards compatibility is kept. A setting, CLI option, function, output
  field or file format this work changes is replaced outright, with no aliases,
  deprecation warnings, migrations or fallbacks for older files. Output
  `schema_version`s and `PROMPT_VERSION`s stay at their first value.
- Automated tests mock every model call and make no network call to a provider.
  Test PDFs are real public documents the user approves, under 500 KB each.
- Python 3.13 and 3.14. Scripts, `just` recipes, hooks and CI work without
  `.standards/`. A new runtime dependency's minimum version is its latest stable
  release on the day it is added.
- Target maturity: Level 3 (internally testable).
- When a request passes the model's context window, the survey reads the PDF in
  page ranges and assembly joins a chain in overlapping windows of pages, so
  both finish on a PDF of any length and keep every page as a PDF page or image.
  The outline and the domain schema may leave out PDF pages but not their
  content, which goes as text instead, and have to finish only when the text
  they send fits in one request. This takes up the pushed items on an evidence
  pack longer than one request and on very long chains within these bounds, and
  overrides `next_cycle_inputs.md`'s non-goal on splitting or a chunked survey
  for PDFs a provider rejects as too large (the user's choices, 2026-12-08).
- Acceptance rests on the user's review of real runs on Anthropic models, with
  mocked tests showing that every projection request also works on OpenAI (the
  user's choice, 2026-12-07).
- Reviews raise only major issues. On input the release targets, a finding must
  make the delivered output wrong, lose money, fail a run, or break a function
  the acceptance review relies on. Smaller problems are recorded as limitations
  (the user's choice, 2026-12-07).

## Non-goals

- Changes to the domain schema step other than two: work item 10 changes how its
  requests carry a PDF too long for one request, and work item 12 adds rules to
  the proposal's default instructions. Its checks, accepted keyword subset, the
  notes' format, the mapping's instructions and the rule that places each unit
  stay as they are, and projection reads them as they are.
- Filling a heading's field that is not an `x-verbatim` string, which a user's
  or edited schema may give, from the content of the list or table below it.
  Such a field is filled only as before this work (the user's choice,
  2026-12-09).
- Changing records that follow what the PDF prints: a card printed on each
  language's page stays two records, and a QR code printed with no text stays a
  record whose fields are all `null` (the user's choice, 2026-12-09).
- Plain versions or translations of a value that copies only part of a text,
  such as a key taken from a longer heading (moved to **Pushed to later steps**
  in `artifacts/next_cycle_inputs.md`).
- Any change to KGForEdGlobal, an adapter from `domain.json` to its KG, and KG,
  Learning Component and Learning Progression logic. `domain.json` holds no
  consumer-specific fields.
- A parity target with KGForEdGlobal's CAPS KG (the brief's E16), and a
  pass/fail target for cost or for the estimate's accuracy.
- A `--review-schema` option. The one `pause` setting covers checking the schema
  before projection.
- Items under **Pushed to later steps** that name another step or no step yet,
  such as content that continues between pages that do not follow each other, an
  outline longer than one answer, filled-down table views, and a stage that
  fixes review issues.
- Changing `PromptPair` so it holds several text parts, so that requests whose
  user text comes in several parts could use it too.
- Page ranges for assembly's outline and the domain schema. They send text in
  place of PDF pages instead (the user's choice, 2026-12-08).
- A document whose text for a step is too long for one request on its own, and a
  PDF a provider rejects for its file size or page count rather than its tokens.
  Such a run still stops.
- A hosted service, a web UI beyond the HTML report, telemetry and other Level 4
  features.

## Work

### 1. Fill the schema from the document

**Intent:** Turn `document.json`'s content into the structure the domain schema
describes, with each value traceable to the document and checked against it, so
a program can use `domain.json` on its own.

**Done when:**

- `AC-001`: Projection sends each unit of `document.json`'s reading flow to fill
  the schema node that the notes' most specific entry gives it. That is the
  unit's own `parts` entry, else the entry of the innermost box holding it, else
  its section's entry, else `before_first_heading` for a unit before the first
  heading. Content that its entry leaves out with a reason, or that no entry
  places, is not sent to be filled.
- `AC-002`: The part of `domain.json` that fills the schema validates against
  the schema in use (JSON Schema draft 2020-12, with `x-` annotations ignored).
  When it still fails after projection's check retries, `domain.json` is written
  anyway and each failure is on the review list.
- `AC-003`: Each object in `domain.json`, and each `x-verbatim` string, cites
  the places in `document.json` its content came from. A place is a unit, or a
  list entry, table row or table cell within one.
- `AC-004`: Every citation in `domain.json` names a place that exists in the
  `document.json` projection read. An answer that cites a missing place, or a
  place outside the content its request was given, is sent back within
  projection's check retries, and a final answer that still does so is listed on
  the review list.
- `AC-005`: Each `x-verbatim` string in `domain.json` copies word for word the
  printed text (`text`, not its plain version or translation) of the places it
  cites, all of it or a part, with only whitespace and list markers allowed to
  differ. It is compared with the places it cites and with no other text. A
  string that still differs after projection's check retries is kept and listed
  on the review list.
- `AC-006`: Next to each `x-verbatim` string that copies a whole text from
  `document.json`, `domain.json` gives that text's plain version and translation
  as `document.json` holds them, or `null` where it holds none. A string that
  copies only part of a text gets neither (the user's choice, 2026-12-07).
- `AC-007`: Each citation in `domain.json` gives the pages of the place it
  cites, so a reader can find where a value came from in the PDF without
  `document.json` (the user's choice, 2026-12-07).
- `AC-008`: When only the plain versions or translations in `document.json`
  change, a run updates their copies in `domain.json` and makes no projection
  request.
- `AC-056`: When the notes place a heading's unit at a node inside an object,
  such as a list or table the object holds, and the schema gives that object an
  `x-verbatim` string field for the heading, `domain.json` fills that field with
  the heading's text and cites the heading.

**Depends on:** None.

### 2. Merge the answers into one tree

**Intent:** Projection fills the schema in many requests. Their answers must
come together as one tree whose objects keep the same identity across requests
and runs, in document order, with disagreements made visible.

**Done when:**

- `AC-009`: Each object in `domain.json` has an ID built from its key path: the
  property names and `x-key` values from the root down to it, with the cited
  places standing in for the key of an array keyed by position. The same inputs
  give the same IDs.
- `AC-010`: Objects that different requests give with the same key path are one
  object in `domain.json`, with the arrays inside them merged by `x-key`. When
  requests give one of its fields different values, `domain.json` keeps one
  value, and the review list names the object, the field and each value with its
  citations.
- `AC-011`: The items of an array whose `x-key` is `"position"` are told apart
  by the `document.json` places they cite, such as a table's unit and row or a
  list's unit and entry. Two requests that cite the same place give one item,
  and items that cite different places stay apart.
- `AC-012`: The items of each array in `domain.json` follow the reading order of
  the content they cite in `document.json`.

**Depends on:** 1.

### 3. Report coverage

**Intent:** Show the user what the filled schema leaves out and where the
answers needed work, so they can judge `domain.json` without reading every
value.

**Done when:**

- `AC-013`: Projection writes a coverage report that lists, by section, each
  place in `document.json`'s reading flow whose content no value in
  `domain.json` cites, either directly or through a place that holds it. The
  report tells apart content the notes leave out with a reason, content no entry
  places, and content sent to be filled that nothing cites.
- `AC-014`: The coverage report lists each check retry caused by an `x-verbatim`
  string that differed from its cited text, and each merge conflict that
  `AC-010` puts on the review list.

**Depends on:** 1, 2.

### 4. Work with any valid schema and imperfect inputs

**Intent:** Projection has to fill whatever schema the earlier steps hand it,
from a document that may keep earlier failures, on either provider.

**Done when:**

- `AC-015`: Projection's requests work on Anthropic and OpenAI for every schema
  the accepted subset allows, from each of the three sources, including a `$ref`
  that refers to itself, `anyOf` beside `type`, `"x-key": "position"` and other
  `x-` annotations. The schema files the domain schema step wrote and the user's
  schema file stay unchanged.
- `AC-016`: Projection runs to the end and writes `domain.json` and the coverage
  report on inputs that keep failures from earlier steps. These include a
  `document.json` with `chain_split` units, `verdict_not_applied` issues, or
  `null` plain versions and translations, a proposal still failing a check, such
  as a section given twice, and a user schema keyed by fields the document does
  not print, with record types no entry reaches, or with no `other_text` or an
  `other_text` of another shape.
- `AC-017`: A run stops in projection only on an unusable answer (none in the
  answer format within the retries, a refusal, or used-up output tokens) or a
  provider error after the provider retries. Python raises projection's own
  error type, and the CLI shows the error.
- `AC-018`: Projection fills only from schema notes made for the `document.json`
  it reads. When `document.json`'s printed content has changed since the notes
  were made, the domain schema runs again before projection.

**Depends on:** 1.

### 5. Control when projection runs and what it spends

**Intent:** Give projection the per-step settings, pause, stopping point, cost
estimate and spend control the other steps have, so the user decides when and
how much projection spends.

**Done when:**

- `AC-019`: Projection's model is `advanced.<step>.model` when set, else the
  global `model`, else projection's own default `anthropic:claude-opus-5-5`.
  `advanced.<step>.effort` sets its effort, `high` by default.
- `AC-020`: Projection has a verifier, off by default, turned on by `verify`
  (`--verify`/`-vf`) or by `advanced.<step>.verify` (`null` follows `verify`, no
  CLI option), with a `Config.verify_<step>` property. The verifier reviews all
  of projection's answers or none, its correction is kept only when it passes
  every check, and the problems it finds go on the review list.
- `AC-021`: `advanced.<step>.instructions`, set from the config file or Python
  with no CLI option, are sent only to projection's models.
- `AC-022`: With `pause` on, a run that wrote a new domain schema proposal or
  mapping stops before projection. With `pause` off, or when the domain schema
  reused its notes, the run goes on to projection.
- `AC-023`: A run can end once the domain schema is made, skipping projection,
  through a setting available from the config file, Python and the CLI, where
  its option has a short form. A default run goes on through projection (the
  user's choice, 2026-12-07).
- `AC-024`: The cost estimate before a run includes projection's expected cost
  and request count when projection will run without a pause before it. It
  leaves projection out when the run will pause before projection or end before
  it, and prices projection's verifier only when the verifier runs.
- `AC-025`: Projection's requests are held to `max_cost` as the other steps'
  requests are. The CLI asks at most once per run before the folder's spend
  could pass it, and Python raises `BudgetExceededError` unless
  `allow_over_max_cost` is set.
- `AC-026`: Run again after an interruption during projection, a run asks only
  the projection requests that have no saved answer. A rerun with unchanged
  inputs makes no projection request. A change to `document.json`'s printed
  content, the schema notes, or projection's model, settings or instructions
  makes projection ask again the requests the change affects, and `overwrite`
  redoes projection.

**Depends on:** 1.

### 6. Use projection from Python and the CLI, with its records

**Intent:** Make projection reachable and visible the way every other step is.

**Done when:**

- `AC-027`: Python has a sync and async pair that runs or reuses the earlier
  steps, then projection, and returns projection's output without pausing or
  asking. `run` and `arun` include projection, `RunResult` returns its output,
  and `load` returns that output only when it matches the `document.json` and
  schema notes it was made from.
- `AC-028`: The CLI runs projection as part of a default run, names its outputs
  in the run summary and shows its errors. The warning for missing page files
  names projection among the steps it skips.
- `AC-029`: `run.json` records projection as a step with its outputs and review
  issues, and `cost.jsonl` names each projection request's agent and target.
- `AC-030`: `report.html` lists projection's review issues and shows the
  coverage report.

**Depends on:** 1 to 5.

### 7. Document projection

**Intent:** Users and consumers can learn what projection does and what its
outputs hold.

**Done when:**

- `AC-031`: Generated reference pages cover `domain.json`, the coverage report,
  and projection's settings and checks, and CI's check for stale generated pages
  passes.
- `AC-032`: The docs site has a projection guide in its sidebar that explains
  how projection fills the schema, what `domain.json` and the coverage report
  hold, how to end a run before projection, and projection's settings. The
  README and docs describe projection wherever they describe the pipeline's
  steps, and `just docs-build` passes.
- `AC-044`: The guides and generated reference pages say what a run does when a
  request passes the model's context window: that the survey then reads the PDF
  in page ranges and assembly joins a long chain in overlapping windows, which
  requests send text in place of PDF pages, what the review list shows, and that
  a document whose text alone is too long for one request stops the run. No page
  still says such a request stops the run when the text fits.

**Depends on:** 1 to 6, 10.

### 8. Meet the project's quality gates and conventions

**Intent:** Keep the new step to the same standard as the released steps.

**Done when:**

- `AC-033`: Automated tests cover projection on mocked Anthropic and OpenAI
  providers, every kind of projection request including the verifier, with
  canned answers for at least `irs_form_1040a_1965_scan`, and make no network
  call to a provider.
- `AC-045`: Automated tests on mocked Anthropic and OpenAI providers that reject
  a request as too long cover each kind of request under `AC-047`, `AC-048` and
  `AC-049`, the review list entries of `AC-041`, the reuse and `max_cost` hold
  of `AC-043`, and the stop of `AC-042`, and make no network call to a provider.
- `AC-034`: `just lint`, `just test` and `just build` pass as CI runs them, and
  `coverage_badge.svg` matches the one `just test` writes.
- `AC-035`: No projection prompt, code path, output field or default names or
  assumes a document type, language or writing direction.
- `AC-036`: Shipped code, config, docstrings and docs that this work adds or
  changes do not mention the development process.

**Depends on:** 1 to 7, 10 to 12.

### 9. Accept projection on real runs

**Intent:** The user judges projection's output on real documents, as with every
earlier step.

**Done when:**

- `AC-038`: The user reviews real runs that include projection, on Anthropic
  models and PDFs of their choice covering a two-column right-to-left PDF, a
  Chinese or Japanese PDF, a tax or fillable form, a slide deck or image-heavy
  PDF, and CAPS, and accepts them. Each run's spend, from its `cost.jsonl`, is
  reported. Real runs use the user's API keys only with their go-ahead.
- `AC-046`: The user reviews a real run on Anthropic models, on the Pulaar
  teacher's guide or another PDF of their choice whose whole-PDF request passes
  the model's context window, that runs through projection, and accepts it. The
  run's spend, from its `cost.jsonl`, is reported.

**Depends on:** 1 to 6, 10.

### 10. Finish a run on a PDF too large for one request

**Intent:** A run on a long PDF stopped at the domain schema: the Pulaar
teacher's guide (204 pages) sent 1,128,854 tokens, the PDF and the evidence
pack, to a model that takes 1,000,000. Its survey (511,144 tokens) and outline
(621,192) fit, but would not on a PDF about twice as long, and a chain over many
pages can pass the limit too. A run has to finish on such a PDF, with each
step's model still given the whole document's content. The survey, which runs
before any text is extracted, reads the PDF in page ranges, and assembly joins a
long chain in overlapping windows of pages. The outline and the domain schema
send text in place of PDF pages, so long as the text fits in one request.

**Done when:**

- `AC-047`: When the survey's request passes the model's context window, the
  survey reads the PDF in page ranges, one request each, and combines their
  answers into one `pdf_survey.json` for the whole PDF, and the run goes on.
  Every page reaches the survey's model as a PDF page, whether or not the PDF
  stores its text. The survey's verifier does the same when its request passes
  the context window.
- `AC-048`: When a request that carries the whole PDF passes the model's context
  window (assembly's outline, the domain schema's proposal or mapping, or the
  verifier of either), the step still gets its answer and the run goes on. The
  step's model still gets every page's content, as PDF pages or as the
  document's text.
- `AC-049`: When a chain request's page images pass the model's context window,
  assembly joins the chain in overlapping windows of pages, one request each,
  and combines their answers into the chain's units, and the run goes on. Every
  page of the chain reaches the model as an image, with the text of its items.
- `AC-041`: The review list, in `run.json` and `report.html`, names each request
  under `AC-048` that left out PDF pages, with its step and the pages its model
  did not see as PDF pages.
- `AC-042`: When the text a step has to send passes the model's context window
  on its own, the run stops with an error that names the step and says the
  document's text is too long for one request to that model.
- `AC-043`: The requests a step makes under `AC-047`, `AC-048` or `AC-049` are
  held to `max_cost` as every other request is, and a rerun with unchanged
  inputs reuses their saved answers and asks the model nothing again for them.

**Depends on:** None.

### 11. Build request messages with the shared class

**Intent:** Every step's `prompts.py` module should hand its requests' messages
over in the same shape, `PromptPair` from `utils/prompts.py`, where the request
fits it, so the steps read alike (the user's choice, 2026-12-08).

**Done when:**

- `AC-050`: Every `prompts.py` module builds the messages of each request that
  has one system message and one user text as a `PromptPair` from
  `utils/prompts.py`, with no class of its own of that shape. A request whose
  user text comes in several parts may keep its own class. No text a request
  sends changes.

**Depends on:** None.

### 12. Give text printed twice, and headings of lists and tables, their own fields

**Intent:** Real runs show proposals that leave some printed text no field of
its own. The Afrikaans teacher's guide prints its content in two languages and
some values in two places, which share fields, so the answers that fill them had
47 `values_differ` conflicts. The gpf_reading guide prints headings above lists
and tables that have no field: four are uncited and "TABLE 5…" became Grade 1's
title; gpf_math has four such headings and the Wolof math guide eight. The user
chose both rules on 2026-12-09, after a test of the first as
`advanced.schema.instructions` took the Afrikaans guide's conflicts to 0.

**Done when:**

- `AC-052`: The domain schema proposal's default instructions, which its
  verifier also follows, tell the model to give each language its own field for
  every text the PDF prints in more than one language, for every field, list and
  record and not only titles, and, for a value printed in more than one place,
  to say in the field's description which place fills it and whether a printed
  label is part of the value. These instructions name no language, document type
  or writing direction.
- `AC-053`: The domain schema proposal's default instructions, which its
  verifier also follows, tell the model to give each heading printed above a
  list or table a field of its own outside the list's or table's items, so that
  no item has to hold the heading. These instructions name no language, document
  type or writing direction.
- `AC-054`: The domain schema guide says how a proposal treats text printed in
  more than one language or place and a heading printed above a list or table.
- `AC-055`: The user reviews real runs on Anthropic models with the default
  instructions and no `advanced.schema.instructions`, on the Afrikaans teacher's
  guide and on a PDF of their choice that prints headings above lists or tables,
  such as the gpf_reading, gpf_math or Wolof math guide, and accepts them. On
  the Afrikaans guide no `values_differ` conflict comes from text printed in two
  languages or in two places, the English resources and back-cover values are
  kept, and `domain.json` quotes each week's printed label, the WEEK 1 to WEEK
  10 page tabs. On the other PDF each heading printed above a list or table
  fills its own field. Each run's spend, from its `cost.jsonl`, is reported.

**Depends on:** 1, 2.

## Retired Acceptance Identifiers

- `AC-037`: Replaced by `AC-038`, which drops each real run's estimate. The user
  has none for the eleven runs made so far. Spend stays reported (the user's
  choice, 2026-12-08).
- `AC-039`: Replaced by `AC-047` for the survey and its verifier, which read a
  PDF too long for one request in page ranges, and `AC-048` for the outline, the
  domain schema and their verifiers, which keep sending text in place of PDF
  pages (the user's choice, 2026-12-08).
- `AC-040`: Replaced by `AC-049`. A chain too long for one request is joined in
  overlapping windows of pages that keep every page image, in place of leaving
  some images out (the user's choice, 2026-12-08).
- `AC-051`: Replaced by `AC-056`, which covers only a heading's field that is an
  `x-verbatim` string (the user's choice, 2026-12-09).

## Assumptions

- Release: one `feat:` commit, not marked breaking, which release-please turns
  into 0.7.0.
- `domain.json` and the coverage report are pydelity's outputs, like
  `document.json`. Hand edits to them are not kept.
- The user's review of CAPS may compare `domain.json`'s hierarchy with
  KGForEdGlobal's hand-written CAPS config (the brief's E16), as the user's
  judgment and not as a parity target.
- The brief's "Step 6 (projection) design points" (windows, ancestor keys,
  pointer mode, merging) and the pushed item on sending the domain schema to a
  provider as an output schema are input for Architect, not scope.
- How a step finds that a request passes the model's context window, which pages
  it then sends as text, how the survey picks its page ranges, how assembly cuts
  a chain into windows, and how either combines its answers are Architect's
  choices, within the constraint that pydelity keeps and checks no per-model
  limits.
- At the Pulaar guide's rate of about 2,500 tokens a page, the survey passes a
  1,000,000-token window at about 400 pages, and its longest chain request took
  17,568 tokens, so the real run in `AC-046` may need neither page ranges nor
  chain windows. `AC-045`'s mocked tests cover them.
- The cost estimate may still price pages a step ends up sending as text. It has
  no accuracy target.
- For `AC-050`, assembly's outline and plain-version requests and translation's
  request each have a class of `PromptPair`'s shape today (`OutlinePrompts`,
  `PlainPrompts`, `TranslationPrompts`). Assembly's chain and decision requests,
  page-break verification's requests and the verifiers' requests send their user
  text in several parts, around page images or as separate texts.
- Where the rules of `AC-052` and `AC-053` go in the proposal's instructions,
  and their words, are Architect's and Developer's choices. The user's tested
  text in `pydelity-output/real-0.6.0d/schema-rule-test.yaml` is a starting
  point, but its examples name languages and one guide's content.
- Why the test's proposal dropped the week label is not known. `AC-055` asks
  only that a default run's `domain.json` quotes it.
- A heading's field on the object that holds a list or table (`AC-053`) is
  filled only when projection keeps an answer that fills a field on that object
  (`AC-056`).
