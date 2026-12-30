---
title: Verify page breaks
description:
  See how pydelity decides whether content continues from one page to the next,
  what it needs before it starts, and how each verdict is checked.
---

Page-break verification is the step after page extraction. For each break
between two pages that follow each other, a model looks at both pages and gives
a verdict. The verdict says whether any content carries on from the earlier page
to the later one and, if it does, how the two pages' items join. pydelity checks
the verdict in code and saves it as one verdict file per break in
`page_breaks/`. If you turn on the step's verifier, the same model judges each
break a second time without seeing the first verdict, and pydelity compares the
two verdicts.

Page-break verification changes no page file. It records what assembly needs to
join the pages into one document. See [Assemble the document](../assembly/).

## What you get

Each verdict file holds one break's verdict. Its `continues` field says whether
any content carries on across the break. When content does carry on, `pieces`
lists each piece that continues. A break can have more than one piece, such as
body text and a footnote that both carry on. Each piece names:

- the item where it ends on the earlier page and the item where it starts on the
  later page, by their item IDs from the page files, and for `continue_entry`
  only, the list entry's ID at each end that is a list entry
- how it joins (`join`):
  - `continue_text`: a text item carries on in a text item, or a code item in a
    code item
  - `continue_entry`: the text of a list entry carries on. The last entry of a
    list carries on in the next page's first list entry or in a text item, or a
    text item carries on in the first entry of a list on the next page.
    pydelity's instructions say that a printed number or bullet starts a new
    entry, whether a lead-in or another entry comes before it. So a lead-in at
    the end of the earlier page, even one that ends with a colon, doesn't carry
    on into a first entry numbered "1." on the next page, and the `joins` check
    sends back a `continue_entry` piece that starts in an entry with its own
    number or bullet.
  - `new_entry`: a list carries on with a new entry on the next page. When page
    extraction read the list's part on the earlier page as text, such as its
    first entry, the piece ends in that text item. It names no list entry.
  - `append_rows`: a table carries on with more rows
  - `merge_split_row`: a table carries on, and its last row is cut by the break,
    so that row and the next page's first row are one row
- how the two pieces of text join (`text_join`), for `continue_text` and
  `continue_entry`:
  - `space`: with a space, where the script puts one between words
  - `no_space`: with no space, where the script writes none or the break falls
    inside a word that has no hyphen
  - `dehyphenate`: by removing the hyphen at the end of the earlier line
  - `newline`: with a line break, for code, which is never dehyphenated
- for `new_entry`, how many levels deeper the later page's first entry sits than
  the entry the piece ends in (`level_change`): `1` for a sub-list under that
  entry, `0` for the next entry of the same list, and `-1` or less for an entry
  that goes back out to a list further out. A text item the piece ends in counts
  as level 0. See [Lists across a break](#lists-across-a-break).
- for `merge_split_row`, how each cell of the split row joins the cell above it
  on the earlier page (`cell_joins`), one value per cell:
  - `space`, `no_space` or `dehyphenate`, as for text
  - `newline`: on a new line, when the earlier cell's text ends with a finished
    line and the later cell's text starts a new line, such as a new bullet or
    sub-heading
  - `repeat`: the later cell only repeats the earlier cell's text, such as a row
    label printed again with "(continued)", so the text is kept once
  - `null`: either cell has no text
- for `append_rows` and `merge_split_row`, each cell of the earlier page's table
  that goes on past the break and covers rows on the later page, while the other
  cells of its rows end there (`continuing_cells`), such as a label that spans
  the rows beside it. The list is empty when no cell goes on. The first row
  after the break is still a new row or the split row's continuation, as the
  join says. Each entry names:
  - the cell, by its row in the earlier table (`earlier_row`) and its position
    in that row (`earlier_cell`), from 0. Its rows reach the earlier table's
    last row.
  - the cell under it in the later table's first row after the repeated header
    rows (`later_cell`), or `null` when that row has no cell there
  - how the later cell's text joins the earlier cell's (`text_join`), with the
    values of `cell_joins`, including `repeat` for a label printed again, or
    `null` when either cell has no text or there is no later cell. In a split
    row, that later cell gets `null` in `cell_joins`.
- for a table, how many rows at the top of the later page's table repeat the
  earlier table's header (`repeated_header_rows`), `0` when none do
- the items above the continued unit on the later page that repeat what the
  earlier page printed for it, such as a title printed again on each page of a
  long table (`repeated_items`)
- any words or symbols on the later page that say the unit continues, such as
  "(continued)" after a heading, with the item or table cell that carries them
  (`markers`)

`containers` lists each bordered or shaded box that continues across the break,
by its ID on both pages. A box can continue even when the content inside it
starts something new on the later page. `mismatched_boxes` lists each box or
table that carries on across the break but that page extraction gave as a table
on one page and as a container on the other. It names the table's item ID on its
page and the container's ID on the other page, and no piece joins its content.
See [A box in two forms](#a-box-in-two-forms). `caption_links` lists each
caption on one page that names a table or figure on the other page, with the
caption's item ID and the IDs of the items it names. See
[Captions across a break](#captions-across-a-break). `reason` says why, in a
sentence or two.

Only text, code, lists and tables continue. Figures, form fields and formulas
never do, so a figure printed across two pages stays two images. A piece joins
two items of the same role, so a heading never carries on into a list or body
text. See [Roles across a break](#roles-across-a-break). Page furniture, such as
running headers and page numbers, is never joined to content. A footer at the
bottom of one page and a header at the top of the next don't stop content from
continuing.

The verdict spells out the join, so that assembly can join the text in any
script without knowing the language. The files are named after the break's two
page indexes, so the break between the first and second pages is
`page_breaks/0000-0001.json`. [Read the outputs](../outputs/#verdict-files)
shows the rest of the file, and the
[verdict file reference](../../reference/page-break-json/) lists every field.

## Check the page files first

By default, a run in which page extraction writes at least one new page file
stops before page-break verification, as long as every page has a page file. Its
summary ends like this:

```text
Paused after page extraction wrote new page files. Check pages/ and report.html, then run pydelity again to verify the page breaks, or pass --no-pause (pause=False in Python) to run every step at once.
```

Each verdict rests on the two page files of its break. When a page is extracted
again and reads differently, the breaks next to it are judged again. So check
the extracted pages in `report.html` before you pay for verdicts on them. Then
run the same command again. The next run reuses the survey and the page files
and goes on to page-break verification.

A new PDF therefore takes six runs: the survey, page extraction, page-break
verification, assembly, the domain schema, then projection. A run in which
page-break verification writes new verdict files stops before assembly, so you
can check the verdicts. See
[Check the verdicts first](../assembly/#check-the-verdicts-first). To run every
step without stopping, turn the pause off with `--no-pause` (`-np`),
`pause: false` in a config file or `pause=False` in Python. A run that reuses
every page file never pauses before page-break verification.
[Check the survey first](../page-extraction/#check-the-survey-first) covers the
pause after the survey.

## Every page needs a page file

Page-break verification judges every break in the PDF, or none. It runs only
when every page of the PDF has a current page file. A page file is current when
page extraction would reuse it now without a model call. A page file left by
another PDF in the same folder, or one made from an older survey, other settings
or another model, is not current.

With `pages` set, page extraction covers only the pages you select. When another
page has no current page file, pydelity extracts the selected pages, sends no
page-break request and warns you:

```text
Page-break verification, assembly, the domain schema and projection need a current page file for every page, and page 2 has none. Run pydelity again without --pages (pages in the config file), or with pages that include it, to verify the page breaks, assemble the document, make the domain schema and fill it.
```

The run still completes, and `run.json` records page-break verification,
assembly, the domain schema and projection as `skipped`. With `schema_only` on,
the message leaves out projection, and with `document_only` on, the domain
schema too. pydelity never extracts the other pages on its own to fill the gaps.

Pages extracted by earlier runs count. If earlier runs left a current page file
for every page you leave out, a run with `pages` set judges every break in the
PDF. For example, after `--pages 1-10` and then `--pages 11-20` on a 20-page PDF
with the pause off, the second run judges all 19 breaks.

With `overwrite`, only the pages extracted in this run are current, so a run
with `overwrite` and only some pages selected never judges breaks. Its warning
says to turn `overwrite` off and leave `pages` out next time. See
[Redo everything](../reruns/#redo-everything).

A PDF with one page has no breaks, so the step makes no request, and assembly
comes next.

To try page-break verification on part of a long PDF, make a shorter copy of the
PDF that holds only those pages, and run pydelity on the copy.

## Choose the model

Page-break verification uses `anthropic:claude-opus-5-5` at effort `high` unless
you choose another model. The `model` setting (`--model`) chooses the model for
every step. To use a different model for page-break verification only, set
`advanced.page_breaks.model` in a config file:

```yaml
# The survey and page extraction use this model.
model: anthropic:claude-opus-5-5
advanced:
  page_breaks:
    # Page-break verification uses this one.
    model: openai:gpt-6.2-astra
```

The same model judges each break and, with the verifier on, judges it a second
time. It must read images. See
[Choose a model](../models-and-providers/#choose-a-model) for model IDs and API
keys.

## Tell the model about your PDF

If something about how content runs across your PDF's pages is unusual, describe
it in your own words in `advanced.page_breaks.instructions`. pydelity adds your
text to what it sends page-break verification's model, and its verifier when it
is on, with every break:

```yaml
advanced:
  page_breaks:
    instructions: >-
      Each chapter starts on a new page. The tables in the appendix run across
      several pages and repeat their title and header on each one.
```

These instructions go to page-break verification only. The survey and page
extraction have their own (`advanced.survey.instructions` and
`advanced.extraction.instructions`), which page-break verification doesn't send.
Instructions can be set in a config file or from Python, not on the command
line:

```python
import pydelity

breaks = await pydelity.averify_breaks(
    "document.pdf",
    advanced={"page_breaks": {"instructions": "Each chapter starts on a new page."}},
)
```

Changing page-break verification's instructions judges every break again. It
doesn't redo the survey or any page.

## How a break is judged

For each break, pydelity sends one request with both pages:

- an image of each page, turned upright as page extraction turned it, so rotated
  pages and sideways tables read the right way up
- each page's items as page extraction recorded them, in reading order, with
  their IDs, kinds, roles, boxes and content, and the page's containers
- each page's writing direction and column order
- pydelity's instructions for page-break verification
- the survey's notes on how content continues across pages and its markers of
  where new units of content start, as hints that the pages override. The survey
  names pages by page index, from 0, so pydelity tells the model that the page
  numbers in these hints are page indexes.
- your `advanced.page_breaks.instructions`, if you set them

The items help the model name and find content. They can be wrong in places, so
the images decide what continues. The end of a page is where its reading order
ends, and the start of the next page is where its reading order starts. On a
right-to-left page with columns, or a page of vertical text, these are not at
the bottom and top edges of the page.

pydelity's instructions tell the model that text and list entries continue only
when the break cuts off a sentence, paragraph or entry, so that the text on the
earlier page is unfinished. A paragraph that breaks between two sentences is
unfinished too, when no new paragraph starts the later page. But a sentence that
ends on a line that stops short, with room left on the line for the next word or
character, ends its paragraph, even when the later page shows no other sign of a
new paragraph. The model judges that room against the other lines of the same
text on the earlier page, because the later page's lines may be wider. A
complete entry followed by an entry with its own new number is a new entry, not
one that carries on.

The instructions also say when a table's last row on the earlier page is
finished. A row that ends with blank space after it, before the page runs out of
room for the table, is finished. When the table carries on, its first row on the
later page is then a new row, and the rows are appended (`append_rows`), even
when that row's label carries a marker such as "(continued)" for the section it
belongs to. Blank space means room left for more rows, not the page's margin or
page furniture such as a footer. A row cut off where the page runs out of room
is still a split row (`merge_split_row`). This rule decides how the rows join,
not whether the table carries on.

In a split row, a cell joins on a new line (`newline`), not with a space, when
its text on the earlier page ends with a finished line and its text on the later
page starts a new line, such as a new bullet or sub-heading. When a line of the
cell's text runs across the break, the cell joins as text does, with `space`,
`no_space` or `dehyphenate`.

A cell that spans several rows, such as a section label beside its rows, can go
on past the break while the rows beside it end there. The instructions ask the
model to list such a cell in `continuing_cells`, whether the later page prints
more of its text, prints it again or leaves the cells under it empty. When a
page gives the label's column as one cell per row, such as its text over empty
cells, the model names the cell in the table's last row, even when it is empty,
since that is the cell that reaches the last row.

Code can't check these rules. It would need to know how each language ends a
sentence and marks a bullet or sub-heading, and a page file gives each item one
box, not one per line or row, so it doesn't show where a line stops or how much
room a page has left. A verdict that breaks one of these rules shows up only
when the verifier's verdict differs or when you read the report.

The request carries no PDF, none of the text stored in the PDF and no other
step's instructions. Page-break verification uploads nothing.

When either page of a break holds no content items, such as a blank page or one
with only page furniture, nothing can continue across the break. pydelity then
writes a verdict that nothing continues, with `judgment` set to `no_content`,
and makes no request, with or without the verifier.

## How a verdict is checked

pydelity looks at each verdict in code in two ways, with checks and with a hint.
The [page-break checks](../../reference/page-break-checks/) reference lists
both.

**Checks** test the verdict against itself and the two page files: that every
item, list entry and container it names is on the page it names, that each box
in two forms names a table on one page and a container on the other, that
`continues` agrees with `pieces`, that no item ends or starts two pieces, that
no table or container is named twice on one page, that each join fits its items'
kinds, that both ends of each piece have the same role, that no `continue_entry`
piece starts in a list entry with its own number or bullet, that each
`new_entry` piece's `level_change` fits the entry it ends in, that each caption
link joins a caption to tables or figures on the other page, that no piece ends
or starts in page furniture, that the header rows a verdict counts as repeated
match the earlier table's header, that each repeated item comes before the place
where its page's piece starts and matches earlier content of the same kind, that
each `repeat` cell matches a cell of the split row on the earlier page, and that
each marker's text is in the item or cell that carries it. For each cell that
goes on past the break, they test that its rows reach the earlier table's last
row, that its later cell is in the later table's first row after the repeated
header rows, that it has no text join without a later cell, that no earlier or
later cell is named twice, that a split row gives its later cell `null` in
`cell_joins`, and that a later cell joined by `repeat` matches the earlier
cell's text. A verdict that fails a check goes back to the model with the
failures listed, up to `advanced.page_breaks.check_retries` times (2 by
default), under the rule in
[When an answer fails a check](../models-and-providers/#when-an-answer-fails-a-check).
A verdict that gives again only failures that are not strict, such as a
`continue_entry` into a numbered entry that the model stands by, is kept with no
further request. pydelity puts each check the kept verdict still fails on the
review list and goes on with the run.

**The hint** compares the verdict with what the survey found. `start_markers`
flags a piece whose start on the later page begins with one of the survey's
markers of where new units of content start, such as a numbered heading. It
skips a piece that appends table rows, because a new row can begin with such a
marker while the table carries on. It also skips a piece whose verdict names a
continuation marker, such as "(continued)", at its start. The survey can be
wrong, so the model's reading of the pages decides. A difference from the hint
is never sent back to the model and never fails a break or a run. It goes on the
review list, unless the verifier ran and its verdict matches the kept verdict.
The verdict file's `hints` keeps every difference either way.

## A box in two forms

Page extraction's instructions tell its model to give a box or table that runs
across pages the same form on every page, and each request shows the neighboring
pages to help, unless `advanced.extraction.neighbor_pages` is `0`. See
[What you get](../page-extraction/#what-you-get) in the page extraction guide.
But each page is still read in its own request, and the model can still misjudge
how a box's body runs, so a box can come out as a table on one page and as a
container of headings, paragraphs and lists on the next. No join links a table's
rows to the items inside a container, so such a box can't be recorded as content
that continues.

pydelity's instructions tell the model to record each such box in
`mismatched_boxes` instead, with the table's item ID on its page and the
container's ID on the other page, and to join none of its content. The model
decides whether the table and the container are one box, because a table that
ends one page and a container that starts the next can be two boxes. A box that
is a container on both pages goes in `containers`, and a box in two forms alone
doesn't make `continues` true.

Each box in `mismatched_boxes` goes on the review list as a `box_forms_differ`
issue, with or without the verifier, whether or not the two verdicts match and
whatever the checks and the hint found. With the verifier on, a box that only
the second verdict records is listed too. The listing never sends a verdict back
to the model and never fails a break or a run. Check the break's card in the
report, which marks the table and the container on both pages.

A box that neither verdict records isn't listed, and code can't find it on its
own, since only a reading of the pages shows whether a table and a container are
one box.

## Roles across a break

Both ends of a piece have the same role, as page extraction gave it. A heading
carries on only into another heading, with `continue_text`, such as a title that
the break cuts in two. A heading is never a list entry, even when it is numbered
or lettered like one. In the same way, a caption carries on only into a caption,
and a footnote only into a footnote.

So when a list or a paragraph opens the later page under a heading that ends the
earlier page, no piece joins them. The content starts on the later page and sits
under the heading in reading order, as a table or figure does. A document unit
has one role, so a piece between two roles would give part of it the wrong one,
such as a heading that becomes the first entry of a list and leaves the outline.

The `joins` check sends back a piece whose two ends have different roles, as a
strict failure, since a verdict can't change page extraction's roles. A piece
with an end in page furniture fails the `furniture` check instead. When a kept
verdict still has such a piece, assembly skips it. See
[Repeats and markers](../assembly/#repeats-and-markers).

## Lists across a break

Page extraction reads each page on its own, so each page numbers its list
entries' levels from 0 for its outermost entries. A sub-list that opens the
later page can then be at level 0 there, even when its parent entry is on the
earlier page, such as an entry that ends the earlier page with a lead-in to it.

pydelity's instructions tell the model to give such a sub-list a `new_entry`
piece from the entry with the lead-in, with `level_change` 1. The next entry of
the same list gets `level_change` 0, and an entry that goes back out to a list
further out gets `-1` or less. Entries after the break that carry on a nested
list keep the depth of the list they carry on, whatever level their own page
gives them. A `continue_entry` piece needs no level change, since the entry
after the break is the same entry as the one it carries on. Assembly uses these
values to keep each list's depth. See
[Lists across pages](../assembly/#lists-across-pages).

The `joins` check sends back a `new_entry` piece with no `level_change`, another
join that sets one, and a `level_change` above 1, since an entry sits at most
one level below the entry before it. These failures are strict. It also sends
back a `level_change` that goes back out further than the entry the piece ends
in sits deep on its page, as a failure that is not strict. It skips that test
when the item the piece ends in opens its page, since that list may itself carry
on from the page before.

## Captions across a break

A caption can end one page while the table or figure it names opens the next. A
table or figure can also end one page while its caption, such as its title or
source line, opens the next. Page extraction flags such a caption with
`caption_of_page` (see [What you get](../page-extraction/#what-you-get) in the
page extraction guide), and each item in the request shows its flag.

The verdict links the caption to the items in `caption_links`, with the
caption's item ID and the IDs of the tables and figures it names on the other
page, in reading order. A caption that names another item, or no item on the
other page, gets no link. A footer or running header between them doesn't stop
the link. The flag can be wrong, so the model's reading of the pages decides.

A caption link is not a piece. It joins no text, doesn't make `continues` true,
and moves no item out of reading order or into another section. Assembly adds
the units that hold the linked items to the caption unit's `caption_of`, as it
does for a caption's items on its own page. See
[What you get](../assembly/#what-you-get) in the assembly guide.

The `caption_links` check sends back a link whose caption is not an item with
role `caption` on one page of the break, whose items are not tables or figures
on the other page, or are page furniture, that names no item or an item twice,
or whose caption is in another link too. These failures are strict. It also
compares the links with the page files' flags, as failures that are not strict:
a link whose caption isn't flagged as naming an item across this break, and a
caption flagged that way that no link names.

## Judge each break twice

Page-break verification's verifier is off by default. When you turn it on,
pydelity sends each break's request a second time, unchanged, once the first
verdict is saved. The model judges the break again without seeing the first
verdict, its check failures or its hint differences. The second verdict goes
through the same checks and retries.

pydelity then compares the two verdicts on whether anything continues and, for
each piece, where it ends and starts, its join, its text join, its level change,
its cell joins, its cells that go on past the break and its repeated header
rows. A cell that goes on is compared by its later cell and text join. Caption
links are compared by their caption and the items they name, also when neither
verdict says that content continues. Repeated items, markers, containers, boxes
in two forms and the reason are not compared. Boxes in two forms are listed from
both verdicts instead. See [A box in two forms](#a-box-in-two-forms).

The verdict file always keeps the first verdict. When the two verdicts match,
the comparison adds nothing to the review list. When they differ, each
difference goes on the review list as a `verdicts_differ` issue for a person to
check. Assembly then asks its model to decide the break before it joins
anything, and uses that decision in place of the first verdict. See
[Breaks whose verdicts differ](../assembly/#breaks-whose-verdicts-differ). Both
verdicts come from the same model and can share its mistakes, so a match doesn't
prove the verdict right. Checks the second verdict still fails after its retries
are saved in the verdict file and not listed, because only the kept verdict is
used. The verdict file keeps the second verdict and the differences, and says
when no verifier ran. [Review answers with a verifier](../verifiers/) shows how
to turn it on and what it costs.

## Breaks run at the same time

pydelity judges up to 8 breaks at the same time, each with its own requests. Set
`advanced.page_breaks.concurrent_breaks` (1 to 32) to change that. If your
provider account has low rate limits and runs fail with rate-limit errors, lower
it.

A break fails, and the run stops, only when no usable answer comes back: the
model refuses, its answer runs out of output tokens, it never gives a verdict in
the form pydelity expects, or the provider keeps returning errors. The breaks
still in progress are canceled. Verdict files already written stay saved, and
the next run without `overwrite` judges only the rest. When only the verifier's
request failed, the first verdict is already saved, so the next run with the
verifier on asks only for the second judgment. See
[When page-break verification fails](../models-and-providers/#when-page-break-verification-fails).
