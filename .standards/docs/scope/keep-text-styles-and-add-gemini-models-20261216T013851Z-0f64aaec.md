<!-- STANDARDS
Artifact: SCOPE
Cycle: keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec
-->

# Keep text styles and fills, and add Gemini models

## Goal

Two changes ship together in one minor release.

Issue 15: page extraction keeps no formatting, so meaning that a PDF prints as
bold, italic, underline, strikethrough, text color, or the fill color of a table
cell or box is lost before `domain.json`. IMNCI's classification charts color
each row by urgency (pink, yellow, green) and print urgent pre-referral
treatments in bold, and `domain.json` keeps neither. After this work a run that
turns styles and fills on gets them back in page files, `document.json` and
`domain.json`, on scanned and born-digital pages alike, so a schema can use what
they mean. They are off by default.

Gemini: Anthropic and OpenAI are the only providers today. After this work
`model` and `advanced.<step>.model` can name a Google Gemini model for any step,
and every step runs on the stable Gemini 4 models.

## Constraints

- The **Rules and decisions** in `artifacts/decisions_and_backlog.md` apply.
  Among them: code, prompts and defaults assume no document type, language or
  writing direction; code's measurements of the PDF are hints, and the model has
  the final say after a check retry; each check sits in Pydantic classes,
  `<step>/validators.py` or the step's verifier; one structured-output mode per
  model for every request; no per-model limits kept or checked; the PDF is sent
  by upload, with an in-request fallback; every function that measures,
  estimates or runs has an `a`-prefixed async twin; PyMuPDF calls run on
  `PdfWorker`; target maturity is Level 3.
- That file's **Postponed work** is out of scope, except the issue 27 item: a
  provider that takes answer schemas natively needs a check that it accepts
  projection's free-form `WindowAnswer.value`. That item applies to Gemini.
- Page files, `document.json` and `domain.json` hold styles as runs with offsets
  into the text they style. The page model writes a styled text's styles as
  pieces of that text, in order, that join to it exactly, and code works out the
  offsets (the user's choice, 2026-12-16). No style is ever written as Markdown
  or another mark inside a text, since PDFs print literal asterisks. Text stays
  exactly as printed.
- The page model decides a page's styles and fills from what it sees (the user's
  choice, 2026-12-15). On born-digital pages, code's measurements of span
  styles, text colors and drawn fills are hints, so a difference never sends an
  answer back.
- Styles reach `domain.json` in two ways (the user's choice, 2026-12-15). The
  domain schema's evidence pack and projection's windows show them, so a schema
  can hold a field for what a style means, and each copied string carries its
  own runs and fill.
- Styles and fills are off by default, and a run turns them on (the user's
  choice, 2026-12-16). Work items 1 to 3, `AC-028` and `AC-029` describe runs
  with them on.
- The Gemini models this cycle must show working are `gemini-4-neon`,
  `gemini-4-carbon` and `gemini-4-hydrogen` (the user's choice, 2026-12-15).
  `gemini-4-neon` is Gemini 4 Neon's model ID.
- The user approves every new name before the build step that creates it:
  settings, CLI options, fields, hints, review issues, files and folders,
  including the provider prefix in model strings and the API key variable. Every
  CLI option has a short form.
- Real runs spend the user's API keys. Each one needs the user's go-ahead first
  and records its spend. Automated tests mock every model call and make no
  network calls to providers.
- No backwards compatibility is kept. Changed answers, page files,
  `document.json`, `domain.json` and other outputs replace their old forms with
  no aliases, migrations, fallbacks or kept defaults, and output folders from
  0.8.0 may stop loading. `PROBE_VERSION`, every `PROMPT_VERSION` and every
  `schema_version` keep their first values. Every page is extracted again, and
  every later step runs again.
- A new runtime dependency's minimum version is its latest stable release on the
  day it is added.
- Reviews raise only major issues (the user's choice, 2026-12-15). On input the
  release targets, a finding must make the delivered output wrong, lose money,
  fail a run, or break a function that acceptance relies on. Smaller problems
  are recorded as limitations.
- The release is one minor `feat:` that is not marked breaking.
- Python 3.13 and 3.14. Scripts, `just` recipes, hooks and CI work without
  `.standards/`. Shipped code, config, docstrings and docs never mention the
  development process.

## Non-goals

- Showing styles and fills in the HTML report (the user's choice, 2026-12-15).
- Fonts, font sizes, highlighting behind words, and fills behind anything other
  than a table cell or a box.
- Separate switches for styles and for fills, or a switch for any one step,
  `advanced.extraction` included.
- Styles in text the model writes on its own, such as figure descriptions and
  reasons. Plain versions and translations are the exception (`AC-010`,
  `AC-011`).
- Gemini through Vertex AI.
- Showing `gemini-4-argon` (deprecated) or the Gemini 3.x models working. Their
  IDs are still accepted, since pydelity keeps no per-model limits.
- Explicit context caching on Gemini, which Gemini 4 does not offer.
- The items under **Postponed work**, except the issue 27 check named above.

## Work

### 1. Page answers and page files keep styles and fills

**Intent:** Page extraction is where styles enter pydelity. The model reads them
from the page image, so scanned pages get them too, and on born-digital pages
code's measurements flag what the model may have missed.

**Done when:**

- `AC-033`: For every printed text on a page (item text, list entries, table
  cells, a field's prompt, value and options, and text printed inside a figure),
  the page's answer gives the bold, italic, underline, strikethrough and
  text-color styles printed on it as pieces of that text, in order, whose texts
  join to the text exactly. The page file holds those styles as runs with
  offsets into that text.
- `AC-002`: A page's answer and its page file give each table cell and each box
  the fill color printed behind it, when it has one.
- `AC-003`: A page with no text layer gets styles and fills from the model's
  reading of the page image, as a born-digital page does.
- `AC-004`: A table cell with a pink fill and a bold line comes back with its
  fill color and a bold run over that line.
- `AC-005`: Every text keeps each character as printed, a literal asterisk
  included, and no style is written as a mark inside a text.
- `AC-006`: On born-digital pages, code compares the answer's styles and fills
  with the text layer's span styles and colors and the page's drawn fills. Each
  difference is a hint. It never sends the answer back, it is kept in the page
  file's hints, and it goes on the review list under the hint rule.
- `AC-007`: Page extraction's text hints and page-break verification's marker
  and repeat checks give the same results for a styled text as for the same text
  with no styles.

**Depends on:** None.

### 2. `document.json` keeps styles through assembly and translation

**Intent:** Assembly joins pieces across pages and writes plain versions, and
translation rewrites text. Styles must stay on the same words through each.

**Done when:**

- `AC-008`: Every text in `document.json` that holds printed text carries its
  sources' runs, each on the same characters as in the page file. This holds for
  texts joined across pages, where a seam drops whitespace, adds a separator or
  removes a hyphen, and for cells joined by `continuing_cells`.
- `AC-009`: Each table cell and each box in `document.json` keeps the fill its
  page file gives it.
- `AC-010`: Each plain version carries style runs on the words that match its
  text's styled words, as the model gives them, and every run lies inside the
  plain version's text.
- `AC-011`: Each translation, and each translation's plain version, carries
  style runs on the words that match its source's styled words, as the model
  gives them, and every run lies inside its text. A text already in the target
  language is copied with its runs.
- `AC-012`: A plain version or translation is made again when its text's styles
  change, even when the text's characters do not.

**Depends on:** 1.

### 3. The domain schema and projection see styles, and `domain.json` keeps them

**Intent:** A proposal and projection must see styles to give a field to what a
style means, such as an urgency level shown by a row's fill. Copied strings keep
their styles for whoever reads `domain.json`.

**Done when:**

- `AC-013`: The domain schema's evidence pack shows each unit's style runs and
  the fills of its cells and boxes, and the step's instructions let a proposal
  give a field to what a style or fill means, in wording that assumes no
  document type.
- `AC-014`: Projection's windows show the style runs and fills of the texts they
  send, so the projector can fill a field that holds what a style or fill means.
- `AC-015`: A `domain.json` string that copies all or part of a text carries the
  runs that fall inside the copied stretch, with offsets into the string, and
  the fill of the innermost table cell or box that holds the copied text.
- `AC-016`: When a string copies a whole text, its plain version and translation
  in `domain.json` carry their own runs.
- `AC-017`: The domain schema's enum check and projection's verbatim checks give
  the same results for a styled text as for the same text with no styles.

**Depends on:** 2.

### 4. Gemini models run every step

**Intent:** Users can pick a Gemini model for any step, with the same behavior
the other providers give: uploads, costs, spend limits, fallbacks and errors.

**Done when:**

- `AC-018`: `model` and every `advanced.<step>.model` accept a Gemini model
  named with the provider prefix the user approves, and every request of every
  step works on `gemini-4-neon`, `gemini-4-carbon` and `gemini-4-hydrogen`: the
  survey, page extraction, page breaks, assembly, translation, the domain
  schema, projection, and each step's verifier.
- `AC-019`: Each effort setting (`low`, `medium`, `high`) sends each of the
  three models a thinking setting that Google documents for that model, and
  never one Google rejects for it, such as a minimal thinking level on
  `gemini-4-neon`.
- `AC-020`: pydelity reads the Gemini key from the environment variable the user
  approves, and a missing key fails as it does for the other providers.
  `.template.env` and the env-template check agree on that variable.
- `AC-021`: Gemini's PDF transport works as the other providers' does. The PDF
  is uploaded with Gemini's file API, the upload is recorded in `uploads.json`
  and reused while it is usable under Gemini's fixed 48-hour lifetime, and the
  PDF goes inside the request when the upload fails.
- `AC-022`: Gemini requests are priced from `genai-prices` or `advanced.models`,
  written to `cost.jsonl`, held to `max_cost`, and counted in the estimate shown
  before a run, as for the other providers.
- `AC-023`: A Gemini request that passes the model's context window leads to the
  same page-range and text-in-place-of-PDF fallbacks as on the other providers.
- `AC-024`: Every request to a given Gemini model uses one structured-output
  mode.
- `AC-025`: Adding Gemini leaves the page images sent to Anthropic and OpenAI
  unchanged, or any change in a page image's size also changes its page file's
  fingerprint.
- `AC-026`: CI's installed-wheel smoke check runs a Gemini model against the
  stand-in provider, as it does for Anthropic and OpenAI.
- `AC-027`: If Gemini gets any answer schema natively, a real request to
  `gemini-4-neon`, made with the user's go-ahead, shows that Gemini accepts each
  such schema, projection's free-form `WindowAnswer.value` and the domain
  schema's free-form proposal included.

**Depends on:** None.

### 5. Real runs accept the work

**Intent:** The user chose real runs as part of acceptance (2026-12-15). Each
run needs the user's go-ahead and records its spend.

**Done when:**

- `AC-028`: IMNCI's page extraction with `--pages 8,27` runs once each on
  Anthropic, OpenAI and `gemini-4-neon`, and in each run every classification
  row's fill color and the bold pre-referral treatments come back, as the user
  confirms on review.
- `AC-029`: A run of every step on `gemini-4-neon`, on a PDF the user chooses,
  finishes, and the user accepts its output on review.

**Depends on:** 1, 4 and 7 for `AC-028`; 1 to 4 and 7 for `AC-029`.

### 6. Documentation covers styles and Gemini

**Intent:** Users learn what the new style data means, how to turn it on, and
how to use Gemini, and the project's decision log stays current.

**Done when:**

- `AC-030`: The docs describe the style runs and fills in page files,
  `document.json` and `domain.json`, and the generated reference pages match the
  code.
- `AC-031`: The docs explain how to name a Gemini model, which Gemini models are
  known to work, and which key to set, and every place that lists the providers
  names Gemini beside Anthropic and OpenAI.
- `AC-038`: The docs say that styles and fills are off by default, how to turn
  them on from the command line, the config file and Python, and that changing
  the setting extracts pages again.
- `AC-032`: `artifacts/decisions_and_backlog.md` records this cycle's lasting
  decisions under **Rules and decisions** and any work moved out of the cycle
  under **Postponed work**, and no longer lists this cycle's items as next-cycle
  work.

**Depends on:** 1 to 5 and 7.

### 7. Styles and fills are off unless a run turns them on

**Intent:** Users choose for each run whether pydelity extracts styles and
fills. A run that leaves them off neither asks a model for them nor holds them,
and an output folder's files always match the setting that made them.

**Done when:**

- `AC-039`: Styles and fills are off by default. One top-level setting chooses
  whether a run extracts them, and a run sets it from the config file, as a
  keyword argument of the Python functions, or with a CLI option that has a
  short form (the user's choice, 2026-12-16).
- `AC-035`: With styles and fills off, no model request carries style runs or
  fills, asks for them, or has instructions about them: page extraction and its
  verifier, plain versions, translations, the domain schema and projection.
- `AC-036`: With styles and fills off, page files, `document.json` and
  `domain.json` hold no style runs or fills, and page extraction gives no hint
  about styles or fills.
- `AC-037`: A page file made with the other styles-and-fills setting is not
  reused. A run that changes the setting extracts each page it covers again, and
  every later step runs again on the new page files (the user's choice,
  2026-12-16).

**Depends on:** 1 to 3.

## Retired Acceptance Identifiers

- `AC-001`: Retired because it said the page's answer holds runs as offsets. The
  user chose (2026-12-16) that the answer gives pieces and that the page file
  holds the offsets. Replaced by `AC-033`.
- `AC-034`: Retired because it added a setting under `advanced.extraction`
  beside the top-level one. The user dropped it (2026-12-16), since page
  extraction is the only step the switch acts on. Replaced by `AC-039`.

## Assumptions

- The user picks the Anthropic and OpenAI models for the IMNCI runs, and the PDF
  for the full Gemini run, when each run is due. IMNCI is one of the user's
  real-run PDFs, not a test fixture.
- Gemini 4 Neon's ID, the other Gemini models and Gemini's limits are as
  `.standards/CONTEXT.md` records them from Google's docs on 2026-12-15.
