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
  (`dbc55aeed1be36c6`): 18 steps `DONE`, `COMPLETE`, `AFTER_IMPLEMENTATION`,
  `Current Increment` `NONE`, mode now `AUTONOMOUS`. Only recovery notes
  changed, under DEV-003, DEV-004 and Plan Notes.
- Implementation review `.standards/docs/reviews/<cycle>/implementation.md`
  (`6ab9319b13dfb2dc`), `BLOCKED` with [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005) to [F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007) open. It records
  [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) to [F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-004) as resolved.
- Source: branch `tz6/evals` at `b749645`, also on `origin`. Since the last
  assessed source `684636c`, only `b749645` changed source:
  `assembling/assembly.py` ([F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007)), `pipeline/current.py` ([F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005)),
  `pipeline/runner.py` ([F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006)) and `proposing/domain_schema.py` (docstrings
  only). SHA-256 prefixes at `b749645`: `assembly.py` `4511daae6a335caf`,
  `current.py` `3650578a12ce2174`, `runner.py` `b5e7226eaf1f9242`,
  `domain_schema.py` `a23e1aca8c9dc7b2`. `git diff 54ec791 b749645 --
  src/pydelity` hashes to `d9f8188f…`, as the plan records. No version
  constant changed. `pyproject.toml`, `uv.lock`, `.github/` and `docs/` are
  unchanged since `0acf39c`, and `tests/` is unchanged from `0acf39c` to
  `b749645`.
- Tests: this pass adds four scenarios in two files, not committed, on top of
  `b749645`: `test_domain_schema.py` (`91ff42436ac235f3`) and
  `test_translation.py` (`795d2d0dfab4d2d9`), +147 lines. `git diff HEAD --
  tests` hashes to `f495f7970d4b648b`. The cumulative `git diff 684636c --
  tests` for this and the previous pass hashes to `090fe2bb090995cb`.
- Environment: macOS Darwin 27.2.0, Python 3.13.9 in `.venv`, Python 3.14.10 in
  a scratch environment synced offline from `uv.lock`, PyMuPDF 2.1,
  pydantic-ai-slim 2.82.0, genai-prices 0.4.0. The editable install links
  every file under `src/pydelity`.
- Reason: REVERIFY. The second implementation review found [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005) to [F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007).
  Recovery Frame 1 (owner `DEVELOPING`, `RerunThrough` `TESTING`, `ResumeAt`
  `REVIEWING_IMPLEMENTATION`, reason [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005) through [F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007)) routed them to
  Developer, who handed off for full verification. Purpose `FULL`, target
  `NONE`. Tester reruns on the preserved route and owns no frame, so no
  assignment is suspended.
- No live model calls, no recovery and no private content viewed. This pass
  used only committed fixture PDFs (the 1965 scan and generated blank PDFs)
  with loopback stand-ins.
- Session freshness: this chat holds no Developer implementation history.
  Client session metadata is not visible here, so no freshness is certified.
- Project references loaded: `NONE`.

## Acceptance Evidence

Rows marked "earlier pass" rest on results whose inputs the three corrections
do not touch; Execution Evidence gives the reason for each reuse.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001, AC-002 | Inspection of spec findings and remedies | Design evidence owned by Architect and accepted at planning. Not re-tested. |
| AC-003 | `test_cli.py` and `test_api.py` recovery cases (earlier pass) | VERIFIED. Off by default, even with `-y`; `-ro`, `-nro`, YAML and mapping config, keyword argument on an async call; denial overrides a grant; another PDF's digest is refused before any request. They pass in the current suites. |
| AC-004 | `test_a_default_run_says_recovery_is_off...` | VERIFIED. Exact off notice in log and report. Passes in the current suites. |
| AC-005 | `test_white_text_on_white_paper_with_ink_inside_its_letters_is_left_out`; `test_visibility.py`; earlier review check D; recovered-result isolation tests | VERIFIED. Visibility code unchanged since the earlier pass; the tests pass in the current suites. The stricter filter also drops a few visible spans (Open Findings). |
| AC-006 | Earlier pass: supplement tests, authorized index 0 render, live run `handwritten_ro` | VERIFIED. `replay.py`, `rendering.py` and `llm.py` did not change. |
| AC-007 | `test_replay.py` (earlier pass) | VERIFIED. Unchanged source and tests, passing in the current suites. |
| AC-008, AC-009 | Earlier pass: overlay tests, pixel check, viewed sheets, live run | VERIFIED. Overlay code unchanged. |
| AC-010, AC-011 | Earlier pass: `test_readings.py`, chain and quote tests, replays, live run | VERIFIED. Reading code unchanged. |
| AC-012, AC-013 | Earlier pass: live `imnci_p60`, link tests, replay | VERIFIED. Figure and link code unchanged. |
| AC-014, AC-015 | Earlier pass: styled-text and pack tests, rebuilt `imnci` window | VERIFIED. Window and pack code unchanged. |
| AC-016 | Earlier pass: live `get_photo_p7`, field-type test, replay | VERIFIED. Unchanged code. |
| AC-017 | `test_a_correction_saved_before_its_schema_is_written_is_used_on_resume` (new); `test_a_pause_after_translation_shows_saved_notes_only_for_the_same_schema` (new, two rows); review checks G, H, J and variants; `test_a_proposal_left_by_another_pdf...`; edit and undo tests | VERIFIED. A verifier's correction saved before `schema_proposed.json` is written is used on resume as pydelity's proposal, with no request, and then written to the file. On the pre-fix source the same steps map the uncorrected file as an edit with a mapper and its verifier. Real edits stay edits: an edit made during the interruption and the original restored by hand after the correction was written are both mapped with their bytes and times unchanged. A supplied schema still wins, and removing it brings back the saved correction with no request (pre-fix: an edit and two requests). At a pause before the schema, notes made for another schema source are hidden and the next run maps the selected schema. Notes that still fit stay loadable. |
| AC-018 | Replay of the three acceptance folders (earlier pass) | VERIFIED. Support, merge and coverage code unchanged. |
| AC-019 | Earlier pass: replay, figure and link cases | VERIFIED. Unchanged code. |
| AC-020 | `test_a_number_cited_from_a_cell_of_two_numbers...`; earlier review check C | VERIFIED. Unchanged code; the test passes in the current suites. |
| AC-021 | Coverage tests; earlier old-output resume | VERIFIED. Unchanged code. |
| AC-022 | `uv lock --check --offline` | VERIFIED. Unchanged lock resolves. |
| AC-023, AC-024 | Earlier pass: Astra every-step and pricing tests | VERIFIED. Provider and pricing code unchanged; tests pass in the current suites. |
| AC-025, AC-026 | Ledger tests; earlier independent repricing | VERIFIED. Pricing inputs unchanged. |
| AC-027 | `test_budget.py`; estimates in checks G and the pause variants | VERIFIED. After a stop before the correction is written, the estimate counts no schema request (USD 0); the pre-fix source estimated USD 0.263 for a mapping and its review. At each pause with changed schema inputs, the estimate counts the pending schema step, and after the assembly pause it counts translation. Estimating never changed `current.json`. |
| AC-028 | The three new tests; review checks G to J and variants; `test_a_language_change_stopped_by_max_cost...`; `test_a_rerun_with_unchanged_inputs_reuses_everything` | VERIFIED. Interrupted schema work resumes without paying again, whether stopped before the file is replaced, after it, or while the index is written. A run that pauses after translation hides notes made for another schema, for an edit or without a now-required review, and `load` agrees with the returned result. A run that pauses after assembly with a new target keeps no earlier translation, translated plain text or styles, in the returned and the loaded document; the next run asks only translation's models and gives the new language. Translation off and an unchanged target still keep their translations. Unchanged reruns make no requests. |
| AC-029 | Existing check and retry tests | VERIFIED by the current suites. |
| AC-030 | Earlier pass: hint retention and acceptance replays; full suites | VERIFIED. Hint and projection code unchanged. Losses on four local documents are listed in Open Findings. |
| AC-031 | `test_a_visible_arabic_title_and_subtitle_are_kept`; version inspection | VERIFIED. No probe, prompt or output version value changed in `b749645`. |
| AC-032 | Earlier replays, hint retention, old-output resume | VERIFIED offline. The corrections change which saved results count as current, not model answers. |
| AC-033 | Full suites and doctests on 3.13 and 3.14; `just lint`; `just test`; build, `twine check --strict`, lock check; earlier CI for the wheel smoke tests | VERIFIED. 697 tests on both interpreters, 123 doctests with 1 skipped, coverage 94% with the badge unchanged, and `just lint` leaves every file unchanged. No CI ran on `b749645`; the Windows, macOS and Ubuntu wheel smoke tests from `0acf39c` still apply, for the reason under Execution Evidence. |
| AC-034 | Earlier pass: three approved live runs, reports and spend | VERIFIED. Report and spend code unchanged. The corrections touch only interrupted schema writes, pauses and reassembly with a changed target. The live runs had pauses off, and their saved schemas matched saved answers, so the new hash lookup reads them the same way. The folders remain historical evidence. |
| AC-035 | None | PENDING Documenter. Guides, examples and reference, including the interrupted-write caveat in `docs/src/content/docs/guides/domain-schema.md`. |

## Scenario Budget

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `utils/visibility.py` | None before | 5: covered paint; invisible mode; fill and outline; Arabic title; white glyphs around dark ink ([F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-004)) | NONE |
| `pipeline/current.py` | Updated `test_api.py` current-output cases | 7: default; `-ro`; `-nro`; another digest; no reuse; a generated schema left by another PDF ([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001)); a correction saved before its schema is written ([F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005)) | +1 for [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001), approved by the user on 2026-12-18 (limit 6); +1 for [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005), approved by the user on 2026-12-19 (limit 7) |
| `proposing/domain_schema.py` | Existing schema-source tests | 2: a generated schema left by another PDF ([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001)); a correction saved before its schema is written ([F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005)); both also charged to `current.py` | NONE |
| `cli.py` | Existing option tests | 3: default notice; `-ro`; `-nro` | NONE |
| `api.py` | Existing API tests | 2: async grant and denial; non-boolean refusal | NONE |
| `config/schemas.py` | Existing config tests | 2: another digest; own digest with `-nro` | NONE |
| `pipeline/runner.py` | Existing run tests | 5: notice log line; separate reuse; a language change stopped by `max_cost` ([F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002)); a pause after translation with a supplied schema hides the saved notes ([F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006)); the same pause with nothing changed keeps them ([F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006) control). The last two are rows of one parameterized test. | NONE |
| `report/html.py` | Existing report tests | 1: notice in report | NONE |
| `assembling/assembly.py` | Existing assembly and translation tests | 1: a new language chosen at the assembly pause keeps no earlier translation ([F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007)) | NONE |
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

The [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005) scenario is charged to `current.py`, whose `previous_proposals`
changed, and to `domain_schema.py`, whose schema selection reads it. The
[F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006) rows live in `test_domain_schema.py` but are charged to `runner.py`
only: the fix is in the pause, and `plan_schema` did not change. The
[F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007) scenario is charged to `assembly.py` only; the pause path it runs
through did not change for it.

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

### This pass (source `b749645`, tests digest `f495f7970d4b648b` over `HEAD`)

Offline, from the repository root, on 2026-12-19. Local stand-ins only, with
non-loopback sockets refused. "Pre-fix source" means `src/` exported from
`0acf39c` (identical to `684636c` and `603c45e`) into the session scratch
folder and put first on `PYTHONPATH`. The scratch checks share the setup of
the review's check A: the autouse isolation fixture, the stand-in server and
the 1965 scan with its canned answers.

- **New tests.** On the current source all four scenarios pass. On the
  pre-fix source the three defect scenarios fail at the defect: the [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005)
  test sees 11 requests where 9 were sent before the resume (a mapper and its
  verifier); the [F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006) user-schema row loads the old proposal's notes; the
  [F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007) test finds a French translation record after the pause. The [F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006)
  control row passes on both. A scratch pytest plugin that hides the notes at
  every pause before the schema makes the control row fail and the user-schema
  row pass, so the control detects hiding without cause. `ruff check`,
  `ruff format --check`, `ty` and `interrogate` pass on both files.
- **Review check G and variants** (verifier correction kept, then the first
  write of the corrected schema stopped with Ctrl+C). Current source: stopped
  before the file is replaced, after it, or while the index is written, the
  estimate counts no request (USD 0), the resume sends nothing, the notes are
  `proposed` with the correction, the file holds it, no pending hash remains,
  a second run sends nothing and `load` matches. An edit made during the
  interruption is `edited`, mapped once with its review and left unchanged in
  bytes and time; the original restored by hand after a successful write is
  likewise `edited`. A run with a supplied schema between the interruption and
  the resume maps the user's schema, and removing it gives `proposed` with the
  correction and no request. The uninterrupted control copy asks only the
  proposer's verifier. Pre-fix source: the stop before replacement (estimate
  USD 0.263) and the supplied-schema variant give `edited` with a mapper and
  its verifier; the other variants match the current source.
- **Review checks H, I and J.** Current source: with a supplied schema and
  French, the schema-only and full runs pause after translation with no notes
  returned or loaded and no domain; the resume maps the supplied schema with
  one mapper request. With new assembly instructions and Spanish after French,
  the paused and loaded documents match and hold no translation record, no
  translation and no translated plain text (36 French ones before); the
  resume asks only the simplifier and translator and gives 36 Spanish
  translations; repeating Spanish sends nothing. J's unchanged-settings pause
  still loads the first notes and resumes with no schema request, and
  reassembly with the target unset or French keeps the 36 French translations.
  Pre-fix source: H and J's new-schema case load the old notes, and I keeps
  the 36 French translations.
- **More pause variants.** Current source: an edited `schema_proposed.json`
  and newly required schema verification also hide the notes at the
  translation pause; the resumes map the edit (kept unchanged) or ask only the
  proposer's verifier. Two pauses in a row (assembly, then translation) with a
  supplied schema keep the notes hidden at both, and the resume maps the
  schema. Estimates at each pause count the pending step and leave
  `current.json` unchanged. Pre-fix source: the verification, supplied-schema
  and two-pause cases load the old notes; the edit case already hid them.
- **Full suite, Python 3.13.**
  `.venv/bin/python -B -m pytest -q -n auto -p no:cacheprovider -m 'not costs-money' --tb=short -rfE -W ignore::DeprecationWarning tests`:
  696 passed before the [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005) test was added, then 697 within `just test`.
- **`just lint`** (outside the sandbox, which blocks the uv cache): exit 0.
  Reference pages regenerated, Markdown, the STANDARDS check, `ruff check
  --fix`, `ruff format`, `ty`, `interrogate` (100%) and `zizmor` all pass, and
  `git status` shows no file changed besides the two test files.
- **`just test`** (outside the sandbox): exit 0. 697 tests with `--exitfirst`,
  then doctests (123 passed, 1 skipped), coverage 94% (19,060 statements, 727
  missed, 5,454 branches, 586 partial), and `coverage_badge.svg` unchanged.
- **Python 3.14.** `UV_PROJECT_ENVIRONMENT=<scratch> uv sync --offline --locked --python 3.14`,
  then the same pytest command: 697 passed. Doctests: 123 passed, 1 skipped.
- **Package.** `uv lock --check --offline`, `uv build --offline` into a scratch
  folder and `uv run --locked --offline twine check --strict` pass for the
  wheel and sdist.
- **CI.** CI runs only on pull requests to `main`, and draft PR 54 is closed at
  `0acf39c`, so nothing ran on `b749645`. The 3.13 and 3.14 suites, lint and
  build ran locally above. The wheel smoke tests on Windows, macOS and Ubuntu
  from `0acf39c` (run `50428819291`) still apply: the smoke script runs each
  provider in a fresh folder with the pause off, which never reaches the
  changed lines (no saved proposal, no previous document, no pause), and the
  packaging inputs are unchanged. The docs build (run `50428819357`) still
  applies: `docs/` is unchanged and `just lint` regenerated no reference page.

### Pass at `684636c` (tests `0acf39c`)

- **Still valid:** review checks C and D and their tests (unchanged support
  and visibility code); the [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) and [F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002) tests, which pass in this pass's
  suites; the hint-retention counts and acceptance replays (unchanged hint,
  merge and coverage code); the old-output resume (unchanged fingerprints).
- **Superseded:** the full-suite count (693) and CI at `0acf39c` as evidence
  for lint and tests on the current source, replaced above. Review checks A
  and B as scratch runs are not repeated; their committed tests pass.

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

- **Observation: paused results and saved notes.** When a run pauses before
  the schema with unchanged schema inputs, the returned result has no schema
  notes while `load` shows the saved ones, which still fit. This is the same
  on the pre-fix source and in the review's check J. Not routed: the notes
  shown are current, and for changed inputs both now give none.
- **Observation: recovered folders.** The separation of ordinary and
  recovered schema hashes was not tested again. The fix changes which hashes of
  one folder's index are read, not how the folder is chosen.
- **Observation: the stricter filter drops some visible text.** Unchanged from
  the previous pass; the Reviewer weighed it at the major-only bar. 14 of
  about 120,000 spans across the PDFs checked, none in the fixture PDFs:
  same-color outline then fill (the red "Wiskunde" cover title on
  `afrikaans_math_grade_1_term_1`), and thin glyphs on whole pixels (`imnci`
  indexes 84 and 86, `gpf_math` index 3, `mobayes` figure labels).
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
- **[F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005) to [F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007).** Each correction passes its new test, the review's
  checks and the further cases above. Closing them is the Reviewer's decision.
- **User decisions.** Earlier answers (Q1 to Q8 and the 2026-12-18 budget
  increases) stand. On 2026-12-19 the user approved one more scenario on
  `pipeline/current.py` (limit 7) for the [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005) test.
- **Pending on other roles.** AC-035: Documenter, including the
  interrupted-write caveat in the domain schema guide.

## Resume or Handoff

Full verification passed for source `b749645` and the uncommitted test changes
with digest `f495f7970d4b648b`. Recovery Frame 1 ([F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005) through [F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007)) reached
its rerun boundary at `TESTING`, so it is popped and the workflow resumes at
`REVIEWING_IMPLEMENTATION` with `Handoff.Kind` `RESUME`. No Tester assignment
is suspended.

For the Reviewer (review kind `IMPLEMENTATION`): the four new scenarios are
`test_a_correction_saved_before_its_schema_is_written_is_used_on_resume` and
`test_a_pause_after_translation_shows_saved_notes_only_for_the_same_schema` in
`tests/pydelity/proposing/test_domain_schema.py`, and
`test_a_new_language_chosen_as_assembly_pauses_leaves_no_earlier_translation`
in `tests/pydelity/translating/test_translation.py`. Committing them with the
same content keeps the test digest. The scratch checks under This pass repeat
the review's G to J with the variants listed. No CI ran on `b749645`; the
reuse of earlier wheel smoke and docs results is explained above.
