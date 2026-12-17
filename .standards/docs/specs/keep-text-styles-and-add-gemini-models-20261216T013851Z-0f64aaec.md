<!-- STANDARDS
Artifact: ARCHITECTURE
Cycle: keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec
-->

# Technical Design: keep text styles and fills, and add Gemini models

## Context

- Scope:
  `.standards/docs/scope/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec.md`.
  Project context: `.standards/CONTEXT.md`. The **Rules and decisions** in
  `artifacts/decisions_and_backlog.md` apply. No project references exist under
  `.standards/project-references/`.
- Design mode: cross-cutting. One style contract (runs with offsets, fills,
  colors) has to hold the same way through page extraction, assembly,
  translation, the domain schema and projection. The Gemini provider is a
  bounded addition that follows the OpenAI provider's pattern.
- Today no step records style. Page text lives in plain `str` fields from
  `extracting/schemas.py` through `assembling/schemas.py:Text` to
  `projecting/schemas.py:DomainString`. Joins in `assembling/chains.py:_join`
  strip whitespace, add separators and remove hyphens, so offsets have to be
  carried through every join, not recomputed by search.
- Providers are wired in `providers/{profiles,factory,uploads}.py`,
  `config/{loading,schemas}.py`, `costs/pricing.py` and
  `extracting/rendering.py`. pydantic-ai-slim is locked at 2.69.0, whose
  `google` extra caps google-genai below 3.
- Facts checked for this design on 2026-12-16: google-genai 3.10.0 is the latest
  release (2026-12-15) and reads `GOOGLE_GEMINI_BASE_URL` for its base URL
  (`_base_url.py`). pydantic-ai-slim 2.81.0 is the latest (2026-12-11), its
  `google` extra takes `google-genai>=2.34.0,<4`, it knows Neon's thinking
  levels (LOW, MEDIUM, HIGH, XHIGH), it sends an explicit
  `google_thinking_config` unchanged, it ignores `CachePoint`, and on Gemini its
  `PromptedOutput` sends JSON mode with no schema. Its `UploadedFile` for the
  Gemini API needs an `https://` file URI. PyMuPDF 2.1 reports bold and italic
  in a span's `flags`, the text color in `color`, underline and strikethrough in
  `char_flags` when read with `TEXT_COLLECT_STYLES`, and drawn fills through
  `page.get_drawings()`.
- This revision adds work item 7, the styles-and-fills setting (`AC-035` to
  `AC-039`), which the user asked for during testing, after every style and
  Gemini step was built (DEV-001 to DEV-013). The rest of the design is as
  built. Checked for this revision on 2026-12-16 with pydantic 2.14.4 and
  pydantic-ai 2.81.0: a subclass that re-declares a field as
  `SkipJsonSchema[None]` with a default and `exclude=True` leaves the field out
  of its JSON schema and its own dumps, the OpenAI transformer still finds the
  schema strict-compatible, and a field typed as the parent class dumps the
  hidden field as null.
- A later revision corrects the style and fill hints (the verification report's
  F-2 and F-3) and settles four questions from the user's real runs in
  `pydelity-output/` (`imnci_styles_anthropic`, `imnci_styles_openai`,
  `imnci_styles_gemini`, `imnci_gemini`), checked on 2026-12-16:
  - White: Anthropic and Gemini gave white cells and boxes `#ffffff`, and OpenAI
    gave null. `imnci_gemini` mixes both: 164 boxes null and 23 `#ffffff`, 2,029
    cells null and 21 `#ffffff`. Light greys (`#f0f0f0`, `#f2f2f2`) also appear
    and are real shading.
  - Underlines: on page 53 the underlines are thin filled rectangles that
    PyMuPDF does not mark in `char_flags` (16 or 24, filled and bold, never 2),
    so `styles_differ` flagged 4 correct items there and one on page 82. Drawn
    lines alone, tried on IMNCI, mobayes, gpf_math and cfsp_2026, find every one
    of them and the underlined header on page 53 that the model missed, but also
    mid-word pieces of table rules on mobayes (17) and a box edge on page 50.
  - Output tokens: in `imnci_gemini`, a French plain-version batch used all
    32,000 of translation's output tokens and stopped the run, and translation
    requests reached 30,967 and 27,078. Gemini's page extraction reached 28,269
    of its 32,000 (page 93), against at most 7,440 on Anthropic and 4,240 on
    OpenAI for pages 8 and 27. Gemini's survey reached 18,834 of its 32,000,
    against at most 10,928 on Anthropic (mobayes), and its saved answer holds
    about 16,000 characters, so most of that is thinking. Page-break
    verification reached at most 10,549, with a median of 783.
- A third revision corrects the hints after the implementation review
  (`.standards/docs/reviews/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec/implementation.md#F-001`
  and `#F-002`). Checked for it on 2026-12-16 with PyMuPDF 2.1 (MuPDF 1.28.6)
  over the 11 PDFs in `data/` (1,388 pages) and the test fixture PDFs:
  - Near-black: `gpf_reading` prints text in `#000000` and `#212721`, which
    differ by 39 in green, so the 32 margin reads one of them as colored. Every
    text color and fill in those PDFs whose red, green and blue values are all
    48 or less prints as black: `#000000`, `#000001`, `#030404`, `#001522`,
    `#211f24`, `#212721`, `#222222` and `#231f20`. The darkest colored text and
    fills (`#002434`, `#122734`, `#042233`, `#0d3512`) have a value of 51 or
    more, and the darkest greys (`#3f3f3f`, `#404040`) 63 and 64.
  - OCR'd scans: OCR tools write the text layer invisibly over the scan (PDF
    text render mode 3). Read with `TEXT_COLLECT_STYLES`, PyMuPDF marks every
    drawn character `FZ_STEXT_FILLED` or `FZ_STEXT_STROKED` in its span's
    `char_flags`, and an invisible character neither. IMNCI pages 20 and 27,
    rendered and OCR'd with tesseract through PyMuPDF, give 1,479 and 501
    characters with neither mark and none with one. Every character of the 11
    PDFs and of the fixture PDFs has one of the marks.

User decisions made for this design on 2026-12-16:

- The page model writes a styled text's styles as pieces that join to the text
  exactly, and code works out the offsets. The page file, `document.json` and
  `domain.json` hold runs as offsets. The scope states this in its constraints
  and in `AC-033`.
- Colors are written as lowercase sRGB hex, `#rrggbb`.
- Every Gemini request uses prompted output.
- The Gemini names are approved: the model prefix `google` (as in
  `google:gemini-4-neon`) and the key variable `GOOGLE_API_KEY`. The style names
  below were approved at the build steps that created them (the development
  plan's Plan Notes list them). The setting's names are proposals. The user
  approves or renames them when Developer reaches the build step that creates
  them.
- With styles and fills off, page files, `document.json` and `domain.json` keep
  every style and fill field, with empty run lists and null fills, so a file has
  one shape in both modes.

## Decision

### The style contract

- **Run** (stored form, in page files, `document.json` and `domain.json`): an
  object with `start`, `end`, `bold`, `italic`, `underline`, `strikethrough` and
  `color`. `start` and `end` count Unicode code points (Python string indexes)
  in the text the run belongs to, with `end` exclusive, so `text[start:end]` is
  the styled stretch. `color` is `#rrggbb` or null.
- A text's runs are sorted by `start`, never overlap and never empty, and each
  run has at least one style set: a flag that is true, or a color. Text with no
  style has no run. Two touching runs with the same style are one run. Each run
  states its stretch's whole style. Code keeps runs in this form after every
  change (normalizing).
- **Color**: a run's `color` is the text's printed color when it differs from
  the page's ordinary text color (usually black), and null otherwise. A fill is
  the color printed behind a table cell or a box when it differs from the page's
  background, and null otherwise. White is never a fill, even for a white cell
  or box inside a colored one, so a fill of null means the text sits on white or
  on the page's background. Code lowercases hex digits and rejects any other
  form, and stores a fill of exactly `#ffffff` as null. A run's color keeps
  white, since white text is printed on a colored fill.
- **Piece** (the form a model writes): an object with `text`, `bold`, `italic`,
  `underline`, `strikethrough` and `color`. A text's `styles` in a model answer
  is null when nothing in the text is styled. Otherwise it lists the text's
  pieces in order, split wherever the style changes, and the pieces' texts
  joined must equal the text exactly. Code turns pieces into runs by adding up
  lengths, drops unstyled pieces and merges.
- **Stretch** (the form a model reads): requests that show styles to a model
  list each styled stretch of a text in order, with its characters and only the
  styles it has, such as `{"text": "URGENTLY to hospital", "bold": true}`. Fills
  are shown as `"fill": "#f4b6c2"`. Reading needs no positions, and this form
  keeps prompts short.
- Text is never changed to show style. No mark is added to any text, and every
  comparison that exists today keeps reading only the text.

### Where styles and fills sit

Approved names: `styles` (runs on the text field beside it), `prompt_styles`,
`value_styles`, `option_styles`, `plain_styles`, `translation_styles`,
`translation_plain_styles`, `fill`, the run fields above, and the hints
`styles_differ` and `fills_differ`. The answer classes that stopped being shared
with the page file are `AnswerTable`, `AnswerTableCell` and `AnswerField`.

| Holder                                          | Page answer (pieces)                                                                                          | Page file (runs)                     | `document.json` (runs)                                                          | `domain.json`                                                                                   |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------- | ------------------------------------ | ------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| Item text (text, code, formula items, captions) | `AnswerItem.styles`                                                                                           | `Item.styles`                        | `Text.styles`                                                                   | —                                                                                               |
| List entry                                      | `AnswerEntry.styles`                                                                                          | `Entry.styles`                       | `Text.styles`                                                                   | —                                                                                               |
| Table cell                                      | `AnswerTableCell.styles`, `AnswerTableCell.fill`                                                              | `TableCell.styles`, `TableCell.fill` | `UnitCell.text.styles`, `UnitCell.fill`                                         | —                                                                                               |
| Field prompt, value, options                    | `prompt_styles`, `value_styles`, `option_styles` (one entry per option, null or pieces) on `AnswerField`      | the same names, as runs              | each `Text.styles`                                                              | —                                                                                               |
| Text printed in a figure                        | `AnswerFigure.styles`                                                                                         | `Figure.styles`                      | `UnitFigure.text.styles`                                                        | —                                                                                               |
| Box                                             | `AnswerContainer.fill`                                                                                        | `Container.fill`                     | `DocumentContainer.fill`                                                        | —                                                                                               |
| Plain version, translation, translation's plain | `plain_styles` and `translation_styles` in their answers                                                      | —                                    | `Text.plain_styles`, `Text.translation_styles`, `Text.translation_plain_styles` | —                                                                                               |
| A copied string                                 | —                                                                                                             | —                                    | —                                                                               | `DomainString.styles`, `fill`, `plain_styles`, `translation_styles`, `translation_plain_styles` |

- `Table` and `TableCell`, and `FieldContent`, stop being shared by the answer
  and the page file: the answer gets its own classes with pieces, and the page
  file's classes hold runs.
- A stored `styles` list is empty, never null, when its text is null or
  unstyled. A stored `fill` is null when there is none.
- List markers, a figure's description, reasons and other model-written text
  carry no styles. `latex` carries none.
- `section_path_text`, `MarkerRecord.text` and `LeftOut` stay plain strings.
  They are copies or records of text whose styled original is the unit's `Text`.
  AC-008 is held to every `Text` object.

### Page extraction

- The page prompt states the rules: give `styles` only for a text with a styled
  stretch, split it into pieces at each change, make the pieces join to the text
  exactly, give colors as `#rrggbb`, give a table cell's or box's fill from what
  is printed behind it, with null for white and for the page's background, even
  inside a colored box, never write a style as a mark in the text, and treat
  asterisks, underscores and similar characters as printed text. The wording
  assumes no document type. The verifier gets the same rules and reports style
  problems under the existing `text` category and fill problems under `table` or
  `container`, so no category is added.
- Checks, inside existing check names, as strict failures that go back until
  `check_retries` runs out: `content` fails when a text's pieces do not join to
  it, when `styles` is given for a null text, when `option_styles` does not have
  one entry per option, or when a color is not `#rrggbb`; `containers` fails on
  a box fill that is not `#rrggbb`. A kept answer that still fails keeps no runs
  for that text, and no fill or color where the value was invalid, and the
  failure is listed as today.
- `extraction._item` and `_page_items` turn pieces into runs and copy fills,
  storing a fill of `#ffffff` as null. The answer classes' `fill` descriptions,
  which models read as the answer format, say that white and the page's
  background are null, as the prompt does.
- Hints, on born-digital pages whose text comparison status is `compared` (the
  status the text hints use), read on `PdfWorker`:
  - Born-digital: a page counts as born-digital for these two hints when most of
    its text layer's characters, whitespace left out, are drawn, meaning PyMuPDF
    marks their span `FZ_STEXT_FILLED` or `FZ_STEXT_STROKED` in `char_flags`.
    OCR tools write their text invisibly over the scan, so an OCR'd page's
    characters carry neither mark and the page gets neither hint. The count
    comes from the styled read below. On a page that is not born-digital,
    `read_page_text` keeps no styled lines and reads no drawings, and `PageText`
    records that the page was not measured, so both hints tell a page that was
    not measured from a page with no drawn fills and return nothing for it. The
    text hints and every other hint do not change.
  - Measurement reads spans with `TEXT_FLAGS | TEXT_COLLECT_STYLES` in a read of
    its own. `TEXT_FLAGS` itself does not change, so every existing reading of
    stored text, and `PROBE_VERSION`, stay as they are. A span is bold when
    PyMuPDF flags it bold, italic when flagged italic, and colored when its
    color is not alike the page's main text color, the color of most of the
    page's characters.
  - Underline and strikethrough: a character is underlined, or struck through,
    when a thin drawn line runs along it in the underline band, or the
    strikethrough band, and the line's ends lie within `_LINE_END_REACH` of the
    ends of the text it runs along, as built. One more condition must hold:
    PyMuPDF marks the character's span so in `char_flags`, or nothing else is
    drawn at the line's ends, meaning no other drawn segment end or shape corner
    lies within a fixed reach of either end. The second route finds underlines
    PyMuPDF leaves unmarked, such as thin filled rectangles. The first keeps
    marked underlines that meet other drawings. Developer sets the reach as a
    named constant (1.5 points worked on the PDFs tried).
  - Fills come from `get_drawings()`: every filled shape except those that cover
    nearly the whole page, whose colors are the page's backgrounds. A shape that
    is white or a background color measures as no fill, but it still hides what
    is drawn behind it, so a white box drawn on a grey box measures as no fill.
    A stored line's fill is that of the smallest shape that holds the line's
    center, and a box's fill that of the smallest shape that covers at least
    half of it. A cell is not measured when the shape under its line holds the
    whole table's box and has a fill, since that fill belongs to the table or
    its box.
  - Matching a stored line: both hints use one matcher. A stored line of at
    least `_MIN_TRIGRAMS` runs, read forward or reversed, is compared with one
    answer text at most (an item's text, a list entry, a table cell, a field's
    prompt, value or option, or a figure's text). That text holds the largest
    share of the line's runs, at least `_FOUND_SHARE`, and among the texts with
    that share its item's box lies nearest the line's center. When two or more
    texts tie on both, the line is compared with none of them, since its text
    cannot tell which it belongs to. The cells of one table share the table's
    box, so a line printed in several cells, such as `DEHYDRATION` in three rows
    of page 27, counts for none of them. Such a cell is compared on its other
    lines, or not at all.
  - `styles_differ`: each stored line's styled characters are aligned with its
    matched text, as built. A difference is a stretch the text layer styles and
    the matched text leaves plain, or the reverse, for each of bold, italic,
    underline, strikethrough and color, or two colors that are not alike. A text
    with no matched line is not compared. One difference per item, naming its
    stretches.
  - `fills_differ`: a cell's fill is compared with the fill under most of the
    stored lines matched to it, the first of them on a tie, as built, and a
    box's fill with its measured fill. A difference is one side with a fill and
    the other without, or two fills that are not alike.
  - Two colors are alike when no sRGB channel differs by more than a fixed
    margin, or when both are near-black. The margin stays 32, wide enough that a
    model's reading of a printed color matches the drawn value, and narrow
    enough that pink, yellow and green stay apart (pale yellow `#fff2cc` and
    pale green `#d9ead3` differ by 38). A color is near-black when none of its
    red, green and blue values is above 48, so `#000000`, `#212721`, `#231f20`
    and the other blacks of the user's PDFs are alike, while dark navy and green
    (`#002434`, `#0d3512`) and greys from `#3f3f3f` up stay colors. Developer
    sets 48 as a named constant beside the margin. `colors_alike` holds both
    rules, so they apply wherever colors are compared: a span's color with the
    page's main text color, an answer's text color with the measured one, and an
    answer's fill with the drawn one.
  - Both hints are added to `ExtractionHintName` after `images_dropped` and to
    `compare_with_hints`, so the verifier sees them as it sees the other hint
    differences. They are kept in `PageFile.hints` and listed under the hint
    rule. They never go into a retry message.
- Output tokens (the user's choice, 2026-12-16): page extraction and the survey
  get the output tokens and wait that assembly has. `advanced.extraction` and
  `advanced.survey` default `max_output_tokens` to 128,000 and
  `request_timeout_seconds` to 3,600, from 600 and 900. Their requests, the
  verifiers' included, stream as assembly's do: extraction's through its `_run`,
  the survey's in `surveying/llm.py`. Thinking counts as output on every
  provider. On IMNCI, Gemini at effort `high` reached 28,269 tokens on one page
  and 18,834 on the survey, most of it thinking, and the survey's thinking grows
  with the PDF it reads. A stream keeps a long answer from waiting on one silent
  response, and Gemini's timeout covers the whole request, so it needs the
  longer wait. Page-break verification keeps 32,000 and 600 seconds, since each
  of its requests judges one break.

### Assembly

- A copied piece keeps its page file's runs unchanged.
- Joins work on a styled string, a text with its runs. Whitespace that a join
  strips takes its runs with it, a removed hyphen shortens or drops its run, and
  later runs shift. A separator that code adds (`" "` or `"\n"`) takes the style
  of the characters on both sides when the two have the same style, and no style
  otherwise. This covers chain slots, cell joins and `continuing_cells`.
- `UnitCell.fill` is the fill of its first source cell. `DocumentContainer.fill`
  is the fill of its first piece's box.
- Plain versions: each request line adds the text's stretches. The answer gives
  `plain` and `plain_styles` (pieces or null). The `plain_versions` check fails,
  strictly, when the pieces do not join to `plain`. The model decides which
  words in the plain version carry the styles, and no check compares them with
  the source. `_plain_key` hashes the text's runs too.

### Translation

- Request lines add each text's stretches. The answer gives `translation` and
  `translation_styles`, checked under `translations` as above. The translation's
  plain version is made like any plain version and stored as `translation_plain`
  with `translation_plain_styles`, checked under `plain_versions`.
- A text already in the target language is copied with its runs.
- `translation._key` hashes the runs of the text it sends.
- Output tokens: `advanced.translation.max_output_tokens` defaults to 128,000,
  as assembly's, the domain schema's and projection's do, and
  `advanced.translation.request_timeout_seconds` defaults to 3,600, as
  assembly's does. Translation's requests stream like assembly's, so `run_agent`
  no longer leaves translation out. The reasons are page extraction's: Gemini at
  effort `high` passed 32,000 on one batch. The estimate's typical answer sizes
  do not change.

### Domain schema and projection

- The evidence pack's unit lines show each text's stretches and each cell's
  fill, and its box lines show the box's fill. `unit_line` takes an option for
  this, so the outline's text form keeps today's lines.
- Projection's windows show each text's stretches, each cell's fill, and the
  fill of the box each unit sits in.
- Both steps' instructions say that styles and fills are printed facts, and that
  when one carries meaning the text does not state, such as a category, a level
  or emphasis, a field may hold it, as a boolean, a `#rrggbb` string, or a
  printed value. The wording assumes no document type. Enum values still come
  from printed text, so `check_enums` does not change.
- `DomainString` gains `styles`, `fill`, `plain_styles`, `translation_styles`
  and `translation_plain_styles`. Its runs are offsets into the string at its
  `pointer`.
  - A copy's string is its place's texts joined by `"\n"`. Each text's runs are
    shifted to where that text starts, and the `"\n"` follows the separator
    rule.
  - A quote's characters are aligned with its `from` places' texts under the
    whitespace-free form the verbatim check uses. Each non-space character takes
    the style of the source character it aligns with, and whitespace follows the
    separator rule. A quote that does not align, such as one kept after failing
    the verbatim check, has no runs.
  - `fill` is the fill of the innermost table cell or box that holds every place
    the string cites, null when that holder has none or no box holds them all.
  - When the string copies a whole text, `plain_styles`, `translation_styles`
    and `translation_plain_styles` come from that `Text`. Otherwise they are
    empty.

### The styles-and-fills setting

Everything above describes runs with the setting on. Proposed names, pending the
user's approval: the setting `styles`, the CLI option `--styles` with short form
`-st`, and the same name for the field each inputs record gains.

- **Setting**: a top-level `Config` boolean, default false, beside `plain_text`
  and `verify`. Its docstring says it covers text styles and the fills of table
  cells and boxes, and that changing it extracts pages again. Nothing goes under
  `advanced.extraction`.
- **Python**: every function in `api.py` passes its `**settings` to `Config`, so
  the setting is a keyword argument of each with no change to their signatures.
- **CLI**: a flag that turns the setting on, built like `--verify`. Left out,
  the config file's value or the default applies.
- **Fingerprints**: the setting is recorded in each inputs record whose requests
  change with it: `PageContext` (and so `PageInputs`), `AssemblyInputs`,
  `PlainInputs`, `TranslationInputs`, `TranslationBatchInputs`, `ProposalInputs`
  (and so `MappingInputs`) and `WindowInputs`. A page file made with the other
  value no longer matches and is extracted again. Plain-version and translation
  keys hash their inputs record, so answers made with the other value are never
  reused. Page-break verdicts and `domain.json` hash the page files and
  `document.json` they read, so they follow. The survey does not change.
- **Off-mode answer classes**: every answer class that holds a style or fill
  field, or holds such a class, gets an unstyled subclass. The subclass
  re-declares each style and fill field as `SkipJsonSchema[None]` with default
  null and `exclude=True`, and each field that holds an answer class with that
  class's unstyled subclass. Its schema has no style or fill property, and an
  answer parsed into it is an instance of the styled class with every style and
  fill null. Conversion, checks and storage therefore keep one path, and stored
  records typed by the styled class write the hidden fields as null. A style
  value a model gives anyway is dropped, not checked. The classes are the page
  answer's (`AnswerContainer`, `AnswerEntry`, `AnswerField`, `AnswerFigure`,
  `AnswerTableCell`, `AnswerTable`, `AnswerItem`, `PageAnswer`,
  `VerifierVerdict`), the plain versions' (`PlainText`, `PlainAnswer`,
  `PlainVerifierVerdict`) and the translations' (`TranslatedText`,
  `TranslationAnswer`, `TranslationVerifierVerdict`). The subclasses' names are
  new names for the user to approve. Each request picks the styled or unstyled
  class by the setting.
- **With the setting off**:
  - Page extraction and its verifier send the unstyled classes, and their
    instructions leave out every rule about styles, colors and fills. The
    verifier's copy of the answer is the unstyled class's own dump, so it holds
    no style key. `read_page_text` makes no style or fill measurement (no
    `TEXT_COLLECT_STYLES` read, no `get_drawings`), and `styles_differ` and
    `fills_differ` do not run, so the page file's `hints` and
    `compare_with_hints` leave them out. The checks on pieces and fills have
    nothing to check. The page file holds empty runs and null fills.
  - Plain-version and translation request lines carry no stretches, their
    instructions leave out the style sentences, and they use the unstyled
    classes. A held plain version or translation that assembly or translation
    keeps is written with no runs.
  - The evidence pack's lines carry no stretches or fills (`unit_line` with
    `styles=False`), and the proposer's, mapper's and verifier's instructions
    leave out every mention of styles and fills.
  - Projection's windows carry no stretches, `fill` or `container_fill`, and the
    projector's and verifier's instructions leave out every mention of styles
    and fills, the **Filling** paragraph's included. `merging` resolves no runs
    or fills, so every `DomainString` has empty runs and a null fill.
- **Stored models in requests**: a request that sends a stored model's dump
  (assembly's chain request with its `continuing_cells`, a chain window's
  `continued` units, page-break verification's `field`) leaves out every style
  and fill field in both modes. Those requests are about text and structure, and
  a model reads styles only as stretches in the requests named above. This keeps
  off-mode requests free of style keys without passing the setting to page-break
  verification or assembly's other requests. Developer finds every such dump.
- **Estimates**: the cost estimate may keep its single figures, such as
  `TYPICAL_PACK_CHARS_PER_PAGE`, which then err a little high with the setting
  off.

### Gemini provider

- `ProviderName` becomes `"anthropic" | "google" | "openai"`, and `parse_model`
  accepts `google`. The `google` profile:
  - effort: `google_thinking_config` with `thinking_level` `LOW`, `MEDIUM` or
    `HIGH` for `low`, `medium` and `high`. Google documents all three for
    `gemini-4-neon`, `-carbon` and `-hydrogen`, and pydelity never sends
    `MINIMAL` or a thinking budget.
  - `output_mode: "prompted"`.
  - image limits: none, since Google states no pixel limit. The long-edge, patch
    and patch-size fields become optional, and `_fits_every_provider` checks
    only the limits a profile states.
  - `image_detail: None`, so images go at Google's default media resolution.
    `image_tokens: 1_120`.
  - PDF pages: `pdf_image_tokens_per_page: 1_120` (Google's high resolution, so
    estimates err high, as Anthropic's do) and `pdf_text_tokens_per_page: 0`,
    since Google extracts embedded text at no charge.
  - uploads: `min_upload_expiry_hours` and `max_upload_expiry_hours` both 48,
    `upload_purpose: None`, `pdf_transports: ("upload", "request")`.
- Config: `ProviderEnv.google_api_key` reads `GOOGLE_API_KEY`, and
  `_API_KEY_VARIABLES` and `read_api_key` cover all three providers by name.
  `.template.env` already declares `GOOGLE_API_KEY`.
- Factory: a google-genai `Client` with the key,
  `HttpOptions(timeout=<request timeout in ms>, retry_options=HttpRetryOptions(attempts=provider_retries + 1))`,
  wrapped as `GoogleModel(model_id, provider=GoogleProvider(client=...))`, and
  closed when the step ends, as the other clients are. google-genai reads
  `GOOGLE_GEMINI_BASE_URL`, which the tests and the smoke check point at the
  stand-in server.
- Uploads: `client.aio.files.upload` with media type `application/pdf`, then
  wait until the file's state is `ACTIVE`, within the step's request timeout. A
  `FAILED` state or a timeout counts as a failed upload and falls back to the
  PDF inside the request. The record keeps the file's `uri` as `file_id` and its
  `expiration_time`, and `PdfAttachment.uploaded` sends
  `UploadedFile(provider_name="google", file_id=<uri>, media_type="application/pdf")`.
  google-genai's `APIError` gets a branch in `_provider_error`. Google's answers
  for an invalid key (400 with reason `API_KEY_INVALID`, 401 or 403) and for a
  PDF that is too large stop the run as 401 and 413 do today. A request that
  names an upload Google no longer has counts as a missing file. Developer
  confirms Google's status for it, 403 or 404, from Google's docs or SDK.
- Unchanged by design: pricing through `genai-prices` with provider ID `google`;
  `LedgerModel`'s guard, ledger and context-window handling, which pydantic-ai
  2.81.0 maps from Gemini's `INVALID_ARGUMENT`; and Anthropic-only cache
  settings, which are skipped for every other provider.
- Dependencies: `pydantic-ai-slim[anthropic,google,openai]` with its minimum
  raised to its latest release on the day of the change (2.81.0 on 2026-12-16),
  and `google-genai` declared directly, since pydelity imports it, with its
  minimum at its latest stable release on that day (3.10.0 on 2026-12-16). The
  project's rule on new dependencies requires that minimum, and pydantic-ai
  2.69.0 cannot take google-genai 3.

## Acceptance Coverage

- `AC-033`: The style contract; the answer's pieces on item, entry, cell, field,
  option and figure texts; `_item` and `_page_items` turning pieces into runs in
  the page file; the `content` check that pieces join to their text.
- `AC-002`, `AC-004`: Cell and box `fill` in the answer and page file, the
  prompt's fill rule with white as no fill, `#ffffff` stored as null, and pieces
  giving a bold run over a cell's line.
- `AC-003`: Styles and fills come only from the model's reading of the page
  image. No style field depends on the text layer, which only feeds hints.
- `AC-005`: Text fields are copied unchanged, and the pieces must join to the
  text exactly. No mark is added anywhere.
- `AC-006`: The `styles_differ` and `fills_differ` hints, their measurement
  (underlines by either route, white shapes measured as no fill), the matcher
  that gives each stored line one text at most, near-black colors counted as
  alike, the drawn-character test that keeps OCR'd scans out, and the existing
  hint path.
- `AC-007`: Styles are separate fields. Text hints and page-break checks keep
  reading `.text` only.
- `AC-008`: Styled-string joins with the separator rule, `UnitCell` and
  `continuing_cells` joins, and copied runs.
- `AC-009`: `UnitCell.fill` and `DocumentContainer.fill`.
- `AC-010`: Plain-version requests and answers with stretches and pieces, and
  the `plain_versions` join check.
- `AC-011`: Translation requests and answers with stretches and pieces, and
  copying an in-language text with its runs.
- `AC-012`: The plain and translation reuse keys hash the text's runs.
- `AC-013`: The evidence pack's stretches and fills, and the domain schema
  instructions.
- `AC-014`: Projection windows' stretches and fills, and the projection
  instructions.
- `AC-015`, `AC-016`: `DomainString`'s run and fill rules for copies, quotes and
  whole texts.
- `AC-017`: `check_enums` and the verbatim checks read text only.
- `AC-018`: The `google` provider in profiles, `parse_model`, the factory and
  uploads. Every step's request path is provider-neutral once those exist. The
  survey's, page extraction's and translation's 128,000 output tokens, streamed
  requests and 3,600-second waits let Gemini's long-thinking answers finish.
- `AC-019`: The effort-to-`thinking_level` mapping.
- `AC-020`: `GOOGLE_API_KEY` in `ProviderEnv`, `_API_KEY_VARIABLES` and
  `read_api_key`, with the existing missing-key error.
- `AC-021`: The Google upload branch, the 48-hour profile expiry, reuse through
  `uploads.json`, and the in-request fallback.
- `AC-022`: Pricing with provider ID `google`, the ledger, `max_cost`, and the
  profile's image and PDF token figures for estimates.
- `AC-023`: pydantic-ai's mapping of Gemini's context-window error, which feeds
  the existing fallbacks.
- `AC-024`: The `google` profile's `output_mode: "prompted"`.
- `AC-025`: The `google` profile states no image limit, so page images for
  Anthropic and OpenAI keep their size.
- `AC-026`: `google:gemini-4-neon` in `scripts/smoke_installed_wheel.py`, with
  Google endpoints in the stand-in server.
- `AC-027`: No architectural impact beyond the prompted-output decision. No
  Gemini request carries an answer schema natively, so the real schema request
  the condition names is not needed. Tester shows that no Gemini request sends
  `response_json_schema`.
- `AC-028`, `AC-029`: No architectural impact. These real runs belong to
  verification and acceptance, each with the user's go-ahead and its spend
  recorded, and both turn the setting on. They depend on the work for `AC-002`
  to `AC-027`, `AC-033` and `AC-039`. The `AC-029` run (`imnci_gemini`, all 94
  pages) stands as made and is not made again after build step 12 (the user's
  choice, 2026-12-16). Tester decides whether the `AC-028` runs (pages 8 and 27)
  are made again, in new output folders or with `overwrite`, or their fills and
  hints are worked out again from the saved page files, since a saved page file
  keeps its fills and hints while its fingerprint matches. Build step 13 needs
  no new real run: IMNCI's text and fills hold no two near-blacks that were not
  already alike, and no invisible character, so its hints on pages 8 and 27 can
  be worked out again from the saved page files and answers.
- `AC-030`, `AC-031`, `AC-032`, `AC-038`: No architectural impact. Documentation
  belongs to Documenter. The reference pages come from code through
  `scripts/generate_reference_docs.py`, and the docs need the offset unit (code
  points), the color form (`#rrggbb`), the `google` prefix, and the setting's
  approved name, CLI option and re-extraction rule from this design.
- `AC-039`: The top-level `Config` setting, default false, set by the config
  file, as a keyword through `**settings`, or by the CLI flag with its short
  form.
- `AC-035`: The unstyled answer classes, instructions that leave out styles and
  fills, request lines, packs and windows with no stretches or fills, and stored
  models' dumps with no style or fill field.
- `AC-036`: Empty runs and null fills in every output while off, from the
  unstyled answers, held versions written with no runs, `merging` resolving
  none, and the two style hints not running.
- `AC-037`: The setting in `PageContext` and the other inputs records, so a page
  file made with the other value is extracted again and every later step's
  fingerprint or key changes.

## Components

- `src/pydelity/styles.py` (proposed new file): the `StyleRun` and `StylePiece`
  models, pieces to runs, runs to stretches for prompts, a styled string with
  slice, strip, join (with the separator rule) and normalize, quote alignment,
  and color parsing and comparison. Every step uses it, so the contract lives in
  one place.
- `extracting/`: answer and page-file schemas, prompts, conversion, checks, and
  hint measurement (`text_layer.py` or a sibling module, run on `PdfWorker`).
- `assembling/`: `Text`, `UnitCell` and `DocumentContainer` fields, chain
  copying and joins, plain-version requests, answers, checks and keys.
- `translating/`: requests, answers, checks and keys.
- `proposing/` and `projecting/`: pack and window lines, instructions,
  `DomainString` fields, run and fill resolution in `merging.py`.
- `providers/`, `config/`: the Gemini provider.
- `config/schemas.py`, `cli.py`: the styles-and-fills setting and its flag. Each
  step above reads it from its inputs record or `Config`.
- `review.py`: the two hint names.

## Interfaces and Contracts

- Run:
  `{start: int, end: int, bold: bool, italic: bool, underline: bool, strikethrough: bool, color: str | null}`,
  with `0 <= start < end <= len(text)` in code points and the ordering,
  non-overlap and merge rules above.
- Piece:
  `{text: str, bold: bool, italic: bool, underline: bool, strikethrough: bool, color: str | null}`.
  A model's `styles` is `null` or a list of pieces that join to the text. Every
  field is required with no default, which OpenAI's strict output needs for
  `PageAnswer`.
- Stretch (prompts only): `{text, <each style the stretch has>}`.
- Color and fill: `^#[0-9a-f]{6}$` once stored. A stored fill is never
  `#ffffff`.
- Survey, page extraction and translation defaults: `max_output_tokens` 128,000
  and `request_timeout_seconds` 3,600 in all three. No setting is added or
  renamed.
- Output files: page files, `document.json` and `domain.json` gain the fields in
  the table. `schema_version`, `PROMPT_VERSION` and `PROBE_VERSION` keep their
  values. A page file without the new required fields loads as damaged and is
  extracted again.
- Gemini: model setting `google:<model-id>`; key `GOOGLE_API_KEY`; base URL
  `GOOGLE_GEMINI_BASE_URL` (read by the SDK); `Upload.provider` gains `google`.
- Setting (names proposed): `styles: bool = False` in `Config`, in the config
  file as `styles: true`, in Python as `styles=True`, on the command line as
  `--styles` or `-st`. The inputs records named above gain a required `styles`
  boolean, so files written before it load as damaged or stale and are made
  again. With it off, the output files keep their shape: run lists empty, fills
  null.

## Data and Control Flow

Page image → page model (pieces, fills) → checks → page file (runs, fills,
hints) → chains copy and join styled strings → `document.json` units →
plain-version and translation requests (stretches in, pieces out) →
`document.json` `Text` styles → evidence pack and windows (stretches and fills
in) → projection answers (copy and quote) → `merging` resolves each string's
runs and fill → `domain.json`. A change in runs changes page-file bytes,
`document.json` bytes, the evidence pack and window text, so every later step's
fingerprint changes and the step runs again.

The setting flows from `Config` into each step's inputs record. With it off, the
same path runs with unstyled answer classes and no stretches, so every run list
stays empty and every fill null. A change of the setting changes `PageContext`,
so every page it covers is extracted again, and the later steps' inputs records
change with it.

## Technical Acceptance Criteria

- `AC-005`, `AC-033`: For every page-file text, `text[start:end]` of each run is
  the stretch the model's pieces styled, the runs follow the ordering and merge
  rules, and the text equals the answer's text character for character.
- `AC-006`: Neither hint appears in a retry message or decides a check, and on a
  page whose text comparison is not `compared` both hints are empty.
- `AC-006`: On a page where most characters of the text layer are drawn
  invisibly, as on a scan with an OCR text layer, both hints are empty, even
  when the answer gives styles and fills. On a page whose characters are all
  drawn, both hints run as before.
- `AC-006`: On `gpf_reading`'s pages that mix `#000000` and `#212721` text, no
  stored line has a color run for either, and an answer that gives that text no
  color has no `styles_differ` difference for it. `#fff2cc` and `#d9ead3` are
  still not alike.
- `AC-006`: A stored line held equally well by two or more answer texts, with
  their items' boxes equally near it, counts for none of them in either hint. On
  IMNCI's page 27, the three `DEHYDRATION` lines give no cell a fill, and on
  page 8 the two `Fast breathing (≥60 bpm) and infant is` lines give no cell a
  fill.
- `AC-006`: A white box drawn on a colored box measures as no fill, and an
  answer that gives it no fill has no `fills_differ` difference for it.
- `AC-006`: A thin drawn line under a text, with its ends at the text's ends and
  nothing else drawn at either end, underlines that text even when PyMuPDF's
  `char_flags` has no underline mark, as on IMNCI's page 53.
- `AC-002`: No stored fill in a page file, `document.json` or `domain.json` is
  `#ffffff`.
- `AC-018`: The survey's, page extraction's and translation's requests stream,
  and an answer longer than 32,000 output tokens fits under each step's default.
- `AC-007`, `AC-017`: Each of these checks returns the same result for a page
  file, `document.json` or answer whose runs and fills are removed.
- `AC-008`: For every joined `Text`, each run covers the same characters as the
  source run it came from, allowing for stripped whitespace and a removed
  hyphen, and an added separator is styled only when both its neighbors share
  that style.
- `AC-010`, `AC-011`: Every stored plain, translation and translation-plain run
  lies inside its own string.
- `AC-012`: Two texts with the same characters and different runs get different
  plain and translation keys.
- `AC-015`: For every `DomainString`, each run lies inside the string at
  `pointer`, and a copy's runs match its place's runs once shifted.
- `AC-019`: No Gemini request carries `MINIMAL` or a thinking budget.
- `AC-024`, `AC-027`: No Gemini request carries `response_json_schema`.
- `AC-025`: Page images for Anthropic and OpenAI have the same pixel size as
  before the change, for the same page and rotation.
- `AC-039`: `Config()` gives the setting false, and the config file, a keyword
  of the Python functions and the CLI flag or its short form each turn it on.
- `AC-035`: With the setting off, no request body sent to a model, answer
  schemas included, holds a style or fill key (`styles`, a `*_styles` key,
  `fill`, `container_fill`) or instructions about styles, colors or fills. Every
  request that dumps a stored model meets this in both modes.
- `AC-036`: With the setting off, every run list in page files, `document.json`
  and `domain.json` is empty and every fill null, and no page file's `hints`
  holds `styles_differ` or `fills_differ`.
- `AC-037`: Two runs that differ only in the setting give page files with
  different fingerprints, and the recorded setting differs in each inputs record
  named under **The styles-and-fills setting**.

## Build Plan

Gemini (steps 1–2) and styles (steps 3–8) do not depend on each other. Styles
are the critical path. Before each step, Developer lists the names it creates
for the user's approval. Steps 1 to 8 are built (DEV-001 to DEV-013). Steps 9 to
11 add the setting and depend on them. Step 12 corrects the hints, white fills
and translation's output tokens after steps 1 to 11, and adds no name. Step 13
corrects the hints again after step 12. It adds no setting, option, output
field, hint, review issue or file.

1. Dependencies: `pyproject.toml` (MODIFY), `uv.lock` (MODIFY). Raise
   pydantic-ai-slim to its latest release with the `google` extra and add
   google-genai at its latest stable release. Keep every Anthropic and OpenAI
   test passing on the new pydantic-ai before any Gemini code, and fix any
   changed import or behavior in this step.
2. Gemini provider: `providers/profiles.py`, `providers/factory.py`,
   `providers/uploads.py`, `providers/schemas.py`, `config/loading.py`,
   `config/schemas.py`, `extracting/rendering.py`, `cli.py` help text,
   `scripts/smoke_installed_wheel.py` (all MODIFY). The stand-in server's Google
   endpoints (`/v1beta/models/{model}:generateContent`, its stream form, the
   upload and `files` routes) go in `tests/fixtures/mock_providers.py` (MODIFY),
   which the smoke check imports. That file is a test fixture, so Tester owns it
   unless the user decides otherwise.
3. Style contract: `src/pydelity/styles.py` (CREATE, name pending approval).
4. Page extraction: `extracting/schemas.py`, `extracting/prompts.py`,
   `extracting/extraction.py`, `extracting/validators.py`,
   `extracting/text_layer.py`, `review.py` (MODIFY). Answer, page file, checks
   and hints change together, so the step builds as one.
5. Assembly: `assembling/schemas.py`, `assembling/chains.py`,
   `assembling/prompts.py`, `assembling/assembly.py`, `assembling/validators.py`
   (MODIFY).
6. Translation: `translating/schemas.py`, `translating/prompts.py`,
   `translating/translation.py`, `translating/validators.py` (MODIFY).
7. Domain schema: `proposing/prompts.py` (MODIFY), and `assembling/prompts.py`'s
   `unit_line` option from step 5.
8. Projection: `projecting/prompts.py`, `projecting/schemas.py`,
   `projecting/merging.py` (MODIFY), and `projecting/places.py` (CANDIDATE) if
   places need styled texts for alignment.
9. The setting and page extraction: `config/schemas.py`, `cli.py`,
   `extracting/schemas.py` (`PageContext` and the unstyled answer classes),
   `extracting/extraction.py`, `extracting/prompts.py`,
   `extracting/text_layer.py`, `extracting/validators.py`, `extracting/llm.py`,
   `extracting/agents.py` (all MODIFY). The setting reaches `PageContext` here,
   so a page file records it from the start.
10. Assembly and translation: `assembling/schemas.py`, `assembling/prompts.py`,
    `assembling/assembly.py`, `assembling/agents.py`, `assembling/llm.py`,
    `translating/schemas.py`, `translating/prompts.py`,
    `translating/translation.py`, `translating/agents.py`, `translating/llm.py`
    (all MODIFY), and the stored-model dumps in `assembling/prompts.py` and
    `verifying/prompts.py` (MODIFY).
11. Domain schema and projection: `proposing/schemas.py`,
    `proposing/prompts.py`, `projecting/schemas.py`, `projecting/prompts.py`,
    `projecting/merging.py` (all MODIFY), with `pipeline/runner.py` or the
    steps' modules (CANDIDATE) passing the setting into each inputs record.
12. Hints, white fills, and the survey's, page extraction's and translation's
    output tokens: `extracting/text_layer.py` (underline routes, white and
    background shapes kept as shapes that measure as no fill),
    `extracting/validators.py` (one matcher for both hints, with no tie-break by
    earlier text; `_cell_fills` and `_cell_fill_phrases` use it),
    `extracting/extraction.py` (`#ffffff` stored as null),
    `extracting/prompts.py` and `extracting/schemas.py` (the fill rule and
    `fill` descriptions), `config/schemas.py` (the survey's, page extraction's
    and translation's two defaults each), `extracting/llm.py` (`_run` streams
    the extractor's and verifier's requests), `surveying/llm.py` (the surveyor's
    and verifier's requests stream), `assembling/llm.py` (`run_agent` streams
    translation's requests and its docstrings say so) (all MODIFY). The
    style-hint docstrings and the module docstring of `text_layer.py` change
    with the rules.
13. Near-black colors and OCR'd scans in the hints: `styles.py` (`colors_alike`
    and its near-black bound, the module docstring), `extracting/text_layer.py`
    (the drawn-character count, no styled lines or drawings on a page that is
    not born-digital, `PageText` recording whether the page was measured, the
    module and `read_page_text` docstrings), `extracting/validators.py`
    (`check_styles_differ` and `check_fills_differ` return nothing on a page
    that was not measured, their docstrings) (all MODIFY). No prompt changes.
    PyMuPDF writes invisible text with render mode 3, so a page like an OCR'd
    scan can be made without an OCR engine.

Each step regenerates the reference pages (`just lint`). The HTML report keeps
showing plain text and must keep working with the new shapes.

## Risks and Follow-up

- What stops working: page files, `document.json`, `domain.json`, plain and
  translation answer files and `uploads.json` from 0.8.0 lose required fields or
  change shape, so every page is extracted again and every later step runs
  again. Output folders from 0.8.0 may stop loading. Code that read `TableCell`
  or `FieldContent` as answer classes gets new answer classes.
- Moving pydantic-ai from 2.69.0 to 2.81.0 can change Anthropic and OpenAI
  behavior. Step 1 runs the whole suite before Gemini work begins.
- Styled texts are written twice in a page answer. On pages with many styled
  stretches, such as math with italic variables, an answer can reach
  `max_output_tokens` (128,000 by default for extraction), which stops the run
  as output tokens used up. Gemini reached 28,269 on one IMNCI page.
- The style hints depend on PyMuPDF's flags and drawings, measured so far on
  IMNCI and, for underlines, on mobayes, gpf_math and cfsp_2026. Synthetic bold,
  text drawn as outlines, and fills drawn as many small shapes can give false
  differences. They are hints, so they never fail a page.
- Google's status for a request naming a missing upload, and for a PDF that is
  too large, are not documented in the facts gathered so far. Developer confirms
  them before relying on them.
- google-genai's `timeout` covers the whole request, while assembly's and the
  domain schema's streamed requests treat their timeout as the wait for each
  part of the answer. Developer checks this for Gemini's stream.
- A joined cell or box whose pages give different fills keeps the first page's
  fill.
- What stops working with the setting: page files, `document.json`, plain and
  translation answer files, proposals and window answers written before it lack
  the new required inputs field, so they are made again. Default runs now
  extract with styles and fills off, so a run that wants them, including
  `AC-028` and `AC-029`, turns the setting on. Tests that check styled behavior
  need the setting on, since `Config()` leaves it off.
- The unstyled subclasses re-declare fields with a narrower type, which `ty` may
  report as incompatible overrides. The codebase already silences that rule for
  `Config.schema` and `AdvancedConfig.schema`.

- Page files, hints and `run.json` review lists made before step 12 keep their
  `#ffffff` fills and old hints while their fingerprints match, since
  `PROMPT_VERSION` keeps its first value. `imnci_gemini` keeps them, since its
  run is not made again.
- The matcher gives no hint for a line printed in several texts that lie equally
  near it, as in classification charts that repeat words row after row. Such
  cells and texts go unchecked, which is safer than flagging correct ones.
- The second underline route can still take a short drawn piece whose ends
  happen to meet a text's ends, with nothing drawn beside it, for an underline.
  None was found on the four PDFs tried. It is a hint, so it never fails a page.
- On a page whose background is not white, a white cell or box reads as no fill,
  the same as the background around it.
- A page that mixes drawn text with OCR text, such as a born-digital page with
  an OCR'd scan pasted in, keeps both hints when most of its characters are
  drawn, and its OCR'd lines are measured as unstyled. A scan whose OCR text
  is drawn under the page image, which some OCR tools offer, counts as
  born-digital, and its fills, inside the image, measure as none. Neither kind
  is among the user's PDFs or the fixtures. They are hints, so they never fail a
  page.
- Dark greys above the near-black bound, such as `#404040` (616 characters in
  mobayes), still count as colored beside black text, and a model may read them
  as black.
- Page files made before step 13 keep their hints while their fingerprints
  match, as after step 12.
- During page extraction and translation, `max_cost` holds up to
  `concurrent_pages` or `concurrent_requests` (8 by default) times 128,000
  output tokens at once, as assembly and projection already do. A tight
  `max_cost` stops or asks sooner than before, on every page of a run. The
  survey's one request, two with its verifier, adds little.

## Alternatives

- The model writes each styled stretch with an approximate offset, and code
  takes the nearest copy. Cheaper, but a short repeated stretch can land on the
  wrong copy. The user chose pieces.
- Styles kept by code from the text layer. Rejected at scoping: scanned pages
  would get none, and the model has the final say.
- One styled-text object in place of each text string. It would change every
  existing text field. Sibling style fields leave text fields as they are.
- Native structured output on Gemini. Google's schema limits are not documented,
  and it would need a real request per schema. The user chose prompted output.
- Color names in place of hex. Naming is fuzzy, and two shades can share a name.
  The user chose hex.
- Leaving style and fill fields out of the output files while off. Default
  output would look as it did in 0.8.0, but the stored fields would need
  defaults, and a page file missing one would no longer load as damaged. The
  user chose to keep them, empty.
- A second, hand-written answer-class family with no style fields, or one built
  by `create_model`. The first duplicates every answer class, and the second
  loses the classes' validators and docstrings. Subclasses keep one code path.
- White as a fill when it differs from what surrounds it, such as a white box on
  a grey box or on a dark slide. Code cannot tell the page's background on a
  scanned page, so it could not hold the models to one answer, and
  `imnci_gemini` shows they do not keep to one on their own. White as no fill is
  one rule code can apply.
- A strict check that sends a `#ffffff` fill back. It spends a retry on a value
  code can correct itself.
- Underlines from drawn lines alone, without PyMuPDF's mark or the
  nothing-at-the-ends condition. It found mid-word pieces of table rules as
  underlines and strikethroughs on mobayes and a box edge on IMNCI's page 50.
- Underlines from drawn lines with nothing at their ends, without PyMuPDF's mark
  as a second route. It lost marked underlines that meet other drawings on
  gpf_math and cfsp_2026.
- Breaking a tie between texts by reading order, or by sharing the line between
  them. Either one names a wrong cell or stretch on IMNCI's pages 8 and 27.
- Turning off only the style hints and checks while still asking for styles.
  Requests would still ask for styles, which `AC-035` forbids.
- A wider margin for every color. 39 makes `#000000` and `#212721` alike, but
  pale yellow and pale green, 38 apart, would be alike too.
- A perceptual distance in CIELAB. Black and `#212721` lie about 16 apart, and
  pale yellow and pale green about 14, so no threshold keeps the first pair
  together and the second apart.
- A wider margin for text colors only. It loosens every comparison of colored
  text, not only blacks, and gives text and fills two rules where one serves.
- Taking a page as a scan when an image covers nearly all of it. Born-digital
  pages printed over a full-page picture would lose their hints, and the OCR'd
  scans that tools write are already known by their invisible text.
- Leaving invisible characters out of the styled lines, with no page test. A
  scan's boxes would still be compared with drawn fills, which a scan has none
  of.
