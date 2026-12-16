# Issues to fix

## Pulaar teacher's guide (`guide_enseignant_lecture_tome1_ci_pulaar.pdf`)

### 1. Merge moves null table cells to the end of the row

- **Seen:** 36 rows in 31 tables and boards have cells under the wrong column.
  The saved window answers have the nulls in the right place, so the merge moved
  them, not the model.
- **Cause:** `_emit` sorts every array (`projecting/merging.py:644`).
  `_ordering_unit` gives an item that cites nothing, such as `null`, the key
  `(1, ())`, so it sorts last.
- **Fix:** an uncited item takes the sort key of the item before it in merge
  order, or, when nothing cited comes before it, of the first cited item after
  it. Update the "Items with no citation go last" rule in the module docstring.
- **Related:** `_combined` drops repeated items when two answers give the same
  array of plain values (`[]` + `[a, null, null]` → `[a, null]`).
- **Also in IMNCI (`imnci.pdf`):** 7 rows in 5 tables have doses under the wrong
  column: page files 0040 (SAM amoxicillin, 2 rows), 0044 (vitamin A, 1 row, and
  iron, 2 rows), 0078 (injectable antibiotics, the 1 kg row) and the joined
  sick-child form in 0086–0087 (1 row). In
  `projection/window-a83a1830a48bd3fd.json` the 20–35 kg row is
  `[c0, null, c2, c3]`, and `domain.json` has `["20-35 kg", "2½", "1½", null]`.
- **Also in:** CAPS English (8 rows, such as
  `["First Additional", "2/3", "3/4", null]` where the second cell is the empty
  one) and Afrikaans math (7 rows in the weekly timetables).
- **Also in the 1950 IRS Form 1040 (`irs_form_1040_1950.pdf`):** 6 rows in 6
  tables have their `$` markers under the wrong column: the wages table (page
  file 0000) and Schedules A, F, G, H and I (0001). In
  `projection/window-6bff31700a5b308a.json` the wages row is
  `[null, null, c2, c3]`, and `domain.json` has `["$", "$", null, null]`.
- **Also in the MoBayes paper (`mobayes.pdf`):** 11 rows in 11 tables. In the
  first header row of Tables 1, 2, 4, 9, 10, 11, 15, 19, 20 and 21 (page indexes
  6, 7, 23, 29, 33, 38 and 39), the empty corner cell went last, so each group
  header sits one column left of the columns it covers. In Table 17 (page index
  34), the empty Fail cell of the last row went last, so each percentage sits
  one column left: `["%", "19%", "49%", "5%", "14%", "12%", null]`. In
  `projection/window-9b1c977813e15ca4.json` that row is
  `[c0, null, c2, c3, c4, c5, c6]`, and in
  `projection/window-5f4de25cb75f4ffa.json` Table 1's header row starts
  `[null, c1, c1, c1, c1, c2, …]`. The header rows were projected with the
  projection workaround under issue 11. The Table 17 row moved the same way
  without it.
- **Tests:** a row `[null, copy, null]` keeps its order; an uncited record in
  the middle of a record array keeps its place.
- **Check:** delete `domain.json` and `domain_coverage.json`, then rerun
  projection. It should reuse every window answer at no cost. Confirm the 36
  rows are fixed and nothing else changes.

### 2. Extraction misreads hooked letters that the text layer has right

- **Seen:** 43 words on 28 pages differ from the PDF's text layer in a hooked
  letter. In 33, the text layer is right (ɗaa→daa, jooɗii→joodii,
  Ƴeewtagol→Yeewtagol, Ɂ→ʔ). In the other 10, extraction has a hook the text
  layer lacks; not yet checked which side is right.
- **Also in Wolof math (`math_wolof_OA_fixed.pdf`):** 1 word in 59 pages. Page
  file 0018 prints "Yokk ak waññi", as the text layer has it, and extraction
  wrote "wàññi", the spelling the PDF uses elsewhere (page file 0020 prints
  "Wàññi").
- **Also in Chinese Publication 1 (`irs_pub1_chinese_simplified.pdf`):** page
  file 0001 writes an en dash (U+2013) in all 25 places where the text layer
  stores a hyphen (U+002D), as in "1–800–829–1040", "1–888–REG–FAIR" and "W–2".
  Page file 0000 keeps its hyphens ("ZH-S", "9-2017"), and so does the Arabic
  edition. All 25 reach `domain.json`, so a search for "1-800-829-1040" finds
  nothing. The text hints cannot see it, since `comparison_form` keeps only
  letters, marks and digits (`extracting/text_layer.py:39`).
- **Cause:** extraction sends only the page image. Of the stored text it sends
  just the repeated lines and form values (`extracting/prompts.py:361`). The
  text hints flag a line only when fewer than half its three-letter runs match
  (`_FOUND_SHARE` in `extracting/validators.py`), so a one-letter error never
  shows.
- **Fix (needs a design decision):** when the page's text layer is readable,
  send its lines with the image as a spelling guide.
  - The image decides content, order, layout and symbols.
  - For a word or number the image shows, use the stored characters, punctuation
    included, such as hyphens.
  - Never copy stored text that isn't visible on the page.
  - Make it a config switch: some fonts store wrong letters and still don't look
    garbled.
- **Optional:** a hint that flags words that differ from the text layer by one
  or two letters.
- **Cost:** bumping the extraction prompt version means every page is extracted
  again, and projection asks every window again.

## GPF math (`gpf_math.pdf`)

### 3. Extraction writes a circle symbol as the letter O

- **Seen:** the A1 pattern examples print a circle followed by squares, such as
  ○□□. Page files 0053, 0063, 0070 and 0081 (printed pages 47, 57, 64 and 75)
  have the letter O for all 65 circles. Page file 0094 (printed page 88) has ○
  (U+25CB) instead. The text layer stores every circle as U+1F53E in Segoe UI
  Symbol.
- **Cause:** the same as issue 2. Extraction sends only the page image, and the
  text hints miss a difference of one character.
- **Risk:** the text layer stores each circle twice, as two copies of U+1F53E
  about 8 points apart (page index 53, x = 225.4 and 233.1). Copying the stored
  text would turn ○□□ into ○○□□ and change the pattern.
- **Fix:** issue 2's text-layer guide, with one of these changes:
  - For a symbol the image shows, use the stored character. The image still
    decides how many there are.
  - Before the text layer is sent or compared, drop a character whose box sits
    inside the box of the same character just before it.
- **Workaround:** a PDF-specific instruction may be the simplest fix. With this
  in `advanced.extraction.instructions`, a test run on the five pages
  (`--pages 54,64,71,82,95`) wrote all 69 circles as U+1F53E, none doubled:

  ```text
  In the algebra pattern examples, the round shapes are circle symbols, not
  the letter O. Write each one as 🔾 (U+1F53E), one for each circle printed,
  as in 🔾□□ repeating three times in 🔾□□🔾□□🔾□□.
  ```

- **Tests:** page index 53 comes back with 16 circles, each written as U+1F53E,
  none doubled. All five pages use the same symbol.
- **Check:** after the fix, rerun extraction with `--pages 54,64,71,82,95` and
  compare the circle counts with the printed pages.

### 4. Extraction flattens superscripts and other notation

- **Seen:** two exponents lost their superscript, and both reached
  `domain.json`. Page file 0039 (printed page 33) has "represent 64 as 82" where
  the page prints 8². Page file 0150 (printed page 144) has "0.065 is 6.5 x
  10-2" where the page prints 10⁻², with the superscript wrapped onto the next
  line. Most exponents come out right, such as 8² in page files 0136 and 0150,
  and 10⁵ and 10⁻⁵ in the cell next to the 10-2.
- **Also in GPF reading (`gpf_reading.pdf`):** footnote marks 1, 2, 5 and 6 are
  plain digits stuck to the word before them, as in "Toolkit1" (page file 0010)
  and the heading "USING THE FRAMEWORK2" (0011), which `domain.json` keeps in
  `using_the_framework.heading`. Marks 3 and 4 are superscripts, as in "level.³"
  (0012) and "(PISA)⁴" (0013). The balloon diagram's m³ is written "m3" (0128).
- **Also in the W-9 (`irs_form_w9.pdf`):** the PDF prints every footnote mark
  raised, but one run writes them two ways. Page file 0003 (printed page 4) has
  superscripts, as in "$5,000¹" and the notes "¹ See Form 1099-MISC" and "²
  However". Page file 0004 (printed page 5) has plain digits, as in "The
  minor2", "The owner3" and "Legal entity4" in the name/number table, and note
  marks "1" to "4". `domain.json` keeps "The minor2" in
  `what_name_and_number.ssn_table.rows`, and its `notes` have the marks "1" to
  "4" where `payment_chart_notes` has "¹" and "²".
- **Also in the Japanese gazette (`japan_official_gazette_2019_extra_9.pdf`):**
  the page prints the reading れいわ in small kana beside 令和, as ruby.
  Extraction gives page file 0000 the text "れいわ" and "令和" on two lines, the
  reading first, and the plain version drops the reading. `domain.json` keeps it
  only because the schema gave it a field of its own, `era_name_reading`.
- **Subscripts:** the same gap covers subscripts, but no test PDF prints one
  yet. A scan of the text layers found no lowered text, and IMNCI's "SpO2"
  prints its 2 on the baseline.
- **Cause:** the extraction prompt says to transcribe text exactly as printed
  (`extracting/prompts.py:146`) but has no rule for raised or lowered text or
  other notation. Only formula items get LaTeX (`extracting/prompts.py:153`).
  The text layer stores superscripts as ordinary digits, so issue 2's text-layer
  guide would not catch this.
- **Fix:** add an extraction rule that writes notation as printed:
  - A raised or lowered digit, sign or letter takes its Unicode superscript or
    subscript form, such as 8², 10⁻², m³, CO₂ and aₙ, also when it wraps onto
    the next line.
  - A symbol keeps its own character, never a look-alike letter or a spelled-out
    word, such as ×, ÷, −, ±, √, ≤, ≥, °, ′, π and ½. Issue 3's circle is one
    case.
  - A formula set apart from the text stays a formula item, with its text as
    printed and its LaTeX.
  - Inline notation with no Unicode form, such as a stacked fraction or a root
    over an expression, needs a design decision: a formula item of its own, or
    LaTeX inline in the text.
  - Ruby needs a design decision: the reading after its word, such as
    令和（れいわ）, or a field of its own, but not a line of its own.

  Assembly's plain versions keep notation (8² stays 8², CO₂ stays CO₂) and still
  drop superscript footnote marks. `comparison_form` applies NFKC, which turns ²
  and ₂ back into 2, so the text hints still match.

- **Cost:** bumping the extraction prompt version means every page is extracted
  again, and the later steps run again. Make this change in the same version
  bump as issues 2, 3 and 15.
- **Check:** rerun extraction on `gpf_math.pdf` with `--pages 40,151` and
  confirm page file 0039 has 8² and 0150 has 10⁻². On `gpf_reading.pdf`, page
  files 0010–0013, 0079, 0080 and 0095 write each footnote mark as a
  superscript, and 0128 has m³. On `irs_form_w9.pdf`, page file 0004 writes the
  marks in the name/number table and its notes as superscripts. On
  `japan_official_gazette_2019_extra_9.pdf`, page file 0000 gives れいわ with
  令和 in the form chosen. No test PDF prints a subscript, so checking
  subscripts needs a new test page.

## CAPS English Home Language (`caps_english_hl_grade_3_fs.pdf`)

### 5. Extraction gives the same kind of box two different forms

- **Seen:** each per-term requirement box in Section 3 prints a short header
  grid (grade, TERM n, strand, SUGGESTED CONTACT TIME) above headings, notes and
  bullet lists. Without instructions, 35 of the 48 term-start pages came out as
  a container holding a header table and separate items. The other 13 came out
  as one table whose full-width last cell holds the whole section as plain text,
  up to about 2,600 characters: page files 0059, 0072, 0073, 0078, 0084, 0085,
  0090, 0096, 0097, 0102, 0109, 0115 and 0129. Five of those boxes carry on as a
  container on the next page, so page-break verification gave five
  `box_forms_differ` issues, and assembly folded each next page's ASSESSMENT
  part into the table as one more row.
- **Cause:** the extraction prompt already says such a box is a container and
  keeps one form across pages (`extracting/prompts.py:193`), but the model
  followed the header grid. No extraction check looks at what a table cell holds
  (`extracting/validators.py:1371`), so nothing asks for a retry.
  `box_forms_differ` shows the problem only when the box crosses a page break.
- **Fix (needs a design decision):** an extraction check that fails a table row
  made of one cell spanning every column that holds a heading line and lines
  starting with list markers, so the retry follows the existing prompt rule. The
  overview table (page files 0027–0034) is a real grid with bulleted cells, so
  the check must not fire there.
- **Workaround:** with this in `advanced.extraction.instructions`, all 48 boxes
  came out as containers, each with its ASSESSMENT part as a nested container.
  Pages needing a retry rose from 2 to 34.

  ```text
  Section 3 has a boxed requirement table for each grade, term and strand.
  A box starts with header rows: the grade title (such as GRADE 1 HOME
  LANGUAGE ENGLISH), REQUIREMENTS PER TERM, TERM n, and a row with the strand
  (such as READING AND PHONICS) and SUGGESTED CONTACT TIME. Below them come
  CONTENT/CONCEPTS/SKILLS with its subheadings, notes and bullet lists, then a
  shaded part that starts with ASSESSMENT.

  Extract every such box the same way on every page. Make the box a container
  labeled table. Inside it, give only the header rows as a table item. Give
  CONTENT/CONCEPTS/SKILLS, each subheading, each note and each bullet list as
  its own heading, body_text or bullet_list item in the container, never as
  text inside a table cell. Give the shaded ASSESSMENT part as a container
  labeled table inside the box, with its own heading and bullet_list items. A
  box that carries on from the page before has no header rows. Extract the
  rest of it the same way.
  ```

- **Tests:** a table with a full-width cell holding a heading line and three `•`
  lines fails the check. A five-column grid whose cells hold `•` lines passes.
- **Check:** without the instructions, rerun extraction with
  `--pages 60,73,74,79,85,86,91,97,98,103,110,116,130` and confirm each box
  comes back as a container. Pages 28–35 keep their tables.

### 6. Projection leaves out a required field, and nothing retries

- **Seen:** 35 `domain_invalid` issues, all assessment groups in Grades 1 and 2
  with no `assessment_heading`, which the proposed schema requires as a string.
  Where one assessment heading has several subheadings, such as Shared Reading
  and Group Guided Reading, those windows made a group for each subheading and
  left the heading out. The Grade 3 windows repeated it. All 10 windows passed
  every check on the first try, so `domain.json` was written invalid against its
  own schema.
- **Cause:** the `shape` check does not apply `required` to a window answer,
  since a record can carry on in another window (`projecting/validators.py:38`).
  After the merge, `empty_values` fills a missing required property only with
  `null`, `[]` or an object (`projecting/validators.py:1661`). A required string
  that cannot be null has no empty value, so it stays missing and becomes a
  `domain_invalid` issue (`projecting/merging.py:1773`), with no retry.
- **Fix (needs a design decision):** one of these:
  - In the `shape` check, apply `required` to a record when everything it cites
    lies in the window's own units, so it cannot carry on elsewhere.
  - After the merge, send each window holding an invalid record back with the
    validation failures, as a retry.
- **Workaround:** with this in `advanced.projection.instructions`, all 35 groups
  got their heading:

  ```text
  In assessment_groups, start a new group for each subheading such as Shared
  Reading or Group Guided Reading, and repeat in it the assessment_heading and
  area_heading of the heading that the subheading falls under. Every assessment
  group has an assessment_heading.
  ```

- **Tests:** a window answer with a record that lacks a required string and
  cites only the window's own units fails `shape`. A record that carries on into
  the next window passes.
- **Check:** rerun projection without the projection instructions and confirm
  there are no `domain_invalid` issues.

### 7. Projection copies a bulleted table cell as one string

- **Seen:** the proposed schema gives each grade in `skills_overview` an array
  of strings, but projection filled each array with one string: the whole cell,
  5 to 28 bullets joined by line breaks.
- **Cause:** a table cell is one place (`projecting/prompts.py:146`), so
  `{"copy": <cell>}` is the simplest valid answer. Nothing tells the model to
  split a cell's marked lines, though a quote may already leave out a line's
  list marker (`projecting/prompts.py:190`).
- **Fix:** a projection prompt rule: when an array of strings is filled from a
  place whose lines start with list markers, give one quote per line, without
  the marker.
- **Related:** subheadings without a bullet in those cells, such as "Emergent
  Reading Skills", land among the skills as plain strings. The schema has no
  field for them.
- **Workaround:** with this in `advanced.projection.instructions`, every list
  held one string per bullet, with the same words as before:

  ```text
  In skills_overview, give each bullet in a grade's cell as its own string in
  that grade's list, without the bullet mark.
  ```

- **Cost:** bumping the projection prompt version asks every window again.
  Earlier steps are reused.
- **Check:** rerun projection without the instruction and confirm each grade
  list in `skills_overview` holds one string per bullet.

## Afrikaans Grade 1 math (`afrikaans_math_grade_1_term_1.pdf`)

### 8. The text hints flag lines the PDF stores twice

- **Seen:** 94 `text_dropped` hints on 68 pages, all false. In 93 of them, the
  text layer stores the line twice in the same box: the lesson headers and the
  vertical "WEEK n" tabs, set in Quicksand-Bold. Page index 35 stores "WEEK 2"
  and "WEEK 2 • DAG 1" twice each, with equal boxes. The answer has each once,
  so the second copy counts as dropped.
- **Also in Pulaar (`guide_enseignant_lecture_tome1_ci_pulaar.pdf`):** page
  indexes 64, 99 and 107 store the lesson tab lines ("Semaine 4", "Leçon 11",
  "Jour 3" and so on) twice in the same box, and each doubled line got a false
  `text_dropped` hint.
- **Also in BLS slides (`bls_navigating_slides.pdf`):** page indexes 2, 3, 7 and
  9 store the slide footer ("3 — U.S. BUREAU OF LABOR STATISTICS • bls.gov" and
  so on) twice in the same box, and each got a false `text_dropped` hint. The
  answer has the footer once, as page furniture.
- **Cause:** `read_lines` keeps every stored line
  (`extracting/text_layer.py:165`), and `_unmatched` compares counts of
  three-letter runs (`extracting/validators.py:829`), so a doubled line leaves
  one copy's runs unmatched.
- **Fix:** when reading the text layer, drop a line whose text and box equal a
  line already read on the page.
- **Related:** issue 3's circles are stored twice about 8 points apart, which
  this fix would not catch.
- **Tests:** a page whose text layer stores one line twice in the same box, with
  the answer holding it once, gives no `text_dropped` hint. A line printed in
  two different places still needs two copies in the answer.
- **Check:** rerun extraction with `--pages 36,44` and confirm the
  `text_dropped` hints are gone.

### 9. The schema pairs two languages that projection fills in separate windows

- **Seen:** the guide prints its introductory chapters twice, as separate
  top-level sections, first in Afrikaans and then in English. The second
  proposed schema put both languages in one record (`guide_sections` with
  `heading_af` and `heading_en`, `support_materials` with `name_af` and
  `name_en`). Projection fills the two languages in separate windows, and the
  merge could not join them, so the 6 `guide_sections` records and 14 materials
  each held only one language.
- **Scope:** of the seven test PDFs, only this one prints the same content in
  two languages in separate top-level sections.
- **Cause:** the schema prompt asks for a field per language in every record
  (`proposing/prompts.py:507`) and says nothing about windows. Records told
  apart by position merge across windows only through places both cite
  (`projecting/merging.py`, module docstring), and an Afrikaans section shares
  none with its English one.
- **Fix:** a schema prompt rule: pair two languages in one record only when both
  are printed inside one top-level section. When each language has its own
  top-level section, give each its own record or object.
- **Workaround:** the "Introductory chapters" paragraph in
  `advanced.schema.instructions` of `afrikaans_config.yaml` gave each language
  its own object, and projection filled both in full, nesting included.
- **Check:** without the paragraph, rerun the schema and confirm the intro
  chapters get one object per language. Days, lesson tables and written
  assessments, which print both languages inside one section, stay paired.

### 10. The schema can leave out a printed section without being asked

- **Seen:** one of three schema runs mapped the contents (INHOUD | CONTENTS,
  page indexes 2–4) to null, with the reason "navigation only". The instructions
  never asked for that. The runs before and after kept it, and projection gave
  70 entries. The `sections` check passed and the run listed no issue, so it
  shows only in the coverage report, after projection has been paid for.
- **Also in GPF:** `gpf_math.pdf`'s only proposal left out its Table of Contents
  for the same reason, so its `domain.json` has none. The first of
  `gpf_reading.pdf`'s two proposals did too. Every other left-out section in the
  test PDFs is a blank notes page.
- **Also in IMNCI:** both proposals left out the table of contents (page
  index 2) as navigation only.
- **Cause:** the schema prompt lets any section be left out for any reason
  (`proposing/prompts.py:127`).
- **Fix (needs a design decision):** one of these:
  - Allow leaving out only a section that prints nothing worth keeping beyond
    its heading, such as a blank notes page.
  - After the schema step, add a review hint that lists each left-out section
    with its pages and reason, so it shows before projection.
- **Tests:** a proposal that leaves a section out gives one hint that names its
  heading and pages.

## IMNCI chart booklet (`imnci.pdf`)

### 11. The schema can give table cells no empty value, so projection drops them

- **Seen:** the first proposal made each table cell a verbatim string that
  cannot be null, and described empty cells as empty strings. A verbatim string
  cannot be empty, so projection had no valid answer for an empty cell. The
  TREAT CHILD window was sent back twice for copying empty cells, and the
  annexes window once for quoting `""`. Each time the model then left the cells
  out. 8 rows in 6 tables had their values moved one column left, so doses sat
  under the wrong drug or strength: page files 0040 (SAM amoxicillin, cholera),
  0044 (vitamin A, iron), 0078 (injectable antibiotics) and the joined
  sick-child form (0086–0087). In the cholera table, a cell spanning four rows
  was not repeated, so tetracycline's dose sat under AMOXICILLIN. No review
  issue was raised and the coverage report was clean, since an empty cell has no
  text to miss.
- **Also in GPF reading (`gpf_reading.pdf`):** its schema made every table cell
  a plain `"string"`. 6 rows in 2 tables came out short. The header rows of the
  market table (page index 117) and the country table (page index 123) dropped
  their empty corner cell, so each day or country name sits one column left. In
  the market table, "Morning" and "Afternoon" each span several rows and were
  not repeated, so four rows have 4 cells instead of 5, such as
  `["Ice", "-", "Ice", "Milk"]`.
- **Also in the MoBayes paper (`mobayes.pdf`):** its schema made cells
  `["string", "null"]` but gave no rule for spanning cells, and projection
  copied each row as `document.json` stores it, with a spanning cell given once.
  In Table 16 (page index 34), "Common (n=20)", "Medium (n=17)", "Rare (n=13)"
  and "All (n=50)" each span two rows and were not repeated. So each group's
  second row has 6 cells instead of 7, such as
  `["SA GPT-5.4", "55", "85", "60", "75", "67"]`, with "SA GPT-5.4" under
  Prevalence and every value one column left. Under a header cell that spans two
  rows, the second header row also shifts left, in both grids of Table 7 and in
  Tables 8, 13, 16 and 17 (page indexes 28, 31 and 34). Table 7's
  `["Top-1", "Top-3", "Sel. Acc", "Cov.", "DHS"]` starts under "System". In 16
  of the 23 tables, a header cell that spans several columns is given once, so
  nothing says which columns it covers. Table 1's first header row has 4 cells
  for 13 columns. `run.json` lists no issue and the coverage report is clean.
  The schema workaround below repeats only a cell that spans down, so it would
  fix the shifted rows but not the column groups. The projection workaround
  fixes both.
- **Scope:** it depends on the proposal. The CAPS, Pulaar, Afrikaans and 1950
  IRS Form 1040 schemas made cells nullable, so their empty cells were kept and
  issue 1 moved them instead.
- **Cause:** the schema prompt has no rule for table cells
  (`proposing/prompts.py`), and no schema check looks at whether a cell can be
  empty. Projection has no check that a row gives one cell per column of its
  source row.
- **Fix (needs a design decision):** one or more of these:
  - A schema prompt rule: a table row gives one cell per column, left to right.
    An empty cell is null. A cell covered by a spanning cell repeats that cell's
    text.
  - A projection prompt rule with the wording of the projection workaround
    below. Projection already gets each cell's `col_span` and `row_span`
    (`projecting/prompts.py:227`) but has no rule for them.
  - A projection check: a record that cites one table row and fills an array
    from its cells gives one item per column, with spans spread out.
- **Workaround:** with this in `advanced.schema.instructions`, the second
  proposal made cells `["string", "null"]` and said to repeat spanning cells.
  Projection then matched 77 of 82 tables cell for cell, the cholera table
  included. The other 5 are issue 1.

  ```text
  In every table, each row gives one cell per column, left to right, matching
  the column headers. A cell is text or null: an empty cell is null, never left
  out. A cell covered by a spanning cell above repeats that cell's text.
  ```

  With this in `advanced.projection.instructions` instead, and the schema left
  as it was, every row of the 23 mobayes tables came out full width. Spanning
  cells were repeated across the columns and rows they cover, and full-width
  group labels such as "Prompt-based" stayed one cell. The window answers place
  every cell correctly. In `domain.json`, 11 rows are off because the merge
  moved their empty cells (issue 1). Only projection reran, at $3.74.

  ```text
  In every table, give each row one cell for every column of the table,
  left to right, so each value sits under its own column headers. An empty
  cell is null, never left out. A cell that spans several columns or rows
  repeats its text in every column and row it covers, in header rows and
  body rows alike. A row whose only cell spans the whole table, such as a
  group label, stays one cell.
  ```

- **Tests:** a window answer that gives a row 3 cells where its source row has 4
  fails the check.
- **Check:** without the instruction, rerun the schema and projection and
  confirm every table row in `domain.json` has as many cells as its source row,
  once issue 1 is fixed.

## Wolof math (`math_wolof_OA_fixed.pdf`)

### 12. The coverage report misses text that projection leaves out

- **Seen:** the first projection lost printed text in two ways, and the coverage
  report listed neither:
  - In page file 0051 (Tableau 24), the last row's Objectif spécifique cell
    prints "Xayma njëg Calculer des prix" and then "Njëgu njënd, njëgu ndikk,
    fere". `domain.json` kept the first two parts and dropped the second line.
  - The Contenus and Durée cells of the 12 integration rows in Tableaux 16–27
    were left null, though each prints text (24 cells).

  The second projection lists the header rows of the 12 numeric and
  problem-solving palier tables as uncited, but not those of the 12 geometry and
  measurement tables, which no value cites either.

- **Also in Afrikaans math (`afrikaans_math_grade_1_term_1.pdf`):** in page file
  0252, two worksheet cells print "Hoeveel is daar" and "How many", then three
  questions with Afrikaans and English on alternate lines, such as "agter die
  heining?" and "behind the fence?". `domain.json` kept only the first two lines
  of each cell, as `instruction_afrikaans` and `instruction_english`, and
  dropped the other six. The report lists neither cell. Issue 13 explains why
  the lines went missing.
- **Also in the 1965 IRS Form 1040A (`irs_form_1040a_1965_scan.pdf`):** the
  schema makes each checkbox a boolean, so `domain.json` keeps only `false` for
  each of its 12 checkboxes, not the label printed beside it, such as "c.
  Married filing separately—If your husband or wife is also filing a return give
  his or her first name and social security number." and the "Reimbursed
  Expenses" sentence on page index 1. The `form` and `exemptions` records cite
  each checkbox unit, so the report lists none of them.
- **Scope:** in the other test PDFs, the text the report hides reached the
  output some other way. In GPF it's mostly the tables' "x" marks, which other
  values repeat. In Pulaar, it's the lesson tabs and session badges that print
  again on later pages. The CAPS cells that lose words lose only labels such as
  "Minimum Time:", which were left out on purpose.
- **Cause:** `_uncited` treats a place as covered as soon as it is cited
  (`projecting/merging.py:1558`), and never looks inside it.
  - A cell cited by a quote counts as covered, however much of its text the
    quote leaves out.
  - The geometry and measurement palier records cite their whole table (such as
    `u-p0036-005`), so every row and cell in it counts as covered. The numeric
    and problem-solving records cite only rows.
- **Fix (needs a design decision):** one or both of these:
  - Decide whether a table's rows and cells are covered from the citations of
    copies and quotes only, not from a record's own citations.
  - List a cited place as partly covered when some of its words appear in no
    value that cites it.
- **Related:** issue 11's dropped empty cells also left the report clean.
- **Tests:** a table that a record cites whole, with one cell no value cites,
  lists that cell. A cell cited by a quote holding half its words is listed as
  partly covered.
- **Check:** delete `domain.json` and `domain_coverage.json`, then rerun
  projection. It should reuse every window answer at no cost. Confirm the report
  lists the header rows of all 24 palier tables. Do the same for Afrikaans math
  and confirm the report lists both page file 0252 cells as partly covered.

### 13. A schema split by language has no field for a cell that mixes languages

- **Seen:** the first proposal gave each bilingual cell a `_wolof` and a
  `_french` field. In 8 of the 12 integration rows in Tableaux 16–27, Wolof and
  French alternate on each line, as in "Mooñaale/ Intégration" followed by
  "Mooñaale ay yëngute bi jëkk/Intégration interdisciplinaire". Projection put
  each whole cell in `specific_objective_french` and left the Wolof field null.
  The page file 0051 cell in issue 12 lost its last Wolof line the same way. No
  review issue was raised.
- **Also in Afrikaans math:** the two page file 0252 cells in issue 12 alternate
  Afrikaans and English line by line. The schema gave them
  `instruction_afrikaans` and `instruction_english`. Projection quoted the first
  line into each field and dropped the other six. So this gap can lose text, as
  well as put it under the wrong language.
- **Scope:** Pulaar, IMNCI and the IRS Arabic and Chinese publications print
  each language of a bilingual cell as one unbroken stretch, and none of them
  has a case.
- **Cause:** the schema prompt says no field may hold the text of two languages
  (`proposing/prompts.py:507`). A quote must be one unbroken stretch of its
  places' lines (`projecting/validators.py:1046`), so neither language of an
  alternating cell can be quoted alone. Nothing checks a value's language
  against its field.
- **Fix:** a schema prompt rule: where a record gives a cell one field per
  language, also give it a field for the whole cell as printed, for cells whose
  languages cannot each be copied as one unbroken stretch.
- **Related:** issue 9, where the same rule pairs languages that projection
  fills in separate windows.
- **Workaround:** with this in `advanced.schema.instructions`, the second
  proposal added `specific_objective_mixed`, `contents_mixed` and
  `duration_mixed`. With a projection paragraph saying when to use them (see
  `wolof_math_config.yaml`), all 12 integration rows and the page file 0051 cell
  went into the mixed fields. All 1,521 values are exact copies, and no cited
  cell lost a word.

  ```text
  Most cells and statements print Wolof, then French, and each language gets
  its own field. Some cells in the Apprentissages ponctuels tables cannot be
  split that way. In the integration rows, Wolof and French alternate on each
  line, as in "Mooñaale/ Intégration" followed by "Mooñaale ay yëngute bi
  jëkk/Intégration interdisciplinaire". In the last row of Tableau 24, a
  Wolof line follows the French one. Give each row of these tables two more
  fields, specific_objective_mixed and contents_mixed, to hold a cell's
  whole text as printed when its Wolof and French cannot each be copied as
  one unbroken stretch. Keep the _wolof and _french fields for cells that
  split cleanly.
  ```

- **Check:** without the instructions, rerun the schema and projection and
  confirm the integration rows' text lands in a whole-cell field, not under
  French. Rerun the Afrikaans math schema and projection and confirm both page
  file 0252 cells keep all eight lines.

### 14. The survey takes a number in a table at the top of a page for a page number

- **Seen:** 16 `page_number_differs` issues, all false. The PDF prints no page
  numbers, and the survey says so. Each measured number is the 2 or 3 in the
  Objectif d'apprentissage column of the first row on a page where a table
  carries on, such as page file 0020. `pdf_facts.json` gives each one a
  numbering range of its own, "1 page measured".
- **Also in Pulaar:** the cover (page index 0) gives the year 2023 as a page
  number. No other test PDF takes a page number from its page text. The
  `page_number_differs` issues in Afrikaans math, CAPS English and the 1950 IRS
  Form 1040 come from page labels, a different path.
- **Cause:** `_number_candidates` takes any line in the top or bottom band that
  reads as a single number (`surveying/probe.py:887`). `_choose_text_numbers`
  keeps a candidate even when its offset matches no other page
  (`surveying/probe.py:294`).
- **Fix:** keep a number found in a page's text only when its style and offset
  match at least one other page.
- **Tests:** a page whose only top-band number matches no other page's offset
  gets no printed number. Pages that print 5, 6 and 7 at the bottom keep them.
- **Check:** rerun the survey and confirm the 16 issues are gone and Pulaar's
  cover has no printed number.

## Across the test PDFs

### 15. Extraction keeps no formatting, so meaning carried by color or bold is lost

- **Seen:** IMNCI's classification charts color each row by urgency: pink for
  urgent referral, yellow for specific treatment, green for home care. The fills
  are drawn on page indexes 5–13 and 24–37. Twelve chart pages, such as page
  files 0005–0009, print "(Urgent pre-referral treatments are in bold print)",
  and page index 7 prints "Give first dose IM Ampicillin and Gentamicin" and
  "URGENTLY to hospital" in bold. `domain.json` keeps the note but neither the
  colors nor the bold.
- **Scope:** every test PDF's text layer has bold text except the 1965 scan, the
  Japanese gazette and the Chinese Pub 1. Italics are common in GPF math (3,273
  spans), Pulaar (4,302), GPF reading (1,077) and CAPS English (822). Whether
  the style carries meaning in those PDFs has not been checked.
- **Cause:** no step records style. The extraction prompt has no rule for bold,
  italic, underline or color (`extracting/prompts.py`), and items, entries and
  cells have no field for them (`extracting/schemas.py`). Projection works from
  text only, so a schema cannot ask for them either.
- **Fix (needs a design decision):**
  - What to keep: bold, italic, underline and strikethrough, text color, and the
    fill color of table cells and boxes.
  - How to hold it: style runs with offsets into the text, not Markdown marks,
    since the PDFs print literal asterisks, such as IMNCI's footnote marks and
    Afrikaans math's "EAT*".
  - Where it comes from: on a born-digital page, the text layer gives each
    span's font flags and color, and the page's drawings give fill colors, so
    code can fill or check them. A scanned page needs the model to read them
    from the image.
  - What follows: text hints, verbatim checks and assembly's comparisons ignore
    styles. Plain versions and translations keep each run on the matching words.
    Projection needs a way to carry styles, such as a styled copy or a schema
    field for a fill color.
- **Workaround:** none. No setting can keep a style, since no step has a place
  for it.
- **Cost:** changing the extraction schema and prompt means every page is
  extracted again, and every later step runs again. Make this change in the same
  version bump as issues 2–4.
- **Tests:** a table cell with a pink fill and a bold line comes back with its
  fill color and a bold run over that line. A line with a literal asterisk keeps
  the asterisk as text.
- **Check:** rerun IMNCI's extraction with `--pages 8,27` and confirm each
  classification row's fill color and the bold pre-referral treatments come
  back.

## 1965 IRS Form 1040A (`irs_form_1040a_1965_scan.pdf`)

### 16. The schema can keep a form's answers but not its printed prompts

- **Seen:** the proposal models the blank form as a filled-in return. Its 26
  text-entry fields, such as `name` and `wages_yours`, hold only what a filer
  writes ("the printed prompt is not part of the value"). The form is blank, so
  `domain.json` has none of them, and the printed prompts, such as "5. Enter
  total wages, salaries, tips, etc." and "Sign here ▶", appear nowhere in it.
  The coverage report lists 27 uncited places, the prompts and the item 14
  table's header row, but `run.json` lists no issue.
- **Scope:** it depends on the proposal. The 1950 Form 1040 proposal gave each
  fill-in line a `field` record with `prompt` and `value`, so all of its prompts
  reached `domain.json`.
- **Cause:** the schema prompt says every piece of content needs a place
  (`proposing/prompts.py:480`), but no check tests that a unit's text has a
  field. `check_sections` and `check_reach` look only at where sections and
  record types are mapped (`proposing/validators.py:1600`, `:1514`). After
  projection, a place no value cites goes only to `domain_coverage.json`.
  `run.json` gets a `window_uncited` issue only when a window cites nothing
  (`projecting/projection.py:600`).
- **Fix (needs a design decision):** one or both of these:
  - A schema prompt rule: a form field's printed prompt is content, so each
    fill-in field gets a field for its prompt next to its value.
  - After projection, add a review issue for each section with uncited places,
    so a gap like this shows in the run's review list.
- **Related:** issue 10, where a left-out section also shows only in the
  coverage report, after projection has been paid for.
- **Check:** rerun the schema and projection and confirm `domain.json` holds the
  27 prompts and the coverage report lists none.

## IRS Form W-9 (`irs_form_w9.pdf`)

### 17. The schema can split paragraphs and lists, losing their order

- **Seen:** the proposal's `instruction_section` holds a section's `paragraphs`
  and `lists` in two arrays. Each array keeps its own order, but `domain.json`
  cannot say where a list sits among the paragraphs. Under Purpose of Form, the
  page prints the "By signing the filled-out form, you:" list between the
  "Caution:" and "Note:" paragraphs, but `domain.json` gives all 9 paragraphs,
  then all 5 lists. Under Secure Your Tax Records From Identity Theft, the "To
  reduce your risk:" list follows the first paragraph but comes after all 9,
  including the 5 from page 6. Every unit is cited, so the coverage report and
  `run.json` list nothing.
- **Also in IRS Arabic (`irs_pub1_arabic.pdf`):** the order survived because
  that proposal gave each topic `paragraphs`, `bullet_items` and
  `paragraphs_after_list`. No topic has more than one list, so the three arrays
  read in page order. The W-9's Purpose of Form has five lists between
  paragraphs, which that design could not hold.
- **Also in the W-9 instructions (`irs_w9_instructions.pdf`):** that proposal
  used the first fix below. Each section has one `blocks` array, each block a
  paragraph, a list or a callout named by its `kind`, and all 25 sections keep
  page order. Substitute Form W-9 gives 3 paragraphs, a 4-entry list, 2
  paragraphs, a 2-entry list and 4 paragraphs, as printed. The 1–13 and A–M code
  lists are the exception: they moved to top-level arrays outside their
  sections.
- **Also in the rotated W-9 instructions (`irs_w9_instructions_rotated.pdf`):**
  the same pages gave a proposal with the split design. Each topic has
  `paragraphs`, `lists` and `callouts` arrays, and 10 of the 25 topics mix two
  or more of them. Substitute Form W-9 gives all 9 paragraphs, then the 4-entry
  and 2-entry lists. So whether the order survives can change from run to run on
  the same document.
- **Scope:** a reader can still rebuild the order from the citations in
  `domain.json` `strings`, which name the units that `document.json` lists in
  reading order. `value` alone cannot.
- **Cause:** the schema prompt has no rule for a section that mixes kinds of
  content (`proposing/prompts.py:476`). Merge sorts each array's items in
  reading order (`projecting/merging.py:1477`), but never across two arrays.
- **Fix (needs a design decision):** one of these:
  - A schema prompt rule: a section that mixes paragraphs, lists or tables keeps
    them in one array, each item a block with a field for its kind, so merge
    sorts them together.
  - Keep separate arrays, and document that the order comes from `strings`.
- **Check:** rerun the schema and projection and confirm Purpose of Form gives
  the "By signing the filled-out form, you:" list between the "Caution:" and
  "Note:" paragraphs.

## IRS W-9 instructions (`irs_w9_instructions.pdf`)

### 18. A page break can merge a list's lead-in into its first entry

- **Seen:** page index 0 ends with the Purpose paragraph that leads into a list,
  "…is subject to the withholding requirements under section 3406 (backup
  withholding), if:". Page index 1 starts with the list, "1. A payee fails to
  furnish a taxpayer identification number (TIN);". `page_breaks/0000-0001.json`
  joins the paragraph to entry 1 with `continue_entry`, so in `document.json`
  the paragraph starts a list entry that has no marker. Projection moved the
  paragraph back out on its own, but entry 1 got no marker back, so the Purpose
  list in `domain.json` gives the markers null, "2.", "3." and "4.". `run.json`
  lists no issue.
- **Also in the rotated W-9 instructions (`irs_w9_instructions_rotated.pdf`):**
  the same join and the same markers. That verdict's reason says "The colon
  leaves it unfinished."
- **Scope:** none of the other 16 runs with page breaks has a join that ends on
  a list entry with its own marker.
- **Cause:** the page-break prompt lets `continue_entry` run from a text item to
  the first entry of a list (`verifying/prompts.py:89`). Its rule for text that
  carries on asks only whether the text is unfinished (`:124`), and a lead-in
  that ends with a colon reads as unfinished. The rule that a new number starts
  a new entry covers an entry followed by an entry, not a lead-in followed by
  one. `_continue_entry_problems` checks which entries a join names, not whether
  the later one has its own marker (`verifying/validators.py:670`).
  `_answer_entry` takes the marker only from an entry's first source
  (`assembling/chains.py:283`), here the lead-in, so "1." is dropped.
- **Fix:** add a `joins` failure to `_continue_entry_problems` when the later
  end is a list entry with a marker, since a printed number or bullet starts a
  new entry. Add the same rule to the prompt, next to its rule for an entry with
  its own new number.
- **Tests:** a verdict that joins a text item to a list entry marked "1." fails
  the check. A join to a first entry with no marker passes.
- **Check:** rerun the page breaks, assembly and projection, and confirm
  `page_breaks/0000-0001.json` has no piece and the Purpose list's markers are
  "1." to "4.".

## Japanese Official Gazette (`japan_official_gazette_2019_extra_9.pdf`)

### 19. Boxes on vertical text miss their text, and a figure crop is cut

- **Seen:** the page is set in vertical columns about 8pt wide. For 8 vertical
  items whose characters the text layer places, the box starts 6–11pt left of
  the characters, and 6 of the boxes hold none of their characters' centers. The
  box of "元号を改める政令をここに公布する。" runs from x 389.7 to 400.4, but
  its column runs from 397.4 to 405.4. The masthead figure's box starts 10pt
  left of the logo and stops 5pt above the bottom of the publisher line, so
  `figures/p0000-003.png` loses the right edge of the logo's frame and the lower
  part of "独立行政法人国立印刷局". `run.json` lists no issue.
- **Related, in the survey of `mobayes.pdf`:** the survey's region for the
  appendix table of contents on page index 14 runs from y 293 to 586, but the
  contents run from y 139 ("Appendix overview") to y 592 ("D. Extended related
  work"). The box leaves out the heading, the opening sentence, all of section A
  and the B heading, and cuts through the last line. The survey model gives each
  region's box as fractions of the page (`surveying/prompts.py:108`), and
  `check_regions` tests only that the box is on the page
  (`surveying/validators.py:713`). Only the report reads survey regions
  (`report/html.py:1892`), so no later step is affected. With "Give each region
  a box that holds all of its content, from its heading to its last line." added
  to the survey instructions under issue 21, the box came out right, from y 119
  to 610. Four code-block regions in that survey are off at one edge: Algorithm
  1 (page index 17) runs to y 531, past its closing rule at 484; the Parsing
  Prompt box (18) stops at y 531, above its last line at 543; the Verbaliser
  Prompt box (18) starts at y 618, below its title bar at 603; and Algorithm 2
  (22) stops at y 341, cutting off lines 22 and 23.
- **Scope:** of the 14 text items whose text the layer holds, 6 have boxes that
  hold under 80% of it. On the W-9, the W-9 instructions, Chinese Pub 1 and the
  BLS slides, at most 4 items per PDF do, under 6%. This is the only test PDF
  set in vertical columns, so vertical text is a likely cause, but one page
  cannot prove it. On the mobayes paper, set in horizontal lines, 26 of 260 text
  items have boxes that hold under 80% of their words, and 8 hold none, such as
  the C.4 heading on page index 28. So vertical text is not the only cause.
- **Cause:** the model gives each box on a 1000-unit grid
  (`extracting/prompts.py:209`), and extraction keeps it as given. The only box
  check tests that its values are in order and on the page
  (`extracting/validators.py:232`). A figure is cut from its box with no margin
  (`extracting/extraction.py:217`).
- **Fix (needs a design decision):** one or more of these:
  - On a page with a text layer, move each text item's box onto the layer
    characters of its text, near where the model put it.
  - A hint that compares the layer's text inside each text item's box with the
    item's text, so a page like this one shows in the review list.
  - Cut figure crops with a margin, so a box a few points off still holds the
    whole figure.
- **Tests:** a text item whose box holds none of its layer characters is moved
  onto them or flagged, as decided. A box that holds them all is left as it is.
- **Check:** rerun extraction with `--pages 1` and confirm each vertical item's
  box holds its own column and `figures/p0000-003.png` shows the whole logo and
  publisher line.

### 20. A hidden signature field becomes a form-field review item

- **Seen:** `run.json` lists a `form_fields` item: "the form field 'Signature1'
  is on the page 1 time(s), but 0 field item(s) name it in fillable_name". The
  PDF's only form field is a signature field whose box in `pdf_facts.json` is
  [0.0, 842.0, 0.0, 842.0], a point at the page's bottom-left corner, so nothing
  of it shows. The survey's notes say it "has no visible content to extract."
- **Scope:** no other test PDF has a form field with a box of no width or
  height. The W-9's 23 fields all show and all match.
- **Cause:** `check_form_fields` leaves out only buttons
  (`extracting/validators.py:1190`). The prompt lists the same fields to the
  model (`extracting/prompts.py:396`), so this one goes in with a box of no
  size.
- **Fix:** leave out a field whose box has no width or height, both from the
  prompt's field list and from `check_form_fields`.
- **Tests:** a page whose only field has a box of no size gets no `form_fields`
  hint, and its prompt lists no field. A visible field is still listed and
  checked.
- **Check:** rerun extraction with `--pages 1` and confirm `run.json` has no
  `form_fields` item.

## MoBayes paper (`mobayes.pdf`)

### 21. Continuation notes can name printed page numbers, not page indexes

- **Seen:** 2 of the 13 continuation notes in `pdf_survey.json` name printed
  page numbers. "Page 4's 'Question selection' paragraph continues at the top of
  page 5" is the break from page index 3 to 4, which print 4 and 5. "The
  paragraph ending page 7 ('matches the frontier standalone's') continues on
  page 8 below Table 2" is the break from index 6 to 7. The other 11 notes use
  page indexes, such as "page 0". Every check passed and the survey lists no
  issue.
- **Also in the IRS Form W-9 (`irs_form_w9.pdf`):** every note that names a page
  uses printed numbers. "Pages 1-6 use two text columns" names a page 6 in a PDF
  whose indexes run from 0 to 5, and "The 'Purpose of Form' paragraph at the
  bottom of page 1 continues at the top of page 2" is the break from index 0
  to 1.
- **Scope:** the notes for Pulaar, Afrikaans math, IMNCI, the BLS slides and the
  W-9 instructions use page indexes. The other runs were not checked. The W-9's
  page-break verdicts for index 0 to 1, 1 to 2 and 2 to 3 match the pages
  despite its notes. Mobayes's page breaks ran on the notes from the workaround
  below, and all 42 verdicts match the pages.
- **Cause:** the survey prompt says page indexes start at 0 once, beside the
  page-range fields (`surveying/prompts.py:26`), and the continuation notes rule
  does not repeat it (`surveying/prompts.py:102`). Notes are free text
  (`surveying/schemas.py:662`), so no check can catch a printed number. The
  page-break step lists every note at every break and says "Their page numbers
  are page indexes, which start at 0" (`verifying/prompts.py:528`), so it would
  read mobayes's "page 7 … page 8" as the break from index 7 to 8, which does
  not carry on.
- **Fix:** in the continuation notes rule, tell the model to name pages by page
  index and not by the numbers printed on them. Raise `PROMPT_VERSION`
  (`surveying/prompts.py:164`), which makes every saved survey run again.
- **Related:** the mobayes survey also leaves out two breaks where a sentence
  carries on, from index 4 to 5 ("We use three / published patient simulators")
  and from 23 to 24 ("a single probability for binary / features"). Nothing
  checks that the notes cover every break, and this fix does not change that.
  The page-break reasons also name printed pages, in the W-9 ("on page 1" for
  the break from index 0 to 1) and in mobayes ("page 1 ends … page 2" for the
  same break).
- **Tests:** the survey prompt's continuation notes rule says to name pages by
  page index.
- **Workaround:** with this in `advanced.survey.instructions`, all 22 notes in
  the mobayes survey name page indexes and quote the words on each side of the
  break, and they cover every break where text carries on, including the two
  that were missing.

  ```text
  In continuation notes, name every page by its page index, which starts at
  0, never by the page number printed on it. In this PDF each page's index is
  one less than its printed number, so the page that prints 5 is page index 4.

  Check every break between two pages. Write a note for each break where a
  sentence, paragraph, list, table or boxed block carries on from one page to
  the next. In each note, give both page indexes and quote the last words
  before the break and the first words after it.
  ```

- **Check:** rerun the survey on `mobayes.pdf` and `irs_form_w9.pdf` and confirm
  every note names page indexes. The "Question selection" note should say page 3
  to 4, and the "Purpose of Form" note page 0 to 1.

### 22. A caption can name only one item, so a table printed in parts loses its link

- **Seen:** Table 7 on page index 28 is printed as two grids under one caption.
  The top grid's columns are System, Accuracy and Selective Diagnosis, and the
  bottom grid's are Prevalence, GPT-5.4 ecosystem and Gemini 3.1 ecosystem.
  Extraction gives them as two table items, `p0028-002` and `p0028-003`, and the
  caption "Table 7: LLM-generated KB experiments, full results." sets
  `caption_of` to the top one only. In `document.json` no caption points at
  `u-p0028-003`. The first extraction run also gave Figure 5 on page index 23 as
  two figure items, one per panel, with the caption on the left panel and
  nothing on the right one. Every check passed and `run.json` lists no issue.
- **Scope:** a scan of the other 16 runs found no table or figure split this
  way. Its only hits, in Afrikaans math, are separate photos, each with a speech
  bubble as its caption. Later steps made up for it in mobayes. The schema gave
  each table a list of grids, naming Table 7 as the example, and projection put
  both grids into Table 7.
- **Cause:** `caption_of` holds one ref (`extracting/schemas.py:205`), and the
  caption rule says to set it to "that item's ref"
  (`extracting/prompts.py:173`). `check_captions` accepts one item on the page
  that is not a caption (`extracting/validators.py:1023`). `link_captions` maps
  that item to one unit (`assembling/chains.py:3151`), and `Unit.caption_of`
  holds one unit ID (`assembling/schemas.py:1288`). Pointing the caption at a
  container would not help. A container is a bordered or shaded box
  (`extracting/prompts.py:193`), and Table 7's grids and Figure 5's panels have
  no box around them.
- **Fix:** make `caption_of` a list of the refs of every item the caption
  labels, in the page answer, the page file and `Unit`. In the caption rule,
  tell the model to list each part when one caption labels a table or figure
  printed in parts. Check each ref in `check_captions` and map each one in
  `link_captions`. Update the readers in `extracting/extraction.py:443`,
  `verifying/prompts.py:367`, `assembling/prompts.py:1170`,
  `projecting/prompts.py:412` and `report/html.py:1560` and `:2975`. Raise
  `PROMPT_VERSION` in `extracting/prompts.py:246` and
  `assembling/prompts.py:281`, which makes every saved page and assembly answer
  run again.
- **Workaround:** with this in `advanced.extraction.instructions`, Figure 5 is
  one figure item that covers both panels, and its caption points at it. There
  is no workaround for Table 7. Making it one table item would put the bottom
  grid's header rows in the middle of its body.

  ```text
  When one caption describes several pictures side by side, such as panels
  marked left and right, give them one figure item whose box covers every
  panel, and describe each panel in its description.
  ```

- **Tests:** a caption whose `caption_of` lists two tables on the page passes
  `check_captions`. A list that names a ref not on the page, another caption or
  the caption itself fails. `link_captions` maps both refs to their units.
- **Check:** rerun extraction and assembly on `mobayes.pdf` and confirm Table
  7's caption names both `u-p0028-002` and `u-p0028-003`. Rerun extraction and
  assembly on `gpf_reading.pdf`, which has 47 captions, and confirm each caption
  still names its one item.

### 23. Every `new_entry` page break needs a second request

- **Seen:** all 6 `new_entry` breaks in `mobayes.pdf` took two requests: page
  indexes 10 to 11, 11 to 12, 12 to 13 and 13 to 14 in the references, and 33 to
  34 and 39 to 40. Every check in their verdict files shows 2 attempts and no
  failures, and every saved piece has `earlier_entry` and `later_entry` null.
  `run.json` lists no issue. The rejected first verdicts are not saved. A
  verdict file keeps only the accepted verdict's failures
  (`verifying/llm.py:279`), and the log goes to stderr.
- **Also in:** every other run with a `new_entry` break. CAPS English took two
  requests on 12 of its 13 such breaks and three on the break from 7 to 8. GPF
  math (2 breaks), GPF reading (2), IMNCI (1) and the IRS Form W-9 (1) took two
  requests on each. The older CAPS `_v1` and `_v2` runs and `imnci_v1` show the
  same.
- **Scope:** 25 of 25 `new_entry` breaks needed a retry, and none of those
  breaks has a second join. `continue_entry`, which sets the entry fields, never
  needed one (0 of 6), and neither did `continue_text` (0 of 38). All six runs
  are pydelity 0.7.1. The 26 extra requests cost $0.32 in all, $0.07 for
  mobayes, because the second request mostly reads from the prompt cache. Each
  one still adds a round trip.
- **Cause:** inferred, since the first verdicts are not saved. The piece schema
  tells the model to set `earlier_entry` when a piece ends in a list entry and
  `later_entry` when it starts in one (`verifying/schemas.py:244` and `:254`). A
  `new_entry` piece always runs from a list's last entry to a list's first
  entry, so a model that follows the schema sets both. `_JOIN_FIELDS` gives
  `new_entry` no fields (`verifying/validators.py:89`), so
  `_join_field_problems` fails the verdict with "uses new_entry, so
  earlier_entry must be null" (`verifying/validators.py:1553`). The prompt's
  `new_entry` line names no fields (`verifying/prompts.py:92`). Only the general
  rule to set unused fields to null covers it (`:101`).
- **Fix:** say in both field descriptions that only `continue_entry` sets them
  and that they are null for every other join. Add to the prompt's `new_entry`
  line that it leaves `earlier_entry` and `later_entry` null. The saved verdicts
  are already correct, so they do not need to run again.
- **Tests:** the descriptions of `earlier_entry` and `later_entry` name
  `continue_entry` as the only join that sets them, and the prompt's `new_entry`
  line says to leave them null.
- **Check:** before the fix, rerun the page breaks on `gpf_math.pdf` with
  `--overwrite --verbose`. Confirm that the first verdict at 3 to 4 and at 12 to
  13 fails `joins` on `earlier_entry` or `later_entry`. After the fix, rerun the
  page breaks on `mobayes.pdf` and confirm that `cost.jsonl` has one request for
  each of the 6 `new_entry` breaks and that their joins are unchanged.

## 1950 IRS Form 1040 (`irs_form_1040_1950.pdf`)

### 24. With the spelling guide on, extraction drops printed symbols the text layer lacks

- **Seen:** the form prints 12 symbols that its text layer does not store: 8
  check boxes in the exemptions table ("Yes ☐ No ☐", page index 0), and 3 arrows
  in "Enter total here →" and a star in "☆ GPO 16—62581–1" (page index 1). The
  stored lines have the words without the symbols, as in "Enter total here". The
  saved run, made before the guide, kept all 12. Two runs with the guide on
  dropped the 8 boxes and the 3 arrows, so the exemptions cells read "Yes" and
  "No" with no boxes. The first run also dropped the star, and the second kept
  it.
- **Also in 1965 Form 1040A (`irs_form_1040a_1965_scan.pdf`):** the saved run
  has 15 ▶ and 1 ◀. The run with the guide on has 5 ▶ and no ◀, and page file
  0000 has none left. This scan has no readable text layer, so no guide lines
  are sent. But the rules include both guide paragraphs whenever the setting is
  on (`extracting/prompts.py:495`), so the rule text alone may cause part of the
  drop. One run cannot tell this apart from ordinary model variance.
- **Cause:** inferred, since the model gives no reasons. The guide paragraph
  says the image decides "how many symbols there are" and to never copy stored
  text that the image does not show (`extracting/prompts.py:246`). It does not
  cover the reverse case, a symbol the image shows that the stored line lacks.
  The text hints cannot see the loss, since `comparison_form` keeps only
  letters, marks and digits (`extracting/text_layer.py:39`).
- **Fix (needs a scope decision):** add to the guide paragraph that every symbol
  the image shows is written, even when the stored text lacks it, such as a
  check box, arrow or star drawn as a graphic.
  - Optional: send the guide paragraphs only with pages that get guide lines, so
    a scan gets the same rules as with the guide off.
- **Cost:** a change to the extraction prompt means every page is extracted
  again, and projection asks every window again.
- **Tests:** the guide paragraph says to write a symbol the image shows when the
  stored text lacks it. With the optional change, a page with no guide lines
  gets the guide-off paragraph.
- **Check:** rerun `irs_form_1040_1950.pdf` twice and confirm both runs keep the
  8 ☐, the 3 → and the ☆. Rerun `irs_form_1040a_1965_scan.pdf` and compare its ▶
  and ◀ counts with the saved run.

## Afrikaans Grade 1 math, rerun without instructions (`afrikaans_math_grade_1_term_1.pdf`)

### 25. A figure whose text alternates languages has no field that can hold it

- **Seen:** the run without instructions (run `20261215T184217Z-5d38392e`)
  extracted the written-assessment pages and many worksheets as figures. Their
  printed text alternates Afrikaans and English line by line, as in "Hoeveel is
  daar", "How many", "binne-in die bak?", "inside the bowl?" (page index 252).
  The schema's shared `figure` record gives `text_af`, `text_en` and
  `text_other`, and no field for the whole text. Of 110 figures with lines in
  both languages:
  - 33 lost text. Projection quoted one stretch per language and dropped the
    rest. Page index 252 kept only its title in each language, and every
    question line is gone. Coverage lists these as partly covered (77 figures in
    all).
  - 65 put the whole text, English included, in `text_af` and left `text_en`
    null, as on page index 64. Nothing flags these.
  - 12 print each language as one block and split cleanly.
- **Scope:** the 14 written-assessment pages (page indexes 241–254) and most
  worksheets in this guide. The other test PDFs are not checked yet.
- **Cause:** the schema prompt says no field may hold the text of two languages
  (`proposing/prompts.py:514`). Its one exception, a field for the whole cell as
  printed (issue 13, `proposing/prompts.py:519`), covers table cells only. A
  quote must be one unbroken stretch of its places' lines
  (`projecting/validators.py:1082`), so neither language of an alternating
  figure can be quoted whole. Nothing checks a value's language against its
  field.
- **Fix (needs a scope decision):** one of these:
  - Widen issue 13's rule from table cells to any text the schema splits by
    language, a figure's text included. Where a record gives a text one field
    per language, it also gives a field for the whole text as printed, filled
    only when the languages cannot each be copied as one unbroken stretch.
  - Let a field per language take several quotes from one place, joined in
    printed order. This changes projection and the verbatim check, not only the
    prompt.
- **Related:** issue 13. Its check asks that both page file 0252 cells keep all
  eight lines. In this run extraction made page index 252 a figure, so the cell
  rule never applied and the check fails. The saved run, whose instructions
  split worksheet questions by language, hit the same limit. Its one verbatim
  retry was the quote "Hoeveel is daar? Omkring die naam van die vorm.", two
  Afrikaans lines with "How many?" printed between them (page index 149).
- **Workaround (untested):** a paragraph in `advanced.schema.instructions` that
  asks for a whole-text field on each figure, filled when its Afrikaans and
  English lines alternate.
- **Cost:** a change to the schema prompt means the schema step and every
  projection window run again.
- **Tests:** the schema prompt's whole-text rule covers any text split by
  language, a figure's text included, not only table cells.
- **Check:** without instructions, rerun the Afrikaans schema and projection.
  Confirm the page index 252 figure keeps all its lines, and that no figure puts
  English text in `text_af`.
- **After the fix:** the rerun without instructions (run
  `20261215T222449Z-653ed6ed`, schema and projection only) passes the check. The
  page index 252 figure keeps all 32 lines in `as_printed`, and no figure puts
  English text in its Afrikaans field. The schema gives the whole-text field,
  `as_printed`, only to its shared `bilingual_text` record and to table cells.
  Other records still give a text one field per language with no whole-text
  field: the table and list headings (`heading_afrikaans`, `heading_english`),
  the week titles (`weeks[].title_afrikaans`, `title_english`) and the day
  labels and titles (`weeks[].days[].day_label_afrikaans`, `day_label_english`,
  `title_afrikaans`, `title_english`).
  - Cause: inferred. The schema prompt asks for the field on every record that
    gives a text one field per language (`proposing/prompts.py:519`), but its
    examples name only a table cell and a figure's text.
  - Effect: no heading or title text is lost in this run. The heading
    "Skriftelike assessering • Written assessment" prints both languages on one
    line (odd page indexes 243 to 253). It is copied nowhere, as in the earlier
    run, and it is unclear whether the gap is the cause.
  - Fix (needs a scope decision): name a heading and a title among the prompt's
    examples, so the rule reads as covering every text a record splits by
    language.
  - Check: rerun the Afrikaans schema without instructions. Confirm that every
    record that gives a text one field per language also has a whole-text field.
- **After the fix (issue 28):** two document-only runs of each form, in new
  folders (`irs_form_1040a_1965_scan_fix28_1`, `_2`,
  `irs_form_1040_1950_fix28_1`, `_2`). Both scan runs keep 9 ▶ and 1 ◀ on page
  index 0 and 10 ▶ on page index 1; the first also writes the arrow after "Check
  boxes which apply". Both 1950 runs keep issue 24's 12 symbols and the 3
  pointers on page index 0, though the arrow characters differ between runs (→,
  ⟶, ➝, ➔).vvvvvvv
- **After the second fix (issue 25):** a schema-only rerun without instructions
  (`afrikaans_math_grade_1_term_1_fixes3`). Section headings, blocks, list
  items, table cells and most front-matter texts now get a whole-text (`_mixed`)
  field, `heading_mixed` included. Four texts split by language still have none:
  the cover title, the book type, the credits paragraph and the section label.
  Each holds text printed in one language at a time, so no text is lost. Kept as
  is.

### 26. The schema and projection prompts disagree on full-width table rows

- **Seen:** the weekly timetable prints 9 rows whose only cell spans all 6
  columns, such as the title row, "MONDELING" / "ORAL" and the three
  "OORGANGSTYD" / "TRANSITION" rows. In one run with one schema, projection gave
  each of these rows in the Afrikaans timetable (page index 19) as one cell, as
  in `["MONDELING"]`. It gave each in the English timetable (page index 20) as 6
  copies, as in `["ORAL", "ORAL", "ORAL", "ORAL", "ORAL", "ORAL"]`. The other 14
  rows have the same shape in both. No text is lost, but two tables of the same
  kind come out in different shapes. A reader that takes `cells[0]` as the time
  slot gets "ORAL" in English and a one-cell row in Afrikaans.
- **Scope:** any table with a full-width row, when the schema gives rows as a
  list of cells. Seen in this guide. The other test PDFs are not checked yet.
- **Cause:** issue 11's fix added both rules, and they disagree. The schema
  prompt says a cell covered by a spanning cell repeats that cell's text, with
  no exception, and asks the model to say so in the cells' description
  (`proposing/prompts.py:539`). This schema's cells description says "A cell
  covered by a spanning cell repeats that cell's text." The projection prompt
  says a row whose only cell spans the whole table stays one cell
  (`projecting/prompts.py:200`). The projection model sees both, and the two
  windows followed different rules.
- **Fix (needs a scope decision):** make the two prompts state one rule. Either
  add the full-width exception to the schema prompt's table-rows paragraph, so
  the cells' description carries it, or drop the exception from the projection
  prompt.
- **Related:** issue 11. Its projection-only workaround kept full-width group
  labels such as "Prompt-based" as one cell in mobayes, where the schema said
  nothing about spans.
- **Cost:** a change to the schema prompt means the schema step and every
  projection window run again. A change to the projection prompt alone reruns
  only projection.
- **Tests:** the schema and projection prompts state the same rule for a row
  whose only cell spans the whole table.
- **Check:** rerun the Afrikaans schema and projection. Confirm both timetables
  give their 9 full-width rows the same shape.

## CI Wolof teacher's guide, weeks 12–13, on OpenAI (`ci_wolof_weeks_12_13.pdf`)

### 27. Projection fails on every OpenAI model before its first answer

- **Seen:** the run on `openai:gpt-6.2-astra` (run `20261215T194648Z-c9618bc2`)
  finished the survey, extraction, page breaks, assembly and the domain schema
  ($20.67). Projection then failed on its first window with "Invalid schema for
  response_format 'WindowAnswer': In context=(), schema must have a 'type' key.
  The request was for projection, projector, section:u-p0002-034." The section
  is only the first window to fail, and any window fails the same way. The run
  ended `failed` with no projection output. OpenAI rejected the request before
  the model ran, so projection cost nothing.
- **Scope:** every projection window on an OpenAI model, whatever the PDF. The
  projection verifier's answer, `WindowVerifierVerdict`, holds a `WindowAnswer`
  and fails the same way when verification is on. Anthropic runs are not
  affected. Other providers that take the schema natively are not checked yet.
- **Cause:** `WindowAnswer.value` is typed `JsonValue`
  (`projecting/schemas.py:359`), because its shape depends on each PDF's domain
  schema. Pydantic writes "any JSON" as an empty schema,
  `"$defs": {"JsonValue": {}}`, the only node in the schema with no `type`. For
  OpenAI, pydelity asks for native structured output
  (`providers/factory.py:198`), so the schema goes to the API as
  `response_format`. Anthropic's profile asks for prompted output, so its schema
  stays in the prompt and the API never checks it. pydantic-ai's OpenAI schema
  transformer doesn't count a definition with no type as a problem for strict
  mode, so it sends the schema with `strict: true`. OpenAI's strict mode needs a
  `type` on every subschema, and on every object a full property list with
  `additionalProperties: false`, so "any JSON" can't be written in strict mode
  at all. The schema step's answer has the same empty definition
  (`domain_schema: dict[str, JsonValue]`, `proposing/schemas.py:112`) and worked
  in this run: pydantic-ai counts its free-form object as unfit for strict mode
  and sends it with `strict: false`. The problem dates from when projection was
  added (#42).
- **Fix (needs a scope decision):** one of these:
  - Keep native output for projection but send it with `strict=False`, as the
    schema step already is. pydantic-ai's `NativeOutput` takes `strict`. The
    schema step shows that OpenAI accepts the empty definition when strict is
    off.
  - Ask for projection's answers, the projector's and the verifier's, as
    prompted output on every provider, as Anthropic already does. Projection's
    own checks already test the value against the domain schema.
- **Workaround:** run the PDF with an Anthropic model. `--model` sets every
  step, so the whole PDF runs again.
- **Cost:** a code change only, with no prompt change. Rerunning the same
  command should reuse the survey through the domain schema and run only
  projection.
- **Tests:** the projector's and the verifier's agents, built for an OpenAI
  model, ask for output that is either prompted or not sent as strict, checked
  without calling the API.
- **Check:** rerun the ci_wolof command on `openai:gpt-6.2-astra`. Confirm that
  projection writes its windows and `domain.json`, and that OpenAI rejects no
  request for its schema.

## 1965 IRS Form 1040A, rerun after issue 24's fix (`irs_form_1040a_1965_scan.pdf`)

### 28. Pages without guide lines get no rule to write printed symbols

- **Seen:** after issue 24's fix, the run with the guide on (run
  `20261215T222117Z-c9c51776`) kept every pointer on page index 1 and none on
  page index 0. Page index 0 prints 9 ▶, after "Yours" and "Wife's" in items 5
  and 6 and after items 7 to 11, and 1 ◀ beside the spouse line. Its field
  prompts read "Wife's", "6. Interest and dividends Yours" and "7. Total income
  (add items 5 and 6)", with no ▶. No run writes the arrow after "Check boxes
  which apply" on page index 1. All runs had the same page images and model:
  - Before the guide (run `20261213T120730Z-0319e998`): page index 0 kept all
    10, and page index 1 kept 6 of its 10 ▶.
  - Guide on, before the fix (run `20261215T011916Z-7c1a41d4`): none on page
    index 0, and 5 ▶ on page index 1.
  - Guide on, after the fix: none on page index 0, and all 10 ▶ on page index 1.
- **Also in 1950 Form 1040 (`irs_form_1040_1950.pdf`):** page index 0 prints 3
  symbols that issue 24 doesn't list: an arrow after "Enter here total number of
  exemptions claimed (…)", an arrow after "Enter total here" in the tax-due
  block, and a pointer before "To assure any benefits". Of the five saved runs,
  only the second run after the fix (run `20261215T221459Z-734cef79`) writes
  them. The first run after the fix (run `20261215T221017Z-bf091de4`) had the
  same rules and left out all 3.
- **Scope:** symbols drawn as graphics, such as pointers, arrows, check boxes
  and stars, on any page that gets no guide lines. That is a scan, a page whose
  stored text is unreadable, or any page with
  `advanced.extraction.spelling_guide` off. Most of the lost symbols end a
  field's prompt. The other test PDFs are not checked yet.
- **Cause:** inferred, since the model gives no reasons. Issue 24's fix put
  "Write every symbol the image shows" and its check box, arrow and star example
  in the guide paragraph (`extracting/prompts.py:256`), which goes only with
  guide lines (`extracting/prompts.py:501`). The rules every page gets ask for
  text "exactly as printed" (`extracting/prompts.py:160`), and the notation rule
  names math symbols only (`extracting/prompts.py:165`). Neither names a symbol
  drawn as a graphic. The field rule asks for "its printed label or question as
  prompt" (`extracting/prompts.py:194`), and a pointer at the entry space can be
  read as no part of the label. With no rule, the model decides for each page.
  Both runs with the guide on dropped all 10 pointers on page index 0 together.
- **Fix (needs a scope decision):** move the general part of the symbol sentence
  from the guide paragraph to the Text rule that every page gets. Every symbol
  the image shows is written, with the character the image shows, such as a
  check box, an arrow, a pointer or a star drawn as a graphic. The guide
  paragraph keeps only the part on a symbol the stored text lacks. Drawn lines
  and rules stay ignored (`extracting/prompts.py:242`).
  - Optional: the field rule says a prompt keeps the symbols printed with it,
    such as a pointer to the entry space.
- **Related:** issue 24. Its check counts only the 12 symbols it lists, and the
  1965 scan gets only its optional change, the guide-off rules.
- **Workaround (untested):** a paragraph in `advanced.extraction.instructions`
  that asks to write every printed pointer, arrow, check box and star.
- **Cost:** a change to the extraction prompt means every page is extracted
  again, and every later step runs again. `PROMPT_VERSION` stays at 1, so a
  saved run shows the change only in a new output folder, with `--overwrite`, or
  after deleting its page files.
- **Tests:** the rules sent with guide lines and the rules sent without them
  both say that every symbol the image shows is written, such as a check box, an
  arrow, a pointer or a star. With the optional change, the field rule says a
  prompt keeps its printed symbols.
- **Check:** rerun `irs_form_1040a_1965_scan.pdf` twice. Confirm both runs keep
  the 9 ▶ and 1 ◀ on page index 0 and the 10 ▶ on page index 1. Rerun
  `irs_form_1040_1950.pdf` twice. Confirm both runs keep issue 24's 12 symbols
  and the 3 pointers on page index 0.
