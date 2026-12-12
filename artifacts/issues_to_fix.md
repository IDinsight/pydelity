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
- **Cause:** extraction sends only the page image. Of the stored text it sends
  just the repeated lines and form values (`extracting/prompts.py:361`). The
  text hints flag a line only when fewer than half its three-letter runs match
  (`_FOUND_SHARE` in `extracting/validators.py`), so a one-letter error never
  shows.
- **Fix (needs a design decision):** when the page's text layer is readable,
  send its lines with the image as a spelling guide.
  - The image decides content, order, layout and symbols.
  - For a word the image shows, use the stored letters.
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

### 4. Extraction sometimes writes a superscript as a plain digit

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
- **Cause:** the extraction prompt has no rule for superscripts
  (`extracting/prompts.py`). The text layer stores them as ordinary digits, so
  issue 2's text-layer guide would not catch this.
- **Fix:** add an extraction rule: write a raised digit, sign or letter as its
  Unicode superscript form, such as 8², 10⁻² and m³, also when it wraps onto the
  next line. Assembly's plain versions keep exponents (8² stays 8²) and still
  drop superscript footnote marks. `comparison_form` applies NFKC, which turns ²
  back into 2, so the text hints still match.
- **Cost:** bumping the extraction prompt version means every page is extracted
  again, and the later steps run again. Make this change in the same version
  bump as issues 2 and 3.
- **Check:** rerun extraction on `gpf_math.pdf` with `--pages 40,151` and
  confirm page file 0039 has 8² and 0150 has 10⁻². On `gpf_reading.pdf`, page
  files 0010–0013, 0079, 0080 and 0095 write each footnote mark as a
  superscript, and 0128 has m³.
