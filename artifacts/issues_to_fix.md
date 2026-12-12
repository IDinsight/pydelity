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
