<!-- STANDARDS
Artifact: DEVELOPMENT
Cycle: investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b
-->

# Development Plan

`Cycle`: `investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b`
`Mode`: `AUTONOMOUS` `User Style`: `tony` `User Style Locked`: `true` `Status`:
`COMPLETE` `Verification Cadence`: `AFTER_IMPLEMENTATION` `Current Increment`:
`NONE`

## Implementation Contract

- `Scope`:
  `.standards/docs/scope/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
- `Architecture`:
  `.standards/docs/specs/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b.md`
- `Request`: fix 22 of the 23 issues in `artifacts/issues_to_fix.md` (all but
  issue 15), as scoped in `AC-001` to `AC-037`, and keep an answer that a check
  sent back when the model gives the same non-strict failures again, as scoped
  in `AC-038` to `AC-043`; and fix issues 24 to 27 (symbols the stored text
  lacks, guide rules only for pages with guide lines, the whole-text field for
  any text split by language, the full-width row in the schema prompt, and
  projection on OpenAI), as scoped in `AC-044` to `AC-049`; and fix issue 25's
  update and issue 28 (the whole-text field's examples name a heading, a title
  and a label; every page gets the rule to write drawn symbols; a field's prompt
  keeps its symbols), as scoped in `AC-050` to `AC-053`; all as designed in the
  technical design. Paths below are under `src/pydelity/` unless they start with
  another top folder.

## Build Steps

### DEV-001 — Survey: printed page numbers need agreement; note and region rules

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-001, AC-002, AC-003`

**Goal**

The probe keeps a number from a page's text as its printed page number only when
another page shares its style and offset, and the survey prompts name pages by
page index in continuation notes and ask for region boxes that hold all their
content.

**Affected Area**

`surveying/probe.py` (`_choose_text_numbers` and its docstring),
`surveying/prompts.py` (the conventions paragraph's continuation-note rule and
the region rule both survey prompts use).

**Expected Outcome**

A candidate whose `(style, offset)` key no other page shares is never chosen,
even as a page's only candidate; pages that print 5, 6 and 7 at the bottom keep
them. Both survey prompts (request and verifier) state the page-index rule for
continuation notes and the whole-content region box rule. `PROBE_VERSION` and
`PROMPT_VERSION` stay at 1.

**Self-Check**

`uv run --locked pytest tests/pydelity/surveying`; `just lint-python`; the probe
on fixture PDFs with printed page numbers, printing each page's printed number;
both survey prompts printed and the new rules read. Grep changed shipped files
for process words.

Run from the repository root on `ecd02aa` plus the uncommitted changes to
`src/pydelity/surveying/probe.py` and `src/pydelity/surveying/prompts.py`:

- `uv run --locked pytest tests/pydelity/surveying -q`: 50 passed.
- `just lint-python`: passed (ruff, ty, interrogate).
- `probe_pdf` on every PDF in `tests/fixtures/pdfs/`, printing page numbers
  taken from page text, before (changes stashed) and after: no difference;
  `irs_w9_instructions.pdf` and its rotated copy keep 2 to 7 on page indexes 1
  to 6.
- `probe_pdf` on `data/math_wolof_OA_fixed.pdf` and
  `data/guide_enseignant_lecture_tome1_ci_pulaar.pdf` (issue 14's PDFs, local
  only), before and after: Wolof math goes from 16 numbered pages (2 or 3 on
  page indexes 20 to 58) to none; the Pulaar guide loses the cover's 2023 and
  keeps the 197 pages numbered 6 to 202.
- `_SURVEY` read: the continuation-note rule names pages by page index from 0,
  and the region rule asks for a box holding all of the region's content.
  `survey_pdf` and `survey_range` send `_SURVEY`, and `verify_survey` sends
  `_RULES`, so all three carry both rules.
- `git diff -U0 src` grepped for process words: none.
- `PROBE_VERSION` and `PROMPT_VERSION` unchanged at 1.

**Implementation Notes**

The agreement threshold is the private constant `_MIN_AGREEING_PAGES = 2` in
`surveying/probe.py`.

### DEV-002 — Stored lines carry grid boxes and are read once per page

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-012`

**Goal**

`read_page_text` returns each stored line with its box on the upright image's
grid and drops a line whose text and grid box equal a line already read on the
page. Every reader uses the new shape.

**Affected Area**

`extracting/text_layer.py` (`read_lines`, `PageText.lines`, module docstring),
`extracting/validators.py` (text hints and `comparison_status` read each line's
text), `extracting/extraction.py` (`comparison_status` call).

**Expected Outcome**

`PageText.lines` is a tuple of `(text, (x0, y0, x1, y1))` pairs in stored order.
A page that stores one line twice in the same box gets it once, so an answer
holding it once gets no `text_dropped` hint. A line printed in two places still
counts twice. Text hint results on other pages are unchanged. The probe and its
`line_boxes` are unchanged.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting`; `just lint-python`;
`read_page_text` on a fixture PDF page, printing lines and boxes. Existing tests
that build `PageText` with plain strings are expected to fail on the new shape
and are listed for Tester.

Run from the repository root on `c3204d1` plus the uncommitted changes to
`src/pydelity/extracting/text_layer.py` and
`src/pydelity/extracting/validators.py`:

- `just lint-python`: ruff and interrogate pass; `ty` reports 8 diagnostics, all
  in `tests/pydelity/extracting/test_validators.py` (lines 187, 522, 971, 1442,
  1474, 1479, 1521), where tests build `PageText` with plain strings or use a
  stored line as text. None in `src`, `scripts` or `examples`.
- `uv run --locked pytest tests/pydelity/extracting -q`: 57 passed, 10 failed,
  all from the new shape. For Tester, in
  `tests/pydelity/extracting/test_validators.py`:
  `test_removing_a_line_is_a_dropped_text_difference` and
  `test_adding_a_line_is_an_added_text_difference` (arabic, chinese, english,
  japanese each; they put a `StoredLine` into `AnswerItem.text`),
  `test_text_hints_are_skipped_when_the_text_layer_cannot_be_compared` and
  `test_every_hint_difference_is_a_review_issue_and_never_a_check_failure` (they
  build `PageText` with plain strings).
- A script that reads `read_page_text` with each page's saved context from
  `pydelity-output/<pdf>/pages/NNNN.json` and runs `check_text_dropped` on an
  answer holding each distinct stored line once, before (changes stashed) and
  after:
  - `data/afrikaans_math_grade_1_term_1.pdf` page 35: 30 lines to 28; hints
    `WEEK 2`, `WEEK 2 • DAG 1`, `Boots my na.`, `Copy me.` to only the last two,
    which the page prints twice in different boxes (y 356 and 640), so they
    still need two copies. Page 43: 7 lines to 5, hints `WEEK 2`,
    `WEEK 2 • DAG 2` to none.
  - `tests/fixtures/pdfs/bls_navigating_slides.pdf` pages 2, 3, 7 and 9: each
    loses its doubled footer line, and its footer hint goes to none.
- `irs_w9_instructions.pdf` (rotation 0) and `irs_w9_instructions_rotated.pdf`
  (rotation 270), page 1: the same 127 lines with equal grid boxes.
- `git diff -U0 src/pydelity/extracting` grepped for process words: none.

**Implementation Notes**

A stored line is the `StoredLine` named tuple `(text, box)` in
`extracting/text_layer.py`. `read_lines` now takes the page context for the
page's size and rotation. A joined line's box holds all its pieces.

### DEV-003 — Hidden form fields left out; figure crops get a margin

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-013, AC-015`

**Goal**

`page_context` leaves out a form field whose box has no width or height, and
each figure crop is widened by `crop_margin_pt` on every side before it is
clamped to the page.

**Affected Area**

`extracting/extraction.py` (`page_context`, `_crop_box`),
`extracting/schemas.py` (`RenderingSettings.crop_margin_pt`),
`extracting/rendering.py` (`RENDERING_SETTINGS` sets 12).

**Expected Outcome**

A zero-size field is absent from `PageContext.form_fields`, so neither the page
request's field list nor the `form_fields` hint sees it; visible fields are
still listed and checked. A figure box a few points short of the figure crops
the whole figure; the item's stored box is unchanged; a box with no width or
height still crops the whole page. Page files show
`inputs.rendering.crop_margin_pt`.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting`; `just lint-python`;
`just docs-reference` (page file reference gains the field); `page_context` on a
fixture form PDF listing its fields; a crop box computed for a sample figure
box.

Run from the repository root on `8371cf2` plus the uncommitted changes to
`src/pydelity/extracting/extraction.py`, `extracting/rendering.py`,
`extracting/schemas.py` and the regenerated reference pages:

- `just lint-python`: ruff and interrogate pass; `ty` reports only DEV-002's 8
  known diagnostics in `tests/pydelity/extracting/test_validators.py`.
- `uv run --locked pytest --doctest-modules src/pydelity/extracting/extraction.py src/pydelity/extracting/rendering.py`:
  5 passed, the new `_crop_box` example included.
- `uv run --locked pytest tests/pydelity/extracting -q`: 56 passed, 11 failed.
  Ten are DEV-002's. The new one, for Tester:
  `tests/pydelity/extracting/test_extraction.py::test_the_same_answer_gives_the_same_items_and_containers_again`
  asserts a crop exactly the figure box's width (1190 px); with the margin it is
  24 points wider (1258 px).
- `page_context` from each saved survey in `pydelity-output/`:
  `japan_official_gazette_2019_extra_9.pdf` page 0 has 1 field in the facts
  (`Signature1`, box `[0, 842, 0, 842]`) and 0 in the context, and its
  extraction request does not name it. `irs_form_w9.pdf` page 0 keeps all 23
  fields. `check_form_fields` reads `context.form_fields`, so the hint sees the
  same list.
- The gazette's masthead figure `p0000-003`, box
  `[464.1, 63.99, 539.07, 224.81]`, crops to `[452.1, 51.99, 551.07, 236.81]`.
  Rendered before and after with `_render_crop`: the old crop cuts the logo
  frame's right edge and the bottom of the publisher line, and the new one holds
  both.
- `just docs-reference` then `just lint-markdown`: `page-json.md`,
  `document-json.md` and `page-break-json.md` gain `crop_margin_pt`, and
  `page-json.md` gains the form-field sentence. markdownlint passes.
- `git diff -U0 src docs` grepped for process words: none.

### DEV-004 — Notation rule and ruby-aware text hints

`Status`: `DONE` `Depends On`: `DEV-002` `Acceptance`:
`AC-007, AC-008, AC-009, AC-010`

**Goal**

The extraction prompt gains a notation paragraph in `_RULES_LAST`, and the text
hints read each answer piece in whichever of two forms shares more runs with the
stored lines: the whole piece, or the piece split at one level of parentheses on
one line (ASCII and full-width).

**Affected Area**

`extracting/prompts.py` (`_RULES_LAST`), `extracting/validators.py`
(`text_added`, `text_dropped`, `comparison_status` and their helpers).

**Expected Outcome**

Both page prompts (extractor and verifier) state the raised and lowered forms
(8², 10⁻², m³, CO₂, aₙ, also across a wrap), symbol characters (×, −, ±, √, ≤,
°, π, ½), set-apart and inline formulas with no Unicode form as formula items
with text and LaTeX, and ruby as a parenthesized reading after its word. An
answer line `X（Y）` against stored lines `X` and `Y` gets no text hint, nor
does 8² against a stored 82 or CO₂ against CO2. A piece with no parentheses
counts once, as today.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting`; `just lint-python`; both
prompts printed and the notation paragraph read; the text hints run on a small
built answer and page text with ruby and superscripts, showing no differences.

Run from the repository root on `948887f` plus the uncommitted changes to
`src/pydelity/extracting/prompts.py` and `extracting/validators.py`:

- `just lint-python`: ruff and interrogate pass; `ty` reports 6 diagnostics, all
  from DEV-002's line shape in `tests/pydelity/extracting/test_validators.py`
  (rechecked on `79d9e36`; DEV-003 recorded 8).
- `uv run --locked pytest --doctest-modules src/pydelity/extracting/validators.py src/pydelity/extracting/prompts.py`:
  4 passed, the `_piece_trigrams` and `_split_at_parentheses` examples included.
- `uv run --locked pytest tests/pydelity/extracting -q`: 56 passed, 11 failed,
  the same 11 as after DEV-003. No new failure.
- `_rules` printed for the extractor and the verifier: both carry the
  "Notation." paragraph right after "Text.", with ², ⁻², ³, ₂, ₙ, ×, −, ±, √, ≤,
  °, π, ½ and the ruby example `令和（れいわ）` printed as characters.
- `check_text_added` and `check_text_dropped` on built answers and stored lines,
  before (`validators.py` stashed) and after:
  - answer `令和（れいわ）` against stored `令和` and `れいわ`: before,
    `text_added` lists it; after, no difference.
  - ASCII `(reiwa reading)` with the reading stored on its own line, `8²` and
    `10⁻²` against stored `82` and `10-2`, `CO₂` against `CO2`, and
    `(Rev. March 2024)` stored as printed: no difference before or after.
  - an added line `Photosynthesis (in leaves) needs light` that the page does
    not hold: `text_added` lists it before and after.
- `git diff -U0 src` grepped for process words: none.

**Implementation Notes**

The text hints pick the split form only when a larger share of its runs is found
in the stored lines than of the whole piece's runs, and keep the whole piece on
a tie. A plain count of found runs ties on `令和（れいわ）` against stored
`令和` and `れいわ`, because the runs that span the parenthesis are found in
neither form, so the count could not choose the split form there.

### DEV-005 — Spelling guide

`Status`: `DONE` `Depends On`: `DEV-002, DEV-004` `Acceptance`:
`AC-004, AC-005, AC-006`

**Goal**

`advanced.extraction.spelling_guide` (default on), copied into
`PageContext.spelling_guide`, makes a page whose survey text rating is `good`
send its sanitized stored lines as a spelling guide, with the guide rules in the
system message of the extractor and verifier.

**Affected Area**

`config/schemas.py` (`ExtractionConfig.spelling_guide`), `extracting/schemas.py`
(`PageContext.spelling_guide`), `extracting/extraction.py` (`page_context`,
`request_sizes`, `request_sizes_before_survey` and its callers),
`extracting/prompts.py` (`extract_page`, `verify_page`, system paragraphs, the
guide section after the form fields), `extracting/llm.py` (passes the guide
lines), `extracting/text_layer.py` (guide line sanitizing: unreadable characters
out, presentation forms in NFKC).

**Expected Outcome**

With the setting on, the system message holds the spelling-guide paragraph and
the "Hints" and "Text from the image" paragraphs mention the guide; the rule
precedence is image, then guide letters, then notation form; stored text the
image does not show is never copied; a symbol takes its stored character while
the image decides how many. A `good` page's user message lists its stored lines,
one JSON string per line, after the form fields. A `none` or `garbled` page, and
every page with the setting off, sends no stored lines beyond repeated lines and
form field values. The setting is in the page fingerprint through `PageContext`.
The cost estimate adds `text.chars` to the extractor and verifier request sizes
for a page the guide applies to, before and after the survey.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting tests/pydelity/config tests/pydelity/test_api.py tests/pydelity/test_cli.py`;
`just lint-python`; `just docs-reference` (configuration and page file
references); the prompts of a fixture page printed with the setting on and off.
The existing test that asserts no stored text lines are sent is expected to fail
and is listed for Tester.

Run from the repository root on `79d9e36` plus the uncommitted changes to
`src/pydelity/config/schemas.py`, `extracting/schemas.py`,
`extracting/extraction.py`, `extracting/prompts.py`, `extracting/llm.py`,
`extracting/text_layer.py`, `pipeline/runner.py`, `examples/config.json`,
`examples/config.yaml` and the regenerated reference pages:

- `just lint-python`: ruff and interrogate pass; `ty` reports 14 diagnostics,
  all in tests: the 6 known in `tests/pydelity/extracting/test_validators.py`,
  and 8 in `tests/pydelity/extracting/test_extraction.py` (lines 623, 624, 1185,
  1186, 1436, 1438, 1567, 1568), which call `extract_page` and `verify_page`
  without `guide`.
- `uv run --locked pytest --doctest-modules src/pydelity/extracting/text_layer.py src/pydelity/extracting/extraction.py src/pydelity/extracting/prompts.py`:
  8 passed, the `_guide_line` and `_guide_chars` examples included.
- The step's test command: 119 passed, 39 failed, all in
  `tests/pydelity/extracting`. The `page_context` fixture in
  `tests/pydelity/extracting/conftest.py` builds `PageContext` without
  `spelling_guide`, and the tests above call the prompts without `guide`.
  `tests/pydelity/verifying/conftest.py` builds `PageContext` the same way.
- The same tests, plus `tests/pydelity/verifying` and `tests/pydelity/costs`, on
  a scratch copy of `tests/` whose two conftests add `"spelling_guide": False`
  and whose prompt calls pass `guide=[]` (the repository's tests unchanged):
  - extraction: the 11 known failures, plus
    `test_extraction.py::test_each_page_request_sends_its_page_between_its_neighbors_and_own_instructions[anthropic]`
    and `[openai]`, which assert a stored line ("Refunds arrive within six
    weeks.") is not in the request. With the default setting on, the guide sends
    it. These are the expected failures, for Tester.
  - page breaks: 34 failures (`verifying/test_validators.py` 33,
    `verifying/test_prompts.py` 1), each building a `PageFile` without
    `inputs.rendering.crop_margin_pt`. They come from DEV-003, whose self-check
    ran only the extraction tests. For Tester.
  - `config/test_loading.py::test_example_config_holds_every_setting_at_its_default`
    fails only in the scratch copy, which has no `examples/` folder. In the
    repository it passes with the examples' new key.
- Requests built from the saved surveys, with the setting on and off, and
  compared with the prompts of `79d9e36`:
  - With the setting off, both system messages and the user message are the same
    as at `79d9e36` on every page tried.
  - With it on, the system messages gain the guide paragraph and the changed
    "Hints" and "Text from the image" paragraphs on every page, the scanned
    `irs_form_1040a_1965_scan.pdf` page 0 (`none`) included. Its user message is
    unchanged.
  - `japan_official_gazette_2019_extra_9.pdf` page 0 (`good`): 26 stored lines,
    24 guide lines. Two lines held only U+FFFD or a private-use character and
    are dropped, and the private-use digits are left out of two others.
  - `irs_pub1_arabic.pdf` page 1 and `irs_form_w9.pdf` page 0: 135 and 101 guide
    lines, in both the extractor's and the verifier's user message after the
    form fields, one JSON string per line.
  - The page fingerprint differs between on and off.
  - Estimate for `irs_form_w9.pdf` page 0, extractor and verifier characters:
    after the survey 27,342 and 31,357 on, 21,775 and 25,790 off; before the
    survey 24,727 and 28,727 on, 20,000 and 24,000 off (`text.chars` 4,727). The
    scanned page's estimate before the survey is the same on and off.
- No fixture or `data/` PDF holds a presentation-form character, so the NFKC
  rewrite is shown by the `_guide_line` example only.
- `just docs-reference` then `just lint-markdown`: `configuration.md` gains the
  setting and `page-json.md` the context field. markdownlint passes.
- `git diff -U0 src docs examples` grepped for process words: none. "exactly as
  printed" is the unchanged wording of the "Text from the image" paragraph.

**Implementation Notes**

- The user approved `advanced.extraction.spelling_guide` and
  `PageContext.spelling_guide` before the step started.
- `text_layer.guide_lines` decides whether the guide applies and cleans the
  lines. It returns an empty list when the guide does not apply, and
  `extract_page` and `verify_page` add no guide section for an empty list.
- `_rules` takes the page context. The rules with the setting off are the same
  text as before. With it on, the "Hints" and "Text from the image" paragraphs
  are replaced, and the guide paragraph comes last.
- `irs_pub1_arabic.pdf` stores Arabic with letters out of order on a page rated
  `good` (`اسرتداد` for استرداد). The guide paragraph therefore names the order
  of the letters in each word among what the image decides, within the design's
  "the image decides content, order".
- `examples/config.json` and `examples/config.yaml` gain the setting, since
  `test_example_config_holds_every_setting_at_its_default` requires every
  setting there.

### DEV-006 — A table whose row holds a heading and list fails the content check

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-011`

**Goal**

`_table_problems` fails a table of two or more columns with a row of one cell
spanning every column whose text has a non-marker line followed directly by at
least two lines that start with list markers. The one-character marker rule is
shared with projection's `_drop_marker`.

**Affected Area**

`extracting/validators.py` (`_table_problems`), `utils/text.py` (shared marker
helper), `projecting/validators.py` (`_drop_marker` uses it).

**Expected Outcome**

Such an answer is sent back under the existing `content` check with a message
naming the row. A table whose bulleted cells sit in a grid of several columns
passes. Projection's marker dropping behaves as before.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting tests/pydelity/projecting tests/pydelity/utils`;
`just lint-python`; `just docs-reference` (check docstrings); `run_checks` on a
built answer with a boxed table and one with a bulleted grid.

Run from the repository root on `d32a9c9` plus the uncommitted changes to
`src/pydelity/extracting/validators.py`, `utils/text.py`,
`projecting/validators.py` and the regenerated reference page:

- `just lint-python`: ruff and interrogate pass; `ty` reports the same 14
  diagnostics as after DEV-005, all in tests (6 in `test_validators.py`, 8 in
  `test_extraction.py`).
- `uv run --locked pytest --doctest-modules src/pydelity/extracting/validators.py src/pydelity/utils/text.py src/pydelity/projecting/validators.py`:
  15 passed, the `_heading_and_list`, `_starts_with_marker`,
  `starts_with_bullet` and `_drop_marker` examples included.
- `uv run --locked pytest tests/pydelity/extracting tests/pydelity/projecting tests/pydelity/utils -q`:
  70 passed, 39 failed, all in `tests/pydelity/extracting` and all the same as
  after DEV-005 (the fixture's `PageContext` without `spelling_guide`, prompt
  calls without `guide`, and the earlier known failures). Projection and utils
  tests pass.
- The same command on the scratch copy of `tests/` patched as in DEV-005: 96
  passed, 13 failed, the same 13 as after DEV-005. No new failure.
- `run_checks` on built one-table answers with a context from
  `irs_w9_instructions.pdf`'s saved survey:
  - two columns, row 2 one cell across both holding "Safety first" then three
    `•` lines: one `content` failure naming row 2.
  - three columns, row 1 one cell holding "Steps" then `1.`, `2)` and `(c)`
    lines: one `content` failure naming row 1.
  - a bulleted grid (a heading and `-` lines in each of two cells), a full-width
    row holding only a heading, a full-width row with one list line after its
    heading, a one-column table with a heading and bullets, a full-width row of
    bullets with no heading, and a full-width row whose lines start with `-5`
    and `-2`: no failure.
- `_table_problems` on every table in the saved page files under
  `pydelity-output/` (1,196 tables): 13 now fail, all in
  `caps_english_hl_grade_3_fs_v1`, each a box whose row holds
  "CONTENT/CONCEPTS/SKILLS" and a heading line followed by `•` lines. No other
  saved table fails.
- `just docs-reference` then `just lint-markdown`: `extraction-checks.md` gains
  the rule's sentence in the `content` entry. markdownlint passes.
- `git diff -U0 src` grepped for process words: none.

**Implementation Notes**

- The one-character rule moved from `projecting/validators.py` to
  `pydelity.utils.text.starts_with_bullet`, and `_drop_marker` calls it. The
  numbered markers (`_NUMBERED_MARKER`) live in `extracting/validators.py`,
  since only the table rule uses them.
- Blank lines in the cell are skipped before lines are compared, and the column
  count is the widest row's.

### DEV-007 — Hint `text_outside_box`

`Status`: `DONE` `Depends On`: `DEV-002, DEV-004` `Acceptance`: `AC-014`

**Goal**

A new extraction hint, after `text_added` in `HINTS`, lists each text item whose
box holds less than half the runs of the stored lines that match it.

**Affected Area**

`extracting/validators.py` (new hint, `HINTS`), `review.py`
(`ExtractionHintName`).

**Expected Outcome**

On a `compared` page, each stored line of at least `_MIN_TRIGRAMS` runs is
matched to the text items holding at least `_FOUND_SHARE` of its runs and given
to the one whose box is nearest its center; an item is listed with `item_ref`
and its share when the share of its lines' runs centered inside its box is below
`_FOUND_SHARE`. An item whose box holds all its lines' centers is never listed,
and the hint returns nothing when `comparison_status` is not `compared`. The
difference goes on the review list and never sends an answer back.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting`; `just lint-python`;
`just docs-reference`; the hint run on a built answer with one box that misses
its line and one that holds it.

Run from the repository root on `7eaf132` plus the uncommitted changes to
`src/pydelity/extracting/validators.py`, `src/pydelity/review.py` and the
regenerated reference pages:

- `just lint-python`: ruff and interrogate pass; `ty` reports the same 14
  diagnostics as after DEV-005, all in tests.
- `uv run --locked pytest --doctest-modules src/pydelity/extracting/validators.py src/pydelity/review.py`:
  6 passed, the `_distance` example included.
- `uv run --locked pytest tests/pydelity/extracting -q`: 27 passed, 40 failed.
  On the scratch copy of `tests/` patched as in DEV-005: 52 passed, 15 failed,
  the 13 after DEV-006 and two new ones, for Tester. Both list every hint by
  name, so the new hint changes the list:
  `test_extraction.py::test_a_page_no_verifier_reviewed_keeps_its_extraction_and_lists_each_difference`
  and
  `test_validators.py::test_a_page_answered_as_one_full_page_figure_passes_every_check_and_hint`.
- The hint on a built page with two stored lines: an item boxed around its line
  is not listed. An item boxed over empty space is listed with share 0.0 and the
  message "text_outside_box: item 't2' has a box that holds 0% of the stored
  text matching its text, so the box may be on other content". With
  `text_quality` `none` it lists nothing. With the second box moved onto its
  line, it lists nothing.
- The hint on answers rebuilt from saved page files (boxes mapped back to the
  grid from points), with the stored lines read again:
  `japan_official_gazette_2019_extra_9.pdf` page 0 lists 7 of 22 text items, 6
  vertical items at share 0.0 (among them "元号を改める政令をここに公布する。")
  and one at 0.3. `irs_form_w9.pdf` pages 0 to 5 list 11 of 133;
  `irs_w9_instructions.pdf` pages 0 to 5 list 3 of 133;
  `irs_pub1_chinese_simplified.pdf` pages 0 to 3 and `bls_navigating_slides.pdf`
  pages 0 to 9 list none.
- `just docs-reference` then `just lint-markdown`: `extraction-checks.md` gains
  the hint's entry, and every reference page that lists the hint names gains
  `text_outside_box`; `CheckFailure.details` gains the `share` sentence.
  markdownlint passes.
- `git diff -U0 src` grepped for process words: none.

**Implementation Notes**

- An item whose box does not have four values is never nearest a line, so it
  owns a line only when no other item matches it, and its share is then 0.
- Finding for the user: on the W-9, several listed items get stored lines that
  belong to list or table items, which cannot own lines under the design (only
  text items match). For example, list lines such as "1. You do not furnish your
  TIN to the requester;" go to a nearby paragraph that shares half of their
  runs. Two others (`Line 4 Exemptions`, `Exempt payee code.`) have boxes half a
  line below their text. Measured on the same rebuilt answers, letting every
  item with text own a line while listing only text items gives: gazette 7
  (unchanged), W-9 6, W-9 instructions 2, Chinese Pub 1 and BLS 0. This changes
  the design's matching rule, so it is the Architect's decision; the code
  follows the design.
- The user chose to keep the designed rule and continue with DEV-008.

### DEV-008 — `caption_of` lists refs

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-016, AC-017, AC-018`

**Goal**

A caption's `caption_of` is a list in the page answer, the page file and the
units of `document.json`, and every check, link, request and report reader
handles the list.

**Affected Area**

`extracting/schemas.py` (`AnswerItem`, `Item`), `extracting/prompts.py` (caption
rule), `extracting/validators.py` (`check_captions`), `extracting/extraction.py`
(`_item` mapping), `assembling/schemas.py` (`Unit`), `assembling/chains.py`
(`link_captions`), `verifying/prompts.py`, `assembling/prompts.py`,
`projecting/prompts.py` (send the list as it is), `report/html.py` (links every
captioned item or unit).

**Expected Outcome**

The caption rule asks the model to list each part of a table or figure printed
in parts. `check_captions` passes a caption naming one or two items on the page
and fails a null or empty list, a repeated ref, or a ref not on the page,
another caption or itself; a non-caption with `caption_of` still fails. The page
file keeps only refs on the page as item IDs, null when none remain.
`Unit.caption_of` holds each unit once, null when no unit holds any. Requests
and `report.html` show every item a caption names. `schema_version` stays
`"1.0"`.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting tests/pydelity/assembling tests/pydelity/verifying tests/pydelity/projecting tests/pydelity/report`;
`just lint-python`; `just docs-reference`; the caption check on built answers;
`link_captions` on a built two-part caption.

Run from the repository root on `e30b1ae` plus the uncommitted changes to
`src/pydelity/extracting/schemas.py`, `extracting/prompts.py`,
`extracting/validators.py`, `extracting/extraction.py`, `assembling/schemas.py`,
`assembling/chains.py`, `assembling/prompts.py`, `projecting/prompts.py`,
`verifying/prompts.py`, `report/html.py` and the regenerated reference pages:

- `just lint-python`: ruff and interrogate pass; `ty` reports the same 14
  diagnostics as after DEV-005, all in tests.
- `uv run --locked pytest --doctest-modules src/pydelity/extracting src/pydelity/assembling/chains.py src/pydelity/report/html.py`:
  29 passed, the `_caption_problems` examples included.
- The step's test command: 200 passed, 75 failed. On the scratch copy of
  `tests/` patched as in DEV-005 (the only files that differ from the
  repository's): 224 passed, 51 failed. Those are the 15 extraction failures
  after DEV-007, the 34 page-break failures from DEV-003's `crop_margin_pt`, and
  two new ones, for Tester, that give `caption_of` as a string:
  `test_extraction.py::test_an_answer_becomes_a_page_file_with_ids_points_and_links`
  and
  `test_validators.py::test_captions_check_needs_each_caption_to_name_a_non_caption_item`
  (it also expects the old messages). `verifying/test_validators.py` line 1119
  also gives a string and fails for that reason too. Assembly, projection and
  report tests pass.
- `check_captions` on built answers: a caption naming one item or two items on
  the page passes. A null or empty list, a repeated ref, the caption itself,
  another caption and a ref not on the page each give one `captions` failure; a
  list with a repeated ref not on the page gives two. A body item with
  `caption_of` still fails.
- `_item`: `["t1", "t2"]` becomes both IDs; `["t2", "t9", "t2"]` becomes
  `["p0000-002"]`; `["t9"]` and null become null.
- `link_captions` on built pages and units: a caption of two items in two units
  gets both unit IDs; a caption naming one item that exists and one that does
  not gets the one unit; a caption naming only a missing item gets null; with
  the two parts joined into one unit, the caption names that unit once.
- The page-break, assembly and projection request lines send the list as it is
  (for example `"caption_of": ["u-p0008-002", "u-p0008-003"]`, from `gpf_math`'s
  saved caption unit given a second target), and `report.html`'s item list and
  unit card link every ID.
- A saved 0.7.1 page file with a caption (`gpf_math` page 8) no longer loads:
  `items.0.caption_of` fails besides the new `spelling_guide` and
  `crop_margin_pt` fields, as the design's risks say.
- `just docs-reference` then `just lint-markdown`: `page-json.md`,
  `document-json.md` and `extraction-checks.md` change. markdownlint passes.
- `git diff -U0 src` grepped for process words: none.

**Implementation Notes**

- `check_captions` gives up to three failures per caption: no items named, refs
  named more than once, and refs that are not non-caption items on the page.
  Kept apart, so DEV-018 can make the first not strict and the others strict.
- `_item` and `link_captions` keep each ID once, in the order the caption lists
  its items.

### DEV-009 — Page breaks: a marked entry starts a new entry

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-019, AC-020`

**Goal**

`_continue_entry_problems` fails `joins` when the later end is a list entry with
a non-blank marker, and the page-break prompt and the `earlier_entry` and
`later_entry` descriptions say only `continue_entry` sets them.

**Affected Area**

`verifying/validators.py`, `verifying/prompts.py` ("Pieces" paragraph, the
`new_entry` line, the marker rule), `verifying/schemas.py` (field descriptions).

**Expected Outcome**

A verdict joining a text item to an entry marked "1." fails `joins`; a join to a
first entry with a blank or null marker gets no new failure. The prompt says a
printed number or bullet starts a new entry after a lead-in as after another
entry, and that `new_entry` leaves both entry fields null. Assembly's
`verdict_joins` follows.

**Self-Check**

`uv run --locked pytest tests/pydelity/verifying tests/pydelity/assembling`;
`just lint-python`; `just docs-reference`; the checks run on a built verdict;
the prompt printed.

Run from the repository root on `b25d8b0` plus the uncommitted changes to
`src/pydelity/verifying/validators.py`, `verifying/prompts.py`,
`verifying/schemas.py` and the regenerated reference pages:

- `just lint-python`: ruff and interrogate pass; `ty` reports the same 14
  diagnostics as after DEV-005, all in tests (6 in `test_validators.py`, 8 in
  `test_extraction.py`).
- `uv run --locked pytest --doctest-modules src/pydelity/verifying`: 8 passed.
- The extraction, assembly, page-break, projection and report tests on the
  scratch copy of `tests/` patched as in DEV-005: 224 passed, 51 failed, the
  same counts as after DEV-008. The same suites run against `b25d8b0`'s `src`
  (from `git archive`, first on `PYTHONPATH`) fail the same 51 tests by name, so
  this step adds no failure. No existing test joins a text item to a marked
  entry, so none changes result.
- `run_checks` on the saved verdicts, with each 0.7.1 page file patched in
  memory to the current shape (`spelling_guide`, `crop_margin_pt`, a string
  `caption_of` as a one-ref list):
  - `irs_w9_instructions` break 0 to 1, which joins the Purpose lead-in
    `p0000-026` to `p0001-001.1` (marker `1.`) with `continue_entry`: one new
    `joins` failure, "piece 1 (p0000-026 to p0001-001) uses continue_entry, but
    p0001-001.1 has its own marker '1.', and a printed number or bullet starts a
    new entry, so no text carries on into it", on page index 1 with `entry` and
    `item` in `details`. The rotated copy's break 0 to 1 gets the same failure.
  - The same verdict with `later_entry` null also gets it, since the piece then
    starts in the list's first entry, beside the two existing failures for a
    missing entry.
  - The same verdict with that entry's marker set to null, `""` or `"  "`: no
    `joins` failure. With no piece: none.
  - Every other saved verdict with an entry join in `pydelity-output/` (54
    breaks: 4 other `continue_entry` and 50 `new_entry`, every one loaded): no
    `joins` failure.
- Assembly's arbiter reruns these checks through `run_checks`
  (`assembling/llm.py`, `assembling/assembly.py`), so its verdicts get the same
  failure. `check_verdict_joins` checks the units against the verdicts and is
  unchanged.
- `VERDICT_RULES` printed: "Pieces" says only `continue_entry` names list
  entries and every other join sets both to null; the `new_entry` line says to
  set `earlier_entry` and `later_entry` to null; "When text carries on" says a
  printed number or bullet starts a new entry after a lead-in as after another
  entry, and that a lead-in, even one ending with a colon, does not carry on
  into a first entry with its own number or bullet. The output schema the model
  gets gives both fields' new descriptions. `PROMPT_VERSION` unchanged at 1.
- `just docs-reference` then `just lint-markdown`: `page-break-json.md` and
  `document-json.md` gain the field descriptions, and `page-break-checks.md` the
  `joins` sentence. markdownlint passes.
- `git diff -U0 src docs` grepped for process words: none.

**Implementation Notes**

- The entry a piece starts in is the one `later_entry` names, or else its list's
  first entry, as assembly reads a piece's ends. A marker that is null or only
  spaces is blank.

### DEV-010 — Domain schema prompt rules

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`:
`AC-021, AC-022, AC-026, AC-027`

**Goal**

The schema prompts state the rules for paired languages, left-out sections,
table rows, whole-cell fields, form prompts and mixed blocks.

**Affected Area**

`proposing/prompts.py` (`AC-022` in the "Sections" entry rule that proposals and
mappings share; the others in the proposal's design rules).

**Expected Outcome**

Printed prompts hold: two languages share a record only inside one top-level
section; leave out only a section with nothing worth keeping beyond its heading
or one the instructions ask to leave out; a row gives one cell per column, left
to right, null for empty, a spanned cell repeated; a per-language cell also gets
a whole-cell field; a fill-in field gets a field for its printed prompt; a
section mixing paragraphs, lists or tables keeps them in one array of blocks
with a kind field.

**Self-Check**

`uv run --locked pytest tests/pydelity/proposing`; `just lint-python`; the
proposal and mapping prompts printed for a fixture document.

Run from the repository root on `f096929` plus the uncommitted change to
`src/pydelity/proposing/prompts.py`:

- `just lint-python`: ruff and interrogate pass; `ty` reports the same 14
  diagnostics as after DEV-005, all in tests.
- `uv run --locked pytest tests/pydelity/proposing`: 46 passed. The same on the
  scratch copy of `tests/` patched as in DEV-005, and against `f096929`'s `src`:
  46 passed. `--doctest-modules src/pydelity/proposing`: 9 passed.
- `proposer_instructions(None)` printed. The instructions name no document, so
  they were printed with no fixture. New text, in printed order:
  - "Text printed more than once" adds, for any number of languages: languages
    share one record only when they are printed inside one top-level section,
    and a language printed in a top-level section of its own gets its own record
    or object, since the later step may fill separate sections in separate
    requests. A cell given one field per language also gets a field for the
    whole cell as printed, for a cell whose languages cannot each be copied as
    one unbroken stretch. That field alone may hold more than one language, and
    its description says when to fill it.
  - "Table rows": one cell per column, left to right; an empty cell is null and
    never left out, so each cell's type includes null; a cell covered by a
    spanning cell repeats its text; the rows' or cells' description says so.
  - "Mixed content": a section that mixes paragraphs, lists or tables keeps them
    in one array in printed order, each a block with a string field naming its
    kind. The kinds go in that field's description, not an enum, since the
    `enums` check accepts only printed values (the saved W-9 instructions schema
    does the same with `block.kind`).
  - "Forms": a form field's printed prompt is content, and each fill-in field
    gets a field for its prompt next to its value.
  - The shared "Sections" rule adds: leave a section out only when it prints
    nothing worth keeping beyond its heading, such as a blank page for notes, or
    when the instructions ask; text that helps a reader find their way, such as
    a table of contents, is worth keeping.
- `mapper_instructions(None)` carries the "Sections" rule and none of the
  proposal-only rules. The text forms (`as_text=True`) carry the same rules. The
  proposal verifier gets them through `proposer_instructions` and the mapping
  verifier through `mapper_instructions` (`proposing/llm.py`). The user's
  instructions still come after the rules. `PROMPT_VERSION` unchanged at 1.
- `just docs-reference` then `just lint-markdown`: no reference page changes,
  since no docstring changed. markdownlint passes.
- `git diff -U0 src` grepped for process words: none.

**Implementation Notes**

- The issue PDFs' saved schemas are not proposed again here, since that needs a
  model request.
- At the user's request, the language rules are worded for any number of
  languages, not two; `AC-021`'s two-language case is one instance. The existing
  sentence "so that no field holds the text of two languages" stays as it is. It
  already covers more languages, and two proposal tests pin its wording.
  Rechecked after the rewording: `just lint-python` as above, and
  `uv run --locked pytest tests/pydelity/proposing` 46 passed. Rewording that
  sentence too made those two tests fail
  (`test_the_proposal_and_its_verifier_ask_for_a_field_per_language_and_per_heading`
  and
  `test_the_proposer_s_text_form_holds_both_rules_and_the_mapper_s_holds_neither`).

### DEV-011 — Domain schema issue `section_left_out`

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-023`

**Goal**

`_write_notes` adds one `section_left_out` issue for each kept section with a
null `path`, so it shows on the review list when the run pauses before
projection.

**Affected Area**

`review.py` (`SchemaIssueName`, `IssueName`, `ReviewIssue.details` docstring),
`proposing/domain_schema.py` (`_write_notes`),
`scripts/generate_reference_docs.py` (hand-written entry).

**Expected Outcome**

Each issue has `step` `schema`, `details` `unit`, `heading_path`, `pages`
(sorted, by the rule `Placement.section` uses) and `reason`, `page_index` the
first page, and a message starting with the name that gives the heading, pages
and reason. The text before the first heading gets none. Nothing is sent back.

**Self-Check**

`uv run --locked pytest tests/pydelity/proposing`; `just lint-python`;
`just docs-reference`; `_write_notes` on a built answer with a left-out section,
showing the issue in `schema_notes.json`.

Run from the repository root on `ff2f1c3` plus the uncommitted changes to
`src/pydelity/review.py`, `src/pydelity/proposing/domain_schema.py`,
`scripts/generate_reference_docs.py` and the regenerated reference pages:

- `just lint-python`: ruff and interrogate pass; `ty` reports the same 14
  diagnostics as after DEV-005, all in tests.
- `uv run --locked pytest --doctest-modules src/pydelity/proposing/domain_schema.py src/pydelity/review.py`:
  1 passed, the `_page_span` example.
- `tests/pydelity/proposing`, `tests/pydelity/pipeline` and
  `tests/pydelity/report` on the scratch copy of `tests/` patched as in DEV-005:
  73 passed, 1 failed. Against `ff2f1c3`'s `src`: 74 passed. The new failure is
  for Tester. It asserts the behavior this step replaces:
  `test_domain_schema.py::test_a_user_schema_set_or_removed_reruns_only_the_domain_schema`
  maps a user schema with a canned answer that leaves out the section of the
  1040A's dependents item with the reason "No dependents here.", and asserts
  that `schema_notes.json` has no issues. It now gets that section's
  `section_left_out` issue, on page index 1.
- `_write_notes` on every saved schema answer in `pydelity-output/` (25
  proposals in 18 run folders), each `document.json` patched in memory to the
  current shape (a string `caption_of` as a one-ref list, `crop_margin_pt` added
  to the rendering settings) and the notes written to a scratch folder:
  - Every answer writes its notes. The `section_left_out` issues come after the
    existing ones; no other issue changes.
  - The table of contents left out "as navigation" gives one issue in each of
    the answers issue 10 names: Afrikaans math `proposal-707e8e5de629cc4d`
    (`INHOUD ⁞ CONTENTS`, pages 3 to 5, `pages` `[2, 3, 4]`, `page_index` 2),
    `gpf_math` (`Table of Contents`, page 6), `gpf_reading`
    `proposal-c78c67495640ef78` (pages 6 to 7) and both `imnci` proposals (pages
    3 to 4). For example: "section_left_out: the schema leaves out the section
    'Table of Contents' on page 6, with reason "Table of contents is navigation
    that repeats the document's outline and page numbers."", with `details`
    `unit` `u-p0005-001`, `heading_path` `["Table of Contents"]`, `pages` `[5]`
    and the reason.
  - Two other Afrikaans proposals each give two, for the blank teacher-notes
    pages (`Onderwysersnotas`, page 235; `Onderwysersnotas\nTeacher notes`,
    pages 256 to 257).
  - The other 18 answers leave no section out and get none.
  - `gpf_math` with its table of contents mapped to `""`: no issue. With that
    and `before_first_heading` given a null path and a reason: no issue.
  - `gpf_math`'s proposal rebuilt as a mapping of its own schema (an `edited`
    source, no saved mapping exists): the same one issue.
- `just docs-reference` then `just lint-markdown`: `schema-checks.md` gains the
  `section_left_out` entry under "Other review issues" and says only that issue
  has a page. Every page that lists `ReviewIssue` (`run-json.md`,
  `schema-notes-json.md`, `document-json.md`, `domain-json.md`, `page-json.md`,
  `page-break-json.md`, `pdf-survey-json.md`) gains the name and its `details`
  sentence. markdownlint passes.
- `git diff -U0 src scripts docs` grepped for process words: none.

**Implementation Notes**

- The user approved the name `section_left_out` before the step started.
- `_section_pages` takes each section's pages from the units of the reading
  flow, by the rule projection's `_section` uses (a heading unit is in its own
  section, every other unit in the last heading of its `section_path`).
  `_page_span` writes the first and last page, counted from 1, for the message.
- `report.html`'s `_schema_place` reads `section`, `part`, `path` and `ref`, not
  `unit`, so a `section_left_out` row shows its message with no place link. The
  design names the key `unit`, and the report is outside this step.

### DEV-012 — Projection merge keeps uncited items and repeated values in place

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-028, AC-029`

**Goal**

`_sorted` gives an item with no ordering unit the key of the nearest keyed item
before it, else the first after it; `_combined` matches given items only against
kept items, each at most once. The module docstring states both rules.

**Affected Area**

`projecting/merging.py` (`_sorted`, `_combined`, module docstring).

**Expected Outcome**

A row `[null, copy, null]` keeps its order; an uncited record in the middle of a
record array keeps its place; an array in which no item has a key keeps merge
order. `[]` and `[a, null, null]` merge to `[a, null, null]`.

**Self-Check**

`uv run --locked pytest tests/pydelity/projecting`; `just lint-python`;
`merge_answers` on built window answers for both cases.

Run from the repository root on `040f953` plus the uncommitted changes to
`src/pydelity/projecting/merging.py`,
`docs/src/content/docs/guides/projection.md` and the regenerated
`projection-checks.md`:

- `just lint-python`: ruff and interrogate pass; `ty` reports the same 14
  diagnostics as after DEV-005, all in tests.
- `uv run --locked pytest --doctest-modules src/pydelity/projecting/merging.py`:
  3 passed.
- `tests/pydelity/projecting`, `tests/pydelity/report` and
  `tests/pydelity/pipeline` on the scratch copy of `tests/` patched as in
  DEV-005: 66 passed, the same as against `040f953`'s `src`.
- `merge_answers` on built window answers over IMNCI's places (base `src`, then
  new):
  - One answer's row `[null, copy, null]`: `["2½", null, null]`, then
    `[null, "2½", null]`. The 20–35 kg row `[copy, null, copy, copy]`:
    `["20-35 kg", "2½", "1½", null]`, then `["20-35 kg", null, "2½", "1½"]`.
  - Records citing `u-p0040-011` (A) and `u-p0040-013` (B) with one record that
    cites nothing (X): `[A, X, B]` gave `[A, B, X]`, now `[A, X, B]`.
    `[B, X, A]` gives `[A, B, X]`, X staying after B. `[X, B, A]` gives
    `[A, X, B]`, X taking the key of B, the first keyed item after it.
  - Plain values `["b", null, "a", "c"]`, where no item has an ordering unit:
    merge order, before and after.
  - Two windows: `[]` and `["a", null, null]` gave `["a", null]`, now
    `["a", null, null]`. `["a", null]` and `["a", null, null]` give
    `["a", null, null]`. `["x"]` and `["x", "x"]` gave `["x"]`, now
    `["x", "x"]`. `["x", "x"]` and `["x"]` give `["x", "x"]`, and `["a", "b"]`
    and `["b", "c"]` give `["a", "b", "c"]`, before and after.
- Every saved projection in `pydelity-output/` (18 run folders) merged again
  from its window answers with no request: the windows cut from the run's
  `document.json` (patched in memory as in DEV-011) and `schema_notes.json` at
  half its projection `max_output_tokens`, each given the answer file
  `domain.json` names for it. On `040f953`'s `src`, all 18 values equal the
  saved `domain.json`. On the new `src`, 85 arrays change order and nothing else
  changes (no array gains or loses an item, no value changes). Each of the 85 is
  now in the order a window answer gives it, and none was before:
  - `guide_enseignant_lecture_tome1_ci_pulaar` 36 rows, the 36 rows issue 1
    counts, such as the board rows in lesson day 1.
  - `imnci` 8: the 7 rows issue 1 names, with the 20–35 kg row now
    `["20-35 kg", null, "2½", "1½"]`, and the RUTF table's first header row,
    whose empty corner cell had gone last.
  - `caps_english_hl_grade_3_fs` and `caps_english_hl_grade_3_fs_v2` 8 each.
  - `afrikaans_math_grade_1_term_1` 8, 4 in each weekly timetable.
  - `irs_form_1040_1950` 6, with the wages row now `[null, null, "$", "$"]`.
  - `mobayes` 11, with Table 17's last row now
    `["%", null, "19%", "49%", "5%", "14%", "12%"]` and each first header row
    starting with its empty corner cell.
  - The other 11 runs: no change.
- `just docs-reference` then `just lint-markdown`: `projection-checks.md` gains
  the new combining and ordering rules. markdownlint passes.
- `git diff -U0 src scripts docs` grepped for process words: none.

**Implementation Notes**

- `_ordering_unit` now gives the unit's position or `None`. `_sorted` fills in
  each `None` from the nearest keyed item before it, or, before the first keyed
  item, from that item, then sorts the indexes stably by key. With no keyed item
  every key is `()`, so merge order stays.
- `_combined` matches each given item against the kept array's own items, each
  at most once, so items of one answer never merge with each other.
- The guide `guides/projection.md` states both merge rules for users, so its
  "How the answers are merged" list gets the same two changes. This file was not
  in the step's affected area.
- No saved run has two answers that give one array of plain values with a
  repeated item, so the `_combined` change moves nothing in `pydelity-output/`.

### DEV-013 — Records held in one window give every required field

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-030`

**Goal**

`make_windows` sets `Window.shared_headings`, `walk_answer` takes the window's
own places (its units' places other than shared headings), and the `shape` check
fails an item of an array told apart by places that cites at least one place,
all of them own, and lacks a `required` property with no empty value. The
`_FILLING` paragraph asks such an item for every required field.

**Affected Area**

`projecting/places.py` (`Window.shared_headings`, `make_windows`),
`projecting/validators.py` (`walk_answer`, `run_projection_checks`),
`projecting/prompts.py` (`_FILLING`).

**Expected Outcome**

A window answer with such an item missing a required string gets one non-strict
`shape` failure for it. A record that carries on into another window still
passes without it: an item that cites a shared heading, the root, an object at a
fixed location and an item of an array told apart by key fields. A missing
property that `null`, `[]` or an empty object completes never fails. The merge's
walks and `domain_invalid` are unchanged.

**Self-Check**

`uv run --locked pytest tests/pydelity/projecting`; `just lint-python`;
`just docs-reference`; `run_projection_checks` on a built window answer.

Run from the repository root on `ddd879c` plus the uncommitted changes to
`src/pydelity/projecting/validators.py`, `src/pydelity/projecting/places.py`,
`src/pydelity/projecting/prompts.py`,
`docs/src/content/docs/guides/projection.md` and the regenerated
`projection-checks.md`:

- `just lint-python`: ruff and interrogate pass; `ty` reports the same 14
  diagnostics as after DEV-005, all in tests.
- `uv run --locked pytest --doctest-modules` on `projecting/places.py`,
  `projecting/validators.py` and `projecting/prompts.py`: 15 passed.
- `tests/pydelity/projecting`, `tests/pydelity/report` and
  `tests/pydelity/pipeline` on the scratch copy of `tests/` patched as in
  DEV-005: 64 passed, 2 failed. Against `ddd879c`'s `src`: 66 passed. Both
  failures are for Tester. Each asserts that a window answer is not sent back
  for an item of an array told apart by places that cites only the window's own
  units and lacks a required string, which this step now sends back under
  `shape` (shown by printing each check failure during the test):
  - `test_projection.py::test_a_figure_s_line_gives_its_description_and_an_answer_may_leave_it_out`:
    "shape: at /activities/0/illustrations/0, the object has no "description",
    which the answer form requires. …"
  - `test_projection.py::test_a_record_above_the_window_in_an_array_with_no_x_key_must_cite_a_place`:
    the second answer's grade, "shape: at /grades/0, the object has no "grade",
    …".
  - `test_a_record_cut_into_two_windows_is_one_record_and_neither_is_sent_back`
    passes: the first window's activity cites its heading, which the second
    window holds in its context.
- `run_projection_checks` on built window answers over IMNCI's places (an array
  told apart by places whose items require a copied `heading`, an object `meta`,
  a nullable `note` and an array `texts`; a keyed array; a fixed-location
  object):
  - An item citing only a row of the window's table, with no `heading`: one
    `shape` failure, for `heading` only. It passed before.
  - The same item citing also the context's heading: passes. Citing the window's
    own heading: fails; with that heading in `shared_headings`: passes.
  - The missing `meta`, `note` and `texts`, which `{}`, `null` and `[]`
    complete, never fail.
  - An item citing nothing gets only the `citations` failure. The fixed-location
    object, the root and the keyed item missing a required non-key string pass;
    the keyed item missing its key field fails as before.
  - `walk_answer` with no `own_places` finds nothing for the item with no
    `heading`.
- Every saved window answer in `pydelity-output/` (18 run folders, 204 windows)
  checked with no request, windows rebuilt as in DEV-012: the only change is 35
  new `shape` failures, all in `caps_english_hl_grade_3_fs_v2` windows
  `section:u-p0026-002#2` and `#3`, each an assessment group with no
  `assessment_heading`. Their citations match the 35 records of that run's 35
  `domain_invalid` issues, one for one. `caps_english_hl_grade_3_fs`, run with
  the workaround instructions, gets none.
- Every saved projection merged again as in DEV-012, on `ddd879c`'s `src` and on
  the new `src`: the 18 values and their issues are the same byte for byte, so
  the merge's walks and `domain_invalid` are unchanged.
- `just docs-reference` then `just lint-markdown`: `projection-checks.md` gains
  the new `shape` rule. markdownlint passes.
- `git diff -U0 src scripts docs` grepped for process words: none.

Rechecked during recovery frame 1 against the corrected `AC-030` (scope commit
`82412a7`) and design (commit `0096800`), on `0096800` with no change to `src`
since `f719a2c`:

- `walk_answer`, `_required_problems`, `_held_in_window`,
  `run_projection_checks`, `Window.shared_headings`, `make_windows` and
  `_FILLING` read against the design's "Projection `shape` and `required`"
  section and Interfaces: they match, including the signature
  `walk_answer(value, *, own_places=None, schema)`, the non-strict failure and
  its message, and the prompt that does not name shared headings.
- Scratch script (outside the repository, not kept)
  `/private/tmp/claude-501/s/499475874289/scratchpad/ac030_rerun.py`, run with
  `.venv/bin/python -I`, calling `walk_answer` over a schema whose root, a
  fixed-location object `meta` and each array item lack a required string, and
  whose items also lack a nullable `note`, with own places `["p1"]`:
  - item of an array with `x-key: "position"` citing only `p1`: one problem at
    `/entries/0` for `label`, `strict=False`; none for `note`, the root's
    `title` or `meta`'s `name`;
  - the same item also citing `h1` (a shared heading, so not an own place): no
    problem;
  - the same item in an array with `x-key: ["code"]`: no problem;
  - `own_places=None` (the merge's walks): no problem.
- `uv run --locked --offline pytest --numprocesses auto`: 580 passed. Doctests
  (`pytest --doctest-modules src`): 100 passed, 1 skipped.
- `just lint`: exit 0 (21 reference pages regenerated and formatted with no
  change, STANDARDS check, markdownlint, ruff check and format, `ty`,
  interrogate 100.0%, zizmor no findings). `git status` clean afterward.

**Implementation Notes**

- The scope's `AC-030` and the design now state the narrowed rule below; when
  this step was built they still described the broader rule.
- The rule as first designed applied to every record whose citations all lie in
  the window's units. On the saved answers it also failed the root and objects
  at a fixed location, which merge with every window's object at the same place
  (105 failures in the Afrikaans run alone), and the first window of a record
  cut into two windows, which the second window joins through the heading it
  holds in its context. The user chose to apply the rule only to items of arrays
  told apart by places, and to leave out of the window's own places the heading
  units another window holds in its context, through a new field
  `Window.shared_headings` that `make_windows` sets. Arrays keyed by fields are
  left out because their records join across windows by key.
- `run_projection_checks` passes as own places every place whose unit is one of
  `window.units` and not one of `window.shared_headings`, by the rule
  `_place_failures` uses for a place's unit. `shared_headings` holds the
  window's units that some window holds in its context, other than page
  furniture, which never identifies an item in the merge.
- `_required_names` lists a record's required properties for both walks.
  `_held_in_window` tells whether a record's citation property lists at least
  one place, all of them own. The empty value comes from `_empty_value`, the
  fill's rule, so a property the fill completes never fails.
- The `_FILLING` paragraph names the rule in the prompt's terms: an item of an
  array whose items are told apart by the places they cite, when every place it
  cites is in the window's units and none is in its context. The failure message
  says why the value is needed and that it may come from the window or its
  context.
- `guides/projection.md` states the `shape` rule for users, so it changes too.
  `places.py` and the guide were not in the step's affected area.

### DEV-014 — Projection prompt rules for bulleted strings and table rows

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-031, AC-032`

**Goal**

The projection prompt says lines that start with list markers fill an array of
strings one quote per line without the marker, and states the table row rule.

**Affected Area**

`projecting/prompts.py` (`_VERBATIM` or `_FILLING`; a table-row paragraph).

**Expected Outcome**

The printed prompt holds both rules: one cell per column, left to right, null
for empty, never left out; a spanning cell repeated in every column and row it
covers, header and body rows alike; a row whose only cell spans the table stays
one cell.

**Self-Check**

`uv run --locked pytest tests/pydelity/projecting`; `just lint-python`; the
projection prompt printed for a fixture window.

Run from the repository root on `e797ded` plus the uncommitted change to
`src/pydelity/projecting/prompts.py`:

- `just lint-python`: ruff and interrogate pass; `ty` reports the same 14
  diagnostics as after DEV-005, all in tests.
- `uv run --locked pytest --doctest-modules src/pydelity/projecting/prompts.py`:
  4 passed.
- `tests/pydelity/projecting`, `tests/pydelity/report` and
  `tests/pydelity/pipeline` on the scratch copy of `tests/` patched as in
  DEV-005: 64 passed, 2 failed, the same as against `e797ded`'s `src`. The two
  failures are the ones DEV-013 lists for Tester. No test pins the changed
  prompt text.
- The projector's instructions printed for `imnci`'s saved schema and document
  (`document.json` patched in memory as in DEV-011):
  - `_VERBATIM` now ends its quote rules with: "When an array of strings is
    filled from a place whose lines start with list markers, such as a table
    cell that holds a bulleted list, give each of those lines as its own quote,
    without its marker, and never the whole place as one string."
  - A new `Table rows.` paragraph follows it, before the sentence about the
    checks: one cell for every column, left to right; an empty cell is null,
    never left out; a cell whose `col_span` or `row_span` is more than 1 is
    given once on the window's line, in its first row and column, and is
    repeated in every column and row it covers, in header rows and body rows
    alike; a row whose only cell spans the whole table stays one cell.
  - The verifier's instructions hold both rules, since they hold the
    projector's.
- A window line printed for `mobayes` (`section:u-p0000-002#2`, Table 7 on page
  index 28) gives `col_span` and `row_span` on every cell, and its second header
  row has no cell for "System", which spans two rows from the first. The rule
  names those fields as the window line gives them.
- `just docs-reference` then `just lint-markdown`: no page changes. markdownlint
  passes.
- `git diff -U0 src scripts docs` grepped for process words: none.
  `PROMPT_VERSION` stays 1.

**Implementation Notes**

- The bulleted-list rule sits in `_VERBATIM`, after the rule that a quote of a
  list entry may leave out its marker, since it applies where the answer form
  offers a copy or a quote.
- The table-row paragraph is a new constant `_TABLE_ROWS`, worded from the
  projection instructions that issue 11 shows working on every `mobayes` table.
  It adds that a spanning cell is given once on the window's line, so the model
  knows where the repeats come from.
- The changed text changes every window's request text, so saved window answers
  are not reused on the next run. DEV-013's prompt change already did so.

### DEV-015 — Coverage counts table cells through copies and quotes; `partly_cited`

`Status`: `DONE` `Depends On`: `DEV-012` `Acceptance`: `AC-033, AC-034`

**Goal**

`merge_answers` also returns the covering places and the texts that cite each
place, and `coverage_sections` uses them: table units, rows and cells count only
through a copy or quote, and a covered place missing one of its words is listed
`partly_cited`.

**Affected Area**

`projecting/merging.py` (`MergedAnswers`, `merge_answers`, `coverage_sections`),
`projecting/schemas.py` (`UncitedReason`, `CoveragePlace.reason`,
`DomainCoverageFile` docstrings), `projecting/projection.py` (passes the new
fields), `report/html.py` (`_coverage_reason`).

**Expected Outcome**

A table a record cites whole, with one cell no value cites, lists that cell. A
cell cited by a quote holding half its words lists as `partly_cited` with `path`
and `window`, not also `uncited`, and none of its parts are listed. Two quotes
that split one unspaced run cover it. `report.html` gives the `partly_cited`
wording.

**Self-Check**

`uv run --locked pytest tests/pydelity/projecting tests/pydelity/report`;
`just lint-python`; `just docs-reference`; coverage built from saved or built
window answers, showing the new entries.

Run from the repository root on `e194b13` plus the uncommitted changes to
`src/pydelity/projecting/merging.py`, `validators.py`, `schemas.py`,
`projection.py`, `src/pydelity/report/html.py` and the projection guide:

- `just lint-python`: ruff passes; `ty` reports the same 14 diagnostics as after
  DEV-005, all in tests.
  `uv run --locked interrogate examples scripts src tests`: 100%.
- `uv run --locked pytest --doctest-modules` on `merging.py`, `validators.py`,
  `schemas.py` and `report/html.py`: 22 passed.
- `tests/pydelity/projecting`, `tests/pydelity/report` and
  `tests/pydelity/pipeline` on the scratch copy of `tests/` patched as in
  DEV-005: 64 passed, 2 failed, the same as against `e194b13`'s `src`. The two
  failures are the ones DEV-013 lists for Tester. No test builds a table cited
  by a record or a place cited in part, so none changed.
- Built answers over IMNCI's table `u-p0040-013`, with the table as the only
  placed unit, merged and covered with no request:
  - Each row record cites the whole table, and every cell with text is copied
    but `r7/c3`: only `u-p0040-013/r7/c3` is listed, `uncited`.
  - `r1/c1` ("AMOXICILLIN / Give 2 times daily for 5 days") quoted as
    "AMOXICILLIN\nGive 2": `r1/c1` is listed `partly_cited` with `path` and
    `window` `w1`, once, beside `r7/c3`.
  - `r0/c0` given as two quotes that split "Amoxicillin" ("…Give Amoxi" and
    "cillin for 5 days"): not listed. With only the first quote it is listed
    `partly_cited`.
- Coverage built from the saved window answers of all 18 saved runs (windows
  rebuilt as in DEV-012), `e194b13` against this change. No place the old
  coverage listed is lost or changes reason. New entries:

  | Run                             | Before | After | `uncited` table places | `partly_cited` |
  | ------------------------------- | -----: | ----: | ---------------------: | -------------: |
  | `afrikaans_math_grade_1_term_1` |     77 |   552 |                     91 |            413 |
  | `caps_english_hl_grade_3_fs`    |      0 |   136 |                     49 |             87 |
  | `caps_english_hl_grade_3_fs_v2` |      0 |   136 |                     49 |             87 |
  | `gpf_math`                      |      2 |   800 |                    707 |             91 |
  | `gpf_reading`                   |      0 |   680 |                    422 |            258 |
  | Pulaar teacher's guide          |      3 |   447 |                      0 |            444 |
  | `imnci`                         |      4 |     5 |                      0 |              1 |
  | `irs_form_1040a_1965_scan`      |     27 |    39 |                      0 |             12 |
  | `irs_pub1_arabic`               |      0 |    10 |                      0 |             10 |
  | `irs_pub1_chinese_simplified`   |      0 |    10 |                      0 |             10 |
  | `math_wolof_OA_fixed`           |     12 |    88 |                     24 |             64 |
  | `mobayes`                       |      0 |    53 |                      0 |             53 |

  The other six runs list nothing before or after.

- The issue report's checks on those saved answers:
  - Wolof: the header rows of all 24 palier tables are listed `uncited`, the 12
    geometry and measurement ones included.
  - 1040A: the checkbox labels the `form` and `exemptions` records cite, such as
    "c. Married filing separately…" and "Yourself 65 or over", are listed
    `partly_cited`; the "Reimbursed Expenses" sentence is among them.
  - Afrikaans page 252: the two worksheet cells are not listed. Each question
    record cites its row, and its `printed_content` string restates every prompt
    ("agter die heining? / behind the fence?", …), so each of the cells' words
    is in a value that cites them. The words rule is met; a page heading and the
    "Naam | Name" and "Datum | Date" labels on that page are listed
    `partly_cited`.
- The table places newly `uncited` are header rows, grade-number rows, "x" and
  "✓" marks and spanning "TERM 1" rows that the answers turned into keys,
  booleans or nothing.
- Most `partly_cited` entries miss only punctuation, not words. Counted again
  with words that hold no letter or number left out (`|`, `:`, `•`, `>`, dot
  leaders), then also comparing only letters and numbers (so "Rhodes," matches
  an answer's "Rhodes" and "1:" a "1"):

  | Run                             | As designed | No-letter words left out | Letters and numbers only |
  | ------------------------------- | ----------: | -----------------------: | -----------------------: |
  | `afrikaans_math_grade_1_term_1` |         413 |                      320 |                      308 |
  | `caps_english_hl_grade_3_fs_v2` |          87 |                       43 |                       43 |
  | `gpf_math`                      |          91 |                        1 |                        1 |
  | `gpf_reading`                   |         258 |                      238 |                        1 |
  | Pulaar teacher's guide          |         444 |                      149 |                      131 |
  | `irs_pub1_arabic`               |          10 |                       10 |                        0 |
  | `math_wolof_OA_fixed`           |          64 |                       44 |                        0 |
  | `mobayes`                       |          53 |                       53 |                       16 |

  What stays under the narrowest count is printed labels the answers drop or
  turn into numbers: "Semaine", "Jour", "Leçon" in the Pulaar running heads,
  "WEEK", "DAG", "DAY" in Afrikaans, "Time:" and "Minimum" in CAPS, "Dr:" and
  "Pt:" in MoBayes, and the 1040A checkbox labels.

- The user chose to compare letters and numbers only. `comparison_words` now
  keeps only each word's letters, marks and numbers (Unicode categories `L`,
  `M`, `N`) and leaves out a word with none, and coverage joins the citing
  texts' words the same way. Rerun on the same change:
  - The built cases above give the same lists.
  - Coverage from the 18 saved runs: each run lists exactly the "Letters and
    numbers only" count above beside its unchanged `uncited` and `left_out`
    places, and still no place the old coverage listed is lost. Wolof lists its
    24 header rows and nothing cited in part; `imnci`, `irs_pub1_arabic` and
    `irs_pub1_chinese_simplified` list nothing new; 1040A still lists its 12
    checkbox labels.
  - `tests/pydelity/projecting`, `tests/pydelity/report` and
    `tests/pydelity/pipeline` on the patched copy: 64 passed, 2 failed, as
    before. `merging.py` and `validators.py` doctests: 13 passed.

- `just docs-reference` then `just lint-markdown`:
  `reference/domain-coverage-json.md` changes (the file and `sections[]`
  docstrings); markdownlint passes.
- `git diff -U0` grepped for process words: none. `schema_version` stays as it
  was.

**Implementation Notes**

- The design (commit `0096800`) now records the two choices below, the
  `MergedAnswers` fields and the letters-marks-and-numbers word rule; when this
  step was built it still described keeping `cited` and comparing in
  `comparison_form`. During recovery frame 1, `MergedAnswers`,
  `coverage_sections` and `comparison_words` were read against its Coverage
  section and Interfaces and match, with no change to `src` since `f719a2c`.
- `MergedAnswers.cited` is replaced by `covering` and `texts`, not kept beside
  them as the first design's Interfaces section said. Nothing read `cited` once
  `coverage_sections` took `covering`, so keeping it would leave a field no code
  reads.
- `texts` holds each string and number of `value` as text, in pre-order, with
  the places that cite it (`_value_citations`). Numbers are written as
  `json.dumps` gives them; booleans and nulls hold no text.
- `comparison_words` (`projecting/validators.py`) gives a text's words for the
  rule: each line's list marker dropped, split at whitespace, each word cut to
  its letters, marks and numbers, words with none left out. It sits beside
  `comparison_form`. Marks are kept with letters so scripts whose vowel signs
  are marks keep them.
- The first design compared each word in `comparison_form`, punctuation
  included. The user chose letters and numbers only after the saved-run counts
  above, so `_Coverage.forms` holds each text's words joined, and the module
  docstring, `DomainCoverageFile` and the projection guide say how words are
  compared.
- `coverage_sections` takes `covering`, `markers` and `texts` in place of
  `cited`, so it has seven inputs; its `noqa: PLR0913` names why.
- `report/html.py` adds `partly_cited` to `_UNCITED_REASONS` beside
  `_coverage_reason`, since the projection section counts listed places by
  reason. Without it every report with a place cited in part failed.
- The projection guide's coverage section now states the table rule, the words
  rule and the five reasons.

### DEV-016 — Projection issue `section_uncited`

`Status`: `DONE` `Depends On`: `DEV-015` `Acceptance`: `AC-035`

**Goal**

`_write_outputs` builds the coverage sections before `domain.json` and adds one
`section_uncited` issue per section listing a place whose reason is not
`left_out`.

**Affected Area**

`review.py` (`ProjectionIssueName`, `ReviewIssue.details` docstring),
`projecting/projection.py` (`_write_outputs`),
`scripts/generate_reference_docs.py` (hand-written entry).

**Expected Outcome**

Each issue has `step` `projection`, `details` `unit` (null before the first
heading), `heading_path`, `places` and `pages`, `page_index` the first page of
its first listed place, and a message naming the section by its heading path or
the text before the first heading. Nothing is sent back. A re-merge from saved
window answers writes them with no request.

**Self-Check**

`uv run --locked pytest tests/pydelity/projecting tests/pydelity/pipeline`;
`just lint-python`; `just docs-reference`; a projection re-merge on built
answers showing the issue in `domain.json`.

Run from the repository root on `e194b13` plus the uncommitted DEV-015 and
DEV-016 changes. The user approved the name `section_uncited`.

- `just lint-python`: ruff passes; `ty` reports the same 14 diagnostics as after
  DEV-005, all in tests.
  `uv run --locked interrogate examples scripts src tests`: 100%.
- `uv run --locked pytest --doctest-modules` on `utils/text.py`,
  `projecting/projection.py`, `proposing/domain_schema.py` and `review.py`: 3
  passed.
- `tests/pydelity/projecting`, `report`, `pipeline`, `proposing` and `utils` on
  the scratch copy of `tests/` patched as in DEV-005: 84 passed, 32 failed;
  against `e194b13`'s `src`, 113 passed, 3 failed (the DEV-013 pair and the
  DEV-011 test). With only the `_section_uncited` call taken out of a scratch
  copy of this `src`, the result is the same 3 failures. So the 29 new failures
  come only from the new issues: each of those tests pins projection's issue
  list (`domain.issues == []`, an exact list of names or messages, one issue
  unpacked) or its count in `report.html` or `run.json`. For Tester:
  - `test_projection.py`:
    `test_a_failing_answer_is_sent_back_and_kept_with_its_failures_listed`,
    `test_a_heading_copied_into_each_record_holding_its_list_passes_and_cites_it`,
    `test_a_kept_proposal_with_an_unknown_type_name_is_filled_without_an_error`,
    `test_a_null_from_one_window_gives_way_to_a_value_from_the_other`,
    `test_a_nullable_record_with_a_wrong_value_is_resolved_and_listed_where_it_fails`,
    `test_a_quote_may_be_a_list_marker_or_a_leading_number_with_or_without_the_rest`,
    `test_a_record_under_any_of_is_labeled_with_the_kind_whose_required_fields_it_has`,
    `test_a_schema_with_recursion_and_any_of_is_filled_and_left_unchanged` (both
    providers),
    `test_a_value_at_another_node_than_its_unit_s_is_kept_where_the_answer_puts_it`,
    `test_a_value_copied_from_a_page_tab_cites_it_and_records_citing_a_tab_stay_apart`,
    `test_a_window_holding_marks_printed_at_its_page_s_end_follows_the_earlier_section`,
    `test_a_window_inside_keyed_records_gives_their_key_and_not_their_required_fields`,
    `test_answers_for_one_grade_merge_and_rows_of_one_table_keep_the_answer_s_order`,
    `test_every_property_of_an_open_record_is_checked_and_resolved`,
    `test_every_record_gets_the_empty_values_of_the_required_properties_no_answer_gave`,
    `test_furniture_placed_by_its_own_entry_is_sent_once_and_is_context_on_its_pages`,
    `test_items_follow_the_units_they_start_in_and_not_a_heading_cited_from_context`,
    `test_items_keyed_by_position_join_only_by_places_no_other_item_of_their_answer_has`,
    `test_items_of_two_record_kinds_from_both_windows_are_merged_in_reading_order`,
    `test_lists_of_values_from_several_windows_are_combined_in_reading_order`,
    `test_records_one_answer_gives_with_one_key_stay_two_and_a_later_one_joins_the_first`,
    `test_records_without_an_object_type_get_citations_and_their_copies_resolve`,
    `test_steps_keyed_by_name_in_one_window_and_by_position_in_another_are_kept_apart`,
    `test_steps_of_a_record_whose_kinds_key_them_differently_are_told_apart_by_places`,
    `test_the_verifier_s_correction_is_kept_only_when_it_passes_every_check`,
    `test_windows_that_fill_nothing_are_listed_and_the_domain_is_the_root_s_empty_value`.
  - `report/test_html.py::test_report_shows_projection_s_domain_coverage_and_review_issues`.
  - `pipeline/test_runner.py::test_run_json_records_each_step_its_pages_cost_and_review_issues`.
- A scratch test on the scratch copy, with the `grades_pdf` fixture and the
  answers of
  `test_project_fills_the_schema_without_pausing_and_load_drops_a_stale_domain`:
  `project` writes two `section_uncited` issues in `domain.json`, for "Grades"
  (`u-p0000-001` and the header row `u-p0000-002/r0`, `uncited`, page index 0)
  and "Notes" (`u-p0001-001` `uncited`, `u-p0001-002` `partly_cited`, page index
  1), one for each coverage section with a place not left out. After
  `domain.json` and `domain_coverage.json` are deleted, `project` again sends no
  request and writes the same two issues.
- Built coverage sections passed to `_section_uncited`: a section listing only a
  `left_out` place gets no issue; a mixed section's issue leaves the `left_out`
  place out of `places` and `pages` and takes `page_index` from its first listed
  place; the text before the first heading gets `unit` `None`, an empty
  `heading_path` and the message "…lists 1 place of the text before the first
  heading on page 1…".
- Issues the saved runs would get, from coverage rebuilt as in DEV-015:
  Afrikaans 151, Pulaar teacher's guide 128, `gpf_math` 31, Wolof 24,
  `gpf_reading` 13, both CAPS runs 6, 1040A 3, MoBayes 1, `imnci` 0 (its one
  section lists only `left_out` places). Most Afrikaans and Pulaar sections are
  listed for running-head labels ("WEEK", "DAG"; "Semaine", "Jour", "Leçon")
  their records cite but do not give.
- `just docs-reference` then `just lint-markdown`: `projection-checks.md` gains
  the `section_uncited` entry, every page that lists `ReviewIssue` gains the
  name and its `details`, and `domain-json.md` the `issues` docstring;
  markdownlint passes.
- `git diff -U0` grepped for process words: none. `schema_version` values stay
  as they were.

**Implementation Notes**

- `_section_uncited` (`projecting/projection.py`) builds the issues from the
  coverage sections; `_write_outputs` builds the sections once, before
  `domain.json`, and writes the same ones to `domain_coverage.json`. The issues
  follow `merged.issues` in `domain.json`'s `issues`.
- `details.places` and `details.pages` hold only the places not left out, since
  those are the ones the issue is about. The message gives their count.
- The message names the files: "section_uncited: domain_coverage.json lists N
  places of the section 'A > B' on pages … that domain.json cites in part or not
  at all". A section whose heading path is empty is named by its unit, as
  `section_left_out` does.
- `_page_span` moved from `proposing/domain_schema.py` to `utils/text.py` as
  `page_span`, so both issues say their pages the same way.
- `report.html` shows the issue's `places` as links, as for `window_uncited`;
  only `_projection_place`'s docstring changed.
- The guides say a `section_uncited` issue has a page (`outputs.md`) and show
  one for the tax form's dependents' section (`projection.md`).

### DEV-018 — Every check failure says whether it is strict

`Status`: `DONE` `Depends On`:
`DEV-006, DEV-007, DEV-008, DEV-009, DEV-011, DEV-013, DEV-016` `Acceptance`:
`AC-039, AC-041`

**Goal**

`CheckFailure` gains the required fields `strict` and `left_because`, and
`ReviewIssue` gains the required field `left_because`. Each failure gets its
`strict` value where it is made, and every review issue carries `left_because`.
No answer is kept or sent back differently yet.

**Affected Area**

`review.py` (the two models and their docstrings); each step's `_failure` helper
in `surveying`, `extracting`, `verifying`, `assembling`, `translating`,
`proposing` and `projecting` `validators.py`, with the helpers that return
problems as strings (such as `_table_problems`) or projection's `Problem`
carrying strictness; the NaN failures in `projecting/llm.py` and
`proposing/llm.py`; every review-issue builder (`extracting/extraction.py`,
`extracting/validators.py`, `verifying/validators.py`, `assembling/assembly.py`,
`assembling/chains.py`, `translating/translation.py`,
`proposing/domain_schema.py`, `projecting/projection.py`,
`projecting/merging.py`, `surveying/survey.py`, `surveying/validators.py`,
`review.py`).

**Expected Outcome**

`strict` is false for every hint difference and for exactly the failures in the
design's table: in page extraction a table with no text in any cell, a one-cell
row holding a heading and list lines, two items with the same box, an item or
container outside its container, and a caption whose `caption_of` is null or
empty; in page breaks a `continue_entry` into a marked entry, a repeated header
row matching no earlier row, repeated text matching nothing on the earlier page,
and a continuation marker not in its text; in the domain schema an enum value
not printed and a record type no entry reaches; in projection a record that
lacks a key field or a window-own required property. Every other check failure,
the NaN failures included, is strict. `left_because` is null on every failure
and review issue. A builder that makes a review issue from a check failure
copies the failure's `left_because`; every other builder sets null.

**Self-Check**

`just lint-python`; `just docs-reference` (the review models' reference
entries); `uv run --locked pytest tests/pydelity`, where the failures expected
are tests that build `CheckFailure` or `ReviewIssue` without the new fields,
listed for Tester; each step's `run_checks` on built answers, printing each
failure's check and `strict`.

Run from the repository root on `fd792bb` plus the uncommitted DEV-018 changes.
The user approved the names `CheckFailure.strict` and `left_because` with the
values `model_kept` and `retries_ran_out`.

- `just lint-python`: ruff check and format pass. `ty` reports 32 diagnostics:
  the 14 from before, all in tests, and 18 new ones, each a `CheckFailure(...)`
  in `tests/pydelity/verifying/test_validators.py` built without `left_because`
  and `strict`. `uv run --locked interrogate examples scripts src tests`: 100%.
- `uv run --locked pytest --doctest-modules` on `review.py` and every step's
  `validators.py`: 36 passed.
- `tests/pydelity` on a scratch copy of `tests/` patched as in DEV-005: 461
  passed, 89 failed; against `fd792bb`'s `src`, 463 passed, 87 failed (the
  failures earlier steps recorded). The 2 new failures build `CheckFailure`
  without the new fields. For Tester, every test that builds `CheckFailure` or
  `ReviewIssue` without them (all build `CheckFailure`, all in
  `tests/pydelity/verifying/test_validators.py`):
  - failing only from this step:
    `test_only_one_verdict_continuing_is_the_one_difference` and
    `test_a_pair_with_different_joins_differs_in_the_join_alone` (both
    `verdicts_differ`, `strict` false);
  - already failing on `fd792bb` because the `page_file` fixture lacks
    `crop_margin_pt` (recorded in DEV-003), and failing from this step too once
    that is fixed: `test_a_join_that_breaks_its_rules_fails_the_joins_check`,
    `test_a_new_entry_into_text_and_a_repeat_text_join_fail_the_joins_check`,
    `test_a_piece_that_ends_in_page_furniture_fails_the_furniture_check`,
    `test_header_rows_that_do_not_repeat_the_earlier_header_fail_header_rows`,
    `test_a_repeated_item_the_earlier_page_did_not_print_fails_repeats`,
    `test_repeat_cells_with_no_text_or_another_text_fail_the_repeats_check`,
    `test_a_continuing_cell_repeat_with_no_text_or_another_text_fails_repeats`,
    `test_a_marker_its_table_cell_does_not_hold_fails_the_markers_check`,
    `test_an_unknown_item_an_entry_of_another_item_and_a_container_fail_ids`,
    `test_an_id_named_as_a_continuing_container_and_a_box_in_two_forms_fails_duplicates`
    and
    `test_a_piece_that_starts_with_a_start_marker_is_a_hint_difference_only`.
    Their expected `header_rows`, `markers`, `start_markers` failures, and the
    `repeats` failures for text that matches nothing, are not strict; a `repeat`
    cell with no text, and every other failure there, is strict.
- Built answers, no request, printing each failure's check and `strict`:
  - page extraction (`run_checks` and `compare_with_hints`): not strict for a
    table with no text in any cell, a one-cell row holding a heading and list
    lines, two items with the same box, an item outside its container, a caption
    with `caption_of` `[]`, and the `reading_order` hint difference; strict for
    `header_rows` out of range, a box off the page, an unknown container and a
    caption naming a ref the page lacks.
  - page breaks (the scenarios of the page-break validator tests, with the
    fixture given `crop_margin_pt`): not strict for an unmatched repeated header
    row, a repeated item matching nothing, a `repeat` cell and a continuing cell
    whose text matches nothing, a marker its cell does not hold, a
    `continue_entry` into an entry marked `1.`, a `verdicts_differ` difference
    and a `start_markers` difference; strict for a `repeat` cell or continuing
    cell with no text, a `repeat` text join on `continue_entry`, and the code
    and `new_entry` join failures.
  - domain schema (the 1040A run's kept proposal, changed): not strict for an
    enum value not printed and two record types no entry reaches; strict for an
    unknown keyword.
  - projection (`walk_answer` on a built answer): not strict for a record
    lacking its key field and one lacking a window-own required property; strict
    for a wrong type.
  - The survey, assembly and translation have only strict failures and their
    hints are not strict; their tests pass unchanged on the scratch copy.
- Saved runs, patched in memory (failures and issues given the new fields,
  `caption_of` as a list, `crop_margin_pt` and `spelling_guide`): page-break
  checks on every saved verdict find 2 failures, both a `continue_entry` into a
  marked entry in `irs_w9_instructions`, not strict. The schema checks on the 25
  saved proposals find none. Projection's checks on 204 saved window answers
  (windows rebuilt as in DEV-012) find 35 failures, all `shape` failures for a
  window-own required property, not strict.
- `just docs-reference` then `just lint-markdown`: the 8 reference pages that
  list `CheckFailure` or `ReviewIssue` gain `left_because`, and those with
  `CheckFailure` gain `strict`; markdownlint passes.
- `git diff -U0` grepped for process words: none. Every `PROMPT_VERSION`,
  `PROBE_VERSION` and `schema_version` stays as it was.

**Implementation Notes**

- `review.py` adds the type alias `LeftBecause` for the two marks. Every
  `CheckFailure` and `ReviewIssue` is built with `left_because=None`, except the
  builders that turn a check failure into a review issue (each step's
  `_review_issue` or `_issue`, and the outline, plain-version, translation,
  schema and projection check issues), which copy the failure's.
- Each step's `_failure` takes `strict`, true by default, and each hint passes
  false. Assembly's and translation's `_failure` set it true, since all their
  failures are strict, and so do the NaN failures.
- Page extraction: `_table_problems` and `_item_content_problems` return
  `_Problem` (message and `strict`). `check_captions` sets `strict` from whether
  `caption_of` names anything, since `_caption_problems` then gives that problem
  alone.
- Page breaks: `_difference` sets `strict` false, since a difference between two
  verdicts never goes back to a model, as for a hint. A `repeat` cell or a
  continuing cell with no text stays strict; only text that matches nothing is
  not.
- Projection: `_Walk.fail` and `Problem` carry `strict`. In
  `_required_problems`, the key-field and window-own problems are not strict. A
  record checked only inside an `anyOf` trial adds to the strict "fits none of
  the anyOf choices" failure.

### DEV-019 — The retry rule in page extraction

`Status`: `DONE` `Depends On`: `DEV-018` `Acceptance`:
`AC-038, AC-039, AC-040, AC-041, AC-042`

**Goal**

`utils/check_retries.py` holds the retry rule: one object per agent run that,
given an answer's failures by check and whether this is the last attempt,
returns the failures to send back, or none when the answer is accepted or kept.
It remembers the failures of the last answer the checks ran on, marks a kept
answer's failures, and writes the two message groups. Page extraction's
extractor and verifier use it.

**Affected Area**

`utils/check_retries.py` (new), `extracting/agents.py` (both output validators
and their log lines), `extracting/llm.py` (a rule object per run; the kept
answer's and the correction's failures come from it with their marks),
`extracting/validators.py` (`retry_message` takes only the failures to send back
and uses the groups, with "the page" as what the model sees).

**Expected Outcome**

With retries left, an answer whose failures are all non-strict, each with the
same check, `page_index` and `details` as a failure on the answer before, is
kept with no further request, its failures marked `model_kept`. A new failure,
or any strict one, sends the answer back while retries remain. On the last
attempt the answer is kept: repeated non-strict failures `model_kept`, every
other failure `retries_ran_out`. A response that fails the answer format between
two answers changes nothing in the comparison. The message lists the strict
failures first, then the new ones, each group in check order, telling the model
to fix what is a mistake and give the same answer again where the page shows it
is right; a repeated non-strict failure is not listed again. The verifier's
correction follows the same rule and keeps its opening line; a kept correction
that fails a check is not applied, and its recorded failures carry the marks.
The page file's checks and review issues show the marks. Each answer's log line
says whether it passed, was kept as the model gave it, was kept with no retries
left, or was sent back.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting tests/pydelity/utils`;
`just lint-python`; a script that runs the extraction agent on a fixture page
with a stand-in model (no provider request) giving a non-strict failure twice,
then a strict one on every attempt, printing the requests made, each message
sent back and the kept failures' marks.

Run from the repository root on `1eedb5b` plus the uncommitted DEV-019 changes.
The user approved the module name `src/pydelity/utils/check_retries.py`.

- `just lint-python`: ruff check and format pass. `ty` reports 32 diagnostics,
  the same 32 as after DEV-018, all in tests.
  `uv run --locked interrogate examples scripts src tests`: 100%.
- `uv run --locked pytest --doctest-modules` on `utils/check_retries.py`,
  `review.py` and extraction's `agents.py`, `llm.py` and `validators.py`: 9
  passed.
- `tests/pydelity/extracting` and `tests/pydelity/utils` on a scratch copy of
  `tests/` patched as in DEV-005: 54 passed, 17 failed, the same 17 as against
  `1eedb5b`'s `src` (the failures earlier steps recorded). The whole patched
  `tests/` gives 461 passed, 96 failed on both, with the same failures; the 7
  beyond DEV-018's count are `tests/examples/test_walkthrough.py`, which needs
  the repository's `examples/` folder that the scratch copy lacks. No test fails
  from this step. The tests that read extraction's retry messages
  (`test_an_answer_failing_a_check_is_sent_back_then_kept_with_its_failure_listed`,
  `test_the_verifier_s_verdict_decides_the_kept_answer_and_its_issues` and
  `test_text_hints_are_skipped_when_the_text_layer_cannot_be_compared`) look for
  a strict `labels` failure in each message, which still holds.
- `pydelity.run` on one page of the tests' text PDF against the stand-in
  provider (`mock_providers`, real providers closed off by the tests' autouse
  fixture), `check_retries` 2 unless given:
  - the same answer twice, `t0` and `t1` sharing a box: 2 requests; the message
    holds the box failure in the second group; the kept failure and its review
    issue are `model_kept`; log "keeping it as the model gave it".
  - a label not in the profile on every answer: 3 requests; both messages hold
    it in the first group; `retries_ran_out`; log "no retries are left".
  - the box answer, a response that is not an answer, the box answer again: with
    `check_retries` 3 the third answer is kept as the model gave it, compared
    with the first; with 2 it is the last attempt and still marked `model_kept`.
  - the box answer, then the box failure plus a caption with `caption_of` `[]`,
    twice: the second message lists only the caption failure; both kept failures
    are `model_kept`.
  - the label and box failures on every answer: the first message has both
    groups, the second only the label failure; on the kept answer the label
    failure is `retries_ran_out` and the box failure `model_kept`.
  - a passing extraction and a verifier whose correction gives the box failure
    twice: 2 verifier requests, the message opens "Your corrected extraction
    does not pass every check. Give the whole verdict again." and holds the
    second group; the correction is not applied and its recorded failure is
    `model_kept`. Each answer's log line names one of the four outcomes.
- `just docs-reference` then `just lint-markdown`: no reference page changes;
  markdownlint passes.
- `git diff -U0` grepped for process words: none. Every `PROMPT_VERSION`,
  `PROBE_VERSION` and `schema_version` stays as it was.

**Implementation Notes**

- `utils/check_retries.py` holds `RetryRule`, generic in the step's check names.
  `judge(failures, last_attempt=...)` returns a `Ruling`: an `Outcome`
  (`accepted`, `model_kept`, `retries_ran_out`, `sent_back`) and the failures to
  send back, by check. `kept` gives the kept answer's failures with their marks.
  `failure_groups(failures, shown=...)` writes the two groups, so each step's
  `retry_message` and verifier message add only their opening line.
- On the last attempt, the outcome is `retries_ran_out` even when every failure
  repeats; the marks still say `model_kept` for each repeated non-strict one.
- `ask_extractor` and `ask_verifier` read the kept failures from the rule
  instead of running the checks again. The extraction `agents.py` module
  docstring and the line in extraction's `validators.py` module docstring that
  said a failing answer is sent back already state the rule, so DEV-021 has
  those two left only for naming the non-strict failures.
- Messages of non-strict failures still end in their fix, such as "give each
  item its own box", under the group's opening that asks the model to check each
  one against the page.

### DEV-020 — The retry rule in the other six steps

`Status`: `DONE` `Depends On`: `DEV-019` `Acceptance`:
`AC-038, AC-039, AC-040, AC-041, AC-042`

**Goal**

Every other agent whose answers the checks run on uses the rule: the survey
agent and its verifier, the page-break agent (judge, verifier and assembly's
arbiter), assembly's chain, window, outline and plain-version agents and the
shared verifier that assembly, translation and the schema use, the translation
agent, the schema proposer and mapper, and the projector and its verifier.

**Affected Area**

`agents.py`, `llm.py` and `validators.py` in `surveying`, `verifying`,
`assembling`, `translating`, `proposing` and `projecting`; the callers that
record a kept answer's failures (`surveying/survey.py`,
`verifying/verification.py`, `assembling/assembly.py`,
`translating/translation.py`); `projecting/prompts.py` (`_CHECKED`). Approved by
the user beyond the design: the line in the extraction, page-break and schema
prompts and in the assembly, schema and projection verifier prompts that says
the model will be told what to fix.

**Expected Outcome**

Each run starts with a new rule object, including another page, break, chain,
batch or window and the text-form request after a context-window error. A
projector or proposer answer holding NaN or an infinity is sent back as today
and never compared. Survey, translation, outline, plain-version and chain
answers have only strict failures, so they still go back until retries run out,
with the new message. A page-break verdict that repeats a join into a marked
entry, or a projection window that repeats a missing window-own required
property, is kept and marked `model_kept`. Projection's `sent_back` failures
keep `left_because` null. Every `retry_message` and verifier message uses the
groups with the step's word for what the model sees, and `_CHECKED` says the
model is told what the checks found. Review issues from every step carry the
marks.

**Self-Check**

`uv run --locked pytest tests/pydelity/surveying tests/pydelity/verifying tests/pydelity/assembling tests/pydelity/translating tests/pydelity/proposing tests/pydelity/projecting`;
`just lint-python`; the stand-in-model script for a page-break verdict and a
projection window kept by the model, and a survey answer that still goes back
until retries run out.

Run from the repository root on `f48ef3b` plus the uncommitted DEV-020 changes.

- `just lint-python`: ruff check and format pass. `ty` reports 32 diagnostics,
  the same 32 as after DEV-019, all in tests.
  `uv run --locked interrogate examples scripts src tests`: 100%.
- `uv run --locked pytest --doctest-modules` on every changed module: 40 passed.
- The whole `tests/` on a scratch copy patched as in DEV-005: 459 passed, 98
  failed, against 461 passed, 96 failed with `f48ef3b`'s `src`. The two new
  failures need updating, since each checks text this step changes on purpose:
  - `tests/pydelity/surveying/test_survey.py::test_the_verifier_s_verdict_decides_the_kept_answer_and_its_issues[correction_kept]`
    looks for the whole survey `retry_message`, opening line included, in the
    verifier's message. The verifier message now has its own opening line before
    the groups, as the design asks.
  - `tests/pydelity/extracting/test_extraction.py::test_page_prompts_give_what_the_pdf_and_the_survey_say_as_hints`
    checks that the page prompt ends with "you will be told what to fix if a
    check fails." It now ends with "you will be told what the checks found if
    one fails."
- `pydelity.run` on the tests' text PDF against the stand-in provider
  (`mock_providers`), with a region label not in the profile on every survey
  answer and `check_retries` 2: 3 survey requests; both messages open "Your
  answer is not yet well formed and complete." and hold the label failure in the
  first group; the kept failure is strict, `retries_ran_out`, after 3 attempts,
  and so is its review issue.
- A script that runs agents on a stand-in model (`FunctionModel`, no provider
  request), printing the requests made, each message sent back and the kept
  failures' marks:
  - the page-break judge on the tests' code and list pages, giving a
    `continue_entry` into `p0006-002.1`, which has its own marker `1.`, twice: 2
    requests; the message holds the joins failure in the second group; the kept
    failure is `model_kept`; the log says the verdict was given again after the
    model was told about it.
  - the same verdict with `text_join` `repeat`: 3 requests; the first message
    has both groups, the second only the strict `repeat` failure; on the kept
    verdict the `repeat` failure is `retries_ran_out` and the marked-entry one
    `model_kept`.
  - the projector on window `section:u-p0026-002#2`, rebuilt from the saved
    outputs patched in memory, giving its saved answer twice, which lacks a
    required `assessment_heading` in 17 records whose places are all in the
    window: 2 requests; the message holds the 17 in the second group; each kept
    failure is `model_kept`; the `sent_back` record of attempt 1 has
    `left_because` null on each.
  - the projection verifier giving that answer as its correction twice: 2
    requests; the message opens "Your correction does not pass every check. Give
    the whole verdict again." and holds the second group; the log says the
    correction is not applied.
  - one page-break agent and its rule run twice for the marked-entry verdict: 2
    requests in each run, so the second run's first verdict goes back again.
- `just docs-reference` then `just lint-markdown`: no reference page changes;
  markdownlint passes.
- `git diff -U0` grepped for process words: none. Every `PROMPT_VERSION`,
  `PROBE_VERSION` and `schema_version` stays as it was. Saved answers are
  matched on the prompt version, so the prompt lines changed here do not stop a
  run from reusing them.

**Implementation Notes**

- `RetryRule.decide(failures, kept=..., run=..., subject=...)` judges an answer
  and writes its log line, so each step's output validator only raises
  `ModelRetry` with its own message when the outcome is `sent_back`. It starts
  the rule again when the run ID changes, so one rule per ask function covers
  the retry after an uploaded PDF is lost and the text-form request after a
  context-window error.
- A step that runs the checks again on a kept answer loaded from a saved answer
  file has no rule object. `mark_kept(failures, saved=...)` takes each failure's
  mark from the answer file's saved checks, matched by the same-failure test,
  else `retries_ran_out`. Assembly's plain, outline, decision and chain answers,
  translation's batches and plain versions, the schema's proposal and mapping,
  and projection's window answers use it. The survey and a chain joined from
  windows pass no saved checks, since every failure there is strict.
- `verifying/verification.py` needed no change. It records the failures that
  `ask_model` returns, which now come from the rule, and a `no_content` verdict
  has no pieces, so its checks pass.
- A verifier's correction failures are empty when it gives no correction and
  otherwise the rule's kept failures. Each `create_verifier_agent` takes the
  step's word for what the model sees.
- The group openings now say "even where your answer matches {shown}" and "Where
  your answer matches {shown}, give that part of your answer again as it was",
  since "whatever the two pages shows" read wrongly. Extraction's messages
  change with them. No test pins those words.
- The extraction, page-break and schema prompts and the assembly, schema and
  projection verifier prompts now say the model will be told what the checks
  found if one fails, as `_CHECKED` does, since a non-strict failure is not
  always a mistake to fix. The survey and translation prompts keep "told what to
  fix", since every failure there is strict.

### DEV-021 — The rule shows in the report and the reference pages

`Status`: `DONE` `Depends On`: `DEV-020` `Acceptance`: `AC-038, AC-039, AC-041`

**Goal**

`report.html` shows the mark beside each review issue that has one, and the
generated reference pages state the rule and name the failures that are not
strict.

**Affected Area**

`report/html.py`; `scripts/generate_reference_docs.py` (each check page's
intro); `config/schemas.py` (each `check_retries` docstring); the checks with
non-strict failures in `extracting`, `verifying`, `proposing` and `projecting`
`validators.py` (their docstrings); every `<step>/agents.py` module docstring.

**Expected Outcome**

A review issue marked `model_kept` or `retries_ran_out` shows a short label for
the mark in `report.html`; one with no mark shows none. `just docs-reference`
gives check pages whose intro states when a sent-back answer is kept, check
entries that name their non-strict failures, and configuration entries for each
`check_retries` that state the rule.

**Self-Check**

`just lint-python`; `just docs-reference` and `git diff --stat docs/`;
`uv run --locked pytest tests/pydelity/report`; `report.html` written from a
built run folder holding a marked review issue, with no request.

Run from the repository root on `45f9e26` plus the uncommitted DEV-021 changes.
The user approved the labels "kept as the model gave it" for `model_kept` and
"kept with no retries left" for `retries_ran_out`.

- `just lint-python`: ruff check and format pass. `ty` reports 32 diagnostics,
  the same 32 as after DEV-020, all in tests.
  `uv run --locked interrogate examples scripts src tests`: 100%.
- `uv run --locked pytest --doctest-modules` on every changed module: 45 passed.
- The whole `tests/` on a scratch copy patched as in DEV-005: 459 passed, 98
  failed, the same 98 as with `45f9e26`'s `src`. `tests/pydelity/report` alone
  gives 13 passed, 1 failed:
  `test_report_shows_projection_s_domain_coverage_and_review_issues`, which also
  fails on `45f9e26`. No test fails from this step.
- `pydelity.run` on one page of the tests' text PDF against the stand-in
  provider (`mock_providers`), each answer giving a label not in the profile and
  two items with one box: 3 extraction requests. The `labels` issue is
  `retries_ran_out` and the `boxes` issue `model_kept`. In the run's
  `report.html`, each shows its label after its message, in the page's item list
  and in the review table, 2 times each. The `text_outside_box` hint issue, with
  no mark, shows none.
- `just docs-reference` then `just lint-markdown`: 8 reference pages change.
  Each of the 7 check pages' intros states the rule, and the extraction,
  page-break, schema and projection pages name each check's non-strict failures
  in its entry: `content`, `boxes`, `containers` and `captions`; `joins`,
  `header_rows`, `repeats` and `markers`; `enums` and `reach`; `shape`.
  `configuration.md` gives each `check_retries` the rule. markdownlint passes.
- `git diff -U0` grepped for process words: none. Every `PROMPT_VERSION`,
  `PROBE_VERSION` and `schema_version` stays as it was.

**Implementation Notes**

- `report/html.py`: `_issue_text` gives an issue's message followed by its
  mark's label in parentheses, and every place that shows an issue uses it.
- `scripts/generate_reference_docs.py`: `_retry_rule` writes the rule's
  sentences for a check page's intro, given the step's `check_retries` setting,
  what the model gives and what it is shown. With nothing shown, it says every
  failure of the step is strict, for the survey, assembly and translation pages.
  The assembly page's paragraph on decisions points to the page-break page for
  their rule, since a decision's page-break failures can be non-strict.
- `config/schemas.py`: assembly's `check_retries` says a decision can be kept
  sooner, since the arbiter and the decision's verifier use assembly's settings.
- Each check docstring names its non-strict failures in a closing paragraph, so
  the check pages show it. Projection's goes in the `shape` bullet of
  `projecting/validators.py`'s module docstring, which the projection page
  shows.
- The agents' module docstrings already stated the rule after DEV-019 and
  DEV-020. This step drops the colon after "is JSON" in the proposing and
  projecting ones and uses "the answer given at the last allowed attempt" in all
  of them.

### DEV-022 — Guide rules only with guide lines; every printed symbol written

`Status`: `DONE` `Depends On`: `DEV-005` `Acceptance`: `AC-044, AC-045`

**Goal**

Page extraction's rules come from whether a request sends guide lines, not from
the setting, and the spelling-guide paragraph says to write every symbol the
image shows, also one the stored text lacks.

**Affected Area**

`extracting/prompts.py`: `_rules` takes whether guide lines are sent, and
`extract_page` and `verify_page` pass it from their `guide` list; the guide-on
"Hints", "Text from the image" and "Spelling guide" paragraphs say the guide
comes with the page rather than "when its stored text is readable"; the symbol
sentence in the guide paragraph; the module, `_rules`, `extract_page` and
`verify_page` docstrings say the instructions are the same for every page that
gets a guide and for every page that gets none. `extracting/extraction.py`:
`request_sizes` builds a guided page's prompts with the guide's rules and
section heading. `extracting/llm.py`: the module docstring says the instructions
take one of these two forms.

**Expected Outcome**

- A request that sends no guide lines (a page rated `none` or `garbled`, or one
  with nothing left after sanitizing) gets the same system message as with the
  setting off, for the extractor and the verifier, and no paragraph names the
  spelling guide. The scanned `irs_form_1040a_1965_scan.pdf` gets the guide-off
  rules with the setting on.
- A request that sends guide lines gets the guide paragraph, which still keeps
  the image's say over how many symbols there are and the stored character for a
  symbol the guide holds, and now also says every symbol the image shows is
  written when the stored text lacks it, naming a check box, an arrow and a star
  drawn as a graphic.
- After the survey, the estimate sizes a page the guide applies to with the
  guide's rules and section heading plus its measured `text.chars`, and every
  other page with the guide-off rules. Before the survey the estimate keeps its
  flat allowance plus `text.chars`, since no prompt can be built yet.
- The user message is unchanged. `PROMPT_VERSION` stays at 1.

**Self-Check**

`uv run --locked pytest tests/pydelity/extracting`; `just lint-python`; doctests
of the changed modules; the extractor's and verifier's system messages printed
for a page with guide lines and a page without, with the setting on and off,
compared with the current text; the estimate for a guided page and an unguided
page before and after the change. Tests that assert the old rule text or the old
estimate are listed for Tester.

Run from the repository root on `6135156` plus the uncommitted changes to
`src/pydelity/extracting/prompts.py`, `extracting/extraction.py` and
`extracting/llm.py`. The sandbox blocks uv's and prek's caches, so pytest and
the scripts ran with `.venv/bin/` directly (the environment `uv sync --locked`
made), and `just lint` ran outside the sandbox.

- `.venv/bin/pytest tests/pydelity/extracting -q`: 78 passed, 2 failed. Both are
  `test_extraction.py::test_each_page_request_sends_its_page_between_its_neighbors_and_own_instructions[anthropic]`
  and `[openai]`, which assert the old opening "Spelling guide. When a page's
  stored text" (line 1478). For Tester. With the changes stashed, 80 passed.
- `.venv/bin/pytest tests/pydelity/costs tests/pydelity/pipeline tests/pydelity/verifying -n auto -q`:
  111 passed.
- `.venv/bin/pytest --doctest-modules` on the three changed modules: 5 passed.
- `just lint`: exit 0. The 21 reference pages are regenerated and formatted with
  no change, markdownlint, ruff, `ty` ("All checks passed!"), interrogate 100%
  with the badge unchanged, and zizmor (no findings).
- Extractor and verifier messages rebuilt from the saved page contexts in
  `pydelity-output/` (with the fixture PDFs' stored lines), with the setting on
  and off, before (changes stashed) and after:
  - `irs_form_1040a_1965_scan.pdf` pages 0 and 1 (`none`, no guide lines): with
    the setting on, both system messages now equal the setting-off ones and no
    paragraph names the spelling guide. Before, they held both guide paragraphs.
  - `irs_form_1040_1950.pdf` pages 0 to 3 and `irs_form_w9.pdf` pages 0 to 5
    (`good`, 50 to 1,272 guide lines): with the setting on, the system messages
    change only in the "Hints" paragraph (now "and a spelling guide") and the
    guide paragraph (now opening "The page's stored lines come with the page"
    and holding "Write every symbol the image shows. A symbol the stored text
    lacks, such as a check box, an arrow or a star drawn as a graphic, is still
    written, with the character the image shows.").
  - Every user message, and every message with the setting off, is unchanged.
- Estimate from the saved surveys, extractor and verifier characters, after the
  survey: the scan's page 0 with the setting on goes from 20,357 and 24,366 to
  the setting-off 19,449 and 23,458. `irs_form_w9.pdf` page 0 with the setting
  on goes from 27,882 and 31,891 to 28,156 and 32,165, the guide's section
  heading and symbol sentence now counted. Setting-off sizes and every size
  before the survey are unchanged.
- `PROMPT_VERSION` stays 1. `git diff -U0 src` grepped for process words: none.

**Implementation Notes**

- `_rules` takes `guided`, which `extract_page` and `verify_page` set from their
  `guide` list. `request_sizes` passes a one-line stand-in guide for a page the
  guide applies to, so its prompts carry the guide's rules and section heading,
  and adds the page's measured text for the lines.

### DEV-023 — Schema prompt: full-width row and whole-text field

`Status`: `DONE` `Depends On`: `DEV-010` `Acceptance`: `AC-046, AC-052`

**Goal**

The proposal's design rules give the full-width row as the exception to the
repeat rule and widen the whole-cell field to any text a record splits by
language.

**Affected Area**

`proposing/prompts.py` (`proposer_instructions`: the "Table rows" and "Text
printed more than once" paragraphs).

**Expected Outcome**

- "Table rows" keeps its three rules and adds, after the repeat rule, that a row
  whose only cell spans the whole table, such as a group label, stays one cell,
  in the words of projection's `_TABLE_ROWS`. Its closing sentence asks for
  every one of these rules, the full-width row named, in the description of the
  rows or their cells. Projection's `_TABLE_ROWS` is unchanged.
- "Text printed more than once" asks, wherever a record gives a text one field
  per language, such as a table cell or a figure's text, for a field for the
  whole text as printed, for text whose languages cannot each be copied as one
  unbroken stretch, such as lines that alternate between languages. That field
  alone may hold more than one language, and its description says to fill it
  only when the fields per language cannot hold the text. No other sentence of
  the paragraph changes.
- The mapping prompt and every other prompt are unchanged. `PROMPT_VERSION`
  stays at 1.

**Self-Check**

`uv run --locked pytest tests/pydelity/proposing`; `just lint-python`;
`proposer_instructions(None)` printed and both paragraphs read beside
projection's `_TABLE_ROWS`. Tests that assert the old paragraph text are listed
for Tester.

Run from the repository root on `62599b9` plus the uncommitted change to
`src/pydelity/proposing/prompts.py`, with `.venv/bin/` tools as in DEV-022 and
`just lint` outside the sandbox.

- `.venv/bin/pytest tests/pydelity/proposing -n auto -q`: 46 passed. No test
  asserts either paragraph's old text, so none is listed for Tester.
- `just lint`: exit 0. The 21 reference pages are regenerated and formatted with
  no change, markdownlint, ruff (one line over 88 characters fixed first), `ty`,
  interrogate 100% and zizmor all pass.
- `proposer_instructions(None)` and `proposer_instructions(None, as_text=True)`
  printed before (on `62599b9`) and after, and compared word by word: in both
  forms only the two paragraphs change.
  - "Table rows" gains "A row whose only cell spans the whole table, such as a
    group label, stays one cell." after the repeat rule, and its closing
    sentence now reads "Say each of these rules, the full-width row included, in
    the description of the rows or their cells". The added sentence appears word
    for word in projection's `_TABLE_ROWS`, which is unchanged.
  - "Text printed more than once" now reads "Where a record gives a text one
    field per language, such as a table cell or a figure's text, also give it a
    field for the whole text as printed, for text whose languages cannot each be
    copied as one unbroken stretch, such as lines that alternate between
    languages. That field alone may hold more than one language, and its
    description says to fill it only when the fields per language cannot hold
    the text." No other sentence changes.
- `PROMPT_VERSION` stays 1. `git diff -U0 src` grepped for process words: none.

### DEV-024 — Projection asks OpenAI for answers without strict mode

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-049`

**Goal**

`structured_output` takes a keyword-only `strict`, and the projector's and the
projection verifier's agents pass `strict=False`, so OpenAI accepts the window
answer's free-form value.

**Affected Area**

`providers/factory.py` (`structured_output` signature and docstring),
`projecting/agents.py` (the projector's and the verifier's `output_type`, and
the module docstring if it describes the output request).

**Expected Outcome**

- For an OpenAI model, both projection agents ask for `NativeOutput` with
  `strict` false, and the `response_format` pydantic-ai builds for them carries
  `strict: false`. The other twelve agents pass nothing and ask for the same
  output as before. Anthropic's prompted output is unchanged and ignores
  `strict`.
- No request is sent to show this.

**Self-Check**

`uv run --locked pytest tests/pydelity/projecting tests/pydelity/providers`;
`just lint-python`; a script that builds every agent for an OpenAI and an
Anthropic model with a placeholder key and prints each agent's output type and
`strict`, and the `response_format` pydantic-ai maps for `WindowAnswer` and
`WindowVerifierVerdict`, without calling the API.

Run from the repository root on `e8e7eb5` plus the uncommitted changes to
`src/pydelity/providers/factory.py` and `projecting/agents.py`, with
`.venv/bin/` tools as in DEV-022 and `just lint` outside the sandbox.

- `.venv/bin/pytest tests/pydelity/projecting tests/pydelity/providers -n auto -q`:
  54 passed. `tests/pydelity/test_cli.py`, `test_api.py` and
  `tests/pydelity/pipeline`: 78 passed. No test is listed for Tester.
- `just lint`: exit 0 (reference pages unchanged, markdownlint, ruff, `ty`,
  interrogate 100% with the badge unchanged, zizmor). After a last rewording of
  the `strict` docstring, ruff, ruff format, `ty` and interrogate on
  `providers/factory.py` pass.
- A script builds both projection agents with their own `create_*_agent` on
  `OpenAIResponsesModel("gpt-6.2-astra")`, whose OpenAI client has a placeholder
  key and an `httpx2.MockTransport` that records each request body and answers
  400, so nothing leaves the process. It runs each agent once and reads the
  recorded request's `text.format`:
  - After: both agents' `output_type` is `NativeOutput(strict=False)`, and
    `text.format` is `json_schema` named `WindowAnswer` or
    `WindowVerifierVerdict` with `strict: false`.
  - Before (changes stashed): `NativeOutput(strict=None)`, and both requests
    carry `strict: true`, the request OpenAI rejected in issue 27.
- The same script calls `structured_output` for the 11 output types of the other
  agents (`SurveyAnswer`, `SurveyVerdict`, `PageAnswer`, `VerifierVerdict`,
  `BreakVerdict`, `ChainAnswer`, `OutlineAnswer`, `PlainAnswer`,
  `TranslationAnswer`, `MappingAnswer`, `ProposalAnswer`): `NativeOutput` with
  `strict=None` for OpenAI and `PromptedOutput` for Anthropic, as before. The
  assembly verifier's call passes its verdict type with no `strict`, so it is
  unchanged too. Both projection agents built on an Anthropic model give
  `PromptedOutput`.
- `grep 'structured_output('` over `src/pydelity`: only the two projection calls
  pass `strict`. `git diff -U0 src` grepped for process words: none.

### DEV-025 — Every page gets the symbol rule; a field's prompt keeps its symbols

`Status`: `DONE` `Depends On`: `DEV-022` `Acceptance`: `AC-044, AC-050, AC-051`

**Goal**

The rules every page extraction request gets, with or without guide lines, say
that every symbol the image shows is written with the character the image shows,
and that a field's prompt keeps the symbols printed with it.

**Affected Area**

`extracting/prompts.py`: the Text paragraph and the field line of the Content
paragraph in `_RULES_LAST`, and the sentence "Write every symbol the image
shows." in `_SPELLING_GUIDE`.

**Expected Outcome**

- The Text paragraph adds that every symbol the image shows is written, with the
  character the image shows, such as a check box, an arrow, a pointer or a star
  drawn as a graphic. The extractor and the verifier get it on every page, so
  scanned pages and pages with the guide off get it too.
- The field line says a field's prompt keeps the symbols printed with it, such
  as a pointer to the entry space.
- The guide paragraph drops "Write every symbol the image shows." and keeps its
  sentence on a symbol the stored text lacks, so the rules state the symbol rule
  once.
- "The whole page" still says to ignore drawn lines and rules. A request with no
  guide lines still gets the guide-off rules with no paragraph that names the
  guide. The user message, `_rules`, the estimate's shape and `PROMPT_VERSION`
  (1) are unchanged.

**Self-Check**

`.venv/bin/pytest tests/pydelity/extracting tests/pydelity/verifying -n auto -q`;
`just lint`; the extractor's and the verifier's system messages rebuilt from the
saved page contexts of `irs_form_1040a_1965_scan.pdf` (no guide lines) and
`irs_form_1040_1950.pdf` (guide lines), with the setting on and off, and
compared with the current text; the estimate for a guided and an unguided page.
No model request is sent. The test that counts the old guide sentence once
(`_SYMBOL_RULE` in `tests/pydelity/extracting/test_extraction.py`) is expected
to fail and is listed for Tester.

Run from the repository root on `8c52c1f` plus the uncommitted change to
`src/pydelity/extracting/prompts.py`, with `.venv/bin/` tools as in DEV-022 and
`just lint` outside the sandbox.

- `.venv/bin/pytest tests/pydelity/extracting tests/pydelity/verifying -n auto -q`:
  152 passed, 1 failed. The failure is
  `tests/pydelity/extracting/test_extraction.py::test_a_page_s_rules_name_the_spelling_guide_only_when_it_sends_guide_lines`,
  which counts `_SYMBOL_RULE` ("Write every symbol the image shows. A symbol the
  stored text lacks, ...", line 116) once in a guided page's rules (line 958)
  and now finds it 0 times, since the first sentence moved to the Text
  paragraph. For Tester. With the change stashed, 153 passed.
- `.venv/bin/pytest --doctest-modules src/pydelity/extracting/prompts.py`: 1
  passed.
- `just lint`: exit 0. The 21 reference pages are regenerated and formatted with
  no change; the STANDARDS check, markdownlint, ruff check and format (154 files
  unchanged), `ty` ("All checks passed!"), interrogate 100.0% with the badge
  unchanged, and zizmor (no findings) all pass.
- A scratch script rebuilt the extractor's and verifier's system and user
  messages and the after-survey estimate from the saved page contexts of
  `irs_form_1040a_1965_scan_symbols` (2 pages, `none`, no guide lines),
  `irs_form_1040_1950_symbols_1` (4 pages, `good`, 144 to 1,272 guide lines) and
  `irs_form_w9_fixes` (6 pages, `good`, 50 to 145 guide lines), with the fixture
  PDFs' stored lines and the setting on and off, before (on `8c52c1f`) and
  after, and compared them paragraph by paragraph:
  - Every message without guide lines (the scan, and every page with the setting
    off) changes in two paragraphs only. The Text paragraph ends with "Write
    every symbol the image shows, with the character the image shows, such as a
    check box, an arrow, a pointer or a star drawn as a graphic." The field line
    of the Content paragraph gains "The prompt keeps the symbols printed with
    it, such as a pointer to the entry space." before "A choice field lists its
    options." With the setting on, the scan's messages still equal the
    setting-off ones and name no spelling guide.
  - Every message with guide lines changes in those two paragraphs and in the
    guide paragraph, which loses "Write every symbol the image shows." and keeps
    "A symbol the stored text lacks, such as a check box, an arrow or a star
    drawn as a graphic, is still written, with the character the image shows."
  - The verifier's changes equal the extractor's. In every message "Write every
    symbol the image shows" appears once, and "Ignore drawn lines and rules"
    stays. Every user message is unchanged.
  - Estimate: each page without guide lines grows by 227 characters for the
    extractor and for the verifier (the scan's page 0 from 19,199 and 23,208 to
    19,426 and 23,435), and each page with guide lines by 191 (the 1950 form's
    page 0 from 27,336 and 31,345 to 27,527 and 31,536).
- `PROMPT_VERSION` stays 1. `git diff -U0 src` grepped for process words: none.

### DEV-026 — Schema prompt names a heading, a title and a label for the whole-text field

`Status`: `DONE` `Depends On`: `DEV-023` `Acceptance`: `AC-052`

**Goal**

The proposal's whole-text sentence reads as covering every text a record splits
by language, so a schema gives headings, titles and labels the whole-text field
too, not only table cells and a figure's text.

**Affected Area**

`proposing/prompts.py` (`proposer_instructions`: the "Text printed more than
once" paragraph).

**Expected Outcome**

- The sentence reads "Where a record gives a text one field per language, such
  as a heading, a title, a label, a table cell or a figure's text, also give it
  a field for the whole text as printed, ...". Nothing else in the paragraph
  changes.
- The mapping prompt, projection's prompts and every other prompt are unchanged.
  `PROMPT_VERSION` stays at 1.

**Self-Check**

`.venv/bin/pytest tests/pydelity/proposing -n auto -q`; `just lint`;
`proposer_instructions(None)` and `proposer_instructions(None, as_text=True)`
printed before and after and compared word by word. No model request is sent. No
test asserts the old sentence, so none is expected to fail.

Run from the repository root on `8c52c1f` plus the uncommitted changes to
`src/pydelity/proposing/prompts.py` and DEV-025's `extracting/prompts.py`, with
`.venv/bin/` tools as in DEV-022 and `just lint` outside the sandbox.

- `.venv/bin/pytest tests/pydelity/proposing -n auto -q`: 46 passed. No test
  asserts the old sentence, so none is listed for Tester.
- `just lint`: exit 0. The 21 reference pages are regenerated and formatted with
  no change; the STANDARDS check, markdownlint, ruff check and format (154 files
  unchanged), `ty`, interrogate 100.0% with the badge unchanged, and zizmor (no
  findings) all pass.
- `proposer_instructions(None)` and `proposer_instructions(None, as_text=True)`
  printed before (on `8c52c1f`) and after, and compared paragraph by paragraph
  and word by word: in both forms only "Text printed more than once" changes, by
  the inserted words "heading, a title, a label, a", so the sentence reads
  "Where a record gives a text one field per language, such as a heading, a
  title, a label, a table cell or a figure's text, also give it a field for the
  whole text as printed, ...". The string "a figure's text" appears nowhere else
  in `src/pydelity`, and no other function's text changed in the file.
- `PROMPT_VERSION` stays 1. `git diff -U0 src` grepped for process words: none.

### DEV-017 — Whole-tree lint and test pass

`Status`: `DONE` `Depends On`:
`DEV-001, DEV-002, DEV-003, DEV-004, DEV-005, DEV-006, DEV-007, DEV-008, DEV-009, DEV-010, DEV-011, DEV-012, DEV-013, DEV-014, DEV-015, DEV-016, DEV-018, DEV-019, DEV-020, DEV-021, DEV-022, DEV-023, DEV-024, DEV-025, DEV-026`
`Acceptance`: `AC-036`

**Goal**

The whole tree passes `just lint` with regenerated reference pages, and
`KEEP_GOING=1 just test` runs every test, so the failures left are only tests
that assert behavior this cycle replaces.

**Affected Area**

Generated pages in `docs/src/content/docs/reference/`; no new code unless the
whole-tree run finds a defect in this cycle's changes.

**Expected Outcome**

`just lint` passes with no generated page stale. Each remaining test failure is
traced to a replaced behavior and listed, with its file and the step that
changed the behavior, for Tester. The smoke script's stand-in requests still
match. No shipped file mentions the development process.

**Self-Check**

`just lint`; `KEEP_GOING=1 just test` with `.cache/test-errors` read; a grep of
changed shipped files for process words; `git diff --stat`.

Run from the repository root on `ec9dea8`, the repository's tests unchanged.

- `just lint`: `docs-reference` writes the 21 reference pages and leaves none
  changed; `lint-markdown` passes; in `lint-python`, ruff check and format pass
  and `ty` exits 1 with the 32 known diagnostics, all in tests
  (`extracting/test_extraction.py` 8, `extracting/test_validators.py` 6,
  `verifying/test_validators.py` 18). The recipes after it, run by themselves:
  `uv run --locked interrogate examples scripts src tests` 100%, and
  `just lint-workflows` reports no findings.
- `KEEP_GOING=1 just test`: 445 passed, 112 failed; the docstring examples, 100
  passed, 1 skipped. `.cache/test-errors` read for each failure, and the
  failures behind a test's first error found with the conftests patched as in
  DEV-005. Each traces to a behavior this cycle replaced, for Tester (paths
  under `tests/pydelity/`):
  - DEV-005, 70: the `extracting` and `verifying` conftests build `PageContext`
    without `spelling_guide`, `extracting/test_extraction.py` calls the prompts
    without `guide`, and 2 tests there assert a stored line is not in the
    request. Behind that:
    - DEV-003, 33 (`verifying/test_validators.py` 32,
      `verifying/test_prompts.py` 1): the `page_file` fixture lacks
      `crop_margin_pt`. 12 of them also build `CheckFailure` without DEV-018's
      fields.
    - DEV-002, 10 (`extracting/test_validators.py`): the old `PageText` shape.
    - DEV-007, 1 (`extracting/test_validators.py`): expects no
      `text_outside_box` difference.
    - DEV-020, 1 (`extracting/test_extraction.py`): the old page prompt line.
    - The other 25 (`extracting/test_validators.py` 16,
      `extracting/test_extraction.py` 6, `extracting/test_text_layer.py` 3) fail
      only on the missing field or argument.
  - DEV-016, 31 (`projecting/test_projection.py` 27, `pipeline/test_runner.py`,
    `report/test_html.py`, `verifying/test_verification.py` and `test_cli.py` 1
    each): `section_uncited` issues the tests do not expect, or the counts and
    order they change. Not named in DEV-016's record:
    `verifying/test_verification.py::test_a_box_in_two_forms_both_judgments_record_is_listed_once_and_drawn`
    expects "Review issues by check: box_forms_differ 1, window_uncited 1",
    which now adds "section_uncited 1", and
    `test_cli.py::test_a_pdf_alone_runs_the_survey_with_keys_from_the_environment`
    expects projection's "0 issues", now "2 issues".
  - DEV-008, 3 (`extracting/test_validators.py`,
    `extracting/test_extraction.py`, `verifying/test_validators.py` 1 each):
    `caption_of` given as a string.
  - DEV-013, 2 (`projecting/test_projection.py`); DEV-018, 2
    (`verifying/test_validators.py`); DEV-003, DEV-007, DEV-011 and DEV-020, 1
    each (`extracting/test_extraction.py` 2, `proposing/test_domain_schema.py`
    1, `surveying/test_survey.py` 1), as their records list.
- `scripts/smoke_installed_wheel.py` run with the repository's `.venv` in place
  of a new install, so nothing is downloaded (the user did not approve the
  install from PyPI): for each provider, the command and the Python API run
  every step against the stand-in, every output file loads, and each run makes
  one upload and 10 model requests, as `EXPECTED_REQUESTS` says. 10 of 12 checks
  pass. The 2 others check that `pydelity` comes from the installed wheel, which
  the editable install cannot satisfy.
- `git diff` from the branch's merge base with `main`, grepped in `src`,
  `scripts`, `docs` and `examples` for process words: none. `git diff --stat` of
  the same: 70 shipped files changed outside `.standards/` and the workflow
  skill folders. No test file changed.

Reopened for the testing failure that `just lint` rewrites
`interrogate_badge.svg` (verification report, F1). The interrogate runs above,
DEV-004's and every later step's missed it: the nested function `_keep` in
`_split_at_parentheses` (`extracting/validators.py`, from DEV-004) had no
docstring, and 1 miss in 2858 still rounds to "100.0%", so interrogate passed
while writing "100.0%" over the badge's "100%". `git checkout` after each run
hid the change. Run from the repository root on `45efdf7` plus the uncommitted
docstring and badge:

- `_keep` has a docstring with its summary, `match` parameter and return value.
  `interrogate_badge.svg` is restored to its content on `main` ("100%");
  `45efdf7` had committed the rewritten "100.0%", which interrogate leaves
  alone, so the defect no longer showed in the badge.
- `uv run --locked interrogate -vv examples scripts src tests`: 2858 covered, 0
  missed.
- Tester's reproducer,
  `uv run --locked interrogate examples scripts src tests && git diff --exit-code interrogate_badge.svg`,
  with the badge from `main`: without the docstring (stashed) the badge is
  rewritten and `git diff` exits 1; with it, exit 0 and the badge matches
  `main`.
- `just lint`: exit 0. Reference pages, markdown formatting, the STANDARDS
  check, markdownlint, ruff check and format (154 files unchanged), `ty` ("All
  checks passed!" with Tester's test changes), interrogate 100.0% and zizmor (no
  findings) all pass. Afterward `git status` shows only the docstring and the
  badge, and the badge is identical to `main`.
- `uv run --locked pytest --numprocesses auto`: 580 passed. Doctests
  (`pytest --doctest-modules src`): 100 passed, 1 skipped.
- The diff holds only the docstring and the badge; no process words.

Reopened during the current recovery frame 1: the runs above come before DEV-022
to DEV-024, and the whole tree must pass again with them. Run from the
repository root on `e8e7eb5` plus DEV-024's uncommitted changes to
`src/pydelity/providers/factory.py` and `projecting/agents.py`, the repository's
tests unchanged. `just lint` and `just test` ran outside the sandbox, which
blocks uv's and prek's caches.

- `just lint`: exit 0. `docs-reference` writes the 21 reference pages and, after
  formatting, none changes; the STANDARDS check, markdownlint, ruff check and
  format (154 files unchanged), `ty` ("All checks passed!"), interrogate 100%
  with the badge unchanged, and zizmor (no findings) all pass.
- `KEEP_GOING=1 just test`: 579 passed, 2 failed; the docstring examples, 100
  passed, 1 skipped. `.cache/test-errors` read for both failures. They are
  `tests/pydelity/extracting/test_extraction.py::test_each_page_request_sends_its_page_between_its_neighbors_and_own_instructions[anthropic]`
  and `[openai]`, which count the old guide opening "Spelling guide. When a
  page's stored text" in the instructions (line 1478) and find it 0 times.
  DEV-022 replaced that wording, so they are for Tester. No other test fails.
  With a failure the recipe leaves `coverage_badge.svg` unchanged.
- `scripts/smoke_installed_wheel.py` run through a scratch wrapper that hands it
  the repository's `.venv` in place of a new install and skips the wheel-version
  check, so nothing is downloaded: for each provider, the command and the Python
  API run every step against the stand-in, every output file loads, and each run
  makes one upload and 10 model requests, as `EXPECTED_REQUESTS` says. 10 of 12
  checks pass. The 2 others check that `pydelity` is imported from the new
  environment, which the editable install cannot satisfy.
- `git diff` from the merge base with `main` (`c6cb169`), grepped in `src`,
  `scripts`, `docs` and `examples` for step and acceptance IDs, workflow role
  names, `STANDARDS`, "user decided", "ported from" and the issues file: none.

Reopened again during the current recovery frame 1 for DEV-025 and DEV-026. Run
from the repository root on `8c52c1f` plus their uncommitted changes to
`src/pydelity/extracting/prompts.py` and `proposing/prompts.py`, the
repository's tests unchanged. `just lint` and `just test` ran outside the
sandbox.

- `just lint`: exit 0. `docs-reference` writes the 21 reference pages and, after
  formatting, none changes; the STANDARDS check, markdownlint, ruff check and
  format (154 files unchanged), `ty` ("All checks passed!"), interrogate 100.0%
  with the badge unchanged, and zizmor (no findings) all pass.
- `KEEP_GOING=1 just test`: 583 passed, 1 failed; the docstring examples, 100
  passed, 1 skipped. `.cache/test-errors` read for the failure,
  `tests/pydelity/extracting/test_extraction.py::test_a_page_s_rules_name_the_spelling_guide_only_when_it_sends_guide_lines`,
  which counts the guide's old sentence pair `_SYMBOL_RULE` once in a guided
  page's rules and finds it 0 times. DEV-025 moved its first sentence to the
  Text paragraph, so it is for Tester. No other test fails. With a failure the
  recipe leaves `coverage_badge.svg` unchanged.
- `scripts/smoke_installed_wheel.py` run through a scratch wrapper that hands it
  the repository's `.venv` in place of a new install and skips the wheel lookup
  and version check, so nothing is downloaded: for each provider, the command
  and the Python API run every step against the stand-in, every output file
  loads, and each run makes one upload and 10 model requests. 10 of 12 checks
  pass. The 2 others check that `pydelity` is imported from the new environment,
  which the editable install cannot satisfy.
- `git diff` from the merge base with `main` (`c6cb169`), added lines in `src`,
  `scripts`, `docs` and `examples` grepped for step, acceptance and finding IDs,
  workflow role names, `STANDARDS`, "user decided", "ported from" and the issues
  file: none.

**Implementation Notes**

- The only code change in this step is `_keep`'s docstring.

## Plan Notes

- Names to approve before the step that creates them (from the design's table):
  `advanced.extraction.spelling_guide` and `PageContext.spelling_guide`
  (DEV-005), `crop_margin_pt` (DEV-003), `text_outside_box` (DEV-007),
  `section_left_out` (DEV-011), `partly_cited` (DEV-015), `section_uncited`
  (DEV-016), `CheckFailure.strict` and `left_because` with its values
  `model_kept` and `retries_ran_out` (DEV-018), the module
  `src/pydelity/utils/check_retries.py` (DEV-019). A renamed one replaces the
  proposal in its step.
- `AC-037` and `AC-043` (user guides) are Documenter's work; no Developer step.
  The generated reference pages carry the docstrings the design asks for,
  DEV-021's included.
- Order: DEV-018 to DEV-021 come after the steps that add checks, hints and
  review issues, so every failure those steps add gets its `strict` value and
  mark. DEV-017 runs last.
- Every `PROMPT_VERSION`, `PROBE_VERSION` and `schema_version` stays at its
  current value, with its comment unchanged.
- Developer does not edit tests. Existing tests that assert replaced behavior
  (the `PageText` shape, `caption_of` as a string, no stored text in page
  requests, `CheckFailure` and `ReviewIssue` built without the new fields, retry
  messages and retry counts the rule changes, and any others a step finds) fail
  in self-checks; each step lists them for Tester.
- No step sends a model request. Real runs on the issue PDFs happen after
  implementation review and only with the user's approval.
- Project references loaded: `NONE` (`.standards/project-references/` is
  absent).
- Reconciled after the rework that added the retry rule (`AC-038` to `AC-043`
  and the design's section on the model's final say after a check retry).
  DEV-001 to DEV-016 are unchanged. DEV-018 to DEV-021 are new, and DEV-017 now
  depends on them. The plan was never approved and no code has changed, so it is
  `PROPOSED` again with the user style still unlocked.
- Reconciled during recovery frame 1 (from implementation review, findings
  `.standards/docs/reviews/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b/implementation.md#F-001`
  and `#F-002`), as a downstream rerun after Scoper corrected `AC-030` (commit
  `82412a7`) and Architect recorded the window-own rule, the coverage word rule
  and the `MergedAnswers` fields (commit `0096800`). Both corrections describe
  what DEV-013 and DEV-015 already built at the user's choice, so no step's
  outcome became unsatisfied: no step is reopened, no code changed, and the plan
  stays `COMPLETE` with its approved intent and locked style `tony`. DEV-013's
  Goal, Affected Area and Expected Outcome now use the corrected wording, and
  DEV-013 and DEV-015 hold the recheck evidence. Every other current `AC-NNN` is
  unchanged by the corrections, and no identifier was added or retired. Tester
  reruns for `AC-030` (and the coverage design wording for `AC-033` and
  `AC-034`) before Reviewer resumes.
- Reconciled during the current recovery frame 1 (from final review, findings
  `.standards/docs/reviews/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b/final-deliverable.md#F-001`
  and `#F-002`, and the user's rework adding issues 24 to 27), as a downstream
  rerun after Scoper added `AC-044` to `AC-049` and retired `AC-024` and
  `AC-025` (commit `367a468`) and Architect added build steps 12 to 14 (commit
  `6135156`). DEV-022, DEV-023 and DEV-024 are new, one per build step. DEV-010
  drops the retired `AC-024` and `AC-025`; the rules it built are the base
  DEV-023 extends. DEV-014 is unchanged: projection's `_TABLE_ROWS` already
  holds the full-width row. DEV-017 is reopened, since the whole tree must pass
  again with the new steps. Every other step is unchanged. New steps change
  implementation, so the plan is `PROPOSED` for approval, with the user style
  still locked as `tony`. The new steps add no setting, field, hint, issue or
  file, so no name needs approval.
- The user approved the revised plan; DEV-022 (commit `62599b9`), DEV-023
  (`e8e7eb5`), DEV-024 (uncommitted at handoff, on `e8e7eb5`) and the reopened
  DEV-017 are done, and the plan is `COMPLETE` again. For Tester's rerun under
  frame 1 (`RerunThrough` `DOCUMENTING`): the new outcomes are `AC-044` and
  `AC-045` (DEV-022), `AC-046` and `AC-047` (DEV-023) and `AC-049` (DEV-024);
  `AC-036` holds through DEV-017. The two tests that assert the old guide
  opening
  (`test_each_page_request_sends_its_page_between_its_neighbors_and_own_instructions[anthropic]`
  and `[openai]`) are the only failures left. No test asserts the old schema
  paragraphs or projection's output request. `AC-048` is Documenter's. Every
  other `AC-NNN` and its earlier evidence is untouched by these steps, apart
  from the page extraction rules text (`AC-004`, `AC-005`) and the estimate
  sizes DEV-022 records. Limitations: no step sent a model request, so issues 24
  to 27's checks on real runs wait for the user's approval after implementation
  review.
- Reconciled during the current recovery frame 1 (the user's rework updating
  issue 25 and adding issue 28), as a downstream rerun after Scoper added
  `AC-050` to `AC-053` and retired `AC-047` for `AC-052` (commit `42d7564`) and
  Architect added build steps 15 and 16 (commit `8c52c1f`). DEV-025 and DEV-026
  are new, one per build step. DEV-023 now maps `AC-046` and `AC-052`, since the
  whole-text sentence it built is the one DEV-026 extends. DEV-022 is unchanged.
  DEV-025 moves its "Write every symbol the image shows." into the Text
  paragraph and keeps its sentence on a symbol the stored text lacks, so
  DEV-022's record describes the guide paragraph before that move. DEV-017 is
  reopened, since the whole tree must pass again with the new steps. Every other
  step is unchanged. The new steps change prompt text, so the plan is `PROPOSED`
  for approval, with the user style still locked as `tony`. The mode is now
  `AUTONOMOUS` at the user's request. The new steps add no setting, field, hint,
  issue or file, so no name needs approval. `AC-053` is Documenter's.
- The user approved the revised plan with DEV-025 and DEV-026, and the plan is
  `IN_PROGRESS`.
- DEV-025, DEV-026 and the reopened DEV-017 are done, uncommitted on `8c52c1f`,
  and the plan is `COMPLETE` again. For Tester's rerun under frame 1
  (`RerunThrough` `REVIEWING_FINAL`): the new outcomes are `AC-050` and `AC-051`
  (DEV-025), `AC-044` as reworded by the move of the symbol sentence (DEV-025,
  over DEV-022), `AC-045` with the guide-off rules now holding both new
  sentences (DEV-025), and `AC-052` (DEV-026, over DEV-023); `AC-036` holds
  through DEV-017. The one failing test,
  `test_a_page_s_rules_name_the_spelling_guide_only_when_it_sends_guide_lines`,
  asserts the old guide sentence pair. `AC-053` is Documenter's. Every other
  `AC-NNN` and its evidence is untouched, apart from the page extraction rules
  text and the estimate sizes DEV-025 records. Limitations: no step sent a model
  request, so issue 25's update and issue 28's checks on real runs wait for the
  user's approval after review.
