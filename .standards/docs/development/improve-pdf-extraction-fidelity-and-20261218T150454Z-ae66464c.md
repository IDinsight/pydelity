<!-- STANDARDS
Artifact: DEVELOPMENT
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Development Plan

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `Mode`:
`STEPWISE` `User Style`: `tony` `User Style Locked`: `true` `Status`: `IN_PROGRESS`
`Verification Cadence`: `AFTER_IMPLEMENTATION` `Current Increment`: `NONE`

## Implementation Contract

- `Scope`:
  `.standards/docs/scope/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md`
- `Architecture`:
  `.standards/docs/specs/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md`
- `Request`:
  `Preserve PDF evidence through cited domain values across the nine open issues. Bind recovery to explicit PDF permission, show accurate coverage and account for Astra and mixed-provider spend. Reconcile all 32 open implementation findings and 27 additional user-requested cases across 18 batches. Preserve resolved controls. Obtain explicit approval for the material plan revision before implementation.`

**Approved revision**

The user explicitly approved the revision with SHA-256 prefix
`52c66de480f77305`, including all 62 steps, 18 batches, dependencies,
[listed names](#names-requiring-approval), changed contracts and locked
`tony` style. Preserve STEPWISE pauses after each implementation step.
The
[first corrective step](#dev-007--restrict-stored-hints-to-attributable-visible-evidence)
addresses the sole P0,
[F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012),
by withholding uncertain control states and invalidating unsafe saved evidence
together. Approval grants no permission to spend, send a PDF, recover
obscured content, erase outputs or commit.

Thirty-seven of 62 approved steps are done. DEV-001 and DEV-010 carried forward.
DEV-007, DEV-019, DEV-002, DEV-020, DEV-022 and DEV-023 remain complete.
DEV-024 now preserves the linked images identified by the
[report check](#major-report-issue-found-after-dev-005).
DEV-021 now covers both the linked ledger from the
[first check](#developer-self-check-before-dev-005) and the unrecognized
file from the [second check](#major-issues-after-the-ledger-link-correction).
All four requested repairs are complete. DEV-004 protects schema permission
at read time and verifies the original proposal folder. DEV-025 tracks
explicit local selections across aliases and directory renames.
DEV-005 records durable dispatch intents and response receipts.
DEV-026 reconciles interrupted ledger writes. The user selected the
DEV-024 correction after DEV-026, then continued with DEV-027.
DEV-027 preserves evidence across repeated partial restores. DEV-028 reports
incomplete accounting and checks it before spending. DEV-003 preserves
validated paid work through suspension and refusal. DEV-029 reuses
intact answers after interrupted publication. DEV-030 preserves survey
decisions and reviews across equivalent measurements. DEV-008 reuses
visible readings after a matching local failure. DEV-006 distinguishes
planned counts from fixed ceilings and discloses retained disagreements.
DEV-031 refreshes estimates as chains, mappings and replacement requests
become known.
DEV-032 checks each request against the disclosed plan for that invocation.
DEV-033 checks pending work together with reservations and prior spend.
The second group 3 check confirmed the DEV-006 correction and found
one further spending issue. The [DEV-027 correction](#second-group-3-check-and-correction)
is complete. The [third check](#third-group-3-check-and-correction) corrected
DEV-026 for overlapping losses. The [fourth check](#fourth-group-3-check-and-correction)
corrected DEV-026 for successive torn rows.
The [fifth check](#fifth-group-3-check-and-correction) corrected DEV-031
to include remaining assembly work after a break decision.
The [sixth check](#sixth-group-3-check-and-correction) corrected DEV-031
to include pending survey ranges, chain windows and reviews after a split.
The [seventh check](#seventh-group-3-check-and-correction) corrected DEV-006
to include all requested steps in standalone spending plans.
The [eighth check](#eighth-group-3-check-and-correction) corrected DEV-006
to disclose work when an assembly review can remove an expected pause.
The [ninth check](#ninth-group-3-check) found no further major issue.
DEV-034 begins group 4 by keeping impossible table joins from dropping
rows or stopping assembly. DEV-035 keeps mixed source content attached
to its places through assembly, projection and restart.
DEV-036 keeps malformed proposed keys from controlling record merges.
The [first group 4 check](#first-group-4-check-and-correction)
corrected DEV-035 so assembly keeps mixed items whole and detects
overlapping omissions before copying a chain.
The [second group 4 check](#second-group-4-check-and-correction)
corrected DEV-035 so requests retain both printed texts and include
placed pictures even when a mixed item links to another table or itself.
The [third group 4 check](#third-group-4-check-and-correction)
corrected DEV-035 so joined cells keep pictures from mixed items
in source order on first assembly and restart.
The [fourth group 4 check](#fourth-group-4-check) found no further major issue.
The [group 1 recheck](#group-1-check-and-correction-after-group-4)
corrected DEV-007. Covered control marks no longer change image hints,
fill comparisons or nearby spelling evidence in the reproduced cases.
The [second group 1 check](#second-group-1-check-and-correction)
corrected DEV-007. A disabled layer no longer distinguishes a pair of
visually identical controls in the reproduced cases.
The [diagnostic correction](#second-group-1-diagnostic-correction)
restored DEV-019. Missing resource names stay out of direct MuPDF
output during the public operations checked.
The [third group 1 check](#third-group-1-check-and-correction)
corrected DEV-007. A visible word on a covering widget no longer
qualifies the answer beneath it for a value hint.
The [fourth group 1 check](#fourth-group-1-check-and-correction)
corrected DEV-007. When either drawing depends on missing page
resources, both control states now remain unknown.
The [fifth group 1 check](#fifth-group-1-check-and-correction)
corrected DEV-007. Printed marks can no longer pass as plain frames
or disclose the control state in the spelling guide in the cases checked.
The [sixth group 1 check](#sixth-group-1-check-and-correction)
corrected DEV-007. Covered entries no longer change nearby labels
or replacement values in the reproduced cases.
The [seventh group 1 check](#seventh-group-1-check-and-correction)
corrected DEV-007. Covered pictures and fills no longer change
verifier hints or review in the reproduced cases.
The [eighth group 1 check](#eighth-group-1-check-and-correction)
corrected DEV-007. In the cases checked, covered letters no longer
change the visible label or duplicate its replacement in either agent's
spelling guide.
The [ninth group 1 check](#ninth-group-1-check-and-correction)
corrected DEV-007. Transparent marks no longer identify the selected
choice by removing its printed label in the cases checked.
The [tenth group 1 check](#tenth-group-1-check-and-correction)
restored DEV-007. Clipped marks no longer distinguish the identical
displayed forms in the reproduced cases.
The [diagnostic fix](#tenth-group-1-diagnostic-correction) restored
DEV-019. Visibility callback errors no longer reach process output
in the cases checked.
The [eleventh group 1 check](#eleventh-group-1-check-and-correction)
restored DEV-007. In the cases checked, pictures and fills hidden
by clipped paint, shading or masks no longer change verifier requests
or saved review.
The [twelfth group 1 check](#twelfth-group-1-check-and-correction)
restored DEV-007. Moving a masked mark between identical displayed
choices no longer reveals its position through missing label or
field hints in the reproduced cases.
The [thirteenth group 1 check](#thirteenth-group-1-check-and-correction)
restored DEV-007. In the cases checked, a cropped image can no
longer disclose its position by changing a printed choice, a control
state or a graphic comparison.
The [fourteenth group 1 check](#fourteenth-group-1-check-and-correction)
restored DEV-007. In the cases checked, an invisible fill or stroke no
longer reveals its position by changing which choice, control or
graphic reaches the page agents or saved results.
The [fifteenth group 1 check](#fifteenth-group-1-check-and-correction)
restored DEV-007. In the cases checked, invisible lettering no longer
reveals which choice it touched. Graphics hidden behind lettering
no longer affect comparisons or saved issues.
The [sixteenth group 1 check](#sixteenth-group-1-check-and-correction)
restored DEV-007. In the cases checked, covered graphics with empty
space inside their bounds no longer affect verifier requests or
saved issues. Partially exposed marks still supply hints.
The [group 2 recheck](#group-2-check-and-correction-after-group-4) restored
DEV-024. Repair of shared measurements or surveys now withdraws the
invalidated report and preserves paid surveys when sharing is unsafe.
The [second group 2 check](#second-group-2-check-and-correction)
restored DEV-002. Authorized retries can reuse a verified shared
survey and its review after an interrupted save.
The [third group 2 check](#third-group-2-check-and-correction)
restored DEV-004. Moving a result folder no longer bypasses the
recovery setting recorded beside a supplied schema.
The [fourth group 2 check](#fourth-group-2-check-and-correction)
restored DEV-024. Upload and cleanup writes now preserve the proof
needed to withdraw interrupted reports and reuse reviewed surveys.
Groups 1 through 4 are complete at the Developer level. DEV-037 starts
group 5 by rejecting gaps hidden by spans in page tables, including
on reuse. DEV-011 checks joined grids, source rows and crossing
readings through correction, split and reuse. Together these steps
complete the assigned implementation for
[F-023](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-023)
in batch 7. DEV-038 keeps explicit joins between clearly paired
cells through correction, projection and reuse. DEV-013 checks field
states and options by declared type, completing the assigned work for
[F-041](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-041).
DEV-039 includes printed options in line and language checks through
correction, translation and reuse for I-83.
DEV-040 flags unsupported checkbox and radio repeats during judgment,
correction and reuse for I-41.
DEV-041 keeps later sources out of repeat omissions for
[F-036](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-036)
and I-84, including on exhaustion and reuse.
DEV-042 preserves continued list entries, order and depth through
correction and reuse for
[F-035](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-035)
and I-62.
DEV-009 checks integer picture positions and table links before binding
and on reuse for I-16 and I-81.
DEV-043 checks the pages of illustrated cells through joins, corrections,
window changes and reuse for I-61.
The totals are 19 of 32 findings and 40 of 77 primary cases.
Formal disposition remains with Reviewer. All 18 batches and resolved
controls remain in the plan. Pause for continuation with DEV-044 only.
Read [Build Steps](#build-steps) in file order, skipping completed
steps. Each `Depends On` field names implementation prerequisites. The order
below also settles priority among independent steps.
Batch numbers preserve the original grouping. They grant no grouped execution.

| Order                                 | Approved order of corrections                                                                                       |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| Control privacy                       | DEV-007, DEV-019                                                                                                    |
| PDF and output protection             | DEV-002, DEV-020, DEV-021, DEV-004, DEV-022, DEV-023, DEV-024, DEV-025                                              |
| Accounting, reuse and consent         | DEV-005, DEV-026, DEV-027, DEV-028, DEV-003, DEV-029, DEV-030, DEV-008, DEV-006, DEV-031, DEV-032, DEV-033          |
| Safe use of retained answers          | DEV-034, DEV-035, DEV-036                                                                                           |
| Source membership and relationships   | DEV-037, DEV-011, DEV-038, DEV-013, DEV-039, DEV-040, DEV-041, DEV-042, DEV-009, DEV-043, DEV-044, DEV-014, DEV-012 |
| Wording and shared evidence           | DEV-045, DEV-046, DEV-047, DEV-048                                                                                  |
| Projection input and source positions | DEV-049, DEV-050, DEV-015, DEV-051, DEV-052                                                                         |
| Schema, grouping and public IDs       | DEV-053, DEV-054, DEV-055, DEV-056, DEV-057, DEV-058, DEV-059                                                       |
| Support, conflicts and publication    | DEV-016, DEV-060, DEV-017, DEV-061, DEV-062                                                                         |
| Whole pipeline                        | DEV-018                                                                                                             |

The [case index](#primary-assignments) connects all 18 batches to the steps.
[Decisions and output impact](#decisions-and-output-impact) explains the five
contracts and what existing callers and saved results can lose.
[Checks and handoff](#checks-and-handoff) applies to every step. Earlier
approvals and results are preserved as history.

**Reading the checks**

Paths in Affected Area are relative to `src/pydelity/` unless rooted at the
repository. Each pending Self-Check names existing tests relative to
`tests/pydelity/` and a focused offline experiment. For example, run the first
test selection from the repository root with

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' tests/pydelity/surveying/test_probe.py tests/pydelity/utils/test_visibility.py
```

Use the same command with the listed test paths for each step. Run the named
experiment with `.venv/bin/python -B -` in the isolated
[review setup](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#reassessment-at-3bf3db2)
using the cited control and its changed input in the
[batch notes](#reconciliation-for-resumption). Observe the result in that step,
including when invoked via an existing consumer. No step waits for later wiring.
Use local doubles only. All planned Developer checks cost USD 0 in provider
charges. Verify imports resolve to the working tree, including newly added
modules in a strict editable install. For local checks use `PYTHONPATH=src`
when needed. Check the installed package separately. The pending checks are
prospective. Prior results do not verify this revision.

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

The installed profiles and pricing checks stand. Recheck transport, lock,
pricing and all effective SDK calls in DEV-018. See
[earlier step evidence](#earlier-step-evidence) for actual commands, results and
limitations.

---

### DEV-007 — Restrict stored hints to attributable visible evidence

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`:
`AC-004, AC-005, AC-007, AC-027, AC-028, AC-029, AC-030, AC-031`

Batch 1 · I-01

**Goal**

Gate both control states and all access to prior evidence in the same change.
Remove the old dependency on the later corrections to DEV-003 and DEV-006. Their
original facilities already exist.

**Affected Area**

`surveying/probe.py`, `surveying/facts.py`, `utils/visibility.py`, `extracting/`
prompts, comparisons and page inputs, `pipeline/current.py` and neutral readers.

**Expected Outcome**

Require positive displayed paint from that widget even for unchecked. Withhold
true and false if pixels cannot distinguish them, including overlap with another
widget, clipping, masking or missing or ambiguous appearances. Nearby text, stored values
and Off dictionaries prove nothing. Keep safe geometry and visible glyphs. Apply
the filter before hints, failures, retries and both agents. Require fresh rule
proof on facts and page inputs before reading snapshots, answers, reviews or
dependents. Keep measurements advisory.

**Self-Check**

Run `surveying/test_probe.py`, `utils/test_visibility.py`. Run the interruption
controls first. In AB compare only pixel equality and hint presence on synthetic
checkbox and radio pairs. Covered pairs yield identical safe inputs through both
agents and retries. Visible pairs retain states. Old same-version facts, pages
and neutral copies stay unavailable on estimate, load and resume. Remeasure
locally, then confirm clean reuse.

**Developer results for the approved revision**

- Implemented [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01 in batch 1. Reviewer retains formal disposition. The remaining
  31 findings and 76 primary catalogue entries keep their approved assignments.
  After this step 59 steps remain. Wait for
  explicit continuation to DEV-019. The active recovery frame stays open.
- Assessed at repository root, HEAD `9121b0a73eb2bffe229e966a596ad1d1cc8053f7`.
  SHA-256 of `git diff HEAD -- src/pydelity` is
  `edd74af6cb6507fd0cc94bc9e146366fe36d3ba9b4f8460f7e44f9e81b76024d`.
  The initial source and tests matched the reviewed `3bf3db2`. Scope
  `3b46a2b06efc5746`, design `c3082b239987d61b`, decisions
  `3ad365ffa85105a0`, context `3ca8d32462a98cf7`, review
  `1efaaa02ad1a5b42`, verification `36867857342dd76a`, catalogue
  `33af226c65e87237` and validation `2a5630af3517b70b` are unchanged
  SHA-256 prefixes. Reconciled AC-005 and the related conditions above with
  the design's displayed-evidence and reuse rules, AB, both I-01 accounts and
  the approved batch controls.
- Used `PYTHONPATH=src .venv/bin/python -B -` from the root for the experiments
  below on macOS, Python 3.13.9 and PyMuPDF 2.1. Used the review A setup with
  disposable folders, dummy credentials, external sockets blocked, local
  stand-ins, synthetic controls and `irs_form_1040a_1965_scan.pdf`. Recorded
  only counts, marker presence, equality and digests. No live requests,
  concealed views, private inputs or changes to saved runs. No provider cost.
- **Before and after changing reuse** ran Z, AA, AF, T and W. Added extraction
  instructions and a one-page subset to cancellation and forced preparation
  failure. All six cancellations and eight preparation failures withheld
  unchecked results. Estimates preserved the index. Resumes matched reload.
  Matching and subset resumes made zero requests. The language change called
  translator and simplifier. The supplied schema called only the mapper. The
  new survey ran before failure and needed no further requests on resume.
  Changed styles, neighbors and instructions refreshed the affected work.
  AF retained the first break only with matching settings, refetched only the
  missing page and preserved the resolved
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12 controls. Its separate lost-warning case remains assigned to
  DEV-047. T suppressed stale break hints. W retained all 36 sets of variants
  and the schema edit, stopped twice without spending and read only the
  rotated page again. Both repeats made zero requests. Final R, S and U also
  hid old pages across a changed survey, pause, interruption, cancellation and
  standalone survey. Matching orientations resumed without requests.
- **Independent reproduction** extended AB to radio buttons. Before the fix,
  opposite covered states rendered identically at 72, 144, 200 and 300 dpi.
  Both agents and a forced extractor retry received the state. Clearing the
  checked flag alone still left different text and orientation totals.
  Unrelated text could also supply the old positive signal. The negative
  signal needed only a reference to the Off state.
- **After the fix** all 26 pairs across both control types behaved as expected.
  Covered pairs had identical facts, advisory results, extractor and verifier
  requests including extractor retries, and no state or value. The visible
  cover text remained. Drawn outlined pairs kept both states, including
  quarter turns and additional vector-only marks. The bare AB unchecked
  stream paints no control, so it now gives unknown. Its drawn check remains
  true. Overlap, partial overlap, ordinary annotation, cropping, missing,
  identical, hidden and ambiguous states all withheld the hint. A further
  24 cases retained geometry across other page paint, internal clipping,
  invalid selection, missing alternate, optional content and rendering error.
  Opposite model choices produced no state comparison when unknown. A visible
  mismatch remained advisory and caused no extra request.
- **Retries and inspection** used one retry on each agent. On all three
  transports the page estimate allowed four requests. Each pair member used
  two extractions and two reviews with equal retained results, no state marker
  and zero requests on repeat. OpenAI retry bodies differed only in generated
  message and comparison response IDs. Anthropic and Google bodies matched.
  With Anthropic, a valid correction applied, an exhausted invalid correction
  preserved the original, and each extractor saw one 834 × 625 image while
  each verifier saw two. Covered radio runs paused at survey and extraction,
  matched reload and showed the recovery-off notice in HTML with equal review
  lists and no state mismatch.
- **Old evidence** used `git show HEAD:src/pydelity/surveying/probe.py` in
  memory with the previous facts, request and suspension hashes in temporary
  runs. Tested old ordinary and suspended results, an old page under fresh
  facts and survey, a neutral root and a simulated child. Stubbed
  `PdfWorker.supplement` as absent and disabled replay. Load withheld the old
  evidence and dependents. Estimate changed no file and made no request.
  The first paused estimate stopped at the survey. With pauses off the
  one-page estimate allowed three survey and six page
  requests, or zero survey requests with a valid survey. Local remeasurement
  sent nothing. Refresh used two survey attempts where needed, two extraction
  attempts and one review. Each of the three page responses recorded 3,000
  input tokens, 600 output tokens, zero cache reads and writes and USD 0.024
  simulated cost. Clean repeats estimated and sent zero for those stages.
  The two-page full estimate allowed 27 requests, refresh used eight and the
  unchanged full repeat used zero. A previously suspended run behaved the
  same way. Both matched reload.
- **Repository checks** used the focused command above with
  `PYTHONPATH=src` and `--tb=short --disable-warnings`. It returned 25 passes
  and two failures. Confirmed all six changed files resolve to the same
  sources via the strict editable install. The wider run with `PYTHONPATH=src`
  also failed the installed-path assertion. Removed that override for the
  final run below. It exited 1 with 693 passes, two failures and 34 warnings
  in 116.37 seconds. The exclusions prevent any supplementary replay.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=short --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

- **Tester follow-up** concerns both cases of
  `test_radio_buttons_report_only_the_states_the_page_shows` at
  `tests/pydelity/surveying/test_probe.py:598`. The two states refer to the
  same empty stream. Both pages were entirely white at all four resolutions.
  These previous expectations require false for an invisible Off selection.
  The revised contract requires unknown for both. The independent positive
  and negative controls above satisfy this step's self-check. Leave those
  assertions for Tester to reconcile during full revalidation of the changed
  contract. No Tester file changed and no verification pass is claimed.
- `.venv/bin/ruff check --no-cache --output-format concise` and
  `.venv/bin/ruff format --check --no-cache` passed on the six files below.
  `.venv/bin/ty check src --output-format concise` passed.
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed at 100% with a disposable badge. `git diff --check` and
  `node .standards/bin/check.mjs` passed. Used project Python for syntax
  checks. A discarded low-level glyph replay experiment on an isolated
  synthetic control exited 139. The implementation uses an in-memory
  PyMuPDF page for control shape comparisons.

**Implementation Notes**

- `utils/visibility.py` rules out uncertain geometry and other paint before
  checking the ordinary composite against the widget's two normal graphics.
  It compares bounded gray samples on white and never removes page content.
  `surveying/probe.py` keeps independent measurements, uses visible lines
  at controls and sends no stored button value or choices. The existing
  prompt and comparison code already omits unknown states.
- `surveying/facts.py`, `surveying/survey.py`, `extracting/extraction.py` and
  `pipeline/current.py` bind the complete input digest and `visibility_sha256`
  through the existing `prompt_sha256` and `fingerprint` slots. Readers check
  the rule in memory before opening saved evidence, including suspended
  candidates. Retain matching neutral inputs, independent pages and breaks
  and the hashes needed to recognize schema edits. Drop unproven dependent
  answers, variants, reviews and reports from selection. No version bump,
  migration or new output field. Old files remain on disk and can contain
  sensitive material. Rebuilding affected stages can require paid requests
  under the ordinary consent rules. Whole-PDF exposure is unchanged.
- Gray contrast, the sample limit, tight geometry and unsupported graphics
  can withhold valid hints. Local shape comparisons add work on control-heavy
  forms. Model variability and real provider spending remain unassessed.
  Suggested commit `fix: withhold ambiguous form states and invalidate unsafe saved evidence`.

#### Group 1 check and correction after group 4

- **Finding.** The user requested a major-only recheck of group 1 and
  correction before continuing. Reopened DEV-007 for
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01. Recovery off still allowed a covered selection to alter
  saved hints and requests. DEV-019,
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  and I-03 needed no further change. The approved intent, public
  contracts, names, assignments and formal dispositions stand.
- **Inputs.** Worked in `/Users/tzz/Projects/private/idi/pydelity` on
  `tz6/evals`, HEAD `a2f7e149074f9955db1e9b8ba4fcf7e45c195cde`. Source
  tree `ca6351c5290f528b91d9409a7556128ac620c43e`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. Preserved the uncommitted
  fourth group 4 check. Confirmed active work, the handoff, frame 1,
  approved steps, decisions, project context, scope, design, review,
  verification and both full issue reports. Input hashes match DEV-007.
  Checked the original AB and AE reproductions against current callers.
  Used macOS and Python 3.13.9. Ran `.venv/bin/python -B -c` and
  `PYTHONPATH=src .venv/bin/python -B -` with synthetic controls, the
  grades example, the approved scan, disposable directories, recovery
  off, a guard against supplementary rendering, dummy credentials,
  loopback stand-ins and external sockets blocked for provider checks.
- **Before.** Original AB withheld both covered states. Extended AB by
  giving both appearances a frame and varying the mark inside it.
  With an opaque text widget on top, each opposite pair matched pixel
  for pixel at 72, 144, 200 and 300 dpi. The checked field was unknown
  throughout. The image mark alone added `images_dropped` in a table.
  The solid mark alone added `fills_differ` for a box with styles on.
  Both reached saved hints, unverified review and the verifier request.
  A four-point diagonal stroke had bounds extending well beyond the
  appearance. It removed a separate visible line from the spelling
  guide for both agents. Free repeats kept the differences.
- **Correction.** In `utils/visibility.py` constrain covering marks
  to the known rectangular clip before comparing glyphs. Locate
  unproven controls independently of the field names sent as hints.
  In `extracting/text_layer.py` keep separate page and annotation
  graphics away from those controls. A first rectangle-only guard
  missed marks translated entirely outside the appearance clip.
  On affected pages, match image placements and drawing sequence
  numbers to paint before the widget layer. An unreadable position
  costs the graphical hints. Retain the ordinary composite, field
  geometry, independent visible text and the existing advisory rules.
  Updated the existing visibility input proof from `28f1c1cc19ec8c98`
  to `0aa264256dc42aca` (SHA-256 prefixes). No version or schema change.
- **After.** Compared 304 checkbox and radio pairs across four page
  turns with and without styles. In 200 indistinguishable pairs, page
  facts, both measurements and pixels matched. An unrelated picture,
  colored fill, underlined text and visible cover text survived.
  This includes marks outside the clip, thin lines, internal masks,
  anonymous fields, hidden fields and identical appearances. Another
  72 pairs withheld uncertain states on cropping, annotations and
  missing appearances. In 32 visible pairs the drawn states survived.
  As before, an empty Off stream alone gave unknown. Injected two
  widget read failures and confirmed the conservative fallback.
- **Requests.** Ran 24 pairs through `extract`, `load`, estimate and
  repeat. Six ordinary comparisons used Anthropic with verification
  off and on. Eighteen used radio buttons and forced one retry of each
  agent on Anthropic, Google and OpenAI Astra. Applied valid corrections
  and preserved the original after exhaustion. For each pair the
  pixels, hint hash, stored hints, issues and request bodies agreed
  after excluding only generated message and response IDs. No extra
  request for a hint or a repeat. Extraction allowed two requests alone
  or four with review. Clean cases used one or two. Each forced case
  used four, 12,000 input and 2,400 output tokens and zero cache reads
  and writes. Simulated page costs were respectively USD 0.096, 0.072
  and 0.192. Each extractor request carried one 834 × 625 or 625 × 834
  image and each verifier request two at the same size.
- **Prior evidence.** Ran `.venv/bin/python -B -` with
  `git archive HEAD src/pydelity` in temporary storage. Opened the
  same temporary outputs with the changed code. Three synthetic
  extractions, one complete scan and one suspended scan exposed none
  of the old facts, survey, pages, reviews, run or dependent results.
  Estimates left the files intact and local remeasurement sent nothing.
  The scan estimate allowed 27 requests. Each refresh used nine,
  including two survey attempts. Reload matched. All five repeats used
  zero. On an in-memory mixed index, both a published and a suspended
  old page were rejected along with dependents. The other page and
  fresh prerequisites survived. A simulated child with metadata only
  rejected both old neutral inputs and accepted the two fresh proofs.
- **Interruption controls.** Repeated Z, AA, AF, T, W, R, S and U before
  the fix, after the first guard and after the final change. All three
  sets of observations matched. Six cancellations and eight preparation
  failures withheld unchecked results. Matching and subset resumes
  stayed free. Language, schema, neighbor, style and instruction changes
  selected the expected work. The three partial page cases requested
  only the missing page. Only matching settings exposed the first
  break. Changed break hints withheld the old break. Both budget
  stops sent nothing. The edit and all 36 sets of variants survived.
  Only the turned page needed extraction in W. Standalone survey
  reuse and unchanged resumes stayed free. AF's separate warning loss
  remains with DEV-047.
- **Diagnostics.** AE with the current place parts gave two failures.
  Across 24 decisions, 56 captured messages and their extras excluded
  source, quote, ref, run, subject and label markers. Required detail
  remained in the correction. Ran 36 normal and verbose CLI cases across
  all three projection stand-ins. Checked success after retry, exhaustion,
  refusal, output limit, HTTP and unexpected preparation failures.
  No markers reached stdout, stderr, warnings or step and run errors.
  Only the failing projector received the rejected value on retry.
  Exhaustion preserved the selected review. The 12 successful repeats
  used no requests and kept the recovery-off disclosure.
- **Harness limits.** The original copied-folder controls stopped
  at the existing schema and output ownership checks. Created each
  run in its own temporary folder. Corrected the W folder selector,
  standalone survey record handling, AE place construction, provider
  ID comparison, image sizing with PyMuPDF and URL-safe decoding, and
  the inspection context for in-memory comparisons. Used the completed
  reruns above.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=line --show-capture=no --disable-warnings \
  tests/pydelity/surveying/test_probe.py tests/pydelity/utils/test_visibility.py \
  tests/pydelity/utils/test_check_retries.py tests/pydelity/extracting/test_text_layer.py \
  tests/pydelity/extracting/test_validators.py \
  tests/pydelity/extracting/test_extraction.py::test_a_picture_left_out_of_a_table_is_listed_or_shown_to_the_verifier \
  tests/pydelity/extracting/test_extraction.py::test_styles_and_fills_the_answer_misses_are_hints_only_with_the_setting_on \
  tests/pydelity/extracting/test_extraction.py::test_without_permission_a_covered_page_sends_no_supplement
```

- **Repository checks.** Focused exit 1 with 77 passed, two failed and
  five warnings in 20.71 seconds. Both known radio assertions at
  `test_probe.py:598` still expect false from empty appearances.
  Repeated DEV-019's wider `tests` command with its same paid, replay
  and recovery exclusions. Exit 1 with 656 passed, 39 failed and
  42 warnings in 127.53 seconds. Sorted failure IDs matched the fourth
  group 4 check. All 39 remain unresolved for full revalidation.
  Repeated DEV-007's engineering commands with Ruff check on `src`,
  format check on both changed modules, ty on `src`, 17 installed
  import identities and 100% docstring coverage. Workflow, Markdown,
  assignment and diff checks passed. SHA-256 of
  `git diff HEAD -- src/pydelity` is
  `de91a682a3de97d747615bc3d3978f41db8c25ef347cbe0e86606b2be85627df`.
- **Limits and resumption.** DEV-007 restored to DONE. Independent
  testing should repeat the mark variants and old evidence cases.
  Uncertain forms can lose graphic hints and require additional local
  checks. Prior files stay on disk. Results using the old proof can
  need paid refresh under normal consent, including on unaffected PDFs.
  Whole-PDF exposure remains. No live call, provider charge, recovery,
  private PDF or saved run change, Windows or Python 3.14 check, test
  edit or automatic commit. Preserve the active frame and pause for
  DEV-037 only. Suggested commit
  `fix(extraction): keep covered control graphics out of page hints`.

#### Second group 1 check and correction

- **Assignment.** The user requested another major-only review and
  correction. Reopened DEV-007 for
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01, batch 1. Same approved plan, names and recovery frame.
  Checked the previous group's inputs, requirements, design, decisions,
  review, verification, both full issue reports and original AB and AE.
  Same checkout, branch, test tree, tools and exclusions as the
  [previous check](#group-1-check-and-correction-after-group-4).
  HEAD `de70fcaf547cf72b51a4f1ef91e830b5bbf22a3f`, source tree
  `2ea84fdf4506e22a1a7a70248ddfe72787e48271`. The previous correction
  is in that commit. All upstream input checksums still match.
- **Reproduction.** With recovery off, extended AB with a frame in
  both normal appearances. Put only the selection mark on a layer
  disabled in the source PDF. Opposite states looked identical at 72,
  144, 200 and 300 dpi. One included a state hint and one omitted it.
  On four fill and stroke pairs this distinguished both agents'
  requests on both attempts. The temporary copy for comparison lost
  the source document's layer settings. Checking just resource
  dictionaries still missed a condition inside drawing instructions.
  Checking those alone missed a Type 3 glyph with its own instructions.
- **Correction.** In `utils/visibility.py` use MuPDF's processor to
  check the original layer conditions of both normal appearances before
  sampling either one. Withhold the state on hidden or unresolved
  marks, unproven nested drawings or parse failure. Inspect layer and
  resource use without collecting text. Keep the existing path when
  there are no layers. Changed the visibility proof from
  `0aa264256dc42aca` to `23e9dd7f6ce23c60` (SHA-256 prefixes).
  Existing facts and page guards apply. No schema or version change.
- **Direct checks.** Repeated the previous in-memory Python checks
  with 17 hidden variants, both field types and four page turns.
  All 136 pairs preserved geometry, safe text, matching pixels, facts
  and both style measurements with no state or appearance sampling.
  Covered property lists, images, membership conditions, nested forms,
  patterns, indirect, inline, cyclic and inherited resources. All 72
  visible pairs kept both states, including plain text marks, enabled
  conditions and unrelated hidden page paint. The prior 304 pairs
  and both failed widget reads still met their checks.
- **Requests.** Repeated the previous offline provider commands on
  six variants, including inline conditions, Type 3 glyphs and
  inherited page resources. Twelve clean and 36 retry or exhaustion
  pairs matched on pixels, hint hashes, hints, issues, requests and
  costs. Ignored only generated message and response IDs. Verified
  correction selection and free repeat and load. As above, extraction
  used one of two attempts alone, two of four with verification or
  four of four under forced retries. Image sizes, token counts, zero
  cache use and simulated costs per attempt matched the previous check.
- **Freshness.** Used the previous `git archive HEAD src/pydelity`
  comparison with six temporary extractions, one complete scan and
  one suspended scan. All eight withheld prior outputs. Estimates
  changed nothing. Measurement was local. Refresh used three or four
  requests on synthetic inputs and nine on each scan. All repeats
  used zero. Mixed current and suspended indexes withheld the old
  page and dependents, preserving the fresh page. The metadata-only
  child accepted just the fresh neutral facts and survey.
- **Controls.** The same eight interruption checks before, during
  and after the fix matched the previous observations. Repeated the
  previous focused command and DEV-019's wider offline command. Exit
  1 on both, 77 passed and two known radio failures in 21.69 seconds,
  then 656 passed and the same 39 failures in 126.18 seconds. Ruff
  and ty passed. DEV-007 restored to DONE. The SHA-256 of
  `git diff HEAD -- src/pydelity` at this point was
  `0d42a1aa567602642ab105a08507520e120ae017c8caa0902fb997557c8c1181`.
- **Limits.** Complex marks in layered forms can lose advisory hints.
  Older evidence stays on disk and can require paid refresh under
  normal consent even for unaffected inputs. Original PDF transmission
  is unchanged. No live provider, private document, saved run edit,
  recovery or commit. Independent testing should repeat these cases.
  Suggested commit
  `fix(extraction): withhold states affected by hidden PDF layers`.
  A related native diagnostic leak is tracked under DEV-019.

#### Third group 1 check and correction

- **Finding.** The user requested another major-only check and fixes.
  Reopened DEV-007 for
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01, batch 1. The same attribution problem affected text and
  choice fields. DEV-019,
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  and I-03 required no further change. The approved plan, names, public
  contracts, assignments and formal dispositions stand.
- **Inputs.** Same checkout and branch as the
  [second check](#second-group-1-check-and-correction), initially clean.
  HEAD `4156cfb15db27e1ac325fbfcd843db74a8d54e98`, source tree
  `fa9153456063c2305bab81520d553c8b2073fb8d`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. The prior changes are
  in HEAD. Rechecked the active assignment, handoff, frame 1, context,
  decisions, requirements, design, formal review, verification and
  both full issue reports. Input hashes match DEV-007. Same macOS,
  Python 3.13.9, PyMuPDF 2.1, approved fixtures, disposable outputs,
  recovery off, dummy credentials and loopback stand-ins. Used
  `.venv/bin/python -B -c` and `PYTHONPATH=src .venv/bin/python -B -`.
- **Before.** Extended AB with an opaque text widget covering a text
  field, combo box, list box or field on a disabled layer. The hidden
  answer either matched the word on top or differed from it. The
  probe accepted any visible line centered in the box. At 72, 144,
  200 and 300 dpi each pair had identical pixels. Only the match
  produced a value hint. All four requests in each verified retry
  case distinguished the pair, including both agents' second attempts.
  MuPDF could merge coincident letters, altering the spelling guide
  or style comparison. Changing hidden length also changed page
  totals. Covered image and fill marks could still affect hints.
- **Correction.** In `utils/visibility.py` check the widget paint
  order, including inline widgets. Measure frontmost text and choice
  appearances separately in displayed coordinates. Require visible
  ink on the ordinary composite, exclude masked and overlapping
  evidence, and count each glyph once. Apply the existing graphic
  safeguards at covered fields. In `surveying/probe.py` keep the
  source widget with each measured line and use visible lines for
  totals at those fields. Use a single complete displayed line as the
  advisory text or combo value. Invisible ink at the same position
  and stale stored values cannot qualify the hint. A list can show
  several choices without identifying a selection. Keep visible
  options and withhold the selected value. Changed the shared
  visibility proof from `23e9dd7f6ce23c60` to `5c9ada9fda21aebc`
  (SHA-256 prefixes). No schema or version change.
- **Direct checks.** All 252 new pairs passed. Across four turns,
  128 covered pairs and 64 length or prefix variants matched on
  pixels, facts, ordinary and styled text. Checked the lower widget
  was never measured separately. The cover, independent text field,
  picture and fill survived. Eight exposed pairs retained values and
  12 list, unpainted and disabled pairs withheld them. Forty more
  covered coincident invisible text, stale appearances, clipped,
  transparent, blank, multiline and incomplete displays. Two injected
  failures withheld values and kept geometry. All 160 comparisons
  with model choices agreed with the expected advisory behavior.
  The prior 512 control pairs and original AB also passed.
- **Refinements.** Inset the synthetic diagonal stroke after the edge
  remained discernible at one resolution. Repeated the equal-pixel
  checks. The first complete-value check dropped a visible list
  option when the next row was clipped. Corrected this and repeated
  the matrix. Using a temporary `git archive HEAD src/pydelity`,
  compared first-page text, size, font and bounds digests with styles
  off and on for the W-9, the approved scan, Arabic publication and
  Japanese gazette fixtures. All eight matched. The W-9 retained 23
  fields, no values when blank and one after filling one in memory.
- **Agent and reuse checks.** Paired ten synthetic variants through
  estimate, extraction, load and repeat. All 20 clean and 60 forced
  retry or exhaustion pairs matched on extractor and verifier bodies,
  pixels, hint hashes, hints, issues, estimates and simulated costs.
  Excluded generated message and response IDs only. The request,
  image, token, cache and cost counts per case matched the previous
  check. Repeated the old-output comparison for six field extractions
  and full and suspended scans. All eight withheld old results, left
  files intact on estimate, remeasured locally and repeated for free
  after refresh. Mixed output and candidate pages and neutral copies
  passed the same checks. Z, AA, AF, T, W, R, S and U matched the
  prior baseline before and after correction.
- **Diagnostics.** Repeated AE, the 36 CLI cases and the
  [native output and worker checks](#second-group-1-diagnostic-correction).
  The 56 captured messages and application and native outputs were
  free of the markers. All four display settings survived overlapping
  workers, cancellation, nested calls and exceptions.
- **Repository checks.** Repeated the second diagnostic correction's
  focused and wider pytest commands and exclusions. Both exited 1.
  Focused had 87 passed, two known radio failures and five warnings
  in 23.79 seconds. The assertions at `test_probe.py:598` expect
  false for an empty appearance. The approved rule requires unknown.
  Wider had 656 passed, 39 failed and 42 warnings in 128.40 seconds.
  Sorted failure IDs matched the previous check. All 39 remain open
  for full revalidation. Repeated the engineering commands on `src`
  with formatting on both changed modules. Ruff, ty, 17 checkout
  imports, 100% docstring coverage, workflow, Markdown, assignment
  and diff checks passed. SHA-256 of `git diff HEAD -- src/pydelity`
  is `ecb4df9ac9ba8e258217b49abe39d4c2c44dd3a57941f3e66094ef9515da0d80`.
- **Limits and resumption.** Restored DEV-007 to DONE. Complex or
  overlapping fields can lose hints. A displayed value can differ
  from the stored entry. Prior results stay on disk and may need
  paid refresh with normal consent. Whole-PDF exposure is unchanged.
  No live calls, recovery, private PDF or saved run changes, Windows
  or Python 3.14 check, other role edits or commit. Independent testing
  should repeat the overlap, stale value and clipped list cases. Keep
  frame 1 and pause for DEV-037 only. Suggested commit
  `fix(extraction): bind field hints to visible widget text`.

#### Fourth group 1 check and correction

- **Finding.** The user requested another major-only check and fixes.
  Reopened DEV-007 for
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01, batch 1. A hidden control mark could change a saved
  hint and both agents' requests even on a page with no layers.
  Rechecked DEV-019,
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  and I-03, batch 4. Its existing guard covers the public operations.
  No change to the approved plan, names, contracts or formal dispositions.
- **Inputs.** Same checkout, branch, environment, approved fixtures
  and offline commands as the
  [third check](#third-group-1-check-and-correction). Initially clean
  at `f993afb196f73aab1ab3e589540d5992857179c1`, source tree
  `e155593a3c25557398eea14ed2922da36befffdd`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. The third correction
  is in HEAD. Checked the active work, handoff, frame 1, context,
  decisions, requirements, design, review, verification and both
  full issue reports. Input hashes match DEV-007. Used
  `.venv/bin/python -B -c` and `PYTHONPATH=src .venv/bin/python -B -`
  with synthetic forms, temporary outputs, recovery off, dummy
  credentials and loopback providers.
- **Before.** Extended AB with an always visible frame and a mark
  made transparent by a page graphics setting. Four checkbox or
  radio pairs across four rotations had identical pixels at 72,
  144, 200 and 300 dpi. One state supplied a false hint and the
  other supplied none. All four requests per pair differed, including
  both retries. The isolated comparison copied each appearance into
  a temporary PDF without the page settings. The missing opacity
  made the mark visible in that copy. Only documents with optional
  layers had a check for missing resources. Confirmed the risk with
  the unchecked drawing and with page color spaces too.
- **Correction.** In `utils/visibility.py` check both normal drawings
  against their own resources before copying either. Withhold both
  states if a dependency is uncertain or MuPDF reports a parse error.
  Changed the shared visibility proof from `5c9ada9fda21aebc` to
  `5f764993b07211b7` (SHA-256 prefixes). No schema change. The first
  version printed a missing resource name when called directly outside
  a worker. Applied the existing diagnostic guard to the new check.
  Repeated the direct calls and all request pairs with no such output.
  All four error and warning settings were restored on success,
  missing resources and injected failure.
- **Direct checks.** All 416 new pairs passed. For 320 hidden pairs,
  varied fill, stroke, text, image, opacity, color space, resource
  placement, control type and rotation. Compared pixels, facts
  except measurement time, ordinary and styled text, image and fill
  hints. Geometry and independent text survived. A forced failure
  on copying proved that none of these or 24 uncertain pairs reached
  the copy. Another 48 hidden pairs with local settings gave unknown.
  All 24 visible pairs with local settings kept both states. A W-9
  filled in memory still gave one checked and seven unknown controls.
  Repeated the 512 earlier control pairs, 252 field pairs, failure
  checks and 160 advisory comparisons. All passed.
- **Agent checks.** Original AB passed. All 64 new control pairs
  and 80 previous field pairs matched on pixels, hint hashes, hints,
  issues, extractor and verifier bodies, estimates and simulated
  charges. Excluded only generated message and response IDs. Covered
  36 clean, 54 corrected and 54 exhausted pairs across the three
  provider stand-ins. Clean extractions sent one or two requests,
  retries sent four. Each used 3,000 input and 600 output tokens
  per simulated request with zero cached tokens. Repeats sent none.
- **Reuse.** Used a temporary `git archive HEAD src/pydelity` to
  generate seven prior extractions and full and suspended scans.
  None of the nine exposed stale results. Estimates left files intact
  and sent no requests. Local measurement was free. After refresh,
  all nine repeated without requests. Mixed published and candidate
  pages, neutral copies and metadata checks passed. Z, AA, AF, T,
  W, R, S and U matched the prior baseline before and after the fix.
- **Diagnostics.** Repeated AE and the
  [native, worker and CLI checks](#second-group-1-diagnostic-correction).
  Two failed corrections, 56 safe logs and 36 CLI cases matched the
  prior results. Six malformed forms and 12 CLI declines produced no
  marker. Overlap, cancellation, nesting and exceptions preserved
  the caller's settings.
- **Repository checks.** Repeated the second diagnostic correction's
  focused and wider pytest commands and exclusions. Both exited 1.
  Focused had 87 passed, two failed and five warnings in 23.70 seconds.
  Both assertions at `test_probe.py:598` expect false for an unpainted
  radio. The approved rule requires unknown. Wider had 656 passed,
  39 failed and 42 warnings in 129.72 seconds. Sorted failure IDs
  matched the third check. All 39 remain open for full revalidation.
  Repeated the engineering commands on `src` with formatting on
  `utils/visibility.py`. Ruff, ty, 17 checkout imports, 100% docstring
  coverage, workflow, Markdown, assignment and diff checks passed.
  SHA-256 of `git diff HEAD -- src/pydelity` is
  `081411ac44e364e094dd8ee8eefd3c2af1e516b0969ca7e176f04c3fdc63c768`.
- **Limits and resumption.** Restored DEV-007 to DONE. Visible
  controls that rely on page resources can lose an advisory hint.
  Prior outputs stay on disk and may need paid refresh with normal
  consent. Whole-PDF exposure is unchanged. No live calls, recovery,
  private PDF or saved run changes, Windows or Python 3.14 check,
  other role edits or commit. Independent testing should repeat the
  inherited opacity and color cases on each state and check native
  output. Keep frame 1 and pause for DEV-037 only. Suggested commit
  `fix(extraction): withhold control states with unresolved drawing resources`.

#### Fifth group 1 check and correction

- **Finding.** At the user's request, checked group 1 again for major
  issues and fixed two ways a printed mark could disclose the control
  state. Reopened DEV-007,
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01 in batch 1. DEV-019,
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  and I-03 in batch 4 needed no further change. The approved intent,
  names, public contracts and formal dispositions stand.
- **Inputs.** Same checkout on `tz6/evals` as the
  [fourth check](#fourth-group-1-check-and-correction), initially clean.
  HEAD `8ca71430011106cd9fef1d05e35d664d9f1f577b`, source tree
  `ef5eb9220f32cc4bc54d035c716f8f4c3783eabc`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. The preceding source
  change matched the fourth check. Reconciled the active assignment,
  frame 1, handoff, context, decisions, requirements, design, AB and AE,
  implementation review, verification and both full issue reports.
  Assessed input hashes match DEV-007. Ran from the repository root
  on macOS with Python 3.13.9 and PyMuPDF 2.1. Used
  `.venv/bin/python -B -c` and `PYTHONPATH=src .venv/bin/python -B -`,
  synthetic pages, approved fixtures, disposable outputs, dummy keys,
  loopback stand-ins and blocked external sockets.
- **Before.** Extended AB with a printed rectangle and a dash or plus
  in one stroke. One appearance let the page mark show through. The
  other painted white and redrew it. The stroke's bounds matched a
  frame, so the comparison accepted one state. In four checkbox and
  radio pairs the pixels matched at 72, 144, 200 and 300 dpi, but
  only one member sent a checked hint. After fixing that path, a
  printed X redrawn by the widget still changed the spelling guide
  and survey totals. Four more pairs had identical pixels and unknown
  states. In each of the eight pairs the extractor and verifier bodies
  differed on both attempts.
- **Correction.** In `utils/visibility.py`, check the actual stroke
  path and width. Allow only a narrow rectangular outline and compare
  whole pixels inside the margin. Use the same uncertain control boxes
  for page text and graphics. Keep the separate evidence from a text
  field in front. MuPDF may combine a label, a space and a control
  mark in one span. Trim the uncertain ends before checking visible
  ink and use the retained box for the label. In `surveying/probe.py`,
  match raw and filtered lines by their original bounds so the
  remaining label still counts once. Changed the shared visibility
  proof from `5f764993b07211b7` to `cb7819a28ac238a6` (SHA-256
  prefixes). No version or schema change.
- **Direct checks.** All 544 pairs passed. Covered 144 printed paths,
  144 printed letters, 96 earlier concealment cases, 64 uncertain
  outlines, eight missing and eight identical appearances, and 80
  visibly distinct controls. Varied state order, turns, nested and
  scaled drawing, fractional coordinates, covers and neighboring text.
  Checked pixels, facts except measurement time, geometry and ordinary
  and styled hints. A forced failure on copying showed that the first
  448 pairs never reached the appearance copy. Identical independent
  drawings needed comparison. Another 40 layer, clipping, opacity
  and identity cases and 24 text, combo and list pairs passed.
- **Refinements.** Dropping a merged span lost some nearby labels.
  Trimming every span separately removed spaces between words in 42
  multiword pairs. Trimmed only the ends of the line and repeated
  all 88 single and 297 multiword placements. All 385 matched on
  facts and text, including 303 with identical pixels at all four
  resolutions. Compared first-page text, styled lines, fills, image
  placements and measurement status with styles off and on against
  HEAD on the W-9, approved scan, Arabic publication and Japanese
  gazette. All matched. The blank and in-memory filled W-9 retained
  matching facts and 23 fields. Filling one left one checked and
  seven unknown controls.
- **Requests.** Original AB passed. For 160 ambiguous pairs the
  measurements, hint hashes, hints, issues, estimates, usage and both
  request bodies agreed after excluding generated message and response
  IDs. Checked 40 clean, 60 corrected and 60 exhausted pairs across
  the three stand-ins. Sixteen additional visible pairs sent both
  states correctly with no retries. Clean pages used one or two model
  requests, retries four. Each simulated 3,000 input and 600 output
  tokens and zero cached tokens. Repeats used none. Reset the mock
  answers per input so each member received the same retry sequence.
- **Reuse.** Ran old and current code using a temporary
  `git archive HEAD src/pydelity`. Eleven old extractions plus full
  and suspended scans withheld stale evidence on load. Estimates left
  files unchanged. Estimates and local measurement sent nothing.
  Refresh used six mock model calls per extraction and nine per scan.
  All 13 repeated for free. Mixed published and suspended pages and
  in-memory neutral metadata passed. The original copied folders
  triggered the existing ownership checks. Used fresh output folders
  preserving directory identity. Z, AA, AF, T, W, R, S and U matched
  before and after, including instruction and page subset variants.
- **Diagnostics.** Repeated AE with current place parts, source, quote,
  ref and label markers. All 14 logs and extras across eight decisions
  were clean. Kept the correction detail. Repeated the 36 normal and
  verbose CLI cases with grades, including refusal, token limit, HTTP
  and preparation failures. No markers in output, warnings or run and
  step errors. Only the intended retry received the rejected value.
  The 12 successful or exhausted repeats kept the notice and sent
  nothing. All four native warning and error settings survived missing
  resources and injected paint, copy, widget and parser failures.
- **Repository checks.** Repeated the
  [second diagnostic correction's](#second-group-1-diagnostic-correction)
  focused and wider pytest commands with the same exclusions.
  Both exited 1. Focused had 87 passed, two failed and five warnings
  in 23.74 seconds. Both expectations at `test_probe.py:598` still
  require false from an unpainted radio. The approved rule requires
  unknown. Wider had 656 passed, 39 failed and 42 warnings before
  and after in 128.01 and 125.82 seconds. Sorted failure IDs matched.
  All 39 remain unresolved for full revalidation. Repeated DEV-007's
  engineering commands with formatting on both changed modules. Ruff,
  ty, 17 import identities, 100% docstring coverage, workflow, Markdown,
  assignment and diff checks passed. SHA-256 of
  `git diff HEAD -- src/pydelity` is
  `25030ccbda9c10e3e5eb89f0b49458a419b8f09d8780ce7c54a88b1a38acd9da`.
- **Limits and resumption.** Restored DEV-007 to DONE. Complex frames
  and text crossing an uncertain control may lose hints. Checking text
  on pages with controls adds local work. Old results remain on disk.
  Refresh may require paid requests under normal consent. Whole-PDF
  exposure is unchanged. No live requests, recovery, private PDF or
  saved run changes, Windows or Python 3.14 check, other role edits or
  commit. Independent testing should repeat the compound strokes,
  coincident glyphs and adjacent labels. Keep frame 1 and pause for
  DEV-037 only. Suggested commit
  `fix(extraction): keep ambiguous printed marks out of control and text hints`.

#### Sixth group 1 check and correction

- **Finding.** The user requested another major-only check and fixes.
  Reopened DEV-007,
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01, batch 1. With recovery off, a covered entry could change
  a neighboring label or the hint for a replacement value. DEV-019,
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  and I-03, batch 4 needed no further change. Kept the approved intent,
  names, assignments and formal dispositions.
- **Inputs.** Same checkout on `tz6/evals` as the
  [fifth check](#fifth-group-1-check-and-correction), initially clean.
  HEAD `052fe559aa847d68482298af0b21285208c6b4d5`, source tree
  `c683717794f16c33dec29196c805b058bf912adc`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. The prior source
  diff matched the fifth check. Reconciled the assignment, handoff,
  frame 1, project context, decisions, scope, design, implementation
  review, AB and AE, verification and both full issue reports. Input
  hashes match DEV-007. Ran at repository root on macOS with Python
  3.13.9 and PyMuPDF 2.1. Used `.venv/bin/python -B -c` and
  `PYTHONPATH=src .venv/bin/python -B -` with synthetic pages, approved
  fixtures, disposable outputs and local stand-ins with dummy keys and
  a socket guard.
- **Before.** Extended AB with a printed label ending just before a
  field. Changed the entry between empty and one letter under a
  second opaque field. Also painted over a field's own letter, with
  and without a replacement word. Seven pairs had identical pixels
  at 72, 144, 200 and 300 dpi. The extractor and verifier requests
  differed on both attempts in every pair. MuPDF combined the label
  and the entry. Dropping the whole span removed the visible label.
  A hidden line could also invalidate a complete replacement or
  merge with its letters. Two more pairs with invisible or white
  text changed label bounds and hint hashes only.
- **Correction.** In `utils/visibility.py`, separate printed labels
  from covered, masked and frontmost fields before testing spans.
  Keep independent visible letters whose bounds touch a field.
  When reading a frontmost field, start a fresh text page if an
  opaque rectangular fill covers all earlier ink within its clip.
  Keep whole spans for the existing checks against the displayed
  composite. Continue to withhold incomplete values. Updated the
  shared visibility proof from `cb7819a28ac238a6` to
  `f841d5f2696a8ebf` (SHA-256 prefixes). No schema or version change.
- **Refinements.** Excluding every touching letter lost parts of
  three W-9 spans. The narrower check retained all 157. Filtering
  individual text operations could accept a single letter from a
  partially covered or clipped two-color value. Replaced that
  approach with the full repaint check and compared partial and
  complete displays with HEAD. All 76 final cases and 28 rectangle,
  clipping, shape and opacity controls passed across four turns.
  Sixteen exposed field pairs retained their displayed text. Four
  forced failures withheld the value, preserved geometry and
  recovered on the next read.
- **Direct comparisons.** Varied field type, label position, text
  length, coincident letters, turns and cover. For 498 of 504 pairs
  all four renders matched. All 498 agreed on facts except measurement
  time, ordinary and styled text and field hints. Six rotated generated
  appearances differed at the pixel level. Their measurements also
  agreed. Repeated the fifth check's 544 control pairs, 40 layer,
  clipping, opacity and identity cases and 24 text and choice pairs.
  All passed. Compared against a temporary `git archive HEAD src/pydelity`.
  Blank and in-memory filled W-9 facts and 23 fields matched. First-page
  text, styles, fills, images and measurement status matched with styles
  off and on for both forms, the scan, Arabic publication and Japanese
  gazette.
- **Requests.** Original AB passed. All 128 new pairs and 160 previous
  ambiguous pairs agreed on measurements, hint hashes, hints, issues,
  estimates, usage and both agents' request bodies after excluding
  generated message and response IDs. Across the three stand-ins,
  checked 72 clean, 108 corrected and 108 exhausted pairs. Sixteen
  visible checkbox and radio pairs retained both states. Clean runs
  made one or two page requests, retries four. Each simulated 3,000
  input and 600 output tokens, zero cached. Repeats sent nothing.
- **Reuse.** Seeded 11 extractions and full and suspended scans with
  HEAD. Corrected the old-output expectation for a coincident letter
  that kept the label but lost the replacement hint. All 13 loads
  withheld stale results. Estimates left files unchanged. Estimates
  and local measurement sent nothing. Refresh sent six model requests
  per extraction and nine per scan, counted by mock route since some
  requests lack an agent label. Repeats sent none. Mixed published,
  suspended and neutral metadata checks passed. Z, AA, AF, T, W, R,
  S and U matched before and after.
- **Diagnostics.** AE passed all eight decisions with 14 safe log
  entries and extras. Kept correction evidence. The 36 CLI checks
  with grades passed at normal and verbose levels, including refusal,
  token limit, HTTP and preparation failures. No marker reached
  output, warnings or run and step errors. The 12 repeats retained
  the notice and sent nothing. All four native warning and error
  settings survived the failure checks.
- **Repository checks.** Repeated the
  [second diagnostic correction's](#second-group-1-diagnostic-correction)
  focused and wider pytest commands with unchanged exclusions. Both
  exited 1. Focused had 87 passed, two failed and five warnings in
  26.21 seconds. Reran CLI checks separately after a read-only zsh
  variable stopped the combined command after pytest. Both radio
  expectations at `test_probe.py:598` require false without painted
  evidence. The approved rule requires unknown. Wider had 656 passed,
  39 failed and 42 warnings before and after, in 128.16 and 131.34
  seconds. Sorted failure IDs matched and include both radio cases.
  All 39 remain unresolved for full revalidation. Repeated the fifth
  check's engineering commands. Ruff, ty, 17 import identities, 100%
  docstring coverage, workflow, Markdown, assignment and diff checks
  passed. SHA-256 of `git diff HEAD -- src/pydelity` is
  `d40f73823ce5adaf77d86a8e75ef0dfc2a2a4fd725cc31a22c7de87a947be076`.
- **Limits and resumption.** Restored DEV-007 to DONE. Overlapping
  labels and complex field paint can still cost hints. Earlier files
  remain on disk. Refresh may require paid requests under normal
  consent. Whole-PDF exposure is unchanged. No live calls, recovery,
  private PDF or saved run changes, other role edits, Windows or Python
  3.14 check or commit. Independent testing should repeat the adjacent
  labels, coincident replacements and partial values. Keep frame 1 and
  pause for DEV-037 only. Suggested commit
  `fix(extraction): keep covered entries out of label and field hints`.

#### Seventh group 1 check and correction

- **Finding.** The user requested another major-only review and fixes.
  Reopened DEV-007,
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01 in batch 1. A covered graphic could disclose its presence,
  location or color in a verifier request and the saved review.
  DEV-019,
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  and I-03 in batch 4 needed no further change. Kept the approved
  intent, names, contracts and formal dispositions.
- **Inputs.** Started clean on `tz6/evals` at
  `ac6e6101cbe21c5ed1c381d0a0b1b2dd70112619`, source tree
  `5627ec36cc128ffb2cdb113839cae4ba1754f18d`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. The prior source
  diff matched the [sixth check](#sixth-group-1-check-and-correction).
  Reconciled the active work, handoff, frame 1, context, decisions,
  scope, design, AB, AE, implementation review, verification and both
  full issue reports. Input hashes match DEV-007. Same repository root,
  macOS, Python 3.13.9 and PyMuPDF 2.1. Ran `.venv/bin/python -B -c`
  and `PYTHONPATH=src .venv/bin/python -B -` with synthetic pages,
  approved fixtures, disposable outputs, dummy credentials, loopback
  stand-ins and external sockets blocked for provider checks.
- **Before.** Extended AB with a picture in a proposed table or a red
  fill under a proposed box. Put the mark inside a field, under it,
  under an ordinary page fill, inside a clip that excluded the mark
  or outside the field's clip. Used the fixture's table label and a
  box aligned with the fill after the first answer used a text-only
  label. All ten pairs matched pixel for pixel at 72, 144, 200 and
  300 dpi. Both extractor attempts agreed. Both verifier attempts
  differed. Only the member containing the hidden mark produced
  `images_dropped` or `fills_differ`. Without verification each
  difference reached review. Reuse preserved it.
- **Cause and correction.** MuPDF lists placements and drawings even
  when a clip or later paint hides them. The previous safeguard
  required an uncertain control or covered widget. In
  `utils/visibility.py` share the existing clip tracking with a
  device that follows page, annotation and widget paint in order.
  Check placement, opacity and later covers. Withhold a mark if
  later fills, broad strokes or images can cover its center and all
  four corners. In `extracting/text_layer.py` match drawings by
  sequence number and images by surviving placement. Preserve the
  earlier restrictions at uncertain controls. Updated the shared
  visibility proof from `f841d5f2696a8ebf` to `cdcec5bff705549d`
  (SHA-256 prefixes). No version or schema change.
- **Refinements.** A single-cover check missed adjacent rectangles,
  compound paths and a wide pen stroke. Strict comparison of transformed
  edges lost two Arabic fixture fills. Required real overlap and
  compared rounded clip edges. The final check retained both fills.
  In a temporary `git archive HEAD src/pydelity` comparison, all
  first-page text, styles, fills, image placements and measurement
  status matched with styles on and off for the W-9, scan, Arabic
  publication, Japanese gazette and in-memory filled W-9. Both W-9
  measurements retained matching facts and 23 fields.
- **Direct checks.** All 312 indistinguishable pairs agreed on
  measurements, ordinary and styled text, graphics and facts except
  measurement time. Another 208 pairs retained visible marks, including
  partial exposure, thin rules and open frames. Varied turns, field
  types, clips, transparency, overlays and independent pictures and
  fills. Five forced failures withheld graphics and recovered on the
  next read. Another 32 pairs covered annotations, a separate uncertain
  control and a replacement at the same position. Drawing twice at
  that position changed edge pixels, so used an opaque backing under
  the replacement and repeated the comparisons.
- **Requests.** Across three stand-ins, all 160 new ambiguous pairs
  agreed on measurements, hint hashes, hints, issues, estimates, usage
  and request bodies after excluding generated message and response
  IDs. Ran 40 clean, 60 corrected and 60 exhausted pairs. Another
  24 visible pairs produced the intended verifier or review difference
  with no extra attempt. Corrected the positive control to expect
  different extractor images for visibly different pages. Original
  AB and the prior 160 ambiguous and 16 visible control pairs passed.
  Clean runs used one or two page requests and retries four. Each
  simulated 3,000 input and 600 output tokens with zero cached.
  Repeats sent nothing.
- **Reuse and interruption.** Seeded 14 extractions plus full and
  suspended scans with HEAD. Used a compound path for the old fill
  case because two smaller fills already suppressed that hint. All
  16 loads withheld stale results. Estimates preserved output bytes.
  Estimates and local measurement sent nothing. Refresh removed the
  reproduced hints. Counted six mock model requests per extraction
  and nine per scan. Each repeat sent none. Mixed published and
  suspended pages and neutral metadata checks passed. Z, AA, AF, T,
  W, R, S and U matched before and after.
- **Regression and diagnostics.** Repeated 544 control pairs, 40
  layer, clip, opacity and identity cases, 24 field pairs, 76 partial
  and complete values, 16 exposed field pairs and four forced field
  failures. All passed. AE preserved correction evidence with 14 safe
  log entries and extras across eight decisions. All 36 normal and
  verbose CLI cases passed with the grades fixture, including refusal,
  token limit, HTTP and preparation failures. No markers in output,
  warnings or run and step errors. All 12 repeats kept the notice and
  sent nothing. All four native warning and error settings survived.
- **Repository checks.** Repeated the
  [second diagnostic correction's](#second-group-1-diagnostic-correction)
  focused and wider pytest commands with unchanged exclusions. Both
  exited 1. Focused had 87 passed, two failed and five warnings in
  23.80 seconds. Both expectations at `test_probe.py:598` still
  require false without visible radio evidence. The approved rule
  requires unknown. Wider had 656 passed, 39 failed and 42 warnings
  before and after in 126.88 and 133.00 seconds. Sorted failure IDs
  matched and include the two focused failures. All 39 remain
  unresolved for full revalidation. Repeated DEV-007's engineering
  checks, formatting both affected modules. Ruff, ty, 17 checkout
  import identities, 100% docstring coverage, workflow, Markdown,
  assignment and diff checks passed. SHA-256 of
  `git diff HEAD -- src/pydelity` is
  `e26c1cea22ce81334497ef7f3d7cfdf88d40daaac9090dfe2b9c3e240476175c`.
- **Limits and resumption.** Restored DEV-007 to DONE. Bounds can
  overstate actual coverage. Complex or clipped marks may lose a
  hint. Checking paint adds local work. Whole-PDF exposure remains.
  Existing files stay on disk. Refresh may require paid requests
  under normal consent. No live calls, recovery, private PDF or saved
  run changes, other role edits, Windows or Python 3.14 check or
  commit. Independent testing should repeat the graphic covers,
  clipping and visible control cases. Keep frame 1 and pause for
  DEV-037 only. Suggested commit
  `fix(extraction): withhold hidden graphics from page hints`.

#### Eighth group 1 check and correction

- **Finding.** The user requested another major-only review and fixes.
  Reopened DEV-007,
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01 in batch 1. On an ordinary page, spelling evidence could
  reveal whether a covered answer matched its visible replacement.
  Both agents received the difference on both attempts. No further
  major issue found in DEV-019,
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  and I-03 in batch 4. Scope, names, contracts and assignments stand.
- **Inputs.** Started clean on `tz6/evals` at
  `59166a607757495bc154eddcd66c42be53abb13b`, source
  `6c8ffe2b74f043d87c4ae0cf27e09036324d9443`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. Checked the source
  diff against the [seventh check](#seventh-group-1-check-and-correction).
  Reconciled active work, handoff, recovery frame, context, decisions,
  scope, design, AB, AE, implementation review, verification and both
  full issue reports. Input hashes match DEV-007. From the repository
  root on macOS, Python 3.13.9 and PyMuPDF 2.1, used
  `.venv/bin/python -B -c` and `PYTHONPATH=src .venv/bin/python -B -`
  with synthetic pages and approved fixtures. Used disposable outputs,
  dummy keys, local providers and a guard against external connections.
- **Before.** Extended AB to pages with no widget. Printed a short
  label, one of two equal-length answers at the same spot, an opaque
  rectangle and a fixed visible answer on top. Switched the first
  answer between a match and a different word. Compared regular and
  bold type on three stand-ins. All six pairs had identical pixels
  at 72, 144, 200 and 300 dpi. Only the match repeated the visible
  answer in the guide. Facts except measurement time agreed. Page
  text, hint hashes and all four request bodies differed. In eight
  more pairs, adding a hidden letter changed five pairs of requests.
  The label disappeared or gained an extra space. The other three
  pairs had different measurements and hashes.
- **Cause and correction.** MuPDF grouped the lines before filtering.
  The foreground glyph could prove a covered copy at the same position.
  In `utils/visibility.py` track glyph positions within each paint
  operation. On affected pages exclude covered, invisible and blank
  letters before grouping. Keep advances, ligatures, direction and
  drawn rules. Check the remaining spans against the ordinary page
  image and retain the separate proof for complete field values.
  In `surveying/probe.py` use the adjusted layout for affected counts
  and preserve independent OCR totals. Updated the visibility proof
  from `cdcec5bff705549d` to `a24902fe32fcdf04` (SHA-256 prefixes).
  No version or schema change.
- **Refinements.** A single cover missed adjoining fills. Repeated
  white lettering and a rectangular clip left extra spaces. A second
  text measurement without the drawn paths lost an underline joined
  to a rule. Checked combined cover bounds, blank overlaps and clipped
  ink. Kept path callbacks. Forcing layout failure initially withheld
  guide text but still counted covered letters. Withhold those counts
  on failure. Seven injected failures now withheld the measurements
  and subsequent reads recovered. Twelve independent OCR checks passed.
- **Direct checks.** Compared 26 layouts, nine alternatives and four
  turns. All 936 pixel-identical pairs agreed on ordinary and styled
  text, geometry and facts except measurement time. Verified the
  visible label, single replacement and joined underline where present.
  All 24 exposed pairs retained visible lettering. Another 20 pairs
  of four-page documents agreed on repeated lines and boxes, including
  ten with offset crops. Compared with `git archive HEAD src/pydelity`
  in a temporary folder. First-page text, styles, fills, images and
  measurement status matched with styles off and on for the scan,
  Arabic publication, Japanese gazette, blank W-9 and in-memory filled
  W-9. Both W-9 facts and 23 fields matched.
- **Requests.** With three stand-ins, compared 40 clean, 72 corrected
  and 72 exhausted pairs. Measurements, hint hashes, hints, issues,
  estimates, usage and complete page request bodies matched after
  normalizing generated message and response IDs. Nine forced failure
  pairs agreed, and all 24 visibly different pairs produced different
  requests. Clean runs used one or two page requests, retries four.
  Each simulated 3,000 input and 600 output tokens, zero cached.
  Load matched and repeats used no requests.
- **Reuse.** Seeded 12 extractions and a complete and suspended scan
  with HEAD. All 14 loads withheld stale results. Estimates preserved
  output bytes. Estimates and local remeasurement sent nothing. Each
  refreshed extraction had a new hint hash. Counted six mock model
  requests per extraction and nine per scan with none on repeat.
  Mixed published and suspended pages and neutral metadata checks
  passed. Z, AA, AF, T, W, R, S and U matched before and after.
- **Regression checks.** Repeated AB and the earlier 160 ambiguous
  and 16 visible request pairs. Direct checks passed for 544 control
  pairs, 40 layer and identity cases, 24 field pairs, 76 partial and
  complete displays, 16 exposed field pairs and four forced failures.
  Of 504 adjacent field pairs, 498 had identical pixels and matching
  measurements. Six rotated appearances differed in pixels and still
  agreed on measurements. The 312 covered and 208 visible graphics
  pairs, five forced failures and 32 related annotation and replacement
  checks passed.
- **Diagnostics.** AE retained correction evidence with 14 safe log
  entries and extras across eight decisions. Checked four native
  display settings. All 36 normal and verbose CLI cases passed with
  the grades fixture and simulated providers, including refusal, token
  limits, HTTP and preparation errors. No injected markers in output,
  warnings or run and step errors. The 12 repeats sent nothing.
- **Repository checks.** Repeated the focused and wider pytest commands
  from the [second diagnostic correction](#second-group-1-diagnostic-correction)
  with the same paid, replay and four recovery exclusions. Both exited
  1. Focused had 87 passed, two failed and five warnings in 26.58
  seconds. Both expectations at `test_probe.py:598` require false for
  an unpainted radio. The approved rule requires unknown. Wider had
  656 passed, 39 failed and 42 warnings before and after in 126.06
  and 146.17 seconds. The sorted failure IDs matched and include the
  two focused failures. All 39 remain unresolved for full revalidation.
  Repeated DEV-007's engineering checks on both changed modules and
  the source tree. Ruff, ty, 17 checkout import identities, 100%
  docstring coverage, workflow, Markdown, assignment and diff checks
  passed. SHA-256 of `git diff HEAD -- src/pydelity` is
  `402e132cd9b621194a0f5e6ee3b451aee7a05768d935b64d2739e54da78db30f`.
- **Limits and resumption.** Restored DEV-007 to DONE. Conservative
  bounds can drop visible hints. Affected pages need an extra local
  measurement. Original PDF transmission remains an exposure. Old
  files stay on disk. Refresh may require paid requests under normal
  consent. No live calls, recovery of obscured content, private PDF
  or saved run changes, other role edits, Windows or Python 3.14 check
  or commit. Independent testing should repeat coincident replacements,
  clips, adjoining covers and failed measurements. Preserve recovery
  frame 1 and wait for DEV-037 only. Suggested commit
  `fix(extraction): exclude covered letters before measuring page text`.

#### Ninth group 1 check and correction

- **Finding.** The user requested another major-only review and fixes.
  Reopened DEV-007,
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01 in batch 1. A fully transparent mark could disclose which
  of two printed choices it touched. The marked label disappeared
  from both agents' spelling guides. No further major issue found in
  DEV-019,
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  and I-03 in batch 4. The approved plan and formal dispositions stand.
- **Inputs.** Started clean on `tz6/evals` at
  `4f9d44ad6821d12561ba2f65ad5aeeda850308aa`, source
  `77e5160d683ca406c056ae4e3b5baa8d03adf053`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. The prior source
  diff matched the [eighth check](#eighth-group-1-check-and-correction).
  Reconciled active work, handoff, recovery frame, context, decisions,
  scope, design, AB, AE, formal review, verification and both full issue
  reports. Input hashes match DEV-007. From the repository root on
  macOS with Python 3.13.9 and PyMuPDF 2.1, ran
  `.venv/bin/python -B -c` and `PYTHONPATH=src .venv/bin/python -B -`.
  Used synthetic pages, approved fixtures, disposable directories,
  dummy keys, loopback stand-ins and a guard against external requests.
- **Before.** Extended AB with two printed labels and one transparent
  mark. Moved a filled, stroked or outlined letter, a filled rectangle
  or a frame between the labels. All 15 pairs across three providers
  had identical pixels at 72, 144, 200 and 300 dpi. Only the untouched
  choice appeared in every extractor and verifier request, including
  both retries. Measurements, hint hashes and comparison hints differed.
  Correcting direct opacity alone left the same problem in three more
  pairs with an entirely transparent image mask.
- **Cause and correction.** MuPDF reports bounds even for operations
  that cannot paint. In `utils/visibility.py` exclude marks with zero
  opacity from text and control overlap checks, including inside nested
  transparent groups. Keep drawing order and align the two text passes.
  Check only the opacity channel for an empty image mask or stencil.
  Nonempty or unreadable masks remain possible covers. In
  `surveying/probe.py` exclude invisible lines over printed text from
  extra OCR counts and keep independent OCR regions. Updated the shared
  visibility proof from `a24902fe32fcdf04` to `ae79fa8d51ad7c02`
  (SHA-256 prefixes). No schema or version change.
- **Direct checks.** Compared four turns, five positions and 18 kinds
  of transparent or clipped mark. All 360 pairs agreed on pixels,
  ordinary and styled text and facts except measurement time. Both
  labels survived. All 160 visible pairs remained distinguishable.
  Comparing a transparency group with a page lacking that group
  changed some rendered edge pixels. Used an empty group as the blank
  control and repeated the comparisons. Across checkboxes and radios,
  288 transparent pairs retained both visible states. All 128 visible
  overlaps withheld state. Another 128 text and combo box pairs kept
  their visible value with the mark before or after the text.
- **Failures and regression.** In 24 mask decoding, sampling and size
  limit checks, uncertain coverage withheld the affected hint. The
  next successful read restored it. All 28 comparisons with groups,
  masks and following text passed. Repeated the eighth check's 936
  identical and 24 exposed pairs, 20 repeated-line checks, 12 OCR
  cases and seven forced failures. Repeated the prior 544 control
  pairs, 40 layer and identity cases, 24 field pairs, 76 partial and
  complete values, 16 exposed field pairs and four forced failures.
  All passed. Of 504 adjacent field pairs, 498 were pixel-identical.
  Six rotated appearances differed in pixels. All measurements agreed.
  The 312 covered and 208 visible graphic pairs, five injected failures
  and 32 related controls passed. A disposable `git archive HEAD src/pydelity`
  comparison retained first-page measurements, text, styles, images and
  fills for the scan, Arabic publication, Japanese gazette, blank W-9
  and in-memory filled W-9. Both W-9 facts and 23 fields matched.
- **Requests.** On three stand-ins, 36 clean, 54 corrected and
  54 exhausted pairs kept both printed choices on every attempt.
  Ordinary and styled measurements, facts except measurement time,
  hint hashes, hints, issues, planned requests, usage and page request
  bodies agreed after normalizing generated message and response IDs.
  All 24 visibly different pairs changed the requests. Original AB,
  the previous 160 ambiguous pairs and 16 visible pairs passed. Clean
  runs used one or two page requests, retries four. Each simulated
  3,000 input and 600 output tokens, zero cached. Repeats sent nothing.
- **Reuse and diagnostics.** Seeded 14 affected extractions, a complete
  scan and a suspended scan with HEAD. All 16 loads withheld stale
  results. Estimates left outputs unchanged. Estimates and local
  measurements sent nothing. All 14 refreshed extractions restored
  the missing choice in both agents' requests, including retries.
  Counted six mock model requests per extraction and nine per scan,
  zero on repeat. Mixed published and suspended pages and neutral
  metadata checks passed. Z, AA, AF, T, W, R, S and U matched before
  and after. AE retained correction evidence with 14 safe log entries
  and extras across eight decisions. All four native display settings
  survived. All 36 normal and verbose CLI cases on the grades fixture
  passed. No injected markers reached output, warnings or run and
  step errors. The 12 repeats retained disclosure and sent nothing.
- **Repository checks.** Repeated the focused and wider pytest commands
  from the [second diagnostic correction](#second-group-1-diagnostic-correction)
  with the same paid, replay and four recovery exclusions. Both exited
  1. Focused had 87 passed, two failed and five warnings in 28.24
  seconds. Both radio expectations at `test_probe.py:598` still require
  false without visible evidence. The approved rule requires unknown.
  Wider entry had 656 passed, 39 failed and 42 warnings in 128.49
  seconds. With other checks running, the first wider repeat had 655
  passed, 40 failed and 43 warnings in 152.55 seconds. The additional
  failure was
  `test_break_requests_sent_at_once_are_held_to_max_cost_together`.
  Isolated with the focused flags and that node in
  `tests/pydelity/verifying/test_verification.py`, it passed with five
  warnings in 1.88 seconds.
  Reran the full selection without other checks running. It returned
  to 656 passed, 39 failed and 42 warnings in 127.68 seconds. Sorted
  failure IDs matched entry, including the two focused failures. All
  39 remain unresolved for full revalidation. Reran DEV-033's spending
  selection with `--tb=line --show-capture=no`. All 26 passed with 26
  warnings in 6.16 seconds. The extra failure did not recur. Its cause
  remains uncertain because the wider command disables tracebacks.
  Include that concurrency case in independent testing.
- **Engineering and limits.** Repeated DEV-007's engineering checks,
  formatting both affected modules. Ruff, ty, 17 checkout import
  identities, 100% docstring coverage, workflow, Markdown, assignment
  and diff checks passed. SHA-256 of `git diff HEAD -- src/pydelity` is
  `2129e6e2dc83d5f87b0427a431bddf2cbe0feb0b0a9dfde37411ca3b48ce7920`.
  The extra mask check uses at most nine million opacity samples per
  mask. Larger, unreadable or partially painted masks may cost a hint.
  Earlier files stay on disk. Refresh may require paid requests under
  normal consent. Whole-PDF transmission remains an exposure. No live
  calls, recovery of obscured content, private PDF or saved run changes,
  edits to other roles' artifacts, Windows or Python 3.14 check or commit.
- **Resumption.** Restored DEV-007 to DONE. Independent testing should
  repeat transparent marks over choices, nested groups, empty masks
  and overlap with visible controls. Keep frame 1 and wait for DEV-037
  only. Suggested commit
  `fix(extraction): ignore fully transparent marks in visibility checks`.

#### Tenth group 1 check and correction

- **Finding.** The user requested another major-only review and
  correction. Reopened DEV-007,
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01 in batch 1. A mark entirely outside the PDF's clipping
  area could disclose its location by removing just the printed
  choice it touched. Clipped marks could also make a visible control
  lose its state hint. The approved plan, names and recovery frame
  still apply. See DEV-019 for the related diagnostic failure.
- **Inputs.** Started clean on `tz6/evals` at
  `85c4b59f9d5619710867081b3209de4a8f5f5f90`, source
  `01b96e7fd989fa31be4060a8e19c5bdfc24534e5`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. The previous source
  diff matched the [ninth check](#ninth-group-1-check-and-correction).
  Reconciled the active assignment, handoff, recovery frame, decisions,
  scope, design, context, AB, AE, formal review, verification and both
  full issue reports. Input hashes match DEV-007. Same repository root,
  platform, Python and PyMuPDF versions, offline Python commands,
  synthetic inputs, approved fixture set, isolated directories, dummy
  keys and loopback stand-ins as the ninth check.
- **Before.** Moved one clipped mark between two printed choices.
  Used filled, outlined and stroked marks, images, nested and empty
  clips, triangles, disjoint paths, curves, a hole and a text clip.
  All 27 pairs across three providers rendered identically at 72,
  144, 200 and 300 dpi. The spelling guides in the extractor and
  verifier requests and both retries kept only the untouched choice.
  Page text, hint hashes and comparison hints differed. Eight more
  cases lost a visible checked state with no pixel change.
- **Cause and correction.** In `utils/visibility.py` the checks
  already rejected values inside uncertain clips. They could still
  use the full bounds of a clipped mark as evidence that earlier ink
  was covered. Bound possible covers by each completed clip before
  checking glyphs and controls. Include empty intersections and the
  outer bounds of text clips. For complex paths, measure coverage
  with the path's fill rule on a blank single-channel mask restricted
  to the area of the affected marks. Keep the stricter proof for
  accepting any value. Preserve drawing order and exclude fully
  clipped letters before measuring lines. Reject incomplete overlap
  measurements. Changed the shared visibility proof from
  `ae79fa8d51ad7c02` to `fc7907ddbe84b1e2` (SHA-256 prefixes).
  No schema or version change.
- **Direct checks.** Four turns, four positions and 20 kinds of
  clipped marks gave 320 matching pairs with both choices intact.
  Compared pixels, ordinary and styled text, and facts excluding
  measurement time. For a text clip, kept the same independent
  nonprinting letter in the blank comparison. Omitting that letter
  changes the separate OCR count by one. All 160 visible pairs
  remained distinct. On checkboxes and radios, 320 clipped pairs
  retained both states and 160 visible overlaps withheld state.
  Complex clips admitting all or part of a mark gave 100 distinct
  label pairs, kept all 100 following labels and withheld all 200
  overlapping states. In 80 injected measurement failures and 16
  mask limit cases the affected hints were withheld and recovered
  on the next successful measurement. Process output during the
  failure checks exposed the issue tracked under DEV-019.
- **Requests.** On three offline providers, 40 clean, 60 corrected
  and 60 exhausted pairs kept both printed choices on every attempt.
  Pixels, facts except measurement time, styled text, hint hashes,
  hints, issues, estimates, usage and page request bodies agreed
  after normalizing generated message and response IDs. All 30
  visibly different pairs changed the requests. Original AB and the
  previous 160 ambiguous and 16 visible pairs passed. Clean runs
  used one or two page requests and retries four. Each simulated
  3,000 input and 600 output tokens, zero cached. Repeats sent none.
- **Reuse.** A disposable `git archive HEAD src/pydelity` seeded
  nine affected extractions and complete and suspended scans.
  All 11 loads withheld old results. Estimates left output files
  unchanged. Estimates and local measurements sent no requests.
  Both agents and retries regained both labels on refresh. Six mock
  model requests per extraction and nine per scan, zero on repeat.
  Mixed published and suspended pages and neutral metadata passed.
  Z, AA, AF, T, W, R, S and U matched before and after.
- **Regression.** Repeated the ninth check's direct comparisons,
  nested and failure cases, eighth check's 936 matching and 24
  visibly distinct pairs, independent OCR and repeated lines, and
  earlier control, text field, adjacent value and graphic checks.
  All matched, including six rotated adjacent pairs with different
  pixels and matching measurements. The same first-page comparisons
  with HEAD passed for the scan, Arabic publication, Japanese gazette,
  blank W-9 and in-memory filled W-9, including both sets of 23 fields.
  Repeated the focused command from the
  [second diagnostic correction](#second-group-1-diagnostic-correction).
  Exit 1, 87 passed, two failed and five warnings in 24.74 seconds.
  Both known radio expectations at `test_probe.py:598` require false
  where the approved rule requires unknown. Wider offline entry had
  656 passed, 39 failed and 42 warnings in 127.94 seconds. Repeat
  after the diagnostic correction. Ruff, ty, 17 checkout imports,
  100% docstring coverage, workflow and diff checks passed. SHA-256
  of `git diff HEAD -- src/pydelity` for the visibility fix alone was
  `b9372f7ad737e6432e0336a485ecd8ac8a08e9771fedf12c086751b70f36896c`.
- **Limits and resumption.** Restored DEV-007 to DONE. Partial or
  uncertain coverage and masks over nine million samples can still
  cost hints. Old files remain on disk. Paid refresh needs normal
  consent. Whole-PDF transmission remains an exposure. Independent
  testing should repeat clipped marks, nested clips and failed
  measurements. No paid calls, recovery of obscured content, private
  PDF or saved run changes, other role edits, Windows or Python 3.14
  check or commit. Suggested commit
  `fix(extraction): ignore clipped covers of labels and controls`.

#### Eleventh group 1 check and correction

- **Finding.** The user requested a major-only review and fixes.
  Reopened DEV-007,
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01 in batch 1. A fully covered graphic could still affect
  the verifier and saved review. No additional major issue found in
  DEV-019,
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  and I-03 in batch 4. The approved scope, names, implementation plan,
  recovery assignment and formal dispositions stand.
- **Inputs.** Started clean on `tz6/evals` at
  `d35cd8cdbe639ff06ed878fbfebaf0cd12a83fa0`, source
  `933df92030c513b45cb2c9440b46ce22c76297e6`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. The preceding source
  diff matched the
  [tenth diagnostic correction](#tenth-group-1-diagnostic-correction).
  Reconciled active work, handoff, recovery frame, scope, design,
  context, decisions, AB, AE, formal review, verification and both
  complete issue reports. Input hashes match DEV-007. Ran from the
  repository root on macOS with Python 3.13.9 and PyMuPDF 2.1.
  Used `.venv/bin/python -B -c` and `PYTHONPATH=src .venv/bin/python -B -`
  with synthetic pages, approved fixtures, temporary outputs, dummy
  keys, loopback stand-ins and a guard against external requests.
- **Before.** Extended the
  [seventh check](#seventh-group-1-check-and-correction) with a picture
  in a proposed table or a red fill under a proposed box. Later page
  or field paint hid it behind a complex clip or gradient. All 16
  pairs rendered identically at 72, 144, 200 and 300 dpi. Both
  extractor attempts matched. Both verifier attempts differed on
  `images_dropped` or `fills_differ`. With verification disabled,
  all 16 pairs differed in saved issues. Immediate reuse kept the
  difference. Further checks found the same disclosure with grouped
  paint and opaque image and vector masks.
- **Cause and correction.** The graphics filter treated a clip that
  could not prove a visible placement as proof that its contents could
  cover nothing. It also skipped gradient covers. In
  `utils/visibility.py` retain possible covers separately from hints.
  Bound each by its placement, groups and active clips, including
  nested clips. Check the previous graphic's corners and center
  against each applicable path or mask. Account for adjoining covers
  and opaque shading in paint order. Share the clip geometry used for
  labels and controls. Sample just the pixels touching each point on
  a blank opacity mask. Preserve holes and partial exposure. A solid
  image mask rendered as 254 on a 255 scale, so use the existing
  contrast threshold. For vector soft masks record only the mask's
  fills and apply the alpha or luminosity rule to a blank rectangle.
  Unsupported mask contents remain possible covers. Changed the shared
  visibility proof from `fc7907ddbe84b1e2` to `5b18b528de91ab45`
  (SHA-256 prefixes). No version or schema change.
- **Direct checks.** Across four turns and with and without unrelated
  graphics, 512 fully covered pairs matched on pixels, facts except
  measurement time and ordinary and styled page text, pictures and
  fills. All 544 visibly distinct pairs retained the exposed marks.
  Repeated a subset at three fractional positions with and without
  cropping. All 336 covered pairs matched and 144 exposed pairs
  stayed distinct. Tested empty, split and translucent masks, multiple
  paths, curves, holes, clips around groups, pictures, strokes and
  gradients. In 80 forced failures incomplete measurements withheld
  graphics. All 32 reduced mask limit cases kept covered graphics
  out of the hints. Successful reads restored the original results.
- **Requests.** Across three stand-ins, ran 64 clean pairs without
  verification, 64 corrected and 64 exhausted pairs with verification.
  All 192 covered pairs agreed on page measurements, hint hashes,
  hints, issues, estimates, usage and page request bodies after
  normalizing generated message and response IDs. All 72 exposed
  pairs differed as expected. The visible picture or fill produced
  the intended verifier hint or review issue without extra attempts.
  Clean runs used one page request and retries four. Each simulated
  3,000 input and 600 output tokens with zero cached. Repeats sent
  nothing. Original AB and the prior 160 ambiguous and 16 visible
  control pairs matched the previous results.
- **Reuse.** Seeded 24 affected extractions and complete and suspended
  scans using a disposable `git archive HEAD src/pydelity`. All 26
  loads withheld stale results. Estimates left files unchanged.
  Estimates and local measurement sent no requests. Refresh removed
  the reproduced hints. Counted six mock model requests per extraction
  and nine per scan, zero on repeat. Mixed published and suspended
  pages and neutral metadata passed. Z, AA, AF, T, W, R, S and U
  matched before and after.
- **Regression.** Repeated the earlier control, field, graphic,
  adjacent value, clipped letter and clipped control checks. The
  results matched, including six rotated adjacent pairs with different
  pixels and equal measurements. The earlier 936 matching and 24
  exposed pairs, repeated lines, independent OCR and measurement
  failure controls passed. First-page measurements, text, styles,
  image placements and fills matched HEAD for the scan, Arabic
  publication, Japanese gazette and blank and filled W-9. Both W-9
  measurements retained all 23 fields. AE preserved correction
  evidence with 14 safe logs and extras over eight decisions. All
  four native display settings passed. Repeated the tenth check's
  12 API failures, 24 CLI declines and 36 normal and verbose CLI
  cases. No injected markers in diagnostics or tracebacks. All 12
  CLI repeats retained disclosure and sent no requests.
- **Repository checks.** Repeated the focused and wider pytest
  commands from the
  [second diagnostic correction](#second-group-1-diagnostic-correction)
  with the same paid, replay and four recovery exclusions. Both
  exited 1. Focused had 87 passed, two failed and five warnings in
  25.77 seconds. Both radio expectations at `test_probe.py:598`
  require false with empty appearances. The approved rule requires
  unknown. Wider entry had 656 passed, 39 failed and 42 warnings in
  125.93 seconds. The final run in isolation had 656 passed, 39
  failed and 42 warnings in 125.17 seconds. Sorted failure IDs
  matched entry, including both focused failures. All 39 remain
  unresolved for full revalidation.
  Repeated DEV-033's spending selection with
  `--tb=line --show-capture=no`. All 26 passed with 26 warnings
  in 8.33 seconds. Repeated DEV-007's engineering checks and checked
  formatting on `src/pydelity/utils/visibility.py`. Ruff, ty, all
  17 checkout import identities, 100% docstring coverage, workflow,
  Markdown, assignment and diff checks passed. SHA-256 of
  `git diff HEAD -- src/pydelity` is
  `d92ffc60520d48f8c9718fd3c852120a5b1819521378c9f8938db6ef10bbc4a6`.
- **Limits and resumption.** Restored DEV-007 to DONE. The five
  sample points are conservative. Small openings, unsupported
  soft masks and image masks over nine million samples can cost
  advisory hints. Earlier files remain on disk. Refresh may require
  paid requests under normal consent. Whole-PDF transmission remains
  an exposure. No live calls, recovery of obscured content, private
  PDF or saved run changes, other role edits, Windows or Python 3.14
  check or commit. Independent testing should repeat the opaque and
  partially exposed pairs across clips, shading and masks. Preserve
  recovery frame 1 and wait for DEV-037 only. Suggested commit
  `fix(extraction): keep covered graphics out of verifier hints`.

#### Twelfth group 1 check and correction

- **Finding.** The user requested another major-only review and fixes.
  Reopened DEV-007,
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01 in batch 1. A mark hidden by a soft mask disclosed its
  location through a missing label or field value. No new major
  issue found in DEV-019,
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  and I-03 in batch 4. The approved plan, names, contracts and
  recovery assignment stand. Formal disposition remains with Reviewer.
- **Inputs.** Assessed the clean checkout on `tz6/evals` at
  `3a7795f6cc49553570c6a4e1369dc670d9b1a970`, source
  `71edd90d04689488e0dae5f426fb9e96296b13f2`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. The preceding source
  change matched the [eleventh check](#eleventh-group-1-check-and-correction).
  Reconciled active work, handoff, recovery frame, requirements,
  design, decisions, project context, AB, AE, implementation review,
  verification and both complete issue reports. Input hashes match
  DEV-007. Ran from the repository root on macOS with Python 3.13.9
  and PyMuPDF 2.1. Used `.venv/bin/python -B -c`,
  `.venv/bin/python -B -` and `PYTHONPATH=src .venv/bin/python -B -`
  with synthetic forms, approved fixtures, disposable folders,
  dummy keys, loopback stand-ins and a guard against outside requests.
- **Before.** Moved an invisible mark between Accept and Refuse.
  All 27 pairs across three stand-ins matched at 72, 144, 200 and
  300 dpi. In 18 pairs only the untouched label reached the extractor,
  verifier and both retries. The saved page input hashes differed.
  Nine pairs lost both labels. A visible checked control could also
  lose its state. Inside fields the position of an invisible letter
  could change the submitted value. Confirmed this in four text pairs
  and one combo box pair against a disposable `git archive HEAD src/pydelity`.
  The list box already matched and stayed a regression control.
- **Correction.** The overlap check treated the drawings that build
  the mask as page ink and used the full bounds of later marks even
  under zero opacity. In `utils/visibility.py` share the mask with
  text, controls and graphics. Recording only fills still gave away
  the marked choice with strokes, images, lettering and additional
  clips. Let MuPDF record the mask operations in order, including
  nested masks and transfer functions. Sample opacity on a blank
  rectangle within the affected bounds. Keep uncertain marks out of
  hints. Exclude mask lettering from both text passes because MuPDF
  can skip picture masks during the second pass. In a field, separate
  a fully clipped text run from the displayed value. Withhold possible
  fragments when blocked letters extend beyond the remaining ink.
  Changed the visibility proof from `5b18b528de91ab45` to
  `8bb3bdfad10280ba` (SHA-256 prefixes). No schema or version change.
- **Local evidence.** Across four rotations and with styles off and on,
  512 hidden label pairs and 512 hidden checkbox or radio pairs
  matched each other and the unmarked controls on pixels, facts
  except measurement time and text. Each series also passed 192
  distinct visible pairs. Tested filled, outlined and stroked marks,
  pictures, holes, disjoint paths, alpha, luminosity, nested masks
  and inversion. All 96 hidden field pairs matched, 36 visible pairs
  stayed distinct and 36 possible fragments stayed unconfirmed.
  In 160 injected mask failures, incomplete reads withheld hints.
  Sixteen reduced mask limits kept the conservative overlap check.
  Successful reads restored the expected results.
- **Requests and reuse.** Across the mask and field checks, all 352
  hidden pairs matched on page request bodies after normalizing
  generated message and response IDs, facts, text, hashes, hints,
  issues, estimates and usage. These included 88 clean, 132 corrected
  and 132 exhausted pairs. All 48 visibly different pairs remained
  distinct. One page request without verification, two for clean
  verification and four on retry. Each used 3,000 simulated input and
  600 output tokens with zero cache tokens. Repeats sent nothing.
  The field comparison initially regenerated PDF IDs and counted just
  one run in a cumulative ledger. Reused identical bytes and checked
  both runs. All 12 prior field pages stayed unavailable until refreshed.
  Separately seeded 12 affected extractions and complete and suspended
  scans. All 14 loads withheld stale results. Estimates preserved
  files. Estimates and local measurement sent no requests. Refresh
  used six mock model requests per extraction and nine per scan, then
  zero on repeat. Mixed published and suspended pages, neutral
  metadata and Z, AA, AF, T, W, R, S and U passed.
- **Diagnostics.** AE retained the correction evidence with 14 safe
  logs and extras across eight decisions. All four native display
  settings passed. Repeated the 36 normal and verbose CLI cases and
  12 repeats from the [tenth diagnostic check](#tenth-group-1-diagnostic-correction).
  A global display list fault also disabled ordinary page rendering.
  The uncaught direct API exception reached the harness traceback.
  Isolated the mask fault and repeated ten failures on three providers.
  No injected markers or tracebacks in process output, including
  60 CLI declines. Separately caught the ordinary render error in
  three API calls. Six CLI runs continued past survey, exited 1 and
  kept the marker out of diagnostics and failed run records.
- **Regression.** Original AB, 160 ambiguous and 16 positive page
  request pairs passed. Repeated the earlier control, layer, field,
  adjacent value and graphics checks. Results matched the eleventh
  check, including 76 complete or partial field cases and six rotated
  adjacent pairs with different pixels and equal measurements.
  Repeated 512 covered and 544 exposed graphic pairs, 320 hidden and
  160 visible pairs each for clipped labels and controls, graphics
  and clipping faults, repeated lines and independent OCR counts.
  First-page measurements, lines, styles, image placements and fills
  matched HEAD for the scan, Arabic publication, Japanese gazette
  and blank and in-memory filled W-9. Both W-9 facts matched with
  23 fields each.
- **Repository checks.** Repeated the focused and wider pytest
  commands from the [first check](#group-1-check-and-correction-after-group-4)
  and the [second diagnostic check](#second-group-1-diagnostic-correction).
  Included the PDF and rendering additions to the focused selection.
  Kept the paid, replay and four recovery exclusions. Focused
  exited 1 with 87 passed, two failed and five warnings in 24.36
  seconds. Both radio cases at `test_probe.py:598` expect false from
  empty appearances. The approved rule requires unknown. The wider
  entry run exited 1 with 656 passed, 39 failed and 42 warnings in
  125.46 seconds. The final isolated run also exited 1 with
  656 passed, 39 failed and 42 warnings in 126.33 seconds. Sorted
  failing IDs matched the baseline, including both focused failures.
  All 39 remain unresolved for full revalidation.
  Repeated DEV-033's spending selection with
  `--tb=line --show-capture=no`. All 26 passed with 26 warnings
  in 7.99 seconds. Repeated DEV-007's engineering commands and
  checked formatting on `src/pydelity/utils/visibility.py`. Ruff,
  ty, 17 checkout import identities, 100% docstring coverage,
  workflow, Markdown, assignment and diff checks passed. SHA-256
  of `git diff HEAD -- src/pydelity` is
  `652d0ea3b4fc71f2056dd4c17da0063c1830ebd027a487c54049d907b71b0bd3`.
- **Limits and resumption.** Restored DEV-007 to DONE. Uncertain
  or oversized masks and partial fields can cost advisory hints.
  Old files remain on disk. Refresh can require normal paid calls
  under consent. Whole-PDF transmission remains an exposure.
  No live calls, recovery of obscured content, private PDF or saved
  run changes, other role edits, Windows or Python 3.14 check or
  commit. Independent testing should repeat the invisible and
  exposed mark pairs, fragment controls and refresh with the same
  PDF bytes. Preserve recovery frame 1. Wait for DEV-037 only.
  Suggested commit
  `fix(extraction): prevent masked marks from revealing choice locations`.

#### Thirteenth group 1 check and correction

- **Finding.** The user requested another major-only review and fixes.
  Reopened DEV-007,
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01 in batch 1. Moving an invisible image between printed
  choices revealed which one it touched. No additional major issue
  found in DEV-019,
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  or I-03 in batch 4. The approved plan, names, contracts, recovery
  frame and formal dispositions stand.
- **Inputs.** Started clean on `tz6/evals` at
  `06c8700990222e5ca98f4ff32f04e091447db4c9`, source
  `8c9689c4ff77e6bce1d82f763bbe5bf4e461338b`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. The preceding source
  diff matched the [twelfth check](#twelfth-group-1-check-and-correction).
  Reconciled active work, handoff, recovery assignment, requirements,
  design, decisions, project context, formal review, AB, AE,
  verification and both complete issue reports. Input hashes match
  DEV-007. Ran from the repository root on macOS with Python 3.13.9
  and PyMuPDF 2.1. Used `.venv/bin/python -B -c`,
  `.venv/bin/python -B -` and `PYTHONPATH=src .venv/bin/python -B -`
  with synthetic pages, approved fixtures, temporary outputs, dummy
  credentials, loopback stand-ins and a guard against outside requests.
- **Before.** Extended the previous pair of printed choices with
  an eight by four image. Only the transparent part fell inside the
  clip. Moved the image between Accept and Refuse. Across three
  providers, all 27 pairs rendered identically at 72, 144, 200 and
  300 dpi. Facts, text, hint hashes and saved hints differed.
  Both agents and both retries received only the untouched label
  with recovery off. Also reproduced a missing state on a visible
  control, missing graphic hints under an invisible stencil and
  missing labels with a PDF color key, even without a separate mask.
- **Cause and correction.** The overlap check rejected wholly empty
  masks but still used the image rectangle when any ink existed
  elsewhere. A directly painted stencil could also count as an
  opaque cover over a picture or fill. In `utils/visibility.py`
  retain the active path and opacity clips for image placements.
  Use the alpha channel computed by MuPDF for transparent colors.
  Sample only opacity and clip geometry on blank masks. Require a
  common nonzero pixel where the placement meets the printed glyph
  or control. Check a stencil's opacity at the existing graphic
  comparison points. Keep sequence numbers and conservative bounds
  on uncertain coverage. Changed the shared visibility proof from
  `8bb3bdfad10280ba` to `8ede02d026849fd1` (SHA-256 prefixes).
  No version or schema change.
- **Direct checks.** Tested partial and empty image masks, stencils,
  color keys, nested and disjoint clips, holes, different positions
  and all four rotations. Checked text with styles on and off.
  In the first label run 112 comparisons to a page without an alpha
  group differed only in rendered pixels. The two mark positions
  matched. Used an empty mask in the same transparency group for
  the blank control, as for the checkboxes. All 384 hidden label
  pairs and 384 hidden checkbox or radio pairs matched on pixels,
  facts except measurement time and page text. Each series kept
  160 visible pairs distinct. Another 192 pairs with an image and
  clip reaching separate parts of a control preserved both states.
  All 192 exposed counterparts withheld ambiguous states. All 192
  hidden graphic pairs kept the two pictures or fills. All 80 visible
  pairs passed, including partial opacity.
- **Requests.** Across three stand-ins, 48 clean, 72 corrected and
  72 exhausted pairs agreed on facts, text, hashes, hints, issues,
  estimates, usage and every page request body after normalizing
  generated message and response IDs. All 30 exposed pairs stayed
  distinct. Each page request used 3,000 simulated input and 600
  output tokens with zero cached. One request without verification,
  two for clean verification and four on retry. Repeats sent nothing.
  Also compared 36 graphic pairs against `git archive HEAD src/pydelity`.
  At HEAD six pairs differed on the missing picture issue without
  verification. Six others differed in both verifier requests.
  After correction all 36 matched, including the earlier unaffected
  comparisons.
- **Reuse and failures.** Seeded 12 affected extractions and complete
  and suspended scans from the archived source. All 14 loads withheld
  stale results. Estimates left files unchanged. Estimates and local
  measurements sent nothing. Refresh used six mock model requests per
  extraction and nine per scan, zero on repeat. Mixed published and
  suspended pages and neutral metadata passed. Z, AA, AF, T, W, R, S
  and U matched before and after. In 160 forced measurement failures
  and 64 reduced mask limits the affected hints stayed unconfirmed.
  Normal reads restored them.
- **Regression.** Original AB and 160 ambiguous and 16 positive
  request pairs passed. Repeated the prior 544 controls, 40 layer
  cases, 24 field checks, 76 fragment or complete values, 504
  neighboring value comparisons and the previous graphic checks.
  Results matched, including six rotated adjacent pairs with different
  pixels and equal measurements. The twelfth check's 96 hidden,
  36 visible and 36 possible field fragments passed, as did its
  mask failure checks, previous OCR controls and the eleventh
  check's 512 hidden and 544 exposed graphic pairs. First-page
  measurements, text, styles, pictures and fills matched HEAD for
  the scan, Arabic publication, Japanese gazette and both W-9s.
  Blank and in-memory filled W-9 facts retained all 23 fields.
- **Diagnostics.** AE preserved correction evidence with 14 safe logs
  and extras across eight decisions. All four native display settings
  passed. Repeated the 36 CLI cases and 12 repeats. In separate
  child processes ran 18 new and 30 previous callback failures
  through measurement, estimate, CLI declines in both modes and
  corrected extraction. All 96 declines sent nothing. No injected
  markers or tracebacks reached process output. Reuse sent nothing.
- **Repository checks.** Repeated the focused and wider pytest
  commands recorded in the
  [twelfth check](#twelfth-group-1-check-and-correction), with the same
  paid, replay and four recovery exclusions. Focused exited 1 with
  87 passed, two failed and five warnings in 24.63 seconds. Both
  radio expectations at `test_probe.py:598` require false with empty
  appearances. The approved rule requires unknown. The wider baseline
  exited 1 with 656 passed, 39 failed and 42 warnings in 125.69 seconds.
  The final isolated run exited 1 with 656 passed, 39 failed
  and 42 warnings in 128.03 seconds. The sorted failure IDs matched
  both the baseline and the twelfth check, including both focused
  failures. All 39 remain unresolved for full revalidation.
  Repeated DEV-033's spending selection with
  `--tb=line --show-capture=no`. All 26 passed with 26 warnings
  in 8.49 seconds. Repeated DEV-007's engineering commands and checked
  formatting on `src/pydelity/utils/visibility.py`. Ruff, ty, all
  17 checkout import identities, 100% docstring coverage, workflow,
  Markdown, assignment and diff checks passed. SHA-256 of
  `git diff HEAD -- src/pydelity` is
  `5b48048849f01647d63520bdfd65532f9cb6b30276c207ef1ae54317a96b424b`.
- **Limits and resumption.** Restored DEV-007 to DONE. Sampling
  remains bounded. Unreadable or oversized masks can cost advisory
  hints. Earlier files remain on disk. Refresh may require paid
  requests under normal consent. Whole-PDF transmission remains an
  exposure. No live calls, recovery of obscured content, private PDF
  or saved run changes, other role edits, Windows or Python 3.14
  checks or commit. Independent testing should repeat the cropped
  and exposed placements, color keys and same-file refresh cases.
  Preserve frame 1. Wait for DEV-037 only. Suggested commit
  `fix(extraction): check clipped image opacity before suppressing hints`.

#### Fourteenth group 1 check and correction

- **Finding.** The user requested another major-only review and fixes.
  Reopened DEV-007,
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01 in batch 1. An invisible fill or stroke disclosed which
  choice it touched. No further major issue found in DEV-019,
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  or I-03 in batch 4. The approved scope, design, plan, names,
  contracts, recovery assignment and formal dispositions stand.
- **Inputs.** Started clean on `tz6/evals` at
  `f6e688c18a0af55e31a8bfeeaba247ea5adfee03`, source
  `4d754d1947d7df00dcf86d085c587460afcf5199`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. The preceding source
  diff matched the [thirteenth check](#thirteenth-group-1-check-and-correction).
  Reconciled active work, handoff, frame 1, context, scope, design,
  decisions, AB, AE, formal review, verification and both complete
  supplementary reports. Input hashes match DEV-007. From the
  repository root on macOS with Python 3.13.9 and PyMuPDF 2.1 used
  `.venv/bin/python -B -c`, `.venv/bin/python -B -` and
  `PYTHONPATH=src .venv/bin/python -B -`. Used synthetic pages,
  approved fixtures and temporary outputs. Used dummy credentials,
  loopback stand-ins and a socket guard for request comparisons.
- **Before.** Printed Accept and Refuse 45 points apart. Moved a
  drawing between them, keeping its ink outside the clip or
  canceling its fill with coincident subpaths. Compared 13 pairs
  across all three providers with recovery off. Pixels matched in
  all 39 pairs at 72, 144, 200 and 300 dpi. Both agents and both
  retries received only the untouched label. Text, hint hashes
  and saved hints differed in all 39 pairs, facts in 21. An
  invisible drawing also removed a visible control state and
  suppressed a picture or fill. An empty fill could itself reach
  the style comparison.
- **Cause and correction.** In `utils/visibility.py` a path's
  bounds could cover a label even where its interior was empty.
  Retain the fill rule, transform and stroke settings for bounded
  samples on blank masks. Require a common painted pixel within
  the glyph or control and its active clips. Keep the direct
  bounds check for solid rectangles. Exclude empty fills from
  hints without changing paint order. The first implementation
  tested only the corners and center for later paths. It exposed
  a fully covered circle and triangle through empty corners. Keep
  the existing conservative test for graphic covers and rule out
  a path only when it misses the whole earlier graphic. Changed
  the shared visibility proof from `8ede02d026849fd1` to
  `d5315d122a2d0917` (SHA-256 prefixes). No schema or version change.
- **Direct checks.** Exercised even-odd and nonzero fills, separated
  parts, outlines, dash gaps, square caps, nested and split clips,
  rotations, offsets and styles on and off. In separate label and
  control series all 208 invisible pairs matched on pixels, facts
  except measurement time and text. Both visible control states
  survived. All 160 visible pairs per series distinguished the
  positions or withheld the ambiguous state. Another 64 invisible
  and 64 exposed pairs per series passed with alternating strips
  of paint and clipping. All 104 invisible picture or fill pairs
  matched the page without the mark. All 80 exposed pairs changed
  pixels and kept the unaffected graphic. All eight covered circle
  and triangle pairs retained just the two front fills.
- **Offline requests.** Across three stand-ins, 26 clean, 39
  corrected and 39 exhausted pairs matched on facts, text, hint
  hashes, hints, issues, estimates, usage and every page request
  body after normalizing generated message and response IDs.
  Both labels reached both agents. All 30 visible pairs remained
  distinct. One request without verification, two on clean
  verification and four on retry. Each simulated 3,000 input and
  600 output tokens, zero cached. Repeats sent nothing. Compared
  60 additional graphic pairs with `git archive HEAD src/pydelity`.
  At HEAD all 60 differed in the measured hints or their hashes.
  Missing picture issues differed for 15 pairs without verification
  and both verifier requests differed for 15 more. All 60 matched
  after correction.
- **Reuse and uncertainty.** Seeded 13 affected extractions and
  complete and suspended scans with the prior source. All 15
  withheld stale results. Estimates preserved files. Estimates and
  measurements sent nothing. Refresh used six mock model calls
  per extraction and nine per scan, zero on repeat. Mixed published
  and suspended pages and neutral metadata passed. Z, AA, AF, T,
  W, R, S and U matched before and after. Forced 96 path retention
  or drawing failures. No affected state or label was confirmed.
  With the mask budget reduced to one pixel for 96 cases, the
  first check expected the whole label to disappear. In 12 cases
  a visible fragment survived. Checked for the complete affected
  label and the independent one separately. No affected label
  survived in full and no doubtful control state was reported.
  Normal reads restored the hints.
- **Regression.** Repeated original AB, 160 ambiguous and 16
  visible request pairs. All passed. Repeated the 544 controls,
  40 layer cases, 24 field checks, 76 fragment or complete values
  and 504 neighboring value comparisons, including the six known
  rotated pixel differences with matching measurements. Repeated
  the earlier graphics checks including 512 hidden and 544 exposed
  pairs, field fragments, repeated lines, OCR and image, mask and
  clipping failures. All passed. First-page measurements, text,
  styles, pictures and fills matched HEAD for the scan, Arabic
  publication, Japanese gazette and both W-9s. Facts retained all
  23 fields on the blank and in-memory filled W-9s.
- **Diagnostics.** AE kept correction evidence and passed 14 log
  and extra checks across eight decisions. All four native display
  settings passed. Repeated 36 CLI cases and 12 repeats. Exercised
  18 new and 48 previous callback failures in isolated processes
  through measurement, estimate, normal and verbose CLI declines
  and corrected extraction. All 132 declines sent nothing. No
  marker or traceback reached process output. Reuse sent nothing.
- **Repository checks.** Repeated the focused and wider pytest
  commands from the [twelfth check](#twelfth-group-1-check-and-correction)
  with the same paid, replay and four recovery exclusions. Focused
  exited 1 with 87 passed, two failed and five warnings in 24.65
  seconds. Both tests at `test_probe.py:598` expect false for
  empty radio appearances. The approved rule requires unknown.
  The wider baseline exited 1 with 656 passed, 39 failed and 42
  warnings in 127.95 seconds. The final isolated run exited 1
  with 656 passed, 39 failed and 42 warnings in 127.38 seconds.
  Sorted failure IDs matched the baseline and the thirteenth
  check, including both focused failures. All 39 remain open
  for full revalidation.
  Repeated DEV-033's spending selection with
  `--tb=line --show-capture=no`. All 26 passed with 26 warnings
  in 9.64 seconds. Repeated DEV-007's engineering commands and
  checked formatting on `src/pydelity/utils/visibility.py`. Ruff,
  ty, 17 checkout import identities, 100% docstring coverage,
  workflow, Markdown, assignment and diff checks passed. SHA-256
  of `git diff HEAD -- src/pydelity` is
  `43ea07d3127f172029782159f814ee6431258dbe086ba369cfafd2b0333e0874`.
- **Limits and resumption.** Restored DEV-007 to DONE. Mask
  sampling stays bounded. Unreadable or oversized geometry can
  cost hints. Old files remain on disk. Refresh may need paid
  requests under normal consent. Whole-PDF transmission remains
  an exposure. No live calls, recovery of obscured content,
  private PDF or saved run changes, other role edits, Windows
  or Python 3.14 check or commit. Independent testing should
  repeat the hidden and exposed path placements, covered shapes
  and same-file refresh. Preserve frame 1. Wait for DEV-037 only.
  Suggested commit
  `fix(extraction): check vector ink before suppressing visible hints`.

#### Fifteenth group 1 check and correction

- **Finding.** The user requested another major-only review and fixes.
  Reopened DEV-007,
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01 in batch 1. Invisible lettering could disclose a choice
  through a missing label or field. Opaque lettering could leave a
  concealed graphic in the hints. No further major issue found in
  DEV-019,
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  or I-03 in batch 4. The approved plan, names, contracts, recovery
  frame and formal dispositions stand.
- **Inputs.** The preceding changes were staged at entry. Before
  running the controls, confirmed clean `tz6/evals` at
  `38eff847a65fbbd2f71a6ba3598825da2767ef59`, source
  `70627c927bd73d01871c1ac6203e8ddeddf215e7`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. The source diff
  matched the [fourteenth check](#fourteenth-group-1-check-and-correction).
  Reconciled active work, handoff, recovery frame, scope, design,
  decisions, context, AB, AE, formal review, verification and both
  complete issue reports. Input hashes match DEV-007. Ran from
  the repository root on macOS with Python 3.13.9 and PyMuPDF 2.1.
  Used `.venv/bin/python -B -c`, `.venv/bin/python -B -` and
  `PYTHONPATH=src .venv/bin/python -B -` with synthetic pages and
  approved fixtures. Used disposable folders, dummy credentials,
  loopback stand-ins and a socket guard for provider comparisons.
- **Before.** Extended the two printed choices from the fourteenth
  check. Moved an 80-point Helvetica O between them. A 22 by 15
  point clip fell in the opening of the letter. Also used outlines,
  gaps between letters and text as a clip for fills or strokes.
  With recovery off, all 45 pairs across three providers matched
  on facts except measurement time and pixels at 72, 144, 200 and
  300 dpi. Text, hint hashes and saved hints differed. Both page
  agents and both retries received only the untouched choice.
  Also reproduced a missing state on a visible checkbox and a
  missing value in a form. In the reverse case, a picture or fill
  under a solid letter still affected requests and review.
- **Cause and correction.** In `utils/visibility.py` overlap checks
  used the outer bounds of clipped lettering. The graphics check
  counted text operations for drawing order but ignored their ink.
  Reuse glyph coverage on bounded blank masks for letter fills,
  outlines and text clips. Keep fully clipped letters out of line
  layout. Check the same coverage before withholding a control or
  separating a blocked field run. Preserve the existing guard for
  incomplete field values. Check opaque lettering above earlier
  graphics. The first version lost 16 visible graphics when a word
  crossed the center of an exposed strip. Check the four edge
  midpoints as well for solid rectangles. Keep the conservative
  test for irregular shapes. Changed the shared visibility proof
  from `d5315d122a2d0917` to `73f831f624111dda` (SHA-256 prefixes).
  No version or schema change.
- **Direct checks.** Used four rotations with styles on and off,
  different positions, rectangular, split, triangular and nested
  clips, filled, stroked and paired letters. In separate label
  and checkbox or radio series, 256 invisible pairs each matched
  the unmarked controls on pixels, facts except time and text.
  Both states survived. All 256 exposed pairs per series changed
  the label evidence or withheld the ambiguous state. Replaced
  the O with an X to check actual overlap. In text fields, combo
  boxes and lists, 96 invisible and 48 exposed pairs passed. Put
  a solid letter over pictures and fills in page or field content,
  including groups, text clips, hollow letters, partial coverage
  and separate graphics. All 176 covered pairs matched. All 160
  exposed pairs retained visible graphics.
- **Requests.** Across three stand-ins, 32 clean, 48 corrected and
  48 exhausted pairs matched on facts, text, hashes, hints, issues,
  estimates, usage and every page request after normalizing generated
  message and response IDs. Both labels reached each page agent.
  All 48 visible pairs remained distinct. One request without
  verification, two on clean verification and four on retry. Each
  used 3,000 simulated input and 600 output tokens, zero cached.
  Repeats sent nothing.
- **Comparisons with HEAD.** Used `git archive HEAD src/pydelity`
  in a temporary directory. The first field comparison mixed the
  cost logs for the two revisions. Repeated it with separate folders
  and the same request and cost checks. At HEAD, 33 of 36 field
  pairs differed in the four request bodies. Three list comparisons
  already agreed. All 36 matched after correction. Of 48 graphic
  pairs at HEAD, 24 differed on saved issues without verification
  and 24 differed on both verifier requests. All 48 matched after
  correction.
- **Reuse and failures.** Seeded 15 affected extractions and complete
  and suspended scans from the prior source. All 17 withheld stale
  results. Estimates preserved files. Estimates and measurements
  sent nothing. Refresh used six mock model calls per extraction
  and nine per scan. Repeats sent nothing. Mixed published and
  suspended pages and neutral metadata passed. Z, AA, AF, T, W, R,
  S and U matched before and after. In 128 injected text measurement
  failures and 96 one-pixel mask limits no affected label or control
  state was confirmed. Normal reads restored the hints.
- **Regression.** Original AB and 160 ambiguous and 16 visible
  request pairs matched the previous results. Repeated the prior
  544 controls, 40 layer cases, 24 field checks, 76 fragment or
  complete values and 504 neighboring comparisons, including six
  rotated pixel differences with matching measurements. Repeated
  field fragments, OCR, repeated lines, clipping, vector and image
  mask failures and the fourteenth check's label, control and graphic
  pairs. The earlier 512 hidden and 544 exposed graphic pairs passed
  after the edge check, including all 16 strip cases. Covered circles
  and triangles remained hidden. First-page measurements, text,
  styles, pictures and fills matched HEAD for the scan, Arabic
  publication, Japanese gazette and both W-9s. The blank and filled
  W-9s each retained all 23 fields.
- **Diagnostics.** AE retained correction evidence with 14 safe
  logs and extras across eight decisions. All four native display
  settings passed. Repeated 36 CLI cases and 12 repeats. Used
  separate processes for 24 text and 18 vector callback failures.
  Checked measurement, estimate, normal and verbose CLI declines,
  correction and reuse. All 84 declines sent nothing. No injected
  markers or tracebacks reached process output. Reuse sent nothing.
- **Repository checks.** Repeated the focused and wider pytest
  commands recorded in the
  [twelfth check](#twelfth-group-1-check-and-correction). Kept the
  paid, replay and four recovery exclusions. Focused exited 1 with
  87 passed, two failed and five warnings in 25.19 seconds and
  again in 27.03 seconds after the graphic adjustment. Both cases
  at `test_probe.py:598` expect false for empty radio appearances.
  The approved rule requires unknown. The wider baseline exited 1
  with 656 passed, 39 failed and 42 warnings in 128.37 seconds.
  The final run exited 1 with 656 passed, 39 failed and 42 warnings
  in 132.38 seconds. Sorted failure IDs matched the entry run and
  the fourteenth check, including both focused failures. All 39
  remain unresolved for full revalidation.
  Repeated DEV-033's spending selection with
  `--tb=line --show-capture=no`. All 26 passed with 26 warnings
  in 9.78 seconds. Repeated DEV-007's engineering commands and
  checked formatting on `src/pydelity/utils/visibility.py`. Ruff,
  ty, 17 checkout import identities, 100% docstring coverage,
  workflow, Markdown, assignment and diff checks passed. SHA-256
  of `git diff HEAD -- src/pydelity` is
  `e88ab604a8afea0aa77d241df7af8925e945c9b1f85906ff5f8dd57cb2838175`.
- **Limits and resumption.** Restored DEV-007 to DONE. Sampling
  stays bounded. Oversized or uncertain marks can cost hints.
  Graphic samples do not establish every possible shape's exposure.
  Old files remain on disk. Refresh may need paid requests under
  normal consent. Whole-PDF transmission remains an exposure. No
  live calls, obscured content recovery, private PDF or saved run
  changes, other role edits, Windows or Python 3.14 check or commit.
  Independent testing should repeat the clipped lettering, blocked
  graphics, visible strips and same-file refresh cases. Preserve
  frame 1. Wait for DEV-037 only. Suggested commit
  `fix(extraction): check text coverage before filtering page hints`.

#### Sixteenth group 1 check and correction

- **Finding.** The user requested a further major-only review and
  fixes. Reopened DEV-007,
  [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
  and I-01 in batch 1 for one disclosure. Empty space in a graphic's
  bounds could make a fully concealed mark appear exposed. No
  further major issue found in DEV-019,
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  or I-03 in batch 4. The approved plan, names, scope, design,
  recovery assignment and formal dispositions stand.
- **Inputs.** Started clean on `tz6/evals` at
  `4ecc1a4c9dfdac9d14794a19755a1ae96c561392`, source
  `3cd2eb66c8c509194aa42cacfbb24985501952b4`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. The source diff
  matched the [fifteenth check](#fifteenth-group-1-check-and-correction).
  Reconciled active work, handoff, frame 1, project context, scope,
  design, decisions, formal review, AB, AE, verification and both
  complete issue reports. Input hashes match DEV-007. From the
  repository root on macOS with Python 3.13.9 and PyMuPDF 2.1 used
  `.venv/bin/python -B -c`, `.venv/bin/python -B -` and
  `PYTHONPATH=src .venv/bin/python -B -`. Used synthetic pages,
  approved fixtures and temporary output. Provider checks used
  dummy credentials, loopback stand-ins and a socket guard.
- **Before.** Extended the earlier table and container comparisons.
  Drew two red squares as one fill and covered each with a separate
  opaque rectangle. The middle of the bounding box remained clear
  but contained no paint. Also tested a triangle, diamond, rotated
  picture and two translucent variants. Compared against pages
  without the mark on three providers with recovery off. All 36
  pairs matched on facts except time and on pixels at 72, 144,
  200 and 300 dpi. Both extractor attempts matched. In 18 pairs
  both verifier requests differed on `fills_differ` or
  `images_dropped`. With verification disabled the other 18 saved
  different issues. A tilted picture clipped to an empty corner
  could also remove a printed choice or a visible control state.
- **Cause and correction.** The filter checked whether points on
  the bounding box escaped later covers. It did not require the
  graphic to paint those points. In `utils/visibility.py` retain
  the graphic's geometry independently of whether it can hide
  other marks. For shaped fills, stencils and tilted images, use
  a bounded blank mask and remove coverage from each later mark
  with its active clips and opacity limits. Require remaining ink
  at the existing coverage threshold. Use the transformed image
  outline for overlap with labels and controls as well. Keep the
  direct rectangle checks for ordinary placements. Changed the
  shared visibility proof from `73f831f624111dda` to
  `a02c83307b7b2508` (SHA-256 prefixes). No version or schema change.
- **Direct checks.** Across four rotations, both style settings
  and separate neighboring graphics, all 88 covered pairs matched.
  All 88 partially exposed and 88 uncovered pairs kept the graphic.
  The set includes separated parts, an open frame, a diagonal,
  clipped polygons, image stencils and tilted images. In each of
  the label and checkbox or radio series, 128 invisible pairs
  matched and 128 visible pairs changed evidence or withheld an
  ambiguous state. Included mirrored and skewed placements, split,
  nested and triangular clips. Checked 36 forced mask or cover
  failures and 12 reduced budgets. Affected hints stayed withheld
  and normal reads restored the measurements.
- **Requests and reuse.** On the three stand-ins, 33 pairs without
  verification, 33 corrected and 33 exhausted matched on facts,
  text, hint hashes, hints, issues, estimates, usage and all page
  request bodies after normalizing generated message and response
  IDs. For tilted pictures near choices, 64 invisible pairs matched
  and 24 visible pairs stayed distinct. One request without
  verification, two on clean verification and four on retry.
  Each simulated 3,000 input and 600 output tokens, zero cached.
  Repeats sent nothing. Seeded eight affected extractions and two
  complete or suspended scans with `git archive HEAD src/pydelity`.
  All ten loads withheld stale results. Estimates retained files.
  Estimates and measurement sent no requests. Refresh used six mock
  model calls per extraction and nine per scan. Repeats, mixed
  published and suspended pages and neutral metadata passed.
- **Regression and diagnostics.** Z, AA, AF, T, W, R, S and U
  matched before and after. Repeated original AB and 160 ambiguous
  and 16 visible request pairs, 544 control cases, 40 layer checks,
  24 field checks, 76 complete or fragment values and 504 adjacent
  comparisons. The six known rotated pixel differences still had
  matching measurements. Repeated 512 hidden and 544 exposed graphic
  pairs from the eleventh check, 104 hidden and 80 exposed pairs
  and eight covered shapes from the fourteenth, 176 hidden and
  160 exposed pairs from the fifteenth, and 80 earlier forced
  graphic failures and 32 mask limits. All passed. First-page
  measurements, ordinary and styled text, pictures and fills matched
  HEAD for the scan, Arabic publication, Japanese gazette and both
  W-9s. The blank and in-memory filled W-9s retained all 23 fields.
  AE kept correction evidence while 14 logs and extras across
  eight decisions stayed safe. All four native display settings
  passed. Repeated 36 CLI cases and 12 repeats.
- **Repository checks.** Repeated the focused and wider commands
  from the [twelfth check](#twelfth-group-1-check-and-correction).
  Kept paid, replay and four recovery exclusions. Focused exited 1
  with 87 passed, two failed and five warnings in 42.77 seconds.
  Both cases at `test_probe.py:598` expect false for empty radio
  appearances. The approved rule requires unknown. The wider
  baseline exited 1 with 656 passed, 39 failed and 42 warnings in
  125.17 seconds. The final run exited 1 with 656 passed, 39 failed
  and 42 warnings in 160.81 seconds. The sorted failure IDs matched
  the entry run and fifteenth check, including both focused failures.
  All 39 remain unresolved for full revalidation.
  Repeated DEV-033's spending selection with
  `--tb=line --show-capture=no`. With concurrent checks it exited
  1 with 25 passed, one failed and 27 warnings in 18.17 seconds.
  The page-break concurrency test reported an unresolved mock
  attempt on resume. The same selection in isolation exited 0
  with 26 passed and 26 warnings in 7.36 seconds. This case also
  passed in both wider runs. The cause of the intermittent warning
  remains unconfirmed.
  Repeated DEV-007's engineering checks and verified formatting on
  `src/pydelity/utils/visibility.py`. Ruff, ty, all 17 checkout
  import identities, 100% docstring coverage, workflow, Markdown,
  assignment and diff checks passed. SHA-256 of
  `git diff HEAD -- src/pydelity` is
  `6db4245b3cee03c2bc4f0087d7fedb64043d0e6016fb00af14a3fb1596c70c31`.
- **Limits and resumption.** Restored DEV-007 to DONE. Mask size and
  resolution stay bounded. Uncertain or oversized geometry can cost
  advisory hints. Earlier files remain on disk. Refresh may need
  paid calls under normal consent. Whole-PDF transmission remains
  an exposure. No live calls, obscured content recovery, private PDF
  or saved run changes, other role edits, Windows or Python 3.14
  check or commit. Independent testing should repeat the separated
  covers, transformed images, partial exposure and same-file refresh
  cases. Keep frame 1. Wait for DEV-037 only. Suggested commit
  `fix(extraction): require exposed ink before retaining graphic hints`.

---

### DEV-019 — Limit diagnostics to safe facts

`Status`: `DONE` `Depends On`: `DEV-007` `Acceptance`:
`AC-004, AC-005, AC-029`

Batch 4 · I-03

**Goal**

Separate permitted correction evidence from every user-visible diagnostic,
including both retry decisions.

**Affected Area**

`utils/check_retries.py`, `projecting/validators.py`, provider errors,
`pipeline/runner.py`, `cli.py` and log callers.

**Expected Outcome**

Normal and debug logs, stderr and run errors give only check names, safe
locations, counts and outcomes. Strip values, refs that carry data, request and
failure bodies and raw exceptions. Keep necessary correction detail in the
permitted request and review record. Preserve the disclosure even on reuse.

**Self-Check**

Run `utils/test_check_retries.py`. Repeat AE with distinct synthetic sentinels
in text, refs and exceptions. Assert absence from captured diagnostics on retry,
success, refusal, provider failure and exhaustion. Confirm correction evidence
reaches only the intended stand-in.

**Developer results for the approved revision**

- Implemented [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  and I-03 in batch 4. The Reviewer retains formal disposition. DEV-007 and
  DEV-019 now cover two of 32 findings and two of 77 primary entries. Four of
  62 steps are done including the two carried forward. Keep the recovery frame
  open and wait for explicit continuation to DEV-002.
- Assessed at the repository root on macOS, Python 3.13.9, HEAD
  `5494444c9e930d72c8d7af5608c9a8f1fe5de33d`. Its source changes since
  `9121b0a` matched the DEV-007 digest above. The SHA-256 of
  `git diff HEAD -- src/pydelity` for this step is
  `7635c75d7d7051df8158bc1e89f4e377acb510b04c0ab7fa3eacacc628c025e5`.
  Scope, design, decisions, context, implementation review, verification
  and both issue reports retained the DEV-007 hashes. Reconciled AC-004,
  AC-005 and AC-029 with the permission and saved results contract, the
  formal AE reproduction and both I-03 accounts. No material revision.
- Used `PYTHONPATH=src .venv/bin/python -B -` and `-c` for in-memory probes
  from the root. Used the review A isolation setup, disposable working
  directories, dummy credentials, loopback stand-ins and a socket guard.
  Used blank synthetic pages, the grades fixture and
  `irs_form_1040a_1965_scan.pdf`. No live calls, provider charges or recovery.
  Checked the on notice only with a stubbed policy and no PDF.
- **Baseline**. Repeated AE with a mismatched verbatim quote. The validator
  supplied the proposed and source strings for correction. The retry rule
  copied the message to debug on send-back and exhaustion. Its free labels
  also leaked on repeated non-strict failure and acceptance. Review logging
  exposed both values and the item and unit references. Run errors copied
  raw exception text. In the CLI, changed the second grades window's
  subject quote and added a bad citation. Verbose success, refusal, output
  limit and exhaustion printed source, quote, ref and instruction markers.
  Ordinary exhaustion and reuse exposed the first three. All three
  transports copied both upload and request bodies to errors.
- **After correction**. Captured Loguru messages and extras. Accepted,
  sent back, model kept, exhausted and repeated strict cases contained no
  markers. An unrecognized check, free labels, chain, window and ledger
  target contributed no private strings. Checked the original error and
  failure objects separately. The retry still contained the correction.
  Replayed the CLI matrix in both modes with the Anthropic stand-in. Also
  ran verbose retry success, exhaustion and refusal with Google and OpenAI
  Astra projection. Only the projector for the failing window received the
  rejected quote in a follow-up, once for success or refusal and twice for
  exhaustion. Source and citation were present there. The successful review
  had none of the three markers. The exhausted review kept all three.
  Eight repeats reused results with zero requests. The notice remained
  visible. The CLI still identified the window, check, attempt and outcome.
- Checked stdout, stderr, warning details, step errors and run errors. Six
  upload HTTP 500 to inline HTTP 400 cases across three transports showed
  safe status and no provider text. HTTP 529 with one retry made two attempts
  in each mode. Injected refusal, unusable answer and output limit with
  distinct request, body and message markers into eight agent paths. All 24
  kept the expected outcome and suppressed markers in formatted tracebacks
  and run errors. Unexpected preparation errors exited 1 without a traceback.
- Checked new and reused synthetic facts with a printed label, repeated
  source, ref and probe failure. Six invalid setting and schema cases, a
  damaged model with arbitrary keys, two report failures, eight CLI exits
  including interruption and both review summaries with 15 issues emitted
  no markers. No requests. A first preparation probe hit the preceding
  stand-in's fault. Replaced it with a clean stand-in before injecting the
  preparation exception and verified the intended failure.
- **Resume controls**. After independent failures, requested only missing
  pages 1 and 2 by index, break 1 or the second chain for their respective
  stages. A lost upload was replaced once after 404. The schema failure
  left the document unchanged. Resume asked the proposer then projector.
  Corrected an initial probe assertion that counted only the proposer,
  since the fixture helper excludes projection. Survey verifier rejection
  preserved the prior survey bytes and the ledger included both successful
  survey responses. The scan paused five times, completed and then reused
  all outputs. Each log and HTML report showed the recovery-off notice.
  The last repeat made zero requests and retained three review issues.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' tests/pydelity/utils/test_check_retries.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

- **Repository checks**. The named retry tests passed, three tests and
  five warnings. The first wider run gave 670 passes and 25 failures.
  Restored safe missing-field locations, standard HTTP status phrases
  and the survey retry limit. The final installed run exited 1 with 676
  passes, 19 failures and 34 warnings in 114.93 seconds. Used the DEV-007
  recovery exclusions. Replaced `--tb=no` with `--tb=line` on the 17
  affected node IDs in isolation and retained only assertion locations.
  Their older expectations conflict with the approved privacy boundary.
- **Tester follow-up**. Relative to `tests/pydelity/`, eight expect review
  text, refs, schema keys or the entire facts summary at
  `test_cli.py:221,266,484,1106`, `test_api.py:639`,
  `surveying/test_survey.py:702` and `verifying/test_verification.py:511,608`.
  Nine expect provider text or the SDK cause at `test_cli.py:566,1198`,
  `providers/test_ledger_model.py:117`, `providers/test_uploads.py:175`,
  `extracting/test_extraction.py:728`, `verifying/test_verification.py:681`,
  `assembling/test_reruns.py:225`, `proposing/test_domain_schema.py:556`
  and `surveying/test_survey.py:268`. The other two failures are the
  DEV-007 radio cases. Leave reconciliation to Tester at full verification.
  The independent checks above satisfied this step's self-check. No formal
  verification pass claimed. No tests or other roles' evidence changed.
- `.venv/bin/python -B -c` with `find_spec` and `Path.samefile` confirmed
  all 24 installed modules resolve to the edited sources.
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on those files and
  `.venv/bin/ty check src --output-format concise` passed.
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed at 100% with a disposable badge. `git diff --check`,
  `node .standards/bin/check.mjs` and Markdown lint passed.

**Implementation Notes**

- Under `src/pydelity/`, `utils/check_retries.py` logs check counts and
  generated locations separately from the ruling. Kept `projecting/validators.py`,
  failure grouping, requests, review content and retry decisions intact.
  `projecting/agents.py`, `assembling/agents.py` and `assembling/assembly.py`
  limit location labels. `surveying/facts.py` and `surveying/survey.py`
  derive counts directly. `api.py` and `pipeline/runner.py` omit settings,
  prompts and review bodies. The latter points to the selected `run.json`.
- `errors.py` separates diagnostics from exceptions. `cli.py` uses those
  diagnostics and handles unexpected failures. `providers/ledger_model.py`
  and `providers/uploads.py` use HTTP outcomes, retain missing-file
  detection and omit file IDs. `llm.py` in `surveying/`, `extracting/`,
  `verifying/` and `assembling/` preserves refusal, token limit and invalid
  answer outcomes. Suppressed exception chains that carried response bodies.
- `config/loading.py`, `proposing/domain_schema.py`, `assembling/chains.py`,
  `utils/files.py`, `utils/pdf.py`, `pipeline/current.py`, `costs/budget.py`
  and `costs/ledger.py` distinguish safe failures from arbitrary exception
  text. No change to the permission check, cost decisions, stored format,
  reuse keys or public signatures. No new file or dependency.
- The Python provider exception still carries `provider_message` for
  in-process handling. Keep it private. Review files, request evidence,
  older logs and saved runs can still contain sensitive information. There
  is no retroactive cleanup. Applications matching previous error wording
  or chained SDK exceptions can observe a change. New diagnostic producers
  must select safe facts explicitly. Whole-PDF exposure is unchanged.
  Suggested commit `fix: keep correction evidence out of diagnostics`.

#### Second group 1 diagnostic correction

- **Finding.** The same review reopened DEV-019 for
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  and I-03, batch 4. MuPDF printed a missing resource's name directly
  to its configured output. That bypassed the application's safe
  diagnostics, including with recovery off and the mark on a disabled
  layer. Both the prior and revised control checks reproduced this.
- **Reproduction.** Same inputs and offline harness as the
  [visibility correction](#second-group-1-check-and-correction).
  With `.venv/bin/python -B -c`, checked invalid drawing operations
  and unresolved image, pattern, graphics state, font and layer
  references on synthetic forms. Used
  `PYTHONPATH=src .venv/bin/python -B -` with both states, a unique
  missing image name, disposable outputs and loopback stand-ins.
  Counted the process output because
  the native printer bypassed the CLI runner's capture. Between
  DEV-007 and this fix it printed the name 45 times over `measure`,
  `estimate`, declining the CLI estimate with and without `-v`,
  verified extraction and repeat. Corrected the harness to check
  `PdfFacts.facts` and remove the closed CLI log sink between calls.
- **Correction.** In `utils/pdf.py` suspend MuPDF's direct error
  and warning display for synchronous operations. Apply this at
  worker open, call and close in `extracting/rendering.py`, and at
  standalone open and probe in `utils/pdf.py` and `surveying/probe.py`.
  Restore both settings when the last operation finishes. An initial
  lock around a whole call blocked an independent worker. The final
  lock protects only changes to the settings and the active count.
  Existing errors, structured diagnostics and correction paths stand.
- **Checks.** Repeating the exact commands gave zero copies and
  identical other output. With native warnings and errors enabled,
  tested six forms covering three reference types and both states.
  No marker reached the output. Twelve CLI declines exited 3 with no
  new requests. The six extractions used 24 mock requests and repeated
  for free. Checked all four original display settings on nested and
  overlapping calls, successful and failed opens, a raised worker
  exception, cancellation during work and standalone probes. Settings
  stayed off through the last call and returned to their initial
  values. Both workers progressed and kept their caller's context.
- **Regression.** AE still gave two correction failures and 56 safe
  log entries across 24 decisions. The same 36 CLI checks preserved
  safe diagnostics, review details and recovery disclosure. Reran all
  512 direct pairs, 48 provider pairs, eight old runs, mixed evidence,
  the neutral metadata checks and Z, AA, AF, T, W, R, S and U. All
  observations matched the DEV-007 results above.
- **Repository checks.** Repeated the previous focused pytest command
  with `tests/pydelity/utils/test_pdf.py` and
  `tests/pydelity/extracting/test_rendering.py`. Exit 1, 87 passed,
  two failed, five warnings in 23.74 seconds. Both radio expectations
  at `test_probe.py:598` still require false from an empty appearance.
  The approved rule requires unknown. DEV-019's wider offline command
  with the same exclusions exited 1 with 656 passed, 39 failed,
  42 warnings in 126.21 seconds.
  Sorted failure IDs matched the previous group 1 check. All 39 remain
  unresolved for full revalidation. Repeated the engineering checks on
  `src`, formatting on all four changed modules and 17 checkout import
  identities. Ruff, ty, 100% docstring coverage, workflow, Markdown,
  assignment and diff checks passed. SHA-256 of
  `git diff HEAD -- src/pydelity` is
  `867beccc4ae0a32e3297c5ca2a4c0d4894703d722025506f1dbc102045ad366f`.
- **Limits and resumption.** DEV-019 restored to DONE. The settings
  are process-wide. Unrelated MuPDF output during an operation can
  also be suppressed. Its internal warning buffer and earlier logs
  are not sanitized. Independent testing should check process output
  as well as captured application diagnostics. Same platform and
  exclusions as above. No Windows or Python 3.14 check, paid calls,
  recovery, private PDF, existing run or other role's artifact changes.
  Keep the approved plan and recovery frame. Pause for DEV-037 only.
  No commit made. Suggested commit
  `fix(pdf): keep resource names out of native diagnostics`.

#### Tenth group 1 diagnostic correction

- **Finding.** The same major-only review reopened DEV-019,
  [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
  and I-03 in batch 4. When measuring the printed page failed,
  raw exception text could reach process output with recovery off.
  The normal MuPDF display settings did not prevent it.
- **Before.** Same inputs, checkout and offline harness as the
  [visibility correction](#tenth-group-1-check-and-correction).
  From the repository root used `.venv/bin/python -B -c`, then
  `.venv/bin/python -B -` with isolated subprocesses for HEAD and
  the working tree. On four synthetic forms raised distinct exceptions
  in `ll_fz_bound_text`, `ll_fz_bound_path`, `ll_fz_path_is_rect`
  and `fz_bound_glyph` during `probe_pdf`. Counted markers in the
  whole process output. Python redirection alone detected zero. HEAD
  printed 11 copies. After the clip correction alone, eight remained.
- **Cause and correction.** PyMuPDF's bounding box helpers print
  tracebacks on failure. The native bridge can also print exceptions
  escaping Python callbacks. In `utils/visibility.py` collect the same
  native bounds directly, keep paint order and contain failures in
  the drawing and resource callbacks. Reject incomplete measurements
  and preserve independent evidence. The normal error display
  settings, correction requests and retained review details stand.
- **Failure checks.** The four direct probes produced zero copies.
  In a separate child process with `PYTHONPATH=src`, repeated all
  four failures on all three stand-ins. Checked local measurement,
  estimate, normal and verbose CLI declines, verified extraction
  with correction and immediate repeat. All 24 declines exited 3.
  Measurement, estimates, declines and repeats sent no requests.
  Each extraction still used four page requests. No injected markers
  or tracebacks in process output. No markers in warnings, captured
  CLI output or page requests. Display settings survived. The next
  successful probe restored each control. The 96 clip failure and
  size checks, 64 graphic and 16 layer failures withheld the affected
  hints and recovered on the next successful read.
- **Regression.** Repeated the direct checks and request comparisons
  above after the callback change. The recorded comparisons matched
  for all 190 new pairs, original AB and 176 earlier pairs. The
  same 11 old results, mixed and neutral data, fixture checks,
  earlier visibility cases and eight interruption controls passed.
  AE retained correction evidence with 14 safe log entries and their
  extras across eight decisions. All four native display settings
  passed. The 36 normal and verbose CLI cases on the grades fixture
  matched the prior results. No injected markers in diagnostics,
  warnings, run or step errors. Twelve repeats retained disclosure
  and sent nothing.
- **Repository checks.** Repeated the focused and wider offline
  pytest commands from the
  [second diagnostic correction](#second-group-1-diagnostic-correction).
  Kept the paid, replay and four recovery exclusions. Both exited 1.
  Focused had 87 passed, the same two failures and five warnings in
  24.01 seconds. The wider selection ran alone. It had 656 passed, 39
  failed and 42 warnings in 125.08 seconds. Sorted failure IDs
  matched entry exactly, including the focused failures. All 39
  remain unresolved for full revalidation.
  Repeated DEV-033's spending selection with
  `--tb=line --show-capture=no`. All 26 passed with 26 warnings
  in 7.95 seconds. Ran DEV-007's engineering checks on `src` and
  checked formatting on `src/pydelity/utils/visibility.py`.
  Ruff, ty, 17 checkout import identities, 100% docstring coverage,
  workflow, Markdown, assignment and diff checks passed. SHA-256
  of `git diff HEAD -- src/pydelity` with both corrections is
  `1923d022aba042ef791769c1a2c17bbfae921bf635f3d0261a2f9db4c6e73fed`.
- **Limits and resumption.** Restored DEV-019 to DONE. A failed
  callback can cost the affected page its advisory hints. This does
  not sanitize earlier logs or the original PDF. Same platform and
  exclusions as DEV-007 above. No live requests, obscured content
  recovery, private PDF or saved run changes, other role edits or
  commit. Independent testing should repeat the failures and check
  process output. Formal disposition remains with Reviewer.
  Preserve frame 1 and pause for DEV-037 only. Suggested commit
  `fix(pdf): contain visibility errors inside drawing callbacks`.

---

### DEV-002 — Bind the call and permission to one immutable PDF

`Status`: `DONE` `Depends On`: `DEV-019` `Acceptance`:
`AC-003, AC-004, AC-005, AC-007, AC-009, AC-023, AC-027, AC-028, AC-031, AC-033, AC-034`

Batch 3 · I-65, I-64

**Goal**

Read one verified buffer for the full or standalone call before changing output.
Bind permissions, PDF facts and rendering to that buffer.

**Affected Area**

`utils/pdf.py`, `PdfInfo`, `PdfWorker`, `api.py`, `cli.py`, `config/`,
`surveying/`, page preparation and `pipeline/`.

**Expected Outcome**

Size, count, digest, neutral facts and page views describe the same bytes. Use
independent worker handles on the snapshot and release on all exits. Verify any
reacquired buffer before use. Reject a mismatched grant before schema selection.
Require snapshot proof for existing affected facts and pages. Keep mode
isolation, notice and selection on every entry point.

**Self-Check**

Run `utils/test_pdf.py`, `surveying/test_survey.py`. AD with different counts
and same-count swaps between reads, including restoration. Inspect identity,
fact markers, range limits, selected and remaining page counts and stable reuse.
Exercise bad grants, direct denial, exceptions and cleanup. Stub all authorized
paths.

**Developer results for the approved revision**

- Implemented the identity, permission, measurement and page preparation
  portion of [F-013](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-013)
  in batch 3. I-65 and I-64 are covered at those boundaries. Keep the
  finding open for DEV-020, including I-02, I-04 and I-77. The Reviewer
  retains formal disposition. Two of 32 findings have all their assigned
  corrections, one is partial and 29 have yet to start. Four of 77 primary
  catalogue entries are covered, with 73 remaining. Five of 62 steps are
  done, including the two carried forward. Keep the recovery frame open
  and wait for explicit continuation to DEV-020.
- Assessed from the repository root on macOS with Python 3.13.9. Started
  clean at `834ac0dc7e040c07334178bbd6d179a7b83293b6`. Source changes
  since `5494444` matched the DEV-019 digest. SHA-256 of the final
  `git diff HEAD -- src/pydelity` is
  `f65d87cbd52668419153ec4e4f2cc97d4e0cd0701f4f1318b474db8648387368`.
  The scope, design, decisions, context, review, verification and both
  supplementary reports retain the DEV-007 hashes. Checked the acceptance
  criteria above against the permission, reuse and publication contracts,
  the original AD reproduction, both reports and the validation of both
  swap cases. No material revision or new public name.
- Ran `PYTHONPATH=src .venv/bin/python -B -` from the root with the review A
  setup, synthetic blank and visible-form PDFs and the approved
  `irs_form_1040a_1965_scan.pdf`. Used isolated temporary folders, dummy
  credentials, a loopback guard and local stand-ins. Compared hashes,
  counts and marker presence. Stubbed supplementary views as absent or
  failed the probe if requested. No concealed content recovered, live
  provider requests, real charges or changes to existing runs.
- **Reproduction and cause.** AD paired a one-page count with the two-page
  replacement's digest. The original code checked size, count and hash in
  separate operations. Measurement opened the path again. Replacing a
  460-point page with a 320-point page only during measurement kept the
  original digest but saved width 320. After the change the count, length
  and hash all identified the first file and the width stayed 460. Adapted
  the count hook to receive the open document and path.
- **Page selection.** Swapped one and two pages in both directions and two
  same-count pairs after counting. Measurement, load and estimate kept the
  first input's size, digest, widths and page count. The extraction maximum
  was three or six requests. Page 2 was rejected for one page and selected
  alone for two. Estimates left the output untouched. Four swaps restored
  before upload completed with all original pages, matching documents on
  reload and zero requests on repeat. Selecting either page alone reported
  the other missing. Resume estimated one pending page and extracted only
  that page. The range and PDF utility tests also passed.
- **Form evidence.** Ran the 460- and 320-point originals clean and with
  replacements during measurement or worker opening, six cases. Matching
  visible values, bookmarks, facts, extractor and verifier body hashes,
  HTML markers and boxes agreed with each clean control. Horizontal bounds
  were 46 to 414 and 32 to 288 points respectively. Repeat measurement,
  load, zero-request estimate and unchanged run agreed.
- **Permission.** Bad digests failed before root selection, schema lookup,
  questions or requests in all ten synchronous functions and their async
  forms, the question path and CLI. Checked invalid values, opposite flags,
  JSON, YAML, mappings, Config, uppercase hashes, direct grants and vetoes.
  A veto also overrode an invalid blanket grant. Measurement and survey
  stayed neutral. Only a matching simulated call selected the child under
  `recovered/<pdf-sha256>/`. It reused the root facts and survey. The
  ordinary run left that child unchanged. Checked notices in normal logs,
  cached calls, CLI and HTML and both loads with the original PDF absent.
- **Workers and saved data.** Verified two distinct handles over the same
  bytes and rejected a mismatched path, digest and standalone reread.
  A first cancellation experiment showed the close could outlive the
  caller. After the fix, repeated cancellation during open, probe and close
  waited for cleanup. All 15 opened handles closed on their owning threads.
  Nine sessions released their snapshots with zero live weak references.
  Four concurrent measurements made one acquisition each. Unreadable and
  invalid files left prior output intact. An injected exception, missing
  measurement or wrong index could not publish facts. Seven inconsistent
  saved cases with updated file hashes failed inspection and refreshed
  correctly. These covered reordered pages, missing pages, wrong count,
  length, digest and facts fingerprint. Estimates left files unchanged.
- **Existing outputs.** Loaded committed modules in memory with
  `git show 834ac0d:src/pydelity/<module>.py` and generated complete and
  suspended scan runs in disposable folders. A local probe variable first
  shadowed the socket guard's connect function. Corrected the probe and
  reran both revisions on the same local server. Both old indexes withheld
  facts, survey, pages, breaks, run, document, schema notes, domain and
  coverage. Inspection and estimation preserved every file and USD 0.192
  of simulated spend. Each refresh estimated USD 1.3768525 across the
  pending steps, recorded eight mock responses with 24,000 input and
  4,800 output tokens, no cache use and USD 0.192 more. Unchanged repeats
  sent nothing. With only page index 0 missing current or suspended proof,
  index 1 remained visible. Only index 0 needed extraction, followed by the
  break and dependent work. A simulated child estimate skipped stale root
  evidence. Standalone measurement refreshed the facts without a request.
- **Regression controls.** Compared the committed sources in memory with
  the final tree using Z, AA, AF's partial-page case, T and W. Preserved
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12. Six public cancellations and eight preparation failures hid
  unchecked results. Estimates preserved the index. Matching and subset
  resumes made no requests. Changed language called translation and
  simplification, supplied schema called mapping and changed extraction
  instructions, neighbors or styles refreshed the affected pages.
  Resumes matched reload. AF fetched only the absent page and kept the
  first break only with unchanged settings. T hid breaks for changed
  hints. W preserved 36 sets of text variants and the schema edit,
  stopped without spending and only re-extracted the turned page.
  Final R, S and U also withheld unvalidated pages after pause, interrupt,
  cancellation and standalone survey. Unchanged rotations resumed for free.
- **Provider controls.** Ran a one-page measurement swap with page review,
  recovery off, document only and plain text off. Each stand-in saw one
  PDF page at survey, one image at extraction and two at review. The
  ordinary page image was 1,848 by 2,009 pixels. Estimated maxima were
  three, six and three requests across survey, extraction and assembly.
  Each run had three first-attempt responses, 9,000 input and 1,800 output
  tokens and zero cache reads and writes. Each hold returned to zero.
  Estimates, largest holds and ledger totals in simulated USD were
  0.571621, 2.642555 and 0.072 for Claude Opus 5.5,
  1.32745, 5.42943 and 0.144 for GPT-6.2 Astra and
  0.337389, 1.947549 and 0.054 for Gemini 4 Neon.
  Each unchanged repeat made zero requests and estimated zero pending cost.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings tests/pydelity/utils/test_pdf.py tests/pydelity/surveying/test_survey.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

- **Repository checks.** The final focused run exited 1 with 21 passes,
  two failures and five warnings in 22.18 seconds. The failures at
  `tests/pydelity/surveying/test_survey.py:268,702` are the two existing
  diagnostic expectations from DEV-019. The wider installed suite exited
  1 with 676 passes, 19 failures and 34 warnings in 116.98 seconds.
  Compared all failed node IDs with DEV-019. The same 17 diagnostic and
  two radio cases failed. No additional failure. Kept the replay and
  recovery exclusions. Leave the older assertions for Tester at full
  verification. The direct checks above satisfy this step's self-check.
  No formal verification pass claimed.
- `.venv/bin/python -B -c` with `find_spec` and `Path.samefile` confirmed all
  seven installed modules point at the edited files. Ran
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on the seven files,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`.
  All passed, including 100% docstring coverage with a disposable badge.
  The offline demo swapped the file inside `probe_pdf`. The original
  digest, 460-point width and reload comparison gave `True 460.0 True`.
  `node .standards/bin/check.mjs` and `git diff --check` passed.
  `markdownlint-cli2 --no-globs` on the plan and state flagged one extra
  blank line in the plan. Removed it and rechecked both files.

**Implementation Notes**

- Under `src/pydelity/`, `utils/pdf.py` captures immutable bytes separately
  from `PdfInfo`. `pipeline/current.py` holds them for the call and clears
  the reference on exit. `pipeline/runner.py` obtains identity through a
  worker before binding permission and opening output. All public calls
  already converge here. Kept public arguments, configuration, selection,
  notices, root accounting, consent and the neutral prerequisite policy.
  The buffer can retain one PDF's worth of memory for the call.
- `extracting/rendering.py` opens and closes each handle on its own worker
  thread. Standalone workers verify an expected digest before parsing.
  `surveying/probe.py` measures the worker's document. `surveying/facts.py`,
  `surveying/survey.py` and `pipeline/runner.py` check identity, cardinality
  and page order on the relevant measurement, reuse and inspection paths.
- `snapshot_sha256` binds the acquisition rule and PDF digest alongside
  visibility and request inputs. Current and suspended entries use existing
  fingerprint slots. No schema bump, aliases, migration, dependency or new
  file. Older outputs can disappear from selection without being deleted.
  A later rebuild can require paid calls. Inspection and estimation do not
  clean old files or recall earlier disclosures.
- **Open boundary for DEV-020.** AD still delivered the replacement to the
  upload stand-in and wrote an image ratio of 0.640 instead of 0.920 under
  the original digest. In four persistent swaps the record, measurements
  and extracted page indexes matched the first PDF. Uploads took the second
  file. A one-page original produced two report images, and the reverse
  produced one. Restoring the path left a zero estimate. Treat this step's
  proof as covering identification, measurement and page preparation only.
  Check uploads, report assets and dependent results separately in DEV-020.
  Keep the input stable until then. No Tester or Reviewer artifacts changed.
  Suggested commit `fix: bind PDF identity and page preparation to one snapshot`.

#### Second group 2 check and correction

- **Scope.** Reopened only DEV-002 for selection of shared inputs under
  AC-005 and AC-028. The user requested a major-only Developer recheck
  and correction before proceeding. Started with the
  [prior check](#group-2-check-and-correction-after-group-4), including
  its report repairs and interrupted writes. The source diff since
  `04e7c1c` matched that check. Its interruptions established when
  HTML disappeared. They left open what a retry in either mode would
  select between the file rename and the index commit.
- **Inputs.** Clean `tz6/evals` at `28dff9f429aada1d73a86a4a409206f5d5088398`,
  source tree `06a4157b09fab0a9c414fe73330a9538175fd408`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan, state and
  locked style SHA-256 prefixes `27db4292a05dca97`, `05ac8760cd59f3ec`
  and `2095f01e0370fdf5`. The scope, design, decisions, context, formal
  review, verification and both issue reports retained their DEV-007
  hashes. Used the repository root on macOS, Python 3.13.9,
  `PYTHONPATH=src .venv/bin/python -B -`, review A's loopback servers,
  dummy keys, external sockets blocked, temporary directories, the
  approved 1965 scan and synthetic pages. Disabled supplements and
  prohibited replay.
- **Impact and cause.** Interrupt `run` just after the root survey
  rename. Ordinary retries requested two pages. With recovery permission
  the same PDF and settings paid for another survey and paused early.
  Independently exited a process with `os._exit(67)` before the final
  root index save in `extract` with survey verification enabled.
  The intended hash matched the surviving file. A configured grant
  made `aextract` repeat both survey and review before the two pages.
  Direct denial reused both. Binding checked rename evidence only in
  the selected directory, except for uploads. An interrupted facts
  refresh also made a matching survey unavailable.
- **Correction.** In `src/pydelity/pipeline/current.py`, allow a matching
  authorized call to check only the ordinary measurements and survey
  for interrupted replacements. Verify file identity, bytes, visibility,
  inputs and review through the existing checks. Keep these candidates
  private. Preserve unrelated replacements and the original rename
  proof across upload cache writes. No new public name, storage format
  or permission. Ordinary calls never borrow from the authorized folder.
- **Combined failure.** The first correction still repeated both requests
  if the ordinary measurements were then lost or damaged. Confirmed with
  process exit and an identical copy in the selected folder. With both
  copies missing the estimate included an unnecessary survey even when
  execution remeasured for free. A direct shared survey read now checks
  the recorded dependency against the selected copy or fresh measurement
  when the bound root file is unavailable. A root publication still
  requires its own valid measurements. Changing the selected file at
  copy time stopped publication without spending. Restoring it required
  just the pages. Damaged ordinary measurements still fail inspection.
- **Selection controls.** All four mode transitions after rename planned
  and requested only the pages. The same held after process exit with
  an intact, missing or damaged ordinary copy, explicit denial and a
  missing upload cache. Estimates preserved files. A cut before rename
  reused a proven prior survey or requested one when none survived.
  Changed instructions, a different PDF, a changed width, overwrite,
  missing review, broken visibility or dependency proof, changed bytes,
  hard links and a byte-identical substitute prevented inappropriate
  reuse. With an ordinary page and survey both pending, the authorized
  run extracted its own pages. Ordinary resume reused its page and
  survey. A separate upload cache replacement preserved the pending
  survey proof through the next ordinary call.
- **Other boundaries.** AD swaps in both count directions and both equal
  counts preserved digest, size, count, original 460-point width, range
  limits and page selection. All 12 tracked snapshots were released.
  Both CLI modes displayed their notice in logs and HTML, shared one
  survey and repeated for free. Checked 20 grant mismatches, input
  aliases and gated load (DEV-002, DEV-021), linked proposals, edits,
  invalid schema encodings and PDF switch refusal (DEV-004, DEV-025).
  Cleanup removed only the recorded temporary file (DEV-022). Rechecked
  missing-input repairs, asset ownership, report withdrawal, cancellation
  and free regeneration (DEV-023, DEV-024). Z, AA and AF matched
  all 17 observations at entry and after each source edit. R, S, U, T,
  W and X retained the expected pages, breaks, edit, text variants and
  mode separation. Unchanged turns resumed for free, changed turns
  needed four requests.
- **Transport and accounting.** For DEV-020 swapped the input after capture,
  interrupted the reviewed survey, removed the ordinary measurements
  and resumed with verification and French translation. Checked source
  bytes, manifests, images, report links, reloads and unique receipts.
  Each provider used one original upload, 20 responses through the
  authorized run including the initial two, then 18 for the ordinary
  run. Each response had 3,000 input and 600 output tokens with zero
  cached. Repeats and manifest repair sent nothing. Simulated USD
  totals after each mode were 0.480 and 0.912 for Claude Opus 5.5,
  0.960 and 1.824 for GPT-6.3 Astra, 0.360 and 0.684 for Gemini 4 Neon.
- **Existing checks.** Ran both pytest commands above with the same
  offline exclusions. Final focused run exited 1 with 21 passed, two
  failed and five warnings in 28.79 seconds. Both existing diagnostic
  assertions at `test_survey.py:268,702` also failed at entry. Wider
  runs at entry, after the first correction and on the final tree
  exited 1 with 656 passed, 39 failed and 42 warnings in 129.28,
  128.43 and 131.12 seconds. Sorted failure IDs matched. These baseline
  failures remain open.
- **Engineering.** Ruff flagged a seventh return in the measurement
  check. Combined the guard and comparison, then repeated the controls.
  Passed `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --no-cache --check src/pydelity/pipeline/current.py`,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  at 100% with a disposable badge. Confirmed nine checkout imports with
  `.venv/bin/python -B -c`, `find_spec` and `Path.samefile`.
  `git --no-optional-locks diff HEAD -- src/pydelity | shasum -a 256`
  gave `8fff01425b40459efa5586993a0093ebc4358324b2bba80aa4559aa74f58e459`.
  Checked `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs`
  on the plan and state and `git --no-optional-locks diff --check`.
- **Limits and resumption.** No further major issue established in group 2.
  Single writer per root. Process interruption tested, power loss,
  native Windows and Python 3.14 untested. No live calls, actual charges,
  obscured content recovery, private PDFs or saved run changes. Preserved
  the Git index, user style, issue reports, tests and other roles' evidence.
  Restored DEV-002 to `DONE`. Keep the active recovery frame, all case
  mappings, controls and the pause before DEV-037. No assignment gate
  reached. Suggested commit
  `fix(pipeline): reuse verified shared surveys after interrupted saves`.

---

### DEV-020 — Use the verified bytes for every transport and image

`Status`: `DONE` `Depends On`: `DEV-002` `Acceptance`:
`AC-003, AC-005, AC-007, AC-009, AC-023, AC-028, AC-034`

Batch 3 · I-02, I-04, I-77

**Goal**

Close the remaining paths that reopen the PDF after identification.

**Affected Area**

`providers/uploads.py`, `providers/schemas.py`, survey ranges, break and chain
workers, `extracting/` crops, `report/images.py` and report manifest.

**Expected Outcome**

Upload, missing-upload retry, inline and range fallback, break and chain views,
crops and JPEGs use the same verified source or fail before use. Keep MuPDF on
`PdfWorker`. Check upload proof by provider, PDF and expiry. Withhold unproven
artifacts and dependent results, including an old report. Leave uncertain files
intact.

**Self-Check**

Run `providers/test_uploads.py`, `report/test_html.py`. AD at each transport and
render boundary. Swap in both directions and restore the path. Compare stand-in
byte hashes, page identities, image hashes and manifest on partial and complete
runs. Reject tainted caches, reuse a proven upload and keep original-only
transport.

**Developer results for the approved revision**

- Completed the remaining implementation for
  [F-013](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-013)
  in batch 3. I-02 covers upload identity, I-04 report images and I-77
  range, break and chain requests. DEV-002 covers I-64 and I-65. Reviewer
  retains formal disposition. Three of 32 findings and seven of 77 primary
  catalogue entries have their assigned corrections. There are 29 findings,
  70 primary cases and 56 of 62 steps left. Keep the recovery frame open.
  Pause before DEV-021. No change to scope, approved names or dependencies.
- Assessed from the repository root on macOS, Python 3.13.9, starting clean
  at `6882cd47bbe8e454ceeee9207a5641c47da41a78`. The source diff from
  `834ac0d` matched the DEV-002 digest. SHA-256 of
  `git diff HEAD -- src/pydelity` is
  `82fef1ce156fe695d958775479da6fb1e9bac8a27379c903db76e01b9c566e59`.
  The scope, design, decisions, context, review, verification and both
  supplementary reports match the DEV-007 hashes. Rechecked the listed
  criteria against permission, transport, reuse and publication rules,
  AD, both accounts of all three cases and the completed DEV-002 work.
- Ran `PYTHONPATH=src .venv/bin/python -B -` using the review A setup,
  `tests/fixtures/mock_providers.py`, dummy credentials, a loopback guard,
  temporary outputs, synthetic PDFs and the approved
  `irs_form_1040a_1965_scan.pdf`. Compared digests, page positions, counts
  and dimensions locally. Disabled replay and used absent-view stubs in
  permission simulations. No live calls, recovery, real charges or changes
  to private PDFs, existing runs or either issue report.
- **Reproduction and cause.** At `6882cd4` the upload and report opened
  the path again after identification. AD sent the substitute under the
  original digest. A 460 by 500 page had a report width to height ratio
  of 0.640. Four persistent swaps, one to two pages, the reverse and two
  equal-count swaps, all uploaded the replacement. The report took its
  page count from that file. Restoring the path left zero pending cost.
  DEV-002 already protected break, chain and crop workers in a bound call. The range file was still reopened for transport.
  Final AD used the original bytes, ratio 0.920 and original page counts.
  Restored inputs reused the verified work.
- **Transport.** Swapped two marked PDFs in both directions at confirmation.
  Claude Opus 5.5, GPT-6.2 Astra and Gemini 4 Neon stand-ins received
  the original bytes. Each survey and verifier reused the proven file.
  Losing it produced one replacement after 403 or 404. On 503 the inline
  bytes matched the original for both agents and after a failed replacement.
  The fallback rejection retained details locally, omitted the synthetic
  marker from display and `run.json` and made one model attempt. Three
  providers in one folder kept three distinct references and reused each.
  Wrong path, digest and changed standalone source failed before attachment.
  Ten invalid or expiring entries caused fresh uploads. A mixed cache kept
  its valid record. Eleven unchanged repeats reused the proven reference.
- **Ranges and images.** Forced context overflow separately in survey and
  verification. Compared both ordered single pages with the original after
  swaps at range cutting. Each provider repeated the same bytes after a
  missing range and sent matching inline ranges to both agents on failure.
  Adjusted the probe for URL-safe base64 and for two providers that receive
  multipart bodies before a 503. Google rejects the upload initiation.
  Only original uploads were recorded. Compared clean controls with swaps
  at break, chain, crop and report workers, including equal, shorter and
  longer replacements. Each break judgment, join and corresponding review
  saw two matching images. Partial runs wrote both matching JPEGs and only
  the selected crop. Resume extracted only the other page. PNGs, JPEGs,
  ordered manifests, dimensions, reload and unchanged repeats matched.
- **Saved work.** Loaded the previous sources in memory with
  `git show 6882cd4:src/pydelity/<module>.py`. Produced tainted, suspended
  and standalone-refresh cases. Load retained valid facts and withheld
  survey and dependents. Estimate preserved all files. Refresh sent one
  original upload and one survey request each. Matching pages and breaks
  survived revalidation. The earlier ledger remained intact. Each new
  report matched the source. Repeating made no requests.
- **Publication.** A first refresh after standalone survey or measurement
  lost the hashes needed to replace old images. Kept them suspended across
  calls. All five PDF switches now publish the right report, including
  direct, survey-first, measure-first, budget-stop and interrupted runs.
  Suspended assets were unavailable to readers. In ten image controls a
  missing JPEG or wrong JPEG digest refreshed one page. A missing manifest,
  bad proof or reordered pages refreshed both. A clean repeat rendered none.
  An unrelated JPEG survived every case. Unrecognized JPEG, manifest or
  HTML bytes and an image changed during publication stayed intact and
  prevented HTML publication. Canceled rendering and three second-page
  failures left no stale HTML. All four rebuilt without a model request.
- **Regression controls.** Compared Z, AA, AF, T and W before and after
  the changes. Retained
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12. Six public cancellations and eight preparation failures hid
  unchecked results. Unchanged and subset resumes needed no requests.
  Language, schema, instructions, neighbors, styles and survey changes
  refreshed affected work. AF fetched only the missing page and retained
  the first break only for matching settings. T withheld break judgments
  when hints changed. W preserved 36 text variants and the schema edit. Both budget
  stops made zero requests. R, S and U withheld stale rotations on pause,
  interruption, cancellation and standalone survey. Unchanged turns
  resumed for free. Twenty sync and async mismatch cases, CLI and question
  paths rejected invalid grants before output or requests. Explicit denial
  held. Simulated modes shared one original upload and kept separate
  reports. Ordinary overwrite left the simulated child unchanged.
- **Accounting.** For the initial survey and review each estimate allowed
  six requests. Observed two first-attempt responses, 6,000 input and
  1,200 output tokens, zero cache reads and writes. Estimated cost,
  largest hold and ledger total in simulated USD were 0.514075, 2.658395
  and 0.048 for Claude, 0.95679, 5.28111 and 0.096 for Astra, and
  0.270477, 1.939053 and 0.036 for Gemini. Holds returned to zero.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings tests/pydelity/providers/test_uploads.py \
  tests/pydelity/report/test_html.py tests/pydelity/test_context_window.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

- **Repository checks.** The final installed focused run exited 1 with
  38 passes, one failure and eight warnings in 35.40 seconds.
  `tests/pydelity/providers/test_uploads.py:175` still expects the raw
  rejection in the displayed error. Kept the DEV-019 protection. The
  wider run exited 1 with 676 passes, 19 failures and 34 warnings in
  117.35 seconds. Compared all failed node IDs against DEV-002. The same
  17 diagnostic and two radio expectations failed. No new failure.
  Retained live and recovery exclusions. Left tests and formal verification
  to Tester. The direct offline checks satisfy this step's self-check.
- `.venv/bin/python -B -c` with `find_spec` and `Path.samefile` confirmed
  the installed imports for all 13 changed sources.
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on the 13 files,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed with 100% docstring coverage and a disposable badge.
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs` on
  this plan and state, and `git diff --check` passed.

**Implementation Notes**

- Under `src/pydelity/`, `utils/pdf.py` and `surveying/survey.py` cut
  ranges in memory from the worker document. `surveying/llm.py` passes
  them intact to `providers/uploads.py` through retry and inline fallback.
  `providers/schemas.py` requires `Upload.snapshot_sha256`. Check source
  digest and length, provider, file ID, upload time and expiry. Reject
  unproven entries individually. Keep the one-hour minimum remaining life.
- `verifying/verification.py` and `assembling/assembly.py` supply the
  expected digest explicitly. `extracting/rendering.py` carries the call
  context onto the worker. `pipeline/runner.py` renders via that worker.
  `report/images.py` and `report/schemas.py` require the manifest's
  `snapshot_sha256` and each page's `sha256`. `pipeline/current.py`
  binds active and suspended surveys to verified transport, checks image
  dependencies before HTML publication and keeps exact prior hashes for
  safe replacement. `extracting/extraction.py` checks old crop bytes
  before removing them.
- Kept the public arguments, consent, recovery rules, prices, models,
  schema versions and dependencies. No new file. No migration. Old uploads and surveys can
  require new transfers and paid requests during an approved run.
  Estimates and loads leave the files in place. A range adds temporary
  memory use. The checks establish local byte identity. They cannot
  attest remote storage or undo earlier disclosures. General input
  collisions, interrupted-write ownership, image cleanup and broader
  report withdrawal remain with DEV-021 through DEV-024 and their
  prerequisites. No other role's artifacts changed. Suggested commit
  `fix: use verified PDF bytes for uploads, retries and report images`.

---

### DEV-021 — Protect inputs before any output operation

`Status`: `DONE` `Depends On`: `DEV-020` `Acceptance`: `AC-017, AC-028`

Batch 4 · I-37, I-40

**Goal**

Preflight the complete destination set, including replacements, root files, step
directories and temporary paths, before cleanup, writes or spend. Recheck at
replacement.

**Affected Area**

`pipeline/runner.py`, `pipeline/current.py`, `config/`, `utils/files.py`,
`utils/answers.py`, all entry points and writers.

**Expected Outcome**

Resolve PDF, schema and configuration inputs by path and existing file identity,
including links and platform aliases. Reject unsafe destinations and escapes
before mutations, including a schema at `run.json`. Protect the editable
proposal under its own selection rules. Never sweep a directory on overwrite.

**Self-Check**

Run `utils/test_files.py`, `pipeline/test_runner.py`. AC in disposable stand-in
roots. Try ordinary and overwrite runs, standalone calls and limit denial with
direct, hard-linked, symlinked and aliased inputs. Compare pre/post hashes and
zero writes or sends on collision. Exercise legitimate proposal and
separate-output controls.

**Developer results for the approved revision**

- Implemented [F-015](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-015)
  in batch 4. I-37 covers overwrite cleanup and I-40 covers direct replacement,
  including budget stops and configuration files. Reviewer retains formal
  disposition. Four of 32 findings and nine of 77 primary catalogue entries
  have their assigned corrections. Seven of 62 steps are done, including
  two carried forward. Keep the recovery frame open and pause before
  DEV-004. No material plan change or new public name.
- Worked from the repository root on macOS with Python 3.13.9, starting
  clean at `b9d5173e83bd24d0e47a0a85b48fed5e306de4de`. The source diff
  from `6882cd4` matched DEV-020. SHA-256 of
  `git diff HEAD -- src/pydelity` is
  `f662340ceabb1a6bc5faabde6c969f07c225164429c763182f3d111e37cedbc8`.
  The scope, design, decisions, context, review, verification and both
  supplementary reports matched the DEV-007 hashes. Checked AC-017 and
  AC-028, the design's input, permission, proposal and cleanup rules,
  review AC, the original reports and independent validation. Traced all
  public writers, the two confirmation paths, the ledger and file removal.
- Ran `PYTHONPATH=src .venv/bin/python -B -` with the review A setup,
  dummy keys, loopback-only stand-ins, synthetic PDFs and the approved
  `irs_form_1040a_1965_scan.pdf`. All writes used disposable folders.
  Compared hashes, file IDs, timestamps, directory entries and request
  counts. Blocked replay and stubbed supplemental views as absent for
  simulated grants. No live calls, actual recovery or provider charges.
- **Reproduction.** The original AC run replaced a supplied schema at
  `run.json` before the cap stopped it, with zero requests. The same
  happened to a JSON configuration. A normal run replaced a schema at
  `domain.json` after eight stand-in requests including upload. Overwrite
  removed a PDF and a YAML configuration from `schema/` in separate
  successful runs with nine requests each. Measurement replaced its
  own PDF at `pdf_facts.json` without a request. Configuration loading
  discarded the file location, binding checked links without checking
  input identity and overwrite deleted every direct file. All six cases
  now raise `ConfigError` without a write or request. The separate
  `config.json` and explicit `schema_proposed.json` controls still
  completed and preserved their inputs.
- **Preflight.** 170 rejected cases left the file trees unchanged and
  sent zero requests. Tested 26 destinations each by direct path, hard
  link, input symlink and output symlink. Covered root files, report,
  step directories, temporary names, pauses, overwrite and limit denial.
  Repeated 12 hard-link cases each for configuration and schema. Checked
  a resolved Config, 20 sync and async calls including estimate, the
  question path, absolute, parent and case aliases on this filesystem,
  seven linked folder escapes and nine simulated child or shared-root
  collisions. The CLI separately exited 2 before writing or sending.
- **Late changes.** Injected an alias on ordinary and over-limit approval.
  Both stopped before upload or request. At `os.fsync` introduced a
  hard-linked destination, substituted temporary file, symlink, old or
  replacement input identity and linked parent. No input was removed or
  overwritten. Checked ledger aliases before and during append opening.
  Protected a temporary input, a proposal and an answer during cleanup.
  A changed indexed answer was left intact. The checks protect writes
  still to come. They cannot undo output written before a late change.
- **Valid paths.** Ran with translation, an edited proposal and supplied
  schemas, including the exact proposal path and a parent-relative path.
  Edits and explicit schemas remained unchanged. Matching resumes made
  zero requests. Reused Config retained its private path without adding
  a setting to `run.json`. Six indexed answers across all four answer
  folders were retired and regenerated on overwrite. Sixteen unrelated
  files survived. Two separate-output controls reloaded correctly.
  A PDF, YAML and supplied schema together in `schema/` worked normally
  and resumed for free. Overwrite stopped before cleanup. Eight aliases
  of an implicit editable proposal were rejected before sending.
- **Regression controls.** Repeated Z, AA, AF, T, W, R, S and U before and
  after the change. Retained
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12. Six cancellations and eight preparation failures withheld
  unchecked results. Matching and subset resumes made zero requests.
  Changed language, instructions, styles, neighbors, schema, survey hints
  and rotations refreshed the affected results. AF fetched only the
  missing page. W preserved the schema edit and all 36 text variants
  through both stops. Twenty grant mismatches and the CLI controls
  retained denial, neutral reuse, separated modes and digest-gated load.
- **Transport and cost.** Repeated AD, both directions of the confirmation
  swap, lost upload and inline fallback on all three stand-ins. Verified
  original bytes and matching reports, ten rejected cache records, mixed
  cache reuse, eleven free upload reuses and ten report image controls.
  The initial survey and review matched DEV-020's estimates, holds and
  ledger totals for each provider. Each allowed six requests, returned
  two first-attempt responses with 6,000 input and 1,200 output tokens
  and no cache reads or writes. Holds returned to zero.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings tests/pydelity/utils/test_files.py \
  tests/pydelity/pipeline/test_runner.py tests/pydelity/config/test_loading.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

- **Repository checks.** The final focused run exited 0 with 49 passes
  and six warnings in 27.05 seconds. The wider installed suite
  exited 1 with 676 passes, 19 failures and 34 warnings in 117.56 seconds.
  Compared the failed node IDs against DEV-020. All 17 diagnostic and
  two radio expectations were unchanged. The run before keyword-only
  style edits had the same result in 117.51 seconds. Kept live and
  recovery exclusions. The direct checks satisfy the implementation
  self-check. Formal verification remains with Tester.
- `.venv/bin/python -B -c` with `find_spec` and `Path.samefile` confirmed
  all 15 installed modules use the edited sources. Ruff initially flagged
  complexity, repeated comparisons and nesting. Separated configuration
  parsing and step path selection and simplified the conditions.
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on those 15 sources,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed with 100% docstring coverage. `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on plan and state and
  `git diff --check` passed.

**Implementation Notes**

- Under `src/pydelity/`, `config/loading.py` and `config/schemas.py`
  retain the configuration path privately across resolution. All CLI,
  sync and async entry points reach `pipeline/runner.py`. The call
  captures the PDF, configuration and supplied schema paths and file
  identities before output. `pipeline/current.py` checks the shared
  files, selected results, dynamic names and temporary paths before
  opening the index. It checks original and current identities, guards
  the proposal and rejects output links and junctions. Overwrite reserves
  the four answer folders. Other inputs nearby can remain on disk.
- `pipeline/runner.py` and `costs/budget.py` recheck after user approval.
  `costs/ledger.py` also checks the open file before appending.
  `utils/files.py` checks temporary and final destinations through
  replacement. `utils/answers.py` limits cleanup to answers whose names
  and exact bytes match the selected index. Updated the overwrite
  descriptions in `assembling/assembly.py`, `translating/translation.py`,
  `projecting/projection.py` and `proposing/domain_schema.py`. Guarded
  the proposal removal there and directory or crop operations in
  `extracting/extraction.py`, `verifying/verification.py` and
  `report/images.py`.
- No new file, public setting, persisted field, dependency or price change.
  Rejected collisions require separate input or output locations. Checked
  case aliases on macOS. Windows junctions were not exercised natively.
  Rechecking cannot serialize an unrelated process across the final
  filesystem operation. Preflight scans direct output names and does
  not prove ownership of unrelated remnants. General temporary cleanup
  still uses the name pattern until DEV-022. Include the new root
  checkpoint when DEV-005 adds it. Schema provenance remains
  with DEV-004 and image cleanup and report withdrawal with DEV-023 and
  DEV-024. No other role's artifacts, private PDFs, saved runs or issue
  reports changed. Suggested commit
  `fix: protect active inputs before output writes and overwrite cleanup`.

**Correction after the Developer self-check**

The results below cover ledger links. See the
[second check](#major-issues-after-the-ledger-link-correction)
for a separate unrecognized-file collision and current status.

- The user requested repairs before continuing. Completed the reopened
  batch 4 correction within [F-015](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-015)
  (P1), I-37, I-40, AC-017 and AC-028. Reviewed the original AC cases,
  both supplementary accounts, the design's input and shared-root rules
  and the [new reproduction](#developer-self-check-before-dev-005).
  No new finding, public name or material revision. Ten of 62 steps are
  done including the two carried steps. Six of 32 findings and 12 of 77
  primary catalogue entries have their assigned implementation. Reviewer
  retains disposition. Keep frame 1 and pause before DEV-004, then address
  DEV-025 on a separate continuation. DEV-005 has not started.
- Worked from the repository root on macOS, Python 3.13.9. At HEAD
  `f5fd24d5b1bf080155849902692e68ca2cb05409`, source and tests matched
  the preceding self-check. Only this plan and `.standards/STATE.md`
  had pending review updates at entry (SHA-256 prefixes `f392ab09b7fb3dd9`
  and `718d33189831549a`). Scope, design, decisions, context, review,
  verification and both reports matched the DEV-007 hashes. Final SHA-256
  of `git diff HEAD -- src/pydelity` is
  `349a1b75163818bb8df68f11d00e2e4e67765ad64da5cd6c2c4f1ebaa78489dc`.
- **Cause and change.** A regular ledger could pass checks for active
  inputs and match the open descriptor while also naming someone else's
  file. Repair and append changed every hard link. Under `src/pydelity/`,
  `pipeline/current.py` now requires a single regular file with a usable
  identity at the shared root on preflight and load. `providers/uploads.py`
  and `providers/ledger_model.py` recheck before upload and inside each
  hold before ordinary and streaming requests. Preserved schema checks.
  `costs/ledger.py` opens an existing ledger without creation, verifies
  its previous identity and creates a missing ledger exclusively. An
  intermediate check exposed a late dangling symlink that could create an
  empty external file. Exclusive creation prevents that. Recheck path,
  descriptor and link count before any truncation and before appending
  the row with any missing separator. Retain the append lock, flush and
  sync. No format, dependency, rate, consent or public interface change.
  Existing multiply linked ledgers require an independent destination.
  No automatic removal, conversion or repair of a linked file.
- Ran `PYTHONPATH=src .venv/bin/python -B -` from the root with the
  review A setup, temporary roots, synthetic PDFs and files, the public
  `irs_form_1040a_1965_scan.pdf`, dummy credentials, external sockets
  blocked and loopback providers. Disabled replay and stubbed supplemental
  views as absent for mode checks. No live requests, real recovery, charges,
  private PDFs or saved runs. Compared local bytes, identities, timestamps,
  request counts, status, ledger entries and holds. Kept both supplementary
  reports and other roles' artifacts unchanged.
- **Before and after.** The original unrelated file, sibling and valid
  ledger each changed through a second name during three simulated
  responses. Links added inside a hold, at open or during tail validation
  also changed their peers. All six now raise `OutputError` with the peer
  intact. The three preexisting collisions issued zero requests with
  unchanged trees. Active input collisions still raise `ConfigError`.
  Independent files completed normally. The original AC cases blocked
  all six collisions before writes or requests, including overwrite,
  standalone measurement and limit denial. The separate configuration
  and in-place proposal completed intact with nine and eight loopback
  requests respectively, including upload.
- **Entry points and timing.** Forty checks across ten sync and async
  operations in both mode selections, including the neutral calls, rejected
  unsafe ledgers before writing or sending. Also checked 11 input and path
  collisions, a directory, FIFO, dangling link, both question paths and
  CLI exit 1 with a safe message. A link inserted at ordinary or over-cap
  confirmation, or just before upload, stopped all requests. Inside a hold
  it stopped both the streaming survey and non-streaming page break before
  model dispatch. The survey had already uploaded to the stand-in. Links
  just before or just after recording the first response stopped the run
  with zero or one recorded row respectively and no later send. All
  holds released. The prior upload or response cannot be undone.
- **Append and reuse.** Six new, empty, complete, missing-newline and
  damaged-tail cases including a long tail matched expected bytes. Six
  threads wrote 24 complete rows. Thirteen injected link, removal, swap,
  creation and tail-change cases refused mutation and left the other file
  untouched or absent. Ordinary and simulated child results shared a
  single root ledger with three then five entries. Both loads and both
  overwrites refused its second name. Removing the temporary test link
  restored free repeats. Twenty grant mismatch calls, question and CLI
  controls retained denial and mode separation. Explicit separate and
  in-place schemas remained unchanged with free repeats.
- **Neighbors.** All 93 observations for AD, Z, AA, AF, T, W, R, S and U
  matched before and after, including
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12. Kept backups, rebuilt a missing manifest for free and withheld
  HTML for a foreign manifest without changing its image. A linked ledger
  prevented any mutation on a PDF switch. The safe switch then withdrew
  the old report and kept the ledger and backups. Limit denial stopped without a ledger
  or request. Simulated HTTP 400 responses in survey and schema each
  stopped after one request without disclosing diagnostic markers. The
  schema retry reused the document. For all three provider stand-ins,
  schema and projection estimates, counts, reservations, actual usage
  and cost matched DEV-025. Both responses used 3,000 input and 600
  output tokens each, zero cache reads or writes. Reordering was free.
  Rejected admission left the ledger unchanged.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  tests/pydelity/utils/test_files.py tests/pydelity/pipeline/test_runner.py \
  tests/pydelity/config/test_loading.py tests/pydelity/costs/test_budget.py \
  tests/pydelity/providers/test_uploads.py tests/pydelity/providers/test_ledger_model.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

- **Repository checks.** Focused exit 1, 94 passed, four failed and 27
  warnings in 16.96 seconds. The failures cover two diagnostic expectations,
  an untracked temporary file and an unowned upload cache. Wider exit 1,
  673 passed, 22 failed and 34 warnings in 127.60 seconds. Compared the
  failed node IDs with the earlier wider run at HEAD. No additions or
  removals. Same 17 diagnostic, two radio, two temporary file and one
  upload cache expectations. The wider run before the final keyword
  argument edit matched in 118.76 seconds. Both runs kept the paid,
  replay and recovery exclusions. Direct checks for this correction passed.
  No tests changed. Independent verification remains with Tester.
- `.venv/bin/python -B -c` with `find_spec` and `Path.samefile` confirmed
  all four installed modules use the edited sources.
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache --diff` on those sources,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed with 100% docstring coverage. Checked `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on plan and state and `git diff --check`.
- **Limits.** No native Windows, power loss or independent-process
  serialization check. A final filesystem operation can still race a
  separate process. A response returned before the ledger became unsafe
  can be missing from the ledger. Durable intent, receipts and uncertain
  writes remain under [F-016](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-016),
  DEV-005 and DEV-026. Suggested commit
  `fix: reject linked ledgers before dispatch and append`.

**Correction for unrecognized ledger files**

- Completed the first of the four repairs requested before DEV-005.
  Retained batch 4, [F-015](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-015)
  (P1), I-37, I-40, AC-017 and AC-028. Rechecked the original input
  reproductions, the independent validation cases, the design's shared
  ledger and overwrite rules, the link correction and the
  [second self-check](#major-issues-after-the-ledger-link-correction).
  No new issue ID, public name, format change or material revision.
  Ten of 62 steps are done including two carried forward. Six of 32
  formal findings and 12 of 77 primary entries have their assigned
  implementation. Reviewer retains formal disposition. Keep frame 1.
  Pause before DEV-004 for the two schema selection cases, then DEV-025
  for stale results on a separate continuation. DEV-005 has not started.
- Assessed at the repository root on macOS with Python 3.13.9, HEAD
  `f5fd24d5b1bf080155849902692e68ca2cb05409`. The pending four-file
  source diff matched the link correction above. Other changes at entry
  were this plan and `.standards/STATE.md` (SHA-256 prefixes
  `9231674c7df56377` and `c5848f8bd297454f`). Context, decisions, scope,
  design, review, verification and both supplementary reports matched
  the DEV-007 hashes. Final SHA-256 of `git diff HEAD -- src/pydelity` is
  `c5c7b2ee11978702509bf23eec669645f29c3a17e408612bfb241e6873764b23`.
- **Cause.** The last invalid record was always treated as an interrupted
  response. Even a complete unrelated object in a file with one link
  passed the read check. The first append truncated it. Reproduced loss
  of all 37 bytes with a newline and 36 without, with three simulated
  responses on an ordinary run. Also lost the file on standalone survey,
  following approval and before recording the first response. A complete
  foreign row following real rows was lost too.
- **Correction.** In `src/pydelity/costs/ledger.py`, reads and appends
  now use one byte-level boundary for validated records. Reject a foreign
  first row, a complete invalid record, an invalid terminated line and
  an unrecognized tail. Use the last complete row and the writer's field
  order, types and serialization to check an unfinished final row. Partial
  JSON parsing alone accepted malformed suffixes in the first trial.
  Require an unterminated prefix consistent with a row the writer could
  produce following at least one complete row. Preserve the previous
  bytes and restore a missing newline on the next append. An ambiguous
  first fragment stays untouched and requires a separate destination.
- In `pipeline/current.py` and `pipeline/runner.py`, validate the shared
  ledger before preparing outputs, asking for approval or spending.
  Retain the initial rows for failure reporting. Check device, file ID,
  size and modification and change times under the shared lock. Check
  the opened file as well. Retain the linked-file checks in
  `providers/uploads.py` and `providers/ledger_model.py` before dispatch.
  Advance the saved version and confirmed rows only after flush and sync.
  Avoid scanning every preceding row on normal appends to a checked
  ledger. During an intermediate run, reading a substituted file again
  while recording the failure left `run.json` at `running`. Failed runs
  now use confirmed rows. No migration, permission, price or cap changes.
- **Setup.** Ran `PYTHONPATH=src .venv/bin/python -B -` from the root
  with temporary directories, the review A stand-ins, synthetic PDFs,
  the public `irs_form_1040a_1965_scan.pdf` and harmless markers. Used
  dummy credentials, loopback only, disabled replay and an absent-view
  stub for mode checks. Compared bytes, identity, modification times,
  file trees, ledger totals, holds, statuses and requests. No live model
  calls, charges, obscured content recovery, private PDFs, existing runs
  or changes to tests, supplementary reports or other roles' artifacts.
- **Admission.** Placed `{"project":"independent","units":25}` at
  `cost.jsonl` with and without a newline, alone and after valid rows.
  The original cases now raise `OutputError` before sending and preserve
  the file. A separate log allowed normal completion. All 80 calls with
  an unrelated record across ten sync and async operations, both mode
  selections and overwrite off and on left the entire tree unchanged
  with no requests. Both approval paths stopped before the callback.
  CLI exit 1 named the ledger. The 40 linked-file checks, 11 other path
  conflicts, three non-regular paths and six original AC collisions also
  stopped before writes and requests. Separate configuration and in-place
  proposal controls completed intact with nine and eight local requests
  including uploads.
- **Substitution.** Replaced an empty ledger inside ordinary and over-cap
  confirmations, at response return and at append open. All four stopped
  with a failed record and the replacement intact. Model request counts
  were zero, zero, one and one. Also stopped a read swap before output,
  a new file changed immediately after creation, an in-place edit at
  approval and a same-size edit with the original modification time
  restored. Replacing the file at the second response left one confirmed
  charge of USD 0.024 in the failed record and stopped later dispatch.
  Late links at approval, upload, streaming and non-streaming holds and
  both sides of response recording preserved peers and released holds.
- **Record boundaries.** Refused 47 malformed or unrelated inputs on
  direct read and append with unchanged files. Rejected 11 malformed
  suffixes. All 1,590 byte cuts inside four serialized rows after a valid
  row were recognized, including distinct stand-in responses, unpriced
  fields, escaped text and multibyte characters. Repeated full runs at
  cuts 1, 35 and 403. Estimates preserved the ledger and prior spend.
  Each execution retained the original row and recorded three new ones.
  Six append controls including a long cut and a missing newline matched
  expected bytes. Six threads wrote 24 complete rows. Thirteen injected
  file changes stopped without altering the other file.
- **Neighbors.** Retained the 20 mismatched permission refusals, CLI,
  veto and neutral controls. Ordinary and simulated child results shared
  one root ledger with three then five rows and free repeats. Matched
  all 93 AD, Z, AA, AF, T, W, R, S and U observations including
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12. Backups and foreign images survived. A missing report
  manifest rebuilt for free. The linked ledger blocked a PDF switch,
  then the safe switch withdrew the old report. Damaged and interrupted
  domain pairs rebuilt without requests. Two simulated HTTP 400 failures
  kept markers out of diagnostics. The schema retry reused the document.
  The three provider estimates, holds, call counts, usage and totals
  matched the previous correction. Reordering remained free and denied
  admission left the ledger unchanged.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  tests/pydelity/utils/test_files.py tests/pydelity/pipeline/test_runner.py \
  tests/pydelity/config/test_loading.py tests/pydelity/costs/test_budget.py \
  tests/pydelity/providers/test_uploads.py tests/pydelity/providers/test_ledger_model.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

- **Test results.** An intermediate run added one failure to each
  selection because the diagnostic for a missing agent had changed.
  Restored the existing damage wording and kept the separate-folder
  guidance. Final focused exit 1, 94 passed, four failed and 27 warnings
  in 23.82 seconds. The four cover two diagnostic expectations, one
  untracked temporary file and one unowned upload cache. Wider exit 1,
  673 passed, 22 failed and 34 warnings in 139.43 seconds. The runs
  before the final keyword and spacing edits matched in 19.65 seconds
  and 146.69 seconds.
  Compared failed node IDs to the preceding review and link correction.
  No additions or removals. The wider set still has 17 diagnostic, two
  radio, two untracked temporary file and one upload-cache expectations.
  Direct checks for this correction passed. Kept the paid, replay and
  recovery exclusions. Independent verification remains with Tester.
- `.venv/bin/python -B -c` with `find_spec` and `Path.samefile` matched all
  five source paths. `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ty check src --output-format concise`,
  `.venv/bin/ruff format --check --no-cache --diff` on the five files and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed with 100% docstring coverage. Checked `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on plan and state and `git diff --check`.
- **Limits.** The preflight and file checks do not serialize independent
  processes. No native Windows or power-loss test. An earlier upload or
  response cannot be undone. A response that cannot be appended safely
  can still be missing from the recorded cost. Durable intent, receipts
  and unresolved spend remain with [F-016](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-016),
  DEV-005 and DEV-026. Suggested commit
  `fix: preserve unrecognized files at the ledger destination`.

---

### DEV-004 — Protect schema selection and dependent publication

`Status`: `DONE` `Depends On`: `DEV-021` `Acceptance`:
`AC-005, AC-017, AC-021, AC-028, AC-030, AC-031`

Batch 4 · I-76

**Goal**

Resolve supplied, edited and generated sources before planning. Tie implicit
selection to trusted PDF and permission evidence.

**Affected Area**

`proposing/domain_schema.py`, `pipeline/current.py`, `pipeline/runner.py`,
`projecting/projection.py` and report readers.

**Expected Outcome**

A safely supplied schema wins. Preserve real same-PDF edits, including across
invalidation. Missing, corrupt, foreign or ambiguous provenance blocks implicit
mapping, replacement and estimation. Require explicit safe selection or
deliberate overwrite reaching schema. Never overwrite a supplied input or use a
known recovered proposal when off. Publish only a current domain and coverage
pair.

**Self-Check**

Run `proposing/test_domain_schema.py`. AC and A. Switch PDF and mode with
intact, lost and corrupt indexes. Inspect preserved files, no accidental mapper
calls, valid edits and authorized selection by simulation. Check correction
identity, damaged-pair withdrawal and a free rebuild from matching answers.

**Developer results for the approved revision**

- Implemented [F-014](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-014)
  and I-76 in batch 4. Five of 32 formal findings and ten of 77 primary
  catalogue entries have their assigned corrections. Reviewer retains
  formal disposition. Eight of 62 steps are done including the two carried
  forward. Keep the recovery frame open. Wait for explicit continuation
  to DEV-022. No material revision or new public name.
- Assessed at the repository root on macOS with Python 3.13.9, clean HEAD
  `6b23ede94beabd8ee674d8eb7ee3e76c03a7adec`. The source diff from
  `b9d5173` matched DEV-021. SHA-256 of `git diff HEAD -- src/pydelity`
  is `88a1a9f6a669e5e887e352166268bacafe6f8e38c10ca08300202b3ca4a34121`.
  Scope, design, decisions, context, review, verification and both issue
  reports matched the DEV-007 hashes. Reviewed AC-005, AC-017, AC-021,
  AC-028, AC-030 and AC-031, the design's selection, permission, reuse
  and publication rules, review AC against A, G through J, the original
  I-76 report and its independent validation.
- Used `PYTHONPATH=src .venv/bin/python -B -` with the review A setup,
  disposable copies of newly generated outputs, dummy keys, loopback-only
  stand-ins, a nonlocal socket guard, synthetic inputs and the approved
  `irs_form_1040a_1965_scan.pdf`. Inspected counts, equality, request
  routes, marker presence, digests, file identity and modification times.
  Simulated permission with a blank PDF and a stub returning no additional
  view. Disabled replay. No live calls, charges or concealed content.
- **Reproduction.** Removing only `current.json` kept the first PDF's
  proposal and answer on disk. Binding created an empty index, so comparison
  found no generated schema. The remaining branch assumed an edit and sent
  the old schema to the second PDF's mapper. Estimate accepted it at USD
  0.215765. An empty binding, intervening measurement and a foreign edit
  reproduced the same route. A malformed index already raised `OutputError`.
  With a valid generation record the PDF switch requested a new proposal.
- **Routing.** Reran all eleven original cases. With the index missing, 24
  calls across estimate, run, propose and project, sync and async, on the
  three provider doubles now raised `ConfigError` before cleanup or requests.
  The file trees were unchanged. The intact switch with reordered JSON used
  the proposer each time. No old description reached any request or the new
  report. Notes said `proposed`, reload matched and repeats were free. A
  separate schema mapped as `user` on all three. Explicit in-place selection
  also kept its bytes and time, including on overwrite.
- **Ownership.** Rejected missing, conflicting, altered and older proposal
  proof even with the kept answer present. Load hid implicit notes and their
  dependent results. A first implementation trusted a pending overwrite too
  early. Forced failure before replacement then allowed a lost or foreign
  edit to map. After correction both stopped with zero requests. A proven
  local edit still mapped. A budget stop, pause and document-only run kept
  uncertain files. Deliberate overwrite reaching schema replaced them.
  The right edit survived a measurement on another PDF and separate loss of
  facts, survey or page proof. Each invalidation rebuilt only with the
  selected edit and resumed for free. Two consecutive PDF switches still
  produced a fresh standalone proposal.
- **Permission.** Ordinary and simulated authorized edits stayed separate
  through mapping, reports and load. Sixteen missing, damaged, conflicting
  or transplanted binding cases stopped unchanged. The first alias probe
  showed that hard links bypassed direct and symlink path checks. The final
  run rejected all four paths including explicit and implicit hard links.
  Repeated the 20 grant mismatches, CLI switches, neutral reuse, direct
  denial, digest-gated inspection and the DEV-021 valid input controls.
- **Correction and publication.** In G stopped after review, before and
  after replacing the proposal and at index publication. All four resumed
  to the uninterrupted correction with matching fingerprints, zero estimate
  and zero requests on full and standalone reuse. Another PDF proposed
  afresh in each case. Editing after review and undoing a published
  correction kept the file intact and mapped the edit. H and J covered
  ten full and schema-only pauses. Changed schemas, instructions and review
  hid stale notes. Unchanged notes remained reusable. For I and J the
  French and unset targets kept 36 translations and Spanish retained zero.
  Missing, malformed and byte-changed copies of either pair member hid both.
  Forced failures replacing either member or publishing the index also hid
  both. All nine rebuilt from saved answers with zero requests.
- **Regression controls.** Before and after the currentness change, AD, Z,
  AA, AF, T, W, R, S and U produced the same observations. Retained
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12. Six cancellations and eight preparation failures withheld
  unchecked work. Estimates preserved the index. Matching and subset
  resumes needed no requests. Changed settings refreshed affected inputs.
  W kept all 36 sets of variants and the edit through both stops. AF
  fetched only the missing page on the matching path.
- **Estimate and spend.** On the synthetic PDF after document preparation,
  each schema-only estimate allowed three requests. Each actual proposal or
  mapping used one first-attempt response, 3,000 input and 600 output
  tokens, zero cache reads or writes and no separate images. Recovery was
  off. All holds returned to zero. Saved costs matched the run totals.
  Estimate and repeat were free after publication. Values below are USD
  from offline doubles.

| Model | Proposal estimate / hold | Mapping estimate / hold | Ledger per response |
| ----- | ------------------------ | ----------------------- | ------------------- |
| Claude Opus 5.5 | 0.347296 / 2.6178 | 0.101348 / 2.610395 | 0.024 |
| GPT-6.2 Astra | 0.694592 / 5.21776 | 0.202696 / 5.20295 | 0.048 |
| Gemini 4 Neon | 0.254832 / 1.934688 | 0.070371 / 1.930245 | 0.018 |

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings tests/pydelity/proposing/test_domain_schema.py \
  tests/pydelity/projecting/test_projection.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

- **Repository checks.** The final focused run exited 1 with 88 passes,
  one failure and five warnings in 85.29 seconds. The provider rejection
  test expects remote text suppressed by DEV-019. Repeated HTTP 400
  independently. The error withheld that text, the document stayed
  unchanged, the run recorded failure and no schema was published.
  Resume requested only proposal and projection. The wider run exited 1
  with 676 passes, 19 failures and 34 warnings in 117.76 seconds. The
  preceding run gave the same counts in 118.65 seconds. Both failed node
  sets matched DEV-021, including the 17 diagnostic and two radio
  expectations. Retained the live and recovery exclusions. Direct checks
  satisfy the implementation self-check. Tester owns formal verification.
- Reran temporary diagnostics after resetting scripted corrections and
  selecting the right server for undo, correcting the expected unset
  language behavior and avoiding reuse of the socket guard variable.
  Kept a single local upload cache per price comparison after changing
  doubles triggered a missing upload retry. No test artifacts changed.
- `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on the three sources,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed with 100% docstring coverage. `.venv/bin/python -B -c` with
  `find_spec` and `Path.samefile` confirmed all three installed sources.
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs` on
  plan and state and `git diff --check` passed.

**Implementation Notes**

- Under `src/pydelity/`, `pipeline/runner.py` resolves the selected
  schema before folder preparation for full and standalone calls.
  `proposing/domain_schema.py` distinguishes a verified edit from an
  unknown file and checks the selection before planning. A saved answer
  by itself cannot authorize replacement. `pipeline/current.py` binds the
  proposal fingerprint to the PDF, permission, bytes and canonical schema.
  On invalidation it retains a mode-specific comparison and the original
  owner proof. During a replacement two possible generations may need
  both slots. Neither alone proves an edit. Implicit notes, domain,
  coverage and report dependencies require owner proof and matching
  content. The existing pair writer and projection readers sufficed.
- No new persisted field, version, public interface, price, dependency or
  migration. Old fingerprints cannot prove an edit. Select a safe schema,
  choose a fresh folder or deliberately overwrite through schema. An
  unreadable whole index remains an output error. Schema files with
  multiple hard links require an independent file because their other
  names cannot be checked without searching unrelated trees. Independent
  processes and real power loss were not exercised. DEV-022 owns general
  write identity, DEV-024 report withdrawal and DEV-025 strict parsing
  and mid-run edit checks. Private PDFs, saved runs, both issue reports
  and other roles' artifacts stayed unchanged. Suggested commit
  `fix: bind implicit schema edits to the source PDF and recovery mode`.

**Correction for schema permission and proposal origin**

- The user continued to DEV-004. Completed two of the four repairs under
  the [major-issue check](#major-issues-after-the-ledger-link-correction).
  With DEV-021, three are complete. Retained batch 4,
  [F-014](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-014)
  (P1), I-76, AC-005, AC-017, AC-021, AC-028, AC-030 and AC-031.
  Rechecked the original review AC and A cases, I-76 in both reports,
  the [two reproductions](#corrections-required-before-proceeding),
  the design's permission, selection, invalidation and publication rules
  and the prior correction controls. No new issue ID, public name or
  material revision. Eleven of 62 steps are done, including two carried
  forward. Seven of 32 formal findings and 13 of 77 primary entries have
  their assigned implementation. Reviewer retains disposition. Preserve
  frame 1. Pause before DEV-025. DEV-005 has not started.
- From the repository root on macOS with Python 3.13.9 at HEAD
  `f5fd24d5b1bf080155849902692e68ca2cb05409`. The five uncommitted
  implementation files matched the DEV-021 ledger correction. Other
  pending changes were this plan and `.standards/STATE.md` with SHA-256
  prefixes `3222894d3be844b3` and `f08d4fa306103b24`. Scope, design,
  decisions, context, review, verification and both supplementary reports
  matched the DEV-007 hashes. Final SHA-256 of
  `git diff HEAD -- src/pydelity` is
  `0e38facae3c960db13e4c08583bbc299d2eb3f0e4b69a3fc50c05111ca98e8e9`.
- **Permission.** An off run checked a supplied link at binding and then
  opened the name again after logging the decision. Switching the link
  at that notice sent the synthetic restricted marker to the mapper and
  projector and placed it in notes, domain and HTML. Standalone proposal
  sent it to the mapper. Standalone projection sent it to both. Estimate
  accepted the substitution. In `src/pydelity/pipeline/current.py`,
  recheck the supplied name and its selected target under the current
  permission. `proposing/domain_schema.py` uses that target and the
  original file identity. `proposing/validators.py` opens one descriptor,
  checks the regular file, identity, link count, size, times and path
  before and after reading and parses only those bytes. Local comparisons
  use the same reader. A later link change cannot select new content.
- **Origin.** The prior proof identified a PDF and permission without
  establishing the issuing folder. With only A's copied index and B's
  proposal, estimating A returned USD 1.0764215. Execution labeled B's
  schema `edited` and sent its marker to both agents. Conflicting
  ownership records did the same. With B's copied index the proposer
  ran before replacement failed. In `pipeline/current.py`, bind the
  comparison and retained owner hashes to the actual directory identity
  and mode. Bind the published fingerprint to the PDF, canonical schema,
  exact bytes and completed write record after rename. Check the recorded
  name, hash and file ID without requiring an edit to retain its inode.
  A late index replacement still passed an intermediate estimate. Recheck
  the bound index under the existing lock for editable schema checks.
  Existing runner, dispatch, projection and report paths use these checks.
- **Existing outputs.** The JSON shape, versions, public API, rates and
  consent rules are unchanged. Earlier fingerprints and copied indexes
  cannot establish automatic use of a local proposal. Preserve the file.
  Explicitly select a safe schema, use a separate folder or deliberately
  overwrite through schema. Other unowned outputs remain protected.
  No migration or fallback. An unrelated external file path in saved
  metadata grants no read authority.
- **Offline setup.** Ran `PYTHONPATH=src .venv/bin/python -B -` with
  in-memory probes, disposable roots, the review A local providers,
  dummy keys, an external socket guard and replay disabled. Used
  synthetic PDFs, the public `irs_form_1040a_1965_scan.pdf`, a copy with
  a different digest, distinct generated descriptions and harmless
  reserved-path markers. The simulated child used a blank synthetic PDF
  and a stub returning no additional view. Compared request roles and
  marker presence, estimates, statuses, reloads, bytes, times, identity
  and ledger totals. No private PDF, saved run, real recovery, live model
  call, charge, commit, test edit or change to another role's evidence
  or either supplementary report.
- **Selection results.** Enabled the package logger for the notice probe.
  All four redirected calls rejected the input with zero requests and
  unchanged output trees. A stable link reached both intended agents.
  All 36 further changes during open, read or parse across the same four
  operations stopped before requests or output changes. Included a wrong
  descriptor, a new hard link, a replacement, an in-place mutation and
  disappearance. No restricted marker reached the parser. A change at
  spending confirmation after selection left only the approved bytes in
  both requests. Direct and parent aliases into the reserved directory
  and implicit and explicit hard links stayed blocked.
- **Origin results.** All 312 checks across 13 missing, malformed, older,
  copied or conflicting records, three provider configurations and eight
  sync and async entry points stopped without sends or tree changes.
  An unchanged copied generation also failed. Nine late folder or index
  substitutions stopped estimation, execution and standalone proposal.
  Repeated I-76 with the saved answers in place and a different PDF and
  provider. Missing and malformed indexes, an edit and remeasurement
  never sent A's schema or changed the tree during estimate or execution.
  Remeasurement refused an unowned facts file. Removing only that extra
  disposable file allowed measurement without granting proposal authority.
  An intact switch proposed afresh, omitted A's marker and repeated free.
- **Positive controls.** In-place and atomic edits, a folder rename,
  visibility invalidation and a measurement on another PDF preserved the
  intended edit. Copies of the retained proof failed. Separate and
  explicitly selected local schemas mapped as `user`. Document-only
  overwrite preserved the ambiguous proposal. Deliberate overwrite
  reaching schema proposed afresh. Ordinary and simulated child edits
  stayed separate on request, load and report. Recovery off and a wrong
  digest refused the reserved input. The matching simulated mode accepted
  it. Changing stand-ins between calls caused an extra mapper attempt
  after losing the local upload cache. With one server each mode mapped
  once and repeated for free.
- **Interruption and cost.** Ran the correction controls in independently
  generated folders. Interruptions after review, before and after the
  proposal rename and at index publication each resumed with the same
  corrected fingerprint, zero estimate and no further requests. Their
  copies failed. Edits after review and undo remained edits. Missing,
  malformed or byte-changed domain or coverage files and failures during
  either replacement or index publication hid the pair. All nine repairs
  reused matching answers with no requests. Comparing every domain field
  showed only `projected_at` changed, as expected on rebuild.
  All 93 AD, Z, AA, AF, T, W, R, S and U observations matched, including
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12. Twenty permission mismatch calls, input protection, image
  and report controls and both HTTP 400 checks retained prior outcomes.
  Simulated Anthropic, OpenAI and Google estimates, holds and usage
  matched DEV-025. Mapper and projector used 3,000 input and 600 output
  tokens each with no cache reads or writes. Combined USD totals were
  0.048, 0.096 and 0.036 respectively. Reordering was free. Admission
  changes stopped dispatch with the ledger unchanged and holds released.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings tests/pydelity/proposing/test_domain_schema.py \
  tests/pydelity/projecting/test_projection.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

- **Repository checks.** Focused exit 1 with 88 passed, one failed
  and five warnings in 90.20 seconds. The provider rejection assertion
  still expects remote text withheld by DEV-019. The direct 400 check
  kept the diagnostic private and reused the document on retry.
  Wider exit 1 with 673 passed, 22 failed and 34 warnings in 122.46
  seconds. The failed node IDs matched DEV-021 with no additions or
  removals. Same 17 diagnostic, two radio, two untracked temporary file
  and one upload cache expectations. Prior to the final index recheck
  both sets matched in 91.01 and 124.81 seconds respectively. Retained
  paid, replay and recovery exclusions. Direct correction checks passed.
  Independent verification remains with Tester.
- `.venv/bin/python -B -c` using `find_spec` and `Path.samefile` matched
  all three edited sources. `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ty check src --output-format concise`,
  `.venv/bin/ruff format --check --no-cache` on those files and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed with 100% docstring coverage. Checked `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on plan and state and `git diff --check`.
- **Limits.** No native Windows, actual power loss or independent-process
  serialization check. File and directory identity depend on filesystem
  support. The fingerprints detect mismatched evidence and are not
  authentication against an actor rewriting all proof. Stale results
  after explicit local edits through aliases and renamed folders and
  withdrawal on failed selection remain in DEV-025. Suggested commit
  `fix: bind schema reads and proposal history to their approved sources`.

#### Third group 2 check and correction

- **Scope.** Reopened only DEV-004 under AC-005, AC-017 and AC-028.
  The user requested another major-only Developer correctness check and
  fixes within approved intent. The [first](#group-2-check-and-correction-after-group-4)
  and [second](#second-group-2-check-and-correction) checks covered
  shared writes and retries. Earlier DEV-004 checks covered redirected
  links and transplanted indexes. DEV-025 covered an edited local
  proposal after renaming the folder. The remaining question was whether
  selecting a schema from a different, moved folder respected the
  recovery setting that still traveled with that result.
- **Inputs.** Clean `tz6/evals` at `8784a9fd3c7ea4734c1d8106c787eec0878c5081`,
  source tree `95af46e13e6980df5cb148a12d6519e4663545b2`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. The source diff from
  `28dff9f` matched the second check. Entry plan, state and locked style
  SHA-256 prefixes `21c82aae5f0f13f8`, `d607d7e4ad1110bc`, `2095f01e0370fdf5`.
  Scope, design, context, decisions, formal review, verification and
  both issue report hashes matched DEV-007. Rechecked the permission
  and publication rules, including design lines 221–252 and 988–1026.
  From the repository root on macOS with Python 3.13.9 ran
  `PYTHONPATH=src .venv/bin/python -B -` using review A's local providers,
  dummy keys, loopback socket guard, synthetic pages, the approved 1965
  scan and disposable folders. Stubbed the supplement and blocked replay.
- **Impact.** Place a harmless marker in a stand-in proposal. An ordinary
  estimate and run refused a link to the proposal in the simulated
  authorized folder. Rename its parent, leaving the digest folder,
  index and files intact, and point the link at the same proposal.
  Ordinary load refused the moved result. Estimate accepted its schema.
  Run sent the marker to both mapper and projector and put it in
  ordinary notes and HTML. Independently, keep a JSON configuration
  unchanged and move a complete result into the configured schema
  directory in place of an independent input. Despite direct denial,
  `aestimate` accepted it and `aproject` sent both requests with the
  marker. Restoring the original input cost two more requests.
- **Cause and correction.** In `src/pydelity/pipeline/current.py`,
  `_schema_input` checked the name and resolved path for a reserved
  directory. Moving the result removed that clue. It now also checks
  the directly adjacent `current.json` of an external schema at binding
  and around schema selection. A recognizable result marked for recovery
  blocks use outside the selected result. Use the existing checked file
  reader. No directory search, following saved paths, new format or
  inference of permission. An initial check required an intact PDF
  digest. Removing or damaging that digest alone still sent the marker
  in standalone mapping. Keep the restriction when the result retains
  the recovery flag and a PDF identity field or output listing.
- **Permission controls.** Direct, parent-relative, directory link,
  file link and copied result cases across estimate, run, proposal and
  projection in sync and async forms all stopped before schema reads,
  requests or output changes (40 calls). CLI exit 2 with no marker or
  request. Verified edited and renamed schemas, damaged identities,
  overwrite, budget limits, other result folders and a configured grant
  with a direct veto. Restoring the original independent input now costs
  zero requests. Reset the in-process CLI log handler after its capture
  closed and repeated the checks without harness logging errors.
- **Timing and legitimate use.** A linked index, multiple links, FIFO,
  substitution before or during the index read, or a change at the
  recovery notice stopped before opening the proposal. A marker added
  at the schema read stopped use before requests or output. Independent
  snapshots, ordinary results, unrelated JSON and the proposal in its
  selected authorized directory remained usable. Each provider rejected
  eight crossed selections. An ordinary run and authorized use of its
  ordinary schema produced 15 reconciled responses per provider with
  no marker and free repeats. Simulated USD by mode were 0.192 and
  0.168 for Claude Opus 5.5, 0.384 and 0.336 for GPT-6.3 Astra, 0.144
  and 0.126 for Gemini 4 Neon.
- **Regression controls.** AD preserved the opened PDF, page ranges and
  count in four swaps. CLI notices and 20 grant mismatches passed.
  Input aliases stopped before requests. Only the recorded temporary
  file and unprotected obsolete crop were removed. Verified the earlier
  report repair and five process exits before survey index publication.
  Each resumed with just the pending pages. A, B, G and H preserved
  proposal origin, refusal, corrected answers and independent snapshots.
  Editing during pair replacement withheld both results and the report.
  Replanning took two requests, repeat zero. All 17 Z, AA and AF results
  matched at entry and after both edits. R, S, U, T, W and X preserved
  the expected mode, rotations, breaks, edits and text variants.
- **Existing checks.** Ran the two pytest commands above with the same
  exclusions. The wider suite exited 1 before and after, 656 passed,
  39 failed, 42 warnings in 127.46 and 143.16 seconds. Sorted failed
  node IDs were identical. Focused exit 1, 88 passed, one failed and
  five warnings in 95.77 and 116.61 seconds. The existing assertion at
  `test_domain_schema.py:556` expects the provider's message. A direct
  400 check kept that text private and the document intact. Only the
  proposer and projector ran on retry. The baseline failures remain open.
- **Engineering.** Passed `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --no-cache --check src/pydelity/pipeline/current.py`,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  with a temporary badge at 100%. Verified 12 checkout imports via
  `.venv/bin/python -B -c`, `find_spec` and `Path.samefile`.
  `git --no-optional-locks diff HEAD -- src/pydelity | shasum -a 256`
  gave `ed2307e57cbeea5970e07a5dfc9ba1b406245c396a83a89b58a3dcaf934a972f`.
  Checked `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs`
  on the plan and state, and `git --no-optional-locks diff --check`.
- **Limits and resumption.** Outside reserved paths a detached schema
  without recognizable adjacent metadata cannot be attributed to a
  result. An unsafe adjacent index can prevent selection. No native
  Windows or power-loss tests. No other major issue established in
  group 2. No live calls, charges, obscured content recovery or changes
  to private PDFs, saved runs, tests, other roles' evidence, issue
  reports, user style or Git index. Restored DEV-004 to `DONE`.
  Preserve frame 1, all case mappings and controls. No assignment gate
  reached. Pause before DEV-037. Suggested commit
  `fix(pipeline): reject schemas from moved recovery results`.

---

### DEV-022 — Identify owned writes before cleaning up

`Status`: `DONE` `Depends On`: `DEV-004` `Acceptance`: `AC-017, AC-028`

Batch 13 · I-55

**Goal**

Bind generated files and interrupted writes to exact destinations and recorded
identities in the selected output.

**Affected Area**

`utils/files.py`, `utils/answers.py`, `pipeline/current.py`, root and standalone
writers.

**Expected Outcome**

Use validated ownership and file identity at cleanup and replacement. Preserve
backups, untracked files and uncertain remnants even when their names match
temporary patterns. Refuse unsafe collisions. Protect active inputs through
cleanup and exclude unrelated roots and modes.

**Self-Check**

Run `utils/test_files.py`. Simulate a recorded interrupted temporary write
beside a matching-suffix backup, input alias and foreign entry. Only the proven
orphan can be removed. Exercise normal retry and estimate with no cleanup.

**Developer results for the approved revision**

- Implemented I-55, user rework P2 in batch 13, under AC-017 and AC-028.
  The implementation review lists this as a supporting case. It has no
  separate formal finding. Five of 32 formal findings and eleven of 77
  primary catalogue entries have their assigned corrections. Reviewer
  retains formal disposition. Nine of 62 steps are done including the two
  carried forward. Keep the recovery frame open and await explicit
  continuation to DEV-023. No material revision or additional name.
- Assessed at repository root on macOS with Python 3.13.9, clean HEAD
  `74fe13de1e0311f7a04476c19463ad80eba1933f`. The source diff since
  `6b23ede` matched DEV-004. SHA-256 of `git diff HEAD -- src/pydelity`
  is `542ba31c3c0130c668b09dca45b474bb61c9db61507095b1cdabf7d34abacf80`.
  Scope, design, decisions, context, review, verification and both issue
  reports matched the DEV-007 hashes. Reconciled the input, ownership,
  permission and publication rules with the review, `artifacts/issues_to_fix.md`
  lines 679–702 and `artifacts/issues_validation.md` lines 801–815.
- Used `PYTHONPATH=src .venv/bin/python -B -` with disposable folders,
  synthetic PDFs, the approved `irs_form_1040a_1965_scan.pdf`, dummy keys,
  loopback stand-ins and a nonlocal socket guard. Used a blank PDF and an
  absent supplement stub for permission checks. Disabled replay. Compared
  file numbers, times, hashes, request routes and output visibility.
  No live requests, charges or recovery of obscured content.
- **Reproduction.** Put `backup.tmp-0123456789abcdef` and a matching
  temporary output name in each of ten folders. Cleanup used only the
  suffix. Measurement and a budget stop each deleted four untracked
  files, a full run deleted 16 and overwrite deleted ten. Estimate
  deleted none. An unowned `pdf_facts.json` was replaced. DEV-021 already
  protected active PDF and schema inputs with that suffix. Reran all
  cases. Every set of 20 files stayed unchanged. Both conflicting inputs
  still raised `ConfigError` before requests. The unowned output now
  raises `OutputError` and stays intact.
- **Orphans.** Interrupted survey replacement after recording the flushed
  temporary file. Estimate preserved the entire tree. Measurement removed
  only the recorded orphan and kept 21 unrelated files including one with
  a record from another folder. An escaping key authorized nothing.
  Changed bytes, substituted identity with identical bytes, a hard link,
  a different PDF, a mismatched destination and missing proof all kept the
  remnant. An active schema alias stopped the call unchanged. A substituted
  index before cleanup also protected the orphan. A completed rename
  before publication restored ownership on retry while the interrupted
  survey stayed out of load. Valid survey reuse needed zero requests.
- **Process exits.** Ran `.venv/bin/python -B -c` children with sockets
  disabled and `os._exit(67)` immediately before and after the facts
  rename and before the first index rename. Neither facts case published
  the result. Estimate left the tree unchanged. Measurement retried locally,
  preserving the backup. Before the index commit, both uncertain files
  remained, one for the facts and one for the index. Corrected the probe
  to count both and expect `OutputError` on load with no published output.
- **Replacement and spend.** Initial checks rejected unowned files late
  on some routes. Moved predictable checks to run setup, the spending
  decision and original upload. All nine collisions now stopped with zero
  uploads or model requests even on overwrite. Covered run, facts, survey,
  uploads, page, document, notes, domain and coverage. Introducing a survey
  collision during either spending confirmation or cap approval also
  stopped before a request. Nine more probes rejected foreign proof, a
  same-byte swap, a copied folder, a wrong destination, a hard link and
  substitutions of destination, temporary file, index or bytes during sync.
  Answer cleanup kept an identical substitute and an untracked lookalike.
- **Retry.** Ordinary and simulated authorized calls each cleaned only
  their own page or survey orphan. With a different PDF in the child,
  only shared upload ownership changed in the ordinary index. Interrupted
  facts, uploads, page, domain and coverage writes resumed and repeated
  for free after completion. Both domain retries used zero requests.
  The translated scan produced 22 matching ownership records including
  uploads and no pending writes. Six cases of missing, malformed or
  changed pair members and three interrupted saves withheld both members.
  All nine rebuilt from saved answers with zero requests.
- **Regression controls.** AD, Z, AA, AF, T, W, R, S and U matched all
  93 baseline observations, including
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12. An earlier await before survey validation hid reusable work
  on immediate cancellation. Moving the check to the spending decision
  restored the baseline. Six public cancellations and eight preparation
  failures kept matching and subset resumes free. Repeated 20 permission
  mismatches, CLI switches, neutral reuse, direct veto and gated load.
  Explicit and edited schema paths worked, six generated answers refreshed
  on overwrite and 16 unrelated files stayed intact.
- **Offline costs.** The six proposal and mapping estimates, holds and
  ledger values matched the DEV-004 table. Each allowed three requests
  and used one response with 3,000 input and 600 output tokens, no cache
  or separate images. Simulated totals per response were USD 0.024,
  0.048 and 0.018 for Claude Opus 5.5, GPT-6.2 Astra and Gemini 4 Neon.
  Repeats were free. HTTP 400 details stayed suppressed. The saved document
  survived and resume requested only proposal and projection.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings \
  tests/pydelity/utils/test_files.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings \
  tests/pydelity/utils/test_files.py \
  tests/pydelity/pipeline/test_runner.py \
  tests/pydelity/providers/test_uploads.py \
  tests/pydelity/extracting/test_extraction.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

- **Existing tests.** The atomic write test passed with five warnings in
  0.86 seconds. The focused run exited 1 with 72 passes, five failures,
  one deselection and nine warnings in 56.23 seconds. The wider run
  exited 1 with 673 passes, 22 failures and 34 warnings in 123.06 seconds.
  The 19 DEV-004 failures remain, 17 sanitized diagnostic expectations
  and two radio expectations. Two of those diagnostics are in the focused
  run. Retained live and recovery exclusions.
- **Three changed expectations.** Repeated the three added failures with
  `pytest.main` and an inline location-only hook. The runner and extraction
  tests at `pipeline/test_runner.py:578` and `extracting/test_extraction.py:937`
  expect deletion of manually created temporary names with no write
  record. The cache test at `providers/test_uploads.py:424` expects
  replacement of an untracked malformed `uploads.json`. The approved
  ownership rule requires preservation in all three cases. Independent
  checks rebuilt tracked facts and survey with one survey request,
  regenerated a missing crop with one extraction and repaired a damaged
  tracked upload cache. The untracked cache stopped before upload. Tester
  retains ownership of tests and verification. The step self-check passed.
- **Interruption limits.** Combined diagnostics completed their assertions
  but waited at interpreter shutdown and were interrupted. Compared
  `git archive --format=tar HEAD src/pydelity` in a disposable directory
  with the changed tree using isolated Python subprocesses. Injecting
  `KeyboardInterrupt` directly into a page task at rename left one AnyIO
  worker waiting in each. Terminated both probes after their 14-second
  limit. Injecting `CancelledError` in that child alone yielded `KeyError`
  in both trees. Public cancellation behaved normally. Reran the ownership
  and retry checks in separate processes with `OSError` at the five write
  boundaries. All exited cleanly. The same 93 observations matched, with
  two additional expected cap warnings when run separately.
- `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on the six changed sources,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed with 100% docstring coverage. `.venv/bin/python -B -c` with
  `find_spec` and `Path.samefile` confirmed all six installed sources.
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs` on
  plan and state and `git diff --check` passed.

**Implementation Notes**

- Under `src/pydelity/`, `pipeline/current.py` records `pending_writes`
  and `owned_files` in `current.json`. Confined relative keys and strict
  `file`, `sha256` and `file_id` entries bind the destination, bytes,
  physical folder and file, and mode. Pending writes also bind the PDF
  and exact temporary name. `utils/files.py` records the flushed file
  before rename and transfers identity afterward. Recheck the index,
  input aliases, destination and temporary file before replacement.
  Persist ownership separately from result publication using the last
  committed index. This preserves shared root results and prevents
  half-written pairs from appearing in `outputs`.
- `pipeline/runner.py` limits cleanup to selected folders and shared
  uploads. It checks predictable destinations before spending.
  `providers/uploads.py` checks the original upload cache before upload.
  `utils/answers.py` and `proposing/domain_schema.py` require exact
  identity and bytes for deletion. Same-file damage to noneditable JSON
  remains repairable. Preserve explicit schema selection and deliberate
  overwrite reaching schema under DEV-004.
- No public setting, version bump, dependency or migration. Older and
  copied outputs without ownership proof can block replacement even on
  overwrite. Choose a separate folder. Leave unrecorded remnants intact.
  Identity uses device and file numbers plus birth time when available.
  Concurrent external writers and actual power loss remain unverified.
  DEV-023 covers asset cleanup, DEV-024 report withdrawal and DEV-003
  and DEV-029 later publication recovery. Ledger append remains separate.
  No private PDF, saved run, supplementary report or other role's artifact
  changed. Suggested commit
  `fix: verify output ownership before cleanup and replacement`.

---

### DEV-023 — Restrict image replacement to proven assets

`Status`: `DONE` `Depends On`: `DEV-022` `Acceptance`: `AC-028, AC-034`

Batch 13 · I-63

**Goal**

Apply positive ownership checks to report images and per-page crops.

**Affected Area**

`report/images.py`, `report/schemas.py`, `extracting/extraction.py` and
publication checks.

**Expected Outcome**

Regenerate only identified assets for this output and rewritten page. No JPEG
glob or PNG prefix authorizes deletion. Leave unrelated, mixed and unknown files
untouched. Missing or foreign manifests cannot authorize cleanup. Refuse an
unsafe replacement.

**Self-Check**

Run `report/test_html.py`. AK in fresh temporary roots. Place unrelated JPEGs
and lookalike crops beside real disposable outputs. Compare bytes across
missing, foreign and matching manifests, page replacement, interruption and free
reuse.

**Developer results for the approved revision**

- Implemented [F-040](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-040)
  and I-63 in batch 13. The formal review assigns P1 and the independent
  validation assigns P2. Six of 32 formal findings and twelve of 77 primary
  catalogue entries have their assigned corrections. Reviewer retains
  formal disposition. Ten of 62 steps are done including the two carried
  forward. Keep frame 1 open and wait for explicit continuation to DEV-024.
  No material revision or additional public name.
- Assessed at repository root on macOS with Python 3.13.9. Clean HEAD
  `a4f07b1042bfc09eebbc03313e033bdbf29b2aed`. The source diff from
  `74fe13d` matched DEV-022. SHA-256 of `git diff HEAD -- src/pydelity` is
  `b9743d8dc714d9c01be6d6a575269098cba7c31cf924f5c4c3621a893d2dc54d`.
  Scope, design, decisions, context, review, verification and both issue
  reports matched the DEV-007 hashes. Reconciled AC-028 and AC-034, the
  design's input, ownership, publication and permission rules, review AK,
  `artifacts/issues_to_fix.md` lines 704–725 and
  `artifacts/issues_validation.md` lines 817–831.
- Used `PYTHONPATH=src .venv/bin/python -B -` from the root. Used the
  review A setup with dummy credentials, loopback stand-ins, a nonlocal
  socket guard, synthetic PDFs, the approved `irs_form_1040a_1965_scan.pdf`
  and disposable outputs. Compared digests, identity, modification times,
  published entries, request routes and counts. Disabled replay and used
  a blank PDF with an absent-view stub for mode comparisons. No live
  requests, charges or recovery of obscured content.
- **Baseline.** AK originally lost `report/pages/photo.jpg` after manifest
  loss. The supplementary report also lost `figures/p0000-personal.png`.
  DEV-020 and DEV-022 already protected both. In a literal copy AK stopped
  before replacement with `OutputError` because file identities had
  changed. Repeating in a newly produced output restored the manifest and
  report with zero requests. Both runs preserved eight planted files.
  A foreign manifest still caused both valid JPEGs to be replaced before
  refusal. With a substituted second JPEG the first changed. Unlinking
  an obsolete crop left both of its index entries. After interruption on
  either side of the rename, all four JPEG and manifest retries lacked
  HTML and both crop retries raised `OutputError`. Withdrawal had removed
  the published hash used for replacement even when write proof survived.
- **Report checks.** Reran AK, full run, pause, budget stop and overwrite.
  All planted files survived. PDF inputs at both lookalike and exact image
  names raised `ConfigError` unchanged with zero requests. An intact
  manifest kept both images. One missing image regenerated alone. Missing
  manifest regenerated both proven images locally. A foreign manifest
  or substituted sibling left both originals intact. Also checked a
  transplant from another PDF, absent proof, conflicting hash, duplicate
  page entry, unknown JPEG, hard link, swapped manifest and changes after
  preflight and during withdrawal. All ten unsafe cases preserved the
  files, withheld HTML and sent no requests. A direct PDF switch and a
  switch through measurement produced the right images after the run.
  Repeats were free. Standalone stale HTML remains assigned to DEV-024.
- **Crops.** Only a proven obsolete crop disappeared. Edited, substituted,
  untracked and hard-linked files survived. The retired crop left both
  index maps. A selected-page rewrite, concurrent page writes, overwrite,
  identical crop bytes on different pages, a lookalike with a copied
  publication entry, mixed ownership, a swapped page and another page's
  reference preserved the expected files. A first two-crop check missed
  a swapped destination page and rewrote a sibling. Added the page to the
  group check. All five mixed and late collision cases then refused unsafe
  replacement and preserved the affected files.
- **Interruptions.** Raised `OSError` before and after renaming a JPEG,
  manifest, crop or page. All four report retries produced HTML with
  zero requests. A page without a committed extraction required one
  extractor request on retry. Its old crop survived both interrupted
  page saves until successful publication. Matching repeats were free.
  Also used `.venv/bin/python -B -c` children with sockets disabled and
  `os._exit(67)` on each side of JPEG and manifest renames. All four
  left the interrupted result unpublished. Estimate changed no bytes.
  Free resume restored matching entries and report, cleared pending
  writes and preserved the page, crop and ledger. A second resume kept
  both image and manifest identities.
- **Regression controls.** AD, Z, AA, AF, T, W, R, S and U matched all 93
  pre-change observations, including
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12. Repeated the 20 grant mismatches, CLI choices, neutral reuse,
  veto, gated load and DEV-022 ownership controls. Rewriting ordinary and
  simulated authorized outputs in both orders preserved the other mode's
  pages, figures and report. Matching repeats were free.
- **Offline costs.** Used one synthetic page with a figure, recovery off
  and document-only output. Estimate allowed three survey, three extraction
  and six assembly requests. Each provider used one surveyor, extractor
  and simplifier response. Each response recorded 3,000 input and 600
  output tokens with no cache reads, writes or retries. Each extractor
  received one 1848 × 2009 image. Included URL-safe base64 in the local
  dimension check for Gemini. Holds returned to zero and run cost matched
  the ledger. Estimate and repeat after manifest loss cost zero and kept
  the crop. Values below are simulated USD.

| Model | Estimate | Survey, extraction and assembly holds | Ledger |
| ----- | -------- | ------------------------------------- | ------ |
| Claude Opus 5.5 | 0.447805 | 2.61478, 2.610745, 2.561825 | 0.072 |
| GPT-6.2 Astra | 0.94993 | 5.21172, 5.29365, 5.12365 | 0.144 |
| Gemini 4 Neon | 0.277359 | 1.932876, 1.939455, 1.921095 | 0.054 |

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings \
  tests/pydelity/report/test_html.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

- **Repository checks.** All 15 report tests passed with eight warnings
  in 18.26 seconds. The wider run exited 1 with 673 passes, 22 failures
  and 34 warnings in 117.77 seconds. The failed node set matched DEV-022
  exactly, including 17 diagnostic assertions, two radio expectations and
  three untracked-file cases. The affected missing-crop test still expects
  two unrecorded temporary files to disappear. A direct repeat restored
  the missing crop with one extraction and kept both files. Retained live
  and recovery exclusions. The step self-check passed. Tester owns formal
  verification.
- `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on the three changed sources,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed with 100% docstring coverage. `.venv/bin/python -B -c` with
  `find_spec` and `Path.samefile` confirmed all three installed sources.
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs` on
  plan and state and `git diff --check` passed.

**Implementation Notes**

- Under `src/pydelity/`, `report/images.py` checks the manifest and all
  JPEG destinations needing replacement before the first render.
  `extracting/extraction.py` checks the page and its intended crops
  together. `pipeline/current.py` checks exact prior identity and bytes
  at replacement. An interrupted image or manifest can be replaced
  using validated ownership after withdrawal. Any remaining published
  hash must agree. Ownership alone cannot make a file readable.
- Cleanup selects indexed, unsuspended crops for the rewritten page
  after successful page publication. It excludes remaining dependencies,
  verifies the replacement page and withdraws obsolete entries before
  removing unchanged owned files. No directory glob drives removal.
  The existing `report/schemas.py` identities suffice. No new persisted
  field, schema version, dependency, public interface or migration.
- Report writing remains best effort. A collision can leave the extraction
  usable without new HTML. Copied or older outputs lacking ownership
  proof can require a separate output folder. Group checks do not make
  multiple renames atomic against independent external writers. Actual
  power loss was not tested. No private PDF, saved run, supplementary
  report or other role's artifact changed. Suggested commit
  `fix: verify image ownership before replacement and retire unused crops`.

---

### DEV-024 — Withdraw the old report while ownership is known

`Status`: `DONE` `Depends On`: `DEV-023` `Acceptance`: `AC-028, AC-034`

Batch 13 · I-13

**Goal**

Remove access to proven stale HTML before replacing its source binding or
dependencies.

**Affected Area**

`pipeline/current.py` binding and withdrawal, `surveying/facts.py`,
`report/images.py`, `report/html.py` and `pipeline/runner.py`.

**Expected Outcome**

Even standalone measurement withdraws the previous PDF’s owned report before
clearing the old index. Publish assets before HTML. Keep unrelated files,
current reports and other modes intact. Never present stale links during a
failure.

**Self-Check**

Run `report/test_html.py`, `pipeline/test_runner.py`. AK with a standalone
source switch, same-source resume and interruption after images but before HTML.
Inspect the normal path and load at each stop, then check regeneration and asset
identity.

**Developer results for the approved revision**

- Implemented [F-043](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-043)
  and I-13 in batch 13. Review and validation both assign P2. Seven of 32
  formal findings and 13 of 77 primary catalogue entries have their
  assigned corrections. Reviewer retains formal disposition. Eleven of 62
  steps are done including the two carried forward. Keep frame 1 open and
  wait for explicit continuation to DEV-025. No material revision or new
  public name.
- Assessed from the repository root on macOS with Python 3.13.9. Clean
  HEAD `bd129e69a0ce1fc80229ef199b9e525abfe4203c` included the DEV-023
  source diff from `a4f07b1`. SHA-256 of `git diff HEAD -- src/pydelity`
  after this step is
  `19041f6074532655fa60f779299fd8bdae160797d025411bffc2d52f0ce377ce`.
  Scope, design, decisions, context, review, verification and both issue
  reports matched the DEV-007 hashes. Reconciled AC-028 and AC-034,
  ownership, source identity and publication rules, review AK,
  `artifacts/issues_to_fix.md` lines 559–572 (also AC-004) and
  `artifacts/issues_validation.md` lines 710–725.
- Used `PYTHONPATH=src .venv/bin/python -B -` at the root with review A's
  loopback stand-ins, dummy credentials, external connections blocked,
  disposable folders, `irs_form_1040a_1965_scan.pdf` and synthetic PDFs.
  Disabled replay. Simulated mode checks used blank pages and a stub
  returning no supplemental view. Compared normal paths, identities,
  digests, index entries, `load`, log markers and request counts. No live
  calls, charges or recovery of obscured content.
- **Baseline.** AK originally left A's HTML after measuring B. A literal
  copy of the completed scan now stops with `OutputError` because the
  copied identities differ. It retained the scan and sent no request.
  A freshly completed scan already lost the old HTML after a successful
  switch. Used fresh roots and one-page PDFs A and B (460 × 500 and
  320 × 500 points) to observe each `os.replace`. At HEAD the first
  facts or run rename still saw A's HTML and publication entry. Raising
  `OSError` on either side of either rename left A's report at the usual
  path in all four cases. The in-memory index had already dropped A, so
  withdrawal returned early and deletion waited for the next index save.
- **Switch and interruption.** With the change, both the file and entry
  disappeared before the first rename during measurement, survey and full
  execution. All four forced failures left no report, no old or new
  results in `load` and zero requests. Same-source sync and async measure
  and survey kept the identical report, images, index, facts and record.
  Estimating B or failing its probe preserved A. A matching full repeat
  cost zero. A different index substituted before the old-PDF warning
  raised `OutputError` and survived unchanged.
- **Publication.** Inspected the manifest, JPEG hashes, normal path and
  `load` immediately before HTML in a complete run, budget stop, provider
  rejection, canceled write and error after assets. Only B was visible.
  Successful HTML matched B. Cancellation and write failure left no HTML.
  Retrying each reused the images and saved results with zero requests.
  Failure just after HTML rename or at index save previously left
  unindexed bytes that blocked regeneration. Both now clean up the
  proven file and rebuild without requests. A pause suggested the report
  only on success. Neither a failed render nor a collision produced that
  hint.
- **Late changes.** Checked missing dependency links, run and manifest,
  invalidated inputs, altered JPEGs, crops and run records, and an image
  changed inside the HTML rename. The old code could publish stale links.
  A first correction still overwrote a file inserted during input checks
  and could recommend a substitute on return. Restored the shared writer's
  original final checks and checked HTML and inputs again after saving the
  index. Substitutions before, during and after rename and during index
  publication, plus an image change during index publication, all survived
  without publication or a link. The unchanged control published and linked.
  All six repeats sent zero requests.
- **Ownership.** Edited, same-byte substituted, hard-linked, unowned and
  conflicting files survived. An input alias, symlink or denied unlink
  stopped the switch with the old index intact. Verified isolated ordinary
  and simulated digest folders, including failure and free retry in one
  child while preserving its sibling and the ordinary report. Repeated the
  DEV-022 interrupted write cases and DEV-023 mixed image controls.
- **Process exits.** Used `.venv/bin/python -B -c` children with sockets
  disabled and `os._exit(67)` around the first facts rename or the HTML
  rename. All six exits left HTML unpublished. Estimate changed no bytes.
  Retry cleared pending writes, kept images and sent zero requests. After
  the HTML rename, a new file can exist before the index save. Repeating
  A restored a valid report. Switching to B withdrew the interrupted file
  and preserved a same-byte substitute. All four JPEG and manifest exit
  controls also recovered without requests.
- **Regression controls.** AD, Z, AA, AF, T, W, R, S and U matched all 93
  pre-change observations, including
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12. Repeated 20 grant mismatches, CLI choices, veto, neutral reuse,
  gated load and untracked-file cases. Repeated the DEV-023 offline cost
  comparison with the same single figure, recovery off, document-only
  output, 3/3/6 request limits, one surveyor, extractor and simplifier
  response each, 3,000 input and 600 output tokens per response, one
  1848 × 2009 extractor image, no cache use and no retries. All three
  estimates, holds and ledger totals matched the preceding table. Holds
  returned to zero. Repeat and missing-manifest repair were free.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings \
  tests/pydelity/report/test_html.py \
  tests/pydelity/pipeline/test_runner.py \
  tests/pydelity/utils/test_files.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

- **Repository checks.** Focused run exited 1 with 35 passes, one failure
  and nine warnings in 44.73 seconds. All report tests passed.
  `test_damaged_outputs_and_leftover_temp_files_are_replaced` still
  expects deletion of a file identified only by its suffix. Repeating
  directly repaired tracked facts and survey and kept that untracked
  file as required by the ownership rules. The wider run exited 1 with
  673 passes, 22 failures and 34 warnings in 122.57 seconds. The failed
  node set matched DEV-023 exactly, including 17 diagnostic assertions,
  two radio cases and three untracked-file cases. Kept live, replay and
  recovery exclusions. The step self-check passed. Tester retains formal
  verification.
- `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on both changed sources,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed with 100% docstring coverage. `.venv/bin/python -B -c` using
  `find_spec` and `Path.samefile` confirmed both installed sources.
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs` on
  plan and state and `git diff --check` passed.

**Implementation Notes**

- In `src/pydelity/pipeline/current.py`, account for any completed rename
  under the original binding. Keep proven ownership separate from current
  results. Withdraw HTML and retire its ownership before the first actual
  replacement even when the in-memory index already excludes it. Use the
  checked binding for the previous-PDF warning. Require matching report
  links to the run and manifest. Check their inputs through pages, crops
  and JPEGs before rename, after rename and after saving the index.
  Clean up only the proven file on failure.
- `src/pydelity/pipeline/runner.py` now recommends only a successfully
  written report on pause. Existing `surveying/facts.py`, `report/images.py`
  and `report/html.py` already use the guarded publication path and write
  assets first. No change to persisted fields, public interfaces, versions,
  permission, pricing or spending rules. No migration.
- Reports remain best effort. A copied or older folder lacking proof can
  keep an unrecognized file at the normal path and need a separate output
  folder. Checking linked files again adds local reads. Separate renames
  cannot exclude every change by independent writers. Actual power loss
  was not tested. Keep general interrupted publication in DEV-029 and
  editable schema handling in DEV-025. No private PDFs, saved runs,
  supplementary reports or other roles' artifacts changed. Suggested
  commit `fix: withdraw stale reports before replacing PDF outputs`.

**Developer correction after DEV-026**

- The user selected the [reopened case](#major-report-issue-found-after-dev-005)
  next. DEV-024, batch 13, I-13 and
  [F-043](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-043)
  passed the Developer checks. The earlier results describe the original
  correction. Keep Reviewer disposition and independent Tester
  verification pending. No new contract, public name or dependency.
- **Inputs.** Repository root on macOS, Python 3.13.9, `tz6/evals`.
  Clean HEAD `f8a02bde8707b541d61a15cb31a1de90ff402034`, `src` tree
  `b24e21cb5ec36921ba40fc163d85afdaabdbce4f`, `tests` tree
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state SHA-256
  prefixes `5659726e05995e6a` and `0a79167ee6495f20`. Scope, design,
  context, decisions, verification, review and both issue reports matched
  the DEV-007 digests. Rechecked AC-028 and AC-034, design lines 190–247,
  988–1029 and 1137–1156, AK and its finding, `artifacts/issues_to_fix.md`
  lines 559–572 and `artifacts/issues_validation.md` lines 710–725.
  Final `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `b727b91b7fa4a494db7f3a7c9a9141aa8bb310e1f72e233d0634778fa32f8320`.
- **Reproduction.** Used `PYTHONPATH=src .venv/bin/python -B -` from
  the root with the public scan and synthetic PDFs described in the
  reopened case, disposable folders, dummy keys, loopback stand-ins,
  external connections blocked and replay disabled. Compared each B
  with an independent B run. Before the fix both JPEGs became B's
  while A's HTML survived an edit, byte-identical substitution, hard
  link, missing output entry, copy into an empty root, missing ownership
  or conflicting recorded hash. All seven repeats sent zero requests
  and retained the mismatch. An untouched A switched completely to B.
- **Cause and change.** Withdrawal protected the HTML but retired its
  index entry. Asset checks covered each destination in isolation. The
  later HTML check came after render and could only reject publication.
  In `src/pydelity/pipeline/current.py`, check the normal HTML path
  independently of index membership. Use the existing identity, single
  link, ownership and digest checks before changing images or their
  manifest. Check even absent destinations since a new file can satisfy
  an existing link. Apply this to the group before the first image and
  again through the atomic writer before replacement. Retain linked
  crops on cleanup. In `src/pydelity/report/images.py`, defer creating
  the page directory until the group passes and recheck its path.
  Keep original withdrawal, selected folder, output formats, report
  order, public interfaces, prices and permissions unchanged.
- **Results.** All seven protected cases preserved HTML and linked
  files by bytes, identity, link count and modification time. Copied
  HTML alone gained no report directory. B completed, matched `load`
  and published no HTML. Estimate changed no files. A repeat and
  regeneration after clearing the test collision each sent zero requests.
  Validated B's digest, manifest, JPEG hashes, links, index and recovery
  notice. During a pause the log reported the failure and offered no
  report link. Overwrite, budget stop and HTTP 400 kept A intact.
- **Figures.** Generated one-page PDFs of 460 and 320 by 500 points.
  Before correction, standalone extraction with overwrite replaced or
  recreated `figures/p0000-001.png` under protected HTML. A text-only
  replacement page deleted it. Now required conflicting writes raise
  `OutputError` after two simulated requests, leaving the path intact
  or absent. A text-only replacement succeeds and preserves the crop.
  Both ordinary replacement and ordinary removal still succeed.
- **AK and failures.** Copying the complete folder lost ownership.
  Measurement of either PDF raised `OutputError`, and the missing
  manifest repeat raised `ConfigError`. All preserved evidence without
  dispatch. In independent roots same-source measurement and survey
  retained the report for free. Explicit measurement overwrite followed
  by a run used one request. A missing manifest alone regenerated for
  free. Switching through measurement or survey withdrew owned HTML,
  left no stale pages or record on load and kept protected evidence.
  Forced failure and cancellation after B's JPEGs and manifest left
  B's completed record and no HTML. Both rebuilt for free.
- **Ownership and schema controls.** Inserted HTML after the group check
  and during the first JPEG write, including a missing JPEG. No image
  changed. Checked a hard-linked or substituted second JPEG, unrecognized
  manifest, unrelated files, linked HTML, denied removal and a directory
  link inserted after preflight. No unrelated target changed. A UTF-16
  proposal hid stale results and blocked reuse before dispatch. Restoring
  the proposal preserved protected files. A valid edit invalidated stale
  results, survived estimation and regenerated the report as edited.
- **Regression controls.** All 17 Z, AA and AF observations matched
  before and after. Six cancellations and eight preparation failures
  covered unchanged settings, neighbors, language, styles, instructions,
  supplied schema, survey and rotation. No stale document or domain.
  Compatible resumes sent nothing. Each partial run restored one missing
  page in one request. Only unchanged break settings kept the first
  judgment. With verification and French translation across seven stages,
  Opus 5.5, Astra and Gemini 4 Neon each gave 20 simulated receipts,
  USD 0.480, 0.960 and 0.360 respectively. With a protected report and
  missing manifest, then on regeneration, the ledger stayed identical
  and no requests were added. Unselected result markers were unchanged.
- **Repository checks.** Ran both pytest commands above verbatim with
  the same paid, replay and recovery exclusions. Final focused exit 1,
  35 passed, one failed and nine warnings in 45.18 seconds. All report
  tests passed. Independently reproduced the existing temporary file
  expectation above. Both damaged outputs were repaired with warnings
  and reloaded correctly. The untracked file survived. Final wider exit
  1, 671 passed, 24 failed and 34 warnings in 125.03 seconds. Sorted
  failure IDs matched the DEV-026 baseline and the earlier run
  of 125.61 seconds. No new failed tests.
- Ran `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --no-cache --check` on both changed sources,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`.
  All passed with 100% docstring coverage. `.venv/bin/python -B -c`
  using `find_spec` and `Path.samefile` confirmed the installed current,
  images, extraction, runner and files modules. Checked
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs` on the
  plan and state and `git diff --check`.
- **Limits and resumption.** Use a separate folder to keep both reports.
  No repair of previously mixed evidence. Only the normal report name
  is known. A required crop conflict can surface after provider work.
  One writer per folder. No power-loss, native Windows or Python 3.14
  checks. No live calls, obscured content recovery, private PDFs or saved
  runs. No test, issue report or other role's artifact edits. Preserve
  frame 1 and pause for DEV-027 only. Suggested commit
  `fix(report): preserve linked images when HTML cannot be withdrawn`.

#### Group 2 check and correction after group 4

- **Finding.** The user requested a major-only Developer recheck of group 2
  with corrections within approved intent. Reopened only DEV-024, I-13 and
  [F-043](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-043)
  in batch 13. When an authorized call filled a missing ordinary prerequisite,
  it could drop the ordinary report binding while leaving the HTML in place.
  A later run for a different PDF completed with the previous PDF's report
  still at the normal path. The approved outcomes, names and formal
  dispositions stand.
- **Assessment.** Started clean on `tz6/evals`, HEAD
  `04e7c1cb0d89e1a0fb3b73ebbb45a975a3a6d9e8`, source tree
  `f6ab85115c79caf11956575d3aab67a06b313b37`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan, state and
  locked style SHA-256 prefixes were `92677f5a8a74ebf5`, `82596f447a2f4de5`
  and `2095f01e0370fdf5`. Rechecked the assignment, handoff, recovery,
  scope, design, decisions, context, formal review and verification evidence.
  Read both issue reports in full. Reference digests match DEV-007. Used the repository root on macOS with Python 3.13.9,
  `PYTHONPATH=src .venv/bin/python -B -`, review A's dummy keys,
  disposable roots, loopback stand-ins and a socket guard. Used the approved
  1965 scan and synthetic PDFs. Stubbed the supplement as absent and
  prohibited replay. Used `git --no-optional-locks archive HEAD src/pydelity`
  in temporary storage for independent baseline comparisons.
- **Coverage.** Started with the earlier fixes, including the linked
  report images, ledger aliases, supplied schema reads and folder proofs.
  Reviewed the effect of later changes to publication, suspension and
  accounting. Followed snapshot and grant checks through workers, transport
  and rendering (DEV-002 and DEV-020), input collisions and temporary writes
  (DEV-021 and DEV-022), proposal provenance and revalidation (DEV-004
  and DEV-025), and asset ownership through withdrawal and regeneration
  (DEV-023 and DEV-024). The gap was a shared writer updating an ordinary
  binding from a call with a different selected result.
- **Reproduction.** Complete A at the root. Remove only its facts or
  survey. Run A again in the simulated digest folder. Both repairs
  discarded the ordinary report entry while its original HTML survived
  two completed ordinary reruns. Independently removed the survey from
  a document-only run, used standalone extraction with a configured
  digest, measured a one-page B and ran B. Load returned B while the
  HTML and JPEG still belonged to A. Ordinary repair and an intact root
  switched correctly. Estimates changed no files.
- **Related cost failure.** Start with complete ordinary and simulated
  digest results for A. Remove the ordinary survey and remove or corrupt
  the ordinary facts. Change the survey instructions in the digest run.
  At HEAD both calls paid the stand-in for a new survey then failed with
  `FileNotFoundError` when publishing it at the root. The intact child
  measurements had allowed dispatch. The writer assumed the presence of
  a facts entry proved the measurements were available. Removing both
  copies of the measurements instead forced a fresh successful measurement.
- **Correction.** In `src/pydelity/pipeline/current.py`, retain asset
  hashes for both bindings and check the root report for input conflicts
  when a missing prerequisite may displace it. Withdraw the invalidated
  HTML using its own index, file identity, link count and exact bytes
  before replacing the neutral input. Keep normal reads confined to the
  selected result and shared inputs. No discovery of other reports or
  following their links. Fill a vacant survey path only against matching
  published measurements, using the existing comparison that ignores
  measurement time. If they are unavailable the selected result can still
  keep its survey. No new public name, file format or permission setting.
- **Discriminating controls.** An initial attempt skipped sharing whenever
  a report existed. It protected the report but cost a second survey after
  a budget stop and after losing the ordinary survey. Replaced that
  approach. A fresh root, prior measurement and budget stop each used one
  survey across both modes. After losing the ordinary survey its repair
  used one survey and ordinary resume sent nothing. Missing or damaged
  root measurements with a valid child now took one request total over
  two changed-instruction calls. Both runs completed. A 90-degree
  replacement followed by preparation failure hid the old pages only
  in the affected results. An intact ordinary run kept both pages,
  its index and HTML. Repeats sent nothing.
- **Ownership and interruption.** At the neutral rename the displaced
  report and its entry were absent, including on forced failure before
  rename and interruption just after. Denied removal preserved the old
  binding. Edited, replaced with identical bytes, linked, unindexed,
  unowned and conflicting HTML survived along with its images through B
  and a free repeat. An input at the report path and a symlink stopped
  before writes or requests. A different PDF's child left the ordinary
  report intact. After standalone survey of B, failure and cancellation
  between its manifest and HTML left only B's completed record and
  verified images, with no HTML. Both retries rebuilt for free without
  changing A's child. Only the ordinary unprotected obsolete crop was
  removed. Related images, lookalikes and protected crops survived.
- **Other controls.** All 17 Z, AA and AF results matched at entry and
  after each of the three source revisions. Six public cancellations,
  eight preparation failures and three partial resumes covered matching
  settings, language, styles, neighbors, schema, instructions, survey,
  rotation and break rules. Estimates preserved all bytes. Compatible
  resumes were free. Each missing page took one request. Only unchanged
  break rules retained the first verdict. R, S and U resumed with four
  requests for changed turns and zero for unchanged turns. T, W, X and
  X2 retained matching evidence, including all three variants for 36
  texts. Repeated X with a persistent stand-in per case after changing
  servers also changed upload metadata. The four interrupted child cases
  withheld old pages and retained the ordinary index and HTML.
- **Inputs and edits.** Twenty mismatched grants across sync and async
  calls failed before output or requests. Direct denial, gated load,
  linked recovered schemas and AC input aliases passed. Check A requested
  a fresh proposal. B stopped twice without requests. G used the accepted
  correction after interruption with no requests. H kept a supplied
  snapshot independent. A real edit survived a PDF switch refusal and
  was mapped only for its own PDF. Reordering keys or restoring valid
  content reused the results for free. Escaped duplicate keys and UTF-16
  blocked use. Changing the proposal during the domain rename hid both
  paired files, notes and HTML. Replanning took two requests, repeat zero.
- **Transport and accounting.** With verification and French translation,
  swapped the selected path for a different two-page PDF immediately
  after acquisition. Checked attachment and upload hashes, saved identity,
  manifest, image hashes, links and reload. Each provider used one
  original upload across both modes. Each ordinary run and simulated
  digest run after survey loss recorded 20 responses across seven steps.
  Each response used 3,000 input and 600 output tokens and zero cached
  tokens. All 40 receipts per provider had distinct attempt IDs and the
  totals reconciled. Both repeats and missing-manifest repair added zero
  requests. Simulated USD for ordinary and digest calls respectively.

  | Model           | Estimate            | Recorded      |
  | --------------- | ------------------- | ------------- |
  | Claude Opus 5.5 | 3.392022 / 3.489502 | 0.480 / 0.480 |
  | GPT-6.3 Astra   | 7.766220 / 8.249820 | 0.960 / 0.960 |
  | Gemini 4 Neon   | 2.064660 / 2.079180 | 0.360 / 0.360 |

- **Existing checks.** Ran the two pytest commands in DEV-024 above
  verbatim with the same exclusions. Focused exit 1, 35 passed, one
  failed and nine warnings in 45.46 seconds. All report tests passed.
  The runner assertion still expects removal by temporary suffix alone.
  Repeated directly against HEAD and the correction. Both repaired the
  facts and survey, reloaded correctly, warned once for facts and twice
  for survey and preserved the untracked file. A recorded interrupted
  write was removed on retry while a byte-identical lookalike survived.
  The wider run exited 1 at entry and after correction with identical
  sorted failure IDs, 656 passed, 39 failed and 42 warnings in 126.41 and
  126.87 seconds. The baseline failures remain open.
- **Engineering.** Passed `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --no-cache --check src/pydelity/pipeline/current.py`,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  with a disposable badge and 100% coverage. Confirmed nine checkout
  imports using `.venv/bin/python -B -c`, `find_spec` and `Path.samefile`.
  `git --no-optional-locks diff HEAD -- src/pydelity | shasum -a 256` gave
  `17167a98eea8967b9cf3a1ee9e65fd9b81dcabd656911dbbd4c5d501d67ef213`.
  Checked `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs`
  on the plan and state and `git --no-optional-locks diff --check`.
- **Limits and resumption.** No further major issue established in group 2.
  Missing ownership proof still prevents retirement of an already orphaned
  report. One writer per root. No power loss, native Windows or Python 3.14
  checks. No live calls, actual charges, obscured content recovery, private
  PDF or saved run changes. Preserved the Git index, style edits, reports,
  tests and other roles' evidence. Restored DEV-024 to `DONE`. No assignment
  gate reached. Preserve frame 1, all prior controls and the pause before
  DEV-037. Suggested commit
  `fix(pipeline): protect reports and survey reuse during shared input repair`.

#### Fourth group 2 check and correction

- **Scope.** The user requested a major-only Developer recheck and fixes.
  Reopened only DEV-024 for I-13 and
  [F-043](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-043)
  under AC-028 and AC-034.
  The [first check](#group-2-check-and-correction-after-group-4) covered
  shared repairs with published HTML. The
  [second check](#second-group-2-check-and-correction) covered interrupted
  surveys and the [third](#third-group-2-check-and-correction) covered
  moved schemas. The remaining question was whether a verified rename
  still identified the file after a different operation saved the index
  before the result was published.
- **Inputs.** Clean `tz6/evals` at `c925f0958c768cf032b7997b88cd6831da220542`,
  source tree `00d7bf3d3bcf826fd2b45b5fa62382842825e112`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. Source changes since
  `8784a9f` matched the third check. Entry plan, state and locked style
  SHA-256 prefixes `f971f6f0b6623958`, `3a90f03c6a853a05`, `2095f01e0370fdf5`.
  The scope, design, decisions, context, review, verification and both
  issue reports retained their DEV-007 hashes. Rechecked design lines
  183–252 and 988–1026, AK and both I-13 accounts.
  From the repository root on macOS and Python 3.13.9, used
  `PYTHONPATH=src .venv/bin/python -B -` with `.venv/bin/python -B -c`
  children, the approved 1965 scan, a synthetic one-page PDF, review A's
  local providers, dummy keys, disposable roots and loopback-only sockets.
  Stubbed the supplement as absent and blocked replay.
- **Wrong document.** Exit with `os._exit(67)` after renaming A's HTML
  and before committing its index. Remove the upload cache and change
  the survey instructions in the simulated authorized call for A.
  Exit with code 68 before renaming the replacement upload cache.
  Measuring A cleaned the recorded temporary file. Measuring B then
  running B twice left A's HTML and JPEG at the usual paths. Both runs
  matched `load` for B. Skipping the cleanup, using a different PDF for
  the interrupted upload or starting with committed HTML avoided the
  defect. Independently interrupted A's report at a budget stop. A
  standalone survey then uploaded successfully and received HTTP 400.
  A subsequent full run of B also left A's HTML and image. A successful
  survey or an immediate switch published B correctly.
- **Shared repairs and reuse.** After the report rename, remove A's
  survey and run `aextract` with a matching configured grant and a
  90-degree replacement survey. Ordinary inspection hid the old pages
  and record. The interrupted HTML survived at the normal path, unlike
  published HTML. Separately, interrupt a reviewed survey before its
  index commit, then interrupt an upload and measure A as above.
  Estimate planned a survey. Resume repeated the survey and verification
  before the two pages. Without cleanup only the pages ran.
- **Cause and correction.** In `src/pydelity/pipeline/current.py`,
  binding consumed the rename proof in memory. Upload and cleanup
  writes copied that change into the still unpublished index. File
  ownership alone cannot authorize HTML retirement or identify which
  survey reached its destination. Retain the checked temporary paths
  for this call. Ownership updates keep the corresponding original
  records until the result index commits. A shared repair now checks
  input conflicts for pending HTML and validates its completed rename
  against the ordinary binding at withdrawal. The only additional
  destination checked for retirement is the root report. No new
  permission, public name, file format or result visibility.
- **Results.** Both PDF switches now publish B with its own images.
  Measurement withdrew the proven stale HTML. All repeats were free.
  A shared repair withdrew it before the survey rename, including on
  failure before rename and interruption just after. Unlink refusal
  kept the proof intact. A healthy root kept both pages and its HTML.
  A cut before HTML rename left the temporary file for ordinary cleanup.
  The interrupted survey and review now survive cleanup. Estimate and
  resume need only extraction. Changing instructions still repeats both.
  Repeated the five earlier survey exit controls with intact, missing
  or damaged measurements, direct denial and missing uploads.
- **Protection.** Edited, identical substitute, hard-linked, untracked
  and conflicting reports retained their images through the switch.
  An input at the report path or a symlink blocked changes and requests.
  A different PDF's child left the ordinary report alone. Checked loss
  of proof and substitutions after saving upload metadata and during
  withdrawal. Only proven HTML was replaced. Clearing the test collision
  allowed free regeneration. Corrected a probe variable that shadowed
  the socket guard and repeated all five cases with explicit upload 200
  and model 400 checks. Cancellation and failure between images and
  HTML each left B's record, no HTML and a free retry.
- **Neighboring paths.** All 17 Z, AA and AF observations matched before
  and after the source change. R, S, U, T, W and X preserved matching
  pages, breaks, edits and text variants. Unchanged turns resumed for
  free and changed turns required four requests. AD retained the opened
  source through four path swaps and released 12 snapshots. CLI notices,
  20 grant mismatches, direct denial, input aliases, cleanup of only the
  recorded file, crop protection and A, B, G and H passed. The moved
  proposal was rejected without requests or writes. Editing during pair
  replacement hid the pair and HTML. Replanning took two requests, then
  zero. Each provider used one original upload through a swap, survey
  interruption, verification, French translation and both modes. Checked
  manifests, images, HTML, reload and distinct receipts. Each provider
  recorded 20 responses then 18 more at 3,000 input and 600 output tokens
  apiece and zero cached. Final simulated totals were USD 0.912 for
  Claude Opus 5.5, 1.824 for GPT-6.3 Astra and 0.684 for Gemini 4 Neon.
  Repeats and manifest repair needed no requests.
- **Existing checks.** Repeated both pytest commands in DEV-024 above
  and the focused DEV-002 command with the same offline exclusions.
  Each exited 1 before and after. Sorted failing node IDs matched in
  every pair. The wider suite had 656 passes, 39 failures and 42
  warnings in 127.56 and 131.57 seconds. Report, runner and file checks
  had 35 passes, one failure and nine warnings in 46.91 and 49.33 seconds.
  All report tests passed. The runner still expects removal by suffix.
  The direct check repaired damaged facts and survey and preserved the
  untracked file. PDF and survey checks had 21 passes, two failures
  and five warnings in 25.48 and 29.79 seconds. The existing diagnostic
  assertions at `test_survey.py:268,702` remain open.
- **Engineering.** Passed `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --no-cache --check src/pydelity/pipeline/current.py`,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  at 100% with a disposable badge. Confirmed 12 checkout imports with
  `.venv/bin/python -B -c`, `find_spec` and `Path.samefile`.
  `git --no-optional-locks diff HEAD -- src/pydelity | shasum -a 256`
  gave `4f61d5af87dca33fbb4e5a691ca80d81735af5a400d338e504e052bdd74d450a`.
  Checked `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs`
  on the plan and state and `git --no-optional-locks diff --check`.
- **Limits and resumption.** A report already missing ownership proof
  remains protected. One writer per root. No power loss, native Windows
  or Python 3.14 coverage. No further major issue established in group 2.
  No live calls, actual charges, obscured content recovery or changes
  to private PDFs, saved runs, tests, issue reports, other roles' evidence,
  user style or Git index. Restored DEV-024 to `DONE`. Keep frame 1, all
  mappings and controls, and the pause before DEV-037. No assignment
  gate reached. Suggested commit
  `fix(pipeline): preserve interrupted saves through upload and cleanup`.

---

### DEV-025 — Recheck editable schema bytes through publication

`Status`: `DONE` `Depends On`: `DEV-004, DEV-024` `Acceptance`:
`AC-017, AC-021, AC-028, AC-034`

Batch 13 · I-14, I-45

**Goal**

Use one strict schema parser and canonical comparison at selection, estimate,
dependent dispatch, publication, load and presentation.

**Affected Area**

`proposing/validators.py`, `proposing/domain_schema.py`, `pipeline/current.py`,
`projecting/projection.py` and result/report construction.

**Expected Outcome**

Require valid UTF-8, distinct decoded member names and consistent schema
validation. Formatting and object-key order are immaterial. A meaningful edit
stops stale dispatch, survives intact and hides affected notes, pair and report.
Replan against the edit before continuing. Preserve the independent supplied
source.

**Self-Check**

Run `proposing/test_validators.py`, `proposing/test_domain_schema.py`. Inject
edits before mapping, between windows, during each pair write and before return.
Compare duplicate and escaped keys, UTF-16, reformatting and a real change.
Check estimate, sends, returned result, load, HTML and subsequent reuse.

**Developer results for the approved revision**

- Completed I-14 and I-45, the user rework in DEV-025. Both validated
  at P2. All four steps in batch 13 are done. Seven of 32 formal findings
  and 15 of 77 primary catalogue entries have their assigned corrections.
  No additional formal finding here. Reviewer retains disposition. Twelve
  of 62 steps are done including the two carried forward. Keep recovery
  frame 1 open and pause before DEV-005. No plan revision or new public name.
- Assessed at the repository root on macOS with Python 3.13.9. Clean HEAD
  `7e420bf91806f984539451180f94ce360e63dc69` included the recorded DEV-024
  source diff from `bd129e6`. SHA-256 of `git diff HEAD -- src/pydelity`
  after this step is
  `e045607188d6c201cad15a8a2083c84067d11a1c7e6cc0b0ae353d118accc34f`.
  Scope, design, decisions, context, review, verification and both issue
  reports matched the DEV-007 hashes. Reconciled AC-017, AC-021, AC-028
  and AC-034, design lines 988–1001, review G,
  [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001),
  [F-014](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-014),
  [F-015](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-015),
  `artifacts/issues_to_fix.md` lines 574–588 and 659–677 and
  `artifacts/issues_validation.md` lines 727–746 and 785–799.
- Ran `PYTHONPATH=src .venv/bin/python -B -` at the root with review A's
  loopback providers, dummy keys, external connections blocked, replay
  disabled, temporary outputs, `irs_form_1040a_1965_scan.pdf` and synthetic
  inputs. For simulated permission checks used blank pages and a stub
  returning no supplemental view. Compared file identities, hashes,
  publication links, request roles, estimate, result, `load` and HTML.
  No live calls, charges or recovery of obscured content.
- **I-45.** At HEAD raw JSON decoding accepted UTF-16 with and without
  a byte order mark, UTF-32 and duplicate nested keys, including an
  escaped equivalent of `text` followed by the original. Reload returned
  the completed record, notes, domain and coverage. Estimate and execution
  rejected the files. Overflow and an oversized integer raised `ValueError`.
  Restored a good publication before each edit. All ten invalid variants,
  including malformed JSON, an unsupported keyword and an unpaired
  surrogate, now hide those results. Estimate and execution raise
  `ConfigError` without sending or changing the edit. Reads preserve
  files. Execution withdrew the proven old report. Reordering keys and
  restoring valid UTF-8 both allowed reuse at zero cost. A valid change
  to the description hid the old results and gave a positive estimate.
- **I-14.** At HEAD the call kept using its selected schema after an edit.
  All seven injections returned stale completed results with one mapper
  and one projector request. Reload hid them. The last edit also left
  stale HTML. Repeated with the same injections. A change before mapping
  now sends nothing. Renaming `text` to `heading` or changing only the
  description at projection entry, and editing just after the notes
  rename, stop after the mapper. Editing after either pair rename or at
  the final summary retains both charges. All seven preserve the edit,
  raise `ConfigError` and leave a failed record without stale results or
  HTML. Retrying the rename and description changes remapped and projected
  with two requests at USD 0.048 in the simulation. Result matched reload
  and the next repeat was free.
- **Dispatch and presentation.** With two windows and concurrency one,
  an edit after the first saved answer stopped the next window or its
  pending verifier. Replanning used one mapper and two projectors.
  Editing inside reservation prevented dispatch. An edit before mapping
  review stopped the verifier. Reordering keys allowed both windows.
  A separate supplied file remained independent. Explicit selection of
  the editable file caught an edit after the mapper. Also injected deletion,
  invalid bytes, replacement and late changes during `propose_schema`,
  `aproject`, result construction, report return and report and pair
  index saves. No stale return or publication. Reversion reused matching
  answers. An edit during load or estimate hid the result or stopped
  the estimate without writing the index.
- **Ownership and interruption.** Additional probes found missing or
  inconsistent links from notes could allow stale reload. Both now
  withhold the result and replan. Restoring identical content in a new
  file no longer triggers an unnecessary replacement. Deliberate overwrite
  reaching schema replaced unchanged invalid and edited inputs and stopped
  for two intervening changes. Kept cancellation after the proposal rename
  by recording the new expectation at that rename. Forced interrupts after
  review, before and after rename and before the index save all resumed
  with the kept correction and no requests. Concurrent edits preserved
  `CancelledError` and interrupted status or `OSError` and failed status.
  Ordinary conflicts raised `ConfigError`. The next schema call used
  the mapper and verifier. Restricted withdrawal to proven ownership
  after a transplanted index exposed unsafe cleanup. All 16 permission
  and provenance cases and four alias denials passed.
- **Regression controls.** AD, Z, AA, AF, T, W, R, S and U matched all
  93 baseline observations, including
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12. Repeated 20 grant mismatches, veto, CLI switches, neutral
  reuse, gated load, separated reports and cleanup controls. Simulated
  survey and proposal HTTP 400 responses each stopped after one rejection
  with no private marker in diagnostics or saved results. The proposal
  retry reused the document and sent only proposer and projector.
- **Cost comparison.** After schema-only preparation, changed the
  description with recovery off and `max_cost` USD 500. Each estimate
  allowed three schema and three projection requests. Actual simulated
  responses were one mapper and one projector, each with 3,000 input and
  600 output tokens. One mapping PDF, no separate images, cache reads,
  cache writes or retries. Ledger sums equaled run cost. Holding amounts
  returned to zero. Reordering was free. An edit during reservation sent
  nothing and left each ledger unchanged. All amounts below are in USD.

| Model | Estimate | Mapper and projector holds | Ledger |
| ----- | -------- | -------------------------- | ------ |
| Claude Opus 5.5 | 0.229921 | 2.662055, 2.597690 | 0.048 |
| GPT-6.2 Astra | 0.459842 | 5.28843, 5.19538 | 0.096 |
| Gemini 4 Neon | 0.155715 | 1.941249, 1.942614 | 0.036 |

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  tests/pydelity/proposing/test_validators.py \
  tests/pydelity/proposing/test_domain_schema.py \
  tests/pydelity/projecting/test_projection.py \
  tests/pydelity/providers/test_ledger_model.py \
  tests/pydelity/report/test_html.py \
  tests/pydelity/pipeline/test_runner.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

- **Repository checks.** Focused suite exited 1 with 142 passes, three
  failures and 29 warnings in 47.95 seconds. The two provider diagnostic
  expectations and the untracked temporary file expectation persisted.
  The direct checks above confirmed redaction and repair of tracked facts
  and survey while preserving an untracked file. The wider suite exited
  1 with 673 passes, 22 failures and 34 warnings in 130.80 seconds.
  The failed test IDs matched DEV-024 with no additions or removals,
  comprising 17 diagnostic assertions, two radio cases and three untracked
  file cases. Retained live, replay and recovery exclusions. The DEV-025
  self-check passed. Tester retains formal verification.
- `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on the six changed sources,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed with 100% docstring coverage. `.venv/bin/python -B -c` using
  `find_spec` and `Path.samefile` verified all six installed sources.
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs` on
  plan and state and `git diff --check` passed.

**Implementation Notes**

- Under `src/pydelity/`, `proposing/validators.py` shares strict UTF-8
  decoding, duplicate decoded name detection and schema checks between
  selection and comparison. Reject values that cannot form finite UTF-8
  JSON. Kept diagnostic serialization independent of the prompt renderer
  to avoid an import cycle. `proposing/domain_schema.py` tracks the
  selected editable content or expected absence. Preserve independent
  supplied snapshots, known proposal warnings and deliberate overwrite.
  Skip rewriting an equivalent published proposal.
- `pipeline/current.py` keeps the expected digest in the call. Track
  malformed bytes only to protect an explicit overwrite. Validate the
  notes against their embedded schema and dependency. Check the source
  around publication of notes, both domain and coverage files, their index
  and the report. `projecting/projection.py` rechecks each admitted
  window. `providers/ledger_model.py` checks schema and projection sends
  inside the hold for both streaming and ordinary requests, including
  retries and reviewers. `pipeline/runner.py` guards estimates, projection,
  standalone calls, reports, final return and reload. Withhold affected
  outputs, keep prior answers and charges, and preserve concurrent
  cancellation, budget stops and original failures.
- A meaningful edit requires a fresh plan on the next call. Reads can
  hide earlier results without changing files. Execution can withdraw
  owned HTML. Stale JSON can remain on disk outside the current results.
  Unproven files stay untouched. No public interface, persisted field,
  version, permission, pricing or spending rule changed. No migration.
  Rechecking costs local reads and parsing. It cannot recall requests
  already sent or prevent independent edits after the last check.
  Actual power loss was not tested. No private PDFs, saved runs, issue
  reports or other roles' artifacts changed. Suggested commit
  `fix: recheck editable schemas before dispatch and publication`.

**Correction for explicit local schema edits**

- The user continued to DEV-025. Completed the fourth repair from the
  [major-issue check](#major-issues-after-the-ledger-link-correction)
  under batch 13, I-14 and I-45 (P2), AC-017, AC-021, AC-028 and AC-034.
  No new formal finding, public name or plan revision. Twelve of 62 steps
  are done, including two carried forward. Seven of 32 formal findings
  and 15 of 77 primary catalogue entries have their assigned implementation.
  Reviewer retains disposition. Preserve frame 1. Pause before DEV-005.
- Started from clean `44193d3560831bda7a8eba4106afa065cc676c5a` on macOS,
  Python 3.13.9. The prior source diff from `f5fd24d` matched the recorded
  DEV-004 hash. SHA-256 of `git diff HEAD -- src/pydelity` after this repair
  is `88c32da783aeade26d0e29a34a349e59d471c50b9a54c9ecff487ef55a656da8`.
  Scope, design, decisions, context, formal review, verification and both
  reports matched the DEV-007 hashes. Rechecked design lines 988–1026,
  review G, [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001),
  [F-014](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-014) and
  [F-015](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-015),
  `artifacts/issues_to_fix.md` lines 574–588 and 659–677,
  `artifacts/issues_validation.md` lines 727–746 and 785–799 and the
  [reopened case](#corrections-required-before-proceeding).
- **Reproduction.** From the root ran `PYTHONPATH=src .venv/bin/python -B -`
  in review A's isolated fixture setup. Used `irs_form_1040a_1965_scan.pdf`,
  synthetic inputs, loopback providers, dummy keys, external connections
  blocked and temporary outputs. Disabled replay. For permission controls
  used synthetic pages and an absent supplemental view. Supplied
  `schema_proposed.json` directly, through `sub/..`, through an outside
  symlink or directly before renaming the folder. Repeated with a generated
  proposal and with an existing supplied file and no generation history.
  Before the fix the last three variants returned the completed record,
  notes, domain and coverage after a description edit in all six cases.
  The estimate was USD 0.229912. Malformed JSON left the same stale results
  and HTML despite `ConfigError` and zero sends. Direct selection hid stale
  results but left HTML without generation history. Two independent
  supplied snapshots remained current.
- **Cause and implementation.** Under `src/pydelity/`, selection recognized
  the resolved target, but `pipeline/current.py` omitted every explicit
  schema from the notes' local dependencies. Reload inferred locality
  from the original path spelling. Now persist the local canonical digest
  in the existing `dependencies` of `schema_notes.json` in `current.json`.
  For supplied notes use their existing `proposal_sha256` to bind the
  actual notes, choice of local file or independent snapshot, directory
  identity, PDF and permission. Check the proof and canonical content
  through dependent reads and at final load. Never open saved external
  paths. Older supplied results without proof are withheld until replanned.
  The proof cannot authorize implicit use or replacement of a schema.
- `pipeline/runner.py` identifies the rejected selection by its checked
  target. Withdraw dependent output only for verified prior local results.
  Keep the existing independent file and content checks on the HTML.
  The first correction also allowed cleanup based on ownership of the
  notes alone. A changed proposal owner then caused an index write during
  the DEV-004 negative control. Restricted cleanup to the original
  selection proof and repeated the complete control set successfully.
- `proposing/domain_schema.py` checks for the same name changing between
  a local file and an independent snapshot. Refresh the notes when the
  selected source changes. Moving the folder and reordering keys together
  initially triggered one projector request at an estimated USD 0.10778.
  For a canonical match retain the previously verified key order when
  rebuilding notes to preserve the exact projection prompt. Moving,
  changing aliases and switching a link in both directions now refresh
  the selection for zero requests even with reordered keys. A subsequent
  local edit affected only the results selected from that file.
- **Selection and recovery.** Repeated the ten cases. All eight local
  selections now hid the four stale results, preserved the document and
  edit and rejected bad input before sending. Confirmed the move also
  before the first rerun. Load and estimate preserved bytes, identities
  and modification times. Execution withdrew the proven HTML and all
  five affected index entries. A new valid description used one mapper
  and one projector. Result equaled reload, HTML contained the change
  and each repeat was free. Both independent selections stayed reusable.
  Removing the original external file or changing an unrelated local
  proposal did not invalidate the supplied snapshot.
- **Evidence and ownership.** Missing, altered and stripped dependencies
  or selection hashes hid results in five cases. The matching answers
  rebuilt them locally for zero requests. A copied tree authorized no
  cleanup. Rejected edits preserved changed, replaced, multiply linked
  and unowned HTML. Verified withdrawal with missing or damaged notes,
  implicit reselection, `propose_schema`, `project` and explicit overwrite.
  A temporary probe had shadowed the loopback socket function with HTML
  bytes. Renamed that probe variable and repeated all cases successfully.
- **I-45.** Ten invalid inputs each under implicit and aliased explicit
  selection. Duplicate `text`, the escaped equivalent, UTF-16 with and
  without a byte order mark, UTF-32, malformed JSON, an unsupported
  keyword, an unpaired surrogate, a 5,000-digit integer and overflow
  all hid stale results and blocked estimate and execution. No sends or
  changes to the edit. Restoring valid UTF-8 allowed free reuse.
- **I-14.** Injected edits through a supplied link before mapping, at
  projection entry (description or `text` to `heading`), after the notes,
  domain and coverage renames and at the final summary. All seven stopped
  with `ConfigError`, a failed record, intact edits and no stale results
  or HTML. With fresh inputs the first sent nothing, the next three sent
  only the mapper and the last three sent mapper and projector. Repeated
  all seven with a reusable projection answer. No projector send then.
  All retries used the edit and subsequent repeats were free.
- Repeated two-window dispatch, admission, verifier, cancellation and
  interruption controls, standalone returns, estimate, load, replacement
  and late report and pair saves. Kept the permitted first send and
  stopped the next window or review after an edit. All nine damaged or
  interrupted pair cases recovered for free. Repeated DEV-004's 36 input
  changes and 312 untrusted provenance cases, with zero sends or changes.
  The full DEV-004 control output matched. The 93 neighboring observations
  matched, including [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12. Repeated 20 permission mismatches, CLI, veto, neutral reuse
  and separated results. Survey and proposal HTTP 400 responses stopped
  after one rejection without disclosing the private diagnostic.
- **Cost.** Repeated the three-model comparison above for both implicit
  and explicitly linked local edits. Estimates, holds, counts and ledger
  sums matched the table. One mapper and one projector cost USD 0.048,
  0.096 and 0.036 respectively in simulation. Reordering cost zero.
  An edit inside reservation prevented dispatch, preserved each ledger
  and released every hold. Actual provider charges were zero.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  tests/pydelity/proposing/test_validators.py \
  tests/pydelity/proposing/test_domain_schema.py \
  tests/pydelity/projecting/test_projection.py \
  tests/pydelity/providers/test_ledger_model.py \
  tests/pydelity/report/test_html.py \
  tests/pydelity/pipeline/test_runner.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

- **Repository checks.** Focused exit 1 with 142 passes, three failures
  and 29 warnings in 45.08 seconds. The two diagnostic expectations
  and one untracked temporary file assertion also failed before tightening
  cleanup (43.57 seconds). Wider exit 1 with 673 passes, 22 failures and
  34 warnings in 125.61 seconds. Failed IDs matched DEV-004 exactly.
  The 17 diagnostic, two radio, two untracked temporary file and one
  upload cache expectations remain. Kept paid, replay and recovery
  exclusions. The step's direct checks passed. Tester retains formal
  verification after implementation.
- `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ty check src --output-format concise`,
  `.venv/bin/ruff format --check --no-cache` on the three changed sources
  and `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed with 100% docstring coverage. `.venv/bin/python -B -c` using
  `find_spec` and `Path.samefile` matched each working source. Checked
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs`
  on plan and state and `git diff --check`.
- **Limits.** No public interface, field, version, recovery permission,
  rate or consent change. No migration. Read-only inspection leaves old
  files on disk. Execution can withdraw only proven reports. Directory
  identity relies on filesystem support. Independent changes after the
  last check, native Windows and actual power loss remain untested.
  No live calls, recovery of obscured content, private PDF or existing
  run changes. Both issue reports, tests and other roles' artifacts
  remained unchanged. Suggested commit
  `fix: track explicit local schemas across aliases and folder renames`.

---

### DEV-005 — Record each dispatch and returned response durably

`Status`: `DONE` `Depends On`: `DEV-001, DEV-025` `Acceptance`:
`AC-024, AC-025, AC-026, AC-027, AC-028, AC-032, AC-034`

Batch 5 · I-74

**Goal**

Make admission, intent and settlement one serialized accounting protocol at the
configured root. Use independent receipts from the first new send.

**Affected Area**

`providers/ledger_model.py`, `costs/accounting.py`, `costs/ledger.py`,
`costs/pricing.py`, `costs/schemas.py`, `costs/budget.py` and root-path
protections.

**Expected Outcome**

After admission and reservation, durably register a unique attempt before
dispatch. No intent write means no send. Release the lock during transport.
Finalize reported usage inside the hold, including refusals and the last
cumulative partial stream. Append and sync one priced or unpriced row, then
durably swap intent for receipt. Retire only proven unsent or definitive
no-response attempts. On uncertain I/O stop sends pending reconciliation.
Release every hold.

**Self-Check**

Run `providers/test_ledger_model.py`, `costs/test_pricing.py`. AC with
concurrent stand-ins, range and fallback, a retry, partial streams and
cancellation. Fault before intent, before first ledger byte and at settlement.
Inspect sends, open IDs, receipts, rows, per-line Decimal totals and released
holds. Contrast priced zero, missing rates and no response.

**Developer results for the approved revision**

- The user continued to DEV-005. Batch 5, I-74 (P1), first part of
  [F-016](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-016).
  Thirteen of 62 steps are done including two carried forward. Seven of
  32 formal findings and 16 of 77 primary catalogue entries have their
  assigned implementation. The finding remains open. Keep I-05 for DEV-026,
  I-59 for DEV-027 and public reporting and budget integration for DEV-028.
  No plan revision or new approval names. Keep frame 1, STEPWISE, locked
  `tony`, AFTER_IMPLEMENTATION and FULL_DELIVERABLE. Pause before DEV-026.
- **Assessed inputs.** From the repository root, clean
  `46e76d24fd240a6a809d8eda0076ff37692ea631`, macOS, Python 3.13.9.
  `git diff 44193d3 HEAD -- src/pydelity` matched DEV-025. Scope, design,
  context, decisions, verification, review and both reports matched the
  DEV-007 digests. Rechecked the approved money contracts, design lines
  218–245, 746–856, 888–895, 939–946, 1130–1141 and 1174–1218, review
  experiment AC and the linked finding, `artifacts/issues_to_fix.md`
  lines 516–539
  and `artifacts/issues_validation.md` lines 668–687. SHA-256 of the
  tracked `git diff HEAD -- src/pydelity` for this step is
  `6372448a888db1c4ffb2507eb057bfa7979f61d923111486072e02f3d794504d`.
  The new, untracked `src/pydelity/costs/accounting.py` separately hashes to
  `f31838535463b7536a4cc0db18bdda91ecd5a50f194a7bb6541d62eb26cbd9ea`.
- **Cause and reproduction.** Ran `PYTHONPATH=src .venv/bin/python -B -`
  with temporary roots, dummy credentials, external connections blocked,
  loopback providers, `irs_form_1040a_1965_scan.pdf`, synthetic pages and
  in-memory doubles. Disabled replay. A returned response first acquired
  durable evidence in `append_entry`. Raising `ENOSPC` immediately before
  that call lost the entire USD 0.024 survey charge on restart. Raising
  after it left one row. Neither case identified an outstanding attempt.
  With `pages=1`, 3,000 input and 600 output tokens per response, both
  overrides USD 5,000 per million, survey and extractor each cost USD 18.
  Before the first extractor byte the old reader counted USD 18 with
  zero unpriced requests. Changing both rates to 0.01 and setting
  `max_cost=27` sent the extractor again. After the append the reader
  counted USD 36 and the cap stopped that send.
- **Implementation.** Under `src/pydelity/`, `costs/budget.py` uses the
  spend guard's lock with and without a cap. `costs/accounting.py` shares
  it for the checked updates to the root pair, offloads disk operations
  and finishes critical writes before propagating cancellation. The
  transport runs outside the lock. `providers/ledger_model.py` registers
  the intent inside the hold and rechecks the schema and destinations
  before dispatch. It records a returned response or refusal once and
  uses the last cumulative stream usage on close, even during cancellation.
  It retires proven unsent requests and definitive rejections without
  inventing rows. An ambiguous transport leaves its intent open. Failure
  to confirm a write stops further sends on that guard.
- `costs/schemas.py` requires a fresh `attempt_id` in every `LedgerEntry`.
  `costs/ledger.py` serializes the response once, checks the full append,
  syncs and reads it back. It returns the digest of the exact UTF-8 row
  without its terminator. Duplicate IDs fail. An uncertain tail stays
  intact. The independent `cost_state.json` has `open_attempts` with ID,
  run ID and step, ordered `receipts` adding `row_sha256` and `cost_usd`,
  and `history_gaps` (empty at this step). The writer syncs a temporary
  file, replaces it in the same directory, syncs the directory where
  supported and checks the result. No second usage, prompts or PDF data.
  `pipeline/current.py` protects both destinations and checks their
  versions independently. `pipeline/runner.py` checks the checkpoint at
  startup and load without mutating it during inspection.
- **After correction.** Repeated both append faults for survey and
  extractor. `OutputError` left the relevant ID open with zero or one
  complete matching row. Earlier receipts stayed intact. No repeat send
  in any of the four cases. The USD 36 case still stopped at the cap.
  In the before-byte case the estimate still showed USD 18 and
  `over_max_cost=False`, but dispatch refused the unresolved ID. An open
  attempt and a returned response with unknown price remain distinct.
- **Concurrency and cancellation.** Eight simultaneous page wrappers
  sharing a guard returned identical usage in reverse order. Eight
  distinct IDs, eight matching receipts, USD 0.192, holds from USD 0.16
  to zero. With two USD 0.025 holds against 0.05, the first two responses
  cost 0.024 each. A third was denied. In a mixed failure check an
  admission refusal initially prevented another live response from
  settling. Separated that check from write failure. Now one ambiguous
  call and one successful call leave one open ID and one receipt. The
  third never sends. If the first becomes ambiguous during registration
  of the second, the unsent second intent retires. Both request paths
  retain an ID for an SDK client status originating inside an open stream.
- Closed streams, cancellation and interruption by HTTP 503 used the
  final 201 input and 23 output tokens once (USD 0.001264) after an
  earlier 118 and 11. Unknown returned model stayed null. Empty interrupted
  streams, HTTP 408, 503, connection loss and cancellation without
  a response left an open ID and no charge. HTTP 400 and 429 before
  response retired the intent. Repeated cancellation during registration,
  waiting to settle, writing and after dispatch left respectively no
  attempt, one receipt, one receipt and one open attempt. All holds
  released. The range retry kept ordinals 1 and 2. Verifier and mapper
  targets each started at 1.
- **Storage and path failures.** Thirteen injections covered file sync,
  replacement, a silent no-write and directory sync for intent and receipt,
  zero bytes, an 80-byte partial row, ledger sync, post-append failure
  and failure after receipt replacement. Four intent failures sent
  nothing. The remaining nine sent once. No second send, byte change on
  blocked retry, leaked diagnostic or retained hold. Already replaced
  receipts survived. Checked 15 collisions and invalid inputs across run
  and estimate with both overwrite values. All 60 rejected before writes
  or sends. Eight late changes included links, substituted checkpoint
  or temporary file and an edit in the hold. Replacements stayed intact,
  with zero sends before dispatch and at most the original send afterward.
- **Costs and outputs.** Reused `costs/pricing.py` unchanged. Ordinary,
  uncapped and refused responses each recorded USD 0.024. An explicit
  override of zero retained `config`. An unknown returned model had
  null cost and source. With 175,000 reads, 80,000 writes, 1,111 output
  tokens and 272,000 or 272,001 total input, Astra recorded USD 1.050440
  and 2.078676. A different requested model still used the returned Astra
  price without an override. Gemini recorded USD 0.018. No historical
  repricing. Three failed uploads and inline fallback produced one receipt.
  HTTP 429, 429, 200 produced one receipt. HTTP 400 produced none.
- With review, low effort and French translation, all seven stages
  together produced 20 responses and receipts per model. Per-row hashes,
  counts, Decimal sums and reloads agreed. In order of survey, extraction,
  page breaks, assembly, translation, schema and projection the Claude
  Opus 5.5 subtotals in USD were 0.048, 0.096, 0.048, 0.096, 0.096, 0.048
  and 0.048 (0.480). GPT-6.3-Astra doubled each (0.960). Gemini 4 Neon
  used three quarters of each (0.360). Unchanged repeats sent nothing.
  Survey and async extraction produced only the expected standalone
  outputs plus the checkpoint, one and three receipts, no run or report
  and free reuse. With a synthetic page and an absent supplement stub,
  ordinary, simulated authorized and ordinary runs shared one root pair
  with three, five and five receipts. Overwrite appended three rows with
  the preceding bytes unchanged. The neighboring control output matched
  DEV-025 after omitting the temporary badge path, including
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  tests/pydelity/providers/test_ledger_model.py tests/pydelity/costs/test_pricing.py \
  tests/pydelity/costs/test_budget.py tests/pydelity/pipeline/test_runner.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

- **Repository checks.** Refreshed the editable package for the new
  module with `uv sync --offline --locked --inexact --dry-run` then
  `uv sync --offline --locked --inexact`. No dependency or lock changes.
  Focused exit 1 with 57 passed, two failed and 27 warnings in 17.41 s.
  Both the provider diagnostic and temporary file assertions also failed
  in DEV-025. Wider exit 1 with 671 passed, 24 failed and 34 warnings
  in 128.47 s. The same 22 prior failed IDs remain (17 diagnostic, two
  radio, two untracked temporary file, one upload cache). Two new failures
  in `tests/pydelity/test_api.py` expect exact file lists without the
  approved checkpoint. Rechecked both paths directly as above. Flag
  both assertions for Tester at AFTER_IMPLEMENTATION. Paid calls,
  replay and the four listed recovery cases stayed excluded.
- `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ty check src --output-format concise`,
  `.venv/bin/ruff format --no-cache --check` on the seven changed sources
  and `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed with 100% docstring coverage. `.venv/bin/python -B -c` with
  `find_spec` and `Path.samefile` resolved all seven installed modules to
  the assessed sources. Checked `git diff --check`,
  `node .standards/bin/check.mjs` and `markdownlint-cli2 --no-globs` on
  plan and state.
- **Limits.** Older ledger rows without the required ID cannot be read.
  Use a fresh root for incompatible outputs. No migration or version,
  consent, pricing or permission change. Restart reconciliation, missing
  history and public uncertainty reporting remain pending. The design
  assumes one writer per root. No physical power-loss, native Windows
  directory sync or Python 3.14 check here. All amounts were simulated.
  No live calls or recovery of obscured content. Private inputs, existing
  runs, tests, both reports and other roles' artifacts remained unchanged.
  Suggested commit
  `fix: record model attempts before dispatch and settle usage durably`.

---

### DEV-026 — Reconcile ambiguous and torn appends once

`Status`: `DONE` `Depends On`: `DEV-005` `Acceptance`:
`AC-024, AC-025, AC-027, AC-028`

Batch 5 · I-05

The [third group 3 check](#third-group-3-check-and-correction) covers
a short fragment when another response is already missing.
The [fourth check](#fourth-group-3-check-and-correction) covers two
different fragments after the earlier loss was recorded.

**Goal**

Resolve the actual durable boundary on restart and before another append without
reissuing the request.

**Affected Area**

`costs/accounting.py`, `costs/ledger.py`, `providers/ledger_model.py` and
admission.

**Expected Outcome**

Match a single complete row to its open ID even without a newline. Sync it and
finish its receipt once. Keep unresolved attempts when no complete row exists.
Before tail repair preserve uncertainty durably, including an unattributed
fragment as a history gap. Preserve the valid prefix. Conflicting rows,
duplicate IDs and interior damage raise `OutputError`. No blind reappend.

**Self-Check**

Run `providers/test_ledger_model.py`. Inject zero-byte, mid-row, post-append,
sync and checkpoint failures in AC. Restart twice, inspect without mutation,
then append a distinct response. Assert one settlement or recorded uncertainty
and hard failure on each corruption control.

**Developer results for the approved revision**

- **Assignment.** The user continued group 3 with DEV-026 only. Batch 5,
  I-05 (P1), second primary case for
  [F-016](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-016).
  I-74 in DEV-005 remains a regression control. DEV-027 covers I-59.
  DEV-028 covers public accounting and the remaining admission checks.
  Reviewer retains disposition. No change of contract, names or order.
- **Assessed inputs.** Ran from the repository root on macOS, Python
  3.13.9, branch `tz6/evals`, HEAD
  `2bd3d64c007743c61fd0c0425d95d8f4897adaa5`. The `src` and `tests` trees
  matched the [report check](#major-report-issue-found-after-dev-005).
  Preserved the only incoming edits, this plan and state, with respective
  SHA-256 prefixes `417e3f1ba3b8b95e` and `cb2d339701ef1444`. Scope, design,
  context, decisions, verification, implementation review and the two
  issue reports matched the DEV-007 digests. Rechecked AC-024, AC-025,
  AC-027 and AC-028, design lines 776–855, review experiment AC and the
  finding, `artifacts/issues_to_fix.md` lines 298–311 and 516–539 and
  `artifacts/issues_validation.md` lines 466–481 and 668–687. Final
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `0f47fbb6ab8b58ed8bba90fae219bc091745ed0bdbf0d2192554db7b984aae08`.
- **Reproduction.** Used `PYTHONPATH=src .venv/bin/python -B -` with
  disposable roots, dummy keys, loopback stand-ins, external connections
  blocked, replay disabled, synthetic rows and the approved public scan
  `irs_form_1040a_1965_scan.pdf`. A copied result failed schema ownership,
  so generated each AC control independently. At the reviewed revision
  the next append discarded a torn row. On entry DEV-005 already blocked
  the next send, but only at the later receipt check. Cutting the tenth
  French run row to 35 bytes gave nine rows, USD 0.216 of 0.240, zero
  unpriced and a negative over-limit flag for Spanish at USD 100. Even
  a complete tenth row with its intent still open failed to resume.
  Inspection missed a row whose bytes disagreed with its receipt. A first
  80-byte cut blocked inspection. A complete first append followed by
  failure left one open ID beside the USD 0.024 response on restart.
- **Cause and correction.** The journal required a one-to-one receipt
  list before writing. The ledger and guard read the complete prefix
  without matching attempts. Under `src/pydelity/`, `costs/accounting.py`
  now matches unique IDs, run, step, exact row digest, amount and order.
  It inserts a matching response at its ledger position. An attempt stays
  open when its row is absent or incomplete. A torn row without an open match
  leaves a gap backed by the surviving ID, independent last receipt or
  fragment digest. Keep receipts as evidence, never as additional charges.
  The checkpoint contains no fragment bytes or second copy of usage.
- `costs/ledger.py` validates the writer's unfinished fields and checks
  for duplicate keys and IDs. A first fragment needs a complete ID in
  the independent checkpoint. Under the shared lock, check the pinned
  file, sync complete rows, atomically save and sync the checkpoint,
  recheck both destinations, then remove only the recognized fragment
  or add a missing LF and sync. Direct appends refuse an unfinished
  boundary. `pipeline/current.py` accepts the synchronized file version
  without adding a response for maintenance. No change to currentness,
  reports, result selection or permission.
- `pipeline/runner.py` completes interrupted writes before preparing
  outputs and defers cancellation through the operation. Load and
  estimate derive the same matches and gaps without writes.
  `costs/budget.py` uses the existing limit decision for unresolved
  spend with pending work. Live holds are already reserved. A previous
  uncertainty survives a grant or uncapped append. An abandoned request
  in the current run still stops new sends. `providers/ledger_model.py`
  already uses this journal for both request paths and needed no edit.
  Pricing, retry policy, provider boundaries and output versions remain
  unchanged.
- **AC and I-05.** The 35-byte cut now leaves the exact prefix, ten
  receipts, one gap and a null spend projection. Declining sent nothing.
  An explicit override added only two Spanish responses. Reload counted
  eleven rows, USD 0.264 and the gap persisted. French and Spanish had
  no pending work and needed no override. A new German translation did.
  With an intact final row missing LF, including with an open intent,
  USD 0.240 became 0.288 for twelve rows after those two requests. With
  5,000,000 input and 600 output tokens at USD 1 per million on Astra,
  intact and unseparated rows retained USD 5.0006. Removing 29 bytes
  left no complete row, one receipt and a gap. All three stopped under
  the USD 1 limit with zero sends. A first 35-byte fragment without
  a provable ID stayed untouched and raised `OutputError` per DEV-021.
- **Interruption controls.** After a survey, stopped one extractor before
  append, at zero, 35 or 95 bytes, after append, before LF, during ledger
  sync and before, after or during directory sync of receipt replacement.
  All ten sent once and released their holds. Two load and estimate
  passes preserved file hashes, identities and modification times. Two
  writable restarts sent nothing. Four cases retained USD 0.024 and an
  open ID, with a gap too for the short cut. Six retained two receipts
  and USD 0.048. A distinct page added one response and its repeat added
  none. Repeated I-74 at USD 18 per response. After lowering rates, both
  the USD 18 plus open attempt and the confirmed USD 36 stopped twice
  at USD 27 with no new sends.
- **Recovery controls.** Interrupted repair of two fragments and one
  unseparated response at seven points each, including ineffective
  replacement. All 21 retained proof before any tail change and converged
  on retry. Fourteen path changes, including links, edits, replacements
  and checkpoint swaps, failed safely. Two edits outside a bound session
  also failed. Repeated cancellation during checkpoint replacement waited
  for completion. The next measurement changed neither accounting file.
  Used the pipeline session and canonical temporary path to exercise
  replacement ownership. Without that session a simulated no-op rename
  in the helper probe left an unowned temporary file in the disposable
  root. No change to cleanup rules.
- **Parsing and ordering.** `.venv/bin/python -B -c` with six serialized
  rows and every interior byte cut after a good row initially exposed
  five failures within decimal values. Fixed the incomplete number check.
  All 2,486 cuts passed, including Unicode, escapes, cache fields, zero
  and null prices. A pending row between two receipts exposed an ordering
  error. All 16 open and settled combinations of four rows now reconcile
  in order. Sixteen cost and terminator combinations retained exact
  hashes and amounts. Matching restoration cleared the corresponding
  gap. All 32 conflicting identity, amount, digest, duplicate, malformed
  checkpoint, invalid line and interior damage cases gave `OutputError`
  without mutation. Four unsafe direct appends also failed unchanged.
- **Neighboring behavior.** Eight USD 0.025 holds plus USD 5.0006 of
  recovered spend admitted eight requests under USD 5.2006. A ninth
  was refused. Reverse settlement released every hold and gave USD
  5.1926. Another live response could settle after a peer became
  ambiguous. Canceled streams recorded the closing 201 input and 23
  output tokens once for USD 0.001264, including after receipt failure.
  An empty interruption kept one open ID. HTTP 400 retired its intent
  without recording the injected message. HTTP 429 then 200 gave one
  receipt. With verification and French translation the seven stages
  gave 20 receipts each for Opus 5.5, Astra and Gemini 4 Neon, USD 0.480,
  0.960 and 0.360. Restoring the final open receipt and LF reproduced
  the original bytes. Two unchanged runs per model sent nothing.
  CLI refusal exited 3 with no sends. For both complete variants the
  CLI added two responses and the ledger, reload and HTML agreed on
  USD 0.072 before display rounding.
- **Repository checks.** Ran both pytest commands under DEV-005 verbatim
  from the root. The wider selection before edits and on the final
  sources exited 1 with 671 passed, 24 failed and 34 warnings in 123.60
  and 123.84 seconds. Compared sorted failed node IDs. None added or
  removed. The same 17 diagnostic, two radio, two temporary file, one
  upload cache and two exact file list expectations remain for Tester.
  Focused exit 1 with 57 passed, two failed and 27 warnings in 18.70
  seconds. Both the provider error and temporary file failures are in
  that baseline. Retained the paid, replay and four recovery exclusions.
- `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/ruff format --no-cache --check` on the five changed sources
  passed. `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  via a temporary directory gave 100% coverage. `.venv/bin/python -B -c`
  using `find_spec` and `Path.samefile` confirmed the five installed
  modules and provider wrapper resolve to the working sources. Checked
  `git diff --check`, `node .standards/bin/check.mjs` and
  `markdownlint-cli2 --no-globs` on the plan and state.
- **Limits and resumption.** Removing a whole final row still gave
  USD 0.216 and no over-limit flag in AC, then `OutputError` before
  dispatch. Preserve this as the DEV-027 control. Full public reporting
  of incomplete subtotals remains for DEV-028. Single writer per root.
  No power-loss, native Windows or Python 3.14 check. All spend was
  simulated. No live calls, obscured content recovery, private PDF,
  saved run, test, issue report or other role's artifact changes.
  Suggested commit
  `fix(costs): reconcile interrupted ledger appends before dispatch`.

#### Third group 3 check and correction

- **Assignment.** The user requested a major-only check of group 3 and
  correction of confirmed issues before proceeding. Reopened DEV-026
  only for [F-016](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-016)
  (I-05, batch 5). I-74 and I-59 remain controls. The error occurred
  before tail repair. DEV-027 then preserved the wrong proof across
  restarts. No change to approved scope, assignments or formal status.
- **Inputs.** Repository root, macOS, Python 3.13.9, clean `tz6/evals`
  at `7e1882255054d26922357daa4cd1298fa9a40a83`. Source tree
  `d7dcc9740d9111cc3d25817b50a1da7567333163`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes `cab09b797cf3cbd7` and `648282a7e2eed27e`. The
  committed source diff matched the previous correction. Rechecked the
  12 group 3 steps, approved names, scope, context, decisions, design
  including lines 776–946 and 997–1026, verification, formal review and
  original reproductions. Both supplementary reports matched the prior
  check. See `artifacts/issues_to_fix.md` lines 298–311, 434–460 and
  516–539 and `artifacts/issues_validation.md` lines 466–481, 614–629
  and 668–687. Final `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `bb248700156c54658d759eec619613cbb9c64516c912606d7883e764a1863643`.
- **Before.** Ran `PYTHONPATH=src .venv/bin/python -B -` using the
  review A setup, temporary roots, dummy credentials, loopback stand-ins,
  external sockets blocked, replay disabled, synthetic pages and the
  approved `irs_form_1040a_1965_scan.pdf` fixture. Execute two standalone
  surveys, the second with overwrite. Save the ledger after each and
  the checkpoint after both. Restore just the first ledger. Start
  uncapped standalone extraction, sync 35 bytes of its actual returned
  row and raise `OSError`. Restore just the second checkpoint. Each
  response cost USD 18 with Opus 5.5 at USD 5,000 per million input and
  output tokens, 3,000 input and 600 output. At USD 0.01 per million
  with a USD 45 cap, the first run correctly stopped. It saved the
  survey ID as proof of the interrupted extraction. Restore only the
  second survey row. Load and estimate reported USD 36 with complete
  history. Five requests ran despite USD 54 of prior charges.
- **Correction.** In `costs/accounting.py` keep a short fragment
  separate from losses already recorded by the checkpoint or the
  trusted run. A newly truncated suffix can start with the next receipt
  after the last intact row. Keep that receipt's full row digest, the
  fragment length and its digest together in the existing `torn_row`
  proof string. Clear this gap only when the returned row matches the
  receipt and the recorded prefix. Keep an unattributable digest when
  no receipt qualifies. Preserve complete ID checks, sync order, literal
  ledger counts and missing amounts. Updated the warning comment in
  `pipeline/runner.py`. No new contract field, output, reader or stored
  fragment bytes.
- **Independent losses.** An initial prefix comparison still allowed
  four calls when two page extractions had identical first 35 bytes.
  Page one had already been reported missing, either in the saved
  checkpoint or the prior stopped run. Now both variants and cuts
  through the ID block spending after restoring only page one. The
  survey case and both repeated checkpoint restores stopped with
  zero sends, USD 36 confirmed, no missing survey and incomplete history.
  Load and estimate agreed without changing bytes, file identity or
  timestamps. The decision had a null projection. Both CLI refusals
  exited 3 and sent nothing. Explicit override added five responses,
  the HTML warning remained, identical reuse sent nothing and changed
  work required permission. Ten malformed proofs blocked load, estimate
  and execution without writes or sends.
- **Restoration.** The initial last-receipt comparison also left a
  false warning after a cut in row two of four. Selecting the next
  receipt in order fixed it. With all four back, USD 72 under USD 100
  allowed one projection and a free repeat. Exercised all 1,749 interior
  cuts in this synthetic ledger. Blocked 66 first-row cuts without a
  complete ID. The other 200 short and 1,483 identified cuts preserved
  the correct missing totals. Repeated reconciliation before and after
  trimming, then restored all rows. Every matching case cleared. Checked
  four missing newlines and 12 conflicting, duplicate or damaged inputs.
- **Accounting controls.** The original USD 5.0006 case under USD 1
  stopped twice with zero sends for intact, unterminated and torn rows.
  An unprovable first cut stayed untouched. Repeated failures before,
  during and after append, before receipt replacement and during directory
  sync. Confirmed rows settled once. A short unidentified fragment and
  open attempt stayed uncertain after a grant. Repeated the 12 I-59
  cases, both USD 27 paths, separate loss and restoration, switch of PDF,
  checkpoint failure and the 20 missing responses after each standalone
  withdrawal. Rechecked 625 receipt combinations, 23 rejected reorderings
  and 1,296 mixed histories through three restores and full settlement.
- **Reuse and consent.** Before and after a break review replacement,
  simulated interruption. The unpublished result remained hidden.
  Retry needed one verifier before rename and no calls after rename.
  A blank-page stub failed before any supplemental rendering. Corrected
  the probe to pass the digest in configuration and to count the shared
  neutral survey once. Three local attempts used one visible extraction.
  Ordinary selection added one separate extraction and repeated free.
  The three providers each gave 20 responses with review and translation.
  Equivalent measurement, refusal and reversion, missing-row warnings
  and exact restoration passed. Rechecked five concurrent admission
  cases, cancellation, limits, undisclosed growth, five chains, retained
  disagreements, CLI, AF and I-11. No other major issue reproduced.
- **Tests.** Ran the focused runner, provider ledger and budget command
  under DEV-027 before and after. Both exited 1 with 46 passed, 10 failed
  and 29 warnings in 15.55 and 14.81 seconds. Identical failed IDs.
  Repeated the DEV-033 wider command excluding paid tests, replay and
  obscured content recovery. Both runs exited 1 with 656 passed, 39
  failed and 42 warnings in 127.41 and 128.71 seconds. The failed IDs
  matched the previous check. The DEV-033 spending filter exited 0 with
  26 passed and 26 warnings in 9.00 seconds.
- **Checks.** Passed `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on both edited modules,
  `.venv/bin/ty check src --output-format concise`,
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  at 100%, and 12 checkout imports using `.venv/bin/python -B -c` with
  `find_spec` and `Path.samefile`. Checked assignments,
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs` on
  the plan and state, and `git diff --check`.
- **Limits and resumption.** If separate attempts have identical surviving
  prefixes and all evidence distinguishing them is lost, their histories
  can be indistinguishable. Unattributable gaps can require a consistent
  backup. One writer per root. No live calls, charges, replay, obscured
  content recovery, private PDFs, saved run changes, test or issue report
  edits, other role's artifact edits, physical power-loss, Windows or
  Python 3.14 checks. Keep frame 1 and pause before DEV-034. No formal
  disposition or commit. Suggested commit
  `fix(costs): distinguish torn responses from earlier missing rows`.

#### Fourth group 3 check and correction

- **Scope.** The user requested a major-only check and fixes before
  proceeding. Reviewed the 12 group 3 steps. Reopened and corrected
  DEV-026 only, [F-016](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-016),
  I-05, batch 5. Kept I-74 and I-59 as controls. No change to approved
  intent, assignments, names or formal disposition.
- **Inputs.** Repository root on macOS with Python 3.13.9. Clean
  `tz6/evals` at `2c04893a29cee2eb0c8b5378ca7e6a274c3b3d7a`,
  `src` tree `c2d611372f4e1802a176007276d55b6e70510fc5`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes `64f60dfbe1a59d68` and `cc210b1ba2d5d5a6`.
  Confirmed the previous source diff and rechecked the plan, decisions,
  context, scope, design including lines 776–946, verification, original
  reproductions, implementation review including lines 2558 onward and
  both issue reports. See `artifacts/issues_to_fix.md` lines 298–311,
  434–460 and 516–539 and `artifacts/issues_validation.md` lines 466–481,
  614–629 and 668–687. Final `git diff HEAD -- src/pydelity | shasum -a 256`
  gave `59e2ec8ae017c811c7bf948ebad9cc343e618ddbd4c7589e94ceed25d4d4a527`.
- **Reproduction.** Ran `PYTHONPATH=src .venv/bin/python -B -` with
  review A's setup, temporary roots, loopback stand-ins, external sockets
  blocked, dummy credentials, replay disabled, synthetic pages and the
  approved `irs_form_1040a_1965_scan.pdf`. Use the third check's Opus
  rates and token counts, one page at a time and zero extraction retries.
  Survey, then extract page one. Shorten its final ledger row to 105
  bytes or 55 bytes. Measure to checkpoint the loss and trim that row.
  Save the checkpoint. On page two, sync the first 35 bytes of its
  returned row and raise `OSError`. Restore the saved checkpoint.
  Each of the three responses cost USD 18. With rates reduced to USD
  0.01 per million and a USD 45 cap, the first run stopped. Restore
  just page one's row. In both cases load and estimate now treated
  USD 36 as complete and four more requests ran despite USD 54 in charges.
- **Correction.** The next receipt search skipped a missing row but
  could assign a receipt already held for an earlier torn row to another
  fragment. `costs/accounting.py` now checks the same attempt IDs and
  row digests when choosing a receipt and when recording missing rows.
  An identical cut can retain its receipt across interruption between
  checkpoint sync and truncation. A distinct cut without a remaining
  receipt keeps its own digest. Preserved sync order, literal row counts,
  exact restoration checks, public and stored formats and grant rules.
- **Results.** Corrected indentation in the temporary probe. Both
  cases now blocked with zero sends after restoring page one and after
  two further checkpoint restores. Load and estimate agreed without
  writes. The known subtotal was USD 36, with an incomplete warning
  in HTML and a null projection at the single limit decision. Both
  CLI refusals exited 3 without sending. An explicit override added
  four responses. Free reuse sent nothing. Changed work still stopped.
  With both receipts retained, interrupted repair after checkpoint
  sync left the original bytes and two distinct proofs. Restart trimmed
  the tail without changing those proofs. Returning either row alone
  left one missing USD 18 charge. Both returned rows restored USD 54
  exactly. USD 45 still blocked. USD 55 allowed three more requests
  and a free repeat.
- **Boundaries.** Checked 4,584 distinguishable pairs of cuts with
  the earlier receipt alone and again with both receipts. Repeated
  reconciliation before and after trimming and checked partial and
  full restoration. In that sample 36 pairs had identical bytes. In
  a separate sample all 35 identical prefixes with a surviving second
  intent or receipt stayed incomplete until the second row returned.
  Repeated the third check's 1,749 single cuts, four missing newlines,
  12 corruptions, malformed proofs, original USD 5.0006 against USD 1,
  zero-byte, short, identified and post-append failures, directory sync
  and checkpoint faults. Confirmed settlement once or persistent
  uncertainty. Rechecked 625 combinations, 23 order violations, 1,296
  mixed histories, all 12 I-59 cases and both standalone withdrawals.
- **Reuse and consent.** A copied root correctly failed proposal
  ownership checks. Used fresh roots for 16 one-page selections with
  changed survey instructions and changes across the later steps.
  Each estimate matched the spending question. Repeats were free.
  Rechecked five concurrent admission cases, cancellation, conditional
  growth, five chains, retained disagreements, AF, I-11 and CLI decisions.
  The break review needed one request on restart before rename and
  zero after. The blank-page stub failed before supplementary rendering.
  Three attempts reused one visible extraction. Ordinary selection
  added one separate extraction. With verification and translation,
  each provider returned 20 responses. Repeated equivalent measurements,
  refusal and reversion, missing charge warnings and restoration across
  all three. No other major issue reproduced.
- **Tests.** Repeated the DEV-027 runner, provider ledger and budget
  command with `--tb=line --show-capture=no` and four workers. Before
  and after, exit 1 with 46 passed, 10 failed and 29 warnings in 14.84
  and 18.48 seconds. Identical failed IDs. Ran the DEV-033 wider command
  excluding paid tests, replay and actual recovery. Exit 1 with 656
  passed, 39 failed and 42 warnings in 128.66 seconds. Same failed IDs
  as the third check. Reran those IDs with `--tb=line --show-capture=no`.
  All 39 failed again with 26 warnings in 11.39 seconds. Inspected
  estimates, file lists, diagnostics, control states and ownership
  expectations. The DEV-033 spending filter exited 0 with 26 passed
  and 26 warnings in 6.73 seconds.
- **Checks.** Passed `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache src/pydelity/costs/accounting.py`,
  `.venv/bin/ty check src --output-format concise`,
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src` at
  100% and 12 local imports with `.venv/bin/python -B -c`, `find_spec`
  and `Path.samefile`. Checked the assignment counts, `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on the plan and state and `git diff --check`.
- **Limits and resumption.** If the second cut is byte-for-byte
  identical and all independent evidence of the second attempt is
  lost, the surviving pair can also describe an interrupted repair of
  the first cut. An unattributed gap can require a consistent backup.
  One writer per root. No live calls, charges, replay, obscured content
  recovery, private PDFs, saved run changes, test or issue report edits,
  other roles' artifact changes, physical power-loss, Windows or Python
  3.14 checks. Preserve frame 1 and pause before DEV-034. No commit.
  Suggested commit `fix(costs): keep distinct torn responses separate on restore`.

---

### DEV-027 — Preserve proof of missing spend history

`Status`: `DONE` `Depends On`: `DEV-026` `Acceptance`:
`AC-025, AC-027, AC-028`

Batch 12 · I-59

Both partial restores in the [group 3 check](#major-issues-after-dev-033)
are corrected. The additional evidence follows the original results.
The [second check](#second-group-3-check-and-correction) also covers a
repeated checkpoint restore after refusal and overlapping losses.

**Goal**

Compare receipts, order and trustworthy selected-run evidence before any binding
or record can overwrite contrary totals.

**Affected Area**

`costs/accounting.py`, `costs/ledger.py`, `pipeline/runner.py` reconciliation,
`pipeline/current.py` and standalone startup.

**Expected Outcome**

Missing rows or checkpoint, orphan rows, shorter prefixes and count, subtotal or
unpriced shortfalls survive restart as gaps. Count intact rows once. Preserve
surviving proof before establishing a new boundary. No scans of another result
tree. Read-only calls derive the same result without repairs. A fresh empty root
is clean. Unreadable proof blocks writes.

**Self-Check**

Run `pipeline/test_runner.py`, `providers/test_ledger_model.py`. Remove a row,
tail, ledger or checkpoint only in simulated storage. Compare trusted and absent
run records, restored history and later higher totals. Check reordered receipts,
mixed modes, no-run standalone use and a change of binding. Only restoration or
matching proof clears the corresponding uncertainty.

**Developer results for the approved revision**

- **Assignment.** Group 3, DEV-027 only. I-59 is user rework in batch
  12, P2 after validation. The related
  [F-016](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-016)
  and its two primary cases in DEV-005 and DEV-026 remain controls.
  No new formal finding or contract change. Preserve frame 1, the
  STEPWISE pause and independent verification and review.
- **Inputs.** Repository root on macOS, Python 3.13.9, `tz6/evals`.
  Clean HEAD `e02b0b98e533529d98377c6e2aa520071f70d8e3`, `src` tree
  `0a53e54b65cf0a21c745aa81dc6dff858ed81f24`, `tests` tree
  `d491308ce053cc437ee51470c42d296182dedc99`. The incoming source diff
  matched the DEV-024 correction. Entry plan and state SHA-256 prefixes
  `40a0c41abb263337` and `822b5ee285e999ee`. Scope, design, context,
  decisions, verification, review and both issue reports matched DEV-007.
  Assessed AC-025, AC-027 and AC-028, design lines 185–253 and 776–855,
  review AC and the related finding, `artifacts/issues_to_fix.md` lines
  434–460 and `artifacts/issues_validation.md` lines 614–629. Final
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `7691ba01f354224aaa830af4658a1a144d561d1ee57c786b075a7ce4123a07b3`.
- **Reproduction.** Ran `PYTHONPATH=src .venv/bin/python -B -` from the
  root with review A's loopback stand-ins, dummy keys, external sockets
  blocked, replay disabled, disposable roots, synthetic pages and the
  approved `irs_form_1040a_1965_scan.pdf` fixture. Generated each result
  independently. A first synthetic proposal omitted `other_text` and
  retried twice. Supplying its required schema reproduced I-59 with
  one blank page, one text item, one projection window, pause and plain
  text off, `openai:gpt-6.2-astra`, 3,000 input and 600 output tokens
  each at USD 5,000 per million. Survey, extraction, schema and projection
  cost USD 18 each.
- **Before.** Remove the final complete line, change projection
  instructions, reduce both rates to USD 0.01 per million and set a
  USD 63 cap. Load and estimate gave USD 54 of 72, no gap and no
  over-limit decision. An empty or absent ledger gave zero. The receipt
  check introduced earlier stopped dispatch with `OutputError` only
  after the run had overwritten the contrary total. Losing both files
  let a new response through at USD 0.000036 despite the saved USD 72.
  An intact ledger stopped on the cap.
- **Cause and correction.** Under `src/pydelity/`, the earlier
  `costs/accounting.py` matched returned attempts and fragments but
  checked missing or extra complete rows only at write time. It never
  consulted the selected run. Merge rows and receipts in relative order,
  retain absent receipts and mark each missing response by ID. An intact
  orphan counts once. Save its exact receipt and preserve the gap in
  independent proof. Reject conflicting rows, order and duplicate IDs.
  `costs/ledger.py` now permits saving that proof while the ledger is
  absent, before creating a new one. Keep the sync and atomic replacement
  rules. A failed checkpoint write cannot authorize a send.
- `pipeline/current.py` checks the selected folder's committed index
  and exact published run bytes, even on a PDF switch or when dependencies
  hide the old result. `pipeline/runner.py` checks its original PDF,
  permission and schema before reconciliation. Compare response counts,
  priced sums and unpriced counts by step and run. Earlier folder amounts
  and unpriced counts are lower bounds. Surviving receipts already
  establish the amounts of missing rows. Preserve any additional
  contrary bounds in `history_gaps` before replacing outputs. Store
  only identifiers, counts and amounts in the run evidence.
  Keep public response lists literal and charges separate from proof.
- **Loss and restoration.** Checked first, middle and last loss, a
  shorter prefix, no ledger, empty ledger, no checkpoint, neither file,
  an individual orphan, a missing LF and intact history. Inspection and
  estimates left bytes, identities and modification times unchanged.
  All eleven stopped at USD 63 with zero requests. The nine loss cases
  retained gaps. The two complete cases exceeded the cap on known spend.
  An explicit grant added one USD 90 response. Later totals of USD 90
  through 162 left the nine gaps effective even at a USD 9,999 cap.
  Free repeats sent nothing. Restoring matching history in order while
  retaining the new response gave five rows, USD 162 and zero gaps in
  every case. Partial restoration cleared one missing ID at a time.
- **Bounds.** Isolated zero cost, unpriced responses, count alone,
  step prices, run prices, independent folder bounds, reassigned rows,
  untrusted or absent records, a PDF switch and a matching open request.
  An early implementation kept a run discrepancy after the matching
  response settled. Recheck the same run and step against independently
  verified receipts. The restored case now clears its open attempt and
  shortfall. A higher unrelated total cannot clear prior evidence.
  All 625 combinations of four rows paired, missing, open with a row,
  unresolved or orphaned gave the expected counts and order. All 23
  nonidentity permutations failed in read-only and writable checks.
- **Failures and isolation.** Sixteen cases covered reordered receipts
  or rows, duplicate IDs and keys, mismatched bytes, invalid and
  unreadable proof, links and aliases, refusal before and after checkpoint
  replacement, interrupted directory sync, a binding change and failed
  run reads. No dispatch. The previous binding and record survived write
  failures. Retry established proof before continuing. Fresh measurement
  created neither accounting file. Standalone survey and extraction
  worked without a record. In each direction a blank PDF and a stub
  returning no supplemental image exercised separate mode metadata.
  Seven shared rows became six. A guard against opening the other
  result's run never fired. Both modes saw the persisted gap.
- **Regression controls.** Review AC on the public scan gave ten
  responses at USD 0.240. Losing or tearing the final row gave nine
  at USD 0.216 and stopped new work under USD 100. A complete final
  response without LF, including one awaiting its receipt, settled once
  and reached USD 0.288 with two more requests. Repeated I-05 and
  failures before, during and after append. CLI rejection of torn,
  missing-ledger, missing-checkpoint and both-missing cases exited 3
  with null projection and no sends. Both complete CLI cases reached
  USD 0.072. All 17 Z, AA and AF observations matched the prior controls.
  All seven protected reports and the clean replacement passed again.
- **Providers.** With verification and French translation over seven
  stages, 20 simulated responses for each of Opus 5.5, Astra and Gemini
  4 Neon cost USD 0.480, 0.960 and 0.360. Losing the fifth response
  gave 0.456, 0.912 and 0.342. The USD 100 decision stopped changed work.
  Unchanged reuse and exact restoration agreed with reload and sent
  nothing. No price, provider, authorization or result-selection changes.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=no --disable-warnings tests/pydelity/pipeline/test_runner.py \
  tests/pydelity/providers/test_ledger_model.py \
  tests/pydelity/costs/test_budget.py
```

- **Repository checks.** Focused exit 1 before and after, 54 passed,
  two failed and seven warnings in 44.41 and 45.36 seconds. The same
  provider message and temporary file assertions failed. Ran the wider
  pytest command under DEV-024 verbatim, keeping paid, replay and
  recovery exclusions. Exit 1 with 671 passed, 24 failed and 34 warnings
  in 123.75 seconds. Compared sorted failed node IDs with the final
  DEV-024 run. None added or removed.
- `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on the four sources,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed with 100% docstring coverage. `.venv/bin/python -B -c` using
  `find_spec` and `Path.samefile` confirmed those four modules, budget
  and provider wrapper resolve to the working sources. Checked
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs` on plan
  and state and `git diff --check`.
- **Limits and resumption.** A root without surviving proof can look
  unused. Orphans and unattributed folder bounds need independent
  history restored. One writer per root. No power-loss, native Windows
  or Python 3.14 check. No live calls, real spend, obscured content
  recovery, private PDF or saved run access. No test, issue report or
  other role's artifact edits. Leave public accounting, warnings and
  admission integration for DEV-028 only after explicit continuation.
  Suggested commit
  `fix(costs): preserve missing spend evidence before replacing run results`.

**Correction after the group 3 check**

- **Scope and inputs.** The user requested both corrections before
  DEV-034. This step fixes the two I-59 cases under DEV-027, batch 12.
  The related [F-016](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-016)
  remains a control. The review, tests, sources and HEAD match
  [Major issues after DEV-033](#major-issues-after-dev-033). The only
  entry changes were the uncommitted plan and state from that check,
  SHA-256 prefixes `80c8b1d362a84e11` and `f8d676cf33525e95`.
  Rechecked the assigned evidence, both issue reports, design lines
  776–855 and 1001–1026 and the approved names. Repository root on
  macOS, Python 3.13.9. Final `git diff HEAD -- src/pydelity | shasum -a 256`
  gave `cfac8d6525fb4de0018930647c858c7f44a6c597c1f9b8af457b771bb8cbc2cc`.
- **Before.** Repeated both reproductions with
  `PYTHONPATH=src .venv/bin/python -B -`, temporary directories, loopback
  stand-ins, dummy credentials, network access restricted to loopback,
  replay blocked, synthetic pages and the public scan fixture. Confirmed
  four extra responses at the USD 0.47 cap after either standalone call,
  one after restoring only the checkpoint and six after restoring the
  first of two page requests. Matched the earlier negative controls.
- **Run evidence.** In `pipeline/current.py`, withdrawing a run used to
  remove its only read authorization for accounting. Retain its original
  PDF digest and exact byte hash under the existing `run.json` path in
  the binding's private `dependencies`. Carry them across document changes,
  visibility invalidation and a PDF switch. Replace this evidence when
  publishing a new run. Only accounting reads these bytes. Keep the
  selected directory, permission, PDF and schema checks and withhold
  the old result from planners, reports and load. Ownership grants no
  read access. No new contract name, setting, version or fallback reader.
- **Receipts.** In `costs/accounting.py` use the same proven response
  count for both shortfalls and later settlements. Subtract intact and
  missing responses before comparing excess receipts and pending intents
  with the earlier unresolved count in that run and step. Never infer an
  attempt ID from a count. Retain a gap if the checkpoint lost the ID.
- **Results.** Load and estimate found 20 missing responses after
  standalone survey and extraction. Every reproduced overrun or unknown
  history stopped with zero sends. Combined both failures and repeated
  refusal twice. Explicit override added six responses. The next capped
  expansion still stopped. With no second request, restoring page one
  correctly cleared its gap. Restoring both responses with page two's
  matching intent settled once across restarts. An orphan remained
  uncertain. Captured page two's serialized bytes before the failed
  append. A separate probe that rewrote the ledger after a successful
  write during the call produced conflicting evidence and stayed blocked.
- **Boundaries.** Repeated the original one-page I-59 matrix above,
  eleven loss and intact cases at USD 63, twelve record and receipt
  cases, sixteen storage failures and four standalone cases. All passed.
  Rechecked 625 combinations, 23 reorderings, incremental restoration
  and nine saved total checks. The three provider stand-ins each gave
  20 responses, correctly blocked after losing one row and needed no
  calls after restoration. In both selection directions seven shared
  responses were missing after simulated loss. The other run was never
  opened. These mode checks used a blank PDF, no supplemental image
  and no replay.
- **Publication.** Tested changed, missing, unbound, malformed and
  unreadable proof, interrupted withdrawal and replacement, measurement
  across PDF switches, invalidated facts, changed assembly and prior
  refusal. Matched fault injection to resolved temporary paths. Used
  measurement for the free invalidation check since survey correctly
  requested a replacement. Denial preserved four missing responses.
  Interactive and noninteractive refusals exited 3 without a send and
  with null projection. An intact approved CLI plan sent one request
  and exited 0. An uncapped run kept the incomplete-history HTML warning.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=line --show-capture=no --disable-warnings -n 4 \
  tests/pydelity/pipeline/test_runner.py tests/pydelity/providers/test_ledger_model.py \
  tests/pydelity/costs/test_budget.py
```

- **Tests.** Focused runs before and after exited 1 with 46 passed,
  10 failed and 29 warnings in 15.62 and 17.38 seconds. Identical failed
  IDs concern seven conditional ceilings, the accounting field, temporary
  file ownership and a provider error cause. Repeated the wider DEV-033
  command with the same exclusions. Exit 1, 656 passed, 39 failed and
  42 warnings in 125.94 seconds. The failed IDs match DEV-033. Its
  filtered spending selection passed all 26 with 26 warnings in 6.45 seconds.
- **Checks.** Extracted retention of the two dependencies after the
  initial complexity check. Passed
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on both changed modules,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  with 100% coverage. Verified seven module origins via
  `.venv/bin/python -B -c` with `find_spec` and `Path.samefile`.
  Checked assignment counts, `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on plan and state and `git diff --check`.
- **Limits and resumption.** Already withdrawn runs without a committed
  reference cannot supply proof retroactively. Losing all independent
  evidence remains outside the guarantee. One writer per root. No live
  calls, real charges, obscured content recovery, private PDFs, saved
  run changes, test or issue edits, Windows or Python 3.14 checks.
  No formal disposition or commit. Keep frame 1 and pause before DEV-006.
  Suggested commit `fix(costs): preserve spend evidence across partial restores`.

#### Second group 3 check and correction

- **Scope.** The user requested another major-only check and correction
  of confirmed issues before continuing. Reviewed all 12 group 3 steps
  since `46e76d2`, excluding the separate DEV-024 correction. Reopened
  only DEV-027 for one further I-59 spending bypass, batch 12, AC-025,
  AC-027 and AC-028. The related
  [F-016](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-016)
  remains a control. The earlier DEV-006 and DEV-027 corrections still
  passed their original cases. No new formal finding or primary assignment.
- **Inputs.** Repository root on macOS, Python 3.13.9. Clean `tz6/evals`
  at `eb866cb5016cdc077a29ff5982b8c1e695084230`, `src` tree
  `40bf84338effc69de70757f283a09df8239a48a5`, `tests` tree
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes `4a4bdf6e39855646` and `939ab97227edcdfc`. Rechecked
  the approved names, decisions, context, scope, design including lines
  776–855, verification, original reproductions, implementation review
  and both supplementary reports including `artifacts/issues_to_fix.md`
  lines 434–460 and `artifacts/issues_validation.md` lines 614–629.
  Final `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `aaa4491e7829754ac1d2a5ea3f7ec346711def1afcd1628559ae43f017e821c6`.
- **Setup.** Ran `PYTHONPATH=src .venv/bin/python -B -` in review A's
  offline setup. Used temporary roots, dummy credentials, loopback
  stand-ins, external connections blocked, replay disabled, synthetic
  pages and the public `irs_form_1040a_1965_scan.pdf` fixture. Checked
  actual simulated sends separately from saved totals. Verified that
  load and estimate agreed and preserved bytes, identities and times.
- **Before.** Save the checkpoint after a standalone survey. Run
  document-only with one page at a time, zero check retries and no pause.
  Fail the extraction append after the response and before writing any
  bytes. The published run hash still matched. With Opus 5.5 at USD 5,000
  per million input and output tokens, two responses of 3,000 input and
  600 output tokens cost USD 36. Lower both rates to USD 0.01 per million
  and set a USD 27 limit. Restore the survey checkpoint. The first refusal
  correctly sent nothing. Restore it again. Only USD 18 remained visible.
  Five requests ran without a limit decision. At ordinary rates under
  USD 100, interruption on the second page instead allowed four requests.
- **Cause.** The refusal preserved an incomplete flag but wrote zero
  unresolved attempts. A second restore lost the checkpoint's gap and
  unrelated receipts sufficed to hide the discrepancy. In
  `costs/accounting.py`, a step-specific folder shortfall now retains
  the minimum attempts supported by that run and step. Apply confirmed
  and missing response bounds first. Subtract those responses and
  surviving open attempts before carrying the unresolved remainder to
  each affected subtotal. Never add a ledger row, ID or charge from a
  count. Public request counts still include only settled responses.
- **Torn writes.** Repeated the USD 36 case with standalone extraction,
  the old checkpoint and 35 bytes of the real simulated final row.
  The first refusal recorded a fragment digest before trimming the tail.
  A second checkpoint restore again allowed five sends. An intermediate
  fix retained the folder flag in isolation but failed when the survey
  row also disappeared and only that row returned. In `pipeline/runner.py`
  keep the torn entries from `history_gaps` in the existing
  `incomplete_accounting` warning details. Each carries only the reason
  and an attempt ID or digest. On reopening, validate that evidence
  from the trusted selected run before clearing gaps covered by returning
  rows. This distinguishes simultaneous losses without storing fragments,
  reading another result tree or adding a file, setting or schema field.
- **Results.** Three successive restores in both USD 27 cases stopped
  with zero sends. Interactive refusal and noninteractive CLI each
  exited 3 with zero sends. The plan decision had a null projection for
  the unresolved page. Explicit permission added five responses. Free
  reuse sent nothing. Changed extraction still required permission.
  Both page cases retained one unresolved attempt without adding a
  missing response. Restoring the intent and exact response settled
  it once, allowing four or five remaining requests and a free repeat.
  Also repeated the original page loss plus interruption and both
  standalone invalidations. All 20 missing responses were detected in
  the latter cases. The restored USD 0.504 still exceeded USD 0.47.
- **Independent evidence.** With 35-byte and 95-byte cuts, restoring
  the survey cleared only that missing row. The fragment warning survived
  repeated rollback. Restoring the matching ID and response in the
  second case gave USD 36 with complete history. USD 27 still blocked.
  USD 40 allowed completion. No sends on repeat. Ten read and write
  probes rejected invalid fragment evidence without mutations. A failed
  checkpoint replacement left both published files intact. Withdrawal,
  remeasurement and switching to a blank PDF and back preserved the
  warning while withholding the old run. Only the selected record and
  the shared accounting pair supplied evidence.
- **Counts and controls.** Checked 625 receipt, open, missing and orphan
  combinations twice and rejected all 23 reorderings. Checked 1,296
  combinations of four responses or attempts through three partial
  restores and full restoration. Included free, unpriced and priced
  entries. Compared root, run, step and step within run. When a lost
  response and a later settlement share a step, saved totals can prove
  only lower bounds. Adjusted the probe to avoid inferring identities.
- **Original I-59.** Corrected a synthetic projection that retried twice.
  A copied folder correctly failed schema ownership, so generated each
  folder independently. The one-page OpenAI stand-in produced four USD 18
  responses. All 12 cases stopped twice with zero sends under USD 63.
  Covered first, middle and last loss, short prefix, absent or empty
  ledger, missing checkpoint, both absent, two cuts, missing newline and
  intact history. Restoring the pair gave USD 72 with complete history.
  Higher permission added one projection at USD 0.000036 in each case.
  Repeat use was free.
- **Other group 3 controls.** Checked five concurrent admission cases,
  cancellation, refusal, equality, override, plan growth, a retained
  disagreement with and without new review, agreement, CLI, five chains
  and I-11. The 17 Z, AA and AF cancellation, preparation and pause
  observations matched prior results. With review and French translation,
  each provider stand-in gave 20 responses at USD 0.480, 0.960 and 0.360
  respectively for Anthropic, OpenAI and Google. Equivalent measurements
  and reversion after refusal sent nothing. A missing final row allowed
  free reuse with an HTML warning and blocked changed work. Restoration
  recovered the original totals. No other major issue reproduced.
- **Tests.** Repeated the focused pytest command above before and after.
  Both exited 1 with 46 passed, 10 failed and 29 warnings in 17.22 and
  17.26 seconds. The same failed IDs concerned conditional ceilings,
  accounting output, temporary file ownership and provider errors. Ran
  the wider DEV-033 command with its paid, replay and recovery exclusions
  three times. Each exited 1 with 656 passed, 39 failed and 42 warnings
  in 130.28, 125.18 and 128.08 seconds. The sorted failures matched
  DEV-006. With the DEV-033 spending filter, both runs exited 0 with
  26 passed and 26 warnings in 8.47 and 8.01 seconds.
- **Checks.** Wrapped a comprehension after the initial length check.
  Passed `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on the two edited modules,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  with 100% coverage. Confirmed 12 checkout imports with
  `.venv/bin/python -B -c`, `find_spec` and `Path.samefile`. Checked
  assignments, `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs`
  on plan and state and `git diff --check`.
- **Limits and resumption.** A digest alone cannot identify the original
  response. An unattributed gap can require restoring consistent history.
  Losing all independent evidence remains undetectable. One writer per
  root. No live calls, charges, obscured content recovery, private PDFs,
  saved run changes, edits to tests, issue reports or other roles' records,
  Windows or Python 3.14 checks. No formal disposition or commit. Keep
  frame 1 and pause for explicit continuation with DEV-034 only.
  Suggested commit
  `fix(costs): retain unresolved spend across repeated checkpoint restores`.

---

### DEV-028 — Expose incomplete accounting and enforce it at admission

`Status`: `DONE` `Depends On`: `DEV-027` `Acceptance`:
`AC-024, AC-025, AC-026, AC-027, AC-028, AC-032, AC-033, AC-034`

Batches 5 and 12 · Accounting integration

**Goal**

Use one accounting result in public inspection, estimates, run records, warnings
and the spend guard for batches 5 and 12.

**Affected Area**

`costs/schemas.py`, `costs/budget.py`, `pipeline/schemas.py`,
`pipeline/runner.py`, `api.py`, `cli.py`, `errors.py` and `report/html.py`.

**Expected Outcome**

Count only unique complete rows. Expose known subtotals, real unpriced
responses, unresolved sends and missing-history evidence separately even without
`run.json`. Show receipt amounts as evidence only. With pending work and a
limit, prior uncertainty or unknown prices give null projection and an
over-limit decision. Without a limit warn and proceed only with safe storage.
Free reuse warns without prompting.

**Self-Check**

Run `costs/test_budget.py`, `pipeline/test_runner.py`. Compare API, CLI, report,
ledger, load, estimate and guard with and without a record or cap. Include zero,
unknown returned model, quantified and unquantified gaps, concurrent holds, free
reuse and later grants. Do not double-count rows or clear uncertainty on
approval.

**Developer results for the approved revision**

- **Assignment.** Group 3, DEV-028 only. Public accounting and admission
  for [F-016](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-016)
  (P1, batch 5, I-74 and I-05) and related user rework I-59 (P2, batch
  12). Primary assignments stay with DEV-005, DEV-026 and DEV-027.
  No additional catalogue credit or formal disposition.
- **Inputs.** Ran from the repository root on macOS with Python 3.13.9
  on `tz6/evals`. Clean entry HEAD
  `ed0ed984ef98caec9f8dedbaa5cb37dae4788254`, `src` tree
  `b149a00261a8b3614c4921a2be65739660b3d661`, `tests` tree
  `d491308ce053cc437ee51470c42d296182dedc99`. The incoming source
  diff from `e02b0b9` matched DEV-027. Entry plan and state SHA-256
  prefixes `158a778a814480e0` and `5135b2654e1d6ae8`. Scope, design,
  context, decisions, verification, formal review and both issue reports
  matched DEV-007. Assessed the listed criteria, design lines 776–855
  and 935–946, review AC and the finding, decisions lines 63–66 and
  193–212, context lines 424–440, `artifacts/issues_to_fix.md` lines
  298–311, 434–460 and 516–539 and `artifacts/issues_validation.md`
  lines 466–481, 614–629 and 668–687. Final
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `e65b1df5e02f5b3af8a3f6fd02e755abd3f97a2c49c8aeb09366a1141ef32d9d`.
- **Before.** Used `PYTHONPATH=src .venv/bin/python -B -` with review
  A's loopback stand-ins, dummy keys, external sockets blocked, replay
  disabled, disposable roots, synthetic pages and the approved
  `irs_form_1040a_1965_scan.pdf` fixture. Repeated DEV-027's four
  USD 18 responses. Removed the last complete row, both files or the
  checkpoint, or added an open intent. Changed projection at USD 0.01
  per million with a USD 999 limit. The previous guard required a
  decision in all four cases. Load and estimate exposed USD 54, 0, 72
  and 72 respectively without public accounting or Python warnings.
  A free repeat sent nothing and its record and HTML gave no warning.
  The same omission affected a standalone survey with USD 0.024 in
  rows and no checkpoint. The intact USD 72 control needed no decision.
- **Cause and correction.** The guard saw private uncertainty while
  run summaries counted ledger rows alone. The incomplete-history log
  did not reach Python warnings, saved records or HTML. In
  `src/pydelity/costs/accounting.py` derive a single shared summary
  by folder, run, step and step within run. Count only reconciled
  literal rows. Preserve zero prices and separate missing rates, open
  attempts and unverified history. Missing receipt amounts and proven
  shortfalls remain outside the subtotal. Apply specific bounds
  before broader ones and retain the original proof if only the
  enclosing total changes.
- **Public behavior.** Required `accounting` on `RunResult`, `RunCost`
  and `CostEstimate` in the cost and pipeline schemas. Exported
  `Accounting` and `AccountingSummary` and updated API docstrings.
  In `pipeline/runner.py`, `errors.py` and `report/html.py` refresh
  warnings and counts on inspection, even without a run record.
  Keep model-specific and limit decisions. Report
  `incomplete_accounting` separately from `unpriced_model`. The CLI
  already displays runner warnings and summaries. Keep its existing
  questions and filters. Show only recognized step names and generated
  run IDs in the warning. A failed destination check uses only the
  last verified rows and intents for failure reporting and flags the
  uncertainty. Reopening still validates the pair.
- **Admission.** In `costs/budget.py` and the provider ledger wrapper,
  estimate and guard use the same projection. Pending work under a
  limit requires the existing decision for any uncertain history or
  charge. A live ID counts only through its hold. Forced settlement of
  an unknown price between reservation and registration originally let
  the next send through. Holding the lock across both initially
  allowed a break request to start before a queued refusal, leaving
  an unresolved cancellation. Retained the original reservation
  order. Recheck a changed journal under the registration lock with
  this request already reserved. The forced sequence now stops before
  the second send with one null projection, one row and no holds.
  Registration still precedes sending. No lock spans a provider call.
- **Contrary evidence.** The six reproductions now give one warning
  per affected view and none when intact. The missing row gives
  three responses, USD 54 known, one missing and USD 18 excluded.
  An absent checkpoint with intact rows gives a gap with no invented
  loss. Missing both files gave four missing and USD 72 separately
  using the bound record. Repeated loss after free reuse initially
  hid zero-price history and loss of a failed request's only intent.
  Check the selected record's saved step evidence too. Preserve a gap
  if the intent count survives without its ID. Verified those cases,
  a second loss after a missing row, a later grant and exact restoration.
  A changing folder subtotal initially duplicated a proof. Rechecking
  the same original step bounds now keeps one.
- **Storage and pricing.** I-74 failure before append left USD 18 and
  one unresolved extraction. After append, two confirmed rows gave
  USD 36. Both stopped at USD 27. Only the unresolved case had a null
  projection. Grant added three responses at USD 0.000036 each and
  preserved prior uncertainty. A partial append or replacement never
  supplied an unverified row. On a changed file the failed record
  flags history conservatively. A fresh read of an attributable cut
  retained the open attempt alone. I-05 intact and unseparated rows
  kept USD 5.0006. A 29-byte cut left a gap and zero confirmed rows.
  All three stopped at USD 1 without sending. The unprovable 35-byte
  first fragment stayed untouched with `OutputError`.
- **Limits and reuse.** In AC, loss or a torn final response gave
  USD 0.216 of 0.240 and no sends on refusal. Async grant for Spanish
  added two translation responses, eleven rows totaling USD 0.264,
  with the omitted projection still attributed to its original run.
  Reuse asked nothing. A complete row without LF, also against an
  open intent, led to twelve rows totaling USD 0.288. Conflicting,
  duplicate and interior damage blocked reads and sends unchanged.
  CLI refusal exited 3 and sent nothing. Grant and uncapped consent
  each sent two. Free reuse warned with neither question nor send.
  API, CLI, HTML, saved record and ledger agreed. Load and estimates
  preserved hashes, file identities and modification times.
- **Controls.** Checked 625 four-response combinations at all levels,
  23 reorderings, nine bounds controls, sixteen storage and ownership
  faults, standalone and fresh folders, a binding change, partial
  restoration and later higher spending. Zero charges remained priced.
  An unknown returned model stopped the next request with a null
  projection. Its removed row became one missing unpriced response.
  Unknown pending rates with a prior gap retained both warnings.
  Eight USD 0.025 holds over USD 5.0006 fit USD 5.2006. The ninth
  projected USD 5.2256 and stopped. Reverse settlement left zero
  holds and USD 5.1926. Canceled streams retained only closing usage
  of 201 input and 23 output tokens at USD 0.001264, even after receipt
  failure. An empty cancellation left one unresolved intent.
- **Downstream.** With verification, each of Claude Opus 5.5, GPT-6.3
  Astra and Gemini 4 Neon returned 20 simulated responses worth
  USD 0.480, 0.960 and 0.360 respectively. Removing one left 19 rows
  worth USD 0.456, 0.912 and 0.342. Refusal, free reuse and restoration
  added no requests. Repeated DEV-024's seven protected reports and
  clean replacement, plus Z, AA and AF with interrupted, failed and
  partial results. Protected HTML and images stayed intact. Two
  probe errors required reruns. A local variable shadowed the socket
  guard and a check assumed translation for a missing projection.
  Renamed the variable and checked the actual omitted row's step.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=no --disable-warnings \
  tests/pydelity/pipeline/test_runner.py \
  tests/pydelity/providers/test_ledger_model.py \
  tests/pydelity/costs/test_budget.py \
  tests/pydelity/report/test_html.py \
  tests/pydelity/test_api.py \
  tests/pydelity/test_cli.py \
  -n 4 \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest
```

- **Existing tests.** Focused before and after, exit 1. Entry 132
  passed, 11 failed and 30 warnings in 33.46 seconds. Final 131
  passed, 12 failed and 34 warnings in 37.14 seconds. Ran the wider
  DEV-024 command verbatim with the same paid, replay and recovery
  exclusions. The intermediate concurrency regression yielded 669
  passed and 26 failed. Isolated the two new failures with
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings`
  on the estimate field assertion and
  `test_break_requests_sent_at_once_are_held_to_max_cost_together`.
  After correcting admission, that break test and
  `test_requests_running_at_once_are_held_to_max_cost_together`
  both passed. Final wider exit 1, 670 passed, 25 failed and 42
  warnings in 127.37 seconds. Compared failed node IDs with DEV-027's
  671 passes and 24 failures and the focused entry run.
- **Tester follow-up.** The sole new failure in both selections was
  `tests/pydelity/costs/test_budget.py:328`,
  `test_an_estimate_and_a_run_s_confirmation_hold_no_maximum_cost`.
  The exact serialized key assertion omits required `accounting`.
  Independently checked the ten keys, unchanged six step shapes,
  serialization round trip, identical sync, async and confirmation
  estimates and no send upon decline. Kept the approved public field.
  No changes to Tester-owned assertions or formal evidence.
- **Source checks.** Passed
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on all ten changed
  sources, `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  with 100% docstring coverage. Formatted the accounting, budget and
  runner modules with Ruff. Used `.venv/bin/python -B -c`,
  `find_spec` and `Path.samefile` to check the ten sources and
  CLI, ledger and publication imports. Checked
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs`
  on state and plan and `git diff --check`.
- **Limits and resumption.** One writer per root. No inference when
  every trace is lost. Older run records without required accounting
  can fail validation. No migration, power-loss, native Windows or
  Python 3.14 check. No live calls, real charges, obscured content
  recovery, private PDF or saved run access, issue report edits,
  changes to other roles' artifacts or automatic commit. Retain frame
  1 and pause for explicit continuation with DEV-003 only. Suggested
  commit
  `fix(costs): report incomplete spend consistently before dispatch`.

---

### DEV-003 — Suspend incompatible outputs without discarding paid candidates

`Status`: `DONE` `Depends On`: `DEV-028` `Acceptance`:
`AC-005, AC-027, AC-028, AC-029, AC-030, AC-031, AC-034`

Batch 5 · I-09

**Goal**

Withhold affected current results before preparation, including survey reuse.
Keep private inputs recoverable within their own binding.

**Affected Area**

`pipeline/current.py`, `pipeline/runner.py`, `utils/answers.py`, step planners,
standalone readers and `load`.

**Expected Outcome**

Refusal, changed settings, pause and failed startup hide old dependents yet
retain intact candidates until successful replacement or explicit discard.
Restore only after validating bytes, inputs, kept answer, dependencies, proposal
and review rules. Require all pages for joins. No candidate bypasses safety
checks. Estimates leave the index alone.

**Self-Check**

Run `pipeline/test_runner.py`. AC with a USD 0.01 limit. Decline a changed
survey or review, inspect while stopped, then revert for zero requests. A real
input change keeps affected work pending. Run Z, AA and AF with partial pages,
changed breaks and both verification directions.

**Developer results for the approved revision**

- **Assignment.** Group 3, DEV-003 only. Implemented the correction for
  [F-017](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-017)
  (P1, batch 5, I-09). Retained
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12 as resolved regression controls. Reviewer retains formal
  disposition. No additional catalogue credit, name or plan revision.
- **Inputs.** Worked from the repository root on macOS with Python
  3.13.9 on `tz6/evals`. Clean entry HEAD
  `0cb7eb86a3177d4c4a3909d8d766fa128c305391`, `src` tree
  `f39fead2b9f327e2334abf04766b3e656e21ae58`, `tests` tree
  `d491308ce053cc437ee51470c42d296182dedc99`. Incoming source diff
  from `ed0ed98` matched DEV-028. Entry plan and state SHA-256
  prefixes `08274a585aa3bf97` and `cdc2880225c27100`. Scope, design,
  context, decisions, verification, formal review and both supplementary
  reports matched DEV-007. Assessed the listed criteria, scope lines
  90–94 and 253–279, design lines 948–1026, 1135–1144 and 1201–1210,
  decisions lines 79–92 and 267–283, context lines 185–197 and 461–476,
  review AC, Z, AA, AF and the findings, verification of reuse and
  interruption, `artifacts/issues_to_fix.md` lines 361–383 and
  `artifacts/issues_validation.md` lines 542–557. Final
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `e1a5304e267035109aaadc8c36b52730c89d9b0b9bb09d146051b69ad90e8554`.
- **Before.** Ran `PYTHONPATH=src .venv/bin/python -B -` with review
  A's loopback stand-ins, dummy keys, external sockets blocked, replay
  disabled, disposable roots, synthetic pages and the approved
  `irs_form_1040a_1965_scan.pdf` fixture. Reproduced AC in independent
  French runs with pause off. At USD 0.01, changing survey instructions
  or requiring page reviews stopped before sending. Reverting repeated
  one survey or two extractions and a break judgment. A reviewed survey
  repeated both requests. The bytes survived. Withdrawal before the
  spending decision removed the entries needed to validate them.
  Some suspensions also replaced the original input fingerprint.
- **Correction.** In `pipeline/current.py`, the required `candidates`
  mapping in `current.json` holds suspended entries under the same PDF
  and permission. Only planners can consult them. The original inputs,
  hashes, dependencies and review proof stay intact. A change of PDF
  clears eligibility. Restrict names, reject overlapping publication,
  check visibility in both sets and keep ownership separate. Confirm
  the complete dependency list and matching fingerprints. Recheck bytes
  and published inputs under the writer lock before restoring a selection
  in one index write. Treat domain and coverage as a pair. Successful
  replacement retires the old entry. Keep independent answer files
  available by their own keys. Estimates never publish candidates.
- **Startup and review.** In `pipeline/runner.py` suspend before full
  or standalone survey preparation. An intermediate check failed before
  standalone survey selection and still showed the previous run. Moving
  suspension to shared startup hid all seven results and the old record
  in that check. Removed redundant page and break invalidations. In
  `utils/answers.py` check the answer filename against its fingerprint.
  Recompute proposal hashes for breaks and downstream answers, including
  chain windows. Use the recorded original for corrected surveys and
  pages. An intermediate probe found that a whole translation bypassed
  its review checks. In `assembling/assembly.py` and
  `translating/translation.py` check the reviews used by each saved
  result before accepting it. Register translation rules before reuse.
- **Refusal and rollback.** With the same command, all eight full-run
  cases stopped with zero sends and kept changed work pending. This
  covered survey instructions with review off and on, plus enabling
  verification separately from extraction through projection. Returning
  to the original inputs estimated and sent zero requests. Reload,
  accounting and results agreed. The USD 0.000001 reviewed survey also
  passed. Each of seven standalone refusals hid unchecked dependents
  without publishing a record or report. During explicit refusal of a
  survey or page review the callback saw no pages or later results.
  Only the latter retained the survey. Reload after refusal agreed.
  Five successive refusals and both single-page selections retained all
  ten original responses worth USD 0.240. Estimates preserved hashes,
  file identities and modification times.
- **Ownership.** Review AC's literal directory copies now reject implicit
  schema use. Document-only execution also rejects replacement of the
  copied run record. Both changes left both copies intact with zero sends.
  Used runs in their original directories to exercise the budget decision.
  An edited schema survived refusal, with mapping and projection pending.
  Restoring the original schema reused everything. A different PDF
  inherited no candidate. Overlap, an ineligible candidate, an escaping
  dependency, a permission mismatch and a missing candidate field each
  blocked inspection and estimation.
- **Negative controls.** Altered prompt, original proposal and review
  hashes separately at all seven stages. Each affected stage stayed
  pending. Altered verifier instructions in memory at assembly,
  translation, schema and projection. Refusal then reversion sent
  nothing. Invalidating one review in each of those stages separately
  required just its verifier. Enabling verification in pipeline order
  added 2, 5, 1, 2, 2, 1 and 1 responses. Each switch back added zero.
  Removed recorded dependencies in six results and changed bytes in
  eleven files separately. Changed paid inputs stayed pending. Damaged
  document, notes and either member of the domain pair rebuilt locally
  from intact answers. Both cross-links matched. Changing a page between
  planning and publication failed without exposing it. Restoring the
  bytes required no request. Successful survey replacement required one
  request, paused, then resumed free. Earlier instructions became pending.
- **Regressions.** Z cancellation and AA preparation failure hid pages,
  breaks and all later results. Same-input resumes cost nothing. Changed
  neighbors, language, styles, extraction instructions and supplied
  schema required 3, 2, 8, 3 and 1 responses on resume. A fresh survey
  and a changed rotation resumed with zero and four. AF extracted the
  missing third page once per pause. Only unchanged settings exposed
  the first break. Reassembly kept nine translations after one joiner
  request. Disabling plain text kept all nine sets without a request.
  AF's separate loss of verifier objections still reproduces and stays
  assigned to DEV-047. Repeated DEV-024's seven protected reports and
  clean replacement. Repeated DEV-028's three verified provider checks
  with 20 simulated responses each. Refusal, free reuse and accounting
  restoration added none.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=no --disable-warnings -n 4 \
  tests/pydelity/pipeline/test_runner.py \
  tests/pydelity/verifying/test_verification.py \
  tests/pydelity/assembling/test_reruns.py \
  tests/pydelity/translating/test_translation.py \
  tests/pydelity/proposing/test_domain_schema.py \
  tests/pydelity/test_context_window.py
```

- **Existing tests.** Focused exit 1 twice with 122 passed, six failed
  and 31 warnings in 43.49 and 44.63 seconds. Reran the six failed
  node IDs with the same options except `--tb=short`. All six failed
  in 7.55 seconds. Three expect original provider messages, two expect
  detailed break logs and the runner expects deletion of an unowned
  temporary file. Kept the privacy and ownership safeguards. Repeated
  the wider DEV-024 command verbatim with the same paid, replay and
  recovery exclusions. Both runs exited 1 with 670 passed, 25 failed
  and 42 warnings in 123.98 and 125.78 seconds. Sorted failed node IDs
  matched DEV-028 in both runs. No new failing test.
- **Source and record checks.** Used `.venv/bin/ruff format --no-cache`
  on the changed sources. Passed
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on the five sources,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  with 100% docstring coverage. Verified the five imports, API, survey,
  break, schema and projection with `.venv/bin/python -B -c`,
  `find_spec` and `Path.samefile`. Checked
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs` on
  plan and state and `git diff --check`.
- **Limits and resumption.** One writer per root. Older indexes without
  `candidates` fail validation. No migration or version change. Keep
  interrupted publication in DEV-029 and equivalent measurements in
  DEV-030. No power-loss, native Windows or Python 3.14 check. No live
  calls, real charges, obscured content recovery, private PDF or saved
  run access, issue report edits, changes to other roles' artifacts or
  automatic commit. Retain frame 1 and pause for explicit continuation
  with DEV-029 only. Suggested commit
  `fix(pipeline): preserve validated paid work across refused plans`.

---

### DEV-029 — Recover either proven side of an interrupted publication

`Status`: `DONE` `Depends On`: `DEV-003` `Acceptance`: `AC-028`

Batch 12 · I-08

**Goal**

Journal the old and intended new output identities inside the existing binding
before replacing bytes.

**Affected Area**

`pipeline/current.py`, `utils/files.py`, `utils/answers.py`, break, page and
downstream answer writers, paired domain publication.

**Expected Outcome**

Serialize per-run updates. Record dependencies, review identity and both hashes
first. Compare actual bytes to each side after interruption. Only a fully
revalidated side can return. Neither match means unavailable. Retain independent
completed pages and answers. Publish domain and coverage together after both
writes or rebuild locally.

**Self-Check**

Run `pipeline/test_runner.py`. Inject failure on both sides of byte replacement
and index save for a break verifier, downstream answer and domain pair. Inspect
before retry. Check old, new, neither and stale-dependency cases, concurrent
page completions and no repurchase of a valid original.

**Developer results for the approved revision**

- **Assignment.** Group 3, DEV-029 only, batch 12, I-08, P2, AC-028.
  This is supplementary user rework. It adds one primary case and no
  formal finding. The approved step mapping supersedes the historical
  DEV-003 label in Suspended Assignment 1. No new names or plan revision.
- **Inputs.** Clean entry on `tz6/evals`, macOS, Python 3.13.9, HEAD
  `eeaf5527ced5c6a9fcd74bf31b25828c2bc95d0d`, `src` tree
  `830e74908eeff97192319afb3377b5584085a8ce`, `tests` tree
  `d491308ce053cc437ee51470c42d296182dedc99`. Incoming source diff
  from `0cb7eb8` matched DEV-003. Entry plan and state SHA-256 prefixes
  `7bdab3f7b6b8c798` and `3c8cacda3a3c5e03`. Scope, design, context,
  decisions, verification, implementation review and both issue reports
  matched DEV-007. Assessed scope lines 253–279, design lines 948–1026,
  1135–1144 and 1201–1212, context lines 181–204 and 460–476, decisions
  lines 79–92 and 267–283, review AC-028, G, N, AC, Z, AA, AF and
  supplementary coverage, verification of interruption and reuse,
  `artifacts/issues_to_fix.md` lines 348–360 and
  `artifacts/issues_validation.md` lines 525–541. Final
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `e61f0e524d63172f1da430b247424eb5db54bafa57a9b774b702ac768694188e`.
- **Reproduction.** From the repository root ran
  `PYTHONPATH=src .venv/bin/python -B -` using review A's stand-ins,
  disposable roots, dummy keys, loopback only, replay blocked, synthetic
  pages and the approved `irs_form_1040a_1965_scan.pdf` fixture. Ran
  French translation with pause and plain text off. Enabled verification
  separately for page breaks, assembly, translation, schema and projection.
  Each failed save followed one verifier response. Before the write,
  DEV-003 already preserved the break judgment. The four downstream
  answers required both original and verifier again. Immediately after
  the file rename all five repeated both requests. Withdrawal removed
  answer metadata before replacement. The existing temporary file record
  could establish ownership after a rename but had no answer or review
  identity to authorize reuse.
- **Correction.** In `pipeline/current.py` serialize reusable result
  publication under the existing run lock. Before replacing any bytes,
  persist both `previous` and `intended` entries in the required
  `current.json` mapping `replacements`. Each side carries its own hash,
  inputs, dependencies, proposal and review proof. A first write has no
  previous entry. Withhold both sides and dependent outputs. Retain the
  temporary file identity until the result commits. On matching PDF and
  permission, use the rename evidence to select the possible side and
  check its ownership, confinement and actual bytes. Offer an intact
  side privately through `candidates` for normal planner validation.
  Only published entries are visible to inspection. Recheck bytes and
  dependency closure at commit. Preserve unrelated pending writes.
- **Consumers.** Include recovered answers only with validated consumers.
  Check the whole-document reuse path as well as individual answer
  loading. An intermediate probe found that an unreviewed document
  could bypass altered proposal, fingerprint or dependency metadata.
  All three now leave assembly pending. Keep the existing typed readers
  and filename checks. Discard private answers on explicit overwrite.
  In `surveying/facts.py` publish a revalidated measurement on a saving
  call. Keep the existing measurement identity. In `utils/files.py`
  share the model serialization used for atomic writes. In
  `projecting/projection.py` submit domain and coverage together.
  Bind both hashes and cross-links before either write. Recheck the
  editable schema and commit both entries together.
- **Verifier interruptions.** With the same Python command, raised
  `OSError` before and after `files.replace_bytes`, its `os.replace` and
  the final `_save` for each of the five answers. All 30 cases passed.
  In the ten cuts before rename, the estimate allowed three attempts
  for review and retry made one verifier request. The 20 cuts after
  rename estimated and sent zero. Failed runs hid affected results.
  Estimates and loads preserved bytes, file identities and timestamps.
  Reload matched successful resume and the receipts matched the ledger.
- **Equal bytes.** Changed verifier instructions alone in each of the
  four downstream steps. The new verifier returned identical answers
  under different review fingerprints. The first implementation
  repeated both requests in all 12 probes. Keeping the exact
  pending rename proof through publication distinguished both sides.
  All 24 checks across the six positions passed. Eight retries required
  only the verifier and 16 required nothing. Restoring the former rules
  left review pending after the new review committed.
- **Index and pair.** Interrupted the actual `current.json` rename on
  either side of both journal and final commit for break, outline and
  pair. All 12 retries agreed with the durable state. An exception just
  after index rename can leave the record at `running`. A fully committed
  break or pair remained visible then. No partial pair was visible.
  Ten further cuts across both pair writes and final save hid both
  results on failure. Six rebuilt locally and four reused the new pair.
  With identical coverage bytes and different domain hashes, three local
  refreshes recovered the previous pair before either write, rebuilt
  between writes and recovered the intended pair after both. No pair
  retry needed a model request.
- **Independent work.** Synchronized five synthetic page completions
  with five workers. Failed the last before or after rename or final
  save. Four completed siblings kept their entries in each case.
  Only the pre-rename case needed one extractor. First writes of facts
  and survey passed the same eight checks. Only the missing survey
  needed a request. With each of the Anthropic, OpenAI and Google
  stand-ins, interrupted seven successive first writes after rename,
  from survey through projection. Each finished with the same 16
  responses, step and agent counts and receipts as a clean run. Totals
  were USD 0.384, 0.768 and 0.288 respectively. No open attempts,
  history gaps or unfinished replacements remained.
- **Rejection and return.** Altered answer bytes separately at all five
  stages. Neither identity authorized reuse. Each required its original
  and verifier. A changed page needed one extraction and the affected
  break and review. Missing or stale dependencies, visibility proof,
  proposal and verification changes stayed pending where required.
  A stale assembly review alone needed just its verifier. Ten malformed
  bindings blocked inspection, estimate and run. These covered overlaps,
  unsupported and escaping destinations or inputs, permission mismatch,
  a missing journal and a half pair. A copy, hard link, symbolic link
  or absent destination gave no reusable answer. No sends under the
  low limit. A different PDF inherited no results. Budget refusal at
  USD 0.01 and reversion after a failed write sent nothing at each of
  five stages. Interrupting the next review after rename then resuming
  cost only that one review. Schema edits after notes, domain or coverage
  replacement stopped publication, preserved the edit and hid stale
  results. Restoring the original schema needed zero requests.
- **Regression controls.** Recreated G and N in independent original
  directories to respect ownership. G kept the accepted correction
  across proposal and answer publication failures. Only a missing
  review needed a request. N retained 36 plain, 36 translated and
  36 translated plain versions across four document cuts. A damaged
  document supplied none. Repeated DEV-003 refusal, reviewer rules,
  standalone, Z, AA and AF controls. Unchanged resumes stayed free.
  The separate objection issue remains with DEV-047. Repeated the
  DEV-028 20-response accounting checks on all three providers and
  DEV-024's seven protected reports and clean replacement. No extra
  requests on reuse or accounting restoration.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=no --disable-warnings -n 4 \
  tests/pydelity/pipeline/test_runner.py \
  tests/pydelity/verifying/test_verification.py \
  tests/pydelity/assembling/test_reruns.py \
  tests/pydelity/translating/test_translation.py \
  tests/pydelity/proposing/test_domain_schema.py \
  tests/pydelity/test_context_window.py \
  tests/pydelity/projecting/test_projection.py \
  tests/pydelity/utils/test_files.py
```

- **Existing tests.** The three focused runs exited 1 with 173 passed,
  six failed and 31 warnings in 52.57, 54.73 and 61.53 seconds. Repeated
  DEV-024's wider command with the same paid, replay and recovery
  exclusions. Both runs exited 1 with 670 passed, 25 failed and 42
  warnings in 125.82 and 130.10 seconds. Sorted failed node IDs matched
  DEV-003 in both selections. Reran the six focused and three API
  failures by node ID with `--tb=short`. All nine failed in 5.98 seconds.
  Three expect original provider messages, three expect detailed logs,
  two omit the accounting checkpoint and one expects removal of an
  unowned temporary file. Kept the established protections.
- **Source and records.** Passed
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on the four changed sources,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  with 100% coverage. Used Ruff format without cache and
  `.venv/bin/python -B -c` with `find_spec` and `Path.samefile` for the
  package and 12 modules. Verified identical function bodies with
  `ast.dump` when ordering the index save helper. Checked
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs` on
  plan and state and `git diff --check`.
- **Limits and resumption.** One writer per root. Additional index
  writes precede reusable output replacement. Older indexes without
  `replacements` fail validation. No migration or version change.
  Fault injection did not simulate power loss, native Windows or
  Python 3.14. No live calls, paid requests, obscured content recovery,
  private PDF or saved run access, issue report edits, changes to
  other roles' artifacts or automatic commit. Retain frame 1. Pause
  for explicit continuation with DEV-030 only, equivalent measurement
  reuse. Suggested commit
  `fix(pipeline): recover validated answers after interrupted publication`.

---

### DEV-030 — Keep survey decisions on an equivalent measurement

`Status`: `DONE` `Depends On`: `DEV-029` `Acceptance`: `AC-027, AC-028`

Batch 12 · I-69

**Goal**

Separate effective visible evidence from a rewritten file’s timestamp while
keeping full input safety checks.

**Affected Area**

`surveying/facts.py`, survey and verification fingerprints and
`pipeline/current.py`.

**Expected Outcome**

Revalidate survey and review against the effective facts. Only `measured_at`
changing preserves reuse. A changed visibility rule, PDF, rotation or other
effective input invalidates affected work. Preserve deliberate overwrite and
never restore unsafe facts.

**Self-Check**

Run `surveying/test_survey.py`. AK with standalone refresh, estimate and run.
Expect zero paid calls for a timestamp change, fresh work on changed evidence or
explicit overwrite and no exposure after an interruption.

**Developer results for the approved revision**

- **Assignment.** Group 3, DEV-030 only. Implemented the correction for
  [F-042](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-042)
  (P2, batch 12, I-69, AC-027 and AC-028). Used the approved mapping
  after Suspended Assignment 1. Reviewer retains formal disposition.
  No new output field, name requiring approval or plan revision.
- **Inputs.** Repository root, macOS, Python 3.13.9, `tz6/evals`, clean
  entry HEAD `c44abd0f12bf36a44f8898981f0fb463ef23e670`, `src` tree
  `0f8ae31f011138571cbccd77c562da2d2b922264`, `tests` tree
  `d491308ce053cc437ee51470c42d296182dedc99`. Incoming source diff
  from `eeaf552` matched DEV-029. Entry plan and state SHA-256 prefixes
  `7e4d6a77d81ef8ec` and `4d122af2877ea24b`. Other input hashes matched
  DEV-029. Assessed scope lines 253–279, design lines 948–1026,
  1135–1144 and 1201–1212, context lines 38–57, 95–123 and 460–476,
  decisions on hints, versions and reuse, review AK and lines 3004–3016,
  verification of survey currentness and interruption, both supplementary
  reports including `artifacts/issues_to_fix.md` lines 462–486 and
  `artifacts/issues_validation.md` lines 631–646. Final
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `eee25ddc007016c2aa7070da2b4b6ef789d7e7cb9fabc7f6e5de81bd435f17e2`.
- **Reproduction.** Ran `PYTHONPATH=src .venv/bin/python -B -` using
  review A's loopback stand-ins with dummy keys, external sockets blocked,
  replay disabled, disposable roots, synthetic pages and the approved
  `irs_form_1040a_1965_scan.pdf`. AK's literal directory copy failed
  ownership checks without modifying the copy. Repeated in independent
  original directories. Ran with pause off, measured the same PDF with
  overwrite, inspected, estimated and resumed. Only `measured_at` changed.
  The intact survey was suspended with the previous file's byte hash.
  The planner rejected it before checking the equivalent measurements.
  The estimate allowed three survey attempts, six with review. Resume
  repeated one survey or both survey and verifier with equal inputs.
  Deleting the facts and measuring normally or regenerating during the
  next run gave the same counts. Cached measurement repeated nothing.
- **Correction.** In `pipeline/current.py` bind the survey dependency
  to all fields of the measurements except `measured_at`. Keep exact
  file hashes for ownership, publication and change detection. Validate
  the complete dependency and recheck actual bytes before publication.
  In `surveying/survey.py` include that evidence in the fingerprint
  used by the survey and verifier, including values absent from the
  summary. In `surveying/facts.py` compare the survey's measured facts
  with the selected ones. A read-only estimate that needs to probe can
  compare the new measurements in memory. This does not publish a result
  or change the directory. A standalone rewrite still withdraws the old
  report and hides unchecked results until their planners validate them.
- **Equivalent measurements.** Repeated all eight AK and control paths
  with review on and off. All estimated zero requests and resumed with
  zero sends. The survey bytes, decisions, pages, domain and ledger
  matched. Standalone survey also reused the review. Three successive
  refreshes preserved the review when turning verification off. Turning
  it on for an unreviewed survey required the survey and verifier.
  With four synthetic pages, accepted corrections, unresolved objections,
  two reviewed survey ranges and a whole answer reviewed in two ranges
  all survived both refresh and deletion with zero extra requests.
- **Provider controls.** With every step verified and French translation,
  ran the Anthropic, OpenAI and Google stand-ins at low effort. Each
  initial run took 20 responses. Each overwrite of measurements,
  regeneration after deletion and inline regeneration estimated USD 0
  and sent nothing under a USD 0.000001 limit. Survey proof, documents,
  domain and receipts stayed equal. Simulated totals stayed at USD 0.480,
  0.960 and 0.360 respectively. Explicit full-run overwrite added 20
  responses to each. The following estimate required zero requests.
- **Changed inputs.** Changed width, rotation, summary, probe version,
  visibility rule, verifier rules, instructions, model and language
  separately. All nine estimates required survey work. Budget refusal
  sent nothing. Execution renewed both survey and review fingerprints.
  Width left the summary identical. Width and rotation each needed the
  affected page and break as well. A different PDF inherited no results.
  Damaged or missing survey bytes, inconsistent copied facts, incomplete
  or altered dependencies, prompt, proposal, visibility and review proof
  prevented reuse. A permission conflict blocked all three operations.
  A damaged facts file was remeasured locally. Only matching fresh
  evidence allowed free reuse. A first probe used the invalid setting
  `advanced.survey.model`. Corrected it to the top-level `model` and
  repeated the controls.
- **Interruption.** Raised `OSError` before and after the facts write,
  file rename and final index save. All six cuts hid unchecked results
  and resumed for free. With changed width, interruption before rename
  preserved the old evidence. After rename and before commit the new
  evidence required four requests. The first diagnostic expected two
  and omitted the affected extraction and break. Confirmed all four
  agents on repeat. Changing either facts or survey bytes between
  selection and publication blocked publication. Restoring the original
  bytes needed no request.
- **Combined failure.** Initially a reviewed survey interrupted after
  rename lost eligibility when its facts file was also deleted. Binding
  discarded it before local remeasurement. Retain the intact survey
  privately and check its dependency on read and commit. Normal recovery,
  inline regeneration, standalone regeneration and overwrite now each
  require zero survey requests. A second interruption during regeneration
  also resumed free. Changed evidence, missing dependencies or invalid
  review or visibility proof required both requests. Altered uncommitted
  survey bytes blocked replacement before spending under the ownership
  rule. Corrected that diagnostic's expected refusal and repeated it.
  Repeated DEV-029 first-write, G and N controls, DEV-003 rejection,
  standalone, Z, AA and AF controls and DEV-024's seven protected
  reports and clean replacement. No new regression observed.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest \
  tests/pydelity/surveying/test_survey.py tests/pydelity/pipeline/test_runner.py \
  tests/pydelity/test_api.py tests/pydelity/config/test_loading.py tests/pydelity/test_context_window.py
```

- **Existing tests.** Both focused runs exited 1 with 106 passed, six
  failed and 28 warnings in 29.08 and 31.92 seconds. Repeated with
  `tests` as the only positional path. Both wider runs exited 1 with
  670 passed, 25 failed and 42 warnings in 125.43 and 127.79 seconds.
  Sorted failed node IDs matched DEV-029. Reran the six focused failures
  by node ID using the same pytest options through `-n 4` with
  `--tb=short`. Six failed in 9.91 seconds. Two expect detailed logs,
  one the provider message, two omit the accounting checkpoint and one
  expects deletion of an unowned temporary file. Preserved the safeguards.
- **Source and records.** Used `.venv/bin/ruff format --no-cache` on the
  three sources. Passed
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on those sources,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  with 100% docstring coverage. Verified imports using
  `.venv/bin/python -B -c` with `find_spec` and `Path.samefile` on the
  package and 12 modules. Checked `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on plan and state and `git diff --check`.
- **Limits and resumption.** Older survey fingerprints and dependencies
  lack this proof and can require fresh work. No migration or version
  changes. Single writer per root. No power-loss, native Windows or
  Python 3.14 checks. No live calls, real charges, obscured content
  recovery, private PDFs, saved runs, issue report edits, changes to
  other roles' artifacts or automatic commit. Retain frame 1. Pause for
  explicit continuation with DEV-008 only. Suggested commit
  `fix(survey): reuse reviewed surveys after equivalent measurements`.

---

### DEV-008 — Resume a visible answer when isolation still fails

`Status`: `DONE` `Depends On`: `DEV-007, DEV-020, DEV-029` `Acceptance`:
`AC-003, AC-004, AC-005, AC-006, AC-007, AC-023, AC-027, AC-028, AC-029, AC-032`

Batch 5 · I-07

**Goal**

Recheck a failed supplement locally only on an authorized execution. Keep the
validated visible answer if the same evidence remains unavailable.

**Affected Area**

`extracting/rendering.py`, `extracting/extraction.py`, `extracting/llm.py`, page
inputs, `pipeline/current.py` and estimates.

**Expected Outcome**

Keep off, absent, failed and present distinct. Preserve the failure diagnostic.
Identical failure permits forward progress without another purchase. Newly
available or changed evidence changes the key. Respect the aligned single-view
contract and keep ordinary images separate. Estimate uncertain work as pending
without rendering hidden views. A denial never creates one.

**Self-Check**

Run `extracting/test_overlays.py`. Use metadata and a sentinel renderer only for
AH2 and AH. Simulate persistent, transient and changed results and two pauses.
Compare request counts, both agents’ evidence IDs, saved metadata, issue and
progress. Verify zero replay on denial and estimate. No real supplement.

**Developer results for the approved revision**

- **Assignment.** Group 3, DEV-008 only. Implemented the correction for
  [F-019](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-019)
  (P1, batch 5, I-07). Reviewer retains formal disposition. Kept the
  approved contracts, names, versions and primary assignments.
- **Inputs.** Repository root on macOS with Python 3.13.9, `tz6/evals`,
  clean entry HEAD `59acb66d85716284e868603243d31622b1893dea`, `src` tree
  `a6f87162b0d13e7a6db2f829fd5aebc05d7ed996` and `tests` tree
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state SHA-256
  prefixes `309a5adf047d96e3` and `bade70aaad3ed6c7`. Incoming source diff
  from `c44abd0` and other input hashes matched DEV-030. Assessed scope
  lines 81–104, 226, 253–268 and 287, design lines 287–334 and 948–1025,
  context lines 180–222, decisions on permission, evidence and reuse,
  review AH, AH2 and lines 2615–2633, verification lines 70–75, 115–118
  and 235 and both supplementary reports including
  `artifacts/issues_to_fix.md` lines 332–347 and
  `artifacts/issues_validation.md` lines 505–523. Final
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `a0317b66f33a3a828c7093798f3d4f892d39586bd63ce969b5a068b7c13c935b`.
- **Reproduction.** Ran `PYTHONPATH=src .venv/bin/python -B -` with review
  A's loopback providers, dummy keys, external sockets blocked, replay
  disabled and disposable roots. Replaced `_supplement` on a blank page
  with AH's absence, AH2's incomplete replay exception or a flat synthetic
  JPEG. Kept the ordinary render and paused document run. AH2 bought one
  survey and four extractions in five calls. All paused. The fingerprint
  stayed equal while the simulated subtotal rose from USD 0.024 to 0.120.
  AH finished on call three. Authorized execution already retried locally
  but the planner rejected every saved failure. Another probe returned an
  image in preflight and failed when rendering it again for the request.
  Two resumes each bought the same visible extraction and verification.
- **Correction.** In `extracting/extraction.py` record a local check in
  memory for this call only. Match the saved supplement metadata and page
  fingerprint. A failed view qualifies only after actual authorized
  rechecking. Estimates cannot supply that proof. Retain the warning and
  failed status, saved issues and review requirements. Use checked absence
  or failure directly. Render a present view again for transmission since
  preflight keeps no pixels. If its status, digest or dimensions change,
  stop that page with an actionable `PdfError` before sending it. Keep
  authorization, visible rendering, neighbor images, costs, storage,
  publication and the shared extractor and verifier request path intact.
- **Progress.** AH and AH2 now both paused after survey and extraction,
  completed with one simplifier request and sent nothing on calls four
  and five. Both finished at simulated USD 0.072. Estimates after failure
  still planned for three attempts or six with review. Stable absence
  and presence estimated zero extraction requests. No estimate changed
  a file or rendered a supplement. No replay on any path. Direct veto
  over a configured grant and default off used ordinary results with no
  supplementary attempt. Wrong grants failed. Matching grants, separate
  loads and both notices agreed with the selected output.
- **Evidence.** At each quarter turn, ran eleven reviewed calls covering
  repeated failure, first availability, changed bytes, absence and failure
  again. Four distinct fingerprints per turn. The original key returned
  with the original evidence. Unchanged reads kept page bytes, timestamps,
  issues and verdicts. Both agents saw the same ordinary image and, when
  present, one identical labeled target of 1688 × 2184 pixels or its turn.
  Verified saved digests and dimensions, ordinary marked copies and no
  stored sentinel bytes. Sync and async standalone reuse sent nothing.
  Failure, absence or different bytes between preflight and send
  stopped without a charge. Each stable retry restored the earlier
  result for free. Ordinary render and provider faults still failed.
  A successful retry extracted once and advanced.
- **Validity.** Enabling review repeated an unreviewed page with both
  agents. An accepted correction and an unresolved objection each survived
  reuse, disabling and re-enabling review. Changed instructions, effort,
  retries, neighbor count, rendering settings, labels, filtered hints and
  visibility proof each required spending approval under a USD 0.000001
  limit. Refusal sent nothing. Reverting required no request or hold.
  Changing instructions with spending allowed used both agents once.
  Overwrite renewed survey and both agents. All five holds released.
  Three pages with mixed evidence retained two breaks on partial selection.
  A changed unselected middle page withheld both breaks. Reversion was free.
  Replacing it required one extraction and two judgments. Changing an end
  page needed one extraction and one judgment. Its neighbor used ordinary
  pixels only. Turning that end page renewed it and its neighbor.
- **Failure paths.** Interrupted a reviewed page before and after rename
  and before and after index commit. Before rename no intact answer existed
  and both agents ran again. The other three resumed with just the
  simplifier. Broken JSON, changed status, missing page, altered review
  proof or wrong hash prevented reuse. Each replacement needed both agents.
  The first probe expected an empty load for broken JSON. Accepted the
  explicit read error and repeated all five. Counted break agents from
  ledger entries after the mock route lacked those labels.
- **Provider controls.** With Anthropic, OpenAI Astra and Google stand-ins,
  the failed page and verifier carried one and two images respectively.
  A present sentinel raised these to two and three. Both agents' target
  digests matched on each provider. Corrected the Google probe to read
  `mime_type` and URL-safe base64. Per response the fixtures recorded
  3,000 input, 600 output and zero cache read and write tokens at simulated
  USD 0.024, 0.048 and 0.018 respectively. Reviewed pending extraction
  estimates were USD 0.339741, 1.02585 and 0.173391. Matching execution
  asked nothing and sent nothing. Declining changed evidence stopped
  before dispatch. Restoring the original needed no consent or request.
- **Regressions.** All 17 Z, AA and AF cases matched before and after.
  Cancellation and failed preparation hid stale results. Unchanged
  resumes were free. Repeated neighbor, language, style, instructions,
  schema, survey, rotation and break settings. Repeated DEV-024's seven
  protected reports and clean replacement, four concurrent five-page
  publication cuts and DEV-028's verified whole pipeline with French
  translation on the approved `irs_form_1040a_1965_scan.pdf`. Each provider
  used 20 responses. Accounting refusal and restoration added none.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest \
  tests/pydelity/extracting/test_overlays.py tests/pydelity/extracting/test_rendering.py \
  tests/pydelity/extracting/test_extraction.py tests/pydelity/pipeline/test_runner.py \
  tests/pydelity/test_api.py tests/pydelity/verifying/test_verification.py
```

- **Existing tests.** Focused before and after runs exited 1 with 123
  passed, nine failed and 31 warnings in 33.43 and 31.15 seconds.
  Identical failed IDs. Reran those IDs with the same options through
  `-n 4` and `--tb=short`. Nine failed in 6.05 seconds. Two expect raw
  provider messages, three expect detailed logs, two omit the accounting
  checkpoint and two expect deletion of unowned temporary files. Kept
  the safeguards. Ran the overlay file alone with the options through
  `--disable-warnings`. All three passed in 2.15 seconds. Repeated with
  `tests` as the sole positional path and all four exclusions plus the
  ignored replay file. Both wider runs exited 1 with 670 passed, 25 failed
  and 42 warnings in 126.48 and 124.58 seconds. Both sets of failed
  node IDs matched DEV-030.
- **Checks.** Passed
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache src/pydelity/extracting/extraction.py`,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  with 100% coverage. Used `.venv/bin/python -B -c` with `find_spec`
  and `Path.samefile` on the package and 16 modules. Checked the step
  counts and assignments, `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on plan and state and `git diff --check`.
- **Limits and resumption.** The checks simulate the renderer outcomes.
  Actual isolation and legibility remain unassessed. A persistently
  unstable image can require another local retry. Single writer per
  root. No power-loss, Windows or Python 3.14 checks. No live requests,
  real charges, obscured content recovery or private PDFs. No changes
  to saved runs, either issue report or other roles' artifacts. No
  automatic commit. Preserve frame 1. Pause before DEV-006 until
  explicit continuation. Suggested commit
  `fix(extraction): reuse visible pages after repeated supplement failure`.

---

### DEV-006 — Distinguish planned requests from fixed ceilings

`Status`: `DONE` `Depends On`: `DEV-028, DEV-030, DEV-008` `Acceptance`:
`AC-023, AC-024, AC-025, AC-027, AC-028, AC-029`

Batch 12 · I-10

Corrected the retained disagreement from the
[group 3 check](#major-issues-after-dev-033). The correction follows
the original results below.
The [seventh check](#seventh-group-3-check-and-correction) also corrected
standalone estimates for translation, schema and projection.
The [eighth check](#eighth-group-3-check-and-correction) corrected spending
plans when a review changes which steps the run can reach before a pause.

**Goal**

Represent every pending producer, reviewer and application retry using the
shared planner. Expose uncertainty before the first decision.

**Affected Area**

`costs/schemas.py`, `costs/budget.py`, `pipeline/runner.py`, `api.py`, `cli.py`
and all step estimators.

**Expected Outcome**

Sum one plus applicable `check_retries` per planned invocation. A fixed maximum
equals that count. Otherwise show null and name each growth condition, including
conditional zero and affected reviewers and models. Reserve reuse for definite
zero. Price expected first attempts and disclose cache assumptions. No
transferable retry allowance, SDK retry count or maximum dollar price.

**Self-Check**

Run `costs/test_budget.py`. AL3 with zero and positive retries. Compare two
provisional translation calls with four after correction and unchanged reuse.
Check disagreement against agreement, reviewer-only work, conditional zero, CLI
wording without an upper bound and Python field types.

**Developer results for the approved revision**

- **Assignment.** Group 3, DEV-006 only. Implemented the estimate change for
  [F-039](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-039)
  (P1 in the formal review, batch 12, I-10). Kept I-11 as a duplicate
  control. Reviewer retains disposition. The approved names and assignment
  boundaries stand.
- **Inputs.** Repository root on macOS, Python 3.13.9, `tz6/evals`, clean
  entry HEAD `3bc893dfd379d12faedf7b879f4a75e76eb2bc4e`, `src` tree
  `8dd77564e94dbbdb76c383006f999c1c3e772061` and `tests` tree
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state SHA-256
  prefixes `44546f3d239fa83d` and `de67ed2d7f47413f`. Source diff from
  `59acb66` and other input hashes matched DEV-008. Assessed scope lines
  226–269, design lines 857–945 and 1268, conditional work and consent,
  context lines 427–469, decisions lines 42–46, 63–71 and 193–207,
  verification lines 88, 177 and 280–285, review AL3 and lines 2956–2973,
  and both full supplementary reports including `artifacts/issues_to_fix.md`
  lines 384–413 and `artifacts/issues_validation.md` lines 559–596. Final
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `a1de1774274fc4c8cf343b6d5036c97398ed40d66cd75e067d07b81b3dd323f0`.
- **Reproduction.** Used `PYTHONPATH=src .venv/bin/python -B -` with the
  review's loopback stand-ins, dummy keys, external sockets and replay
  blocked, disposable roots, blank pages and the approved
  `irs_form_1040a_1965_scan.pdf`. Repeated AL3 with French, document
  only, no pause and translation verification off, on and on again.
  With zero translation retries the first run sent eight requests under
  23. The next confirmation promised at most two. The corrected wording
  required translation review, simplification and two simplification
  reviews. Four ledger rows at simulated USD 0.024 each. The repeat
  was free. Two allowed check retries changed the old maximum to six.
  Each estimator treated the pending jobs as the final set. A review
  could change the inputs to work previously shown as free.
- **Correction.** In `costs/budget.py` count the first attempt of each
  planned producer or reviewer, including unpriced and review-only work,
  plus its own check retries. Preserve first-attempt pricing, rough schema
  sizing, eligible cold writes and shared projection prefix assumptions.
  Exclude SDK retries. Keep the early chain proxy. A possible disagreement
  adds a condition. Count arbitration once the judgments differ.
  `costs/schemas.py` gives each step integer `planned_requests`, string
  list `conditions` and nullable `requests_max`. A fixed maximum equals
  the plan. Conditional zero keeps the model and enabled reviewer visible.
  Only definite zero qualifies for reuse.
- **Disclosure.** Propagate uncertainty to dependent work in the shared
  estimate and `pipeline/runner.py`. Include changes to saved supplementary
  evidence, breaks, joins, outline, translation, schema, mapping and windows,
  plus page ranges, missing uploads and text fallback. Check credentials
  and unknown prices for planned requests even when the maximum is null.
  Retain the separate limit decision and per-request guard. Updated both
  estimate docstrings in `api.py`, the estimate lines and the ordinary
  `cli.py` question. Name the conditions before consent. Reserve “up to”
  for fixed bounds. No maximum dollar price.
- **Translation and holds.** AL3 now shows two planned requests or six
  with two retries, null maximum and USD 0.195785 expected in both cases.
  Correction still sent four. Approval sent two. A single text reproduced
  the supplementary three-request case from two planned. Each repeat sent
  zero and asked nothing. Traced `SpendGuard.reserve` under a high limit.
  All eight initial and four correction holds released, with 12 receipts,
  no gaps and no hold on reuse. Refusing either the ordinary question or
  a USD 0.000001 limit sent nothing. Compared pending steps after the
  first probe also included already completed steps in the read-only plan.
- **Related work.** I-11 gave one fixed independent review. Assembly went
  from definite reuse to conditional zero. Agreement spent one request.
  Disagreement added the arbiter and joiner. Schema review likewise
  changed the projection forecast from reuse to conditional zero with
  the Astra reviewer visible. Approval spent one request. Shortening the
  description added projection and review. Both pairs resumed for free.
  Without the Astra key, approval succeeded and correction stopped before
  projection. Restoring the key and using `--yes` sent just those two.
  Ordinary and limit refusals exited 3 with no sends. Priced and unpriced
  conditional CLI lines showed no upper bound. Removed a stale log sink
  between CLI and Python probes and repeated cleanly.
- **Dependencies.** Enabled break, outline, translation, schema and
  projection review separately on saved answers with plain text off.
  Each ran one verifier. Narrowed an initial overestimate after checking
  that translation reads units independently of outline corrections.
  Translation review left schema and projection reusable. Translation
  and projection each had a fixed one in their isolated cases. With
  synthetic supplement metadata, absence and presence gave zero planned
  extractions and a null maximum. Prior failure gave six planned and
  six maximum. Matching execution was free. Off gave definite reuse.
- **Providers.** Checked JSON fields and agreement of sync and async
  estimates, file snapshots, no sends and the first decision. With all
  seven steps reviewed and French enabled, planned counts were 2, 4, 2,
  6, 4, 2 and 2 in order. Two check retries raised 22 to 66. Nine
  provider retries left the counts unchanged. Expected costs stayed
  USD 3.3920220 for Opus 5.5, 7.766220 for Astra and 2.0646600 for
  Gemini 4 Neon. Each cold run recorded 20 responses with 3,000 input,
  600 output and zero cache read and write tokens each. Totals were
  USD 0.480, 0.960 and 0.360. All receipts matched. Warm runs sent
  nothing even with a USD 0.000001 limit. An unknown model gave one
  warning and an unknown projected cost.
- **Regressions.** On four blank pages each provider rejected six requests
  for context and settled 22. Survey used four against two planned.
  Checked page ranges, chain splits, PDF to text fallback and free reuse.
  Repeated all 17 Z, AA and AF controls for interruption, failed preparation
  and changed settings. Repeated DEV-028's shortened and restored ledger
  checks on all providers. No extra sends on refusal or restoration.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest \
  tests/pydelity/costs/test_budget.py tests/pydelity/test_cli.py \
  tests/pydelity/pipeline/test_runner.py tests/pydelity/test_api.py \
  tests/pydelity/translating/test_translation.py tests/pydelity/test_context_window.py
```

- **Existing tests.** Focused runs exited 1 with 29 warnings. Entry
  144 passed and 11 failed in 34.84 seconds. First pass 127 passed and
  28 failed in 34.10 seconds. Kept the ordinary question and prefixed
  the disclosure. Then 130 passed and 25 failed in 36.11 seconds.
  With `tests` as the only positional path and the same exclusions,
  both wider runs exited 1 with 656 passed, 39 failed and 42 warnings
  in 126.25 and 127.54 seconds. Identical failed IDs. All 25 failures
  from DEV-008 remain. Reran the 14 added IDs with the options through
  `-n 4`, replacing `--tb=no` with `--tb=short --show-capture=no`.
  All 14 failed with 25 warnings in 7.10 seconds. Seven budget cases
  require integer maxima on conditional work. Seven CLI cases expect
  “up to” or “at most” for it. These assertions conflict with the
  approved contract. Left test and guide updates to their owners.
- **Checks.** Passed
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on the five edited modules,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  with 100% coverage. Used `.venv/bin/python -B -c` with `find_spec`
  and `Path.samefile` on the package and 19 modules. Checked assignment
  counts, `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs`
  on plan and state and `git diff --check`.
- **Limits and resumption.** DEV-031 owns realized sizes and counts,
  DEV-032 the grant and admission checks on changes and DEV-033 the
  revised limit and hold checks. No demonstrated dollar-limit breach.
  No live calls, charges, recovery, private PDFs, saved run changes,
  Windows or Python 3.14 checks. Both issue reports and other roles'
  artifacts remain unchanged. Preserve frame 1. Pause for explicit
  continuation with DEV-031 only. No automatic commit. Suggested commit
  `fix(costs): distinguish planned requests from fixed ceilings`.

**Developer correction after the group 3 check**

- **Assignment and inputs.** DEV-006 only, batch 12, I-10,
  [F-039](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-039).
  Kept I-11 as a duplicate control. Rechecked the inputs cited above,
  including both issue reports, the decisions, review AL3, design
  lines 899–945 and the group 3 reproduction. Clean entry at repository
  root on macOS, Python 3.13.9, `tz6/evals`, HEAD
  `f59fca20149794e0a83cecf89142207c5c15e3f7`, `src` tree
  `703a063f763e4d15f7c43fdcc590ee333ddb09ef`, tests unchanged at
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes `8d161a983091e18c` and `86831e20582d8d48`.
  Final `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `0b84c8268d264e5bbf49a18ae41b4e5d6832585c5322862cc908abad06666acf`.
- **Before.** Ran `PYTHONPATH=src .venv/bin/python -B -` with disposable
  roots, loopback provider stand-ins, dummy keys, external connections
  and replay blocked. Used synthetic text pages and the approved public
  scan for downstream checks. On two pages, kept the judge's separation
  and the reviewer's join. Disabled new break reviews and changed only
  survey instructions. An equivalent survey cost one response each time
  before Python raised `SpendDeclinedError`. Interactive acceptance and
  `--yes` exited 3 without a document. Replacing an unrelated third page
  stopped after extraction and one judgment. An unchanged retry worked.
- **Cause and correction.** The provisional assembly estimate considered
  only new independent reviews. Assembly also arbitrates saved differences.
  In `verifying/verification.py`, check bound verdicts quietly before a new
  survey. Match the PDF, model, instructions, judgment settings, rendering
  and prompt version. Skip overwrite when reviews are off. A first pass
  still warned when replacing both pages. In `pipeline/runner.py`, pass
  the existing break plan once the survey is known. Check only verdicts
  retained between current pages. Keep the possibility conditional until
  assembly checks the full inputs and any saved arbiter answer. It prices
  actual jobs before dispatch. No change to reuse, review settings,
  consent enforcement, pricing, file formats or public fields.
- **Resumes.** Python and both CLI modes completed on the first try with
  one survey, one arbiter and one joiner. The CLI disclosed arbitration
  before its one ordinary question. No ceiling on the conditional count.
  Survey review added one response. Replacing only page three sent four
  requests. Replacing just its neighboring verdict sent three. A further
  equivalent survey sent only the survey. Unchanged repeats sent zero
  and asked nothing. Synchronous and asynchronous estimates agreed,
  made no requests and left file bytes, times and identities unchanged.
- **Boundaries.** Saved agreement, overwrite, changed break settings,
  missing, edited and malformed verdicts and replaced pages gave no stale
  arbitration warning with reviews off. Rejecting consent or the initial
  limit sent nothing. Suppressing the disclosure in a stand-in stopped
  after the survey, before arbitration. With USD 0.120 already recorded
  and USD 0.7346775 expected, a USD 1.25 limit allowed the survey.
  Declining the arbiter's USD 2.781315 projected total stopped its send.
  Raising the limit on restart sent just the arbiter and joiner. No
  unresolved attempts or gaps. DEV-033's five-chain control stopped at
  four responses against USD 1.01, then sent ten on override and zero
  on repeat.
- **Counts and dependencies.** With two retries the revision after the
  survey showed three arbiter attempts for Claude and Gemini, six with
  Astra's assembly review. One approval per run. Logged the revised
  estimate before the arbiter and again before joining. I-11 started
  with one review and conditional zero assembly. Agreement sent one,
  disagreement three. AL3 with zero and two retries showed two and six
  planned calls, then three and nine remaining after correction. Both
  sent four and repeated for free. The three paused page cases preserved
  only current verdicts. Rechecked conditional projection, missing Astra
  credentials, correction, refusal and priced and unpriced CLI estimates.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' \
  --tb=line --show-capture=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest \
  tests/pydelity/costs/test_budget.py tests/pydelity/pipeline/test_runner.py \
  tests/pydelity/verifying/test_verification.py tests/pydelity/test_cli.py
```

- **Existing tests.** Before and after, exit 1 with 87 passed, 25 failed
  and 27 warnings in 27.52 and 24.74 seconds. Same eight budget, thirteen
  CLI, three verification and one runner failures. These include the old
  ceiling and wording assertions described above. Replaced the four paths
  with `tests` and `--tb=line --show-capture=no` with `--tb=no`. Exit 1,
  656 passed, 39 failed, 42 warnings in 124.56 seconds. Identical failing
  IDs to the DEV-027 correction. Adding
  `-k 'max_cost or highest_cost or earlier_spend or check_before_spending or stops_before_spending or astra_s_input_total'`
  gave exit 0, 26 passed and 26 warnings in 7.23 seconds.
- **Checks and limits.** Passed the Ruff, formatting, ty and Interrogate
  commands above on the final sources, formatting both edited modules.
  Docstring coverage 100%. Verified nine checkout imports with
  `.venv/bin/python -B -c`, `find_spec` and `Path.samefile`. Checked the
  assignment counts, `node .standards/bin/check.mjs`, Markdown lint on
  plan and state and `git diff --check`. The early survey can still change
  which saved judgments apply. All costs simulated. No live calls,
  obscured content recovery, private PDFs, saved run changes, Windows
  or Python 3.14 checks. No changes to tests, issue reports or other
  roles' artifacts. No formal disposition or commit.
- **Resumption.** Both group 3 corrections are complete. Preserve frame 1
  and the remaining 38 steps. Pause before DEV-034. Suggested commit
  `fix(costs): disclose retained break disagreements before spending`.

#### Seventh group 3 check and correction

- **Assignment.** The user asked for another major-only review and fixes.
  Rechecked all 12 group 3 steps. Reopened and corrected DEV-006 only,
  batch 12, I-10 and
  [F-039](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-039).
  I-11 remains a duplicate control. Same acceptance criteria, approved
  intent, assignments and independent gates.
- **Inputs.** Clean `tz6/evals` at
  `6cf68c78c03b9d2491f0a49b50b784a1de5c5aec` on macOS, Python 3.13.9.
  Source tree `f5bd50f1cef616d16a8d0b11ac79a64c9fdd9fed`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes `548375129a8388ef` and `578c1486e696473b`. The
  committed source diff matched the sixth check. Rechecked active work,
  recovery, context, decisions, verification, scope lines 226–269,
  design lines 857–946, implementation review AL3 and lines 2956–2974,
  `artifacts/issues_to_fix.md` lines 384–413,
  `artifacts/issues_validation.md` lines 559–596 and the original
  reproductions. See also `api.py` lines 410–432, 507–532 and 872–890.
- **Reproduction.** Ran `PYTHONPATH=src .venv/bin/python -B -` from
  the repository root in separate disposable directories with dummy keys,
  loopback stand-ins, external connections blocked and replay disabled.
  Used blank pages and the approved `irs_form_1040a_1965_scan.pdf`.
  On Opus 5.5, set each step to zero check retries and no verification.
  Seeded each folder with `verify_breaks()` for four responses, USD 0.096.
  Enabled only page-break review. With the default pause, `translate()`
  to French, `propose_schema()` and `project()` each planned and sent
  the review, outline and plain version. Each then raised
  `SpendDeclinedError` before reaching its requested step, even with
  no limit or refusal. Explicit `pause=False` worked. With
  `schema_only=True`, direct projection also stopped after the schema,
  even when assembly made the first request.
- **Consequence.** With low effort and 2,000 maximum output tokens per
  step, the initial projection plan priced only USD 0.23487 of new work.
  A USD 0.50 limit therefore allowed three requests before the stop.
  The complete forecast was USD 0.096 + 0.43045 = 0.52645. This shows
  an incorrect initial budget decision. Actual simulated charges stayed
  below the limit.
- **Correction.** In `pipeline/runner.py`, the preview used the full
  run's pause after a saved judgment needed review. It could also omit
  projection after assembly based on the full run's schema setting.
  Standalone calls never pause and direct projection ignores both
  stopping settings. Derive a planning copy from the effective pause,
  selected schema and projection for this call at both entry points.
  Keep the caller's settings, grant, per-request checks, pricing,
  publication and reuse unchanged. Final
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `e8c8fcdf98e1d88fa12909cb326c91a284b120204a7792c99da3fce5ae644fe1`.
- **Results.** All 18 combinations of the three direct calls, sync
  and async Python and simulated Opus, Astra and Gemini completed.
  The plans covered five, four and five requests respectively. Each
  repeat through the other API returned the saved result for zero sends.
  Receipts reconciled with no open attempts or gaps. No run record
  or HTML report. With just one page present, all three calls waited
  for the other page. All completed after resume and with both pages
  current and one selected. Six two-retry cases covered cold starts,
  existing pages, judgments, assembly, translation and complete reuse
  pending review. Preserved conditional zero assembly and three attempts
  per planned job. Corrected a temporary assertion that excluded that
  conditional step from the plan.
- **Boundaries.** The USD 0.50 limit now blocked before any send under
  default, schema-only and document-only settings. Explicit override or
  a limit at the forecast completed with three projection windows. Free
  repeats still worked below prior spend. Missing Astra credentials for
  translation, schema or projection stopped before the review. A schema
  call with no projection key still worked. Full runs matched read-only
  estimates through each pause, both earlier endpoints and no pause.
  Rechecked AL3 at zero and two retries, I-11 agreement and disagreement,
  retained arbitration, missing keys, refusals, corrections and CLI
  disclosure. No relaxation of DEV-032 or DEV-033.
- **Other group checks.** Repeated split and parallel budget controls,
  interruption and publication checks, equivalent measurements on three
  providers, local failure reuse, 1,749 interrupted ledger cuts, four
  unterminated rows, 12 corruptions, 30 malformed checkpoints, 625
  receipt combinations, 1,296 restoration histories and 12 I-59 variants.
  Checked 40 changes to run options and 10 paused schema cases. Compatible
  notes remained readable. Incompatible notes stayed hidden. No other
  major issue reproduced.
- **Existing tests.** Used the preceding DEV-006 pytest command with
  `--tb=no` replacing `--tb=line --show-capture=no` and added
  `tests/pydelity/test_api.py`. Kept the same paid, replay and recovery
  exclusions. Exit 1 before and after with 117 passed, 28 failed and
  29 warnings in 32.38 and 37.06 seconds. Replacing the five paths
  with `tests` gave exit 1 with 656 passed, 39 failed and 42 warnings in
  132.64 and 141.31 seconds. Both comparisons had identical failing
  IDs. The spending filter above exited 0 with 26 passed and 26 warnings
  in 7.97 seconds.
- **Checks and limits.** Passed `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache src/pydelity/pipeline/runner.py`,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  at 100%. Verified 15 local imports via `.venv/bin/python -B -c`,
  `find_spec` and `Path.samefile`. Checked assignment counts,
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs` on the
  plan and state and `git diff --check`. Costs remain estimates. No live
  calls, recovery of obscured content, private PDF or saved run changes,
  edits to tests, issue reports or other roles' records. No Windows
  or Python 3.14 check.
- **Resumption.** Keep frame 1 and all 38 remaining steps. Pause for
  explicit continuation with DEV-034 only. No commit. Suggested commit
  `fix(costs): plan standalone calls through the requested step`.

#### Eighth group 3 check and correction

- **Assignment.** The user requested another major-only review and fixes.
  Checked all 12 steps and corrected DEV-006 only, batch 12, I-10 and
  [F-039](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-039).
  Retained I-11 as a duplicate control, the existing criteria and the
  independent gates. No change to approved intent or formal disposition.
- **Inputs.** Repository root, macOS, Python 3.13.9, clean `tz6/evals`
  at `550acf99ca2f556ce3d216e04e468c7c122b9f16`. Source tree
  `5eeb525c2ce6c6c6b70b260d5456a8e5950ff8df`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. Plan and state SHA-256
  prefixes `621ca7193ff08d7f` and `f5ba4398189007d7`. The committed
  source diff matched the seventh check. Rechecked the active assignment,
  recovery, context, decisions, scope lines 226–269, design lines 778–1026,
  verification, implementation review AC, AL3 and lines 2956–2974, both
  issue reports including the passages in the seventh check, earlier
  reproductions and the pause rules in `api.py` lines 633–641.
- **Before.** Ran `PYTHONPATH=src .venv/bin/python -B -` from the root
  in disposable directories with dummy keys, loopback stand-ins, external
  connections blocked and replay disabled. Two blank pages each had two
  synthetic lines. Independent break judgments disagreed. Used Opus 5.5,
  low effort, no check retries, one concurrent assembly request and 2,000
  output tokens for assembly. USD 0.34 allowed the arbiter to choose two
  joins and then stopped before either join at USD 0.349465 projected.
  With spending allowed, default pauses and assembly review now on, the
  planner expected seven assembly requests and a pause. The verifier
  corrected the decision to keep the lines separate. Only that review,
  simplification and its review ran. No new join meant no assembly pause.
  Python raised `SpendDeclinedError` before translation or schema. CLI
  acceptance exited 3. The guard correctly blocked the omitted step.
  Keeping the decision paused normally. Disabling pauses completed.
- **Correction.** In `pipeline/runner.py`, keep the estimate based on
  current answers. When a saved decision, join or outline review can
  remove an expected pause, disclose the selected later steps, models,
  reviewers and reasons before spending. Use zero planned calls and
  cost with an unknown maximum until the correction determines the jobs.
  Leave mandatory pauses, actual dispatch, eligibility, pricing, consent
  and budget enforcement unchanged. Final
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `7f2a4c144d7ecdec0577cd7cc63a7e97256cfa7239ee0ca92dff24962b185a0e`.
- **After.** Corrected joins now led to one proposal and a normal
  schema pause after four total new sends. The document-only French
  case completed with five. Keeping the joins still paused after seven.
  The CLI asked once and exited 0 on acceptance. Refusal sent nothing.
  With two translation retries and review, the log revised zero to 12
  planned attempts before translation and six remaining before plain
  text. Four translation requests settled. Eight controls covered
  mandatory pauses, outline review and earlier endpoints.
- **Reuse and consent.** In four additional histories, the correction
  made earlier translations or schema work usable again and allowed
  projection to proceed. Confirmed three or four sends and zero on
  repeat. Used cited synthetic values after the empty mock projection
  produced unrelated coverage warnings. Removing the disclosure in
  these four cases and the original schema case stopped before the
  unlisted work. Rechecked missing keys for conditional and unused
  steps. A missing required key stopped before schema. A fresh call
  sent only the proposal and its review.
- **Budget.** With Astra schema review and Gemini projection review,
  USD 0.144 prior plus USD 0.548395 expected fit a USD 0.80 limit.
  Replanning raised the projected total to USD 1.782848. Denial sent
  no schema request. Acceptance added only the two schema requests.
  Checked one ordinary and one limit question, `--yes` with neither,
  and a USD 0.10 initial refusal with just the limit question and zero
  sends. Receipts reconciled with no open attempts or gaps.
- **Regression checks.** Ran the seventh check's ledger and restoration
  controls, 15 range and six window cases, concurrent admission, split
  corrections, publication, remeasurement and local failure reuse.
  With one selected page, changed instructions or enabled review at
  each of seven steps. All 42 refusals sent nothing. Reverting restored
  each original document and domain for free. Rechecked AL3, I-11,
  retained arbitration, window placement and all 18 standalone cases
  with free repeats across the three simulated providers. No other
  major issue reproduced.
- **Existing tests.** Ran the seventh check's focused command plus
  `tests/pydelity/assembling/test_assembly.py` and
  `tests/pydelity/proposing/test_domain_schema.py`. Kept the same paid,
  replay and recovery exclusions. Exit 1 before and after with 190
  passed, 29 failed and 29 warnings in 57.97 and 67.05 seconds.
  Replacing the seven paths with `tests` gave exit 1 with 656 passed,
  39 failed and 42 warnings in 137.41 and 139.67 seconds. Both sets
  of failing IDs matched their baselines. The same spending filter
  exited 0 with 26 passed and 26 warnings in 7.04 seconds.
- **Checks and resumption.** Resolved Ruff's nested condition and line
  length feedback. Repeated the seventh check's Ruff, format, ty,
  Interrogate (100%), 15 local imports, workflow, count, Markdown and
  diff checks. No live calls, recovery of obscured content, private PDF
  or saved run changes, edits to tests, issue reports or other roles'
  records. No Windows or Python 3.14 check. Retain frame 1 and all 38
  remaining steps. Pause for explicit continuation with DEV-034 only.
  No commit. Suggested commit
  `fix(costs): disclose work when an assembly review removes a pause`.

---

### DEV-031 — Count realized chain and projection work

`Status`: `DONE` `Depends On`: `DEV-006` `Acceptance`:
`AC-023, AC-027, AC-028`

Batch 12 · I-44, I-72

The [fifth group 3 check](#fifth-group-3-check-and-correction) covers
the cost of pending outlines and plain text after arbitration.
The [sixth check](#sixth-group-3-check-and-correction) covers pending
ranges and windows, including a corrected stopping point.

**Goal**

Replace proxies as soon as the execution inputs exist, including prior decisions
and mapped furniture.

**Affected Area**

`assembling/assembly.py`, `translating/translation.py`,
`proposing/domain_schema.py`, `projecting/places.py`, `projecting/projection.py`
and the shared planner.

**Expected Outcome**

Count disagreements, independent chains and cuts, language and plain batches,
chosen schema, mapping, actual placed groups, context, ranges and fallbacks.
Recompute serialized sizes, prefix groups, prices and reviews on change. Keep
early unknowns conditional. Recalculate at each later change to the planners.

**Self-Check**

Run `costs/test_budget.py`, `test_context_window.py`. With no retries and review
on, expect ten calls for five chains across one break and four for two
projection windows after mapping a header. Compare a single window, verification
off, split ranges and warm reuse. Cross-check actual stand-in requests.

**Developer results for the approved revision**

- **Assignment.** Group 3, DEV-031 only. Implemented I-44 and I-72 in
  batch 12 under AC-023, AC-027 and AC-028. These are supplementary
  cases. Retained
  [F-039](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-039)
  and I-11 as related regression checks. Formal disposition stays with
  Reviewer. No change to the approved names or step boundaries.
- **Inputs.** Repository root on macOS, Python 3.13.9, `tz6/evals`, clean
  entry HEAD `6066de0d35a798239344811a8040939cc8a0335c`, `src` tree
  `d5ece416160fdf093a86681c8727e91d06a55e3a` and `tests` tree
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state SHA-256
  prefixes `aa5eee57efeadc1e` and `68054147498aeee2`. The source diff from
  `3bc893d` matched DEV-006. Checked scope lines 226–269, design lines
  857–946 and 1138, context lines 427–469, decisions lines 42–46, 63–71
  and 193–207, verification lines 88, 177 and 279–285 and the implementation
  review including AL3 at lines 841–863 and 2956–2973. Read both full
  supplementary reports including `artifacts/issues_to_fix.md` lines
  415–432 and 488–514 and `artifacts/issues_validation.md` lines
  596–613 and 648–665. Checked the approved assignments, conditional
  work and consent and the report correction after DEV-005. Final
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `327d77befa51358145184ee44d431bcd1381aa3bc5676bf7dc30fce4ceeb4cb0`.
- **Reproduction.** Used `PYTHONPATH=src .venv/bin/python -B -` with
  temporary roots, dummy keys, loopback stand-ins, external sockets and
  replay blocked, blank pages and the approved
  `irs_form_1040a_1965_scan.pdf`. Traced plans against sends and ledger
  entries with no pauses or check retries. Before the change there was
  only the early conditional estimate. A single break with five independent
  continuations gave four planned assembly requests and ten actual. With
  review off, two became five. One reviewed chain used two. The document
  only run also sent four setup requests. A saved Town Gazette header
  above a section and a supplied schema gave two planned projection
  requests and four actual after mapping, or one and two without review.
  Leaving the header unmapped kept two with review. Included the heading
  citation in the synthetic answer and repeated without issues.
- **Cause and correction.** The runner treated the first estimate as
  sufficient for the run. It never replaced the early chain and placement
  assumptions when execution learned the verdicts and mapping. Retain
  per-step estimates and refresh them from the pending jobs, including
  zero. Use the existing schema and placement planners. Share the revised
  count, reason and expected cost in Python and CLI logs. Each update
  covers the named pending work and excludes requests already sent.
  The initial confirmation remains a single decision.
- **Assembly and translation.** Count independent chains after arbitration.
  Rebuild each saved cut with its preceding context, prompt, answer hash
  and pending review. Recalculate outline and plain requests after joins
  and plain batches after translation corrections. With no heading on
  any current page, a join cannot add an outline. A saved schema may
  still become stale. Keep that dependency conditional. Rebuild projection
  windows after schema selection and mapping. Size serialized packs and
  context and group projector and verifier prefixes separately, including
  the supplied form before mapping.
- **Replacement requests.** Price each new range, chain window, renewed
  upload request and text fallback from its prepared inputs and the
  role's typical output. Scope replacement details to the task. Count
  check retries once for each invocation. Keep SDK retries out, retain
  first-attempt pricing, the existing request guard and the ledger format.
- **Observed counts.** Ran Claude Opus 5.5, GPT-6.3 Astra and Gemini 4
  Neon stand-ins. All three gave ten before the first of five joins and
  five reviews, five with review off and two for one reviewed chain.
  Expected assembly USD 0.891750, 3.22670 and 0.345210 for ten. After
  the single mapper call and before projection, all three gave four
  with review, two without review and two for the unmapped reviewed
  control. Expected projection USD 0.177020, 0.35404 and 0.120192 for
  four. Counts matched sends. CLI acceptance asked once and showed
  revisions. Refusal exited 3 with no sends. Warm reuse asked nothing
  and sent nothing.
- **Saved work.** A paused verdict gave fixed ten, or 30 with two check
  retries at the same expected price. Disagreement gave two decision
  requests then ten chain requests. Kept the existing disagreement
  review entry. With review off and two retries, planned three then 15
  and sent one then five. Enabling review alone planned 18 and sent
  six. Saved chain cuts at indexes 0–2 and 2–3 gave three reviews
  including the outline, USD 0.297925. Paused mappings gave fixed four
  or two. With concurrency one the shared prefix gave USD 0.1439000
  and distinct equal-length prefixes gave USD 0.177020. Compared form
  fingerprints before and after mapping for both roles.
- **Changes and failures.** For each provider, six context rejections
  on four blank pages led to 22 settled requests. Traced replacement
  estimates for survey ranges, chain windows and outline and schema
  text requests. A check retry on the second survey range added no
  allowance. Two review-only ranges each planned three. Renewing a
  missing upload planned three on Anthropic and Google at USD 0.253715
  and 0.136245. AL3 sent one review then three recalculated plain
  requests. Schema approval left zero projection requests. A correction
  added two on Astra. Repeats were free.
- **Regressions.** With zero and two check retries, 22 and 66 planned
  requests had unchanged expected totals of USD 3.3920220, 7.766220
  and 2.0646600. Twenty settled requests per provider totaled USD 0.480,
  0.960 and 0.360. Checked unknown prices and low-limit reuse, 17 Z, AA
  and AF interruption, failure and pause controls and DEV-028 shortened
  and restored ledgers on all three providers. Refusal and restoration
  sent nothing extra.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest \
  tests/pydelity/costs/test_budget.py tests/pydelity/test_context_window.py \
  tests/pydelity/assembling/test_assembly.py tests/pydelity/projecting/test_projection.py \
  tests/pydelity/proposing/test_domain_schema.py tests/pydelity/translating/test_translation.py \
  tests/pydelity/pipeline/test_runner.py
```

- **Existing tests.** Focused runs exited 1 with 197 passed, 10 failed
  and 27 warnings in 54.95 seconds at entry, 56.92 after the first
  correction and 62.50 after narrowing the outline condition. Identical
  failed IDs. Eight budget cases still expect the old fields or bounds.
  The other two concern leftover temporary files and provider error
  wording. With `tests` as the sole positional path and the same
  exclusions, exit 1 with 656 passed, 39 failed and 42 warnings in
  128.72 seconds. All 39 failed IDs matched DEV-006.
- **Checks.** Passed
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on the ten edited modules,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  with 100% coverage. Used `.venv/bin/python -B -c` with `find_spec`
  and `Path.samefile` on the package and 23 modules. Checked assignment
  counts, `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs`
  on plan and state and `git diff --check`.
- **Limits and resumption.** Estimates remain approximate. Revising a
  forecast grants no authority. DEV-032 owns serialized admission,
  checking changed work against the grant, credentials and budget.
  DEV-033 owns the limit decision and holds. No live calls, charges,
  obscured content recovery, private PDFs, saved run changes, Windows
  or Python 3.14 checks. No changes to the reports or other roles'
  artifacts. Preserve frame 1. Pause for explicit continuation with
  DEV-032 only. No automatic commit. Suggested commit
  `fix(costs): refresh request estimates from execution plans`.

#### Fifth group 3 check and correction

- **Assignment.** The user requested another major-only check and
  correction of confirmed issues. Reviewed all 12 group 3 steps.
  Reopened only DEV-031, batch 12, AC-023, AC-027 and AC-028. This
  corrects the assembly forecast for I-72. I-44 remains the other
  primary case. Kept
  [F-039](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-039),
  I-10 and I-11 as controls. No change to assignments or formal status.
- **Inputs.** Repository root on macOS, Python 3.13.9, clean
  `tz6/evals` at `e20e359613990bf1a60be7a2c6ac7f5ff8b1349f`.
  Source tree `c831f28e85d82290c9cfc4222413878f1d1ced6d`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes `49b9fcf84d84aeff` and `f93ed7c6c755ceee`. The
  committed source diff matched the fourth check. Rechecked the plan,
  context, decisions, scope, design, verification, implementation review
  and both supplementary reports against the inputs above. In particular
  see design lines 857–946 and 953–1026, review AL3 and lines 2956–2974,
  `artifacts/issues_to_fix.md` lines 384–432 and 488–514 and
  `artifacts/issues_validation.md` lines 559–613 and 648–665. Final
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `fb38605eac4b13e4141810e20c937e4db6f27a0f370195d953d257851d583989`.
- **Before.** Used `PYTHONPATH=src .venv/bin/python -B -` with review
  A's setup, temporary roots, dummy keys, loopback stand-ins, external
  connections blocked, replay disabled, synthetic pages and the approved
  `irs_form_1040a_1965_scan.pdf`. On two blank pages, use two independent
  passages and save conflicting break judgments with `verify_breaks`.
  Use Opus 5.5, low effort, zero check retries, only page-break review,
  one assembly request at a time, 2,000 assembly output tokens and plain
  text enabled. Run document-only without pauses. The arbiter selected
  both continuations. With USD 0.144 already spent, two joins added
  USD 0.173350 expected. Replanning omitted the USD 0.032115 pending
  plain-text batch. At USD 0.34 execution sent both joins and the batch
  without a limit decision. Stopping first at USD 0.29 and restarting
  with USD 0.34 correctly blocked all three at USD 0.349465. The
  continuous run settled at USD 0.216. The failure was a skipped
  spending decision, with no actual overrun in this simulation.
- **Correction.** In `assembling/assembly.py` use the same saved joins,
  outline and plain-text planners for initial estimates and after
  arbitration. Price all remaining requests and reviews together.
  Admit just the ready joins and leave the later amounts in the existing
  forecast. Recalculate from the resulting units once the joins finish.
  With no joins left, plan the final requests directly. Keep completed
  decisions out of the count. Preserved the grant, limit, reservation,
  cache, answer and ledger contracts and all public names.
- **Limits and restart.** Both paths stopped at USD 0.349465 before
  either join. At USD 0.36 the first reservation raised the forecast
  to USD 0.369110 and stopped before dispatch. Equality passed. With
  two concurrent joins, USD 0.38 stopped both at USD 0.388755 and
  equality passed. CLI showed three pending requests at about USD 0.21,
  asked once about the plan and once about the limit. Both refusals
  exited 3. Removed the in-process CLI capture handler between temporary
  cases and repeated without closed-stream errors. Checked Python
  rejection, interactive approval, explicit override and free repeats.
  Failed the second join after saving the first. The restart planned
  USD 0.118740, sent nothing under USD 0.28, then sent just the second
  join and plain text under USD 1. The next run reused both.
- **Replanning controls.** Added a heading, tested decisions with two
  joins or none and checked reviews and two retries. For two joins the
  remaining four requests became eight with review and 24 with retries.
  All three providers needed just five reviews on the saved unreviewed
  assembly. The remaining counts fell from five to four to two and the
  repeats were free in both settings. Five independent continuations
  gave ten reviewed requests or five unreviewed. Mapping Town Gazette
  gave four projection requests with review and two without. Leaving it
  unmapped gave two with review. Verified the projected values. Only a
  correction required the missing projection key. Agreement retained
  reuse. Checked conditional disclosure, pauses and concurrent denial.
- **Other controls.** Reverting 29 refused changes across two histories
  required no requests. Checked equivalent measurements, interrupted
  break review publication, default denial and repeated failure of a
  blank-page stub before rendering. Repeated the 20-response runs on
  three providers, the fourth check's two interrupted writes, 1,749
  single cuts, 625 receipt combinations, 1,296 mixed histories and
  12 I-59 cases. No other major issue reproduced.
- **Existing tests.** Used the focused command above before and after.
  Exit 1 both times with 197 passed, 10 failed and 27 warnings in 54.57
  and 55.92 seconds. Same failed IDs. With `tests` as the only positional
  path and the same paid, replay and recovery exclusions, exit 1 with
  656 passed, 39 failed and 42 warnings in 125.98 seconds. All failed
  IDs matched the fourth check. The DEV-033 spending filter exited 0
  with 26 passed and 26 warnings in 7.26 seconds.
- **Checks.** Simplified a nested condition and wrapped one line after
  Ruff feedback. Passed `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache src/pydelity/assembling/assembly.py`,
  `.venv/bin/ty check src --output-format concise`,
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src` at
  100%, 12 checkout imports with `.venv/bin/python -B -c`, `find_spec`
  and `Path.samefile`, assignment counts, `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on plan and state and `git diff --check`.
- **Resumption.** Prices remain estimates until responses arrive.
  No live calls, charges, replay, recovery of obscured content, private
  PDFs, saved run changes, test or issue edits, other roles' artifact
  changes, Windows or Python 3.14 checks. Keep frame 1 and pause before
  DEV-034. No commit. Suggested commit
  `fix(assembly): include pending text work in the budget after arbitration`.

#### Sixth group 3 check and correction

- **Assignment.** The user asked to recheck group 3 and fix only major
  issues. Checked all 12 steps. Reopened and completed DEV-031 only,
  batch 12, AC-023, AC-027 and AC-028. The defect concerns the approved
  forecast for ranges, chain windows and pending reviews. Retested both
  primary cases I-44 and I-72, with
  [F-039](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-039),
  I-10 and I-11 as controls. No new formal finding, changed assignment
  or change to the approved plan's intent.
- **Inputs.** Clean `tz6/evals` at
  `988f176c79c8468fa8359c18bb3a8c636ee7867e` on macOS, Python
  3.13.9. Source tree `e23f4a4eb81ae25a0196dde8fa611a9ce0810b5d`,
  tests `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and
  state SHA-256 prefixes `fec13854e4b20409` and `86d294a6a2275776`.
  The committed source diff matched the fifth check. Rechecked the
  persisted assignment, recovery, decisions, context, approved scope
  and design, verification, formal review, both issue reports and prior
  reproductions. In particular see design lines 857–946, review AL3 and
  lines 2956–2974, `artifacts/issues_to_fix.md` lines 384–432 and
  488–514 and `artifacts/issues_validation.md` lines 559–613 and
  648–665. Final `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `59adc60212b10d3aa1209f45b4e0cfd410d11539ef09849c3c25884aee4ca288`.
- **Setup.** Ran `PYTHONPATH=src .venv/bin/python -B -` at the root
  with temporary working and output directories, dummy keys, external
  connections blocked, local stand-ins and replay disabled. Used blank
  pages and the approved public 1965 scan. Traced revisions, requests,
  holds, remaining prices and receipts. Compared read-only sync and
  async estimates, execution and load. For the reproductions use Opus
  5.5, low effort, zero check retries and 2,000 maximum output tokens
  for the affected step. The failed decision concerns expected cost.
  The stand-ins settled for less than the limits.
- **Survey before.** Pause after surveying four blank pages, enable only
  survey review and reject attachments over two pages. At USD 0.45
  the initial USD 0.439755 fit. After the whole request failed, the
  four separate replacement estimates totaled USD 0.546400. Each
  reservation saw zero pending cost. All four sent without a limit
  decision. With review off, USD 0.212540 grew to USD 0.268520 and
  both requests sent at USD 0.23.
- **Chain before.** Use the four-page `long_pdf` answers, save the
  break judgments, then run document-only without pauses or plain text.
  Reject joins over three images, use one assembly request at a time
  and enable only assembly review. Prior spend of USD 0.192 plus the
  window estimates and outline totaled USD 0.799065. At USD 0.70 both
  joins, both reviews and the outline and review sent. Without review
  USD 0.488215 passed a USD 0.46 limit. Also save a first window with
  `joined=False` and no units with review off. Enable review, correct it
  to join the first three items, then pass the rest. The new join's
  reservation omitted its review and allowed all four requests at
  USD 0.53. Including just that review raised USD 0.468470 to USD 0.559165.
- **Cause and correction.** The grant removed the whole review and
  priced only each prepared replacement. The survey and chain planners
  now size both halves with their available context and the existing
  prompt and output assumptions. A split of a review keeps the answer.
  Process overlapping windows in order, including any remaining cuts
  that become necessary after correcting a saved stopping point.
  Reuse the same target labels before and after preparation. Check the
  parent and disclosed branch, replace only its obsolete review, log
  the count, price and reason and recheck the budget under the admission
  lock. Keep these prices separate from authority to send. Exchange each
  estimate for its reservation once. Keep other costs pending and drop
  only a stopped chain's skipped windows. No change to the grant's scope,
  public outputs, ledger, caching, retry limits or ordinary question.
- **Decisions after.** The split survey planned four requests at
  USD 0.569090 or two at USD 0.269870. Before answers exist, estimates
  use typical lengths. Each prepared request still gets its own check.
  Both limits stopped before any replacement. Equality passed and
  USD 0.569089 stopped. A nested split retained its sibling and stopped
  at USD 0.697865 against USD 0.60 after two definitive rejections and
  zero charges. Direct sync and async runs raised `BudgetExceededError`.
  The CLI displayed four and about USD 0.57 before its one limit
  question. Refusal exited 3. Approval, `--yes` and Python override
  permitted completion to the survey pause. The survey reused for free.
  Fixed counts, missing disclosure and an unrecognized parent each gave
  `SpendDeclinedError` with no extra send or open attempt.
- **Window decisions after.** USD 0.802980 with review and USD 0.488740
  without it both stopped after the rejected whole, preserving eight
  receipts. Override completed both and repeats sent nothing. The saved
  correction stopped at USD 0.541290 after the first review, before the
  new join. A higher limit completed it. Saved two- and three-window
  histories needed only reviews. With two concurrent chains the eight
  forecasts fell to zero one by one. An early stop removed just its
  two skipped jobs. At USD 0.85 two rejected whole joins led to one
  refusal at USD 1.010560 before any window sent.
- **Other controls.** On Opus, Astra and Gemini, all 15 survey and six
  chain cases passed with two check retries, including recursive cuts,
  verifier-only cuts, no review, pending costs and free reuse. Repeated
  five-chain and mapped-header counts and values, prior arbitration
  controls, missing credentials, agreement, refusal and 29 free
  reversions, interrupted publication, measurement and blank-page
  failures. Rechecked 20-response histories with lost and restored
  receipts on three providers, 1,749 torn row positions, 30 malformed
  checkpoints, 625 receipt combinations, 1,296 mixed histories and all
  12 I-59 variants. No other major defect reproduced.
- **Existing tests.** The focused command above exited 1 before,
  during and after with 197 passed, 10 failed and 27 warnings in
  54.52, 53.31 and 56.94 seconds. Same failed IDs. With `tests` as
  the sole positional path and the same paid, replay and recovery
  exclusions, exit 1 with 656 passed, 39 failed and 42 warnings in
  137.90 seconds. All failed IDs match the fifth check. The DEV-033
  spending filter exited 0 with 26 passed and 26 warnings in 7.57 seconds.
- **Implementation checks.** Corrected one temporary check that passed
  the execution override to estimate. Addressed Ruff feedback on
  formatting, imports and argument count. Passed
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on the seven changed
  modules, `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  at 100%. Checked 15 checkout imports via `.venv/bin/python -B -c`
  with `find_spec` and `Path.samefile`, assignment counts,
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs` on the
  plan and state and `git diff --check`.
- **Resumption.** Costs remain estimates. No live calls, charges,
  obscured-content recovery, replay, private PDF or saved run changes,
  issue report or other role edits. No Windows or Python 3.14 check.
  Keep frame 1 and pause for explicit continuation with DEV-034 only.
  No commit. Suggested commit
  `fix(costs): budget for pending survey ranges and chain windows before dispatch`.

---

### DEV-032 — Check each changed job against one disclosed plan

`Status`: `DONE` `Depends On`: `DEV-031` `Acceptance`:
`AC-023, AC-025, AC-027, AC-028, AC-033`

Batch 12 · Consent for conditional work

**Goal**

Bind ordinary consent to this PDF, pages, steps, models, reviewers and disclosed
branches. Enforce the same scope on every execution path.

**Affected Area**

`cli.py`, `api.py`, `__init__.py`, `pipeline/runner.py`, `costs/budget.py` and
`providers/ledger_model.py`.

**Expected Outcome**

Ask once before first CLI spend, including growth risks. Serialize replanning
and admission. Before extra dispatch show the reason, revised count and expected
cost in CLI and Python logs. Check needed credentials and budget again. Stop
outside the grant or fixed bound with CLI exit 3 or `SpendDeclinedError`.
Preserve completed work. An estimate or correction grants nothing.

**Self-Check**

Run `pipeline/test_runner.py`, `costs/test_budget.py`. Replay AL3, added
mapping, disagreement, split, fallback and provisional reuse. Trace update
before send. Exercise initial free work, first spend, missing override key,
undisclosed job, changed model and exhausted bound. Compare yes, refusal,
cancellation and Python without prompts.

**Developer results for the approved revision**

- **Assignment.** Group 3, DEV-032 only. Batch 12 consent checks for
  AC-023, AC-025, AC-027, AC-028 and AC-033. Exercised
  [F-039](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-039)
  with I-10, I-11, I-44 and I-72. Their existing primary and duplicate
  assignments stand. No new primary cases or formal dispositions.
- **Inputs.** Repository root on macOS, Python 3.13.9, `tz6/evals`, clean
  entry HEAD `293559579aae8a11e589478b92b76eb09a6038e2`, `src` tree
  `60ca2eb87c4d55af2c670ba4d0c384213d0e364f` and `tests` tree
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state SHA-256
  prefixes `d03d9bcc976d53b8` and `6f2da368a67a1994`. The source diff from
  `6066de0` matched DEV-031. Read the persisted assignment, frame 1,
  project context, approved plan and inputs. Checked the report correction
  after DEV-005, approved names, conditional work and consent. Scope lines
  226–269 and 291–296, design lines 857–946 and 1134–1140, decisions
  lines 42–46, 63–71 and 193–207, context lines 427–469, verification
  lines 88, 177 and 279–285 and review AL3 and lines 2956–2973 apply.
  Read both supplementary reports in full including
  `artifacts/issues_to_fix.md` lines 384–432 and 488–514 and
  `artifacts/issues_validation.md` lines 559–613 and 648–665.
  Final `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `4decdacac8498fca2a9b25d7cfadb6457b17227a96406743dde463d12f464fe0`.
- **Reproduction.** Ran `PYTHONPATH=src .venv/bin/python -B -` in
  disposable directories with dummy keys, external sockets and replay
  blocked, loopback stand-ins, synthetic pages and the approved
  `irs_form_1040a_1965_scan.pdf`. Corrected the probe's extraction option
  to `concurrent_pages` after the invalid setting sent nothing.
  Bypassing confirmation still allowed eight sends. Changing the wrapper
  model, agent, page, step, run ID or PDF identity also let the run
  complete. A duplicate target and two pages against a fixed count of one
  passed. Clearing the selection after confirmation still sent the survey.
  The runner used the presence of estimates to skip later questions. It
  replaced those estimates without preserving the original scope. The
  provider guard had no record of which jobs the decision covered.
- **Decision.** Snapshot the invocation, resolved settings, PDF, page
  selection and original estimates separately from revised forecasts.
  Show the PDF digest prefix, extraction pages, whole-document scope,
  enabled reviews, models and conditions before spending. Include possible
  changes to provisional reuse. Keep the one ordinary decision and separate
  limit policy. Expire consent on every return, pause, failure or cancellation.
  Expose `pydelity.SpendDeclinedError` and describe it on the sync and async
  execution APIs. Keep estimates read-only and Python noninteractive.
- **Enforcement.** Bind jobs from the execution planners to their step,
  agent, page and target. Check the selected work and remaining budget
  under the accounting lock. Link each permitted increase to its disclosed
  cause. Count the first attempt and retries separately for each invocation.
  Include ordinary and streamed requests, ranges, window cuts, renewed uploads
  and text fallback. Check the wrapper again at the durable dispatch boundary.
  Preserve schema, permission, ledger and publication checks. A revised
  estimate, correction or cost override cannot enlarge consent.
- **Supporting changes.** Passed pending jobs from assembly and translation
  when arbitration, joins or translations change later batches. Tagged
  fallback causes where survey and assembly prepare replacements. Removed
  replaced whole reviews from pending forecasts. Keep per-invocation prices
  and growth reasons private during execution. A comparison caught internal
  details changing equality for direct projection estimates. Limited their
  collection to execution and repeated the comparison successfully. No
  new persisted field, setting, dependency or compatibility alias.
- **Stopped work.** All 11 injected violations stopped before the disallowed
  send with `SpendDeclinedError` and a stopped record. Missing consent,
  changed selection and PDF sent zero. The duplicate stopped after survey
  and one extraction. The other cases sent only the survey. Changing the
  confirmation callback's copy left the original plan intact. An ordinary
  non-streaming stand-in allowed a first attempt and one configured retry,
  blocked the next attempt and blocked both a repeated first request and
  another page borrowing a retry. In a concurrent invalid and waiting pair,
  neither extraction sent. No open attempts, extra receipts or retained
  grants or holds in those checks.
- **Changed work.** AL3 sent one translation review then three plain-text
  requests after a USD 0.10514 update. A transport-only disclosure and a
  fixed two both stopped after the review. Each fresh invocation sent just
  the remaining three. A plain-text-only disclosure blocked extra chains
  even under `--yes`. The first implementation allowed unrelated growth.
  Comparing each kind of invocation corrected it. Preserved arbitration
  for a saved disagreement even with subsequent break verification off.
  The earlier check of the current verification flag wrongly blocked it.
  That case sent one arbiter and five joins. A schema approval left
  projection at zero. A correction required two Astra calls. With the
  Astra key absent only the review sent, and restoring it allowed exactly
  those two calls. Warm reuse asked nothing and sent nothing.
- **CLI, Python and limits.** Checked both logs before dispatch. Five
  independent chains and two mapped windows revised to ten and four
  requests with review. With 2,000 maximum output tokens per step the
  five-chain run started at USD 0.7149550. After four sends the Python
  log showed ten pending requests at about USD 0.89. The revised total
  of USD 0.987750 crossed USD 0.80. Python raised `BudgetExceededError`
  and CLI refusal exited 3 after four sends. A fresh approved call sent
  just ten. Acceptance asked one ordinary question and one limit question.
  An initial overrun asked only the latter. `--yes` asked neither.
  Refusal, terminal end of input and nonterminal input exited 3 without
  sending. Typer wraps Ctrl+C and end of input in the same exception.
  Corrected the initial generic failure and verified Ctrl+C exited 130
  with an interrupted record. Async cancellation while waiting sent zero.
  After a saved survey the first question covered extraction only.
- **Regressions.** Checked review off, single chain, unmapped header,
  disagreement, paused plans, saved window reviews, split ranges,
  independent retry counts, prefix prices and mixed providers. On Claude
  Opus 5.5, GPT-6.3 Astra and Gemini 4 Neon stand-ins, six context
  rejections per provider led to 22 settled requests and zero on reuse.
  Checked lost uploads on Anthropic and Google. Repeated the 20-response
  pricing controls at USD 0.480, 0.960 and 0.360, unknown prices, all
  17 Z, AA and AF controls and DEV-028 shortened and restored ledgers
  without extra sends on refusal or restoration.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest \
  tests/pydelity/pipeline/test_runner.py tests/pydelity/costs/test_budget.py \
  tests/pydelity/providers/test_ledger_model.py \
  tests/pydelity/test_cli.py tests/pydelity/test_api.py
```

- **Existing tests.** All three focused runs exited 1 with 102 passed,
  26 failed and 31 warnings. Entry 28.38 seconds, first pass 30.80
  and final 29.53. Identical failed IDs. With `tests` as the sole
  positional path and the same exclusions the first wider run gave
  655 passed, 40 failed and 42 warnings in 127.15 seconds. Isolated with
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=short --show-capture=no --disable-warnings tests/pydelity/test_context_window.py::test_a_page_range_is_held_to_max_cost_before_it_is_sent`.
  One failed with five warnings in 0.55 seconds. The second range was
  correctly stopped, but the revised plan check displaced its request
  warning. Check the ready replacement's reservation first, then the
  remaining forecast before sending. One passed with five warnings in
  0.44 seconds. Both subsequent wider runs exited 1 with 656 passed,
  39 failed and 42 warnings in 128.33 and 133.47 seconds. All failed
  IDs matched DEV-031. Left Tester assertions and evidence unchanged.
- **Checks.** Passed
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache` on the eleven edited modules,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  with 100% coverage. Used `.venv/bin/python -B -c` with `find_spec`
  and `Path.samefile` on the package and 23 modules. Checked assignment
  counts, `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs`
  on plan and state and `git diff --check`.
- **Limits and resumption.** Estimates remain approximate. DEV-033 retains
  the separate limit and hold work including races, unpriced history and
  unresolved dispatches. No live calls, charges, obscured content recovery,
  private PDF or saved run changes, Windows or Python 3.14 checks. No changes
  to either report or other roles' artifacts. Preserve frame 1. Pause for
  explicit continuation with DEV-033 only. No automatic commit. Suggested
  commit `fix(costs): enforce the disclosed plan before model requests`.

---

### DEV-033 — Keep the limit decision and holds independent of consent

`Status`: `DONE` `Depends On`: `DEV-032` `Acceptance`:
`AC-023, AC-024, AC-025, AC-027, AC-028, AC-033`

Batches 5 and 12 · Limit and admission

**Goal**

Recheck the plan and reserve actual requests under the accounting lock without
admitting waiting jobs after a stop.

**Affected Area**

`costs/budget.py`, `costs/pricing.py`, `providers/ledger_model.py`,
`pipeline/runner.py` and `cli.py`.

**Expected Outcome**

Combine prior spend, remaining expected work and live holds without counting an
in-flight job twice. Reserve each send conservatively. Count dispatches even
without responses. Apply the limit decision at most once per run. A later
override cannot expand the plan. Denial closes admission. Retain unresolved
attempts and free all holds.

**Self-Check**

Run `costs/test_budget.py`, `providers/test_ledger_model.py`. Race two simulated
jobs against a cap at initial and later growth. Include unpriced history, early
exit, retry, range and multi-sheet review. Check worst-case input rate, no
duplicate hold, no waiting send after denial, CLI question count, Python limit
failure, explicit override and safe restart.

**Developer results for the approved revision**

- **Assignment.** The user continued with DEV-033 only. Group 3, batches
  5 and 12, AC-023, AC-024, AC-025, AC-027, AC-028 and AC-033.
  Exercised [F-016](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-016)
  and [F-039](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-039)
  with I-05, I-74, I-59, I-10, duplicate I-11, I-44 and I-72. No new
  primary assignment or formal disposition.
- **Inputs.** Repository root on macOS, Python 3.13.9, `tz6/evals`, clean
  entry HEAD `a624539c8ff261731293c6d592e4f69c0bf6c86a`, `src` tree
  `57c2e1cd005aa0d845e3cd2f154c45317a95b012` and `tests` tree
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state SHA-256
  prefixes `2503cb4be893bd8b` and `52e468f2dd90d9af`. The source diff from
  `2935595` matched DEV-032. Rechecked the assignment, frame 1, approved
  names, plan, report correction after DEV-005, scope lines 226–269 and
  291–296, design lines 749–776, 778–895, 926–946, 972–975 and 1127–1142,
  decisions lines 42–46, 63–71 and 193–207, context lines 427–469,
  verification lines 88, 177 and 279–285, review AC, AL3, B and lines
  2558–2576 and 2956–2974. Read both supplementary reports in full
  including `artifacts/issues_to_fix.md` lines 298–315, 384–465 and
  488–542 and `artifacts/issues_validation.md` lines 466–500, 559–686
  and 1838–1851. Kept the supported boolean API and exclusions.
- **Reproduction.** Ran `PYTHONPATH=src .venv/bin/python -B -` with
  temporary directories, dummy keys, loopback providers, synthetic pages,
  `irs_form_1040a_1965_scan.pdf`, external sockets and replay blocked.
  With USD 1 available, a USD 0.70 reservation and USD 0.40 pending
  passed without a decision. Both jobs sent. Canceling the first check
  while the second waited also let that second job through. With five
  chains, review on, no check retries and 2,000 output tokens per request,
  the revised estimate plus four receipts was USD 0.987750. The first
  reservation increased it to USD 1.007395. At USD 0.99 all 14 sent
  without a limit decision. This demonstrates an omitted check. The
  simulated receipts alone did not exceed that limit.
- **Cause and correction.** In `src/pydelity/costs/budget.py`, send
  checks omitted other pending jobs. The separate replacement check used
  the expected price even when the reservation was higher. Cancellation
  handling covered only synchronous admission. Under the shared lock,
  combine prior spend, outstanding holds and the proposed reservation
  with remaining work from the grant. Exclude the admitted job and add
  zero for an existing hold when rechecking after a settlement. Use the
  same ledger snapshot and one decision. Reject a prior denial before
  consuming another job. Close admission on cancellation throughout the
  reservation and release every hold on exit. Clarified the existing
  warning amounts in `src/pydelity/costs/schemas.py`. Pricing, wrapper,
  accounting, runner and CLI already supplied the required bounds, durable
  attempts, retry counts and decisions. No public shape or version change.
- **Races.** With two jobs queued under the lock, the combined USD 1.10
  forecast and USD 1.01 reservations each stopped both sends with one
  decision. USD 1.00 passed with two sends. The override allowed both
  approved jobs once. Canceling during the check or limit question sent
  neither. After growth, caps of USD 0.99 and 1.01 stopped at projections
  of USD 1.007395 and 1.027040 with only four receipts. Each fresh
  approved run added ten, then zero on reuse. Forced settlement between
  reservation and registration. USD 0.35 settled plus USD 0.40 held and
  USD 0.25 pending passed at USD 1.00. USD 0.50 settled stopped the next
  job at USD 1.15. An unpriced response stopped it with a null projection
  and still required a decision at restart. No holds remained.
- **Decisions.** Python refused by default with `BudgetExceededError`.
  An initial CLI overrun asked one limit question. Later growth asked one
  ordinary and one limit question. Refusal exited 3. `--yes` asked neither.
  A changed role or undisclosed growth still stopped before the extra
  request. Repeated first requests, borrowed retries and an exhausted
  retry stopped too. AL3 settled four after the correction and zero on
  reuse. Checked disagreement, mapped and unmapped headers, one and five
  chains, later reviews, paused work and unchanged repeats.
- **Pricing and images.** Verified ordinary, read, write and zero rates
  on three providers with a four-page attachment and two-page range,
  three images, instructions, tools, output schema, two earlier answers
  and 10,001 maximum output tokens. At 272,000 and 272,001 input tokens
  and 1,111 maximum output, Astra held USD 2.76444 and 5.50668.
  Used the full runner for status because standalone extraction has no
  run record. One sheet plus the clean page passed at USD 4 with an
  enlarged per-image allowance. Four sheets plus the clean page required
  USD 5.006861 and stopped before review. A fresh override repeated the
  unfinished extraction and its review. The next run reused that page without a send.
- **Failures.** Failed intent writes and failed final destination checks
  sent nothing. A definitive 400, ambiguous 500 and canceled send each
  used one attempt and left no charge or hold. The latter two retained
  one unresolved ID each. Added the SDK timing attribute to the temporary
  stream after the first probe timed out. Early close and partial
  cancellation recorded only the closing 201 input and 23 output tokens
  once at USD 0.000224. Empty cancellation retained an open ID. Failed
  writes before and after append left USD 0.024 with one unresolved ID
  and USD 0.048 with none respectively. Refusal added zero, restart one
  and repeat zero. A 35-byte final fragment gave a null projection even
  at USD 100. Approved Spanish work added two responses and retained the
  gap at USD 0.264. The intact control reached USD 0.288.
- **Regressions.** Claude Opus 5.5, GPT-6.3 Astra and Gemini 4 Neon
  stand-ins each gave six context rejections, 22 settled responses and
  zero on reuse. Checked range retries, upload replacement, text fallback,
  split chains and the 20-response runs at USD 0.480, 0.960 and 0.360.
  Repeated shortened and restored ledgers and all 17 Z, AA and AF controls.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest \
  tests/pydelity/pipeline/test_runner.py tests/pydelity/costs tests/pydelity/test_context_window.py \
  tests/pydelity/providers/test_ledger_model.py \
  tests/pydelity/test_cli.py tests/pydelity/test_api.py
```

- **Existing tests.** Entry, first and final focused runs exited 1 with
  116 passed, 26 failed and 31 warnings in 36.14, 33.39 and 37.47 seconds.
  Identical failure IDs. Ran
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=line --show-capture=no --disable-warnings tests/pydelity/costs/test_budget.py tests/pydelity/providers/test_ledger_model.py tests/pydelity/test_context_window.py::test_a_page_range_is_held_to_max_cost_before_it_is_sent`.
  28 passed, nine failed, eight warnings in 17.17 seconds. Seven assertions
  expected fixed ceilings on conditional work, one omitted accounting and
  one expected a retained provider exception cause.
- **Warning regression.** With `tests` as the only positional path and
  the same exclusions, the first wider run exited 1 with 655 passed,
  40 failed and 42 warnings in 124.89 seconds. Isolated with
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=short --show-capture=no --disable-warnings tests/pydelity/verifying/test_verification.py::test_break_requests_sent_at_once_are_held_to_max_cost_together`.
  One failed with five warnings in 2.24 seconds. Adding USD 4 pending
  to two USD 32 holds had changed the reservation warning. Keep the
  `request` amount when reservations alone exceed the limit. Use `plan`
  for an overrun caused by the remaining forecast. Repeated this test,
  one passed with five warnings in 2.87 seconds. Final wider run exited 1,
  656 passed, 39 failed and 42 warnings in 133.92 seconds. All failed
  IDs matched DEV-032. With the same wide command and
  `-k 'max_cost or highest_cost or earlier_spend or check_before_spending or stops_before_spending or astra_s_input_total'`,
  26 passed with 26 warnings in 7.05 seconds.
- **Checks.** Wrapped one long condition after the initial Ruff check.
  Passed `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache src/pydelity/costs/budget.py src/pydelity/costs/schemas.py`,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src` at
  100%. Checked `find_spec` and `Path.samefile` on the package and 25
  modules with `.venv/bin/python -B -c`. Checked assignment counts,
  `node .standards/bin/check.mjs`, `markdownlint-cli2 --no-globs` on
  plan and state and `git diff --check`. The final source diff from
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `1ac55dc77cac5369a48885fa145746c7537e7d1ab9e7682e49630d4297687757`.
- **Limits and resumption.** Token estimates cannot guarantee an invoice
  ceiling. No live calls, charges, recovery of obscured content, changes
  to private PDFs, saved runs, either issue report or other roles' work.
  No Windows or Python 3.14 check. Group 3 complete. Preserve frame 1
  and pause for explicit continuation with DEV-034 only. No commit.
  Suggested commit `fix(costs): include pending work in request budget checks`.

---

### DEV-034 — Bound repeated headers before applying a verdict

`Status`: `DONE` `Depends On`: `DEV-033` `Acceptance`:
`AC-010, AC-028, AC-029`

Batch 6 · I-18

**Goal**

Validate repeated-row counts before indexing, suppressing sources or
constructing a chain, even with an exhausted verdict.

**Affected Area**

`verifying/validators.py`, `assembling/validators.py` and `assembling/chains.py`
including `_row_drops`.

**Expected Outcome**

Apply only counts within the real rows available on the relevant sides. Keep
usable rows and a visible check or non-application issue when the claim cannot
hold. Keep legal header handling and invalid-chain splitting.

**Self-Check**

Run `assembling/test_chains.py`, `verifying/test_validators.py`. AG with −2,
zero, legal and excessive counts, missing rows and a retained verdict. Check the
first assembly, correction and restart for row preservation, diagnostics and no
indexing failure.

**Developer self-check · [F-022](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-022) · I-18**

- **Inputs.** Worked at `/Users/tzz/Projects/private/idi/pydelity` on
  `tz6/evals`, HEAD `8eb705d0bf90d7fc9b2e010422db62da037526e5`,
  source tree `70360303535409f4926d9e92868a03027d05530e`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. The sole entry change
  was the uncommitted [ninth group 3 check](#ninth-group-3-check).
  Preserved it. Entry SHA-256 prefixes for plan and state were
  `c8f6797b97024ae1` and `d1958e9f72b4ab6d`. Reconciled frame 1,
  handoff, approved scope `3b46a2b06efc5746`, design `c3082b239987d61b`,
  context `3ca8d32462a98cf7`, verification `36867857342dd76a` and the
  implementation review `1efaaa02ad1a5b42` including AG at `3bf3db2`.
  Read the full decisions `3ad365ffa85105a0`, `artifacts/issues_to_fix.md`
  `33af226c65e87237` and `artifacts/issues_validation.md` `2a5630af3517b70b`.
- **Reproduction.** Ran `PYTHONPATH=src .venv/bin/python -B -` on macOS
  and Python 3.13.9 with temporary roots, dummy credentials, external
  connections blocked, supplement disabled, the review's A and AG setup,
  blank two-page PDFs and the repository's loopback providers. Count −2
  with one later row gave three strict failures and an `IndexError` in
  `_row_drops` at line 2069 after six responses. Restart failed there with
  zero requests. The upper clamp left negative indexing possible, including
  −1 selecting a real row. An append with one earlier row and two claimed
  repeats among three later rows got a non-strict mismatch. Assembly omitted
  two rows, including one with no earlier counterpart.
- **Change.** In `src/pydelity/verifying/validators.py` require real rows
  for appends and make insufficient earlier rows a strict header failure.
  Check positive counts before matching texts. In
  `src/pydelity/assembling/chains.py` check the effective piece before
  collecting starts, repeats, markers, row or cell omissions and chains.
  Both tables need rows. The count must be from zero through the smaller
  row count. A split also needs a later row after the headers. Skip the
  whole impossible piece with the existing `verdict_not_applied` field,
  item and kept or decision attribution. Remove the clamp and bound
  `merged_rows` on both sides. Inspected `assembling/validators.py`.
  Its continuing cells use the filtered context and its split checks use
  `merged_rows`. No additional guard or change there. No change to public
  names, prompts, file shapes, retry settings or reuse rules.
- **Bounds and retained work.** Used `run_checks` and `apply_verdict`
  on both joins and both verdict sources, with each side missing or
  holding 0–3 rows and counts −100000000, −2, −1, 0–4 and 100000000.
  Of 900 applications, 80 fit and 820 were skipped without suppressing
  a source. All impossible counts had strict check evidence. Compared
  `estimate`, `run`, `load`, repeat and local rebuild after moving only
  the disposable document aside. Thirteen exhausted break cases kept
  every usable row and the diagnostic. Rebuild and repeat added no
  requests. AG kept two tables, all six cells and the picture link. Its
  report showed the skipped piece. With plain text on, seven responses
  then zero. Invalid pieces with separate repeats, a marker and a
  continuing cell left the sources intact while another text piece joined.
- **Corrections.** Checked retries to legal zero on the second and last
  judgment. With independent break verification and assembly review,
  valid zero and one replaced exhausted decisions on the first correction.
  Eleven impossible corrections exhausted three attempts and retained
  the usable decision, including absent tables and empty tables on either
  side. Two more cases retained impossible arbiter decisions with rejected
  corrections. Neither reached the joiner. Compared the actual decision,
  correction failures, checks, rows, omissions and ledger on reuse and
  fresh assembly. An injected failure after the break and cancellation
  after arbitration left six and eight responses. Estimates kept the
  index unchanged. Both resumed at zero cost with no new request.
  Standalone `verify_breaks`, `assemble` and then `run` also reused the
  verdict. Pause after six, refusal at USD 0.0001 and resume sent only
  the remaining plain-text request. Observed running, paused, stopped,
  failed, interrupted and completed records.
- **Controls.** Legal zero, positive append and split, and an append at
  the earlier limit joined once. An append using all later rows reached
  ordinary chain validation. That answer and a separate incomplete answer
  still split with `chain_split` after three attempts, restoring both tables.
  A missing count still failed the field check and implied no header
  omissions. A real row mismatch remained non-strict after one retry.
  Repeated I-49 and I-50 with unchanged flattened and substring comparisons.
  The other AG cases still show the separate grid, swapped amount,
  zero-span and repeated-cell picture problems under
  [F-023](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-023) and
  [F-021](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-021).
- **Providers and downstream.** With plain text off the initial plans
  allowed 18 requests. Opus 5.5, GPT-6.3 Astra and Gemini 4 Neon stand-ins
  each gave six responses for −2 and five for a legal split. The inputs
  held ten and eight 1688 × 2184 images respectively. Each response
  reported 3000 input, 600 output and zero cache read or write tokens.
  Synthetic totals in that order were USD 0.144/0.120, 0.288/0.240 and
  0.108/0.090. No unresolved attempts, extra grants or paid reuse. With
  Spanish translation and 0, 1 and 2 break retries respectively, plans of
  31, 32 and 33 gave 9, 10 and 11 responses, 6, 8 and 10 images and USD
  0.216, 0.480 and 0.198. The null projection retained the uncited window
  and section issues. Document, domain, coverage, ledger and load matched
  on free restart. Fixed the temporary probe's resolved path comparison,
  URL-safe image decoding and `domain_coverage` field before repeating.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=line --show-capture=no --disable-warnings \
  tests/pydelity/assembling/test_chains.py tests/pydelity/verifying/test_validators.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest \
  tests
```

- **Existing tests.** Focused exit 0 with 126 passed and five warnings
  in 64.61 seconds. Wider runs before and after both exited 1 with 656
  passed, 39 failed and 42 warnings in 130.44 and 128.94 seconds. Identical
  failed IDs. Replacing the focused paths with the four failed IDs in
  `assembling/test_reruns.py` and `verifying/test_verification.py` gave
  four failures and five warnings in 4.67 seconds. Two assert provider
  error wording and two assert log messages. All 39 remain unresolved.
  Adding `-k 'max_cost or highest_cost or earlier_spend or check_before_spending or stops_before_spending or astra_s_input_total'`
  to the wider command gave 26 passes and 26 warnings in 7.11 seconds.
- **Engineering.** Wrapped a long condition and shortened one message
  after Ruff flagged two lines. Passed
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache src/pydelity/verifying/validators.py src/pydelity/assembling/chains.py`,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  at 100% using a disposable badge directory. Verified nine checkout
  imports with `.venv/bin/python -B -c`, `find_spec` and `Path.samefile`.
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `e031041f52d0cdb593a4e05ac27c4d1a69591195dca4916b32cc2ea8f5220184`.
- **Limits.** Checked actual application and reassembly of retained
  answers. No migration of already published documents. An in-range
  count cannot prove that the claimed rows mean the same thing. For
  AC-035, update the clipping description in
  `docs/src/content/docs/guides/assembly.md` at the documentation gate.
  No live calls, actual charges, obscured-content recovery, private
  PDF or saved run changes, Windows or Python 3.14 checks. Preserved
  issue reports, tests and other roles' evidence. No commit.
  Suggested commit `fix(assembly): skip impossible repeated header counts`.
- **Resumption.** Linked three references to the formal record after
  the first post-edit check. Passed `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on this plan and `.standards/STATE.md`
  and `git diff --check`. Checked step and primary assignment counts with
  `.venv/bin/python -B -`. After DEV-034, 25 steps are done and 37
  remain. The correction covers 13 of 32 findings and 26 of 77 primary
  cases cumulatively. Preserve all 18 batches, controls, the existing
  handoff and recovery frame 1. No gate reached. Wait for explicit
  continuation with DEV-035 only.

---

### DEV-035 — Keep mixed source components attached to their places

`Status`: `DONE` `Depends On`: `DEV-033` `Acceptance`:
`AC-018, AC-021, AC-028, AC-029`

Batch 6 · I-33

**Goal**

Build each text and non-text component with its actual source when constructing
the inventory.

**Affected Area**

`projecting/places.py` document and leaf construction, `projecting/support.py`
and `projecting/merging.py`. Also `assembling/chains.py` source inventory
for a retained item with both entries and cells, counts of omitted atoms,
and `assembling/validators.py` for coverage of retained content in a chain.
Share the existing content check in `extracting/validators.py`.
Preserve mixed content through `assembling/evidence.py`,
`assembling/prompts.py` and window grouping in `projecting/places.py`.
Include placed pictures from mixed items when ordering cell sources in
`assembling/chains.py`.

**Expected Outcome**

Remove parallel list assumptions. Preserve unpaired material and its
discrepancy, including an item with table and field payloads. Keep real cell and
entry places, independent pictures and the furniture boundary. Never silently
truncate or credit an unrelated component.

**Self-Check**

Run `projecting/test_projection.py`. AJ and AK with four texts and two leaves,
mixed list and picture cases and clean controls. Check matching sources,
retained diagnostic, first merge, pair publication, load and identical resume
without an exception.

**Developer self-check · [F-029](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-029) · I-33**

- **Inputs.** Started clean at `/Users/tzz/Projects/private/idi/pydelity`,
  `tz6/evals`, HEAD `03777ef666f9c606e05164647ac678e585d6badc`,
  source tree `d9e09e9ce5c3098778acb115cf73975b581147c4`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry SHA-256 prefixes
  for plan and state were `cbaae7255641328f` and `6943449fbd3490b1`.
  Reconciled the approved step, handoff and frame 1 with scope
  `3b46a2b06efc5746`, design `c3082b239987d61b`, context
  `3ca8d32462a98cf7`, verification `36867857342dd76a`, the implementation
  review `1efaaa02ad1a5b42` including AJ and AK at `3bf3db2`, decisions
  `3ad365ffa85105a0`, `artifacts/issues_to_fix.md` `33af226c65e87237`
  and `artifacts/issues_validation.md` `2a5630af3517b70b`. The full
  decisions and reports were unchanged from DEV-034.
- **Reproduction.** Ran `PYTHONPATH=src .venv/bin/python -B -` on macOS
  with Python 3.13.9, temporary roots, dummy credentials, a blank page,
  loopback providers, external connections blocked and supplement disabled.
  After three strict failures AJ kept the `content` issue and four texts
  from two cells and a field. Only the cells had source IDs in the parent
  list. Both `unsupported` and quote resolution raised `IndexError` in
  `projecting/support.py` at lines 144 and 256. AK failed at
  `coverage_sections` after six responses and failed on restart with
  zero more. Neither domain nor coverage loaded.
- **Change.** In `src/pydelity/projecting/places.py`, build each printed
  part with its owning unit, entry or cell, component and optional marker.
  Rows and units share child parts. Child text starts at zero in its own
  source and still takes up space in the parent. Keep markers out of
  source offsets. Use these parts in `support.py` for gaps, quotes and
  copies, and in `merging.py` for styles. Entries precede rows without
  changing source IDs. Keep state and picture evidence on the unit.
  No change to public formats, prompts, retries or reuse decisions.
- **Assembly dependency.** Combining entries and cells first exposed an
  `AssemblyError` before projection. In `assembling/chains.py`,
  `_item_atoms` returned after collecting entries, while `_unit_atoms`
  expected both. Collect both sets, using a whole item only when neither
  exists. Added this local dependency to the affected area. Two entries
  and two cells passed `check_atoms`. Missing or duplicating either an
  entry or a cell still failed in all four controls.
- **Results.** AJ now has four texts with four sources. AK publishes a
  matching pair. The parent prompt and value span [5, 10) and [11, 15).
  The cells start at zero and end at 1 and 2. Quoting the prompt credits
  only it. A null answer retains `content`, `window_uncited` and
  `section_uncited`. Used `.venv/bin/python -B -` with
  `git archive HEAD src/pydelity` in a disposable root to repeat the
  two failures in a separate interpreter. The changed checkout completed
  that same run without changing the window bytes, document or ledger.
  Load and another restart agreed. Zero new requests or cost.
- **Inventory and support.** Nine mixed and seven clean inputs with
  plain text off planned 15 requests and used six or four respectively,
  including one projection. Checked four and six texts, options, entries,
  empty cells, false states, picture text and separate pictures. All
  payloads together gave ten texts and eleven gaps. Generated descriptions
  stayed out of printed text. Checked source slices and IDs. Thirteen
  copy and quote cases included cross-component matches, repeated words
  with no unique match and direct cell selection. A styled quote across
  entries, cells and a prompt kept markers, bold, italic and underline.
  The cell retained its fill. Only the field value remained uncovered.
- **Boundaries.** A cell alone left the picture and link uncovered.
  A picture citation without a record citation to its cell left the
  link uncovered. Both together credited the link and left the sibling
  cell visible. Checked loaded section details against gaps and HTML
  ranges. Mixed and ordinary furniture left only the body gap. Four
  extraction and two projection correction cases included successful
  retries, accepted corrections and rejected replacements. Only the
  retained answer contributed. No retries for coverage alone.
- **Failure and reuse.** Forced a coverage failure, cancellation before
  publication and an error writing the second file. Observed running,
  failed and interrupted records. Incomplete pairs stayed hidden, also
  after removing coverage in disposable copies. Estimates left
  `current.json` unchanged. Restart rebuilt both files without another
  request. Pauses after one, four and five responses, then a refused
  USD 0.0001 limit, preserved the ledger. Only projection remained.
- **Providers.** Opus 5.5, GPT-6.3 Astra and Gemini 4 Neon stand-ins
  with projection verification planned 18 requests each. Mixed and
  clean controls used seven and five responses, 21000/15000 input
  tokens, 4200/3000 output, zero cache reads or writes and three or one
  1688 × 2184 images. Synthetic totals respectively were USD 0.168/0.120,
  0.336/0.240 and 0.126/0.090. No outstanding attempts or extra grants.
  Standalone projection updated the run record and reused the same
  domain, coverage and ledger. Corrected the temporary checks for that
  record change, a missing import and the required null styles on an
  unstyled entry before repeating them.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=line --show-capture=no --disable-warnings \
  tests/pydelity/projecting/test_projection.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=line --show-capture=no --disable-warnings -n 4 \
  tests/pydelity/projecting/test_projection.py \
  tests/pydelity/assembling/test_chains.py \
  tests/pydelity/verifying/test_validators.py \
  tests/pydelity/report/test_html.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest \
  tests
```

- **Existing tests.** Projection alone passed 50 with five warnings
  in 34.82 seconds. With the assembly change the focused run passed
  191 with 28 warnings in 38.28 seconds. Both exited 0. Wider runs
  before and after exited 1 with 656 passed, 39 failed and 42 warnings
  in 124.75 and 126.90 seconds. The sorted failure IDs were identical
  to each other and the DEV-034 baseline. All 39 remain unresolved.
- **Engineering.** Wrapped long calls and passed the parent place
  to the table helper after Ruff flagged argument count. Passed
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache src/pydelity/projecting/places.py src/pydelity/projecting/support.py src/pydelity/projecting/merging.py src/pydelity/assembling/chains.py`,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  at 100% with a disposable badge. Verified eleven checkout imports
  with `.venv/bin/python -B -c`, `find_spec` and `Path.samefile`.
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `85477f01b4c6c49b48d5e5f1489ab0b459ba6e368ef77878b130909546ab88a6`.
- **Limits.** This corrects inventory and local merge. Already published
  pairs are not migrated. Existing restrictions on broad citations remain.
  No live calls, actual charges, obscured-content recovery, private PDF
  or saved run changes, Windows or Python 3.14 checks. Preserved tests,
  issue reports and other roles' evidence. No commit. Suggested commit
  `fix(projection): keep mixed content with its source place`.
- **Resumption.** Passed `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on this plan and `.standards/STATE.md`
  and `git diff --check`. Checked assignment counts and controls with
  `.venv/bin/python -B -`. After DEV-035, 26 steps are done and 36 remain.
  The assigned implementations cover 14 of 32 findings and 27 of 77
  primary cases. Preserve all 18 batches, resolved controls, the ninth
  group 3 check, the handoff and recovery frame 1. No gate reached.
  Wait for explicit continuation with DEV-036 only.

#### First group 4 check and correction

- **Assignment.** The user requested a major-only check and fixes before
  continuing. Reviewed all three group 4 steps in batch 6. Reopened
  only DEV-035,
  [F-029](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-029)
  and I-33 for the source inventory that assembly checks before copying.
  Both failures below concern that check. The bounds in DEV-034
  ([F-022](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-022),
  I-18) and key rules in DEV-036
  ([F-030](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-030),
  I-28) remain controls. No change to approval, contracts, names, primary
  assignments or formal disposition.
- **Inputs.** Started clean at `/Users/tzz/Projects/private/idi/pydelity`,
  macOS, Python 3.13.9, `tz6/evals`, HEAD
  `518f5ae33ab2d3c992920c4195a521f7530ed0f3`. Reviewed the three commits
  since `8eb705d0`. Source tree `40d64f2abea8a057ae925923db3996da40d418b1`,
  tests `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes `512b9ae2801854ba` and `7df6ddc75cd2bdb0`. Rechecked
  handoff, frame 1, approved scope, design including lines 667–675 and
  1034–1056, context, verification, decisions, implementation review,
  original reproductions and both supplementary reports. These inputs
  matched the hashes in the original DEV-035 check.
- **Reproduction.** Ran `PYTHONPATH=src .venv/bin/python -B -` with the
  review's offline setup, dummy credentials, temporary roots, blank pages,
  loopback providers, external connections blocked and supplement disabled.
  On two pages, append two one-row tables with zero headers. Copy both
  rows into one table. A retained field on the first item lost both
  prompt and value. A picture or text on the second item also disappeared.
  Only the four cell texts remained. Joining two text items lost an extra
  field. With a table on the first text item, the whole reference counted
  its cells but copied only text. The final `check_atoms` raised
  `AssemblyError` on the first run and on every restart.
- **Overlapping omissions.** Use two two-row tables and two retained
  pieces for the same items. Append with one repeated header and merge a
  split row with zero headers and a repeat of its first cell. Both counts
  fit. The duplicate verdict warning remained. Copy both earlier rows and
  the second later row. A set counted the first later cell once, but the
  row and cell omissions counted it twice in `check_atoms`. Both piece
  orders stopped assembly, including restart with zero requests.
- **Correction.** Share the existing field check in
  `src/pydelity/extracting/validators.py` with
  `assembling/validators.py`. Require a whole copy of any chain item
  with extra content. In `assembling/chains.py`, retain the count for
  each omitted source. Check each source once across omissions and units
  before copying. Preserve the original diagnostics and the existing
  strict assembly `coverage` check, retries and `chain_split` path.
  No change to projection hints, header bounds, schema rules, request
  identities or publication.
- **Results.** All eight mixed cases preserved the items on both pages.
  Clean text and table chains joined. All ten loaded and resumed without
  a request. Both overlap orders split and kept all eight cells with no
  omissions. A single valid repeat and an identical duplicate each
  omitted the header once. Accepted a safe split and a clean join on the
  first correction. Rejected two lossy corrections through three attempts
  each. Checked windowed validation, independent neighboring chains,
  repeated items, box links and whole fields, pictures and formulas with
  and without extra content. No loss on a whole copy.
- **Reuse.** Used `.venv/bin/python -B -`, `git archive HEAD src/pydelity`
  in a temporary directory and separate interpreters. Reproduced both
  failures on the committed source, including reversed omissions. The
  checkout finished those runs with unchanged chain files and ledger,
  zero planned and actual requests and zero cost. A completed document
  written by HEAD was reused unchanged, including its missing field.
  With the document set aside in a disposable copy, local assembly
  restored the field without a request. No migration of published results.
- **Interruption.** Forced failure and cancellation after the join was
  saved. Both runs went from running to failed or interrupted with nine
  responses and no document. Estimates left the current index untouched.
  Both completed with zero additional requests. Paused after 1, 5, 6, 9
  and 10 responses. Refusal at USD 0.0001 preserved the ledger. Only
  projection ran on resume. Corrected a fixture name collision and an
  indentation error in temporary checks before repeating them.
- **Group controls.** Repeated 900 AG applications across both sources,
  missing and empty tables, negative, zero, legal and excessive counts.
  80 applied and 820 were skipped. Thirteen exhausted cases retained
  their rows. Zero replaced a bad decision. Corrections of −2 and 3
  failed without replacing a legal zero. Rechecked AJ and AK with 16
  mixed and clean inventories and 13 copy and quote cases. Ran
  `PYTHONPATH=src .venv/bin/python -B -c` for 342 key structures, 36
  applicable node pairs, 63 fallback cases and 100 object merges.
  Eleven retained schema and citation cases passed, including an
  invalid referenced key, a valid one and same-window duplicates.
- **Together.** Two sections each cited a cell. Used Opus 5.5, GPT-6.3
  Astra and Gemini 4 Neon stand-ins with 0, 1 and 2 assembly retries
  respectively. Each saw a mixed table, with duplicate and single keys
  for a zero header count, then a negative count with styles off. Both
  cells kept support and the field remained uncovered. Duplicate keys
  left two records and a warning. A valid key merged to one. Estimates
  allowed 23, 25 and 27 requests. Actual responses by provider were
  15/13/16, 16/14/16 and 17/15/16. Synthetic totals were USD
  0.360/0.312/0.384, 0.768/0.672/0.768 and 0.306/0.270/0.288. Each
  response reported 3000 input and 600 output tokens with no cache use.
  Each case sent 12–16 images at 1688 × 2184. No unresolved attempts.
  Load, free restart and paired rebuild after moving the temporary
  coverage file agreed.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=line --show-capture=no --disable-warnings -n 4 \
  tests/pydelity/projecting/test_projection.py \
  tests/pydelity/assembling/test_chains.py \
  tests/pydelity/verifying/test_validators.py \
  tests/pydelity/report/test_html.py \
  tests/pydelity/assembling/test_assembly.py \
  tests/pydelity/extracting/test_validators.py \
  tests/pydelity/proposing/test_validators.py
```

- **Existing tests.** The focused run exited 0 with 273 passed and
  28 warnings in 45.09 seconds, then 43.87 seconds after counting
  omissions. Repeated the wider DEV-035 `tests` command above verbatim,
  retaining the paid, replay and recovery exclusions. Before, after
  the mixed check and after counting omissions it exited 1 with 656
  passed, 39 failed and 42 warnings in 125.43, 127.30 and 125.13 seconds.
  Sorted failure IDs matched each other and DEV-036. With the focused
  flags and the eight failing node IDs in assembly, extraction, break
  verification, proposal and pipeline, all eight failed again in 6.65
  seconds with 26 warnings. Four error matches, two log assertions and
  two leftover file assertions. All 39 remain unresolved.
- **Engineering.** Passed `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache src/pydelity/assembling/validators.py src/pydelity/assembling/chains.py src/pydelity/extracting/validators.py`,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  at 100% with a temporary badge. Verified 17 imports with
  `.venv/bin/python -B -c`, `find_spec` and `Path.samefile`.
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `0b6b0d8be74bef472ff127ef653513d75a6c8c24c5ebed384d99000b0723ccac`.
- **Limits and resumption.** No live calls, real charges, recovery of
  obscured content, private PDF or saved run changes. No Windows or
  Python 3.14 run. Preserved tests, reports and independent evidence.
  Suggested commit `fix(assembly): reject joins that lose or double-count sources`.
  No commit. Passed `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on this plan and `.standards/STATE.md`,
  and `git diff --check`. Checked the assignment counts, input hashes,
  unchanged ninth group 3 entry, controls, frame 1 and continuation
  with `.venv/bin/python -B -`. All 18 batches remain. After correction
  27 steps are done and 35 remain. No gate reached. Pause for explicit
  continuation with DEV-037 only.

#### Second group 4 check and correction

- **Assignment.** The user requested another check for major problems
  before continuing and asked for fixes. Reviewed group 4, batch 6.
  Reopened DEV-035, [F-029](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-029)
  and I-33 for two losses of retained content during request preparation.
  Rechecked DEV-034 ([F-022](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-022),
  I-18) and DEV-036 ([F-030](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-030),
  I-28). No further major issue found in those steps. The approved
  source inventory, names and assignments still apply.
- **Inputs.** Started clean at `/Users/tzz/Projects/private/idi/pydelity`,
  `tz6/evals`, macOS, Python 3.13.9, HEAD
  `bef5d07fbacd2f458276655e1efd9e2725f2e42f`. Source tree
  `f410e2e8bf88281324a1da02341dbe4afa0d5eec`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes `5135214a970e03d1` and `e0e19566eea357aa`. Checked
  the approved plan, handoff, frame 1, scope, design including source
  inventory and picture links, context, verification, implementation
  review and original reproductions. These inputs, the decisions and
  both full supplementary reports matched the original DEV-035 hashes
  for those artifacts. The source changes since `518f5ae` matched the
  first group 4 check.
- **Reproduction.** Used `PYTHONPATH=src .venv/bin/python -B -`,
  blank pages, temporary roots, dummy credentials and loopback providers
  with external connections blocked and the supplement disabled. Keep
  a one-row table with two cells and a picture on the same item after
  three failed content checks. Point the picture at its own first cell
  or link two such items to each other. All items were placed, yet
  there was no projection request. Five or ten gaps had no window.
  Another picture linked to the first table also disappeared. A separate
  neighbor survived on its own. When a mixed item belonged to an outer
  table, a picture of the inner table disappeared in both reading orders.
  Only two of three items reached projection. Restarts repeated the loss.
- **Cause and correction.** In `assembling/evidence.py`, unique links
  could form a loop. Every member waited for another member's window.
  Detect loops along the unique links and mark their edges as conflicts
  at both ends. Keep independent links, broken links and links with
  multiple owners distinct. In `projecting/places.py`, grouping stopped
  at direct children. Follow all placed descendants iteratively. A
  missing or excluded owner leaves its placed child independent.
  Keep reading order and the original section and furniture rules.
- **Second loss.** With both item text and printed picture text, the
  latter replaced the former in the shared `text` field in all six
  mixed cases. In one case a styled stretch still contained the first
  text. In the others the proposal, projection and verification requests
  lost it entirely. In `assembling/prompts.py`, put both on separate
  lines in the existing field and include their requested stretches
  in order. Keep the original texts, offsets, cells, diagnostics and
  separate citations. No change to stored formats or reuse rules.
- **Results.** All nine link cases offered every placed item once on
  first run and restart. All gaps had a window. Checked both directions
  of each conflict and retained the separate child of a self-linked
  table. All eight text cases, including text alone and picture alone,
  gave the expected text and styles. Verified a three-item group across
  a 40-token cut, the extra heading when moving a picture across
  sections and independent placement when the owner's section was left
  out. With `PYTHONPATH=src .venv/bin/python -B -c`, compared four
  items with each possible owner or none and all placement subsets
  against independent upward walks. All 10,000 combinations passed.
  A chain of 5,001 items and a loop at its end passed without recursion.
- **Providers.** Used the Opus 5.5, GPT-6.3 Astra and Gemini 4 Neon
  stand-ins with a nested table and styles on, then a self-link with
  styles off. Quoted the two texts, copied an independent picture's
  text and copied the second cell. All six verified results had four
  correct source ranges, including 0–12 and 27–31 on the mixed item.
  Unused cells, picture content and links stayed uncovered. Estimates
  allowed 18 requests each. Each run recorded seven responses, 21,000
  input and 4,200 output tokens, zero cache use, three 1688 × 2184
  images and no unresolved attempts. Synthetic costs per run were
  USD 0.168, 0.336 and 0.126 respectively. Load, free restart and local
  rebuild after setting aside the temporary coverage file agreed.
- **Reuse.** Ran `.venv/bin/python -B -` with
  `git archive HEAD src/pydelity` in temporary storage and a separate
  interpreter for each version. Restarted five proposed-schema and
  four user-schema runs from HEAD. Both ordinary controls including
  styled text needed zero requests. Nested links needed only projection.
  Loops or overwritten text changed the shared evidence and refreshed
  the proposal or mapping and projection. Estimates allowed 0, 3 or 6
  requests. Each fresh server rejected the previous upload with HTTP
  404 when a schema request needed it. One upload and retry succeeded,
  with one schema response charged in the synthetic ledger. Documents
  were unchanged. Every subsequent restart needed zero requests.
- **Failures and controls.** Forced a failure during coverage, canceled
  pair publication and failed the coverage write. No partial pair
  loaded. Each resumed with its six responses, no requests and the
  original quoted source. Paused after 1, 4 and 5 responses. A budget
  of USD 0.0001 stopped projection without changing the ledger. Resume
  needed only projection. Repeated Z, AA and AF from the implementation
  review before and after the fix using the public 1965 form and blank
  pages. Four cancellations, six preparation failures and three partial
  page pauses gave identical results across versions. A changed language
  refreshed translation and simplification. A user schema refreshed
  mapping. Only the unchanged break settings reused the earlier break.
  Corrected temporary checks for output directory identity, a missing
  nullable picture style field and the expired mock upload above.
- **Group controls.** Repeated 900 AG header applications, 80 applied
  and 820 skipped, thirteen exhausted cases and corrections of −2, 0
  and 3. Checked valid repeats, overlapping omissions, chain splits,
  whole items, mixed corrections, boxes and adjacent chains. Repeated
  AJ and AK with 16 inventories and 13 copy and quote cases. Rechecked
  342 key structures, 36 node pairs, 63 fallback cases, 100 object
  merges and eleven retained schema and citation cases. All passed.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=line --show-capture=no --disable-warnings -n 4 \
  tests/pydelity/projecting/test_projection.py \
  tests/pydelity/assembling/test_chains.py \
  tests/pydelity/verifying/test_validators.py \
  tests/pydelity/report/test_html.py \
  tests/pydelity/assembling/test_assembly.py \
  tests/pydelity/extracting/test_validators.py \
  tests/pydelity/proposing/test_validators.py \
  tests/pydelity/proposing/test_domain_schema.py
```

- **Existing tests.** With
  `--deselect=tests/pydelity/proposing/test_domain_schema.py::test_a_failed_schema_request_stops_with_the_provider_s_error_and_keeps_the_rest`
  the focused run exited 0 with 311 passed and 28 warnings in 62.16
  seconds. The complete command above exited 1 with 311 passed, one
  failed and 28 warnings in 58.48 seconds. The existing error message
  assertion at line 556 expected the provider's wording and received
  the HTTP 400 summary. Repeated the wider DEV-035 `tests` command
  above with the same paid, replay and recovery exclusions. Before and
  after, exit 1 with 656 passed, 39 failed and 42 warnings in 128.19
  and 125.13 seconds. Sorted failure IDs matched each other and the
  first group 4 check. All 39 remain unresolved.
- **Engineering.** Passed `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache src/pydelity/assembling/evidence.py src/pydelity/assembling/prompts.py src/pydelity/projecting/places.py`,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  at 100% with a disposable badge. Verified 20 checkout imports with
  `.venv/bin/python -B -c`, `find_spec` and `Path.samefile`.
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `501ccbfc34d4dd36a3affd15832d1625f9531e378646f88ca6222f43f17aca07`.
- **Limits and resumption.** No live calls, real charges, obscured
  content recovery, private PDF or saved run changes. No migration,
  Windows or Python 3.14 run. Preserved tests, issue reports and
  independent evidence. Suggested commit
  `fix(projection): preserve mixed text and linked pictures in model requests`.
  No commit. Checked `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on this plan and `.standards/STATE.md`,
  `git diff --check` and assignment counts, hashes, earlier checks,
  blocker and frame 1 with `.venv/bin/python -B -`. After correction
  27 steps are done and 35 remain. No gate reached. Pause for
  explicit continuation with DEV-037 only.

#### Third group 4 check and correction

- **Assignment.** The user requested another major-only check and
  corrections before proceeding. Reopened only DEV-035,
  [F-029](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-029)
  and I-33 for a crash in the inventory of pictures in joined cells.
  Rechecked DEV-034 ([F-022](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-022),
  I-18) and DEV-036 ([F-030](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-030),
  I-28). No further major issue found. Same approved intent, names,
  primary assignments and recovery frame 1.
- **Inputs.** Started clean at `/Users/tzz/Projects/private/idi/pydelity`,
  macOS, Python 3.13.9, `tz6/evals`, HEAD
  `1a9c4c1f11aa180f0e11ca477806990f71802d02`, source tree
  `eb2b4fc6cc41908f4a40a90771b4b469c75914ec`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes `57aa329dc8a29d4a` and `f9d50cd28f1c7e27`.
  Reconciled the handoff, all five group 4 commits since `8eb705d`,
  requirements, design including lines 427–443 and 667–673, context,
  verification, implementation review and original reproductions.
  The second correction matched its recorded source digest. The
  approved inputs, decisions and both full supplementary reports
  matched the original DEV-035 hashes.
- **Reproduction.** Used `PYTHONPATH=src .venv/bin/python -B -` with
  blank pages in temporary roots, dummy credentials, loopback providers,
  external connections blocked and supplement disabled. Append two
  one-row, two-cell tables with zero headers. On page two retain a text
  item with a picture placed in the first cell of that page's table.
  Copying both rows worked. Naming the same four cells individually
  raised `KeyError` for `p0001-002` at `assembling/chains.py:843`
  after seven responses. Also failed with an extra table holding the
  picture and after an accepted correction from rows to cells. Each
  saved answer failed on restart with zero new requests. A plain
  figure worked.
- **Cause and change.** `_placed_cells` keeps actual picture placements
  on mixed items. `_cell_figures` sorts those pictures with figures
  the answer names, but `ChainContext.figure_order` indexed only items
  declared as figures. In `src/pydelity/assembling/chains.py` include
  the IDs already in `self.placed` in the same page and item order.
  Leave the offer list, validation, cell addresses, diagnostics, request
  identities, formats and publication unchanged.
- **Results.** The three failures and two controls completed, loaded
  and resumed. Compared row and cell answers for seven item kinds on
  either page with styles off and on respectively. All 14 had matching
  units, links in both directions, independent picture and text gaps,
  passing window checks and free restarts. The six mixed kinds kept
  `content`. A split row kept five placed and offered pictures in
  source order with both orders of the offered IDs. A second answer
  corrected an invalid assignment. An unknown ID or naming an already
  placed picture exhausted three attempts and split safely. Three
  invalid verifier corrections left the valid join intact.
- **Boundaries.** A real repeated header left the picture on the
  correct data cell. Counts −1 and 3, a missing table and an empty
  table skipped the join with `verdict_not_applied` and retained the
  available rows and placement. A neighboring chain still joined.
  A lossy text join split independently. Missing and invalid cell
  addresses supplied no link. Page furniture contributed no text or
  picture gaps. The flow table retained its separate link gap.
- **Restart and interruption.** Used `.venv/bin/python -B -` and
  `git archive HEAD src/pydelity` in temporary storage. With separate
  interpreters, reproduced the three failed document-only runs twice
  each on HEAD. The checkout completed all five runs including the
  two successful controls, with zero estimated and actual requests,
  zero additional cost and unchanged page, break and chain files and
  ledger. The control documents were unchanged. Forced an exception
  and a cancellation in `_cell_figures`. The failed and interrupted
  runs exposed no document. Both resumed from seven responses with
  no request. Estimates left `current.json` unchanged.
- **Citations.** Used Opus 5.5, GPT-6.3 Astra and Gemini 4 Neon
  stand-ins. With a neighboring cell citation only the picture was
  credited for its description. Citing the correct cell also credited
  its link. The two quotes kept offsets [0, 8) and [9, 12). Copying
  the amount left the other three cell texts uncovered. All six
  verified results loaded and resumed. Rebuilding after setting aside
  temporary coverage changed only `projected_at` in the domain, with
  identical coverage and no request. Estimates of 27 and 33 requests
  used 10 and 11 responses for the unstyled join and styled correction.
  Each response reported 3,000 input and 600 output tokens, no cache
  use. Each run sent 12 or 14 images at 1688 × 2184. Synthetic totals
  in provider order were USD 0.240/0.264, 0.480/0.528 and 0.180/0.198.
  No unresolved attempts. Corrected temporary checks for indentation,
  the rebuilt timestamp and the separate table link on furniture.
- **Regression controls.** Repeated the earlier 900 AG applications,
  thirteen exhausted cases, three corrections, overlapping repeats,
  AJ and AK, mixed and whole items, malformed schema controls and nine
  combined provider cases. Repeated the second check's nine link
  cases, eight text cases and Z, AA and AF. Results matched. With
  `PYTHONPATH=src .venv/bin/python -B -c`, repeated 10,000 link and
  placement combinations, the 5,001-item chain, 342 key structures,
  36 node pairs, 63 fallback cases and 100 object merges. All passed.
- **Existing tests.** Repeated the first group 4 check's seven-file
  `.venv/bin/python -B -m pytest` command above verbatim. Exit 0,
  273 passed and 28 warnings in 46.81 seconds. Repeated the wider
  DEV-035 `tests` command above with the same paid, replay and recovery
  exclusions. Before and after, exit 1 with 656 passed, 39 failed and
  42 warnings in 127.51 and 130.31 seconds. Sorted failure IDs matched
  each other and the second group 4 check. All 39 remain unresolved.
- **Engineering.** Passed `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache src/pydelity/assembling/chains.py`,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  at 100% with a disposable badge. Checked 20 imports with
  `.venv/bin/python -B -c`, `find_spec` and `Path.samefile`.
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `63cfea3afabd2c9cbd89ddffa247b77bae5439fdc48562e1ee7f86a16a078e5c`.
- **Limits and resumption.** No live calls, actual charges, recovery of
  obscured content, private PDF or saved run changes. No Windows or
  Python 3.14 run. Preserved tests, reports and independent evidence.
  Suggested commit `fix(assembly): order placed pictures from mixed items in joined cells`.
  No commit. Checked `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on this plan and `.standards/STATE.md`,
  `git diff --check` and assignments, hashes, previous checks, frame 1
  and blocker with `.venv/bin/python -B -`. After correction 27 steps
  are done and 35 remain. No gate reached. Pause for explicit
  continuation with DEV-037 only.

---

### DEV-036 — Disable malformed retained key rules before merge

`Status`: `DONE` `Depends On`: `DEV-033` `Acceptance`:
`AC-017, AC-028, AC-029`

Batch 6 · I-28

**Goal**

Validate each generated `x-key` before reading or removing any contributor
property.

**Affected Area**

`proposing/validators.py`, `projecting/validators.py` and
`projecting/merging.py`.

**Expected Outcome**

Keep the generated-schema warning. A repeated property invalidates the rule,
leaving only supported place matching. Preserve supplied-input rejection and
valid single-key behavior. Never mutate a field twice.

**Self-Check**

Run `proposing/test_validators.py`, `projecting/test_projection.py`. AI, AM and
AN with two matching items and a repeated generated key. Verify distinct
unsupported items, no exception on reload and retry, normal grouping with a
valid key and supplied-schema rejection before spend.

**Developer self-check · [F-030](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-030) · I-28**

- **Inputs.** Started clean in `/Users/tzz/Projects/private/idi/pydelity`,
  `tz6/evals`, HEAD `22a1b0839f76e833ec82cae6030f32e9beb3a88b`, source
  tree `02443408499818fb33bc7aca1a8acf6acae0969e`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry SHA-256 prefixes
  for plan and state were `037f8ff1fc064c31` and `77b13bf760e9a158`.
  Checked the approved step, handoff and frame 1 against scope
  `3b46a2b06efc5746`, design `c3082b239987d61b`, context
  `3ca8d32462a98cf7`, verification `36867857342dd76a`, implementation
  review `1efaaa02ad1a5b42` including AI, AM and AN at `3bf3db2`,
  decisions `3ad365ffa85105a0`, `artifacts/issues_to_fix.md`
  `33af226c65e87237` and `artifacts/issues_validation.md`
  `2a5630af3517b70b`. Full decisions and reports unchanged.
- **Before.** Ran `PYTHONPATH=src .venv/bin/python -B -c` with the
  review's synthetic values and the current place constructor. AI, AM
  and AN each gave the repeated-field warning, passing window checks
  and a caught `KeyError` on the second matching record. The array walk
  accepted any nonempty string list. The merge grouped by the repeated
  field, then removed it twice from the second contributor. In a full
  run with two sections and one equal value per window, three proposal
  attempts retained the warning. Both windows passed. After eight
  responses the run failed at `projecting/merging.py:1127`. Restart
  failed there with no new request. Neither domain nor coverage loaded.
- **Change.** In `src/pydelity/proposing/validators.py`, `key_fields`
  uses the existing item reference lookup and key checks. A usable
  list names distinct required item properties in order. In
  `projecting/validators.py`, use those fields only when each applicable
  array node agrees. Invalid keys leave place matching in effect for
  checks, grouping and IDs. In `projecting/merging.py`, process each
  matching property once while combining objects. Keep the first key
  spelling and both sources without removing anything from the second
  object. Kept the original schema, warning, prompts, retry limits,
  supplied-input checks, public formats and reuse rules.
- **Direct checks.** Repeating AI, AM and AN changed only the three
  crashes. Each produced two records with separate support pointers.
  AM's single required key produced one record with two sources.
  Compared 342 combinations of item types, references, key forms and
  required fields against the schema check, plus 36 pairs of applicable
  nodes. Checked literal and Unicode names, local missing fields and
  shared context. In 63 place-based cases the key reader was never called.
  A unique shared place allowed a join. Distinct, absent, unknown,
  furniture or sibling-shared places did not. A disagreement at a real
  shared place kept its conflict. Checked nine single and compound key
  controls, first spelling and both copies' support. Observed 100 object
  merges without changes to the incoming contributor.
- **Application.** Ran `PYTHONPATH=src .venv/bin/python -B -` on macOS,
  Python 3.13.9, with disposable roots, a synthetic blank page, dummy
  credentials, loopback providers, external connections blocked and
  supplement disabled. With plain text off, plans of 15 requests used
  eight for a repeated key and six for a valid key or position. Two
  equal values at different places stayed separate with the retained
  failure, correct IDs, citations and coverage. The full warning stayed
  in schema notes, review and HTML. The domain and coverage fingerprints
  matched on load and restart. Seven malformed proposals including a
  referenced duplicate, optional and unknown fields, empty and non-string
  keys each kept two records. A valid reference merged once. Absent and
  unknown citations retained both records with their own warnings.
  Two identical siblings per answer stayed four records.
- **Corrections.** Checked zero, one and two retries. A valid second
  proposal or accepted verifier correction restored grouping. Three
  failed reviews could not replace a valid original or suppress a
  retained key issue. Enabling review later used one review and two
  changed window requests. Turning it off reused the result. Supplied
  inline and referenced duplicates and an invalid edit failed estimate
  and execution before any request. Restoring unchanged bytes reused
  the answer. Correcting a retained proposal as an edit used one mapper
  and two projectors. The CLI returned 2 for invalid input and 0 for
  both generated cases. It showed the check name and kept details in
  the outputs.
- **Restart and failure.** Ran `.venv/bin/python -B -` with
  `git archive HEAD src/pydelity` in a temporary root. A separate
  interpreter reproduced the crash twice each with inline and referenced
  item schemas. Both failed runs completed under the changed checkout
  with no new request or cost. Compared saved window, proposal, notes and
  document bytes and the ledger. Also forced failure before merge,
  cancellation before publication and an error writing coverage. Running,
  failed and interrupted records withheld incomplete pairs. Estimates
  left `current.json` unchanged. Reload and local rebuild agreed, also
  after moving aside coverage in disposable runs. Pauses at one, two,
  three and six responses and refusal at USD 0.0001 preserved the
  answers. Only the two projectors remained.
- **Providers.** With projection review the Opus 5.5, GPT-6.3 Astra and
  Gemini 4 Neon stand-ins planned 18 requests. Repeated and valid keys
  used ten and eight responses, 30000/24000 input and 6000/4800 output
  tokens, zero cache reads or writes and one 1688 × 2184 image each.
  Synthetic totals respectively were USD 0.240/0.192, 0.480/0.384 and
  0.180/0.144. No unresolved attempts or extra grants. Standalone
  projection reused the schema, domain, coverage and ledger for free.
  Fixed temporary probes that expected a full-run record after standalone
  projection, shadowed the loopback connection function or removed an
  already absent test field. Repeated all three successfully.

```sh
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=line --show-capture=no --disable-warnings -n 4 \
  tests/pydelity/proposing/test_validators.py \
  tests/pydelity/projecting/test_projection.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=line --show-capture=no --disable-warnings --doctest-modules \
  src/pydelity/proposing/validators.py src/pydelity/projecting/validators.py src/pydelity/projecting/merging.py
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=line --show-capture=no --disable-warnings \
  tests/pydelity/proposing/test_domain_schema.py \
  tests/pydelity/test_cli.py::test_a_final_proposal_failing_a_check_is_kept_and_its_issue_listed \
  tests/pydelity/test_cli.py::test_a_failing_user_schema_stops_the_run_before_any_request
.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=no --disable-warnings -n 4 \
  --ignore=tests/pydelity/extracting/test_replay.py \
  --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models \
  --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant \
  --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results \
  --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest \
  tests
```

- **Existing tests.** The focused run passed 62 with 25 warnings in
  13.97 seconds and the doctests passed 20 with five warnings in 1.77
  seconds, both exit 0. Wider runs before and after exited 1 with 656
  passed, 39 failed and 42 warnings in 124.44 and 124.31 seconds.
  Both had the same failed IDs as DEV-035. The extra schema and CLI
  selection exited 1 with 38 passed, three failed and five warnings in
  58.05 seconds. Two assertions expect detailed schema messages on stderr.
  One expects provider error text. Preserved the privacy boundary.
  All 39 baseline failures remain unresolved.
- **Engineering.** Wrapped one long support call. Passed
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache src/pydelity/proposing/validators.py src/pydelity/projecting/validators.py src/pydelity/projecting/merging.py`,
  `.venv/bin/ty check src --output-format concise` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  at 100% with a disposable badge. Verified twelve checkout imports using
  `.venv/bin/python -B -c`, `find_spec` and `Path.samefile`.
  `git diff HEAD -- src/pydelity | shasum -a 256` gave
  `7ee0ef8733507a4e10f4f1bd7674d127299f925b64443d594c5133b997acc1e7`.
- **Limits.** Checked application and re-merge of retained answers.
  No migration of published pairs. Broader grouping across contributors,
  numeric equality and unresolved key values remain with DEV-056 and
  DEV-057. No live calls, actual charges, obscured-content recovery,
  private PDF or saved run changes, Windows or Python 3.14 checks.
  Preserved tests, issue reports and other roles' evidence. No commit.
  Suggested commit `fix(projection): ignore malformed retained array keys`.
- **Resumption.** Passed `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on this plan and `.standards/STATE.md`
  and `git diff --check`. Checked assignments and controls with
  `.venv/bin/python -B -`. After DEV-036, 27 steps are done and 35
  remain. Assigned implementations cover 15 of 32 findings and 28 of
  77 primary cases. Group 4 is complete at the Developer level.
  Preserve all 18 batches, resolved controls, the ninth group 3 check,
  handoff and recovery frame 1. No gate reached. Wait for explicit
  continuation with DEV-037 only.

#### Fourth group 4 check

- **Result.** The user requested another major-only check and fixes
  if needed. No further major issue reproduced in batch 6. No change
  to implementation, assignments, approval, formal disposition or state.
- **Inputs.** Started clean at `/Users/tzz/Projects/private/idi/pydelity`,
  `tz6/evals`, macOS, Python 3.13.9. Checked the six group 4 commits
  through `a2f7e149074f9955db1e9b8ba4fcf7e45c195cde`. Source tree
  `ca6351c5290f528b91d9409a7556128ac620c43e`, tests
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes `c14b0741ea212a2f` and `01ba720c31ed4b7e`. The last
  commit's source change matched the third check. Rechecked the active
  handoff, frame 1, approved steps, scope, design, context, verification,
  original reproductions and implementation review. The inputs, decisions
  and both full supplementary reports matched the previous check.
- **DEV-034 · [F-022](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-022) · I-18.**
  Used `PYTHONPATH=src .venv/bin/python -B -` with synthetic pages,
  dummy credentials, loopback providers, temporary roots, external
  connections blocked and supplement disabled. Repeated AG, corrections
  and exhausted answers. Added 448 applications on mixed items for
  both table joins and verdict sources. Varied either side from missing
  to two rows and counts from −2⁸⁰ to 2⁸⁰. Thirty fit. The other 418
  had strict evidence and no applied piece, omission, marker or chain.
- **DEV-035 · [F-029](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-029) · I-33.**
  Tested all 32 subsets of item text, entries, table, picture and field
  with styles off and on. Each mode produced 160 places and 192 expected
  uncovered components. Checked all text owners, 256 quotes per mode,
  copies, retained diagnostics, load, free restart and local pair rebuild.
  Across 1,024 row and cell join checks, the four clean joins passed.
  Coverage rejected 1,020 joins that would lose mixed content. Counted
  every source on the safe path. Forced overlapping windows on three
  pages. Valid headers joined. A mixed table on the first or last page
  split safely. A negative or excessive count on one break preserved
  the other join. All three picture links kept their cells.
- **DEV-036 · [F-030](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-030) · I-28.**
  Ran `PYTHONPATH=src .venv/bin/python -B -c` on 432 nested merges
  including all orders of three windows, direct and referenced schemas,
  escaped names, empty and Unicode names, `$cites` and `$supports`.
  All 144 valid keys merged. Duplicate and positional keys gave the
  same results, one record with a shared identifying place and three
  with distinct places. Confirmed the warning, untouched inputs,
  final support pointers and no invalid key reads.
- **Regression controls.** Repeated the earlier 900 header applications,
  AJ and AK, AI, AM and AN controls, 342 key structures, 100 object
  merges, 10,000 link and placement combinations, the long picture
  chain, overlapping omissions, mixed evidence, split-row order and
  interruption checks including Z, AA and AF. Repeated the nine combined
  cases and six picture citation cases on all three provider stand-ins.
  Results agreed with the earlier checks. Used the same approved public
  scan for the interruption controls.
- **Restart limit.** A reviewed chain split across windows still records
  `assembly.verified` as false. The document flag checks the joint
  review while the saved reviews are on the windows. Compared clean
  one-window and two-window joins with `.venv/bin/python -B -` and
  `git archive 8eb705d src/pydelity` in temporary storage. The behavior
  predates group 4. Both versions retained the two individual reviews
  and showed both in the report. The local rebuild changed timestamps
  and dependent fingerprints. Across six current configurations with
  two restarts each, including translation and plain text, no request,
  cost, value, source, coverage detail or review issue changed. Left
  this metadata behavior unchanged under the major-only scope. Corrected
  temporary checks for attempt counts, indentation and the timestamp
  comparison.
- **Existing tests.** Repeated the first group 4 check's seven-file
  `.venv/bin/python -B -m pytest` command. Exit 0, 273 passed, 28 warnings
  in 47.89 seconds. The wider DEV-035 `tests` command with the same
  paid, replay and recovery exclusions exited 1 with 656 passed, 39
  failed and 42 warnings in 124.26 seconds. Sorted failure IDs matched
  the third check. Repeated the focused command with the 39 IDs in place
  of the seven files. All 39 failed again with 26 warnings in 11.78
  seconds. The eight adjacent failures still comprised four message
  matches, two log checks and two leftover file assertions. All 39 remain
  unresolved.
- **Checks and resumption.** Repeated the third check's engineering
  commands, formatting all eleven group 4 source files in check mode.
  Ruff, ty, 20 checkout imports, 100% docstring coverage, workflow,
  Markdown, assignment, input and diff checks passed.
  `git diff 8eb705d HEAD -- src/pydelity | shasum -a 256` gave
  `c531c7c5f2b13b4b82b37a8612b3b455c6f7660ed1f8fdd31bec7deb6523e4a6`.
  No live calls, charges, obscured content recovery, private PDF or
  saved run changes, Windows or Python 3.14 checks. Only this plan
  updated. No commit. Keep the 27 completed steps, 35 pending steps,
  18 batches and resolved controls. Pause for explicit continuation
  with DEV-037 only.

---

### DEV-037 — Check every occupied position in a page grid

`Status`: `DONE` `Depends On`: `DEV-034, DEV-035, DEV-036` `Acceptance`:
`AC-010, AC-011, AC-013, AC-029, AC-030`

Batch 7 · I-56

**Goal**

Validate actual covered columns, including the interior of rows crossed by
earlier spans, in both page forms.

**Affected Area**

`extracting/validators.py`, `extracting/readings.py` and extraction correction
checks.

**Expected Outcome**

Reject holes, nonpositive spans, overlap and out-of-bounds row coverage.
Preserve printed blanks and valid spans. A bad correction cannot replace the
complete grid. After exhaustion retain usable physical information and make
unsafe references inert.

**Self-Check**

Run `extracting/test_validators.py`, `extracting/test_readings.py`. AG with the
same right edge on a complete grid and a grid missing an interior amount. Vary
explicit blanks, spanning rows, corrected answers and styles. Compare retained
cells and failures.

**Developer self-check · [F-023](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-023) · I-56**

- **Assessment.** Started clean in `/Users/tzz/Projects/private/idi/pydelity`
  on `tz6/evals` at `a2223087778ff4b7187ce4ffd0796803f5bdaf44`. The
  `src` and `tests` tree IDs were `d9a1d1a554029cc751adb1b964908938a3948dd6`
  and `d491308ce053cc437ee51470c42d296182dedc99`. Entry SHA-256 prefixes
  for plan and state were `d2670ff59c8668fd` and `0ec022926e5007a1`.
  Checked the approved step, handoff and frame 1 against scope
  `3b46a2b06efc5746`, design `c3082b239987d61b`, context
  `3ca8d32462a98cf7`, verification `36867857342dd76a`, implementation
  review `1efaaa02ad1a5b42` including AG, Z, AA and AF, decisions
  `3ad365ffa85105a0`, issue catalogue `33af226c65e87237` and
  validation `2a5630af3517b70b`. Read the decisions and both reports
  in full. The assessed working source diff from
  `git --no-optional-locks diff HEAD -- src/pydelity | shasum -a 256`
  was `3d5cb41d1fcecd988c34184f8120076a50199cbc9753ad2c6affab164bc324ce`.
- **Cause and change.** Both answer forms and both correction paths
  used the rightmost occupied column as proof of a complete row.
  A later span could conceal any number of missing cells. In
  `extracting/readings.py`, place listed cells in order around the
  surviving spans. Check both ends of each interval and gaps before
  any remaining spans, without expanding the span area. In
  `extracting/validators.py`, use the shared grid check for strict
  `content` failures, including tables attached to mixed items.
  Kept listed cell indices for readings and figures. Kept the existing
  retry, correction, prompt, schema and version rules.
- **Saved answers.** After changing the fresh check alone, both an
  accepted correction and an unflagged original with a gap still
  loaded with their domain and a zero-request estimate. In
  `pipeline/current.py`, check the bound page before reuse, publication
  or use as a dependency. Recheck the bytes on every read and cache
  only the grid decision per digest within the call. A faulty correction
  cannot qualify. A retained original must account for each grid
  problem in its strict failures. The saved check has no separate grid
  code, so the comparison uses the recorded problem wording and counts
  duplicate occurrences. A wording change could make a flagged page
  pending again. Valid pages need no new fingerprint or request.
- **Direct evidence.** Ran `.venv/bin/python -B -c` against a separate
  small-grid oracle that expands each cell and checks every position.
  For each of `AnswerTable` and `TextOnlyAnswerTable` the checks agreed
  on 19,730 grids, 359 valid and 19,371 invalid. Covered zero through
  three rows with up to two cells and spans one or two, 10,000 seeded
  grids (seed 37) and six targeted combinations. Five further cases
  per form with spans of 2³¹ checked complete coverage, an interior
  gap, overflow below the table and overlap without expanding the
  large intervals.
- **Offline comparison.** Ran `PYTHONPATH=src .venv/bin/python -B -u -`
  in the review's A setup with disposable folders, dummy keys, loopback
  only and supplementary rendering disabled. In AG the complete row
  still passed. The equal-width omission went from passing to a strict
  failure naming row 2, column 2. The legitimate append still had six
  correctly paired cells. The swapped amounts, zero span in a chain
  and omitted repeated picture link still reproduced. A negative
  repeat still kept the units separate with `verdict_not_applied`.
  Leave the chain and repeated-picture work with DEV-011 and DEV-014.
- **Correction and cost.** Before the change, all six combinations
  of Opus, Astra and Gemini Carbon stand-ins and styles on or off
  accepted the incomplete correction on attempt one. The amount
  disappeared from the projection input. Afterward all six rejected
  it on three attempts and kept all five physical cells, including
  the amount and the two-row span, with the verifier issue. Also
  compared both sides with the same stand-in copying the available
  cells and only the gap check suppressed for the old behavior.
  Supported values rose from four to five. The six kept checks
  passed. Load matched, unchanged estimates planned zero requests
  and resume added no response or ledger row.
  Each fresh estimate planned 18 requests including six for extraction.
  Actual responses went from five to seven with two admitted verifier
  retries. One clean extractor image and two images per verifier
  attempt measured 1688 × 2184. Each reply recorded 3,000 input and
  600 output tokens with zero cache reads or writes. Simulated USD
  totals went from 0.120 to 0.168 on Opus and Carbon and 0.240 to
  0.336 on Astra. All holds returned to zero. Actual provider cost was
  USD 0.
- **Boundary controls.** In both forms an explicit null passed on the
  first correction. A gap followed by overlap then a complete answer
  passed only on the third. Separate status cells, nonpositive spans
  and spans past the last row still protected the complete original.
  Three incomplete extractor attempts could be repaired by a complete
  correction. At zero or one retry, missing cell citations stayed out
  of readings and figure placements while the valid crossing, valid
  link, both independent figures, physical text and review survived.
  HTML named the gap. Checked empty rows, a row fully occupied from
  above, duplicate tables, marks, nulls, styles and fill through
  standalone extraction and load.
- **Reuse controls.** Simulated the earlier omission only in temporary
  producer calls. Load withheld both faulty page variants and their
  dependent results. Estimate changed no files. Repair reused the survey.
  With two pages and an unrelated strict reading failure already on
  the faulty page, selecting the intact page cost zero requests.
  Async repair sent just page index 1, with no further sync send.
  Before and after the reuse change, Z (five cancellations), AA
  (seven preparation failures) and AF (four partial runs) matched on
  the approved scan and synthetic pages. Same-settings restart was
  free. For neighbors, styles, language and instructions the restart
  counts were 3, 8, 2 and 3. The supplied schema needed one mapping,
  and a replacement survey sent once before failure. Only unchanged
  AF retained the first break. Each partial run sent one extraction.
- **Existing tests.** Ran
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/extracting/test_validators.py tests/pydelity/extracting/test_readings.py`.
  All 39 passed. Before and after, extending the same command with
  `tests/pydelity/extracting/test_extraction.py` and
  `--deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models`
  gave 80 passes, two failures and one deselection. Line 728 expects
  raw provider wording where the exception gives the filtered HTTP
  status. Line 937 expects removal of untracked temporary files.
  Both remain baseline failures. The same pytest options with
  `tests/pydelity/pipeline/test_runner.py -k 'a_rerun_with_unchanged_inputs or a_run_stopped_after_a_survey or a_run_that_fails_after_a_new_language or changing_styles_extracts_every_page or with_styles_off_no_request'`
  passed all six selected cases.
- **Engineering and resumption.** From the same root,
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --no-cache --check` on the three source paths,
  `.venv/bin/ty check src --output-format concise` and all three
  checkout import checks passed. Ran
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  with a disposable directory and got 100% coverage. Checked on
  macOS with Python 3.13.9. No Windows, 3.14, live model or private
  data checks. No obscured content recovery, saved run edits,
  test changes, formal disposition or commit. Keep frame 1,
  `AFTER_IMPLEMENTATION` and `FULL_DELIVERABLE`. Pause before DEV-011
  with 28 steps done and 34 pending.

---

### DEV-011 — Preserve table sources and crossing readings through joins

`Status`: `DONE` `Depends On`: `DEV-037` `Acceptance`:
`AC-010, AC-011, AC-013, AC-023, AC-027, AC-028, AC-029, AC-030`

Batch 7 · I-17, I-60

**Goal**

Validate rebuilt grids and source placement before accepting a chain. Trace
crossing pieces by source through joining and splitting.

**Affected Area**

`assembling/validators.py`, `assembling/chains.py`, `extracting/readings.py`,
break and chain evidence, style and request sizing.

**Expected Outcome**

Require positive bounded spans and preserve row membership and relative order on
simple appends. Allow legal width changes, column expansion and splits. Carry
each kept piece’s exact disjoint offsets, separators, styles and pages to its
destination. Preserve physical blanks and marks. Split unusable chains with a
diagnostic. An invalid reading cannot be quoted.

**Self-Check**

Run `assembling/test_chains.py`, `extracting/test_readings.py`. AG with zero
span, swapped 10 and 90, header-only duplicate control and legal expansion.
Compare the index 1 crossing through row 12, return to a cell, omitted repeat,
split and unrelated option states in both style modes. Check prompts, review and
reload.

**Developer self-check · [F-023](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-023) · I-17, I-60 and duplicate control I-51**

- **Assessment.** Started clean in `/Users/tzz/Projects/private/idi/pydelity`
  on `tz6/evals` at `64291536d3d1bed07a4a96f12a9ba0f24285cb46`.
  The `src` and `tests` trees were `0c7fb5e294c148c63fd086dc401781c99b9ad31c`
  and `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes were `f0d00383c74785a9` and `e871d36a691ef6c5`.
  Reconciled the approved step, frame 1, handoff and batch 7 with
  the design, review, AG, both issue accounts and the controls above.
  Scope, design, context, decisions, verification, review, catalogue
  and validation matched the hashes recorded under DEV-037.
  `git --no-optional-locks diff HEAD -- src/pydelity | shasum -a 256`
  gave `5de0445e2232e0bb42b5d9764f507ba117510da3f8bbbd645c5449e802ca7e1d`.
- **Problem and fix.** Exactly-once use and page precedence allowed
  amounts to move between people. Checking the page grid left a
  rebuilt table unchecked. In `assembling/validators.py` compare the
  ordered groups of surviving source cells on a simple append.
  Keep explicitly continuing labels under their own span checks.
  Resolve copied and rebuilt rows together for the shared grid and
  header check in `extracting/readings.py` and `extracting/validators.py`.
  Joined parts can differ in width. Require occupancy through the
  last span in each row. Keep column alignment a model choice.
  In `assembling/chains.py` compare each surviving slice at its mapped
  offset and check ordered source sequences with multiplicity. Keep
  the existing join edits, style slicing and whole-repeat exception.
- **Originals and corrections.** Used `PYTHONPATH=src .venv/bin/python -B -u -`
  from the same root with review setup A, disposable outputs, synthetic
  pages, the approved scan for interruption controls, dummy credentials,
  loopback-only stand-ins and supplementary rendering disabled.
  In AG, the valid append kept six cells. Swapping 10 and 90 or giving
  a cell zero width went from silent acceptance to `chain_split`,
  preserving both source tables on load. The page gap still failed.
  A negative repeat stayed unapplied. The separate omitted-repeat
  picture case remains with DEV-014.
- Before the fix, the verifier could swap amounts, reverse copied
  rows, set an illustrated cell's width to zero, run a span past the
  table or set headers to 9 or −1 in three rows, all on attempt one.
  An unknown source already failed. Afterward all six kept the
  original pairs, spans, header and figure, with a verifier issue.
  Also rejected a negative span, overlap, gap, uncovered empty row,
  duplicate, split source row and wrong page order. At zero retries
  a swap and zero span together failed both `verdict_joins` and `kinds`.
  A valid second attempt applied. A valid correction also repaired
  an exhausted original. Counts 0 and 3, reordered columns, different
  widths, merged rows, spanning labels and legal expansion passed.
  On 5/6/6 listed cells with blanks and marks, enabling verification
  after standalone assembly sent only three verifier requests.
  Disabling it reused the checked output in both style modes.
- **Crossing evidence.** In both style modes the synthetic index 1
  source `p0001-002/r7` reached `u-p0000-013/r12`. The five pieces in
  cells 1, 2, 1, 2, 2 kept ranges [3, 5), [5, 8), [6, 10), [9, 11)
  and [12, 16). One quote cited the two cells once each on page 1.
  Both option states retained separate mark support. A second case
  followed rows 7, 8, 7 to 12, 13, 12 or stayed on the original rows
  on split. Checked break, join, review, proposal and projection
  inputs, support and reload. The three styled quote runs occupied
  [0, 2), [3, 6) and [7, 11). Wholly omitted repeats added no reading.
  A partial omission or removal of an entire piece on dehyphenation
  split the chain with `coverage`. A legal split-row merge preserved
  the newline and shifted the later ranges to [8, 10), [6, 9) and
  [11, 15). A missing occurrence left physical text, no reading,
  a null attempted quote, both states and only mark support.
- **Reuse.** `pipeline/current.py` and `pipeline/runner.py` bind the
  local rules to documents with joined tables, including dependency
  reads. `assembling/assembly.py` rechecks kept answers and restores
  the original when a correction fails. Checked each window after
  reproducing an unsafe earlier correction hidden by a clean final
  table. With two overlapping windows on three pages, an invalid
  last correction kept the valid original. A changed earlier answer
  invalidated the later input and left all three items split with
  review. The original paid answer files remained intact.
- Simulated the prior acceptance rules and document fingerprint
  in disposable producers only. Load withheld unproven documents
  and their run and domain results. Estimate changed no files.
  Document repair, valid expansion and unchanged restarts sent
  nothing. On full async repair of changed evidence, the estimate
  allowed three requests each for schema and projection. Only one
  proposer and one projector ran. The cited amount returned from
  100 to 900. The table had two HTML header cells instead of six
  or zero. Pages, breaks and assembly answers stayed byte-identical.
  Across the reuse changes, AG and the five Z cancellations, seven
  AA preparation failures and four AF partial selections retained
  the DEV-037 control outcomes, including free identical restart
  and only the unchanged AF case retaining its first break.
- **Cost.** Across Opus, Astra and Gemini Carbon stand-ins with
  styles on and off, six full correction runs planned 30 requests
  each and received ten responses including two admitted retries.
  Each join and review carried two 1688 × 2184 images. Each response
  accounted for 3,000 input and 600 output tokens with zero cache
  reads and writes. Simulated totals were USD 0.240 on Opus and
  Carbon and 0.480 on Astra. Confirmed grants during dispatch,
  release on exit, zero outstanding holds and no ledger growth on
  unchanged resume. Deliberately partial projection still reported
  `section_uncited`. No live requests or provider charges.
- **Tests.** `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/assembling/test_chains.py tests/pydelity/extracting/test_readings.py`
  passed all 67, also green before changes without `-n 4`.
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/assembling tests/pydelity/extracting/test_readings.py tests/pydelity/extracting/test_validators.py`
  passed 143 with one failure. `assembling/test_reruns.py:225`
  expects raw provider detail instead of the filtered HTTP 400.
  Reproduced the identical assertion using `.venv/bin/python -B -`,
  temporary `git archive 6429153 src/pydelity` imports and
  `pytest.main` on that test alone. A separate four-page failure
  control retained the first join, exposed no failed document and
  retried only the second join, adding one ledger row.
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/pipeline/test_runner.py tests/pydelity/test_context_window.py tests/pydelity/projecting/test_projection.py -k 'a_rerun_with_unchanged_inputs or a_run_stopped_after_a_survey or a_run_that_fails_after_a_new_language or changing_styles_extracts_every_page or with_styles_off_no_request or a_pdf_too_long_for_one_request or a_chain_whose_two_page_window or a_crossing_answer_is_quoted'`
  passed all 11 selected cases.
- **Engineering and limits.** Ran
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --no-cache --check` on the seven changed
  source paths, `.venv/bin/ty check src --output-format concise`,
  `.venv/bin/python -B -c` to verify all seven installed imports
  against the checkout and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  in temporary storage. All passed with 100% docstring coverage.
  macOS, Python 3.13.9 only. No Windows, 3.14, live quality or private
  document assessment. No obscured content recovery, saved run edits,
  test changes, formal disposition or commit. Keep the locked style,
  frame 1, `AFTER_IMPLEMENTATION` and `FULL_DELIVERABLE`. Pause before
  DEV-038 with 29 steps done and 33 pending.

---

### DEV-038 — Honor an explicit unambiguous boundary join

`Status`: `DONE` `Depends On`: `DEV-011` `Acceptance`:
`AC-010, AC-011, AC-029, AC-030`

Batch 14 · I-86

**Goal**

Use the same pairing and separator constraints in chain validation and
application.

**Affected Area**

`assembling/validators.py`, `assembling/chains.py` and source offset mapping.

**Expected Outcome**

An explicit join between unambiguously paired adjacent sources must survive.
Reject a split or reordered correction that defeats it. Apply the selected
empty, space or newline separator. Never infer a pair from ambiguous spans or
expansion.

**Self-Check**

Run `assembling/test_chains.py`. Compare 1 joined to 25 as 125 with two
incorrect cells, one and two columns, explicit spaces and newlines and an
ambiguous expansion. Inspect stored offsets, styles and independent readings.

**Developer self-check · I-86 · supplementary case in batch 14**

- **Assessment.** Started clean in `/Users/tzz/Projects/private/idi/pydelity`
  on `tz6/evals` at `5336e3840839a5e389e3e9c84dcce862332da25d`.
  The `src` and `tests` trees were `2099674e8a62ca2da74ab8fdb6f8129b706d6bfa`
  and `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes were `a09720791c49d7c6` and `1007aaae66e52a08`.
  Reconciled the approval, active frame, issue accounts, prior row
  and reading checks, design and controls. Scope, design, context,
  decisions, verification, review and both reports matched DEV-037.
  `git --no-optional-locks diff HEAD -- src/pydelity | shasum -a 256`
  gave `eec7ddfa377e4062cb827ac5df105d732e9b94a5e3c39ddf5a90bb934ac93110`.
- **Problem and fix.** Row coverage allowed a verifier to separate
  two fragments. Ordering applied only inside a cell and copying
  used a join only on neighbors. Even two spellings of one coordinate
  could select different separators. In `assembling/chains.py` use
  resolved source pairs for both validation and copying. Require
  earlier then later as direct neighbors in a single table cell in
  `assembling/validators.py` for an explicit operation on two retained
  nonblank texts when the verdict names the pair or the grids identify
  it. Reuse the interval placement in `extracting/readings.py` for the
  two boundary rows. Match equal column intervals on consistent grids
  of equal width. Keep uncertain alignments with the model. Bind the
  rule to joined table documents in `pipeline/current.py` so previously
  accepted answers go through the local checks on reuse.
- **Reproduction.** Ran `PYTHONPATH=src .venv/bin/python -B -u -`
  from the same root with setup A, loopback-only stand-ins, dummy
  credentials, synthetic tables on blank pages and disposable outputs.
  Used the approved scan for interruption checks. Disabled supplemental
  rendering. Before changes, both break judgments selected `no_space`
  yet the first correction produced `["1", "25"]` or `["25", "1"]`
  with no issue or gap through projection and load. Two columns also
  allowed a split of either pair and crossed fragments. Reversing
  neighbors inside one cell already failed. Writing row 0 as `r00`
  let a newline override the verdict.
- **Retained output.** Splitting, reversing, crossing or interleaving
  the pairs now failed `verdict_joins`. Three failed reviews retained
  `["125"]` or `["125", "North East"]` with both sources per cell,
  one verifier issue and no projection gaps. Alternate coordinate
  spelling and a conflicting slot separator still gave 125. Zero retries
  retained the good original. A valid second correction applied, as did
  a repair after original retries ran out. Exhausted originals without
  a valid repair kept both source tables and `chain_split`. An unknown
  reference failed safely. Enabling review after standalone assembly
  sent only the three reviews in both style modes. Disabling it reused
  the result.
- **Positive controls.** Repeated headers, a named continuing label
  and a span from above shifting listed cell 0 to column 1 preserved
  the intended pairs. A matching two-column span required the join.
  An expansion from one cell to two admitted separate cells and a
  selected neighbor. A neighboring unexpanded pair still required
  its own join. Checked null operations, printed blanks, differing
  widths, invalid spans and intervals of width 10¹⁸. A ragged source
  kept its existing content warning. Two independent readings retained
  their page, styles and source text on reload. For no space, space,
  newline and dehyphenation the later digits occupied [1, 3), [2, 4),
  [2, 4) and [1, 3) respectively. East occupied [6, 10) throughout.
- **Reuse.** Ran `.venv/bin/python -B -u -` with temporary imports
  from `git --no-optional-locks archive 5336e38 src/pydelity` and then
  the working tree against the same six disposable runs. Load withheld
  old joins and dependent values. Estimate wrote nothing. Async resume
  restored an original, split an unsafe initial answer, kept a valid
  expansion and rejected an unsafe final window without paid requests.
  A rejected earlier correction changed the next window's input and
  safely split all three pages. Page, break and chain files stayed
  byte-identical. Full projection changed from 25 and 1 to 125 with
  six requests allowed. The new stand-in lacked the earlier upload,
  so one proposer attempt refreshed it. One proposer and one projector
  response were metered. The report and reload agreed. Identical
  restarts added no charges. On both revisions reviewed windows have
  individual reviews and no joint review. Local reassembly refreshed
  `assembled_at` and republished the report, with equal document content
  and issues. This existing timestamp behavior remains.
- **Regression and cost.** Before and after the currentness change,
  AG and the five Z cancellations, seven AA preparation failures and
  four AF partial selections kept their DEV-011 outcomes. Unchanged
  restart cost no requests. Only the unchanged AF case kept its first
  break. All 12 one- and two-column runs across Opus, Astra and Carbon
  with styles on and off planned 33 requests and sent 11 each, including
  two admitted retries. The styled two-column join and three reviews
  carried two 1688 × 2184 images each. Usage was 3,000 input and 600
  output tokens per response with zero cache reads or writes. Simulated
  totals per run were USD 0.264 on Opus and Carbon and 0.528 on Astra.
  Grants were released and the ledger stayed unchanged on resume.
- **Checks.** `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/assembling/test_chains.py tests/pydelity/extracting/test_readings.py tests/pydelity/extracting/test_validators.py tests/pydelity/verifying/test_validators.py`
  passed all 165. `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/pipeline/test_runner.py tests/pydelity/test_context_window.py tests/pydelity/projecting/test_projection.py -k 'a_rerun_with_unchanged_inputs or a_run_stopped_after_a_survey or a_run_that_fails_after_a_new_language or changing_styles_extracts_every_page or with_styles_off_no_request or a_pdf_too_long_for_one_request or a_chain_whose_two_page_window or a_crossing_answer_is_quoted'`
  passed all 11 selected cases. The separate baseline HTTP 400
  assertion documented under DEV-011 was outside this selection.
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --no-cache --check` on the four changed
  source files, `.venv/bin/ty check src --output-format concise`,
  `.venv/bin/python -B -c` for installed import paths and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed. All four imports resolved to this checkout and docstring
  coverage was 100%.
- **Limits and resumption.** macOS, Python 3.13.9 and scripted replies
  only. No live calls, charges, private inputs, recovery of obscured
  material, saved run changes, test edits, formal verification,
  Reviewer disposition or commit. Preserve the approved revision,
  locked style, frame 1, `AFTER_IMPLEMENTATION` and `FULL_DELIVERABLE`.
  Pause before DEV-013 with 30 steps done and 32 pending.

---

### DEV-013 — Keep field type, state and options consistent

`Status`: `DONE` `Depends On`: `DEV-037` `Acceptance`:
`AC-016, AC-017, AC-023, AC-028, AC-029, AC-030, AC-032`

Batch 14 · I-15

**Goal**

Validate the answer and correction by declared type and preserve that type
through all evidence paths.

**Affected Area**

`extracting/schemas.py`, `extracting/validators.py`, `assembling/prompts.py`,
`assembling/evidence.py`, proposal and projection prompts and reviews.

**Expected Outcome**

Require true or false on checkbox and radio, null on signature, choice and text.
Only choices can carry options. Keep usable originals and issues. Expose all
five types with or without a widget on PDF and text paths. A type supplies no
printed value or inference of approval.

**Self-Check**

Run `extracting/test_validators.py`, `projecting/test_projection.py`. AK with
true and false controls, a checked signature, valid signatures, text and
choices, original and corrected. Check ordinary printed forms and both index 6
signatures under a permissive schema. Verify no new forced fields.

**Developer self-check · [F-041](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-041) · I-15**

- **Assessment.** Started clean in `/Users/tzz/Projects/private/idi/pydelity`
  on `tz6/evals` at `10af1ed3bf0f152add5faf20004562a45f297689`.
  The `src` and `tests` trees were `e7ace3e5a313a28bd11c0586db8c5b28c950542d`
  and `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes were `25cc85f7f8cab86f` and `2792e03d6fef1e2a`.
  Reconciled the approved revision, handoff, frame 1, AK, both issue
  accounts, prior field work and batch 14. Scope, design, context,
  verification, review, decisions and issue reports matched DEV-037.
  `git --no-optional-locks diff HEAD -- src/pydelity | shasum -a 256`
  gave `caac09e77e47887201d8f8f3529969ae3a0e8f03db35479066189837d98a2aac`.
- **Problem.** Extraction checked for a missing mark on checkbox and
  radio fields but accepted marks on other types and options on any
  type. AK's signature with a true state passed all six checks. A
  verifier could add either state or choices in one attempt. In the
  baseline projection the scripted `approved` value received checked
  support alongside the two quoted texts and coverage showed no gap.
  This required a separate scripted projection decision.
- **Fix.** In `extracting/schemas.py` require actual booleans for
  states and share the rules for which attributes a field may carry.
  In `extracting/validators.py` report each contradiction as a strict
  content failure on initial and corrected answers. In
  `extracting/extraction.py` withhold incompatible attributes and
  their option styles on exhaustion. Preserve the field, prompt,
  value, valid choices, styles and issues. Never invent a missing
  state. In `pipeline/current.py` check the retained page items before
  reusing a page or a dependent result. A rejected correction may
  still record its bad field in the review. Checking the combination
  during page parsing instead made load fail for the whole folder.
  Moved this decision to the existing per-digest evidence check.
- **Checks on fields.** Ran `PYTHONPATH=src .venv/bin/python -B -u -`
  from the same root in review setup A with disposable outputs, dummy
  credentials, loopback-only providers and supplemental rendering
  disabled. All 60 combinations of five types, three states, presence
  of choices and both answer forms behaved as specified. Eighteen
  malformed state checks rejected numeric, string and list inputs.
  In public runs a valid false state after a malformed number or string
  succeeded on attempt two for the extractor and verifier. Invalid
  combinations retried up to the existing limit. Three failed reviews
  or a zero-retry failure kept the original with review. An exhausted
  original kept its content issue even with a passing verdict.
  Confirmed repair by retry or valid correction, simultaneous failures,
  missing marks, false and true controls, and an empty choice list.
  Enabling standalone review repeated the unreviewed extraction and
  sent three reviews. Disabling it sent nothing.
- **Evidence.** Traced the common serializer in `assembling/prompts.py`
  and `assembling/evidence.py` through proposal, mapping, projection,
  their reviews and outline text fallback. The existing paths already
  pass the field type. No prompt or schema property needed adding.
  Seven synthetic fields retained all five types, four distinct marks,
  two printed choices and only enabled styles. A contradictory widget
  hint caused no additional extraction and never changed false to true.
  Checked positive-area synthetic widget hints and widget-free forms.
  Printed options passed enum checks. A type alone failed them.
- Used the two recorded widget-free positions `u-p0006-008` and
  `u-p0006-011` on seven synthetic pages. Both appeared as signatures
  in break, outline fallback, schema, projection and review evidence.
  A permissive proposal and its reviewer fell back to text. Both
  prompts and both nonverbatim type values survived with zero gaps.
  A supplied fixed schema and PDF mapping kept both prompts without
  adding types or rewriting the schema. No type earned text or mark
  support. Separately forced the projector to assert approval anyway.
  The independent claim survived exhausted projection with a `places`
  issue and no checked support. Field consistency cannot determine
  arbitrary domain semantics. No approval rule or forced property.
- **Saved results.** Ran `.venv/bin/python -B -u -` with temporary
  `git --no-optional-locks archive 10af1ed src/pydelity` imports as
  producer, followed by the working tree on the same isolated outputs.
  Load withheld old signatures with either an illegal mark or choices,
  and their dependent results. Estimate wrote nothing. Async repair
  reused the survey. The corrected projection had only prompt and
  value support and zero gaps. The fresh provider needed an upload
  refresh. A valid reviewed false state and a flagged missing state
  reused without requests. On three pages only the middle page was
  stale. The other two loaded, remained byte-identical and cost no
  requests when selected. Repair sent one extraction, three reviews
  and just the two adjacent breaks. Identical restarts were free.
- **Regression and cost.** Ran AG, five Z cancellations, seven AA
  preparation failures and four AF partial selections before and after
  each reuse change. Outcomes matched DEV-037, including zero dispatch
  for an unchanged restart and only unchanged AF retaining its first
  break. Used the approved scan and synthetic inputs. Across 12 Opus,
  Astra and Carbon runs with styles on and off, direct PDF and text
  fallback, each had nine metered responses including two retries.
  Forced proposal fallback added one rejected PDF attempt. The widget
  control also forced mapper and reviewer fallback. A direct run planned
  24 requests. The extractor saw one 1688 × 2184 image and each
  extraction review saw three. Recorded 3,000 input and 600 output
  tokens per response, zero cache reads or writes, positive grants
  and released holds. Simulated totals per run were USD 0.216 for
  Opus and Carbon and 0.432 for Astra. No live calls or charges.
- **Tests.** `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/extracting/test_validators.py tests/pydelity/projecting/test_projection.py`
  passed all 85 before and after. `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/extracting/test_extraction.py tests/pydelity/proposing/test_domain_schema.py tests/pydelity/pipeline/test_runner.py tests/pydelity/test_context_window.py -k 'form_field or never_answers_in_the_format or keeps_its_extraction or styled_answer or a_verifier_correction or turning_the_verifier_on or a_kept_correction or styles_and_fills or field_per_language or the_proposer_s_text_form or is_mapped_as_the_user_s_edit or a_rerun_with_unchanged_inputs or changing_styles or with_styles_off or a_pdf_too_long_for_one_request'`
  passed 21 selected controls. `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --no-cache --check` on the four changed
  sources, `.venv/bin/ty check src --output-format concise`,
  `.venv/bin/python -B -c` for installed imports and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed. All four imports resolved to this checkout. Docstring
  coverage was 100%.
- **Limits and resumption.** macOS, Python 3.13.9 and scripted replies
  only. Used the documented positions and synthetic equivalents,
  with no private PDFs, saved run edits, obscured content recovery,
  test changes, formal disposition or commit. Preserve the approved
  revision, locked style, frame 1, `AFTER_IMPLEMENTATION` and
  `FULL_DELIVERABLE`. Pause before DEV-039 with 31 steps done and
  31 pending. Option-only language and line checks belong to DEV-039.

---

### DEV-039 — Include printed choices in line and language checks

`Status`: `DONE` `Depends On`: `DEV-013` `Acceptance`:
`AC-016, AC-027, AC-029, AC-030`

Batch 14 · I-83

**Goal**

Make printed options participate in the same evidence checks as prompt and
value.

**Affected Area**

`extracting/validators.py` including `_item_text`, field materialization and
translation input selection.

**Expected Outcome**

Option-only text retains its language and line evidence when present. Missing
required evidence is checked on both answers. Pass tags into whole-text
eligibility. Hints remain advisory. Preserve genuine textless controls.

**Self-Check**

Run `extracting/test_validators.py`, `translating/test_translation.py`. Compare
options alone, options with prompt or value, no text and a dropped tag in a
correction. Trace the stored tag and target-language skips. Count requests and
tokens separately.

**Developer self-check · I-83**

- **Assessment.** Started clean in `/Users/tzz/Projects/private/idi/pydelity`
  on `tz6/evals` at `ef2b1d04e64fde356f36debfccd6368739aa15e3`.
  The `src` and `tests` trees were `f285e07705418f522f9ea97183c31c8a4616ae15`
  and `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes were `403b0f1869b92ab1` and `ed5d7ff4e3fbeafb`.
  Reconciled the approved step with frame 1, both I-83 accounts,
  DEV-013 and batch 14. Scope, design, context, verification, review,
  decisions and issue reports matched DEV-037.
  `git --no-optional-locks diff HEAD -- src/pydelity | shasum -a 256`
  gave `96227fa1ace72b09c9f6ab4e3199d1d8de2bf76e8fa9ab7aad3d5bd87fd3e141`.
- **Problem.** Both checks for language and dropped lines used a list
  of texts that omitted field options. The added-line check also
  omitted them. In the original two-option case, removing the sole
  language tag passed on the first correction. Both options lost
  their tag and went to translation. Even keeping the tag gave two
  false dropped-line hints. With one option, a deliberately reversed
  reply reached the verbatim domain translation without a coverage
  gap or review issue and survived resume. The reversal required
  that separate scripted reply.
- **Fix.** In `extracting/validators.py` share the printed prompt
  and the options allowed by the declared field type. Check each line
  and require a language on both initial and corrected answers with
  nonblank text. Entered values still count for language and matching
  stored text without having to appear in the text layer. Style and
  fill comparisons also respect the field type. Materialization and
  assembly already pass the retained tag to every option. Translation
  already uses the language and script in planning and execution.
  In `pipeline/current.py` bind the local checks to the existing review
  fingerprint when options can affect line comparison or lack a tag.
  Check that evidence on reads of pages and dependents, including
  pages without model review. No new output fields or versions.
- **Checks.** Ran `PYTHONPATH=src .venv/bin/python -B -u -` from the
  same root with setup A, synthetic forms, disposable outputs, dummy
  credentials, loopback-only providers and supplemental rendering
  disabled. Removed tags now fail strictly. Three failed reviews or
  a zero-retry failure kept the tagged original with a review issue.
  Confirmed successful retry by either agent, a valid correction
  after extractor exhaustion and a remaining strict issue even with
  a passing verdict on an untagged original. Unknown language still
  permits translation. Checked options alone, with prompt or value,
  textless fields, whitespace, incompatible types, both answer forms,
  Arabic, Chinese, combining characters, short labels and numbers.
  Matching lines gave no dropped or added hints. Missing, extra and
  repeated lines gave the appropriate advisory hint without a retry,
  including on a kept correction. A multiline option matched both
  lines. Verified style retention, compatible regional and script
  variants, different scripts, unknown and mixed tags across Opus,
  Astra and Carbon with styles on and off.
- **Requests and tokens.** Used `.venv/bin/python -B -u -` with
  `git --no-optional-locks archive ef2b1d0 src/pydelity` and separate
  processes for committed and working imports. After assembly, the
  two-option English translation estimate fell from three planned
  attempts to zero. Actual translation requests fell from one to zero
  and estimated input tokens from 380 to zero. Adding a French line
  kept one request, with three texts reduced to one and 394 estimated
  input tokens reduced to 367 including prompts and answer format.
  The stand-ins reported fixed 3,000 input and 600 output tokens
  per response with zero cache reads or writes. The English run
  initially planned 15 requests. Two new verifier retries raised
  actual total sends from four to five and simulated Opus spend from
  USD 0.096 to 0.120. One extraction image and two per review were
  1688 × 2184. Grants covered dispatch and holds cleared.
- **Reuse.** On ten prior outputs, load withheld seven affected
  pages and dependent results, including the incorrect translation.
  Rebuilding reused the survey and restored the single option and
  its identical English translation. A tagged choice without a text
  layer, a textless control and an unrelated field reused for free.
  Estimates changed no files. On three pages the two outside pages
  remained byte-identical. Repair sent just one extraction, three
  reviews and two adjacent breaks. Standalone sync and async calls
  and full runs agreed. Enabling verification repeated the unreviewed
  extraction. Disabling it, returning to English and unchanged resume
  sent nothing. AG and batch 2 matched DEV-037 before and after the
  change, including five Z interruptions, seven AA preparation
  failures and four AF partial selections.
- **Tests.** `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/extracting/test_validators.py tests/pydelity/translating/test_translation.py`
  passed all 60 before and after. `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/extracting/test_extraction.py tests/pydelity/pipeline/test_runner.py`
  gave 61 passes and the same three failures as the archived baseline
  with `--tb=no`. Two expect untracked temporary files to be removed
  after crop or survey repair. One expects the old provider error
  wording on a failed page. No new failures.
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --no-cache --check` on the two changed sources,
  `.venv/bin/ty check src --output-format concise`, installed imports
  via `.venv/bin/python -B -c` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed. Both imports resolved to this checkout. Docstring coverage
  was 100%.
- **Limits and resumption.** macOS, Python 3.13.9 and offline replies
  only. Earlier affected pages can need a fresh extraction. Actual
  token use and model choices remain unmeasured. No live calls,
  private inputs, saved run edits, obscured content recovery, test
  changes, formal disposition or commit. Preserve the approved
  revision, locked style, frame 1, `AFTER_IMPLEMENTATION` and
  `FULL_DELIVERABLE`. Pause before DEV-040 with 32 steps done and
  30 pending.

---

### DEV-040 — Compare structured states under the repeat rule

`Status`: `DONE` `Depends On`: `DEV-013` `Acceptance`:
`AC-016, AC-029, AC-030`

Batch 14 · I-41

**Goal**

Check actual comparable field states even when repeat text is empty.

**Affected Area**

`verifying/validators.py` repeat checks, break differences and retained issue
handling.

**Expected Outcome**

Report opposite states under the existing non-strict decision rule. Keep equal
states and lack of comparable information distinct. Repeated non-strict
decisions can stand with a visible issue. Do not infer equivalence from missing
text or classify images.

**Self-Check**

Run `verifying/test_validators.py`. Contrast opposite and equal unlabeled states
before a continuation and a pair with no comparable evidence. Check the first
discrepancy, repeated ruling, retry budget and preserved non-strict behavior.

**Developer self-check · I-41**

- **Assessment.** Started clean at
  `3f687b1117d316147c0d077dac4c913fb758a7ff` on `tz6/evals` in
  `/Users/tzz/Projects/private/idi/pydelity`. The `src` and `tests`
  trees were `b968d7291fef0d40ca872295bad29cece085ee4b` and
  `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes were `b4bfe4a5dd2d74c5` and `a5bd0c74e19dbc2f`.
  Reconciled both I-41 accounts with frame 1, DEV-013 and batch 14.
  Scope, design, context, verification, review, decisions and both
  issue reports matched DEV-037. On the six changed sources,
  `git --no-optional-locks diff HEAD -- src/pydelity | shasum -a 256`
  gave `e7dad7d5f7965d37ad6fa7909169cc9b64cf404bdfbc9fdcc53aad40caa75205`.
- **Problem.** The repeat check skipped empty item text even when
  `field.checked` held the answer. Both judgments passed all nine
  checks on opposite states. Assembly omitted the second control.
  Projection kept `true` with no gap, warning or pending work on
  resume. Removing the claim kept both fields and exposed two
  uncited places with the same scripted projection.
- **Fix.** Share the state comparison in `verifying/schemas.py`
  between `verifying/validators.py` and `pipeline/current.py`.
  Compare recorded booleans on the same control type and normalized
  printed prompt, including two unlabeled controls. An equal state
  on any comparable control suffices. Distinguish opposite states,
  a missing later state and no comparable earlier state. Keep text
  checks separate. Apply the existing non-strict rule to each
  judgment, decision and proposed correction. Check saved claims
  against their bound page files before reusing dependent results.
  In `verifying/verification.py` and `assembling/assembly.py` retain
  a matching first answer when only its review needs repeating.
  In `pipeline/runner.py` account for the pending review in both
  forecasts before assembly can use the combined file.
- **Checks.** Ran `PYTHONPATH=src .venv/bin/python -B -u -` from the
  same root with setup A, disposable synthetic forms, loopback-only
  stand-ins and supplemental rendering disabled. Checked 36 combinations
  of checkbox or radio, prompt presence and both three-way states,
  plus 15 contrasts including duplicate, unrelated, numeric and
  multilingual prompts, other field types and matching and differing
  titles. Each independent judgment received feedback on its own
  retry. New item IDs received fresh feedback. Reaffirmation kept the
  omission and showed `model_kept` on the later item in review and
  HTML. Zero retries gave `retries_ran_out`. Removing the claim
  kept both marks. A failure only on the second judgment stayed in
  its checks. Repeat lists alone still do not trigger arbitration.
  Seven decision cases included disagreement, exhaustion, valid
  correction, failed correction retaining the original with an issue
  and successful correction on retry.
- **Requests.** The full case planned 27 attempts before and after.
  Two retries raised actual sends from eight to ten and simulated
  Opus cost from USD 0.192 to 0.240. Across Opus, Astra and Carbon
  with styles on and off, the document cases planned 21 attempts
  and used eight including two retries. Simulated cost was USD 0.192
  for Opus and Carbon and USD 0.384 for Astra. Each break request
  had two 1688 × 2184 images. Each stand-in response reported 3,000
  input and 600 output tokens, zero cache reads and writes. Grants
  covered dispatch and holds cleared.
- **Reuse.** Used `.venv/bin/python -B -u -` with
  `git --no-optional-locks archive 3f687b1 src/pydelity` and separate
  processes for committed and working imports. Load withheld seven
  affected results. Equal states, unclaimed items and repeated titles
  reused for free. Estimates changed no files. All ten retained both
  page files byte for byte. A stale second judgment needed two verifier
  sends. A stale applied correction needed two reviews and a changed
  chain with review. Neither repeated the original producer, even
  after a simulated refusal. Standalone and full runs, enabling and
  disabling review, sync load and async resume agreed. An invalid
  page raised `OutputError`. Restoring it allowed free reuse. AG and
  batch 2 matched DEV-037 before and after the reuse changes, including
  five Z interruptions, seven AA preparation failures and four AF
  partial selections.
- **Tests.** `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/verifying/test_validators.py`
  passed all 63 before and after. `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/verifying/test_verification.py tests/pydelity/assembling/test_assembly.py tests/pydelity/assembling/test_chains.py`
  gave 121 passes and the same three failures before and after
  (final run with `--tb=no`). Two expect detailed logs for paired
  boxes and a failed check. One expects earlier HTTP 400 wording.
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/pipeline/test_runner.py -k 'page_break or reuses_everything or review_issues'`
  passed all three. `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --no-cache --check` on the six changed sources,
  `.venv/bin/ty check src --output-format concise`, installed imports
  via `.venv/bin/python -B -c` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed. Imports resolved to this checkout. Docstring coverage was 100%.
- **Limits and resumption.** macOS, Python 3.13.9 and scripted replies
  only. A reaffirmed repeat can still omit a changed field with a
  warning and no projection gap. No inference about field identity,
  images or meaning. Affected saved results can need new requests.
  No live calls, recovery, private inputs, saved run edits, test
  changes, formal disposition or commit. Preserve the approved
  revision, locked style, frame 1, `AFTER_IMPLEMENTATION` and
  `FULL_DELIVERABLE`. Pause before DEV-041 with 33 steps done and
  29 pending.

---

### DEV-041 — Keep named repeats before the continuation

`Status`: `DONE` `Depends On`: `DEV-040, DEV-034` `Acceptance`:
`AC-029, AC-030`

Batch 7 · I-84

**Goal**

Share the actual start boundary between verdict checks and execution of
omissions.

**Affected Area**

`verifying/validators.py`, assembly break decisions and `assembling/chains.py`.

**Expected Outcome**

Keep any source at or after the continuation start even if a retained decision
calls it repeated. Preserve the diagnostic and independent amount after
exhaustion. Valid preceding repeats still apply. Leave similarity judgments to
the model.

**Self-Check**

Run `verifying/test_validators.py`, `assembling/test_chains.py`. AJ with two
equal payments of 125, a legal preceding repeat and an at-boundary claim. Trace
the independent judgment, decision, kept sources, omitted items, review and
restart.

**Developer self-check · [F-036](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-036) / I-84**

- **Assessment.** Started clean in `/Users/tzz/Projects/private/idi/pydelity`
  on `tz6/evals` at `31806bb622f6cab247eae328b6a722e75b5e4998`.
  The `src` and `tests` trees were `d927c5051c4a37e9c45d64f5d1072f878429412f`
  and `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes were `b7e15ea1b401366c` and `e8c6b7f10a9964b0`.
  Checked frame 1, the approved batch 7 assignment, AJ, both I-84
  accounts, DEV-034 and DEV-040. Scope, design, context, verification,
  review, decisions and both issue reports matched DEV-037.
  `git --no-optional-locks diff HEAD -- src/pydelity | shasum -a 256`
  gave `c0769bd0f7c26c7f3c97ee1166b10fced6ac6f18cf823a65422c529465e30426`.
- **Problem.** AJ kept one 125 with the repeat claim and two without
  it. In the longer payment case both judgments accepted the second
  amount. Assembly protected the start itself but allowed an item
  after it to join the chain and go into `left_out`. The incomplete
  projection then had no warning or gap. Removing the claim exposed
  one uncited source. Unchanged resume repeated neither request.
- **Fix.** Pair each claim with its own start in the later page's
  item order in `verifying/schemas.py`. In `verifying/validators.py`
  report a later item as a strict `repeats` failure. Existing ID and
  duplicate checks handle missing items and the start itself. Text
  and field comparisons retain their separate non-strict outcomes.
  In `assembling/chains.py` skip the impossible repeat before linking
  or dropping anything. Keep the join and a `verdict_not_applied`
  issue naming the item. The arbiter, correction checks and recorded
  decision already use the shared checks and effective verdict.
  In `pipeline/current.py` require evidence for each start and item
  on each judgment, original decision and applied correction. A text
  or state warning alone cannot validate a misplaced omission.
- **Checks.** Ran `PYTHONPATH=src .venv/bin/python -B -u -` with
  setup A, synthetic inputs, disposable outputs, loopback stand-ins
  and supplemental rendering disabled. Both amounts now have their
  own sources, including after zero, one and two retries. The same
  projection gave one `section_uncited` gap. Citing both gave both
  amounts and no gap. Checked separate feedback, successful retry,
  a failure on either judgment alone, HTML and saved review, valid
  titles mixed with invalid repeats, opposite marks, and a failed
  chain that split without losing either amount. Eleven decision
  cases covered arbitration, a passing review of an impossible claim,
  exhaustion, rejection of an invalid correction with the original
  retained, successful correction and a valid preceding title.
  With `PYTHONPATH=src .venv/bin/python -B -c`, checked 200 combinations
  of reading order, direction and rotation including IDs across 999,
  multiple continuations in both orders, missing IDs, another piece's
  start, separate proof per claim, list entries and tables.
- **Cost and reuse.** Across Opus, Astra and Carbon with styles on
  and off, the full case planned 27 attempts. Compared with eight
  sends and USD 0.192 on baseline Opus, four strict retries gave
  twelve sends and simulated USD 0.288 on Opus and Carbon, USD 0.576
  on Astra. Every break request used two 1688 × 2184 images. Each
  reply reported 3,000 input and 600 output tokens, zero cache reads
  or writes. Grants covered requests and holds cleared.
  Used `.venv/bin/python -B -u -` with
  `git --no-optional-locks archive 31806bb src/pydelity` and separate
  processes. Of eleven prior results, load withheld seven affected
  results. Four controls resumed for free. Estimates changed no files.
  All page files stayed byte-identical. A stale independent review
  or applied correction reused its valid first answer. Four refusals
  left no stale document and resumed successfully. Declining an arbiter
  repair sent nothing. On approval the forecast updated after three
  arbiter sends and before the one newly needed join. Standalone,
  sync and async runs agreed across review toggles and reload. An
  invalid page raised `OutputError`. Restoring it allowed free reuse.
  AG and batch 2 matched DEV-037 before and after, including five Z
  interruptions, seven AA preparation failures and four AF selections.
- **Existing tests and Tester follow-up.** `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/verifying/test_validators.py tests/pydelity/assembling/test_chains.py`
  passed 126 before. Both runs after with `--tb=short` passed 125.
  The sole changed assertion at `verifying/test_validators.py:1406`
  expects only a non-strict text mismatch. The named sentence also
  follows the table it supposedly precedes. Confirmed the additional
  strict failure and the original text warning in isolation. Moving
  the sentence before that table left only the original warning.
  Kept both checks and left the assertion to Tester.
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/verifying/test_verification.py tests/pydelity/assembling/test_assembly.py`
  gave 58 passes and the same three failures before and after
  (final run with `--tb=no`). Two expect detailed logs for paired
  boxes and failed checks. One expects earlier HTTP 400 wording.
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --no-cache --check` on the four changed
  sources, `.venv/bin/ty check src --output-format concise`, imports
  via `.venv/bin/python -B -c` and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed. Imports resolved here. Docstring coverage was 100%.
- **Limits and resumption.** macOS, Python 3.13.9 and offline replies.
  The page's recorded order and the model's chosen continuation
  determine eligibility. Meaning remains a model judgment. Affected
  results can need fresh requests. No live calls, recovery, private
  inputs, saved run edits, test changes, formal disposition or commit.
  Preserve the approval, locked style, frame 1, `AFTER_IMPLEMENTATION`
  and `FULL_DELIVERABLE`. Pause before DEV-042 with 34 steps done and
  28 pending.

---

### DEV-042 — Preserve numbered entries and cumulative list depth

`Status`: `DONE` `Depends On`: `DEV-041, DEV-038` `Acceptance`:
`AC-029, AC-030`

Batch 7 · I-62

**Goal**

Check entry boundaries and depth across every slot of a continued list before
accepting its correction.

**Affected Area**

`assembling/validators.py`, `assembling/chains.py` and chain review.

**Expected Outcome**

Only explicit continuation combines entries. Keep distinct markers, entry order,
cumulative nesting and valid same-role joins. Preserve the prior usable chain or
split safely on an impossible assignment.

**Self-Check**

Run `assembling/test_chains.py`. AJ with four entries squashed into three,
legitimate continuation, a level change and a sub-list across several breaks.
Compare markers, levels and sources after correction and reload.

**Developer self-check · [F-035](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-035) / I-62**

- **Assessment.** Started clean in `/Users/tzz/Projects/private/idi/pydelity`
  on `tz6/evals` at `fb8edd6e7cc5f42d60a254afea671fcaa0e252f2`.
  The `src` and `tests` trees were `3cf9a1cbfd32cb343c93e553069b5bfb9bbda8ca`
  and `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes were `d25c728fa9f652d9` and `9d0a1dd3207f4510`.
  Checked frame 1, the approved batch 7 assignment, both I-62 accounts,
  AJ, list decisions, DEV-011, DEV-038 and DEV-041. Scope, design,
  context, verification, review, decisions and both issue reports
  matched DEV-037. With the source edits below,
  `git --no-optional-locks diff HEAD -- src/pydelity | shasum -a 256`
  gave `16d9c07910200255777007d71fc9b4733b55e9f5f19a6f13865e3cbb6e0d191d`.
- **Problem.** AJ kept four entries in the control and three after
  a join with a space. The verifier could also swap later entries
  or move the last to a separate list or paragraph. The boundary
  pair stayed intact and each source appeared once. Assembly took
  only the first marker and depth of each slot. Both the three-value
  projection and the reordered one reported zero gaps.
- **Fix.** In `assembling/validators.py` check each continued source
  list against consecutive slots of one list unit in page order.
  Count a later source in a slot only if explicit continuations connect
  it to the first source. Check the actual last and first entries
  at a break. Use strict `verdict_joins` in the existing answer,
  correction, window and saved chain checks. The first source now
  identifies the entry that `assembling/chains.py` uses for its marker
  and cumulative shift. The shift calculation and retry policy stay
  unchanged. In `pipeline/current.py` and `pipeline/runner.py` bind the
  rule to joined units with list sources, including entries moved to
  text or cells. Keep independent page, break and chain answers.
- **Checks.** Used `PYTHONPATH=src .venv/bin/python -B -u -` with
  setup A, synthetic inputs, isolated outputs, loopback stand-ins and
  supplemental recovery disabled. AJ on either page split safely after
  three invalid answers. A repaired second answer joined. For I-62
  the original kept four markers, sources, projected values and
  levels 0, 1, 1, 0 through report and reload. Checked swaps, a
  missing, repeated or unknown source, joining the boundary, a
  detached entry and moves into text and a cell. A valid second
  correction applied. With no retries a valid correction could
  rescue an invalid answer, a bad correction left a usable original
  and two invalid answers kept the pages split with review.
- **Boundaries.** Tried every permutation and partition of four
  references under five verdicts. Of 192 layouts each, only the
  intended layout passed for a new entry and for a genuine continued
  entry. Neither interior endpoint nor a text join between lists
  admitted a layout. Checked order across suffixes 9 and 10, repeated
  bullets, unmarked entries, text on either side, a lead-in and a
  continuation through two intervening text pages. A five-page list
  kept levels 0, 1, 1, 2, 2, 2, 0 and seven values, including both
  sources of a split entry. Changes above one or below the available
  depth kept page levels and `verdict_not_applied`. In overlapping
  windows a bad early or late review kept the original, a corrected
  initial answer joined and an exhausted last window split all
  three pages. Switching assembly review on planned and sent three
  verifier requests only. Switching off sent none. Standalone,
  async, full and loaded results agreed on list content.
- **Reuse.** Ran `.venv/bin/python -B -u -` with separate imports from
  `git --no-optional-locks archive fb8edd6 src/pydelity` and the working
  tree against eleven temporary results. Load kept an unrelated text
  join and withheld ten with joined list sources, including wholly
  text and table outputs. Estimates left the assessed files intact.
  Reassembly needed no request. An invalid original split. Rejected
  reviews restored valid answers unless a later window had seen
  different inputs, in which case the chain split. The saved page,
  break and chain files compared were byte-identical. One dependent
  projection changed from three values to four. Nine attempts were
  planned. The new stand-in needed a refreshed upload. One proposer,
  one projector and one verifier response were metered. Unchanged
  resume added no charge. As in DEV-038, locally reassembled reviewed
  windows refreshed `assembled_at` and the report while preserving
  document content and issues.
- **Cost and controls.** The full two-page case planned 36 attempts.
  Baseline Opus used ten sends and simulated USD 0.240. With two
  strict review retries, Opus and Carbon used twelve and USD 0.288
  each, Astra twelve and USD 0.576. Checked English without styles
  and Persian with styles on all three. The join and three reviews
  each had two 1688 × 2184 images. Each reply reported 3,000 input
  and 600 output tokens with zero cache reads or writes. Holds
  cleared. AG and batch 2 matched DEV-037 before and after the
  currentness change, including the deferred picture case, five Z
  cancellations, seven AA preparation failures and four AF selections.
- **Existing checks.** `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/assembling/test_chains.py`
  passed all 63 before and after.
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/assembling/test_assembly.py tests/pydelity/assembling/test_reruns.py`
  gave 41 passes and one failure both times (baseline with `--tb=no`,
  final with `--show-capture=no`). The existing assertion at
  `assembling/test_reruns.py:225` expects earlier HTTP 400 wording.
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/pipeline/test_runner.py tests/pydelity/test_context_window.py tests/pydelity/projecting/test_projection.py -k 'a_rerun_with_unchanged_inputs or a_run_stopped_after_a_survey or a_run_that_fails_after_a_new_language or changing_styles_extracts_every_page or with_styles_off_no_request or a_pdf_too_long_for_one_request or a_chain_whose_two_page_window or a_crossing_answer_is_quoted'`
  passed all 11 selected cases.
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --no-cache --check` on the three changed
  sources, `.venv/bin/ty check src --output-format concise`,
  `.venv/bin/python -B -c` for installed imports and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed. Imports resolved here. Docstring coverage was 100%.
- **Limits and resumption.** macOS, Python 3.13.9 and offline replies.
  The checks rely on the extracted entries, their relative levels
  and the effective break verdict. Incorrect same-page extraction
  remains outside this correction. No live requests, recovery,
  private inputs, saved run edits, test changes, formal disposition
  or commit. Keep the approval, locked style, frame 1,
  `AFTER_IMPLEMENTATION` and `FULL_DELIVERABLE`. Pause before DEV-009
  with 35 steps done and 27 pending.

---

### DEV-009 — Validate figure coordinates and relationships before binding

`Status`: `DONE` `Depends On`: `DEV-037` `Acceptance`:
`AC-008, AC-009, AC-012, AC-013, AC-028, AC-029, AC-030`

Batch 15 · I-16, I-81

**Goal**

Preserve raw index types before coercion and check links against reliable
proposed geometry.

**Affected Area**

`extracting/schemas.py`, `extracting/validators.py`, `extracting/extraction.py`,
assembly link readers, crop and report navigation.

**Expected Outcome**

Require integer listed row and cell indexes in range. Reject booleans and
demonstrably disjoint valid proposed boxes. Invalid geometry proves no
disjointness. Keep separate failures by kind and position, invalid fallback
boxes and null crop only for an invalid figure. No nearest match, ref guessing
or measurement threshold.

**Self-Check**

Run `extracting/test_validators.py`, `extracting/test_overlays.py`. Compare
false with zero on both axes, disjoint and overlapping boxes, repaired link or
box, ambiguous refs and invalid geometry. Inspect kept endpoint, missing
expected crop, overlay legend, review and report.

**Developer self-check · I-16 and I-81**

- **Assessment.** Used `/Users/tzz/Projects/private/idi/pydelity` on
  `tz6/evals`. The staged DEV-042 changes matched the recorded patch
  and were committed separately before the baseline checks. The clean
  revision was `5633f4a0eeee3c3120b92c9f0bfa3975a5e838b1`, with
  `src` at `7910e4d3dd4084912809775c8c8b88837be6e231` and `tests`
  at `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes were `01b31d2485196375` and `b3f7cf0830cd1c48`.
  Checked the approved batch 15 assignment, both reports, frame 1,
  DEV-037, DEV-010, the figure decisions, original reproductions and
  controls. Scope, design, context, verification, review, decisions and
  reports matched the earlier assessment. With the five source changes,
  `git --no-optional-locks diff HEAD -- src/pydelity | shasum -a 256`
  gave `abe940ae6b8869e7050503a9ad9f82aa87d785acebb57b9dd22cd5c87eff5f96`.
- **Problem.** Parsing turned Boolean positions into integer indexes.
  The content check and assembly accepted any listed cell on the page,
  even when the two proposed boxes were entirely separate. Binding
  could also save a rejected coordinate after retries. In a synthetic
  two-table page a verifier changed the bottom table's first cell to
  row `false`, cell `true`, or moved a picture in the bottom table to
  the top table by changing only the reference. All three providers'
  stand-ins accepted both replacements on the first try. Projection
  credited the wrong `figure_link` alongside the independent picture,
  with no coverage gap or review issue. Reload kept the errors.
- **Fix.** In `extracting/schemas.py` both coordinate models require
  strict integers. Keep Boolean proposals intact only for the content
  check and retry record. All four page and verdict schemas with and
  without styles still request integers. In `extracting/validators.py`
  check the unambiguous table, the listed row and cell and any gap
  along either axis between valid boxes. Touching edges alone do not
  demonstrate separation. A bad box and its full-page replacement
  cannot prove a link wrong. Attach figure failures by kind and position.
  In `extracting/extraction.py` and `assembling/chains.py` use the same
  check before binding a proposal or using a saved placement. Leave
  an invalid original link empty on exhaustion. Preserve the picture,
  valid crop and issue. A failed correction leaves the valid original.
  No nearest match, overlap score, guessed reference or new request stage.
- **Inputs and outcomes.** Ran `PYTHONPATH=src .venv/bin/python -B -u -`
  with review setup A, disposable directories, synthetic pages and
  loopback replies. Checked 72 invalid coordinate inputs in Python
  and JSON and 72 proposed pairs from `false`, `true`, −1, 0, 1 and 2
  across both style settings. Compared 768 box cases across turns,
  page rotations, widths and styles. Checked injected Boolean indexes,
  bounds and disjoint boxes on saved items. A short saved box marked
  valid could raise while reading its edges. Guarded and rechecked
  short, reversed and invalid saved boxes.
  Nineteen page runs included unknown and wrong targets, bounds,
  horizontal and vertical gaps, edge contact, one grid square of
  overlap, partial overlap, bad boxes at either end and no link.
  Fourteen retry and review runs included repairs to either box,
  reference or index, a third-attempt repair, link removal, a passing
  review of an invalid original and exhaustion with and without retries.
  Five ambiguity controls covered duplicate and blank refs, shared item
  and container refs, separate pictures with the same ref and combined
  position and geometry errors. Inspected the legend, omitted outlines,
  issue targets, report anchors, crops, saved checks and reload. Only
  an invalid picture box suppressed its crop.
- **Consumers and cost.** After the fix all 12 comparisons on Opus,
  Astra and Carbon with styles off and on rejected both bad corrections
  after three attempts. Each kept the original cell, a verifier issue,
  the picture citation and the correct link with no coverage gaps.
  Estimated 24 requests before and after. Seven metered replies became
  nine including two retries. Each reported 3,000 input and 600 output
  tokens with zero cache reads and writes. Simulated USD 0.168 became
  0.216 on Opus and Carbon and 0.336 became 0.432 on Astra. Holds
  cleared. The Opus extractor saw one 1688 × 2184 image and each
  review saw the clean and marked images. Unchanged resume made no
  requests and kept the ledger byte for byte. The five-row control
  with 2, 3, 3, 2 and 2 pictures kept all 12 crops, independent
  citations and links through proposal, supplied mapping and projection.
  Forced text fallback gave two `pages_as_text` issues and no gaps.
- **Reuse.** In `pipeline/current.py` include the new checks for pages
  with a saved cell even when verification is off. Previously saved
  integers cannot reveal prior coercion. Used `.venv/bin/python -B -u -`
  with `git --no-optional-locks archive 5633f4a src/pydelity` in separate
  processes. Of eight synthetic outputs, two unlinked pages reused
  with zero requests. Six linked pages and their dependent results
  were withheld, including a valid link needing one reread. Bad
  originals exhausted three attempts without binding. Reviewed pages
  kept the good original after one extraction and three reviews.
  Changed projection estimated 21 requests and metered eight replies
  with an additional upload refresh. Surveys and facts stayed identical.
  On a three-page run, load withheld only the first page, its adjacent
  break and dependent document. Estimate planned 13 requests and
  changed no files. Async resume sent one extraction and one break
  request, retained the other pages and break, and removed the bad link.
  A further run sent nothing. Standalone extraction with review enabled
  repeated the extraction and three reviews. Disabling it reused the
  result. A missing expected crop and a damaged Boolean page each
  raised `OutputError` on load and recovered with one extraction.
- **Regression controls.** Repeated batch 2 before and after changing
  reuse. The five Z interruptions, seven AA preparation failures and
  four AF selections matched DEV-037. Only unchanged AF retained the
  first break. AG base, swap and span matched. Repeat and negative
  also flagged the separated picture. Moving only its synthetic box
  inside restored the earlier outcomes including the repeated picture
  assigned to DEV-014. Page membership of offered pictures is DEV-043.
- **Existing checks.** `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings --show-capture=no tests/pydelity/extracting/test_validators.py tests/pydelity/extracting/test_overlays.py`
  passed all 38 before and on both runs after the change.
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings --show-capture=no tests/pydelity/assembling/test_chains.py tests/pydelity/extracting/test_extraction.py tests/pydelity/projecting/test_projection.py tests/pydelity/report/test_html.py -k 'test_chains or crop or figure or picture or ids_points_and_links or never_answers_in_the_format or a_verifier_correction or the_verifier_s_verdict or turning_the_verifier_on or a_header_cell_spanning or report_shows_caption_links'`
  gave 80 passes and one failure before, then 74 passes and seven
  failures on both runs. The existing failure at
  `extracting/test_extraction.py:937` expects removal of unrelated
  temporary files. The missing crop was regenerated. The six newly
  failing cases at `assembling/test_chains.py:877,2938,4563` and
  `projecting/test_projection.py:2668,2709,2804` expect links that
  `tests/pydelity/conftest.py:252` places wholly below their tables.
  Repeating those six unchanged assertions with only the synthetic
  picture boxes moved inside the named tables passed all six. The
  fixture conflict remains for Tester. No tests changed.
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --no-cache --check` on the five sources,
  `.venv/bin/ty check src --output-format concise`,
  `.venv/bin/python -B -c` for installed imports and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed. Imports resolved here. Docstring coverage was 100%.
- **Limits and resumption.** macOS, Python 3.13.9. Proposed boxes can
  establish a contradiction. Overlap cannot establish which cell owns
  a picture. Rechecking older linked pages may cost new requests.
  No live calls, charges, private inputs, obscured content recovery,
  saved run changes, formal disposition, staging or commit. Keep
  frame 1, approval, locked style, `AFTER_IMPLEMENTATION` and
  `FULL_DELIVERABLE`. Pause before DEV-043 with 36 steps done and
  26 pending.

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
and review fingerprints. Use the approved `extracting/overlays.py`. No new saved
image paths.

**Expected Outcome**

Scale the 0–1000 grid once per axis. Clamp only tolerated display edges.
Describe undrawable proposals. Each review retry sees the submitted answer's
sheets after the shared clean evidence. Check corrections afresh and retain a
usable original on failure. Count one expected sheet, answer and legend for
pending review and guard every actual sheet. Unverified pages do no drawing and
incur no sheet cost.

**Self-Check**

The original DEV-008 and DEV-009 prerequisites were met for the marked views.
Their new corrections leave this completed outcome intact. Repeat alignment,
legend and sizing controls in DEV-018. See
[earlier step evidence](#earlier-step-evidence) for actual commands, results and
limitations.

---

### DEV-043 — Check the page of an offered picture

`Status`: `DONE` `Depends On`: `DEV-009, DEV-011, DEV-038` `Acceptance`:
`AC-012, AC-013, AC-029`

Batch 15 · I-61

**Goal**

Constrain an offered picture’s destination by the source pages of the actual
cell.

**Affected Area**

`assembling/validators.py`, `assembling/chains.py` and retained figure
assignments.

**Expected Outcome**

Reject a provably impossible reassignment to an unchanged row on another page.
Permit a real continuing or spanning cell. Keep the original valid edge,
separate picture and diagnostic when a replacement fails.

**Self-Check**

Run `assembling/test_chains.py`. Use the same offered figure against an earlier
row, a continuing cell and a spanning cell. Inspect both independently citable
endpoints after correction, fallback and resume.

**Developer self-check · I-61**

- **Assessment.** Started clean in `/Users/tzz/Projects/private/idi/pydelity`
  on `tz6/evals` at `68b07a41dfa41d87dd3891204041be66bb84b774`.
  The `src` and `tests` trees were `41ecc0199816c1149f55c93261d3c2d028950e61`
  and `d491308ce053cc437ee51470c42d296182dedc99`. Entry plan and state
  SHA-256 prefixes were `06839fc8bd3595d6` and `1ac3e9a68ec5afa6`.
  The committed DEV-009 source patch matched its recorded digest.
  Checked the approved batch 15 assignment, frame 1, both I-61 accounts,
  the figure decisions, DEV-009, DEV-011 and DEV-038. Scope, design,
  context, verification, review, decisions and the two issue reports
  matched the DEV-037 hashes. With the five source edits,
  `git --no-optional-locks diff HEAD -- src/pydelity | shasum -a 256`
  gave `99915d700515c8fee509304b9bd28d8f9a671a79a9516015d975705641764ab0`.
- **Problem.** A picture following page two's table was offered to
  the joiner. The verifier moved it from Square to Round on page one.
  References checked the item kind and prior placement. Coverage
  checked competing links. Neither connected the picture's page to
  the proposed cell. All three provider stand-ins accepted the change
  at once. The picture retained page index 1 while the cell cited
  only index 0. Projection credited `r1/c1` with `figure_link` and
  reported no gaps or issues. Reload repeated the error.
- **Fix.** In `assembling/validators.py` check each named figure
  against the pages of its cell's sources and applied continuations.
  For blanks and row spans include the covered rows, including copied
  rows. A neighboring spanning label cannot extend the cell beside
  it. A strict `references` failure identifies the figure, unit, slot
  and page. In `assembling/chains.py` follow the actual split rows
  across breaks. A check against surviving text alone rejected a real
  split when every cell on the later page repeated. Both sides of
  that row now qualify, including across a middle page. A header or
  other unchanged row still fails. An unknown location alone proves
  nothing. No assignment is inferred or moved by code.
- **Checks.** Ran `PYTHONPATH=src .venv/bin/python -B -u -` from the
  same root with review setup A, loopback providers, dummy credentials,
  synthetic tables and temporary outputs. The six full correction
  cases across Opus, Astra and Carbon with styles on and off kept
  `r2/c1` through proposal, projection, review, HTML and restart.
  The figure and cell remained separately citable on page index 1.
  Only that cell earned link credit. The verifier issue pointed to
  the picture. The saved correction showed the rejected destination.
  A bad original exhausting three attempts left both tables separate
  with `chain_split`. All cell and picture citations survived projection
  with no link credit or gaps.
- **Boundaries.** Fifteen retry and correction runs covered second
  and third attempts, zero retries, repair of an exhausted original,
  approval of an invalid original, two bad answers, an unknown figure,
  competing targets, valid reassignment, removal and no assignment.
  Checked 100 destinations in both directions with copied or rebuilt
  headers, ordinary cells, blanks and expanded columns. Also exercised
  bad references, alternate numeric spelling, invalid spans, spans
  within one page, across a copied row and beside the target, and two
  simultaneous moves in opposite directions. Six valid corrections
  covered a joined split cell, a split repeat, a continuing label,
  a repeated or absent later label and an ordinary row span. Each
  kept the independent picture and correct link without a gap.
  Rechecked a wholly repeated split row and a three-page split.
  Standalone assembly followed by enabling review in async assembly
  planned and sent three reviews. Turning review off sent nothing.
- **Reuse.** Compared separate imports from
  `git --no-optional-locks archive 68b07a4 src/pydelity` and the
  working tree using `.venv/bin/python -B -u -`. With only the fresh
  check, the old wrong link and projection still loaded and resumed.
  A later window could also replace or remove an earlier bad link.
  In `assembling/assembly.py` check original references before relying
  on later windows. In `pipeline/current.py` and `pipeline/runner.py`
  bind the rule to documents with a chain, table and figure even if
  the final link list is empty. This can require local reassembly
  of a valid or unlinked older result.
- Seven two-page and six windowed temporary results withheld the old
  documents on load. Estimate wrote nothing. Reassembly restored
  usable originals, split bad answers and stopped using later windows
  whose earlier input failed or changed. The earlier correction that
  disappeared from the final table now gave a split and review.
  Pages, breaks, crops and assembly answers stayed byte-identical.
  Twelve resumes sent nothing. A changed projection allowed twelve
  attempts and metered four responses for proposal, projection and
  their reviews. One extra attempt refreshed the stand-in's upload.
  Unchanged restarts sent nothing. As in DEV-038, individual window
  reviews can refresh assembly time and the report on local rebuild.
  Eight fresh three-page window cases covered valid joins, early
  and late corrections, both directions, retry, repair and exhaustion.
- **Cost and controls.** The reviewed case planned 39 attempts.
  Two strict retries increased sends from 11 to 13. Each reply
  reported 3,000 input and 600 output tokens and zero cache reads
  or writes. Simulated USD 0.264 became 0.312 for Opus and Carbon
  and 0.528 became 0.624 for Astra. Each join and review carried
  two 1688 × 2184 images. Holds cleared. Repeated AG and batch 2
  before and after both changes to reuse. The five Z interruptions,
  seven AA preparation failures and four AF selections matched
  DEV-009. Only unchanged AF kept the first break. The separated
  picture in AG still raised `content`. Omitted picture placements
  remain assigned to DEV-014.
- **Existing checks.** `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings --show-capture=no tests/pydelity/assembling/test_chains.py`
  gave 60 passes and the same three failures before and after.
  The shared picture fixture at `tests/pydelity/conftest.py:252`
  places the picture below its named table. The assertions at
  `assembling/test_chains.py:877,2938,4563` and the three linked
  projection controls from DEV-009 passed with just the synthetic
  boxes moved inside, in memory.
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings --show-capture=no tests/pydelity/assembling/test_assembly.py tests/pydelity/assembling/test_reruns.py`
  gave 41 passes and one failure before and after. The assertion at
  `assembling/test_reruns.py:225` expects the previous HTTP 400 wording.
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings tests/pydelity/pipeline/test_runner.py tests/pydelity/test_context_window.py tests/pydelity/projecting/test_projection.py -k 'a_rerun_with_unchanged_inputs or a_run_stopped_after_a_survey or a_run_that_fails_after_a_new_language or changing_styles_extracts_every_page or with_styles_off_no_request or a_pdf_too_long_for_one_request or a_chain_whose_two_page_window or a_crossing_answer_is_quoted'`
  passed all 11 selected cases.
  `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --no-cache --check` on the five changed
  sources, `.venv/bin/ty check src --output-format concise`,
  `.venv/bin/python -B -c` for installed imports and
  `.venv/bin/interrogate --generate-badge "$temporary_directory" src`
  passed. Imports resolved here. Docstring coverage was 100%.
- **Limits and resumption.** macOS, Python 3.13.9. Page consistency
  cannot determine which eligible cell a picture illustrates. Changed
  downstream evidence may require new requests. No live calls, charges,
  recovery, private inputs, saved run edits, test changes, formal
  disposition, staging or commit. Preserve the approval, locked style,
  frame 1, `AFTER_IMPLEMENTATION` and `FULL_DELIVERABLE`. Pause before
  DEV-044 with 37 steps done and 25 pending.

---

### DEV-044 — Validate caption direction and preserve every fragment’s targets

`Status`: `PENDING` `Depends On`: `DEV-009, DEV-042` `Acceptance`:
`AC-009, AC-012, AC-013, AC-029, AC-030`

Batch 7 · I-82, I-20

**Goal**

Handle the two caption cases together from the page boundary through assembly.
Batch 15 refers to this batch 7 step.

**Affected Area**

`extracting/validators.py`, extraction context, `verifying/validators.py`,
`assembling/chains.py` and shared evidence.

**Expected Outcome**

Validate directions against actual neighboring pages on answers and corrections.
Resolve local links from every caption fragment in source order, then explicit
adjacent targets. Deduplicate resolved IDs without moving units. Keep impossible
retained links visible and inert.

**Self-Check**

Run `extracting/test_validators.py`, `assembling/test_chains.py`. AK and AO on
single, first, middle and last pages. Combine multiple fragments, a later local
target, legal adjacent targets, repeats and an impossible correction. Inspect
ordered unique links, diagnostic and unchanged unit order through reload.

---

### DEV-014 — Carry explicit picture links through omissions and window cuts

`Status`: `PENDING` `Depends On`: `DEV-043, DEV-044, DEV-041` `Acceptance`:
`AC-012, AC-013, AC-017, AC-019, AC-021, AC-023, AC-027, AC-028, AC-029, AC-030, AC-032`

Batch 7 · I-19

**Goal**

Preserve a repeated label’s picture association when the label is omitted. Keep
unresolved evidence through document and projection publication.

**Affected Area**

`assembling/chains.py`, `assembling/schemas.py`, `assembling/evidence.py`,
`proposing/`, `projecting/`, coverage and report readers.

**Expected Outcome**

Use only an explicit destination. Otherwise retain source and picture as an
unresolved edge. Index both directions, deduplicate and offer independent
picture records. After placement group linked endpoints once in the table’s
window. Keep standalone placed figures when needed. Missing, competing and
unresolved links remain visible with separately citable endpoints.

**Self-Check**

Run `assembling/test_chains.py`, `projecting/test_projection.py`. AG with and
without a destination on a repeated label. Follow both endpoints through joins,
span expansion, packs, window cuts, citations and gaps. Compare the 2/3/3/2/2
groups, competing links, partial placement and rejection of unseen targets.

---

### DEV-012 — Persist each piece’s physical ancestry beside the outline

`Status`: `PENDING` `Depends On`: `DEV-014, DEV-042` `Acceptance`:
`AC-014, AC-015, AC-017, AC-023, AC-027, AC-028, AC-030, AC-032`

Batch 15 · I-21

**Goal**

Change the document writer and all readers together. Walk local box links before
substituting merged IDs.

**Affected Area**

`extracting/` link materialization, `assembling/schemas.py`,
`assembling/chains.py`, `assembling/evidence.py`, `proposing/`,
`projecting/places.py`, `projecting/merging.py`, coverage and HTML.

**Expected Outcome**

Keep piece-local parents, relationship status and fills. Publish unanimous
summaries only. Follow each proven path for placement and cited holders. Surface
conflicts even at one destination. Never split a model group or assign the first
parent globally. Preserve omitted headings, titles, outline order and
independent box evidence.

**Self-Check**

Run `assembling/test_assembly.py`, `projecting/test_projection.py`. AO2 with A
then B, truly continued parents, root change, missing links and cycles. Inspect
second-page and spanning units, fills on cells, rows and units, explicit
mapping, conflicting paths, text fallback, alternate style setting, both request
families and reload. Check the index 55 heading and table controls.

---

### DEV-045 — Decide translation from every nonempty contributor

`Status`: `PENDING` `Depends On`: `DEV-012, DEV-039` `Acceptance`:
`AC-027, AC-028, AC-030, AC-031`

Batch 11 · I-42

**Goal**

Retain the ordered language evidence of the pieces actually joined into each
text.

**Affected Area**

`assembling/schemas.py`, `assembling/chains.py`, `translating/translation.py`,
batch planning and fingerprints.

**Expected Outcome**

Use existing compatibility rules for every nonempty piece. Copy as already
translated only if all are known compatible with the target. Otherwise translate
the whole once, preserving styles and notation. Keep the evidence when holding
variants. Reflect changed jobs in the estimate and consent check.

**Self-Check**

Run `assembling/test_chains.py`, `translating/test_translation.py`. AJ with
text, list and cell joins in both orders, compatible scripts, unknown and mixed
tags, empty pieces, option-only and all-target controls. Compare requests,
retained tags, batches, rerun cost and unchanged reuse.

---

### DEV-046 — Reject blank replacements of meaningful wording

`Status`: `PENDING` `Depends On`: `DEV-045` `Acceptance`:
`AC-028, AC-029, AC-030`

Batch 16 · I-25, I-38

**Goal**

Validate full translation and both simplifiers against the actual source and
kept text.

**Affected Area**

`translating/validators.py`, `assembling/validators.py`, translation,
plain-version and correction selection.

**Expected Outcome**

Whitespace or empty replacements cannot erase meaningful text. Preserve
legitimate empty inputs, permitted null copy, notation and whole-text variants.
Keep the usable version and diagnostic when correction fails. Apply in both
style modes.

**Self-Check**

Run `translating/test_translation.py`, `assembling/test_assembly.py`. AO with
blank, whitespace, valid and null responses in each path. Compare initial
failure, retry, exhaustion, failed correction, retained text, styles, saved
review and free reload.

---

### DEV-047 — Keep objections with the wording they concern

`Status`: `PENDING` `Depends On`: `DEV-003, DEV-046` `Acceptance`:
`AC-028, AC-029, AC-030`

Batch 11 · I-70, I-71

**Goal**

Retain answer and verifier provenance with held translations, original plain
text and translation plain text across assembly and switches.

**Affected Area**

`assembling/assembly.py`, `assembling/schemas.py`, `translating/translation.py`,
`pipeline/current.py`, review and report collection.

**Expected Outcome**

Restore exactly the current unresolved issues for each surviving variant.
Preserve language evidence, answer identity and review status. Drop stale
warnings on resolution or replacement. Never reintroduce superseded wording or
feed variants to packs and windows. Rebuild locally when only applied variants
change.

**Self-Check**

Run `assembling/test_reruns.py`, `translating/test_translation.py`. AF on
reassembly, partial rerun, instructions, target and plain off/on changes.
Inspect held wording and objections at pause, load, resolution, replacement and
unchanged resume. Compare calls and fingerprints separately.

---

### DEV-048 — Retain distinct non-text furniture in mapped evidence

`Status`: `PENDING` `Depends On`: `DEV-047, DEV-013, DEV-014` `Acceptance`:
`AC-012, AC-016, AC-017, AC-023, AC-027, AC-028, AC-030`

Batch 14 · I-57

**Goal**

Use actual mapped units for shared evidence and window sizing after placement.

**Affected Area**

`assembling/evidence.py`, `proposing/` packs and reviews,
`projecting/places.py`, `projecting/prompts.py` and planning.

**Expected Outcome**

Keep separate pictures and state-bearing items with identical or empty printed
text at one path. Preserve path-and-text deduplication for genuine printed
repeats and the furniture coverage boundary. Carry original membership, citable
context and linked-group cost without making metadata citable.

**Self-Check**

Run `projecting/test_projection.py`, `proposing/test_domain_schema.py`. Place
two unlabeled states, two pictures and repeated printed headers together.
Inspect proposal, mapping, projection and verifier inputs, soft cuts, own
places, prefix size, fingerprint changes, conditional count and unchanged reuse.

---

### DEV-049 — Validate complete projection text before typed decoding

`Status`: `PENDING` `Depends On`: `DEV-048, DEV-001` `Acceptance`:
`AC-017, AC-023, AC-024, AC-028, AC-029, AC-030`

Batch 16 · I-47, I-68

**Goal**

Capture each projector and window verifier attempt at the adapter boundary and
decode the actual structured text exactly. Bind reuse to that proof.

**Affected Area**

`providers/ledger_model.py`, provider adapters, `projecting/decoding.py`,
`projecting/agents.py`, `projecting/llm.py`, saved answer checks and
fingerprints.

**Expected Outcome**

Join final text deltas in order per attempt, including streams, with existing
permitted fence handling. Reject duplicate decoded keys and unrepresentable
numbers before maps or floats lose information. Fail safely without complete
text. Preserve `JsonValue`, output modes, charges and one shared retry budget.
Withhold unsafe corrections and unproven old answers and dependents.

**Self-Check**

Run `projecting/test_projection.py`, `providers/test_ledger_model.py`. Send
scripted raw text through all three local adapters and both agents, streamed and
whole. Compare escaped nested duplicates, split tokens, missing text, adjacent
large integers and decimals, underflow, overflow and safe fractions. Compare
exact retained values, retries, hashes and actual file round trips. Never
reconstruct proof from a dictionary.

---

### DEV-050 — Persist a finite rejected-correction outcome

`Status`: `PENDING` `Depends On`: `DEV-049` `Acceptance`:
`AC-017, AC-023, AC-025, AC-027, AC-028, AC-029, AC-030`

Batch 16 · I-48

**Goal**

Distinguish an unsafe correction inside a readable review from an absent
correction or unusable envelope.

**Affected Area**

`projecting/decoding.py`, `projecting/llm.py`, `projecting/schemas.py`,
`projecting/projection.py`, `assembling/schemas.py` summaries, load and review.

**Expected Outcome**

Keep the usable original, safe findings, attempts, strict shape failure, reason
and safe location. Record a failed review with correction unapplied. Omit the
unsafe body from retry records, serialized verdict and hashes. Fingerprint the
finite rejection. Preserve distinct envelope, refusal, token-limit and provider
failures. Exhaustion without a usable original raises `ProjectionError`.

**Self-Check**

Run `projecting/test_projection.py`. Contrast `1e400`, duplicate members and
lossy corrections with genuine absence, a valid correction and a broken
envelope. Compare zero and positive retries, exact charges, saved window,
summary, domain, diagnostics, load and free resume. No substitution with null.

---

### DEV-015 — Resolve quotes against distinct contributing positions

`Status`: `PENDING` `Depends On`: `DEV-050, DEV-011, DEV-014` `Acceptance`:
`AC-006, AC-010, AC-011, AC-017, AC-018, AC-020, AC-023, AC-027, AC-028, AC-030, AC-032`

Batch 8 · I-22

**Goal**

Use one source-position traversal for ordinary quote validation, resolution and
later style and coverage effects. Keep explicit crossing order separate.

**Affected Area**

`projecting/positions.py`, `projecting/places.py`, `projecting/validators.py`,
`projecting/merging.py`, `projecting/support.py` and request evidence.

**Expected Outcome**

Expand allowed places in document order. A row and child visit each occurrence
once. Preserve genuinely repeated positions. A parent copy requires one text. A
reading requires the complete recorded sequence, table and ordinal and exact
distinct cells in first-use order. Emit a single cited string with original
ranges. The composite gets no whole-text variant.

**Self-Check**

Run `projecting/test_projection.py`, `extracting/test_readings.py`. AE with
parent and child in both orders, reversed text, doubled occurrence, two true
occurrences, narrow citations and gaps. Compare valid and partial crossing
answers including a return to one cell, pages and offsets. Reject unseen places
on resolve as well as check.

---

### DEV-051 — Limit marker omission and variants to the cited text

`Status`: `PENDING` `Depends On`: `DEV-015` `Acceptance`:
`AC-017, AC-020, AC-027, AC-028, AC-029, AC-030`

Batch 8 · I-23, I-79, I-73

**Goal**

Apply entry-marker rules only on the source side of locally available evidence.
Use source completeness for variants.

**Affected Area**

`projecting/positions.py`, `projecting/validators.py`, `projecting/merging.py`,
`projecting/support.py`, `projecting/projection.py` and window inputs.

**Expected Outcome**

Omit only the actual marker of a cited entry. Reject invented signs, ticks or
quantities. Attach variants only for a complete single underlying text. Preserve
valid substrings with gaps. Excluded or distant markers neither justify a quote
nor invalidate this window.

**Self-Check**

Run `projecting/test_projection.py`. AE with added minus, tick and list number,
true printed quantity, partial signed amount and a complete value. Change a
marker in another window or an exclusion. Compare accepted text, variants,
hashes, retries and unchanged calls.

---

### DEV-052 — Map styles through the verified quote positions

`Status`: `PENDING` `Depends On`: `DEV-051, DEV-012` `Acceptance`:
`AC-017, AC-030, AC-031`

Batch 8 · I-26, I-52

**Goal**

Project style runs from the same offsets used for matching, including canonical
composition, whitespace, line boundaries and omitted entry markers.

**Affected Area**

`styles.py`, `projecting/positions.py`, `projecting/merging.py` and domain
string emission.

**Expected Outcome**

Preserve styles in either normalization direction, including the suffix after a
changed-length match. Keep ambiguity handling, opt-in fills, source ranges and
styles-off behavior. Avoid a second independent string search.

**Self-Check**

Run `projecting/test_projection.py`. AI and AM with both bullet forms,
decomposed and composed Hangul, Indic vowel signs, accented Latin and following
digits. Inspect bold, strike, color and fill boundaries in the value and on
reload. Compare styles off.

---

### DEV-053 — Carry verbatim forms through schema choices

`Status`: `PENDING` `Depends On`: `DEV-052` `Acceptance`: `AC-017, AC-029`

Batch 10 · I-66

**Goal**

Use one schema walk for the answer, review, merge and final validation with
inherited copy and quote forms.

**Affected Area**

`projecting/validators.py`, `projecting/merging.py`, answer forms and review
checks.

**Expected Outcome**

Preserve inherited `x-verbatim` through references and alternative trials. Keep
branch selection stable. Validate the answer form at review and the resolved
string’s enum at final validation. Preserve diagnostics for missing evidence or
unsupported structure.

**Self-Check**

Run `projecting/test_projection.py`. AI and AN with flat, inline and referenced
`anyOf` variants. Compare legitimate copy and quote corrections, missing
evidence, wrong structure and an out-of-enum resolved value at the correct
boundary.

---

### DEV-054 — Construct missing values from all applicable constraints

`Status`: `PENDING` `Depends On`: `DEV-053` `Acceptance`:
`AC-017, AC-027, AC-029, AC-030`

Batch 17 · I-53

**Goal**

Share the missing-value candidate walk between the window check and final fill.

**Affected Area**

`projecting/validators.py` including `empty_values` and `projecting/merging.py`.

**Expected Outcome**

Try null, empty array and recursive objects in that order. Combine inherited and
compatible branch requirements in declaration order, follow references and bound
recursion. Require the full constraints. Keep impossible fills missing with a
diagnostic. Generated defaults supply no identity or support.

**Self-Check**

Run `projecting/test_projection.py`. Compare accepted inline and referenced
parent-plus-branch required arrays, explicit empties, impossible defaults and
cycles. Check first valid fill, no needless retry and agreement after merge and
reload.

---

### DEV-055 — Use the same identifying evidence for locality and grouping

`Status`: `PENDING` `Depends On`: `DEV-053` `Acceptance`:
`AC-017, AC-027, AC-029, AC-030`

Batch 17 · I-78

**Goal**

Compute direct identifying places and sibling uniqueness once before evaluating
a partial record.

**Affected Area**

`projecting/validators.py`, `projecting/places.py` and `projecting/merging.py`.

**Expected Outcome**

Use own valid citations and resolved copies and quotes through arrays up to the
next record. Only exact sibling-unique places in owned non-furniture units or
citable context headings identify by overlap. A shared heading can allow
completion elsewhere. A local-only place record still needs unfillable fields.
Keep the separate direct citation check.

**Self-Check**

Run `projecting/test_projection.py`. Compare a heading by copy or quote with and
without a repeated heading citation. Contrast local evidence, sibling reuse, a
child citation, furniture and attribution only. Check actual correction
selection, retry counts and merged completion.

---

### DEV-056 — Choose one grouping rule from all original contributors

`Status`: `PENDING` `Depends On`: `DEV-055, DEV-054, DEV-036, DEV-049`
`Acceptance`: `AC-017, AC-018, AC-020, AC-030`

Batch 10 · I-30, I-75

**Goal**

Classify each array recursively and settle key unanimity before combining any
records.

**Affected Area**

`projecting/validators.py` applicable nodes and `projecting/merging.py`
contributor collection and grouping.

**Expected Outcome**

Only entirely record-free arrays use one-to-one multiset combination with
verbatim source equality. Keep nested arrays intact and join only direct
records. Every record-bearing contributing array and applicable node must agree
on one valid nonempty ordered key list. Any missing, positional, conflicting or
invalid rule selects place matching there. Record-free contributors abstain.

**Self-Check**

Run `projecting/test_projection.py`. AI and AN, equal flat and nested records on
distinct pages, repeated marks, plain arrays and all orders of three mixed
branches. Compare unanimous and absent keys, same-answer siblings, retained
origins and record counts before and after reload.

---

### DEV-057 — Compare fully resolved keys without conflating missing values

`Status`: `PENDING` `Depends On`: `DEV-056` `Acceptance`:
`AC-017, AC-018, AC-020, AC-030`

Batch 10 · I-39 · Batch 17 · I-27

**Goal**

Use typed recursive equality and separate unusable keys from explicit values
before fills or conflicts.

**Affected Area**

`projecting/merging.py`, `projecting/validators.py`, shared JSON comparisons and
schema selection.

**Expected Outcome**

Explicit permitted null is a key. Missing, failed, invalid or generated parts
force place grouping among unkeyed records only. Compare objects without key
order, arrays in order, equal numbers across spellings and booleans distinctly.
Normalize key strings by NFC and collapsed trimmed whitespace. Ordinary strings
remain exact. Use numeric equality for arrays, conflicts, schemas and
identifiers.

**Self-Check**

Run `projecting/test_projection.py`, `proposing/test_domain_schema.py`. Compare
failed nested copies, absent keys, legal null, zero, true, 1 and 1.0, large
adjacent values and equivalent key strings. Inspect record count, retained first
spelling, conflicts, canonical schema comparison and evidence. Keep same-answer
siblings distinct.

---

### DEV-058 — Order array keys bottom up using owned evidence

`Status`: `PENDING` `Depends On`: `DEV-057` `Acceptance`:
`AC-017, AC-018, AC-020, AC-030`

Batch 17 · I-58, I-85

**Goal**

Resolve ordering before matching each parent and freeze the resulting key for
publication.

**Affected Area**

`projecting/merging.py`, `projecting/places.py` and source-order lookup.

**Expected Outcome**

Use the earliest own place in the contributing window’s owned units, including
placed furniture. Context may identify but cannot order. In merge order give
unanchored items the nearest preceding anchor, otherwise first following. Sort
stably or retain merge order with none. Align later key evidence by position.
Assign pointers after sorting.

**Self-Check**

Run `projecting/test_projection.py`. Reverse copied code arrays with equal and
unequal final values. Change only a context heading. Compare local anchors,
preceding and following neighbors, stable ties, no anchors and nested keys.
Confirm no parent regrouping from later support.

---

### DEV-059 — Publish unique paths for every repeated record base

`Status`: `PENDING` `Depends On`: `DEV-058` `Acceptance`:
`AC-017, AC-018, AC-020, AC-030`

Batch 17 · I-29

**Goal**

Compute all sibling bases in final order from the actual grouping rule before
default filling. Widen the public path segment and update every ID consumer
together.

**Affected Area**

`projecting/schemas.py`, `projecting/merging.py`, conflict references, readers,
`report/html.py` and first-party callers.

**Expected Outcome**

Keep literal properties and normalized key objects or place/index fallback.
Number every occurrence of a repeated base. Use the typed pair for the entire
collision class when adding `$n` would overwrite or collide. Recompute
descendant and conflict IDs. Preserve unaffected paths, user fields and final
pointers.

**Self-Check**

Run `projecting/test_projection.py`, `report/test_html.py`. Use user `$n` values
1, 1, 2, colliding synthetic and user bases, ordinary repeats, nested
descendants and Unicode. Compare unique compact IDs to paths, pointers, conflict
links and load. Confirm unchanged IDs for unaffected records.

---

### DEV-016 — Credit only surviving payloads at final pointers

`Status`: `PENDING` `Depends On`: `DEV-059, DEV-035, DEV-051, DEV-014`
`Acceptance`:
`AC-017, AC-018, AC-019, AC-020, AC-021, AC-023, AC-027, AC-028, AC-029, AC-030`

Batch 9 · I-32, I-36 · Batch 18 · I-35

**Goal**

Carry each origin with its actual contributor through reading, grouping,
conflict selection and emission. Validate qualifiers before granting credit.

**Affected Area**

`projecting/validators.py`, `projecting/merging.py`, `projecting/support.py`,
`projecting/schemas.py` and `projecting/projection.py`.

**Expected Outcome**

Require a surviving specific value or an unambiguous direct record payload. Keep
false and zero. Reject whitespace-only credit, malformed verbatim inference,
unrestricted boolean-as-mark claims and invalid state, picture or link
qualifiers. Preserve properties. Report invalid attribution separately from
missing content. Keep inherited citations, rejected answers and generated
defaults out of support.

**Self-Check**

Run `projecting/test_projection.py`. AE with a flag on a sentence and amounts,
real mark beside copied words, blank payloads, malformed bare string, valid
copy, quote, zero and false. Inspect exact components, pointers, bases, state
and link gaps. Remove one contribution and compare all outputs.

---

### DEV-060 — Account for each contributing occurrence once

`Status`: `PENDING` `Depends On`: `DEV-016` `Acceptance`:
`AC-017, AC-018, AC-020, AC-021, AC-029`

Batch 18 · I-67

**Goal**

Match disjoint contributions together, bounded by the actual occurrences in each
surviving scalar.

**Affected Area**

`projecting/support.py`, `projecting/positions.py` and `projecting/merging.py`.

**Expected Outcome**

One value cannot represent repeated digits through two references to the same
range. Intersect ambiguous matches, unite distinct proven ranges and deduplicate
identical contributions. Keep genuine separate occurrences and split evidence.
Never infer scalar coverage from a public citation union.

**Self-Check**

Run `projecting/test_projection.py`. Compare 10 against 1010 with one, both and
overlapping fragment claims, a complete value and distinct payloads. Keep
missing digits visible. Repeat the direct 10 beside 100 control and inspect
emitted offsets and reload.

---

### DEV-017 — Report missing marks and numeric content by position

`Status`: `PENDING` `Depends On`: `DEV-060, DEV-052` `Acceptance`:
`AC-012, AC-013, AC-018, AC-019, AC-020, AC-021, AC-029, AC-032, AC-034`

Batch 9 · I-31, I-43

**Goal**

Calculate component gaps from credited positions, then share the result across
the machine and human outputs.

**Affected Area**

`projecting/support.py`, `projecting/merging.py`, `projecting/projection.py`,
`review.py`, `pipeline/runner.py` and `report/html.py`.

**Expected Outcome**

Keep ordinary word matching. Preserve partial combining groups, marks and
punctuation-only content, numeric signs, separators, scale and units in place.
Traverse children even with a cited parent. Distinguish partial, absent,
unplaced and intentional gaps. Preserve exact page and cell detail through row
summaries, review, load and escaped HTML.

**Self-Check**

Run `projecting/test_projection.py`, `report/test_html.py`. AE with complete,
partial and split combining evidence, attached or spaced signs, moved decimal or
comma, slash, colon, percent and per mille. Compare quote, direct record and
explicit attribution. Check the saved pair and HTML for the same gaps and zero
coverage requests.

---

### DEV-061 — Require a valid exclusion before suppressing a link gap

`Status`: `PENDING` `Depends On`: `DEV-017, DEV-012, DEV-014` `Acceptance`:
`AC-013, AC-019, AC-020, AC-021`

Batch 18 · I-34

**Goal**

Carry actual placement reasons for both endpoints through coverage and
reporting.

**Affected Area**

`projecting/places.py`, `projecting/merging.py`, `projecting/projection.py`,
`review.py` and `report/html.py`.

**Expected Outcome**

Only a valid throughout exclusion with null path and nonblank reason exempts an
endpoint. Missing or invalid reasons retain the warning and actionable
association gap, including when both units have independent citations.
Distinguish unknown paths, failed placement and missing pictures. Preserve
specific cell and page detail.

**Self-Check**

Run `projecting/test_projection.py`, `report/test_html.py`. Compare missing,
whitespace and valid reasons, nonexistent paths, no placement and opposing piece
destinations. Inspect both endpoints, separate picture and link credit,
exclusions, coverage, review, HTML and local rebuild.

---

### DEV-062 — Locate each conflict alternative by its own evidence

`Status`: `PENDING` `Depends On`: `DEV-059, DEV-017` `Acceptance`:
`AC-018, AC-021, AC-030`

Batch 18 · I-80

**Goal**

Emit precise verified sources for each competing value, including discarded
ones, after final ordering.

**Affected Area**

`projecting/merging.py`, `projecting/schemas.py`, `review.py`,
`pipeline/runner.py` and `report/html.py`.

**Expected Outcome**

Use an alternative’s own record citations only if no more precise value sources
exist. Keep established null and earliest-window selection. Bind conflict
references to final IDs and pointers. Show both locations, with final support
from the winner alone.

**Self-Check**

Run `projecting/test_projection.py`, `report/test_html.py`. Place headings on
pages 1 and 3 and amounts on 2 and 4. Compare heading-only, direct and empty
record citations. Inspect each alternative’s page and cell, conflict links,
winning support, saved pair, review, load and HTML.

---

### DEV-018 — Reconcile the full run with its estimate and saved work

`Status`: `PENDING` `Depends On`:
`DEV-001, DEV-010, DEV-033, DEV-047, DEV-048, DEV-050, DEV-061, DEV-062`
`Acceptance`:
`AC-003, AC-004, AC-005, AC-006, AC-007, AC-008, AC-009, AC-010, AC-011, AC-012, AC-013, AC-014, AC-015, AC-016, AC-017, AC-018, AC-019, AC-020, AC-021, AC-022, AC-023, AC-024, AC-025, AC-026, AC-027, AC-028, AC-029, AC-030, AC-031, AC-032, AC-033, AC-034`

All 18 batches · Integration and regression controls

**Goal**

Close the remaining integration differences across survey, extraction, breaks,
assembly, translation, schema and projection. Repeat the planning and spending
comparisons with final evidence.

**Affected Area**

Step planners and verifiers, `pipeline/runner.py`, `pipeline/current.py`,
`costs/`, `providers/`, `api.py`, `cli.py`, `report/` and affected first-party
consumers.

**Expected Outcome**

Plan, consent, holds, effective requests, charges and current outputs agree
across standalone and full runs. Count actual metadata, review-only work,
retries, cache treatment and conditional expansions. Pause and failure show only
valid progress. An unchanged resume sends nothing. Inspection and report
identify PDF, pages, review choices, remaining issues and spend.

**Self-Check**

Run `pipeline/test_runner.py`, `providers/test_ledger_model.py`,
`test_context_window.py`, `report/test_html.py`. Run the integrated matrix in
Plan Notes, including both carried outcomes, pauses, changed and identical
resume and the independent-comparison inputs. Compare per-job counts, sizes,
serialized evidence, request captures, proof, cost and output identities. Record
commands and limits. Satisfy the full Developer gate before routing.

## Plan Notes

### Assignment restored

Suspended Assignment 1 is resumed for the recorded design failure. The nested
frame 2 has closed. The earlier interruption and its exact reason remain
[below](#suspended-assignment-1). Active frame 1 is the implementation
correction owned by Developer, returning to implementation review. The incoming
`RESUME` from Architect does not close that frame. No pending change or
outstanding obligation was found. Developer project references are `NONE`.

- At `9121b0a73eb2bffe229e966a596ad1d1cc8053f7` the design changed from SHA-256
  prefix `f147feb7a3ce38f1` to `c3082b239987d61b`. The incoming plan
  `bb44fd37e748ecc2` includes the suspension and STEPWISE clarification since
  `ed12444340f22379`. Compared with `11491c6`, only the state, plan and design
  changed. Reviewed implementation and tests still match `3bf3db2`. The initial
  working tree was clean.
- Scope, context, decisions, verification, implementation review and both
  supplementary reports match the input hashes in the suspension. Read the
  updated
  [design](../specs/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md),
  `graveyard/decisions_and_backlog.md`, `artifacts/issues_to_fix.md` and
  `artifacts/issues_validation.md` in full. The
  [implementation review](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#progress-and-conclusion)
  governs formal status. The two reports supply cases and controls. Neither
  report changes.
- The design settles all five questions. Its technical acceptance criteria,
  ordering, risks and alternatives apply across these steps. The audited
  boundaries and existing
  [scope](../scope/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md)
  cover the work. AC-001 and AC-002 remain design evidence. DEV-001 and DEV-010
  stand because the failure evidence concerns their inputs or consumers, with no
  disproof of the dependency floors or marked views. The other 16 carry their
  prior obligations plus the corrections assigned here. New outcomes such as
  record matching and ID publication are separate from the old DEV-016 support
  work.
- The proposal made no implementation claims. Current results are under each
  step. The old graph, open design questions, preliminary order, historical
  modes and earlier handoffs are superseded for execution. The
  retained source mappings, reproductions, positive controls,
  [previously approved names](#approved-names) for existing uses and earlier
  implementation evidence remain available. The earlier Tester pass covers
  different inputs and contracts.

### Developer self-check before DEV-005

The user requested a correctness check of the first two groups before
continuing. This is Developer evidence. No independent assessment, design
change or implementation was performed. The earlier step entries describe
their original checks. The self-check reopened only DEV-021, DEV-004
and DEV-025. At that point nine of 62 steps remained done and 53 were
pending. Five of 32 formal findings and ten of 77 primary catalogue
entries had their assigned implementation. Reviewer owns disposition.
See the [implementation contract](#implementation-contract) for progress
since the check and each reopened step for its correction evidence.

The failures below are within the approved outcomes. Keep all step IDs,
names, dependencies, acceptance criteria, original mappings and exclusions.
Use a same-state implementation failure in DEVELOPING. Preserve frame 1,
its reason and `RerunThrough: NONE`. The overall assignment is unchanged.
The user continued to DEV-021 for the ledger correction. Pause before
each of DEV-004 and DEV-025. Complete both before starting DEV-005.
Keep DEV-022 through DEV-024 as regression controls. Any material change
still requires a proposal and explicit approval.

#### Inputs and checks

- At the repository root, macOS, Python 3.13.9, clean HEAD
  `f5fd24d5b1bf080155849902692e68ca2cb05409`, source tree
  `4ee52816449b1e309feefc94f624815cdd38d355` and tests tree
  `d491308ce053cc437ee51470c42d296182dedc99`. Compared the ten commits
  since `9121b0a`. No test changes. Scope, design, context, decisions,
  implementation review, verification and both supplementary reports
  matched the DEV-007 hashes. Checked design lines 230–247 and 988–1028
  alongside the approved outcomes, original findings and validation.
- Used `PYTHONPATH=src .venv/bin/python -B -` with in-memory probes,
  temporary output roots, the public `irs_form_1040a_1965_scan.pdf`,
  synthetic PDFs and JSON markers, dummy credentials, loopback providers
  and external sockets blocked. Used a synthetic file at the reserved
  path for the permission comparison. No live request, recovery of
  obscured content or actual spending. Compared request roles, marker
  presence, hashes, file identity, visibility, status and counts locally.
  Private inputs, existing saved runs and both issue reports stayed intact.
- Repeated the wider pytest command recorded under DEV-025 verbatim,
  retaining all four deselections, the replay exclusion and the paid
  marker filter. Exit 1 with 673 passes, 22 failures and 34 warnings
  in 120.73 seconds. Repeated just those 22 node IDs with
  `.venv/bin/python -B -m pytest -q -p no:cacheprovider -m 'not costs-money' --tb=line --disable-warnings -n 4`.
  Exit 1 with the same 22 failures and 26 warnings. Checked the assertion
  sites. Seventeen expect earlier diagnostic wording or error chains,
  two expect radio states without visible proof, two expect untracked
  temporary files to be removed and one expects an unowned upload cache
  to be replaced. No additional failing ID relative to DEV-025. The
  newly reproduced cases below are outside those assertions.
- `.venv/bin/ruff check --no-cache --output-format concise src`,
  `.venv/bin/ruff format --check --no-cache src`,
  `.venv/bin/ty check src --output-format concise` and
  `git diff --check 9121b0a..HEAD` passed. Used
  `node .standards/bin/check.mjs` at entry and after recording the
  results, plus `markdownlint-cli2 --no-globs` on the plan and state.

#### Corrections required before proceeding

- **DEV-021 · AC-017, AC-028.** Retain I-37, I-40 and
  [F-015](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-015)
  as controls. A direct input or hard link to the active PDF, schema
  or configuration was rejected unchanged before requests. An additional
  hard link from `cost.jsonl` to an unrelated file outside the output
  folder was accepted. A one-line synthetic file lost its original
  contents and gained three simulated responses. A separate valid
  ledger with a second name also appended three rows through both names.
  The control with independent files preserved its neighbor. In
  `pipeline/current.py` lines 351–392 and 1139–1157, path and input
  checks allow a multiply linked regular ledger. `costs/ledger.py`
  lines 36–69 and 116–124 confirm descriptor identity but can truncate
  or append through every name. Require an independent destination
  during preflight and at the open descriptor before mutation. Exercise
  late changes, both root modes, standalone calls and normal appends.
  Keep intent, receipt and damaged-tail reconciliation in DEV-005 and
  DEV-026. This correction concerns the existing path boundary.
- **DEV-004 · AC-005, AC-017, AC-028.** Recheck I-76 and
  [F-014](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-014).
  With recovery explicitly off, select an ordinary supplied schema
  through a symbolic link. At the public recovery-off log notice change
  the link to a synthetic proposal under `recovered/<digest>/`. The
  mapper and projector received its marker. Ordinary schema notes and
  HTML contained it. A link pointing there at entry raised `ConfigError`
  with no writes or requests. A stable independent link mapped safely.
  A separate estimate with the change returned a positive cost without
  writing or sending. `pipeline/current.py` lines 1737–1747 check the
  resolved path before `pipeline/runner.py` emits the notice.
  `proposing/domain_schema.py` lines 328–335 and 1567–1578 later check
  link count and read by path. Bind permission to the actual schema
  bytes used for selection. Verify stable independent inputs and changes
  during selection for both estimation and execution.
- **DEV-004 · proposal origin.** Generate different proposals in two
  disposable folders for different PDFs. Put the second proposal beside
  only a copy of the first index in a fresh root. Estimating the first
  PDF accepted the combination. Running it classified the file as
  `edited` and sent the second proposal's marker to the mapper. This
  also occurred with conflicting ownership evidence. With no index,
  selection stopped without requests. The second PDF's own copied index
  avoided mapping but the run reached the proposer before replacement
  failed. A genuine same-PDF edit mapped successfully.
  `pipeline/current.py` lines 815–831, 1076–1082 and 1425–1434 derive
  edit authority from the copied index without establishing its origin
  in this folder. Recheck that proof before automatic use or spending.
  Keep legitimate edits, including atomic editor saves, explicit safe
  selections and valid PDF switches. Never follow an external path from
  saved metadata to establish trust.
- **DEV-025 · I-14, I-45 · AC-017, AC-021, AC-028, AC-034.** Supply
  the local editable file explicitly through a parent-relative path or
  a symbolic link. Change only its description after completion. Reload
  returned the old completed record, notes, domain and coverage while
  estimate requested new work. Malformed JSON then raised `ConfigError`
  on execution with zero requests but reload still exposed all four
  and the old HTML remained. Renaming the output folder after direct
  selection exposed the same path comparison. The direct path in the
  original folder withheld stale results and an independent supplied
  snapshot remained reusable. With a preexisting explicitly selected
  file and no generated-proposal history, reload hid the invalid results
  but execution left the proven report in place. Selection resolves
  paths. `pipeline/current.py` lines 1437–1450 and
  `pipeline/runner.py` lines 3700–3717 test path spelling or require
  generation proof for withdrawal. Preserve the local dependency through
  publication and reload. Distinguish ownership of the report from
  permission to replace the schema. Retest aliases, reformatting, moves
  and invalid edits while preserving independent inputs and read-only
  inspection.

#### Controls that still held

- **DEV-007 and DEV-019.** Repeated 26 synthetic checkbox and radio pairs.
  Covered controls gave matching pixels at four resolutions, no state
  hints and matching extractor and verifier inputs, including retries.
  Visible outlined and rotated controls retained both states. Diagnostic
  sentinels were absent on send-back, acceptance, repeated non-strict
  failure, exhaustion, review and run errors. Correction requests still
  carried the intended evidence.
- **DEV-002 and DEV-020.** Repeated four page-count swaps, four restored
  full runs, two limited selections, the upload and report swap and all
  93 observations for AD, Z, AA, AF, T, W, R, S and U, including
  [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
  and I-12. Results matched the prior baseline. Invalidating each of
  facts, survey and one page fingerprint separately hid affected saved
  evidence and dependent results. Estimates preserved the files.
  Each repair completed and repeated with zero further requests.
- **DEV-022, DEV-023 and DEV-024.** Lookalike backups survived. Losing
  the manifest rebuilt both owned JPEGs without requests. A foreign
  manifest, a substituted JPEG or a linked JPEG left both images intact
  and withheld HTML. Only a proven obsolete crop was removed. Edited
  and hard-linked crops survived. A substituted run record blocked
  replacement. Interrupting a PDF switch at the first facts rename
  found no prior HTML or publication entry. Missing and interrupted
  domain pairs hid both members and rebuilt without a request.
- These are targeted Developer checks on one platform. Windows, power
  loss, concurrent independent processes and live providers remain
  unverified. No formal Tester or Reviewer record changed.

### Major issues after the ledger link correction

The user requested another correctness check of DEV-007, DEV-019,
DEV-002, DEV-020, DEV-021, DEV-004 and DEV-022 through DEV-025. This
Developer self-check covers major issues only. It adds one file-loss
case and reproduces the three open schema failures. No implementation
or independent assessment took place.

- **DEV-021 · AC-017, AC-028.** Reopen only this additional step. Keep
  the existing link correction and the original
  [F-015](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-015),
  I-37 and I-40 controls. An unrelated regular `cost.jsonl` containing
  one complete JSON object with two unrelated keys, terminated by a
  newline, passed preflight in a fresh output folder. An ordinary
  document-only run on a one-page synthetic PDF with overwrite off
  returned completed. All 37 original bytes disappeared from the same
  file and three stand-in ledger rows remained. A standalone survey
  left one row. Also reproduced without the newline, and with a complete
  unrelated last record following real stand-in rows. Estimate changed
  nothing. Two unrelated records stopped the run before requests.
- `pipeline/current.py:440–465` checks location, regular file, number of
  links and open identity. None establishes that an existing file is safe
  to truncate. `costs/ledger.py:184–196` skips any invalid last entry.
  Lines 73–79 truncate on every validation failure, including a complete
  record in a different format. The same truncation exists at HEAD.
  Lines 131–153 first capture the identity at append. Replacing an empty
  ledger with the complete foreign file during ordinary confirmation,
  over-limit approval or just before recording the first response erased
  that file too. Substitution at `os.open` was caught. Budget denial,
  an unrelated filename, normal empty and valid ledgers, missing newline
  repair and the linked-file controls behaved as expected.
- Refuse an unsafe existing destination before spending. Recheck before
  mutating it if the file changes after admission. Preserve unrecognized
  complete records and verify zero writes to the conflicting file with
  overwrite off and on, ordinary and standalone calls, both approval
  paths and replacement after a response. Retain valid appends and
  verified incomplete-tail handling. This is destination protection.
  Durable accounting and reconciliation of genuine interrupted writes
  stay in DEV-005 and DEV-026. No new persisted contract or issue ID.
- **DEV-004 · AC-005, AC-017, AC-028.** Repeated both cases from the
  [earlier check](#corrections-required-before-proceeding). With recovery
  off, redirecting a previously safe schema link at the off notice sent
  the reserved-directory marker to the mapper and projector and wrote
  it to ordinary notes and HTML. Standalone proposal sent it to the mapper.
  Estimate returned a positive amount. An already redirected link was
  rejected without writes or requests. The independent link was safe.
  `pipeline/current.py:1785–1795` checks a different point in time from
  `proposing/domain_schema.py:1567–1578` and `proposing/validators.py:1869`.
  Separately, a fresh folder with only A's index and B's proposal gave
  a positive estimate for A and classified B's content as an edit.
  Both mapper and projector received B's marker. Missing proof stopped
  selection. Genuine edits and explicit selection worked. Recheck the
  authority derived at `pipeline/current.py:1121–1134`.
- **DEV-025 · AC-017, AC-021, AC-028, AC-034.** After a meaningful change
  to the explicitly selected local proposal, a parent-relative path,
  symbolic link or renamed output folder returned an old completed run,
  notes, domain and coverage on load. Estimate required new work. Invalid
  JSON then stopped execution without requests but left the same results
  and HTML. With an explicit local file lacking generation history, load
  hid the results but failed execution still left the old report. The
  original direct path, harmless formatting and independent external
  selection behaved correctly. See `pipeline/current.py:1485–1498` and
  `pipeline/runner.py:3700–3717`.

#### Assessed work and regression controls

- From repository root on macOS with Python 3.13.9 at
  `f5fd24d5b1bf080155849902692e68ca2cb05409`. The four uncommitted
  implementation files matched the DEV-021 correction. SHA-256 of
  `git diff HEAD -- src/pydelity` was
  `349a1b75163818bb8df68f11d00e2e4e67765ad64da5cd6c2c4f1ebaa78489dc`.
  Other pending changes at entry were this plan and `.standards/STATE.md`
  (SHA-256 prefixes `2e37aa6494318ffd` and `df33dc0dabf97a35`). Context,
  decisions, scope, design, review, verification and both supplementary
  reports matched the DEV-007 hashes.
- Ran `PYTHONPATH=src .venv/bin/python -B -` with in-memory checks in
  temporary roots. Used synthetic controls, harmless markers, the public
  `irs_form_1040a_1965_scan.pdf`, dummy credentials, loopback providers,
  external sockets blocked and replay disabled. Mode simulations used
  an absent-view stub. No private inputs, saved runs, real recovery, live
  requests, charges, test edits or changes to other roles' evidence.
- AB and AE controls passed. Covered checkbox and radio pairs had equal
  pixels at four resolutions and equal extractor and verifier text with
  no state or value. Visible outlined pairs retained both states. Retry
  diagnostics omitted markers through send-back, repetition, acceptance
  and exhaustion. Corrections kept their evidence. Two simulated HTTP
  400 failures omitted raw provider text.
- Matched all 93 AD, Z, AA, AF, T, W, R, S and U observations including
  the resolved interruption controls. Repeated 20 permission mismatch
  calls, the CLI and question paths, 40 ledger entry-point checks,
  11 original collision cases, 13 append substitutions and 24 concurrent
  writes. Late link checks released all holds. Matched all three provider
  cost controls. Backups and unrecognized images survived. A PDF switch
  withdrew owned HTML before an interrupted facts replacement. Missing
  and interrupted domain pairs rebuilt without requests.
- Reran the wider pytest command under the DEV-021 correction verbatim,
  including paid, replay and recovery exclusions. Exit 1, 673 passed,
  22 failed and 34 warnings in 119.51 seconds. The 22 failing node IDs
  exactly matched the preceding run. The new file-loss case is outside
  those assertions. Checked `node .standards/bin/check.mjs`,
  `markdownlint-cli2 --no-globs` on plan and state and `git diff --check`.
  No native Windows, actual power loss or concurrent independent process
  check. Formal disposition remains with Reviewer.

Keep the same-state implementation failure and recovery frame 1 unchanged
in scope. At this check nine of 62 steps were done including two carried
forward. Five of 32 findings and ten of 77 primary catalogue entries had
their assigned implementation. Keep the existing step definitions, approved ordering
and mappings. Resume only after explicit continuation, one step at a time.

### Major report issue found after DEV-005

The user requested a major-issues-only check of groups 1 and 2. This is
Developer evidence. One failed outcome reopens DEV-024, batch 13,
[F-043](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-043)
and I-13. The earlier results still describe the original cases. Reviewer
retains disposition. Twelve of 62 steps remain done including two carried
forward. Six of 32 formal findings and 15 of 77 primary cases have their
assigned implementation. The ledger work in DEV-005 remains valid.

- **Inputs.** Clean HEAD `2bd3d64c007743c61fd0c0425d95d8f4897adaa5`,
  `src` tree `c7b60e3c49e71b92fba7f114a438498fe5e44047` and `tests` tree
  `d491308ce053cc437ee51470c42d296182dedc99`. Rechecked the approved
  outcomes for DEV-007, DEV-019, DEV-002, DEV-020, DEV-021, DEV-004
  and DEV-022 through DEV-025 against the design, implementation review
  and both issue reports. Ran `PYTHONPATH=src .venv/bin/python -B -`
  in temporary roots with loopback providers, dummy credentials, external
  connections blocked, synthetic inputs and the public scan fixture.
- **Reproduction.** Run `irs_form_1040a_1965_scan.pdf` as A with
  `pause=False`. Append one HTML comment to `report.html`. Run B, two
  synthetic blank pages of 262 by 420 points, in the same output root
  with default overwrite and recovery off. Compare both linked JPEGs
  against a separate B run. A's unchanged HTML still names A and prints
  A's digest, but `report/pages/0000.jpg` and `0001.jpg` both match B.
  The B run reports `completed`, logs a failed report write and omits
  the HTML from `current.json` outputs. A repeat sends zero requests
  and leaves the mismatch. Opening the ordinary file can expose B's
  pages to someone reading A's report.
- **Controls.** The same mismatch occurred after replacing A's HTML
  with a byte-identical copy, adding a hard link, removing only its
  outputs entry, or starting with copied HTML in a fresh root. Untouched
  A switched completely to B, including the HTML, index and both images.
  Standalone measurement withdrew the ordinary owned report on a PDF
  change. Checked interrupted publication and repeat runs.
- **Cause and required correction.** `pipeline/current.py` can leave
  protected HTML in place during `_withdraw_report`. `report/images.py`
  checks the manifest and JPEGs before replacing them. Only afterward
  does `pipeline/runner.py` attempt HTML publication, which can fail the
  ownership check. Before changing linked assets, establish whether the
  report can be safely withdrawn or published. Preserve unrecognized
  HTML and its evidence together. Check all cases above, standalone
  measurement, interruption, unchanged resume and regeneration. Recheck
  DEV-023 ownership and DEV-025 invalidation as controls. The failure
  does not disprove their outcomes or require new names or contracts.
- **Other checks.** Opposite covered checkbox and radio states produced
  identical facts and request text. Visible controls retained their
  states. Retry, upload and provider errors excluded the injected markers.
  Source swaps during open, confirmation, fallback and render retained
  the bound PDF. Schema edits through an alias hid stale results on load.
  Invalid edits blocked reuse. Repeated the wider pytest command under
  DEV-005 with the same paid, replay and recovery exclusions. Exit 1,
  671 passed, 24 failed and 34 warnings in 126.24 seconds. The failure
  groups match DEV-005. The mixed report was found separately. No live
  calls, obscured content recovery, private PDF or saved run access,
  implementation edits, test edits or formal assessment.

Keep the same-state implementation failure in DEVELOPING and preserve
recovery frame 1. The user requested continuation of group 3 and later
groups in a new Codex Developer session. DEV-005 is done. Resume group 3
with DEV-026 only, then pause. Keep the DEV-024 correction open and
visible at the pause. No waiver of the report requirement or change
to the approved dependencies. Retain STEPWISE, locked `tony`,
AFTER_IMPLEMENTATION and FULL_DELIVERABLE. Omit the files modified and
how to run sections unless requested. No automatic commits.

### Major issues after DEV-033

The user requested a major-issues-only review of group 3 before DEV-034.
This Developer self-check reopens two existing steps in batch 12. Earlier
results still apply to the cases actually checked. No change to contracts,
names, dependencies, primary assignments or formal dispositions.

**Assessed inputs and checks**

- Clean `tz6/evals` at `16483b2ab3018e4c0c0b6acc681da1cd4356205f`,
  `src` tree `951aa51375ec148c92ceebdde02e2ec284cd5d04` and `tests` tree
  `d491308ce053cc437ee51470c42d296182dedc99`. Plan and state SHA-256
  prefixes `b3e48a6198b14307` and `646cf2a98c7ab39d`. Reviewed the 12
  group 3 steps since `46e76d2`, separating the DEV-024 correction.
  Rechecked the approved scope and design, context, decisions, original
  reproductions, verification, implementation review and both issue
  reports. Reproductions below concern AC-025, AC-027 and AC-028.
- Ran `PYTHONPATH=src .venv/bin/python -B -` on macOS with Python 3.13.9,
  temporary roots, dummy keys, loopback provider stand-ins, external
  connections blocked and replay disabled. Used the public
  `irs_form_1040a_1965_scan.pdf` fixture and synthetic pages. All spend
  and failures below were simulated. Checked records against actual
  requests and kept inspection and estimates read-only.

**DEV-027 · I-59 · A standalone call loses the prior spending bound**

1. Save the accounting pair after standalone survey. Run with verification,
   French translation and no pause. The folder now has 21 responses worth
   USD 0.504. Call standalone survey or extraction with verification again.
   Both reuse the saved inputs with zero sends. The bytes of `run.json`
   and their ownership digest still match.
2. Restore just the earlier accounting pair. Change projection instructions
   to "Use the supplied text." and set its output limit to 4,096 tokens.
   Keep verification, translation and default rates. At `max_cost=0.47`,
   load reports complete history at USD 0.024. Estimate adds USD 0.340820
   and reports no overrun. Execution sends two projectors and two reviews,
   completing with USD 0.120 recorded. Prior spend alone exceeded the cap.
   Without the standalone call, the same restore shows 20 missing responses
   and raises `BudgetExceededError` with zero sends. The normal larger
   output reservation can independently block dispatch despite a bad total.
3. A single-file restore also fails. After survey, interrupt the first page
   append before any byte. The failed run records one unresolved attempt.
   Reuse survey, then restore only the pre-attempt checkpoint. With the
   ledger untouched, the next page runs under USD 100 without a decision.
   Omitting the standalone call or substituting an estimate stops all sends.

`pipeline/runner.py:2867` suspends prior work. In `pipeline/current.py`,
selection at lines 2802–2806 withdraws the dependent run. Lines 2350–2359
remove its publication entry. Lines 1445–1448 then return no spending proof.
Preserve the selected run's trustworthy accounting evidence independently
of result visibility. Keep stale results hidden. Ownership alone must never
authorize a read. Recheck missing, changed and unbound records, PDF and
permission switches, refusal, intact reuse, load, estimates and admission.

**DEV-027 · I-59 · One receipt can also clear a different attempt**

1. Start with a saved survey. Extract two pages sequentially with zero
   retries. Snapshot the actual pair after the first page settles. Fail the
   second append before it writes. Temporarily truncate the ledger to the
   survey row and resume under USD 100. The run correctly stops. Its still
   published record identifies zero intact extraction responses, one
   missing response and one separate unresolved attempt for the failed run.
2. Restore the snapshot from immediately after page one. This restores the
   missing row but supplies no proof about page two. Load and estimate now
   report complete history and no unresolved attempt. The run sends six
   requests and completes without an over-limit decision. Keeping the
   second intent or omitting the truncation stops all sends. With only
   one page ever requested, restoring it correctly clears the gap.
3. `costs/accounting.py:290–305` includes missing responses in the proof
   but subtracts only intact responses when counting later settlements.
   The restored receipt thus counts twice. Account for all previously
   evidenced responses before crediting any settlement. Preserve uncertainty
   until the affected history is proved. Check both cases above separately
   and together, including restart and subsequent appends. Keep DEV-028
   and DEV-033 as controls for the resulting accounting and limit decision.

**DEV-006 · I-10 · A saved disagreement stops a paid resume**

This concerns the initial disclosure for
[F-039](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-039).

- On two synthetic text pages run `verify_breaks` with break verification
  on, plain text off and zero retries. The judge keeps pages separate and
  the reviewer joins the text. Before arbitration switch break verification
  off and change only the survey instructions to "Review page layout."
  Return the same survey. Run document-only without pausing or a dollar cap.
- The initial plan omits arbitration. One survey response is recorded,
  Python raises `SpendDeclinedError` and both interactive CLI acceptance
  and `--yes` exit 3 without a document. Enabling survey review instead
  also stops after two survey responses. A three-page case needing only
  the last page and its neighboring judgment stops after both. Repeated
  survey changes can repeat the stop. An unchanged retry completes with
  only the arbiter and joiner. Keeping break verification on finishes in
  one run. Replacing the original verdict removes the stale disagreement.
- `pipeline/runner.py:837` and `costs/budget.py:566–567` infer the
  possibility of arbitration from new review work. A retained disagreement
  still requires a decision at `assembling/assembly.py:2419–2443`.
  The grant correctly stops the undisclosed branch at
  `costs/budget.py:296–301`. Disclose possible retained disputes before
  initial consent and count actual work when known. Preserve enforcement,
  agreement and no-work reuse. Recheck DEV-031, DEV-032 and DEV-033.
  Keep I-11 as a duplicate control. No over-limit send in this case.

**Controls and resumption**

- Repeated the DEV-033 wide pytest command with its spending filter and
  paid, recovery and replay exclusions. Exit 0, 26 passed, 26 warnings
  in 7.46 seconds. The last unfiltered offline result on the same sources
  remains 656 passed and 39 failed. No fresh full-suite claim.
- Rechecked concurrent reservations, pending prices, equality, refusal,
  cancellation, unpriced settlement, provider rejection, ambiguous failure,
  interrupted writes and torn tails. Repeated the 14 cancellation and
  preparation cases Z and AA. All three provider stand-ins gave 20 rows
  each. Removing one row blocked new work. Exact restoration and unchanged
  reuse added no calls. These controls passed.
- No live calls, private PDF or saved run changes, obscured content recovery,
  implementation, test, issue report or other role's artifact edits. No
  independent assessment or commit. Keep the same-state implementation
  failure in DEVELOPING with frame 1 unchanged. Resume DEV-027 only on
  explicit continuation, then pause before DEV-006. DEV-034 waits.

### Ninth group 3 check

- **Result.** The user requested a major-only check and fixes if needed.
  Rechecked all 12 accounting, reuse and consent steps. No further major
  issue reproduced. No implementation or assignment change.
- **Inputs.** Started clean at `8eb705d0bf90d7fc9b2e010422db62da037526e5`
  on `tz6/evals`. Source tree `70360303535409f4926d9e92868a03027d05530e`,
  tests `d491308ce053cc437ee51470c42d296182dedc99`. Plan and state
  SHA-256 prefixes `c0cdbbc9cdae4dfe` and `d1958e9f72b4ab6d`. The committed
  source diff matched the eighth check. Revisited the active recovery,
  context, decisions, scope, design, original reproductions, verification,
  implementation review and both supplementary reports from that check.
- **Accounting.** Used `PYTHONPATH=src .venv/bin/python -B -` from the root
  on macOS with Python 3.13.9, temporary outputs, the public scan and
  synthetic pages, local stand-ins, external connections blocked and
  replay off. Rotated Opus, Astra and Gemini across seven steps with
  reviews and rates of USD 0, 19 and 5000 per million tokens. Recomputed
  all 60 charges from usage and the selected rates, including 20 zeros.
  Step and run totals matched at USD 72.410400, 108.684000 and 180.273600.
  Changing prices, concurrency and the cap with keys removed preserved
  free reuse and both accounting files. Changed projection instructions
  blocked before dispatch and hid the stale result. Reverting was free.
- **Publication.** Interrupted the first verdict save immediately before
  and after replacement for breaks, assembly, translation, schema and
  projection. All ten withheld domain values and coverage on failure.
  After two refusals and remeasurement, only the five unpublished
  verdicts needed a verifier each. All restored the original values
  and repeated for free.
- **Consent.** Settled a charge between reservation and dispatch while
  USD 0.30 was reserved and USD 0.15 pending. With a USD 1 cap, USD 0.45
  and 0.55 settlements allowed both requests. USD 0.550001, USD 0.80
  and an unknown price blocked both on refusal. Approving the last two
  cases took one question each. Receipts reconciled in all seven cases.
- **Controls.** Repeated 1749 interrupted ledger writes, four missing
  terminators, 12 corruptions, 30 malformed checkpoints, 625 receipt
  combinations and 1296 mixed histories. Rechecked AL3, I-10 and its
  duplicate I-11, I-44, I-59 and I-72, 15 survey splits, six chain
  extensions, cancellation, retained decisions, changes to pauses,
  suppressed disclosures, CLI consent and 18 standalone calls. Passed.
- **Existing tests.** Used the DEV-006 correction's full `tests` command
  and spending filter with the same paid, replay and recovery exclusions.
  Exit 1 with 656 passed, 39 failed and 42 warnings in 126.34 seconds.
  The failing IDs matched the eighth check. Replacing `tests` with those
  IDs and `--tb=no` with `--tb=line --show-capture=no` reproduced all 39
  with 26 warnings in 10.28 seconds. They remain unresolved, including
  assertions about ceilings, output files and diagnostics. The spending
  filter exited 0 with 26 passed and 26 warnings in 6.70 seconds.
- **Checks and limits.** Repeated Ruff on source, format on `runner.py`,
  ty, 15 checkout import checks, workflow, counts, Markdown and diff checks.
  No live calls, obscured content recovery, private PDF or saved run
  changes, Windows or Python 3.14 checks. Only this plan updated. No
  commit or formal disposition. Keep frame 1 and all 38 remaining steps.
  Pause for explicit continuation with DEV-034 only.

### Primary assignments

The 32 open findings comprise one P0, 29 P1 and two P2. They account for 50
primary catalogue entries. The other 27 are P2 user rework. Each of the 77
entries below has one primary step. Split groups retain their common finding.
Shared implementation dependencies carry no additional case count. The original
[18 batch notes](#reconciliation-for-resumption) give the prior step anchors,
priorities, AC references, failure mechanisms and positive controls. This index
assigns the revised work.

- **Batch 1 · Visible controls.**
  - [F-012](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-012)
    · I-01 → DEV-007.
- **Batch 2 · Resolved interruption controls.**
  - [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
    and I-12 remain regression controls before and after changes to currentness.
    No open case.
- **Batch 3 · PDF identity.**
  - [F-013](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-013)
    · I-02, I-04, I-77 → DEV-020 · I-64, I-65 → DEV-002.
- **Batch 4 · Disclosure and input protection.**
  - [F-018](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-018)
    · I-03 → DEV-019.
  - [F-015](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-015)
    · I-37, I-40 → DEV-021.
  - [F-014](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-014)
    · I-76 → DEV-004.
- **Batch 5 · Spend and paid answers.**
  - [F-016](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-016)
    · I-05 → DEV-026 · I-74 → DEV-005.
  - [F-017](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-017)
    · I-09 → DEV-003.
  - [F-019](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-019)
    · I-07 → DEV-008.
- **Batch 6 · Malformed retained answers.**
  - [F-022](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-022)
    · I-18 → DEV-034.
  - [F-029](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-029)
    · I-33 → DEV-035.
  - [F-030](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-030)
    · I-28 → DEV-036.
- **Batch 7 · Tables, lists, payments and picture links.**
  - [F-023](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-023)
    · I-17, I-60 → DEV-011 · I-56 → DEV-037.
  - [F-021](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-021)
    · I-19 → DEV-014.
  - [F-034](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-034)
    · I-82, I-20 → DEV-044.
  - [F-035](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-035)
    · I-62 → DEV-042.
  - [F-036](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-036)
    · I-84 → DEV-041.
- **Batch 8 · Quoted positions and styles.**
  - [F-024](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-024)
    · I-22 → DEV-015.
  - [F-025](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-025)
    · I-23, I-79, I-73 → DEV-051.
  - [F-026](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-026)
    · I-26, I-52 → DEV-052.
- **Batch 9 · False coverage.**
  - [F-027](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-027)
    · I-31, I-43 → DEV-017.
  - [F-028](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-028)
    · I-32, I-36 → DEV-016.
- **Batch 10 · Record identity and schema choices.**
  - [F-031](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-031)
    · I-30, I-75 → DEV-056 · I-39 → DEV-057.
  - [F-032](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-032)
    · I-66 → DEV-053.
- **Batch 11 · Translation and retained warnings.**
  - [F-020](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-020)
    · I-70, I-71 → DEV-047.
  - [F-037](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-037)
    · I-42 → DEV-045.
- **Batch 12 · Estimates, ledger integrity and reuse.**
  - [F-039](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-039)
    · I-10 → DEV-006.
  - [F-042](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-042)
    · I-69 → DEV-030.
  - User rework · I-59 → DEV-027 · I-08 → DEV-029 · I-44, I-72 → DEV-031.
- **Batch 13 · Cleanup, reports and schema freshness.**
  - [F-040](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-040)
    · I-63 → DEV-023.
  - [F-043](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-043)
    · I-13 → DEV-024.
  - User rework · I-55 → DEV-022 · I-14, I-45 → DEV-025.
- **Batch 14 · Fields, repetitions and explicit joins.**
  - [F-041](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-041)
    · I-15 → DEV-013.
  - User rework · I-41 → DEV-040 · I-57 → DEV-048 · I-83 → DEV-039 · I-86 →
    DEV-038.
- **Batch 15 · Pictures, captions and physical groups.**
  - [F-033](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-033)
    · I-21 → DEV-012.
  - User rework · I-16, I-81 → DEV-009 · I-61 → DEV-043.
  - The single caption assignment in batch 7 covers both directions and later
    fragments.
- **Batch 16 · Wording and numeric safety.**
  - [F-038](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-038)
    · I-25, I-38 → DEV-046.
  - User rework · I-47, I-68 → DEV-049 · I-48 → DEV-050.
- **Batch 17 · Schema, identity and order.**
  - User rework · I-27 → DEV-057 · I-29 → DEV-059 · I-58, I-85 → DEV-058 · I-53
    → DEV-054 · I-78 → DEV-055.
- **Batch 18 · Coverage and conflict diagnostics.**
  - User rework · I-34 → DEV-061 · I-35 → DEV-016 · I-67 → DEV-060 · I-80 →
    DEV-062.

[The interruption controls](#batch-2--resolved-interruption-controls) stay
resolved. Keep I-11 and I-51 as duplicates only. Preserve I-24’s answer-form and
final enum boundary, I-46’s grouped widget hint, I-49’s flattened header
comparison and I-50’s substring repeat rule. I-54 uses unsupported conflicting
configuration. I-06 still lacks a supported final Gemini response with the
claimed missing breakdown. A test double cannot establish that incidence.
Exclude L-01 through L-19 and unrelated Postponed work. A proven violation in an
included case still requires correction.

### Names requiring approval

**The user approved these names for the listed uses.** This includes
spellings in the design, new uses of existing field names and the listed public
shape changes. Approval of the historical list did not cover these additions. No
new folder, CLI option or short form, setting, environment key, model, price
table, dependency, provider mode, recovery permission, model stage, hint,
mandatory user schema property or output version is proposed. Private helpers
remain local choices. Bring any further file, folder, contract field, setting,
option, hint or issue name back before introducing it.

#### Files, input proof and publication

- DEV-005, DEV-049, DEV-015. Add `src/pydelity/costs/accounting.py`,
  `src/pydelity/projecting/decoding.py` and
  `src/pydelity/projecting/positions.py` for serialized root decisions, lossless
  decoding and shared position mapping. The only new output file is
  `cost_state.json` beside `cost.jsonl` at the configured root.
- DEV-007, DEV-002, DEV-020, DEV-049. Include `visibility_sha256`,
  `snapshot_sha256`, `decoder_sha256` and `checks_sha256` as applicable
  fingerprint inputs covering the actual filtering, acquisition, decoding and
  validation rules and evidence. Use the existing `fingerprint`,
  `prompt_sha256`, `proposal_sha256` and `verification_fingerprint` for storage
  where available. Add `snapshot_sha256` to `Upload` in `uploads.json` and
  `ReportManifest` in `report/manifest.json` and `sha256` to `PageImage`. A
  snapshot proof binds the acquisition rule and actual verified content. The
  existing `pdf_sha256` alone cannot supply it. Keep the immutable bytes in
  memory only, separate from serialized `PdfInfo` identity.
- DEV-022, DEV-003, DEV-029. Within `current.json`, propose `owned_files` and
  `pending_writes` keyed by confined relative path with `file`, `sha256` and
  `file_id` for the destination, content and file identity as applicable. Use
  exact temporary identities for interrupted writes. Use `candidates` for
  suspended entries and `replacements` with `previous` and `intended` for the
  two sides under the same PDF and permission binding. Reuse the existing
  per-output hashes, dependency and review fields on each side. Reserve
  `outputs` for published results. Bind paired files as one unit. This adds no
  backup tree or alternate reader.

#### Money, estimates and stopped work

- DEV-005, DEV-026, DEV-027. Require `attempt_id` on `LedgerEntry` and the
  corresponding `cost_state.json` records. Use `open_attempts`, ordered
  `receipts` and `history_gaps`. An intent uses `attempt_id`, `run_id`, `step`.
  A receipt adds `row_sha256` and `cost_usd` with an explicitly present null for
  an unpriced response. A gap carries `reason` and `proof` with surviving
  identities and, where known, `requests`, `cost_usd`, `unpriced_requests`,
  `output_folder_usd` and `output_folder_unpriced_requests`. Preserve receipt
  evidence and prior lower bounds. No duplicate usage, prompts, document content
  or credentials.
- DEV-028. Add `accounting` of type `Accounting` to `RunResult`, `RunCost` in
  `run.json` and `CostEstimate`. Propose `AccountingSummary` for the counts and
  recorded contrary amounts. Use `unresolved_attempts`, `missing_responses`,
  `history_incomplete`, `missing_cost_usd` and `missing_unpriced_requests` at
  root, with `by_run` and `by_step` breakdowns where attributable, including
  step attribution within a known run. Missing amounts are informational. A gap
  may lack a provable count. Add warning code `incomplete_accounting`. Keep
  `unpriced_model` for missing prices only. `StepRecord.requests` and the
  literal ledger count settled rows. `MaxCostWarning.projected_usd` already
  permits null. `CostEstimate.over_max_cost` must also consider uncertainty.
- DEV-006, DEV-032, DEV-033. Add integer `StepEstimate.planned_requests` and
  list of explanatory strings `StepEstimate.conditions`. Change
  `StepEstimate.requests_max` to integer or null and narrow `reused` to definite
  reuse. Keep `verifier` visible on conditional work. Expose the existing
  `SpendDeclinedError` (a `PydelityError`) as `pydelity.SpendDeclinedError` for
  work outside consent. Keep `BudgetExceededError`, `allow_over_max_cost`,
  `--yes` and stopped CLI exit 3. No second ordinary question or new override.

#### Document, reviews and domain output

- DEV-009, DEV-012. Require real integers in `AnswerFigureCell.row` and `cell`
  and validate stored `FigureCell` consistently. Preserve page-link failure
  versus root in `Item.container_status` and `Container.container_status`. In
  `document.json` add required nullable `ContainerPiece.parent` and
  `ContainerPiece.fill`, plus `ContainerPiece.status` and `UnitPiece.status`.
  Use `root`, `linked` and `broken` for the local relationship. Keep `container`
  as the page box’s own ID on a box piece and the page item’s local link on a
  unit piece. `Unit.container` and `DocumentContainer.container` become
  unanimous summaries. `DocumentContainer.fill` remains descriptive.
- DEV-012, DEV-061. Propose assembly issue `container_ancestry` for failed or
  disagreeing walks. Use `paths` with `page_index`, `container`, `boxes`,
  `status`, `parent` and `fill` in evidence, and `destinations` with
  `page_index`, `path`, `status` and `reason` in coverage and review details for
  competing or unproved routes. Keep existing placement reasons and
  `section_uncited` for actionable coverage. An ancestry issue alone cannot send
  another request.
- DEV-014. Add `DocumentFile.unresolved_figures` with `UnresolvedFigure` entries
  using `source` (the existing `Source`) and `figure` (picture ID). Reuse the
  approved `figures`, `cells`, `broken`, `conflict` and `figure_link` names. No
  new place is citable by virtue of this metadata.
- DEV-045, DEV-047. Add `Text.source_languages` as an ordered list of tags or
  nulls for nonempty contributors. Retain the existing `language` description.
  Keep variant provenance through the existing `assembly`, `translation`,
  `answers`, `verification`, `issues`, `inputs` and fingerprint fields even when
  the wording is held. No extra variant file.
- DEV-050. Add `RejectedCorrection` as a distinct saved projection review
  outcome under `WindowAnswerFile.verification` and its corresponding answer
  summary. Use `rejected_correction` with `reason` and safe `location`,
  alongside `attempts`, `problems`, `passed` false, `correction_applied` false
  and `correction_failures` carrying strict `shape`. The variant has no
  `corrected` payload. A genuine no-correction verdict keeps its existing
  meaning. No new provider verdict field.
- DEV-059. Widen `DomainObject.key_path` to allow a two-element array
  `[base, ordinal]` as one item segment alongside literal strings and objects.
  Keep `objects[].id`, `$place`, `$index` and `$n` with the collision rule
  below. Apply the same IDs to `MergeConflict.object`. Existing
  `ConflictValue.citations`, `support`, `sections` and pointer fields get
  corrected evidence. No reserved user name.

Earlier approvals still cover existing paths and meanings, including
`utils/visibility.py`, `extracting/replay.py`, `extracting/overlays.py`,
`extracting/readings.py`, `assembling/evidence.py`, `projecting/support.py`,
`pipeline/current.py`, `cache_assumptions`, `unpriced_requests`,
`output_folder_unpriced_requests`, `bbox_valid`, nullable invalid `crop`, `kind`
and `position`. See [Approved names](#approved-names) for the switches, binding,
reading, context, link and support vocabulary.

### Decisions and output impact

#### 1. Durable evidence of spend

The root pair covers both modes, all PDFs, standalone and full runs under the
existing one-writer constraint. Serialize admission and settlement across tasks.
Sync data, atomically replace the checkpoint in its directory and make the
replacement durable using supported platform operations. Never hold the writer
across a provider call. A crash after recording intent can conservatively leave
uncertainty even before send. Compare receipts by ID, exact UTF-8 row digest
excluding its terminator and relative order, allowing later appends. Verify the
pair on startup, after failure, in estimates and load and before sending.
Read-only inspection performs no repair.

A total alone misses a failed first append. Intent rows in the ledger would
change response counts and lose proof on truncation. Independent receipts cost
linear storage and synchronized I/O at both ends. Clear individual uncertainty
only on proof of that response, definitive no-response or restoration of the
affected history. Later totals and permission to overspend prove nothing.
Preserve known zero, unknown price, unresolved intent and missing history
separately. Lost independent evidence, coordinated edits and unreported provider
activity cannot be reconstructed.

#### 2. Conditional work and consent

A fixed job set has an actual ceiling including check retries. A provisional set
shows what is planned now, all affected models and the reasons counts and spend
can grow. Never say “up to” for that count. Distinguish provisional reuse from
definite zero. Include corrections, disagreements, new batches, chain and window
splits, ranges and transport or context fallback. Counting every hypothetical
branch would inflate estimates. One explicit disclosure covers these branches
for this invocation only. A changed plan must pass the grant check and a fresh
budget check before spending. Require a fresh invocation for any expansion
outside it.

The initial over-limit CLI question may cover the displayed plan too. Later
limit consent applies only to the limit. `--yes` accepts the same plan and
existing override. Python execution selects the same work without prompting and
requires explicit `allow_over_max_cost=True` to exceed a limit. Neither grant
supplies PDF recovery permission. Token estimates and holds cannot guarantee an
invoice ceiling. More context, altered windows and retries can change cache hits
and costs.

#### 3. Exact projection input and rejected corrections

Typed objects cannot prove the original names or tokens. Keep the provider modes
and public JSON values. Decode decimal tokens exactly before conversion.
Preserve integer tokens within reader and writer limits. Bound exponent
magnitude before expansion. For decimal and exponent forms require finite float
range, convert integral values directly to integers and normalize signed zero.
`9007199254740993.0` remains 9007199254740993. Fractions must retain the same
decimal meaning in both canonical hashing and file serialization and reload.
`0.1` can pass. Reject `19.999999999999999` rounding to 20, nonzero underflow,
overflow, NaN and infinity.

Require the adapter’s complete text even on native or streamed responses. A
lossy adapter cannot supply this proof. Charge reported responses. Keep
validation, retry comparison, records, verdicts, published values and inspection
consistent. No string substitute, silent null, replayed unsafe body or
arbitrary-precision public type. Refuse unverifiable old answers even if their
typed values appear plausible.

#### 4. Matching, order and stable public identity

For each array location settle the rule on all original contributors. In window
and answer order join the first equal-key or overlapping-place group without a
contributor from that answer. Otherwise start a group. Preserve earliest key
spelling, aligned support, null handling and earliest-window conflict choice. No
child fallback, placement metadata or `$supports` establishes identity. Use
local owned evidence for order. The stable neighbor rule supersedes the
reference’s fallback to any citation.

The root path is `[]`. Use comparison-form keys, else the earliest identifying
place, then the earliest own place as `{"$place":…}`, then the zero-based final
index as `{"$index":…}`. Wrap either place fallback in the same one-member
object. Compare all sibling bases, including user and synthetic ones. Number every repeated occurrence from one in final order with `$n` only
where safe. When it would overwrite or collide, the entire repeated base uses
the pair. User `$n` values 1, 1, 2 give `[{"$n":1},1]`, `[{"$n":1},2]` and
`{"$n":2}` as segments. This avoids escaping or reserving user keys. Serialize
the path as compact sorted-key Unicode JSON. Recompute affected pointers and
descendant references together. Consumers that assume object-only item segments
must change.

#### 5. Local ancestry through reload

Index each page and page-box ID to one piece and merged ID. Walk on that page
from each unit piece, stopping at the offending missing, ambiguous, self or
cyclic edge. Retain the proven segment. Translate to merged IDs only after
tracing. Keep the first ID, label, ordered pieces and pages. A continued C
inside A then B follows B on the second page. Genuine continuation of A and B
can yield a common merged parent. Retain disagreements including root changes
even at a common schema path. Saving these facts in the document avoids
requiring a complete page tree at every consumer.

Preserve a section heading’s section entry, then an explicit unit part where
applicable. Otherwise use each piece’s nearest mapped box, then section or
preamble only on a known walk. Furniture can use only its own part or a box. A
broken walk can use a proven segment. Place once on agreement, `left_out` only
for one valid throughout section or preamble exclusion, `unknown_path` for
unanimous nonexistent destinations and `not_placed` otherwise. Explicit routing
can settle placement while ancestry remains disputed.

For a whole unit use every piece, for a cell or entry use actual sources and for
a row take their union. Prefer the innermost common cell with its first-source
fill rule. Otherwise require one consistently nested innermost common merged box
and agreement of relevant local fills. No color on ambiguity, missing support,
an unfilled holder or styles off. Never climb for a color.

#### Existing calls and saved results

- Replace affected forms in the same step as their writers and readers. Update
  every affected first-party caller, example and configuration. Tester owns
  tests and Documenter owns user documentation. No aliases, legacy defaults,
  version branches, migrations or fallback readers. Leave `PROBE_VERSION`, every
  `PROMPT_VERSION`, output version constants and all their comments untouched.
- Some older calls and readers will fail. Older rows without attempt IDs cannot
  be made trustworthy by rewriting prices or inferring IDs. Leave such roots
  intact for inspection with their producing release and start a fresh output
  root for new accounting. A new root has its own spend history. It does not
  import earlier costs. An absent checkpoint against otherwise valid rows is a
  history gap. Overwrite never repairs incompatible accounting, clears
  uncertainty or resets spend.
- Old facts, neutral snapshots, uploads, page answers, reviews, projection
  windows, documents, indexes, assets and dependent reports may be withheld or
  rejected on first access. Never expose evidence lacking filtering,
  verified-source, decoder, relationship or rule proof. Derive safe facts
  locally where possible. Rebuild from verified answers when inputs still match.
  Otherwise mark only affected work pending, including dependent reviews and
  windows. Fresh requests can cost money and require the applicable decision.
  Unchanged versions or a matching digest alone do not authorize reads.
- A missing or untrusted binding cannot prove edits, ownership or permission.
  Keep ambiguous files intact. Use a separately selected safe schema or
  deliberate overwrite reaching schema only under the design’s selection and
  ownership rules. That overwrite can destroy an edited proposal. Never replace
  supplied inputs or cross into the other mode. No such action is part of this
  proposal. All existing PDFs, reports and saved runs stay untouched.

### Checks and handoff

#### How to work through the plan

Stay in `DEVELOPING` with `STEPWISE`, locked `tony`, `AFTER_IMPLEMENTATION`,
`Current Increment` set to `NONE` and `FULL_DELIVERABLE`. The revision was
explicitly approved and recorded as `APPROVED`. Only its matching approval
blocker was cleared. Set the plan and first step to `IN_PROGRESS` on start. Follow the listed order, one
atomic step per continuation. Recheck the relevant code, effective design and
style each time. A material revision needs a new proposal. Route an upstream
defect to its owner.

Record actual command, repository working directory, assessed revision and
relevant dirty changes, observations and limits before marking a step `DONE`.
Stop with the next step’s continuation request in `BlockedOn` unless a gate
requires handoff. From DEV-020 onward the user requests **How to run the step**
only when explicitly asked. In that case include root commands, files, observable
results, sends, approximate charge and a free route. From DEV-021 onward also
omit **Files modified** unless explicitly requested. From DEV-011 onward
explain the problem and how it was fixed in each step report. Keep
recording affected paths in this plan. Always finish the step report
with **The next step’s plan** including changes, paths, checks and approvals.
Keep the locked style and record self-check commands here. No automatic commits.

Apply universal, Python, HTML where relevant and locked `tony` rules. Keep typed
signatures, NumPy docstrings, alphabetical keyword arguments and private before
public groups with the stated API and dependency exceptions. Use American
English, complexity at most 10, accessible escaped HTML and no workflow wording
or pipeline numbering in shipped material. Keep existing async cancellation,
provider boundaries and platform support. Reuse established libraries and
helpers. No unrelated refactoring, generated-file hand edits, dependency changes
or new user setup.

Keep the PDF as the sole required input. Models decide meaning, roles, order,
links, grouping and schema. Code supplies evidence, checks consistency and
preserves provenance. Remain independent of document type, language, writing
direction and provider. Keep the existing English default for proposed names
and descriptions and require printed evidence for enums and value keys. Do
not add snapping, document splitting, a service, telemetry or an unrelated
integration.

#### Controls on each affected step

1. Use only isolated disposable outputs, dummy credentials, loopback-only
   stand-ins from `tests/fixtures/mock_providers.py`, synthetic inputs and
   approved public PDF fixtures under 500 KB per
   `tests/fixtures/pdfs/SOURCES.md`. Never send a live request or recover
   obscured material. Use synthetic controls for paint and stubs or metadata for
   supplemental evidence. Compare marker presence, counts and hashes locally.
   Keep document data, raw prompts, hidden strings and rendered evidence out of
   logs, fixtures, source control and handoff records. Keep `data/`,
   `pydelity-output/` and both supplementary reports unchanged.
2. Run batch 2 before and after **each** change to how the pipeline decides
   which results are current. Repeat Z, AA and AF with public cancellation, forced
   preparation failure, same settings, changed language, styles, neighbors,
   instructions, schema, break settings and partial page selection. Inspect
   before continuing. No stale result, no index change on estimate and no paid
   request to restore compatible work. A changed survey, profile or rotation is
   a separate case. Retain resolved
   [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001)
   through
   [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011),
   I-12 and all [earlier controls](#controls-and-gates-on-return), including A
   through N, P, R through X and X2 where applicable, with recovery simulated
   only.
3. At each boundary compare failing and passing inputs, before and after,
   initial answer and correction, actual retained result, issue and safe request
   evidence. Apply `RetryRule` for new and strict failures within
   `check_retries`. Repeated non-strict decisions can stand. Validate even on
   exhaustion and reload. Preserve a usable original unless a complete
   correction passes. Distinguish malformed output, refusal, limit, transport
   error and provider failure. Hints including `images_dropped`, measurement
   disagreement, visibility uncertainty and coverage never force a retry. No
   post-merge request, new repair stage or semantic heuristics.
4. Recompute only affected inputs, including ordered neighbors, turns, render
   parameters, filtered hints, presence and identity of extra images, model
   settings, instructions, actual pack, PDF or text path, local markers,
   permitted places, windows, answer form, kept corrections and rules. Hash
   stable prompt content. Bind each verifier to what it saw, independent of its
   correction. Do not invalidate a reading for prices, cap or concurrency alone.
   Changed pages invalidate adjacent breaks and affected chains. Recheck mapping
   and publication when a kept answer changes under the same request key. Keep
   independent matching answers. Verify local revalidation and re-merge cost
   zero requests.
5. Compare estimate, standalone and full execution, returned state, sync `load`,
   review, report and unchanged resume. Test both sides of replacements, damaged
   data, interruptions and reversion. Cover running, paused, stopped,
   interrupted, failed and completed outcomes. Keep matching unselected pages
   and whole-document survey. Turning verification on repeats unreviewed survey
   and extraction. Preserve the first break judgment for independent review.
   Review matching later answers without rerunning their producers. Disabling
   review permits otherwise current reviewed work. No review survives changed
   inputs.
6. Repeat estimate versus actual after each change to evidence, planner or
   review. Capture counts, input/output tokens, image counts and dimensions,
   cache reads and writes, grant, holds, actual response usage, retries, saved
   cost and invalidation extent. No fixed savings target. Distinguish input
   omission, systematic loss, intentional choices, untested assumptions and
   variable model decisions.

#### Integrated checks and independent scenarios

Use each assigned case’s reproducer and positive control from the batch notes as
a recommendation for independent verification. The steps’ checks are Developer
feedback. The following comparisons also protect the original nine outcomes.

- **Permission and disclosure.** Check default off and opposing CLI switches,
  YAML, JSON, mapping, Config, Python sync and async, direct veto, digest
  matching, invalid grants and output isolation. A direct true is call-specific.
  No environment, cached decision, spend approval, verification or overwrite
  grants permission. Exercise ordinary root and simulated
  `recovered/<pdf-sha256>/` selection, sync-only digest-gated load, validated
  neutral reuse and forbidden imports. Test mixed paths and aliases. Log before
  reuse and show the exact off notice in HTML and normal logs, “Recovery of
  intentionally concealed content is off. Some steps still send the original PDF
  to their providers.” State the limits on redaction identification and
  sanitization, and downstream provider, cache, file and report exposure when
  enabled. Prior transmission cannot be recalled.
- **Page input.** Original-PDF agents and reviewers rely on the displayed page
  and permitted evidence. Keep neighbors, visible annotations, crops, report,
  break and chain images ordinary. Preserve the bounded replay design,
  placement, rotation, crop, mask and clip rules, with at most one aligned extra
  view for the target and no saved supplementary pixels. A whole embedded image
  or removing annotations could expose other content or miss page paint. Test
  presence, absence and failure using stand-ins only. For `handwritten` index 0
  retain the authorized-view acceptance target for later separately permitted
  assessment. Verify the marked-copy path on indexes 2 and 7 by safe comparison,
  plus rotated, overlapping, collapsed and invalid proposals, legible labels,
  leaders, sheets, grid scaling, ambiguous refs and zero drawing when
  unverified.
- **Joined evidence.** Trace the index 1 crossing, 5/6/6 cell control, row 12,
  exact slices and both states. Preserve the physical grid and explicit order.
  Prompt text alone cannot prove the ranges. Check `imnci` index 59 with 2, 3,
  3, 2 and 2 independent pictures, 90 nested boxes among 182, `u-p0056-001` and
  its omission reason, `u-p0056-002`, `c-p0055-c03`, `c-p0055-c01` and
  `u-p0055-017`. Compare the two `get_photo` signatures on index 6, all types,
  options and false states. Use existing non-disclosing evidence and synthetic
  equivalents. No sample-dependent logic.
- **Evidence and attribution.** Compare proposal, mapping, PDF and text
  fallback, projection and their reviewers. Preserve preceding headings, both
  title conventions, nodes versus omissions, preamble and parts, same-role
  joins, continuation notes and whole-text variants. Only nodes require section
  mappings. No metadata as printed enums, keys, citations or instructions.
  Preserve fixed schemas even when they cannot represent a link or field. Keep
  original document order, heading-first cuts, soft oversize groups and repeated
  context costs. Only full owned lines and established citable heading or
  furniture parts enter the same allowlist on validation and resolution.
  Grouping avoids losing unseen or duplicating owned figures. No silent
  truncation or new splitting policy.
- **Gaps.** Check 17 states across `u-p0001-004/r5`, `u-p0001-004/r7` and
  `u-p0004-004/r2`, 60 description-only pictures and one-at-a-time removal.
  Preserve actual source pages and independent text, mark, checked, figure and
  link obligations. Validate collision-free `$cites` and `$supports`, local JSON
  Pointers to held non-null scalars up to the next record, occurrence and state
  qualifiers. Require the real visible edge for a link via a specific
  attribution or the picture or nearest containing cell record directly citing
  that cell. Never let a table, row or broad citation discharge descendants.
  Keep `partly_cited`, `uncited`, `section_uncited` and separate
  `window_uncited` results consistent across pair, review and HTML. A citation
  does not establish correctness.
- **Requests and costs.** Compare Anthropic and Gemini prompted output, OpenAI
  Responses including `openai:gpt-6.3-astra` native and supported prompted
  fallback, both projection forms with `strict=False`, streaming, overrides,
  effort, detail, effective SDK instructions, timeouts, ranges, upload reuse,
  inline and context fallbacks. Exercise all seven steps and their reviewers
  with verification off, on and switched. Size actual neighbors, a possible
  authorized image only when eligible, one expected marked sheet only for
  pending review, actual sheets, answer, legend, histories, tools, forms and
  maximum output in holds. Price early proxies, rough schema and actual
  serialized evidence when available. Keep shared evidence before marked views.
  Estimate cold eligible writes and projection reads only after the initial
  concurrent group per shared prefix. Disclose retention assumptions. Cache hits
  are uncertain. Use the highest applicable input rate for holds.
- **Rates.** Use upstream requested model `price_usage` for plans and holds and
  returned model `response.cost()` for normalized usage. Explicit
  requested-setting overrides including zero take precedence. Only unset
  override cache rates take the input rate. Preserve price source or null, warn
  once per unknown model and round Decimal once per row to six USD decimals.
  Recommend an independent per-request, step and total comparison of all 14
  `handwritten_indic_astra` records, subtracting reads and writes once from
  total input. At 272,000 use the short tier, above it apply the long tier to
  the whole request. Under the design’s 30-minute write assumption, the
  historical reference sum is USD 2.189201. Do not reprice saved runs or infer
  an invoice. No local rates or network updates.
- **Engineering.** Check Python 3.13 and 3.14, Windows installation and use,
  CLI, sync and async, offline lock, Ruff lint and format, ty, interrogate,
  unpaid tests, separate doctests, package checks, wheel and source
  distribution, clean install and smoke coverage. Use existing repository checks
  in isolated copies where recipes regenerate docs, badges or distributions.
  Exclude or stub every real replay path, including the dedicated replay tests
  and recovery cases identified in
  [earlier evidence](#earlier-recovery-history). A paid-marker filter alone is
  insufficient. Record exclusions and actual limitations. Route unsatisfied
  required checks. No unsupported claim of a full pass.
- **Independent ownership.** Preserve existing
  [Tester decisions and scenario allocations](../verification/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#scenario-budget),
  including 11 for `pipeline/current.py`, 9 for `pipeline/runner.py` and 6 for
  `extracting/replay.py`. This plan adds no test quota. Developer neither writes
  formal tests nor edits verification, review, scope, design, context or
  documentation. Historical evidence alone cannot validate these new contracts.
  Live acceptance, if later explicitly approved for specified documents and
  spend, uses Claude Opus 5.5 only and records actual costs. Recovery needs
  separate explicit permission for that PDF. No prior approval carries over to a
  new run.

#### Completion and return

Only after every approved step is done, reconcile changed inputs, effective
implementation, limitations, styles, provenance, approvals, blockers and
obligations. Record satisfactory actual self-check evidence, resolve or route
blockers and run `node .standards/bin/check.mjs` at the full completion gate
with `COMPLETE` and increment `NONE`. Do not use a checkpoint. Select the rerun
boundary only then. Nothing in this proposal changes `RerunThrough`.

The changed contracts affect the existing full assessment. Expect a rerun
through `TESTING` in the separate independent Tester chat, `REVERIFY` for `FULL`
with target `NONE`, with no concurrent Developer work. Require the full
verification boundary before resuming `REVIEWING_IMPLEMENTATION` in a fresh
independent Reviewer chat. Reconcile the actual files and all 35 dispositions,
including the retained controls. Reviewer alone decides formal resolution under
the major-only bar. Keep lesser observations as limitations. Preserve
Documenter’s AC-035 work, including changed calls, order, cost, resume and
overwrite guidance, then final-deliverable review, synchronization and explicit
user signoff.

### Earlier step evidence

The following descriptions and checks preserve the original 18 steps. Use
these earlier statuses, dependencies and experiments only as historical
evidence. They carry no new permissions. Follow the revised
[Build Steps](#build-steps) above.

#### Earlier DEV-001 — Enable Astra through the upstream packages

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

#### Earlier DEV-002 — Bind every run and saved result to one PDF and permission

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

#### Earlier DEV-003 — Resume only current pages and decisions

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

#### Earlier DEV-004 — Protect schema edits and publish domain and coverage together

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

#### Earlier DEV-005 — Reconcile each response with recorded spend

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

#### Earlier DEV-006 — Estimate pending requests and reserve their cost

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

#### Earlier DEV-007 — Restrict stored hints to visible evidence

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

#### Earlier DEV-008 — Supply one aligned view when recovery is authorized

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

#### Earlier DEV-009 — Keep invalid geometry and ambiguous references visible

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

#### Earlier DEV-010 — Show the page verifier where each proposal lands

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

#### Earlier DEV-011 — Carry crossing handwriting through table joins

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

#### Earlier DEV-012 — Show outline decisions and physical groups together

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

#### Earlier DEV-013 — Retain field types without relying on widgets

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

#### Earlier DEV-014 — Keep linked pictures with their cells in projection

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

#### Earlier DEV-015 — Quote a complete crossing answer in reading order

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

#### Earlier DEV-016 — Trace final values to specific source components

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

#### Earlier DEV-017 — Report unsupported content consistently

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

#### Earlier DEV-018 — Reconcile the full run with its estimate and saved work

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

### Record of the interruption

The following assignment was saved when design decisions were outstanding. Its
questions are settled and its next action is reflected in this proposal. The
historical entries below do not override the current plan.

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
