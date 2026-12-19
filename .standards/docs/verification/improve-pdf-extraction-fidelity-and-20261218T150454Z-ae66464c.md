<!-- STANDARDS
Artifact: VERIFICATION
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Verification Report

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `Mode`:
`REVERIFY` `Status`: `BLOCKED` `User Style`: `tony` `Assessment Purpose`:
`FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Scope `.standards/docs/scope/<cycle>.md` (SHA-256 prefix `3b46a2b06efc5746`),
  AC-001 to AC-035. Spec `.standards/docs/specs/<cycle>.md` (`f147feb7a3ce38f1`).
  Context `.standards/CONTEXT.md` (`3ca8d32462a98cf7`). Tester style
  `.standards/user-styles/tester/tony.md` (`e64ef290173c7c32`). All four are
  unchanged since the first pass.
- Development plan `.standards/docs/development/<cycle>.md`
  (`4af9d38468ff94da`): 18 steps `DONE`, `COMPLETE`, `AFTER_IMPLEMENTATION`,
  `Current Increment` `NONE`. Only its recovery notes changed, under DEV-003,
  DEV-004, DEV-007, DEV-016 and Plan Notes.
- Implementation review `.standards/docs/reviews/<cycle>/implementation.md`
  (`2bf3adec973ffb12`), `BLOCKED` with [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) to [F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-004) open.
- Source: branch `tz6/evals` at `684636c`. Since the reviewed head `24617c7`:
  `0176965` changed `pipeline/runner.py` ([F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002)); `c78b9d5` changed
  `pipeline/current.py` and `proposing/domain_schema.py` ([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001)); `8c9b942`
  changed `utils/visibility.py` and `surveying/facts.py` ([F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-004)); `684636c`
  changed `projecting/support.py`, `projecting/projection.py` and
  `pipeline/runner.py` ([F-003](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-003)). SHA-256 prefixes at `684636c`: `runner.py`
  `5a19c12ef544880c`, `current.py` `315bdbe6876b58f5`, `domain_schema.py`
  `a595ec111fa6c2fe`, `visibility.py` `b1732976559ea063`, `facts.py`
  `32beca400749b969`, `support.py` `a3204921391dc303`, `projection.py`
  `e1a7bbafbf03bd6b`. `git diff 8c9b942 684636c -- src/pydelity` hashes to
  `03a099ca…`, the working tree the plan records for DEV-016. No version
  constant changed. `tests/` is unchanged from `24617c7` to `684636c`.
- Tests: this pass adds four scenarios, not yet committed, on top of
  `684636c`: `test_projection.py`, `test_domain_schema.py`,
  `test_translation.py` and `test_visibility.py` (+180 lines). SHA-256 prefix
  of `git diff` against `684636c`: `579e1cdab7059f9e`.
- Environment: macOS Darwin 27.2.0, Python 3.13.9 in `.venv`, Python 3.14.10 in
  a scratch environment synced offline from `uv.lock`, PyMuPDF 2.1,
  pydantic-ai-slim 2.82.0, genai-prices 0.4.0.
- Reason: REVERIFY. Implementation review found [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) to [F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-004), and Recovery
  Frame 1 (owner `DEVELOPING`, `RerunThrough` `TESTING`, `ResumeAt`
  `REVIEWING_IMPLEMENTATION`) routed them to Developer, who handed off for full
  verification of the four corrections and their dependencies. Purpose `FULL`,
  target `NONE`. Tester reruns on the preserved route and owns no frame, so no
  assignment is suspended.
- No live model calls and no new recovery. Local renders of public pages only
  (`imnci` indexes 84 and 86, `afrikaans_math_grade_1_term_1` index 0,
  `gpf_math` index 3, `mobayes` index 7), cropped to the dropped spans and kept
  in the session scratch folder, to check whether they were visible. The
  acceptance folders were replayed for counts only. Nothing in the recovered
  `handwritten` folder was viewed or transcribed.
- Session freshness: this chat holds no Developer implementation history.
  Client session metadata is not visible here, so no freshness is certified.
- Project references loaded: `NONE`.

## Acceptance Evidence

Rows marked "earlier pass" rest on results whose inputs the four corrections do
not touch; Execution Evidence gives the reason for each reuse.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001, AC-002 | Inspection of spec findings and remedies | Design evidence owned by Architect and accepted at planning. Not re-tested. |
| AC-003 | `test_cli.py` and `test_api.py` recovery cases (earlier pass) | VERIFIED. Off by default, even with `-y`; `-ro`, `-nro`, YAML and mapping config, keyword argument on an async call; denial overrides a grant; another PDF's digest is refused before any request. They pass in the current suites. |
| AC-004 | `test_a_default_run_says_recovery_is_off...` | VERIFIED. Exact off notice in log and report. Passes in the current suites. |
| AC-005 | `test_white_text_on_white_paper_with_ink_inside_its_letters_is_left_out` (new); `test_visibility.py` hidden-text cases; review check D; old-output resume; recovered-result isolation tests | VERIFIED. White digits drawn around black dots leave the displayed pixels unchanged and are dropped, while a visible line on the page is kept. The test fails on `24617c7`, which keeps `00000`. In review check D the spelling guide is empty and neither page prompt holds the digits; on `24617c7` both did. Facts and pages saved by the old filter are refused by `load`, and the resume repeats only the affected page, whose new prompt has no digits. Recovered results are still not inherited. The stricter filter also drops a few visible spans (Open Findings). |
| AC-006 | Earlier pass: supplement tests, authorized index 0 render, live run `handwritten_ro` | VERIFIED. `replay.py`, `rendering.py` and `llm.py` did not change. The live run's page inputs do not depend on the changed filter: `handwritten` keeps 0 of 10 spans with either filter. |
| AC-007 | `test_replay.py` (earlier pass) | VERIFIED. Unchanged source and tests, passing in the current suites. |
| AC-008, AC-009 | Earlier pass: overlay tests, pixel check, viewed sheets, live run | VERIFIED. Overlay code unchanged. |
| AC-010, AC-011 | Earlier pass: `test_readings.py`, chain and quote tests, live run | VERIFIED. Reading code unchanged. The replay of `handwritten_ro` with the new merge gives the same value, strings and gaps. |
| AC-012, AC-013 | Earlier pass: live `imnci_p60`, link tests | VERIFIED. The replay of `imnci_p60` with the new merge keeps the value, objects, strings, conflicts and every coverage section identical. Figure and link support is copy-based and unchanged. |
| AC-014, AC-015 | Earlier pass: styled-text and pack tests, rebuilt `imnci` window | VERIFIED. Window and pack code unchanged. |
| AC-016 | Earlier pass: live `get_photo_p7`, field-type test | VERIFIED. Replay of `get_photo_p7`: support 264 before and after, sections identical. |
| AC-017 | `test_a_proposal_left_by_another_pdf_is_proposed_again_and_not_mapped_as_an_edit` (new); review check A; edit and pause checks; earlier schema tests | VERIFIED. After the scanned PDF's proposal, a one-page PDF in the same folder gets its own proposal (`proposed`, one proposer request, no mapper) and a different schema. On `24617c7` the test fails with a mapper request, and check A gives `edited` with the old schema. A real edit made before the PDF change stays `edited`, is mapped and keeps its bytes. A new PDF paused after its survey publishes no notes and gets its own proposal on resume. |
| AC-018 | Replay of the three acceptance folders; earlier four-document replay | VERIFIED. With the new word matcher, values, objects, strings, conflicts and every coverage section are unchanged. Only record ranges that copies or quotes already cover drop out: `imnci_p60` 8,190 to 8,122 entries (record basis 155 to 87), `handwritten_ro` 692 to 684 (42 to 34), `get_photo_p7` 264 on both. The old source reproduces each saved coverage file exactly. |
| AC-019 | Earlier pass: replay, figure and link cases | VERIFIED. Figure support is copy-based, and the `imnci_p60` replay keeps every section. |
| AC-020 | `test_a_number_cited_from_a_cell_of_two_numbers_leaves_the_other_one_uncited` (new); review check C; earlier equal-value and partial-quote tests | VERIFIED. An amount of 100 citing a cell printing `10 100` is credited at [3, 6), and the cell is `partly_cited` at [0, 2) with a `section_uncited` issue. On `24617c7` the test fails with [0, 6) credited. Check C gives the same result, and its controls `20 100` and `100` are unchanged. |
| AC-021 | New coverage test; old-output resume; earlier report tests | VERIFIED. The new test shows the coverage gap and the domain issue agree. Coverage saved under the old rule is rebuilt on resume from the saved window answer with no projection request, and the gap appears. |
| AC-022 | `uv lock --check --offline` | VERIFIED. Unchanged lock resolves. |
| AC-023, AC-024 | Earlier pass: Astra every-step and pricing tests | VERIFIED. Provider and pricing code unchanged; tests pass in the current suites. |
| AC-025, AC-026 | Ledger tests; earlier independent repricing | VERIFIED. Pricing inputs unchanged. |
| AC-027 | `test_budget.py`; old-output estimate | VERIFIED. Estimates still count supplements and marked sheets. On outputs from the old filter the estimate counts the survey and affected page again (USD 1.41 with stand-ins), and 0 once refreshed. |
| AC-028 | [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) and [F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002) tests (new); review checks A and B; declined and missing-key stops; old-output resume | VERIFIED. A language change stopped by `max_cost` (`test_a_language_change_stopped_by_max_cost_leaves_no_earlier_translation_current`), by a declined confirmation or by a missing key leaves no document, domain or coverage current. No request is sent during the stop, and resume asks only translation's models. On `24617c7` all three show the French results. Old facts, pages and coverage are refused by `load` and refreshed on resume, and a second resume sends nothing. Unchanged reruns still make no requests (`test_a_rerun_with_unchanged_inputs_reuses_everything`). |
| AC-029 | Existing check and retry tests | VERIFIED by the current suites. |
| AC-030 | Hint retention, old against new filter; acceptance replays; full suites | VERIFIED. Every fixture PDF keeps the same spans with both filters. The three acceptance replays keep every value. Losses on four local documents are listed in Open Findings. |
| AC-031 | `test_a_visible_arabic_title_and_subtitle_are_kept`; version inspection | VERIFIED. Arabic keeps 200 of 204 spans with both filters. No probe, prompt or output version value changed. The facts and domain fingerprints gained a rule name, so old outputs are refreshed, not migrated. |
| AC-032 | Replays, hint retention, old-output resume | VERIFIED offline. The corrections change hints and support, not model answers. |
| AC-033 | Full suites and doctests on 3.13 and 3.14; `just lint`; `just test`; build, `twine check --strict`, lock check | BLOCKED on CI for the current source. Every local check passes: 693 tests on both interpreters, 123 doctests with 1 skipped, coverage 94% with the badge unchanged, and `just lint` leaves every file unchanged. CI last ran on draft PR 53 at `70ff076`, before the four fixes, and that PR is closed. Windows wheel install and smoke tests, the Ubuntu 3.13 lint and test job and the 3.14 job need a run on the current head. |
| AC-034 | Earlier pass: three approved live runs, reports and spend | VERIFIED. Report and spend code are unchanged. The fixes do not change the live-run evidence: replays keep every value and gap, `handwritten` hints are empty either way, `get_photo` has no text layer, and the `imnci` hint losses are on indexes 84 and 86, not page 60. With the new source, `load` on these folders asks for the PDF to be measured again. The folders remain historical evidence. |
| AC-035 | None | PENDING Documenter. Guides, examples and reference. |

## Scenario Budget

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `utils/visibility.py` | None before | 5: covered paint; invisible mode; fill and outline; Arabic title; white glyphs around dark ink ([F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-004)) | NONE |
| `pipeline/current.py` | Updated `test_api.py` current-output cases | 6: default; `-ro`; `-nro`; another digest; no reuse; a generated schema left by another PDF ([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001)) | +1 for [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001), approved by the user on 2026-12-18 (limit 6) |
| `proposing/domain_schema.py` | Existing schema-source tests | 1: a generated schema left by another PDF ([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001), also charged to `current.py`) | NONE |
| `cli.py` | Existing option tests | 3: default notice; `-ro`; `-nro` | NONE |
| `api.py` | Existing API tests | 2: async grant and denial; non-boolean refusal | NONE |
| `config/schemas.py` | Existing config tests | 2: another digest; own digest with `-nro` | NONE |
| `pipeline/runner.py` | Existing run tests | 3: notice log line; separate reuse; a language change stopped by `max_cost` ([F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002)) | NONE |
| `report/html.py` | Existing report tests | 1: notice in report | NONE |
| `extracting/overlays.py` | Marked-copy checks in `test_extraction.py` | 4: wide-page alignment; malformed or shared refs; separate sheets; turned target page | NONE |
| `costs/pricing.py` | Existing pricing cases | 3: short tier; long tier; Astra run | NONE |
| `extracting/replay.py` | None before | 6: text under a separate box; scan under later text; text in a turned clip over a scan (F-5 reproducer); turned page; annotations kept and off-crop content left out; content no longer held gives none | +1 for the F-5 reproducer, approved by the user on 2026-12-18 (limit 6) |
| `extracting/extraction.py` | Existing extraction tests | 3: authorized supplement to both requests; same PDF without permission; turned target page | NONE |
| `extracting/llm.py` | Existing request tests | 2: authorized supplement; without permission | NONE |
| `extracting/rendering.py` | Existing rendering tests | 2: authorized supplement; without permission | NONE |
| `extracting/readings.py` | None before | 4 (two are rows of one parameterized test): valid crossing with a recurring cell; one-cell reading sent back; text not in the cell sent back; overlapping readings both dropped | NONE |
| `assembling/chains.py` | Existing chain tests | 1: reading across a page join | NONE |
| `projecting/support.py` | Existing coverage tests | 2: crossing answer quoted beside both states; a number cited from a cell of two numbers ([F-003](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-003)) | NONE |
| `projecting/merging.py` | F-1 reproducer (matched record keys) | 1: an equal value from two windows keeps both supports | NONE |
| `pyproject.toml` | Existing provider tests on `gpt-6.2-astra` | 1: every step and verifier on `openai:gpt-6.3-astra` | NONE |
| `assembling/prompts.py` | Existing field and pack tests | 1: a checkbox and a radio button printed alike reach the proposer, projector and their verifiers with their own types | NONE |
| `assembling/evidence.py` | Joined-table picture test in `test_chains.py` | 3: a left-out picture keeps its status and reason in its cell; a link to a missing figure is broken; a figure two cells name is a conflict with no owner | NONE |
| `projecting/places.py` | Window cut tests | 1: a table and the picture in its row-spanning cell share one window under a tight limit | NONE |
| Other changed files, including `surveying/facts.py` and `projecting/projection.py` | Existing suite; scripted old-output resume | 0 | NONE |

The async keyword case is charged to `api.py` only. Its folder and denial
outcomes repeat the `-ro` and `-nro` cases already charged to
`pipeline/current.py`.

The `merging.py` allocation was first planned as matched array items. Support
is recorded by place, and matched verbatim items must cite the same places, so
a second item adds nothing observable. The scenario covers equal scalars
instead; the keyed-record path is the F-1 reproducer.

The [F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002) scenario is charged to `runner.py` only. The fix moves the existing
withdrawal earlier in `runner.py`, and `current.py`'s withdrawal did not
change. The refresh of facts and coverage saved by the old rules
(`facts.py`, `projection.py`) is a fingerprint change. It is checked by the
scripted old-output resume, not a committed scenario, since a test would have
to hold outputs of a replaced rule.

The following replace tests of replaced contracts or fix test mistakes, using
their existing allocations:

- fixture shapes (`readings`, `bbox_valid`, page inputs);
- `current.json` listings and hidden pages;
- marked-copy request shapes;
- estimate fields and image counts;
- probe widget states and values;
- repeated-line IDs taken from facts;
- cell-level coverage;
- box dictionary and pack box lines;
- report component counts;
- the async survey overlap check, replacing a wall-clock bound;
- a `ty` ignore on the non-boolean recovery call in `test_api.py`, which passes
  a string on purpose.

## Execution Evidence

### This pass (source `684636c`, tests digest `579e1cdab7059f9e`)

Offline, from the repository root, on 2026-12-18. Local stand-ins only, with
non-loopback sockets refused. "Old source" means `src/` exported from `24617c7`
into the session scratch folder and put first on `PYTHONPATH`.

- **Review checks A to D**, rebuilt as scratch scripts from the review report.
  On the current source: A gives `proposed`, a different schema and only a
  proposer request; B with caps 0.01 and 0.25 gives `stopped`, no document,
  domain or coverage, then `completed es` with only `simplifier` and
  `translator` requests; C credits [3, 6) and leaves [0, 2) for `10 100`, with
  controls `20 100` at [3, 6) and `100` at [0, 3); D shows identical pixels,
  quality `good`, an empty guide and no digits in either prompt. On the old
  source: A gives `edited`, the same schema and a mapper request; B shows `fr`
  for the document and domain with coverage present; C credits [0, 6) with no
  gap; D's guide is `['00000']` and both prompts hold it.
- **New tests.** On the current source all four pass. On the old source each
  fails at the defect: the visibility test keeps `00000` after confirming the
  pixels are unchanged; the schema test sees `['mapper']`; the translation test
  finds the French document after the stop; the coverage test sees support at
  (0, 6). `ruff check`, `ruff format --check` and `ty` pass with them.
- **[F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002) further stops.** A declined confirmation (`SpendDeclinedError`,
  status `stopped`) and a missing OpenAI key for translation
  (`MissingApiKeyError`, status `failed`) each leave no document, domain or
  coverage current and send no request. Each resume completes `es` with only
  translation's models. The old source shows `fr` for both.
- **[F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) further cases.** An edited `schema_proposed.json` made before the PDF
  change stays `edited`, is mapped and keeps its bytes. A new PDF run with the
  pause on stops after its survey with no notes; its estimate plans up to 3
  schema requests; the resume gives `proposed` with one proposer request.
- **Old outputs, new source.** A two-page PDF (a visible line and white digits
  around dots, then a visible line and a one-cell table `10 100`) run to the
  end with the old source, then with the current one. `load` raises
  `OutputError` asking to measure the PDF again. The estimate is USD 1.41. The
  resume asks the surveyor twice, page 0's extractor once (no digits in its
  prompt) and nothing for page 1, the schema or projection. Coverage is rebuilt
  with the cell at [3, 6) and [0, 2) `partly_cited`. A second resume loads
  cleanly, estimates 0 and sends nothing. Deleting `projection/` afterwards
  makes `load` return no domain without raising.
- **Acceptance replays** (scratch copies, sockets blocked). For `imnci_p60`,
  `get_photo_p7` and the recovered `handwritten_ro` folder, projection was
  planned from the saved document and notes with no unsaved window (16, 5 and
  2 windows), the saved answers were merged, and coverage sections were rebuilt.
  Results under AC-018. The old source matches every saved coverage file
  exactly, which validates the method. `handwritten_indic_astra` was not
  replayed in this pass; its saved files predate this cycle's formats.
- **Hint retention, old against new filter** (scratch script, counts only).
  Identical span sets on all ten fixture PDFs with a text layer: BLS 478/478,
  CAPS 884/896, 1040 (1950) 1,762/1,785, W-9 936/936, Arabic 200/204, Chinese
  218/223, W-9 instructions and the rotated copy 965/970 each, gazette 222/222.
  Identical on `handwritten` (0/10), `handwritten_indic` (0/128) and the three
  redaction PDFs. Differences on four local documents: `imnci` 7,160 to 7,156,
  `afrikaans_math_grade_1_term_1` 5,602 to 5,597, `gpf_math` 12,058 to
  12,057, `mobayes` 11,099 to 11,095. No span was added anywhere. Unchanged on
  `caps_english_hl_grade_3_fs`, `cfsp_2026`, `gpf_reading`, `math_wolof_OA_fixed`,
  `uk_redacted`, and on `ci_wolof_weeks_12_13` and the Pulaar guide (0 kept
  with both). Filter time rose by about 1.5 to 2.2 times, for example `imnci`
  7.4 to 12.9 s and `gpf_reading` 14.6 to 25.0 s.
- **Full suite, Python 3.13.**
  `.venv/bin/python -B -m pytest -q -n auto -p no:cacheprovider -m 'not costs-money' --tb=short -rfE`:
  693 passed, 0 failed.
- **`just lint`** (outside the sandbox, which blocks the uv cache): exit 0.
  Reference pages regenerated, Markdown, `ruff check --fix`, `ruff format`,
  `ty`, `interrogate` (100%) and `zizmor` all pass, and `git status` shows no
  file changed besides the four test files.
- **`just test`** (outside the sandbox): exit 0. Tests with `--exitfirst`, then
  doctests (123 passed, 1 skipped), coverage 94% (19,054 statements, 727
  missed, 5,448 branches, 586 partial), and `coverage_badge.svg` unchanged.
- **Python 3.14.** `UV_PROJECT_ENVIRONMENT=<scratch> uv sync --offline --locked --python 3.14`,
  then the same pytest command: 693 passed. Doctests: 123 passed, 1 skipped.
- **Package.** `uv lock --check --offline`, `uv build --offline` and
  `uv run --locked --offline twine check --strict dist/*` pass for the wheel and
  sdist.
- **Not run: CI on the current head.** `gh pr view 53` shows PR 53 closed at
  `70ff076` with every check passed there. CI runs on pull requests to `main`,
  and the four fix commits and these tests have not been pushed. Windows has no
  local run.

### Earlier passes (source up to `6777a44`, tests up to `fe43b67`)

These results are kept where the four corrections do not touch their inputs,
and superseded where they do.

- **Superseded:** the full-suite counts (685 and 689), the earlier hint
  retention figures (replaced above; the Chinese figure there was misgrouped,
  and both filters give 218 of 223 now), the four-document replay's support
  counts for `imnci` and `handwritten` (the new matcher drops duplicate record
  ranges), and CI at `fe43b67` and `70ff076`.
- **Still valid:** AC-026 repricing (2.189201 over 14 rows) and the estimate
  figures, which rest on unchanged pricing code and ledgers; the supplement
  checks across fixtures, the authorized `handwritten` index 0 render, the F-5
  reproducer and the redaction PDF counts, which rest on unchanged
  `replay.py` and `rendering.py`; the overlay pixel checks and viewed sheets;
  the `imnci` 55–56 request rebuild; and the five approved live runs, whose
  evidence the replays above show the corrections leave intact.
- **Live runs by the user** (Claude Opus 5.5 for every step, pauses off,
  reviewed read-only): `handwritten_ro` all pages with `-vf -ro` (USD
  10.902039, estimate 11.53); `imnci_p60` page 60 then all pages with
  verification off (3.176955 + 37.618836, folder 40.795791); `get_photo_p7`
  page 7 then all pages with `-vf` (0.745602 + 6.622497, folder 7.368099).
  All five runs: USD 59.07. Remaining review issues: `handwritten_ro` 23,
  `get_photo_p7` 5, `imnci_p60` 374.
- **Validity controls from earlier passes** (equal-value, Astra, field-type,
  link-status, window, replay and readings tests failing on the source before
  their fixes) still hold. Those tests and their source are unchanged.

## Open Findings and Dependencies

- **Blocking: CI on the current head, AC-033.** The fixes and the four new tests
  need a CI run before the full gate can pass, above all the Windows wheel
  install and smoke test, which exercises the new MuPDF calls in
  `visibility.py`. `Active Work.BlockedOn` holds the question.
- **Observation: the stricter filter drops some visible text.** Not routed as a
  defect. The spec asks for one conservative filter that drops a hint when
  visibility cannot be established. Only hints change, the page image is
  still sent, and the volume is small. It is a regression from `24617c7`, and
  the review asked to keep genuine visible text, so the Reviewer should weigh
  it against [F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-004). Each lost span is visible in a local render:
  - A glyph is checked only against its own fill. Text drawn as a same-color
    outline first and a fill second changes no pixel with the fill, so the
    whole span is dropped. On `afrikaans_math_grade_1_term_1` the red 70-point
    cover title "Wiskunde" is lost on indexes 0 and 1 (four spans).
  - Thin glyphs that land on whole pixels show no edge contrast at 144 or
    200 dpi: underscores in rotated form labels on `imnci` indexes 84 and 86
    ("Name: … Age: … weeks", "Sex:", "Lt/Ht … cm", "What are the child's
    problems?"), a capital "I" in body text on `gpf_math` index 3, and periods
    in 3–4.4 point figure labels on `mobayes` ("GPT-5.4", "Kimi K2.5", "0.4").
    Since a span is kept only when every character passes, one such glyph
    drops the whole span.
  - 14 of about 120,000 spans across the PDFs checked. None of the fixture PDFs
    changed.
- **Observation: filter time** roughly doubles on text-heavy PDFs (above).
- **Observation: old outputs.** With the new source, `load` raises on facts or
  coverage saved under the old rules and asks for a rerun, which the resume
  handles. This follows the no-compatibility rule; the acceptance folders now
  need a refresh before `load` shows them.
- **Earlier observations, unchanged.** Overlapping glyph boxes count as cover;
  the contrast threshold of 24 drops a light-grey footer; `ActualText` is
  ignored; the `imnci` run with verification off leaves 374 review issues; the
  index 1 slash in `handwritten_ro` is quoted as a mark; replay counts later
  strokes over fill edges as cover, so authorized pages on five of nine public
  fixtures get a supplement.
- **[F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) to [F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-004).** Each correction passes its new test, the review's check
  and the further cases above. Closing them is the Reviewer's decision.
- **User decisions, 2026-12-18.** Earlier answers (Q1 to Q8) stand. This pass:
  the user approved one more scenario on `pipeline/current.py` (limit 6) for
  the [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) test.
- **Pending on other roles.** AC-035: Documenter.

## Resume or Handoff

Next action: once the user has committed the four tests, pushed `tz6/evals` and
CI has run on a pull request to `main`, read that run's results with
`gh pr view <n> --json headRefOid,statusCheckRollup`. Confirm its head contains
`684636c` and the tests digest above, and record each job's result under AC-033.
If every check passes, set `Status` to `COMPLETE`, run
`node .standards/bin/check.mjs`, pop Recovery Frame 1 and resume
`REVIEWING_IMPLEMENTATION` with `Handoff.Kind` `RESUME`. A CI failure is
diagnosed first: a test or configuration mistake is Tester's, and an
implementation defect goes to Developer with a new frame.

For the Reviewer, after that: the new tests and scratch checks are listed under
This pass. The visible-text observation is the one new finding to weigh against
[F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-004) at the major-only bar. The live-run outputs remain under
`pydelity-output/acceptance/`; do not transcribe the recovered contact
details.
