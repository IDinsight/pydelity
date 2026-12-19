# PDF extraction issues to fix

**19 December 2026 · `tz6/evals` · `0550db990dbffef5b1bc635dd396462bb3a257ca`**

**F-011 remains the only open formal blocker.** Developer owns the
[active recovery](../.standards/STATE.md#recovery). This catalogue also tracks
**86 findings** and **nineteen smaller fixes or clarifications** from
twenty-five follow-up reviews. The [ten resolved findings](#resolved-findings)
are regression checks. This file leaves the formal review and recovery
assignment unchanged.

**Follow-up 25.** Two cost assumptions need clearer explanations. The estimate
[allows one marked image per page review](#l-18-page-reviews-can-need-more-images-than-the-estimate-allows).
Both saved pages that passed review unchanged needed two. The
[guides also misstate cache pricing](#l-19-the-cost-guides-misstate-how-the-estimate-prices-cache-writes).
I found no new major issue or evidence of incorrect charges.

**Follow-up 24.** I confirmed three report limitations in saved runs. The survey
profile gives
[incorrect page numbers for rotation](#l-15-the-survey-profile-lists-the-wrong-pdf-pages-for-rotation).
The HTML
[collapses line breaks](#l-16-the-report-collapses-line-breaks-in-table-cells-and-list-entries)
and
[opens the wrong item from an overlapping box](#l-17-clicking-a-numbered-box-opens-a-different-item).
The saved data retains the rotations, line breaks and destinations. I found no
new major issue.

**Follow-up 23.** I found three limitations using saved answers and local PDFs.
Two [table labels](#l-12-the-text-check-flags-table-labels-that-match-the-pdf)
trigger false warnings. The coverage report leaves reviewers to distinguish
[ambiguous matches](#l-13-the-gap-report-gives-no-reason-for-an-ambiguous-quote)
from omissions and to locate
[quoted text across a page break](#l-14-the-report-shows-both-pages-beside-a-quote-from-one-page).
I found no new major issue.

**Follow-up 22.** Replaying saved answers exposed
[repeated rows for dot leaders](#l-09-dot-leaders-fill-1444-rows-of-the-coverage-report)
and
[cell links that stop at the table](#l-10-six-cell-links-lead-to-the-start-of-a-450-row-table).
The saved IMNCI run also contains
[false box warnings](#l-11-a-nearby-list-can-trigger-a-false-warning-about-a-headings-box).
I reproduced
[reversed instructions](#i-85-a-shared-heading-can-reverse-the-order-of-instructions)
and
[a split value](#i-86-a-split-cell-can-turn-one-value-into-two-despite-an-explicit-join)
only with scripted replies. Earlier entries also include synthetic tests. Their
severity ratings describe potential impact. The tests cannot establish how often
these failures occur in practice.

Start with F-011. Address input loss (I-37, I-40, I-55 and I-63), disclosure and
PDF mix-ups (I-01 through I-04, I-54, I-64, I-65, I-76 and I-77), then unknown
charges and repeated spending (I-05 through I-09, I-59, I-69, I-72 and I-74).
Test I-15, I-23, I-60, I-67, I-68, I-78, I-79, I-81 and I-84 early. They can
reverse a decision, change or omit an amount, attach a picture or payment to the
wrong person or merge distinct products. Check I-70, I-71 and I-83 before
relying on translations or simplified wording.

**Keep PDFs, schemas, configuration files, images and backups outside the output
folder for now.**
[Overwrite can delete inputs](#i-37-overwrite-can-delete-the-active-pdf-or-supplied-schema)
in step folders. Even with overwrite off, a
[generated file can replace a supplied schema](#i-40-a-normal-run-can-overwrite-its-supplied-schema)
at the same path, including `run.json` before the first request. Even a local
measurement can
[delete unrelated files](#i-55-temporary-file-cleanup-deletes-unrelated-files-and-active-inputs)
whose names end in `.tmp-` and 16 lowercase hexadecimal digits.
[Image cleanup](#i-63-image-cleanup-deletes-unrelated-files-with-overwrite-off)
can also delete unrelated JPEGs and PNGs.

| Area                                                                  | Entries                                                                                        | What to protect                                                                                    |
| --------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| [Active recovery](#active-recovery)                                   | F-011                                                                                          | The settings and results visible after an interruption.                                            |
| [Privacy and PDF identity](#privacy-and-pdf-identity)                 | I-01 to I-04, I-54, I-64 to I-65, I-76 to I-77                                                 | Protect hidden content. Tie measurements, uploads and images to the correct PDF.                   |
| [Spending and reuse](#spending-and-reuse)                             | I-05 to I-11, I-44, I-59, I-69, I-72, I-74                                                     | Keep unknown charges visible and prevent repeated or unannounced work.                             |
| [Saved results and reports](#saved-results-and-reports)               | I-12 to I-14, I-37, I-40, I-45, I-55, I-63, I-70 to I-71                                       | Protect inputs and keep pauses, edits, reloads and reports consistent.                             |
| [Forms and assembly](#forms-and-assembly)                             | I-15 to I-21, I-41 to I-42, I-46, I-49 to I-51, I-56 to I-57, I-60 to I-62, I-81 to I-84, I-86 | Preserve fields, tables, pictures, lists, captions, boxes and languages across pages.              |
| [Quotes and corrections](#quotes-and-corrections)                     | I-22 to I-26, I-38, I-47 to I-48, I-52, I-66, I-73, I-78 to I-79                               | Reject unsupported changes and preserve formatting.                                                |
| [Record identity](#record-identity)                                   | I-27 to I-30, I-39, I-53, I-58, I-68, I-75, I-85                                               | Preserve record identity and order across windows and fill required fields.                        |
| [Coverage](#coverage)                                                 | I-31 to I-36, I-43, I-67, I-80                                                                 | Expose missing evidence even when the answer has citations or validation warnings.                 |
| [Smaller fixes and clarifications](#smaller-fixes-and-clarifications) | L-01 to L-19                                                                                   | Offline use, validation, loading, documentation, styles, ledgers, estimates, reports and warnings. |

The I and L numbers are local to this catalogue. The suggested priorities for
the 86 follow-ups are eight critical, 71 high and seven medium. Each checkbox
describes how to verify the fix. For example, “Follow-up 3.2” identifies the
second finding in the third follow-up. AC numbers refer to the
[acceptance criteria](../.standards/docs/scope/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md).
Line numbers refer to `0550db9`. A finding can affect the current requirements
even when the underlying behavior predates this cycle.

## Active recovery

### F-011. An interrupted run shows previous results under new settings

**Open · P1 · Developer · AC-028** ·
[Formal finding and checks Z and AA](../.standards/docs/reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#L1696)
· [Survey reuse](../src/pydelity/pipeline/runner.py#L3894) ·
[Page preparation](../src/pydelity/pipeline/runner.py#L3831) ·
[Publication](../src/pydelity/pipeline/current.py#L384)

Complete a two-page French run. Switch to Spanish on the same PDF, reuse its
survey and cancel `arun` during page preparation. `load()` reports the
interrupted Spanish run alongside the previous French document, domain and
coverage. Changing only neighbor count or styles also exposed earlier pages and
breaks. Supplying a new schema exposed old proposal notes.

- [ ] Test cancellation and a deterministic preparation failure. Withhold
      unchecked results before exposing the changed settings. Validate each
      dependency before restoring it, including language and schema when page
      inputs match. Preserve edits, compatible variants and valid answers.
      Inspect both reload and resume. An unchanged resume should need zero
      requests. F-010 already covers a newly published survey.

## Privacy and PDF identity

### I-01. Covered checkboxes reveal their state with recovery off

**Critical** · Follow-up 2.1 · AC-005 ·
[surveying/probe.py L617](../src/pydelity/surveying/probe.py#L617)

Place an opaque text widget over a checkbox. Two synthetic PDFs with identical
visible pages and opposite hidden states produced different `checked` values in
saved facts and in both extraction and verifier prompts. The overlying text
satisfied the appearance test.

- [ ] Require visible evidence from the checkbox itself. With recovery off, both
      covered cases should expose the same unknown state. A visible checkbox
      should retain its actual state.

### I-02. A replacement PDF can be uploaded under the original identity

**Critical** · Follow-up 2.2 · AC-003, AC-005, AC-028 ·
[providers/uploads.py L494](../src/pydelity/providers/uploads.py#L494)

Replace a one-page PDF with a two-page PDF during spending confirmation. The
provider received the replacement under the first PDF’s digest. Extraction
caught the change later. Restoring the original reused the wrong survey without
a request.

- [ ] Bind permission, upload bytes and cached results to the same verified
      input. Abort before sending changed bytes, or use the original snapshot.
      Restoring the first PDF must never select the replacement’s upload or
      survey.

### I-03. Verbose retries print recovered text

**High** · Follow-up 7.1 · AC-004, AC-005 ·
[utils/check_retries.py L319](../src/pydelity/utils/check_retries.py#L319)

Authorize recovery on a synthetic PDF and force a quote check to fail once.
`--verbose` printed the covered source text to stderr. The retry succeeded and
the final review list was empty. Ordinary CLI output kept the text private.

- [ ] Keep the check, location and attempt number useful in diagnostics while
      withholding recovered values. Test both successful retries and exhausted
      retries with a unique synthetic string.

### I-04. Report images can come from another PDF

**High** · Follow-up 6.2 · AC-028 ·
[report/images.py L129](../src/pydelity/report/images.py#L129) ·
[pipeline/runner.py L3308](../src/pydelity/pipeline/runner.py#L3308)

Swap in a different PDF with the same page count immediately before rendering.
The manifest kept the original digest but cached the replacement’s images.
Restoring the source and running again retained the wrong pages.

- [ ] Render from verified bytes and publish the manifest only for those bytes.
      After a swap and restore, compare every image with a clean render of the
      original. Also test I-02 at upload time.

### I-54. Duplicate settings can enable recovery or remove the spending cap

**High** · Follow-up 15.1 · AC-003, AC-027 ·
[config/loading.py L224](../src/pydelity/config/loading.py#L224) ·
[config/loading.py L426](../src/pydelity/config/loading.py#L426) ·
[pipeline/current.py L578](../src/pydelity/pipeline/current.py#L578)

Give `recover_obscured` twice in the same config file, first `false`, then the
selected PDF’s actual digest. Both JSON and YAML kept only the last value before
validation. Extraction recorded recovery on and wrote to the recovered folder.
Reversing the entries kept recovery off. An explicit Python denial still worked,
and ordinary `load()` returned no recovered pages.

Likewise, `max_cost` of `0.000001` followed by a second `max_cost` of `null` let
four simulated model requests through. The cap alone or last stopped the run
before the first request.

- [ ] Detect duplicate settings while parsing each file. Reject conflicting
      entries in either order before spending or selecting recovered output.
      Test both formats, a single matching grant, a single denial and direct
      overrides of unambiguous settings.

### I-64. Saved measurements can put another PDF’s form value in later requests

**Critical** · Follow-up 17.2 · AC-007, AC-009, AC-028 ·
[Saved facts](../src/pydelity/surveying/facts.py#L470) ·
[PDF probe](../src/pydelity/surveying/probe.py#L1601) ·
[Form evidence](../src/pydelity/extracting/extraction.py#L1413)

Call `measure()` on a one-page PDF 460 points wide. At the start of `probe_pdf`,
swap in a 320-point page with a unique form value and bookmark. Restore the
original as soon as the probe finishes. The saved facts paired the original
digest with the other PDF’s width, value and bookmark. Repeating `measure()` and
calling `load()` kept them.

With the original back in place, the next run included the other form value in
the extractor and verifier requests and in HTML. A box spanning 10% to 90% of
the page width ran from 32 to 288 points instead of 46 to 414. No review issue
appeared. Resume kept the result without another request.

- [ ] Measure the same bytes used to identify the PDF. On a mismatch, withhold
      the conflicting facts and any dependent results. Check the saved facts,
      both requests, boxes and report against a clean run of the original. Keep
      the replacement in place only during measurement so the test also catches
      a swap that ends before upload (I-02) or rendering (I-04).

### I-65. A two-page PDF can finish with only the first page extracted

**High** · Follow-up 17.3 · AC-028 ·
[PDF identity](../src/pydelity/utils/pdf.py#L255) ·
[Page selection](../src/pydelity/pipeline/runner.py#L3628) ·
[Request sizing](../src/pydelity/extracting/extraction.py#L1760)

Run without a page filter. Replace a one-page PDF with a two-page PDF after the
page count returns and before hashing starts. Leave the replacement in place.
The run recorded its digest with the old count. Measurement and report rendering
saw both pages. Extraction and assembly processed only page one. The run
completed with no warning, review issue or reported coverage gap. `load()` still
showed one extracted page.

With the two-page PDF held steady, the same projection citing only page one
raised `section_uncited` for the omitted text on page two. Reversing the swap
from two pages to one raised `IndexError` during request sizing before any
request.

- [ ] Take the size, page count and digest from one stable copy. Check the count
      against measured pages before planning requests. For either swap, process
      one consistent PDF or stop clearly before spending. Check that an explicit
      one-page selection still limits extraction.

### I-76. A missing index can send the previous PDF’s schema to a new provider

**High** · Follow-up 20.1 · AC-017, AC-028 ·
[Proposal comparison](../docs/src/content/docs/guides/domain-schema.md#L252) ·
[Missing index](../src/pydelity/pipeline/current.py#L115) ·
[Known proposals](../src/pydelity/proposing/domain_schema.py#L810) ·
[Schema selection](../src/pydelity/proposing/domain_schema.py#L1522)

Finish PDF A with a generated field `alpha`. Leave `schema_proposed.json` and
every answer in `schema/` untouched. Remove only `current.json` from the test
folder and run PDF B there without supplying a schema. The new index hid the
saved proposal from the comparison. The run classified A’s file as `edited`,
skipped the proposer and sent `alpha` to B’s mapper and projector, even when the
provider changed. It returned `{"alpha":"Second"}` without a warning or review
issue. Reload and resume kept it.

With the index intact, the same switch raised `other_pdf_in_folder`, proposed
`beta` and kept `alpha` out of B’s requests. That is the resolved F-001 case. A
real edit to `user_name` survived with or without the index.

- [ ] Recognize a saved generated proposal when the index is missing. If its
      origin cannot be established, preserve the file and require an explicit
      schema choice before sending or replacing it. Check B’s actual requests,
      the recorded source and the result. Keep genuine edits and honor an
      explicitly supplied schema.

### I-77. Survey retries, break checks and assembly can send the wrong PDF

**Critical** · Follow-up 20.2 · AC-023, AC-028 ·
[Verified snapshot](../src/pydelity/extracting/rendering.py#L113) ·
[Survey ranges](../src/pydelity/surveying/survey.py#L855) ·
[Page breaks](../src/pydelity/verifying/verification.py#L493) ·
[Assembly](../src/pydelity/assembling/assembly.py#L530)

Give PDFs A and B two pages each with matching sizes and distinct labels. Keep A
in place for the initial upload. At just one of the three steps below, put B at
A’s path while `PdfWorker` opens the file. Restore A immediately after the open.
These workers open the path without checking the expected digest.

- Make the full survey or its verifier exceed the context limit. The first
  upload contained A. Both one-page uploads cut for the retry contained B.
  Reload showed A’s digest and repeating the survey made no request.
- Continue one paragraph across the break and enable page-break and assembly
  verification. Swap only at the break. Both break requests received B’s page
  images. Extraction and assembly received A’s.
- Swap only at assembly. The break judgments received A. The joiner and its
  verifier received B. In both image tests, the run, break and document kept A’s
  digest without a warning or review issue. Resume made no new request.

- [ ] Use bytes verified against A’s digest for every cut and render. Compare
      the uploaded pages and request images with clean copies of both PDFs. Send
      only A or stop before sending B, as page preparation and extraction
      already do on a mismatch. Check reuse after restoring A. I-02 covers the
      initial upload, I-04 the report and I-64 the measurements.

## Spending and reuse

### I-05. A damaged last ledger entry can defeat the spending limit

**High** · Follow-up 1.1 · AC-025, AC-027 ·
[costs/ledger.py L65](../src/pydelity/costs/ledger.py#L65) ·
[costs/budget.py L512](../src/pydelity/costs/budget.py#L512)

Truncate the final `cost.jsonl` entry after USD 5.0006 of simulated prior spend.
With `max_cost=1`, another request went through and the next append discarded
the damaged entry. Complete rows, including one missing just its newline,
stopped the run correctly.

- [ ] Treat uncertain prior spend as unknown through estimation, reservation,
      append and reload. Without an explicit allowance, send no further request.
      Preserve valid rows and evidence of unresolved cost.

### I-06. A positive token total can be recorded as free

**High** · Follow-up 10.1 · AC-025, AC-027 ·
[providers/ledger_model.py L514](../src/pydelity/providers/ledger_model.py#L514)
· [costs/pricing.py L111](../src/pydelity/costs/pricing.py#L111) ·
[costs/budget.py L512](../src/pydelity/costs/budget.py#L512)

Set `max_cost=10` and give each of four simulated Gemini responses a final
`totalTokenCount` of 3,600 without the input/output split. The SDK marked usage
as reported but supplied zero input and output counts. The capped run continued
through 14,400 tokens and recorded USD 0.00 without a warning. The HTML survey
report also showed USD 0.00. Omitting usage entirely stopped it after one
response.

- [ ] Preserve a signal for an incomplete breakdown before the SDK loses it.
      Mark an indeterminate cost as unknown and apply the budget decision. Check
      total-only, total plus input, complete counts, missing usage and explicit
      zeros separately.

### I-07. A tiled fill can trap extraction in a paid pause loop

**High** · Follow-up 2.3 · AC-007, AC-027, AC-028 ·
[extracting/replay.py L306](../src/pydelity/extracting/replay.py#L306) ·
[extracting/extraction.py L989](../src/pydelity/extracting/extraction.py#L989)

Enable recovery on a one-page synthetic PDF with a tiled fill. Supplement
rendering failed at all four rotations. Four resumes repeated the same
extraction and never reached assembly. Simulated cumulative spend rose from USD
0.024 to USD 0.120. Removing the fill allowed completion.

- [ ] Handle the reproducible render failure before repeating paid work.
      Continue with valid visible evidence when allowed, or stop with an
      actionable error. An unchanged resume must make progress or avoid the
      identical call. Never treat a failed supplement as verified.

### I-08. A failed verifier save forces a second request for the original answer

**High** · Follow-up 1.2 · AC-027, AC-028 ·
[pipeline/current.py L388](../src/pydelity/pipeline/current.py#L388)

Enable review of a cached answer and fail the replacement write. The original
bytes survived, but `current.json` lost the entry. Resume repeated the original
request in page breaks, assembly, translation, schema and projection.

- [ ] Keep a recoverable identity for the intact answer. After validating it,
      request only the outstanding review. Test failures on either side of
      replacement, and ensure that a changed or damaged answer stays hidden.

### I-09. Declining a proposed change discards reusable work

**High** · Follow-up 6.1 · AC-027, AC-028 ·
[pipeline/runner.py L1731](../src/pydelity/pipeline/runner.py#L1731) ·
[pipeline/current.py L923](../src/pydelity/pipeline/current.py#L923)

Complete a two-page run, enable extraction verification and decline the spend,
or let `max_cost` stop it. No request was sent and the files were unchanged.
Returning to the original settings still repeated both extractions and the
page-break judgment.

Follow-up 18 confirmed this for a survey too. Complete a two-page run with
survey verification on. Change only the survey instructions and stop the run
with `max_cost=0.000001`. The [runner](../src/pydelity/pipeline/runner.py#L3902)
withdrew the survey before checking the budget. No model request went out.
Restoring the original settings repeated the survey and its review even though
the saved survey bytes and original inputs still matched. Include both calls in
the reuse check.

- [ ] Preserve valid candidates across a declined or blocked plan. With the
      original settings restored, the estimate and actual request count must
      both be zero. Keep stale results hidden under the proposed settings.

### I-10. A correction can add paid work after confirmation

**High** · Follow-up 3.4 · AC-023, AC-027 ·
[pipeline/runner.py L3031](../src/pydelity/pipeline/runner.py#L3031) ·
[pipeline/runner.py L2933](../src/pydelity/pipeline/runner.py#L2933)

A schema review changed the answer and triggered an OpenAI projection previously
shown as reused at zero cost. Without that provider key the run failed after the
review. In a separate translation review the advertised maximum was two requests
and execution sent three.

- [ ] Test both corrections. Account for conditional work or update the
      confirmation before sending newly required requests. Check required keys
      when the plan changes. Keep the no-correction reuse path and the
      independent `max_cost` check.

### I-11. A page-break disagreement exceeds the confirmed request count

**High** · Follow-up 6.3 · AC-027 ·
[pipeline/runner.py L1971](../src/pydelity/pipeline/runner.py#L1971) ·
[pipeline/runner.py L739](../src/pydelity/pipeline/runner.py#L739)

With retries disabled, enable only page-break verification on saved work. The
estimate and confirmation allowed one request. A disagreement led to three,
including two assembly calls marked as reused. A separate USD 0.01 cap stopped
the extra work.

- [ ] Exercise both agreement and disagreement. Include the possible decision
      and join work in the stated maximum or renew confirmation before it
      starts. An unchanged agreement should retain assembly reuse.

### I-44. Mapping a running header can double the confirmed projection requests

**High** · Follow-up 13.1 · AC-027 ·
[Before mapping](../src/pydelity/projecting/projection.py#L1410) ·
[After mapping](../src/pydelity/projecting/projection.py#L1172) ·
[pipeline/runner.py L972](../src/pydelity/pipeline/runner.py#L972)

Save a document with the running header `Town Gazette` above one section. Supply
a schema, disable pauses and set schema and projection retries to zero. Map the
header to the title in `parts`. The estimate and confirmation allowed one
projection request. Execution sent two, one for the header before the first
heading and one for the section. With projection verification on, two became
four. No correction or disagreement was involved.

- [ ] Include possible page furniture in the request count or update the
      confirmation after mapping and before projection. Leaving the header
      unmapped used one window. Pausing after mapping gave exact counts of two
      or four on the next run. Unchanged resumes sent no requests.

### I-59. Losing a complete ledger row makes prior spend disappear

**High** · Follow-up 16.1 · AC-025, AC-027, AC-028 ·
[Run and ledger files](../docs/src/content/docs/guides/reruns.md#L276) ·
[costs/ledger.py L142](../src/pydelity/costs/ledger.py#L142) ·
[pipeline/runner.py L3230](../src/pydelity/pipeline/runner.py#L3230) ·
[pipeline/runner.py L1659](../src/pydelity/pipeline/runner.py#L1659) ·
[costs/budget.py L512](../src/pydelity/costs/budget.py#L512)

Run one page through the OpenAI double with `gpt-6.2-astra`, pauses and plain
text off, and both input and output priced at USD 5,000 per million tokens for
this test. Four simulated USD 18 charges gave USD 72. In a disposable copy of
the results, remove the entire last line of `cost.jsonl`. Every remaining line
parses. I-05 covers a damaged line.

`run.json` and HTML still showed USD 72. `load()` returned USD 54 and zero
projection requests. With the ledger missing or empty it reported no spend.
Change the projection instructions, lower both price overrides to USD 0.01 per
million tokens and set `max_cost=63`. In all three cases the estimate was under
the cap and the projector ran again without warning. The intact ledger stopped
the run before any request.

- [ ] Compare the ledger with the last confirmed spend and request counts before
      replacing the run record. Surface unexplained shortfalls on load and
      estimate, and require a spending decision when prior cost is uncertain.
      Test missing and empty files, a shorter valid ledger, a fresh folder and
      legitimate later appends.

### I-69. Refreshing identical local measurements repeats a paid survey

**High** · Follow-up 18.3 · AC-027, AC-028 ·
[Measurement](../src/pydelity/surveying/facts.py#L482) ·
[Survey dependency](../src/pydelity/pipeline/current.py#L152) ·
[Replacement](../src/pydelity/pipeline/current.py#L388) ·
[Survey inputs](../src/pydelity/surveying/survey.py#L1717)

Complete a two-page run with survey verification on. Call
`measure(pdf, output_dir="out", overwrite=True)` on the same PDF and folder. The
facts changed only in `measured_at`. The saved survey was byte-for-byte intact,
but replacing the facts removed the survey from `current.json`. Reload hid the
survey, both pages and the domain. The estimate for an ordinary resume rose from
zero. The run repeated the survey and verifier requests with identical survey
inputs.

Deleting just `pdf_facts.json` in a disposable copy and regenerating it with
ordinary `measure()` had the same effect. No overwrite was requested on that
path.

- [ ] Revalidate the saved survey and its review against the regenerated
      evidence before paying again. Expect zero requests and a zero estimate
      after an identical refresh, as with a cached measurement. Keep changed
      evidence and damaged answers out of reuse. Changing the survey
      instructions should still request a new survey and review.

### I-72. Five continuations across one page break exceed the confirmed request count

**High** · Follow-up 19.1 · AC-027 ·
[Request limit](../docs/src/content/docs/guides/costs.md#L75) ·
[Early estimate](../src/pydelity/assembling/assembly.py#L3353) ·
[Request count](../src/pydelity/costs/budget.py#L784) ·
[Chain grouping](../src/pydelity/assembling/chains.py#L3625) ·
[Confirmation](../src/pydelity/pipeline/runner.py#L913)

Start with two pages, no headings and five independent passages. In one break
verdict, continue each passage into its counterpart on the second page with
`continue_text`. Turn off pauses, plain text and check retries. Enable only
assembly verification. Both `estimate()` and the single spending confirmation
showed up to four assembly requests and ten overall. The run sent five joiner
requests and five reviews, sixteen requests overall. All five joins passed.

The early count allows one chain per break plus an outline. Assembly already
knows there are five chains when it starts, but skips confirmation because the
run has an estimate. With verification off, the run sent five assembly requests
against a maximum of two. I-11 involves a disagreement between judgments. Here
the break had a single judgment.

- [ ] Account for independent chains when reporting a maximum. If the plan grows
      beyond the confirmed count, show the revised estimate before the extra
      work and honor a refusal. With the verdict saved first, both the estimate
      and confirmation already counted all ten assembly requests with
      verification on. Keep the single-chain case working.

### I-74. A failed ledger write leaves a returned charge out of the next budget

**High** · Follow-up 19.3 · AC-025, AC-027, AC-028 ·
[Returned charge](../src/pydelity/providers/ledger_model.py#L541) ·
[Write and sync](../src/pydelity/costs/ledger.py#L115) ·
[Run totals](../src/pydelity/pipeline/runner.py#L3256) ·
[Estimate](../src/pydelity/pipeline/runner.py#L1652) ·
[Reservation](../src/pydelity/costs/budget.py#L512)

Price input and output at USD 5,000 per million tokens for this test. The survey
and extraction each returned a simulated USD 18 charge. Raise `OSError(ENOSPC)`
just before appending the extraction entry. The run failed, but the ledger and
failed run record counted only USD 18. Neither a damaged line (I-05) nor a later
deletion (I-59) was involved.

Restore writes, lower both rates to USD 0.01 per million and resume with
`max_cost=27`. The estimate reported USD 18 spent, zero unpriced requests and no
warning. Extraction, schema and projection all ran despite USD 36 in prior
charges. Raising the same error immediately after the append kept both charges
and stopped the resume before any request.

- [ ] Keep a durable indication of unsettled requests until their charges are
      recorded. Surface uncertainty on reload and estimate. Require an explicit
      budget decision before spending again. Test failures before and after the
      write so a completed entry counts exactly once.

## Saved results and reports

### I-12. A paused run shows a judgment from the old page-break settings

**High** · Follow-up 1.4 · AC-028 ·
[pipeline/runner.py L2048](../src/pydelity/pipeline/runner.py#L2048) ·
[verifying/verification.py L235](../src/pydelity/verifying/verification.py#L235)

In a three-page run, change the page-break model or instructions and pause
before the break is judged again. `load()` returned the old judgment even though
the next estimate and resume rejected it. The page hashes and survey hints still
matched.

- [ ] Use the same effective break inputs for loading, estimating and executing.
      Before a new judgment, hide the obsolete break and affected results. Keep
      breaks whose inputs match.

### I-13. An old HTML report survives a change of PDF

**Medium** · Follow-up 1.5 · AC-004, AC-028 ·
[pipeline/current.py L118](../src/pydelity/pipeline/current.py#L118) ·
[pipeline/current.py L547](../src/pydelity/pipeline/current.py#L547) ·
[pipeline/runner.py L4187](../src/pydelity/pipeline/runner.py#L4187)

Generate a report for PDF A. Reuse its folder for PDF B through standalone
measurement or survey. A’s `report.html` remained directly readable. A failed
replacement report write during a full run produced the same result.

- [ ] Withdraw the previous HTML when the folder changes identity, even if the
      step produces no report. After failed regeneration, opening the usual path
      must never show A as B. Test successful regeneration as well.

### I-14. A schema edit during a run leaves the domain and report out of date

**High** · Follow-up 9.2 · AC-017, AC-028 ·
[proposing/domain_schema.py L1365](../src/pydelity/proposing/domain_schema.py#L1365)
· [pipeline/runner.py L2980](../src/pydelity/pipeline/runner.py#L2980)

Rename `text` to `heading` after mapping answers and before projection starts.
The edit survived. The call completed with no warning and returned and saved
`text`. HTML showed the old schema, immediate reload hid the domain, and resume
needed two requests to produce `heading`.

- [ ] Compare canonical schema content before projection and before publication.
      Replan or stop safely on a substantive edit. Preserve the edit and keep
      the return value, files, report and `load()` consistent. Whitespace and
      key order alone must preserve reuse.

### I-37. Overwrite can delete the active PDF or supplied schema

**Critical** · Follow-up 11.1 · AC-017, AC-028 ·
[utils/answers.py L90](../src/pydelity/utils/answers.py#L90) ·
[assembling/assembly.py L3245](../src/pydelity/assembling/assembly.py#L3245) ·
[translating/translation.py L2060](../src/pydelity/translating/translation.py#L2060)
·
[proposing/domain_schema.py L778](../src/pydelity/proposing/domain_schema.py#L778)
·
[projecting/projection.py L1093](../src/pydelity/projecting/projection.py#L1093)

Use disposable copies only. Put `source.pdf` in `out/schema/` and run with
`output_dir="out"`, `pause=False` and `overwrite=True`. The run read the PDF,
deleted it when clearing the folder and completed without a warning. This also
happened in `out/projection/` and in `out/assembly/` with plain text on.

A [supplied schema](../docs/src/content/docs/guides/domain-schema.md#L296) at
`out/schema/mine.json` also disappeared. Moving it to each of the other
[answer folders](../docs/src/content/docs/guides/reruns.md#L222) reproduced the
loss whenever that step made a request. The run used the schema already in
memory. The next run raised `ConfigError` before its first request. The pipeline
accepts active inputs in folders it plans to empty.

Follow-up 15 also reproduced this with the run’s own configuration. Set
`output_dir` to `..` and enable overwrite in `out/schema/run.yaml`. Running from
that file deleted it during schema work. The first run completed and the same
call then raised `ConfigError`. Include the
[configuration path](../src/pydelity/config/loading.py#L344) in the overlap
check.

- [ ] Detect the overlap before any request. Reject the conflicting paths
      clearly or protect the inputs throughout cleanup. Check both files byte
      for byte, including with translation enabled. Keep ordinary regeneration
      working. Inputs outside these folders and runs without overwrite already
      preserved the files.

### I-40. A normal run can overwrite its supplied schema

**Critical** · Follow-up 12.1 · AC-017, AC-028 ·
[Supplied schemas](../docs/src/content/docs/guides/domain-schema.md#L296) ·
[pipeline/runner.py L4649](../src/pydelity/pipeline/runner.py#L4649) ·
[pipeline/runner.py L4662](../src/pydelity/pipeline/runner.py#L4662) ·
[proposing/domain_schema.py L1372](../src/pydelity/proposing/domain_schema.py#L1372)
· [projecting/projection.py L892](../src/pydelity/projecting/projection.py#L892)

Use a disposable schema at `out/domain.json`. Set `output_dir="out"`,
`schema="out/domain.json"` and `pause=False`. Leave overwrite off. The run read
the schema into memory, replaced the file with the domain and completed without
warning. The next run raised `ConfigError` before its first request.

The same happened with `document.json`, `domain_coverage.json`,
`schema_notes.json` and `run.json`. The last path lost the schema even when
`max_cost` stopped the run before any model request. I-37 covers cleanup of
answer folders. These losses come from writing the results themselves.

Follow-up 15 confirmed two more inputs at risk. With a disposable JSON
configuration at `out/run.json` and `output_dir` set to `.`, both a complete run
and a budget stop replaced the configuration. Repeating either call raised
`ConfigError`. A configuration at `out/config.json` survived. The
[PDF reader](../src/pydelity/utils/pdf.py#L255) also accepted PDF bytes saved as
`out/domain.json`. The run completed and replaced that PDF with the domain. Test
the config and PDF paths alongside the supplied schema.

- [ ] Check for an input sharing a destination path before the first write.
      Reject the conflict clearly, preserve the file byte for byte and send no
      request. Test normal, paused and budget-stopped runs. Supplying
      `out/mine.json` or `out/schema_proposed.json` already preserved it and
      allowed a free resume.

### I-45. Reload accepts a schema edit that blocks both estimate and run

**Medium** · Follow-up 13.2 · AC-017, AC-028 ·
[pipeline/current.py L190](../src/pydelity/pipeline/current.py#L190) ·
[pipeline/current.py L484](../src/pydelity/pipeline/current.py#L484) ·
[proposing/validators.py L862](../src/pydelity/proposing/validators.py#L862) ·
[proposing/domain_schema.py L1522](../src/pydelity/proposing/domain_schema.py#L1522)

After a completed run, insert a second definition of `text` in
`schema_proposed.json` under `properties`, keeping the original definition last.
`load()` returned the completed record, notes, domain and coverage. Its JSON
reader kept the last value. Both `estimate()` and `run()` rejected the duplicate
before any request. Saving the original JSON as UTF-16 produced the same
disagreement.

- [ ] Apply the same encoding and duplicate-name checks before comparing
      canonical schema content on every path. Preserve the edit and withhold
      dependent results for invalid input. A real rename already hid them.
      Reordering keys or restoring the original UTF-8 file allowed free reuse.

### I-55. Temporary file cleanup deletes unrelated files and active inputs

**Critical** · Follow-up 15.2 · AC-017, AC-028 ·
[utils/files.py L30](../src/pydelity/utils/files.py#L30) ·
[utils/files.py L139](../src/pydelity/utils/files.py#L139) ·
[pipeline/runner.py L2954](../src/pydelity/pipeline/runner.py#L2954) ·
[pipeline/runner.py L4648](../src/pydelity/pipeline/runner.py#L4648) ·
[extracting/extraction.py L1316](../src/pydelity/extracting/extraction.py#L1316)

Use disposable files. Put `backup.tmp-0123456789abcdef` in `out/` and
`out/report/pages/`. Even with overwrite off, `measure()` and a budget-stopped
`run()` deleted both files without a model request. A full run also deleted
copies in `out/pages/` and `out/figures/`. The cleanup checks only the suffix.
No step writes a result named `backup`.

With the same suffix on the active PDF or supplied schema in `out/`, startup
deleted the input before reading it again. Both runs failed before a request.
Neither file shared a result path. I-37 covers a separate cleanup that requires
overwrite.

- [ ] Limit cleanup to temporary files for known outputs in each folder and
      protect active inputs. Check bytes after measurement, a budget stop and a
      full run. Keep removing a genuine `pdf_survey.json.tmp-0123456789abcdef`
      left by an interrupted write. The unrelated files survived `estimate()`.

### I-63. Image cleanup deletes unrelated files with overwrite off

**Critical** · Follow-up 17.1 · AC-028 ·
[Report pages](../src/pydelity/report/images.py#L122) ·
[Figure crops](../src/pydelity/extracting/extraction.py#L1216)

Use disposable copies. Put a photo at `out/report/pages/photo.jpg` and a PNG at
`out/figures/p0000-personal.png`. Run a one-page PDF without figures into `out/`
with overwrite off. The run completed without warning and deleted both images.
Without a matching manifest the renderer removes every `*.jpg` in the page
folder. Saving page zero removes every `p0000-*.png` it did not just write.

The photo also disappeared on a survey pause, a budget stop and a resume after
removing only `out/report/manifest.json`. That resume made zero requests.
Changing just the extraction instructions deleted only the PNG. When the active
PDF itself occupied either image path, the run accepted the PDF bytes, deleted
the input and completed. That left the next run unable to open it.

- [ ] Delete only obsolete images known to belong to the run. Protect active
      inputs before cleanup. Check both files byte for byte across these exits
      and verify that genuinely obsolete crops are still cleared. An unchanged
      resume with an intact manifest already kept both files.

### I-70. Assembly keeps a disputed translation and drops its warning

**High** · Follow-up 18.4 · AC-028, AC-029, AC-030 ·
[Uncorrected verdicts](../docs/src/content/docs/guides/verifiers.md#L217) ·
[Retained translations](../src/pydelity/assembling/assembly.py#L1423) ·
[Assembly publication](../src/pydelity/pipeline/runner.py#L3204) ·
[Review filtering](../src/pydelity/translating/translation.py#L1876)

Translate the heading `Not approved` as `Approuvé`. Have the verifier flag the
missing negation without supplying a correction. The completed run showed the
problem. Change only assembly instructions and pause after the new outline. The
document kept `Approuvé` and `verified: true` with an empty translation answer
list. The warning disappeared from the document, run review and HTML. Reload
agreed. Resuming with French still selected restored the warning without another
request.

Omit `translate_to` while changing assembly instructions and run through
projection. The domain still carried `Approuvé` on the copied title. The warning
stayed missing even after a second completed run. Disabling translation alone
left the warning intact.

- [ ] Keep unresolved problems attached to each retained translation when
      rebuilding assembly, including at a pause and after standalone assembly.
      Check the affected text and issue together through reload and resume.
      Changing the translation instructions already withheld both at the pause.

### I-71. Turning off simplified text hides warnings about retained wording

**High** · Follow-up 18.5 · AC-028, AC-029, AC-030 ·
[Retention rule](../docs/src/content/docs/guides/reruns.md#L109) ·
[Source text](../src/pydelity/assembling/assembly.py#L440) ·
[Translation](../src/pydelity/translating/translation.py#L252) ·
[Review records](../src/pydelity/translating/translation.py#L606)

Enable plain text and both assembly and translation verification. Translate
`Not approved` correctly as `Non approuvé`. Have the simplifiers give `Approved`
and `Approuvé`. Flag the missing negation in each review and supply no
correction. Both problems appeared in the first run.

Change only `plain_text` to `False`. The domain kept both simplified strings.
The document dropped both plain answer records, and the review list and HTML
lost both warnings. Switching plain text back on restored both issues. Neither
change made a request. The source warning also disappeared in a run that never
requested translation.

- [ ] Retain the review evidence for each simplified version that remains
      visible. Check the original, translation and both simplified strings, with
      the two verifier issues in the run, reload and HTML. Keep free reuse and
      avoid carrying warnings over to replacement wording.

## Forms and assembly

### I-15. A signature can turn into a checked approval

**High** · Follow-up 5.1 · AC-016, AC-029 ·
[extracting/schemas.py L144](../src/pydelity/extracting/schemas.py#L144) ·
[extracting/validators.py L1213](../src/pydelity/extracting/validators.py#L1213)

Let the verifier add `checked: true` to a signature. Six extraction checks
passed, projection emitted `approved: true` and coverage reported no gap. A
signature with choice options also survived review and resume.

- [ ] Validate fields against their declared type before accepting originals or
      corrections. Keep checked states on checkboxes and radio buttons, and
      options on choice fields. Reject both signature corrections while
      preserving valid signatures and both checkbox states.

### I-16. Boolean coordinates silently move a picture to another cell

**High** · Follow-up 4.3 · AC-012, AC-013, AC-029 ·
[extracting/schemas.py L180](../src/pydelity/extracting/schemas.py#L180) ·
[extracting/validators.py L983](../src/pydelity/extracting/validators.py#L983)

Replace a valid figure location with `row: false, cell: true`. All three
provider doubles accepted the correction as row 0, cell 1. The wrong association
reached projection, received full credit and survived resume.

- [ ] Require actual integers for listed row and cell positions, then check
      bounds. Reject the correction and retain the original association. Verify
      that numeric 0 and 1 remain valid on all three paths.

### I-17. An invalid table span replaces a valid assembly

**High** · Follow-up 5.2 · AC-010, AC-013, AC-029 ·
[assembling/validators.py L1769](../src/pydelity/assembling/validators.py#L1769)
·
[extracting/validators.py L1561](../src/pydelity/extracting/validators.py#L1561)

Have the assembly verifier change an illustrated cell to span zero columns or
extend beyond the final row. Both corrections passed and reached projection
without a warning. A nonexistent source was rejected in the control.

- [ ] Check the resulting grid, including positive dimensions and row bounds,
      before accepting a correction. Retain the valid table and figure
      association on failure. Exercise valid merged cells as well.

### I-18. An invalid repeated-header count crashes every resume

**High** · Follow-up 4.4 · AC-028, AC-029, AC-030 ·
[assembling/chains.py L2069](../src/pydelity/assembling/chains.py#L2069)

Give a short continued table `repeated_header_rows: -2`. Checks rejected the
answer three times, but assembly used the negative count as a row index. The
saved decision caused the same local crash on every resume with no new request.

- [ ] Guard the join even when retries are exhausted or the answer comes from
      disk. Preserve the separate tables and review issue when the count is
      invalid. Check zero, valid headers and out-of-range counts.

### I-19. Dropping a repeated label also drops its new picture link

**High** · Follow-up 3.1 · AC-012, AC-013, AC-019 ·
[assembling/chains.py L3481](../src/pydelity/assembling/chains.py#L3481)

Continue a row on page two, repeating a label such as `Paper` and adding a
picture to that cell. Assembly kept the figure but lost its cell association.
All checks passed and coverage saw no missing link. Moving the picture to the
adjacent continued cell exposed the omission.

- [ ] Track the picture independently of the repeated text. Map it once to the
      surviving cell when supported, otherwise expose the unresolved
      association. Check the assembled table, projection evidence and coverage.

### I-20. A caption joined across pages loses later targets

**High** · Follow-up 9.1 · AC-030 ·
[assembling/chains.py L3811](../src/pydelity/assembling/chains.py#L3811)

Give each of two caption fragments a local reference to a different figure. Both
page files were correct. Joining kept only the first target, so proposal,
mapping, projection and their verifiers saw an incomplete list. The run reported
no gaps.

- [ ] Resolve `caption_of` from every contributing piece and explicit cross-page
      links. Keep both figures in reading order and deduplicate references to
      the same assembled unit. Check separate and joined captions.

### I-21. A continued box inherits the first page’s parent everywhere

**High** · Follow-up 8.1 · AC-015, AC-017, AC-020 ·
[assembling/chains.py L3895](../src/pydelity/assembling/chains.py#L3895) ·
[projecting/places.py L286](../src/pydelity/projecting/places.py#L286)

Continue a box whose enclosing box changes on page two. Mapping through the
second parent silently excluded `Amount due 123` and returned `{}`. Reversing
the arrangement included text outside the intended parent. Direct mapping or
removing the continuation restored the expected result.

- [ ] Preserve per-piece containment through schema placement and projection.
      Check both directions of change and a parent that genuinely continues.
      Keep physical nesting independent of the outline.

### I-41. The repeat check misses a changed checkbox state

**High** · Follow-up 12.2 · AC-016, AC-018, AC-020, AC-029 ·
[verifying/schemas.py L292](../src/pydelity/verifying/schemas.py#L292) ·
[verifying/validators.py L2964](../src/pydelity/verifying/validators.py#L2964) ·
[assembling/chains.py L1902](../src/pydelity/assembling/chains.py#L1902) ·
[assembling/assembly.py L1547](../src/pydelity/assembling/assembly.py#L1547)

Put a checked `Consent` box before a sentence on page one and an unchecked one
before its continuation on page two. Have both break judgments list the second
box in `repeated_items`. All nine checks passed. The page files kept both
states, but assembly listed the second field only in `left_out`. The domain
returned `true` with no warning or coverage gap. Resume reused it.

The check looks only at `item.text`. In separate runs it also skipped a new
field, list, table and figure with no counterpart on page one. Removing the
repeat claim kept each unit. For the checkbox, the same projection then exposed
the missing prompt and `false` state.

- [ ] Check a claimed repeat against the content its item kind actually stores.
      Surface unsupported omissions before they hide evidence. Exercise the
      opposite states, new structured items, a nonmatching text item that
      already triggers a retry and a genuine repeated title.

### I-42. Joined text skips translation when only its first part matches

**High** · Follow-up 12.3 · AC-030, AC-031 ·
[assembling/chains.py L1422](../src/pydelity/assembling/chains.py#L1422) ·
[translating/translation.py L841](../src/pydelity/translating/translation.py#L841)
·
[translating/translation.py L1241](../src/pydelity/translating/translation.py#L1241)
·
[translating/translation.py L1560](../src/pydelity/translating/translation.py#L1560)

Join `Le paiement est exigible` (`fr`) with `within ten days.` (`en`) across a
page break. Request French with translation verification enabled. Assembly
assigned the first source’s language to the entire sentence. The run skipped
both translator and verifier, then copied the mixed sentence into the French
translation in the document and domain. Resume reused it without warning.

Joining `sr-Latn` with `sr-Cyrl` for a `sr-Latn` target also left the second
half in Cyrillic. Requesting English or German for the French and English
sentence sent the joined text for translation and verification.

- [ ] Copy a join as its own translation only when every contributing text
      matches the target language and script. Send mixed or uncertain joins
      intact and verify the saved translation on reload. Preserve the free copy
      for compatible tags such as `fr` and `fr-CA`.

### I-46. The form check misses a reversed radio selection

**Medium** · Follow-up 13.3 · AC-016, AC-029 ·
[surveying/schemas.py L153](../src/pydelity/surveying/schemas.py#L153) ·
[extracting/validators.py L966](../src/pydelity/extracting/validators.py#L966) ·
[extracting/validators.py L2614](../src/pydelity/extracting/validators.py#L2614)

Create two radio buttons named `choice` in separate boxes. The PDF shows
`Reject` selected and `Approve` clear. The measured states and boxes were
correct. Swap only the extracted states, keeping both labels and boxes fixed.
The document now selected `Approve`. The `form_fields` hint showed no difference
and review was empty. The check sorts each group's states, so it only detects a
change in the count. Calling both buttons checkboxes also went unflagged.

- [ ] Match repeated names by unambiguous widget and item locations, then
      compare type and known state. Report discrepancies as hints without
      forcing retries or overriding the model. Verify the correct selection
      stays quiet and clearing both buttons still raises a hint.

### I-49. A repeated table header can hide a reversed selection

**High** · Follow-up 14.1 · AC-010, AC-011, AC-019, AC-020, AC-029 ·
[Header comparison](../src/pydelity/verifying/validators.py#L1618) ·
[Row text](../src/pydelity/verifying/validators.py#L3054) ·
[Normalization](../src/pydelity/extracting/text_layer.py#L783) ·
[Omitted rows](../src/pydelity/assembling/chains.py#L2040)

Put `Yes ☑` and `No ☐` in the first row of a table. Reverse the marks on page
two. Have both break judgments choose `append_rows` with
`repeated_header_rows: 1`. The comparison joins the cells and removes spaces and
symbols. All break checks passed. Assembly dropped the choices on page two, and
the domain showed only the first selection with no review issue or coverage gap.
Resume kept it. Changing `-100` to `100` or moving a digit between cells from
`12 | 34` to `1 | 234` also passed.

Follow-up 17 reproduced the loss with identical cells. Keep `12 | 34` on both
pages. Record a reading from left to right on page one (`1234`) and in reverse
order on page two (`3412`). All nine break checks passed. The
[reading check](../src/pydelity/assembling/chains.py#L3499) skipped the reading
whose pieces were all in the dropped row. Only `1234` survived, with no review
issue or gap. Setting the repeat count to zero kept both readings and exposed
the omission of `3412` from the same projection.

- [ ] Compare cell boundaries, marks and the pieces of each reading before
      accepting a repeated header. Check their order, ranges and separators.
      Preserve or flag differences that the text comparison erases. With the
      count set to zero, coverage exposed both omitted cells on page two. An
      identical header passed and changing the words to `Up` and `Down` already
      raised `header_rows`.

### I-50. A split row can discard “Unpaid” as a repeat of “Paid”

**High** · Follow-up 14.2 · AC-010, AC-020, AC-029, AC-030 ·
[Repeat rule](../src/pydelity/verifying/schemas.py#L244) ·
[Split row](../src/pydelity/verifying/validators.py#L2876) ·
[Substring match](../src/pydelity/verifying/validators.py#L2921) ·
[Omitted cells](../src/pydelity/assembling/chains.py#L2103)

Split a two-cell row across pages. Let the notes continue on a new line and
change the other cell from `Paid` to `Unpaid`. With `merge_split_row` and
`cell_joins: ["repeat", "newline"]`, the repeat check passed because one string
contains the other. Assembly kept both lines of notes and only `Paid`. The later
cell appeared in `left_out` as `repeat_cell`. Review and coverage were clear.
Changing `1` to `100`, or the reverse, gave the same silent loss on reload and
resume.

- [ ] Require evidence of a complete repeated cell before dropping it. A
      substring alone cannot establish that the added characters are disposable.
      Keep genuine repeated labels working, including across different spans.
      Equal values of `42` passed, while changing `7` to `13` already triggered
      retries and a `repeats` issue.

### I-51. An assembly correction can mark every data row as a header

**Medium** · Follow-up 14.3 · AC-010, AC-029, AC-030 ·
[Extraction check](../src/pydelity/extracting/validators.py#L2075) ·
[Assembly check](../src/pydelity/assembling/validators.py#L1769) ·
[Projection evidence](../src/pydelity/assembling/prompts.py#L499) ·
[HTML table](../src/pydelity/report/html.py#L3354)

Join two tables into three rows with one header. Have the assembly verifier
change only the joined table's `header_rows` to `9` or `-1`. Both corrections
passed, reached the projector unchanged and survived resume without a warning.
HTML marked all six cells as column headers for `9` and none for `-1`. The
page-break count of repeated rows stayed valid throughout.

- [ ] Apply the same zero-to-row-count bounds as extraction to original and
      corrected tables. Keep the one-header answer on failure. Counts of zero
      and one worked, and a correction naming a nonexistent source row was
      already rejected.

### I-56. A row span hides a missing amount from the page checks

**High** · Follow-up 15.3 · AC-010, AC-029, AC-030 ·
[Expected grid](../src/pydelity/extracting/prompts.py#L231) ·
[extracting/validators.py L1605](../src/pydelity/extracting/validators.py#L1605)
·
[extracting/validators.py L2071](../src/pydelity/extracting/validators.py#L2071)

Start with `Belt | 100 | Paid` above `Book | 900`. The last cell, `Paid`, spans
both rows. Have the page verifier remove the entire `900` cell. The validator
uses the rightmost occupied column as the row width, so the span in column three
hides the hole in column two.

All six page checks passed on the first correction with the Anthropic, OpenAI
and Google doubles. Projection never saw `900`. The domain omitted it, review
and coverage showed no gaps, and resume kept the loss. In I-17 the span itself
was invalid. Here the span is valid and the error occurs before assembly.

- [ ] Require every grid position to have a cell or be covered by a span. Reject
      the incomplete correction and keep `900`. With separate status cells on
      both rows, the same omission already failed three attempts and preserved
      the original. Keep accepting an explicit empty cell with `text: null` and
      a valid row span.

### I-57. Mapped page tabs lose a changed selection or a different picture

**Medium** · Follow-up 15.4 · AC-012, AC-016, AC-017 ·
[Repeated headers](../docs/src/content/docs/guides/projection.md#L355) ·
[projecting/places.py L1058](../src/pydelity/projecting/places.py#L1058) ·
[projecting/places.py L1149](../src/pydelity/projecting/places.py#L1149)

Put `Application` and a checked, unlabelled status tab on page one. Page two has
only an unchecked tab. Mark both tabs as page furniture and map both IDs in
`parts` to the same array. The document kept both states and the mapping kept
both IDs. The projector received only the first tab. Returning `[true]`
completed with no warning and resumed unchanged. Trying to cite the second tab
failed the window’s place check.

The repeated-header rule treats two units with no printed text as identical.
Changing the second control to a radio button or using two different pictures
described as `Sun` and `Moon` also dropped the second unit.

- [ ] Preserve distinct mapped controls and pictures even when both lack printed
      text. Check the actual window, citations and final array. Different
      printed labels or separate schema paths already sent both controls. Keep
      the intended single copy of a repeated text header.

### I-60. A table correction can swap amounts between people

**High** · Follow-up 16.2 · AC-029, AC-030 ·
[Row order](../docs/src/content/docs/guides/assembly.md#L328) ·
[assembling/validators.py L1708](../src/pydelity/assembling/validators.py#L1708)
·
[assembling/validators.py L1844](../src/pydelity/assembling/validators.py#L1844)

Use `append_rows` for a table with `Ana | 100` and `Bo | 900` on page one, then
`Cam | 350` on page two. Start with a correct join. Have the assembly verifier
swap only the two amount references on page one. Each cell is still used once
and all first-page cells still precede page two.

All four chain checks passed. Projection and HTML showed Ana with 900 and Bo
with 100. Review was empty and coverage found no gaps. Reversing two intact rows
on the same page also passed, even when a data row became the header.

- [ ] Check source row membership and order before accepting a correction to a
      simple append. Keep the original pairs without guessing column positions.
      Reusing a cell twice or moving a later page’s row ahead of the earlier
      page already failed three reviews and kept the original. Exercise valid
      row spans, column expansion and split rows separately.

### I-61. A picture can move to a cell printed entirely on another page

**High** · Follow-up 16.3 · AC-012, AC-013, AC-019, AC-029 ·
[Offered pictures](../src/pydelity/assembling/prompts.py#L296) ·
[assembling/validators.py L369](../src/pydelity/assembling/validators.py#L369) ·
[assembling/chains.py L3476](../src/pydelity/assembling/chains.py#L3476) ·
[projecting/support.py L363](../src/pydelity/projecting/support.py#L363)

Start with `Part | Shape` and `Lid | Round` on page one. Append `Base | Square`
from page two. A picture of a square base follows the second page’s table and
has no cell assignment from extraction. Start with the picture in the `Square`
cell and have the assembly verifier move it to `Round`. Neither row spans the
break. The picture’s only page index was 1 and the destination cell’s only
source page was 0.

All four chain checks passed. Citing the picture and the new cell earned
`figure_link` credit for `r1/c1` instead of `r2/c1`. Review and HTML showed no
gap. Assigning the picture to both cells or naming a nonexistent picture already
triggered retries and kept the correct link.

- [ ] Check that a cell could contain the offered picture on its page before
      adopting a replacement. Account for spanning cells and rows continued
      across pages. Reject this move, keep the independent picture citation and
      verify that only the original cell receives link credit.

### I-62. A list correction can bury a top-level entry inside a sub-list

**High** · Follow-up 16.4 · AC-029, AC-030 ·
[List depth](../docs/src/content/docs/guides/assembly.md#L384) ·
[assembling/validators.py L854](../src/pydelity/assembling/validators.py#L854) ·
[assembling/validators.py L1844](../src/pydelity/assembling/validators.py#L1844)
· [assembling/chains.py L320](../src/pydelity/assembling/chains.py#L320)

End page one with `1. Documents`. Page two has `a. Passport` and `b. ID card` at
level 1, then `2. Payment` back at level 0. Join with `new_entry` and
`level_change=1`. The original answer kept all four entries. Have the verifier
combine `b.` and `2.` in one entry with a space between the texts.

The break’s two ends remained neighbors and each source appeared once. All four
checks passed. Assembly took the first source’s marker and level, so the report
showed `b. ID card Payment` and projection returned three entries with no gap.
Moving `b.` after `2.` also passed and put `ID card` under `Payment`.

- [ ] Preserve separate marked entries, their relative depth and order within
      the source list. Check both the assembled list and the projected values.
      Dropping an entry outright or combining the two ends of `new_entry`
      already kept the original after retries. Keep genuine `continue_entry`
      joins working.

### I-81. A page correction can move a picture to a table it never touches

**High** · Follow-up 21.2 · AC-009, AC-012, AC-013, AC-019, AC-029 ·
[Figure placement](../src/pydelity/extracting/prompts.py#L245) ·
[Cell check](../src/pydelity/extracting/validators.py#L1005) ·
[Assembly](../src/pydelity/assembling/chains.py#L1828) ·
[Link credit](../src/pydelity/projecting/support.py#L359)

Draw two one-row tables on one page. Ana’s table runs from `y=100` to `y=300` on
the page grid and Bo’s from `y=600` to `y=800`. Put a dark disc at
`[620,620,780,780]` in Bo’s second cell. Start with the correct link. Have the
page verifier change only the table reference to Ana’s, keeping row 0, cell 1
and all three boxes unchanged.

The correction passed on the first attempt. The cell exists in both tables.
Assembly moved the link to Ana’s cell and projection earned `figure_link` credit
there. Review and HTML showed no gaps. Reload and resume kept the assignment.
I-61 concerns a later assembly decision across pages.

- [ ] Check for a clear contradiction between the proposed figure and table
      boxes before accepting the link. Keep Bo’s link and the independent
      picture citation on failure, as when the correction names a missing table.
      Allow a valid box adjustment and test partial overlaps without inferring a
      cell from proximity.

### I-82. A caption can lose its picture to a page that does not exist

**High** · Follow-up 21.3 · AC-029, AC-030 ·
[Page count and index](../src/pydelity/extracting/schemas.py#L659) ·
[Caption check](../src/pydelity/extracting/validators.py#L560) ·
[Page-break check](../src/pydelity/verifying/validators.py#L3160) ·
[Caption targets](../src/pydelity/assembling/chains.py#L3811)

On a one-page PDF, link the caption `Figure 1. Disk` to the picture above it.
Have the page verifier clear `caption_of` and set `caption_of_page` to `before`
or `after`. Both corrections passed immediately. The page check accepts either
direction without checking the page number. There is no break on that side for
the next check to inspect.

The assembled caption had no target. The schema proposer, projector and both
verifiers received the text and picture without the link. Review and coverage
were clear. Resume made no request. I-20 needs two caption fragments. This case
loses the only link before assembly.

- [ ] Reject a reference before the first page or after the last. Keep the valid
      original and report the failed correction, as already happens with a
      missing local target. Check the assembled link and all four downstream
      requests. On two pages a real link across the break worked in either
      direction.

### I-83. Dropping a choice field’s language triggers needless translation

**High** · Follow-up 21.4 · AC-016, AC-027, AC-029, AC-030 ·
[Language rule](../src/pydelity/extracting/prompts.py#L185) ·
[Field text](../src/pydelity/extracting/validators.py#L1243) ·
[Language check](../src/pydelity/extracting/validators.py#L1315) ·
[Dropped text](../src/pydelity/extracting/validators.py#L3057) ·
[Translation planning](../src/pydelity/translating/translation.py#L1241)

Print `Accept offer` and `Decline offer` as the only text of a choice field.
Give it no prompt or selected value. Set its language and `translate_to` to
`en`. Have the extraction verifier change only the language to `null`.

The correction passed on the first attempt. The language check counts only the
field’s prompt and value. Both options lost their language and went to the
translator in one extra request. With just `Accept offer` on the page, the
domain kept those words but attached the test translator’s deliberately wrong
`Decline offer` as the whole string’s English translation. Review and coverage
were clear. Resume reused it.

Even with `en` intact, the page file recorded a `text_dropped` hint for each
printed option present in the answer. The check for dropped lines skips the same
options when reading the answer. Keeping `en` correctly avoided translation.

- [ ] Include printed options when checking for text and comparing stored lines.
      Reject the missing language as for a field with a prompt. Expect no
      dropped-line hints and no translator request for matching English. Keep a
      genuinely missing line visible as a hint without forcing a retry.

### I-84. A repeat claim can erase a second person’s payment after a page break

**High** · Follow-up 21.5 · AC-018, AC-020, AC-029, AC-030 ·
[Repeat position](../src/pydelity/verifying/schemas.py#L292) ·
[Item check](../src/pydelity/verifying/validators.py#L3001) ·
[Text comparison](../src/pydelity/verifying/validators.py#L2964) ·
[Omission](../src/pydelity/assembling/chains.py#L1893)

Use three text items per page in this order.

| Page | First      | Second  | Third      |
| ---- | ---------- | ------- | ---------- |
| 1    | Ana        | USD 125 | Payment is |
| 2    | due today. | Bo      | USD 125    |

Join the sentence with `continue_text`. Have both break judgments list
`p0001-003` in `repeated_items`. Only items before the continued text are
eligible. The check found the same amount on page 1 and never checked where the
item occurred on page 2. Both amounts were ordinary text. I-41 covers structured
items that bypass the text comparison.

Assembly put Bo’s amount in `left_out` as `repeated_item`. The last line of the
domain was `Bo`. Only Ana’s amount survived. Review and coverage were clear.
Resume made no request. Removing the repeat claim kept both amounts and exposed
the missing second payment as `section_uncited` for the same projection.

- [ ] Check the item’s position against the start of its own continuation before
      dropping it. Preserve the later payment and report the invalid repeat even
      after retries. Keep genuine repeats above the continuation. Naming the
      continuation itself already preserved it and raised an issue.

### I-86. A split cell can turn one value into two despite an explicit join

**High** · Follow-up 22.2 · AC-010, AC-029, AC-030 ·
[Cell joins](../src/pydelity/verifying/schemas.py#L238) ·
[Merged row check](../src/pydelity/assembling/validators.py#L714) ·
[Text join](../src/pydelity/assembling/chains.py#L1409)

**Scripted replies only.** Give each of two pages one table with a single cell
and no headers. Page one has `1` and page two has `25`. Both break judgments say
`merge_split_row` with `cell_joins: ["no_space"]`. The first assembly puts both
sources in one cell. Have the verifier put the sources in separate cells of the
same row. Copy the resulting cells into an array.

The row still held both sources. The order check runs only inside a cell that
already has sources from both pages. The join never ran. The first correction
passed and the domain contained `["1", "25"]` with no warning or gap. Reversing
the two separate cells returned `["25", "1"]`. Reversing the sources inside one
cell failed three reviews and kept `["125"]`.

- [ ] Check that an explicit text join actually takes effect before accepting
      the correction. In this one-column case preserve `["125"]` and both
      sources. Keep column alignment a model decision where spans or empty cells
      allow several arrangements.

## Quotes and corrections

### I-22. Overlapping citations manufacture verbatim quotes

**High** · Follow-up 2.4 · AC-017, AC-018, AC-020 ·
[projecting/validators.py L1103](../src/pydelity/projecting/validators.py#L1103)
· [projecting/support.py L249](../src/pydelity/projecting/support.py#L249)

Cite a row containing `North South` and its first cell together. The repeated
cell made `South North` pass as a quote, with full coverage and no warning. A
single printed `North` also supported `North North`.

- [ ] Compare and credit the ordered source ranges once, accounting for overlap
      between parents and children. Reject both manufactured quotes. Keep
      genuine repeated text at different positions and valid narrower citations.

### I-23. A verifier can invent a minus sign or a checked box

**High** · Follow-up 3.2 · AC-017, AC-020, AC-029, AC-030 ·
[projecting/validators.py L1111](../src/pydelity/projecting/validators.py#L1111)
· [projecting/support.py L662](../src/pydelity/projecting/support.py#L662)

A verifier changed `100` to `− 100` and `Consent` to `☑ Consent`. The leading
symbols were treated as removable list markers. Both results passed as whole
verbatim values with full coverage and no warnings. The plain versions kept the
originals.

- [ ] Restrict marker handling to supported source context. Reject added signs
      and states, preserve the original answer, and still accept legitimate
      quotations that omit printed list markers.

### I-24. Verbatim corrections can bypass the schema’s allowed values

**High** · Follow-up 3.3 · AC-017, AC-029 ·
[projecting/validators.py L586](../src/pydelity/projecting/validators.py#L586) ·
[projecting/merging.py L1540](../src/pydelity/projecting/merging.py#L1540)

Supply an `x-verbatim` field limited to `Approved` or `Rejected`. A verifier
replaced `Approved` with `In progress`. All four correction checks passed. Only
final domain validation flagged the violation. This worked with a copied cell
and a reading across two cells.

- [ ] Resolve the corrected value and check its `enum` before replacement. Keep
      `Approved` on failure and record the rejected correction. Allow a
      supported correction to `Rejected`.

### I-25. An empty translation replaces a usable one

**High** · Follow-up 7.3 · AC-029, AC-030 ·
[translating/validators.py L107](../src/pydelity/translating/validators.py#L107)

Return an empty or whitespace-only translation as a correction to a nonempty
text. The document and domain saved the blank as verified, with no review issue.
Resume reused it.

- [ ] Validate translated content as well as identifiers. Keep the usable
      translation and expose the rejected correction. Check nonblank
      translations and legitimate empty inputs separately, including after
      reload.

### I-26. Valid quotes lose styles when list markers are omitted

**High** · Follow-up 5.3 · AC-017, AC-030 ·
[projecting/merging.py L1590](../src/pydelity/projecting/merging.py#L1590)

With styles enabled, quote two list entries without their bullets. Validation
and coverage accepted the quotation, but the domain lost bold and strikethrough.
Keeping the bullets retained both styles.

- [ ] Use the source-to-quote character mapping when carrying styles across
      omitted markers. Check the exact styled ranges in both forms of the quote,
      plus the styles-off path. Preserve the safeguards in I-23.

### I-38. Blank corrections erase simplified text in either language

**High** · Follow-up 11.2 · AC-029, AC-030 ·
[assembling/validators.py L2134](../src/pydelity/assembling/validators.py#L2134)
· [assembling/assembly.py L2210](../src/pydelity/assembling/assembly.py#L2210) ·
[translating/translation.py L162](../src/pydelity/translating/translation.py#L162)
· [projecting/merging.py L1771](../src/pydelity/projecting/merging.py#L1771)

With `plain_text=True` and assembly verification on, start with
`Read /f/ aloud.` and its simplified version `Read f aloud.` Have the verifier
return `plain: ""` and `plain_styles: null` for the same ID. The shared
plain-text check accepted both empty and whitespace-only replacements. With
French translation and translation verification on, an empty correction also
erased `Lire f.` from `translation_plain`. The full translation `Lire /f/.`
survived. I-25 covers the full translation itself.

Both runs marked the correction applied and raised no review issue. The blank
appeared in `document.json` and in the whole-text copy in `domain.json`. Resume
reused each blank without another request.

- [ ] Reject a blank that drops meaningful text. Keep the usable simplified
      version and flag the failed correction in both paths. Check reload and
      resume. A nonblank correction must still work, and `null` must still copy
      the full text in the corresponding language.

### I-47. Duplicate JSON fields silently change the reported total

**High** · Follow-up 13.4 · AC-023, AC-029 ·
[projecting/agents.py L135](../src/pydelity/projecting/agents.py#L135) ·
[projecting/agents.py L231](../src/pydelity/projecting/agents.py#L231) ·
[projecting/llm.py L70](../src/pydelity/projecting/llm.py#L70)

Copy `Total 100` into a text field and return numeric `total` as `100`. In the
verifier's raw correction, keep the copy and send `"total":100,"total":900` in
the same object. The decoder kept only `900`. All four projection checks passed.
The saved domain paired `Total 100` with `900` and review was empty. The same
duplicate in the projector's own answer also passed. All three provider doubles
reproduced both paths and unchanged resumes kept `900` without a request.

- [ ] Detect repeated member names before decoding loses them, including in
      nested objects. Retry ambiguous answers within the configured budget. Keep
      the usable original if the verifier never supplies an unambiguous
      correction. A single numeric total passed, and a string in its place
      already triggered retries and preserved the original.

### I-48. A rejected numeric correction can still crash publication

**High** · Follow-up 13.5 · AC-028, AC-029 ·
[projecting/llm.py L133](../src/pydelity/projecting/llm.py#L133) ·
[projecting/agents.py L270](../src/pydelity/projecting/agents.py#L270) ·
[projecting/projection.py L312](../src/pydelity/projecting/projection.py#L312)

Start with a valid total of `100`. Return `1e400` in all three verifier
corrections. The shape check caught the overflow and rejected the correction.
Computing the domain fingerprint still included the infinite value from the
verdict and raised `ValueError`. The run failed without a domain. The saved
answer had converted the rejected number to `null`. Resume made no requests and
published `100` with a verifier issue. All three provider doubles agreed.

- [ ] Keep a JSON-safe record of the failed correction and its cause. Use the
      same representation when saving and computing fingerprints. The first run
      should publish the usable original and the issue. A valid second verdict
      already recovers cleanly.

### I-52. Equivalent Unicode quotes lose strikethrough and colour

**High** · Follow-up 14.4 · AC-017, AC-030, AC-031 ·
[Quote comparison](../src/pydelity/projecting/places.py#L1217) ·
[Character groups](../src/pydelity/styles.py#L203) ·
[Style lookup](../src/pydelity/styles.py#L695) ·
[Coverage](../src/pydelity/projecting/support.py#L122)

With styles enabled, give `가격 100` one bold, red, struck-through run. Store
the source in decomposed Unicode (NFD) and quote it in composed form (NFC), then
reverse the two forms. Both quotes passed as whole strings and received full
coverage. The document retained the styles. The domain lost all three styles,
including the strike through `100`, without a warning. The same happened for
`কোড 100`, `கொடு 100` and `ಕೋಡ್ 100`. Resume reused the loss.

- [ ] Map canonically equivalent text back to the source runs across composition
      boundaries, including Hangul and vowel signs with combining class zero.
      Check both normalization directions and offsets after the changed
      characters. Matching forms and both forms of `Café 100` kept the styles.

### I-66. A valid verbatim correction fails when the field uses `anyOf`

**High** · Follow-up 17.4 · AC-017, AC-029 ·
[Answer form](../src/pydelity/projecting/prompts.py#L443) ·
[Type check](../src/pydelity/projecting/validators.py#L445) ·
[Branch checks](../src/pydelity/projecting/validators.py#L640)

Supply a required string field `decision` with `x-verbatim: true` and two
`anyOf` branches. Each branch declares a string and allows one value in its
`enum`. Put `Approved` and `Rejected` on one page. Copy both into a separate
`labels` array. Have the projector copy `Approved` into `decision` and the
verifier correct it to `Rejected` with a cited quote or copy.

The answer form replaces the field’s choices with the copy and quote formats.
Each branch check then expects a string and rejects the copy or quote object
because the verbatim rule sits on the parent. With each of the three provider
doubles, the run made three projector requests and three verifier requests. The
result kept `Approved` with `shape` and `verifier` issues. Reload and a resume
with no new requests kept it. A single `enum` allowing both strings accepted the
correction in one attempt per step.

- [ ] Preserve the choices and apply the parent’s verbatim rule when checking
      each branch. Validate the resolved source text before replacement.
      Exercise inline and referenced schemas. Accept both supported corrections
      without retries. Reject unsupported text and values outside the schema as
      in the check for I-24.

### I-73. A partial quote inherits the translation of a signed amount

**High** · Follow-up 19.2 · AC-020, AC-030 ·
[Partial quotes](../docs/src/content/docs/guides/projection.md#L118) ·
[Marker comparison](../src/pydelity/projecting/validators.py#L1776) ·
[Whole text check](../src/pydelity/projecting/merging.py#L1594) ·
[Saved variants](../src/pydelity/projecting/merging.py#L1767)

Give an ordinary text unit containing `− 100` a plain version and a French
translation that both preserve the minus sign. Quote just `100` into an
`x-verbatim` string. Coverage correctly flagged the missing sign. The string
still had `whole: true` and inherited all three variants of the negative amount.
The comparison discarded the sign as a possible list marker.

Quoting `Approved` from either `☐ Approved` or `☑ Approved` produced the same
mismatch. Reload and an unchanged resume kept it. I-23 involves an invented
symbol. Here each quote was a valid substring and needed no correction.

- [ ] Keep the quote and the gap. Set `whole` to false and leave `plain`,
      `translation` and `translation_plain` null, as for `100` from `USD 100`.
      Keep all variants for the full quote `− 100`. Check genuine list entries
      separately so omitting an actual list marker remains valid.

### I-78. A missed heading citation blocks a correction to “Not approved.”

**High** · Follow-up 20.3 · AC-017, AC-027, AC-029, AC-030 ·
[Required fields](../docs/src/content/docs/guides/projection.md#L464) ·
[Window check](../src/pydelity/projecting/validators.py#L968) ·
[Missing fields](../src/pydelity/projecting/validators.py#L1255) ·
[Record citations](../src/pydelity/projecting/merging.py#L1299) ·
[Record identity](../src/pydelity/projecting/merging.py#L904)

Key an `activities` array by `"position"` and require three verbatim strings.
With `advanced.projection.max_output_tokens` set to 80, two windows copied the
heading `Activity` into `name`. The first gave `first` from the line
`First part of the activity.` The second gave `last` by quoting only `approved`
from `Not approved.` Each record’s `$cites` listed the heading and its own line.

The verifier corrected `last` by copying the whole line. It still copied the
heading into `name` and listed just the line in `$cites`. Validation rejected
the correction twice because `first` was missing. It checked only `$cites` when
deciding that no other window could complete the record. The merge used the
heading in `name` to join the two answers anyway. The result kept `approved`
with `verifier` and `section_uncited` issues, including after resume.

- [ ] Count the same identifying places in validation and merging. Expect
      `Not approved.` on the first correction, as already happens when the
      heading is repeated in `$cites`. With both answers citing the heading only
      through a copy or quote in `name`, expect two projector requests instead
      of four. Keep the missing-field checks when the records share no
      identifying place.

### I-79. An excluded list number can become a quantity on another page

**High** · Follow-up 20.4 · AC-017, AC-020, AC-027, AC-028, AC-029 ·
[Document markers](../src/pydelity/projecting/validators.py#L1912) ·
[Quote check](../src/pydelity/projecting/validators.py#L1111) ·
[Marker removal](../src/pydelity/projecting/support.py#L662) ·
[Whole text](../src/pydelity/projecting/merging.py#L1594) ·
[Reuse](../src/pydelity/projecting/projection.py#L194)

Print only `cartons` on page one. On page two, give an unrelated list entry the
marker `12` and exclude its entire appendix from projection. Have the projector
copy `cartons` and its verifier replace it with the quote `12 cartons`, citing
only page one. Neither request included the appendix.

The check removed `12` from the quote for comparison because it matched a list
marker elsewhere in the document. The saved string read `12 cartons` with
`whole: true` and full credit for `cartons`. The only issue was
`section_left_out`. Projecting the appendix separately left no issues at all.
With marker `13` or no list, the same correction failed and `cartons` survived.
I-23 covers symbols that pass even without a list.

In a separate run, keep the correct copy and regenerate just the excluded page.
Changing `12` to `13` repeated both the projector and verifier requests for page
one with identical prompt text. Changing only the list wording reused both.

- [ ] Allow a quote to omit a marker printed at its cited place. Reject added
      quantities. Keep `12 cartons` when that is what page one prints. Use the
      cited evidence for quote checks, whole-text status and coverage. Changing
      an unrelated marker should leave the window and its review reusable.

## Record identity

### I-27. Unresolved keys combine unrelated records

**High** · Follow-up 2.5 · AC-017, AC-018, AC-029 ·
[projecting/merging.py L978](../src/pydelity/projecting/merging.py#L978) ·
[projecting/merging.py L1817](../src/pydelity/projecting/merging.py#L1817)

Use out-of-window references for keys in two answers. After retries, both
unresolved keys became `null` and were grouped together. Grade 4’s subject
merged with Grade 3’s note. The warnings remained alongside the incorrect
record.

- [ ] Require a resolved identity before a keyed merge. Keep unrelated records
      separate and retain diagnostics. Test two invalid keys, one invalid key
      and two genuinely matching valid keys.

### I-28. Duplicate names in a generated key crash the merge

**High** · Follow-up 7.4 · AC-017, AC-028, AC-029 ·
[projecting/merging.py L1125](../src/pydelity/projecting/merging.py#L1125)

Retain a proposed schema with `"x-key": ["sku", "sku"]` after failed checks.
Merge two answers for the same SKU. The merge tried to remove the same property
twice and crashed. Resume replayed the failure from disk.

- [ ] Validate key uniqueness before using the merge rule, including on reload.
      Surface an actionable schema problem without crashing or silently merging
      records. A corrected single-field key should work.

### I-29. A user property named `$n` causes duplicate record IDs

**Medium** · Follow-up 7.5 · AC-017, AC-030 ·
[projecting/merging.py L1236](../src/pydelity/projecting/merging.py#L1236)

Supply a valid array keyed on `$n`, with three items keyed 1, 1 and 2 in one
answer. The internal duplicate counter overwrote a user key in the identity
calculation. Distinct records received identical IDs without warning.

- [ ] Keep the occurrence counter independent of user properties. Check that all
      three records survive with distinct, stable IDs, correct pointers and
      unchanged user values across reload and resume.

### I-30. Nested arrays collapse distinct records with identical values

**High** · Follow-up 8.2 · AC-017, AC-018, AC-020 ·
[projecting/merging.py L1656](../src/pydelity/projecting/merging.py#L1656) ·
[projecting/merging.py L1855](../src/pydelity/projecting/merging.py#L1855)

Two windows each returned an unchecked field from a different page in a nested
array with `"x-key": "position"` on the inner records. One record survived and
received coverage for both. Two copies of `Present` and two identical table
marks reproduced the loss.

- [ ] Compare nested record identities before combining arrays or crediting
      sources. Expect two records with separate evidence. Flat arrays, differing
      states and two records in one answer already kept both.

### I-39. Equal numeric keys split one product into two records

**High** · Follow-up 11.3 · AC-017, AC-018, AC-030 ·
[Key rules](../docs/src/content/docs/guides/projection.md#L530) ·
[projecting/validators.py L869](../src/pydelity/projecting/validators.py#L869) ·
[projecting/validators.py L944](../src/pydelity/projecting/validators.py#L944) ·
[projecting/merging.py L980](../src/pydelity/projecting/merging.py#L980) ·
[projecting/merging.py L1634](../src/pydelity/projecting/merging.py#L1634)

Supply a products array with `"x-key": ["sku"]` and integer `sku` limited to
`[1, 2]`. One window gives the name `Belt` for `1`, another the colour `Red` for
`1.0`, each as printed. All four checks passed in both windows with verification
on. The domain held two partial records with different IDs, no review issues and
zero coverage gaps. Reload and resume kept the split.

Validation treats the numbers as equal. Merging compares their JSON spellings.
With matching keys, `1` and `1.0` in an ordinary integer field also produced a
false `values_differ` issue.

- [ ] Use consistent numeric equality for grouping, IDs and conflict checks.
      Expect one product with both properties and both citations, as when both
      keys are `1`. Keep `1` and `2` distinct, distinguish booleans from
      numbers, and preserve separate items given in one answer.

### I-53. Combining required fields with `anyOf` can cause a needless retry

**High** · Follow-up 14.5 · AC-017, AC-027, AC-029 ·
[Required fields](../docs/src/content/docs/guides/projection.md#L80) ·
[Empty objects](../src/pydelity/projecting/validators.py#L801) ·
[Retry decision](../src/pydelity/projecting/validators.py#L1260) ·
[Final fill](../src/pydelity/projecting/validators.py#L1888)

Supply a schema requiring a `details` object with a required `notes` array. An
`anyOf` on that object also requires either a `tags` or a `names` array. Project
just the printed title `Budget`. The final validator accepted
`{"notes":[],"tags":[]}` for `details`, but the code that fills missing fields
tried the outer and branch requirements separately. It omitted `details` and
reported `domain_invalid`. Inside an array keyed by `"position"`, this also
triggered a second projector request and a `shape` issue. Resume kept the
incomplete record.

- [ ] Combine the parent requirements with each candidate branch before
      validating an empty value. Use that result for both the window check and
      the merge. Test inline branches and a root `$defs` reference. Requiring
      both arrays together or supplying `{"notes":[]}` in the answer already
      produced both empty lists in one projector request.

### I-58. An array used as a key can join different products

**High** · Follow-up 15.5 · AC-017, AC-018, AC-030 ·
[Record IDs](../docs/src/content/docs/guides/projection.md#L102) ·
[Array order](../docs/src/content/docs/guides/projection.md#L555) ·
[projecting/merging.py L828](../src/pydelity/projecting/merging.py#L828) ·
[projecting/merging.py L694](../src/pydelity/projecting/merging.py#L694) ·
[projecting/merging.py L1691](../src/pydelity/projecting/merging.py#L1691)

Supply a products array with `"x-key": ["code"]`. Make `code` an array of
verbatim strings, each copied from a separate unit. The first window gives
`Belt` for code `A, B`. The second gives `Red` and lists its code’s two copies
in reverse reading order.

| Code printed in window two | Order of its copies | Published result                                                        |
| -------------------------- | ------------------- | ----------------------------------------------------------------------- |
| `A, B`                     | `B, A`              | Two partial products both show `A, B`. The second ID still says `B, A`. |
| `B, A`                     | `A, B`              | One red belt. The distinct `B, A` product disappears.                   |

Grouping and ID generation use the answer order before the nested array sorts
into reading order. Both windows passed all four checks with verification on.
Neither case raised a review issue or coverage gap. Reload and a free resume
kept both errors.

- [ ] Use the same ordered key for matching, IDs and publication. Check that
      citations and support follow the right product. Giving the copies in
      reading order already produced one complete product for matching codes and
      two products for distinct codes. Keep two items from one answer separate.

### I-68. Rounding merges two distinct product codes

**High** · Follow-up 18.2 · AC-017, AC-018, AC-029, AC-030 ·
[Answer decoding](../src/pydelity/projecting/agents.py#L135) ·
[Correction decoding](../src/pydelity/projecting/agents.py#L231) ·
[Integer check](../src/pydelity/projecting/validators.py#L944) ·
[Grouping](../src/pydelity/projecting/merging.py#L828)

Use two windows and a products array keyed on integer `code`. Set the allowed
values to `9007199254740992` and `9007199254740993`. Give the first code the
name `Belt` and the second the colour `Red`. Copy the printed codes into a
separate array and return both numeric keys with `.0` in the raw JSON. Decoding
rounded the second key to the first before validation. One product held both
printed codes, the name and the colour. Review and coverage were clear. Resume
kept it.

In a separate test the verifier replaced a valid `7` with `20` when it returned
`19.999999999999999` for an integer allowing only `7` and `20`. A correction of
`20.01` failed and preserved `7`. I-39 concerns equal values that split.

- [ ] Preserve the exact number through validation and grouping, or reject a
      lossy conversion before it can change a key or replace a valid answer.
      Expect two records with separate evidence, as with the original integer
      tokens. Using `9007199254740994.0` as the second key also kept two
      records.

### I-75. A third window can change the merge rule after two records have collapsed

**High** · Follow-up 19.4 · AC-017, AC-018, AC-030 ·
[Merge rules](../docs/src/content/docs/guides/projection.md#L535) ·
[Plan schema](../tests/pydelity/projecting/test_projection.py#L69) ·
[Window order](../src/pydelity/projecting/merging.py#L2026) ·
[Array merge](../src/pydelity/projecting/merging.py#L439) ·
[Key selection](../src/pydelity/projecting/merging.py#L1184)

Use the test suite’s `_PLAN_SCHEMA` with three top-level sections and projection
verification on. The first two windows each give `level: 1` and copy a different
heading named `Grade` as a step. Both fit the lesson branch, which keys steps by
name. The third gives the title `Plan` and a step named `Review`. It fits both
branches. The activity branch keys steps by position, so the combined array must
use source places.

The merge had already combined the two `Grade` steps by name. It assigned place
IDs to the two surviving steps and credited both headings to
`/plan/steps/0/name`. Review and HTML showed no gaps. Reload and resume kept the
loss. Moving the third section first or second preserved all three steps. The
order dependence persisted even with all three headings named `Grade`.

- [ ] Determine the common rule across all contributing windows before combining
      records, or regroup from the original items when it changes. Expect three
      distinct place IDs and three separate citations in every mixed order. When
      every window keys by name, equal names should still merge.

### I-85. A shared heading can reverse the order of instructions

**High** · Follow-up 22.1 · AC-017, AC-030 ·
[Array order](../docs/src/content/docs/guides/projection.md#L555) ·
[Window membership](../src/pydelity/projecting/merging.py#L930) ·
[Ordering unit](../src/pydelity/projecting/merging.py#L1289) ·
[Stable sort](../src/pydelity/projecting/merging.py#L1720)

**Scripted replies only.** Put `Instructions`, `Close the valve.` and
`Start the pump.` on one page. Map the heading to the root. Set
`advanced.projection.max_output_tokens` to 80 so each step has its own window.
Both answers copy the heading into `category` and give one record in `tasks`,
keyed by `step`. Each record points `$supports` for `/step` to its own line. The
first record cites its line in `$cites`. The second cites the heading there.

The second window had the heading only as context. With no local citation for
ordering, the sort used that heading and put `Start the pump.` first. The
support pointers still led to the right lines. Projection verification, review
and coverage raised no issue. Changing only the second record’s `$cites` to its
line restored the printed order.

- [ ] Keep context out of the sort even when the record has no local ordering
      place. Preserve stable order beside neighboring items and keep `$supports`
      out of identity and sorting. Check both citation choices and a nested
      record that copies the line itself.

## Coverage

### I-31. A partial Unicode quote receives credit for missing characters

**High** · Follow-up 1.3 · AC-018, AC-020, AC-021 ·
[projecting/support.py L289](../src/pydelity/projecting/support.py#L289) ·
[projecting/support.py L304](../src/pydelity/projecting/support.py#L304)

Quote only `नह` from `नहीं`. Coverage credited all four original code points.
Quoting `☐` from `☐̸` (box plus U+0338) also credited the omitted combining
stroke. Reload and a local coverage rebuild preserved the error.

- [ ] Map normalized matches back to complete source character groups. A partial
      group must leave the missing evidence visible or fail the quote check.
      Keep canonically equivalent complete forms and genuine split quotes
      working.

### I-32. A formatting flag covers missing sentences and amounts

**High** · Follow-up 4.1 · AC-018, AC-020, AC-021 ·
[projecting/support.py L235](../src/pydelity/projecting/support.py#L235)

Keep only `emphasized: true` in a correction. Point its `$supports` entries at
`Payment is due on Friday` and `10 100`. The boolean caused both whole cells to
count as marks. All checks passed. Removing only those entries exposed both
omissions.

- [ ] A boolean attribution must not turn ordinary text or numbers into marks.
      Expose the omitted ranges and retain valid support for actual marks,
      including marks beside copied words.

### I-33. An inconsistent retained page crashes coverage

**High** · Follow-up 4.2 · AC-021, AC-028, AC-029 ·
[projecting/places.py L827](../src/pydelity/projecting/places.py#L827) ·
[projecting/support.py L144](../src/pydelity/projecting/support.py#L144)

After three failed extraction attempts a table item with an extra form field was
kept for review. Its text and source lists no longer aligned. Coverage raised
`IndexError` and neither the domain nor coverage was saved. Lists and figures
also triggered the failure.

- [ ] Keep source and text lists aligned when processing retained answers.
      Isolate inconsistent components, preserve usable content and expose the
      review issue. Verify clean and mixed items through merge and reload
      without an uncaught exception.

### I-34. A missing mapping reason hides a missing picture link

**High** · Follow-up 5.4 · AC-013, AC-019, AC-020, AC-021 ·
[projecting/places.py L517](../src/pydelity/projecting/places.py#L517) ·
[projecting/merging.py L1075](../src/pydelity/projecting/merging.py#L1075)

Retain a mapping with `path: null` and `reason: null` after three failed
attempts. The schema warning remained, but coverage treated the figure as
deliberately `left_out` and suppressed its missing `figure_link`.

- [ ] Require a valid intentional exclusion before suppressing a gap. Keep
      invalid or missing placement actionable in coverage, review and HTML. A
      valid exclusion with a reason should still suppress the link issue.

### I-35. A malformed verbatim value gets full coverage

**High** · Follow-up 7.2 · AC-017, AC-018, AC-020, AC-021 ·
[projecting/support.py L587](../src/pydelity/projecting/support.py#L587) ·
[projecting/validators.py L1988](../src/pydelity/projecting/validators.py#L1988)

Return `Never Start processing` as a bare string for an `x-verbatim` field
sourced from `Start processing`. A format warning survived, but the record
citation gave full credit. The same unsupported words in a quote correctly left
the source uncited.

- [ ] Exclude malformed verbatim values from ordinary scalar inference. Keep the
      validation failure and missing evidence visible. Check valid copies, true
      quotes and ordinary nonverbatim strings separately.

### I-36. Blank values hide four omissions

**High** · Follow-up 10.2 · AC-018, AC-019, AC-020, AC-021, AC-029 ·
[projecting/support.py L181](../src/pydelity/projecting/support.py#L181) ·
[projecting/support.py L476](../src/pydelity/projecting/support.py#L476) ·
[projecting/validators.py L1988](../src/pydelity/projecting/validators.py#L1988)

Replace a description, a `false` checkbox and a printed check mark’s value with
empty or whitespace-only strings while keeping explicit `$supports`. All four
checks passed, the correction replaced the valid data and HTML reported no gaps.
Removing only the attributions exposed four gaps. When the schema explicitly
allowed `null`, the verifier check still rejected the same attribution to `null`
and kept the original values.

- [ ] Check that a cited value carries evidence before granting credit. Preserve
      real `false` and `0` values. A blank allowed by the user schema must not
      by itself prove a picture, link, checked state or mark. Reject invalid
      attributions before replacing the original.

### I-43. Missing signs and percentages can pass coverage

**High** · Follow-up 12.4 · AC-018, AC-020, AC-021 ·
[projecting/support.py L324](../src/pydelity/projecting/support.py#L324) ·
[projecting/support.py L346](../src/pydelity/projecting/support.py#L346) ·
[projecting/support.py L536](../src/pydelity/projecting/support.py#L536)

Start with copies of three cells containing `-100`, `100%` and `100‰`. Have the
verifier quote only `100` from each. All checks passed. The support ranges
covered just the digits, yet coverage showed zero gaps and review listed no
issue. The same happened with numeric `100` and a separate `$supports`
attribution to each cell. Resume kept the results.

The gap check skips punctuation beside digits. It did flag the missing Unicode
minus in `−100` and the separated sign in `100 %`. I-23 concerns added list
markers. Here the quotes are genuine substrings.

Follow-up 16 found the same gap inside numbers. For a cell containing `1.25`, a
direct record citation credited numeric `125` and `12.5` with exactly the same
ranges as `1.25`. An explicit `$supports` entry for `125` also passed. HTML
reported no gaps, and reload and resume preserved the result. A verbatim quote
of `125` failed, and numeric `126` left the cell uncited. Include moved decimal
points, `1,25` versus `125`, `1/2` versus `12` and `1:20` versus `120` in the
checks. Avoid assuming a particular locale or silently joining digit groups.

- [ ] Keep the valid digit ranges and report the omitted sign or unit as
      `partly_cited` in coverage, review and HTML. Test both citation paths,
      attached and separated signs, and full copies. Keep ordinary punctuation
      within words under the existing comparison rules.

### I-67. Two fragment citations let 10 cover a printed amount of 1010

**High** · Follow-up 18.1 · AC-018, AC-020, AC-021, AC-029 ·
[Fragment check](../src/pydelity/projecting/support.py#L236) ·
[Attributions](../src/pydelity/projecting/support.py#L576) ·
[Coverage](../src/pydelity/projecting/support.py#L610)

Print `1010 | USD` in one row. Start with numeric `total` of `1010` and a copy
of `USD`. Have the verifier change the total to `10`. Give `/total` two
`$supports` entries for the same cell and text `10`, one for occurrence `0` and
one for `1`. The check matched each fragment separately against the same two
output digits.

The first correction passed. The two ranges covered all four digits and HTML
reported no gap. The overlapping occurrences of `11` in `111` also gave full
credit to `11`. Reload and resume kept both errors. F-003 covered a direct
citation without these explicit fragments.

- [ ] Check the attributions for a single value together. Prevent one numeric
      fragment from accounting for multiple parts of the same printed amount.
      Keep missing digits visible in coverage, review and HTML. Citing only
      occurrence 0 already exposed the last two digits. The full `1010` passed
      and citing absent `17` kept the original after retries.

### I-80. The conflict report sends reviewers to the wrong pages

**Medium** · Follow-up 21.1 · AC-018, AC-021, AC-030 ·
[Conflict citations](../docs/src/content/docs/reference/domain-coverage-json.md#L97)
· [Scalar sources](../src/pydelity/projecting/merging.py#L1469) ·
[Conflict values](../src/pydelity/projecting/merging.py#L545) ·
[HTML links](../src/pydelity/report/html.py#L766)

Put the heading `Estimate` on page 1 and a table with `10 | USD` on page 2. Put
`Final` on page 3 and `90 | USD` on page 4. Each section gives its own `total`,
lists the heading in the root’s `$cites` and names the amount cell in
`$supports` for `/total`. Copy the headings and currency into a notes array.

The merge kept 10 and listed 90 as the alternative. Both `values_differ` and
`domain_coverage.json` cited pages 1 and 3 for those amounts. HTML linked to the
headings. With empty root citations, both links disappeared. The conflict uses
the record’s citations even when the answer pinpoints the value. Coverage
correctly credited the cell on page 2 and left page 4’s amount uncited. Reload
and resume kept the discrepancy.

- [ ] Use each window’s validated sources for its own conflict value. Expect
      links to the cells on pages 2 and 4, as when each record cites just its
      amount cell. Check both alternatives in review, coverage and HTML. Keep
      the discarded amount out of support for the final value.

## Smaller fixes and clarifications

### L-01. A local break decision still requires a key

[pipeline/runner.py L1955](../src/pydelity/pipeline/runner.py#L1955) ·
[verifying/verification.py L1236](../src/pydelity/verifying/verification.py#L1236)

**Existing behavior, follow-up 1.** A break beside a blank page can require an
API key even though the estimate correctly shows zero requests.

- [ ] With both pages available locally, handle `no_content` without a provider
      key. Keep credential checks for actual model calls.

### L-02. A string can grant permission to exceed the cap

[api.py L79](../src/pydelity/api.py#L79)

**Defensive validation, follow-up 2.** The Python argument `allow_over_max_cost`
is declared boolean. Passing the out-of-contract strings `"false"` or `"0"`
allowed spending because both are truthy.

- [ ] Reject non-booleans before any request. Test genuine `True` and `False`
      separately.

### L-03. A stray numeric filename duplicates a page

[pipeline/runner.py L2170](../src/pydelity/pipeline/runner.py#L2170)

**Loader, follow-up 6.** Add an unindexed `pages/1.json` beside
`pages/0001.json`. Both names resolve to the same canonical index and `load()`
returns the indexed page twice.

- [ ] Enumerate each current page once and ignore unindexed aliases.

### L-04. A missing unselected page hides the run record

[pipeline/current.py L464](../src/pydelity/pipeline/current.py#L464) ·
[pipeline/current.py L180](../src/pydelity/pipeline/current.py#L180) ·
[pipeline/runner.py L2267](../src/pydelity/pipeline/runner.py#L2267)

**Loader, follow-up 6.** With a completed selection and a cached page outside
it, removing the unselected page could make `load().record` disappear.

- [ ] Check the run’s actual dependencies. Preserve independently verifiable
      progress and report missing inputs explicitly. Keep dependent outputs
      hidden when they cannot be validated.

### L-05. Describe which pages each API returns

[api.py L655](../src/pydelity/api.py#L655) ·
[api.py L745](../src/pydelity/api.py#L745) ·
[api.py L1491](../src/pydelity/api.py#L1491) ·
[pipeline/runner.py L1728](../src/pydelity/pipeline/runner.py#L1728)

**Documentation, follow-ups 6 and 8.** After page 1 was processed,
`run(pages="2")` returned both current pages while `extract(pages="2")` returned
page 2. Follow-up 8 withdrew the runtime finding. The
[development record](../.standards/docs/development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#L1991)
confirms this is intended.

- [ ] Correct the full-run return descriptions and keep the selection behavior
      covered by tests.

### L-06. A verifier can erase a heading’s omission reason

[assembling/schemas.py L903](../src/pydelity/assembling/schemas.py#L903) ·
[assembling/validators.py L1912](../src/pydelity/assembling/validators.py#L1912)
· [assembling/evidence.py L47](../src/pydelity/assembling/evidence.py#L47)

**Outline evidence, follow-up 11.4.** Leave `Product list` out of the outline
with the reason “This is the title of a list.” A verifier replaced that reason
with spaces. Assembly kept the usual `heading_left_out` issue. Schema proposal
or mapping, projection and their verifiers all received a blank explanation.
Resume kept it. The title and body still reached the domain correctly.

- [ ] Require a nonblank reason on initial and corrected omissions. Retain the
      usable explanation on a failed correction and expose the failure. Check
      that a valid revision reaches each downstream request and the omitted
      title remains usable under AC-014 and AC-029.

### L-07. Invalid colour corrections strip valid formatting

[assembling/validators.py L2147](../src/pydelity/assembling/validators.py#L2147)
·
[translating/validators.py L144](../src/pydelity/translating/validators.py#L144)
· [styles.py L742](../src/pydelity/styles.py#L742)

**Styles, follow-up 12.5.** With styles on, replace `#ff0000` with `red` in a
verifier correction while keeping every character. The checks accepted the
pieces, then conversion discarded the colour. The simplified source text,
translation and simplified translation lost their colour in both the document
and domain. The printed source stayed red. Resume kept the loss without a review
issue.

- [ ] Check each supplied colour against the `#rrggbb` format before accepting a
      correction under AC-029 and AC-030. Keep the previous runs on failure. A
      correction to `#00ff00` worked, and mismatched piece text already
      preserved the previous red runs.

### L-08. Translation reviews reuse the same ledger request numbers

[costs/schemas.py L139](../src/pydelity/costs/schemas.py#L139) ·
[providers/ledger_model.py L365](../src/pydelity/providers/ledger_model.py#L365)
· [translating/llm.py L180](../src/pydelity/translating/llm.py#L180) ·
[assembling/llm.py L1806](../src/pydelity/assembling/llm.py#L1806)

**Cost accounting, follow-up 13.6.** Enable French translation, plain text and
translation verification. The reviews of the translation and its simplified
version both recorded request 1 for the same run, step, page, agent and target
(`translation`, no page, `verifier`, `batch 1`). With one retry each the numbers
were `1, 2, 1, 2`. All four charges were counted. The ledger sum, run and folder
totals agreed at USD 0.288 for the whole simulated run.

- [ ] Distinguish the reviewed targets or share a counter for identical ledger
      fields. Verify unique request numbers within each group, unchanged totals
      under AC-025 and zero additional spend on resume.

### L-09. Dot leaders fill 1,444 rows of the coverage report

[Mark detection](../src/pydelity/projecting/support.py#L338) ·
[Missing ranges](../src/pydelity/projecting/support.py#L610) ·
[Report rows](../src/pydelity/report/html.py#L1005)

**Saved answers, follow-up 22.** Replaying the 21 windows of
`machakos_county_2026_cfsp` with the current code kept the domain value. On PDF
pages 4 and 5 the dots between titles and page numbers generated 1,444 of the
1,451 gap rows. They came from 23 entries across the contents, tables and
figures lists. The other seven rows identified one figure and six table cells.

For `u-p0002-009.11`, the title `Introduction` and page number `10` each had a
quote. The HTML repeated the whole entry 113 times, once per dot. The 79 dots
attached to the title in `u-p0002-009.14` generated no rows. Whitespace
determines whether the dots form a punctuation-only token.

- [ ] Group adjacent missing punctuation in the report while preserving exact
      source ranges and counts. Make the figure and six cells easy to find. Keep
      separately actionable marks visible, including repeated checkboxes and
      marks beside words. Test both spacings.

### L-10. Six cell links lead to the start of a 450-row table

[Place links](../src/pydelity/report/html.py#L2320) ·
[Table cells](../src/pydelity/report/html.py#L3350) ·
[Review links](../src/pydelity/report/html.py#L2397)

**Saved answers, follow-up 22.** In `machakos_county_2026_cfsp`, the current
coverage check identified six uncited cells on PDF page 136 in
`u-p0125-002/r250`. The review and coverage tables label them `c0` through `c5`.
Every link targets `#unit-u-p0125-002`, the table that starts on page 126. Its
450 rows span 21 pages. The HTML removes the row and cell from each destination
and gives the cells no anchors.

- [ ] Give rows and cells stable destinations and use them in review, coverage
      and source links. Check six distinct targets at row 250. Also check the
      five illustrated cells of `u-p0059-002/r1` in `acceptance/imnci_p60`.
      Their 2, 3, 3, 2 and 2 picture associations should remain independently
      traceable.

### L-11. A nearby list can trigger a false warning about a heading’s box

[Hint rule](../docs/src/content/docs/reference/extraction-checks.md#L145) ·
[Eligible items](../src/pydelity/extracting/validators.py#L3106) ·
[Line assignment](../src/pydelity/extracting/validators.py#L3124)

**Saved acceptance run, follow-up 22.** Rechecking the 38 affected pages of
`acceptance/imnci_p60` reproduced all 81 `text_outside_box` warnings and their
shares. In 29 cases a complete matching line, after normalization, had its
center in the box. That count identifies candidates for review. Two examples
were confirmed against the rendered PDF on page 2.

The headings `p0001-006` and `p0001-010` each matched their own line. Only text
items could compete for the other lines. The check counted lines from the
adjacent lists `p0001-007` and `p0001-011` against the headings because some of
the text matched. This reduced their shares to 46% and 33%. For `Immunization:`
the check counted all ten matching groups of three characters inside the box and
another twenty from `in immunization schedule.` below.

- [ ] Give an exact match in the adjacent list its own location before counting
      its line against a heading. Check both headings, repeated titles in
      different columns and genuinely misplaced text. Keep the comparison
      advisory under AC-029.

### L-12. The text check flags table labels that match the PDF

[Hint rule](../docs/src/content/docs/reference/extraction-checks.md#L134) ·
[Counting missing text](../src/pydelity/extracting/validators.py#L2123) ·
[Warning](../src/pydelity/extracting/validators.py#L3015)

**Saved acceptance run, follow-up 23.** In `acceptance/imnci_p60`, 12 of the 98
`text_added` warnings matched a complete line in the comparison text after
normalization. I checked the rendered pages and line positions. Six warnings had
a matching line centered inside the flagged item after trimming whitespace. Two
more matched there only after normalization. Four matched only outside the item.
A page-wide match alone cannot identify the right occurrence.

Two table labels show the error clearly.

On PDF page 39 the warning says `Birth` in `p0038-002/r1/c0` is absent from the
text layer. The layer contains that line. Footnote `p0038-012` uses the word
twice more. Each three-character group in the word occurs three times in the
answer and once in the comparison text. The check pools the shortfall across the
page and flags both the matching label and the footnote. On page 16 it also
flags `Ventilate` in `p0015-003/r2/c0` despite an exact match for all seven
groups in one line.

- [ ] Match each complete line to at most one occurrence before assigning the
      remaining shortfall. Check both labels and keep excess repetitions
      visible. When the location is uncertain, describe the count difference
      without blaming a specific line. Keep the hint advisory.

### L-13. The gap report gives no reason for an ambiguous quote

[Coverage rule](../.standards/docs/specs/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#L452)
· [Matching quotes](../src/pydelity/projecting/support.py#L304) ·
[Gap explanation](../src/pydelity/report/html.py#L984)

**Saved answers, follow-up 23.** In `handwritten_indic_astra` the final lesson
contains five `category_heading` quotes from entries `.1`, `.6`, `.7`, `.8` and
`.9` of `u-p0000-010`. Each quote cites its own entry. The same words occur four
or five times within that entry. The matches share no positions, so the coverage
rule correctly gives the quotes no credit.

For `u-p0000-010.1`, the heading at `[0, 9)` survives at
`/lesson/blocks/5/worked_examples/0/category_heading`. Its four matches start at
0, 276, 606 and 737. The arrow at `[10, 11)` is missing. The HTML gives both
rows the same `partly_cited` explanation, window and schema path. A reviewer has
to search the filled lesson to distinguish the two cases.

- [ ] Show the surviving quote’s pointer and possible locations when ambiguity
      prevents attribution. Check all five headings. Keep the arrow as a
      separate gap and leave the coverage calculation unchanged.

### L-14. The report shows both pages beside a quote from one page

[Meaning of pages](../docs/src/content/docs/reference/domain-coverage-json.md#L66)
· [Cell sources](../src/pydelity/projecting/places.py#L665) ·
[Support](../src/pydelity/projecting/support.py#L504) ·
[HTML column](../src/pydelity/report/html.py#L2493)

**Saved answers, follow-up 23.** The `Pages` column in “Sources of final values”
sits beside a precise character range. For ordinary quotes it lists the pages of
the entire cell or entry, as the JSON reference specifies. A reviewer cannot
tell which page contains the quoted words.

In `handwritten`, all 38 support rows for `u-p0007-024/r0` show pages 8 and 9.
The four credited quotes in `c0` and the copy in `c2` all come from page 8. Both
continuation cells on page 9 have null text. In `c1`, seven quotes come from
page 8, three from page 9 and only `[201, 230)` crosses the break. In
`handwritten_indic_gemini`, eight quotes from just one page of the joined list
entries `u-p0000-010.1` and `u-p0002-006.2` also show both pages.

- [ ] Label the scope of the page numbers in the report. Where source offsets
      identify the contributing page, show it alongside the range. Check the
      single-page quotes and the crossing quote in `c1`. Keep both pages for the
      crossing quote and avoid guessing when the source is ambiguous.

### L-15. The survey profile lists the wrong PDF pages for rotation

[Page numbering convention](../docs/src/content/docs/guides/outputs.md#L33) ·
[Profile](../src/pydelity/report/html.py#L2360) ·
[Page cards](../src/pydelity/report/html.py#L2098) ·
[Survey log](../src/pydelity/surveying/survey.py#L590)

**Saved acceptance run, follow-up 24.** In `acceptance/imnci_p60/report.html`,
the profile says to rotate pages 84–87 and 92–93. The PDF and the report’s own
page cards show that the sideways pages are 85–88 and 93–94. A reviewer
following the profile would include two upright pages and miss the last page of
each sideways group. All 94 page files agree with their cards.

The profile prints zero-based indexes as page numbers for rotation and page
numbering. It labels this document’s 94 pages as 0–93. The current renderer
reproduces the saved profile, and the survey log uses the same rotation ranges.

- [ ] Use the report’s
      [page range formatter](../src/pydelity/report/html.py#L2166) for viewer
      page numbers. Check both rotation ranges, page numbering and writing
      direction. Label any raw indexes explicitly and preserve the
      [printed-number offset](../docs/src/content/docs/reference/pdf-survey-json.md#L426)
      relative to the index. Leave the saved rotations unchanged.

### L-16. The report collapses line breaks in table cells and list entries

[Page cells](../src/pydelity/report/html.py#L1729) ·
[Document cells](../src/pydelity/report/html.py#L3348) ·
[List entries](../src/pydelity/report/html.py#L3187) ·
[Text styles](../src/pydelity/report/report.css#L243)

**Saved acceptance run, follow-up 24.** In `acceptance/imnci_p60` on PDF page
33, `p0032-006/r1/c0` and `u-p0032-006/r1/c0` hold 19 lines of text. Both HTML
tables contain all 822 characters. In Chromium all 18 explicit line breaks
become spaces. The browser wraps the text to fit the column, so a reviewer loses
the boundaries between the printed list items.

I rendered the saved items and assembled units with the current report code and
stylesheet. In each view, Chromium collapsed 815 breaks across 302 cells and
four more breaks in four list entries. These are two views of the same content.
The paragraph `p0005-005` kept its break under `white-space: pre-wrap`.

- [ ] Preserve explicit breaks while allowing long lines to wrap. Compare
      `textContent` with `innerText` for the page and document views. Check the
      19-line cell, list entries and the paragraph. Keep spans, list levels and
      picture links intact.

### L-17. Clicking a numbered box opens a different item

[Expected navigation](../docs/src/content/docs/guides/outputs.md#L68) ·
[Box order](../src/pydelity/report/html.py#L1334) ·
[Item links](../src/pydelity/report/html.py#L1601) ·
[Box positioning](../src/pydelity/report/report.css#L155)

**Saved report, follow-up 24.** On page 1 of `handwritten_indic_astra`, heading
box 4 completely encloses box 2. The HTML gives both boxes the correct
destinations. It draws the links in reading order, so box 4 receives clicks
across the whole of box 2, including its number. The link to `p0000-002` remains
in the HTML but a pointer selects `p0000-004`.

I checked the saved page image, ten box links and stylesheet in Chromium. At
image widths of 400, 550 and 800 CSS pixels, `elementFromPoint` returned box 4
or its child at every sampled pixel inside box 2 and its label. The centers of
boxes 1 and 3 selected their own items at all three widths.

- [ ] Give each visible number an independently clickable target. Check that 2
      opens item 2 and the surrounding area of 4 still opens item 4. Keep
      keyboard navigation, reading order and the original box coordinates.

### L-18. Page reviews can need more images than the estimate allows

[Extraction guide](../docs/src/content/docs/guides/page-extraction.md#L444) ·
[Cost guide](../docs/src/content/docs/guides/costs.md#L81) ·
[Image allowance](../src/pydelity/costs/budget.py#L862) ·
[Verifier images](../src/pydelity/extracting/llm.py#L427) ·
[Request guard](../src/pydelity/providers/ledger_model.py#L286)

**Saved pages, follow-up 25.** The guide says the verifier gets the same images
as the extractor. It also gets marked copies showing the proposed boxes. The
[estimate intentionally allows one copy](../.standards/docs/specs/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#L565)
per pending page review. The guides and the estimate shown before spending omit
that assumption. When boxes or labels compete for space, one request can carry
several marked images.

The verifier passed `get_photo_p7` page 7 and `imnci_p60` page 60 unchanged. I
rebuilt the image lists from their saved boxes and matching PDFs. Each estimate
counted the target, two neighbors and one marked copy, four images in all. Both
layouts needed two marked copies. The request guard counted all five images in
each reconstruction. Each ledger records one verifier request for the page.

- [ ] Explain the one-copy assumption alongside the estimate and in the guides.
      Show how additional copies can increase input cost within a single
      request. Keep counting every image in the guard and omit the allowance
      when verification is off.

### L-19. The cost guides misstate how the estimate prices cache writes

[Projection costs](../docs/src/content/docs/guides/costs.md#L137) ·
[Verifier costs](../docs/src/content/docs/guides/verifiers.md#L269) ·
[Displayed assumptions](../src/pydelity/costs/budget.py#L153) ·
[Write pricing](../src/pydelity/costs/budget.py#L252) ·
[Page breaks](../src/pydelity/costs/budget.py#L937) ·
[Projection](../src/pydelity/costs/budget.py#L1017)

**Saved settings and windows, follow-up 25.** The cost guide says the estimator
uses ordinary input rates for the first projection requests. The verifier guide
says the estimate ignores caching when discussing page breaks. For the Claude
Opus 5.5 settings in both acceptance runs, the estimator prices new input
through the cache marker as a write. The CLI describes that assumption
correctly.

With the concurrency limit set to eight, the five `get_photo_p7` windows and
five reviews formed two separate groups. The estimate priced all 221,176 input
tokens as writes. The ledger recorded writes on all ten requests and reads on
four. For the 16 `imnci_p60` windows, the estimate assumed reads of the shared
instructions and answer format only after the first eight. Cache hits can differ
from that forecast.

For all eight `get_photo_p7` page breaks, the estimate priced both the judge’s
and the verifier’s inputs as writes. The ledger shows cache reads on all eight
verifier requests.

- [ ] Align both guides with the CLI. Explain when the estimate uses write
      rates, why answers and reviews start separately and when it assumes a read
      discount. Keep the domain schema’s ordinary input estimate distinct.

## How to verify fixes

- Use temporary result folders, synthetic PDFs or approved fixtures and the
  [offline provider doubles](../tests/fixtures/mock_providers.py). Scripted
  replies test what the code accepts. Keep these results separate from
  observations in saved runs. No live provider calls are needed.
- Capture the result before the change, on the affected exit, after `load()` and
  on an unchanged resume. Compare the bytes and entries selected by
  `current.json`, the actual model requests, and the ledger. Preserve edits and
  independently valid answers while withholding stale dependents.
- For corrections, compare the original, the proposed replacement and the kept
  value. Exercise accepted, rejected and exhausted-retry paths. For coverage,
  compare the final value, source ranges and links in `domain_coverage.json`,
  review issues and HTML. Coverage alone should never trigger another model
  request.
- I-60 through I-62 reproduced with the Anthropic, Google and OpenAI doubles.
  Enable page-break, assembly and projection verification and disable plain
  text. In each case the assembly verifier replaced a correct answer on the
  first attempt. HTML showed no coverage gaps. Reload and an unchanged resume
  kept the result without new requests.
- I-67 through I-71 also reproduced with all three doubles. For I-67 and I-68
  compare the raw numeric answers with the saved values and source ranges. For
  I-69 through I-71 count new model calls and compare each retained text with
  its review issues before and after changing settings.
- I-72 through I-75 reproduced with the Anthropic, Google and OpenAI doubles.
  Compare confirmed and actual request counts for I-72 and the saved string with
  its uncovered ranges for I-73. For I-74 inject the write failure on either
  side of the append. For I-75 vary which window arrives last in reading order.
- I-76 through I-79 reproduced with the Anthropic, Google and OpenAI doubles.
  For I-76 inspect the schema in the next PDF’s requests. For I-77 compare each
  upload and each JPEG with the source pages. For I-78 vary only the heading in
  `$cites`. For I-79 change the excluded marker and the entry text separately.
  Compare the saved quote, prompts and request counts.
- I-80 through I-84 reproduced with the Anthropic, Google and OpenAI doubles.
  For I-80 follow each conflict link to its page. For I-81 through I-83 compare
  the original page with the verifier’s correction and trace the changed field
  through assembly and projection. For I-84 compare the page files with
  `left_out` and the gaps for the same projection.
- For L-09 to L-11 use the saved runs under `pydelity-output/`. Follow-up 22
  matched each run’s PDF hash to its local source and rebuilt 70 windows across
  nine runs in memory. They were `get_photo`, `handwritten`,
  `handwritten_indic`, `handwritten_indic_astra`, `handwritten_indic_gemini`,
  `imnci`, `machakos_county_2026_cfsp`, `acceptance/get_photo_p7` and
  `acceptance/imnci_p60`. The replay supplied missing box validity and empty
  reading lists in memory for older documents. All window IDs and final values
  matched disk. L-09 and L-10 describe the current report code applied to those
  answers. L-11 also appears in the saved review.
- For I-85 and I-86 the Anthropic, Google and OpenAI doubles all kept the
  scripted result on reload and resume with no new requests. Ignoring citations
  outside each window’s own units when sorting left all nine saved domain values
  unchanged in a comparison run. All 11 explicit text joins in the saved split
  rows used `space` and kept both pages’ sources together. Keep the two scripted
  cases as regression tests.
- For L-12 compare the saved warnings in `acceptance/imnci_p60/pages/0015.json`
  and `0038.json` with the rendered pages and the filtered lines. The current
  text hints match the saved input hashes on both pages. Across the 94 pages,
  all 98 recorded `text_added` warnings reproduced. The verifier passed page 60,
  so its hint stayed out of the review. Pages 85 and 87 have different hint
  hashes on replay. Exclude their three additional hints from the saved warning
  count.
- For L-13 and L-14 replay the saved answers as in follow-up 22. Compare the
  source pieces, final pointers, support, gaps and current HTML. Follow-up 23
  checked 374 page files across the nine runs. All 70 window IDs and all nine
  final values matched disk. Recorded request counts and costs reconciled
  against 1,034 ledger entries. No new model requests were made.
- For L-15 through L-17 use the saved pages and reports. Compare the profile
  with the page cards and rendered PDF. In Chromium check visible text and which
  link receives each click. The current renderer produced the same page and
  document views of the IMNCI table on page 33 and the same ten box links on
  Astra page 1 as the saved HTML. No scripted model replies were used for these
  findings.
- Follow-up 24 also checked the county table against the source rows and column
  spans. The six gaps in L-10 are a second set of column headings on PDF
  page 136. No misplaced project cells surfaced. Rendering whole pages before
  cropping, as extraction does, reproduced all 145 figure files across the two
  IMNCI runs byte for byte.
- For L-18, run the [box layout](../src/pydelity/extracting/overlays.py#L169) on
  the 3,959 saved boxes in 374 page files across nine runs. It produced 814
  marked images, with two to five on 288 pages. These are layout counts across
  repeated PDFs, including pages without review. Only the two unchanged
  acceptance pages were used to reconstruct verifier image lists.
- For L-19, match the saved projection windows and settings first. Both complete
  sets gave zero pending requests on reuse. Exclude the saved answers in memory
  to measure the initial estimates. Do the same for the eight saved page breaks.
  Compare pricing inputs with the CLI assumptions and keep the ledger totals
  separate. Follow-up 25 used no scripted replies or live requests for either
  finding.
- Add the failing example and a working control to the regression suite. In
  follow-ups 11 through 25, the full offline suite passed 704 tests with 34
  warnings each time. An earlier focused run passed 177 tests. The additional
  reproductions exposed gaps in those tests.

## Resolved findings

The
[implementation review](../.standards/docs/reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#findings)
marks F-001 through F-010 resolved. The revision column gives the review
checkpoint that confirmed each resolution.

| Finding                                                                                                                   | Revision  | Regression to keep                                                                                                            |
| ------------------------------------------------------------------------------------------------------------------------- | --------- | ----------------------------------------------------------------------------------------------------------------------------- |
| [F-001](../.standards/docs/reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#L1338) | `603c45e` | Switch PDFs in one folder. A generated proposal must stay with its original PDF. Preserve genuine user edits.                 |
| [F-002](../.standards/docs/reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#L1368) | `603c45e` | Stop a change of translation language. Hide the superseded translation.                                                       |
| [F-003](../.standards/docs/reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#L1395) | `603c45e` | In a cell containing `10 100`, a value of `100` must leave `10` uncovered.                                                    |
| [F-004](../.standards/docs/reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#L1422) | `603c45e` | With recovery off, invisible text must stay out of both ordinary page prompts. I-01 covers a separate widget case.            |
| [F-005](../.standards/docs/reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#L1453) | `b749645` | Interrupt publication after saving a schema correction. Resume with the accepted correction and no redundant mapping.         |
| [F-006](../.standards/docs/reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#L1494) | `b749645` | Supply a different schema and pause after translation. Reload must hide the earlier generated notes.                          |
| [F-007](../.standards/docs/reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#L1522) | `b749645` | Pause after reassembly with a different target language. Hide the previous language’s text.                                   |
| [F-008](../.standards/docs/reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#L1555) | `5172d82` | Recheck pages or breaks with unchanged text. Preserve compatible translations and plain variants.                             |
| [F-009](../.standards/docs/reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#L1601) | `5172d82` | Change translation instructions while keeping the language. Suppress the old wording during a pause.                          |
| [F-010](../.standards/docs/reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#L1642) | `0550db9` | Cancel after publishing a replacement survey. Hide pages and dependent results until validated. F-011 covers a reused survey. |
