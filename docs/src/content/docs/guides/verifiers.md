---
title: Review answers with a verifier
description:
  Turn on a verifier for every step or for one step, see what it does and costs,
  and read what it found.
---

A verifier is a second request to a step's own model. The survey, page
extraction, page-break verification, assembly, translation, the domain schema
and projection each have one.

The survey's and page extraction's verifiers review the step's answer against
the PDF after the code checks, and look for mistakes that code can't find. Each
either passes the answer or lists the problems it found, usually with a
corrected answer. Page-break verification's verifier judges each page break a
second time without seeing the first verdict, and pydelity compares the two
verdicts. Assembly's, translation's, the domain schema's and projection's
verifiers review each model answer against the request it answered, and pass it
or list its problems, usually with a corrected answer.

A verifier gives the model a second chance to find and fix its mistakes. It
doesn't make a result certain. It is the same model reading the same PDF, so it
can miss a mistake, pass a wrong answer or make a correction that is itself
wrong. Where accuracy matters, still check the results against the PDF. See
[Check the results against the PDF](../outputs/#check-the-results-against-the-pdf).

Verifiers are off by default, because each verifier request costs money. Without
one, a step checks its answers with code only, and every difference from what
pydelity measured goes on the review list for a person to check.

## Turn the verifiers on

The `verify` setting turns on the verifier of every step:

```sh
pydelity document.pdf --verify
```

```yaml
# In a config file
verify: true
```

```python
import pydelity

result = await pydelity.arun("document.pdf", verify=True)
```

`-vf` is the short form of `--verify`. Without `--verify`, the command uses the
config file's `verify`, or `false` when the file doesn't set it.

To turn one step's verifier on or off whatever `verify` is, set
`advanced.survey.verify`, `advanced.extraction.verify`,
`advanced.page_breaks.verify`, `advanced.assembly.verify`,
`advanced.translation.verify`, `advanced.schema.verify` or
`advanced.projection.verify` to `true` or `false`. When one is unset (`null`),
that step follows `verify`. These settings go in a config file or come from
Python, with no command-line option:

```yaml
# Review the survey only.
advanced:
  survey:
    verify: true
```

```yaml
# Review every page, but not the survey.
verify: true
advanced:
  survey:
    verify: false
```

```yaml
# Judge every page break twice, and turn no other verifier on.
advanced:
  page_breaks:
    verify: true
```

```yaml
# Review each of assembly's answers, and turn no other verifier on.
advanced:
  assembly:
    verify: true
```

```python
import pydelity

# Review every page, but not the survey or the page breaks.
result = await pydelity.arun(
    "document.pdf", advanced={"extraction": {"verify": True}}
)
```

A verifier uses its step's model and settings. The survey's verifier uses the
survey's model and the `advanced.survey` settings, page extraction's uses page
extraction's model and the `advanced.extraction` settings, and page-break
verification's uses that step's model and the `advanced.page_breaks` settings.
Assembly's, translation's, the domain schema's and projection's use their step's
model and the `advanced.assembly`, `advanced.translation`, `advanced.schema` or
`advanced.projection` settings. Each step's `instructions`, `effort`,
`max_output_tokens`, `request_timeout_seconds` and `check_retries` apply to its
verifier too.

## What each verifier does

**The survey's verifier** gets the whole PDF again, with the survey's answer,
the [survey checks](../../reference/survey-checks/) the answer still fails and
its differences from the measured facts. The measured facts are hints that can
be wrong, so a difference is a problem only when the PDF shows the answer is
wrong. It looks for:

- labels that don't fit their content, content that no label fits, and labels
  that should be one
- regions on the wrong area of a page or with the wrong label
- page furniture, such as running headers, given as content, and content given
  as page furniture
- pages that aren't upright when turned as the survey's rotation says
- page numbering that differs from the numbers printed on the pages
- a wrong writing direction, and languages that are missing, not in the PDF or
  out of order
- wrong or missing notes on how content continues across pages
  (`continuation_notes`) and markers of where new units of content start
  (`start_markers`)

It may correct any part of the survey's answer. The measured facts never change,
and the languages you set with `languages` stay first in the profile. When the
survey reads the PDF in page ranges, the verifier reviews each range's answer
with that range's pages, before the next range is asked. When only the
verifier's request is too long for the model, it reviews the survey's answer in
page ranges the same way. See [Large PDFs](../models-and-providers/#large-pdfs).

**Page extraction's verifier** gets the page image with the same neighboring
page images as page extraction's request, the extraction, the
[page extraction checks](../../reference/extraction-checks/) it still fails and
its differences from the page's hints, quoting the stored lines a text
difference is about. It also gets copies of the page with the answer's boxes
outlined and numbered, and a legend for the numbers. It looks for a missed or
merged item, a misread word, a wrong reading order on a complex page, a box on
the wrong content, and a table given as a container or a container given as a
table. The page image decides whether a difference from a hint is a problem.

**Page-break verification's verifier** gets the same request as the first
judgment of the break, with the break's two page images, their items, pydelity's
instructions, the survey's hints and your instructions. It gets nothing from the
first verdict, so it judges the break on its own. Its verdict goes through the
[page-break checks](../../reference/page-break-checks/) with retries, as the
first verdict does. pydelity then compares the two verdicts. See
[Judge each break twice](../page-breaks/#judge-each-break-twice).

**Assembly's verifier** reviews each decision at a break whose two verdicts
differ, each chain's answer, the outline and each batch of plain versions, right
after the answer passes its checks or runs out of retries. Its request is the
answer's own request, with the page images or the PDF it carried, followed by
the answer and the checks it still fails. It looks for what code can't find,
such as items joined in the wrong order, a table whose columns don't line up, a
heading under the wrong parent or a plain version that changes words. A decision
is reviewed before any chain is found from it. A chain joined in windows of
pages gets one review for each window, right after the window's answer. Like the
outline's own request, the outline verifier's request goes again as text, with
no PDF, when the request with the PDF is too long for the model. See
[Review each answer](../assembly/#review-each-answer).

**Translation's verifier** reviews each batch of translations and each batch of
their plain versions in the same way, with the texts the batch sent. It looks
for a mistranslation, a dropped part of a text or a name that shouldn't have
been translated. See [Translate the document](../translation/).

**The domain schema's verifier** reviews the proposal or the mapping. Its
request carries the PDF and the text of the answer's request again, followed by
the answer and the checks it still fails. It looks for what the checks can't
find, such as a record type that doesn't fit the document, a field that is
missing, or a section, unit or box placed in the wrong part of the schema. When
its request with the PDF is too long for the model, it goes again with the text
and no PDF, and a `pages_as_text` issue says so. See
[How an answer is checked](../domain-schema/#how-an-answer-is-checked).

**Projection's verifier** reviews each window's answer. Its request carries the
text of the window's request again, followed by the answer and the checks it
still fails. It looks for what the checks can't find, such as a value in the
wrong field, content of the window that the answer leaves out, or a citation of
the wrong place. See
[How an answer is checked](../projection/#how-an-answer-is-checked).

## What the verifier changes

For the survey and page extraction:

- **The verifier passes the answer.** pydelity keeps the answer.
- **It finds problems and gives a correction.** The correction goes through the
  step's code checks. When it fails one, it goes back to the verifier with the
  failed checks listed, up to `check_retries` times. A correction that gives
  again only failures that are not strict isn't sent back again. See
  [When an answer fails a check](../models-and-providers/#when-an-answer-fails-a-check).
  pydelity keeps the correction when it passes every check, whatever its
  differences from the hints. The problems the verifier found then stay in its
  verdict, and none goes on the review list.
- **It finds problems and gives no correction, or its correction still fails the
  checks after the retries.** pydelity keeps the step's own answer and puts each
  problem on the review list as a `verifier` issue.

A kept correction is not reviewed again.

For page-break verification, the verdict file always keeps the first verdict:

- **The two verdicts match.** The comparison adds nothing to the review list.
- **They differ.** Each difference goes on the review list as a
  `verdicts_differ` issue. The first verdict stays the kept verdict in the
  verdict file. Assembly asks its model to decide the break and uses the
  decision in place of the first verdict. See
  [Breaks whose verdicts differ](../assembly/#breaks-whose-verdicts-differ).

For assembly, translation, the domain schema and projection:

- **The verifier passes the answer.** pydelity uses the answer.
- **It finds problems and gives a correction that passes every check.** The
  correction goes through the same checks as the answer, with retries, and is
  used in place of the answer. The problems stay in the answer's record, in
  `document.json`, `schema_notes.json` or the window's file in `projection/`,
  and none goes on the review list.
- **It finds problems and gives no correction, or its correction still fails a
  check.** pydelity uses the answer and puts each problem on the review list as
  a `verifier` issue.

## The review list with and without a verifier

Which issues go on the review list depends on whether a verifier ran and what it
decided. For the survey and page extraction:

| Issue                                                                                                                                                                                  | No verifier | Passed, or correction kept | Problems, correction not kept |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------- | -------------------------- | ----------------------------- |
| A check that the kept answer still fails, in the survey or on a page                                                                                                                   | Listed      | Listed                     | Listed                        |
| The survey's differences from the measured facts (`rotation_differs`, `page_number_differs`)                                                                                           | Listed      | Not listed                 | Listed                        |
| A page's differences from its hints (`reading_order`, `artifacts`, `form_fields`, `text_dropped`, `text_added`, `text_outside_box`, `images_dropped`, `styles_differ`, `fills_differ`) | Listed      | Not listed                 | Listed                        |
| Each problem the verifier found (`verifier`)                                                                                                                                           | —           | Not listed                 | Listed                        |

For page-break verification:

| Issue                                                                            | No verifier | Verdicts match | Verdicts differ |
| -------------------------------------------------------------------------------- | ----------- | -------------- | --------------- |
| A check that the kept verdict still fails                                        | Listed      | Listed         | Listed          |
| The kept verdict's differences from the survey's start markers (`start_markers`) | Listed      | Not listed     | Listed          |
| A box a verdict records in two forms (`box_forms_differ`)                        | Listed      | Listed         | Listed          |
| Each way the two verdicts differ (`verdicts_differ`)                             | —           | —              | Listed          |

A box in two forms is listed whichever of the two verdicts records it. See
[A box in two forms](../page-breaks/#a-box-in-two-forms).

For assembly, translation, the domain schema and projection, a check that the
answer used still fails, and the other issues assembly lists, such as
`chain_split` or `heading_left_out`, are listed with or without a verifier. The
verifier adds its problems (`verifier`) only when its correction isn't used.

A difference left off the list is still saved, in the `hints` of
`pdf_survey.json`, the page file or the verdict file. A difference from a hint
never sends an answer or a correction back, with or without a verifier. See
[How a page is checked](../page-extraction/#how-a-page-is-checked).

[The review list](../outputs/#the-review-list) describes each kind of issue.

## What a verifier costs

Each verifier adds at least one request: one for the survey, one for each page
it reviews, one for each page break it judges again and one for each of
assembly's, translation's, the domain schema's and projection's answers. The
survey's and the domain schema's verifiers send the whole PDF again, so a
reviewed survey or domain schema costs about twice as much as one without.
Projection's verifier sends each window's text again with the answer, so it
costs about as much as projection's own requests, or more. Page-break
verification's verifier sends each break's request again, so it costs about as
much as the first judgment. When the verifier's request follows soon after the
first, a provider that caches prompts can read much of its input from the cache,
and it then costs less than its estimate. Check retries add more. See
[What the estimate assumes about caching](../costs/#what-the-estimate-assumes-about-caching).

The cost estimate includes a step's verifier when it will run, and names it:

```text
Extraction with its verifier cost estimate: about $0.70 (2 pages, up to 12 requests to anthropic:claude-opus-5-5)
```

These are the estimates for a 2-page scanned form with the default model and a
French translation, before the first run:

| Step                    | Without a verifier | With its verifier |
| ----------------------- | ------------------ | ----------------- |
| Survey                  | $0.25              | $0.51             |
| Page extraction         | $0.32              | $0.70             |
| Page-break verification | $0.18              | $0.36             |
| Assembly                | $0.14              | $0.30             |
| Translation             | $0.22              | $0.49             |
| Domain schema           | $0.37              | $0.81             |
| Projection              | $0.10              | $0.22             |
| Every step              | $1.60              | $3.39             |

`pydelity.aestimate` gives the same figures without an API key, and each step's
`verifier` field says whether its figures include the verifier. `max_cost`
covers verifier requests like any other. See [Control costs](../costs/).

## Read what the verifier found

- **The report.** The survey's section and each extracted page's details have a
  "Verifier" line: `passed`, such as
  `found 2 problems and its correction was kept` or
  `found 2 problems, listed for review`, or `no verifier ran`. Each page break's
  card has one too: `its verdict matches`, `its verdict differs in 1 place`
  followed by each difference, or `no verifier ran`. The "Document" section's
  "Verifier" line counts assembly's answers, such as
  `6 of 6 answers reviewed: 4 passed, 1 corrected, 1 listed for review`, and its
  tables of model answers give each answer's outcome, as for a page. The "Domain
  schema" section's "Verifier" line counts its answer in the same way, such as
  `1 of 1 answers reviewed: 1 passed, 0 corrected, 0 listed for review`, or says
  `no verifier ran`, and its model answer table gives the answer's outcome. The
  "Projection" section's "Verifier" line counts its windows' answers in the same
  way, such as
  `2 of 2 answers reviewed: 2 passed, 0 corrected, 0 listed for review`.
- **The command's log.** With `--verbose`, the survey's line and each page's
  line give the outcome: `verifier passed`, `verifier corrected the survey` (or
  `verifier corrected the extraction` on a page), such as
  `verifier found 2 problems`, or `no verifier`. Each page break's line says
  `verifier agrees`, `verifier differs in 2 places` with the number of
  differences, or `no verifier`. Each of assembly's, translation's, the domain
  schema's and projection's verifier requests has a line such as
  `Outline, verifier: passed the answer`,
  `Outline, correction 1, check failures 0, passed the checks`,
  `Outline, verifier: found 2 problems and gave no correction`,
  `Domain schema, verifier: passed the answer` or
  `Projection window section:u-p0000-001, verifier: passed the answer`.
- **The output files.** `verification` in `pdf_survey.json` and in each page
  file is `null` when no verifier ran. Otherwise it holds the verdict as the
  verifier gave it (`passed`, the `problems` it found and any `corrected`
  answer), whether the correction was kept (`correction_applied`), the checks a
  correction that wasn't kept still failed (`correction_failures`) and how many
  verdicts it took (`attempts`). This lets you count how often the verifier
  passes answers, finds problems and has its corrections kept. In each verdict
  file, `verification` is `null` when no verifier ran. Otherwise it holds the
  verifier's own verdict (`verdict`), how many verdicts it took (`attempts`),
  each check's result on it (`checks`) and each way it differs from the kept
  verdict (`differences`), so you can count how often the two verdicts differ.
  In `document.json`, each entry of `assembly.answers` and `translation.answers`
  has a `verification`, `null` when no verifier reviewed the answer.
  `assembly.verified` is `true` only when assembly's verifier was on in the run
  that assembled the document and every answer used has a verifier review. A
  later run that reuses the assembled document keeps the value, so it can stay
  `true` in a run with the verifier off (see
  [Turn a verifier on or off later](#turn-a-verifier-on-or-off-later)).
  `translation.verified` works the same way for the run that made the
  translations. When assembly makes `document.json` again and keeps the earlier
  translations, `translation.verified` also keeps its value until translation
  runs again. In `schema_notes.json`, `answer.verification` is `null` when no
  verifier reviewed the answer, and `verified` says whether one did. In
  `domain.json`, each entry of `answers` has a `verification`, `null` when no
  verifier reviewed the window's answer, and `verified` says whether the
  verifier reviewed every window's answer.
- **The costs.** Each line of `cost.jsonl` names the request's `agent`:
  `surveyor` or `verifier` for the survey, `extractor` or `verifier` for page
  extraction, `judge` or `verifier` for page-break verification, `arbiter`,
  `joiner`, `outliner`, `simplifier` or `verifier` for assembly, `translator`,
  `simplifier` or `verifier` for translation, `proposer`, `mapper` or `verifier`
  for the domain schema, and `projector` or `verifier` for projection. A step's
  cost in `run.json` includes its verifier.

The [pdf_survey.json](../../reference/pdf-survey-json/#verification),
[page file](../../reference/page-json/#verification) and
[verdict file](../../reference/page-break-json/#verification) references list
every field of `verification`.

## Turn a verifier on or off later

Turning the survey's or page extraction's verifier on redoes that step's saved
outputs that no verifier reviewed: the survey, or each selected page whose page
file has no verification. Turning page-break verification's verifier on keeps
each saved verdict that has no second judgment and asks only for the second
judgment, as long as nothing the verdict was made from has changed. A break with
no request, because a page of it has no content items, gets no second judgment.
With `--verbose`, the command says so for each survey, page or break. Turning
assembly's, translation's, the domain schema's or projection's verifier on keeps
each saved answer that no verifier reviewed and asks only for its review.
Outputs that already have a verifier's verdict are reused as usual.

Turning a verifier off keeps the outputs made with it, which costs nothing. To
make them again without the verifier, use `overwrite`. See
[Redo everything](../reruns/#redo-everything).

A verifier setting is not one of the inputs that decide when a survey, page or
page break is reused, so changing page extraction's verifier never redoes the
survey. When the survey's verifier redoes the survey, only the pages whose
inputs the new survey changed are extracted again. In the same way, a page
extracted again with its verifier has the breaks next to it judged again only
when the new page file changes what their requests show, and changing page-break
verification's verifier redoes neither the survey nor any page. See
[What gets reused](../reruns/#what-gets-reused).

## When a verifier request fails

A verifier request fails in the same ways as the step's own request: a provider
error that lasts through the retries, a timeout, a refusal, an answer that runs
out of output tokens, or no verdict in the form pydelity expects. The run stops.
The command shows the error and exits with code 1, and in Python the error is a
`ProviderError`, `SurveyError`, `ExtractionError`, `PageBreakError`,
`AssemblyError`, `TranslationError`, `SchemaError` or `ProjectionError`.

When the survey's verifier fails, pydelity saves no new `pdf_survey.json` and
leaves an existing one as it was. The upload is kept for the next run, which
pays for the survey request again. When a page's verifier fails, the page fails
as described in
[When page extraction fails](../models-and-providers/#when-page-extraction-fails),
and when a page break's verifier fails, the break fails as described in
[When page-break verification fails](../models-and-providers/#when-page-break-verification-fails).
The break's first verdict is already saved, so the next run with the verifier on
asks only for the second judgment. In the same way, an answer of assembly,
translation, the domain schema or projection is saved before its verifier's
request, so the next run asks only for the review.
