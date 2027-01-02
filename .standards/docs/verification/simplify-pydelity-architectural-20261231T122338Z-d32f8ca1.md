<!-- STANDARDS
Artifact: VERIFICATION
Cycle: simplify-pydelity-architectural-20261231T122338Z-d32f8ca1
-->

# Verification Report

`Cycle`: `simplify-pydelity-architectural-20261231T122338Z-d32f8ca1` `Mode`: `VERIFY` `Status`:
`BLOCKED` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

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

All test paths below are relative to `tests/pydelity/`. A passing example
covers only the behavior it checks. Full verification is suspended.

| AC / technical criterion | Evidence so far | Disposition |
| --- | --- | --- |
| AC-001, AC-002, AC-003 | Context sections 1–6 and design contracts, alternatives and trade-offs. The eight concessions were listed in 2828d50 before fa22122. | Approval order checked. None of the eight is authorized. Finish tracing retained costs and exceptions. |
| AC-004, AC-006 | `pipeline/current.py`, `utils/files.py` and the four `test_api.py` interruptions below. | Failed on pending identity, scope and paired publication. Check replacement state, rereads and obsolete guards after correction. |
| AC-005, AC-012 | Package counts below and DEV-013's list of object members. | Import reduction confirmed under the stated counting rules. Check cross-module calls through objects, replacement fields, indirect calls and repeated work. |
| AC-007, AC-018 | `utils/test_visibility.py`, `extracting/test_{rendering,replay,text_layer}.py` and page hint comparison. | Existing cases pass. Child cleanup breaches separation. Check concurrent cancellation, pass counts, uncertain hints and binding changes. |
| AC-008, AC-019 | `projecting/test_projection.py` covers merged support, number and mark conflicts, partial citations and stale domains. | Existing cases pass. Trace all context section 3 distinctions, one resolution per answer, completion order and request independence. |
| AC-009, AC-015, AC-016 | `pipeline/test_runner.py`, `utils/test_check_retries.py`, `assembling/test_reruns.py` and interrupted saves. | Installed page reuse passes. Unrelated pending work is lost. Check identical bytes with new reviews, partial batches, changed verification, exhaustion and resumed sends. |
| AC-009, AC-022 | `verifying/test_validators.py`, `assembling/test_assembly.py` and the release comparison. | Only four verdict changes approved. Trace fresh, saved and exhausted decisions through assembly and review. |
| AC-010, AC-020 | `costs/test_budget.py` checks simultaneous reservations and refusal. Runner checks the ledger on failure. | Existing cases pass. Check dispatch, torn or uncertain history, retries, unpriced responses, cancellation, forecasts and agreement of all cost views. |
| AC-011, AC-021 | Design exceptions, validator and evidence paths. | Check reasons at each exception, deterministic checks vs model decisions and provider independence. |
| AC-013, AC-014 | Public API interruption controls against 0.11.0 and paired offline comparisons below. | Two regression controls fail. Reconcile other differences. Complete request, output, CLI, version and invalid-selection checks. |
| AC-017 | `test_a_pending_write_without_its_destination_cannot_delete_a_file`. | Failed. Extend verification across cleanup, protected inputs, edits and overwrite. |
| AC-023 | Developer measurements alone cannot establish this criterion. | Pending paired 5, 20 and 40 page runs, unchanged reruns, loads, writes, bytes and fixture page passes. |
| AC-024, AC-025 | Four lasting cases, offline Python 3.13 suite and changed-file checks below. | Blocked by three failures. Other permanent checks and platform gates remain open. |
| AC-026 | Live run, spend reconciliation, readings and unchanged rerun. | Unrun. Tester needs explicit document and spend approval before using Claude Opus 5.5. |
| AC-027 | Guides, reference and README. | Pending Documenter evidence on the fresh folder, verdict changes, review and possible requests. |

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

## Execution Evidence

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

### Paired release comparison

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
in that group. The test inputs
cover markers, furniture, misplaced, duplicate and competing links. Still
trace each result to the approved rule, including downstream reviews and
retries. The other three cases (57 differing fields) are below. The temporary records were discarded.
These existing local comparison scripts are outside the permanent test suite.

## Open Findings and Dependencies

Developer owns the following implementation findings. The first three have
failing tests at `test_api.py` lines 191–194, 222 and 165. All interruptions
occurred with one writer and stable inputs. File paths in the diagnosis are
relative to `src/pydelity/`.

- **An unowned file can be deleted** (AC-004, AC-013, AC-017, AC-024,
  Saved work). Stop before installing the page. Change only its pending key
  from `pages/0000.json.tmp-<hex>` to the bare suffix. Put an independent
  copy with matching bytes at that root name. `measure` accepts the malformed
  index and deletes the copy. Release rejects it with `OutputError` and
  preserves both files and the index. `pipeline/current.py:176` uses
  `removeprefix`, which returns the whole key when the prefix is absent.
  `utils/files.py:35` accepts that suffix. `_resolve` then treats the digest
  as authority to clean up. Require the exact destination and suffix together
  before resolving or deleting anything, as release `_pending_name` does.
- **Opening a recovered child deletes an ordinary staged page** (AC-004,
  AC-013, AC-015, AC-018, AC-024, Open and choose work item 2). No index edit.
  Stop at the same rename and open the matching child with overwrite and
  pause. By the new survey pause the ordinary temporary file is gone. Release
  preserves it and its pending entry. `_open` binds the selected folder and
  root, `_bind` resolves both, `_resolve` clears all entries and `prepare`
  removes the matching remnants. `_install` also replaces the pending map. Keep
  resolution, commits and cleanup within the selected and eligible shared
  destinations, including when the root belongs to another PDF. See release
  `_recover_writes`. No disclosure or extra charge was demonstrated.
- **Coverage repair stages only coverage** (AC-004, AC-015, AC-024,
  Publish and resume items 2–5). Remove the fixture's coverage file. Stop
  at the first destination rename. Only `domain_coverage.json` is staged.
  `projecting/projection.py:_write_outputs` passes both results to `save_pair`.
  `pipeline/current.py:_commit` filters matching files individually and
  `_resolve` considers each intent separately. Stage both if either changes
  and decide recovery for the whole pair. In this case `load` correctly
  withheld both and retry restored the domain and coverage without new
  requests. There is no evidence here of a mixed public result.
- **Directory changes lack a sync** (AC-015, Publish and resume item 3).
  Inspection of `_install`, `_rename`, `_save`, `_unlink` and
  `utils/files.py:write_new` found a file sync only. The directory sync
  in `costs/accounting.py` serves accounting. Ensure durable directory
  changes where supported. Process exit tests do not simulate power loss.

Keep the passing control at `test_api.py:353`. After the page rename but
before the next index commit, `load` hides the page, `estimate` recognizes
reuse without changing the index and extraction publishes the same bytes
without another request on both versions.

**Other release differences for Developer to reconcile** (AC-013, AC-014).
The three non-verdict probes above had matching requests. In the missing
translation case, assembly changed from `completed` to `reused` and retained
the earlier `assembled_at`. In the edited schema case, projection changed
from `completed` to `reused`. Both affect the returned record and report.
After overwriting with another PDF, the saved answer files and warnings
differed, including a missing `damaged_output` warning about a plain answer.
DEV-012 describes deleting the other PDF's answers. Its comparison exclusions
do not establish approval. Reconcile these public differences with the
rerun guide and the four approved exceptions. Correct departures or route a
contract conflict to its owner. Also reconcile DEV-012's note on `load`
omitting a page with a missing required image with the design's named error
under Damage. That note remains unverified here.

**Remaining Tester work.** Implementation failures interrupted the full gate.
On return, close the table's open checks including permanent failure-sensitive
coverage for verdicts, reviews, valid edits, bindings, spending history,
visibility and self-support. Include another interruption during recovery,
uncertain writes and overrides. Complete the paired resource comparison and
both Python versions' suite, doctest, lint, type, docstring, docs and package
checks and Windows installation and use. No live calls or spending. AC-026
requires a separate decision before execution. AC-027 remains with Documenter.
No blocking user question for this return.

## Resume or Handoff

Route IMPLEMENTATION to Developer for the saved-work writer and the related
completion claims in DEV-012 and DEV-013. The full assignment remains open.
Developer chooses the affected reruns under the recovery protocol.

### Suspended Assignment 1

`Recovery Frame`: `1` `Recovery Reason`: `The saved-work index can delete unrelated files and stages only half a projection pair during repair.` `Purpose`:
`FULL` `Target`: `NONE` `Assessed Inputs`:
`b670a1971e0e plus src/scripts 5a43a8c632e7, test_api.py 0206d30d11ff, scope 47ed3c3e1a1e, specs 08de0c29e445, development 03212238cdd5, context c27178c68bac`
`Next Action`: `Reconcile corrections, rerun the four interruptions and affected comparisons, then finish full verification for AC-001 through AC-027.`
