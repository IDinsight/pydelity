---
title: Assemble the document
description:
  See how pydelity joins the pages into one document, what it needs before it
  starts, and how each model answer is checked.
---

Assembly is the step after page-break verification. It reads every page file and
every break's verdict and writes `document.json`, the whole PDF as one document
in reading order. Code follows the verdicts, copies the content from the page
files and keeps the records. A model decides what code can't:

- how the items that the verdicts link across pages join into units, such as a
  paragraph, list or table that runs over a page break
- how the headings nest, as the document's outline
- the plain version of each text
- at a break whose two verdicts differ, what the break's verdict is

Each answer is checked in code. If you turn on assembly's verifier, a second
request reviews each answer and can correct it. Assembly changes no page file
and no verdict file.

## What you get

`document.json` holds the document's units in reading order in `units`. A unit
is one item from a page file, or items joined across pages. A paragraph that
runs over a page break is one text unit, and a table that carries on over three
pages is one table unit. Each unit holds:

- its ID, `u-` and the ID of its earliest item, such as `u-p0003-007`
- its `kind`, `role` and `label`. A unit made from one item has that item's. A
  unit built from a chain's answer has the kind the answer gives it, and the
  role and label of its earliest item of that kind, or of its earliest item when
  none has that kind.
- its content, in the one field its kind uses: `text` for text and code,
  `entries` for a list, `table` for a table, `figure`, `field`, or `latex` and
  `text` for a formula
- the pages it was made from (`pages`), whether it joins items from more than
  one page (`joined`), and each page item it was made from (`pieces`), with the
  item's page, ID and box, so you can trace every unit back to the page
- the outline headings it sits under (`section_path` and `section_path_text`)
- the document container that directly holds all its pieces (`container`), or
  `null` when they don't share one, and for a caption, the units it captions
  (`caption_of`), one for each part of a table or figure printed in parts. A
  caption's units on its own page come first, then the tables and figures it
  names on the page before or after, as the verdicts link them. See
  [Captions across a break](../page-breaks/#captions-across-a-break).

A list entry's ID is its unit's ID and its position from 1, such as
`u-p0003-007.2`. Its `level` says how deeply it is nested, from 0 for the top
level, and a list joined across pages keeps its depth. See
[Lists across pages](#lists-across-pages). A table unit has `header_rows` and
rows of cells, with `col_span` and `row_span` as in HTML. A figure unit points
at its image in `figures/`.

A table joined across pages whose first piece is a heading, such as a box title
the model puts in the table's first row, is a table unit with its table pieces'
role and label. The outline never takes it for a heading, and no unit's
`section_path` names it.

A table cell lists the figure units it shows in `figures`. For a table joined
across pages, these are first the pictures the model places in the cell, then
the pictures page extraction placed in the page cells it holds (see
[Extract pages](../page-extraction/#what-you-get)). For a table on one page,
they are the pictures page extraction placed in that cell. Each picture stays a
figure unit of its own, where its item is in reading order, after its table.
When a verdict leaves out a page cell as a repeat, the cell that keeps its text
lists the picture. If no such cell can be found, `unresolved_figures` records
the picture and the page cell it came from, and a `coverage` issue goes on the
review list. A picture with role `artifact` is listed by its cell, and its unit
sits in `furniture` unless `keep_page_furniture` is on.

Every string of the document's words is an object with the text as printed and
what pydelity adds to it:

```json
{
  "caption_of": null,
  "container": null,
  "entries": null,
  "field": null,
  "figure": null,
  "id": "u-p0003-007",
  "joined": true,
  "kind": "text",
  "label": "Paragraph",
  "latex": null,
  "pages": [3, 4],
  "pieces": [
    {
      "bbox": [72.0, 640.2, 523.3, 742.8],
      "bbox_valid": true,
      "container": null,
      "entries": null,
      "item": "p0003-007",
      "page_index": 3,
      "status": "root"
    },
    {
      "bbox": [72.0, 72.0, 523.3, 118.4],
      "bbox_valid": true,
      "container": null,
      "entries": null,
      "item": "p0004-001",
      "page_index": 4,
      "status": "root"
    }
  ],
  "role": "body",
  "section_path": ["u-p0002-001", "u-p0003-002"],
  "section_path_text": ["2. Phonics", "2.1 Consonant sounds"],
  "table": null,
  "text": {
    "language": "en",
    "plain": "Digraphs that make the f sound (e.g. 'ph' as in elephant, 'gh' as in laugh) come next.",
    "plain_styles": [],
    "source_languages": ["en", "en"],
    "styles": [],
    "text": "Digraphs that make the /f/ sound (e.g. 'ph' as in elephant, 'gh' as in laugh) come next.",
    "translation": null,
    "translation_plain": null,
    "translation_plain_styles": [],
    "translation_styles": []
  }
}
```

`text` is the text as printed, `language` its language from page extraction,
`plain` its plain version and `translation` and `translation_plain` its
translation and the translation's plain version. `source_languages` gives the
language of each page text a joined text came from. A figure's description has
the language page extraction gave the description, and the text printed inside
the figure has the figure item's language, so the two can differ. See
[Plain versions](#plain-versions) and [Translate the document](../translation/).

With the `styles` setting on, `styles` holds the runs of the printed text, in
the same form as in the page files, and `plain_styles`, `translation_styles` and
`translation_plain_styles` the runs of the other three. A table cell and a
container also have their `fill`, the color behind them as `#rrggbb`, or `null`.
With `styles` off, as in this example, the four lists are empty and every `fill`
is `null`. See [Styles and fills](../page-extraction/#styles-and-fills).

A unit joined from pieces on several pages keeps each piece's runs on the same
characters, also where the join drops whitespace, adds a space or line break, or
removes a hyphen at a line's end. A space or line break added between two pieces
takes their style when both have the same one, and no style otherwise. The same
holds for table cells joined across a page break.

Beside the units, `document.json` holds:

- `furniture`: page furniture, such as running headers, footers and page
  numbers, outside the reading flow. See [Page furniture](#page-furniture).
- `outline`: the headings as a tree. See [The outline](#the-outline).
- `containers`: the bordered or shaded boxes, each with its ID, `c-` and the ID
  of its first page container, such as `c-p0003-c01`, and the page containers it
  is made of. A box that continues across pages is one container.
- `left_out`: the content the verdicts name as repeats and that the document
  holds once, such as a table header printed again on each page. See
  [Repeats and markers](#repeats-and-markers).
- `markers`: the words or symbols that say content continues, such as
  "(continued)", with the unit that holds each one.
- `unresolved_figures`: pictures whose table cell couldn't be identified after a
  repeat was left out.
- `decisions`: the decisions at breaks whose two verdicts differ. See
  [Breaks whose verdicts differ](#breaks-whose-verdicts-differ).
- `issues`: assembly's and translation's review issues.
- `assembly`: what the document was made from, its fingerprint, and each model
  answer with its checks and its verifier's review.
- `translation`: how the translations were made, or `null` when there are none.

The [document.json reference](../../reference/document-json/) lists every field.
[Read document.json](../outputs/#documentjson) shows how to find your way around
it.

## Check the verdicts first

By default, a run in which page-break verification writes at least one new
verdict file stops before assembly. Its summary ends like this:

```text
Paused after page-break verification wrote new verdict files. Check page_breaks/ and report.html, then run pydelity again to assemble the document, or pass --no-pause (pause=False in Python) to run every step at once.
```

Assembly joins what the verdicts link, so check the verdicts in `report.html`
before you pay for assembly. Then run the same command again. The next run
reuses the survey, the page files and the verdicts and goes on to assembly.

A new PDF therefore takes up to six runs: the survey, page extraction,
page-break verification, assembly, the domain schema, then projection. With
`translate_to` set it can take seven, because a run that made new translations
stops again before the domain schema. The run that assembles the document goes
on to the domain schema, or to translation when `translate_to` is set, unless
assembly asked the model for a decision, a chain or the outline. Then that run
stops before the next step, so you can check the document. See
[Check the document first](../domain-schema/#check-the-document-first). To run
every step without stopping, turn the pause off with `--no-pause` (`-np`),
`pause: false` in a config file or `pause=False` in Python. A run that reuses
every verdict file never pauses before assembly. A PDF with one page has no
breaks, so the run that extracts its page pauses before assembly instead.

## Every page needs a page file

Assembly needs a current page file for every page and a current verdict for
every break, as page-break verification does. See
[Every page needs a page file](../page-breaks/#every-page-needs-a-page-file).
When `pages` leaves out a page that has no current page file, pydelity extracts
the selected pages, judges no break, assembles nothing and warns you:

```text
Page-break verification, assembly, the domain schema and projection need a current page file for every page, and page 2 has none. Run pydelity again without --pages (pages in the config file), or with pages that include it, to verify the page breaks, assemble the document, make the domain schema and fill it.
```

The run still completes, and `run.json` records page-break verification,
assembly, the domain schema and projection as `skipped`, and translation too
when `translate_to` is set. A `document.json` from an earlier run stays in the
folder until assembly runs again.

## Choose the model

Assembly uses `anthropic:claude-opus-5-5` at effort `high` unless you choose
another model. The `model` setting (`--model`) chooses the model for every step.
To use a different model for assembly only, set `advanced.assembly.model` in a
config file:

```yaml
model: anthropic:claude-opus-5-5
advanced:
  assembly:
    # Assembly uses this one.
    model: openai:gpt-6.2-astra
    effort: medium
```

The same model makes every decision, joins every chain, makes the outline and
writes the plain versions, and, with the verifier on, reviews each answer. It
must read images and PDFs. See
[Choose a model](../models-and-providers/#choose-a-model) for model IDs and API
keys.

Each of assembly's answers may hold up to 128,000 output tokens, thinking
included. This is `advanced.assembly.max_output_tokens`, and its default is the
most that `anthropic:claude-opus-5-5` gives in one answer, so a long answer,
such as the outline of a PDF with hundreds of headings, has room. The default is
the same whichever model you choose. A model that gives fewer output tokens in
one answer needs the setting lowered to that model's maximum. Otherwise,
depending on the model, its provider can reject the request, or the request goes
out with the model's own maximum and an answer that uses that up stops the run.
The spend held against `max_cost` counts the setting's output tokens for each of
assembly's requests, so lowering the setting also lowers the spend held. See
[Control costs](../costs/#set-a-spending-limit).

Assembly's requests stream, so the provider sends each answer in parts as the
model writes it. `advanced.assembly.request_timeout_seconds` limits each wait
for the next part, not the whole answer. See
[Failed requests and retries](../models-and-providers/#failed-requests-and-retries).

## Tell the model about your PDF

If something about how your PDF's content carries on, how its headings nest, or
what its plain versions should leave out is unusual, describe it in your own
words in `advanced.assembly.instructions`. pydelity adds your text to every one
of assembly's requests, and to its verifier's:

```yaml
advanced:
  assembly:
    instructions: >-
      Each unit of the book starts with a numbered heading, and each lesson in a
      unit with a lettered one. The phonetic symbols between slashes are
      notation.
```

These instructions go to assembly only. The other steps have their own, which
assembly doesn't send. Instructions can be set in a config file or from Python,
not on the command line:

```python
import pydelity

document = await pydelity.aassemble(
    "document.pdf",
    advanced={"assembly": {"instructions": "Each lesson starts on a new page."}},
)
```

Changing assembly's instructions asks again for every decision, chain, outline
and plain version. It doesn't redo the survey, any page or any verdict.

## How the pages are joined

Assembly first takes one verdict for each break: the break's kept verdict, or
its decision where the two verdicts differ. From those verdicts, code merges the
boxes that continue into one container each and groups the items that the
verdicts link into chains. A chain is a group of items on pages that follow each
other, such as a paragraph's two halves, a list's entries on three pages, or a
table's parts with a header printed again on each page. An item that no verdict
links is a unit of its own and needs no request.

For each chain, one request asks the model how its items join into units. The
request carries:

- an image of each of the chain's pages, turned upright as page extraction
  turned it
- the chain's items on each page, with their IDs, kinds, roles, boxes and
  content, the containers that hold them and any figure that follows one of its
  tables and that page extraction placed in no table cell
- what each break's verdict says about the chain: its pieces and their joins,
  its boxes in two forms, the content it names as repeats and its markers
- pydelity's instructions for assembly and your `advanced.assembly.instructions`

It carries no PDF, none of the text stored in the PDF and no other step's
instructions.

When the provider rejects a chain's request as longer than the model's context
window, such as for a table that runs over many pages, the chain is joined in
windows of pages that share one page, one request each, in reading order. A
window still too long is cut in two again. Every page reaches the model as an
image, each break lies inside one window, and a window after the first carries
the units of the earlier windows that go on into its pages. pydelity checks each
window's answer with the units before it, then the whole chain as it checks any
chain. The chain's answer file lists each window in `windows`, and `report.html`
shows a `chain window` row for each. The smallest window is two pages. If that
is still too long, the run stops with a `ProviderError`, and you need a model
with a larger context window. If one window can't be joined, the whole chain
stays split. See [Large PDFs](../models-and-providers/#large-pdfs).

The model's answer names page content only by reference, such as `p0003-007` for
an item, `p0003-007.2` for a list entry, `p0003-007/r2` for a table row and
`p0003-007/r2/c1` for a cell. It never types out the text. Code copies the text
of each reference from the page files, so the document's text is the text page
extraction read, and joins neighboring texts as the verdicts say: with a space,
with no space, by removing a line-end hyphen, or on a new line for code. Where
no verdict joins two texts, the answer gives the separator. Where two texts
meet, code removes the whitespace at the end of the earlier text and at the
start of the later one, line breaks included. A join on a new line removes only
the blank lines at the start of the later text, so its first line keeps its
indentation. Code changes no other character of a copied text.

A table that carries on is one table, with its rows in order and a row cut by
the break merged into one row. A box that page extraction read as a table on one
page and as a container on the other is joined into one table. The model decides
how the columns of the parts line up. Code doesn't check that choice. See
[How an answer is checked](#how-an-answer-is-checked).

A cell that a verdict says goes on past the break (`continuing_cells`), such as
a label that spans the rows beside it, is one cell in the joined table. Its
`row_span` covers its rows on both pages, and its text from both pages joins as
the verdict says. A label printed again under it, which the verdict joins by
`repeat`, is left out as a repeat, and the later page's empty cells under it are
part of it. Every row after the break keeps its other cells. A label that goes
on past several breaks is one cell over all its pages, and a label inside
another label keeps a cell of its own.

A label can also sit in a row cut by the break before or after the one it goes
on past. It is still one cell over all its pages. Its rows include the merged
row, and the merged row's other cells hold the rest of the cut row. The label's
two parts in the cut row join by the later part's entry in `cell_joins`. When
the cut row comes first and its verdict leaves out the label printed again on
the later page as a repeat, no verdict joins the label's text on the page after
that to the text before it, so the two join by the separator the answer gives.

If the model says that the chain's items don't read as one, or its answer still
fails a check after its retries, the chain stays split. Each of its items is
then a unit of its own, and a `chain_split` issue goes on the review list. A
split chain loses nothing, since every item is still in the document.

## Lists across pages

Each page numbers its list entries' levels from 0, so a list that runs over a
page break can start again at level 0 on the later page. A sub-list that opens a
page under an entry on the page before is one example. Assembly keeps each
list's depth with the `level_change` that each `new_entry` piece gives (see
[Lists across a break](../page-breaks/#lists-across-a-break)). Code works
through the breaks in order and moves the levels of each list item that a piece
starts in:

- After a `new_entry` piece, the later item's first entry sits `level_change`
  levels below the entry the piece ends in, at that entry's level after its own
  move. A text item counts as level 0, unless it carries on a list entry from an
  earlier page. Then it keeps that entry's level.
- After a `continue_entry` piece between two list entries, the later entry gets
  the earlier entry's level after that entry's own move.

Every entry of the moved item moves by the same number of levels, so the entries
keep their levels relative to each other, and their markers and text stay as the
page files give them. A move carries into the next break, so a sub-list that
runs over several pages keeps its depth on each one. For example, entry 10 of a
numbered list ends one page with a lead-in, and its sub-entries i. to iv. open
the next page at level 0. The verdict gives a `new_entry` piece with
`level_change` 1, so the list unit holds entry 10 at level 0 and i. to iv. at
level 1.

The chain's answer gives each list entry's sources and marker, and code sets the
entry's level from its first source. The model decides no level. The move has
limits:

- Entries on one page keep the levels page extraction gave them relative to each
  other. When page extraction gives a sub-list and the entries that go back out
  after it the same level on one page, those entries move with the sub-list.
- A `level_change` above 1, or a move that would put an entry below level 0,
  isn't applied. The list item keeps the levels its page gives it, and the piece
  is listed as a `verdict_not_applied` issue. See
  [Repeats and markers](#repeats-and-markers).
- A chain that stays split keeps the levels page extraction gave each item.

## Breaks whose verdicts differ

With page-break verification's verifier on, each break is judged twice, and the
two verdicts can differ. See
[Judge each break twice](../page-breaks/#judge-each-break-twice). Assembly then
asks its model to decide the break before it finds any chain. The request
carries both pages as page-break verification sends them, both verdicts and the
survey's hints, and the model answers with one verdict, which can follow either
verdict, take parts of both or differ from both. The decision goes through
page-break verification's checks and is used in place of the kept verdict, also
when it still fails a check. Each check it still fails goes on the review list.

`decisions` in `document.json` keeps each decision with its checks. The verdict
file is not changed, and its `verdicts_differ` issues stay on the review list
for a person to check. Without page-break verification's verifier, assembly
makes no decision.

## Repeats and markers

A verdict can name content on the later page that repeats the earlier page, such
as a table's header rows printed again, a title printed again above a long
table, a row label printed again in a split row, or a label printed again under
a cell that goes on past the break. Assembly holds such content once. It lists
each piece it leaves out in `left_out`, with the item, row or cell and why, and
keeps it out of the units. A repeat that is also where content continues is
kept.

Continuation markers, such as "(continued)", stay in the text as printed.
`markers` lists each one with the item and the unit that holds it, so you can
remove them if you need to.

Some values in a verdict can't be applied as they are. Assembly skips each one,
or applies the part it can, and lists it as a `verdict_not_applied` issue. These
are the main cases:

- a value that names an item, list entry, row, cell or container its page
  doesn't have, or that names page furniture
- a piece in a verdict that says nothing continues, or pieces that compete to
  continue the same item or cell
- a piece whose two ends have different roles, such as a heading that ends the
  earlier page and a list that opens the later one, or kinds that can't join.
  Each end stays in a unit of its own. See
  [Roles across a break](../page-breaks/#roles-across-a-break).
- a table piece whose count of repeated header rows is unknown where it is
  needed, is larger than either table, or leaves no row to merge
- a `level_change` above 1, or one that would put a list entry below level 0.
  The list item keeps the levels its page gives it while the piece still joins
  the entries. See [Lists across pages](#lists-across-pages).
- a repeat that is also where a piece starts, that can't be matched with the
  earlier text, or that a kept caption or table cell links to. Assembly keeps
  the text.
- a caption link that doesn't join one caption to tables or figures on the other
  page
- `cell_joins` that don't give one join for each cell of the merged row, so
  assembly applies the joins of the cells that exist

A skipped piece takes its repeats and markers with it, so its content stays in
the document. The [assembly checks](../../reference/assembly-checks/) reference
gives the rules in full.

A `container_ancestry` issue means that the boxes around a unit or box are
incomplete, form a loop, or differ between its pages. The content is kept. Check
the box links on the pages it names.

## Page furniture

Page furniture, such as running headers, footers and page numbers, goes in
`furniture`, outside the reading flow, so it doesn't break up the text that runs
between pages. To keep it in the reading flow where page extraction placed it,
set `advanced.assembly.keep_page_furniture` to `true`. `furniture` is then
empty. Page furniture is never joined to other content either way.

## The outline

When the document has heading units, one request asks the model for the outline.
It carries the whole PDF and a list of hints:

- each heading unit, with its ID, page and text
- each unit on a contents page, with its entries or rows
- the PDF's bookmarks
- the survey's profile of the PDF

The model decides the levels from the PDF: how the headings look, how they are
numbered, and what the contents pages and bookmarks show. It lists each heading
that heads a section in `outline.nodes`, with the heading it sits under as its
`parent`. A heading that titles a section is a node even when all its section
holds is the one table or figure it names, such as an appendix title above the
appendix's only table. The model lists each heading unit that heads no section,
such as the title of a box, or the title of a table or figure inside a section,
in `outline.left_out`, and each contents entry or bookmark that matches no
heading in `outline.unmatched`. Each of these goes on the review list as a
`heading_left_out` or `contents_unmatched` issue. Code checks that the outline
accounts for every heading unit, but not every contents entry or bookmark, so an
entry that the model neither matches nor lists gets no issue.

The outline's request uploads the original PDF to assembly's provider, or reuses
the upload that the survey made when both use the same provider. The PDF still
holds any hidden or covered content, also when recovery is off. The instructions
tell the model to use only what the pages display. See
[Covered and concealed content](../page-extraction/#covered-and-concealed-content).
See
[How long the provider keeps your PDF](../models-and-providers/#how-long-the-provider-keeps-your-pdf).
A document with no heading units gets an empty outline, and no request is made.

When the provider rejects the outline's request as longer than the model's
context window, it goes again with no PDF. Its hints are then followed by every
unit of the document in reading order, one line of JSON each, with the text as
printed, and the model decides the levels from those lines. A `pages_as_text`
issue on the review list says that the outliner, or its verifier, saw the pages
as text. When even that request is too long, the run stops with an
`AssemblyError`. See [Large PDFs](../models-and-providers/#large-pdfs).

Each unit then gets its section path. `section_path` lists the IDs of the
outline headings the unit sits under, outermost first, and `section_path_text`
lists each one's printed text, in the same order. A heading unit in the outline
sits under its ancestors. Any other unit sits under the last outline heading
before it and that heading's ancestors, so a table or figure sits in the section
of the title above it that names it. A unit before the first heading has empty
lists.

## Plain versions

While `plain_text` is on, the default, every text in `document.json` gets a
plain version in `plain`: the same words without the marks and notation that
annotate them, such as phonetic slashes or stress marks. The text itself stays
as printed. For example, `Digraphs that make the /f/ sound` has the plain
version `Digraphs that make the f sound`. A text that needs no change gets a
plain version equal to the text.

The texts go to the model in batches of up to 200 texts and 12,000 characters,
each with its language, and each text and language is sent once. A longer text
goes in a request by itself. A plain-version request carries only text. The
model's answer must give each text one plain version. Nothing in code checks
what a plain version says, so read some in the report. A text the model misses
has no plain version (`null`) and goes on the review list.

With the `styles` setting on, each text goes with its styled stretches, and the
model gives the plain version's styles on the words that match the text's styled
words, as pieces that join to give the plain version. A plain version whose
pieces don't join fails the `plain_versions` check and goes back to the model. A
text and its plain version are sent again when the text's styles change, even
when its characters don't.

You steer the plain versions with `advanced.assembly.instructions`, for example
to name a notation your PDF uses or marks to keep. To turn plain versions off,
use `--no-plain-text` (`-npt`), `plain_text: false` in a config file or
`plain_text=False` in Python. Assembly then sends no plain-version request. The
plain versions that `document.json` already holds stay for each text whose
characters, styles and language have not changed, unless `overwrite` is on. This
needs the answer files they came from. Turning plain versions on again reuses
the plain versions saved in `assembly/` while assembly's model, settings and
instructions are unchanged, and sends only the other texts.

## How an answer is checked

Code checks each answer against the request it answers. The
[assembly checks](../../reference/assembly-checks/) reference lists them all.
For a chain, the checks test that every reference names one of the chain's
items, that each unit's content fits its kind, that every piece of the chain's
content is in one unit, once, and that the units keep what the verdicts say. A
cell's `figures` may not name a picture page extraction placed in a table cell,
since code lists those itself. For a cell that goes on past a break, they test
page by page that it is one cell holding the label's cells from each page, and
that its rows cover every row beside it. It also tests that the spans form a
valid table and that such a cell keeps to one column on each page.

Code doesn't test which columns of two pages line up. When the model rebuilds a
row cell by cell, code tests that the row holds the same cells, not their order.
So a value can land in the wrong column, or a label can be split into two cells
at a middle page, with no review issue. Check tables that run over a page break,
above all when the pages have different numbers of columns. Assembly's verifier
gives them a second look and can still miss such an error.

For the outline, they test that the nodes form a tree in reading order, that
every heading unit is a node or left out, once, and that each unmatched entry
names a contents-page unit, entry or row, or a bookmark. For plain versions,
they test that every text sent gets one plain version, and that no plain version
is blank when its text has words.

An answer that fails a check goes back to the model with the failures listed, up
to `advanced.assembly.check_retries` times (2 by default). What happens when
retries run out depends on the answer. A chain stays split. The outline and a
decision are used, and each failure goes on the review list. A batch of plain
versions is used, and its failures go on the review list. A failure about an ID
the batch didn't send is listed with no page.

Before `document.json` is written, code checks that every piece of page content
is in one place in the document: in a unit, in page furniture or among the
repeats left out. If a piece is missing or in two places, the run fails with an
`AssemblyError`, and no `document.json` is written.

## Review each answer

Assembly's verifier is off by default. Turn it on with `verify` (`--verify`) for
every step, or with `advanced.assembly.verify` for assembly only. It reviews
each decision, chain, outline and batch of plain versions right after the answer
is accepted. Its request is the answer's request, with the answer and the checks
it still fails added. It passes the answer, or lists the problems it finds and
gives the answer again with them fixed. Its correction is used when it passes
every check. Otherwise the answer is used, and each problem goes on the review
list as a `verifier` issue. See [Review answers with a verifier](../verifiers/).

## Answers are saved as they come

Each model answer is saved in `assembly/` as soon as it is accepted, in a file
named after its kind and a fingerprint of what it was made from, such as
`assembly/chain-3f1c0a9b2d4e5f60.json`. A chain joined in windows is the
exception. Its file is written once every window is joined, so a run that stops
partway asks for all of that chain's windows again. `document.json` is written
once every answer is in, in one step, so a run that stops never leaves half a
file.

The next run reuses each saved answer whose inputs are unchanged. A page
extracted again or a break judged again asks again only where it changes what a
decision's or chain's request shows. The outline is asked for again when a
heading unit, a contents-page unit, a bookmark or the survey's profile changes.
A plain version is reused for the same text and language. Changing assembly's
model, instructions, `effort`, `max_output_tokens` or `check_retries` asks again
for every answer. `document.json` itself is reused when nothing it depends on
has changed: every page file and verdict file, the survey's profile, the PDF's
bookmarks, assembly's settings and its prompts. With `overwrite` on, assembly
deletes the answer files it wrote in `assembly/` and asks for every answer
again. Answers no run uses any more stay in `assembly/` until then.

pydelity checks each saved answer again before it reuses it. One that fails a
strict check it hadn't failed before is asked for once more. Don't edit an
answer file. The run stops with an `OutputError` until you delete it. See
[Rerun and resume](../reruns/).

A `document.json` that can't be read gives a `damaged_output` warning and is
assembled again.

## Requests run at the same time

pydelity sends up to 8 of assembly's requests at the same time. Set
`advanced.assembly.concurrent_requests` (1 to 32) to change that. If your
provider account has low rate limits and runs fail with rate-limit errors, lower
it. Decisions come first, since they decide the chains. Then come the chains,
and then the outline and the plain versions, which need the joined units.

A request fails, and the run stops, only when no usable answer comes back: the
model refuses, its answer runs out of output tokens, or the provider keeps
returning errors. The run then raises an `AssemblyError` or a `ProviderError`,
and the command exits with code 1. The answers already saved stay, and the next
run without `overwrite` asks only for the rest. See
[When assembly fails](../models-and-providers/#when-assembly-fails).
