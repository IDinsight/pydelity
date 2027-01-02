<!-- STANDARDS
Artifact: VERIFICATION
Cycle: simplify-pydelity-architectural-20261231T122338Z-d32f8ca1
-->

# Verification Report

`Cycle`: `simplify-pydelity-architectural-20261231T122338Z-d32f8ca1` `Mode`: `REVERIFY` `Status`:
`BLOCKED` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

Resumed Suspended Assignment 1 on 2027-01-02 UTC after the Developer return.
Full assessment of DEV-001 through DEV-013, including the saved-work fixes
and the revised Damage rule. The plan is COMPLETE, AFTER_IMPLEMENTATION, no
increment. Both prior recovery frames had closed at entry. No open obligations. Client
metadata cannot establish session freshness. Assessment reconstructed from
files. Project references loaded — NONE.

- At entry the checkout was clean at `2e67a19ae148`. Git trees for src,
  scripts and tests are `c278419d7414`, `bdba2d986233` and `0aa8fef7ed9d`.
  The 108 cached release files match the Git blobs at `86e174a`. All installed
  package Python files refer to this checkout. Same 3.13 environment as below.
- Active Work scope, context, decisions, tests, project and lock file match
  the previous hashes. All 27 ACs remain current. Specs now `0d41d1698e23`,
  development `9f9c0cc1d4bc` (SHA-256 prefixes). The revised AC-013 and AC-024
  checks distinguish malformed selected projection files from missing or
  stale ones. Missing figure images still omit the affected pages. AC-027
  also needs the generated reference to explain the new error and omissions.
- Since `7d2ff86`, changes to current, files, accounting, assembly, projection,
  runner and API invalidate previous working-tree execution and size totals.
  Retain the comparison method, original findings as controls and allocations.
  Rechecked the writer, inspection, reuse and spending paths as detailed below.
  Since entry only `tests/pydelity/test_api.py` changed in the test tree
  (`5b48a24cc07e`).

### Previous inputs

First full assessment, after DEV-001 through DEV-013. The incoming handoff was FORWARD
from a COMPLETE plan with no increment, recovery or outstanding obligation.
Client history metadata is unavailable. I reconstructed the assignment from the
checkout. Project references loaded — NONE.

- Active Work paths under `.standards/docs/` for this cycle, with SHA-256
  prefixes — scope `47ed3c3e1a1e` (AC-001 through AC-027), specs
  `08de0c29e445`, development `03212238cdd5` including uncommitted DEV-013.
  `.standards/CONTEXT.md` `c27178c68bac` describes the release.
  `graveyard/decisions_and_backlog.md` `97b56ac425e5` read in full.
- Compare release `86e174a` with `b670a1971e0e` and the uncommitted source.
  SHA-256 of `git diff --binary HEAD -- src scripts` starts `5a43a8c632e7`.
  Combined change covers 75 Python package files and the reference generator,
  including removed code. Tests initially match release tree `1b3ccd823c74`.
  Tester changed only `tests/pydelity/test_api.py` (`0206d30d11ff`) in that tree.
- macOS arm64, .venv Python 3.13.9, pytest 9.2.0, xdist 3.8.0, PyMuPDF 2.1,
  Pydantic 2.14.4 and PydanticAI slim 2.82.0. Project and lock file SHA-256
  prefixes `1811fd808234` and `40a1b270222b`. The docutils lock change predates
  implementation. Stand-ins and temporary outputs only.

## Acceptance Evidence

Paths for permanent tests are relative to `tests/pydelity/`. Results below
are current unless marked historical. The offline comparisons are additional
evidence. They do not give the permanent coverage required by AC-024.

| AC / technical criterion | Evidence | Disposition and remaining work |
| --- | --- | --- |
| AC-001, AC-002, AC-003 | Context sections 1–6 and design contracts, alternatives and trade-offs. The eight concessions were listed in 2828d50 before fa22122. | Approval order checked. None of the eight is authorized. Finish tracing retained costs and exceptions. |
| AC-004, AC-006 | `pipeline/current.py`, `utils/files.py`, the four interruption tests, snapshots and the call counts below. | Previous failures resolved. Checked values, byte retention and repeated destination checks still fail Saved work. Check remaining binding and schema decisions on return. |
| AC-005, AC-012 | Package measurements and DEV-013's object members. | Code and runtime imports reduced. Private calls through objects remain. Finish replacement state, indirect coupling and repeat-work counts. |
| AC-007, AC-018 | `utils/test_visibility.py`, `extracting/test_{rendering,replay,text_layer}.py`, page hints and interrupted child. | Pass in the suite and sampled comparisons. Check concurrent cancellation, pass counts, uncertain hints and permission changes. |
| AC-008, AC-019 | `projecting/test_projection.py` covers merged support, number and mark conflicts, partial citations and stale domains. | Existing cases pass. Trace context section 3, one resolution per answer, completion order and request independence. |
| AC-009, AC-015, AC-016 | `pipeline/test_runner.py`, `utils/test_check_retries.py`, `assembling/test_reruns.py`, strict failures, damaged proof, pauses and interrupted saves. | Previous loss no longer reproduces. Check identical bytes with new reviews, partial batches, changed verification, fresh strict failures and exhaustion. |
| AC-009, AC-022 | `verifying/test_validators.py`, `assembling/test_assembly.py` and 68 page-break comparisons. | Sampled changes agree with the four decisions. Repeated resolution violates the design. Verify saved and exhausted decisions through assembly and review after correction. |
| AC-010, AC-020 | `costs/test_budget.py`, runner ledger tests and paired cancellation, failure, limit and unpriced cases. | Existing cases pass and sampled records match. Trace dispatch, torn or uncertain history, forecasts, reservations and agreement of cost views. |
| AC-011, AC-021 | Design exceptions, validator and evidence paths, hints and three providers. | Check reasons beside retained exceptions, deterministic checks vs model decisions and language, direction and provider independence. |
| AC-013, AC-014 | Release comparison, CLI, inspection, stand-in requests and repair controls. | Named error missing for non-JSON number. Reconcile the copied-file warnings below. Three prior differences closed. Finish versions, selection and unaffected request checks. |
| AC-017 | Missing destination, input collisions, swapped image and edited schema comparisons. | Earlier deletion fixed. Check other cleanup paths, edits, supplied aliases and overwrite. |
| AC-023 | Developer timings alone cannot establish this criterion. | Paired 5, 20 and 40 page first runs, unchanged reruns, loads, writes, bytes and fixture page passes remain unrun by Tester. |
| AC-024, AC-025 | Seven permanent cases across both assessments and the two full offline suites below. | Blocked by one repeatable failure. Complete permanent evidence and remaining tooling and platform checks after correction. |
| AC-026 | Live run, readings, spend reconciliation and unchanged rerun. | Unrun. Tester needs explicit document and spend approval before using Claude Opus 5.5. |
| AC-027 | Guides, generated reference and README. | Pending Documenter evidence on fresh folders, changed verdicts, reviews, requests and named projection errors vs omitted results or pages. |

## Scenario Budget

Existing cases carry forward without charge. No user increases. Allocated
before adding the following cases. Source paths are under `src/pydelity/`.

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| pipeline/current.py | Copy, damage and unknown temporary in test_api and pipeline/test_runner | 4 of 5 — missing destination in a pending name, exit after installing a page before publication, separate child opened with pending ordinary work, interrupted repair of the domain pair | NONE |
| utils/files.py | Independent output files | 1 of 5 — temporary name without destination | NONE |
| pipeline/runner.py, extracting/extraction.py | Page reuse and separate results | 2 of 5 each — interrupted page reuse, preserving ordinary pending work in a child call | NONE |
| projecting/projection.py | Projection load and stale notes | 1 of 5 — interrupted repair of one member of the domain pair | NONE |

The four tests use the existing scan, stand-ins and isolated directories.
They check separate outcomes. Repeating them against the release or after a
test fix uses the same allocations.

New permanent cases reserved before editing `test_api.py` in REVERIFY.

- `pipeline/runner.py` 5 of 5 cumulative and `utils/files.py` 4 of 5 cumulative.
  Three cases for selected files at the read-only error boundary — invalid
  domain encoding, coverage with a wrong shape when domain is missing, and a
  non-JSON numeric token in the domain value. This exercises file decoding
  and the two runner checks. The index is intact and selected throughout.
- `projecting/projection.py` 3 of 5 cumulative. Check the no-send repair
  of the first two cases against the original answers. No new request,
  publication, ownership or authorization behavior is tested by the numeric
  case. No increase authorized.

## Execution Evidence

### Reverification after DEV-012

From the repository root on 2027-01-02 UTC, at `2e67a19ae148`. Entry
`node .standards/bin/check.mjs` passed. Ran the initial suite command below
with `-n 4` in place of `-n 6` and the four listed interruption node IDs
in place of `tests`. **4 passed** in 6.57 s (exit 0). The three previous
failures no longer reproduce. Checked the suffix and pair validation, shared
root filter, pending-map preservation, group replacement and survivor selection
in `pipeline/current.py`. The index clears resolved entries before cleanup.
The rename path now calls `files.sync_folder` as do folder creation,
normal removals and accounting checkpoint replacement. No power-loss claim.

Ran the existing `damage.py` (`69ebbf1113d4`) once per version using
`cache`, `source`, `tmp` and `side` as defined under Paired release comparison.

```sh
env PYTHONDONTWRITEBYTECODE=1 PYDANTIC_AI_NO_BANNER=1 DAMAGE_RESULTS="$tmp/$side.json" \
  PYTHONPATH="$source:$cache:$cache/cases:$PWD" .venv/bin/python -B -m pytest -q \
  --randomly-seed=2184 --show-capture=no --tb=short --disable-warnings \
  -p no:cacheprovider -p tests.conftest -p tests.pydelity.conftest \
  -o 'markers=in_turn: a case in cases/' "$cache/damage.py"
```

Six tests each passed (30.76 s release, 21.29 s working, exits 0).
Compared the JSON maps by case and full value. 136 of 248 matched, including
the missing and changed image omissions. The other 112 changed from a partial
result to an error naming the malformed domain (74) or coverage (38).
No inspection changed file bytes or repeated the supplied marker. Twelve
single-file repairs needed no further request. The matrix covers invalid
encoding, truncation and shape errors. It does not cover a non-JSON number
inside an otherwise valid model.

### Permanent cases and full runs

Added three cases to `tests/pydelity/test_api.py`. At `f53fe55cbc4d` the
focused command below gave two passes and one failure in 3.42 s. With
`PYTHONPATH=$PWD/.cache/release_comparison/release/src` all three failed on
0.11.0 in 4.50 s. Every failure was a missing `OutputError` (exits 1,
41 deselected and five warnings each). Clarified the repair test docstring
only, giving `5b48a24cc07e`. Same focused result on the checkout in 4.45 s.
The first two cases detect the old omission, check the message and unchanged
folder bytes, and check repair from prior answers with no requests.

```sh
env PYTHONDONTWRITEBYTECODE=1 PYDANTIC_AI_NO_BANNER=1 .venv/bin/python -B -m pytest -p no:cacheprovider --randomly-seed=2184 --show-capture=no --tb=short -q -m 'not costs-money' tests/pydelity/test_api.py -k 'load_names_a_malformed_projection_file or load_rejects_a_non_json_number' --disable-warnings
```

The full Python 3.13 suite at `f53fe55cbc4d` used the original command below
plus `--disable-warnings`. **734 passed, 1 failed**, 58 warnings in 77.65 s
(exit 1). The only failure was `test_api.py:857`. All four interruption
cases passed again. In a separate process with the same options and
`--doctest-modules src --disable-warnings -rs` instead of `-n 6 tests`,
125 passed, one skipped, five warnings in 2.52 s (exit 0). The skipped
example needs `report.pdf` (`utils/pdf.py:504`, explicit `+SKIP`).

Used a disposable copy of the tracked working files under `src`, `scripts`,
`examples` and `tests`, plus `pyproject.toml`, `uv.lock`, LICENSE and README.md.
With `UV_OFFLINE=1`, `UV_PYTHON_DOWNLOADS=never`, the temporary .venv as
`UV_PROJECT_ENVIRONMENT` and its bin first on PATH, unset VIRTUAL_ENV and
PYTHONPATH. Ran `uv sync --offline --locked --python 3.14 --quiet` (exit 0).
Python 3.14.10, final test source, same suite and doctest commands as 3.13.
**734 passed, 1 failed** at the same assertion (58 warnings, 77.92 s, exit 1).
125 doctests passed with the same skip (five warnings, 2.14 s, exit 0).

From the repository root on 3.13, ran the following (exits 0).

```sh
.venv/bin/ruff check --no-cache examples scripts src tests
.venv/bin/ruff format --no-cache --check examples scripts src tests
.venv/bin/ty check examples scripts src tests
.venv/bin/interrogate examples scripts src tests
git diff --check -- tests
```

Ruff confirmed 172 formatted files. Interrogate initially exited 2 because
the configured badge path was read-only. Repeated with write access, 100%
docstrings, badge unchanged in Git. Reran Ruff, ty and the whitespace check
after the docstring clarification.

Recomputed the package counts with `code_size.measure` as below. Against
102,391 total and 57,831 code lines, the new counts are 99,839 and 54,246.
The 3,585 code-line reduction is real. Both have 106 modules. The import
counts and removal of `_Session` still match the prior measurement. See
Open Findings for what that script cannot detect.

From the root, the four existing `stops.py` (`66f68887c7d1`) shards below
passed in 20.97 s (25 warnings, exit 0). They reconstruct temporary folders
from snapshots at changes, including short files, a second stop on selected
resumptions, and errors before and after filesystem changes. They compare
loads, requests and finished files with exclusions for variable outputs.
This samples the writer separately from the process-exit tests.

```sh
env PYTHONDONTWRITEBYTECODE=1 PYDANTIC_AI_NO_BANNER=1 PYTHONPATH=.cache/release_comparison/cases:. \
  .venv/bin/python -B -m pytest -q -n 4 --randomly-seed=2184 -p no:cacheprovider \
  -p tests.conftest -p tests.pydelity.conftest -o 'markers=in_turn: a case in cases/' \
  --tb=short --show-capture=no --disable-warnings \
  '.cache/release_comparison/stops.py::test_a_stopped_run[half a pair-0]' \
  '.cache/release_comparison/stops.py::test_a_stopped_run[new pair-3]' \
  '.cache/release_comparison/stops.py::test_a_failed_change[0-before]' \
  '.cache/release_comparison/stops.py::test_a_failed_change[0-after]'
```

### Inspection of the failure

Reproduced the numeric case outside pytest under .venv Python 3.13 with
`measure._scan()`, `MockProviders`, its loopback environment and a fresh
temporary directory. Applied the test's byte change after `project`. Confirmed
`domain.json` in the index's outputs. `json.loads` with a rejecting
`parse_constant` rejected the token. `DomainFile.model_validate_json` returned
a NaN. `load` returned the current document and notes with both results
absent. Zero new requests and byte-identical files before and after inspection.

During that reproduction, used `sys.setprofile` and `threading.setprofile`
to count calls by code object, path, caller and model. Examined the folder's
`_contents` at the end of `project`. For verdicts, used a temporary pytest
plugin with `sys.setprofile` on the test bodies, counting by argument identity
only inside `run_checks`. Ran `.venv/bin/python -B` with
`pytest.main` and `-q -s --disable-warnings -p no:cacheprovider --randomly-seed=2184`
on `verifying/test_validators.py` cases
`test_a_right_verdict_with_several_pieces_passes_every_check_and_hint` and
`test_a_marker_its_table_cell_does_not_hold_fails_the_markers_check`.
Two passed, one warning in 0.02 s (exit 0). Counts are in Open Findings.
No change to production code, fixtures or expected outcomes.

### Expanded paired comparison at 2e67a19ae148

Used the six initial comparison targets and command below with `-n 6` and
the following additional node IDs, relative to `.cache/release_comparison/cases/`.
The two additional modules were `test_saved_files.py` (`195eff5ec57e`) and
`test_spending.py` (`6d98b4ab89eb`). Left the comparison scripts unchanged.

```text
test_cases.py::test_a_page_rebuilt_without_a_request
test_cases.py::test_a_page_edited_with_its_hash
test_cases.py::test_a_page_reviewed_with_other_sheets
test_cases.py::test_the_command
test_cases.py::test_steps_on_their_own
test_cases.py::test_a_strict_failure
test_cases.py::test_damaged_proof
test_cases.py::test_a_reused_review_under_a_limit
test_cases.py::test_a_lost_upload_sent_as_text
test_saved_files.py::test_another_folder_in_place
test_saved_files.py::test_a_recovered_folder_in_place
test_saved_files.py::test_a_linked_place[link current.json-finished]
test_saved_files.py::test_an_input_where_a_run_writes
test_spending.py::test_a_run_canceled_while_recording
test_spending.py::test_two_answers_while_a_write_fails
test_spending.py::test_an_unknown_price
```

Both sides executed 206 cases (exit 0). Release took 203.64 s with 234 warnings,
working took 137.10 s with 245. Some cases catch expected errors. Compared
records and outcomes independently using `differences.compare` over the union
of JSON names, ignoring only `current.json`. No accepted-difference list.
Release recorded 1,571 calls, 5,659 requests, 48,571 file observations and 283
folder loads. Working recorded 5,703 requests. **172 cases matched**. Among
them were all six pauses (11 requests alone, 21 verified on each provider),
ten hint cases, 20 strict failures, 14 damaged proofs, 18 input collisions and
the earlier translation, edited schema and PDF overwrite differences.

Of 1,963 differing record fields, 1,898 came from 27 page-break cases.
Inspected checks, attempts, request targets, markers, container memberships
and skipped fields in the recorded results. Each of the 68 cases ran forward
and backward with respective furniture settings off and on, using correction,
decision, kept or reviewed answers. All 136 unchanged reruns recorded zero
requests. Only 18 cases changed requests.

- Row alone and artifact table on either side explain 12 cases with retry or
  review changes. The initial judgment or arbiter request matched. Kept answers
  used three attempts, with `ids` or `furniture` still visible. Valid cell and
  item markers remained. A cell alone still failed.
- Repeated links in one field and competition across fields account for six
  changed joiner or review cases. The remaining nine were competition within
  containers, competition with an unknown box and a pair also filed incorrectly.
  Kept competing sets skipped two, three or two occurrences respectively in
  the three competition cases (across fields, within containers, unknown).
  The independent third link and next break survived. Unambiguous misfiled
  containers retained `ids` and joined the boxes on both versions.

Other differences had identical requests. Eight observations in the linked
index case are the private index moved to `elsewhere`. In the three swapped
page cases (15 fields), both versions refused the unrecognized image.
Preflight now stops before changing even page 0, so the final inspection of
the all-pages case omits that page. This follows Saved work's explicit
preflight rule. Preserve this protection. The other 42 fields in three
copied-file cases concern warnings, detailed below.

### Initial execution before corrections

From the repository root on 2027-01-02 UTC. Entry `node .standards/bin/check.mjs`
passed. The initial suite exited 0 before additions (728 passed, 58 warnings, 70.54 s). The loopback fixture
replaces provider settings and changes to pytest's temporary folder. Scope
allows fixture-only recovery. This does not test a live provider.

```sh
env PYTHONDONTWRITEBYTECODE=1 PYDANTIC_AI_NO_BANNER=1 .venv/bin/python -B -m pytest -p no:cacheprovider --randomly-seed=2184 --show-capture=no --tb=short -q -m 'not costs-money' -n 6 tests
```

Final `tests/pydelity/test_api.py` at `0206d30d11ff`. The same command
with `--disable-warnings` appended gave **3 failed, 729 passed** (58 warnings,
86.19 s, exit 1). Repeated to capture complete output. Only the first, second
and fourth cases below failed. All four use the scan fixture, local model
answers and a child that exits with 73 on a real `os.rename` audit event.

```text
tests/pydelity/test_api.py::test_a_pending_write_without_its_destination_cannot_delete_a_file
tests/pydelity/test_api.py::test_a_recovered_run_leaves_an_ordinary_page_save_pending
tests/pydelity/test_api.py::test_an_installed_page_survives_a_stop_before_the_index_commit
tests/pydelity/test_api.py::test_a_coverage_repair_stages_both_files_before_replacing_either
```

For the release controls omit `-n 6` and replace `tests` in the original
command with the first three node IDs above. Set
`PYTHONPATH=$PWD/.cache/release_comparison/release/src`. All three passed
(5 warnings, 7.31 s, exit 0). The fourth checks the new design. Each
implementation created its own folder. The 108 cached release files matched
the Git blobs at 86e174a. Verified that the installed working package used
the checkout's Python files.

Earlier three-case run (`34919ce20cab`) had the same results on both sides.
The real interrupted save replaces the initial synthetic index setup. Fixed
the test's syntax and compound assertion issues. All checks below passed
on the final file (exit 0).

```sh
.venv/bin/ruff check --no-cache tests/pydelity/test_api.py
.venv/bin/ruff format --no-cache --check tests/pydelity/test_api.py
.venv/bin/ty check tests/pydelity/test_api.py
git diff --check -- tests
```

Under `.cache/release_comparison/`, inspected `code_size.py`
(`a5d7b886b10d`) and ran `measure(Path(...))` on `release/src` and the
checkout's `src` with .venv Python. Both have 106 modules. Total lines fell
from 102,391 to 99,721 and code lines excluding blanks, comments and docstrings
from 57,831 to 54,196. Largest runtime cycle 53 to 0, internal private imports
340 to 0 (the audit's 341 includes `__version__`), private module attributes
143 to 0, local package imports 12 to 0 and `_Session` fields 51 to 0.
The import counts skip type-only imports. They do not count replacement state
or private calls through objects.

### Paired release comparison before corrections

Reused existing offline cases under `.cache/release_comparison`. No edits to
them or use of `accepted.json` as an exception list. Recorder `58434ca71aed`,
differences `0bc3ce7b8a4e`, case files `fc4f725d9f81`, `25824be7bf26` and
`fe3afd7d5d81` in the order below. Ran once per source from the repo root
using the same temporary work path, moving the first output aside. Here
`cache=$PWD/.cache/release_comparison`, `source` is `$cache/release/src`
then `$PWD/src`, `tmp` is a new temporary directory and `side` is `release`
then `working`.

```sh
env PYTHONDONTWRITEBYTECODE=1 PYDANTIC_AI_NO_BANNER=1 \
  PYTHONPATH="$source:$cache:$PWD" RELEASE_COMPARISON_WORK="$tmp/work" \
  RELEASE_COMPARISON_RESULTS="$tmp/$side" RELEASE_COMPARISON_TIME=2026-12-31T17:00:00+00:00 \
  .venv/bin/python -B -m pytest -p recorder -p tests.conftest -p tests.pydelity.conftest \
  -p no:cacheprovider -q -n 4 --tb=short --show-capture=no --disable-warnings \
  --randomly-seed=2184 -m 'not costs-money' \
  '.cache/release_comparison/cases/test_cases.py::test_a_full_run_with_pauses' \
  '.cache/release_comparison/cases/test_cases.py::test_a_page_break_rule' \
  '.cache/release_comparison/cases/test_cases.py::test_every_page_hint' \
  '.cache/release_comparison/cases/test_joins_and_texts.py::test_a_spoiled_answer[translation/translation-*.json-missing-texts]' \
  '.cache/release_comparison/cases/test_schema_and_projection.py::test_a_schema_supplied_and_taken_back[edited-alone]' \
  '.cache/release_comparison/cases/test_schema_and_projection.py::test_another_document_in_the_folder[overwritten-found-as it was]'
```

Compared all record names with `differences.compare`, ignoring only
`current.json`. The recorder fixes times and run IDs, normalizes temporary
names, ports and concurrent ledger order, and compares requests in order
by target. Only `in_turn` tests also compare global order.

Both sessions passed 87 cases (28 warnings each, exits 0, release 171.25 s,
working 106.74 s). These times are not paired performance evidence. The
comparison counted 696 public calls, 3,158 requests, 22,545 file observations
and 155 folder loads on the release side. **57 cases matched** including
all page hint cases and all six paused runs with and without verification
on Anthropic, Google and OpenAI stand-ins. Those runs each recorded 11 or
21 requests respectively. Of the 30 differing cases, 27 concerned page
breaks (1,898 differing record fields). Request differences occurred only
in that group. The other three cases (57 differing fields) are resolved
below. These temporary records were discarded. The comparison scripts remain
outside the permanent test suite.

### Closed on this return

- A bare suffix in the pending map used to authorize deletion of an unrelated
  file with matching bytes. Opening a recovered child used to discard an ordinary
  page pending in the root. Coverage repair used to stage only coverage.
  The exact four process-exit controls above now pass, including reuse after
  installing the page before publishing it. Directory changes now request a
  sync. Retain these controls for later writer changes.
- Missing translation previously changed assembly from completed to reused.
  An edited schema did the same to projection. Overwrite with a different
  PDF changed saved answers and a damage warning. All three cases now match.
  The revised design settles the missing-image omission.

## Open Findings and Dependencies

### Developer — implementation

**A malformed projection can be silently omitted (AC-013, AC-024, Damage).**
Reproduce with `tests/pydelity/test_api.py::test_load_rejects_a_non_json_number_in_the_domain_value`.
The test puts a bare `NaN` under `value.amount` in the selected domain. The
changed digest correctly prevents reuse. In `pipeline/runner.py:2215–2224`
the fallback calls `_check_readable`. In `pipeline/current.py:1265–1280`
`problem` treats a successful model parse during inspection as enough.
`utils/files.py:222–224` delegates JSON syntax and model validation to the same
permissive parser. This also matters for arbitrary JSON in `domain_schema`
and coverage conflict values (`projecting/schemas.py:142,449,487`).
Only the domain value case was executed with a nonstandard number.

Enforce the JSON grammar as well as the model on both selected files. Cover
the nonstandard constants identified in `projecting/decoding.py:170` and
`proposing/validators.py:2211` without rejecting quoted text, a well-formed
stale value or a `domain_invalid` review issue. Name the file without quoting its content. Keep
inspection read-only and repair and reuse unchanged. This is independent of
DEV-013's note about a schema reviewer's correction.

**The folder repeats work and retains raw JSON (AC-004, AC-006, AC-012,
Saved work).** On this same inspection, `domain_coverage.json` was decoded
twice as `DomainCoverageFile`, once through `current_projection`
(`projecting/projection.py:1355–1358`) and again by `problem`. The file was
read from disk once. `pipeline/current.py:746–751,1437–1477` caches bytes
and re-parses on demand. At the end of the preceding `project`, the folder
held 15 nonempty buffers totaling 244,903 bytes. This measures retained data
at that point only. Reuse checked results and digests,
releasing raw bytes after decoding as specified.

On the same fresh `project`, `_check_destination` ran four times for
`domain.json` (one open, two via `_check_write`, one direct from `plan_write`).
In particular `plan_write` at lines 1192–1194 checks the same path twice
without an intervening change. The second check adds the planning condition
but repeats link, resolution, stat and input comparisons. Consolidate the
repeated work while protecting new destinations, changed identities after
owned writes, links and supplied inputs. Preserve preflight before spending.

**One verdict resolves the same locations twice (AC-009, AC-012, AC-022,
Page-break verdicts).** Both profiled tests called `box_links` twice with
the identical verdict and page objects and `_box_forms` twice per page
within one `run_checks`. Each marker and item pair went through
`marker_place_problem` twice. See `verifying/validators.py:2199,2242,3545,3633`.
Assembly at `assembling/chains.py:506,1626` also calls these helpers.
The rules are shared. Their results still need to be resolved once for
the given verdict and pages, keeping distinct judgments, corrections and
operations independent.

**Private cross-module calls remain (AC-005, AC-012, import boundaries).**
Examples include `assembling/validators.py:668` calling
`review.CheckFailure._with_condition`, `translating/translation.py:948`
calling `assembling.schemas.AnswerRecord._without_texts` and
`utils/answers.py:268` calling stage models' `_outcomes`. DEV-013 names the
API concern. The design allows the CLI's `__version__` import and expressly
requires removing private implementation calls. Reconcile the remaining
calls and the completion claim without expanding the public package API or
saved schemas. Route any needed design exception to Architect.

**Public warnings need reconciliation (AC-013).** Copy files without the
index between ordinary and recovered fixture folders. In
`test_a_recovered_folder_in_place[files-ordinary]` call 6 and
`[files-recovered]` call 9 (zero-based), both versions stop with
`OutputError` on unrecognized output. Only the new version adds a
`damaged_output` for `document.json` to the failed record, visible in
`run.json` and a later `load`. See `assembling/assembly.py:1926–1933`.
The other PDF case `test_another_folder_in_place[files-chain]` already
warned on both versions, with different text and ordering. Verdict warning
text changed in all three. There was no change in requests. The outputs
guide supports warning about rebuilt files. It does not by itself settle
the extra warning on a failed run. Preserve the required damage protections
and account for or correct the public difference under the approved design.
Developer's accepted list alone cannot establish equivalence.

### Remaining work

The implementation failure interrupts the full gate. Tester must reconcile
the fixes, recheck the table and finish permanent coverage for valid edits,
bindings, verdicts, retries and reviews, spending history, visibility and
self-support. Carry the scenario allocations forward. The temporary recorder
and stop probes cannot substitute for lasting tests. Recheck the affected
Python suites and doctests. Complete the paired resource runs, remaining
lint, type, docstring, docs and package checks on both versions and Windows
installation and use. No Windows result established on this macOS host.
AC-026 requires separate user approval of documents and spending before
execution. No live calls or spending occurred. AC-027 remains with Documenter.
No user question blocks this return.

## Resume or Handoff

Full verification blocked. Route the implementation failure to Developer.
Correct the inspection boundary and reconcile the other findings above.
Retain the previous recovery record and resume the full assessment on return.

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`: `The saved-work index can delete unrelated files and stages only half a projection pair during repair.` `Purpose`:
`FULL` `Target`: `NONE` `Assessed Inputs`:
`b670a1971e0e plus src/scripts 5a43a8c632e7, test_api.py 0206d30d11ff, scope 47ed3c3e1a1e, specs 08de0c29e445, development 03212238cdd5, context c27178c68bac`
`Next Action`: `Reconcile corrections, rerun the four interruptions and affected comparisons, then finish full verification for AC-001 through AC-027.`

### Suspended Assignment 2

`Recovery Frame`: `1` `Recovery Reason`: `load silently omits a selected domain.json containing bare NaN instead of raising OutputError naming that file.` `Purpose`:
`FULL` `Target`: `NONE` `Assessed Inputs`:
`2e67a19ae148, src c278419d7414, scripts bdba2d986233, tests 0aa8fef7ed9d plus test_api.py 5b48a24cc07e, scope 47ed3c3e1a1e, specs 0d41d1698e23, development 9f9c0cc1d4bc, context c27178c68bac`
`Next Action`: `Reconcile Developer corrections, rerun the projection, writer, verdict and comparison checks they affect, and resume full verification of AC-001 through AC-027.`
