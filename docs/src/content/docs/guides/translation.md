---
title: Translate the document
description:
  Add a translation of every text to document.json, choose the language and the
  model, and see what is sent and how each answer is checked.
---

Translation is the step after assembly. It runs only when you set `translate_to`
to a language. It translates every text in `document.json` into that language
and writes the translations beside the text, and while `plain_text` is on, it
also gives each translation a plain version. The text as printed, its plain
version and the units stay as assembly made them. If you turn on translation's
verifier, a second request reviews each answer and can correct it.

## Turn it on

Name the language as a BCP-47 tag, such as `fr`, `es-419` or `zh-Hant`, with
`--translate-to` (`-t`):

```sh
pydelity document.pdf --translate-to fr
```

Or set `translate_to: fr` in a config file, or `translate_to="fr"` in Python:

```python
import pydelity

document = await pydelity.atranslate("document.pdf", translate_to="fr")
```

`translate()` and `atranslate()` run every step that translation needs first,
like `assemble()`, and raise a `ConfigError` when `translate_to` is not set.
`run()` and `arun()` translate only while `translate_to` is set. Translation is
off by default.

## What you get

Every text in `document.json`, in the reading flow and in page furniture, gets
two more values:

- `translation`: the text in the language `translate_to` names
- `translation_plain`: the translation's plain version, while `plain_text` is on

Each list entry, table cell, figure description, form field prompt and value is
a text of its own, so a translated list or table keeps its entries and cells.
For example:

```json
{
  "language": "en",
  "plain": "Digraphs that make the f sound (e.g. 'ph' as in elephant, 'gh' as in laugh) come next.",
  "plain_styles": [],
  "source_languages": ["en"],
  "styles": [],
  "text": "Digraphs that make the /f/ sound (e.g. 'ph' as in elephant, 'gh' as in laugh) come next.",
  "translation": "Les digrammes qui font le son /f/ (par ex. « ph » comme dans éléphant, « gh » comme dans laugh) viennent ensuite.",
  "translation_plain": "Les digrammes qui font le son f (par ex. « ph » comme dans éléphant, « gh » comme dans laugh) viennent ensuite.",
  "translation_plain_styles": [],
  "translation_styles": []
}
```

With the `styles` setting on, `translation_styles` and
`translation_plain_styles` hold the runs of the translation and its plain
version, on the words that match the styled words of the text they come from, as
the model gives them. Each run lies inside its text, with `start` and `end`
counted in Unicode code points from 0. With `styles` off, as in this example,
both lists are empty. See
[Styles and fills](../page-extraction/#styles-and-fills).

`translation` at the top of `document.json` records the language, when the
translations were made, what they were made from and each model answer with its
checks and its verifier's review. `section_path_text` has no translation, so
look up a heading's translation in its unit. See the
[document.json reference](../../reference/document-json/#translation).

A text already in the language you ask for is not sent for translation. Its
translation is a copy of the text, with the text's runs. While `plain_text` is
on, that copy still goes out for its plain version, as every translation does.
pydelity compares the text's language, from page extraction, with `translate_to`
by language and script, so `fr-CA` text counts as `fr`, and Serbian in Cyrillic
doesn't count as `sr-Latn`. A text joined from several page items is copied only
when every part is in that language. A text with an unknown language is always
sent.

Each text is compared on its own language. A figure's description has the
language page extraction gave the description, which can differ from the
language of the text printed inside the figure. So with `translate_to: en`, an
Arabic description of a logo whose letters are English is sent and gets a
translation, and the logo's English text is copied.

## Check the document first

With `translate_to` set and the pause on, a run in which assembly asked the
model for a decision, a chain or the outline stops before translation. Its
summary ends like this:

```text
Paused after assembly wrote a new document. Check document.json and report.html, then run pydelity again to translate the document, or pass --no-pause (pause=False in Python) to run every step at once.
```

Check the document in `report.html` before you pay to translate it. Then run the
same command again. The next run reuses the document and goes on to translation.
A run in which assembly made only new plain versions or verifier reviews, or no
request at all, doesn't pause. In the same way, a run in which translation made
new translations stops before the domain schema, so you can check them first.
See [Check the document first](../domain-schema/#check-the-document-first). To
run every step without stopping, turn the pause off with `--no-pause` (`-np`),
`pause: false` in a config file or `pause=False` in Python.

## Choose the model

Translation uses `anthropic:claude-opus-5-5` at effort `high` unless you choose
another model. The `model` setting (`--model`) chooses the model for every step.
To use a different model for translation only, set `advanced.translation.model`
in a config file:

```yaml
translate_to: fr
advanced:
  translation:
    model: openai:gpt-6.2-astra
    effort: medium
```

The same model translates every batch, writes the plain versions of the
translations and, with the verifier on, reviews each answer. Translation sends
text only, so its model need not read images or PDFs. See
[Choose a model](../models-and-providers/#choose-a-model).

## Tell the model about your PDF

Describe what the translation should keep or how it should read in your own
words in `advanced.translation.instructions`, such as terms to keep
untranslated, a register to use, or what else the plain versions of translations
should leave out. pydelity adds your text to every one of translation's requests
and to its verifier's:

```yaml
translate_to: fr
advanced:
  translation:
    instructions: >-
      Keep the names of forms and agencies in English. Use the formal "vous".
```

These instructions go to translation only. Assembly's instructions steer the
plain versions of the printed text, and translation's instructions steer the
plain versions of the translations.

## How the texts are sent

pydelity sends the texts in reading order, in batches of up to 200 texts and
12,000 characters, so each text comes with its neighbors as context. A longer
text goes in a request by itself. Each text and language is sent once, however
often it appears. Each line of a request holds a text's ID, its language and the
text, and with `styles` on, the text's styled stretches. The request carries no
image, no PDF and no other step's instructions. With `styles` on, the model
gives each translation's styles as pieces that join to give the translation, and
a translation whose pieces don't join fails the check. A text is translated
again when its styles change, even when its characters don't.

The answer gives each text its translation by ID. While `plain_text` is on, the
translations then go out in batches for their plain versions, with the same
request assembly uses for the printed text and translation's model, settings and
instructions. With `styles` on, each translation goes with its styled stretches.

## How an answer is checked

Code checks that every text sent gets one translation, that no other text does,
and that no translation is blank when its text has words. Nothing in code checks
what a translation says. A batch that fails the check goes back to the model
with the failures listed, up to `advanced.translation.check_retries` times (2 by
default). Then the last answer is used, and its failures go on the review list.
A failure about an ID the batch didn't send is listed with no page. A text the
model misses has no translation (`null`). The plain versions of translations get
assembly's `plain_versions` check. See the
[translation checks](../../reference/translation-checks/) reference.

Translation's verifier is off by default. Turn it on with `verify` (`--verify`)
for every step, or with `advanced.translation.verify` for translation only. It
reviews each batch of translations and of their plain versions, and its
correction is used when it passes the check. Otherwise the answer is used, and
each problem it found goes on the review list. See
[Review answers with a verifier](../verifiers/).

## Change the language or turn it off

Translation keeps one language at a time. Setting `translate_to` to another
language translates every text again into that language, and the new
translations replace the old ones in `document.json`. The answers for the old
language stay in `translation/`, so going back to it reuses them.

Turning translation off, by leaving `translate_to` unset, keeps the translations
`document.json` already holds. Assembly carries them over to each text that has
not changed, also when it assembles the document again, unless `overwrite` is
on. This needs the answer files in `translation/`, so don't delete that folder.
While translations are carried over, `translation.fingerprint` is `null`. A
later run with the same `translate_to` reuses the saved answers.

Turning `plain_text` off keeps the plain versions of translations that
`document.json` already holds, as it keeps those of the printed text.

## Answers are saved as they come

Each answer is saved in `translation/` as soon as it is accepted, as
`translation/translation-<16 hex digits>.json` for a batch of translations or
`translation/plain-<16 hex digits>.json` for a batch of plain versions. The next
run reuses each saved translation for the same text, language and `translate_to`
while translation's model, settings and instructions are unchanged, so a
document assembled again sends only its new or changed texts. `document.json` is
written again, in one step, once every answer is in. With `overwrite` on,
translation deletes the answer files it wrote in `translation/` and asks for
every answer again.

pydelity sends up to 8 of translation's requests at the same time. Set
`advanced.translation.concurrent_requests` (1 to 32) to change that. A request
fails, and the run stops, only when no usable answer comes back: the model
refuses, its answer runs out of output tokens, or the provider keeps returning
errors. The run then raises a `TranslationError` or a `ProviderError`, and the
command exits with code 1. The answers already saved stay, and the next run
without `overwrite` asks only for the rest.
