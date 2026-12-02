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
  `BROWNFIELD`. Recovery is active with frame 1 (the eleventh user rework, from
  `REVIEWING_FINAL`, owner Scoper, `ResumeAt: REVIEWING_FINAL`,
  `RerunThrough: DOCUMENTING`). This review is a rerun state on that frame's
  route, entered by Tester's `FORWARD` handoff. Outstanding obligations are
  inactive.
- **Third re-review inputs (current).** Scope `.standards/docs/scope/<id>.md`
  `96be954a588230a2` (adds `AC-098` to `AC-102`, widens the non-goals for them
  and replaces the assumption on unmeasured assembly requests; no other
  condition changed), design `.standards/docs/specs/<id>.md`
  `239d3a5416481a2c` (decisions 21 and 22, **Page files**, **Cost estimate**,
  build steps 11 and 12, risks, criteria for `AC-098` to `AC-100` and
  `AC-102`), plan `.standards/docs/development/<id>.md` `15c5e4aee6ed6b97`
  (`COMPLETE`, DEV-015 and DEV-016 `DONE`), verification report
  `.standards/docs/verification/<id>.md` `e0b10278920185ab` (`COMPLETE`,
  `FULL`, third reverification), context `.standards/CONTEXT.md`
  `9556cdc82e3ca38a` (unchanged). The documentation record `5490a56bc2560fe5`
  and the final review `d6a33a420ceffa5e` (`IN_PROGRESS`, its L4, L6 and L7)
  were read for context only.
- Re-review range: `d6f88d4` (this report's last commit; its source equals
  `b50aa19`) to `b459d04` on `tz6/step4`, equal to `origin/tz6/step4`. Clean
  working tree apart from this report. Commits: `18ed378` (Documenter: README,
  guides, `artifacts/next_cycle_inputs.md` and one docstring in
  `config/schemas.py`), `ed4cd21` (final review), `2ec8bd3` (scope), `f146aa3`
  (design), `e46a527` (estimate), `2f35ab8` (figure description language),
  `b459d04` (tests and verification report). Changed source:
  `costs/budget.py` `3d3f57c8b4859f33`, `pipeline/runner.py`
  `4c5f618345d4b827`, `assembling/assembly.py` `7a0233b5620ebed2` (docstring),
  `assembling/chains.py` `9442851fc8635d57` (`_figure`),
  `assembling/schemas.py` `842054bddf743104` (docstring),
  `extracting/schemas.py` `f12205ede7deaccb`, `extracting/prompts.py`
  `5f1b0561915d47d1`, `extracting/validators.py` `7e982e931baa7847`,
  `extracting/extraction.py` `821649afe8ad47da`, `config/schemas.py`
  `8b632d33bb83e888` (docstring). Generated reference pages changed:
  `cost-jsonl.md`, `page-json.md`, `document-json.md`, `extraction-checks.md`
  and `configuration.md`. Tests: `git diff d6f88d4 HEAD -- tests`
  `cb1cf873c94e5ae3` (seven files, all in `b459d04`). `scripts/`,
  `pyproject.toml`, `uv.lock`, `examples/` and `.github/` are unchanged.
- Unchanged code read for the rework: translation's `_in_language`, both
  report views of a figure (`report/html.py`), `_has_text` and `_item_text` in
  `extracting/validators.py`, `extract_page` and `verify_page` (both build
  their rules with `_rules`), `chain_request_sizes_before_verdicts`,
  `_planned_estimate`, and the translation estimate's use of
  `TYPICAL_PLAIN_OUTPUT_TOKENS`.
- The six folders in `pydelity-output/real-0.5.0/default/` (git-ignored, the
  2026-12-01 default runs, `pause` off in each `run.json`) were read for
  `AC-100`.
- Earlier passes (history): second re-review `b3070c5` to `b50aa19` (design
  `e5b446842a7ac12e`, plan `58147d4a05d17ddd`, verification
  `f2ba3c2c33304398`); first review `6875199` (`main`, tag `v0.4.0`) to
  `b3070c5`, which inspected every changed source file with five read-only
  subagents. Code outside this range is unchanged, so those conclusions hold
  apart from the rows updated below.
- Current acceptance set: `AC-001`–`AC-015`, `AC-017`–`AC-022`,
  `AC-024`–`AC-028`, `AC-030`, `AC-031`, `AC-039`–`AC-054`,
  `AC-056`–`AC-059`, `AC-064`–`AC-082`, `AC-085`, `AC-087`, `AC-089`,
  `AC-091`–`AC-102`. The retired IDs the scope lists are historical only.
- Excluded: the README, guides and `artifacts/next_cycle_inputs.md` content
  that `AC-068`, `AC-070`–`AC-074`, `AC-101` and `AC-102` leave to Documenter,
  and the real runs of `AC-075`–`AC-077`.
- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist).
- Session: this conversation began with the Reviewer invocation and holds no
  authoring history. The client gives no session metadata, so freshness is not
  machine-certified. This review ran on Claude Opus 5.5; the authoring models
  are unknown, so whether it is a different model of equal or higher capability
  is unknown.

## Contract and Evidence Assessment

"Tester" means the verification report's evidence (its scenario IDs and EE
numbers). "Reviewer" means a Reviewer diagnostic or inspection under **Checks
and Results**. Rows the eleventh rework did not touch keep the earlier
disposition: their code and tests are unchanged and the full suite passes at
`b459d04`.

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
| AC-019 | Tester EE 9; Reviewer search of shipped files, all three ranges | Supported. The rework's added lines in `src/`, `tests/` and the reference pages hold no workflow IDs, dates or process notes. |
| AC-020 | Tester J01, J05, A04 | Supported. |
| AC-021 | Tester J01, J05 | Supported. |
| AC-022 | Tester J01–J04, J11, J14, J15 (control EE 11); Reviewer recheck of F-002 with spaces, tabs and leading blank lines | Supported. F-001 and F-002 resolved. |
| AC-024 | Tester J07–J09 | Supported. |
| AC-025 | Tester J10 | Supported. |
| AC-026 | Tester A01–A03, J03, J16–J19 (control EE 11); Reviewer rerun of the first review's merged-row reproducers | Supported. `verdict_joins` sends back the wrong merged row, a later cell first, and rows on the wrong side. See the list-entry limitation. |
| AC-027 | Tester A04, A05, H02 | Supported. |
| AC-028 | Tester A06, J02 | Supported. |
| AC-030 | Tester A07 | Supported. |
| AC-031 | Tester J13; `section_paths` read by Reviewer | Supported. |
| AC-039 | Tester T02; `_in_language` | Supported. A figure description now carries its own language, so one already in the target language is copied, not sent. |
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
| AC-052 | Tester X03, T14, B01, A26, X01, A29, E1 (control EE 15); Reviewer estimate reruns on the real-run folders | Supported. Before the verdicts, each break's chain is sized and counted as a possible chain; steps the run will not reach stay out. |
| AC-053 | Tester A26; every request goes through `LedgerModel` and `SpendGuard.reserve` | Supported. `SpendGuard` and the maximum still use the profile's `pdf_tokens_per_page`. |
| AC-054 | Tester A16, rerun test; chain fingerprints cover the effective verdict | Supported. |
| AC-056 | Tester A22 | Supported. |
| AC-057 | Tester A17, A18; atomic answer and document writes | Supported. |
| AC-058 | Tester A17; `_run_all` re-raises, errors map to `FAILED` | Supported. |
| AC-059 | Tester H01–H03; Reviewer subagent's escaping check | Supported. |
| AC-064 | Tester Scenario Budget, with the user's three targeted increases (the third for E4 only) | Supported. E1–E4 cover the rework within the approved budget. |
| AC-065 | Tester EE 14, EE 17; `ci.yml` unchanged | Supported. |
| AC-066 | Tester EE 14 (macOS at `2f35ab8`); EE 13 and CI run `46762502380` on `b50aa19` for Linux and Windows, reused | Supported. See the `AC-066` limitation on the reuse. |
| AC-067 | Tester EE 14 | Supported. |
| AC-068 | `pyproject.toml` description | Supported for the package description. README: permitted dependency on Documenter. |
| AC-069 | `.release-please-manifest.json` at `0.4.0`, release-please files unchanged | Supported for release readiness. The release itself follows sign-off and merge, as the scope says. |
| AC-070 | none | Permitted dependency on Documenter. |
| AC-071 | Tester EE 14; Reviewer regeneration check at `b459d04` | Supported for the generated pages. Guides: permitted dependency on Documenter. |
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
| AC-096 | Tester EE 9, EE 18; prompts read, the new sentences on a figure's two languages included | Supported. They name no language and no particular mark. |
| AC-097 | Tester J13 | Supported. |
| AC-098 | Tester E2, E3, E4, the generic check-retry test (controls EE 15); Reviewer read of the four extraction files, `_figure` and both report views | Supported. The answer and page file require `description_language`; `_standard_form` stores a valid tag in standard form and an invalid one as given; `check_languages` fails an invalid one, naming the item; `_figure` gives the description that tag and the printed text the item's. A page file whose figure lacks the field is extracted again; one with no figure is reused, as decision 21 says. |
| AC-099 | Tester E4 (controls EE 15); Reviewer read of `_in_language` | Supported. Translation compares each `Text`'s own language, so an Arabic description of an English logo goes to the translator and gets a translation and a plain version, and the printed text is copied. |
| AC-100 | Tester EE 16, E1; Reviewer reruns on copies of the six folders (Checks) | Supported. Expected assembly cost $1.904975 before page files exist and $1.431096 once page files and verdicts exist, both within $0.78–$2.33 of the $1.545433 spent. `max_usd` and `requests_max` equal the rules before the change for every folder in both forms. |
| AC-101 | none | Permitted dependency on Documenter. The design records no code change for these statements. |
| AC-102 | Tester EE 14; Reviewer regeneration check and read of the four pages | Supported for the generated pages: `page-json.md` (both figure models), `document-json.md` (`UnitFigure`), `extraction-checks.md` (`languages`) and `cost-jsonl.md` (the new constants). Guides: permitted dependency on Documenter. |

The revised scope and design match the user's eleventh rework: the figure
description's language (decision 21) and an assembly estimate built on measured
sizes, with an unchanged maximum (decision 22). Developer's DEV-015 and DEV-016
claims match the code, the single exception being the second total in DEV-015's
self-check, which reads $1.433096 where its per-PDF figures add up to $1.431096
(Tester EE 16 noted the same). Tester's E1–E4 observe the required outcomes, not
only the code paths: E3 asserts the warning, the single new extractor request
and the untouched figure-less page file; E4 asserts the stored tag, both
`document.json` languages, the translator's only text and the description's
translation and plain version. Each fails under its negative control (EE 15).
No compatibility code the contract did not ask for was found: an old page file
with a figure fails to load and is extracted again, with no migration or
fallback, and a figure-less one is reused because it holds nothing the new rule
asks for. Documenter's docstring change in `config/schemas.py` (assembly also
needs every page file) matches `_assembly_pages`.

## Checks and Results

Third re-review, 2026-12-02, from `/Users/tzz/Projects/private/idi/pydelity` at
`b459d04`, macOS arm64, `.venv` CPython 3.13 (its editable install links each
module to `src/`, checked). Reviewer diagnostics; they do not replace Tester's
formal evidence. They supersede the earlier runs of the same commands.

- `node .standards/bin/check.mjs` at the start: five problems, all in this
  report (`COMPLETE` without `AC-098` to `AC-102`), which this re-review
  reconciles. Rerun before the handoff: see **Progress and Conclusion**.
- `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 369 passed,
  exit 0. The 70 warnings are PyMuPDF's SWIG `DeprecationWarning`s and the
  expected `missing_page_files` warnings.
- `.venv/bin/pytest -p no:cacheprovider -q --doctest-modules src`: 51 passed, 1
  skipped, exit 0.
- `.venv/bin/ruff check`, `ruff format --check` (124 files), `ty check` and
  `interrogate` (100%) on `scripts src tests`: all pass.
- Reference pages: `git archive HEAD` into `$TMPDIR/rv11/refcheck`,
  `scripts/generate_reference_docs.py` there, then the pinned Prettier 3.10.1
  from prek's cache on its reference pages: no difference from `HEAD`. The only
  extra entry in the working tree is the untracked `reference/.claude` folder
  from editor tooling.
- `$TMPDIR/rv11/scripts/est.py`, run with no API key set and no request made:
  it copies each of the six real-run folders and calls `pydelity.aestimate`
  with the run's PDF, default settings and `pause=False`. Form A keeps only
  `pdf_facts.json` and `pdf_survey.json`; form B keeps everything except
  `assembly/`, `document.json` and the report. Each run printed the
  `pydelity.__file__` it used. Spend in the folders' `cost.jsonl` assembly
  lines: $1.545433.
  - Form A at `b459d04`: assembly expected $1.904975 (slides 0.708, CAPS 0.418,
    W-9 0.410, Arabic 0.162, Chinese 0.124, gazette 0.083). At `beef245` (a
    `git archive` copy on `PYTHONPATH`): $7.762356. `max_usd` and
    `requests_max` are equal for every folder.
  - Form B at `e46a527` (`git diff e46a527 2f35ab8` is empty for `costs/`,
    `pipeline/`, `assembling/assembly.py` and `api.py`): $1.431096 (0.275,
    0.432, 0.432, 0.108, 0.102, 0.082). At `beef245`: $3.560856. `max_usd` and
    `requests_max` are equal for every folder.
  - Form B at `b459d04`: $1.941015. Four folders' page files hold figures
    without `description_language`, so the estimate treats those pages as
    extracted again and their assembly as before the verdicts; the CAPS and W-9
    folders, whose page files load, give the same figures as at `e46a527`.
    This matches decision 21's consequence and Tester's EE 16.
- `gh pr list --head tz6/step4 --state all` and `gh run list --branch
  tz6/step4` (outside the sandbox, whose proxy fails TLS for `gh`): pull
  request 30 is closed at `b50aa19`; the newest CI runs are on `b50aa19`, all
  successful. No CI run exists for `2f35ab8` or `b459d04`.
- Inspection: `Figure(` is built only in `extracting/extraction.py` and
  `UnitFigure(` only in `chains.py`, both setting the description's language
  from the new field. `_has_text` counts a figure's printed text, not its
  description, so a figure with no printed text keeps `language: null` without
  failing the check, as the new prompt sentence says. The document view of the
  report puts the description's own `lang` on it; the page view sets none on a
  figure.
- Earlier checks still applicable: the `gh api` ruleset check (`.github/`
  unchanged), the OpenAI strict-schema transform (the one changed answer type
  gains a required string), the report-escaping check (no escaping code
  changed), and the F-001, F-002, estimate and merged-row reruns of the second
  re-review (that code is unchanged).

## Findings

**No material findings** in the eleventh rework. The two earlier findings stay
resolved.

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
  `repeat_join_applied` and `prompt_shows_repeat` controls fail it. The
  eleventh rework does not touch this code.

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
  `newline` join, slot separators included, as the design says. The eleventh
  rework does not touch this code.

## Questions, Limitations, and Later Dependencies

- **Limitation, `AC-066`.** No CI run covers `2f35ab8`'s source: pull request
  30 is closed at `b50aa19`, and CI runs only on pull requests to `main`. Linux
  and Windows rest on CI run `46762502380`. The reuse holds: since `b50aa19`
  the source changes a page-file field, its check, its copy in standard form, a
  figure's language in `document.json`, and the estimate's arithmetic, with no
  file, path, encoding, process or platform code, and the wheel smoke test
  passes 13 of 13 on macOS at `2f35ab8` (Tester EE 14). The next pull request's
  CI runs all three systems on the current source.
- **Limitation, `AC-100` once page files exist.** The 2026-12-01 page files
  that hold figures lack `description_language`, so the second form was
  checked at `e46a527`, whose estimate code equals the current code, and by
  Tester on patched copies ($1.431100). The new real runs can have different
  chains, as the design's risks say. The expected cost leaves out Anthropic's
  cache writes, also recorded there.
- **Limitation, scope assumptions.** The scope's assumptions say no page file
  made before is reused and give 32 breaks. Decision 21 reuses page files with
  no figure, which changes no output, and the six runs have 29 breaks (35 pages
  across six PDFs), as decision 22 says. Neither changes an acceptance
  condition or the code; Documenter's `artifacts/next_cycle_inputs.md` entry
  should follow the design.
- **Limitation, internal docstrings.** The module docstring of
  `pipeline/runner.py` and `run_estimate`'s docstring still say assembly is
  estimated as "one chain across each break's two pages" without saying that
  the expected cost counts each at a quarter. True as far as it goes, private
  to the package, and absent from the generated reference pages, so not
  material.
- **Limitation, `AC-026` and `AC-022`.** `merge_split_row` answers meet the
  three merged-row rules. A model answer that moves list entries away from a
  `continue_entry` or `new_entry` boundary while keeping the two ends in place
  still passes (`/tmp/claude-501/rev/t4.py`). The design records this as a risk
  with the verifier as the guard. It rests on a model error, not an established
  defect.
- **Limitation, references with leading zeros.** `ChainContext.parse` reads
  `p0000-001/r02/c1` as row 2, cell 1, but `joins` is keyed by the canonical
  `p0000-001/r2/c1`. A merged cell written with such a reference and given a
  separator gets the separator instead of its cell join, for example
  "inter- national" for "international" (`t2.py`). Not material: no text is
  lost, and it needs the model to rewrite a reference it is shown and also give
  a separator, which no answer has been seen to do.
- **Limitation, saved answers after the reworks.** Assembly's
  `PROMPT_VERSION` stays 1 by the user's choice, so an output folder from an
  earlier build reuses its saved answers and `document.json`; the design's
  risks say to run such a folder again with `overwrite` on. Per the user's
  rules this is not a compatibility gap.
- **Limitation, `AC-041`.** The pause before translation follows the design's
  criterion (a joiner, arbiter or outliner request). A verifier turned on later
  whose correction changes a join does not pause the run before translation.
  The translation then covers the corrected text, so the output is right.
- **Limitation, cost.** A text already in the target language is copied as its
  translation (`AC-039`) but still goes to translation's simplifier for a plain
  version. This follows decision 10, and `AC-101` has Documenter state it.
- **Limitation, OpenAI coverage.** No test sends the arbiter or a verifier to
  OpenAI. Their output types transform cleanly for OpenAI's strict mode and use
  the same agent factory as the requests that are tested, so this does not
  prevent assessing the gate.
- **Permitted later dependencies.** Documenter: `AC-068` README, `AC-070`,
  `AC-071` guides, `AC-072`–`AC-074`, `AC-101`, and `AC-102`'s guides (how
  translation decides on a description and how assembly's estimate counts
  before and after the verdicts), with evidence in the documentation record.
  User: `AC-075`–`AC-077` real runs, reviewed and accepted; the runs are made
  again because the old page files with figures no longer load. `AC-069`: the
  release after sign-off and merge.
- No blocking user question.

## Progress and Conclusion

- Third re-review complete. Inputs changed only as the eleventh user rework
  planned: the scope's five new conditions, the design's decisions 21 and 22,
  ten source files (three of them docstrings only), four generated reference
  pages, seven test files and the plan and verification records. Each change
  was checked against its criterion, its unchanged callers and the real-run
  folders, and the full suite passes. Earlier conclusions hold where the code is
  unchanged.
- The implementation review gate passes: no open finding or material gap, every
  current AC is supported or a permitted later dependency with its owner, and
  no question or obligation owned by this review remains. Inputs were rechecked
  against `b459d04` and a clean working tree just before this conclusion, and
  `check` reports no problem.
- Next: Documenter, as the last rerun state of recovery frame 1
  (`RerunThrough: DOCUMENTING`), for `AC-101`, `AC-102`'s guides and any other
  documentation the rework affects; the frame then returns to final review. The
  real runs remain for the user.
- Summary: the implementation can move on to documentation. A figure's
  description now carries its own language, so an Arabic description of an
  English logo is translated into English instead of being copied. Assembly's
  expected cost now comes close to what the real runs spent: about $1.90 before
  page files exist and $1.43 after, against $1.55 spent, where it used to say
  $7.76. The highest possible cost is unchanged. Still unvalidated: the
  Linux and Windows install checks on the newest code (next pull request's CI),
  the guides, and new real runs with real models.
