---
title: Assembly checks
description:
  The checks every assembly answer goes through and the other review issues
  assembly records.
sidebar:
  order: 18
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

Assembly asks its model about three kinds of answer: how a chain's items join,
the outline, and the plain versions of a batch of texts. Each answer, from the
model or in a verifier's correction, goes through the checks for its kind. A
check tests the answer against what was sent. Nothing is compared with the
survey, and no text is compared with the contents pages or the bookmarks. While
retries remain (`advanced.assembly.check_retries`), an answer that fails a check
is sent back to the model with its failures listed. Every failure here is
strict, so an answer goes back until it passes or retries run out. Each failure
the last answer still has is marked `retries_ran_out` in its `left_because`, and
so is a review issue made from it.

What happens to an answer that still fails a check depends on its kind. A
chain's answer is not used, and the chain stays split, with one `chain_split`
issue that names the checks it fails. The outline is used, and each failure
becomes a review issue. A batch of plain versions is used, and each failure
about a text the document holds becomes a review issue. A text the batch gives
no plain version keeps none.

At a break whose verifier ran and whose two verdicts differ, assembly first asks
its model to decide the break. The decision goes through page-break
verification's checks and its retry rule, described on
[Page-break checks](../page-break-checks/), and becomes the break's verdict even
when it still fails one. Each check it still fails becomes a review issue under
that check's name.

While assembly's verifier is on (`advanced.assembly.verify`, or `verify`), it
reviews each decision, chain answer, outline and batch of plain versions right
after the answer is accepted. Its correction is used in place of the answer when
it passes every check. Otherwise the answer is used.

Every review issue of assembly has `assembly` as its `step` and is listed in
`document.json`'s `issues`, before translation's. The `details` of each issue
except `verdict_not_applied` name the answer file in `assembly/` as `file` and
the answer's `kind`: `chain`, `decision`, `outline` or `plain`.

## Checks on a chain's answer

### `references`

Check that every reference names the chain's content where its kind allows.

A unit's text takes text and code items and list entries, and a list entry or
table cell also takes table cells. A copied row names a table row, a unit's item
names an item, and a cell's figures name figure items, of the chain or offered
to it, that page extraction placed in no table cell. The destination must be
able to reach the figure's page. Pictures in disjoint row spans of a continued
table stay in page order. An offered figure is named only there. Rows and cells
exist in their tables, and nothing named is content the verdicts leave out.

### `kinds`

Check that each unit fills the field its kind uses and no other.

A text or code unit fills text, a list unit entries, a table unit table, and a
figure, field or formula unit item, which names one of the chain's items of the
unit's kind. Each text and list entry has a source, each table row gives either
a copied row or its cells. Each unit holds content from one connected group of
sources. Captions stay separate from other roles. The resulting table must have
valid spans and a header within its rows. An answer that cannot join the chain
gives no units.

### `coverage`

Check that every piece of the chain's content has one place.

Each atom must occur once across the units and the omissions. The figures a cell
shows do not count. An item with extra content must be copied whole. No two
units may start with the same item, since a unit's ID comes from its earliest
item. An answer that cannot join the chain passes.

### `verdict_joins`

Check that the units keep what each piece of the verdicts says.

The ends of a `continue_text` or `continue_entry` piece are neighbors in one
slot, in order. Those of a `new_entry` piece end one entry of a list unit and
start the next. Continued lists and marked or nested lists in boxes keep their
entries in separate, consecutive slots in page order. Only an explicit
continuation can extend an entry across a break. Table joins and boxes in two
forms keep the cells of each source row together in their original row order.
Each cell still spans the same surviving rows of its source table. Each slot
takes at most one cell from each source row. Only the two parts of a split row
combine.

One table unit holds the rows of a `merge_split_row` piece's two tables, and
exactly one of its rows, the merged row, holds cells of both. The merged row,
with the spanning cells whose rows include it, holds every cell of the earlier
table's last row and of the later table's merged row, its first row after the
repeated header rows, that the verdicts do not leave out and that no continuing
cell of the piece names, and the merged row's other cells hold no other cell of
either table. In each of its cells with sources from both tables, the earlier
table's sources come first, and the later table's first source directly follows
the earlier table's last. Every other row with cells of the earlier table comes
before the merged row, and every other row with cells of the later table comes
after it. When the later table has no merged row left, or each cell of it is
left out by the verdicts or is the later cell of one of the piece's continuing
cells, the piece is checked as an `append_rows` piece is.

A continuing cell stands on its earlier cell when retained. Named or uniquely
aligned repeats lead back to the retained cell, including across split rows.
Other omissions have no known source. A spanning cell is an answer cell that
holds the cell a continuing cell stands on, or, for a continuing cell that
stands on none, its later cell when one is named and the verdicts keep it, and
it carries each such continuing cell. Its page cells are the cells it holds and
the later cells of the continuing cells it carries that the verdicts leave out.
A cell's page rows are its row and the rows its `row_span` covers in its page's
table. The rules above, which table unit holds both tables, the order of its
rows, no row mixing the two for `append_rows`, and the merged row, look only at
cells outside spanning cells, apart from the merged row's first rule, which also
counts the cells of the spanning cells whose rows include it. When spanning
cells hold every kept cell of one of the two tables, the table unit that holds
both is the one that holds those spanning cells and the other table's rows.

Each spanning cell is a cell of its own, not part of a copied row, in the table
unit that holds both tables of each piece whose continuing cells it carries. It
holds cells only of those tables and of the two tables of each `merge_split_row`
piece whose merged row lies within its rows, so a label in a row split at one
break can go on past another break in one cell. It holds the later cell of each
continuing cell it carries, when one is named and not left out. It lists its
sources one table after another, in page order, and each table's page cells, a
left-out later cell first, share a column and follow each other vertically. A
continuing label cannot extend over unrelated rows. For each of its page cells,
and for each continuing cell it carries that names no later cell, for the later
table's first row after the repeated header rows, every row of the table unit
that holds a cell outside spanning cells from those page rows lies within the
spanning cell's rows, its own row and the rows its `row_span` covers. The joined
cells must also keep the rows they shared and the order of separate records in
each source table, even when every cell on a row continues across a break. A
continuing cell that stands on no cell and has no later cell the verdicts keep
is not checked.

An explicit join between two nonempty, named or uniquely aligned cells requires
those sources to be neighbors in one table cell, earlier first. A slot with
neighbors that no piece joins has a separator. The ends of a piece whose text
join is `repeat` or `null` are such neighbors. An answer that cannot join the
chain passes.

## Checks on the outline

### `tree`

Check that each node's parent is a node and that no parents loop.

### `order`

Check that each node's parent comes before it in reading order.

### `headings`

Check that every heading unit is a node or left out, once, and nothing else is.

### `navigation`

Check that each unmatched ref names contents-page content or a bookmark.

Contents-page content is a contents-page unit, one of its entries, or one of its
rows.

## Check on plain versions

### `plain_versions`

Check that every text sent gets one plain version, and no other text does.

The style pieces of each plain version must join to it, and a null plain version
has none, since its text keeps its own styles. An empty list of pieces counts as
none.

Nothing checks what a plain version says. The plain versions of translations get
this check too, as translation's.

## Other review issues

These never send an answer back.

### `chain_split`

A chain that stays split, because the model says its items cannot be joined or
its answer still fails a check after every retry. Each of its items is a unit of
its own, and nothing is left out. The issue is on the chain's first page and
item, and its `details` hold the chain's `items`, its `pages` and the `unit` it
would have made.

### `contents_unmatched`

A contents-page unit, entry or row, or a bookmark, that the outline matches to
no heading, with the model's `reason`. Its `details` hold the `ref` the
outline's request gave it.

### `heading_left_out`

A heading unit the outline leaves out, with the model's `reason`. Its `details`
hold the `unit` and its `pages`.

### `verdict_not_applied`

A value in a break's verdict that assembly cannot apply, such as a piece that
ends in an item not on its page, so assembly skips it. The issue is on the page
before the break, and its `details` hold the break's `pages`, the `verdict` the
value is in, `kept` or `decision`, its `field` and the IDs it names.

### `verifier`

A problem assembly's verifier found in an answer whose correction is not used,
because it gave none or its correction failed a check. The issue is on the item
and page of the `ref` the problem names, when it names one.
