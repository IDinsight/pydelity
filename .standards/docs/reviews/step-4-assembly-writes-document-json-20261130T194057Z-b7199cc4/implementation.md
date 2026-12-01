<!-- STANDARDS
Artifact: REVIEW
Cycle: step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4`
`ReviewKind`: `IMPLEMENTATION` `Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. At entry, recovery and outstanding obligations were inactive.
- Scope `.standards/docs/scope/<id>.md` (SHA-256 `41773f28d32f413a`), design
  `.standards/docs/specs/<id>.md` (`25b312a5ef078cbf`), plan
  `.standards/docs/development/<id>.md` (`722a68c702570160`, `COMPLETE`,
  `AFTER_IMPLEMENTATION`, DEV-001 to DEV-013 `DONE`), verification report
  `.standards/docs/verification/<id>.md` (`cd9e1462981e7994`, `COMPLETE`,
  `FULL`), context `.standards/CONTEXT.md` (`9556cdc82e3ca38a`).
- Current acceptance set: `AC-001`–`AC-015`, `AC-017`–`AC-022`,
  `AC-024`–`AC-028`, `AC-030`, `AC-031`, `AC-039`–`AC-054`,
  `AC-056`–`AC-059`, `AC-064`–`AC-082`, `AC-085`, `AC-087`, `AC-089`,
  `AC-091`–`AC-097`. The retired IDs the scope lists are historical only.
- Range: `6875199` (`main`, tag `v0.4.0`, the merge base) to `b3070c5` on
  `tz6/step4`, which is also `origin/tz6/step4`. The working tree was clean
  apart from this report. Files cited in findings: `assembling/chains.py`
  `da6f08f10a155b0f`, `assembling/validators.py` `88d8e5578f79778d`,
  `pipeline/runner.py` `7f3ffb3909af0051`, `translating/translation.py`
  `1500986d53d9f13f`.
- Inspected: every source file changed in the range under `src/pydelity/`
  (`assembling/`, `translating/`, `pipeline/runner.py`, `costs/budget.py`,
  `api.py`, `cli.py`, `config/schemas.py`, `providers/`, `review.py`,
  `report/html.py`, `utils/answers.py`, `verifying/` changes), the tests that
  cover them, `scripts/smoke_installed_wheel.py`, `pyproject.toml`,
  `examples/config.*`, `.github/workflows/ci.yml` and the generated reference
  pages. Five read-only review subagents each took one area and reported
  candidate defects with scratch reproducers. Reviewer re-ran or rebuilt every
  reproducer that a finding or limitation below rests on.
- Excluded: the guides, README and `artifacts/next_cycle_inputs.md` content
  that `AC-068` and `AC-070`–`AC-074` leave to Documenter, and the real runs of
  `AC-075`–`AC-077`.
- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist).
- Session: this conversation began with the Reviewer invocation and holds no
  authoring history. The client gives no session metadata, so freshness is not
  machine-certified. The authoring models are unknown, so whether this review
  ran on a different model of equal or higher capability is unknown.

## Contract and Evidence Assessment

"Tester" means the verification report's evidence (its scenario IDs). "Reviewer"
means a Reviewer diagnostic or inspection under **Checks and Results**.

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
| AC-012 | Tester every assembling test; `check_atoms` | Finding F-001: the atom check counts references, so a kept verdict with `text_join: "repeat"` loses a page's text without a record. |
| AC-013 | Tester J01, J03, J04 | Supported. |
| AC-014 | Tester A13, A14 | Supported. |
| AC-015 | Tester J04 | Supported. |
| AC-017 | Tester A23, A24; boxes and images both use `page.rotation` | Supported. The outline request's PDF frame is the design's recorded risk. |
| AC-018 | Tester J12 | Finding F-001: a verdict that keeps failing its `joins` check is applied in a way that drops text silently, not skipped and listed. |
| AC-019 | Tester EE 9; Reviewer search of shipped files | Supported. |
| AC-020 | Tester J01, J05, A04 | Supported. |
| AC-021 | Tester J01, J05 | Supported. |
| AC-022 | Tester J01–J04, J11 | Findings F-001 and F-002. |
| AC-024 | Tester J07–J09 | Supported. |
| AC-025 | Tester J10 | Supported. |
| AC-026 | Tester A01–A03 | Supported as the scope words it (references, used once, nothing added). See the `verdict_joins` limitation. |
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
| AC-052 | Tester X03, T14, B01, A26, X01; Reviewer reproducer | Supported for runs. Limitation: `estimate()` after the extraction pause can include steps the next run will not reach. |
| AC-053 | Tester A26; every request goes through `LedgerModel` and `SpendGuard.reserve` | Supported. |
| AC-054 | Tester A16, rerun test; chain fingerprints cover the effective verdict | Supported. |
| AC-056 | Tester A22 | Supported. |
| AC-057 | Tester A17, A18; atomic answer and document writes | Supported. |
| AC-058 | Tester A17; `_run_all` re-raises, errors map to `FAILED` | Supported. |
| AC-059 | Tester H01–H03; Reviewer subagent's escaping check | Supported. |
| AC-064 | Tester Scenario Budget | Supported for the cases it names. F-001 and F-002 need tests with their corrections. |
| AC-065 | Reviewer `gh api` ruleset check; `ci.yml` unchanged | Supported. Settles Tester's dependency. |
| AC-066 | Tester EE 7 (macOS) | Gap: no Linux or Windows run yet (see **Questions, Limitations, and Later Dependencies**). |
| AC-067 | Tester EE 7, EE 8 | Supported. |
| AC-068 | `pyproject.toml` description | Supported for the package description. README: permitted dependency on Documenter. |
| AC-069 | `.release-please-manifest.json` at `0.4.0`, release-please files unchanged | Supported for release readiness. The release itself follows sign-off and merge, as the scope says. |
| AC-070 | none | Permitted dependency on Documenter. |
| AC-071 | Reviewer regeneration check | Supported for the generated pages. Guides: permitted dependency on Documenter. |
| AC-072 | none | Permitted dependency on Documenter. |
| AC-073 | none | Permitted dependency on Documenter. |
| AC-074 | none | Permitted dependency on Documenter. |
| AC-075 | none | Permitted dependency on the user's real runs. |
| AC-076 | none | Permitted dependency on the user's real runs. |
| AC-077 | none | Permitted dependency on the user's real runs. |
| AC-078 | Tester J02, J03, J07, A19 | Supported. |
| AC-079 | Tester J01, rerun test | Supported. |
| AC-080 | Tester J02, J06 | Supported, apart from F-001's unrecorded loss. |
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
| AC-096 | Tester EE 9; prompts read | Supported. |
| AC-097 | Tester J13 | Supported. |

Developer's claims in the plan match the code inspected. No compatibility code
the contract did not ask for was found (search of added lines in `src/` for
legacy, compatibility, deprecation, migration and alias code).

## Checks and Results

All commands ran from `/Users/tzz/Projects/private/idi/pydelity` on 2026-12-01
at `b3070c5`, macOS arm64, `.venv` CPython 3.13. They are Reviewer diagnostics
and do not replace Tester's formal evidence.

- `node .standards/bin/check.mjs`: passed (exit 0).
- `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 359 passed,
  exit 0. Its 70 warnings are PyMuPDF's SWIG `DeprecationWarning`s and the
  expected `missing_page_files` warnings of the narrowed-pages tests.
- `.venv/bin/pytest -p no:cacheprovider -q --doctest-modules src`: 46 passed, 1
  skipped.
- `.venv/bin/ruff check`, `ruff format --check`, `ty check` and `interrogate`
  on `scripts src tests`: all pass (interrogate 100%).
- Reference pages: `git archive HEAD` into `$TMPDIR/refcheck`, then
  `python scripts/generate_reference_docs.py` and `prettier --write` on
  `docs/src/content/docs/reference/*.md` (Prettier 3.3.3; the pinned 3.10.1
  hook could not run because the sandbox blocks prek's cache): no difference
  from `HEAD`.
- `gh api repos/IDinsight/pydelity/rules/branches/main` (outside the sandbox,
  which failed TLS): the `main` ruleset requires "Lint and test" and "TruffleHog
  secret scan". `ci.yml`'s `gate` job carries the name "Lint and test" and needs
  the 3.13, 3.14 and wheel jobs. `.github/` has no change in the range.
- `gh api .../commits/af82b79/check-runs` and `.../b3070c5/check-runs`: no check
  runs. `ci.yml` runs only on pull requests to `main` and pushes to `main`.
- Search of every shipped file changed in the range (`src`, `examples`, `docs`,
  `scripts`, `pyproject.toml`) for workflow IDs, cycle and role words,
  KGForEdGlobal, dates, numbered steps and domain words: no match.
- OpenAI request coverage: the tests send the joiner and translation's
  translator and simplifier to the OpenAI stand-in, and the wheel smoke test
  sends the outliner with its upload, the simplifier and translation's batches.
  No test sends the arbiter or a verifier to OpenAI. `$TMPDIR/oai_schema.py`
  runs PydanticAI's `OpenAIJsonSchemaTransformer` over every new answer and
  verdict type: all strict-compatible. Every agent gets its output mode from
  `providers.factory.structured_output`.
- `$TMPDIR/rv-mine/test_join_text.py` (scratch pytest file importing the
  repository's fixtures, run from `$TMPDIR/rv-mine`): two runs of every step
  against the stand-in. Results are under F-001 and F-002.
- `$TMPDIR/rv-mine/test_scratch_estimate.py`: the `estimate()` case under the
  limitations below.
- Subagent scratch reproducers (`/tmp/claude-501/rev/t1.py`–`t5.py`,
  `$TMPDIR/rv/report_inject.py` and others): read where a conclusion below rests
  on them. The report-injection check found every PDF or model string escaped.

## Findings

### F-001 — A kept verdict's `repeat` text join deletes the later page's text

`Severity`: `P2` `Status`: `OPEN` `Owner`: `DEVELOPER` `FailureType`:
`IMPLEMENTATION`

- **Reference:** `src/pydelity/assembling/chains.py` (`da6f08f10a155b0f`),
  `_join` lines 941–942 (`how == "repeat"` returns the earlier text alone),
  reached from `ChainContext.joins` line 1870, which copies a
  `continue_text`/`continue_entry` piece's `text_join` as is; `apply_verdict`
  (line 2202) does not treat it as a value it cannot apply. `AC-012`, `AC-018`,
  `AC-022`, `AC-080`; design Decision 4 ("A verdict value code cannot apply is
  skipped and listed as a `verdict_not_applied` review issue").
- **Failure case:** `TextJoin` allows `repeat` for a piece's `text_join`.
  Page-break verification's `joins` check fails it, and a verdict still failing
  after the retries is kept. Two pages, "The committee met on" and "Tuesday and
  approved the budget.", with a kept `continue_text` verdict whose `text_join`
  is `repeat`, and a chain answer joining both items in one slot.
- **Impact:** `document.json` holds "The committee met on" only. The second
  sentence is gone, with no `left_out` record and no assembly issue, and the
  atom check passes because it counts references, not text. The scope allows a
  piece to leave only "as a recorded repeat that a verdict names".
- **Evidence:** `$TMPDIR/rv-mine/test_join_text.py::test_repeat_text_join`, a
  full `pydelity.run` against the stand-in: the break file's checks fail
  `joins`; `document.units` is `[("u-p0000-001", "The committee met on")]`;
  `left_out` is empty; `document.issues` is empty. The subagent's direct
  reproducer `/tmp/claude-501/rev/t1.py` gives the same.
- **Smallest correction:** a `repeat` text join on a `continue_text` or
  `continue_entry` piece is a verdict value code cannot apply. Skip it, keep
  both texts, and list `verdict_not_applied`, as Decision 4 does for the other
  values it names. Tester adds the case.

### F-002 — Joining code across a break removes the later page's first indentation

`Severity`: `P2` `Status`: `OPEN` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design `.standards/docs/specs/<id>.md`
  (`25b312a5ef078cbf`), **Joining text**: "Whitespace at the join is trimmed on
  both sides". `src/pydelity/assembling/chains.py` line 945
  (`head, tail = earlier.rstrip(), later.lstrip()`) implements it for every
  join, `newline` included. Scope constraint "Assembly never edits text. A piece
  is kept word for word"; `AC-022` ("a newline for code").
- **Failure case:** a `code` item continues on the next page, whose code item
  starts with an indented line. Page extraction keeps code's exact spacing, so
  the page file holds `"        result += item\n    return result"`. The kept
  verdict is `continue_text` with `text_join: "newline"`.
- **Impact:** `document.json` holds

  ```text
  def total(items):
      result = 0
      for item in items:
  result += item
      return result
  ```

  The loop body moves out of the loop, so the code means something else. A
  code block crossing a page in any technical PDF hits this.
- **Evidence:** `$TMPDIR/rv-mine/test_join_text.py::test_code_indentation`, a
  full `pydelity.run` against the stand-in: page 1's file holds the indented
  text and the joined unit's text is as above.
- **Smallest correction:** Architect revises **Joining text** so a join keeps
  the later text's leading spaces and tabs where they are part of the text,
  at least for `newline` joins of code, and states which whitespace a join may
  remove. Developer and Tester then follow it.

## Questions, Limitations, and Later Dependencies

- **Material gap, `AC-066`, owner Tester.** The wheel smoke test has run only on
  macOS (Tester EE 7). Its Linux and Windows runs are CI's `wheel` job, which
  runs only on a pull request to `main` or a push to `main`, and no check run
  exists for this branch. The verification report marks `AC-066` verified on
  the strength of that job. The gate needs the Linux and Windows results.
  Tester records the
  CI result once a pull request runs it, which needs the user to open one (a
  draft is enough). This does not block the routing below and is rechecked on
  resume.
- **Limitation, `AC-052`.** `estimate()` after the extraction pause lists
  assembly and translation for a run that will pause before them, when the only
  missing verdicts are ones page-break verification writes without a request
  (for example, beside an empty page). `run_estimate` counts only verdicts that
  need a request, so `new` is false; `plan_assembly` then raises
  `AssemblyError`, and `_assembly_estimate` (`runner.py` lines 641–644) returns
  `_document_before_verdicts` without checking `pause`. Reproducer
  `$TMPDIR/rv-mine/test_scratch_estimate.py`: a two-page PDF whose second page
  is empty, `translate_to="fr"`; the estimate shows 9 assembly and 6
  translation requests at most, and the next run pauses with no request.
  Not material under the cycle's major-issues bar: it overstates a cost that is
  never spent, only through `estimate()`, and only in that state. In-run
  estimates are right. The fix is to return `[]` in that branch while `pause`
  is on.
- **Limitation, `AC-026` and `AC-022`.** `verdict_joins` follows the design's
  wording, so a model answer that merges the wrong row of a `merge_split_row`,
  puts the later cell before the earlier one, puts the later table's rows first
  in a merged table, or reorders list entries away from a piece's boundary
  passes the checks (subagent reproducers `/tmp/claude-501/rev/t2.py`–`t4.py`).
  This rests on a model error rather than an established defect, and the
  opt-in verifier exists for such judgments. Architect may tighten the check
  while revising **Joining text**.
- **Limitation, `AC-041`.** The pause before translation follows the design's
  criterion (a joiner, arbiter or outliner request). A verifier turned on later
  whose correction changes a join does not pause the run before translation.
  The translation then covers the corrected text, so the output is right.
- **Limitation, cost.** A text already in the target language is copied as its
  translation (`AC-039`) but still goes to translation's simplifier for a plain
  version, although assembly already made one for the same text. This follows
  Decision 10 and costs extra on documents mostly in the target language.
- **Limitation, OpenAI coverage.** No test sends the arbiter or a verifier to
  OpenAI. Their output types transform cleanly for OpenAI's strict mode and use
  the same agent factory as the requests that are tested, so this does not
  prevent assessing the gate.
- **Permitted later dependencies.** `AC-068` README, `AC-070`, `AC-071` guides,
  `AC-072`–`AC-074`: Documenter, with evidence in the documentation record.
  `AC-075`–`AC-077`: the user's real runs, reviewed and accepted.
- No blocking user question.

## Progress and Conclusion

- Inspection of the whole range is complete. F-001 and F-002 are open, and
  `AC-066` has an evidence gap.
- The gate does not pass. F-002 is routed first as an `ARCHITECTURE` failure,
  since its owner comes first and its correction needs Developer and Tester
  reruns. F-001 stays open for Developer: the frame owner may include it in the
  rerun it plans; otherwise Reviewer routes it on resume.
- On resume: reconcile changed inputs; recheck F-002 against the revised design
  and both failure cases above; recheck F-001; check Tester's `AC-066` Linux and
  Windows evidence; rerun the checks above.
- Summary: assembly and translation are close. Two text-joining bugs make
  `document.json` wrong. A verdict that page-break verification could not fix
  can make assembly drop a sentence without a trace (Developer), and a code
  block that crosses a page loses the indentation of its first continued line,
  because the design trims spaces at every join (Architect first, then
  Developer and Tester). Everything else checked holds: reuse, spend control,
  pauses, the verifiers, translation, the report and the settings. Still
  unvalidated: Linux and Windows installs, the docs, and the real runs.
