<!-- STANDARDS
Artifact: VERIFICATION
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Verification Report

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `Mode`:
`REVERIFY` `Status`: `COMPLETE` `User Style`: `tony` `Assessment Purpose`:
`FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Scope `.standards/docs/scope/<cycle>.md` (SHA-256 prefix `3b46a2b06efc5746`),
  AC-001 to AC-035, no retired IDs. Spec `.standards/docs/specs/<cycle>.md`
  (`f147feb7a3ce38f1`). Context `.standards/CONTEXT.md` (`3ca8d32462a98cf7`).
  Tester style `.standards/user-styles/tester/tony.md` (`e64ef290173c7c32`).
  All four are unchanged since the first pass.
- Development plan `.standards/docs/development/<cycle>.md`
  (`ed12444340f22379`): DEV-003 reopened for the fifth review and done again,
  all 18 steps `DONE`, `COMPLETE`, `AFTER_IMPLEMENTATION`, `Current Increment`
  `NONE`, `AUTONOMOUS`. Only DEV-003's self-check, its implementation notes and
  Plan Notes changed.
- Implementation review `.standards/docs/reviews/<cycle>/implementation.md`
  (`5177c7bd287b0e86`), `BLOCKED` with [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011) open and [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) to
  [F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010) resolved. Its checks Z and AA are the reproducers rerun below.
  It asks for R, S, U, T, W and X again and for the cost, edit, isolation and
  variant controls (B, G to N, P).
- Source: branch `tz6/evals` at `f1c4219`. Since `aaf372e`, the source of the
  previous pass, only `pipeline/current.py` (`26b6992902f7613e`) and
  `pipeline/runner.py` (`d5466f2cfb87b63c`) changed, both in `f1c4219`.
  `git diff d4563a3 f1c4219 -- src/pydelity` hashes to `d0c8d12853acc15b`, as
  the plan records. `d4563a3` added only the review, state and the two
  supplementary files under `artifacts/`. No version constant changed.
  `pyproject.toml`, `uv.lock`, `justfile`, `.github/`, `docs/`, `examples/` and
  `scripts/` are unchanged since `c4514d4`.
- Tests: unchanged since `0550db9` at entry, with a clean working tree. This
  pass adds one scenario to `tests/pydelity/pipeline/test_runner.py`, not
  committed (`b40690aad931f9da`, +59 lines). `git diff HEAD -- tests` hashes
  to `e7c7b799e47008e6`, and the cumulative `git diff b749645 -- tests` to
  `e26c411af886d66d`.
- Environment: macOS Darwin 27.2.0, Python 3.13.9 in `.venv`, Python 3.14.10 in
  a scratch environment synced offline from `uv.lock` in a copy of `HEAD`,
  PyMuPDF 2.1, pydantic-ai-slim 2.82.0, genai-prices 0.4.0. The strict
  editable install links every file under `src/pydelity`.
- Reason: REVERIFY. The fifth implementation review found [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011).
  Recovery Frame 1 (owner `DEVELOPING`, `RerunThrough` `TESTING`, `ResumeAt`
  `REVIEWING_IMPLEMENTATION`) routed it to Developer, who handed off for full
  verification. Purpose `FULL`, target `NONE`. Tester reruns on the preserved
  route and owns no frame, so no assignment is suspended.
- No live model calls and no private content viewed. Check X ran with
  `recover_obscured=True` on the committed 1965 scan only, with the
  supplementary render stubbed to return no image. Check F read token counts
  from the local acceptance ledgers and estimated the four local PDFs without
  writing anything. All other checks used committed fixture PDFs with loopback
  stand-ins.
- Session freshness: this chat holds no Developer implementation history.
  Client session metadata is not visible here, so no freshness is certified.
- Project references loaded: `NONE`.

## Acceptance Evidence

Rows marked "earlier pass" rest on results whose inputs the [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)
correction does not touch. Execution Evidence gives the reason for each reuse.
Rows that name checks of this pass are current for `f1c4219`.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001, AC-002 | Inspection of spec findings and remedies | Design evidence owned by Architect and accepted at planning. Not re-tested. |
| AC-003 | `test_cli.py` and `test_api.py` recovery cases; checks P and X | VERIFIED. Off by default, even with `-y`; `-ro`, `-nro`, YAML and mapping config, keyword argument on an async call; denial overrides a grant; another PDF's digest is refused before any request. They pass in the current suite. In P only the matching ordinary binding reads the previous document. In X a stopped authorized run hides its own folder's results and leaves the ordinary index byte-identical, including when it copies a changed survey. |
| AC-004 | `test_a_default_run_says_recovery_is_off...` | VERIFIED. Exact off notice in log and report. Passes in the current suite. |
| AC-005 | `test_white_text_on_white_paper_with_ink_inside_its_letters_is_left_out`; `test_visibility.py`; earlier review check D; recovered-result isolation tests | VERIFIED. Visibility code unchanged; the tests pass in the current suite. The stricter filter also drops a few visible spans (Open Findings). |
| AC-006 | Earlier pass: supplement tests, authorized index 0 render, live run `handwritten_ro` | VERIFIED. `replay.py`, `rendering.py` and `llm.py` did not change. |
| AC-007 | `test_replay.py` (earlier pass) | VERIFIED. Unchanged source and tests, passing in the current suite. |
| AC-008, AC-009 | Earlier pass: overlay tests, pixel check, viewed sheets, live run | VERIFIED. Overlay code unchanged. |
| AC-010, AC-011 | Earlier pass: `test_readings.py`, chain and quote tests, replays, live run | VERIFIED. Reading code unchanged. |
| AC-012, AC-013 | Earlier pass: live `imnci_p60`, link tests, replay | VERIFIED. Figure and link code unchanged. |
| AC-014, AC-015 | Earlier pass: styled-text and pack tests, rebuilt `imnci` window | VERIFIED. Window and pack code unchanged. |
| AC-016 | Earlier pass: live `get_photo_p7`, field-type test, replay | VERIFIED. Unchanged code. |
| AC-017 | Schema tests; checks G, H, J, P, W, Z and AA | VERIFIED. G resumes the saved correction with no request. H and J hide notes for a different supplied schema at a pause and keep matching ones. In P and W the edited schema stays byte-identical and is mapped as `edited`. In Z and AA a supplied schema with `schema_only` hides the old `proposed` notes after cancellation or failure, and resume maps it as `user` with one mapper request. |
| AC-018 | Replay of the three acceptance folders (earlier pass) | VERIFIED. Support, merge and coverage code unchanged. |
| AC-019 | Earlier pass: replay, figure and link cases | VERIFIED. Unchanged code. |
| AC-020 | `test_a_number_cited_from_a_cell_of_two_numbers...`; earlier review check C | VERIFIED. Unchanged code; the test passes in the current suite. |
| AC-021 | Coverage tests; earlier old-output resume | VERIFIED. Unchanged code. |
| AC-022 | `uv lock --check --offline` | VERIFIED. Unchanged lock resolves. |
| AC-023, AC-024 | Earlier pass: Astra every-step and pricing tests | VERIFIED. Provider and pricing code unchanged; tests pass in the current suite. |
| AC-025, AC-026 | Ledger tests; earlier independent repricing | VERIFIED. Pricing inputs unchanged. |
| AC-027 | `test_budget.py`; checks B, F, N, W and Z | VERIFIED for estimates after early exits: after every cancellation in Z and failure in W, `estimate` left `current.json` byte for byte unchanged and priced only the pending work. B and W stop at the limit with no request. Check F reproduces the review's fresh estimates on the four local PDFs exactly. |
| AC-028 | `test_a_run_that_fails_after_a_new_language_hides_the_previous_results`; checks Z, AA, R, S, U, T, W, X; the Tester probes; the previous passes' tests | VERIFIED. The new test fails on the pre-fix source and without the run-start hiding. After survey reuse with changed neighbors, styles, language or a supplied schema, cancellation in Z and failure in AA leave `load` with only the reused survey. The pre-fix source shows all six earlier results. Resume asks only for the changed work and matches `load`; the unchanged control sends nothing. `load` during a Spanish rerun never shows the French document, and failures in later planners show only checked earlier results. |
| AC-029 | Existing check and retry tests | VERIFIED by the current suite. |
| AC-030 | Checks K to N; `test_rechecking_the_page_break_keeps_the_saved_translations_and_plain_versions`; `test_a_withheld_translation_regains_its_plain_version_only_with_the_same_wording` | VERIFIED. K and L give the same counts and fields as at `aaf372e`. M keeps `Rouge` only for unchanged instructions. N resumes each interrupted document write with `[36, 36, 36]` and no request. In W the edit and all 36 variants survive a failed run with plain text off. Hint and projection code unchanged; losses on four local documents are in Open Findings. |
| AC-031 | `test_a_visible_arabic_title_and_subtitle_are_kept`; version inspection | VERIFIED. No probe, prompt or output version value changed in `f1c4219`. |
| AC-032 | Earlier replays, hint retention, old-output resume | VERIFIED offline. The correction changes which saved results are shown, not model answers. |
| AC-033 | Full suites and doctests on 3.13 and 3.14; `just lint`; `just test`; build, `twine check --strict`, lock check; earlier CI for the wheel smoke tests | VERIFIED. 705 tests on both interpreters, 123 doctests with 1 skipped, coverage 94% with the badge unchanged, and `just lint` leaves every file unchanged. No CI ran on `f1c4219`; the Windows, macOS and Ubuntu wheel smoke tests from `0acf39c` still apply, for the reason under Execution Evidence. |
| AC-034 | Earlier pass: three approved live runs, reports and spend | VERIFIED. Report and spend code unchanged. The correction changes which saved results a rerun shows before it checks them. The live runs had pauses off and completed in fresh folders. The folders remain historical evidence. |
| AC-035 | None | PENDING Documenter. Guides, examples and reference, including the interrupted-write caveat in `docs/src/content/docs/guides/domain-schema.md` and the reuse notes in `guides/assembly.md` and `guides/translation.md` that the review cites. |

## Scenario Budget

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `utils/visibility.py` | None before | 5: covered paint; invisible mode; fill and outline; Arabic title; white glyphs around dark ink ([F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-004)) | NONE |
| `pipeline/current.py` | Updated `test_api.py` current-output cases; `test_turning_the_survey_s_verifier_on_surveys_again_only_what_no_verifier_reviewed` for a new survey that keeps the pages | 11: default; `-ro`; `-nro`; another digest; no reuse; a generated schema left by another PDF ([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001)); a correction saved before its schema is written ([F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005)); a page-break review keeps the saved variants ([F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008)); a withheld translation regains its plain version with the same wording; a run stopped after a survey that turns the pages ([F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010)); a run that fails after a new language ([F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)) | +1 for [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001), approved by the user on 2026-12-18 (limit 6); +1 for [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005), approved on 2026-12-19 (limit 7); +2 for [F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009), approved on 2026-12-19 (limit 9); +1 for [F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010), approved on 2026-12-19 (limit 10); +1 for [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011), approved on 2026-12-19 (limit 11) |
| `proposing/domain_schema.py` | Existing schema-source tests | 2: a generated schema left by another PDF ([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001)); a correction saved before its schema is written ([F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005)); both also charged to `current.py` | NONE |
| `cli.py` | Existing option tests | 3: default notice; `-ro`; `-nro` | NONE |
| `api.py` | Existing API tests | 2: async grant and denial; non-boolean refusal | NONE |
| `config/schemas.py` | Existing config tests | 2: another digest; own digest with `-nro` | NONE |
| `pipeline/runner.py` | Existing run tests | 9: notice log line; separate reuse; a language change stopped by `max_cost` ([F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002)); a pause after translation with a supplied schema hides the saved notes ([F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006)); the same pause with nothing changed keeps them ([F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006) control); new translation instructions at the assembly pause hide the held translation ([F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009)); a withheld translation regains its plain version with the same wording; a saved page break hidden when only the survey's continuation notes change ([F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010)); a run that fails after a new language ([F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)) | +2 for [F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009), approved by the user on 2026-12-19 (limit 7); +1 for [F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010), approved on 2026-12-19 (limit 8); +1 for [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011), approved on 2026-12-19 (limit 9) |
| `surveying/facts.py` | Existing facts refresh and recovered-folder tests, which run the folder-aware suspension call | 0 | NONE |
| `report/html.py` | Existing report tests | 1: notice in report | NONE |
| `assembling/assembly.py` | Existing assembly and translation tests | 2: a new language chosen at the assembly pause keeps no earlier translation ([F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007)); a page-break review keeps the saved variants ([F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008)) | NONE |
| `translating/translation.py` | Existing translation tests | 4: new translation instructions at the assembly pause ([F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009)); the same instructions keep the held translation (control); a withheld translation regains its plain version with the same wording; new wording gets no plain version | NONE |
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
| Other changed files, including `projecting/projection.py` | Existing suite; scripted old-output resume | 0 | NONE |

**This pass's scenario ([F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)).** No committed test detected
the defect: with the run-start hiding call disabled by a scratch plugin, all
704 tests still passed. Both files the correction changed were at their
approved limits, and the user approved one more scenario on each on
2026-12-19. `test_a_run_that_fails_after_a_new_language_hides_the_previous_results`
in `tests/pydelity/pipeline/test_runner.py` is charged to `runner.py` (the run
hides saved results before it records new settings, and translation restores
the document only after its check) and to `current.py` (hidden entries cannot
be read on inspection). A completed French run is followed by a Spanish run
that reuses the survey and fails before page prompts. `load` must show the
failed Spanish run with only the reused survey and no request. Resume must ask
only the translator and simplifier, return Spanish and match `load`. The
neighbor, style and supplied-schema variants stay as scratch checks Z and AA.

The two scenarios of the previous pass are in `tests/pydelity/pipeline/test_runner.py`,
with the private helper `_with_survey`:

- `test_a_run_stopped_after_a_survey_that_turns_the_pages_hides_the_old_results`
  ([F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010)) is charged to `current.py`.
- `test_a_new_survey_with_other_continuation_notes_hides_the_old_page_break`
  ([F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010)) is charged to `runner.py`. The start-marker case is
  scratch check T only.

The async keyword case is charged to `api.py` only. Its folder and denial
outcomes repeat the `-ro` and `-nro` cases already charged to
`pipeline/current.py`.

The `merging.py` allocation was first planned as matched array items. Support
is recorded by place, and matched verbatim items must cite the same places, so
a second item adds nothing observable. The scenario covers equal scalars
instead; the keyed-record path is the F-1 reproducer.

The [F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002) scenario is charged to `runner.py` only. The refresh of facts
and coverage saved by the old rules (`facts.py`, `projection.py`) is a
fingerprint change, checked by the scripted old-output resume rather than a
committed scenario, since a test would have to hold outputs of a replaced
rule. The [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005) scenario is charged to `current.py` and `domain_schema.py`.
The [F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006) rows live in `test_domain_schema.py` but are charged to
`runner.py` only. The [F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007) scenario is charged to `assembly.py` only. The
[F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009) scenarios are in `test_translation.py` and charged as listed in
the table.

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

### This pass (source `f1c4219`, tests unchanged since `0550db9`)

Offline, from the repository root, on 2026-12-19. Local stand-ins only, with
non-loopback sockets refused. "Pre-fix source" means `src/` exported from
`d4563a3` into the session scratch folder and put first on `PYTHONPATH`; the
printed module path confirmed which copy ran. The scratch checks use the
review's check A setup: the autouse isolation fixture, the stand-in server and
the committed scan with canned answers. A scratch runner takes each review
check's Python block from the review and runs it unchanged, except where the
review itself says to allow an absent record (J, M).

- **Check Z** (review command, plus a supplied schema with `schema_only` and
  an identical repeat after resume). Current source: in all five cases
  (zero neighbors, unchanged, Spanish, styles, supplied schema) the
  cancelled `arun` records only the reused survey with no request, and `load`
  shows the survey with no pages, breaks, document, notes, domain or coverage.
  `estimate` leaves `current.json` unchanged and prices only the changed
  work (nothing for the unchanged case, translation only for Spanish).
  Resume asks two extractors and the break judge for zero neighbors, nothing
  for the unchanged case, the translator and simplifier for Spanish, the full
  chain with styles, and one mapper for the supplied schema (`user` notes).
  Each result matches `load`, and a repeat sends nothing. Pre-fix source:
  every case shows all six earlier results, French and `proposed` notes,
  beside the new settings; resumes and estimates are the same.
- **Check AA** (review command). Current source: the five reuse failures
  (unchanged, zero neighbors, styles, Spanish, supplied schema) show `failed`,
  no request and none of the six results. The new-survey control asks the
  surveyor and hides them as before. Resumes match Z and `load`. Pre-fix
  source: all five reuse failures show the six earlier results.
- **Checks R, S, U and S with the profile unchanged.** A 90° survey hides
  pages, break and later results on pause, interrupt, cancellation and a
  standalone `survey` (no request). Each resume asks two extractors, the
  break judge and the outliner and gives `[90, 90]`. Unchanged profile: the
  same points hide the results, and resume restores `[0, 0]`, the break and
  all four later results with no request.
- **Check T.** Changing only continuation notes or only start markers keeps
  both pages, hides the break and the document, and the next run asks only
  the break judge and the outliner. An unchanged answer keeps the break and
  sends nothing.
- **Check W.** Both failed runs show no document, notes, domain or coverage.
  `estimate` leaves the index unchanged. The USD 0.01 limit stops with no
  request. Same orientation: resume asks only the mapper and projector. Page
  index 1 turned: only page 0 loads, extracting page index 1 alone sends
  nothing, and resume asks for that page, the break, the outliner, mapper and
  projector. Both keep the edit byte for byte as `edited`, all 36 variant
  sets and the original text keys, match `load` and repeat with no request.
- **Check X** (supplementary render stubbed). Direct replacement and a survey
  copied from the ordinary folder both leave the authorized folder with the
  90° survey, no pages, breaks or later results. Resume asks the four
  requests of R and matches `load`, and the ordinary `current.json` stays
  byte-identical.
- **Checks K to N, P, B and G to J** (cost, edit, isolation and variant
  controls). All exited 0 with the results the review recorded at `0550db9`.
  K keeps `[36, 36, 36]` in all three branches, repeats send nothing, and
  turning both options on sends one simplifier request after the assembly
  change only. L keeps the note, its variants, French, value and citations in
  all six folders. M keeps `Rouge` for unchanged instructions and hides it
  for new ones. N resumes each interrupted document write with
  `[36, 36, 36]` and no request; the damaged copy gives `[0, 0, 0]`. P binds
  only the matching ordinary folder and maps the edit with only the break,
  mapper and projector. B stops at both limits with no request or stale
  output and resumes in Spanish. G resumes the saved correction with no
  request. H and J hide notes for a different supplied schema at the pause
  and keep matching ones on reload. I and J withhold French for Spanish.
- **Tester probes** (scratch, current against pre-fix source).
  1. After a Spanish rerun fails or is interrupted at prompt preparation,
     `report.html` holds no French text on either source, and `load` shows
     nothing on the current source.
  2. `load` called as each planner starts during a Spanish rerun with pauses
     off: before page planning nothing is shown; then pages; then pages and
     break; the document stays hidden through translation planning. The
     pre-fix source shows the French document under the Spanish record until
     translation planning. The finished run asks only the translator and
     simplifier and matches `load`.
  3. A `RuntimeError` in `plan_translation` (Spanish), `plan_schema` (new
     instructions), `plan_projection` (new instructions) or `plan_breaks` (new
     instructions) shows only the results before the failed step, each equal
     to the first run's, with no request. The report holds French only when
     the French document is current. Each resume asks only the failed step's
     work and matches `load`. The pre-fix source shows all six results in
     each case.
- **Controlled defects** (scratch pytest plugins on the current source). With
  only the run-start hiding call disabled, the full suite still passes 704,
  so no committed test detects [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011) (a sanity test confirmed the plugin
  replaced the call). With all hiding disabled,
  `test_a_run_stopped_after_a_survey_that_turns_the_pages_hides_the_old_results`
  fails at line 431 with both old pages shown, so the previous pass's
  scenario still detects its defect. The notes scenario and
  `test_a_rerun_with_unchanged_inputs_reuses_everything` pass, since break
  hiding does not depend on that call.
- **Check F** (review command, output folder renamed
  `tester-estimate-ae66464c`). Exit 0, no folder written. With verification
  off and on, the token counts, totals (USD 14.11 → 29.59, 6.00 → 12.66,
  157.68 → 326.50, 12.72 → 26.67) and request limits (114 → 282, 51 → 120,
  1089 → 2736, 102 → 252) for `handwritten`, `handwritten_indic`, `imnci` and
  `get_photo` equal the review's table. Fresh folders do not reach the
  refactored `_breaks_estimate` branch for saved pages; W and Z cover it.
- **New test.** Passes on the current source. Fails at line 487 on the
  pre-fix source and with only the run-start hiding disabled, both times
  because `load` returns the two French-run pages. `ruff check`,
  `ruff format --check`, `ty` and `interrogate` pass on the file.
- **Full suite** on 3.13:
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests`
  passed 704 with 34 warnings in 115.7 s, exit 0, before the new test.
- **`just test`** (outside the sandbox, which blocks the uv cache lock):
  exit 0. 705 tests, then doctests (123 passed, 1 skipped), coverage 94%
  (19,242 statements, 746 missed, 5,540 branches, 596 partial) and
  `coverage_badge.svg` unchanged.
- **`just lint`** (outside the sandbox): exit 0. Reference pages regenerated
  with no change, Markdown, the STANDARDS check, `ruff check --fix`,
  `ruff format` (167 files unchanged), `ty`, `interrogate` (100%) and
  `zizmor` pass. Prettier leaves this report and the review unformatted with
  a warning, as before. No file changed besides this report and the test.
- **Python 3.14.** In a scratch copy of `HEAD`,
  `UV_PROJECT_ENVIRONMENT=<scratch> uv sync --offline --locked --python 3.14`;
  then, from the checkout,
  `python -B -m pytest -q -n auto -p no:cacheprovider -m 'not costs-money' tests`:
  705 passed. Doctests in the copy: 123 passed, 1 skipped.
- **Package.** `uv lock --check --offline` passes. In the copy,
  `uv build --offline --python 3.14` into a scratch folder and
  `twine check --strict` pass for the wheel and sdist.
- **CI.** CI runs only on pull requests to `main`, so nothing ran on
  `f1c4219`. The 3.13 and 3.14 suites, lint and build ran locally above. The
  wheel smoke tests on Windows, macOS and Ubuntu from `0acf39c` (run
  `50428819291`) still apply: the smoke script runs each provider in a fresh
  folder with the pause off, where hiding saved results at the start of a run
  finds nothing to hide, and the packaging inputs are unchanged. The docs
  build (run `50428819357`) still applies: `docs/` is unchanged and
  `just lint` regenerated no reference page.

### Pass at `aaf372e` (tests `2509e9d53caa9a8e`, committed in `0550db9`)

- **Still valid:** the two scenarios added then, which pass in this pass's
  suite; the controlled-defect result for the stopped-run scenario, repeated
  above on the current source; checks Y (copied survey, now also covered by
  X) and the tracing of survey writes, whose survey-write path did not change
  in `f1c4219`.
- **Superseded:** the full-suite count, `just test`, lint, 3.14, package and
  CI-reuse results as evidence for the current source; checks K to N, P, R,
  S, T, U, W and X, replaced above.

### Pass at `c4514d4` (tests `69fb487954ea42e5`)

- **Still valid:** the five scenarios added then, which pass in this pass's
  suite; their pre-fix and controlled-defect results, whose source
  (`assembly.py`, `translation.py`) did not change since; checks Q and S of
  that pass (assembly pause variants and standalone assembly) as history.
- **Superseded:** the full-suite count (702), lint, 3.14 and package results
  as evidence for the current source, and checks K to N, replaced above.

### Pass at `b749645` (tests `f495f7970d4b648b`)

- **Still valid:** the four scenarios added then, which pass in this pass's
  suite; review checks G to J, repeated above; the pre-fix and
  controlled-defect results for those scenarios, whose source
  (`domain_schema.py`) did not change since.
- **Superseded:** the full-suite count (697), lint and 3.14 results.

### Pass at `684636c` (tests `0acf39c`)

- **Still valid:** review checks C and D and their tests (unchanged support
  and visibility code); the [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) and [F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002) tests, which pass in this pass's
  suite; the hint-retention counts and acceptance replays (unchanged hint,
  merge and coverage code); the old-output resume (unchanged fingerprints).
- **Superseded:** the full-suite count (693) and CI at `0acf39c` as evidence
  for lint and tests on the current source. Review checks A and B as scratch
  runs are not repeated; their committed tests pass.

### Earlier passes (source up to `6777a44`, tests up to `fe43b67`)

These results are kept where later corrections do not touch their inputs, and
superseded where they do.

- **Superseded:** the full-suite counts (685 and 689), the earlier hint
  retention figures, the four-document replay's support counts for `imnci` and
  `handwritten`, and CI at `fe43b67` and `70ff076`.
- **Still valid:** AC-026 repricing (2.189201 over 14 rows) and the estimate
  figures, which rest on unchanged pricing code and ledgers; the supplement
  checks across fixtures, the authorized `handwritten` index 0 render, the F-5
  reproducer and the redaction PDF counts, which rest on unchanged
  `replay.py` and `rendering.py`; the overlay pixel checks and viewed sheets;
  the `imnci` 55–56 request rebuild; and the five approved live runs.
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

- **Observation: an interrupted rerun hides valid results.** Every run now
  hides the folder's saved results before it records its settings, including
  a rerun with unchanged settings. If that rerun stops before its checks
  finish, `load` shows only the survey until the next run, which restores
  everything with no request (Z, AA, U). The design asks to hide stale
  results and record partial progress, and nothing stale is shown, so this is
  not routed.
- **Observation: a new survey rebuilds later results.** Unchanged since the
  previous pass. Every survey write hides the folder's pages and later
  results, even when the new survey keeps the profile. The next run restores
  matching pages and rebuilds the rest from saved answers with no model
  request, so only `assembled_at` and the report change.
- **Observation: paused results and saved notes.** When a run pauses before
  the schema with unchanged schema inputs, the returned result has no schema
  notes while `load` shows the saved ones, which still fit (check J). Not
  routed: the notes shown are current, and for changed inputs both give none.
- **Observation: the stricter filter drops some visible text.** Unchanged;
  the Reviewer weighed it at the major-only bar. 14 of about 120,000 spans
  across the PDFs checked, none in the fixture PDFs: same-color outline then
  fill (the red "Wiskunde" cover title on `afrikaans_math_grade_1_term_1`),
  and thin glyphs on whole pixels (`imnci` indexes 84 and 86, `gpf_math`
  index 3, `mobayes` figure labels).
- **Observation: filter time** roughly doubles on text-heavy PDFs.
- **Observation: old outputs.** With the current source, `load` raises on
  facts or coverage saved under the old rules and asks for a rerun, which the
  resume handles. The acceptance folders need a refresh before `load` shows
  them.
- **Earlier observations, unchanged.** Overlapping glyph boxes count as cover;
  the contrast threshold of 24 drops a light-grey footer; `ActualText` is
  ignored; the `imnci` run with verification off leaves 374 review issues; the
  index 1 slash in `handwritten_ro` is quoted as a mark; replay counts later
  strokes over fill edges as cover.
- **[F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011).** The correction passes Z, AA, R, S, U, T, W, X,
  the Tester probes and its new test on the current source, and the pre-fix
  source fails Z, AA, the probes and the test. Closing it is the Reviewer's
  decision.
- **User decisions.** Earlier answers (Q1 to Q8 and the budget increases of
  2026-12-18 and 2026-12-19) stand. On 2026-12-19 the user approved one more
  scenario on `pipeline/runner.py` (limit 9) and `pipeline/current.py` (limit
  11) for the [F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011) test. No question is open.
- **Pending on other roles.** AC-035: Documenter, including the
  interrupted-write caveat in the domain schema guide and the reuse notes in
  the assembly and translation guides.

## Resume or Handoff

Full verification passed for source `f1c4219` and the uncommitted test change
with digest `e7c7b799e47008e6`. Recovery Frame 1 ([F-011](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-011)) reached its rerun
boundary at `TESTING`, so it is popped and the workflow resumes at
`REVIEWING_IMPLEMENTATION` with `Handoff.Kind` `RESUME`. No Tester assignment
is suspended.

For the Reviewer (review kind `IMPLEMENTATION`): the new scenario is
`test_a_run_that_fails_after_a_new_language_hides_the_previous_results` in
`tests/pydelity/pipeline/test_runner.py`. Committing it with the same content
keeps the test digest. The scratch checks under This pass repeat the review's
Z, AA, R, S, U, T, W, X, B, F, G to N and P, and add three Tester probes
(report after an early exit, `load` as each planner starts, failures in later
planners). No CI ran on `f1c4219`; the reuse of earlier wheel smoke and docs
results is explained above. AC-035 stays with Documenter.
