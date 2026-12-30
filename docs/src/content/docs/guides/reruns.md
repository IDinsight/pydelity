---
title: Rerun and resume
description:
  What pydelity reuses when you run it again, what makes it redo the survey, a
  page, a page break, the document, the domain schema or projection, and how to
  pick up after a run that stopped or failed.
---

pydelity saves its results in the output folder as it works. When you run it
again on the same folder, it reuses what still fits and asks the model only for
the rest. A run that stopped keeps the answers it saved.

You can pay for the same work twice in these cases:

- A request was in progress when the run stopped. The provider may bill it, and
  the next run sends it again.
- A survey was read in page ranges, or a chain in windows, and the run stopped
  before the last one.
- A setting, the PDF, an earlier step's result or pydelity's own instructions
  changed what a request sends.
- A saved answer fails a strict check it hadn't failed before.
- You ran with `overwrite`. It redoes and pays for every step each time, even
  when you use it to repeat a run that failed.

Reusing answers also keeps the model's reading of the PDF fixed. The same
command on a new output folder, or with `overwrite`, asks again and can get
different labels, grouping, reading order, schema or values. See
[Two runs can differ](../outputs/#two-runs-can-differ).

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
`styles` extracts every page again. Later steps ask again only where the new
page files change what they send. Changing `concurrent_pages`,
`request_timeout_seconds` or `max_cost` reruns no page. If a figure image is
missing from `figures/`, the next run cuts it from the PDF again at no cost.

**Each verdict file** (`page_breaks/<NNNN>-<NNNN>.json`) is reused as long as
everything that break's verdict was made from is unchanged:

- the PDF's content
- what the request shows of the break's two pages: their images, items and
  containers
- the survey's notes on how content continues across pages and its start markers
- page-break verification's model: `advanced.page_breaks.model`, else `model`,
  else the default
- `advanced.page_breaks.instructions`
- `advanced.page_breaks.effort`, `check_retries` and `max_output_tokens`
- the page-break verification instructions and the page image settings built
  into pydelity, which a newer release may change

When a page is extracted again, the breaks next to it are judged again only if
the new page file changes what their requests show. Otherwise pydelity updates
the verdict files at no cost. Changing a page-break verification setting judges
every break again but redoes neither the survey nor any page. Changing
`concurrent_breaks`, `request_timeout_seconds` or `max_cost` judges no break
again.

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
decision and chain is asked about again only when what its request shows
changes, or when assembly's settings change. The outline is asked for again when
a heading, a contents page, a bookmark or the survey's profile changes. A plain
version is reused for the same text, styles and language. Changing assembly's
model, instructions, `effort`, `check_retries` or `max_output_tokens` asks for
every answer again. Changing `keep_page_furniture` asks the model for nothing
again, and turning `plain_text` on asks only for the plain versions that aren't
saved. A chain joined in windows is saved once its last window is joined. See
[Assemble the document](../assembly/#answers-are-saved-as-they-come).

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
used before, reuses its saved answer. pydelity replaces an edited
`schema_proposed.json` only when an `overwrite` run reaches the domain schema
with no `schema` set. A run gets there with the pause off and every page
selected. `apropose_schema` and `aproject` never pause, so they get there with
the pause on too. To be safe, keep your edit in a file of its own and name it in
`schema`. See
[Edit the proposed schema](../domain-schema/#edit-the-proposed-schema).

**Projection** saves each window's answer in `projection/`. The next run reuses
it as long as everything the window's request was made from is unchanged:

- the window's printed text and figure descriptions, with each unit's schema
  node, boxes and place in the outline, which window of its section it is when
  the section is cut, and with `styles` on, its styles and fills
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
changes what the other was made from.

Results made with [recovery](../page-extraction/#covered-and-concealed-content)
on are kept apart in `recovered/<SHA-256>/`, with their own report and their own
`schema_proposed.json`. Switching recovery on or off reuses the survey and any
results already made with that setting. See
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
them again later reuses them. `run.json` and the report cover every page with a
current page file, and the counts for page extraction cover the selected pages.
`pydelity.load` returns the results that the latest run or step function
confirmed. The next full run brings back the others at no cost when nothing they
were made from changed.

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
first ones, and they can read the PDF differently. Before you overwrite results
you have checked or edited, copy the output folder, or set a new `output_dir`.

`overwrite` deletes the answer files pydelity wrote in `assembly/`,
`translation/`, `schema/` and `projection/` before their steps' first requests,
so it also drops the plain versions and translations that `document.json` held.
Other files you put in those folders stay. In the same way it removes the
`schema_proposed.json` that pydelity wrote. Without `schema` set, the new
proposal also replaces an edited `schema_proposed.json`, and the edit is gone
even if the run fails later. See
[Keep your edit when you use overwrite](../domain-schema/#keep-your-edit-when-you-use-overwrite).
The upload is still reused, and `cost.jsonl` and `cost_state.json` keep the
folder's spending.

With the pause on, an `overwrite` run redoes the survey and then pauses. It
doesn't reach the domain schema, so an edited `schema_proposed.json` stays.
Leave `--overwrite` off on the next run, and set `overwrite` to `false` if your
config file turns it on, or the survey is redone again. The message at the pause
says so too. That next run reuses each page file whose inputs the new survey
didn't change. To redo every step, every page included, in one run, add
`--no-pause`:

```sh
pydelity document.pdf --overwrite --no-pause
```

If that run stops or fails, don't repeat the command. It would pay for every
step again. See
[After an overwrite run that stopped or failed](#after-an-overwrite-run-that-stopped-or-failed).

`overwrite` covers the selected pages only. To redo some pages, select just
those:

```sh
pydelity document.pdf --overwrite --no-pause --pages 4
```

This redoes the survey too, because `overwrite` redoes every step. It judges no
page break and assembles nothing, because with `overwrite` only the pages
extracted in this run have a current page file. Run again without `--overwrite`
and `--pages` to judge the breaks, assemble the document, make the domain schema
and fill it. If your config file sets `overwrite` or `pages`, take them out
first. That run reuses the new survey, the pages you redid and any other page
files that still fit.

Don't select the missing pages with `overwrite` still on. Each such run pays for
the survey again and counts only its own pages, so it doesn't assemble the
document either. If the run without `overwrite` stops because it can't use an
edited `schema_proposed.json`, see
[Edit the proposed schema](../domain-schema/#edit-the-proposed-schema).

## After a run that stopped or failed

A run can end early because you answered no, it hit `max_cost`, the provider
failed, the survey, a page, a page break, assembly, translation, the domain
schema or projection had no usable answer, or you pressed Ctrl+C. In each case
`run.json` records how it ended and why, and each page file, verdict file and
answer file written before the run ended stays. With a verifier on, the survey
and each page are saved only after their review, so their answers are asked for
again if the run stops before it. The other steps save each answer before its
review. `document.json` is written only when assembly or translation finishes,
so a run that ends in either step leaves the earlier `document.json` as it was.
In the same way, `schema_proposed.json` and `schema_notes.json` are written only
when the domain schema has its answer, and `domain.json` and
`domain_coverage.json` only when projection has every window's answer.

To continue, run the same command again with `overwrite` off. Keep the PDF, the
output folder and the other settings the same, including `--recover-obscured` if
you used it. pydelity reuses the saved facts, upload, survey, page files,
verdict files and answers, and redoes only what is missing. Money already spent
in the folder still counts toward `max_cost`. If the run that ended early had
`overwrite` on, first read
[After an overwrite run that stopped or failed](#after-an-overwrite-run-that-stopped-or-failed).

A request that was in progress when the run stopped is sent again, and the
provider may bill both. pydelity can't tell what the first one cost, so a later
run with `max_cost` set counts as possibly over the limit, however high it is.
The command asks before it sends requests, or goes ahead with `--yes`. Python
needs `allow_over_max_cost=True`. See
[Requests with an unknown cost](../costs/#requests-with-an-unknown-cost).

A survey read in page ranges is saved only once every range has its answer, and
a chain joined in windows of pages only once every window has its answer. A run
that stops part way through the ranges or windows asks for all of them again.
The answers of the outline and the domain schema made with the document's text
in place of the PDF are saved and reused like any other. See
[Large PDFs](../models-and-providers/#large-pdfs).

Each run replaces `run.json` and `report.html`, so they describe the latest run.
A function that runs one step, such as `pydelity.extract`, writes neither. It
removes `report.html`, since the report may no longer match the results, and the
next run writes both again. `cost.jsonl` keeps every run's requests.

### After an overwrite run that stopped or failed

Each run with `overwrite` starts from the survey and pays for every step. It
doesn't skip the steps that an earlier `overwrite` run finished. If this command
fails during projection:

```sh
pydelity document.pdf --overwrite --no-pause
```

leave `--overwrite` off to go on. This run asks only for what is missing:

```sh
pydelity document.pdf --no-pause
```

If your config file has `overwrite: true`, change it to `false` first. The
command has no option that turns it off. In Python, `overwrite=False` turns it
off whatever the file says:

```python
import pydelity

result = await pydelity.arun("document.pdf", overwrite=False, pause=False)
```

When a run with `overwrite` on stops with exit code 3, the command prints this
reminder:

```text
With overwrite on, paid work starts again at the survey. --yes (-y) accepts that work without asking. To resume, omit --overwrite (-o) and set overwrite to false in your config file (overwrite=False in Python). The next run can reuse matching files, including earlier results. Spending in this folder still counts toward max_cost.
```

The command prints no such reminder after a run that fails or that you cancel,
so turn `overwrite` off yourself. If the run stopped at `max_cost`, turn
`overwrite` off and look at the new estimate before you raise the limit or add
`--yes`. With `--yes`, the command doesn't ask before it pays for the plan.

The run without `overwrite` finishes the document, but it doesn't always finish
the refresh. It also reuses earlier results that the failed run hadn't replaced,
as long as they still fit. If the failed run had read only page 1 again, the
other pages can keep their earlier page files, and the new document then mixes
both readings.

To redo everything and still be able to continue after a failure, use a new
output folder in place of `overwrite`:

```sh
pydelity document.pdf --no-pause --output-dir pydelity-output/document-new
```

If this run fails, run the same command again. The new folder holds no earlier
results, and the first folder stays as it was. `max_cost` counts each folder's
spending separately.

Use `--overwrite` again only when you want to pay for every step once more.

## Damaged or leftover files

pydelity writes each file in full to a temporary file and then moves it into
place, so an interrupted run never leaves a half-written output, page file,
figure image, verdict file, answer file or `document.json`. A later run removes
the temporary files it has a record of.

`current.json` records which files hold current results, with a hash of each.
Don't edit it, delete it or copy it between folders. pydelity can't use an
output folder whose `current.json` is missing or invalid, even with
`--overwrite`. Set a new `output_dir` instead.

Change files in the output folder only while no run is going. What happens after
you edit or damage a saved file depends on the file:

- `pdf_facts.json`, `document.json`, `schema_notes.json`, `domain.json`,
  `domain_coverage.json` and `run.json` are made again at no cost.
- `pdf_survey.json`, a page file or a verdict file is made again with new
  requests.
- An answer file in `assembly/`, `translation/`, `schema/` or `projection/`
  stops the run with an `OutputError` that says
  `Cannot replace an unrecognized output.` The error doesn't name the file, but
  the warning before it does. That warning can say that pydelity is asking for
  the answer again. Nothing is sent. Delete the file and run again with
  `overwrite` off, and only that answer is asked for again. With `overwrite`,
  the run can pay for earlier steps before it stops.
- An image in `figures/` also stops the run. Delete it, and the next run cuts it
  from the PDF again at no cost.
- `report.html` or a file in `report/` is not replaced, and the run may write no
  new report. Delete the edited file to get one.
- An edited `schema_proposed.json` counts as your schema, and one that can't be
  used stops the run. See
  [Edit the proposed schema](../domain-schema/#edit-the-proposed-schema).

If an interruption cut off the last line of `cost.jsonl`, pydelity skips that
line with a warning. Any other damaged line stops every run on the folder with
an `OutputError`. Don't edit or delete `cost.jsonl` or `cost_state.json`.

## One PDF per folder, one run at a time

An output folder holds the results for one PDF. If you point a run at a folder
that holds results for a different PDF, pydelity warns you and replaces them.
Page files of the other PDF that the run doesn't replace stay in `pages/`, but
`run.json`, the report and `pydelity.load` leave them out. The folder's earlier
spending still counts toward `max_cost`, because it stays in `cost.jsonl`. If
the folder holds a `schema_proposed.json` you edited for the other PDF, a run
that makes the domain schema stops before any request. Use a separate output
folder for each PDF.

Run only one pydelity run on an output folder at a time. pydelity doesn't detect
two runs on the same folder, and they can overwrite each other's files. Runs on
different folders can go at the same time.

On Windows, pydelity can't replace a file while another program has it open. If
a run fails with an error naming a file in the output folder, close the program
that has it open and run again with `overwrite` off.
