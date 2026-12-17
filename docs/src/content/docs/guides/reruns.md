---
title: Rerun and resume
description:
  What pydelity reuses when you run it again, what makes it redo the survey, a
  page, a page break, the document, the domain schema or projection, and how to
  pick up after a run that stopped or failed.
---

pydelity saves each result in the output folder as soon as it has it. When you
run it again on the same folder, it reuses what still fits and only redoes the
rest. So you never pay twice for the same survey, page, page break or model
answer, and a run that stopped can carry on where it left off.

## What gets reused

**The measured facts** (`pdf_facts.json`) are reused as long as the PDF's
content is unchanged. pydelity compares a SHA-256 hash of the file, so renaming
or moving the PDF doesn't matter here. A newer pydelity that measures PDFs
differently measures them again.

**The survey** (`pdf_survey.json`) is reused as long as everything it was made
from is unchanged:

- the PDF's content, by its SHA-256 hash, so renaming or moving the PDF doesn't
  matter here
- the measured facts
- the survey's model: `model`, or the default when it isn't set
- `languages` and `advanced.survey.instructions`
- `advanced.survey.effort`, `check_retries` and `max_output_tokens`
- the survey instructions built into pydelity, which a newer release may change

Changing any of these runs the survey again, at full cost. Changing anything
else, such as `max_cost`, `provider_retries`, `request_timeout_seconds`,
`expiry_hours`, `pages` or any page extraction setting, keeps the saved survey.

**Each page file** (`pages/<NNNN>.json`) is reused as long as everything that
page's extraction was made from is unchanged:

- the PDF's content
- what the survey found for that page: its writing direction and rotation, the
  survey's labels and languages, and which of the page's repeated lines are page
  furniture
- the page's measured facts and fillable form fields
- page extraction's model: `advanced.extraction.model`, else `model`, else the
  default
- `advanced.extraction.instructions`, `neighbor_pages` and `spelling_guide`
- `advanced.extraction.effort`, `check_retries` and `max_output_tokens`
- `styles`
- the page extraction instructions and the page image settings built into
  pydelity, which a newer release may change

So a new survey reruns only the pages whose results it changed. Changing
`styles` extracts every page again, and so runs every later step again. Changing
`concurrent_pages`, `request_timeout_seconds` or `max_cost` reruns no page. A
page file that names a figure image no longer in `figures/` counts as damaged
and is extracted again.

**Each verdict file** (`page_breaks/<NNNN>-<NNNN>.json`) is reused as long as
everything that break's verdict was made from is unchanged:

- the PDF's content
- the page files of the break's two pages, byte for byte
- the survey's notes on how content continues across pages and its start markers
- page-break verification's model: `advanced.page_breaks.model`, else `model`,
  else the default
- `advanced.page_breaks.instructions`
- `advanced.page_breaks.effort`, `check_retries` and `max_output_tokens`
- the page-break verification instructions and the page image settings built
  into pydelity, which a newer release may change

A page extracted again is a new page file, even when its items come out the
same, so both breaks next to it are judged again, and no other break is.
Changing a page-break verification setting judges every break again but redoes
neither the survey nor any page. Changing `concurrent_breaks`,
`request_timeout_seconds` or `max_cost` judges no break again.

**The document** (`document.json`) is reused as long as everything it was
assembled from is unchanged:

- the PDF's content
- every page file and verdict file, byte for byte
- the survey's profile and the PDF's bookmarks
- assembly's model: `advanced.assembly.model`, else `model`, else the default
- `advanced.assembly.instructions` and `keep_page_furniture`, and `plain_text`
- `advanced.assembly.effort`, `check_retries` and `max_output_tokens`
- `styles`
- the assembly instructions and the page image settings built into pydelity,
  which a newer release may change

When it isn't reused, assembly builds it again from **the answers saved in
`assembly/`**, and asks the model only for the answers that are missing. Each
decision and chain is asked about again only when its own pages, verdicts or
assembly's settings change, so a page extracted again asks again only about the
decisions and chains on that page. The outline is asked for again when a
heading, a contents page, a bookmark or the survey's profile changes. A plain
version is reused for the same text, styles and language. Changing assembly's
model, instructions, `effort`, `check_retries` or `max_output_tokens` asks for
every answer again. Changing `keep_page_furniture` asks the model for nothing
again, and turning `plain_text` on asks only for the plain versions that aren't
saved. See [Assemble the document](../assembly/#answers-are-saved-as-they-come).

**The translations** in `document.json` are reused as long as the document they
were made for, `translate_to`, `plain_text`, `styles` and translation's model,
`instructions`, `effort`, `check_retries` and `max_output_tokens` are unchanged.
Otherwise translation reuses each answer saved in `translation/` for the same
text, styles and language, and sends only the other texts. A document assembled
again therefore sends only its new or changed texts.

Turning `plain_text` off, or leaving `translate_to` unset, keeps the plain
versions and translations `document.json` already holds for the text that has
not changed. See [Plain versions](../assembly/#plain-versions) and
[Change the language or turn it off](../translation/#change-the-language-or-turn-it-off).

**The domain schema** (`schema_proposed.json` and `schema_notes.json`) is reused
as long as everything it was made from is unchanged:

- the evidence pack pydelity makes from `document.json`: its outline, boxes,
  units and page furniture, with the text as printed, and with `styles` on, the
  styles and fills
- the PDF's content
- the domain schema's model: `advanced.schema.model`, else `model`, else the
  default
- `advanced.schema.instructions`
- `advanced.schema.effort`, `check_retries` and `max_output_tokens`
- for a schema of yours or an edited `schema_proposed.json`, the schema, apart
  from spacing and key order
- the domain schema instructions built into pydelity, which a newer release may
  change

The evidence pack holds no plain versions or translations, so new translations,
`translate_to` or `plain_text` ask the model for nothing again. Otherwise the
step reuses the answer saved in `schema/` for the same inputs, and asks the
model only when there is none. So going back to the proposal, or to a schema you
used before, reuses its saved answer. pydelity never replaces an edited
`schema_proposed.json` unless an `overwrite` run reaches the domain schema,
which needs the pause off. See
[Edit the proposed schema](../domain-schema/#edit-the-proposed-schema).

**Projection** saves each window's answer in `projection/`. The next run reuses
it as long as everything the window's request was made from is unchanged:

- the window's printed text, with each unit's schema node, and which window of
  its section it is when the section is cut, and with `styles` on, its styles
  and fills
- its context: the headings above its first unit, and the page furniture printed
  on its pages
- the answer form, which pydelity makes from the domain schema
- projection's model: `advanced.projection.model`, else `model`, else the
  default
- `advanced.projection.instructions`
- `advanced.projection.effort`, `check_retries` and `max_output_tokens`
- the projection instructions built into pydelity, which a newer release may
  change

A new schema, an edited one or new notes change the answer form or the windows,
and only the windows they change ask the model again. A window's text holds no
plain versions or translations, so new ones ask for nothing again, and the next
run copies them into `domain.json`'s `strings`. `domain.json` and
`domain_coverage.json` are reused as they are when nothing they were made from
changed, and otherwise merged again from the saved answers. See
[Fill the domain schema](../projection/#answers-are-saved).

By default the output folder is named after the PDF, so a renamed PDF also gets
a new, empty output folder unless you set `output_dir`.

The verifier settings are not among these inputs. With the survey's or page
extraction's verifier on, a saved survey or page file that no verifier reviewed
is made again with the verifier. With page-break verification's verifier on, a
saved verdict file without a second judgment keeps its verdict, and only the
second judgment is made. With assembly's, translation's, the domain schema's or
projection's verifier on, a saved answer that no verifier reviewed keeps its
answer and gets only the verifier's review. With a verifier off, saved outputs
are reused whether or not a verifier ran on them. Changing one step's verifier
setting redoes another step's output only when the first step's new output
changes what the other was made from. See
[Turn a verifier on or off later](../verifiers/#turn-a-verifier-on-or-off-later).

**The upload** of the PDF to the provider (`uploads.json`) is reused while at
least an hour is left before the provider deletes it. See
[How long the provider keeps your PDF](../models-and-providers/#how-long-the-provider-keeps-your-pdf).

When a run reuses a step, that step makes no model request and costs nothing.
The command's summary shows the step as `reused`, for page extraction how many
pages were extracted and reused, for page-break verification how many breaks
were judged and reused, for assembly and translation what the document holds,
for the domain schema where the schema came from and where the sections, units
and boxes go, and for projection how many windows were asked for and reused:

```text
Run completed: survey reused, extraction reused (2 pages selected: 0 extracted, 2 reused), page_breaks reused (1 break: 0 judged, 1 reused), assembly reused (31 units in the reading flow, 0 outside it; outline of 2 headings, reused; 0 plain versions made), schema reused (proposed schema; 2 sections mapped, 0 left out; 0 units and boxes placed on their own; 0 issues), projection reused (1 window, 0 asked, 1 reused; 14 objects; 18 uncited places; 0 issues); cost $0.00 this run, ...
```

## Change the pages you select

Selecting more pages extracts only the pages without a page file that still
fits. Selecting fewer leaves the other pages' files in `pages/`, so selecting
them again later reuses them. `run.json` and the report cover the pages selected
in the latest run. `pydelity.load` returns every page file in the folder that
was made from the folder's PDF.

Page-break verification, assembly, the domain schema and projection need a
current page file for every page of the PDF, whichever pages you select. See
[Every page needs a page file](../page-breaks/#every-page-needs-a-page-file).

## Redo everything

To measure, survey, extract, judge the page breaks, assemble, translate, make
the domain schema and fill it again even though nothing changed, use
`overwrite`:

```sh
pydelity document.pdf --overwrite
```

```python
import pydelity

result = await pydelity.arun("document.pdf", overwrite=True)
```

A new survey, new page files, new verdicts and new answers cost as much as the
first ones. `overwrite` empties `assembly/`, `translation/`, `schema/` and
`projection/` before their steps' first requests, so it also drops the plain
versions and translations that `document.json` held. Before it empties
`schema/`, it removes the `schema_proposed.json` that pydelity wrote. Without
`schema` set, the new proposal also replaces an edited `schema_proposed.json`.
The upload is still reused.

With the pause on, an `overwrite` run redoes the survey and then pauses. It
doesn't reach the domain schema, so an edited `schema_proposed.json` stays.
Leave `--overwrite` off on the next run, or the survey is redone again. That
next run reuses each page file whose inputs the new survey didn't change. To
redo every step, every page included, in one run, add `--no-pause`:

```sh
pydelity document.pdf --overwrite --no-pause
```

`overwrite` covers the selected pages only. To redo some pages, select just
those:

```sh
pydelity document.pdf --overwrite --no-pause --pages 4
```

This redoes the survey too, because `overwrite` redoes every step. It judges no
page break and assembles nothing, because with `overwrite` only the pages
extracted in this run have a current page file. Run again without `--overwrite`
and `--pages` to judge the breaks, assemble the document, make the domain schema
and fill it.

## After a run that stopped or failed

A run can end early because you answered no, it hit `max_cost`, the provider
failed, the survey, a page, a page break, assembly, translation, the domain
schema or projection had no usable answer, or you pressed Ctrl+C. In each case
`run.json` records how it ended and why, and anything already finished stays
saved, including each page file, verdict file and model answer written before
the run ended. `document.json` is written only when assembly or translation
finishes, so a run that ends in either step leaves the earlier `document.json`
as it was. In the same way, `schema_proposed.json` and `schema_notes.json` are
written only when the domain schema has its answer, and `domain.json` and
`domain_coverage.json` only when projection has every window's answer.

To continue, run the same command again. pydelity reuses the saved facts,
upload, survey, page files, verdict files and answers, and redoes only what is
missing. Money already spent in the folder still counts toward `max_cost`.

A survey read in page ranges is saved only once every range has its answer, and
a chain joined in windows of pages only once every window has its answer. A run
that stops part way through the ranges or windows asks for all of them again.
The answers of the outline and the domain schema made with the document's text
in place of the PDF are saved and reused like any other. See
[Large PDFs](../models-and-providers/#large-pdfs).

Each run replaces `run.json` and `report.html`, so they describe the latest run.
`cost.jsonl` keeps every run's requests.

## Damaged or leftover files

pydelity writes each file in full to a temporary file and then moves it into
place, so an interrupted run never leaves a half-written output, page file,
figure image, verdict file, answer file or `document.json`. Temporary files left
by an interruption are removed by a later run.

If a saved file is damaged anyway, for example after being edited by hand,
pydelity warns you and redoes the step, page, page break or answer that writes
it. `schema_proposed.json` is the exception: a file that isn't valid JSON counts
as your edit and stops the run. See
[Edit the proposed schema](../domain-schema/#edit-the-proposed-schema). A
damaged last line in `cost.jsonl` is skipped with a warning. A damaged line
anywhere else in `cost.jsonl` stops every run on the folder with an
`OutputError` that names the line. Fix that line, or use a new output folder.

## One PDF per folder, one run at a time

An output folder holds the results for one PDF. If you point a run at a folder
that holds results for a different PDF, pydelity warns you and replaces them.
Page files of the other PDF that the run doesn't replace stay in `pages/`, but
`run.json`, the report and `pydelity.load` leave them out. The folder's earlier
spending still counts toward `max_cost`, because it stays in `cost.jsonl`.

Run only one pydelity run on an output folder at a time. pydelity doesn't detect
two runs on the same folder, and they can overwrite each other's files. Runs on
different folders can go at the same time.

On Windows, pydelity can't replace a file while another program has it open. If
a run fails with an error naming a file in the output folder, close the program
that has it open and run again.
