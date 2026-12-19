# Independent validation of the PDF issue catalogue

User Style — `tony` · Project references — NONE · Assessed at
`0550db990dbffef5b1bc635dd396462bb3a257ca`

**Use the catalogue as a source of regression cases. Reprioritize it before
assigning fixes.** I confirmed 54 claims as written and retained 41 with a
narrower scope or different severity. Of those 95, **79 warrant implementation
or contract corrections** and **16 are smaller limitations or documentation
changes**. The remaining 11 have no separate fix established. Several claims can
share one fix. These counts cannot measure production incidence.

**The sole formal blocker, [F-011](#f-011), still reproduces.** Cancelling a
Spanish run during page preparation left the previous French result visible
under the new settings. Developer retains that recovery. The most urgent
additional risk is [I-01](#i-01). Two covered checkboxes looked identical when
rendered, yet ordinary measurement exposed which one was checked. This review
adds no formal blockers or handoffs.

## Verdicts and severity

| Classification                           |    P0 |     P1 |     P2 |      L | No separate severity |   Total |
| ---------------------------------------- | ----: | -----: | -----: | -----: | -------------------: | ------: |
| Confirmed                                |     1 |     36 |      5 |     12 |                    0 |      54 |
| Confirmed with revised severity or scope |     0 |      6 |     31 |      4 |                    0 |      41 |
| Duplicate                                |     0 |      0 |      0 |      0 |                    2 |       2 |
| Already resolved                         |     0 |      0 |      0 |      0 |                    0 |       0 |
| Intentional behavior                     |     0 |      0 |      0 |      0 |                    6 |       6 |
| Invalid or unsupported                   |     0 |      0 |      0 |      0 |                    2 |       2 |
| Inconclusive                             |     0 |      0 |      0 |      0 |                    1 |       1 |
| **Total**                                | **1** | **42** | **36** | **16** |               **11** | **106** |

Of the 86 numbered I entries, 79 originally carried a critical or high rating.
**42 of those 86 merit P0 or P1 here.** Only one of the original eight critical
ratings survived at P0. Several others require a file replacement during
processing, storage damage, or a source placed at a generated output
destination. Their consequences can be serious even though the conditions are
narrower than the original ranking suggests.

| Catalogue rating |  P0 |  P1 |  P2 |   L | No separate severity | Total |
| ---------------- | --: | --: | --: | --: | -------------------: | ----: |
| Critical         |   1 |   5 |   2 |   0 |                    0 |     8 |
| High             |   0 |  36 |  29 |   0 |                    6 |    71 |
| Medium           |   0 |   0 |   5 |   0 |                    2 |     7 |
| F-011 alone      |   0 |   1 |   0 |   0 |                    0 |     1 |
| Smaller items    |   0 |   0 |   0 |  16 |                    3 |    19 |

- **Combine** [I-11](#i-11) with [I-10](#i-10) and [I-51](#i-51) with
  [I-17](#i-17). Keep both regression cases.
- **Retain the documented behavior** for [I-24](#i-24), [I-46](#i-46),
  [I-49](#i-49), [I-50](#i-50), [L-11](#l-11), [L-14](#l-14) unless the design
  is deliberately changed. The examples reveal genuine tradeoffs in those rules.
- **Reject as stated** [I-54](#i-54) and [L-02](#l-02). Contradictory config
  keys and a string in a boolean parameter are worth hardening. Neither
  demonstrates bypass with unambiguous, supported settings.
- **Keep [I-06](#i-06) open for evidence.** A total-only usage payload from a
  stand-in was priced at zero by the application. A supported final response
  with that missing breakdown remains unverified. No entry was already resolved
  at this revision.

## Prioritized corrections

Read top to bottom within each priority. Each retained ID occurs once in the
table. Related changes can be implemented and tested together. The order ranks
risk in this comparison and leaves formal recovery intact. The final three rows
list smaller work outside the major-only bar.

| Priority | Work                                           | Entries                                                                                                                                              | What should be true afterwards                                                                                                             |
| -------- | ---------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| P0       | **Withhold covered control states**            | [I-01](#i-01)                                                                                                                                        | Identical visible pages give indistinguishable state hints. Use the visible-control pair as the positive control.                          |
| P1       | **Resume with consistent settings**            | [F-011](#f-011), [I-12](#i-12)                                                                                                                       | Keep the existing recovery first. At cancellation, exception and pause expose only revalidated pages, breaks and dependents.               |
| P1       | **Bind every PDF read to one verified source** | [I-02](#i-02), [I-04](#i-04), [I-64](#i-64), [I-65](#i-65), [I-77](#i-77)                                                                            | Cover page count, facts, upload, ranges, worker images and report assets. Swap during each step and check reuse after restoration.         |
| P1       | **Limit disclosure and protect inputs**        | [I-03](#i-03), [I-76](#i-76), [I-37](#i-37), [I-40](#i-40)                                                                                           | Keep text out of diagnostics, prevent unproven schema reuse and reject destructive input collisions before writes.                         |
| P1       | **Preserve returned charges and paid work**    | [I-05](#i-05), [I-74](#i-74), [I-07](#i-07), [I-09](#i-09)                                                                                           | Keep uncertainty across failed appends, stop repeat purchases on deterministic render failure and make refusal reversible.                 |
| P1       | **Handle bad retained answers safely**         | [I-18](#i-18), [I-28](#i-28), [I-33](#i-33)                                                                                                          | Publish reviewable results or a clear failure for malformed counts, keys and mixed source lists. No repeat crash on resume.                |
| P1       | **Preserve tables, lists and links**           | [I-17](#i-17), [I-56](#i-56), [I-60](#i-60), [I-62](#i-62), [I-84](#i-84), [I-19](#i-19), [I-82](#i-82)                                              | Check grid, order, membership and omission constraints before replacing a usable answer. Preserve independent picture and caption targets. |
| P1       | **Use exact source positions for quotes**      | [I-22](#i-22), [I-23](#i-23), [I-79](#i-79), [I-73](#i-73), [I-26](#i-26), [I-52](#i-52)                                                             | Deduplicate overlapping positions, restrict marker exceptions, and carry consistent completeness and styling through normalization.        |
| P1       | **Prevent false coverage**                     | [I-31](#i-31), [I-32](#i-32), [I-36](#i-36), [I-43](#i-43)                                                                                           | Expose missing characters, ordinary words, signs, amounts and non-text evidence even when an attribution is present.                       |
| P1       | **Keep distinct records and valid choices**    | [I-30](#i-30), [I-39](#i-39), [I-75](#i-75), [I-66](#i-66)                                                                                           | Use consistent identities across nested arrays and all windows. Accept legitimate inherited verbatim forms.                                |
| P1       | **Keep wording and review together**           | [I-42](#i-42), [I-70](#i-70), [I-71](#i-71)                                                                                                          | Handle mixed languages and keep unresolved warnings with every surviving variant.                                                          |
| P2       | **Reconcile spending and reuse**               | [I-59](#i-59), [I-08](#i-08), [I-69](#i-69), [I-10](#i-10), [I-44](#i-44), [I-72](#i-72)                                                             | Detect known ledger shortfalls, retain valid candidates, disclose uncertain counts and reconcile a growing plan.                           |
| P2       | **Limit deletion and stale publication**       | [I-55](#i-55), [I-63](#i-63), [I-13](#i-13), [I-14](#i-14), [I-45](#i-45)                                                                            | Constrain cleanup to owned outputs. Align HTML and editable-schema validation with the returned result.                                    |
| P2       | **Check structured evidence**                  | [I-15](#i-15), [I-16](#i-16), [I-20](#i-20), [I-21](#i-21), [I-41](#i-41), [I-57](#i-57), [I-61](#i-61), [I-81](#i-81), [I-83](#i-83), [I-86](#i-86) | Guard type and index integrity, physical and cross-page relationships, structured repeats, option text and explicit joins.                 |
| P2       | **Handle weak or ambiguous responses**         | [I-25](#i-25), [I-38](#i-38), [I-47](#i-47), [I-48](#i-48), [I-68](#i-68)                                                                            | Protect nonempty variants, reject ambiguous or lossy inputs at decode where possible and keep rejected values safe to serialize.           |
| P2       | **Align schema, grouping and order**           | [I-27](#i-27), [I-29](#i-29), [I-53](#i-53), [I-58](#i-58), [I-78](#i-78), [I-85](#i-85)                                                             | Keep identity, required fields and order consistent through resolution, defaulting, sorting and emission.                                  |
| P2       | **Keep diagnostics attributable**              | [I-34](#i-34), [I-35](#i-35), [I-67](#i-67), [I-80](#i-80)                                                                                           | Separate missing from excluded, avoid double credit and link conflicts to their actual evidence.                                           |
| L        | **Local use and traceability**                 | [L-01](#l-01), [L-03](#l-03), [L-04](#l-04), [L-06](#l-06), [L-07](#l-07), [L-08](#l-08)                                                             | Remove the unnecessary key requirement, avoid duplicate pages and improve missing-file, reason, color and request checks.                  |
| L        | **Review usability**                           | [L-09](#l-09), [L-10](#l-10), [L-12](#l-12), [L-13](#l-13), [L-15](#l-15), [L-16](#l-16), [L-17](#l-17)                                              | Prioritize navigation and page numbers. Improve warning specificity, gap explanations, leader grouping and line visibility.                |
| L        | **Return values and cost documentation**       | [L-05](#l-05), [L-18](#l-18), [L-19](#l-19)                                                                                                          | Describe partial selections, extra marked sheets and pricing of shared input.                                                              |

[Evidence and severity definitions](#what-the-evidence-establishes) ·
[Checks and controls](#checks-and-controls) ·
[Saved runs](#saved-data-and-practical-relevance) · [First assessment](#f-011)

## What the evidence establishes

This compares [the original catalogue](issues_to_fix.md) with the current
implementation. It does not change the
[formal review](../.standards/docs/reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#f-011--an-interrupted-run-can-show-results-for-the-previous-settings)
or decide a workflow gate. Developer owns
[frame 1](../.standards/STATE.md#frame-1) in DEVELOPING for F-011. Resume
remains REVIEWING_IMPLEMENTATION, with no rerun boundary set. The ten closed
formal findings are controls outside the 106.

I used the
[scope](../.standards/docs/scope/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md),
[design](../.standards/docs/specs/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md),
[project context](../.standards/CONTEXT.md), the current
[development plan](../.standards/docs/development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md),
[verification report](../.standards/docs/verification/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md)
and review record, [decisions](../graveyard/decisions_and_backlog.md), guides
and executable behavior. The active implementation spans `66d4bf6..0550db9`.
Source, tests, guides, pyproject and lock matched HEAD. The staged catalogue
(SHA-256 `33af226c65e8723796a17e576cd186a2268191d0d9587b459411c00f528a9e0d`),
state and implementation report predated this work. SHA-256 prefixes for state,
scope, design, context, decisions, plan, verification and implementation review
were respectively `f218a8a3dc7b`, `3b46a2b06efc`, `f147feb7a3ce`,
`3ca8d32462a9`, `3ad365ffa851`, `e7908ae5a0c0`, `10c830d55508`, `5177c7bd287b`.
No upstream authoring conversation is visible here. Other sessions and author
models cannot be verified. For formal review, use a separate session and
preferably another comparably capable or stronger model if known.

- **How to read a verdict.** The heading gives the original claim. The bold line
  gives my verdict and impact. Source paths are relative to `src/pydelity/`,
  test paths to `tests/pydelity/` and guide names to
  `docs/src/content/docs/guides/`. Paths starting with `reference/` are under
  `docs/src/content/docs/`. AC numbers use the scope above. The first paragraph
  gives the trigger and evidence. The last gives the recommended action or the
  evidence still needed.
- **Evidence standard.** The reported local observations are my checks. Where a
  small probe isolates one boundary, I trace further effects through the
  referenced code and distinguish them from full runs. Catalogue-only end-to-end
  counts and provider claims remain the earlier author's observations unless
  independently measured here. A scripted answer can prove that code accepts an
  impossible reference, loses information or crashes. It cannot show that a
  plausible reading is wrong on every document or how frequently a provider
  chooses it.
- **Impact.** P0 is an established immediate severe loss or unauthorized
  disclosure. P1 breaks a core guarantee on a credible input. P2 is a bounded
  material defect. L denotes a smaller limitation or documentation correction,
  outside the major-only bar. “—” has no independent defect severity. I map the
  catalogue's critical, high and medium to P0, P1 and P2 for comparison. A
  revised verdict can narrow the claim even at the same severity. I counted a
  second example as a duplicate when it exercises the same missing check at the
  same decision point and the same correction covers both. Separate consumers or
  checks stay distinct even when one design change can address them.
- **Boundaries.** The model decides meaning, grouping and transcription. Code
  owns hard limits, internal consistency, faithful copying, attribution,
  accounting and safe publication. Measurements are hints. Failed checks can
  survive exhaustion with issues. Recovery permission, whole-PDF transport and
  file inspection are separate. No private recovery, live model requests, writes
  to saved folders, legacy readers, migration proposals or acceptance decisions.
  The public API reference linked at I-06 was checked without submitting any
  project data.

## Verification record

I exercised a local trigger for every F and I entry and L-01 through L-08. This
ranges from passing the smallest relevant values into a validator to running the
entire pipeline against a stand-in, interrupting it and reloading it. The
details below specify which effect I observed and where I followed the code
further. For L-09 through L-19 I used the saved runs and current implementation.
The strongest reason to retain a synthetic case is a contradiction between
artifacts the program already holds, such as a source cell moving to a different
row. A model producing a doubtful but permitted reading is weaker evidence.

### Checks and controls

From the project root on macOS with Python 3.13.9, PyMuPDF 2.1, pydantic-ai-slim
2.82.0 and genai-prices 0.4.0, the following test command passed with 704 tests
and 34 warnings in 118.35 seconds.

```sh
.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests
```

- **Isolation.** Additional Python checks ran in memory or in disposable
  folders. Provider-facing probes used [test fixtures](../tests/conftest.py),
  [offline provider doubles](../tests/fixtures/mock_providers.py), dummy
  credentials and a socket guard allowing only loopback. The extra probes
  targeted shared code and selected adapters. I did not repeat the entire
  catalogue across every provider, OS or Python version. Passing the suite
  covers its existing controls. The extra probes test cases outside it.
- **Run controls.** Reuse the two-page 1965 scan fixture with the matching
  canned answers. Run to completion with French translation and pauses disabled.
  In separate temporary copies cancel or fail at `runner.prepare_prompts` after
  a switch to Spanish, deny a settings change at a tiny budget, fail file
  replacement, or remove or truncate one ledger row. Compare `load()`,
  subsequent requests, hashes and output visibility with the unaltered control.
  For PDF identity, swap disposable files only during the operation under test.
  The local visibility check used two synthetic widget states, never a private
  concealed answer.
- **Assembly and review.** Use `tests/pydelity/conftest.py` page and verdict
  factories and the chain helpers in `assembling/test_chains.py`. Vary one
  source reference, count, join or destination while keeping page data fixed.
  For translation and plain text, use a scripted verifier with an uncorrected
  problem or a complete replacement. Inspect the kept document, issue list and
  next load. A defect in the shared answer check also affects corrections using
  that check. This does not establish acceptance by every upstream provider.
- **Projection.** For minimal cases, construct `Place` and `Window` records,
  pass the answer to `run_projection_checks`, then call `merge_answers` on the
  same windows and `unsupported` on each relevant leaf. Pair parent and child
  references, vary only one enum wrapper, order or normalization form, and
  compare the resolved value, IDs, origins and gaps. Calling merge on a failing
  original simulates exhausted retries. It does not establish that a failed
  correction was applied. For numeric cases pass literal JSON to
  `WindowAnswer.model_validate_json` first.
- **Report boundaries.** I used saved HTML, source geometry, current rendering
  functions and CSS for navigation and whitespace. I did not independently run
  the earlier Chromium interaction tests or reread private pages visually. I
  checked text-layer claims through the normal visible-line filter and
  coordinates. I made no inference about unreadable or covered content.

### Saved data and practical relevance

I matched each `run.json` PDF digest to bytes in `data/`. The three Indic
variants share `handwritten_indic.pdf`. Both acceptance runs use the
corresponding original PDF. Paths below are relative to `pydelity-output/`. The
folders contain repeated documents and different configurations, so counts do
not estimate population frequencies.

| Saved folder                | Page files | Windows | Current gap rows | Ledger rows |
| --------------------------- | ---------: | ------: | ---------------: | ----------: |
| `get_photo`                 |          9 |       5 |                0 |          32 |
| `handwritten`               |         10 |       3 |               83 |          29 |
| `handwritten_indic`         |          4 |       1 |                0 |          13 |
| `handwritten_indic_astra`   |          4 |       2 |               13 |          14 |
| `handwritten_indic_gemini`  |          4 |       1 |               20 |          14 |
| `imnci`                     |         94 |      16 |               15 |         236 |
| `machakos_county_2026_cfsp` |        146 |      21 |            1,451 |         402 |
| `acceptance/get_photo_p7`   |          9 |       5 |                0 |          57 |
| `acceptance/imnci_p60`      |         94 |      16 |                0 |         237 |
| **Total**                   |    **374** |  **70** |        **1,582** |   **1,034** |

For each saved document I rebuilt placement, furniture and windows from its
schema notes and output limit, matched the ordered window IDs to saved answer
targets, then used the kept answers for current merging and coverage. All nine
merged JSON values compared equal to disk. For older records only, I supplied
missing `bbox_valid=true` and `readings=[]` in memory where required to parse.
These assumptions cannot validate historic geometry or recover unavailable
readings. I neither migrated nor rewrote any result. Gaps here are current
source components, potentially several for one place. Zero gaps does not imply
an accurate interpretation.

- **Observed controls.** Across the replays, 10,951 object records had no
  repeated ID within any one result. None of 201 assembled tables had an
  out-of-bounds header count, and no nonpositive span appeared among 12,979
  cells. Twenty tables spanned pages. None of 125 field units carried a checked
  state outside a checkbox or radio. These checks limit what the examples
  establish about ordinary use.
- **Numeric evidence.** A narrow search found 119 non-parent places containing a
  leading ASCII minus before a digit at a word boundary or a percent or
  per-mille sign immediately after a digit. I found no instance there of support
  for the adjacent digit while omitting the sign. The pattern was
  `(?<!\S)-\d|\d[%‰]`. It does not test decimal movement or every locale. I-43
  is reproducible with changed answers.
- **Important blind spots.** Only five saved projection answers had verification
  records. All nine documents had styles off and no translated leaf texts. No
  blank plain version occurred among 16,949 present plain versions on non-parent
  places with a nonblank source. The saved data has little power to detect
  correction, translation and styling failures. None of the 14 Google ledger
  rows had zero tokens in both columns. The 14 historically unpriced rows were
  in the Astra run. I did not reprice them or infer invoice amounts.
- **Review and estimates.** For box layout I converted saved points to the
  upright grid and used `extracting/overlays.py` placement in item and container
  order, without requesting images from a model. For the two acceptance plans I
  compared fingerprints with saved answers, then omitted the answers in memory
  and captured the token arguments passed to pricing. For breaks I checked the
  cold-write branch separately using eight equal-sized synthetic request sizes.
  Saved ledger observations refer to actual recorded rows. Estimated token
  counts are forecasts.

## Recovery, privacy and PDF identity

### F-011

#### An interrupted run shows previous results under new settings

**Confirmed · P1** · AC-028

I completed the two-page scan in French, switched to Spanish, then tried both
cancellation and a forced error at `prepare_prompts`. Neither attempt made a
model request. Reload paired the interrupted or failed Spanish record with the
earlier French document and unchanged domain. Only the translator and simplifier
ran on resume. `pipeline/runner.py:4645–4681,3894–3902,3831–3837,2267–2310`
publishes settings before checking pages. `pipeline/current.py:384–388` suspends
them on a survey write. Reuse skips that write. The new-survey tests in
`pipeline/test_runner.py:252,388` do not enter this branch.

Keep the recovery assignment. Hide unchecked dependencies at run start.
Revalidate pages, break settings, language and schema separately before
restoring them, retaining reusable answers and edits. Include unchanged
cancellation as a control.

### I-01

#### Covered checkboxes reveal their state with recovery off

**Confirmed · P0** · AC-005

I placed an opaque text widget over a checkbox on two synthetic pages. The
rendered pixels matched byte for byte, yet `probe_pdf` returned `True` on one
and `False` on the other. Removing the cover produced different images with the
correct states. `surveying/probe.py:592–629` checks annotations and any text in
the box, then reads the widget state. `extracting/extraction.py:1413` and
`extracting/prompts.py:360,493` transmit it. Layered form controls are possible
in ordinary PDFs. A missing-appearance test (`surveying/test_probe.py:359`) does
not address this.

Treat uncertain visibility as unknown for both on and off. Require evidence
belonging to the specific control before exposing its state. This leak exists in
ordinary hints independently of whole-PDF transmission.

### I-02

#### A replacement PDF can be uploaded under the original identity

**Confirmed with revised severity or scope · P1** · AC-003, AC-005, AC-028

I replaced synthetic PDF A with B at attachment and restored A after the local
test upload. The upload received B with A's metadata and saved A's digest.
`pipeline/runner.py:2656–2662` binds the earlier identity.
`providers/uploads.py:494–535` rereads the path, sends those bytes on upload or
fallback and records the old hash. Replacing a file during CLI confirmation is
credible. A later extraction hash check cannot recall the transmission. This
requires a changing source and a fresh attachment, and does not itself enable
hidden-layer recovery.

Bind the bytes before confirmation and use that snapshot throughout, including
inline fallback. A late mismatch must prevent transmission and cache
publication. Group with I-04/64/65/77. The evidence does not establish
widespread disclosure.

### I-03

#### Verbose retries print recovered text

**Confirmed · P1** · AC-004/005 · design, Permission and saved results

I included a unique synthetic string in the source of a failing quote check.
`RetryRule.decide` sent it back and the debug log contained that string.
`projecting/validators.py:1098–1116` embeds rejected quote text in a failure.
`utils/check_retries.py:315–322` logs each message at debug before deciding
whether to retry. A verbose authorized run with an inaccurate quote can
therefore print sensitive portions even after success. Permission for recovery
does not extend to value-bearing diagnostics. An empty final issue list says
nothing about stderr.

Log check, attempt and location without data in diagnostics. Keep the useful
correction context in the authorized request. Check ordinary and verbose output
on both retry outcomes.

### I-04

#### Report images can come from another PDF

**Confirmed · P1** · AC-028/034

I replaced a 460 × 500 PDF with a 320 × 500 one for report rendering alone. The
manifest held the first digest with an image aspect ratio of 0.640.
`pipeline/runner.py:3324–3328` passes an earlier digest and the live path.
`report/images.py:117–148` opens that path when making missing images, writes
the supplied digest and later accepts the assets under it. A same-length
replacement during a long run can mislead a reviewer and persist after
restoration. A fully populated matching manifest skips fresh rendering.

Use verified bytes at image generation and publish only matching assets. Compare
rendered bytes after swap, restore and reuse. Upload-only changes cannot fix
this local path.

### I-54

#### Duplicate settings can enable recovery or remove the spending cap

**Invalid or unsupported · —** · AC-003/027

I parsed conflicting JSON and YAML settings with `resolve_config` only. Both
selected the final matching digest and null cap.
`config/loading.py:222–239,423–431` uses ordinary last-value parsing. A
conflicting duplicate can reverse the effective choice. Both examples require
authoring contradictory settings, including the actual matching digest for
recovery. `pipeline/current.py:576–578` still enforces that grant and a direct
veto wins in configuration resolution. Neither a mismatched grant nor a single
valid cap was bypassed. The contract does not define duplicate-key precedence or
require rejection for settings files.

Reject the claimed high-severity bypass. Rejecting ambiguous config files is
useful optional hardening. Distinguish I-45, where two readers of the same
supplied schema actually disagree.

### I-64

#### Saved measurements can put another PDF’s form value in later requests

**Confirmed with revised severity or scope · P1** · AC-005/007/009/028

I substituted a second file only during measurement. Saved facts paired the
original 460-point PDF's digest with the replacement's 320-point width.
`surveying/facts.py:469–495` fingerprints A then passes a path to `probe_pdf`
and labels its return A. `extracting/extraction.py:1413–1418` uses those form
facts. A save or sync between reads can bind B's measurements to A. The precise
downstream example requires restoring A before the checked open, a narrower
race. Incorrect dimensions and foreign hints follow without a model mistake.

Measure the same verified snapshot and reject inconsistent measurements before
caching. Include a same-count control with different dimensions. Keep distinct
from the upload and report paths.

### I-65

#### A two-page PDF can finish with only the first page extracted

**Confirmed · P1** · AC-028

I replaced a one-page file after counting. `utils/pdf.py:250–255` returned count
1 with the two-page digest and actual count 2.
`pipeline/runner.py:3606–3639,4645–4647` selects pages from that old count
before measurement. Unlike I-64, no restoration is necessary. The later digest
check accepts the replacement. The observed identity mismatch alone establishes
the missing-page risk, independently of the exact projected result.

Derive size, count and digest from one input and check measured cardinality.
Exercise both directions and intentional partial selection.

### I-76

#### A missing index can send the previous PDF’s schema to a new provider

**Confirmed · P1** · AC-017/028

I removed only the index from a disposable completed scan and ran a different
blank PDF with a scripted text item. Source became `edited` and the mapper ran
instead of a new proposal. `pipeline/current.py:112–123,678–687` loses prior
hashes and disallows the unindexed answers.
`proposing/domain_schema.py:810–817,1522–1534` equates absence of proof with an
edit. An incomplete folder copy is credible. The intact-index F-001 fix does not
cover it.

Preserve ambiguous files and require a trusted origin or explicit selection
before transmitting or replacing them. Do not silently adopt unindexed answers.
The probe established wrong schema routing, without sending data to another real
provider.

### I-77

#### Survey retries, break checks and assembly can send the wrong PDF

**Confirmed with revised severity or scope · P1** · AC-023/028

After extracting the 460-point original I substituted a 320-point PDF while the
break worker opened it. The worker read width 320 and completed the judgment for
the original. `surveying/survey.py:855`, `verifying/verification.py:493` and
`assembling/assembly.py:530` construct path-only workers.
`extracting/rendering.py:113–120` checks bytes only when given a digest, as in
`extracting/extraction.py:1324,1597`. A changing source can supply foreign
ranges or pixels even after a correct upload. Ranges require context overflow
and assembly images require a relevant chain. These are independent call sites,
all conditional on replacement.

Require verified opens in all three paths, including reviews. Compare ranges and
image bytes separately. Consolidate the work with I-02 without treating their
different callers as additional critical incidents.

## Spending, estimates and reuse

### I-05

#### A damaged last ledger entry can defeat the spending limit

**Confirmed · P1** · AC-025/027

I damaged the last of ten rows. Reload warned yet reported $0.216 instead of
$0.240 with zero unknowns. `costs/ledger.py:61–68,90–99,149–161` skips and later
truncates it. `pipeline/runner.py:1652–1661` and `costs/budget.py:512–520` use
only parsed entries. A torn append is a realistic interruption. The warning and
skip follow `reruns.md:290`, but losing all indication of uncertainty at the
spending decision conflicts with the design.

Keep the good rows and durable uncertainty until settled. Require the existing
over-limit decision on unknown prior spend. Preserve complete final rows without
a newline.

### I-06

#### A positive token total can be recorded as free

**Inconclusive · —** · AC-025/027

I changed only the Gemini double's usage to `totalTokenCount=3600`. The
normalized survey entry was 0 in, 0 out, $0 and zero unknowns.
`costs/pricing.py:111–126` trusts measured complete usage and
`providers/ledger_model.py:514–541` sees the normalized split. This proves an
adapter information loss for that payload. The ordinary double
(`tests/fixtures/mock_providers.py:1012–1014`) supplies both fields. The
installed `google/genai/types.py:9044–9088` makes the counts optional.
[Google’s response reference](https://aistudio.google.com/api-reference/generate-content#Resource:GenerateContentResponse)
defines the total across several categories. Neither establishes that the
service sends a successful total-only final response. The design's partial
stream case is a different trigger.

Obtain a redacted wire fixture or provider contract for a successful total-only
or partial breakdown, and compare the SDK usage before pricing. If supported,
record an unknown charge. Do not infer a charge from the synthetic total alone.

### I-07

#### A tiled fill can trap extraction in a paid pause loop

**Confirmed · P1** · AC-007/028

I built a synthetic page in memory with a repeating 8-point tiling pattern and
overlapping paint. The ordinary raster succeeded.
`extracting/rendering.py:200–211` raised “Incomplete display replay” at every
quarter turn in `extracting/replay.py:176–184,306`.
`extracting/extraction.py:382–410,989–995,1604–1619` still asks, saves failed
status and rejects it every time. `pipeline/runner.py:3840–3852` parks again
after new extraction. Tiling is a real PDF feature. The endless paid path needs
permission, repeated resume and pauses.

Distinguish a reliably unsupported operation from a transient failure. Use the
designed visible-only fallback or stop before buying the same reading again.
Keep retrying transient evidence locally. Do not mark an incomplete replay
successful.

### I-08

#### A failed verifier save forces a second request for the original answer

**Confirmed with revised severity or scope · P2** · AC-028

I forced an error just before the replacement break verdict was written. The
attempted review made one model call. Retrying required two.
`pipeline/current.py:388–390,543–545,684–687` withdraws the old binding first.
Intact old bytes then fail reuse. `verifying/test_verification.py:1010` covers a
refusal earlier in the operation. Storage failure is credible but the extra cost
is bounded by the affected answers. The shared writer supports the broader risk,
without proving all five counts.

Retain a recoverable old digest until replacement commits. Check both sides of
the write. Only a fully matching original should avoid regeneration.

### I-09

#### Declining a proposed change discards reusable work

**Confirmed · P1** · AC-027/028

I stopped an extraction plan with verification enabled at a tiny cap before any
calls. Reverting triggered two extractors and a break. A survey instruction
change and rollback repeated the survey. `pipeline/runner.py:1731–1742,3902`
withdraws candidates before confirmation. This happens on ordinary refusal
without damaged files. `pipeline/test_runner.py:291` exercises uninterrupted
same-input reuse.

Separate visibility for the attempted plan from eligibility for reuse if valid
settings return. Require zero calls on rollback after either denial. Never
expose old answers under the new settings.

### I-10

#### A correction can add paid work after confirmation

**Confirmed with revised severity or scope · P2** · AC-023/027

I held retry settings fixed and enabled translation review. Two requests were
estimated. Verification, simplification and its review made three. When I also
changed retry settings, the estimate and execution agreed at four.
`pipeline/runner.py:2933–2937,3031–3042` previews current variants and estimated
notes. DEV-018 at development lines 1995–2004 explicitly assumes no correction.
A changed schema or translation can legitimately add projection or
simplification. `pipeline/runner.py:570–578,972–977` does not revisit the
displayed “up to” figure (`costs.md:75`). A missing override key matters only
once needed. Actual charges still go through the guard.

Fix the unconditional maximum representation or obtain confirmation on growth.
Keep no-change reuse. No evidence supports a billing error, compulsory up-front
keys for cached steps or a second permission prompt for every correction.

### I-11

#### A page-break disagreement exceeds the confirmed request count

**Duplicate · —** · AC-027 · I-10

A local probe of a cached separate verdict followed by a join decision estimated
one review and zero assembly requests. The arbiter and joiner both ran.
`pipeline/runner.py:1967–1978,775–799` prices assembly against the kept verdict
when only independent judgments remain. A disagreement can add an arbiter and
chain, bypassing a revised estimate via line 913. This is the same conditional
downstream plan growth and one-confirmation defect as I-10. The independent
verdict is required and a separate cap still applies.

Include disagreement and agreement as regression cases for I-10. No change to
the break verdict policy.

### I-44

#### Mapping a running header can double the confirmed projection requests

**Confirmed with revised severity or scope · P2** · AC-027

A local probe with a saved document and one mapped header estimated one
projection window and sent two, with no retries.
`projecting/projection.py:1388–1413` supplies empty furniture before mapping.
Lines 1171–1186 include mapped furniture in execution. A mapped running title
can add a preamble window and its review without changing any earlier decision.
`costs.md:139–147` explicitly allows an approximate pre-map estimate, but line
75 promises a request ceiling.

Represent uncertain window counts honestly and reconcile once placement is
known. Counting every header as a guaranteed request would also be misleading.
Distinct input omission from I-10.

### I-59

#### Losing a complete ledger row makes prior spend disappear

**Confirmed with revised severity or scope · P2** · AC-025/027

I removed one complete final row. The subtotal fell as in I-05, this time
without a warning. `costs/ledger.py:142–161` accepts any parseable prefix and
treats absence as empty. `pipeline/runner.py:3227–3234` replaces the last
record's contrary totals. A partial restore is realistic. Arbitrary edits cannot
all be detected, and deleting a row is not ordinary resume.

Detect provable shortfalls against reliable saved counts or a checkpoint,
including the missing-file case. Treat unexplained loss as unknown. Do not
promise reconstruction, compare for exact equality after legitimate appends or
reject fresh folders.

### I-69

#### Refreshing identical local measurements repeats a paid survey

**Confirmed with revised severity or scope · P2** · AC-027/028

I compared raw `pdf_facts.json` before and after standalone measurement
overwrite. Only `measured_at` differed. The next ordinary run bought a survey
with equal inputs. `surveying/facts.py:478–495` rewrites the timestamp.
`pipeline/current.py:151–152,388` withdraws by file hash although
`surveying/survey.py:1713–1727` uses stable inputs. Refreshing just measurements
is supported, but uncommon.

Revalidate saved survey and review against actual evidence after regeneration.
Keep full-run overwrite effective. A timestamp-only change is insufficient
reason for a repeat charge.

### I-72

#### Five continuations across one page break exceed the confirmed request count

**Confirmed with revised severity or scope · P2** · AC-027

A local probe with five independent two-page passages and assembly verification
estimated four assembly requests and made ten with no review issues.
`assembling/assembly.py:2706–2718` allocates one possible chain per boundary.
`costs/budget.py:784–797` multiplies by verification and attempts. Five
independent continuations can therefore need ten assembly invocations with
verification even if two estimated jobs yield four. Parallel columns are
credible. This is a structural count assumption before any verdict, distinct
from changed answers. `costs.md:93–107` discloses the assumption, while line 75
calls the count a maximum.

Keep the early estimate conditional. Reconcile actual chains before assembly
under the same spend-confirmation policy as I-10. No demonstrated breach of a
configured dollar limit.

### I-74

#### A failed ledger write leaves a returned charge out of the next budget

**Confirmed · P1** · AC-025/027

I injected a write failure immediately before and after a simulated $0.024
charge was appended. Before append, reload showed no rows, zero dollars and zero
unknowns. After append it showed one correct charge.
`providers/ledger_model.py:514–541` has a returned billable response before
calling `append_entry`. `costs/ledger.py:115–120` can fail opening or writing
before any row exists. `pipeline/runner.py:1652–1661,3256` and
`costs/budget.py:512` trust the resulting complete prefix. Running out of space
is credible. Failure before append leaves neither I-05's damaged bytes nor
I-59's higher confirmed total.

Persist an unsettled request identity before sending or provide equivalent crash
detection. Reconcile once against the durable entry. An unknown response cost
must survive a restart, and a failure after append must not double-count it.

## Saved results and retained wording

### I-12

#### A paused run shows a judgment from the old page-break settings

**Confirmed · P1** · AC-028

I removed page 3 from a disposable three-page run, changed break instructions
and paused after re-extraction. Reload still showed the original first break
fingerprint. The next estimate allowed six break requests.
`pipeline/runner.py:2754–2766` skips planning on a pause after new pages. A
still-matching pair elsewhere in a three-page document survives. Lines 2047–2055
compare only survey hints, digest and page hashes. Changed break instructions or
model enter `verifying/verification.py:235` at planning, absent here. A normal
partial run can thus show a stale decision even after page validation. F-011's
early interruption is unnecessary.

Use the same effective break fingerprint and verification requirement before
making each surviving pair visible. Preserve unaffected judgments. Test a
changed third page alongside a changed break setting.

### I-13

#### An old HTML report survives a change of PDF

**Confirmed · P2** · AC-028/034

I completed the scan then measured a different PDF into the same folder. The
usual HTML was byte-identical to the first report. `pipeline/current.py:118–123`
clears the index before `_withdraw` at 515–548 can unlink the old report.
Standalone measurement generates no replacement. The HTML identifies the earlier
run and is outside the new index, bounding the impact, but remains the normal
review entry point.

Withdraw the previous HTML on identity change before replacement, including
failed regeneration. Distinguish from I-04's wrong images inside a newly
generated report.

### I-14

#### A schema edit during a run leaves the domain and report out of date

**Confirmed with revised severity or scope · P2** · AC-017/028

I edited only the proposed schema's description at projection entry. The
completed call returned the old schema, the edit survived and immediate reload
hid the domain. This establishes stale publication even without changing fields.
`proposing/domain_schema.py:1367–1373` guards a proposal write.
`pipeline/runner.py:2976–2996` subsequently compares document evidence with
in-memory notes. `pipeline/current.py:190–193` rechecks file identity on
inspection. An intervening edit can leave the just-returned projection
inconsistent with reload. It requires editing while processing, outside the
usual pause, and the user's file survives. A snapshot of a supplied schema is
otherwise sensible.

Check whether the active editable proposal changed before continuing and
publishing, and surface the conflict. Avoid destructive rewrites or semantic
changes for key reordering. No evidence of a lost edit.

### I-37

#### Overwrite can delete the active PDF or supplied schema

**Confirmed with revised severity or scope · P1** · AC-017/028

I ran with a disposable scan copy at `schema/sample.pdf` inside the temporary
output root. The overwrite run completed and the source was gone.
`utils/answers.py:74–94` unlinks all direct files when called by the overwrite
paths in `assembling/assembly.py:3245`, `translating/translation.py:2060`,
`proposing/domain_schema.py:778` and `projecting/projection.py:1093`.
`reruns.md:222` explicitly promises empty folders. `domain-schema.md:296–300`
separately promises the supplied file stays untouched. An active input there is
unusual but accepted. The risk is irreversible for that input. This does not
establish broad deletion on a normal run.

Reject active PDF, config or schema collisions before overwrite or spending.
Retain documented cleanup of disposable answers. Do not imply general
preservation of arbitrary backups there.

### I-40

#### A normal run can overwrite its supplied schema

**Confirmed with revised severity or scope · P1** · AC-017/028

I supplied a valid disposable schema at `out/run.json` and stopped at the cap.
Zero requests, schema replaced. `pipeline/runner.py:4648–4665` reads then writes
there. `proposing/domain_schema.py:1372` and `projecting/projection.py:892–896`
have analogous destinations. Even with overwrite off this contradicts the
user-schema promise. Exact output-name collision limits the population, and a
PDF renamed as JSON is unnecessary.

Reject inputs aliasing concrete destinations before any writes, separately from
overwrite folder cleanup. Include config and input file identity and preserve
legitimate use of the editable proposal.

### I-45

#### Reload accepts a schema edit that blocks both estimate and run

**Confirmed · P2** · AC-017/028

I saved the unchanged proposal as UTF-16. Reload returned the prior domain.
Estimate rejected the file. `pipeline/current.py:484` parses raw bytes and
collapses repeated keys. `proposing/validators.py:861–891` requires UTF-8 and
checks pairs. The disagreement concerns an invalid edit. Both readers agree on
valid schema content.

Use one strict reader for editable schema comparison and validation. Preserve
bad edits and withhold affected results. Keep canonical comparison for valid
changes in formatting.

### I-55

#### Temporary file cleanup deletes unrelated files and active inputs

**Confirmed with revised severity or scope · P2** · AC-028

I measured into a folder containing a disposable `backup.tmp-0123456789abcdef`.
It disappeared without a model call. `utils/files.py:26–30,134–140` matches a
suffix anywhere. `pipeline/runner.py:2952–2955` invokes it before schema
resolution. The suffix is uncommon for human filenames but plausible for another
atomic writer. Standard PDF and JSON names are unaffected.

Limit deletion to known temporary destinations and protect active inputs.
Preserve the genuine stale-file case in `pipeline/test_runner.py:499`. Downgrade
the claimed general emergency.

### I-63

#### Image cleanup deletes unrelated files with overwrite off

**Confirmed with revised severity or scope · P2** · AC-028

I removed the manifest from a copied run and added `report/pages/photo.jpg`.
Free resume removed the photo. `report/images.py:117–125` deletes all JPEGs
without a matching manifest. `extracting/extraction.py:1215–1219` deletes other
page-prefixed PNGs. This is real data loss in generated asset directories. The
normal source PDF and arbitrary root photos do not match.

Restrict cleanup to known owned images or exact generated names and exclude
inputs. Check manifest loss and a rewritten page separately. No need to retain
obsolete crops.

### I-70

#### Assembly keeps a disputed translation and drops its warning

**Confirmed · P1** · AC-028–030

I changed only assembly instructions after a verifier objected to the
translation. At the outline pause and on reload the same translation remained
with an empty review. `assembling/assembly.py:1397–1425` copies translations but
empties the answer records. `pipeline/runner.py:3204–3222` republishes them.
`translating/translation.py:1876–1887` can also drop translation issues.
Reassembly with translation subsequently off is supported by `reruns.md:109`.
The specific mistranslation is scripted. Losing a real unresolved warning on
retained text violates `verifiers.md:217` regardless of semantics.

Carry review problems for retained translations with their provenance through
pauses and assembly-only results. Remove them only when the affected version
disappears or is successfully corrected.

### I-71

#### Turning off simplified text hides warnings about retained wording

**Confirmed · P1** · AC-028–030

I toggled plain text off. Both simplified versions survived, both verifier
issues vanished and no new request was made. Reload agreed.
`assembling/assembly.py:426–440` returns held plain text with empty records and
issues. `translating/translation.py:252–257,606–626` bypasses holder
registration for retained translated plain text too. A simple toggle loses
warnings without changing wording. This occurs without a translation step,
independently of I-70. The existing retention test in
`translating/test_translation.py:1367` is insufficient for disputed wording.

Preserve unresolved issues for both plain variants by retained source and
answer. Verify off, on again and replacement without paying again for unchanged
content.

## Forms, repeats, joins and assembly

### I-15

#### A signature can turn into a checked approval

**Confirmed with revised severity or scope · P2** · AC-016/029

I passed a signature with `checked=True` through the answer model and content
check with no problems. `extracting/schemas.py:146–161` explicitly requires null
on other types and empty non-choice options.
`extracting/validators.py:1213–1219` enforces only the converse for marked
controls. A stray state is plausible. A later choice of an “approved” field is a
second, scripted semantic decision.

Enforce type and attribute consistency on originals and corrections. Preserve
the usable original when a correction fails. Do not equate signatures with
approval or assume any particular domain field.

### I-16

#### Boolean coordinates silently move a picture to another cell

**Confirmed with revised severity or scope · P2** · AC-012/013/029

`AnswerFigureCell` parsed `False` and `True` as 0 and 1 in my probe.
`extracting/schemas.py:99–102,180–190` uses coercive integers.
`extracting/validators.py:1005–1018` then sees valid indexes. Prompted replies
can contain wrong types. Doubles bypass actual native schema enforcement.
Nothing shows this is a frequent reassignment or that users can reproduce it
with a valid integer link.

Require integer positions without boolean coercion before resolving listed
cells. Retain legitimate zero coordinates and test the raw response boundary.

### I-17

#### An invalid table span replaces a valid assembly

**Confirmed · P1** · AC-010/013/029

I appended a normal two-column table with a rebuilt cell of width zero. The
document kept zero with no issues. `assembling/validators.py:1769–1776` checks
source versus cells, while `assembling/chains.py:371–397` copies the spans.
Extraction checks at `extracting/validators.py:1585–1603` no longer protect a
reconstructed grid. Span arithmetic on split tables can fail without bad source
data.

Validate the assembled grid's positive spans, row limits and overlaps before
choosing an answer. Retain valid expanded columns, including
`assembling/test_chains.py:4063`. Include I-51's header bound.

### I-18

#### An invalid repeated-header count crashes every resume

**Confirmed · P1** · AC-028/029

A local probe with a one-row continuation, `merge_split_row` and count −2 raised
IndexError during normal assembly. `assembling/chains.py:2025–2039,2068–2070`
caps only the top end and indexes a negative row. A malformed count is unusual,
but the protocol deliberately keeps unusable decisions for review after failed
consistency retries when the response shape is usable. The saved verdict can hit
the same local branch again.

Guard before indexing, including replay of saved verdicts. Keep the affected
pieces split with a diagnostic when the count makes the join impossible.
Preserve legal zero and in-range counts.

### I-19

#### Dropping a repeated label also drops its new picture link

**Confirmed · P1** · AC-012/013/019

I repeated a label beside continuing text, placing a picture in the later label
cell. The figure survived independently, neither joined cell linked it, and
review was clear. `assembling/chains.py:2102–2106` drops the repeated cell.
Lines 839–843 derive picture IDs only from kept source cells or offered IDs, and
3481–3487 exempt left-out sources. `assembling/validators.py:369–375` forbids
offering that already placed figure again. Even a correct label repeat can
therefore discard a new picture edge. Coverage cannot check an edge absent from
its inventory.

Preserve the independent figure and carry its link where the destination is
explicit. Otherwise report the unresolved edge. Never infer a destination by
nearest position.

### I-20

#### A caption joined across pages loses later targets

**Confirmed with revised severity or scope · P2** · AC-030

When I joined two captions with separate local figures, the result kept both
figures and only the first target. Review was empty.
`assembling/chains.py:3802–3817` maps all fragments to units but reads local
targets only from the first piece. The separate break-link union does not
recover a later local target. `assembly.md:42–46` promises captioned units. A
single caption spanning pages with separate local targets is possible but
unusual. A clean coverage report does not certify captions.

Union local targets from each kept fragment in source order, then explicit
cross-page links, deduplicating assembled IDs. Preserve the established
one-fragment ordering.

### I-21

#### A continued box inherits the first page’s parent everywhere

**Confirmed with revised severity or scope · P2** · AC-015/017

I continued a box across distinct parent containers. Lookup through the second
parent returned nothing. `assembling/chains.py:3857–3865,3892–3914` explicitly
gives a merged child only its first parent. `projecting/places.py:286–295` can
route a later member via that parent. That is the documented merge convention. A
continued panel can leave a sidebar even on a correctly read page. Applying the
convention to mapping can conflict with AC-015's physical ancestry. A particular
empty domain also requires a selective mapping.

Expose conflicting ancestry and avoid applying an unsupported parent to another
piece. Preserve merged identity and distinguish genuine parent continuation. The
evidence does not uniquely require a redesigned public per-piece schema.

### I-41

#### The repeat check misses a changed checkbox state

**Confirmed with revised severity or scope · P2** · AC-016/029/030

A local probe with opposite checkbox states around a continuing sentence omitted
the second field without an issue. `verifying/validators.py:2962–2975` tests
only nonempty `item.text`. Fields, entries and table cells store content
elsewhere. `assembling/chains.py:1893–1903` accepts a named repeat. A changed
boolean under the same printed prompt can disappear without a discrepancy. A
repeat verdict is necessary. The reference's text comparison does not promise
semantic matching of all structured content or visual equivalence of images.

Flag concrete structured contradictions such as opposite recorded states or
missing comparable content for review. Keep the model's non-strict decision
rule. Do not invent an image classifier or a post-assembly coverage requirement
for omitted repeats.

### I-42

#### Joined text skips translation when only its first part matches

**Confirmed · P1** · AC-030/031

A local probe with a French start and English continuation copied the mixed
string verbatim as French without a translator call.
`assembling/chains.py:1401–1424` assigns the first language to the joined
string. `translating/translation.py:831–841,1240–1243,1560–1562` skips and
copies on that language and script. `translation.md:77–86` permits a free copy
only for text already in the target. In multilingual documents the later segment
can bear a different explicit tag. No bad translator output is needed.

Use all contributing nonempty texts to establish eligibility for copying. Send
unresolved mixed text as a whole. Preserve same-language, same-script regional
equivalence.

### I-46

#### The form check misses a reversed radio selection

**Intentional behavior · —** · AC-016/029

Reversing two radio values in a local check returned no mismatch.
`extracting/validators.py:957–976,2602–2623` deliberately compares groups by
fillable name and sorted known values. Swapping two states preserves that
multiset. `extracting/test_validators.py:1462` tests the aggregate hint. AC-016
requires conveying extracted types and states. It does not require a positional
adjudication of the model's choices. The model supplied the reversal.

Keep as a hint limitation. A future unambiguous positional comparison may help,
but it must remain advisory. Do not reject valid model answers on widget
measurements.

### I-49

#### A repeated table header can hide a reversed selection

**Intentional behavior · —** · AC-010/011/029

I found identical comparison forms for opposite box selections. A scripted
repeated row was omitted with no issues.
`verifying/validators.py:1617–1623,3054` and
`reference/page-break-checks.md:109–119,158–166` deliberately compare flattened
normalized words. Design lines 324–333 expressly give a wholly omitted named
repeat no second reading, matching `assembling/chains.py:3491–3506`. Both the
lost marks and the later reading depend on a model choosing a repeat. No kept
sequence is shown broken.

Record a real risk of the accepted comparator. An extra advisory comparison of
conflicting readings or marks would be a design improvement. Distinguish I-41,
where the whole structured item bypasses even a counterpart check.

### I-50

#### A split row can discard “Unpaid” as a repeat of “Paid”

**Intentional behavior · —** · AC-029/030

A local probe returned true for `_repeat_matches("paid","unpaid")`.
`verifying/validators.py:2874–2895,2921,3591–3606` and
`reference/page-break-checks.md:121–136` explicitly allow either substring and
any earlier cell. `verifying/test_validators.py:1398–1428` illustrates the
intended tolerance. Omission additionally needs a model repeat decision. The
result is risky, but it implements the published comparator.

Record the tradeoff. A whole-cell criterion would change a deliberate rule,
including legitimate continuations. Revisit as a design choice separately from
positional impossibilities in I-84.

### I-51

#### An assembly correction can mark every data row as a header

**Duplicate · —** · AC-029/030 · I-17

A local probe retained nine header rows in a three-row table with no issues.
`assembling/validators.py:1769–1776` and `assembling/chains.py:393–397` have the
same missing final table validation as I-17.
`extracting/validators.py:2075–2080` already states the required bound. This is
unrelated to the break count causing I-18.

Fold the zero-through-row-count assertion and both bad-header controls into
I-17's assembled-grid check. Preserve this separate regression example.

### I-56

#### A row span hides a missing amount from the page checks

**Confirmed · P1** · AC-010/029

I used three columns, a status spanning both rows and just the first cell of row
two. `_table_problems` returned no problems.
`extracting/validators.py:1594–1609,2068–2075` finds the rightmost occupied
index, missing an interior hole. `extracting/prompts.py:231–236` requires
explicit empty cells except under spans. Unlike ordinary transcription loss,
this omission is detectable without reading the PDF.

Require contiguous coverage in each physical row, allowing explicit nulls and
cells occupied from above. Reject an incomplete correction. Keep this extraction
check separate from I-17's assembly stage.

### I-57

#### Mapped page tabs lose a changed selection or a different picture

**Confirmed · P2** · AC-012/016/017

I mapped two unlabelled page tabs with opposite states to the same node. Only
the first placement survived. `projecting/places.py:1058–1064,1149–1153`
deduplicates by path and printed text. Different unchecked and checked tabs or
pictures with no print share the empty key. `projection.md:355–360` excludes
repeated printed text. That rationale does not cover distinct non-text objects.
This affects explicitly mapped furniture at the same destination. Its absence
from normal coverage is intentional.

Preserve independently mapped content when the printed key is empty and do not
infer visual identity. Retain the repeated printed header behavior tested in
`projecting/test_projection.py:3360`.

### I-60

#### A table correction can swap amounts between people

**Confirmed · P1** · AC-029/030

I appended A/10, B/90 and C/30. Swapping only first-page amount references
produced A/90 and B/10 with zero assembly issues.
`assembling/validators.py:1708–1712,1844–1872` checks page precedence and
exactly-once use. `assembly.md:328–332` also requires row order. A bad model
alignment is plausible, and this simple append contradicts known row membership
without any interpretation of names or money.

Enforce source row membership and relative order on simple appends. Allow
supported spans, different column widths and explicit split-row operations. Do
not infer a column layout.

### I-61

#### A picture can move to a cell printed entirely on another page

**Confirmed with revised severity or scope · P2** · AC-012/013/029

I assigned page 2's offered figure to an unchanged first-page row. The cell got
that ID with an empty review. `assembling/prompts.py:296–302` restricts an
offered picture to a cell showing it. `assembling/validators.py:369–383` checks
kind and prior placement, and `assembling/chains.py:839–843,3476–3480` handles
uniqueness. None connects the picture's page to a nonspanning destination. The
wrong assignment requires an unplaced offered picture and a bad model choice.
Coverage faithfully reports the assembled edge.

Reject demonstrably impossible cross-page assignments using source pages and
valid span or continuation evidence. Do not require a literal source item on
every page of an extended cell, or infer the illustrated product.

### I-62

#### A list correction can bury a top-level entry inside a sub-list

**Confirmed · P1** · AC-029/030

A local probe yielded four marked entries in the control, three after combining
the second sub-entry and next top-level item with a space. The latter lost its
number without review. `assembling/validators.py:854–858,1844–1872` checks the
boundary pair and multiplicity. `assembling/chains.py:320–334` takes only the
first source's marker and shifted level. Two separately marked later entries
placed in one slot can lose the second marker and depth even with correct
extraction. `assembly.md:368–390` explicitly preserves both. This differs from
the postponed same-page case where extraction got the levels wrong.

Validate distinct marked entry boundaries and order in the continued list.
Preserve real `continue_entry` joins. Exercise the nested-list controls in
`assembling/test_chains.py:2295–2566`.

### I-81

#### A page correction can move a picture to a table it never touches

**Confirmed with revised severity or scope · P2** · AC-009/012/013/029

I placed the table at grid y 100–160 and the linked picture at 820–865. The edge
survived with an empty review. `extracting/validators.py:1002–1018` checks a
real table and indexes only. A figure declared inside a cell yet wholly outside
the table's valid box contradicts the same answer's geometry
(`extracting/prompts.py:245–249`). The boxes are proposals, independent of PDF
measurement hints. A bad table choice or inaccurate box is necessary. The
example cannot tell which should change.

Surface clear disjointness as an internal consistency problem, allowing a model
to correct either box or link. Avoid forced nearest-cell matching, hard overlap
thresholds and rejection based on measurements.

### I-82

#### A caption can lose its picture to a page that does not exist

**Confirmed · P1** · AC-029/030

A local probe of a one-page answer pointing to the next page left a caption with
no target and an empty review. `extracting/schemas.py:659–663` supplies count
and index. `extracting/validators.py:560–562,2301–2333` accepts either direction
without using them. No adjacent verdict exists at the missing edge.
`assembling/chains.py:3811–3817` then has no target. An edge caption referencing
a nonexistent page is a hard contradiction even if its subject is ambiguous.

Check direction against first and last indexes before accepting corrections.
Retain a real local link on failure. Preserve adjacent-page cases such as
`assembling/test_chains.py:2146`.

### I-83

#### Dropping a choice field’s language triggers needless translation

**Confirmed with revised severity or scope · P2** · AC-016/027/029/030

I passed a choice with only two options and null language through the language
check. `extracting/validators.py:1084,1242–1244,1315,339–341` omits options both
for language and dropped-line comparison. `assembling/chains.py:1019` assigns
the null tag and `translating/translation.py:831,1241` cannot skip the text.
Extra translated tokens are plausible. A whole extra batch and a reversed
English meaning are not inevitable.

Include printed options when deciding language presence and matching line
evidence. Keep hint failures advisory. Test option-only controls separately from
prompts and selected values.

### I-84

#### A repeat claim can erase a second person’s payment after a page break

**Confirmed · P1** · AC-029/030

I used two equal amounts and a sentence continued before the second amount. The
application kept A, 125, the joined sentence and B, with one omission and no
assembly issues. `verifying/schemas.py:292–295` requires the repeat to precede
the continuation. `verifying/validators.py:2993–3037` and
`assembling/chains.py:1893–1903` check existence and start identity but omit the
ordering constraint. Repeated identical amounts are common enough for this to
matter.

Check the position relative to that piece's actual start in page reading order.
Skip impossible omissions with an issue even after retry exhaustion. Preserve
genuine preceding titles.

### I-86

#### A split cell can turn one value into two despite an explicit join

**Confirmed with revised severity or scope · P2** · AC-010/029/030

I put 1 and 25 into separate output cells after an explicit no-space join. They
stayed separate without issues. `assembling/validators.py:695–731` checks row
coverage and order only for sources already together.
`assembling/chains.py:1409–1415,2864–2876` applies the join only to neighbors.
The one-column example is atypical. I repeated it with two nonempty columns.
Both `[1, 25, North East]` and the control `[125, North East]` passed as rows of
text. This still requires a specific disagreement between two model stages. All
11 non-null saved split-row joins used spaces.

Check that explicit non-null joins have a valid source pairing where the
correspondence is unambiguous. Preserve the model's span and column discretion.
Compare with the valid split at `assembling/test_chains.py:3646`.

## Verbatim evidence, translation and corrections

### I-22

#### Overlapping citations manufacture verbatim quotes

**Confirmed · P1** · AC-017/018/020

A local probe with a row and its first cell accepted `South North` for
`North South`, resolving both leaves to full-length support.
`projecting/validators.py:1103–1113` deduplicates IDs, then concatenates the
lines. `projecting/support.py:248–260,634–658` traverses the same source twice
through different IDs. A model can naturally cite both a row and the exact cell.

Build one ordered sequence of source positions for checking, copying styles and
awarding support. Retain equal text at distinct positions.

### I-23

#### A verifier can invent a minus sign or a checked box

**Confirmed with revised severity or scope · P1** · AC-017/020/030

A local probe accepted `− 100` and `☑ Consent` from unsigned and unmarked
sources, both whole. `projecting/validators.py:1111` and
`projecting/support.py:662–670` do implement the symmetric comparison specified
in `reference/projection-checks.md:164–184`. The defect is in that rule's scope.
It permits an answer to invent a material sign and still claim a verbatim match.
No inference about the meaning of a real mark is needed.

Amend the rule and implementation together. Permit omission of an actual source
marker. Require affirmative source evidence for added characters. Coordinate
with I-73 and I-79.

### I-24

#### Verbatim corrections can bypass the schema’s allowed values

**Intentional behavior · —** · AC-017/029

Copying `In progress` in a local check against two allowed strings passed the
window checks and produced `domain_invalid` at merge.
`projecting/validators.py:578–589` skips the enum on a copy object.
`reference/projection-checks.md:93–99,293–299` assigns it to the resolved string
at final validation (`projecting/merging.py:2037`). The result violates the
user's enum and is reported. No failed window check was overridden.

Close the bypass claim. Earlier rejection of locally decidable enum violations
could improve correction quality, but would change when the documented check
runs.

### I-25

#### An empty translation replaces a usable one

**Confirmed with revised severity or scope · P2** · AC-029/030

A local probe with empty and space-only replies returned no failures. A scripted
correction replaced a translation with an empty string and survived reload
without a warning. `translating/validators.py:107–144` counts translations and
checks joined pieces. A correctly identified whitespace string without pieces
passes. This follows the documented limits of that check, yet loses all content
requested by `translating/prompts.py:88–103` for an ordinary sentence. The
example establishes a mechanically detectable omission under a poor reply,
without evidence about provider frequency or linguistic accuracy.

Guard against erasing a nonempty translation of substantive text. Preserve the
prior version on failed correction and distinguish empty input. Keep translation
quality decisions with the model.

### I-26

#### Valid quotes lose styles when list markers are omitted

**Confirmed · P1** · AC-017/030

A local probe with two marked lines gave two styled ranges with bullets, none
without, despite the same two contributing texts. The omitted-marker quote
passes the documented comparison. `projecting/merging.py:1374–1401,1590` passes
marked lines to `styles.py:692–708`, which cannot align across the intervening
marker. Strike loss can change meaning on a normal list with styles enabled.

Carry the verified source offsets into quote styling. Exercise omitted and
retained markers and disabled styles.

### I-38

#### Blank corrections erase simplified text in either language

**Confirmed with revised severity or scope · P2** · AC-029/030

Both empty and space-only simplifications passed my local check. Scripted empty
corrections survived reload in both languages with no warning.
`assembling/validators.py:2134–2159` skips entries without style pieces. Empty
plain text consequently passes in both calls, and the null-copy path in
`assembling/assembly.py:2210` and `translating/translation.py:162` does not
apply to an empty string. `assembling/prompts.py:1329–1347` requires the words
to survive. A retained full version bounds the harm. This is separate from I-25.

Protect meaningful words from blank replacement in both languages. Allow null to
copy, and consider genuinely empty or notation-only input separately.

### I-47

#### Duplicate JSON fields silently change the reported total

**Confirmed with revised severity or scope · P2** · AC-029

Parsing the raw reply `{"value":{"total":100,"total":900}}` through
`WindowAnswer` produced just 900. `projecting/agents.py:135,231` receives the
parsed model. `projecting/llm.py:70` cannot see the ambiguity. Prompted output
(`providers/factory.py:295–297`) makes malformed model text credible. A double
bypasses any provider-side constraints. Neither unique-name enforcement by every
provider nor its absence is established. AC-023 is about provider accounting.

Treat as ambiguous model-output handling where raw JSON is available. Reject
duplicate members before conversion and keep the original on failed
verification. A single incorrect scalar remains a model judgment.

### I-48

#### A rejected numeric correction can still crash publication

**Confirmed with revised severity or scope · P2** · AC-028/029

A local probe of `1e400` through the answer type produced infinity for
`model_dump(mode="json")` and null for serialized JSON.
`projecting/llm.py:132–145` catches the non-finite number but
`projecting/projection.py:305–318` hashes the whole verdict again. A rejected
correction can therefore stop publication. An extreme exponent repeated to
exhaustion is unusual, and the saved representation permits recovery.

Use the same finite, diagnostic representation for rejected output in the file
and fingerprint. Test first publication and reuse. Preserve ordinary finite
corrections.

### I-52

#### Equivalent Unicode quotes lose strikethrough and colour

**Confirmed · P1** · AC-017/030/031

A local probe of decomposed sources and composed quotes kept whole status and
support for Korean, Bengali, Tamil and Kannada examples, yet lost the entire
styled run through the trailing number. The accented Latin control retained one
run. `styles.py:203,692–701` groups differently from whole-string NFC in
`projecting/places.py:1217` and offset tracking in
`projecting/support.py:115–132`. This can erase a strike in supported writing
systems.

Share normalization boundaries and character offsets, including class-zero
composition. Test both directions and the unchanged suffix.

### I-66

#### A valid verbatim correction fails when the field uses `anyOf`

**Confirmed · P1** · AC-017/029

A local probe with a verbatim string and two string-enum choices rejected the
copy of `Rejected` at shape checking, although the merged value validated. The
flat enum passed. `projecting/prompts.py:443` requests a copy or quote, while
`projecting/validators.py:443–449,636–645` tests branch types without inherited
verbatim context. Every correct copy can fail for this valid schema.

Pass inherited copy semantics into branch selection, including references. Keep
separate the decision about earlier enum enforcement in I-24.

### I-73

#### A partial quote inherits the translation of a signed amount

**Confirmed · P1** · AC-020/030

In a local check, quoting `100` from `− 100` produced `whole=True` and inherited
the signed translation. The substring is valid.
`projecting/merging.py:1594–1600,1767–1780` uses the relaxed comparison again
for completeness. A separate gap cannot correct the wrong variants promised only
for a whole text by `projection.md:118`. This fails even when no character was
invented.

Determine completeness from contributing source positions with only genuine list
prefixes optional. Preserve the substring and sign gap, withholding whole-text
variants.

### I-78

#### A missed heading citation blocks a correction to “Not approved.”

**Confirmed with revised severity or scope · P2** · AC-017/029/030

A local probe of two partial records with a shared heading failed only on the
second missing field, then merged completely. Repeating the heading explicitly
passed. `projecting/validators.py:966–976,1255–1274` tests locality from the
record list alone. `projecting/merging.py:922–936,1314–1320` includes the direct
copied heading. A cross-window item may therefore be mergeable and still fail as
incomplete. The tiny output setting does not establish that a real verifier can
fit that reply. Longer sections with normal settings can also split. The issues
make the failure visible.

Use the same eligible direct references for both decisions. Test continuation
through a copy alone and a genuinely local incomplete record. Do not infer that
every shortened quote is a software error.

### I-79

#### An excluded list number can become a quantity on another page

**Confirmed · P1** · AC-017/028/030

A local probe accepted `12 cartons` from `cartons` only when marker 12 was
supplied. `projecting/validators.py:1897–1919` collects markers across the
document, including excluded units. `projecting/projection.py:191–196` also
hashes the entire set. This explains both invented quantities and invalidation
without a changed visible prompt. I-23 needs no external marker. Here unrelated
data changes the answer check and reuse decision.

Bind marker allowances to cited entries. Include only relevant dependencies in
the request identity and preserve legitimate printed quantities.

## Record identity, schema defaults and order

### I-27

#### Unresolved keys combine unrelated records

**Confirmed with revised severity or scope · P2** · AC-017/029

A local probe with two unresolvable key copies raised place issues but produced
a single null-keyed record with both payloads and `domain_invalid`.
`projecting/merging.py:978–984,1563–1565,1817–1828` distinguishes an absent
property from a failed resolution, serializing the latter as an actual key. Bad
references after exhaustion are supported review inputs. There is an explicit
diagnostic.

Keep failed resolutions out of key matching. Distinguish an explicitly allowed
null from a failed copy. Preserve separate records unless other valid identity
evidence supports joining them.

### I-28

#### Duplicate names in a generated key crash the merge

**Confirmed · P1** · AC-028/029

A local probe with repeated `sku` in the key gave a schema check failure, then
`KeyError` on the second matching record. A supplied schema is screened by
`proposing/validators.py:679,1710`. A generated one can survive with issues in
`proposing/domain_schema.py:534–540,580–595`. `projecting/merging.py:1125–1128`
removes the same field twice. Persistence makes the crash repeatable.

Treat a malformed retained rule as unusable, keep its warning and avoid
destructive field removal. Check the generated path and reload, alongside the
supplied-schema rejection.

### I-29

#### A user property named `$n` causes duplicate record IDs

**Confirmed · P2** · AC-017/030

A local check of an accepted `$n` key with 1, 1, 2 preserved all three values
but assigned the same ID to items two and three.
`projecting/merging.py:1229–1237` overwrites that key when numbering collisions.
`projection.md:102–110` promises stable IDs for matching records. An uncommon
user field is sufficient and the data remains recoverable by pointer.

Use collision-free occurrence metadata. Check stable unique IDs, original keys
and pointers.

### I-30

#### Nested arrays collapse distinct records with identical values

**Confirmed · P1** · AC-017/018/020

A local probe with two nested groups, each holding a position-keyed copy of B at
a different place, emitted one object and two supports.
`projecting/merging.py:901,1656–1660,1855` treats an inner array as a plain
value, losing its records' identities. The plain-list rule in
`projection.md:545` is for lists without objects. Nested checklists and grouped
rows are realistic.

Compare contained records with their applicable identities before deduplication
or attribution. Control with flat arrays and distinct records from one answer.

### I-39

#### Equal numeric keys split one product into two records

**Confirmed · P1** · AC-017/030

A local probe of a supplied integer enum accepted both 1 and 1.0, then produced
two partial records and distinct IDs with no issue.
`projecting/validators.py:869–873,944` uses numeric equality.
`projecting/merging.py:980–984,1634–1636` compares serialized forms even for
conflicts. The same integer expressed two ways is routine model output.
`projection.md:530` requires equal keys to join across answers.

Make comparison and ID construction agree on equal numeric values. Preserve
boolean distinctions and records from one answer. Handle precision loss
separately under I-68.

### I-53

#### Combining required fields with `anyOf` can cause a needless retry

**Confirmed with revised severity or scope · P2** · AC-017/029

A local probe with an accepted schema declaring notes, tags and names and
repeating each branch property in its branch produced a shape failure and
`domain_invalid` when details was absent. Explicit empty notes and tags
validated. `projecting/validators.py:801–813,1260,1888` tries the parent and
choices separately. `projection.md:80` promises a permitted empty object. This
is a visible error with a particular schema composition.

Build candidates from inherited and branch requirements together. Share the
result across required-field checking and filling. Include a referenced branch
and a truly unfillable field.

### I-58

#### An array used as a key can join different products

**Confirmed with revised severity or scope · P2** · AC-017/030

An array-valued key in my probe passed the supplied-schema checks
(`proposing/validators.py:1710`). The second answer copied B,A in reverse order,
giving A,B like the first. One combined product survived.
`projecting/merging.py:978–984,1691,1720` keys before nested reading-order
sorting. Generated schemas have extra printed-key checks. A composite key stored
as a sortable array is valid but unusual.

Derive identity and emitted ID from the same ordered value that will be
published. Test both erroneous combination and erroneous separation with
reordered copies.

### I-68

#### Rounding merges two distinct product codes

**Confirmed with revised severity or scope · P2** · AC-017/029/030

A local probe through `projecting/schemas.py:384–387` decoded 9007199254740993.0
as 9007199254740992.0. The integer token retained all digits. By
`projecting/validators.py:944` the lost distinction is unrecoverable. This can
silently change a key, but needs a precision-sensitive token and a numeric
schema where a string is often used. It is distinct from I-39's comparison of
already equal numbers.

Detect lossy coercion before accepting or grouping precision-sensitive numbers.
Include near-integer decimals and exact integer controls. Avoid promising
precision beyond the raw provider response.

### I-75

#### A third window can change the merge rule after two records have collapsed

**Confirmed · P1** · AC-017/018/030

A local probe with the accepted `projecting/test_projection.py:69` plan schema
gave two steps for two name-keyed windows followed by an ambiguous window, three
for the same contributors reversed. No issue.
`projecting/merging.py:439–440,1180–1186,2026` changes the rule but cannot
unmerge earlier equal names. `reference/projection-checks.md:221–225` requires
agreement across all contributing records.

Decide the common rule before collapsing records, or regroup from original
contributors when it changes. Test permutations and an all-name control.

### I-85

#### A shared heading can reverse the order of instructions

**Confirmed with revised severity or scope · P2** · AC-017/030

A local probe kept correct support but reversed Close and Start when only the
latter cited the context heading instead of its own line.
`projecting/merging.py:930–939,1289,1720` implements the earliest-citation
fallback in `reference/projection-checks.md:258–270`. That same passage and
`projection.md:555` promise that context cannot move an item. The conflict is
real for records lacking local ordering citations. The 80-token setup is
unnecessary.

Resolve the inconsistent contract in favor of stable order without context-only
movement. Keep `$supports` out of sorting as designed. Check direct copies and
records with no local ordering place.

## Coverage and conflict evidence

### I-31

#### A partial Unicode quote receives credit for missing characters

**Confirmed · P1** · AC-018/020/031

In a local check, quoting two of four code points in the Hindi example or the
box without its combining stroke returned full ranges [0,4) and [0,2), with no
missing component. `projecting/support.py:289,304–308` assigns the entire group
to every normalized position. Group truncation is plausible in OCR or model
output. This can hide a changed mark.

Credit only complete equivalent groups or expose the unmatched remainder. Test
complete normalization, genuine split evidence and a dropped combining stroke
separately from style transfer in I-52.

### I-32

#### A formatting flag covers missing sentences and amounts

**Confirmed · P1** · AC-018/020

A local probe with one boolean and an explicit text occurrence returned mark
support for all 24 characters of a sentence and all six of `10 100`. No gap.
`projecting/support.py:227–236` accepts any contained text span for a boolean
and `:610–619` counts its offsets. Explicit attribution is supported. A
plausible formatting flag cannot by itself represent a sentence.

Respect component boundaries and retain ordinary words and numbers as missing.
Preserve actual model-identified marks, including mixed cells. Avoid deciding
the meaning of a symbol in code.

### I-33

#### An inconsistent retained page crashes coverage

**Confirmed · P1** · AC-021/028/029

Extracting and assembling a mixed table and field item left six texts and two
leaves. Calling `unsupported` raised `IndexError`.
`projecting/places.py:1137–1152` appends printed figure and field content after
entries or table cells. `:828–832` constructs leaves only for the head, entries
and table. `projecting/support.py:142–145` indexes once per text. An extra
printed field beyond the leaves necessarily overruns them when
`projecting/merging.py:1932` visits that parent. Retained inconsistent answers
are an explicit exhaustion path. A clean figure alone has no such leaf list.

Construct text and source associations together and expose unassigned parts.
Preserve usable children and warnings. Test inconsistent composite answers on
first publication and resume.

### I-34

#### A missing mapping reason hides a missing picture link

**Confirmed with revised severity or scope · P2** · AC-013/019/021

Passing a null path and null reason to both checks returned a schema problem and
a `left_out` routing decision. `proposing/validators.py:420–431` rejects absent
or blank reasons. After exhaustion, `projecting/places.py:515–521` treats any
present entry with null path as left out. `projecting/merging.py:1067,1075` then
exempts the endpoint. The schema warning survives, but the independently
required link gap disappears. This is conditional on a retained invalid mapping.

Reserve intentional exclusion for supported path and reason combinations. Report
invalid mapping and missing association separately. Preserve the exemption for a
valid reason.

### I-35

#### A malformed verbatim value gets full coverage

**Confirmed with revised severity or scope · P2** · AC-017/018/020

A bare string adding `Never` to the requested copied phrase raised a shape issue
yet credited [0,16) with no gap. `projecting/support.py:159–178,587–590` infers
ordinary scalar support without the verbatim constraint. The words do occur in
the output. Coverage does not promise semantic accuracy. The narrower fault is
allowing a failed copy format to acquire inference reserved for ordinary values.

Exclude malformed copy fields from scalar inference. Retain the shape issue and
keep legitimate nonverbatim source overlap working.

### I-36

#### Blank values hide four omissions

**Confirmed · P1** · AC-018/019/020/029

A space with an explicit check-mark fragment received credit for the complete
mark. `projecting/support.py:170,193–207,476–484` also admits a blank string
with a checked qualifier or a valid figure and cell. In contrast the
record-description path at `:428–433` requires actual content. Empty strings are
common placeholders and the schema can allow them without proving
representation.

Validate the attribution's surviving payload before accepting corrections or
granting coverage. Test blank, absent, null, false and zero distinctly. Keep
legitimate blank domain properties.

### I-43

#### Missing signs and percentages can pass coverage

**Confirmed · P1** · AC-018/020

A local probe of digit-only quotes lost the attached ASCII sign, percent and
per-mille without gaps. Unicode minus and a separated percent produced gaps.
Numeric 125 and 12.5 both covered the digits in 1.25.
`projecting/support.py:324,346,525–540` ignores attached punctuation and joins
digit groups. Ordinary punctuation tolerance is deliberate, but losing numeric
sign or scale defeats exact evidence reporting.

Keep significant numeric punctuation discoverable without guessing locale or
validating arithmetic. Check fractions, times and separated signs. Preserve the
accepted normal word comparison.

### I-67

#### Two fragment citations let 10 cover a printed amount of 1010

**Confirmed with revised severity or scope · P2** · AC-018/020

In a local check, returning 10 against 1010 left [2,4) missing with one explicit
occurrence and nothing missing with two.
`projecting/support.py:236,576–590,610–619` reuses the whole scalar separately
for each span. F-003 covered inference without explicit occurrences. The pairing
is possible but contrived, and multiple sources may legitimately corroborate one
value.

Limit matching multiplicity within one printed amount. Keep overlapping or
excess digits visible. Do not prohibit several independent occurrences or
records from supporting a common fact.

### I-80

#### The conflict report sends reviewers to the wrong pages

**Confirmed · P2** · AC-018/021/030

A local probe with headings on pages 1 and 3, amounts on 2 and 4 and explicit
value sources produced conflict pages 1 and 3. Only page 2 got final support,
correctly. `projecting/merging.py:1469–1473,545–548` keeps origins separately
but reports holder citations. `reference/domain-coverage-json.md:97` promises
the places the conflicting value came from. A common heading-plus-table layout
suffices.

Prefer each alternative's validated direct sources in conflict diagnostics and
HTML. Keep the discarded alternative out of final support.

## Local use, advisory checks and reporting

### L-01

#### A local break decision still requires a key

**Confirmed · L** · AC-027 · costs.md:88–91

A local probe with both pages cached and one blank failed with
`MissingApiKeyError`. With a dummy key, one verdict and zero requests.
`pipeline/runner.py:1955,3720` opens the model (`providers/factory.py:136`)
before `verifying/verification.py:1233–1241` separates local cases. A normal
offline step can fail despite zero estimated requests. The blank-page decision
itself agrees with the backlog.

Defer provider initialization until a request is needed. Keep key checks for
nonempty pairs.

### L-02

#### A string can grant permission to exceed the cap

**Invalid or unsupported · —** · Python API · AC-027

The decision function in `api.py:79–98` returned truthy results for the strings
`"false"` and `"0"` in my check, while the two supported booleans behaved
correctly. `costs/budget.py:537–543` uses truthiness. This requires an
out-of-contract argument to a Python function declared boolean. It does not show
an ignored boolean refusal, an implicit default grant or a CLI bypass.

Reject the claim for supported inputs. A strict type check before spending is
worthwhile defensive validation for callers reading environment variables.

### L-03

#### A stray numeric filename duplicates a page

**Confirmed · L** · Loader · AC-028

I added an unindexed numeric alias for `0001.json`. Loaded indexes became
[0,1,1]. `pipeline/runner.py:2200–2224` converts both names to the same integer
and rereads the indexed canonical file twice. This needs a stray file such as a
copied page. It duplicates results without admitting the alias's contents as
trusted data.

Iterate unique canonical page indexes and retain the binding checks. No impact
shown on an untouched folder.

### L-04

#### A missing unselected page hides the run record

**Confirmed with revised severity or scope · L** · Loader · AC-028

I extracted page 1 of three, then ran only page 2. With no breaks or document,
removing page 1 hid the run record but left page 2 loadable.
`pipeline/current.py:464–476,180–204` expands a step directory to all current
pages. This conservatively protects a result that can include old pages and
their review. Missing-file handling is real, with no evidence of lost bytes or
an unnecessary paid rerun.

Explain the missing dependency. Narrow the dependency set only when the record
and its review are independently valid. Avoid publishing a stale completed
record.

### L-05

#### Describe which pages each API returns

**Confirmed · L** · API documentation · AC-028/035

A local probe returned two current pages for `run` and one for `extract` on
selection 2. Development lines 1991–1993 and `python.md:435–443` support
including earlier current pages in the full result and loader. The selected-only
descriptions in `api.py:655,745,1491` contradict the full-run behavior. The
catalogue already withdrew the runtime accusation.

Correct the full-run return documentation, preserving the distinction for
standalone extraction. No runtime change.

### L-06

#### A verifier can erase a heading’s omission reason

**Confirmed · L** · AC-014/029

A local probe with one known heading and a space-only reason passed the omission
model and heading check. `assembling/schemas.py:903` accepts a string.
`assembling/validators.py:1912–1951` checks membership and count.
`assembling/evidence.py:47` forwards the blank. The heading and status survive.
There is no proof of a lost section, but an explanation is specifically
required.

Require a usable reason and retain the prior one when rejecting an invalid
correction. Keep the omitted title available downstream.

### L-07

#### Invalid colour corrections strip valid formatting

**Confirmed · L** · AC-029/030 · styles.py:297–316

A local probe with matching text and `red` passed both
`assembling/validators.py:2147` and `translating/validators.py:144`.
`styles.py:733–751` returned no run for that color-only piece and one for
`#ff0000`. Page extraction already validates the syntax at
`extracting/validators.py:1512`. Only opt-in variant formatting is established
lost.

Apply the same color format check before accepting variant corrections. Preserve
valid runs and keep style interpretation with the model.

### L-08

#### Translation reviews reuse the same ledger request numbers

**Confirmed · L** · AC-025 · costs/schemas.py:139–141

A local probe of a French run with plain versions and translation verification
yielded two verifier rows with the same step, no page, batch 1 and request 1.
`translating/llm.py:179–180` and `assembling/llm.py:1805–1806` allocate separate
targets with identical labels. Each counter starts at zero in
`providers/ledger_model.py:365`. The documented grouping is ambiguous even
without retries. Both charges are present.

Differentiate targets or number the shared group consistently. Preserve every
charge, run ID and historical ledger.

## Saved-run comparisons

### L-09

#### Dot leaders fill 1,444 rows of the coverage report

**Confirmed with revised severity or scope · L** · AC-020/021 · presentation

The county replay produced 1,451 gaps. Exactly 1,444 were single dots on pages
4–5 from 23 entries, 113 on `u-p0002-009.11` alone.
`projecting/support.py:338–356,610–626` intentionally tracks standalone
punctuation and repeated marks. `report/html.py:984–1005` renders the resulting
rows individually. The figure and six cell gaps are present, but buried.
Whitespace explains the difference for attached dots.

Group contiguous leaders in the human report. Retain the underlying positions,
counts and independently actionable symbols. Do not count this as 1,444
extraction defects.

### L-10

#### Six cell links lead to the start of a 450-row table

**Confirmed · L** · AC-021/034 · report navigation

The county replay found six distinct cells in row 250 on page 136 of a 450-row
table starting on page 126 and spanning 21 pages. Probe of `report/html.py:2320`
returned one destination for all six IDs. Line 3350 emits no cell anchor. The
saved IMNCI acceptance table on page 60 separately retained 2, 3, 3, 2 and 2
figure links. Association loss is not demonstrated.

Link to real row and cell anchors in review, coverage and sources. Exercise both
the long table and the illustrated cells.

### L-11

#### A nearby list can trigger a false warning about a heading’s box

**Intentional behavior · —** · AC-029 · reference/extraction-checks.md:145–157

Recalculating IMNCI's saved warning shares matched 81 on 38 pages. A normalized
line centered in the proposed box for 29. Page 2's two headings reproduced 46%
and 33% despite exact in-box matches. `extracting/validators.py:3106–3145`
intentionally restricts competition to text items and assigns by trigram overlap
and distance, as documented. A correct heading line does not guarantee a high
share. This is a genuine risk of false warnings.

Retain as a hint limitation. Candidate improvements include reserving exact
adjacent list matches. Test repeats in different columns and actual
displacements before changing the comparison. Do not make it a blocking check.

### L-12

#### The text check flags table labels that match the PDF

**Confirmed · L** · AC-029 · reference/extraction-checks.md:134

The saved IMNCI check matched 98 warning lines. Twelve had a normalized
whole-line match, eight within the item, six exact after trimming. The cited
labels at page 16 row 2 cell 0 and page 39 row 1 cell 0 were exact in-box
matches. `extracting/validators.py:2123–2139,3015–3026` converts a pooled
shortfall into an assertion that a specific line is absent. These two assertions
are demonstrably false even though the page may contain excess occurrences.

Prefer assigning exact occurrences first or report a count discrepancy without
claiming absence of a particular line. The hint should remain advisory.

### L-13

#### The gap report gives no reason for an ambiguous quote

**Confirmed with revised severity or scope · L** · AC-020/021 · explainability

Replay of the Indic Astra run retained all five heading pointers. Four or five
occurrences each yielded no common position. For entry .1 the starts were 0,
276, 606 and 737. Both [0,9) and [10,11) had `partly_cited`.
`projecting/support.py:304–310` correctly withholds ambiguous credit under
design lines 452–456. `report/html.py:960–1005` does give a gap reason but
cannot distinguish a surviving ambiguous quote from absent evidence.

Keep the arithmetic. Consider displaying the pointer and candidate locations
separately from a genuine omission. This is a useful review aid without a
requirement for a new coverage class.

### L-14

#### The report shows both pages beside a quote from one page

**Intentional behavior · —** · reference/domain-coverage-json.md:66 · AC-021

The handwritten replay gave both pages for all 38 support rows. Comparing
pointers against original pieces put four c0 quotes and the c2 copy on the first
page. In c1 the split was seven first, three second, one crossing. Eight Indic
Gemini quotes also matched one piece alone. `projecting/places.py:665` and
`projecting/support.py:504` record pages of the place as specified.
`report/html.py:2493` labels the column generically.

Retain place pages. A clearer column label or optional per-range location where
unambiguous would help. Neither multi-page metadata nor the crossing quote
establishes a wrong citation.

### L-15

#### The survey profile lists the wrong PDF pages for rotation

**Confirmed · L** · outputs.md:33–36 · AC-034/035

The saved IMNCI report labels ranges 84–87 and 92–93 as pages, and the full
range 0–93. The 94 page files put the 270-degree corrections on viewer pages
85–88 and 93–94. `report/html.py:2350–2374` emits indexes, unlike the card
helper at 2098. The error follows from the index conversion regardless of the
model's choice of orientation.

Convert inclusive endpoints for display in rotation, numbering and direction.
Label raw log indexes and retain the printed-number offset. No change to
rendering angles.

### L-16

#### The report collapses line breaks in table cells and list entries

**Confirmed · L** · AC-034 · report readability

Saved IMNCI page 33's cited cell had 822 characters and 18 line breaks. The
escaped string occurs twice in HTML. Page items contained 815 breaks across 302
cells and four across four entries. `report/html.py:1729,3187,3348` emits
ordinary HTML text. `report/report.css:243` preserves paragraph whitespace only
for this comparison. The standard layout collapses the breaks. The stored text
is intact.

Preserve explicit breaks with wrapping in the list and cell views. Test
displayed boundaries and retain spans and links. Counts refer to source text,
without double-counting the assembled view.

### L-17

#### Clicking a numbered box opens a different item

**Confirmed · L** · outputs.md:68 · pointer navigation

In the saved Astra report, box 2 covers x 71.2–74.7% and y 12.8–14.4%. Later box
4 covers x 55.9–83.4% and y 12.3–17.7%. Both targets are correct.
`report/html.py:1334,1601` and `report/report.css:155–193` position overlapping
anchors with no separate hit order for the labels. The later anchor covers the
smaller rectangle. A poor model box can cause the overlap, while the report
controls navigation.

Give visible numbers independent pointer targets and preserve tab order and
original coordinates. The geometry and stacking establish the risk. The
catalogue's browser pixel sweep was not independently repeated.

### L-18

#### Page reviews can need more images than the estimate allows

**Confirmed with revised severity or scope · L** · AC-027/035 · estimate
documentation

Replaying layout on 3,959 saved boxes yielded 814 sheets for 374 page files. Of
these, 288 pages needed two to five. The unchanged accepted pages 7 and 60 each
had two neighbors and two sheets, hence five images in one review against four
estimated. `costs/budget.py:862–867` follows design line 565.
`extracting/llm.py:427` sends the sheets and `providers/ledger_model.py:286`
counts actual images. This establishes forecast variance, with no demonstrated
guard bypass.

Document the single expected sheet and possible extras in the estimate and
guides (`page-extraction.md:444`, `costs.md:81`). Keep actual counts and the
zero allowance with review off.

### L-19

#### The cost guides misstate how the estimate prices cache writes

**Confirmed · L** · AC-027/035 · costs.md:137 and verifiers.md:269

Both acceptance plans matched every saved fingerprint. With saved answers
omitted in memory, the five photo windows plus reviews priced 221,176 input
tokens as writes. IMNCI applied reads from window 9.
`costs/budget.py:153–166,252,937,1017` separates cold groups and assumes no read
discount for breaks. The photo ledger recorded reads on four projection calls
and all eight break reviews. The CLI already describes the forecast. This is a
guide error.

Align both guides with cold writes, retention and concurrency per group. Keep
the rough schema estimate distinct. Leave charges and saved ledgers alone.
