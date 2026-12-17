<!-- STANDARDS
Artifact: REVIEW
Cycle: keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec` `ReviewKind`: `IMPLEMENTATION`
`Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`. Current
  acceptance set: `AC-002` to `AC-033` and `AC-035` to `AC-039`. `AC-001` and
  `AC-034` are retired.
- Contract (git blob hashes, first 12 characters): scope `77ed595c720b`,
  architecture `9544bff418f1`, development plan `e8aa32910a08` (`COMPLETE`,
  DEV-001 to DEV-020 `DONE`), verification report `d11cb382e455` (`COMPLETE`,
  `FULL`), `.standards/CONTEXT.md` `02d99ef5a6ef`,
  `artifacts/decisions_and_backlog.md` `ce4639cf9861`. Each matches the
  identity the verification report records.
- Repository: `HEAD` `8635d2a` on `tz6/issues-to-fix`. Comparison range
  `a7c73ad..8635d2a` (`a7c73ad` installs STANDARDS on top of release 0.8.0,
  `2dd74be`; the cycle's first commit is `38f6d77`). `8635d2a` commits the
  Tester changes the verification report lists as uncommitted, and their blob
  hashes match it. Source, scripts, examples, `pyproject.toml` and `uv.lock`
  are unchanged since `cbe0a23`, the implementation Tester verified. Working
  tree: only this report is new.
- Project references loaded: `NONE` (no `.standards/project-references/`).
- Session: this review runs in a conversation that holds none of the authoring
  history. Model identities of the authoring sessions are not recorded, so no
  model comparison is made.

## Contract and Evidence Assessment

"Tester" means the formal evidence in the verification report, rechecked here
for applicability. "Reviewer" means this review's own inspection and
diagnostics, which support the review and do not replace Tester's evidence.

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-033 / style contract, pieces to runs | Tester: styled-answer and bad-pieces extraction tests. Reviewer: `styles.py` (`runs_from_pieces`, `normalize_runs`), extraction conversion; every run in the four IMNCI runs checked against the contract | Supported |
| AC-002, AC-004 / fills, white as no fill | Tester: styled-answer test, AC-028 runs. Reviewer: `parse_fill`; no stored `#ffffff` in the three AC-028 runs | Supported |
| AC-003 / scanned pages | Tester: blank-page styled extraction | Supported |
| AC-005 / text unchanged, no marks | Tester: literal asterisk kept; Reviewer: pieces must join to the text exactly | Supported |
| AC-006 / hints, one matcher, underline routes, white shapes | Tester: hint tests `[on]`/`[off]`, matcher, white box, underline routes, real pages recomputed | Finding: F-001 (two blacks read as a color) and F-002 (OCR'd scans). False hints N-4, N-5, N-8 are limitations below |
| AC-007, AC-017 / checks read text only | Tester: page-break and domain-schema/projection tests on styled and plain input | Supported |
| AC-008, AC-009 / joins and fills in `document.json` | Tester: assembly and chain tests. Reviewer: `chains._join`, `_joined_text`, `ChainContext.text`, `merge_containers`, `StyledText.join` | Supported |
| AC-010, AC-011, AC-012 / plain versions, translations, keys | Tester: assembly and translation tests | Supported |
| AC-013, AC-014 / pack and windows | Tester: domain-schema and projection tests | Supported |
| AC-015, AC-016 / `domain.json` strings | Tester: projection test. Reviewer: `merging._resolve`, `_printed_lines`, `_holder_fill`, `_string_record`, `places._box_holders`; `imnci_gemini` strings' runs all inside their strings | Supported |
| AC-018, AC-019, AC-024 / Gemini every step, thinking levels, prompted output | Tester: ledger-model tests on three models, streaming test, real AC-028/AC-029 runs | Supported |
| AC-020 / `GOOGLE_API_KEY` | Tester: missing-key CLI test; Reviewer: `check_env_template.py` exit 0 | Supported |
| AC-021 / Gemini uploads | Tester: upload tests `[google]` | Supported |
| AC-022 / pricing, ledger, `max_cost`, estimate | Tester: budget and estimate tests. Reviewer: every Gemini ledger line in the real runs priced by `genai-prices 0.3.0`, none at zero | Supported |
| AC-023 / context-window fallbacks | Tester: long-PDF test `[google]` | Supported |
| AC-025 / page images unchanged | Tester: 3,136-case comparison (reused, inputs unchanged). Reviewer: `_fits_every_provider` is equivalent for profiles that state limits | Supported |
| AC-026 / CI smoke on Gemini | Tester: `just build` and smoke script on `bf90ed7`, reused. Reviewer: `ci.yml` runs the script; script, stand-in, `pyproject.toml` and `uv.lock` unchanged since; `uv lock --check` passes | Supported |
| AC-027 / native schema check | Tester: no Gemini request carries `responseJsonSchema` or `responseSchema` | Not triggered, as the design says |
| AC-028 / IMNCI pages 8 and 27 on three providers | User confirmed on review; Tester inspected the runs on `cbe0a23`. Reviewer: ledgers show the remade runs on the named models | Supported |
| AC-029 / every step on `gemini-4-neon` | User accepted the output as made; Tester inspected it. Run predates build step 12 (N-6), as the design keeps it | Supported |
| AC-030, AC-031, AC-032, AC-038 / documentation | None in this phase | Permitted later dependency: Documenter |
| AC-035, AC-036 / setting off | Tester: end-to-end off-mode test over every step's requests and outputs | Supported |
| AC-037 / changing the setting reruns | Tester: `[on]` and `[off]` runner tests | Supported |
| AC-039 / setting, keyword, CLI flag | Tester: loading and CLI tests | Supported |

Technical acceptance criteria in the design (`AC-005`/`AC-033` run form,
`AC-006` hint rules, `AC-002` no white fill, `AC-018` streaming and room,
`AC-007`/`AC-017`, `AC-008`, `AC-010`/`AC-011`, `AC-012`, `AC-015`, `AC-019`,
`AC-024`/`AC-027`, `AC-025`, `AC-035` to `AC-039`) map to the same evidence.

## Checks and Results

All commands ran on 2026-12-16 from the repository root on `8635d2a` with a
clean tree apart from this report: macOS, Python 3.13.9 in `.venv`, pydantic-ai
2.81.0, google-genai 3.10.0, httpx2 2.18.1.

- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`:
  618 passed, 71 warnings (exit 0). Same count as Tester's.
- `.venv/bin/python -m pytest -q -p no:cacheprovider -p no:randomly --doctest-modules src`:
  124 passed, 1 skipped.
- `ruff check`, `ruff format --check` (155 files), `ty check` and
  `interrogate` over `examples scripts src tests`: all pass.
  `scripts/check_env_template.py`: exit 0.
- `UV_CACHE_DIR=$TMPDIR/uvcache uv lock --check --offline`: exit 0 (131
  packages). The default cache path is outside the sandbox.
- Scratch script `check_runs.py` (session scratchpad, not kept) over
  `pydelity-output/imnci_styles_{anthropic,openai,gemini}` and `imnci_gemini`:
  every stored run in page files, `document.json` and `domain.json` (42, 43, 44
  and 8,426 runs) lies inside its text, is sorted, non-overlapping, styled and
  merged, and every color is `#rrggbb`. No `#ffffff` fill in the three AC-028
  runs; `imnci_gemini` holds 349, as N-6 expects for a run made before build
  step 12.
- Ledgers of those runs: every Gemini line is priced by `genai-prices 0.3.0`,
  none at zero; the AC-028 ledgers hold the 2026-12-16 runs and the remade
  2026-12-17 runs, each on its named model.
- Not run: real provider requests (they spend the user's keys; AC-028 and
  AC-029 evidence is the user's). The AC-026 smoke run is reused, since none of
  its inputs changed.

## Findings

Both findings are about the style and fill hints only. Stored styles and fills
in page files, `document.json` and `domain.json` stay as the model gave them.
They are material under this cycle's bar for the reason Tester's F-2 and F-3
were: on the input named, the hints flag correct answers throughout, so
`AC-006`'s review list and the page file's `hints` point the user at errors
that are not there. With `verify` on, every one of them also reaches the
verifier as "Differences from the hints, which the page image overrides"
(`extracting/prompts.py:750`). Whether a verifier then changes correct styles
is not shown.

### F-001 — Two near-black text colors on one page are read as a colored stretch

`Severity`: `P2` `Status`: `OPEN` `Owner`: `ARCHITECT` `FailureType`:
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
- **Reassessment:** —

### F-002 — Style and fill hints run on OCR'd scans, which are not born-digital

`Severity`: `P2` `Status`: `OPEN` `Owner`: `ARCHITECT` `FailureType`:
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
- **Reassessment:** —

## Questions, Limitations, and Later Dependencies

Tester's N-2 to N-8, weighed against the review bar (wrong delivered output,
lost money, a failed run, or a broken function acceptance relies on):

- N-2 (`run()` and `load()` give page files that differ under pydantic `==`):
  no pydelity code compares page files or verdicts with `==` (searched
  `src/pydelity`), and the data is equal. Not material.
- N-3 (google-genai writes `thinking_level` and inline `mime_type` in snake
  case): Google accepted them in every real Gemini request. Not material.
- N-4, N-5, N-8 (false `styles_differ` and `fills_differ`): hints never send an
  answer back, fail a page or change stored styles. They add review-list lines,
  and each follows the design's rules as written. Not material.
- N-6 (`imnci_gemini` predates build step 12): the design keeps the run as made
  (the user's choice, 2026-12-16) and the user accepted its output. Its white
  fills and older hints are what that code wrote. Current code's white rule and
  hints are shown by the AC-028 runs remade on `cbe0a23`. Not material.
- N-7 (translation's streamed request not shown against a real provider):
  since `cbe0a23`, translation goes through `assembling/llm.py:run_agent` with
  `event_stream_handler=ignore_events`, the path assembly, the domain schema and
  projection took in the real `imnci_gemini` run, and the stand-in shows the
  request streamed on all three Gemini models. Not material.

Reviewer's own limitations, below the bar:

- google-genai 3.10.0 sends async requests through aiohttp whenever aiohttp
  can be imported (`google/genai/_api_client.py`, `_use_aiohttp`), and pydelity
  passes no httpx client. aiohttp is not in `uv.lock` or `.venv`. In an
  environment that has it, a connection error that outlasts google-genai's
  retries during a Gemini upload raises an aiohttp exception, which the upload's
  `except` (`providers/uploads.py:503-509`) does not catch, so the run stops
  where Anthropic or OpenAI would send the PDF inside the request. The request
  itself would then need the same network, so a run is lost only when the upload
  endpoint alone fails. Not shown with a reproducer, since that needs aiohttp
  installed (a download). Recorded, not a finding.
- google-genai's upload can raise `ValueError` or `KeyError` on a malformed
  upload response, which the same `except` does not catch. No real Google
  response is known to do this. Recorded, not a finding.
- Gemini 3.x models cap output at 65,536 tokens, and the survey's, page
  extraction's and translation's default is now 128,000, as assembly's already
  was. Gemini 4 takes it (long decode, `.standards/CONTEXT.md`), and the real
  `gemini-4-neon` runs used it. The scope does not ask Gemini 3.x to work, and
  pydelity keeps no per-model limits. Not material.
- Plain-version and translation batches count text only against
  `PLAIN_BATCH_CHARS`, so stretches can make a styled request longer than the
  cap suggests. This was a recorded DEV-009/DEV-010 choice and causes no
  failure. Not material.

Later dependencies: `AC-030`, `AC-031`, `AC-032` and `AC-038`, owner
Documenter, with the evidence the verification report lists for each. The
development plan's "For Documenter" notes name the guides and generated pages
each needs.

## Progress and Conclusion

- Inspected: every source change in `a7c73ad..8635d2a`. Reviewer read
  `styles.py`, `assembling/chains.py`'s joins and copies, `projecting/merging.py`
  and `places.py`, the projection and runner wiring, `extracting/rendering.py`,
  the smoke script, `pyproject.toml` and `uv.lock`, and the step-12 streaming
  changes. Three independent read-only reviews, each in its own subagent, covered
  three areas, and Reviewer rechecked every claimed defect:
  - the Gemini provider and its wiring: no defect; limitations above.
  - page extraction's styles, fills, off-mode classes and hints: F-001 and
    F-002, both reproduced here; no defect in pieces to runs (20,000 random
    cases, including characters outside the BMP and combining marks), the
    text-only classes, off mode or text-layer reads over about 1,000 pages of
    the repository's PDFs.
  - plain versions, translation, the domain schema and projection requests, and
    the setting's keys and fingerprints: no defect.
- Gate: does not pass. F-001 and F-002 are open, and both belong to Architect.
  Every other current AC is supported or a permitted Documenter dependency.
- Next: Architect corrects the design for F-001 and F-002 and plans the reruns
  (Developer, Tester) before this review resumes. On resumption Reviewer
  rechecks both findings against the corrected design, code and evidence,
  recompares every input identity above, and reconciles the rest of this
  assessment.
- Plain summary: the work cannot move to documentation yet. Styles and fills are
  stored correctly everywhere, and Gemini runs every step. The problem is in the
  hints that point the user at possible mistakes. On PDFs that print text in two
  slightly different blacks, such as `gpf_reading`, ordinary black text is
  flagged as colored on about a third of the pages. On scanned pages with OCR
  text, every correct bold stretch and colored cell is flagged. The Architect
  needs to change the rules, then Developer and Tester redo the affected part.
