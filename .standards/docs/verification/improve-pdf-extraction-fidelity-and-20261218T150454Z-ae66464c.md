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
  (`e7908ae5a0c01586`): DEV-003 reopened for the fourth review and done again,
  all 18 steps `DONE`, `COMPLETE`, `AFTER_IMPLEMENTATION`, `Current Increment`
  `NONE`, `AUTONOMOUS`. Only DEV-003's self-check, its implementation notes and
  Plan Notes changed.
- Implementation review `.standards/docs/reviews/<cycle>/implementation.md`
  (`aa1f4a110da31531`), `BLOCKED` with [F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010) open and [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) to
  [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009) resolved. Its checks R, S and U are the reproducers rerun below,
  and its K to N and P are the regression checks it asked for.
- Source: branch `tz6/evals` at `aaf372e`. Since `c4514d4`, the source of the
  previous pass, only these changed, all in `aaf372e`:
  `pipeline/current.py` (`01d9f253760fde34`), `pipeline/runner.py`
  (`16297c4b783bdb08`) and `surveying/facts.py` (`3dde3d35e3a8d4ce`).
  `git diff 5172d82 aaf372e -- src/pydelity` hashes to `d1ac38c98e57f43a`, as
  the plan records. No version constant changed. `pyproject.toml`, `uv.lock`,
  `justfile`, `.github/`, `docs/`, `examples/` and `scripts/` are unchanged
  since `c4514d4`.
- Tests: the previous pass's five scenarios are committed in `5172d82`. This
  pass adds two scenarios in `tests/pydelity/pipeline/test_runner.py`, not
  committed (`75a7c14817ef8c81`, +115 lines). `git diff HEAD -- tests` hashes
  to `2509e9d53caa9a8e`, and the cumulative `git diff b749645 -- tests` to
  `c8ce6f8c7b28b3a3`.
- Environment: macOS Darwin 27.2.0, Python 3.13.9 in `.venv`, Python 3.14.10 in
  a scratch environment synced offline from `uv.lock` in a copy of `HEAD`,
  PyMuPDF 2.1, pydantic-ai-slim 2.82.0, genai-prices 0.4.0. The editable
  install links every file under `src/pydelity`.
- Reason: REVERIFY. The fourth implementation review found [F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010).
  Recovery Frame 1 (owner `DEVELOPING`, `RerunThrough` `TESTING`, `ResumeAt`
  `REVIEWING_IMPLEMENTATION`) routed it to Developer, who handed off for full
  verification. Purpose `FULL`, target `NONE`. Tester reruns on the preserved
  route and owns no frame, so no assignment is suspended.
- No live model calls and no private content viewed. Checks X and Y ran with
  `recover_obscured=True` on the committed 1965 scan only. All other checks
  used committed fixture PDFs (the scan and generated blank PDFs) with
  loopback stand-ins.
- Session freshness: this chat holds no Developer implementation history.
  Client session metadata is not visible here, so no freshness is certified.
- Project references loaded: `NONE`.

## Acceptance Evidence

Rows marked "earlier pass" rest on results whose inputs the [F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010)
correction does not touch. Execution Evidence gives the reason for each reuse.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001, AC-002 | Inspection of spec findings and remedies | Design evidence owned by Architect and accepted at planning. Not re-tested. |
| AC-003 | `test_cli.py` and `test_api.py` recovery cases (earlier pass); checks P, X and Y | VERIFIED. Off by default, even with `-y`; `-ro`, `-nro`, YAML and mapping config, keyword argument on an async call; denial overrides a grant; another PDF's digest is refused before any request. They pass in the current suites. In P only the matching ordinary binding reads the previous document. In X a stopped authorized run with a turned survey hides its own folder's pages and leaves the ordinary index byte-identical. |
| AC-004 | `test_a_default_run_says_recovery_is_off...` | VERIFIED. Exact off notice in log and report. Passes in the current suites. |
| AC-005 | `test_white_text_on_white_paper_with_ink_inside_its_letters_is_left_out`; `test_visibility.py`; earlier review check D; recovered-result isolation tests | VERIFIED. Visibility code unchanged; the tests pass in the current suites. The stricter filter also drops a few visible spans (Open Findings). |
| AC-006 | Earlier pass: supplement tests, authorized index 0 render, live run `handwritten_ro` | VERIFIED. `replay.py`, `rendering.py` and `llm.py` did not change. |
| AC-007 | `test_replay.py` (earlier pass) | VERIFIED. Unchanged source and tests, passing in the current suites. |
| AC-008, AC-009 | Earlier pass: overlay tests, pixel check, viewed sheets, live run | VERIFIED. Overlay code unchanged. |
| AC-010, AC-011 | Earlier pass: `test_readings.py`, chain and quote tests, replays, live run | VERIFIED. Reading code unchanged. |
| AC-012, AC-013 | Earlier pass: live `imnci_p60`, link tests, replay | VERIFIED. Figure and link code unchanged. |
| AC-014, AC-015 | Earlier pass: styled-text and pack tests, rebuilt `imnci` window | VERIFIED. Window and pack code unchanged. |
| AC-016 | Earlier pass: live `get_photo_p7`, field-type test, replay | VERIFIED. Unchanged code. |
| AC-017 | Schema tests; checks P and W | VERIFIED. Schema code did not change in `aaf372e`. In P the edited schema stays byte-identical and is mapped as `edited` after a page-break review. In W it stays byte-identical and is mapped as `edited` after a survey change that is stopped, interrupted or failed and then resumed. |
| AC-018 | Replay of the three acceptance folders (earlier pass) | VERIFIED. Support, merge and coverage code unchanged. |
| AC-019 | Earlier pass: replay, figure and link cases | VERIFIED. Unchanged code. |
| AC-020 | `test_a_number_cited_from_a_cell_of_two_numbers...`; earlier review check C | VERIFIED. Unchanged code; the test passes in the current suites. |
| AC-021 | Coverage tests; earlier old-output resume | VERIFIED. Unchanged code. |
| AC-022 | `uv lock --check --offline` | VERIFIED. Unchanged lock resolves. |
| AC-023, AC-024 | Earlier pass: Astra every-step and pricing tests | VERIFIED. Provider and pricing code unchanged; tests pass in the current suites. |
| AC-025, AC-026 | Ledger tests; earlier independent repricing | VERIFIED. Pricing inputs unchanged. |
| AC-027 | `test_budget.py`; checks N and W | VERIFIED. After each stop, interruption or failure in W, `estimate` left `current.json` byte for byte unchanged, as it did after each interruption in N. Budget tests pass in the current suites. |
| AC-028 | The two new tests; checks R, S, U, T, W, X and Y; the previous pass's tests; checks K to N | VERIFIED. After a new survey turns the pages, a pause, a keyboard interrupt during prompt preparation, a failure there or public cancellation of `arun` hides the old pages, page break, document, schema notes, domain and coverage from `load`, and a standalone survey keeps them hidden with no request. Resume extracts both pages at 90° and asks for the break and outline again, and the result matches `load`. With an unchanged profile the resume sends nothing. When only the survey's continuation notes or start markers change, a standalone extraction reuses both pages, `load` leaves out the old verdict, and the next run asks for the break and outline only. The authorized folder hides its own pages and leaves the ordinary result untouched, including when it copies a changed survey from the ordinary folder. |
| AC-029 | Existing check and retry tests | VERIFIED by the current suites. |
| AC-030 | Checks K, L and W; `test_rechecking_the_page_break_keeps_the_saved_translations_and_plain_versions`; `test_a_withheld_translation_regains_its_plain_version_only_with_the_same_wording` | VERIFIED. K and L give the same counts and fields as at `c4514d4`. In W, with plain text off, a survey change with the same or a turned profile, stopped or failed before page prompts, still ends with 36 plain versions, translations and translated plain versions and the original text keys, and turning both options on again sends nothing. Hint and projection code unchanged; losses on four local documents are in Open Findings. |
| AC-031 | `test_a_visible_arabic_title_and_subtitle_are_kept`; version inspection | VERIFIED. No probe, prompt or output version value changed in `aaf372e`. |
| AC-032 | Earlier replays, hint retention, old-output resume | VERIFIED offline. The correction changes which saved results are shown, not model answers. |
| AC-033 | Full suites and doctests on 3.13 and 3.14; `just lint`; `just test`; build, `twine check --strict`, lock check; earlier CI for the wheel smoke tests | VERIFIED. 704 tests on both interpreters, 123 doctests with 1 skipped, coverage 94% with the badge unchanged, and `just lint` leaves every file unchanged. No CI ran on `aaf372e`; the Windows, macOS and Ubuntu wheel smoke tests from `0acf39c` still apply, for the reason under Execution Evidence. |
| AC-034 | Earlier pass: three approved live runs, reports and spend | VERIFIED. Report and spend code unchanged. The correction touches survey replacement in a folder that already has pages, and loading breaks. The live runs had pauses off and completed in fresh folders, so they never replaced a survey. The folders remain historical evidence. |
| AC-035 | None | PENDING Documenter. Guides, examples and reference, including the interrupted-write caveat in `docs/src/content/docs/guides/domain-schema.md` and the reuse notes in `guides/assembly.md` and `guides/translation.md` that the review cites. |

## Scenario Budget

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `utils/visibility.py` | None before | 5: covered paint; invisible mode; fill and outline; Arabic title; white glyphs around dark ink ([F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-004)) | NONE |
| `pipeline/current.py` | Updated `test_api.py` current-output cases; `test_turning_the_survey_s_verifier_on_surveys_again_only_what_no_verifier_reviewed` for a new survey that keeps the pages | 10: default; `-ro`; `-nro`; another digest; no reuse; a generated schema left by another PDF ([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001)); a correction saved before its schema is written ([F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005)); a page-break review keeps the saved variants ([F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008)); a withheld translation regains its plain version with the same wording; a run stopped after a survey that turns the pages ([F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010)) | +1 for [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001), approved by the user on 2026-12-18 (limit 6); +1 for [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005), approved on 2026-12-19 (limit 7); +2 for [F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009), approved on 2026-12-19 (limit 9); +1 for [F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010), approved on 2026-12-19 (limit 10) |
| `proposing/domain_schema.py` | Existing schema-source tests | 2: a generated schema left by another PDF ([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001)); a correction saved before its schema is written ([F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005)); both also charged to `current.py` | NONE |
| `cli.py` | Existing option tests | 3: default notice; `-ro`; `-nro` | NONE |
| `api.py` | Existing API tests | 2: async grant and denial; non-boolean refusal | NONE |
| `config/schemas.py` | Existing config tests | 2: another digest; own digest with `-nro` | NONE |
| `pipeline/runner.py` | Existing run tests | 8: notice log line; separate reuse; a language change stopped by `max_cost` ([F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002)); a pause after translation with a supplied schema hides the saved notes ([F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006)); the same pause with nothing changed keeps them ([F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006) control); new translation instructions at the assembly pause hide the held translation ([F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009)); a withheld translation regains its plain version with the same wording; a saved page break hidden when only the survey's continuation notes change ([F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010)) | +2 for [F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009), approved by the user on 2026-12-19 (limit 7); +1 for [F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010), approved on 2026-12-19 (limit 8) |
| `surveying/facts.py` | Existing facts refresh and recovered-folder tests, which run the folder-aware suspension call (line 325 is covered in `just test`) | 0 | NONE |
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

The two scenarios of this pass are in `tests/pydelity/pipeline/test_runner.py`,
with the private helper `_with_survey`:

- `test_a_run_stopped_after_a_survey_that_turns_the_pages_hides_the_old_results`
  ([F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010)) is charged to `current.py`, whose `_publish` now hides the
  folder's pages before it writes a survey. It stops the run at
  `runner.prepare_prompts`, the interval the review identified, as the
  existing schema tests stop at `ask_proposer`.
- `test_a_new_survey_with_other_continuation_notes_hides_the_old_page_break`
  ([F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010)) is charged to `runner.py`, whose `_load_breaks` now compares
  the verdict's continuation notes and start markers with the survey's. The
  start-marker case is scratch check T only.

The unchanged-profile control (review check U) needs no new scenario. A
tracing plugin over the full suite showed that
`test_turning_the_survey_s_verifier_on_surveys_again_only_what_no_verifier_reviewed`
hides both pages when the new survey is written and restores both, with only
the surveyor and verifier asked. A schema overwrite test and a neighbor-count
test also hide and restore pages through the new path.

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

### This pass (source `aaf372e`, tests digest `2509e9d53caa9a8e` over `HEAD`)

Offline, from the repository root, on 2026-12-19. Local stand-ins only, with
non-loopback sockets refused. "Pre-fix source" means `src/` exported from
`5172d82` into the session scratch folder and put first on `PYTHONPATH`. The
scratch checks share the setup of the review's check A: the autouse isolation
fixture, the stand-in server and the committed PDFs with canned answers.

- **New tests.** Both pass on the current source. On the pre-fix source
  both fail at the defect: the stopped run's `load` returns both 0° pages
  and the break, and the extraction after new notes loads the old verdict.
  Two scratch pytest plugins act as controlled defects on the current
  source. Turning `current.suspend_pages` into a no-op fails only the
  stopped-run test, at the same assertion. Giving `_load_breaks` a survey
  with the verdict's own notes and markers fails only the notes test, at its
  break assertion, while `test_a_rerun_with_unchanged_inputs_reuses_everything`
  still passes. `ruff check`, `ruff format --check` and `ty` pass on the file.
- **Check R** (review command, plus a print of which results are absent).
  Current source: with a 90° survey, both the pause and an interrupt at
  `prepare_prompts` give `load` with the new survey, no pages, no break and
  no document, schema notes, domain or coverage. Each resume asks two
  extractors, the break judge and the outliner, returns two 90° pages and
  matches `load`. Pre-fix source: the interrupt shows both 0° pages, one
  break and all four original results beside the 90° survey.
- **Check S** (review command). Current source: cancelling `arun` once the
  new survey is published gives the same hidden state as R. A standalone
  `survey` then sends nothing and keeps it hidden. Resume gives two 90° pages
  and matches `load`. Pre-fix source: the cancelled and survey-only reloads
  show the old pages, break and results.
- **Check U** (R and S with the profile unchanged). Pause, interrupt and
  cancellation hide the same results. Each resume sends no request and
  returns both 0° pages, matching `load`. Compared with the pre-fix source,
  a re-requested survey with an unchanged profile now rebuilds the document
  locally (only `assembled_at` differs) where it used to keep the file
  (Open Findings).
- **Check T** (survey hints, scratch). After a full run, a new survey that
  changes only the continuation notes, or only the start markers, then a
  standalone `extract`: both pages reused with no extractor request, `load`
  shows no break and no document, and the next run asks only the break
  judge and the outliner. With an unchanged answer the break stays and the
  run sends nothing. Pre-fix source: the old break and document stay
  visible after the extraction.
- **Check W** (retention, edits, estimates and failure, scratch). With an
  edited schema and a French run, then plain text off and new survey
  instructions: an unchanged profile stopped at `prepare_prompts`, a 90°
  profile stopped there, and a 90° profile whose preparation raises
  `RuntimeError`. Each `load` shows `interrupted` or `failed` with nothing
  from the old pages. `estimate` leaves `current.json` unchanged. Each resume
  keeps the edit byte for byte as `edited`, the original text keys and
  `[36, 36, 36]`, sends nothing for the unchanged profile and the two
  extractors, break and outliner for 90°, and matches `load`. Turning
  translation and plain text on again sends nothing.
- **Check X** (authorized folder, scratch). After an ordinary and an
  authorized run, a 90° survey for the authorized run stopped at
  `prepare_prompts` hides the child folder's pages, break and results, and
  the root `current.json` stays byte-identical. Resume of the child asks two
  extractors, the break and the outliner and matches `load`. The pre-fix
  source shows the child's old pages and results. On both sources a root
  `load` differs from the ordinary run only in the shared ledger and the
  record's totals, which count the authorized runs' spend.
- **Check Y** (copied survey, scratch). The committed suite does not reach
  `current.snapshot`'s copy (lines 973 to 990 are missed). After an ordinary
  and an authorized run at 0°, an ordinary run with new instructions takes a
  90° survey. The authorized run with the same settings then copies the
  root's survey over its own, with no survey request, and is stopped at
  `prepare_prompts`. Current source: the child's `load` shows the 90° survey
  with no pages, break or results, and its resume asks two extractors, the
  break and the outliner and matches `load`. Pre-fix source: the child shows
  both 0° pages, one break and all four results beside the copied survey.
- **Review checks K to N and P** (review commands, M with its optional
  `getattr`). All exited 0 with the results the review recorded at
  `5172d82`. K keeps `[36, 36, 36]` in all three branches, repeats send
  nothing, and turning both options on sends one simplifier request after
  the assembly change only. L keeps the whole note's three variants, French
  and the domain value and citations in all six folders. M keeps `Rouge`
  for unchanged instructions and hides it for new ones, whose resume sends
  the instructions to the translator and simplifier. N resumes each
  interrupted document write with `[36, 36, 36]` and no request, `estimate`
  leaves the index unchanged, and the damaged copy gives `[0, 0, 0]`. P binds
  only the matching ordinary folder, gives `[0, 0, 0]` for another digest,
  and maps the edit with only the break, mapper and projector.
- **Tracing over the full suite** (scratch plugin wrapping
  `current.select_pages` and `current._publish`). In 18 tests a run hides
  saved pages through this path, and each of them writes a survey. Three of
  them also restore the pages: the survey verifier test named under Scenario
  Budget, `test_an_overwrite_with_the_pause_on_keeps_an_edit_for_the_next_run_to_map`
  and `test_a_page_file_made_at_another_neighbor_count_is_extracted_again`.
- **Full suite** on 3.13:
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests`
  passed 702 before the new tests were added, exit 0.
- **`just test`** (outside the sandbox, which blocks the uv cache): exit 0.
  704 tests with `--exitfirst`, then doctests (123 passed, 1 skipped),
  coverage 94% (19,215 statements, 746 missed, 5,536 branches, 595 partial)
  and `coverage_badge.svg` unchanged.
- **Python 3.14.** In a scratch copy of `HEAD`,
  `UV_PROJECT_ENVIRONMENT=<scratch> uv sync --offline --locked --python 3.14`;
  then, from the checkout,
  `python -B -m pytest -q -n auto -p no:cacheprovider -m 'not costs-money' tests`:
  704 passed. Doctests in the copy: 123 passed, 1 skipped.
- **Package.** `uv lock --check --offline` passes. In the copy,
  `uv build --offline --python 3.14` into a scratch folder and
  `twine check --strict` pass for the wheel and sdist.
- **CI.** CI runs only on pull requests to `main`, and draft PR 54 is closed at
  `0acf39c`, so nothing ran on `aaf372e`. The 3.13 and 3.14 suites, lint and
  build ran locally above. The wheel smoke tests on Windows, macOS and Ubuntu
  from `0acf39c` (run `50428819291`) still apply: the smoke script runs each
  provider in a fresh folder with the pause off, so it never replaces a
  survey in a folder with pages, and the packaging inputs are unchanged. The
  docs build (run `50428819357`) still applies: `docs/` is unchanged and
  `just lint` regenerated no reference page.
- **`just lint`** (outside the sandbox): exit 0. Reference pages
  regenerated with no change, Markdown, the STANDARDS check, `ruff check
  --fix`, `ruff format`, `ty`, `interrogate` (3,357 of 3,357) and `zizmor`
  pass. Prettier leaves this report and the review unformatted with a
  warning, as before. A first run found the nested `stop` in the new test
  without a docstring: interrogate still passed at a rounded 100.0% and
  rewrote `interrogate_badge.svg` to read `100.0%`. The docstring was added,
  the committed badge restored, and the second run and a later
  `interrogate` left every file unchanged besides the test file and this
  report. `just test` and the 3.14 suite above ran again on the final test
  file.

### Pass at `c4514d4` (tests `69fb487954ea42e5`)

- **Still valid:** the five scenarios added then, which pass in this pass's
  suites; their pre-fix and controlled-defect results, whose source
  (`assembly.py`, `translation.py` and the variant parts of `current.py` and
  `runner.py`) did not change in `aaf372e`; checks Q and S of that pass
  (assembly pause variants and standalone assembly), which do not replace a
  survey; check P of that pass (recovered index separation), now joined by X.
- **Superseded:** the full-suite count (702), lint, 3.14 and package results
  as evidence for the current source, and checks K to N, replaced above.

### Pass at `b749645` (tests `f495f7970d4b648b`)

- **Still valid:** the four scenarios added then, which pass in this pass's
  suites; review checks G to J; the pre-fix and controlled-defect results for
  those scenarios, whose source (`domain_schema.py`, the schema parts of
  `current.py` and the pause code they run) did not change since.
- **Superseded:** the full-suite count (697), lint and 3.14 results.

### Pass at `684636c` (tests `0acf39c`)

- **Still valid:** review checks C and D and their tests (unchanged support
  and visibility code); the [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) and [F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002) tests, which pass in this pass's
  suites; the hint-retention counts and acceptance replays (unchanged hint,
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

- **Observation: a new survey rebuilds later results.** Every survey write
  now hides the folder's pages and withdraws the document, schema notes,
  domain, coverage and report, even when the new survey keeps the profile.
  The next run restores matching pages and rebuilds the rest from saved
  answers with no model request (U and W), so only `assembled_at` and the
  report change. Until then, `load` after a standalone `survey` or `extract`
  shows no document. The design allows rebuilding a stale pair locally when
  the answers match, so this is not routed.
- **Observation: paused results and saved notes.** When a run pauses before
  the schema with unchanged schema inputs, the returned result has no schema
  notes while `load` shows the saved ones, which still fit. Unchanged since
  the review's check J. Not routed: the notes shown are current, and for
  changed inputs both now give none.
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
- **[F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010).** The correction passes its two new tests, the review's
  checks R, S and U and the further checks T, W, X and Y. Closing it is the
  Reviewer's decision.
- **User decisions.** Earlier answers (Q1 to Q8 and the budget increases of
  2026-12-18 and 2026-12-19) stand. On 2026-12-19 the user approved one more
  scenario on `pipeline/current.py` (limit 10) and one more on
  `pipeline/runner.py` (limit 8) for the [F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010) tests. No question is open.
- **Pending on other roles.** AC-035: Documenter, including the
  interrupted-write caveat in the domain schema guide and the reuse notes in
  the assembly and translation guides.

## Resume or Handoff

Full verification passed for source `aaf372e` and the uncommitted test change
with digest `2509e9d53caa9a8e`. Recovery Frame 1 ([F-010](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-010)) reached its rerun
boundary at `TESTING`, so it is popped and the workflow resumes at
`REVIEWING_IMPLEMENTATION` with `Handoff.Kind` `RESUME`. No Tester assignment
is suspended.

For the Reviewer (review kind `IMPLEMENTATION`): the two new scenarios are
`test_a_run_stopped_after_a_survey_that_turns_the_pages_hides_the_old_results`
and `test_a_new_survey_with_other_continuation_notes_hides_the_old_page_break`
in `tests/pydelity/pipeline/test_runner.py`, with the private helper
`_with_survey`. Committing them with the same content keeps the test digest.
The scratch checks under This pass repeat the review's R, S, U, K to N and P
and add T, W, X and Y. No CI ran on `aaf372e`; the reuse of earlier wheel smoke
and docs results is explained above.
