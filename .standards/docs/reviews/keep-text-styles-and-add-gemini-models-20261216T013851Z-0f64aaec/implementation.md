<!-- STANDARDS
Artifact: REVIEW
Cycle: keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec` `ReviewKind`: `IMPLEMENTATION`
`Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`. Current
  acceptance set: `AC-002` to `AC-033` and `AC-035` to `AC-039`. `AC-001` and
  `AC-034` are retired. The set is unchanged since the first pass.
- Contract (git blob hashes, first 12 characters): scope `77ed595c720b`
  (unchanged), architecture `bf2ca8bef541` (Architect's revision `4effed4` for
  F-001 and F-002, adding build step 13), development plan `2b51e50adf5c`
  (`COMPLETE`, DEV-001 to DEV-022 `DONE`), verification report `9d412d319180`
  (`REVERIFY`, `COMPLETE`, `FULL`), `.standards/CONTEXT.md` `02d99ef5a6ef`,
  `artifacts/decisions_and_backlog.md` `ce4639cf9861`. Each matches the
  identity the verification report records.
- Repository: `HEAD` `92e709a` on `tz6/issues-to-fix`. Comparison range
  `a7c73ad..92e709a` (`a7c73ad` installs STANDARDS on top of release 0.8.0,
  `2dd74be`; the cycle's first commit is `38f6d77`). Since the first pass of
  this review (`8635d2a`, recorded in `e220c6c`), build step 13 changed three
  source files: `src/pydelity/styles.py` `d790e85b7407` (`8f054fb`),
  `src/pydelity/extracting/text_layer.py` `9152ffc54ebf` and
  `src/pydelity/extracting/validators.py` `8b356669c84a` (`572ec7c`). Tester
  changed four test files, committed in `92e709a`:
  `tests/pydelity/extracting/conftest.py` `858718f3a771`, `test_extraction.py`
  `4d36e153c829`, `test_text_layer.py` `207f2ecd8c70` and `test_validators.py`
  `e5acf90fa04f`. Their hashes match the ones the verification report lists as
  uncommitted. Nothing else under `src`, `scripts`, `examples`, `tests`, CI,
  `pyproject.toml` or `uv.lock` changed. Working tree: clean apart from this
  report and `.standards/STATE.md`.
- Project references loaded: `NONE` (no `.standards/project-references/`).
- Session: this re-review runs in a conversation that holds none of the
  authoring history of the design revision, build step 13 or Tester's rerun.
  Model identities of the authoring sessions are not recorded, so no model
  comparison is made.

## Contract and Evidence Assessment

"Tester" means the formal evidence in the verification report, rechecked here
for applicability. "Reviewer" means this review's own inspection and
diagnostics, which support the review and do not replace Tester's evidence.

Rows other than `AC-006` keep the first pass's disposition. Build step 13
changes only `colors_alike`, whose callers are `_line_styles` in
`extracting/text_layer.py` and `_colors_differ` in `extracting/validators.py`,
which only `styles_differ` and `fills_differ` use, and `PageText.measured`,
`styled_lines` and `fills`, which only those two hints read. So the evidence
for every other row rests on inputs step 13 does not reach, and the rerun suite
(619 passed) still passes it.

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-033 / style contract, pieces to runs | Tester: styled-answer and bad-pieces extraction tests. Reviewer (first pass): `styles.py` (`runs_from_pieces`, `normalize_runs`), extraction conversion; every run in the four IMNCI runs checked against the contract | Supported |
| AC-002, AC-004 / fills, white as no fill | Tester: styled-answer test, AC-028 runs. Reviewer (first pass): `parse_fill`; no stored `#ffffff` in the three AC-028 runs | Supported |
| AC-003 / scanned pages | Tester: blank-page styled extraction. A page with no text layer is now not measured, so both style hints are empty, as before | Supported |
| AC-005 / text unchanged, no marks | Tester: literal asterisk kept. Reviewer: pieces must join to the text exactly | Supported |
| AC-006 / hints, one matcher, underline routes, white shapes | Tester: hint tests `[on]`/`[off]`, matcher, white box, underline routes, real pages recomputed; IMNCI's styled lines and fills identical on `572ec7c` on all 94 pages | Supported. False hints N-4, N-5, N-8 stay limitations below |
| AC-006 / near-black colors alike (design, `gpf_reading` criterion) | Tester: `colors_alike` doctests, 1,444-page sweep, `styles_differ` on `gpf_reading` pages 16 and 17. Reviewer: code read, own sweep of `data/` | Supported. F-001 resolved |
| AC-006 / mostly invisible text gets neither hint (design criterion) | Tester: `test_a_page_whose_text_is_written_invisibly_over_an_image_gets_no_style_hints`, render-mode-3 copy of IMNCI page 27, the test's validity checks against altered code. Reviewer: code read, tesseract OCR of IMNCI pages 8, 27 and 53 | Supported. F-002 resolved |
| AC-007, AC-017 / checks read text only | Tester: page-break and domain-schema/projection tests on styled and plain input | Supported |
| AC-008, AC-009 / joins and fills in `document.json` | Tester: assembly and chain tests. Reviewer (first pass): `chains._join`, `_joined_text`, `ChainContext.text`, `merge_containers`, `StyledText.join` | Supported |
| AC-010, AC-011, AC-012 / plain versions, translations, keys | Tester: assembly and translation tests | Supported |
| AC-013, AC-014 / pack and windows | Tester: domain-schema and projection tests | Supported |
| AC-015, AC-016 / `domain.json` strings | Tester: projection test. Reviewer (first pass): `merging._resolve`, `_printed_lines`, `_holder_fill`, `_string_record`, `places._box_holders`; `imnci_gemini` strings' runs all inside their strings | Supported |
| AC-018, AC-019, AC-024 / Gemini every step, thinking levels, prompted output | Tester: ledger-model tests on three models, streaming test, real AC-028/AC-029 runs | Supported |
| AC-020 / `GOOGLE_API_KEY` | Tester: missing-key CLI test. Reviewer: `check_env_template.py` exit 0 (first pass; the script and `ProviderEnv` are unchanged) | Supported |
| AC-021 / Gemini uploads | Tester: upload tests `[google]` | Supported |
| AC-022 / pricing, ledger, `max_cost`, estimate | Tester: budget and estimate tests. Reviewer (first pass): every Gemini ledger line in the real runs priced by `genai-prices 0.3.0`, none at zero | Supported |
| AC-023 / context-window fallbacks | Tester: long-PDF test `[google]` | Supported |
| AC-025 / page images unchanged | Tester: 3,136-case comparison (reused, inputs unchanged). Reviewer (first pass): `_fits_every_provider` is equivalent for profiles that state limits | Supported |
| AC-026 / CI smoke on Gemini | Tester: `just build` and smoke script on `bf90ed7`, reused. Script, stand-in, CI step, `pyproject.toml` and `uv.lock` are unchanged since | Supported |
| AC-027 / native schema check | Tester: no Gemini request carries `responseJsonSchema` or `responseSchema` | Not triggered, as the design says |
| AC-028 / IMNCI pages 8 and 27 on three providers | User confirmed on review; Tester inspected the runs on `cbe0a23` and shows IMNCI's measurement unchanged on `572ec7c` | Supported |
| AC-029 / every step on `gemini-4-neon` | User accepted the output as made; Tester inspected it. Run predates build steps 12 and 13 (N-6), as the design keeps it | Supported |
| AC-030, AC-031, AC-032, AC-038 / documentation | None in this phase | Permitted later dependency: Documenter |
| AC-035, AC-036 / setting off | Tester: end-to-end off-mode test over every step's requests and outputs. With styles off, `read_page_text` reads no styled blocks and no drawings, as before | Supported |
| AC-037 / changing the setting reruns | Tester: `[on]` and `[off]` runner tests | Supported |
| AC-039 / setting, keyword, CLI flag | Tester: loading and CLI tests | Supported |

Technical acceptance criteria in the design (`AC-005`/`AC-033` run form, the
`AC-006` hint rules including the two new ones, `AC-002` no white fill,
`AC-018` streaming and room, `AC-007`/`AC-017`, `AC-008`, `AC-010`/`AC-011`,
`AC-012`, `AC-015`, `AC-019`, `AC-024`/`AC-027`, `AC-025`, `AC-035` to
`AC-039`) map to the same evidence.

## Checks and Results

### Current: re-review on `92e709a`

All commands ran on 2026-12-16 from the repository root on `92e709a`, with a
clean tree: macOS, Python 3.13.9 in `.venv`, PyMuPDF 2.1 (MuPDF 1.28.6),
pydantic-ai 2.81.0, google-genai 3.10.0.

- `node .standards/bin/check.mjs`: passed, before the review and before the
  handoff.
- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`:
  619 passed, 71 warnings (exit 0). Same count as Tester's.
- `.venv/bin/python -m pytest -q -p no:cacheprovider -p no:randomly --doctest-modules src`:
  124 passed, 1 skipped, the new `colors_alike` cases among them.
- `ruff check`, `ruff format --check` (155 files), `ty check` and
  `interrogate` (100%) over `examples scripts src tests`: all pass.
- Scratch `nb_sweep.py` (session scratchpad, not kept): every page with text of
  the 11 PDFs in `data/` (1,239 pages), read with `read_page_text`, styles on
  and quality `good`. All 1,239 are measured. No page whose main text color is
  near-black keeps a near-black color run, and no `gpf_reading` page that mixes
  `#000000` and `#212721` keeps one, which is the design's criterion. Near-black
  runs over text remain only on 52 pages whose main color is not near-black
  (29,096 characters), 7 of them mixing two near-blacks (`ci_wolof_weeks_12_13`
  pages 1 and 14, `gpf_math` page 173, `guide_enseignant_lecture_tome1_ci_pulaar`
  pages 147, 160, 173 and 186, on green, maroon and orange pages). No page has
  near-blacks that together outnumber a colored main color, so splitting the
  main-color count between blacks never changes the main color on these PDFs.
- Scratch `ocr_check.py` (session scratchpad, not kept): IMNCI pages 8, 27 and
  53 rendered at 200 dpi and OCR'd by the local tesseract 5.5.1 through
  PyMuPDF's `pdfocr_tobytes`. Born-digital: measured, 107, 101 and 108 styled
  lines, 27, 32 and 6 fills. OCR'd: 641, 501 and 4,148 characters, none drawn,
  not measured, no styled lines, no fills, and 39, 36 and 149 stored lines kept
  for the text hints. A page drawing visible and invisible text on one line gets
  two spans with `char_flags` 16 and 0, so the span-level count in
  `_mostly_drawn` counts each character by its own mark.
- My first probe of `scripts/generate_reference_docs.py` with `--help` ran the
  generator, which takes no options, and rewrote the 21 pages under
  `docs/src/content/docs/reference/`. They were clean at `HEAD` and were
  restored with `git checkout`. Nothing else changed.
- `scripts/generate_reference_docs.py` in a scratch copy of `HEAD`
  (`git archive`), compared with the committed pages with whitespace removed,
  since `lint-markdown` formats them afterwards: `extraction-checks.md`,
  `page-break-checks.md`, `page-json.md`, `uploads-json.md` and
  `document-json.md` differ in text. The committed `extraction-checks.md` never
  names `styles_differ`; the generated one does. This shows the reference pages
  are not yet regenerated for this cycle, which the plan leaves to Documenter.
- Not run: real provider requests (they spend the user's keys; build step 13
  needs none, as the design says, since IMNCI's measurement is unchanged). The
  AC-026 smoke run and the AC-025 comparison are reused, since none of their
  inputs changed.

### Superseded: first pass on `8635d2a`

Superseded for the suite and static checks by the rerun above, since step 13
changed three source files. Its findings on the hints are resolved below. The
rest stays valid for the reason given under Contract and Evidence Assessment.
On `8635d2a`: 618 passed; doctests 124 passed, 1 skipped; `ruff`, `ty`,
`interrogate` and `check_env_template.py` passed; `uv lock --check --offline`
exit 0 (131 packages); a scratch check over the AC-028 and `imnci_gemini` runs
found every stored run inside its text, sorted, non-overlapping, styled and
merged, with `#rrggbb` colors; every Gemini ledger line priced by
`genai-prices 0.3.0`, none at zero.

## Findings

No open findings. F-001 and F-002 are resolved.

### F-001 — Two near-black text colors on one page are read as a colored stretch

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** architecture `9544bff418f1`, **Page extraction**, hints:
  "colored when its color differs from the page's main text color" and "Two
  colors are alike when no sRGB channel differs by more than a fixed margin ...
  wide enough that a model's reading of a printed color matches the drawn value,
  and narrow enough that pink, yellow and green stay apart." Built as
  `extracting/text_layer.py:458` with `styles.py:84` (`_COLOR_MARGIN = 32`) at
  `8635d2a`. `AC-006`.
- **Failure case:** `data/gpf_reading.pdf`, one of the user's real-run PDFs,
  prints body text in `#212721` and other text in `#000000`, both black on the
  page. Channels differ by up to 39. On a page where most characters are
  `#000000`, every `#212721` line is stored with a color run, and the reverse.
  A model reading the page image gives that text no color, as the prompt asks,
  so `styles_differ` reports each matched item, for example "... is `#000000`
  in the text layer but the main text color in the answer".
- **Impact:** with styles on, false `styles_differ` review issues on about a
  third of `gpf_reading`'s pages. InDesign's default black, `#231f20`, differs
  from `#000000` by 35 too, so PDFs that mix it with pure black behave alike.
- **Evidence:** Reviewer scratch `near_black.py`: 65 of `gpf_reading`'s 194
  pages mix the two blacks (about 28,000 characters), 4 of `gpf_math`'s 183.
  `near_black_lines.py` ran `read_page_text` with styles on: pages 6, 7, 16 and
  17 store 31, 14, 16 and 6 lines with a `#000000` color run, such as "An “x”
  means there are global proficiency descriptors (GPDs) ...". The extraction
  reviewer's run, with answers that match the printed styles, gave
  `styles_differ` on 41 of `gpf_reading`'s first 60 pages, 14 of `gpf_math`'s
  and 10 of `afrikaans_math_grade_1_term_1`'s. IMNCI, the only real PDF behind
  `AC-006`'s evidence so far, has no page that mixes two blacks.
- **Smallest correction:** the design states a text-color rule under which two
  blacks that print alike are not a colored stretch, without letting pale fills
  such as `#fff2cc` and `#d9ead3` count as alike. Developer and Tester then
  build and show it on `gpf_reading` pages.
- **Reassessment:** resolved on `92e709a`. The design (`bf2ca8bef541`) now
  counts two colors as alike when both are near-black, with no red, green or
  blue value above 48, and keeps the 32 margin otherwise. `colors_alike`
  (`styles.py:497`) applies it, so it holds for a span's color against the
  page's main color and for the answer's colors and fills against the measured
  ones. Doctests keep `#fff2cc` and `#d9ead3` apart and `#000000` and `#002434`
  apart. Tester's sweep and Reviewer's own sweep agree that no page whose main
  color is near-black keeps a near-black run, and no `gpf_reading` page that
  mixes the two blacks keeps one. Tester shows the `styles_differ` that named a
  near-black color on `gpf_reading` pages 16 and 17 (17 and 5) gone. Black text
  on pages whose main color is not black is a separate case, recorded below.
  Note: the first pass named pages 6 and 7 among the mixing pages. Developer
  found their main color is blue and their `#000000` runs cover only spaces, so
  the counts given there for pages 6 and 7 came from that case, not from two
  mixed blacks.

### F-002 — Style and fill hints run on OCR'd scans, which are not born-digital

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** scope `77ed595c720b`, `AC-006` ("On born-digital pages, code
  compares ...") and the constraint "On born-digital pages, code's measurements
  ... are hints". Architecture `9544bff418f1`, **Page extraction**: "Hints, on
  pages whose text comparison status is `compared` (the same pages the text
  hints run on)". Built as `extracting/text_layer.py:875` (measured when
  `context.styles` and text quality is `good`) and the `comparison_status`
  gate in `check_fills_differ` and `check_styles_differ`
  (`extracting/validators.py:2483`, `:2883`).
- **Failure case:** a scanned page with an OCR text layer (invisible text over
  the page image), as Acrobat or tesseract writes. The survey's probe rates
  readable OCR text `good`, and it compares with the answer, so both hints run.
  The OCR layer carries no bold, italic or color, and a scan has no drawn fills,
  so every styled stretch and every fill the model reads correctly is a
  difference.
- **Impact:** with styles on, every OCR'd page's correct styles and fills go on
  the review list as differences. The design names no way to tell such a page
  from a born-digital one, so the scope's boundary is not met.
- **Evidence:** Reviewer scratch `ocr_measure.py`: IMNCI page 27 rendered at
  300 dpi and OCR'd with tesseract through PyMuPDF, then read with
  `read_page_text` and the page's own `PageContext` (styles on, quality
  `good`). Born-digital: 101 stored lines, 46 with runs, 32 drawn fills. OCR'd:
  36 lines, 0 with runs, 0 fills. The Anthropic answer for that page holds 19
  filled cells and boxes. The extraction reviewer's run on OCR'd IMNCI pages 20
  and 40, with answers matching the printed styles, found both `compared`, with
  10 and 34 `styles_differ` and 1 and 8 `fills_differ`, where the born-digital
  pages give none. None of the user's current real-run or fixture PDFs is an
  OCR'd scan (Reviewer scratch `ocr_pages.py`), so this rests on the scope's
  "any PDF" target and its born-digital wording, not on a run the user made.
- **Smallest correction:** the design defines which pages count as
  born-digital for these two hints, so a page whose text layer is OCR over a
  scan gets neither, and Developer and Tester build and show it.
- **Reassessment:** resolved on `92e709a`. The design (`bf2ca8bef541`) defines
  a born-digital page for these hints as one where more than half of the text
  layer's characters, whitespace left out, are drawn (PyMuPDF's
  `FZ_STEXT_FILLED` or `FZ_STEXT_STROKED`). `read_page_text`
  (`extracting/text_layer.py:924`) builds styled lines and fills only on such a
  page and records it in `PageText.measured`. Both hints return nothing when
  `measured` is false, before any matching (`extracting/validators.py:2485`,
  `:2889`). Nothing else reads `styled_lines` or `fills`, so the text hints and
  every other hint are unchanged. Tester's kept test builds a drawn page and an
  invisible-text copy over its image, and fails against code with either half
  of the fix removed. Tester's render-mode-3 copy of IMNCI page 27 drops from 41
  `styles_differ` and 19 `fills_differ` to none. Reviewer's tesseract OCR of
  IMNCI pages 8, 27 and 53 gives no drawn character, `measured` false and no
  styled lines or fills on all three, and both sweeps measure every page with
  text in the user's PDFs.

## Questions, Limitations, and Later Dependencies

Tester's N-2 to N-8, weighed against the review bar (wrong delivered output,
lost money, a failed run, or a broken function acceptance relies on), as in the
first pass and unchanged by step 13:

- N-2 (`run()` and `load()` give page files that differ under pydantic `==`):
  no pydelity code compares page files or verdicts with `==`, and the data is
  equal. Not material.
- N-3 (google-genai writes `thinking_level` and inline `mime_type` in snake
  case): Google accepted them in every real Gemini request. Not material.
- N-4, N-5, N-8 (false `styles_differ` and `fills_differ` from the matcher on
  IMNCI pages 27 and 53): hints never send an answer back, fail a page or change
  stored styles. They add review-list lines, and each follows the design's rules
  as written. Not material.
- N-6 (`imnci_gemini` predates build steps 12 and 13): the design keeps the run
  as made (the user's choice, 2026-12-16) and the user accepted its output.
  Not material.
- N-7 (translation's streamed request not shown against a real provider): the
  path is the one assembly, the domain schema and projection took in the real
  `imnci_gemini` run. Not material.

Reviewer's limitations, below the bar:

- Black text on a page whose main text color is not black stays a colored
  stretch, because the main color is the color of most of the page's
  characters, as the design states. On the user's PDFs that is 52 pages and
  29,096 characters (mostly `gpf_math` and
  `guide_enseignant_lecture_tome1_ci_pulaar`, on maroon, orange and green
  pages). If a model treats black as the ordinary color there, `styles_differ`
  lists that text. The prompt asks for a color that differs from "the page's
  ordinary text color", which matches the code's rule, and no styled run of
  those PDFs exists to show a model reading it otherwise. Developer recorded
  this in DEV-021. Not established as a defect.
- The main color is counted by exact color, so two near-blacks split their
  count. A page where near-blacks together outnumber a colored main color, but
  neither alone does, would read its black text as colored. No page of the
  user's PDFs does this (sweep above). Not established as a defect.
- A page that mixes drawn text with OCR'd text, a scan whose OCR text is drawn
  under the page image, and dark greys above 48 such as `#404040` are recorded
  in the design's risks. None is among the user's PDFs or fixtures. Not
  material.
- google-genai 3.10.0 sends async requests through aiohttp when it can be
  imported, and an aiohttp connection error, or a `ValueError` or `KeyError`
  from a malformed upload response, would escape the upload's `except`
  (`providers/uploads.py`). aiohttp is not in `uv.lock`, and no real Google
  response is known to do this. Recorded in the first pass, not a finding.
- Gemini 3.x models cap output at 65,536 tokens, below the 128,000 default for
  the survey, page extraction and translation. The scope does not ask Gemini
  3.x to work, and pydelity keeps no per-model limits. Not material.
- Plain-version and translation batches count text only against
  `PLAIN_BATCH_CHARS` (DEV-009/DEV-010 choice). No failure. Not material.

Later dependencies: `AC-030`, `AC-031`, `AC-032` and `AC-038`, owner
Documenter, with the evidence the verification report lists for each. The
development plan's "For Documenter" notes name the guides and generated pages
each needs. The reference pages under `docs/src/content/docs/reference/` have
not been regenerated in this cycle, so CI's lint job, which regenerates them
and fails on any difference, does not pass until Documenter runs
`just docs-reference` (under `AC-030`). Step 13's docstrings add
`extraction-checks.md` and `page-break-checks.md` to that run.

## Progress and Conclusion

- Inspected on resumption: the architecture revision, DEV-021 and DEV-022 and
  their evidence, the three changed source files in full where they changed,
  every caller of `colors_alike`, `_colors_differ`, `styled_lines`, `fills` and
  `measured`, the four changed test files, and Tester's rerun evidence. Every
  input identity was recompared. The first pass's assessment of the rest of the
  change (the Gemini provider and wiring, plain versions, translation, the
  domain schema and projection, the setting's keys and fingerprints) stands,
  since none of its inputs changed.
- Gate: passes. F-001 and F-002 are resolved, with no open finding, material
  gap or blocking question. Every current AC is supported, not triggered as the
  design says (`AC-027`), or a permitted Documenter dependency (`AC-030`,
  `AC-031`, `AC-032`, `AC-038`). `check` reports no problem.
- Next: Documenter, under `FULL_DELIVERABLE`. Final review and synchronization
  follow.
- Plain summary: the work can move on to documentation. The two problems from
  the first pass are fixed. Pages printed in two slightly different blacks no
  longer flag ordinary black text as colored, and scanned pages with OCR text
  no longer get style and fill hints at all. All 619 tests pass, and checks on
  the real PDFs in `data/` and on IMNCI pages OCR'd with tesseract show the
  fixes work. What is left is the documentation: the guides, the generated
  reference pages, and the decisions file. Until Documenter regenerates the
  reference pages, CI's lint job fails. Black text on a page that is mostly
  colored is still flagged as colored, which follows the design and is noted
  above.
