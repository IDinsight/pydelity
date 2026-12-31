<!-- STANDARDS
Artifact: SCOPE
Cycle: simplify-pydelity-architectural-20261231T122338Z-d32f8ca1
-->

# Simplify pydelity's architecture

## Goal

Make pydelity easier to understand, maintain and extend safely, while it goes on
doing what 0.11.0 does. That release added about 28,000 lines of production code
in rounds of review and repair, and many of its safeguards now overlap. Keep
every protection the user decided on or the docs promise. Remove the code, saved
state and coordination those protections don't need. Showing with evidence that
a piece of complexity should stay is as good a result as removing it.

The baseline is the released 0.11.0 source (`86e174a`) as described in
`.standards/CONTEXT.md`. The **audited areas** are sections 1 to 5 of its
Relevant Existing Behavior: saved work, visible evidence, coverage evidence,
saved answers with planning and loading, and spending.

## Constraints

- **Guarantees stay.** Every guarantee in 0.11.0 holds unless the user approves
  a change to it. The design records an approved change with the conditions
  below that it affects, and it counts as an exception to those conditions only.
- **User decisions stand.** The settled decisions in
  `graveyard/decisions_and_backlog.md` are fixed. Items it marks as design
  choices may be revisited.
- **The contract sets the limit.** One writer uses an output folder at a time.
  The PDF, settings, schema and saved files stay unchanged during a call. Saved
  files are checked between calls. A copied or restored folder works.
- **No backwards compatibility is kept.** Changed interfaces and file formats
  replace the old ones outright. Folders written by 0.11.0 may not resume in the
  new version. Probe, prompt and output version values stay as they are.
- **Simplify, don't relocate.** No line-count targets, cosmetic file splits,
  generic frameworks or abstractions that only move complexity elsewhere.
- **Names.** The user approves any new name for a setting, option, field, hint,
  review issue, file or folder before it is built.
- **Offline by default.** Tests and self-checks use stand-in models. The user's
  PDFs in `data/` and saved runs in `pydelity-output/` are not changed.
- **Recovery tests.** The ten existing tests that recover covered content, and
  new ones like them, may run without asking again. They use made-up or approved
  fixture PDFs and stand-in models only. Recovering content from any other PDF
  needs separate approval.
- **One live check.** It uses Claude Opus 5.5 and runs before sign-off. The user
  approves the documents and the spend first. No other live call is made.
- **Reviews** raise major issues and leftover complexity. A major issue makes
  output wrong, loses money, fails a run or breaks something acceptance relies
  on. Leftover complexity is new or remaining code in the audited areas that is
  more complex than its guarantee needs. Lesser issues are recorded as
  limitations. A fix must not add guards for situations outside the contract.

## Non-goals

- New product features and Postponed work. The audit found no Postponed item
  that this work depends on.
- Repairing unrelated defects. The verdict rules that differ between judging and
  assembly, and the sentence about changed ledger lines in `guides/costs.md`,
  change only where a simplification touches them.
- Refactoring code outside the audited areas, except where it repeats their
  decisions or state.
- Curing known limits on scale. The bytes written to `current.json` and
  `cost_state.json` grow with the square of the document's size. That may
  improve but doesn't have to.
- Prompt changes, different model behavior or a cost target.

## Work

### 1. Decide what earns its place

**Intent:** Settle what each piece of complexity protects before changing it,
and show the user where giving something up would save the most.

**Done when:**

- `AC-001`: For each audited area, the design names every guarantee, whether a
  user decision, the docs or an earlier design choice requires it, the failure
  it prevents and the evidence that protects it. It marks each material piece of
  complexity as kept, simplified or removed, with the reason.
- `AC-002`: Each simplification is compared with leaving the code alone and with
  any realistic alternative, covering the guarantees it touches, its risks and
  the code, state and coordination it removes.
- `AC-003`: Before implementation starts, the user has a separate list of places
  where loosening a guarantee would remove a lot of code. Each entry gives the
  guarantee and its source, what a user would notice, the estimated savings with
  their basis, and a recommendation. The list covers at least the seven
  guarantees in section 6 of the project context and the explanation of damaged
  spending files.

**Depends on:** None

### 2. Simplify the audited areas

**Intent:** Reduce what a maintainer must read, hold in mind and keep in step to
make a safe change.

**Done when:**

- `AC-004`: Each fact about saved work has one authoritative record and one
  place that decides it. This includes a file's digest, the PDF's identity and
  recovery permission, the schema in use and whether a result is current. Any
  copy that remains is justified by a failure it prevents.
- `AC-005`: The 53-module import cycle, private names shared across modules and
  imports hidden inside functions are gone, or reduced to exceptions the design
  justifies. What a function needs from the open run is visible where it is
  called.
- `AC-006`: Code that only serves situations outside the contract is gone. This
  includes rereading files already checked in the same call, handling saved
  versions no release has written and checking again for changes that cannot
  happen during a call.
- `AC-007`: Overlapping ways of deciding whether content shows on a page are
  merged, or the design names the hidden content that each one alone catches. A
  run measures or draws a page again only when it needs something new from it.
- `AC-008`: Overlapping forms of coverage evidence and repeated passes over the
  same answer are merged, or the design names the incorrect result that each one
  alone prevents.
- `AC-009`: Rules and sequences that the steps repeat are written once unless
  the steps need to behave differently. This includes choosing a saved answer,
  accepting a correction, matching a review, and planning, running and loading a
  step.
- `AC-010`: A planned request and the folder's spending are each described once
  from estimate to final record, or the design justifies the extra copy. Text
  shown to users no longer doubles as an identifier. Code with no callers is
  gone.
- `AC-011`: For each special case that remains in the audited areas, the code
  says which wrong result it prevents, so a maintainer doesn't need the history
  to change it safely.
- `AC-012`: Measured the way the audit measured 0.11.0, the package has less
  code, saved and session state, coupling between modules and repeated work.
  Savings in one area are not offset by new code or indirection in another. Any
  audited area that doesn't improve has its reason recorded.

**Depends on:** 1

### 3. Keep what 0.11.0 guarantees

**Intent:** Users get the same results, privacy and protection of paid work.

**Done when:**

- `AC-013`: With the same PDF, settings and model answers, both versions deliver
  the same content in the page files, figures, verdicts, document, domain
  schema, domain data, coverage, review list and report. The public functions,
  CLI options and settings behave the same. An offline comparison of the two
  versions on the approved fixtures shows this.
- `AC-014`: With the same inputs, every model and verifier request carries the
  same instructions, images, PDF, evidence and hints as in 0.11.0, on Anthropic,
  Google and OpenAI.
- `AC-015`: An unchanged rerun sends no request. A changed input asks again only
  for the work the rerun guide says it affects. After a pause, a refused budget,
  a failure or a process killed at any point, the next run keeps every paid
  answer that 0.11.0 would keep and never presents a stale or half-written
  result as current.
- `AC-016`: A new strict failure on a saved answer earns a fresh request. Once
  it has used up its retries, an unchanged rerun doesn't pay for it again. A
  failed correction leaves a usable original in place. Turning on a verifier
  asks again only for what the guide says.
- `AC-017`: The PDF, a supplied schema and files pydelity did not write are
  never overwritten or deleted. An edited `schema_proposed.json` is protected on
  resume and is told apart from one pydelity generated.
- `AC-018`: Recovery stays off unless it is allowed for that PDF, and its
  results stay separate. Without permission, text, marks and field values that
  the displayed page doesn't show stay out of page prompts, spelling guides,
  comparisons and the survey's form facts. When visibility is uncertain, the
  hint is withheld and the run goes on.
- `AC-019`: Every distinction in the coverage table in section 3 of the project
  context still prevents the incorrect result listed for it. Coverage alone
  never causes a retry.
- `AC-020`: No request leaves without an approved plan and a reservation under
  `max_cost`. Each response is counted once. A request that may have been billed
  stays counted as unknown, and an incomplete history counts as a possible
  overrun. Estimates still come before spending and show what they show today.
- `AC-021`: Models still decide meaning, and code checks consistency.
  Measurements never send an answer back or fail a run. Nothing depends on a
  document type, language, writing direction or provider.
- `AC-022`: Where duplicate rules disagree today, merging them doesn't settle
  the difference silently. The user chooses which behavior stays before it is
  built.
- `AC-023`: On the audit's measured cases, a first run, an unchanged rerun and
  `load` take no longer than in 0.11.0 beyond measurement noise. Bytes written
  and page measurements don't increase.

**Depends on:** 2

### 4. Prove it and explain it

**Intent:** Leave lasting evidence that a later change can rely on. The last
cycle's interruption and random-document checks were not kept.

**Done when:**

- `AC-024`: Every guarantee whose code changes has a permanent offline test that
  fails when the guarantee is deliberately broken. This includes the gaps the
  audit found: a process killed during a save, valid content edited into a saved
  file, results of another PDF or another recovery permission, saved answers
  that newly fail or have used up their retries, lost, torn, restored or edited
  spending records, each kind of hidden content and values that name their own
  support.
- `AC-025`: The full test suite, doctests, lint, type and docstring checks, docs
  build and package build pass on Python 3.13 and 3.14. Installing and using
  pydelity on Windows still works.
- `AC-026`: On documents and spend the user approves, one run on Claude Opus 5.5
  finishes, its recorded spend agrees across the ledger, `run.json` and the
  report, and an unchanged rerun sends nothing. The user can compare its
  readings with the source pages.
- `AC-027`: The guides, reference and README match the resulting behavior
  wherever it changed, including any trade-off the user approved. They tell
  users to start a fresh output folder if folders from 0.11.0 no longer resume.

**Depends on:** 2 and 3

## Assumptions

- The stand-in providers can drive 0.11.0 and the new version with the same
  answers, so the two can be compared offline.
- Commit `91d0c6f` holds the reasoning and review findings behind the current
  design. Only the local reflog keeps it, so git may remove it.
- The user approved none of the trade-offs so far and may approve some after
  seeing the list in `AC-003`.
