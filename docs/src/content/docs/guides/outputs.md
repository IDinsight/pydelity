---
title: Read the outputs
description:
  What each file in the output folder holds, how far to trust the results, how
  to read the review list and what the HTML report shows.
---

Every run writes to one output folder, `pydelity-output/<PDF name>/` unless you
set `output_dir`.

| File                   | What it holds                                                                                       | Reference                                                                          |
| ---------------------- | --------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| `report.html`          | The results as a page to open in a browser                                                          |                                                                                    |
| `report/`              | The report's page images and their list                                                             |                                                                                    |
| `run.json`             | The latest run: settings, status, cost, warnings and review list                                    | [run.json](../../reference/run-json/)                                              |
| `current.json`         | Which files hold current results, with a hash of each. Don't edit or delete it                      | [Damaged or leftover files](../reruns/#damaged-or-leftover-files)                  |
| `pdf_facts.json`       | What pydelity measured in the PDF                                                                   | [pdf_facts.json](../../reference/pdf-facts-json/)                                  |
| `pdf_survey.json`      | The survey's checked answer                                                                         | [pdf_survey.json](../../reference/pdf-survey-json/)                                |
| `pages/`               | One page file per extracted page, such as `pages/0003.json`                                         | [Page file](../../reference/page-json/)                                            |
| `figures/`             | An image of each figure, such as `figures/p0003-004.png`                                            | [Page file](../../reference/page-json/#itemsfigure)                                |
| `page_breaks/`         | One verdict file per page break, such as `page_breaks/0003-0004.json`                               | [Verdict file](../../reference/page-break-json/)                                   |
| `document.json`        | The whole PDF as one document, with its translations if any                                         | [document.json](../../reference/document-json/)                                    |
| `assembly/`            | Assembly's model answers, one file each                                                             | [document.json](../../reference/document-json/#assembly)                           |
| `translation/`         | Translation's model answers, one file each                                                          | [document.json](../../reference/document-json/#translation)                        |
| `schema_proposed.json` | The domain schema the model proposed, which you can edit                                            | [Make the domain schema](../domain-schema/)                                        |
| `schema_notes.json`    | The domain schema in use and where the document's content goes in it                                | [schema_notes.json](../../reference/schema-notes-json/)                            |
| `schema/`              | The domain schema's model answers, one file each                                                    | [schema_notes.json](../../reference/schema-notes-json/#answer)                     |
| `domain.json`          | The domain schema filled with the document's content                                                | [domain.json](../../reference/domain-json/)                                        |
| `domain_coverage.json` | The document's content that the values in `domain.json` account for, and the content they leave out | [domain_coverage.json](../../reference/domain-coverage-json/)                      |
| `projection/`          | Projection's model answers, one file per window                                                     | [domain.json](../../reference/domain-json/#answers)                                |
| `cost.jsonl`           | One line per model response, from every run                                                         | [cost.jsonl](../../reference/cost-jsonl/)                                          |
| `cost_state.json`      | Each model request sent and whether its cost is known                                               | [Requests with an unknown cost](../costs/#requests-with-an-unknown-cost)           |
| `uploads.json`         | The uploads of the whole PDF to providers                                                           | [uploads.json](../../reference/uploads-json/)                                      |
| `recovered/<SHA-256>/` | The results of runs with recovery on                                                                | [Covered and concealed content](../page-extraction/#covered-and-concealed-content) |

Pages in the JSON files are numbered by `page_index`, which starts at 0, so the
PDF's first page is page 0 and its page file is `pages/0000.json`. The `pages`
setting, the command's summary and the report number pages from 1, as a PDF
viewer does. Each page file holds both.

Each JSON file has a `schema_version`, except `schema_proposed.json`,
`current.json` and `cost_state.json`. In Python, `pydelity.load(folder)` reads
the current results back as objects. See [Use pydelity from Python](../python/).

## How far to trust the results

The model decides what the content means, how it is grouped, the order it is
read in and what the schema looks like. Code prepares what the model sees, keeps
the text and sources of the answers it accepts, and checks that they fit
together. Code can't tell whether the model read the PDF correctly.

- **A clean review list is not proof.** The checks find answers that contradict
  themselves, the document or an earlier step. A misread word, a skipped line or
  a wrong grouping that is consistent everywhere raises no issue.
- **Measurements are hints.** pydelity compares some answers with the PDF's
  stored text, form fields and other measurements. Stored text can be missing or
  wrong, above all in a scan, so a difference is something to look at, and no
  difference proves little.
- **A verifier is a second look.** It gives the model another chance to find and
  fix errors. It can miss one, and it can be wrong itself. See
  [Review answers with a verifier](../verifiers/).
- **An empty coverage report covers one step only.** `domain_coverage.json`
  compares `domain.json` with `document.json`, not with the PDF. Text that page
  extraction left out is in neither, so it never shows as a gap. See
  [The coverage report](../projection/#the-coverage-report).

### Two runs can differ

Independent runs with the same PDF and settings can give different results,
since the model reads the PDF anew each time. Labels, page rotation, grouping,
figure text, reading order, record types and field names can all change.

Differences early in a run carry forward. The survey sets the labels, languages,
page furniture and rotation that page extraction works with, and every later
step works from the page files. So check the survey first, and correct it with
`advanced.survey.instructions` when it is wrong.

To compare two runs, match their content and cited pages. Don't rely on equal
IDs, schema paths or field names. To keep field names fixed, give your own
[domain schema](../domain-schema/#use-your-own-schema).

### Check the results against the PDF

Where accuracy matters, have a person compare the results with the original PDF:

1. Open the PDF beside `report.html`. For each page, look for text, table rows,
   marks and figure labels that no box covers.
2. Read the extracted text of the parts you depend on, such as names, amounts,
   dates, handwriting and checkboxes, against the page.
3. Look at the tables and lists that run over a page break, and at the outline.
4. For each value you use from `domain.json`, follow its citation to the unit
   and page it came from. Check that the value is right and that it is in the
   right field.
5. Go through the review list and the coverage report. They show where to look
   first.

## The report

Open `report.html` in any browser. It shows:

- how the run went, which verifiers were asked for, whether recovery of
  concealed content was on, what it cost and its warnings
- the review list, by step, with links to each issue's page and item, page break
  or unit
- the survey's results: page numbering, rotation, writing direction, languages,
  labels and page furniture, the page ranges the survey read when the PDF was
  too long for one request, and what the survey's verifier found, for the whole
  PDF or for each range, or that no verifier ran
- the measured facts
- each page as an image
- each page break's verdict, beside its two pages
- the document: its outline, its units in reading order and what assembly and
  translation found
- the domain schema: where it came from, what its verifier found, the schema,
  where the document's content goes in it and the model's answer
- projection: the filled domain, its windows and objects, what its verifier
  found, the content that no value accounts for and the source of each value

On a page that hasn't been extracted, the image shows the survey's regions and
any form fields. On an extracted page, it shows every item as a box numbered in
reading order, and every container as a dotted box. A box marked `!` has review
issues. Beside the image is the list of items, with each item's ID, kind, role,
label and content, the items a caption captions and whether it names a table or
figure on the page before or after, a table drawn with its spans, a field's
value, and a figure's description and image. Select a box to go to its item, and
select an item's ID in the review list to go to its box. The page's details also
say what the verifier found, or that no verifier ran, and whether its text was
compared with the PDF's stored text.

Below the pages, the "Page breaks" section has one card per break, headed with
its two page numbers, such as "Pages 4 and 5". It shows both pages with boxes on
the items and containers the verdict names: where each piece ends and starts,
the repeated items, the items that carry a continuation marker, the containers
that continue, the table and the container of each box in two forms, and the
caption of each caption link with the tables or figures it names on the other
page. Beside them are whether content continues, each piece's join, text join or
cell joins, level change, its cells that go on past the break, repeated header
rows, repeated items and markers, the continuing containers, the boxes in two
forms, the caption links, the verdict's reason, and whether the verifier's
verdict matches the kept verdict, with each difference when it doesn't, or that
no verifier ran. A break where a page has no content items says that no request
was made. Each review issue about a break links to its card.

Below the page breaks, the "Document" section starts with counts: the units in
the reading flow and how many are joined across pages, the decisions, the chains
joined and split, the outline's headings and what it left out or didn't match,
how many texts have a plain version and how many of those differ from the text,
the translations, the page furniture, containers, markers and repeats left out,
and what the verifier found. Then come the outline as a nested list, and one
card per unit in reading order, with its ID, kind, role, label, pages, container
and section, the units a caption captions, its content, its plain version and
translation, the page items it came from and its review issues. Page furniture,
decisions, containers, continuation markers, the content left out as repeats and
any pictures whose table cell couldn't be identified follow, then a table of the
model answers with each answer's checks, its verifier's review and its file. A
chain joined in windows of pages has a `chain window` row for each window below
its own row, with the window's pages, checks and verifier's review. Each review
issue of assembly or translation links to its unit's card.

Below the document, the "Domain schema" section gives the schema's source
(proposed by the model, edited by you in `schema_proposed.json`, or yours, given
with the `schema` setting), its file, the model, how many sections are mapped
and left out, whether the text before the first heading is mapped, left out or
absent, how many units and boxes have a place of their own, how many review
issues it has, and what the verifier found, or that no verifier ran. Then come
the schema as indented JSON and a table of the entries: the text before the
first heading, each section, then each unit and box with a place of its own.
Each row gives where the content sits in the outline, the unit or box, and the
schema path or the reason it is left out. A path to the root shows as
`the root`. Last is the model's answer with its checks and its verifier's
review. Each review issue of the domain schema links to the unit card it names
and gives the box, the schema path, or the text before the first heading.

Below the domain schema, the "Projection" section counts the windows, the
objects, the verbatim strings, the missing or excluded components by reason, and
the review issues, and says what the verifier found, or that no verifier ran.
Then come the filled domain as indented JSON, a table of the windows' answers
with their checks, their verifier's review and their files, a table of the
objects with the places they cite, the printed parts that no value accounts for,
section by section, and a table of the parts that values do account for. When
there are any, tables of the answers sent back for a verbatim string and of the
fields that answers gave different values follow. Each review issue of
projection gives the window, the JSON Pointer and the places it names, as its
`details` hold them, and links each place to its unit's card.

The report is a single page with no scripts, and it loads nothing from the
internet. It shows images from the `report/` and `figures/` folders next to it,
so keep them together if you move or share the report.

## run.json

`run.json` describes the latest run on the folder:

- `status`: `completed`, `paused` (stopped to be checked after a new survey,
  after page extraction wrote new page files, after page-break verification
  wrote new verdict files, after assembly asked for a decision, chain or outline
  before translation or the domain schema, after translation made new
  translations before the domain schema, or after the domain schema wrote a new
  proposal or mapping before projection), `failed`, `stopped`, `interrupted`, or
  `running` while the run is going
- `error`: why the run failed or stopped, if it did
- `steps`: what each step did, such as `completed`, `reused` or `skipped` (a
  step after a pause, or page-break verification, assembly, translation, the
  domain schema and projection when a page has no current page file), and how
  many requests it made. Page extraction says how many pages were selected,
  extracted and reused, and page-break verification (`page_breaks`) how many
  breaks the PDF has and how many were judged and reused. A run lists every step
  up to the last one it is to run, so a run that pauses lists the steps after
  the pause as `skipped`. `translation` is listed only while `translate_to` is
  set, `schema` only while `document_only` is off, and `projection` only while
  `document_only` and `schema_only` are off. A run that fails or stops lists no
  step after the one it ended in.
- `settings`: the settings the run used (never your API key)
- `cost`: what the run and the whole folder have spent. See
  [Control costs](../costs/#what-a-run-spent).
- `warnings`: problems that didn't stop the run, each with the step that was
  running
- `review`: the review list

### Warnings

Each warning has a `code`:

| Code                    | Meaning                                                                                                                                        |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `damaged_output`        | A saved file couldn't be read or had been changed, so it was made again                                                                        |
| `incomplete_accounting` | The spending history has a gap or a request with an unknown cost. See [Requests with an unknown cost](../costs/#requests-with-an-unknown-cost) |
| `max_cost_exceeded`     | The run could go over `max_cost`                                                                                                               |
| `missing_page_files`    | Some pages have no current page file, so nothing was judged or assembled, and no domain schema was made or filled                              |
| `other_pdf_in_folder`   | The folder held results for another PDF, which this run replaced                                                                               |
| `probe_unavailable`     | pydelity couldn't read the PDF's bookmarks, form fields or structure tags                                                                      |
| `unpriced_model`        | pydelity has no price for the model, so its costs aren't recorded                                                                              |
| `upload_fallback`       | Uploading the PDF failed, so it was sent inside each request instead                                                                           |

## The review list

The review list in `run.json` holds everything a person should check: the
survey's issues first, then the issues of each page with a current page file, in
page order, then each page break's issues in break order, then the document's,
assembly's before translation's, then the domain schema's, then projection's.
Each issue names the `step` (`survey`, `extraction`, `page_breaks`, `assembly`,
`translation`, `schema` or `projection`) and the `check` that found it, the
`page_index` it is on (or `null`), the `item_id` it is about (or `null`), a
`message` and the values involved in `details`. For a page break, `page_index`
is the page before the break, and the message names both pages, such as
`pages 4 and 5: ...`. An issue that comes from a check a kept answer still fails
also says why the answer was kept, in `left_because`: `model_kept` when the
model gave the failure again after being told about it, `retries_ran_out` when
no retries were left, and `rechecked` when pydelity found the failure while
checking a saved answer again. It is `null` on every other issue. `report.html`
shows the mark after the issue's message. See
[When an answer fails a check](../models-and-providers/#when-an-answer-fails-a-check).

**Checks the survey's answer still fails.** pydelity checks every survey answer,
for example that page ranges don't overlap and that every repeated line is
accounted for. It sends a failing answer back to the model, up to
`advanced.survey.check_retries` times. Whatever the last answer still gets wrong
goes on the list. The [Survey checks](../../reference/survey-checks/) reference
lists every check.

When the survey read the PDF in page ranges, each range's answer joins the
survey on its own pages only. A region, rotation, page numbering or
writing-direction range that a range's answer still gives outside its pages is
left out of the survey and goes on the list, such as
`regions: a region is on page index 0, but this request's page indexes are 2-3`.
See [Large PDFs](../models-and-providers/#large-pdfs).

The `artifact_label` check matters for page extraction. When the survey's answer
lists page furniture, such as a running header or a stamp, in its `artifacts`,
at least one of its labels must have the role `artifact`. The `other` label that
pydelity adds to every profile doesn't count. Without such a label, page
extraction gives running headers, footers and page numbers the label `other` and
lists `no_matching_label` issues for them. An answer that fails `artifact_label`
goes back to the model with the other failures. With the survey's verifier on, a
correction that fails it goes back to the verifier, and pydelity doesn't keep a
correction that still fails it. When the kept answer still fails it, the list
gets an `artifact_label` issue whose `details` give how many artifacts the
answer lists and the roles its labels have.

**Places where the survey and the measurements disagree.** pydelity gives the
survey's model what it measured as hints and keeps the model's reading, because
the model sees the pages and is usually the better judge. It never sends an
answer back for differing from a hint. Where the answer differs from what
pydelity measured, the page goes on the list:

- `rotation_differs`: the text on the page runs at an angle that needs a
  different rotation from the one the model gave.
- `page_number_differs`: the page shows a page number, in its text or in the
  PDF's page labels, that the model's page numbering doesn't give.

When the survey's verifier ran and passed the answer, or its correction was
kept, these differences are left off the list, because the verifier checked the
answer against the PDF. For a survey read in page ranges, this goes by the
verifier's review of the range that holds the page. Otherwise each one is
listed.

Read these two kinds of issue. Either side can be wrong. A number in a page's
text counts as its printed page number only when another page prints a number in
the same style that follows the same numbering, such as pages that print 5, 6
and 7 in turn. So a lone section number at the top of one page isn't taken for a
page number. The measurements can still take numbers in a table for page
numbers, or report page labels that number a cover page that prints no number.
`details.source` says whether the number came from the page's text (`text`) or
its page label (`page_label`). The model can also misread a page where the
measurements were right, and the review list is the only place that shows it.

**Checks a page's answer still fails.** Each page answer goes through the
[page extraction checks](../../reference/extraction-checks/), with retries.
Whatever the kept answer still gets wrong goes on the list, usually naming the
item.

**Places where a page and its hints disagree.** Page extraction compares each
answer with what pydelity measured in the PDF or the survey found, and keeps the
model's reading:

- `reading_order`: the items don't follow the writing direction the survey
  found.
- `artifacts`: a repeated line the survey found to be page furniture sits in no
  item with role `artifact`.
- `form_fields`: a fillable form field has no field item that names it, or its
  field item gives a value other than the one the PDF stores.
- `text_dropped` and `text_added`: a line of the PDF's stored text isn't in the
  answer, or a line of the answer isn't in the stored text.
- `text_outside_box`: a text item's box holds less than half of the stored text
  that matches its text. `item_id` names the item, and `details.share` gives the
  share inside its box. See
  [Text compared with the PDF's stored text](../page-extraction/#text-compared-with-the-pdfs-stored-text).
- `images_dropped`: an image the PDF places inside a table that no figure item
  covers. `item_id` is the table's item ID, and `details.box` gives the image's
  box on the 0–1000 grid of the upright page image. See
  [Pictures inside tables](../page-extraction/#pictures-inside-tables).
- `styles_differ`, with `styles` on: stretches of an item's text whose bold,
  italics, underline, strikethrough or color differ from the PDF's stored text.
  `item_id` names the item.
- `fills_differ`, with `styles` on: table cells or a box whose color differs
  from what the PDF draws behind it. `item_id` names the table or the box.

The message of `styles_differ` and `fills_differ` names up to five stretches or
cells, then says how many more there are. See
[Styles compared with the PDF](../page-extraction/#styles-compared-with-the-pdf).

These are listed on every page no verifier reviewed. On a page the verifier
reviewed, they are listed only when it didn't pass the page and its correction
wasn't used. As with the survey, either side can be wrong. See
[How a page is checked](../page-extraction/#how-a-page-is-checked).

**Checks a page-break verdict still fails.** Each verdict goes through the
[page-break checks](../../reference/page-break-checks/), with retries. Whatever
the kept verdict still gets wrong goes on the list, usually naming an item on
one of the two pages.

**Places where a verdict and the survey disagree.** `start_markers` lists a
piece whose start on the later page begins with one of the survey's markers of
where new units of content start. A piece that appends table rows, or whose
verdict names a continuation marker at its start, is not listed. The difference
is listed on every break no verifier judged, and on a break the verifier judged
only when its verdict differs from the kept verdict. Either side can be wrong.
See [How a verdict is checked](../page-breaks/#how-a-verdict-is-checked).

**Boxes in two forms.** Each box or table that a verdict records as a table on
one page and a container on the other (`mismatched_boxes`) goes on the list as a
`box_forms_differ` issue, with or without the verifier and whether or not the
two verdicts match. `details.earlier` and `details.later` give the box's IDs on
the two pages, and `details.verdict` says which verdict records it, `kept` or
`verifier`. `item_id` is the table's item ID, or `null` when the entry doesn't
name one table and one container. No piece joins such a box's content, so check
both pages in the report. See
[A box in two forms](../page-breaks/#a-box-in-two-forms).

**Problems a verifier found.** When the survey's or a page's verifier finds
problems and its correction isn't kept, each problem goes on the list as a
`verifier` issue. See
[Review answers with a verifier](../verifiers/#the-review-list-with-and-without-a-verifier).

**Places where the two verdicts for a break differ.** With page-break
verification's verifier on, each way its verdict differs from the kept verdict
goes on the list as a `verdicts_differ` issue. `details.field` names what
differs, which is `continues`, a `piece` only one verdict has, or a piece's
`end`, `start`, `join`, `text_join`, `cell_joins`, `continuing_cells` or
`repeated_header_rows`. `details.kept` and `details.verifier` hold each
verdict's value, and `details.item` and `details.entry` name where the piece
ends on the earlier page. When both verdicts give a split row the same number of
cell joins, each cell whose join differs is its own issue, and `details.cell`
gives the cell's position in its row, from 0. Each cell that goes on past the
break and that only one verdict names, or that the two verdicts join to a
different later cell or with a different text join, is its own issue too.
`details.row` and `details.cell` then give that cell's row in the earlier page's
table and its position in that row, from 0. The kept verdict is the first one,
so check the break in the report to see which reading is right. See
[Judge each break twice](../page-breaks/#judge-each-break-twice).

**Content no label fits.** When the survey gave no label for an item's role and
kind, the item gets the label `other`, and the page gets one `no_matching_label`
issue for each such role and kind.

**What assembly found.** Assembly's issues are listed below. Those that come
from a model's answer name its file in `details.file` and the answer's kind
(`chain`, `decision`, `outline` or `plain`) in `details.kind`:

- `chain_split`: the verdicts link items that assembly couldn't join, because
  the model said they don't read as one or its answer still failed a check, so
  each item is a unit of its own. `details` hold the chain's `items`, its
  `pages` and the `unit` it would have made.
- `heading_left_out`: a heading unit the outline leaves out, such as the title
  of a box, with the model's reason
- `contents_unmatched`: a contents-page entry or a bookmark that matches no
  heading in the outline, with the model's reason
- `verdict_not_applied`: a value in a break's verdict that assembly skipped, or
  applied only in part, such as a piece that names content its page doesn't
  have. No answer file goes with it. `details` hold the break's `pages`, the
  `verdict` the value is in (`kept` or `decision`), its `field` and the IDs it
  names. See [Repeats and markers](../assembly/#repeats-and-markers).
- `container_ancestry`: a unit or box whose enclosing boxes are incomplete, form
  a loop, or differ between its pages. Check the box links on each page.
- `coverage` with a `figure` in `details`: a picture that sat in a table cell on
  its page, where assembly couldn't identify the cell in the joined table.
  `details.source` gives the page item, row and cell it came from.
- `pages_as_text`: the outline's request, or its verifier's, was longer than the
  model's context window with the PDF, so it went again with the document's text
  in place of the PDF. `details.agent` gives the request's role, `outliner` or
  `verifier`, and `details.pages` the first and last page indexes the model saw
  as text, which are all of the PDF's pages. See
  [Large PDFs](../models-and-providers/#large-pdfs).
- the checks a decision, the outline or a batch of plain versions still fails,
  such as `tree` or `plain_versions`, and the problems assembly's verifier found
  when its correction wasn't used (`verifier`). A failure about an ID that a
  batch of plain versions didn't send is listed with no page.

The [assembly checks](../../reference/assembly-checks/) reference lists them
all. See [Assemble the document](../assembly/).

**What translation found.** Translation's issues are the checks a batch of
translations or of their plain versions still fails (`translations` and
`plain_versions`), such as a text the model gave no translation, and the
problems translation's verifier found when its correction wasn't used. A failure
about an ID the batch didn't send is listed with no page. See the
[translation checks](../../reference/translation-checks/) reference.

**What the domain schema found.** The domain schema's issues have `schema` as
their `step` and no item, and only a `section_left_out` issue has a page. They
are the checks a proposal or mapping still fails, such as `enums` for an enum
value that isn't printed in the document, each section the schema leaves out
(`section_left_out`), and the problems the domain schema's verifier found when
its correction wasn't used (`verifier`). `details.path` gives the JSON Pointer
of the schema node an issue is about, and `details.section` the heading unit of
the outline section. A `pages_as_text` issue says that the proposal, the mapping
or the verifier's review was made with the document's text in place of the PDF,
because the request with the PDF was longer than the model's context window. Its
`details` give the request's role in `agent` and the pages it saw as text in
`pages`. A `section_left_out` issue is on the section's first page, and its
`details` give the section's heading `unit`, its `heading_path`, its `pages` and
the model's `reason`. It never sends an answer back. With the pause on, a run
that writes a new proposal or mapping stops before projection, so you can check
that the schema leaves out nothing worth keeping before you pay for projection.
See the [domain schema checks](../../reference/schema-checks/) reference.

**What projection found.** Projection's issues have `projection` as their `step`
and no item, and only a `section_uncited` issue has a page. They are the checks
a window's answer still fails (`shape`, `places`, `citations` and `verbatim`),
the fields that two windows' answers gave different values (`values_differ`),
each part of `domain.json`'s value that doesn't fit the domain schema
(`domain_invalid`), each window whose answer cites none of its units
(`window_uncited`), each section with printed content that no value in
`domain.json` accounts for (`section_uncited`), and the problems projection's
verifier found when its correction wasn't used (`verifier`). A check's issue
gives the window in `details.window`, the JSON Pointer of the value in the
answer in `details.pointer`, and the places it is about in `details.places`. A
`values_differ` issue gives each value with its window in `details.values`, and
a `domain_invalid` issue the JSON Pointer of the value in `domain.json`. See the
[projection checks](../../reference/projection-checks/) reference, which gives
each issue's `details` in full.

Where a page number, a rotation or an item matters for your work, check the page
in the report against the PDF.

## Page files

Each page file in `pages/` holds one extracted page:

- `items`: the page's items in reading order, each with its `id`, `kind`,
  `role`, `label`, `bbox` in points on the page as displayed, and its content.
  [Extract pages](../page-extraction/#what-you-get) describes them.
- `containers`: the page's bordered or shaded boxes. Items inside one name it in
  `container`.
- `bbox_valid` on each item and container is `false` when the model's box can't
  be placed on the page. The report then draws no box, and a figure has no
  image.
- `checks`: each check's result on the kept answer, failures included
- `hints`: each hint's differences from the kept answer, whether or not the
  review list shows them
- `issues`: the page's review issues, the same ones `run.json` lists
- `verification`: `null` when no verifier reviewed the page. Otherwise the
  verifier's verdict as it gave it (`passed`, the `problems` it found and any
  `corrected` answer), whether the correction was used (`correction_applied`)
  and, if it wasn't, the checks it failed
- `text_comparison`: whether the items' text was compared with the PDF's stored
  text (`compared`), and if not, why
- `writing_direction`, `rotation` and `column_order`: how the page was read
- `inputs` and `fingerprint`: what the page was made from, which decides when it
  is reused. See [Rerun and resume](../reruns/#what-gets-reused).

A figure item's `figure.crop` names its image in `figures/`, cut from the page
with a 12-point margin around its box and turned upright.

With the `styles` setting on, each text in a page file has its styles as runs
beside it, such as an item's `styles` or a field's `prompt_styles`, and each
table cell and container has its `fill`. A run gives a stretch's `start` and
`end` in the text, counted in Unicode code points from 0, and its `bold`,
`italic`, `underline`, `strikethrough` and `color`. A color is `#rrggbb`. With
`styles` off, every list of runs is empty and every `fill` is `null`. See
[Styles and fills](../page-extraction/#styles-and-fills).

Every page file a verifier reviewed keeps its verdict, so you can count how
often the verifier passed pages, found problems and had its correction used.

## Verdict files

Each verdict file in `page_breaks/` holds one page break's verdict. It is named
after the two page indexes, so `page_breaks/0003-0004.json` is the break between
the fourth and fifth pages.

- `earlier_page_index` and `later_page_index`: the break's two pages
- `verdict`: the kept verdict, which is always the first judgment's, with
  `continues`, the continuing `pieces`, the continuing `containers`, the boxes
  given as a table on one page and a container on the other
  (`mismatched_boxes`), the caption links to the other page (`caption_links`)
  and the `reason`. [Verify page breaks](../page-breaks/#what-you-get) describes
  them.
- `judgment`: `model` when a model judged the break, or `no_content` when a page
  of the break has no content items, so nothing can continue and no request was
  made
- `checks`: each check's result on the kept verdict, failures included
- `hints`: the kept verdict's differences from the survey's start markers,
  whether or not the review list shows them
- `issues`: the break's review issues, the same ones `run.json` lists
- `verification`: `null` when no verifier ran. Otherwise the verifier's own
  verdict for the break (`verdict`), how many verdicts it took (`attempts`),
  each check's result on it (`checks`) and each way it differs from the kept
  verdict (`differences`), empty when the two match
- `inputs` and `fingerprint`: what the verdict was made from, which decides when
  it is reused. See [Rerun and resume](../reruns/#what-gets-reused).

Every verdict file the verifier ran on keeps both verdicts and their
differences, so you can count how often the two verdicts differ.

## document.json

`document.json` holds the whole PDF as one document. It is written when assembly
runs, and written again when translation runs.

- `units`: the reading flow, the document's units in reading order. Each unit
  has an `id` such as `u-p0003-007`, a `kind`, `role` and `label`, its content
  in the field its kind uses, and `pieces`, the page items it was made from,
  with their page and box. [Assemble the document](../assembly/#what-you-get)
  describes them.
- `furniture`: the page furniture, such as running headers and page numbers,
  outside the reading flow
- `outline`: the headings as a tree, in `nodes`, with the heading units it
  leaves out and the contents entries and bookmarks it doesn't match
- `containers`, `markers` and `left_out`: the boxes, the continuation markers
  and the content left out as repeats
- `unresolved_figures`: pictures whose table cell couldn't be identified after a
  repeat was left out
- `decisions`: the decisions at breaks whose two verdicts differ
- `issues`: the document's review issues, the same ones `run.json` lists
- `assembly`: what the document was made from (`inputs`), its `fingerprint`,
  each model answer with its checks and verifier review (`answers`), and whether
  the verifier was on in the run that assembled the document and reviewed every
  answer (`verified`)
- `translation`: the language, when the translations were made, what they were
  made from and each model answer, or `null` when the document holds no
  translations

To read the text in reading order, go through `units` in order. A unit's text is
in `text.text` for text, code and formulas, in each entry's `text.text` for a
list, and in each cell's `text.text` for a table. Every such text object also
holds `plain`, `translation` and `translation_plain`, or `null` where there is
none. A table cell lists the IDs of the figure units it shows in `figures`, and
each of those figures is also a unit of its own. `section_path_text` gives the
headings a unit sits under as printed. To find where a unit came from, look up
each of its `pieces` in the page files and in the report.

With the `styles` setting on, each text object also holds the runs of each of
its four texts, in `styles`, `plain_styles`, `translation_styles` and
`translation_plain_styles`, in the same form as in the page files. A text joined
from pieces on several pages keeps each piece's runs on the same characters. A
table cell's `fill` is the color behind it, and a container's `fill` the color
behind it on its first page. Plain versions and translations get their runs from
the model, which marks the words that match the styled words of the text they
come from. With `styles` off, every list of runs is empty and every `fill` is
`null`.

## schema_notes.json

`schema_notes.json` holds the domain schema in use and where the document's
content goes in it. It is written when the domain schema runs.

- `domain_schema`: the schema, as proposed or as read from its file, with every
  annotation kept
- `schema_source` and `schema_file`: where the schema came from, `proposed`,
  `edited` or `user`, and its file: `schema_proposed.json`, or the absolute path
  of your file
- `sections`: each section of the outline, with its heading unit (`unit`), the
  printed headings down to it (`heading_path`), and the JSON Pointer of the
  schema node its content fills (`path`) or the reason it is left out (`reason`)
- `before_first_heading`: where the text before the first heading goes, with a
  `path` or a `reason`, or `null` when the document has no such text
- `parts`: each unit or box whose content fills a different part of the schema
  from its section, with its ID (`id`), its pages, the printed headings of the
  section it sits in (`heading_path`) and its schema node (`path`)
- `checks` and `issues`: each check's result on the answer used, and the domain
  schema's review issues, the same ones `run.json` lists
- `answer` and `verified`: the model answer the notes come from, with its file
  in `schema/`, its checks and its verifier's review, and whether a verifier
  reviewed it
- `inputs` and `fingerprint`: what the notes were made from

`schema_proposed.json` holds the proposed schema alone, the same as
`domain_schema` in the notes of a proposal. Edit it, or copy it to use
elsewhere. See [Make the domain schema](../domain-schema/).

## domain.json

`domain.json` holds the domain schema filled with the document's content. It is
written when projection runs.

- `value`: the filled domain. Each string the schema marks `"x-verbatim": true`
  holds the printed text it copies or quotes.
- `objects`: each object in `value`, with its ID, its JSON Pointer (`pointer`),
  its schema node (`schema_path`) and the places and pages it cites
  (`citations`)
- `strings`: each verbatim string in `value`, with its JSON Pointer, the places
  it copies, whether it copies a whole text (`whole`), and that text's plain
  version and translation when it does. With the `styles` setting on, each
  string also has its runs (`styles`), with offsets into the string, and the
  `fill` of the innermost table cell or box that holds what it cites. A string
  that copies a whole text also has the runs of that text's plain version and
  translation (`plain_styles`, `translation_styles` and
  `translation_plain_styles`). See [What you get](../projection/#what-you-get).
- `domain_schema`, `schema_source` and `translation_language`: the schema that
  was filled, where it came from, and the language of the translations in
  `strings`
- `issues`: projection's review issues, the same ones `run.json` lists
- `answers` and `verified`: each window's answer, with its file in
  `projection/`, its checks and its verifier's review, and whether the verifier
  reviewed every answer
- `inputs` and `fingerprint`: what the domain was made from

`domain_coverage.json` lists, section by section, each printed part of the
reading flow that no value in `domain.json` accounts for, with its place, its
`component`, its characters (`start` and `end`), its pages and the reason.
`support` lists the parts that values do account for, with each value's JSON
Pointer. The file also lists the fields that answers gave different values
(`conflicts`) and the answers sent back for a verbatim string
(`verbatim_retries`). See
[Fill the domain schema](../projection/#the-coverage-report).

## pdf_facts.json

pydelity measures the PDF before calling any model and saves the results here
straight away. They stay even if you stop at the cost question or the run fails
later.

- `summary`: the facts as short lines of text, the same lines the survey's model
  gets
- `facts`: each page's text layer, text angle, writing direction and printed
  page number, plus the repeated lines, bookmarks, form fields and structure
  tags
- `facts.probe_errors`: any of these that couldn't be read

## pdf_survey.json

- `profile`: how the PDF's pages are laid out: page numbering, rotation, writing
  direction, languages, the labels for its kinds of content and where new units
  of content start. Page extraction builds on this.
- `proposal`: the rest of the model's answer: the regions it labeled on single
  pages, which repeated lines are page furniture such as running headers and
  which are content, and any notes
- `checks`: whether the kept answer passed each check, and how many answers it
  took. The kept answer is the survey's own, or the verifier's correction when
  it was kept.
- `hints`: the kept answer's differences from the measured facts
  (`rotation_differs` and `page_number_differs`), whether or not the review list
  shows them
- `issues`: the survey's review issues: the checks the kept answer still fails,
  for a survey in page ranges each range's answer outside its own pages, the
  places it differs from the measured facts unless the verifier passed it or its
  correction was kept, and the verifier's problems when its correction wasn't
  kept
- `ranges`: empty when the survey's requests carried the whole PDF. When the PDF
  was too long for one request, each page range the survey read, or its verifier
  reviewed, in order: its first and last page indexes, how many answers it took,
  its checks and its verifier's review. `profile`, `proposal`, `checks` and
  `hints` describe the joined answer
- `verification`: `null` when no verifier reviewed the survey as a whole, which
  includes a survey whose verifier reviewed it in page ranges. Otherwise the
  verifier's verdict, whether its correction was kept and how many verdicts it
  took, as for a page file
- `inputs`: what the survey was made from, which decides when it is reused
- `facts`: a copy of the measured facts the survey used
