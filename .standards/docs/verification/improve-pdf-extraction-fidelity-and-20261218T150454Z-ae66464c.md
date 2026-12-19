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
  (`e85707a69c8b0809`): DEV-003 reopened for the third review and done again,
  all 18 steps `DONE`, `COMPLETE`, `AFTER_IMPLEMENTATION`, `Current Increment`
  `NONE`, `AUTONOMOUS`. Only DEV-003's evidence, its implementation notes and
  Plan Notes changed.
- Implementation review `.standards/docs/reviews/<cycle>/implementation.md`
  (`11f3b8c018f4d811`), `BLOCKED` with [F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009) open and [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001) to
  [F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007) resolved. Its checks K, L and M are the reproducers rerun below.
- Source: branch `tz6/evals` at `c4514d4`, also on `origin`. Since `b749645`
  only these changed: `assembling/assembly.py` (`1c8db1884d054bb4`),
  `pipeline/current.py` (`d6014d1adc295a0e`), `pipeline/runner.py`
  (`8936dd82607da07d`) and `translating/translation.py`
  (`e8a805e7477f1353`). `git diff b749645 HEAD -- src/pydelity` hashes to
  `793f5a21…`, as the plan records. No version constant changed.
  `pyproject.toml`, `uv.lock`, `.github/` and `docs/` are unchanged since
  `0acf39c`.
- Tests: the previous pass's four scenarios are committed in `477384a`
  (`git diff b749645 HEAD -- tests` is still `f495f7970d4b648b`). This pass
  adds five scenarios in `tests/pydelity/translating/test_translation.py`, not
  committed (`35f4e9e2a9312b34`, +191 lines). `git diff HEAD -- tests` hashes
  to `69fb487954ea42e5`, and the cumulative `git diff b749645 -- tests` to
  `c2dfa9c6ec4537b6`.
- Environment: macOS Darwin 27.2.0, Python 3.13.9 in `.venv`, Python 3.14.10 in
  a scratch environment synced offline from `uv.lock`, PyMuPDF 2.1,
  pydantic-ai-slim 2.82.0, genai-prices 0.4.0. The editable install links
  every file under `src/pydelity`.
- Reason: REVERIFY. The third implementation review found [F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and
  [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009). Recovery Frame 1 (owner `DEVELOPING`, `RerunThrough`
  `TESTING`, `ResumeAt` `REVIEWING_IMPLEMENTATION`) routed them to Developer,
  who handed off for full verification. Purpose `FULL`, target `NONE`. Tester
  reruns on the preserved route and owns no frame, so no assignment is
  suspended.
- No live model calls, no recovery of real content and no private content
  viewed. This pass used only committed fixture PDFs (the 1965 scan and
  generated blank PDFs) with loopback stand-ins.
- Session freshness: this chat holds no Developer implementation history.
  Client session metadata is not visible here, so no freshness is certified.
- Project references loaded: `NONE`.

## Acceptance Evidence

Rows marked "earlier pass" rest on results whose inputs the [F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and
[F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009) corrections do not touch; Execution Evidence gives the reason for
each reuse.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001, AC-002 | Inspection of spec findings and remedies | Design evidence owned by Architect and accepted at planning. Not re-tested. |
| AC-003 | `test_cli.py` and `test_api.py` recovery cases (earlier pass); check P | VERIFIED. Off by default, even with `-y`; `-ro`, `-nro`, YAML and mapping config, keyword argument on an async call; denial overrides a grant; another PDF's digest is refused before any request. They pass in the current suites. In check P an authorized run in the same output folder writes its own index under `recovered/<digest>/` and gets none of the ordinary run's held variants. |
| AC-004 | `test_a_default_run_says_recovery_is_off...` | VERIFIED. Exact off notice in log and report. Passes in the current suites. |
| AC-005 | `test_white_text_on_white_paper_with_ink_inside_its_letters_is_left_out`; `test_visibility.py`; earlier review check D; recovered-result isolation tests | VERIFIED. Visibility code unchanged; the tests pass in the current suites. The stricter filter also drops a few visible spans (Open Findings). |
| AC-006 | Earlier pass: supplement tests, authorized index 0 render, live run `handwritten_ro` | VERIFIED. `replay.py`, `rendering.py` and `llm.py` did not change. |
| AC-007 | `test_replay.py` (earlier pass) | VERIFIED. Unchanged source and tests, passing in the current suites. |
| AC-008, AC-009 | Earlier pass: overlay tests, pixel check, viewed sheets, live run | VERIFIED. Overlay code unchanged. |
| AC-010, AC-011 | Earlier pass: `test_readings.py`, chain and quote tests, replays, live run | VERIFIED. Reading code unchanged. |
| AC-012, AC-013 | Earlier pass: live `imnci_p60`, link tests, replay | VERIFIED. Figure and link code unchanged. |
| AC-014, AC-015 | Earlier pass: styled-text and pack tests, rebuilt `imnci` window | VERIFIED. Window and pack code unchanged. |
| AC-016 | Earlier pass: live `get_photo_p7`, field-type test, replay | VERIFIED. Unchanged code. |
| AC-017 | Previous pass's schema tests; review check G rerun; edit and undo tests | VERIFIED. Schema code did not change in `c4514d4`. G again resumes as `proposed` with the correction, no request and the file left for the next write; the control asks only the proposer's verifier. |
| AC-018 | Replay of the three acceptance folders (earlier pass) | VERIFIED. Support, merge and coverage code unchanged. |
| AC-019 | Earlier pass: replay, figure and link cases | VERIFIED. Unchanged code. |
| AC-020 | `test_a_number_cited_from_a_cell_of_two_numbers...`; earlier review check C | VERIFIED. Unchanged code; the test passes in the current suites. |
| AC-021 | Coverage tests; earlier old-output resume | VERIFIED. Unchanged code. |
| AC-022 | `uv lock --check --offline` | VERIFIED. Unchanged lock resolves. |
| AC-023, AC-024 | Earlier pass: Astra every-step and pricing tests | VERIFIED. Provider and pricing code unchanged; tests pass in the current suites. Check Q's model change sends translation's requests to the OpenAI stand-in. |
| AC-025, AC-026 | Ledger tests; earlier independent repricing | VERIFIED. Pricing inputs unchanged. |
| AC-027 | `test_budget.py`; check N estimates; the previous pass's pause estimates | VERIFIED. With the document withdrawn after each interruption in check N, `estimate` left `current.json` byte for byte unchanged. Budget tests, including the language change stopped by `max_cost`, pass in the current suites. |
| AC-028 | The five new tests; checks K, M, N, Q, S, G to J; previous pass's tests | VERIFIED. At the assembly pause a held translation is shown only when translation would keep it: new instructions, a new model, a newly required review or a damaged answer file each hide it from the returned and loaded document and the report, and the next run sends only what is missing (the instructions, the model's requests, the reviews alone, or the one damaged request). Unchanged instructions keep it and resume with no request, and so does plain text off. Standalone and async assembly match `load`. Interrupted document writes before or after the replacement, or during the index write, resume with every variant and no request. Changed or missing document bytes, overwrite and another PDF in the folder get none. Earlier schema and language pauses (G to J) behave as at `b749645`. |
| AC-029 | Existing check and retry tests | VERIFIED by the current suites. |
| AC-030 | `test_rechecking_the_page_break_keeps_the_saved_translations_and_plain_versions`; `test_a_withheld_translation_regains_its_plain_version_only_with_the_same_wording`; checks K and L; earlier hint retention and replays | VERIFIED. With plain text and translation off, a page-break review or changed extraction instructions keep all 36 plain versions, translations and translated plain versions on the scan, with no request, and a repeat or turning both options on again sends nothing. In L the cited whole string `/grades/1/note` keeps its value, citations, variants and French language with either plain-text setting. With plain text off, a translation hidden at the pause gets its saved plain version back when the translator gives the same wording, and none for new wording. Hint and projection code unchanged; losses on four local documents are in Open Findings. |
| AC-031 | `test_a_visible_arabic_title_and_subtitle_are_kept`; version inspection | VERIFIED. No probe, prompt or output version value changed in `c4514d4`. |
| AC-032 | Earlier replays, hint retention, old-output resume | VERIFIED offline. The corrections change which saved values are kept or shown, not model answers. |
| AC-033 | Full suites and doctests on 3.13 and 3.14; `just lint`; `just test`; build, `twine check --strict`, lock check; earlier CI for the wheel smoke tests | VERIFIED. 702 tests on both interpreters, 123 doctests with 1 skipped, coverage 94% with the badge unchanged, and `just lint` leaves every file unchanged. No CI ran on `c4514d4`; the Windows, macOS and Ubuntu wheel smoke tests from `0acf39c` still apply, for the reason under Execution Evidence. |
| AC-034 | Earlier pass: three approved live runs, reports and spend | VERIFIED. Report and spend code unchanged. The corrections touch reruns after a withdrawn document and the assembly pause with translation selected. The live runs had pauses off and completed in fresh folders, so they never reached the changed lines. The folders remain historical evidence. |
| AC-035 | None | PENDING Documenter. Guides, examples and reference, including the interrupted-write caveat in `docs/src/content/docs/guides/domain-schema.md` and the reuse notes in `guides/assembly.md` and `guides/translation.md` that the review cites. |

## Scenario Budget

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `utils/visibility.py` | None before | 5: covered paint; invisible mode; fill and outline; Arabic title; white glyphs around dark ink ([F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-004)) | NONE |
| `pipeline/current.py` | Updated `test_api.py` current-output cases | 9: default; `-ro`; `-nro`; another digest; no reuse; a generated schema left by another PDF ([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001)); a correction saved before its schema is written ([F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005)); a page-break review keeps the saved variants ([F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008)); a withheld translation regains its plain version with the same wording | +1 for [F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001), approved by the user on 2026-12-18 (limit 6); +1 for [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005), approved by the user on 2026-12-19 (limit 7); +2 for [F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009), approved by the user on 2026-12-19 (limit 9) |
| `proposing/domain_schema.py` | Existing schema-source tests | 2: a generated schema left by another PDF ([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-001)); a correction saved before its schema is written ([F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005)); both also charged to `current.py` | NONE |
| `cli.py` | Existing option tests | 3: default notice; `-ro`; `-nro` | NONE |
| `api.py` | Existing API tests | 2: async grant and denial; non-boolean refusal | NONE |
| `config/schemas.py` | Existing config tests | 2: another digest; own digest with `-nro` | NONE |
| `pipeline/runner.py` | Existing run tests | 7: notice log line; separate reuse; a language change stopped by `max_cost` ([F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-002)); a pause after translation with a supplied schema hides the saved notes ([F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006)); the same pause with nothing changed keeps them ([F-006](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-006) control); new translation instructions at the assembly pause hide the held translation ([F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009)); a withheld translation regains its plain version with the same wording | +2 for [F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009), approved by the user on 2026-12-19 (limit 7) |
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
| Other changed files, including `surveying/facts.py` and `projecting/projection.py` | Existing suite; scripted old-output resume | 0 | NONE |

The five scenarios of this pass are in
`tests/pydelity/translating/test_translation.py`:

- `test_rechecking_the_page_break_keeps_the_saved_translations_and_plain_versions`
  ([F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008)) is charged to `assembly.py`, whose `_previous_document` reads
  the withdrawn document, and to `current.py`, which now keeps that document's
  hash when it withdraws it. The trigger in `runner.py` did not change.
- `test_the_assembly_pause_shows_a_held_translation_only_for_the_same_instructions`
  has two rows. The new-instructions row ([F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009)) is charged to
  `translation.py` (`current_translations`) and `runner.py`
  (`_publish_assembly`, which now writes the checked document). The
  same-instructions row is a control charged to `translation.py` only. It
  passes on the source before the fix too, so it verifies only that the new
  check keeps compatible values.
- `test_a_withheld_translation_regains_its_plain_version_only_with_the_same_wording`
  has two rows. The same-wording row is charged to `translation.py`
  (`_pending_plain`, `pending_plain_hashes`), `current.py` (the hashes kept in
  the index) and `runner.py` (`retain_plain` at publication). The new-wording
  row is charged to `translation.py` only, since it checks that a held plain
  version is found by the translation's wording and runs.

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
`runner.py` only. The [F-007](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-007) scenario is charged to `assembly.py` only.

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

### This pass (source `c4514d4`, tests digest `69fb487954ea42e5` over `HEAD`)

Offline, from the repository root, on 2026-12-19. Local stand-ins only, with
non-loopback sockets refused. "Pre-fix source" means `src/` exported from
`b749645` into the session scratch folder and put first on `PYTHONPATH`. The
scratch checks share the setup of the review's check A: the autouse isolation
fixture, the stand-in server and the committed PDFs with canned answers.

- **New tests.** All five pass on the current source. On the pre-fix source
  four fail at the defect: the page-break review returns `None` for every
  plain version and translation; the new-instructions row shows
  `('Rouge', 'Rouge')` at the pause; both rows of the plain-version test show
  `('Rouge', 'Le rouge')` at the pause. The same-instructions control passes
  on both. Three scratch pytest plugins act as controlled defects on the
  current source: dropping the kept plain hashes (`retain_plain` as a no-op)
  fails only the same-wording row with `('Rouge', None)`; finding a held plain
  version without its wording (`_held_key` constant) fails only the
  new-wording row with `('Rouge vif', 'Le rouge')`; hiding every held
  translation at publication fails the control row and the page-break test.
  `ruff check`, `ruff format --check` and `ty` pass on the file.
- **Check K** (review command). Current source: assembly, page-break and
  extraction changes with both options off all give `[36, 36, 36]` plain,
  translation and translated plain on the scan; repeats send nothing;
  turning both on again sends nothing after the page-break and extraction
  changes and one simplifier request after the assembly change. Pre-fix
  source: the page-break and extraction branches give `[0, 0, 0]`.
- **Check L** (review command). Current source: all six folders complete,
  keep the domain value and citations, match the reloaded domain and keep
  `('Grade 3 reads aloud.', '[fr] …', '[fr] …', 'fr')` for
  `/grades/1/note`, with either plain-text setting. Turning both options on
  sends nothing, except one request after the assembly change with plain
  text off, the same as on the pre-fix source. Pre-fix source: the
  page-break and extraction branches lose the translations and the domain
  language, and with plain text off the source plain version too.
- **Check M** (review command). Current source: with unchanged translation
  instructions the pause returns, reloads and reports `Rouge`, and the resume
  sends nothing. With new instructions the pause shows no translation in the
  result, `load` or `report.html`, and the resume sends the instructions in
  the translator and simplifier requests and gives `Red`. Pre-fix source: the
  new-instructions pause shows `Rouge` in all three.
- **Check N** (interruptions and isolation, scratch). After a French run, a
  page-break review with both options off was stopped with Ctrl+C before the
  document's replacement, right after it, and during the next index write.
  Each time the index kept two document hashes with the document withdrawn,
  `estimate` left `current.json` unchanged, and the next run completed with
  `[36, 36, 36]`, no model request and a matching `load`. With the document
  withdrawn, a re-indented (byte-changed) or deleted `document.json` gave
  `[0, 0, 0]`. So did `overwrite=True` and a copy of the scan with new
  metadata (same texts, another digest) in the same folder.
- **Check P** (recovery, scratch). In a copy of the French folder, the same
  review with `recover_obscured=True` wrote its own index under
  `recovered/<digest>/` with `recover_obscured: true` and gave `[0, 0, 0]`.
  The ordinary run in the same folder afterwards gave `[36, 36, 36]`.
- **Check Q** (assembly pause variants, scratch). With French kept and the
  assembly instructions changed: a new translation model, a newly required
  translation review and a truncated translation answer file each hide `Rouge`
  from the result, `load` and the report. The resumes ask only the OpenAI
  translator and simplifier, only the two reviews, or only the one translator
  request, and all give `Rouge` back. Plain text off with unchanged
  translation settings keeps `Rouge` and resumes with no request.
- **Check S** (standalone assembly, scratch). `assemble` and `aassemble` with
  French and new translation instructions return no translation for `Red` and
  match `load`; with unchanged instructions `assemble` keeps `Rouge`. None
  sent a request.
- **Review checks G to J** (review commands). G: the interrupted correction
  resumes as `proposed` with the correction, no request and the schema file
  left for the next write; the control asks only the proposer's verifier. H:
  the supplied schema hides the saved notes and domain at the translation
  pause and the resume maps it as `user`. I: the Spanish pause after
  assembly returns and reloads no French translation, and the resume gives
  Spanish. J: a new schema hides the saved notes, an unchanged run keeps
  them, and reassembly with the target unset or French keeps 36 French
  translations while Spanish keeps none. Each document matches `load`.
- **`just test`** (outside the sandbox, which blocks the uv cache): exit 0.
  702 tests with `--exitfirst`, then doctests (123 passed, 1 skipped),
  coverage 94% (19,217 statements, 746 missed, 5,536 branches, 597 partial)
  and `coverage_badge.svg` unchanged.
- **`just lint`** (outside the sandbox): exit 0. Reference pages
  regenerated with no change, Markdown, the STANDARDS check, `ruff check
  --fix`, `ruff format`, `ty`, `interrogate` (100%) and `zizmor` pass, and
  `git status` shows no file changed besides the test file and this report.
  Prettier leaves this report unformatted with a warning, as it does for
  STANDARDS files whose tables it would rewrite. A first run failed on a
  wrapped line of this report that read as a numbered list item; the line
  is gone.
- **Python 3.14.** `UV_PROJECT_ENVIRONMENT=<scratch> uv sync --offline --locked --python 3.14`,
  then `python -B -m pytest -q -n auto -p no:cacheprovider -m 'not costs-money' tests`:
  702 passed. Doctests: 123 passed, 1 skipped.
- **Package.** `uv lock --check --offline`, `uv build --offline` into a scratch
  folder and `uv run --locked --offline twine check --strict` pass for the
  wheel and sdist.
- **CI.** CI runs only on pull requests to `main`, and draft PR 54 is closed at
  `0acf39c`, so nothing ran on `c4514d4`. The 3.13 and 3.14 suites, lint and
  build ran locally above. The wheel smoke tests on Windows, macOS and Ubuntu
  from `0acf39c` (run `50428819291`) still apply: the smoke script runs each
  provider in a fresh folder with the pause off, so it has no previous
  document and no assembly pause, and the packaging inputs are unchanged. The
  docs build (run `50428819357`) still applies: `docs/` is unchanged and
  `just lint` regenerated no reference page.

### Pass at `b749645` (tests `f495f7970d4b648b`)

- **Still valid:** the four scenarios added then, which pass in this pass's
  suites; review checks G to J, repeated above with the same results; the
  pre-fix and controlled-defect results for those scenarios, whose source
  (`domain_schema.py`, the schema parts of `current.py` and the pause code they
  run) did not change in `c4514d4`.
- **Superseded:** the full-suite count (697), lint and 3.14 results as
  evidence for the current source, replaced above.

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

- **Observation: paused results and saved notes.** When a run pauses before
  the schema with unchanged schema inputs, the returned result has no schema
  notes while `load` shows the saved ones, which still fit. Unchanged since
  the previous pass and the review's check J. Not routed: the notes shown are
  current, and for changed inputs both now give none.
- **Observation: recovered folders.** The separation of ordinary and
  recovered schema hashes was not tested again. Check P covers the held
  document variants only.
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
- **[F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009).** Both corrections pass their new tests, the
  review's checks K to M and the further checks N, P, Q and S. Closing them
  is the Reviewer's decision.
- **User decisions.** Earlier answers (Q1 to Q8 and the 2026-12-18 budget
  increases) stand. On 2026-12-19 the user approved one more scenario on
  `pipeline/current.py` (limit 7) for the [F-005](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-005) test, then two more on
  `pipeline/current.py` (limit 9) and two more on `pipeline/runner.py` (limit
  7) for the [F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009) tests. No question is open.
- **Pending on other roles.** AC-035: Documenter, including the
  interrupted-write caveat in the domain schema guide and the reuse notes in
  the assembly and translation guides.

## Resume or Handoff

Full verification passed for source `c4514d4` and the uncommitted test changes
with digest `69fb487954ea42e5`. Recovery Frame 1 ([F-008](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-008) and [F-009](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-009)) reached
its rerun boundary at `TESTING`, so it is popped and the workflow resumes at
`REVIEWING_IMPLEMENTATION` with `Handoff.Kind` `RESUME`. No Tester assignment
is suspended.

For the Reviewer (review kind `IMPLEMENTATION`): the five new scenarios are
`test_rechecking_the_page_break_keeps_the_saved_translations_and_plain_versions`,
`test_the_assembly_pause_shows_a_held_translation_only_for_the_same_instructions`
(two rows) and
`test_a_withheld_translation_regains_its_plain_version_only_with_the_same_wording`
(two rows) in `tests/pydelity/translating/test_translation.py`, with the
private helper `_red`. Committing them with the same content keeps the test
digest. The scratch checks under This pass repeat the review's G to M and add
N, P, Q and S. No CI ran on `c4514d4`; the reuse of earlier wheel smoke and
docs results is explained above.
