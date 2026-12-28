---
title: Page-break checks
description:
  The checks every page-break verdict goes through, the hint it is compared
  with, how the verifier's verdict is compared with the judge's, and how a box
  in two forms is listed.
sidebar:
  order: 17
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

Each verdict, from the judge or the verifier, goes through the checks. A check
tests the verdict against the page files of the break's two pages. While retries
remain (`advanced.page_breaks.check_retries`), a verdict that fails a check is
sent back to the model with its failures listed. The model must fix each strict
failure. A failure that is not strict, named under its check below, rests on a
rule about what documents usually print or how they lay it out, and the two
pages can show that the rule does not fit. The model is asked to check each such
failure against the two pages and to give that part of its verdict again where
it was right. A verdict whose failures are all not strict, each one also on the
model's previous verdict, is kept with no further request. Otherwise the verdict
given at the last allowed attempt is kept. On a kept verdict, a failure's
`left_because` is `model_kept` when it is not strict and was on the previous
verdict, and `retries_ran_out` otherwise. A review issue made from a failure has
the same `left_because`. Each check the judge's verdict still fails becomes a
review issue. The checks the verifier's verdict still fails are saved in the
verdict file's `verification` and are not review issues. The hint compares the
judge's verdict with the survey's start markers, which can be wrong, so the
model's reading of the pages decides. A hint difference never sends a verdict
back and never stops a run.

The judge's verdict is always the one kept. The verdict file's `checks` holds
each check's result on it, and its `hints` the hint's differences. With the
verifier on (`advanced.page_breaks.verify`, or `verify`), the judge's request is
sent again for the verifier, so it judges the break without seeing the judge's
verdict, and code compares the two verdicts. A hint difference becomes a review
issue unless the verifier's verdict matches the judge's. With the verifier off,
every hint difference is a review issue. When a page of a break has no content
items, no request is made. The verdict says nothing continues, and its `checks`
record 0 attempts.

Each review issue of a break has the page before the break as its `page_index`,
names both pages in its message, and names the item it is about in `item_id`
when that item is on either page.

## Checks

### `ids`

Check that every ID the verdict names exists on the page it is named for.

Ends and earlier containers are on the earlier page. Starts, later containers,
repeated items and the items carrying markers are on the later page. Each entry
belongs to the item named with it, and each marker's row and cell exist in its
item's table. Each box in two forms names a table item or a container on each
page, one of each.

### `continues`

Check that `continues` is true when the verdict names pieces, and only then.

### `duplicates`

Check that no item, entry or container is named twice where once is allowed.

### `joins`

Check each piece against the rules of its join.

Each join ends and starts in items of the kinds it joins, sets the fields it
uses and leaves the others null. Both ends of every piece have the same role, so
a heading carries on only into a heading and is never a list entry. An end in
page furniture is left to the `furniture` check. `continue_text` joins two items
of one kind, `continue_entry` joins the last or first entry of a list and never
starts in an entry with its own marker, since a printed number or bullet starts
a new entry. The table joins keep `repeated_header_rows` and `cell_joins` within
the later table. `new_entry` starts in a list, and ends in a list or in a text
item, for a list whose part on the earlier page was extracted as text. Its
`level_change` is at most 1, and goes back out no further than the entry it ends
in sits deep on its page, unless that item opens its page. `repeat` joins only
cells, and `newline` joins code and cells.

Each continuing cell of a table join names a cell of the earlier table whose
rows reach that table's last row, and a later cell, if any, in the later table's
first row after the repeated header rows. Its text join is null when it has no
later cell, and no earlier or later cell is named twice. In `merge_split_row`, a
named later cell's value in `cell_joins` is null.

The failures for a `continue_entry` piece that starts in an entry with its own
marker, and for a `level_change` that goes back out too far, are not strict. The
others are strict.

### `caption_links`

Check that each caption link joins a caption to tables or figures past the
break.

A link's caption is an item with role caption on one page, and its items are
tables or figures on the other page, none of them page furniture, each named
once. No caption is in two links. These failures are strict. The links are also
tested against the page files' `caption_of_page` flags, and those failures are
not strict, since page extraction can be wrong.

### `furniture`

Check that no piece ends or starts in page furniture.

### `header_rows`

Check that repeated header rows repeat rows of the earlier table.

For each table piece with `repeated_header_rows` n above 0, the later table's
first n rows must match, in order, n different rows among the earlier table's
first n + h rows, where h is the earlier table's `header_rows`. Rows match by
their cell texts joined in order, and two empty rows match.

The failure for a later row that matches no earlier row is not strict. The
others are strict.

### `repeats`

Check repeated items and cells against the earlier page.

A field, list, table, formula or figure needs comparable content in one earlier
item of the same kind. Only printed text is compared for figures. Checkbox and
radio states must match even when both controls lack a prompt. Standalone
symbols are compared literally. A repeated item with text matches when its text
matches an item's text, a list entry's text, or a table row's cell texts joined
in order, or when either contains the other in comparison form. A cell of a
merged row whose cell join is `repeat` must have text, and that text must match
the text of a cell in the split row on the earlier page, the earlier table's
last row, in the same way. Any cell of that row counts, so cells that span
differently on the two pages still match. A continuing cell whose text join is
`repeat` must have a later cell with text that matches its earlier cell's text.

A repeated item must precede its piece's start. A later item is a strict
failure, as is missing required cell text. The duplicates check handles the
start itself. The model can reaffirm a content mismatch on retry.

### `markers`

Check that each continuation marker is in the text that carries it.

Its failures are not strict.

## Hints

### `start_markers`

Compare where pieces start with the survey's start markers.

A piece starts with the start entry's text, a list's first entry, the cell texts
of a table's first row after the repeated header rows, or the start item's text.
A start marker whose comparison form is empty is skipped. Two kinds of piece are
skipped too: an `append_rows` piece, whose new rows can begin with a start
marker while the table carries on, and a piece whose verdict names a
continuation marker in its start, on its start item and, for a table, on the row
its start text comes from.

## How text is compared

Text is compared as overlapping runs of three characters, after Unicode NFKC
normalization and case folding, keeping only letters, marks and digits. Spaces,
punctuation and line breaks drop out, so scripts written without spaces between
words compare the same way as others, and no word list or tokenizer is needed.

Two texts match when their comparison forms are equal, or when both have at
least 3 characters and a Dice coefficient of at least 0.8 over those runs of
three characters.

## Comparing the two verdicts

Compare the kept verdict for a break with the verifier's.

When only one verdict says content continues, that is the one difference about
pieces, and when neither does, no piece is compared. Otherwise the pieces are
paired by their end, then by their start. Each piece left unpaired is a
difference, the kept verdict's first, and each pair is compared field by field
in the kept verdict's order. Continuing cells are paired by their earlier cell,
and each one whose later cell or text join differs, or that only one verdict
names, is a difference. Caption links are compared whatever `continues` says,
paired by their caption, and each link only one verdict gives, or whose items
differ, is a difference after those about pieces. Repeated items, markers,
containers, boxes in two forms and the reason are not compared.

### `verdicts_differ`

Each way the verifier's verdict differs from the judge's is a review issue. Its
`details` hold the `field` that differs, one of `caption_links`, `cell_joins`,
`continues`, `continuing_cells`, `end`, `join`, `level_change`, `piece`,
`repeated_header_rows`, `start`, `text_join`, each verdict's value as `kept` and
`verifier`, the `item` and `entry` where the piece ends on the page before the
break, null when no piece applies, the `cell` of one cell's join, and the `row`
and `cell` of one continuing cell's cell in the earlier page's table. The
verdict file's `verification` keeps each difference.

## Boxes in two forms

Page extraction extracts each page by itself, so a box or table that carries on
across a break can be a table on one page and a container on the other. No join
links a table's content to a container's, so the verdict records such a box in
`mismatched_boxes`, by the table's item ID on its page and the container's ID on
the other. The `ids` and `duplicates` checks cover these IDs like every other ID
the verdict names.

### `box_forms_differ`

Each box in two forms is a review issue, whatever the checks, the hint and the
comparison found, and it never sends a verdict back. The judge's boxes come
first, then each box only the verifier's verdict records. Its `details` hold the
`earlier` and `later` IDs and which `verdict` records it, `kept` or `verifier`.
Its `item_id` is the table's item ID when exactly one of the two IDs is a table
item on its page.
