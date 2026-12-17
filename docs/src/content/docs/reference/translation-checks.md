---
title: Translation checks
description:
  The checks every translation answer goes through and the other review issue
  translation records.
sidebar:
  order: 19
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

Translation asks its model about two kinds of answer: the translations of a
batch of texts and, while `plain_text` is on, the plain versions of a batch of
translations. Each answer, from the model or in a verifier's correction, goes
through the check for its kind. While retries remain
(`advanced.translation.check_retries`), an answer that fails a check is sent
back to the model with its failures listed. Every failure here is strict, so an
answer goes back until it passes or retries run out. Each failure the last
answer still has is marked `retries_ran_out` in its `left_because`, and so is a
review issue made from it. The last answer is used, and each failure about a
text the document holds becomes a review issue. A text the batch gives no
translation or plain version keeps none.

While translation's verifier is on (`advanced.translation.verify`, or `verify`),
it reviews every answer used right after the answer is accepted. Its correction
is used in place of the answer when it passes the check. Otherwise the answer is
used.

Every review issue of translation has `translation` as its `step` and is listed
in `document.json`'s `issues`, after assembly's. Its `details` name the answer
file in `translation/` as `file` and the answer's `kind`: `translation` or
`plain`.

## Checks

### `translations`

Check that every text sent gets one translation, and no other text does.

The style pieces of each translation must join to it. An empty list of pieces
counts as none.

Nothing checks what a translation says. Each list entry and table cell is a text
of its own, so a list or table keeps its entries and cells.

### `plain_versions`

Assembly's check, described on
[Assembly checks](../assembly-checks/#plain_versions), on the plain versions of
a batch of translations.

## Other review issue

### `verifier`

A problem translation's verifier found in an answer whose correction is not
used, because it gave none or its correction failed the check. The issue is on
the first unit that holds the text the problem's `ref` names, and on no page
when it names no text sent.
