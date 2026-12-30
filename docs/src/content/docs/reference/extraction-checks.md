---
title: Page extraction checks
description:
  The checks every page answer goes through, the hints it is compared with, and
  the other review issues page extraction records.
sidebar:
  order: 16
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

Each page answer, from the extraction model or in a verifier's correction, goes
through the checks and is compared with the hints. A check tests the answer
against itself, the PDF's profile and the page's area. While retries remain
(`advanced.extraction.check_retries`), an answer that fails a check is sent back
to the model with its failures listed. The model must fix each strict failure. A
failure that is not strict, named under its check below, rests on a rule about
what documents usually print or how they lay it out, and the page can show that
the rule does not fit. The model is asked to check each such failure against the
page and to give that part of its answer again where it was right. An answer
whose failures are all not strict, each one also on the model's previous answer,
is kept with no further request. Otherwise the answer given at the last allowed
attempt is kept. On a kept answer, a failure's `left_because` is `model_kept`
when it is not strict and was on the previous answer, and `retries_ran_out`
otherwise. A review issue made from a failure has the same `left_because`. Each
check the kept answer still fails becomes a review issue. A hint compares the
answer with what code measured or the survey found about the page, which can be
wrong, so the model's reading of the page image decides. A hint difference never
sends an answer back and never stops a run.

A verifier correction replaces the extraction when it passes every check,
whatever its hint differences. The page file's `checks` holds each check's
result on the kept answer, and its `hints` each hint's differences. A hint
difference becomes a review issue unless the verifier passed the page or its
correction was kept. With the verifier off (`advanced.extraction.verify`, or
`verify`), every hint difference is a review issue.

## Checks

### `labels`

Check that each label is in the profile and fits its item's role and kind.

The label `other` fits any item that no other label in the profile fits; those
items are listed for review as `no_matching_label` instead.

### `content`

Check that refs are unique and each item holds the content its kind needs.

Only checkboxes and radio buttons have a checked state, and each needs one. Only
choices can have options. Each text's style pieces join to the text, a null text
has no pieces, a field has one `option_styles` entry per option, and every style
color and cell fill is `#rrggbb`. A figure shown in a table cell names a table
item on the page and a listed cell by integer positions. Valid figure and table
boxes must not be separated. A table's cells fill its grid, with valid spans,
rows of one width and header rows within its rows. Each of its `readings` quotes
text exactly as its cells hold it, and no two use the same characters. A table
of two or more columns fails when a row is one cell across every column that
holds a heading line followed directly by at least two lines that start with
list markers, since a box whose content runs down the page as headings and lists
is a container.

The failures for a table with no text in any cell and for such a row are not
strict. The others are strict.

### `languages`

Check that each language tag is valid and every item with text has one.

A figure's description language is checked too. It can differ from the item's
language, which is the language of the text printed inside the figure.

### `boxes`

Check that every box is well formed and on the page, and no two items share one.

The failure for items with the same box is not strict. The others are strict.

### `containers`

Check that containers exist, do not nest in a loop, and hold what names them.

A container's fill is `#rrggbb` or null. The failure for an item or container
outside its container's box is not strict. The others are strict.

### `captions`

Check that each caption names the items it captions, and only captions do.

A caption's `caption_of` lists at least one ref and each ref once, and names
only items on the page that are not captions, so not the caption itself. A table
or figure printed in parts can have each part named by one caption. A caption
that names a table or figure on the page before or after sets `caption_of_page`
and lists in `caption_of` only what it also names on its own page. The
neighboring page must exist in the PDF.

The failure for a caption that names no item on its page and sets no
`caption_of_page` is not strict. The others are strict.

## Hints

### `reading_order`

Compare the reading order with the writing direction the survey found.

This is a hint. Over consecutive items of the page's flow (headings, body text
and navigation), a jump back against the direction agrees with it only with a
move to a new column, or to a new band on a page written top to bottom.

### `artifacts`

Compare the page furniture the survey found with the items of role artifact.

This is a hint. Each line the survey classed as page furniture is found on the
page in the stored text, at every place a line with its normalized form sits.
The line agrees when the center of at least one of those places lies inside the
box of an item with role `artifact`, within 20 grid units. One is enough, since
body lines can share the furniture's form, such as a table's numbers beside a
page number. Its text is never compared with the answer's, since the stored text
can differ from what is printed. A furniture line the page's stored text does
not hold is skipped, and an artifact item with a malformed box is left out,
since the `boxes` check reports it.

### `form_fields`

Compare the page's fillable form fields with the field items that name them.

This is a hint. A field the PDF has more than once on the page, such as a group
of radio buttons, agrees when as many field items name it, with the same checked
states or values. Values are compared with whitespace collapsed. A stored value
or state that does not show on the page is not compared.

### `text_dropped`

Find lines the page's text layer has that the answer does not.

This is a hint. It runs only when the page file's `text_comparison` is
`compared`. A line also counts as found when its reversed text is in the answer.

### `text_added`

Find lines the answer has that the page's text layer does not.

This is a hint. It runs only when the page file's `text_comparison` is
`compared`.

### `text_outside_box`

Find text items whose box holds little of the stored text that matches them.

This is a hint. It runs only when the page file's `text_comparison` is
`compared`. Each text-layer line of at least three runs, read forward or
reversed as the text hints read it, matches the items of kind text that hold at
least half of its runs. It belongs to the matching item whose box is nearest the
center of the line's box, and to the earlier item on a tie. An item's share is
the runs of its lines whose center lies inside its box, edges included, over the
runs of all its lines. Items and lines with no match are never listed.

### `images_dropped`

Find images inside a table that no figure item covers.

This is a hint. An image counts for a table when its center lies inside the
table's box and its box does not hold the whole table's box, as a scanned page
or a background does. It is covered when its center lies inside a figure item's
box. Boxes compare within 20 grid units.

### `styles_differ`

Find stretches of the answer's text styled otherwise than in the text layer.

This is a hint. It runs only on a page whose styles and fills were measured,
which leaves out a scan with an OCR text layer, and when the page file's
`text_comparison` is `compared`. Each stored line is matched with one answer
text at most. That text holds the largest share of the line's runs of three
characters, at least half, and of the texts with that share, its item's box lies
nearest the line. A line that two or more texts hold equally well, with equally
near boxes, is not compared. Where the line and its text agree, the bold,
italic, underline, strikethrough and color of each letter, mark and digit are
compared. Spaces and punctuation are not compared. Two colors differ when only
one side has a color or the two are not alike. A stored character counts as
underlined or struck through only when a drawn line under it or through it ends
near the ends of the text it runs along, and either PyMuPDF marks the character
so or nothing else is drawn at the drawn line's ends.

### `fills_differ`

Find table cells and boxes whose fill differs from the page's drawn fills.

This is a hint. It runs only on a page whose styles and fills were measured,
which leaves out a scan with an OCR text layer, and when the page file's
`text_comparison` is `compared`. Each stored line is matched with one answer
text at most, as `styles_differ` matches lines, so a line printed in several
cells of one table is matched with none of them. A table cell is compared with
the fill drawn behind the lines matched with it inside the table, the smallest
filled shape that holds each line's center. A cell whose lines sit on a fill
behind the whole table is not compared, since that fill belongs to the table or
its box. A box is compared with the smallest filled shape that covers at least
half of it. White, the page's background and shapes that cover nearly the whole
page are never fills, in the answer or on the page. A white shape still hides
what is drawn behind it, so a white box drawn on a grey box has no fill. A cell
or box differs when only one side has a fill, or when the two colors are not
alike.

## How text is compared

Text is compared as overlapping runs of three characters, after Unicode NFKC
normalization and case folding, keeping only letters, marks and digits. Spaces,
punctuation and line breaks drop out, so scripts written without spaces between
words compare the same way as others, and no word list or tokenizer is needed.

## Other review issues

These are recorded without sending the answer back.

### `no_matching_label`

Record content that no label in the profile fits, once per role and kind.

An item with the label `other` passes the `labels` check when no other label
fits its role and kind. Sending the answer back cannot fix the profile, so such
content goes on the review list instead.

### `verifier`

A problem page extraction's verifier found on a page whose extraction it did not
replace, because it gave no correction or its correction failed a check. The
issue names the item or container the problem is about, when there is one.
