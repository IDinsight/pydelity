<!-- STANDARDS
Artifact: REVIEW
Cycle: step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4`
`ReviewKind`: `IMPLEMENTATION` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Recovery and outstanding obligations are inactive. The review
  resumed after `Handoff.Kind: RESUME` from `TESTING`, which closed recovery
  frame 1 (the tenth user rework, owner Architect, `RerunThrough: TESTING`).
- **Re-review inputs (current).** Scope `.standards/docs/scope/<id>.md`
  `41773f28d32f413a` (unchanged, so the acceptance set is unchanged), design
  `.standards/docs/specs/<id>.md` `e5b446842a7ac12e` (revised in `6b65218`:
  decision 4, **Joining text**, `verdict_joins` for `merge_split_row`, **Cost
  estimate**, build step 10, risks, criteria for `AC-012`, `AC-018`, `AC-022`,
  `AC-026`, `AC-052`), plan `.standards/docs/development/<id>.md`
  `58147d4a05d17ddd` (`COMPLETE`, DEV-014 `DONE`), verification report
  `.standards/docs/verification/<id>.md` `f2ba3c2c33304398` (`COMPLETE`,
  `FULL`), context `.standards/CONTEXT.md` `9556cdc82e3ca38a` (unchanged).
- Re-review range: `b3070c5` (the first review's head) to `b50aa19` on
  `tz6/step4`, equal to `origin/tz6/step4` and the head of draft pull request
  30. Clean working tree apart from this report. Commits `6b65218` (design),
  `3196c3f` (source), `beef245` (tests), `b50aa19` (verification report).
  Changed source: `assembling/chains.py` `7d6e80ed18acaca7`,
  `assembling/validators.py` `eeed044c5ce6a41b`, `assembling/prompts.py`
  `a5a000aa50a954ef`, `pipeline/runner.py` `c3564ce5c8676a85`, the generated
  `docs/src/content/docs/reference/assembly-checks.md` `f3525b026e868ea7`.
  Changed tests: `tests/pydelity/assembling/test_chains.py`
  `57f73d7c7d2bb773`, `test_assembly.py` `44cdebea3db2cbcc`. `scripts/`,
  `pyproject.toml`, `uv.lock`, `examples/` and `.github/` are unchanged.
  Unchanged callers read for the rework: `_joined_text` (every slot join),
  `plan_breaks`, `request_sizes`, `plan_assembly` and `_read_breaks`.
- First review (history): range `6875199` (`main`, tag `v0.4.0`, the merge
  base) to `b3070c5`; design `25b312a5ef078cbf`, plan `722a68c702570160`,
  verification `cd9e1462981e7994`. Every source file changed in that range under
  `src/pydelity/`, its tests, `scripts/smoke_installed_wheel.py`,
  `pyproject.toml`, `examples/config.*`, `.github/workflows/ci.yml` and the
  generated reference pages were inspected, with five read-only subagents each
  taking one area. Code outside the re-review range is unchanged, so those
  conclusions hold apart from the rows updated below.
- Current acceptance set: `AC-001`–`AC-015`, `AC-017`–`AC-022`,
  `AC-024`–`AC-028`, `AC-030`, `AC-031`, `AC-039`–`AC-054`,
  `AC-056`–`AC-059`, `AC-064`–`AC-082`, `AC-085`, `AC-087`, `AC-089`,
  `AC-091`–`AC-097`. The retired IDs the scope lists are historical only.
- Excluded: the guides, README and `artifacts/next_cycle_inputs.md` content
  that `AC-068` and `AC-070`–`AC-074` leave to Documenter, and the real runs of
  `AC-075`–`AC-077`.
- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist).
- Session: this conversation began with the Reviewer invocation and holds no
  authoring history. The client gives no session metadata, so freshness is not
  machine-certified. The authoring models are unknown, so whether the review ran
  on a different model of equal or higher capability is unknown.

## Contract and Evidence Assessment

"Tester" means the verification report's evidence (its scenario IDs and EE
numbers). "Reviewer" means a Reviewer diagnostic or inspection under **Checks
and Results**. Rows the rework did not touch keep the first review's
disposition: their code and tests are unchanged and the full suite passes at
`b50aa19`.

| Obligation | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001 | Tester X01, P01; `_steps` and `_document_steps` inspected | Supported. |
| AC-002 | Tester P02, P03; `_assembly_pages` requires a verdict from this run's page-break step for every break and a current page file for every page before `plan_assembly` reads files | Supported. |
| AC-003 | Tester CLI `--pages` test, P02 | Supported. |
| AC-004 | Tester A15; one-page path in `_steps` | Supported. |
| AC-005 | Tester X01 and the pause tests; `_steps` | Supported. |
| AC-006 | Tester P01, P02; `run_assembly_step` uses `pause=False` | Supported. |
| AC-007 | Tester P03; `_load_document` compares `assembly.inputs.files` by path and SHA-256 | Supported. |
| AC-008 | Tester A27; `Config.assembly_model`, default constant | Supported. |
| AC-009 | Tester A25; instructions come only from the step's `StepModel` | Supported. |
| AC-010 | Tester example-file test; Reviewer subagent compared both files with every setting's default | Supported. |
| AC-011 | Tester J01, J02; `in_reading_order` | Supported. |
| AC-012 | Tester every assembling test, J14 (control EE 11); Reviewer recheck of F-001 | Supported. A `repeat` text join no longer drops a source's text (F-001 resolved). |
| AC-013 | Tester J01, J03, J04 | Supported. |
| AC-014 | Tester A13, A14 | Supported. |
| AC-015 | Tester J04 | Supported. |
| AC-017 | Tester A23, A24; boxes and images both use `page.rotation` | Supported. The outline request's PDF frame is the design's recorded risk. |
| AC-018 | Tester J12, J14; Reviewer recheck of F-001 | Supported. The kept `repeat` text join is skipped, listed `verdict_not_applied`, and both texts stay. |
| AC-019 | Tester EE 9; Reviewer search of shipped files, both ranges | Supported. |
| AC-020 | Tester J01, J05, A04 | Supported. |
| AC-021 | Tester J01, J05 | Supported. |
| AC-022 | Tester J01–J04, J11, J14, J15 (control EE 11); Reviewer recheck of F-002 with spaces, tabs and leading blank lines | Supported. F-001 and F-002 resolved. |
| AC-024 | Tester J07–J09 | Supported. |
| AC-025 | Tester J10 | Supported. |
| AC-026 | Tester A01–A03, J03, J16–J19 (control EE 11); Reviewer rerun of the first review's merged-row reproducers | Supported. `verdict_joins` now sends back the wrong merged row, a later cell first, and rows on the wrong side. See the list-entry limitation. |
| AC-027 | Tester A04, A05, H02 | Supported. |
| AC-028 | Tester A06, J02 | Supported. |
| AC-030 | Tester A07 | Supported. |
| AC-031 | Tester J13; `section_paths` read by Reviewer | Supported. |
| AC-039 | Tester T02; `_in_language` | Supported. |
| AC-040 | Tester T05 | Supported. |
| AC-041 | Tester T08; `_document_steps` | Supported as the design's criterion words it. See the pause limitation. |
| AC-042 | Tester T09 | Supported. |
| AC-043 | Tester T11 | Supported. |
| AC-044 | Tester T10 | Supported. |
| AC-045 | Tester H01, report no-verifier test | Supported. |
| AC-046 | Tester X02, G01 | Supported. |
| AC-047 | Tester X02, A19–A21, A28; `_verification` keeps a correction only when every check passes | Supported. |
| AC-048 | Tester T06, T07 | Supported. |
| AC-049 | Tester A02, A06, T05, T07, X01 | Supported. |
| AC-050 | Tester A01, A05, A11, T05; retry messages read | Supported. |
| AC-051 | Tester J01, A27, X02, T01 | Supported. |
| AC-052 | Tester X03, T14, B01, A26, X01, A29 (control EE 11); Reviewer reruns of the estimate case with `pause` on and off | Supported. The first review's `estimate()` limitation is fixed. |
| AC-053 | Tester A26; every request goes through `LedgerModel` and `SpendGuard.reserve` | Supported. |
| AC-054 | Tester A16, rerun test; chain fingerprints cover the effective verdict | Supported. |
| AC-056 | Tester A22 | Supported. |
| AC-057 | Tester A17, A18; atomic answer and document writes | Supported. |
| AC-058 | Tester A17; `_run_all` re-raises, errors map to `FAILED` | Supported. |
| AC-059 | Tester H01–H03; Reviewer subagent's escaping check | Supported. |
| AC-064 | Tester Scenario Budget, with the user's second targeted increase (J14–J19, A29) | Supported. F-001 and F-002 now have tests. |
| AC-065 | Tester EE 12, EE 13; Reviewer `gh api` ruleset check; `ci.yml` unchanged | Supported. |
| AC-066 | Tester EE 10 (macOS), EE 13; Reviewer read of CI run `46762502380` on `b50aa19` | Supported. The wheel smoke test passes 13 of 13 on `ubuntu-latest`, `windows-latest` and `macos-latest`. The first review's gap is closed. |
| AC-067 | Tester EE 10 | Supported. |
| AC-068 | `pyproject.toml` description | Supported for the package description. README: permitted dependency on Documenter. |
| AC-069 | `.release-please-manifest.json` at `0.4.0`, release-please files unchanged | Supported for release readiness. The release itself follows sign-off and merge, as the scope says. |
| AC-070 | none | Permitted dependency on Documenter. |
| AC-071 | Tester EE 10; Reviewer regeneration check at `b50aa19` | Supported for the generated pages, `assembly-checks.md` included. Guides: permitted dependency on Documenter. |
| AC-072 | none | Permitted dependency on Documenter. |
| AC-073 | none | Permitted dependency on Documenter. |
| AC-074 | none | Permitted dependency on Documenter. |
| AC-075 | none | Permitted dependency on the user's real runs. |
| AC-076 | none | Permitted dependency on the user's real runs. |
| AC-077 | none | Permitted dependency on the user's real runs. |
| AC-078 | Tester J02, J03, J07, A19 | Supported. |
| AC-079 | Tester J01, rerun test | Supported. |
| AC-080 | Tester J02, J06, J14 | Supported. A skipped `repeat` text join leaves nothing out. |
| AC-081 | Tester A08, A09 | Supported. |
| AC-082 | Tester A06 | Supported. |
| AC-085 | Tester T01, T12, T13 | Supported. |
| AC-087 | Tester A11 | Supported. |
| AC-089 | Tester A10, A11 | Supported. |
| AC-091 | Tester T01, T15 | Supported. |
| AC-092 | Tester C01, C02, B01, A12 | Supported. |
| AC-093 | Tester T14 | Supported. |
| AC-094 | Tester T03, T04 | Supported. |
| AC-095 | Tester J01–J04 | Supported. |
| AC-096 | Tester EE 9; prompts read, the rework's changes included | Supported. |
| AC-097 | Tester J13 | Supported. |

The revised design matches the user's tenth rework: the `repeat` text join and
indentation fixes, the stricter `merge_split_row` check with its three rules,
the estimate fix, and `PROMPT_VERSION` kept at 1 with the consequence recorded
under the design's risks. Developer's DEV-014 claims match the code. No
compatibility code the contract did not ask for was found (search of the
rework's added lines in `src/` and `docs/` for legacy, compatibility,
deprecation, migration, alias and fallback code), and no workflow IDs, cycle
words or dates were added to shipped files.

## Checks and Results

Re-review, 2026-12-01, from `/Users/tzz/Projects/private/idi/pydelity` at
`b50aa19`, macOS arm64, `.venv` CPython 3.13. Reviewer diagnostics; they do not
replace Tester's formal evidence. They supersede the first review's runs of the
same commands.

- `node .standards/bin/check.mjs`: passed (exit 0).
- `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 366 passed,
  exit 0. The 70 warnings are PyMuPDF's SWIG `DeprecationWarning`s and the
  expected `missing_page_files` warnings.
- `.venv/bin/pytest -p no:cacheprovider -q --doctest-modules src`: 49 passed, 1
  skipped.
- `.venv/bin/ruff check`, `ruff format --check` (124 files), `ty check` and
  `interrogate` (100%) on `scripts src tests`: all pass.
- Reference pages: `git archive HEAD` into `$TMPDIR/refcheck2`,
  `python scripts/generate_reference_docs.py` there, then the pinned Prettier
  3.10.1 from prek's cache on its reference pages: no difference from `HEAD`.
  The only extra entry in the working tree is an empty, untracked
  `reference/.claude/.cc-writes` folder from editor tooling.
- `$TMPDIR/rv-mine/test_recheck.py` (scratch pytest file on the repository's
  fixtures, full `pydelity.run` against the stand-in): the first review's F-001
  case with a chain answer giving the separator `space` keeps "The committee met
  on Tuesday and approved the budget." with `verdict_not_applied` and empty
  `left_out`; with no separator, `verdict_joins` sends the answer back, the
  chain stays split with both texts and `chain_split`. The F-002 case keeps
  `"    for item in items:\n        result += item"`, also with leading blank
  lines and with tab indentation; the earlier text's trailing spaces go. 5 of 5
  passed.
- `$TMPDIR/rv-mine/test_scratch_estimate.py` (the first review's reproducer):
  with `pause` on, `estimate()` now lists survey, extraction and page breaks
  only, and the next run pauses after page-break verification with no request.
  `$TMPDIR/rv-mine/test_estimate_more.py`: with `pause` off, the same state
  estimates assembly (9 at most) and translation (6); once the verdict exists,
  both are estimated with `pause` on (assembly 3, translation 6). Removing the
  `AssemblyError` fallback is safe: `plan_breaks` lists every break, a
  no-content one included, so a missing, damaged, out-of-date or unverified
  verdict file makes `writes` true before `plan_assembly` reads any file.
- `/tmp/claude-501/rev/t2.py` and `t3.py` (the first review's merged-row
  reproducers): the wrong-row, later-cell-first and wrong-side answers now fail
  `verdict_joins` with what each breaks; the correct answer passes. `t4.py`
  (list entries moved away from a piece's boundary) still passes, as the
  design's risks record.
- `gh pr view 30`, `gh pr checks 30`, `gh run view 46762502380` and its job
  logs (outside the sandbox, whose proxy fails TLS for `gh`): draft pull
  request 30, head `b50aa19`, event `pull_request`, conclusion success. "Lint
  and test", "TruffleHog secret scan", both Python versions and "Build the docs"
  pass. `Wheel install (ubuntu-latest)` (CPython 3.13.18),
  `(windows-latest)` (3.13.17) and `(macos-latest)` (3.13.17) each log "13 of
  13 checks passed". This run is newer than Tester's EE 13 (on `beef245`);
  `b50aa19` changes only `.standards/`.
- First-review checks still applicable: the `gh api` ruleset check (unchanged
  `.github/`), the OpenAI strict-schema transform of every new answer and
  verdict type (no answer model changed in the rework), and the report-escaping
  check (no report code changed).

## Findings

### F-001 — A kept verdict's `repeat` text join deletes the later page's text

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** `src/pydelity/assembling/chains.py` (`da6f08f10a155b0f` at
  `b3070c5`), `_join` lines 941–942, reached from `ChainContext.joins`
  line 1870; `apply_verdict` line 2202. `AC-012`, `AC-018`, `AC-022`, `AC-080`;
  design decision 4.
- **Failure case:** a kept `continue_text` verdict whose `text_join` is
  `repeat`, on pages "The committee met on" and "Tuesday and approved the
  budget.", with a chain answer joining both in one slot.
- **Impact:** `document.json` held "The committee met on" only, with no
  `left_out` record and no issue.
- **Evidence:** `$TMPDIR/rv-mine/test_join_text.py::test_repeat_text_join`, a
  full `pydelity.run` against the stand-in.
- **Smallest correction:** skip a `repeat` text join on a `continue_text` or
  `continue_entry` piece, keep both texts and list `verdict_not_applied`.
- **Reassessment:** resolved at `b50aa19`. The design's decision 4 and
  **Joining text** now treat the value as one code cannot apply.
  `ChainContext.text_join` returns `None` for it, so `joins` leaves the pair to
  the slot's separator, `_text_join_skips` lists `verdict_not_applied` for
  `pieces[n].text_join`, and the chain request shows `text_join` as null. The
  separator rule of `check_verdict_joins` covers the pair, so an answer with no
  separator is sent back. Reviewer's rerun keeps both sentences with the issue
  and an empty `left_out`; Tester's J14 covers it, and EE 11's
  `repeat_join_applied` and `prompt_shows_repeat` controls fail it.

### F-002 — Joining code across a break removes the later page's first indentation

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design `25b312a5ef078cbf`, **Joining text** ("Whitespace at
  the join is trimmed on both sides"); `chains.py` line 945 at `b3070c5`. Scope
  constraint "Assembly never edits text"; `AC-022`.
- **Failure case:** a `code` item continuing on the next page, whose page file
  holds `"        result += item\n    return result"`, joined with a kept
  `continue_text` verdict whose `text_join` is `newline`.
- **Impact:** the loop body moved out of the loop in `document.json`.
- **Evidence:** `$TMPDIR/rv-mine/test_join_text.py::test_code_indentation`.
- **Smallest correction:** the design keeps the later text's leading spaces and
  tabs for `newline` joins and states which whitespace a join removes; Developer
  and Tester follow it.
- **Reassessment:** resolved at `b50aa19`. **Joining text** (design
  `e5b446842a7ac12e`) now removes the earlier text's trailing whitespace and,
  for `newline`, only the later text's blank lines before its first line with
  content. `_join` uses `_without_blank_lines` for `newline` and `lstrip` for
  the other joins. Reviewer's rerun keeps the indentation with spaces, tabs and
  leading blank lines; Tester's J15 covers it, and EE 11's
  `newline_trims_indentation` control fails it. The change applies to every
  `newline` join, slot separators included, as the design says.

## Questions, Limitations, and Later Dependencies

- **Resolved, `AC-066`.** The first review's material gap (no Linux or Windows
  smoke run) is closed by CI run `46762502380` on `b50aa19` and Tester's EE 13.
- **Resolved, `AC-052`.** The first review's `estimate()` limitation is fixed
  and tested (A29).
- **Limitation, `AC-026` and `AC-022`.** `merge_split_row` answers now meet the
  three merged-row rules. A model answer that moves list entries away from a
  `continue_entry` or `new_entry` boundary while keeping the two ends in place
  still passes (`/tmp/claude-501/rev/t4.py`). The design records this as a risk
  with the verifier as the guard, and the user's rework asked only for
  `merge_split_row`. It rests on a model error, not an established defect.
- **Limitation, references with leading zeros.** `ChainContext.parse` reads
  `p0000-001/r02/c1` as row 2, cell 1, but `joins` is keyed by the canonical
  `p0000-001/r2/c1`. A merged cell written with such a reference and given a
  separator gets the separator instead of its cell join, for example
  "inter- national" for "international" (`t2.py`, unchanged since the first
  review). Not material: no text is lost, and it needs the model to rewrite a
  reference it is shown and also give a separator, which no answer has been seen
  to do.
- **Limitation, saved answers after the rework.** `PROMPT_VERSION` stays 1 by
  the user's choice, so an output folder from an earlier build reuses its saved
  answers and `document.json`; the design's risks say to run such a folder again
  with `overwrite` on. Per the user's rules this is not a compatibility gap.
- **Limitation, `AC-041`.** The pause before translation follows the design's
  criterion (a joiner, arbiter or outliner request). A verifier turned on later
  whose correction changes a join does not pause the run before translation.
  The translation then covers the corrected text, so the output is right.
- **Limitation, cost.** A text already in the target language is copied as its
  translation (`AC-039`) but still goes to translation's simplifier for a plain
  version, although assembly already made one for the same text. This follows
  decision 10 and costs extra on documents mostly in the target language.
- **Limitation, OpenAI coverage.** No test sends the arbiter or a verifier to
  OpenAI. Their output types transform cleanly for OpenAI's strict mode and use
  the same agent factory as the requests that are tested, so this does not
  prevent assessing the gate.
- **Permitted later dependencies.** `AC-068` README, `AC-070`, `AC-071` guides,
  `AC-072`–`AC-074`: Documenter, with evidence in the documentation record.
  `AC-075`–`AC-077`: the user's real runs, reviewed and accepted. `AC-069`: the
  release after sign-off and merge.
- No blocking user question.

## Progress and Conclusion

- Re-review complete. Inputs changed only as the tenth user rework planned:
  the design's joining, check and estimate rules, four source files, one
  generated page, two test files and the plan and verification records. Each
  change was rechecked against the original failure cases and the unchanged
  callers it touches, and the full suite passes. F-001 and F-002 are resolved,
  and the `AC-066` gap is closed.
- The implementation review gate passes: no open finding or material gap, every
  current AC is supported or a permitted later dependency with its owner, and
  no question or obligation owned by this review remains. Inputs were rechecked
  against `b50aa19` and a clean working tree just before this conclusion.
- Next: Documenter, under `FULL_DELIVERABLE`, for the README, guides and
  `artifacts/next_cycle_inputs.md` entries, then final review and
  synchronization. The real runs remain for the user.
- Summary: the implementation can move on to documentation. Both text-joining
  bugs are fixed and tested: a verdict assembly cannot apply no longer drops a
  sentence, and code crossing a page keeps its indentation. Tables split across
  a page are now checked more strictly, and the cost estimate no longer counts
  steps a paused run will not reach. The Linux and Windows install checks now
  pass in CI. Still unvalidated: the docs and the real runs with real models.
