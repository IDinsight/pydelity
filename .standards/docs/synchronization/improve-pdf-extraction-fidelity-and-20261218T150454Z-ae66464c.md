<!-- STANDARDS
Artifact: SYNCHRONIZATION
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Synchronization Record

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c`
`Status`: `COMPLETE` `User Style`: `NONE`

## Assessed Inputs

- On `tz6/evals`, the Auditor's [baseline](../../CONTEXT.md) is `66d4bf6`, also
  the parent of the first cycle commit `59e023e`. Through
  `d0ab26c47a7ae06ae9ee492cffa35606a3d4e2eb` the comparison covers 180 paths,
  additions and modifications only. Entry index and working tree were clean,
  including untracked paths. After the reviewed `455d0c2` only the final report
  and handoff changed. Exclude this record and subsequent legal coordination
  from deliverable comparisons.
- Brownfield `STANDARD`, `FULL_DELIVERABLE`. Forward from final review. No
  recovery frame, outstanding obligation, baseline reconciliation, pending
  cadence or blocker. [State](../../STATE.md) governs routing. Entry SHA-256
  prefix `aee582f17a908525`. Project references loaded — `NONE`.
- Same cycle and matching artifact types, paths and review kinds. SHA-256
  prefixes identify [context](../../CONTEXT.md) `3ca8d32462a98cf7`,
  [scope](../scope/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md)
  `3b46a2b06efc5746`,
  [design](../specs/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md)
  `aa5ba83f3892c6d4`,
  [plan](../development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md)
  `0d0c0ef45f665a14`,
  [verification](../verification/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md)
  `984e1bc7ac4a7e47`,
  [implementation review](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md)
  `0d97fa987bf480e2`,
  [documentation](../documentation/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md)
  `3264898880740f90` and
  [final review](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md)
  `49ccccc06d027967`.
- Git trees for `src`, `tests`, `scripts`, `docs` and `examples` are `bc594b09`,
  `1b3ccd82`, `830af1e5`, `6d68ef25` and `1cc33fdd`. SHA-256 prefixes for
  `pyproject.toml`, `uv.lock` and `docs/pnpm-lock.yaml` are `b1e10d4510b12dbf`,
  `deeeb0fdfe09fab4` and `d0705fe448fac921`.
- In the order above, the eight records match `59e023e`, `73d231d`, `b7dd305`,
  `bd4bad7`, `4e66536`, `c08dbeb`, `455d0c2` and `d0ab26c`. The committed
  snapshots preserve the changes assessed before each handoff. The two earlier
  recovery returns closed at full testing and documentation. The Auditor's
  original observations still describe the baseline. Planned dependency and
  behavior changes are accounted for below.
- The issue catalogues, maintenance notes, backlog and two comparison summaries
  match final review **Assessed Inputs and Scope**. Personal styles and badges
  have no bearing on program behavior. `AGENTS.md` and `CLAUDE.md` retain the
  managed instructions. CI, `justfile`, Python selection, test isolation, mock
  providers, PDF fixtures, site settings and site lock remain unchanged from
  baseline. Assume one writer and stable files within a call, with fresh checks
  between calls.

## Completion and Evidence References

The design's **Acceptance Coverage**, 19 technical groups and 14 **Offline cases
for saved answers** align with the 35 current scope IDs. No IDs were retired.
Read the references below with Tester's **Acceptance Evidence** and **Execution
Evidence**, implementation review through **Acceptance on this return**, and
final review **Current criteria**, **Checks spanning several criteria** and
**Return checks at `455d0c2`**.

- **AC-001, AC-002.** The nine open issues map to the Auditor's observations and
  design **From source to request**, **Risks and Follow-up** and
  **Alternatives**. The traces separate missing inputs and reproducible losses
  from variable model readings. No postponed work is required.
- **AC-003, AC-004, AC-005.** Batches 1, 3, 4 and 14, API, CLI, log and report
  checks cover denial, notice, saved selection and isolation. Implementation
  review narrows Tester’s wording about changes since `481c79e`. The reader,
  budget and summaries also changed. DEV-088 and 296 reader comparisons cover
  the shared lookup. In `pipeline/current.py`, `bind` and `_page_result` still
  require PDF identity and matching page permission independently of shared
  survey data.
- **AC-006, AC-007.** Retain the authorized index 0 check at `d478016` and
  earlier comparison at `24617c7` only within their grants. The six rendering
  and four integration and permission cases at `481c79e` support geometry,
  attachment order, binding and isolation. Their tests and the corresponding
  extraction, replay, rendering, overlay, schema and model attachment modules
  match today. The later reader change is addressed above. The original PDF can
  still expose content.
- **AC-008, AC-009.** Overlay and reference tests, batch 15, earlier indexes 2
  and 7 and estimates cover the marked and clean views, rotation, overlap,
  invalid references and disabled verification.
- **AC-010, AC-011, AC-012, AC-013.** Batches 7, 8 and 15 and the replay checks
  follow joins, separate answers, states, spans and cut windows through
  projection. Implementation review E ties rows 12 and 13 in different outputs
  to the same source `p0001-002` row 7. All 12 pictures at index 59 have
  separate support.
- **AC-014, AC-015, AC-016, AC-017.** Batches 10, 14, 15 and 17, IMNCI indexes
  55–56 and `get_photo` index 6 cover omitted headings, local ancestry, field
  types, schema authority and repeated records. The later prompt checks cover
  what reaches each reader.
- **AC-018, AC-019, AC-020, AC-021.** Batches 9, 16 and 18, T-1, removal and
  merge tests distinguish 17 states, 60 descriptions, numeric support,
  exclusions and actual gaps. The 30 conflict cases and 27,000 generated
  documents cover the DEV-016 correction in `projecting/support.py`. A discarded
  value's mark cannot mask a gap. Paired publication, reload, issues and HTML
  retain that distinction.
- **AC-022, AC-023, AC-024, AC-025, AC-026.** The locked `pydantic-ai-slim`
  2.82.0 and `genai-prices` 0.4.0 and pricing path still match the assessed
  inputs. Seven steps and reviews on three stand-ins, 3,983 captured requests,
  ledger and pricing tests and batches 5 and 12 cover model choice, tiers,
  overrides, interrupted accounting, zero and unknown amounts. The independent
  calculation below agrees with Tester.
- **AC-027, AC-028, AC-029.** Batches 3, 5, 6, 12 and 13, DEV-083 through
  DEV-091,
  [F-044](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-044)
  and T-2 through T-6 cover survey reservations, spending approval and saved
  answers. Retain the 470 file and proof cases and 239 interrupted runs for the
  unchanged reuse rules, supplemented by the latest restart checks. Producer and
  review eligibility remain separate. New strict failures, exhausted attempts
  and failed corrections have distinct outcomes. Local rebuilding alone sends
  nothing.
- **AC-030, AC-031.** Batches 7, 8, 11 and 16 and the DEV-092 through DEV-095
  checks cover roles, ordering, captions, variants, style and marks. Batches 7
  and 15 together cover
  [F-034](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-034).
  The prompt pass from `036c971` to `62a1478` also includes the approved DEV-016
  correction above. All eight prompt and probe declarations with comments and
  `schema_versions.py` match baseline.
- **AC-032.** The four-document estimates with verification off and on at
  `d478016` and later prompt comparisons at `62a1478` and `c869c91` quantify
  forecast changes against baseline. The earlier 14% to 19% estimate increase
  mostly reflects cache write pricing. Actual cache use and charges can differ.
- **AC-033.** Tester completed full `REVERIFY` with no increment. A 3.14.10
  packaging subprocess lost the import path. The corrected installation passed
  all four package checks. Implementation Reviewer passed 718 selected tests on
  each of macOS Python 3.13.9 and 3.14.10. Tester records 124 doctests passed
  and one skipped on each, plus lint, types, lock and wheel evidence. Final
  Reviewer repeated the 718 on 3.13.9 after the docstring change.
- **AC-034.** The verification report at `24617c7`, **User decisions** Q1–Q5 and
  **Live runs by the user**, implementation review E and final review resolve
  the earlier dependency. The five approved Opus 5.5 comparisons across three
  folders record selections, verification settings, errors and USD 59.07 in
  historical spend. They establish no accuracy result for later prompts or
  permission for another run.
- **AC-035.** Documenter's **Saved outcome**, W, S, R1–R8 and M1–M12 and final
  return checks cover setup, disclosure, fidelity, cost, reuse, examples and
  reference. M1 supersedes R7. All 30 paths match `cc96898`, `94d29ff` and
  `455d0c2` combined. Final review checked 21 regenerated references, 44 site
  pages and local links. Only the `apropose_schema` docstring changed in source
  after implementation review. The reviewer compared 252 models and found only
  description changes.

The `STEPWISE` plan with `AFTER_IMPLEMENTATION` verification has 95 completed
steps and 242 dependency links. The approved order puts DEV-070 before DEV-002
and DEV-079 before DEV-005. Both 106-entry catalogues match. All 18 batch
assignments agree with Tester, including 50 primary cases plus 27 requested
additions. Prior controls including I-12, duplicates and exclusions stay
separate. The 45 implementation and four final finding dispositions agree with
the corrections and later checks.

For Tester's pending AC-035 quotations and instructions, the guide fixes for
[F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md#F-001)
and
[F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md#F-002)
needed corresponding program fixes. Checked
[F-003](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md#F-003),
[F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md#F-004)
and
[F-045](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#F-045)
against `cli.py`, `pipeline/runner.py`, `costs/budget.py`,
`proposing/domain_schema.py`, the rerun and schema guides, FAQ and Python
reference. Resuming requires overwrite off, including in configuration. The
warnings cover `--yes`. A new proposal needs all pages (`pages=None` in Python).
Back up edits before publication can replace them, even if later work fails. The
program uses a supplied schema file without writing to it.

### Reconciliation checks

From the repository root on macOS, Node 23.10.0 and Python 3.13.9, the following
checks succeeded offline (exit 0).

- `git status --porcelain=v1 --untracked-files=all`, `git log`,
  `git diff -M --name-status 66d4bf6 HEAD`, `git ls-tree -r HEAD`,
  `git rev-parse`, `git show` and `shasum -a 256` confirmed 152 modifications
  and 28 additions. Used Command Line Tools Git after launcher cache warnings.
  All 534 tracked blobs matched before coordination. Source diff
  `47be500..bd4bad7` and test diff `5500f10..HEAD` matched SHA-256 prefixes
  `44016f359b11930d` and `edbce8aea301e73c`.
- `.venv/bin/python -B -c` assertions checked the identities above, provenance,
  cross-references, coverage, findings, dependencies, seven installed versions
  against `uv.lock` and ten PDF hashes against `SOURCES.md`. Documentation
  commits preserved executable Python syntax. Notebook code and example settings
  agree with prior checks. Parsed 40 Python, 15 JSON and 29 YAML blocks without
  running examples.
- The same read-only checks matched four ordinary PDF, run and domain hash sets
  to implementation review E. For Astra ledger `7ecec2d0e234e915`, all 14 rows
  had unknown recorded cost. Subtracting cache reads and writes from input,
  applying the specified short tier and 30-minute rates and rounding each row to
  six decimals reproduced all six step totals and USD 2.189201. No files were
  repriced in place.
- `node .standards/bin/check.mjs` passed at entry and during reconciliation.
  `git diff --check` and `git diff --cached --check` passed.

## Discrepancies and Dispositions

NONE. No new conflict or material evidence gap.
[DOC-002](../documentation/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#DOC-002)
is resolved by the stop warning. The other two Documenter observations remain
open under the requested major-only threshold.

## Limitations and Remaining Work

- [DOC-001](../documentation/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#DOC-001)
  omits `rechecked` and `container_ancestry` from generated introductions.
  Output descriptions and guides cover them. For
  [DOC-003](../documentation/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#DOC-003),
  a missing `current.json` can prompt an ineffective overwrite. M12 and final
  review show the guard stops before sending or replacing anything. The next
  message and schema guide direct users to a fresh folder.
- No new formal suite, recovery, live calls, spending, external link checks,
  Windows or hosted CI runs here. For G-3 the two macOS runs cover the changed
  paths. The install matrix and platform handling are unchanged. Scripted
  evidence establishes handling, with variable readings, ambiguous numbers, cell
  fields and unusual marks still subject to review. Pending ranges can change
  estimates. Work in flight or unsaved can cost again.
- No outstanding dependency, blocking question or correction for another owner.

## Resume and Synchronization Conclusion

Ready for user sign-off. The full Synchronizer gate passed. The assessments
still apply to the assembled deliverable and all 35 current conditions. No
recovery return is due. Follow [state](../../STATE.md) to
`AWAITING_USER_SIGNOFF` and recheck freshness on explicit sign-off. User
acceptance remains pending.
