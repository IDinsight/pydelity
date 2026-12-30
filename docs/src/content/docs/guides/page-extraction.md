---
title: Extract pages
description:
  Choose which pages to extract, check the survey before paying for them, tell
  the models about your PDF and see how pydelity checks each page.
---

Page extraction is the step after the survey. For each page you select, a model
reads an image of the page and lists everything on it as items in reading order:
headings, paragraphs, lists, tables, formulas, code, figures and form fields,
each with its position on the page. pydelity checks the answer in code, and the
result is saved as one page file per page in `pages/`. If you turn on page
extraction's verifier, a second request to the same model also reviews each
answer against the page image.

## What you get

Each page file lists the page's items in the order a person reads them. Every
item has:

- an `id`, such as `p0003-007`: the page index and the item's place in reading
  order. Extracting the same answer again gives the same IDs.
- a `kind`: `text`, `list`, `table`, `formula`, `code`, `figure` or `field`
- a `role`: `heading`, `body`, `caption`, `footnote`, `aside`, `navigation`, or
  `artifact` for page furniture such as running headers and page numbers
- a `label`, one of the labels the survey found for this PDF
- a `bbox`: its box in points on the page as displayed, from the top-left corner
- a `language`: the BCP-47 tag of its text's language, such as `en` or `ar`, or
  `null` for an item with no text
- its content: the text as printed, in its own script and untranslated; a list's
  entries; a table's rows and cells, with cells that span rows or columns; a
  formula's LaTeX; a code block's exact spacing; a field's value or whether it
  is checked; and for a figure, any text printed inside it, a description of
  what it shows and an image of it in `figures/`
- with the `styles` setting on, the styles printed in its text, such as bold or
  a color, and the color printed behind each table cell. See
  [Styles and fills](#styles-and-fills).

Page extraction's instructions ask the model to write every symbol the image
shows, with the character the image shows, such as a check box, an arrow, a
pointer or a star drawn as a graphic. This holds on every page, with or without
the [spelling guide](#the-spelling-guide). Drawn lines and rules, such as the
line above footnotes, are left out. A field's `prompt`, its printed label or
question, keeps the symbols printed with it, such as a pointer to the entry
space.

A figure's `text` holds all the legible text printed inside it, in every panel:
titles, legends, axis labels and tick values. A heading or caption printed
beside the figure is an item of its own. Models can still leave labels out of a
dense figure, and no check finds that, so compare such figures with the page.

A figure's `language` is the language of the text printed inside it. Its
description has its own language in `description_language`, the language the
model wrote the description in. The two can differ, such as an Arabic
description of a logo whose letters are English.

A picture shown inside a table cell, such as a photo in a row of a materials
list, is a figure item of its own, after its table in reading order. Its
`figure.cell` names the cell by the table's item ID (`table`) and the positions,
from 0, of the row in the table (`row`) and of the cell in that row (`cell`). A
row counts only the cells it lists, not those another cell's span covers. Every
other figure has `cell` set to `null`.

Handwriting or typing that runs across the ruled lines of a table stays in the
cells it was written in. The table's `readings` then gives the whole answer once
more, as pieces in writing order, each with its row, cell and text. Printed
options, marks and separate answers stay out of it. `readings` is empty for
other tables.

A form field's `field` has these parts:

- `field_type`: `text`, `checkbox`, `radio`, `choice` or `signature`
- `prompt`: its printed label or question, with the symbols and units of
  measurement printed on either side of the entry space
- `value`: what is written or typed in it, or `null` when it is blank
- `checked`: `true` or `false` for a checkbox or radio button, and `null` for
  other fields. An unchecked box is recorded as `false`.
- `options`: the printed choices of a `choice` field
- `fillable_name`: the name of the PDF's fillable field it matches, or `null`

A box to fill in that sits inside a table cell or a list entry can stay part of
that cell's or entry's text, with its mark as printed, such as `[X]`.

Bordered or shaded boxes on the page are recorded as containers. Items inside a
box keep their own kind and role and name the box they sit in. With `styles` on,
a container also has the color printed behind it. A caption names the items it
captions in `caption_of`, a list of item IDs. Most captions name one item. A
caption of a table or figure printed in parts, such as a table split into two
blocks or a figure made of several pictures, names each part in reading order.

A caption can also name a table or figure on the page before or after, such as a
title that ends one page above a chart that opens the next, or a source line
that opens a page below a table that ended the page before. Its
`caption_of_page` then says which page the item is on, `before` or `after`, and
its `caption_of` lists only the items it also names on its own page, or is
`null`. Every other item has `caption_of_page` set to `null`. Page extraction
reads one page at a time, so page-break verification links such a caption to its
item. See [Captions across a break](../page-breaks/#captions-across-a-break).

Headings come from how a line works on its page, not from its size alone. The
model gives a heading item for each line that titles what follows it, and
assembly's outline decides later which headings start a section and at what
level.

A line that titles a section of the document is a heading, not a caption, even
when all its section holds is one table or figure and the line names it, such as
an appendix title above the appendix's only table. Its `caption_of` is `null`.
The outline gives it a section of its own, and the table or figure sits under it
(see [The outline](../assembly/#the-outline)). A line that only names a nearby
item inside a section, such as a numbered table or figure title or a source
line, is a caption.

A table has cells lined up in two or more columns. A box whose content runs down
the page in one column as headings, paragraphs and lists is a container, not a
table, even when lines or shaded bands divide it into sections. A box or table
that runs across pages gets the same form on every page. How its body runs
decides the form, not a heading row at its top. To see how a box carries on,
each request also shows the model the neighboring pages, by default the page
before and the page after (see
[Choose the neighboring pages](#choose-the-neighboring-pages)). Page-break
verification can then record the box as one box that continues. When the two
pages still give a box different forms, page-break verification lists the break
for review. See [A box in two forms](../page-breaks/#a-box-in-two-forms).

A page that is a single picture, such as a slide or a poster, comes back as one
figure item. That is a valid answer, not a problem to review.

[Read the outputs](../outputs/#page-files) shows where the files are, and the
[page file reference](../../reference/page-json/) lists every field.

## Check the survey first

By default, a run that makes a new survey stops before page extraction. Its
summary ends like this:

```text
Paused after the new survey. Check pdf_survey.json and report.html, then run pydelity again to extract the pages, or pass --no-pause (pause=False in Python) to run every step at once.
```

Page extraction reads the survey's results for every page: which way the text
runs, how far to turn the page, the labels to use and which repeated lines are
page furniture. If the survey got one of these wrong, every page that depends on
it can come out wrong too, and so can every later step. Two surveys of the same
PDF can also choose different labels or a different rotation. Open
`report.html`, check the survey's results and its review issues, then run the
same command again. The next run reuses the survey and goes on to page
extraction.

For example, an `artifact_label` issue means the survey found page furniture but
gave no label with role `artifact` for it. Page extraction would then give the
running headers, footers and page numbers the label `other` and list
`no_matching_label` issues for them. See
[The review list](../outputs/#the-review-list).

To run every step without stopping, turn the pause off:

```sh
pydelity document.pdf --no-pause
```

```yaml
# In a config file
pause: false
```

```python
import pydelity

result = await pydelity.arun("document.pdf", pause=False)
```

`-np` is the short form of `--no-pause`. A run that reuses a saved survey
doesn't pause after it, because there's nothing new to check. The same pause
comes after page extraction when it writes new page files, before page-break
verification. See
[Check the page files first](../page-breaks/#check-the-page-files-first). A
paused run exits with code 0.

## Choose the pages

Page extraction covers every page unless you set `pages`. Pages are numbered
from 1, as a PDF viewer shows them. List single pages and ranges, separated by
commas:

```sh
# Pages 1 to 5 and page 8.
pydelity document.pdf --pages 1-5,8
```

```yaml
# In a config file
pages: 1-5,8
```

```python
import pydelity

result = await pydelity.arun("document.pdf", pages="1-5,8")
```

`-p` is the short form of `--pages`. The survey always reads the whole PDF,
whatever you select. A `pages` value that pydelity can't read, or that names a
page the PDF doesn't have, stops the run before anything is sent, with an error
that names `pages`.

Selecting more pages later extracts only the new ones. Selecting fewer leaves
the page files of the pages you dropped in `pages/`. The report still shows them
while they fit, and the counts for page extraction in `run.json` cover only the
pages you selected.

Page-break verification judges the breaks only when every page of the PDF has a
current page file, from this run or an earlier one. When `pages` leaves a page
without one, the run extracts the selected pages and skips page-break
verification with a warning. See
[Every page needs a page file](../page-breaks/#every-page-needs-a-page-file).

## Choose the model

Page extraction uses `anthropic:claude-opus-5-5` at effort `high` unless you
choose another model. The `model` setting (`--model`) chooses the model for
every step. To use a different model for page extraction only, set
`advanced.extraction.model` in a config file:

```yaml
# The survey uses this model.
model: anthropic:claude-opus-5-5
advanced:
  extraction:
    # Page extraction uses this one.
    model: openai:gpt-6.2-astra
```

The same model reads each page and, with the verifier on, reviews it. It must
read images. See [Choose a model](../models-and-providers/#choose-a-model) for
model IDs and API keys.

## Tell the models about your PDF

If something about your PDF is unusual, describe it in your own words in
`advanced.extraction.instructions`. pydelity adds your text to what it sends the
page extraction model, and the verifier when it is on, with every page:

```yaml
advanced:
  extraction:
    instructions: >-
      Answers to the form's questions are handwritten in the boxes to the right
      of each question. Treat each answer as the value of the field beside it.
```

The survey has its own setting, `advanced.survey.instructions`, which goes only
to the survey's model. Instructions can be set in a config file or from Python,
not on the command line:

```python
import pydelity

result = await pydelity.arun(
    "document.pdf",
    advanced={"extraction": {"instructions": "Each page is a slide with notes."}},
)
```

Changing page extraction's instructions extracts every selected page again. It
doesn't redo the survey.

## Choose the neighboring pages

Each page extraction request also shows the model images of the pages next to
the page it extracts. They show how a box, table, list or paragraph that runs
across the page's edge carries on. `advanced.extraction.neighbor_pages` sets how
many pages before the page and how many after it each request shows:

- `0`: none. Each request shows only the page it extracts.
- `1`, the default: the page before and the page after.
- `2`: the two pages before and the two pages after.

A request shows only the neighboring pages the PDF has, so at `1` the first page
shows only the page after it, and a PDF with one page shows none at any value.
The neighboring pages are shown even when `pages` doesn't select them. Page
extraction's verifier, when it is on, gets the same images.

Every neighboring page adds a full-size image to each request, so page
extraction costs more at `2` and less at `0`. A request carries up to three page
images at `1` and up to five at `2`. Try `0` for a PDF whose pages stand alone,
such as a slide deck, and compare the estimates first. See
[The estimate](../costs/#the-estimate).

Set it in a config file or from Python. It has no command-line option:

```yaml
advanced:
  extraction:
    neighbor_pages: 0
```

```python
import pydelity

result = await pydelity.arun(
    "document.pdf", advanced={"extraction": {"neighbor_pages": 0}}
)
```

A value other than `0`, `1` or `2` stops the run before anything is sent, with
an error that names `advanced.extraction.neighbor_pages`. Each page file records
the value it was made with, so changing it extracts every selected page again.
It doesn't redo the survey.

## The spelling guide

When a page's stored text is readable, page extraction sends the stored lines
that show on the page with its request as a spelling guide, in the order the PDF
stores them. Text that doesn't show, such as the invisible text layer of an OCR
scan, is never sent as a guide. A page's stored text is readable when its
`text.quality` in `pdf_facts.json` is `good`, which means the page has stored
characters and few of them are control, private-use, unassigned or replacement
characters. The guide leaves those characters out. It writes ligatures and other
presentation forms as plain characters, such as "ﬁ" as "fi", so an answer never
copies them.

The page image decides what the page holds: its content, layout and reading
order, the order of the letters in each word, how many symbols there are, and
which text is raised or lowered. For text the image shows, the guide decides
which letter, digit, punctuation mark or symbol each character is, such as an
accent, a hyphen, a look-alike letter or a minus sign that is hard to make out
in the image. A symbol the PDF stores twice is written once when the image shows
it once. A symbol the stored text lacks, such as a check box, an arrow or a star
drawn as a graphic, is still written, with the character the image shows. The
[notation rules](#notation-and-ruby) still decide the form of raised and lowered
text, so a stored 82 for a printed 8² is written 8². The model never copies
stored text that the image doesn't show.

The guide is on by default. Turn it off when a PDF stores wrong letters in text
that still looks readable, such as a font whose characters don't match its
glyphs, or right-to-left text stored in visual order, which gives the guide
reversed words. With the guide off, a request sends no stored text beyond the
page's repeated lines and its form fields' values, and the model reads every
character from the image. A page that sends no guide lines with the guide on,
such as a page whose stored text isn't readable, gets the same instructions as
with the guide off, with no rules about a guide.

```yaml
advanced:
  extraction:
    spelling_guide: false
```

```python
import pydelity

result = await pydelity.arun(
    "document.pdf", advanced={"extraction": {"spelling_guide": False}}
)
```

Set it in a config file or from Python. It has no command-line option. Changing
it extracts again only the selected pages that have guide lines to send. It
doesn't redo the survey. The guide's lines and its rules add to each request's
size, and the estimate counts them. See [The estimate](../costs/#the-estimate).

## Styles and fills

Page extraction can keep the styles printed in the text and the colors printed
behind table cells and boxes. Some documents carry meaning in them, such as a
chart that colors each row by how urgent it is and prints urgent treatments in
bold. This is off by default. Turn it on with `--styles` (`-st`) on the command
line, `styles: true` in a config file or `styles=True` in Python:

```sh
pydelity document.pdf --styles
```

```yaml
# In a config file
styles: true
```

```python
import pydelity

result = await pydelity.arun("document.pdf", styles=True)
```

With `styles` on, the model gives the stretches of each text that are printed in
bold, in italics, underlined, struck through or in a color other than the page's
ordinary text color. Every text the page prints counts: an item's text, a list's
entries, a table's cells, a field's prompt, value and options, and text printed
inside a figure. A figure's description and other text the model writes itself
get no styles. The model also gives the color printed behind each table cell and
each box. It reads all of this from the page image, so a scanned page gets them
too.

Each text stays as printed. No mark such as `**` is added for bold, so an
asterisk in the text is one the page prints. The styles sit beside the text as
runs, in the text's `styles` list, and for a field in `prompt_styles`,
`value_styles` and `option_styles`, which holds one list per option. A run has:

- `start` and `end`: where the stretch starts and ends in the text, counted in
  Unicode code points from 0, so that `text[start:end]` in Python is the
  stretch.
- `bold`, `italic`, `underline` and `strikethrough`: `true` or `false`.
- `color`: the stretch's text color as `#rrggbb`, or `null` when it is the
  page's ordinary text color.

A text's runs are sorted, don't overlap and each has at least one style. Text
with no style has no runs, so its list is empty. A table cell's or box's `fill`
is the color behind it as `#rrggbb`, or `null` when it is white or the page's
background, also for a white cell inside a colored box. For example, a cell
printed in bold on a red background:

```json
{
  "col_span": 1,
  "fill": "#fa7896",
  "row_span": 1,
  "styles": [
    {
      "bold": true,
      "color": null,
      "end": 9,
      "italic": false,
      "start": 0,
      "strikethrough": false,
      "underline": false
    }
  ],
  "text": "LOW STOCK"
}
```

The model writes a text's styles as pieces of the text, in order, each with its
style, and code works out each run's `start` and `end`. When the pieces don't
join to give the text, the answer fails the `content` check and goes back to the
model.

On pages that store their text, pydelity also measures the styles and fills in
the PDF and compares them with the answer. See
[Styles compared with the PDF](#styles-compared-with-the-pdf). Assembly,
translation, the domain schema and projection keep the styles, so they reach
`document.json` and `domain.json`. See [document.json](../outputs/#documentjson)
and [domain.json](../outputs/#domainjson).

Each page file records the setting it was made with, so changing `styles`
extracts every selected page again. Later steps ask again only where the new
page files change what they send. It doesn't redo the survey. With `styles` off,
page files have no runs and no fills, and no request asks for them.

## How a page is read

For each page, pydelity:

1. Draws the page and its neighboring pages as images, and turns each one
   upright, using the rotation the survey gave for each page. Sideways tables
   and rotated pages are read the right way up. Each image is as large as
   Anthropic and OpenAI both accept without shrinking it, and never more than
   300 DPI: about 2,200 pixels on the long edge for a Letter or A4 page.
2. Sends the images to the model in page order: the pages before, the page to
   extract, then the pages after. A short text before each image says which page
   it shows. The neighboring pages are for context only, to show how content
   that runs across the page's edge carries on, and the answer holds only the
   page's own content. The request also carries the survey's labels and some
   hints about the page: the writing direction the survey found, the page's
   repeated lines with their stored text and what the survey found each one to
   be, and the page's named fillable form fields, with the values and marks that
   show on the page. Push buttons and fields that are hidden, covered, protected
   as passwords or off the page are left out. When the page's stored text is
   readable, the request also carries its stored lines as a spelling guide. See
   [The spelling guide](#the-spelling-guide). The hints and the guide come from
   the survey and the PDF's stored data, which can be wrong, so the model gives
   what the image shows where they disagree.
3. Checks the answer in code, and sends it back to the model with the failed
   checks listed, up to `advanced.extraction.check_retries` times (2 by
   default). An answer that gives again only failures that are not strict, as
   [When an answer fails a check](../models-and-providers/#when-an-answer-fails-a-check)
   explains, is kept with no further request. Differences from the hints are
   never sent back.
4. With the verifier on, sends the same images, the answer, the checks it still
   fails and its differences from the hints to the verifier, a second request to
   the same model, which reviews the page against its image. It also gets copies
   of the page with a numbered outline around each item and container, and a
   legend for the numbers. It judges the content from the clean image and the
   boxes from the marked copies.
5. Turns each box back into points on the page as displayed, cuts out each
   figure as an image and writes the page file. Each figure's image takes a
   12-point margin on every side of its box, within the page, so a box drawn a
   little short of the figure still holds all of it. The figure's `bbox` stays
   as the model gave it.

The model reads the page in the direction it is written, with the survey's
writing direction as a hint. Pages with columns are read column by column: from
the left on left-to-right pages, from the right on right-to-left pages, and for
vertical text, in the order its script reads its columns.

## Notation and ruby

Page extraction's instructions ask the model to write notation as printed:

- A raised or lowered digit, sign or letter takes its Unicode superscript or
  subscript form, such as 8², 10⁻², m³, CO₂ and aₙ, also when it wraps onto the
  next line.
- A symbol keeps its own character, such as ×, −, ±, √, ≤, °, π and ½, never a
  look-alike letter or a word spelled out.
- A formula set apart from the text is a formula item, with its `text` as
  printed and its `latex`.
- Inline notation that has no Unicode form, such as a stacked fraction or a root
  over an expression, is a formula item of its own, with its text as printed and
  its LaTeX, between the text items before and after it.
- Ruby, a small reading printed beside a word, goes in parentheses right after
  the word it belongs to, such as 令和（れいわ）, never on a line or in an item
  of its own.

The stored-text hints read these forms as the plain text the PDF stores, so they
don't list a difference for them. See
[Text compared with the PDF's stored text](#text-compared-with-the-pdfs-stored-text).

## How a page is checked

pydelity looks at each answer in code in two ways: with checks and with hints.
The [page extraction checks](../../reference/extraction-checks/) reference lists
both.

**Checks** test the answer against itself, the survey's labels and the page:
that every label fits the survey's labels and the item's role and kind, that
each item holds the content its kind needs, that a table's cells and spans fill
its grid, that only checkboxes and radio buttons have a `checked` state and only
`choice` fields have options, that a table's `readings` match the cells they
name, that every item with text and every figure's description has a valid
language tag, that boxes are well formed, sit on the page and aren't shared,
that containers and captions point at items that exist, that only a caption
names a table or figure on the page before or after, and that a figure shown in
a table cell names a table on the page and a row and cell that table has. A
table row that is one cell across every column, holding a heading line followed
by lines that start with list markers, fails the `content` check, since a box
whose content runs down the page is a container. An answer that fails a check
goes back to the model with the failures listed, under the rule in
[When an answer fails a check](../models-and-providers/#when-an-answer-fails-a-check).
pydelity puts each check the kept answer still fails on the review list and goes
on with the run.

**Hints** compare the answer with what pydelity measured in the PDF or the
survey found:

- `reading_order`: whether the items follow the writing direction the survey
  found
- `artifacts`: whether each repeated line the survey found to be page furniture
  sits in an item with role `artifact`
- `form_fields`: whether as many field items name each fillable form field as
  the page has, with the same values or marks where the page shows them clearly,
  and whether a field item names a field the page doesn't have. A fillable field
  inside a table cell can be listed when the answer keeps it as the cell's text.
- `text_dropped` and `text_added`: lines of the PDF's stored text that the
  answer doesn't have, and lines of the answer that the stored text doesn't
  have. See
  [Text compared with the PDF's stored text](#text-compared-with-the-pdfs-stored-text).
- `text_outside_box`: text items whose box holds little of the stored text that
  matches their text, so the box may sit on other content. See
  [Text compared with the PDF's stored text](#text-compared-with-the-pdfs-stored-text).
- `images_dropped`: images the PDF places inside a table that no figure item
  covers, such as pictures in a table's cells that the answer left out. See
  [Pictures inside tables](#pictures-inside-tables).
- `styles_differ` and `fills_differ`, with `styles` on: stretches of text styled
  differently from the PDF's stored text, and table cells and boxes whose color
  differs from what the PDF draws behind them. See
  [Styles compared with the PDF](#styles-compared-with-the-pdf).

Measurements and the survey can be wrong, so the model's reading of the page
image decides. A difference from a hint is never sent back to the model and
never fails a page or a run. It goes on the review list, unless a verifier
passed the page or its correction was kept. The page file's `hints` keeps every
difference either way.

A page fails, and the run stops, only when no usable answer comes back, such as
when the model refuses, runs out of output tokens or the provider keeps
returning errors. See
[When page extraction fails](../models-and-providers/#when-page-extraction-fails).

Page extraction's verifier is off by default. When you turn it on, it looks for
what code can't judge, such as a missed or merged item, a misread word, a wrong
reading order on a complex page or a box on the wrong content. It either passes
the page or lists the problems, usually with a corrected answer. The correction
goes through the same checks and retries. pydelity keeps it when it passes every
check, whatever its differences from the hints. Otherwise pydelity keeps the
first answer and puts each problem the verifier found on the review list. The
page file keeps the verifier's verdict, whether or not its correction was used,
and says when no verifier reviewed the page.
[Review answers with a verifier](../verifiers/) shows how to turn it on and what
it costs.

## Text compared with the PDF's stored text

Many PDFs store their text as well as drawing it. On pages where that stored
text reads well, pydelity compares it with the text in the answer, in any
script, to find lines the model dropped or added. Stored text can be wrong while
the page looks right, so these differences are hints and are never sent back to
the model. Each goes on the review list unless a verifier passed the page or its
correction was kept. With the verifier on, its request quotes the stored lines
each difference is about, and the page image decides whether the answer is
wrong.

Only stored text that shows on the page is compared. Pages whose stored text is
missing, invisible, garbled or mostly unlike the answer skip the comparison, and
the page file's `text_comparison` says why. A scan, with or without an OCR text
layer, gets `no_text_layer`. On such a page nothing measured can point to a line
the model left out, so read it against the PDF.

A line the PDF stores twice in the same place is read once, so an answer that
gives it once has no `text_dropped` difference. A line printed in two places on
the page still needs to be in the answer twice. Text written by the
[notation rules](#notation-and-ruby) matches its plain stored form. So 8²
matches a stored 82, CO₂ a stored CO2, and a word followed by its ruby reading
in parentheses matches the word and the reading stored on lines of their own.

`text_outside_box` compares where the stored text sits with the boxes of the
answer's text items. Each stored line belongs to the text item whose text holds
at least half of it and whose box is nearest the line. A text item is listed
when less than half of the stored text that belongs to it sits inside its box,
judged by the center of each line's box. `details.share` gives that share. A
listed box may sit on other content, or a stored line may be joined wrongly, so
check the page in the report.

## Styles compared with the PDF

With `styles` on, pydelity reads the PDF's stored text a second time for its
styles, and the page's drawings for its fills, and compares them with the
answer. A page gets these two hints only when its stored text is compared with
the answer, as above, and most of its stored characters are drawn on the page. A
scan with an OCR text layer has its text written invisibly over the page image,
with no styles, and draws no fills, so it gets neither hint. Its styles and
fills still come from the model's reading of the image.

- `styles_differ` matches each stored line with the answer text that holds the
  most of it, and compares the bold, italics, underline, strikethrough and color
  of each letter and digit they share. Spaces and punctuation aren't compared. A
  stored character is bold or italic as its font is. It has a color when its
  color isn't like the page's main text color, the color of most of the page's
  characters. It counts as underlined or struck through only when a thin drawn
  line runs under it or through it and ends within two points of the ends of the
  text it runs along, so table rules and box edges don't count.
- `fills_differ` compares each table cell with the filled shape drawn behind its
  text, and each box with the smallest filled shape that covers at least half of
  it. White, the page's background and shapes that cover nearly the whole page
  are never fills.

Two colors are alike when none of their red, green and blue values, from 0 to
255, differ by more than 32, or when both are near-black, with no value
above 48. So a model's reading of a printed color can be a little off, and the
different blacks PDFs print text in, such as `#000000` and `#231f20`, match.

The model's reading of the page image decides. A difference is never sent back
to the model, and it goes on the review list like the other hints. The
measurement can be wrong too. A short line split across table cells can be
matched with another text that shares half its words. A line whose words a text
holds twice can be compared with the wrong copy. On a page printed mostly in a
color, black text counts as colored. Check such differences against the page in
the report. The [page extraction checks](../../reference/extraction-checks/)
reference gives the exact rules.

## Pictures inside tables

A model can leave the pictures in a table's cells out of its answer. To find
them, pydelity reads where the PDF places images on the page and compares them
with the answer's figures. For each table in the answer, it takes each image
whose center lies inside the table's box, and lists each one whose center no
figure item's box covers as an `images_dropped` difference, with the table's
item and the image's box. A figure that covers several images, such as one
picture made of parts, covers each of them.

The comparison leaves out:

- images whose shorter side is under 18 points, which are taken as icons,
  bullets, checkboxes or parts of a larger picture
- an image whose box holds the whole table, such as a scanned page or a
  background
- pictures the PDF draws as vector graphics rather than placing as an image

Images that the PDF crops, hides or covers are left out too. Like the other
hints, a difference never sends the answer back.

## Boxes that can't be placed

A model can give a box that makes no sense, such as one with no area or one off
the page. When the answer is kept anyway, the item's `bbox` is the whole page,
`bbox_valid` is `false`, and a figure gets no image (`crop` is `null`). A link
to a container that doesn't exist or loops back is recorded in
`container_status` as `broken`, and a figure's link to a table cell that doesn't
exist is dropped. The item's content is kept, and each problem goes on the
review list.

## Covered and concealed content

A PDF can store content that its pages don't show, such as words under a black
box, text drawn in white or a hidden layer. By default, pydelity doesn't try to
recover content that someone concealed on purpose. Page extraction reads images
of the pages as displayed. Stored text and form values that don't show on the
page are left out of the hints, the spelling guide and the text comparison.

This is not redaction. The original PDF, with everything stored in it, still
goes to the provider for the survey, assembly's outline and the domain schema,
and for their verifiers. Their instructions tell the model to use only what the
pages show, but pydelity can't check that it does. pydelity doesn't identify
redactions and doesn't remove anything from the PDF. If your provider must not
receive some content, remove it from the PDF before you run pydelity.

Every run logs this notice, and the report repeats it:

```text
Recovery of intentionally concealed content is off. Some steps still send the original PDF to their providers. pydelity neither identifies redactions nor sanitizes the PDF.
```

### Allow recovery for one PDF

Turn recovery on only when you're allowed to read the concealed content and to
send it to your providers.

| Where        | Allow                           | Forbid                           |
| ------------ | ------------------------------- | -------------------------------- |
| Command line | `--recover-obscured` (`-ro`)    | `--no-recover-obscured` (`-nro`) |
| Python       | `recover_obscured=True`         | `recover_obscured=False`         |
| Config file  | `recover_obscured: "<SHA-256>"` | `recover_obscured: false`        |

The command-line option and the Python argument apply to one run and to the PDF
it opens. Both replace the config file's value for that run. Giving both
command-line options is an error.

A config file can be reused for another PDF, so it must name the PDF by its
SHA-256 digest. `true` is an error there. When the digest belongs to another
PDF, the run stops with a settings error before any request. `pdf_facts.json`
gives the digest, and so does `measure`:

```python
import pydelity

# Measuring calls no model and needs no API key.
facts = await pydelity.ameasure("document.pdf")
print(facts.pdf.sha256)
```

```yaml
# In a config file. Replace [PDF_SHA256] with the 64-character digest.
recover_obscured: "[PDF_SHA256]"
```

No other setting turns recovery on. `--yes`, `--overwrite`, `--verify` and going
over `max_cost` don't.

### What recovery does

For each page you extract, pydelity looks for drawing that something later in
the page covers. When it can isolate that drawing, the page's request and its
verifier's carry a second image of the same page that shows it. The model still
reads the displayed page first, and reads covered content only where it is
legible. The second image is never sent for a neighboring page. A black mark in
a scanned image has nothing stored under it, so there is nothing to recover.

`inputs.supplement.status` in each page file says what happened: `present` when
the second image was sent, `absent` when there was nothing to isolate, `failed`
when the image couldn't be made, and `off` when recovery was off. After
`failed`, the page is read from the displayed page only. The next run with
recovery on tries to make the image again and extracts the page again if it can.

### Where recovered results go

Results made with recovery on go in their own folder, `recovered/<SHA-256>/`,
inside the output folder. Results made with it off stay in the output folder
itself, and neither replaces the other. An edit to `schema_proposed.json` in one
doesn't change the other. `cost.jsonl`, `cost_state.json` and `uploads.json`
stay in the output folder and count both.

To read recovered results in Python, give `load` the digest:

```python
import pydelity

digest = pydelity.load("pydelity-output/document").facts.pdf.sha256
result = pydelity.load("pydelity-output/document", recover_obscured=digest)
```

### Where recovered content can reach

Recovered content becomes part of the page file, and every later step works from
the page files. It can therefore reach the provider of each later step, that
provider's prompt cache, the files in `recovered/<SHA-256>/` and the report
there. Turning recovery off later doesn't delete those files or take back
anything a provider has already received.

## Pages run at the same time

pydelity extracts up to 8 pages at the same time, each as its own requests. Set
`advanced.extraction.concurrent_pages` (1 to 32) to change that. If your
provider account has low rate limits and runs fail with rate-limit errors, lower
it.

If one page fails, for example because the provider keeps returning errors or
the model refuses, the run stops and the pages still in progress are canceled.
Pages already written stay saved, and the next run without `overwrite` extracts
only the rest. See
[When page extraction fails](../models-and-providers/#when-page-extraction-fails).
