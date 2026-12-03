<!-- STANDARDS
Artifact: VERIFICATION
Cycle: step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4
-->

# Verification Report

`Cycle`: `step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4`
`Mode`: `REVERIFY` `Status`: `COMPLETE` `User Style`: `tony`
`Assessment Purpose`: `FULL` `Assessment Target`: `NONE`

## Assessed Inputs

- Seventh reverification (recovery frame 2 from final review, owner Scoper, the
  thirteenth user rework, `RerunThrough: DOCUMENTING`, `ResumeAt:
  REVIEWING_FINAL`; frame 1 stays below it), after Developer's `FORWARD`
  handoff, 2026-12-03: scope `8b980978cf9b5239` (adds `AC-114` to `AC-117`; no
  other condition changed), design `df223b83dc3f6175` (decision 26,
  **Defaults**, **Settings**, **Requests**, the stand-in paragraph, criteria for
  `AC-114` to `AC-116`, build step 18, risks, alternatives), plan
  `d15501895b896762` (`COMPLETE`, DEV-022 `DONE`), context `9556cdc82e3ca38a`
  (unchanged). Implementation `5d31512` (HEAD, clean working tree before
  Tester's changes): from `91d6d0c` the source changes only
  `assembling/llm.py`, `config/schemas.py` and `providers/ledger_model.py`
  (`5d31512`, SHA-256 `1c6314fc6c5c1a54` of `git diff 2e642e6 5d31512 -- src
  docs examples`, the identity Developer recorded), the example config files
  and the generated `configuration.md`; Documenter's `c9d436b` changes the
  assembly guide. Tests at `5d31512` are the sixth reverification's
  `09d0a8f4d96afcb5`, committed as `ad4af74`; `scripts/`, `pyproject.toml`,
  `uv.lock` and `.github/` are unchanged from `91d6d0c`. At `5d31512` the suite
  gives 295 passed and 125 failed, the stand-in's replaced contract (EE 30).
  Tests assessed: `5d31512` plus Tester's changes, not committed: `git diff
  5d31512 -- tests` SHA-256 `5da3b72289718212` (`fixtures/mock_providers.py`
  353 lines added and 10 removed, `assembling/test_assembly.py` 303 and 1,
  `assembling/test_reruns.py` 136 and 0). Environment: macOS arm64, Python
  3.13.9 (`.venv`) and 3.14.10 (uv). Inputs rechecked unchanged at the end of
  the pass. The bullets that follow are
  earlier passes' inputs, kept as history.
- Sixth reverification (recovery frame 2 from final review, owner Architect,
  the final review's ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/final-deliverable.md#F-002, `RerunThrough: DOCUMENTING`,
  `ResumeAt: REVIEWING_FINAL`; frame 1 stays below it), after Developer's
  `FORWARD` handoff, 2026-12-03: scope `185776a0136ea409` (unchanged, so the
  acceptance set is unchanged), design `12b5b8db57ac669e` (revised in
  `9c69cfa`: decision 23, **Joining text**, **Checks** `verdict_joins`, the
  `AC-107` criterion, build step 17, risks, alternatives), plan
  `c45c93cd690a5a87` (`COMPLETE`, DEV-021 `DONE`), context `9556cdc82e3ca38a`
  (unchanged), final review `cbefb1329d93a96d` (../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/final-deliverable.md#F-002). Implementation
  `91d6d0c` (HEAD, clean working tree before Tester's changes): from `c5fdd7a`
  the source changes only `assembling/validators.py` and
  `assembling/prompts.py` (`91d6d0c`, SHA-256 `69b8a8136917cd00` of
  `git diff 9c69cfa 91d6d0c -- src docs`, the identity Developer recorded);
  Documenter's `d2435b8` changes the guides, one sentence of prose in
  `scripts/generate_reference_docs.py` and `page-break-checks.md`, and `91d6d0c`
  the generated `assembly-checks.md`. Tests at `91d6d0c` are the fifth
  reverification's `7f1fc8c50599e2e4`, committed as `8030c1d` and unchanged
  since; `pyproject.toml`, `uv.lock`, `.github/` and `examples/` are unchanged
  from `c5fdd7a`. At `91d6d0c` the suite gives 412 passed (EE 26). The bullets
  that follow are earlier passes' inputs, kept as history.
- Fifth reverification (recovery frame 2 from implementation review, owner
  Architect, the fourth re-review's ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-003 and ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-004, `RerunThrough: TESTING`,
  `ResumeAt: REVIEWING_IMPLEMENTATION`; frame 1 stays below it), after
  Developer's `FORWARD` handoff: scope `185776a0136ea409` (unchanged, so the
  acceptance set is unchanged), design `a22c6a45c34ca3d6` (revised in
  `23f3e6c`: decision 23, **Joining text**, **Checks** `verdict_joins`, the
  verdict rules' sentence on label columns, the `AC-107` criterion, build step
  16, risks), plan `c5c2b84e508a45b6` (`COMPLETE`, DEV-020 `DONE`), context
  `9556cdc82e3ca38a` (unchanged), implementation review `f36499d47009a564`
  (../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-003, ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-004 and the limitations the design revision settles).
  Implementation `c5fdd7a` (HEAD, clean working tree before Tester's
  changes): from `1c8caa3` the source changes only `assembling/chains.py`
  (`ChainContext.stands_on`, `_repeated_cells`, `_cell_joins`),
  `assembling/validators.py` (`check_verdict_joins` and its helpers),
  `assembling/prompts.py`, `verifying/prompts.py` and the generated
  `assembly-checks.md` (SHA-256 `f7d4a80e21f5d537` of
  `git diff 1c8caa3 c5fdd7a -- src docs`, the identity Developer recorded).
  Tests at `c5fdd7a` are Tester's `c3073538570f9c36`, committed as
  `8445816`; `scripts/`, `pyproject.toml`, `uv.lock`, `.github/`,
  `examples/`, `costs/` and `pipeline/` are unchanged from `1c8caa3`. At
  `c5fdd7a` the suite gives 397 passed and 3 failed, the three message checks
  DEV-020 lists (EE 22). Tests assessed: `c5fdd7a` plus Tester's changes,
  SHA-256 `7f1fc8c50599e2e4` of `git diff c5fdd7a -- tests`
  (`assembling/test_chains.py` only, 912 lines added, 10 removed), not
  committed. Environment as below. The bullets that follow are earlier passes'
  inputs, kept as history.
- Fourth reverification (recovery frame 1 from synchronization, owner Scoper,
  the twelfth user rework, `RerunThrough: REVIEWING_FINAL`, `ResumeAt:
  SYNCHRONIZING`), after Developer's `FORWARD` handoff: scope
  `185776a0136ea409` (adds `AC-103`, `AC-104`, `AC-106`–`AC-108` and
  `AC-110`–`AC-113`, retires `AC-105` and `AC-109`; the other conditions'
  edits add references only), design `b84040d0d2aa8d44` (decisions 23–25,
  build steps 13–15), plan `e4b2290b00c7e05d` (`COMPLETE`, DEV-017 to DEV-019
  `DONE`), context `9556cdc82e3ca38a` (unchanged). Implementation `1c8caa3`
  (HEAD, clean working tree before Tester's changes): from `64211ab` (the
  design commit) the source changes only `assembling/chains.py`, `prompts.py`,
  `schemas.py` and `validators.py`, `extracting/extraction.py`, `prompts.py`,
  `schemas.py`, `text_layer.py` and `validators.py`, `report/html.py`,
  `review.py`, and `verifying/prompts.py`, `schemas.py` and `validators.py`,
  plus eight generated reference pages. `tests/`, `scripts/`,
  `pyproject.toml`, `uv.lock`, `.github/` and `examples/` are unchanged from
  `64211ab`, and `costs/`, `pipeline/`, `translating/`,
  `assembling/assembly.py` and `assembling/llm.py` from `2f35ab8`. At
  `1c8caa3` the committed tests give 253 passed, 104 failed and 12 errors, the
  116 the handoff lists (EE 19). Tests assessed: `1c8caa3` plus Tester's
  changes, SHA-256 `c3073538570f9c36` of `git diff 1c8caa3 -- tests` (11
  files, 1,517 lines added, 13 removed), not committed. The bullets that
  follow are earlier passes' inputs, kept as history.
- Third reverification (recovery frame 1 from final review, owner Scoper, the
  eleventh user rework, `RerunThrough: DOCUMENTING`, `ResumeAt:
  REVIEWING_FINAL`), after Developer's `FORWARD` handoff: scope
  `96be954a588230a2` (adds `AC-098` to `AC-102`; no other condition changed
  meaning), design `239d3a5416481a2c` (decisions 21 and 22, **Page files**,
  **Cost estimate**, build steps 11 and 12, criteria for `AC-098`, `AC-099`,
  `AC-100`, `AC-102`), plan `15c5e4aee6ed6b97` (`COMPLETE`, DEV-015 and
  DEV-016 `DONE`), context `9556cdc82e3ca38a` (unchanged). Implementation
  `2f35ab8` (HEAD, clean working tree): from `beef245` the source changes only
  `extracting/schemas.py`, `prompts.py`, `validators.py`, `extraction.py`,
  `assembling/chains.py` (`_figure`), `costs/budget.py`, `pipeline/runner.py`
  (`_assembly_before_verdicts`, `_planned_estimate`), and docstrings in
  `assembling/assembly.py`, `assembling/schemas.py` and `config/schemas.py`;
  Documenter's `18ed378` and the docs in `e46a527` and `2f35ab8` change the
  README, guides and generated reference pages. `tests/`, `scripts/`,
  `pyproject.toml`, `uv.lock`, `.github/` and `examples/` are unchanged from
  `beef245`. At `2f35ab8` the suite gives 346 passed and 20 failed, every
  failure a test whose figure has no `description_language` (the replaced
  contract the handoff names). The real-run folders in
  `pydelity-output/real-0.5.0/default/` (git-ignored) are read for `AC-100`.
  The bullets that follow are earlier passes' inputs, kept as history.
- Second reverification (recovery frame 1 from implementation review, owner
  Architect, `RerunThrough: TESTING`, `ResumeAt: REVIEWING_IMPLEMENTATION`):
  scope `41773f28d32f413a` (unchanged, so the acceptance set is unchanged),
  design `e5b446842a7ac12e` (revised in `6b65218`: decision 4, **Joining
  text**, `verdict_joins` for `merge_split_row`, **Cost estimate**, build step
  10, criteria for `AC-012`, `AC-018`, `AC-022`, `AC-026`, `AC-052`), plan
  `58147d4a05d17ddd` (`COMPLETE`, DEV-014 `DONE`), context `9556cdc82e3ca38a`,
  implementation review `52ce0a43c7afe292` (../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-001, ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-002, the `AC-066` gap and
  the `estimate()` and `verdict_joins` limitations). Implementation `3196c3f`
  (= `origin/tz6/step4`): from `b3070c5` it changes only
  `assembling/chains.py`, `assembling/validators.py`, `assembling/prompts.py`,
  `pipeline/runner.py` and `docs/.../reference/assembly-checks.md`; `tests/`,
  `scripts/`, `pyproject.toml`, `uv.lock`, `.github/` and `examples/` are
  unchanged. Tests: `3196c3f` plus Tester's additions to
  `tests/pydelity/assembling/test_chains.py` and `test_assembly.py` (SHA-256
  `67acfd8ca54afa25` of `git diff 3196c3f -- tests`, 406 lines added, nothing
  else changed), committed by the user as `beef245` (= `origin/tz6/step4`,
  head of draft pull request 30; it changes only those tests and `.standards/`
  from `3196c3f`; clean working tree). Environment as below; Python 3.14.10 now in
  `/tmp/claude-501/venv-py314`. Acceptance Evidence and Execution Evidence below
  are reconciled to `3196c3f`; the bullet that follows is the first
  reverification's inputs, kept as history.
- First reverification: scope `.standards/docs/scope/<id>.md` (SHA-256 `41773f28d32f413a`), design
  `.standards/docs/specs/<id>.md` (`25b312a5ef078cbf`), plan
  `.standards/docs/development/<id>.md` (`722a68c702570160`, `COMPLETE`,
  `AFTER_IMPLEMENTATION`, `Current Increment: NONE`, DEV-001 to DEV-013 `DONE`,
  DEV-012 with its correction for recovery frame 1), context
  `.standards/CONTEXT.md` (`9556cdc82e3ca38a`). Scope, design and context are
  unchanged since the first pass, so the acceptance set is too. Current acceptance set:
  `AC-001`–`AC-015`, `AC-017`–`AC-022`, `AC-024`–`AC-028`, `AC-030`, `AC-031`,
  `AC-039`–`AC-054`, `AC-056`–`AC-059`, `AC-064`–`AC-082`, `AC-085`, `AC-087`,
  `AC-089`, `AC-091`–`AC-097`, less the retired IDs the scope lists.
- Implementation: `5e2cb18`..`af82b79` on `tz6/step4`, clean working tree.
  `src/`, `examples/`, `docs/`, `pyproject.toml`, `uv.lock` and `.github/` are
  unchanged from `990f502`. `af82b79` changes only
  `scripts/smoke_installed_wheel.py` (and Developer's plan and `STATE.md`).
  Tests are Tester's commit `d7b2957`, unchanged at `af82b79`: SHA-256
  `5eaaeca14f7899b3` of the modified tracked test files' diff from `990f502`
  followed by the new test files in sorted order (`tests/fixtures/assembly_answers/`,
  `tests/pydelity/assembling/` with `conftest.py`, `test_assembly.py`,
  `test_chains.py` and `test_reruns.py`, and `tests/pydelity/translating/`), the
  same identity the first pass assessed.
- Environment: macOS arm64; `.venv` CPython 3.13; CPython 3.14.10 in
  `$TMPDIR/venv-py314` from `uv.lock`.
- Reason: initial full verification after Developer's `FORWARD` handoff, then
  `REVERIFY` after Developer's `RESUME` from recovery frame 1, which corrected
  the smoke script (`AC-066`). Suspended Assignment 1 is restored below.
- Session: this Tester conversation holds no Developer implementation history.
  The client gives no session metadata, so freshness is not machine-certified.
- Purpose `FULL`, target `NONE`.
- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist). Shipped reference loaded: `references/llm-api-testing.md`.

## Acceptance Evidence

Scenario IDs refer to Scenario Budget. "EE n" refers to Execution Evidence.
Every row holds at `5d31512` with tests `5da3b72289718212`: the full suite
passes there (EE 34), and rows whose code a rework changed cite the new
scenarios. EE 27 was the same for `91d6d0c`, EE 23 for `c5fdd7a`, EE 19 the same for `1c8caa3`. EE 14 was the same for `2f35ab8`, and EE 10 and EE 11 for
`3196c3f`. `AC-105` (replaced by `AC-112`) and `AC-109` (replaced by
`AC-113`) are retired and kept as history only.

| AC / technical criterion | Tests or checks | Disposition and evidence |
| --- | --- | --- |
| AC-001 | X01; `pipeline/test_runner.py` rerun and `run.json` tests; P01 | Verified. The CLI's fourth run and `run()` record `assembly` after `page_breaks` and write `document.json`. |
| AC-002 | P02; CLI `--pages` test; page-break narrowed-pages tests; P03 | Verified for narrowed pages: no assembly request, no `document.json`. Assembly reads pages through the same `current_pages` page-break verification uses, whose other-PDF, older-survey and other-settings rules the reused page-break tests cover (inspection of `runner._current_page_files`). |
| AC-003 | CLI `--pages` test, P02, page-break narrowed-pages tests | Verified. The run completes with one `missing_page_files` warning naming the pages and both steps. |
| AC-004 | A15 | Verified. A one-page PDF is assembled with no break verdict and no break request. |
| AC-005 | X01; `verifying/test_verification.py` pause test; CLI `-np` tests | Verified. |
| AC-006 | P01, P02 | Verified. |
| AC-007 | P03, P01 | Verified. |
| AC-008 | A27; default-model ledger lines in X01 and the estimate tests | Verified. |
| AC-009 | A25 | Verified. |
| AC-010 | reused `config/test_loading.py` example-file test | Verified. Both files hold every field, the new ones included, at its default. |
| AC-011 | J01, J02 | Verified. |
| AC-012 | every assembling test (the atom check runs before each write); J02, J03, A13, A14, J14 | Verified, flow units, left-out repeats and page furniture included. J14: a kept `repeat` text join no longer drops a page's text (../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-001); control EE 11. |
| AC-013 | J01 (pieces and boxes in points), J03 (cell sources), J04 (entry sources) | Verified. |
| AC-014 | A13, A14 | Verified. Furniture stays in `furniture` by default and enters the flow with `keep_page_furniture`. |
| AC-015 | J04 | Verified. Entry IDs are the unit's ID and the entry's place (`u-p0000-001.2`); the joined entry's sources name both page entries. |
| AC-078 | J02, J03, J07, A19 | Verified, including tables of different widths lined up by the answer's spans. |
| AC-079 | J01, `test_runner.py` rerun test | Verified. |
| AC-098 | E4, E2, E3; inspection (EE 18) | Verified. E4: the extractor's `AR` is stored as `ar` in the page file beside the item's `en`, and in `document.json` the description is `ar` and the printed text `en`. E2: the `languages` check passes `EN` and fails `not a tag`, naming the item. E3: a page file whose figure lacks the field is extracted again with a `damaged_output` warning naming it; a page file with no figure is reused. A failing description tag goes back and is then kept and listed through the generic check retries, which `test_an_answer_failing_a_check_is_sent_back_then_kept_with_its_failure_listed` covers. Controls EE 15. |
| AC-017 | A23, A24 | Verified. Chain and decision images are upright for rotated pages; a right-to-left document follows the page files' order. |
| AC-018 | J12, J14 | Verified. A verdict naming a missing item is not applied, `verdict_not_applied` is listed, and the run completes. A kept `continue_text` piece with `text_join: repeat` keeps both texts joined by the slot's separator and is listed `verdict_not_applied` for `pieces[0].text_join`. |
| AC-019 | inspection (EE 9) | Verified by inspection. |
| AC-020 | J01, J05, A04 | Verified. |
| AC-021 | J01, J05 | Verified. |
| AC-095 | J01–J04 | Verified. Every chain answer is references only, and the units' text is the page files' text joined by code. |
| AC-022 | J01 (`dehyphenate`, trimmed whitespace), J02 (`append_rows`), J03 (`repeat`, `newline` cell joins), J04 (`continue_entry`, `new_entry`), J11 (`no_space`), J14 (a skipped `repeat` text join left to the separator), J15 (`newline` keeps the indentation) | Verified. J15: the earlier text's trailing spaces and the later text's blank lines go, the indented line and the final line break stay (../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-002). Controls EE 6, EE 11. |
| AC-080 | J02, J06, J14 | Verified. Repeated header rows and items are left out and recorded; a continuation marker stays as printed and is recorded with its unit. A `repeat` text join the verdict cannot apply leaves nothing out (`left_out` empty, J14). |
| AC-024 | J07, J08, J09 | Verified. |
| AC-025 | J10 | Verified. |
| AC-026 | A01, A02, A03; J16–J19, J03 | Verified. Control EE 6. `verdict_joins` sends back a `merge_split_row` answer that merges the wrong row (J16), puts the later cell's source first (J17) or puts rows on the wrong side of the merged row (J18), naming what is wrong, and keeps the corrected answer; a correct merge passes first time (J03); a later merged row left out entirely is checked as `append_rows` (J19). Controls EE 11. |
| AC-027 | A04, A05, H02 | Verified. |
| AC-028 | A06, J02 | Verified. |
| AC-081 | A08, A09 | Verified. |
| AC-030 | A07 | Verified. Control EE 6. |
| AC-031 | J13 | Verified. |
| AC-097 | J13 | Verified, including a heading with no text named by its label. |
| AC-082 | A06 | Verified. |
| AC-089 | A10, A11 | Verified. Joined text, cells and furniture get one plain version each; a null answer gives a copy. |
| AC-096 | inspection (EE 9) | Verified by inspection. |
| AC-087 | A11 | Verified. Control EE 6. |
| AC-092 | C01, C02, B01, A12 | Verified. Off sends no plain-version request and keeps what `document.json` holds; on again asks only for texts without one. |
| AC-093 | T14; no translator request in every run without `translate_to` | Verified. |
| AC-085 | T01, T12, T13 | Verified. |
| AC-039 | T02 | Verified. |
| AC-099 | E4 | Verified. With `translate_to` `en`, the translator gets only the Arabic description, which gets its translation and a plain version of it; the English printed text keeps itself. Control EE 15. |
| AC-040 | T05 | Verified. |
| AC-041 | T08 | Verified. |
| AC-042 | T09 | Verified. |
| AC-043 | T11 | Verified. |
| AC-044 | T10 | Verified. |
| AC-091 | T01, T15 | Verified. |
| AC-045 | `report/test_html.py` no-verifier test; H01; ledgers in X01 | Verified. |
| AC-046 | X02, G01 | Verified. |
| AC-047 | X02, A19, A20, A21, A28 | Verified for chains, decisions, the outline and plain versions: corrections used only when they pass every check, problems without a correction listed. |
| AC-048 | T06, T07 | Verified. |
| AC-049 | A02, A06, T05, T07, X01 | Verified in `document.json`, `run.json` and the CLI summary. |
| AC-050 | A01, A05, A11, T05 | Verified. No retry message cites a hint, and a decision differing from a hint is kept with no second request. |
| AC-051 | J01, A27, X02, `test_runner.py` ledger test, T01 | Verified. |
| AC-052 | X03, T14, B01, A26, X01, A29 | Verified. A29: with `pause` on and a verdict page-break verification will write without a request, `estimate()` leaves out assembly and translation; once it exists, both are estimated. Control EE 11. |
| AC-100 | EE 16 (real-run measurement); E1; inspection of `costs/budget.py` | Verified. Assembly's expected cost over the six 2026-12-01 default runs at `2f35ab8`: $1.904975 before page files exist and $1.431100 once page files and verdicts exist, both within $0.78–$2.33 of the $1.545433 spent. `max_usd` and `requests_max` equal the rules before the change for every folder in both forms. E1: a possible chain counts at a quarter of a chain in the expected cost, verifier included, and in full at most. The constants are 1,000, 1,500, 1,500, 4,000, 3,000 and 0.25 as the design gives. Control EE 15. |
| AC-053 | A26 | Verified for the question before the first assembly request. Concurrent requests share the run's `SpendGuard`, whose concurrent checks the reused extraction tests cover (inspection of `assembly.py`). |
| AC-054 | `test_runner.py` rerun test; A16 | Verified. An unchanged rerun asks nothing; a changed page re-joins only the chains holding its items. |
| AC-094 | T03, T04 | Verified. |
| AC-056 | A22 | Verified. A verifier turned on later reviews the kept answers with no new assembly-model request. |
| AC-057 | A17, A18 | Verified. A failed chain request keeps the answers already saved, and a damaged `document.json` is made again from them with a warning. |
| AC-058 | A17 | Verified. A chain request answered with HTTP 400 stops the run as `failed` naming the chain; the next run asks only for that chain. |
| AC-059 | H01, H02, H03, `report/test_html.py` no-verifier test | Verified. |
| AC-064 | every scenario above | Verified for every case it names, with the targeted increases in Scenario Budget, J14 and J15 included for the review's two text-joining failures, S01–S12 for the fourth re-review's two spanning-cell findings, R01–R08 for the final review's split-row finding, and V01–V09 for streamed assembly requests against the stand-in's streamed replies. |
| AC-065 | EE 34, inspection of `.github/workflows/ci.yml`, EE 17 | Verified: local runs on 3.13 and 3.14 pass at `5d31512` (EE 27 for `91d6d0c`, EE 23 for `c5fdd7a`); `ci.yml` (unchanged since `beef245`) runs both; the `main` ruleset still requires "Lint and test" and "TruffleHog secret scan" (EE 17). |
| AC-066 | EE 34 (macOS, `5d31512`), EE 27 (macOS, `91d6d0c`), EE 13 (Linux, macOS, Windows in CI, `3196c3f`'s source) | Verified on macOS at `5d31512`: 13 of 13 smoke checks through assembly and translation with both providers, assembly's requests streamed to the stand-in. DEV-020 and DEV-021 change only pure-Python check, join and prompt logic, `d2435b8` one prose sentence of the reference-page generator, and DEV-022 two setting defaults and how PydanticAI sends assembly's requests (streamed through the same SDK clients, no file, path, process or platform code), so the reuse below holds for them. Linux and Windows rest on EE 13, reused: since `3196c3f` the source changes only pure-Python logic (page-file and verdict fields, their checks and copies, a figure's language, the estimate's arithmetic, image boxes read through PyMuPDF's `get_image_info`, which `read_page_text` already used the module for) with no file, path, process or platform code, and `scripts/`, `pyproject.toml`, `uv.lock` and `.github/` are unchanged. A CI run on the next pull request re-runs all three on the current source. |
| AC-067 | EE 34 | Verified on `5d31512`: the wheel installs into a fresh environment and imports, and `twine check` passes the wheel and sdist. |
| AC-068 | inspection of `pyproject.toml` | Verified for the package description. README part pending Documenter. |
| AC-069 | inspection of `.release-please-manifest.json` (`0.4.0`) and `pyproject.toml` (`0.4.0`) | Verified by inspection as for 0.4.0. Pending release after sign-off and merge. |
| AC-070 | none | Pending Documenter. |
| AC-071 | EE 34 | Verified for the generated reference pages at `5d31512` (no difference after regeneration and formatting). Guide coverage pending Documenter. |
| AC-072 | none | Pending Documenter: README quick start and examples. |
| AC-101 | none | Pending Documenter: the README and guides state each listed behavior as the code has it. |
| AC-102 | EE 14, inspection of the reference pages | Verified for the generated reference pages: `page-json.md` (both figure models), `document-json.md` (`UnitFigure`) and `extraction-checks.md` say a description carries its own language, which can differ from the printed text's, and `cost-jsonl.md` lists `TYPICAL_CHAIN_BREAK_SHARE` and `TYPICAL_PDF_TOKENS_PER_PAGE`; all are current. Pending Documenter: the guides (translation's decision for a description, the estimate before and after the verdicts). |
| AC-103 | W09, W23–W26; inspection (EE 21) | Verified. W09: the extractor's figure naming row 1, cell 1 of ref `t1` is stored in the page file as `{"cell": 1, "row": 1, "table": "p0000-001"}`, beside its description and language, and the page-break judge's request shows it. W23–W25: `content` fails a cell in a text item, in a row the table lacks and in a cell a row does not list because a span covers it, naming the figure, and passes a cell beside the spanning one. W26: a page file whose figure lacks `cell` is extracted again with a warning, and one with no figure is reused. The rules ask for each picture in a cell as a figure item after its table (EE 21). Controls EE 20. |
| AC-104 | W09, W10, W11 | Verified. W09: a picture in a one-page table stays a figure unit and the cell holding its page cell lists it. W10: in a table joined across pages, each page's picture is listed by the answer cell whose sources hold its page cell (`[[[], []], [[], ["u-p0000-002"]], [[], ["u-p0001-002"]]]`), and no chain request offers either picture. W11: an answer naming a placed picture in a cell's figures is sent back with `references`, and the program still lists it. Controls EE 20. |
| AC-106 | W01–W03, W12–W21, W22, S03, S06; inspection (EE 21, EE 25) | Verified. S06: the page-break judge's request carries the rule to name the cell in the table's last row when a page gives a label's column as one cell per row, even when it is empty, and a verdict naming such an empty cell passes every break check; S03 does the same for a middle page. W01–W03: verdicts with a continuing cell beside a new row (more text, or the label printed again) and beside a split row pass every break check on the first attempt. W12–W17: `joins` fails an earlier cell the table does not have, one whose rows end above the last row, a later cell the first row after the header does not have, a text join with no later cell, an earlier cell named twice, and a value in `cell_joins` for a named later cell, each with its message. W18–W19: `repeats` fails a `repeat` whose later cell is empty or holds other text. W20–W21: the verifier's comparison gives one difference for a continuing cell joined another way or not named. W22: a verdict file whose piece lacks `continuing_cells` is judged again with a warning. A decision at a break whose judgments differ uses page-break verification's agent and checks (EE 21). Controls EE 20. |
| AC-107 | W01–W07, S01–S12, R01–R08 | Verified against the revised criterion. R01–R05: one spanning cell over every page beside the merged rows, accepted on the first answer with every break check and chain check passed: a row split at the first break whose label goes on past the second, the middle cell empty (`Reading (contd)`), holding more text (`Reading and viewing (contd)`) or printing the label again as a `repeat` cell join, left out as `repeat_cell`, with the third page's cell joined by the slot's separator as the design's risk says (R01–R03); a label that goes on past the first break into the row the second splits, `row_span` 3 down to the merged row (R04); a label in two split rows in a row that then goes on, `row_span` 3 over four pages beside one merged row `Read a short story` (R05). Sent back by `verdict_joins` and kept when corrected: a spanning cell a row below the merged row, which may not hold the split row's earlier table (R06); one ending above the merged row, whose merged row then misses the label's split-row cells (R07); a copied row holding a later cell that goes on from a left-out `repeat` cell (R08). Controls EE 28. Accepted on the first answer with every check passed: one label over one break beside a new row or a split row (W01–W03), nested labels starting in different rows with spans 5 and 3 (S01), two labels starting in one row (S02), a label over two breaks whose middle page gives its column as one empty cell per row, one empty cell over its rows, or the label printed again as a `repeat`, which joins the third page's text to the first page's cell (S03–S05), a first page giving the label's text over an empty earlier cell (S06), and a later table whose only kept content is in the spanning cell (S07). Sent back by `verdict_joins` and kept when corrected: a label in two cells around a middle page's `repeat` (S08), a copied row holding the label (S09), a spanning cell starting a row below its earlier rows (S10), one ending at the break beside its left-out `repeat` later cell's rows (S11), one in a table unit of its own (S12), two cells of one page row and sources out of page order (W04), a missing later cell (W05), a later row not reached (W06). `coverage` still fails a lost later cell (W07). Controls EE 24 (S01–S12) and EE 20 (W01–W07). Earlier evidence, kept: W01, W02: after `append_rows`, the label is one cell with `row_span` 4 holding its text from both pages, joined by `space`, or kept once with the later copy left out as `repeat_cell`; the joiner request carries the continuing cell. W03: after `merge_split_row`, the spanning cell (`row_span` 3) holds the empty cell under it, and the other cells keep their rows. W04–W06: `verdict_joins` sends back a spanning cell that holds another earlier cell, sits apart from its later cell, or ends above rows of the cells beside it; W07: `coverage` sends back one that loses the later cell. Each is accepted when corrected. Controls EE 20. |
| AC-108 | W08 | Verified. A table joined from a heading item inside a box to a table on the next page is a table unit with role `body` and label `Body`, the outline has one node, the outliner request does not name it, and no `section_path` names it. Control EE 20. |
| AC-110 | EE 34, EE 25, EE 29, inspection of the reference pages | Verified for the generated reference pages at `5d31512`, `assembly-checks.md` with the split-row rules (EE 29): `page-break-json.md` and `page-break-checks.md` give `continuing_cells` and its rules, `assembly-checks.md` the spanning-cell rules as restated page by page and the placed-figure rules, `document-json.md` a unit's role and label from its earliest item of the unit's kind, `page-json.md` and `document-json.md` a figure's `cell` and the cells' figures, and `extraction-checks.md` the `images_dropped` hint; all are current. Pending Documenter: the guides. |
| AC-111 | none | Pending User: reruns with real Anthropic models of the PDFs and pages the condition names, reviewed and accepted, after the fix for the fourth re-review's ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-003 and ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-004 (`c5fdd7a`), with `overwrite` on or a new output folder (the design's risk on saved verdicts and chain answers). The user accepted GPF math, GPF reading and the Afrikaans guide on 2026-12-03 (final review G-2). Left: CAPS Grade 3 PDF pages 28–35 and 89–90, after the final review's ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/final-deliverable.md#F-002 fix (`91d6d0c`), with assembly made again on a copy of the folder (the design's risk: remove `document.json` and `assembly/`). |
| AC-112 | W27–W33; inspection (EE 21) | Verified. W27, W28: `read_page_text` keeps images whose shorter side is at least 18 points, on the upright grid, the same boxes for a page shown upright and one shown turned a quarter turn, and leaves out a 17-point-wide image. W29: with the verifier off, an answer leaving out a table's picture is kept on its first answer and lists one `images_dropped` issue with page 0, the table's ID and the image's box. W30: with the verifier on, its request lists that difference under the hints heading, and a passing verdict lists nothing. W31–W33: nothing is listed for one figure covering two images, an image holding the whole table (a scanned page), or an image outside the table. Controls EE 20. |
| AC-113 | W01–W33, S01–S12, R01–R08, EE 27 | Verified. S01–S12 add nested labels and labels over several breaks, and R01–R08 labels through split rows, all against the stand-in. Every case it names has a scenario: a cell going on with more text beside a new row (W01) and with empty cells under it beside a split row (W03), a joined table from a heading item (W08), pictures in cells on one page (W09) and across pages (W10), and a left-out picture kept and listed without being sent back (W29) beside a figure covering several images (W31) and a scanned page (W32). All run against the stand-in with no network calls to model providers. |
| AC-114 | V01, V02, V03; inspection (EE 35) | Verified. With default settings every assembly request (decision, chain, outline, plain versions and each verifier) sends an output limit of 128,000 (`max_tokens` on `anthropic:claude-opus-5-5`, `max_output_tokens` on `openai:gpt-6.2-astra`, so the default holds with another model), and an Anthropic request asks for adaptive thinking, which counts within that limit (V01, V02). V03: an outline answer that reaches the limit stops the run with a message giving 128,000. Translation and the earlier steps keep 32,000. That 128,000 is the default model's maximum in one answer matches Anthropic's API reference as the `claude-api` skill gives it (cached 2026-11-03: 128K output for `claude-opus-5-5`, and the SDKs need streaming for values that large) (EE 35); the live provider page was not fetched. Controls EE 33. |
| AC-115 | V01–V09 | Verified against the stand-in. Every assembly request streams (`"stream": true`) with a read timeout of 3,600 seconds on both providers, and the survey's (900), extraction's, page-break verification's and translation's (600) are sent whole (V01, V02). The outline stops early only at the output limit (V03). A streamed answer refused (one request) or never usable (three requests) stops the run with its `AssemblyError` (V04, V05); a stream dropped part way is not retried, says so and is recorded with the usage it gave (3,000 and 1 tokens on Anthropic, 0 and 0 on OpenAI), and the next run asks that chain again and completes (V06, V07); a streamed request answered HTTP 500 is sent three times and the temporary `ProviderError` names `advanced.provider_retries`, with no line (V08); `max_cost` sets aside 128,000 output tokens for each streamed request and stops before sending when that could pass it (V09). Each streamed request has exactly one `cost.jsonl` line. Whether a real provider accepts the request and finishes a long answer in time rests on `AC-117`. Controls EE 33. |
| AC-116 | EE 34, EE 35, V09 | Verified for the generated reference page and the docstrings it comes from at `5d31512`: `configuration.md` gives `max_output_tokens` default `128000`, that it is the most assembly's default model gives in one answer, that a model allowing fewer needs it lowered, and that the estimate's maximum and the spend held against `max_cost` count it for each of assembly's requests, and `request_timeout_seconds` default `3600` with what one wait bounds; regenerating the pages gives no difference (EE 34); V09 shows the `max_cost` reserve follows the limit. Pending Documenter: the guides, where `guides/configuration.md` still gives `32000` and `900` for assembly and `guides/models-and-providers.md` gives 900 seconds for assembly's timeout (EE 35). |
| AC-117 | none | Pending User: the CAPS Grade 3 run through assembly with real Anthropic models and no setting changed but the pauses. |
| AC-073 | none | Pending Documenter: the 0.4.0 entry in `artifacts/next_cycle_inputs.md`. |
| AC-074 | none | Pending Documenter: this cycle's entry in `artifacts/next_cycle_inputs.md`. |
| AC-075 | none | Pending User: real run through assembly with default settings, reviewed and accepted. |
| AC-076 | none | Pending User: real run with verifiers on, reviewed and accepted. |
| AC-077 | none | Pending User: real translation runs with its verifier off and on, reviewed and accepted. |

## Scenario Budget

Default ceiling: five new or materially expanded scenarios per active-change
source file, charged to each file whose new behavior a scenario materially
verifies. Corrections of tests broken by replaced contracts (the four-step run,
the `missing_page_files` wording, the stand-in's new routes and canned outline)
keep their scenarios' existing allocations and are listed in EE 1.

User addition (asked 2026-12-01 and approved by the user): a targeted increase
for the cases `AC-064` names or that are an AC's only evidence, limited to
`assembling/chains.py` 13, `assembling/assembly.py` 15 and `assembling/llm.py`
8. No other area was increased.

Second user addition (asked and approved by the user on 2026-12-01, during the
second reverification): a targeted increase for the review corrections only,
limited to `assembling/chains.py` 15 (J14, J15), `assembling/validators.py` 9
(J16–J19) and `pipeline/runner.py` 6 (A29). No other area was increased.

Third reverification (2026-12-02). Correcting the 20 tests whose figures lack
`description_language` (the replaced contract) keeps those scenarios'
allocations, or none for 0.4.0 scenarios this cycle never charged. New scenarios
for the eleventh rework, all done:

- E1 (`costs/budget.py`, 5th of 5): before the verdicts, a possible chain
  counts at a quarter of a chain in the expected cost, its verifier request
  included, and in full in the maximum and the request count. Calls
  `estimate_assembly` directly, so `pipeline/runner.py` (at its approved 6) is
  not charged; the runner's passing of possible chains is covered by the
  real-run measurement.
- E2 (`extracting/validators.py`, 1st): the `languages` check passes a valid
  description tag in any case and fails an invalid one, naming the item.
- E3 (`extracting/schemas.py`, 1st): a page file whose figure has no
  `description_language` is extracted again with a warning, and a page file
  with no figure is reused.
- E4 (`assembling/chains.py` 16th, under the third user addition,
  `extracting/extraction.py` 1st, `extracting/schemas.py` 2nd): a figure whose printed text is English and
  whose description is Arabic (tag `AR`), translated into English: the page
  file holds `ar`, `document.json`'s description is `ar` and its printed text
  `en`, the translator gets the description and not the printed text, and the
  description gets a translation and a plain version of it. Translation's code
  is unchanged and the comparison it exercises is T02's, so
  `translating/translation.py` is not charged.

Third user addition (asked and approved by the user on 2026-12-02, during the
third reverification): a targeted increase of `assembling/chains.py` from 15
to 16, for E4 only. No other area was increased.

Fourth reverification (2026-12-02). Correcting the 116 tests broken by the
replaced contracts (required `continuing_cells`, a figure's `cell`,
`PageText.images`, the hint list ending with `images_dropped`, one `joins`
message reworded by design) keeps those scenarios' allocations, or none for
0.4.0 scenarios this cycle never charged; so does adding the new
"Continuing cells" field to the 0.4.0 break-card test's list of every verdict
field. New scenarios for the twelfth rework, W01–W33, all done, are in the
table below. Each is charged to the files whose new behavior it materially
verifies. W11's check that the program still lists the picture repeats W10's
behavior and is not charged to `assembling/chains.py`. W29 and W30 reach the
hint through the unchanged extraction flow and are charged to
`extracting/validators.py` only.

Fourth user addition (asked and approved by the user on 2026-12-02, during the
fourth reverification, for the twelfth rework's scenarios only):
`assembling/chains.py` from 16 to 22 (W01, W02, W03, W08, W09, W10),
`assembling/validators.py` from 9 to 16 (W01, W03–W07, W11),
`verifying/validators.py` from 5 to 13 (W01, W03, W12–W21) and
`extracting/validators.py` from 5 to 9 (W23–W25, W29–W33). No other area was
increased. The question named "a page without page text" as W33's case; W33
tests an image outside the table instead, within the same count. With no
page text there are no image boxes, and the hint, which loops over them, has
nothing to list by construction; the image outside the table tests a
condition of the hint that no other scenario reaches.

Fifth reverification (2026-12-02). Correcting the three message checks of
`test_a_spanning_cell_that_breaks_its_rules_is_sent_back_with_what_it_breaks`
(W04–W06, replaced contract: the design rewords and restates the spanning-cell
rules) keeps their allocations. W04's answer now fails two rules (page order
and one cell per page row), and the test checks both messages.

Fifth user addition (asked and approved by the user on 2026-12-02, during the
fifth reverification, for the revised spanning-cell rules' cases only):
`assembling/validators.py` from 16 to 28 (S01–S12) and `assembling/chains.py`
from 22 to 23 (S05). No other area was increased.

Sixth reverification (2026-12-03). No existing test changes result at
`91d6d0c` (EE 26). Build step 17 asks Tester to cover both orders, the middle
cell empty, with more text and as a `repeat` cell join, and a label in two split
rows in a row, and the `AC-107` criterion adds two failures no test reaches (a
spanning cell holding a split row's table whose merged row lies outside its
rows, and a merged row that misses a split-row cell with no spanning cell over
it), plus the copied-row rule for a later cell that stands on none. Each is
charged to `assembling/validators.py`, already at its approved 28. Proposed,
all prototyped in the scratchpad against `91d6d0c`: R01–R03 (order 1: a row
split at the first break whose label goes on past the second, the middle cell
empty, holding more text, or a `repeat` cell join), R04 (order 2: a label that
goes on into a row split at the next break), R05 (a label in two split rows in a
row that then goes on), R06 (a spanning cell a row below the merged row, sent
back), R07 (a spanning cell ending above the merged row, sent back), R08 (a
copied row holding a later cell that goes on from a left-out cell, sent back).
Smallest increase asked of the user: `assembling/validators.py` from 28 to 36.
`assembling/prompts.py` stays at 5 of 5, its new rules checked by inspection.

Sixth user addition (asked and approved by the user on 2026-12-03, during the
sixth reverification, for R01–R08 only): `assembling/validators.py` from 28 to
36. No other area was increased. R01–R08 are done (table below).

Seventh reverification (2026-12-03). The stand-in in
`tests/fixtures/mock_providers.py` now answers a request with `"stream": true`
as server-sent events in each SDK's stream format, can drop a stream part way
(`drop_streams`), and records the read timeout the SDK states
(`RecordedRequest.read_timeout`, `streamed`). That is the replaced contract
the design gives Tester; it adds no scenario, and the 125 tests it fixes keep
their allocations (EE 31). New scenarios for decision 26, prototyped in the
scratchpad against `5d31512` (EE 32), then written, all done (EE 33):

- V01, V02 (`assembling/llm.py`, `config/schemas.py`): a run with a decision,
  the outline, plain versions, assembly's verifier and translation into
  French, with translation on OpenAI and assembly on Anthropic (V01), and the
  other way round (V02). Every assembly request is streamed with an output
  limit of 128,000 and a read timeout of 3,600 seconds; every survey,
  extraction, page-break and translation request is unstreamed with its own
  limit and timeout; each request has one `cost.jsonl` line with the reply's
  usage.
- V03 (`providers/ledger_model.py`): the outline's streamed answer cut off at
  the output limit stops the run with `AssemblyError` naming
  `advanced.assembly.max_output_tokens` at 128,000, with one request and one
  line.
- V04, V05 (`providers/ledger_model.py`): a streamed chain answer that is
  refused (one request, one line), or never usable (three requests, three
  lines), stops the run with its `AssemblyError`.
- V06, V07 (`providers/ledger_model.py`): a stream that drops part way, on
  Anthropic and on OpenAI: `ProviderError` saying the answer stopped part way,
  one request, one line with the usage received (3,000 and 1 tokens; 0 and 0),
  the run `failed`, and the next run asks that chain again and completes.
- V08 (`providers/ledger_model.py`): a streamed request answered HTTP 500 is
  sent three times (`provider_retries` 2), then `ProviderError` names the
  retries, with no assembly line.
- V09 (`providers/ledger_model.py`, `config/schemas.py`): with `max_cost` above
  the spend plus assembly's expected cost but below one streamed request's
  maximum, the run stops before the first assembly request with a `request`
  warning whose projected spend counts 128,000 output tokens ($2.56 at the
  default model's price) on top of the spend.

Smallest increase asked of the user: `assembling/llm.py` from 8 to 10 (V01,
V02), `config/schemas.py` from 5 to 8 (V01, V02, V09) and
`providers/ledger_model.py` from 5 to 8 (V03–V09 with J01). Without it,
`AC-114` and `AC-115` lack evidence for streaming per provider, the default
limit and timeout on the requests, and the refused, cut-off, unusable,
dropped, retried and reserved cases the design's build step 18 lists.

Seventh user addition (asked and approved by the user on 2026-12-03, during the
seventh reverification, for V01–V09 only): `assembling/llm.py` from 8 to 10,
`config/schemas.py` from 5 to 8 and `providers/ledger_model.py` from 5 to 8.
No other area was increased.

| Source file | Reused coverage | Active-change allocations | User additions |
| --- | --- | --- | --- |
| `assembling/chains.py` | none | J01–J15, E4, W01, W02, W03, W08, W09, W10, S05 (23) | Increase to 13, then 15, then 16 (E4 only), then 22 (twelfth rework), then 23 (S05), approved by the user |
| `extracting/extraction.py` | 0.4.0 extraction tests | E4, W09 (2) | none |
| `extracting/schemas.py` | 0.4.0 extraction tests | E3, E4, W26 (3) | none |
| `extracting/validators.py` | 0.4.0 validator tests | E2, W23–W25, W29–W33 (9) | Increase to 9 (twelfth rework) approved by the user |
| `extracting/text_layer.py` | 0.4.0 text-layer test | W27, W28 (2) | none |
| `assembling/assembly.py` | none | A02, A03, A04, A06, A09, A10, A12–A18, A22, A24 (15) | Increase to 15 approved by the user |
| `assembling/llm.py` | none | A04, A05, A08, A19, A20, A21, A23, A28, V01, V02 (10) | Increase to 8, then 10 (V01, V02), approved by the user |
| `assembling/validators.py` | none | A01, A02, A06, A07, A11, J16–J19, W01, W03–W07, W11, S01–S12, R01–R08 (36) | Increase to 9, then 16 (twelfth rework), then 28 (S01–S12), then 36 (R01–R08), approved by the user |
| `assembling/agents.py` | none | A01, A02, A07, A11 (4) | none |
| `assembling/prompts.py` | none | A04, A10, A25, J14, W01 (5) | none |
| `translating/translation.py` | none | T01–T04, T15 (5) | none |
| `translating/validators.py`, `translating/agents.py` | none | T05 (1 each) | none |
| `translating/llm.py` | none | T06, T07 (2) | none |
| `translating/prompts.py` | none | T01, T10 (2) | none |
| `pipeline/runner.py` | 0.4.0 runner tests | X01, A15, A17, A26, T08, A29 (6) | Increase to 6 approved by the user |
| `costs/budget.py` | 0.4.0 estimate tests | X03, A26, T14, B01, E1 (5) | none |
| `api.py` | 0.4.0 API tests | T09, P01, P02, P03 (4) | none |
| `cli.py` | 0.4.0 CLI tests | T12, T13, C01, C02 (4) | none |
| `config/schemas.py` | example-file test | X02, A27, T11, G01 (two rows), V01, V02, V09 (8) | Increase to 8 (V01, V02, V09) approved by the user |
| `report/html.py` | 0.4.0 report tests | H01, H02, H03 (3) | none |
| `verifying/validators.py` | 0.4.0 hint tests | A05, W01, W03, W12–W21 (13) | Increase to 13 (twelfth rework) approved by the user |
| `verifying/prompts.py` | 0.4.0 page-break prompt tests | W09, S06 (2) | none |
| `verifying/schemas.py` | 0.4.0 page-break tests | W22 (1) | none |
| `providers/ledger_model.py` | 0.4.0 ledger tests | J01, V03–V09 (8) | Increase to 8 (V03–V09) approved by the user |
| `providers/uploads.py` | 0.4.0 upload tests | A08 (1) | none |
| `utils/answers.py` | none | A16, A17 (2) | none |
| `assembling/prompts.py` (DEV-020's rule) | the reused chain scenarios | none: at 5 of 5; the `continuing_cells` rule's wording by inspection (EE 25) | none |
| Other changed modules | reused suites; `extracting/prompts.py`, `assembling/schemas.py`, `review.py` and `report/html.py`'s new line by inspection, doctests and the corrected tests | none | none |

Test paths below are under `tests/pydelity/`. "…" repeats the file above.

| ID | Scenario | Test | State |
| --- | --- | --- | --- |
| J01 | Sentence across a break: one unit, `dehyphenate`, pieces and boxes, one joiner request and its ledger line | `assembling/test_chains.py::test_a_sentence_across_a_break_joins_into_one_unit_with_both_pieces` | Done |
| J02 | Table across three pages: repeated header rows and titles left out and recorded | `…::test_a_table_across_three_pages_leaves_out_repeated_headers_and_titles` | Done |
| J03 | Split row: `repeat` and `newline` cell joins | `…::test_a_split_row_merges_cell_by_cell_with_repeat_and_newline_joins` | Done |
| J04 | List across breaks: `continue_entry`, `new_entry`, entry IDs and sources | `…::test_a_list_continues_an_entry_and_starts_a_new_one_across_a_break` | Done |
| J05 | `no_content` break ends the chain | `…::test_a_no_content_break_ends_the_chain_around_an_empty_page` | Done |
| J06 | Continuation marker kept as printed and recorded with its unit | `…::test_a_continuation_marker_stays_as_printed_and_is_recorded_with_its_unit` | Done |
| J07 | Tables of different widths lined up by the answer's spans | `…::test_a_table_with_fewer_columns_on_a_later_page_lines_up_by_the_answer_s_spans` | Done |
| J08 | Box given in two forms joined into one table | `…::test_a_box_given_as_a_table_and_a_container_joins_into_one_table` | Done |
| J09 | Figure after a table linked in a cell | `…::test_a_figure_after_a_table_is_shown_in_a_cell_and_stays_its_own_unit` | Done |
| J10 | Container across a break becomes one document container | `…::test_a_container_across_a_break_becomes_one_container_holding_every_item` | Done |
| J11 | Chinese text joined with `no_space` | `…::test_chinese_text_across_a_break_joins_with_no_space` | Done |
| J12 | Verdict naming a missing item: `verdict_not_applied`, run completes | `…::test_a_verdict_naming_a_missing_item_is_skipped_and_listed_and_the_run_completes` | Done |
| J13 | `section_path` and `section_path_text`, a heading without text named by its label | `…::test_each_unit_s_section_path_lists_its_headings_with_their_text` | Done |
| J14 | Kept `continue_text` verdict with `text_join: repeat`: both texts kept by the slot's separator, `verdict_not_applied` for `pieces[0].text_join`, request shows `text_join` null, an answer with no separator sent back | `…::test_a_repeat_text_join_on_a_continuing_piece_keeps_both_texts_and_is_listed` | Done |
| J15 | Code across a break with `newline`: earlier trailing spaces and later blank lines removed, the indented line kept | `…::test_code_across_a_break_keeps_the_indentation_of_its_next_line` | Done |
| J16 | `merge_split_row` answer merging the wrong row: sent back naming missed and extra cells and the row after the merged row, then kept | `…::test_a_merged_row_that_breaks_the_split_row_is_sent_back_with_what_it_breaks[the wrong row is merged]` | Done |
| J17 | Same, the later cell's source first in the merged cell | `…[the later cell comes first]` | Done |
| J18 | Same, a later table's row before the merged row and an earlier table's row after it | `…[rows are on the wrong side of the merged row]` | Done |
| J19 | `merge_split_row` whose later merged row is all `repeat`: kept as appended rows on the first request | `…::test_a_split_row_whose_later_cells_all_repeat_is_kept_as_appended_rows` | Done |
| A01 | Reference outside the chain fails only `references`, is sent back, then kept | `assembling/test_assembly.py::test_a_chain_answer_naming_nothing_is_sent_back_with_its_failure` | Done |
| A02 | Reference used twice on every attempt: chain split, `chain_split` listed | `…::test_a_chain_answer_that_keeps_using_a_reference_twice_stays_split` | Done |
| A03 | Model says it cannot join: split with no retry | `…::test_a_chain_the_model_cannot_join_stays_split_without_a_retry` | Done |
| A04 | Differing judgments: one arbiter request with both judgments and both images, decision recorded and followed | `…::test_a_break_whose_judgments_differ_is_decided_by_one_request` | Done |
| A05 | Decision differing from a start-marker hint: kept, not sent back, hint listed once by page-break verification | `…::test_a_decision_that_differs_from_a_hint_is_kept_and_never_sent_back` | Done |
| A06 | Outline's unmatched contents entry and left-out heading kept and listed | `…::test_an_outline_lists_unmatched_contents_entries_and_left_out_headings` | Done |
| A07 | Outline failing `tree` sent back, final kept and listed | `…::test_an_outline_that_is_not_a_tree_is_sent_back_then_kept_and_listed` | Done |
| A08 | Outline request carries the PDF, headings, contents units and bookmarks | `…::test_the_outline_request_carries_the_pdf_headings_contents_and_bookmarks` | Done |
| A09 | No headings: no outline request, empty outline | `…::test_a_document_with_no_headings_gets_an_empty_outline_without_a_request` | Done |
| A10 | Plain versions of joined text, cells and furniture; null gives a copy | `…::test_every_text_gets_one_plain_version_and_a_null_answer_gives_a_copy` | Done |
| A11 | Plain-version answer missing a text: sent back, then listed | `…::test_a_plain_version_answer_missing_a_text_is_sent_back_then_listed` | Done |
| A12 | `plain_text` off, on, off, on: requests only for texts without a plain version | `…::test_turning_plain_text_off_and_on_asks_only_for_texts_without_one` | Done |
| A13 | Furniture outside the flow by default | `…::test_page_furniture_stays_outside_the_reading_flow_by_default` | Done |
| A14 | Furniture in the flow with `keep_page_furniture` | `…::test_keep_page_furniture_places_page_furniture_in_the_reading_flow` | Done |
| A15 | One-page PDF | `…::test_a_one_page_pdf_is_assembled_without_page_breaks` | Done |
| A16 | Rerun after one page is made again re-joins only its chains | `assembling/test_reruns.py::test_a_page_made_again_rejoins_only_the_chains_holding_its_items` | Done |
| A17 | Failed chain request stops the run; next run asks only for what is missing | `…::test_a_failed_chain_request_stops_the_run_and_the_next_run_asks_only_for_it` | Done |
| A18 | Damaged `document.json` made again with a warning and no request | `…::test_a_damaged_document_is_made_again_from_the_saved_answers` | Done |
| A19 | Verifier correction passing every check is used | `assembling/test_assembly.py::test_a_verifier_correction_that_passes_every_check_is_used` | Done |
| A20 | Verifier correction failing a check is not used and is listed | `…::test_a_verifier_correction_failing_a_check_is_not_used_and_is_listed` | Done |
| A21 | Verifier problems without a correction listed, answer kept | `…::test_a_verifier_problem_without_a_correction_is_listed_and_the_answer_kept` | Done |
| A22 | Verifier turned on later reviews kept answers only | `assembling/test_reruns.py::test_turning_the_verifier_on_later_reviews_the_kept_answers_only` | Done |
| A23 | Rotated pages: joiner and arbiter images upright | `assembling/test_assembly.py::test_rotated_pages_are_shown_upright_to_the_joiner_and_the_arbiter` | Done |
| A24 | Right-to-left document in the page files' order | `…::test_a_right_to_left_document_follows_its_page_files_reading_order` | Done |
| A25 | Assembly's instructions only in assembly's requests | `…::test_assembly_instructions_reach_only_assembly_requests` | Done |
| A26 | `max_cost` question before the first assembly request; no stops | `…::test_a_max_cost_question_comes_before_the_first_assembly_request` | Done |
| A27 | `advanced.assembly.model` and `effort` | `…::test_the_assembly_model_and_effort_settings_choose_its_model` | Done |
| A28 | A decision reviewed by assembly's verifier; its correction is used | `…::test_a_decision_the_verifier_corrects_links_the_chain_its_correction_gives` | Done |
| A29 | `estimate()` with `pause` on before a verdict beside an empty page is written: no assembly or translation; the next run pauses with no request; afterwards both are estimated | `…::test_the_estimate_leaves_out_assembly_until_a_verdict_beside_an_empty_page_exists` | Done |
| T01 | Translation on: every text, joined text once, plain versions | `translating/test_translation.py::test_translation_on_translates_every_text_once_with_plain_versions` | Done |
| T02 | Text already in the target language copied, not sent | `…::test_a_text_already_in_the_target_language_is_copied_not_sent` | Done |
| T03 | Off keeps translations, on again reuses them | `…::test_translation_off_keeps_the_translations_and_on_again_reuses_them` | Done |
| T04 | Changed target replaces translations with no assembly request | `…::test_a_changed_target_language_replaces_the_translations_without_assembling` | Done |
| T05 | Translation answer missing a text: sent back, kept, listed | `…::test_a_translation_answer_missing_a_text_is_sent_back_then_kept_and_listed` | Done |
| T06 | Translation verifier correction used | `…::test_a_translation_verifier_correction_that_passes_the_check_is_used` | Done |
| T07 | Translation verifier problem listed | `…::test_a_translation_verifier_problem_without_a_correction_is_listed` | Done |
| T08 | Pause after assembly before translation | `…::test_a_run_pauses_after_assembly_before_translation` | Done |
| T09 | `translate()`/`atranslate()` never pause and reuse | `…::test_translate_runs_every_step_without_pausing_and_then_reuses_the_document` | Done |
| T10 | Translation's instructions only in its requests | `…::test_translation_instructions_reach_only_translation_s_requests` | Done |
| T11 | `advanced.translation.model` and `effort` | `…::test_translation_s_model_setting_chooses_its_model_and_effort` | Done |
| T12, T13 | `--translate-to`, `-t` | `test_cli.py::test_translate_to_translates_the_document_after_assembly` (two rows) | Done |
| T14 | Estimate adds translation only with `translate_to`, its verifier only when on | `costs/test_budget.py::test_the_estimate_adds_translation_only_with_translate_to_and_its_verifier_when_on` | Done |
| T15 | A translation left without a plain version is listed | `translating/test_translation.py::test_a_translation_left_without_a_plain_version_is_listed` | Done |
| H01 | Report: outline, units, joins, plain versions, verifier outcomes | `report/test_html.py::test_report_shows_the_document_with_its_outline_joins_plain_versions_and_verifier` | Done |
| H02 | Report: decision with reason, issue links to units | `…::test_a_decision_at_a_break_is_shown_with_its_reason_and_issues_link_to_units` | Done |
| H03 | Report: translations | `…::test_report_shows_each_unit_s_translations` | Done |
| P01 | `aassemble()` runs earlier steps, `assemble()` reuses | `test_api.py::test_aassemble_runs_the_earlier_steps_first_and_assemble_reuses_the_document` | Done |
| P02 | `assemble()` with some pages warns and assembles nothing | `…::test_assemble_with_only_some_pages_warns_and_assembles_nothing` | Done |
| P03 | `load()` returns the document only while it matches | `…::test_load_returns_the_document_only_while_its_page_files_match` | Done |
| C01, C02 | `--no-plain-text`, `-npt` | `test_cli.py::test_no_plain_text_makes_no_plain_versions_and_leaves_them_out_of_the_estimate` (two rows) | Done |
| B01 | Estimate with `plain_text` off | `costs/test_budget.py::test_the_estimate_leaves_plain_versions_out_with_plain_text_off` | Done |
| G01 | Per-step `verify` overrides (two rows) | `config/test_loading.py::test_assembly_s_and_translation_s_verifiers_follow_verify_unless_set_alone` | Done |
| X01 | Fourth CLI run assembles after the pause and lists its issue (expanded) | `test_cli.py::test_a_pdf_alone_runs_the_survey_with_keys_from_the_environment` | Done |
| X02 | `--verify` adds assembly's verifier requests (expanded) | `test_cli.py::test_verify_adds_a_verifier_request_for_each_step_and_to_the_estimate` | Done |
| X03 | Estimate rows for assembly with and without its verifier (expanded) | `costs/test_budget.py::test_the_estimate_covers_the_later_steps_and_their_verifiers_only_when_they_run` | Done |
| E1 | A possible chain counts at a quarter of a chain in the expected cost, verifier included, and in full in `max_usd` and `requests_max` | `costs/test_budget.py::test_a_possible_chain_counts_at_a_quarter_expected_and_in_full_at_most` | Done |
| E2 | `languages` check: a description tag in capitals passes, `not a tag` fails naming the item (expanded) | `extracting/test_validators.py::test_languages_check_finds_invalid_tags_and_text_without_a_language` | Done |
| E3 | A page file whose figure lacks `description_language` is extracted again with a warning; a page file with no figure is reused | `extracting/test_extraction.py::test_a_page_file_whose_figure_has_no_description_language_is_extracted_again` | Done |
| E4 | English printed text, Arabic description tagged `AR`, translated into English: `ar` in the page file, `ar` and `en` in `document.json`, only the description sent, translation and plain version | `translating/test_translation.py::test_a_figure_s_description_in_another_language_is_translated_and_its_text_is_not` | Done |
| W01 | A label cell goes on past an `append_rows` break with more text (`space`): break checks pass, the joiner request carries the continuing cell, one cell with `row_span` 4 holds both texts, accepted on the first answer | `assembling/test_chains.py::test_a_cell_that_goes_on_past_a_break_spans_its_rows_on_both_pages` (`more text on the later page`) | Done |
| W02 | The label printed again (`repeat`): kept once, the later copy left out as `repeat_cell` | `…` (`the label printed again`) | Done |
| W03 | A label cell goes on beside a `merge_split_row` with an empty cell under it: break checks pass, the spanning cell (`row_span` 3) holds it, the other cells keep their rows | `…::test_a_cell_that_goes_on_beside_a_split_row_spans_the_empty_cell_under_it` | Done |
| W04 | `verdict_joins`: a spanning cell holding another earlier cell is sent back, then accepted | `…::test_a_spanning_cell_that_breaks_its_rules_is_sent_back_with_what_it_breaks` (`it holds another earlier cell`) | Done |
| W05 | `verdict_joins`: a spanning cell apart from its later cell | `…` (`it sits apart from its later cell`) | Done |
| W06 | `verdict_joins`: a spanning cell ending above rows of the cells beside it | `…` (`it ends above rows of the cells beside it`) | Done |
| W07 | `coverage`: an answer losing the later cell | `…` (`the later cell is lost`) | Done |
| W08 | A table joined from a heading item is a table unit with its table pieces' role and label, and no outline node or `section_path` entry | `…::test_a_table_joined_from_a_heading_item_is_a_table_unit_and_no_outline_node` | Done |
| W09 | A picture in a one-page table's cell: the page file's `cell` names the table's ID, the judge request shows it, the cell lists the figure unit | `…::test_a_picture_placed_in_a_table_cell_is_listed_by_that_cell` | Done |
| W10 | Pictures in a joined table's cells: each listed by the answer cell holding its page cell, neither offered to the chain | `…::test_pictures_placed_in_a_joined_table_s_cells_are_listed_by_the_cells_holding_them` | Done |
| W11 | `references`: a cell naming a placed picture is sent back, and the program lists it | `…::test_a_cell_naming_a_placed_picture_is_sent_back_and_the_program_lists_it` | Done |
| W12–W17 | `joins` fails six bad continuing cells, each with its message | `verifying/test_validators.py::test_a_continuing_cell_that_breaks_its_rules_fails_the_joins_check` (six rows) | Done |
| W18, W19 | `repeats` fails a `repeat` continuing cell whose later cell is empty or holds other text | `…::test_a_continuing_cell_repeat_with_no_text_or_another_text_fails_repeats` (two rows) | Done |
| W20, W21 | The verifier's comparison gives one difference for a continuing cell joined another way or not named | `…::test_a_continuing_cell_that_differs_is_one_difference` (two rows) | Done |
| W22 | A verdict file whose piece lacks `continuing_cells` is judged again with a warning | `verifying/test_verification.py::test_a_verdict_file_whose_piece_lacks_continuing_cells_is_judged_again` | Done |
| W23–W25 | `content` fails a figure's cell in a text item, in a missing row, and in a cell its row does not list; a cell beside a spanning one passes | `extracting/test_validators.py::test_content_check_needs_a_figure_s_cell_to_be_a_cell_of_a_table_item` | Done |
| W26 | A page file whose figure lacks `cell` is extracted again with a warning; a page file with no figure is reused | `extracting/test_extraction.py::test_a_page_file_whose_figure_has_no_cell_is_extracted_again` | Done |
| W27, W28 | Image boxes on the upright grid for a page shown upright and turned; a 17-point-wide image left out | `extracting/test_text_layer.py::test_images_are_found_at_their_upright_place_and_narrow_ones_are_left_out` (two rows) | Done |
| W29 | Verifier off: a picture left out of a table is kept on the first answer and listed as one `images_dropped` issue with the page and table ID | `extracting/test_extraction.py::test_a_picture_left_out_of_a_table_is_listed_or_shown_to_the_verifier` (`no_verifier`) | Done |
| W30 | Verifier on: its request lists the difference under the hints heading; a passing verdict lists nothing | `…` (`passed`) | Done |
| W31–W33 | `images_dropped` lists nothing for one figure over two images, an image holding the whole table, and an image outside the table | `extracting/test_validators.py::test_images_dropped_hint_lists_no_covered_whole_page_or_outside_image` (three rows) | Done |
| S01 | Nested labels starting in different rows (outer over rows 1–3, inner in row 3), both going on over empty later cells: accepted first time, spans 5 and 3 | `assembling/test_chains.py::test_labels_side_by_side_or_one_inside_another_each_keep_a_spanning_cell` (`a label inside another that starts lower`) | Done |
| S02 | Two labels starting in one row, both going on: accepted first time, spans 4 and 4 | `…` (`two labels that start in one row`) | Done |
| S03 | A label over two breaks, the middle page giving its column as one empty cell per row: one spanning cell over three pages (`row_span` 5), every check passed first time | `…::test_a_label_over_two_breaks_is_one_spanning_cell_however_the_middle_page_gives_it` (`one empty cell per row`) | Done |
| S04 | Same, the middle page giving it as one empty cell over its rows | `…` (`one empty cell over its rows`) | Done |
| S05 | Same, the middle page printing the label again (`repeat`): the third page's text joins the first page's cell, the repeat left out as `repeat_cell` | `…` (`the label printed again`) | Done |
| S06 | A label's text over an empty earlier cell in the last row: the judge request carries the last-row rule, the verdict naming the empty cell passes, the spanning cell holds both earlier cells then the later cell, accepted first time | `…::test_a_label_s_text_over_an_empty_cell_goes_on_from_both_cells` | Done |
| S07 | A `merge_split_row` later table whose only kept cell is in the spanning cell (the other a `repeat`): one table unit, accepted first time | `…::test_a_later_table_kept_only_in_a_spanning_cell_joins_on_the_first_answer` | Done |
| S08 | A label split into two cells around a middle page's `repeat`: sent back (must hold the third page's cell), then kept | `…::test_a_spanning_cell_that_misses_its_page_rows_or_place_is_sent_back` (`the label is split around the middle page's repeat`) | Done |
| S09 | A copied row holding a label with no later cell: sent back, then kept | `…` (`a copied row holds the label`) | Done |
| S10 | A spanning cell starting a row below its earlier rows: sent back, then kept | `…` (`the label starts a row below its earlier rows`) | Done |
| S11 | A spanning cell ending at the break beside its left-out `repeat` later cell's rows: sent back, then kept | `…` (`the label ends at the break beside its repeat's rows`) | Done |
| S12 | A spanning cell in a table unit of its own: sent back, then kept | `…` (`the label is in a table unit of its own`) | Done |
| R01 | A row split at the first break whose label goes on past the second, the middle cell empty: one spanning cell (`row_span` 3) over three pages beside the merged row, accepted first time | `assembling/test_chains.py::test_a_label_in_a_split_row_that_goes_on_past_the_next_break_is_one_spanning_cell` (`the middle cell empty`) | Done |
| R02 | Same, the middle cell holding more text | `…` (`more text in the middle cell`) | Done |
| R03 | Same, the middle cell printing the label again (`repeat` cell join): left out as `repeat_cell`, the spanning cell holds the first and third pages' cells | `…` (`the label printed again in the split row`) | Done |
| R04 | A label that goes on past the first break into the row the second splits: one spanning cell (`row_span` 3) down to the merged row, accepted first time | `…::test_a_label_that_goes_on_into_a_split_row_is_one_spanning_cell_over_the_merged_row` | Done |
| R05 | A label in two split rows in a row that then goes on: one spanning cell (`row_span` 3) over four pages beside one merged row, accepted first time | `…::test_a_label_in_two_split_rows_in_a_row_that_goes_on_is_one_spanning_cell` | Done |
| R06 | A spanning cell a row below the merged row, holding the split row's earlier cell: sent back (cells only of the carried piece's tables), then kept | `…::test_a_label_through_a_split_row_off_the_merged_row_or_in_a_copied_row_is_sent_back` (`the label starts a row below the merged row`) | Done |
| R07 | A spanning cell ending above the merged row: sent back (the merged row, with the spanning cells over it, misses the label's cells), then kept | `…` (`the label ends above the merged row`) | Done |
| R08 | A copied row holding a later cell that goes on from a left-out `repeat` cell: sent back, then kept | `…` (`a copied row holds the label's later cell`) | Done |
| V01 | Assembly on Anthropic, translation on OpenAI, every verifier on: assembly's 8 requests streamed with 128,000 output tokens and a 3,600-second read timeout; the 5 earlier and 2 translation requests whole with their own limits; one ledger line each | `assembling/test_assembly.py::test_assembly_requests_stream_with_room_for_the_longest_answer` (`assembly on Anthropic`) | Done |
| V02 | Same, assembly on OpenAI and translation on Anthropic | `…` (`assembly on OpenAI`) | Done |
| V03 | Outline answer cut off at the output limit, one request at a time: `AssemblyError` giving 128,000 and the settings, one streamed request, one line, run `failed` | `…::test_an_outline_answer_cut_off_by_its_output_limit_stops_the_run_and_is_recorded` | Done |
| V04 | Streamed chain answer refused: `AssemblyError` naming the chain, one request, one line, run `failed` | `…::test_a_chain_answer_refused_or_unusable_stops_the_run_and_each_request_is_recorded` (`refused`) | Done |
| V05 | Streamed chain answer never usable: three requests, three lines, run `failed` | `…` (`unusable`) | Done |
| V06 | Anthropic stream dropped after its first text: `ProviderError` saying the answer stopped part way, one request, one line (3,000 and 1 tokens), run `failed`, no `document.json`; the next run asks the chain and the plain versions and completes | `assembling/test_reruns.py::test_an_assembly_answer_cut_off_part_way_is_recorded_and_asked_again_next_run` (`Anthropic`) | Done |
| V07 | Same on OpenAI (0 and 0 tokens) | `…` (`OpenAI`) | Done |
| V08 | Streamed joiner request answered HTTP 500 after three paused runs: three requests, temporary `ProviderError` naming `advanced.provider_retries`, no assembly line | `…::test_an_assembly_request_the_provider_fails_before_answering_is_retried` | Done |
| V09 | `max_cost` $1 above the spend after three paused runs: a `PydelityWarning`, `BudgetExceededError` before any assembly request, a `request` warning whose set-aside is at least 128,000 output tokens' price on the default model | `assembling/test_assembly.py::test_max_cost_sets_aside_the_full_output_limit_of_each_assembly_request` | Done |

## Execution Evidence

All commands ran from `/Users/tzz/Projects/private/idi/pydelity`, EE 1–13 on
2026-12-01, EE 14–25 on 2026-12-02 and EE 26–35 on 2026-12-03. EE 30–35 are the seventh reverification on
`5d31512` with tests `5da3b72289718212`; EE 34 supersedes EE 27 as evidence
for the current source. EE 26–29 are the
sixth reverification on `91d6d0c` with tests `09d0a8f4d96afcb5`; EE 27
supersedes EE 23 as evidence for the current source. EE 24 and EE 20 still
hold: their tests are unchanged, still pass at `91d6d0c`, and still send each
wrong answer back with the message they check (EE 26, EE 27). DEV-021 widens
which cells make a spanning cell and what the merged row counts, and EE 28
controls that anew. EE 22–25 are the fifth reverification
on `c5fdd7a` with tests `7f1fc8c50599e2e4`; EE 23 supersedes EE 19 as evidence
for the current source. EE 20 and EE 21 still hold: their tests are unchanged
apart from W04–W06's messages, and the only code they control that DEV-020
changed is the spanning-cell rules, which EE 24 controls anew. EE 19–21 are the
fourth reverification on `1c8caa3` with tests `c3073538570f9c36`; EE 19
superseded EE 14 as evidence for that source. EE 15 and EE 16 still hold: `costs/`,
`pipeline/`, `assembling/assembly.py` and `translating/` are unchanged since
`2f35ab8`, and the functions EE 15 controls (`_figure`, `_language_problems`,
`_standard_form`) are unchanged. EE 1–6 and 9 ran on `990f502` with the
Tester test tree; EE 2 (Python 3.13), EE 4, EE 7 and EE 8 ran again on
`af82b79`. EE 10–12 are the second reverification on `3196c3f` with tests
`67acfd8ca54afa25`. EE 14–18 are the third reverification on `2f35ab8` with
tests `cb1cf873c94e5ae3`; EE 14 supersedes EE 2–5, 7, 8 and 10 as evidence for
the current source, and EE 17 supersedes EE 12. EE 6, EE 9 and EE 11 still
hold: their tests and the prompts and code they inspect or control are
unchanged. EE 13 is reused for `AC-066` on Linux and Windows only.

1. Baseline at `990f502`, before any test change:
   `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q` gave 259
   passed, 33 failed: the stand-in had no route for assembly's requests, and
   tests expected 0.4.0's three-step run. Corrected to the new contract, in the
   tests' existing scenarios: the step lists and summaries now include
   `assembly`, the run pauses after page-break verification, the
   `missing_page_files` message names both steps, the stand-in answers chains,
   decisions, the outline, plain versions, translations and their verifiers,
   and the 1965 scan has a canned outline. Two report tests now run step by step
   to page-break verification (`_run_through_page_breaks`), and one supplies an
   outline answer.
2. Python 3.13 on the final test tree (`5eaaeca14f7899b3`):
   `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q` gave 359
   passed, 0 failed, 0 skipped. Doctests:
   `.venv/bin/pytest -p no:cacheprovider -q --doctest-modules src` gave 46
   passed, 1 skipped. Supersedes the earlier 337-test run, which predated T15
   and the scenarios under the user's increase. Run again on `af82b79`: 359
   passed; doctests 46 passed, 1 skipped.
3. Python 3.14.10 on the same tree: `UV_PROJECT_ENVIRONMENT=$TMPDIR/venv-py314
   uv run --locked --python 3.14 pytest --numprocesses auto -p no:cacheprovider
   -q` gave 359 passed (exit 0); doctests 46 passed, 1 skipped. Still valid at
   `af82b79`: `src/`, `tests/`, `uv.lock` and `pyproject.toml` are unchanged,
   and no test imports or runs anything under `scripts/`.
4. Lint on the same tree, and again on `af82b79`:
   `.venv/bin/ruff check scripts src tests`,
   `.venv/bin/ruff format --check scripts src tests` (124 files formatted),
   `.venv/bin/ty check scripts src tests` and
   `.venv/bin/interrogate scripts src tests` (100%) all pass. Earlier this
   session, `python scripts/generate_reference_docs.py`, then
   `uv run --locked prek exec prettier-markdown -- node scripts/format_markdown.mjs`,
   left no change under `docs/`. That result still holds because `src/`,
   `scripts/` and `docs/` have not changed since.
5. Stability: the new and changed suites (`tests/pydelity/assembling`,
   `tests/pydelity/translating`, `test_cli.py`, `report`, `test_api.py`) passed
   118 of 118 five times in a row with `--numprocesses auto`, and
   `test_reruns.py` passed 10 of 10 parallel runs alone. One run of
   `tests/pydelity/assembling` while it was being written had one failure. That
   run overlapped another writer adding tests to the same folder (the folder's
   test count changed from 32 to 41 between runs), and the failure did not
   recur in any later run, so it is attributed to the files changing mid-run,
   not to the tests.
6. Negative controls, scratch pytest plugins outside the repository, each
   patching one behavior for one run of the named test (selected by
   `NEGATIVE_CONTROL` or `CONTROL`). Each test fails under its control and
   passes without it:
   - `$TMPDIR/negctl/negative_controls.py`: `dehyphenate` as a space fails J01;
     `newline` cell join as a space fails J03; no `references` check fails A01;
     no `tree` check fails A07; no `plain_versions` check fails A11; a failing
     correction marked applied fails A20. Two first-draft controls passed, which
     showed A01's first answer failing two checks and J03's control patching an
     unused path; A01 was tightened so only `references` fails, and J03's
     control replaced.
   - `$TMPDIR/negctl_chains/`: markers left without their unit fails J06; every
     column span forced to 1 fails J07; no box links fails J08; no offered
     figures fails J09; no container links fails J10; `no_space` as a space
     fails J11; no piece problem detected fails J12 (`KeyError`); no outline
     ancestors, and separately no label fallback for a heading without text,
     each fail J13.
   - `$TMPDIR/negctl_assembly/`: a null plain-version answer given no copy fails
     A10; held plain versions dropped fails A12; `keep_page_furniture` forced on
     fails A13 and forced off fails A14; assembly skipped for one page fails A15;
     verifier issues dropped fails A21; assembly's page images not turned fails
     A23; units re-sorted by box position fails A24; the arbiter's answer kept
     over the verifier's correction fails A28.
   - `$TMPDIR/negctl_reruns/`: saved chain answers not loaded fails A16 and A17;
     answers not saved fails A17; a damaged document rebuilt without a warning
     fails A18; kept answers with no review not sent to the verifier fails A22.
   - The translation scenarios' controls (scratch plugin in this session's
     scratchpad, `CONTROL` variable) fail T02, T03, T05, T06, T07, T08, T10 and
     T11.
7. Wheel smoke test on `af82b79`: `uv build --out-dir $TMPDIR/smoke-dist`,
   then `.venv/bin/python scripts/smoke_installed_wheel.py --wheel
   $TMPDIR/smoke-dist/pydelity-0.4.0-py3-none-any.whl` (outside the sandbox, so
   the script's own `pip install` could download dependencies from PyPI): exit
   0, "13 of 13 checks passed". For each of anthropic and openai, the CLI run
   with `--translate-to fr` exits 0, its output folder loads with every step
   completed and every text of `document.json` translated, the Python API run
   completes and matches `load()`, pydelity is the installed copy, and each run
   sends one upload and 8 model requests, all to the stand-in. Supersedes the
   first pass's result on `990f502` (exit 1, 3 of 13 checks: the script gave
   the stand-in no outline answer and expected four model requests), which
   Developer corrected in `af82b79`. Developer's self-check also showed
   `_LOAD_CHECK` rejecting a folder with no translation and one checked for
   another language.
8. `uvx --from twine twine check` on the wheel and sdist built from `af82b79`:
   passed (exit 0).
9. Inspection: `assembling/` and `translating/` prompts, defaults and code name
   no document type or domain, hold no language word lists, and assume no
   writing direction (`AC-019`); `simplifier_instructions` states the aim
   generally, with no particular mark, notation or example (`AC-096`); assembly
   does no hint comparison of its own, sends the survey's hints to the arbiter
   and outliner as context, and lists hint differences only through page-break
   verification, as the design's Review issues section lists (`AC-050`). The
   new test files hold no workflow identifiers (searched for AC/DEV IDs,
   scenario IDs, step numbers, cycle words and dates).
10. Second reverification on `3196c3f`, tests `67acfd8ca54afa25`:
    - Before the new tests: `.venv/bin/pytest --numprocesses auto -p
      no:cacheprovider -q` gave 359 passed; doctests 49 passed, 1 skipped. No
      existing test needed a change.
    - Python 3.13 with the new tests: same command, 366 passed, 0 failed, 0
      skipped (exit 0). Doctests: 49 passed, 1 skipped.
    - Python 3.14.10: `UV_PROJECT_ENVIRONMENT=/tmp/claude-501/venv-py314 uv run
      --locked --python 3.14 pytest --numprocesses auto -p no:cacheprovider -q`
      (outside the sandbox, which blocks uv's cache lock): 366 passed (exit 0);
      doctests 49 passed, 1 skipped.
    - Stability: `tests/pydelity/assembling`, `tests/pydelity/translating`,
      `test_cli.py`, `report` and `test_api.py` passed 125 of 125 five times in
      a row with `--numprocesses auto`.
    - Lint: `.venv/bin/ruff check scripts src tests`, `ruff format --check
      scripts src tests` (124 files), `ty check scripts src tests` and
      `interrogate scripts src tests` (100%) all pass, after formatting the two
      test files and annotating two list literals.
    - Reference pages: `git archive HEAD` into `/tmp/claude-501/refcheck`,
      `python scripts/generate_reference_docs.py` there, then the pinned
      Prettier 3.10.1 through `uv run --locked prek exec prettier-markdown --
      prettier --write` on its reference pages (outside the sandbox, for prek's
      cache): no difference from `docs/src/content/docs/reference` at `HEAD`.
    - Wheel: `uv build --out-dir /tmp/claude-501/smoke-dist`, then
      `.venv/bin/python scripts/smoke_installed_wheel.py --wheel
      /tmp/claude-501/smoke-dist/pydelity-0.4.0-py3-none-any.whl` (outside the
      sandbox, for PyPI): exit 0, 13 of 13 checks, each provider's CLI and API
      runs completing every step through translation with one upload and 8 model
      requests to the stand-in. `uvx --from twine twine check` on the wheel and
      sdist: passed. macOS arm64 only.
11. Negative controls for the new scenarios: scratch plugin
    `negctl_dev014.py` in this session's scratchpad (outside the repository),
    loaded with `-p negctl_dev014` and chosen by `CONTROL`, each putting back one
    behavior from before `3196c3f`. Each test fails under its control and all
    seven rows pass with no control:
    - `repeat_join_applied` (the old `_join`, a `repeat` text join applied, no
      issue) fails J14: the unit holds "The committee met on" only.
    - `prompt_shows_repeat` (the chain request shows the raw `text_join`) fails
      J14 at its `"text_join": null` assertion.
    - `newline_trims_indentation` (the old `_join`) fails J15.
    - `old_merged_row_check` (only "exactly one row holds cells of both") fails
      J16, J17 and J18: each first answer is kept with no retry.
    - `no_append_rows_fallback` (a `merge_split_row` with no later cell left
      still checked as a merge) fails J19: three joiner requests instead of one.
    - `old_estimate` (the old `new` flag and the `AssemblyError` fallback) fails
      A29: the estimate lists assembly and translation.
12. `gh api repos/IDinsight/pydelity/rules/branches/main` (outside the sandbox,
    whose proxy fails TLS for `gh`): required status checks "Lint and test" and
    "TruffleHog secret scan". `gh pr list --head tz6/step4`: PR 23 closed,
    PR 24 merged, none open, so no CI run exists for `3196c3f`.
13. CI on draft pull request 30 (`gh pr checks 30`, `gh run view`, outside the
    sandbox): run `46761204095`, event `pull_request`, head `beef245`,
    conclusion success. `main` is at `6875199`, the merge base, so the merge
    commit CI checked out holds `beef245`'s tree: `3196c3f`'s source with
    tests `67acfd8ca54afa25`. `Wheel install (ubuntu-latest)` (image
    `ubuntu-26.04`, CPython 3.13.18) and `Wheel install (windows-latest)`
    (`windows-2025-vs2026`, CPython 3.13.17) each built the wheel and sdist and
    logged "13 of 13 checks passed"; `Wheel install (macos-latest)`,
    `Lint and test (Python 3.13)`, `Test (Python 3.14)`, the "Lint and test"
    gate, "TruffleHog secret scan" and "Build the docs" passed.

14. Third reverification on `2f35ab8` with tests `cb1cf873c94e5ae3` (SHA-256 of
    `git diff 2f35ab8 -- tests`: 230 lines added, 15 removed, in
    `assembling/test_chains.py`, `costs/test_budget.py`,
    `extracting/test_extraction.py`, `extracting/test_validators.py`,
    `report/test_html.py`, `test_api.py` and `translating/test_translation.py`),
    2026-12-02:
    - Before any test change: `.venv/bin/pytest --numprocesses auto -p
      no:cacheprovider -q` gave 346 passed, 20 failed, the 20 the handoff names,
      each a figure without `description_language`. The 11 figure literals in
      those tests gained `"description_language": "en"`, the language of their
      English descriptions; no assertion changed. Then 366 passed.
    - Python 3.13 with E1–E4: same command, 369 passed, 0 failed, 0 skipped.
      Doctests (`--doctest-modules src`): 51 passed, 1 skipped.
    - Python 3.14.10: `UV_PROJECT_ENVIRONMENT=/tmp/claude-501/venv-py314 uv run
      --locked --python 3.14 pytest --numprocesses auto -p no:cacheprovider -q`
      (outside the sandbox): 369 passed; doctests 51 passed, 1 skipped. The
      environment's editable install links each module to `src/`.
    - Stability: `tests/pydelity/extracting`, `assembling`, `translating`,
      `costs`, `report` and `test_api.py` passed 180 of 180 five times in a row
      with `--numprocesses auto`.
    - Lint: `ruff check`, `ruff format --check` (124 files), `ty check` and
      `interrogate` (100%) on `scripts src tests` all pass.
    - Reference pages: `git archive HEAD` into `/tmp/claude-501/refcheck3`,
      `scripts/generate_reference_docs.py` there, then `uv run --locked prek
      exec prettier-markdown -- prettier --write` on its reference pages
      (outside the sandbox): no difference from
      `docs/src/content/docs/reference` at `HEAD` (an untracked local `.claude`
      folder there is not a page).
    - Wheel: `uv build --out-dir /tmp/claude-501/smoke-dist3`, then
      `.venv/bin/python scripts/smoke_installed_wheel.py --wheel
      /tmp/claude-501/smoke-dist3/pydelity-0.4.0-py3-none-any.whl` (outside the
      sandbox, for PyPI): exit 0, 13 of 13 checks, each provider's CLI and API
      runs completing every step through translation with one upload and 8
      model requests to the stand-in. `uvx --from twine twine check`: wheel and
      sdist passed. macOS arm64 only.
15. Negative controls for E1–E4: scratch plugin `negctl_rework11.py` in this
    session's scratchpad (outside the repository), loaded with `-p
    negctl_rework11` and chosen by `CONTROL`, each putting back one behavior
    from before `2f35ab8`. Each test fails under its control for the intended
    reason, and all four pass with no control:
    - `share_one` (a possible chain counted in full) fails E1: the quarter's
      four times no longer equals a chain's expected cost.
    - `no_description_check` (the item's tag only) fails E2: no failure for
      `seal`.
    - `missing_field_loads` (a figure without the field loads) fails E3: no
      warning and no new extraction.
    - `item_language_for_description` (the description in the item's language)
      fails E4: no translator request.
    - `no_standard_form` (tags copied as given) fails E4: the page file holds
      `AR`.
16. `AC-100` measurement, scratch scripts `ac100_measure.py` and
    `ac100_patched.py` in this session's scratchpad, run with no API key set
    and with `PYTHONPATH` set to `git archive` copies of `src/` at `2f35ab8`,
    `e46a527` and `beef245` (each run printed its `pydelity.__file__` from that
    copy). Each copies the six folders of
    `pydelity-output/real-0.5.0/default/` (made with default settings and
    `pause` off, as their `run.json` records) and calls `pydelity.aestimate`
    with the run's PDF, default settings and `pause=False`. No request is made.
    - Spend: the folders' `cost.jsonl` assembly lines total $1.545433.
    - Before page files exist (only `pdf_facts.json` and `pdf_survey.json`):
      `2f35ab8` $1.904975 (slides 0.708, CAPS excerpt 0.418, W-9 0.410, Arabic
      0.162, Chinese 0.124, gazette 0.083); `beef245` $7.762356.
    - Once page files and verdicts exist: `2f35ab8` cannot read the folders'
      page files that hold figures (no `description_language`), so
      `ac100_patched.py` gives each such figure the item's language (or
      `und`), 20 figures in four folders, and refreshes each verdict file's
      page-file digests and fingerprint with pydelity's `_break_fingerprint`.
      The survey, extraction and page-break steps are then reused, and
      assembly's expected cost totals $1.431100 (0.275, 0.432, 0.432, 0.108,
      0.102, 0.082). `e46a527`, whose estimate code is the same as
      `2f35ab8`'s (`git diff e46a527 2f35ab8` is empty for `costs/`,
      `pipeline/`, `assembling/assembly.py` and `api.py`), gives $1.431096 on
      the unpatched copies. `beef245`: $3.560856. Run on the unpatched copies,
      `2f35ab8` re-extracts the four folders' pages in its estimate and totals
      $1.941015.
    - `max_usd` and `requests_max` at `e46a527` equal `beef245`'s for every
      folder in both forms.
    - Developer's plan gives the second total as $1.433096; its per-PDF figures
      add up to $1.431, as here. The difference is in the plan's sum only.
17. `gh api repos/IDinsight/pydelity/rules/branches/main` (outside the
    sandbox): required checks "Lint and test" and "TruffleHog secret scan".
    `.github/` is unchanged since `beef245`. Draft pull request 30 is closed at
    `b50aa19` and CI runs only on pull requests to `main`, so no CI run exists
    for `2f35ab8`.
18. Inspection: `verify_page` and `extract_page` both build their rules with
    `_rules`, so the extraction verifier gets the new sentences on a figure's
    two languages, which name no language. `check_languages` stays in
    extraction's checks. The test changes hold no workflow identifiers.
19. Fourth reverification, `1c8caa3` with tests `c3073538570f9c36`
    (`git diff 1c8caa3 -- tests`: 1,517 lines added and 13 removed, in
    `assembling/conftest.py`, `assembling/test_chains.py`,
    `extracting/conftest.py`, `extracting/test_extraction.py`,
    `extracting/test_text_layer.py`, `extracting/test_validators.py`,
    `report/test_html.py`, `test_api.py`, `translating/test_translation.py`,
    `verifying/test_validators.py` and `verifying/test_verification.py`):
    - Before any test change: `HEAD`'s committed tests, from a `git archive
      HEAD` copy in `/tmp/claude-501/refcheck4`, run with this repository's
      `.venv` (its editable install imports the unchanged `src/`):
      `.venv/bin/pytest -p no:cacheprovider --numprocesses auto -q` gave 253
      passed, 104 failed and 12 errors, the 116 the handoff lists. Each is a
      replaced contract: a table piece without `continuing_cells`, a figure
      without `cell`, a `PageText` without `images`, a hint list without
      `images_dropped`, or the reworded `joins` message for a repeat in
      `cell_joins`. The fixtures and literals gained `continuing_cells` (`[]`
      for `append_rows` and `merge_split_row`, else null), `"cell": None` and
      `images=()`, three hint lists gained `images_dropped`, and the message
      took its new wording; no assertion was weakened. Then 369 passed.
    - Python 3.13 with W01–W33: `.venv/bin/pytest --numprocesses auto -q -p
      no:warnings`: 400 passed, 0 failed, 0 skipped. Doctests
      (`--doctest-modules src`): 52 passed, 1 skipped.
    - Python 3.14.10: `UV_PROJECT_ENVIRONMENT=/tmp/claude-501/venv-py314 uv run
      --locked --python 3.14 pytest --numprocesses auto -q -p no:warnings`
      (outside the sandbox, for the uv cache): 400 passed.
    - Stability: the full suite passed 400 of 400 five times in a row with
      `--numprocesses auto`.
    - Lint: `ruff check`, `ruff format --check` (124 files), `ty check` and
      `interrogate` (100%) on `scripts src tests` all pass. `ty` first flagged
      the new `_plan_pages` helper's `list` parameter type, which now takes a
      `Sequence`.
    - The runs in EE 19 and EE 20 were on the tests before one move: the
      new `images_dropped` test in `extracting/test_extraction.py` was then
      moved, unchanged, to its alphabetical place. On the final tests
      (`c3073538570f9c36`), the Python 3.13 suite (400 passed), `ruff check`,
      `ruff format --check` and `ty check` were run again and pass.
    - Reference pages: `git archive HEAD` into `/tmp/claude-501/refcheck4`,
      `uv run --locked python scripts/generate_reference_docs.py` there, `git
      init` there (`prek` needs a repository), then `uv run --locked prek exec
      prettier-markdown -- prettier --write docs/src/content/docs/reference`
      (outside the sandbox): no difference from
      `docs/src/content/docs/reference` at `HEAD` (an untracked local `.claude`
      folder there is not a page).
    - Wheel: `uv build --out-dir /tmp/claude-501/smoke-dist4`, then
      `.venv/bin/python scripts/smoke_installed_wheel.py --wheel
      /tmp/claude-501/smoke-dist4/pydelity-0.4.0-py3-none-any.whl` (outside the
      sandbox, for PyPI): exit 0, 13 of 13 checks, each provider's CLI and API
      runs completing every step through translation with one upload and 8
      model requests to the stand-in. `uvx --from twine twine check`: wheel and
      sdist passed. macOS arm64 only.
20. Negative controls for W01–W33: scratch plugin `negctl_rework12.py` and
    runner `run_controls.sh` in this session's scratchpad (outside the
    repository), loaded with `-p negctl_rework12` and chosen by `CONTROL`,
    each taking out one rule or putting back one behavior from before the
    rework, over the 31 new test rows. With no control all 31 pass. Each
    control fails exactly the rows named, for the intended reason (checked on
    W03, W08, W09, W22 and W29), and no other:
    - `no_continuing_cells` (assembly applies no continuing cell): W01–W07
      (W03's table rows differ from the expected rows).
    - `no_spanning_rules`: W04–W06. `no_reach_rule`: W06.
    - `first_piece_role` (role and label from the first piece): W08 (role
      `heading`).
    - `no_figure_cell` (page files record no cell): W09–W11 (W09's page file
      holds null). `nothing_placed`: W09–W11. `placed_figure_named_ok`: W11.
    - `no_earlier_cell_rule`: W12, W13. `no_later_cell_rule`: W14, W15, W17.
      `no_named_twice_rule`: W16. `no_continuing_repeat_rule`: W18, W19.
      `continuing_cells_not_compared`: W20, W21.
    - `old_verdict_loads` (a piece without the field loads): W22 (no warning).
      `old_page_file_loads` (a figure without `cell` loads): W26.
    - `no_figure_cell_check`: W23–W25 (one test).
    - `small_images_kept` (no 18-point floor): W27, W28.
      `unrotated_image_boxes` (no rotation matrix): W28 only.
    - `no_images_hint`: W29, W30. `figure_ignored`: W31.
      `whole_page_image_counts`: W32. `outside_counts`: W33.
    Three first-draft controls were wrong and were fixed before these
    results: `pymupdf.Matrix()` is the zero matrix rather than the identity,
    so it failed W27, W29 and W30 too; the two loader controls rewrote files they
    did not change, which changed page-file digests and failed W22 under
    `old_page_file_loads`; and the three hint controls gave a shorter message,
    which failed W29 and W30.
21. Inspection, `1c8caa3`:
    - A decision at a break whose judgments differ (`assembling/llm.py`) uses
      `create_break_agent` and `run_break_checks`, page-break verification's
      own rules and checks, so a decision's continuing cells meet W12–W19's
      rules; `assembling/llm.py` and `assembly.py` are unchanged by the
      rework.
    - `extracting/prompts.py`'s rules ask for each picture in a table cell as
      a figure item after its table, with its cell; `extract_page` and
      `verify_page` share `_rules`.
    - `_figure_cell` stores null for a table ref naming no item, as for
      `caption_of`; `_placed_cells` keeps a figure only when its table, row
      and cell exist; `_placed_in` lists a placed figure only in a slot whose
      sources hold its page cell, so one whose page cell a verdict leaves out
      is listed by no cell. DEV-019 claims these; no scenario covers the last.
    - Developer's DEV-017 to DEV-019 claims match the code and these results.
      Its scratch `check_dev_*` scripts are not used as evidence. The test
      changes hold no workflow identifiers.

22. Fifth reverification, before any test change: `.venv/bin/pytest
    --numprocesses auto -p no:cacheprovider -q -p no:warnings` on `c5fdd7a`
    gave 397 passed and 3 failed, the rows `it holds another earlier cell`,
    `it sits apart from its later cell` and `it ends above rows of the cells
    beside it` of
    `test_a_spanning_cell_that_breaks_its_rules_is_sent_back_with_what_it_breaks`.
    Each answer still failed `verdict_joins` once and was sent back, with the
    design's reworded messages. The three rows now look for the new messages,
    W04 for both of its own (page order and one cell per page row); no
    assertion was weakened. Then all four rows pass.
23. Fifth reverification, `c5fdd7a` with tests `7f1fc8c50599e2e4`:
    - Python 3.13: `.venv/bin/pytest --numprocesses auto -p no:cacheprovider
      -q -p no:warnings`: 412 passed, 0 failed, 0 skipped. Doctests
      (`--doctest-modules src`): 52 passed, 1 skipped.
    - Python 3.14.10: `UV_PROJECT_ENVIRONMENT=/tmp/claude-501/venv-py314 uv run
      --locked --python 3.14 pytest --numprocesses auto -q -p no:warnings -p
      no:cacheprovider` (outside the sandbox, for the uv cache): 412 passed.
    - Stability: the full suite passed 412 of 412 five times in a row with
      `--numprocesses auto`.
    - Lint: `ruff check`, `ruff format --check` (124 files), `ty check` and
      `interrogate` (100%) on `scripts src tests` all pass, after `ruff format`
      on the test file.
    - Reference pages: `git archive HEAD` into `/tmp/claude-501/refcheck5`,
      `git init` there, `uv run --locked python
      scripts/generate_reference_docs.py`, then `uv run --locked prek exec
      prettier-markdown -- prettier --write docs/src/content/docs/reference`
      (outside the sandbox): no difference from
      `docs/src/content/docs/reference` at `HEAD` (the untracked local
      `.claude` folder there is not a page).
    - Wheel: `uv build --out-dir /tmp/claude-501/smoke-dist5`, then
      `.venv/bin/python scripts/smoke_installed_wheel.py --wheel
      /tmp/claude-501/smoke-dist5/pydelity-0.4.0-py3-none-any.whl` (outside the
      sandbox, for PyPI): exit 0, 13 of 13 checks, each provider's CLI and API
      runs completing every step through translation with one upload and 8
      model requests to the stand-in. `uvx --from twine twine check`: wheel and
      sdist passed. macOS arm64 only.
24. Negative controls for S01–S12: scratch plugin `negctl_frame2.py` and runner
    `run_controls.sh` in this session's scratchpad (outside the repository),
    loaded with `-p negctl_frame2` and chosen by `CONTROL`, each putting back
    one rule from before `c5fdd7a` or taking one rule out, over the 16 rows of
    S01–S12 and W04–W07. With no control all 16 pass. Each control fails the
    rows named and no other:
    - `reach_counts_spanning` (the old reach rule, other spanning cells
      counted): S01 (three joiner requests, the chain split, as in ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-003).
    - `first_continuing_only` (one continuing cell per chain): S01–S05, S08.
    - `no_other_cell_rule` (the old "holds no other cell of the earlier table"):
      S03 and S06 (three joiner requests, the chain split, as in ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-004).
    - `one_piece_tables` (cells only of one piece's two tables): S03–S05, S08.
    - `no_follow_back` (`stands_on` stops at a left-out `repeat` cell): S05 and
      S08.
    - `no_holding_fallback` (no table unit found from spanning cells): S07.
    - `no_copied_check`: S09. `reach_later_only` (the reach checked on the later
      pages only): S10. `left_out_not_counted` (a left-out later cell is not a
      page cell): S11. `no_unit_check`: S12 (no request sent back).
    - `old_verdict_rules` (the page-break rules without the last-row
      sentence): S06, at its judge-request assertion.
    The failure reasons were checked on S01, S03, S05, S06, S07 and S12.
25. Inspection, `c5fdd7a`:
    - `assembling/prompts.py`: the chain rules' `continuing_cells` item says
      what decision 23 says: one spanning cell per label in the table unit that
      holds both tables, sources page by page and top to bottom on each page,
      over any number of breaks whether a middle page gives the column as one
      cell or one per row, a label inside another with its own spanning cell,
      `row_span` over its rows on every page, every other cell in its own row.
      `verifying/prompts.py` adds the last-row sentence (S06 sees it in the
      judge request). Both steps' `PROMPT_VERSION` stays 1.
    - The `check_verdict_joins` docstring states the rules **Checks** gives,
      and `assembly-checks.md` is generated from it (EE 23).
    - The `null` join's separator-or-space rule that **Joining text** now
      states is `_joined_text`'s behavior since the chain joiner was built
      (`9779450`); S03, S04 and S06 exercise it.
    - Developer's DEV-020 claims (`stands_on`, `_repeated_cells`,
      `_cell_joins`, the `verdict_joins` helpers, the three failing tests)
      match the code and these results. Its scratch `check_dev_020.py` and the
      Reviewer's reproducers are not used as evidence. The test changes hold
      no workflow identifiers.

26. Sixth reverification, 2026-12-03, before any test change: `.venv/bin/pytest
    --numprocesses auto -p no:cacheprovider -q -p no:warnings` on `91d6d0c`
    (tests `7f1fc8c50599e2e4`, Python 3.13.9): 412 passed, 0 failed, exit 0.
    No existing test checks the merged row's old wording or the new
    "goes on from the left-out cell" and "cells only of" messages.
27. Sixth reverification, `91d6d0c` with tests `09d0a8f4d96afcb5` (SHA-256 of
    `git diff 91d6d0c -- tests`: 649 lines added in
    `assembling/test_chains.py`, nothing removed):
    - Python 3.13.9: `.venv/bin/pytest --numprocesses auto -p no:cacheprovider
      -q -p no:warnings`: 420 passed, 0 failed, 0 skipped. Doctests
      (`--doctest-modules src`): 52 passed, 1 skipped.
    - Python 3.14.10: `UV_CACHE_DIR=$TMPDIR/uv-cache
      UV_PROJECT_ENVIRONMENT=$TMPDIR/venv-py314 uv run --locked --python 3.14
      pytest --numprocesses auto -q -p no:warnings -p no:cacheprovider` (inside
      the sandbox, uv's cache moved to the scratch folder; running outside the
      sandbox was refused): 420 passed. The environment's editable install
      links each module to `src/` (checked on `assembling/validators.py`).
    - Stability: the full suite passed 420 of 420 five times in a row with
      `--numprocesses auto`.
    - Lint: `ruff check`, `ruff format --check` (124 files), `ty check` and
      `interrogate` (100%) on `scripts src tests` all pass.
    - Reference pages: `git archive HEAD` into `$TMPDIR/refcheck6`, `git init`
      there, `.venv/bin/python scripts/generate_reference_docs.py` (16 pages),
      then `uv run --locked prek exec prettier-markdown -- prettier --write
      docs/src/content/docs/reference` with `PREK_HOME` and `UV_CACHE_DIR` in
      the scratch folder: no difference from `docs/src/content/docs/reference`
      at `HEAD` (the untracked local `.claude` folder there is not a page).
    - Wheel: `uv build --out-dir $TMPDIR/smoke-dist6`, then
      `PIP_USE_DEPRECATED=legacy-certs .venv/bin/python
      scripts/smoke_installed_wheel.py --wheel
      $TMPDIR/smoke-dist6/pydelity-0.4.0-py3-none-any.whl` inside the sandbox
      with PyPI allowed: exit 0, 13 of 13 checks, each provider's CLI and API
      runs completing every step through translation with one upload and 8
      model requests to the stand-in. The first attempt without
      `legacy-certs` failed in pip's install (`OSStatus -26276`, the sandbox
      blocking the system trust store); `legacy-certs` keeps TLS verification
      with pip's bundled certificates. `uvx --from twine twine check`: wheel and
      sdist passed. macOS arm64 only.
28. Negative controls for R01–R08: scratch plugin `negctl_split_rows.py` and
    runner `run_controls.sh` in this session's scratchpad
    (`/private/tmp/claude-501/s/980260810213/scratchpad/negctl/`, outside the
    repository), loaded with `-p negctl_split_rows` and chosen by `CONTROL`.
    With no control all 8 rows pass. Each control fails the rows named and no
    other of the 8, for the reason checked with `--tb=line`:
    - `old_validators` (`check_verdict_joins` from `8030c1d`, before DEV-021):
      all 8. R01–R05 ask the joiner 3 times and the chain stays split, as in
      ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/final-deliverable.md#F-002;
      R06 and R07 send back the right answer too; R08's wrong answer is kept
      on the first request.
    - `no_split_tables` (a spanning cell may hold no split row's tables): all
      8, each by 3 joiner requests.
    - `covered_ignored` (the merged row does not count the spanning cells over
      it): all 8, each by 3 joiner requests.
    - `split_tables_any_rows` (a spanning cell may hold every split row's
      tables, wherever the merged row is): R06 only, its message missing.
    - `covered_any_rows` (the merged row counts every spanning cell of the
      unit): R07 only, its message missing.
    - `no_later_anchor` (a continuing cell that stands on none has no anchor):
      R03 (3 joiner requests) and R08 (wrong answer kept).
29. Inspection, `91d6d0c`:
    - `assembling/prompts.py`: the joins paragraph says a split row's two
      label cells join by `cell_joins` unless a continuing cell of the same
      piece names either cell, as **Joining text** does; the `merge_split_row`
      item counts the spanning cells whose rows include the merged row and
      falls back to `append_rows` as **Checks** says; the `continuing_cells`
      item adds decision 23's split-row sentence and the later-cell spanning
      cell for a continuing cell whose earlier cell is left out.
      `PROMPT_VERSION` stays 1, as the design says.
    - The `check_verdict_joins` docstring states the rules **Checks** gives,
      and `assembly-checks.md` is generated from it (EE 27).
    - `assembling/chains.py` is unchanged since `c5fdd7a`, so
      `ChainContext.joins` is too, as build step 17 says. `_split_cells` is
      unchanged since DEV-020: it leaves out of the split row the cells the
      piece's own continuing cells name, as the prompt and docstring say. The
      revised **Checks** names that exclusion only in its `append_rows`
      fallback. Such a cell is in a spanning cell or left out. When the merged
      row holds another cell of that page row, the reach rule makes the
      spanning cell cover the merged row, so the merged row's first rule gives
      the same result either way. Not a defect: the prompt, docstring and code
      agree, and W03 exercises the case.
    - Developer's DEV-021 claims (`_Continuing.anchor`, `_copied_problems`,
      `_goes_on`, `_merged_row`, `_rows_with_both`, `_split_tables`, the
      merged row's `covered` atoms, the new messages) match the code and these
      results. Its scratch `check_dev_021.py`, `recheck_caps.py` and
      `recheck_caps_natural.py` are not used as evidence. The test changes
      hold no workflow identifiers.
30. Seventh reverification, 2026-12-03, before any test change:
    `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q -p no:warnings`
    on `5d31512` (tests `09d0a8f4d96afcb5`, Python 3.13.9): 295 passed, 125
    failed, the count and cause DEV-022 records (the stand-in answers a
    streamed assembly request with a whole JSON body).
31. Same command on `5d31512` with the stand-in's streamed replies (`git diff
    5d31512 -- tests` SHA-256 `e1e12c0bc5039a34`, `mock_providers.py` only):
    420 passed, 0 failed. No test changed.
32. Prototypes of V01–V09 in the session scratchpad
    (`/private/tmp/claude-501/s/201647065600/scratchpad/proto/test_streamed.py`,
    loaded with `PYTHONPATH=. pytest -p tests.conftest -p
    tests.pydelity.assembling.conftest`): 9 passed. Not evidence; they show the
    scenarios are feasible against the stand-in. One finding for V03: an
    outline request cut off while a plain-version stream is open records that
    stream with the usage it gave (3,000 and 1 tokens), as decision 26 says.

33. V01–V09 written in `assembling/test_assembly.py` (V01–V05, V09) and
    `assembling/test_reruns.py` (V06–V08), each run alone first: 9 passed.
    Negative controls: scratch script `mutate.py` and runner
    `run_controls.sh` in this session's scratchpad
    (`/private/tmp/claude-501/s/201647065600/scratchpad/negctl/`, outside the
    repository). For each control the runner writes `git archive 5d31512 src`
    to a scratch folder, changes one thing there, and runs the nine rows with
    `PYTHONPATH` pointing at that copy (each run printed the copy's
    `pydelity.__file__`), `-k` selecting the nine, `--tb=line`. The
    application source in the checkout is not touched. With no change all 9
    pass. Each control fails the rows named and no other of the 9, for the
    reason checked:
    - `old_limit` (`max_output_tokens` default 32,000): V01, V02 (limit), V03
      (message gives 32,000), V09 (no `BudgetExceededError`: $1 covers a
      32,000-token request).
    - `old_timeout` (`request_timeout_seconds` default 900): V01, V02.
    - `no_stream` (no event handler for assembly): V01–V08 (`stream` false;
      V06, V07 complete with no error; V08 unstreamed 500s). V09 passes, as the
      reserve does not depend on streaming.
    - `all_stream` (translation streams too): V01, V02.
    - `old_ledger` (`ledger_model.py` from `2e642e6`): V06, V07 (the message
      says the retries were made). V03–V05 pass: a refused, cut-off or
      unusable answer is recorded on a clean close, before PydanticAI raises,
      as DEV-022 says.
    - `record_after_close` (DEV-022's message kept, the stream recorded only
      when it closes cleanly): V06, V07 (no ledger line for the dropped
      stream).
    - `record_twice` (each stream recorded twice): V01–V07 (line counts).
    - `never_started` (`answer_started` always false): V06, V07.
    - `always_started` (`answer_started` always true): V08 (the message says
      the answer stopped part way).
    - `no_stream_reserve` (`request_stream` holds no `max_cost` reserve): V09.
    The controls ran before one docstring line in `test_reruns.py` was
    shortened for `ruff`; no assertion changed.
34. Seventh reverification, `5d31512` with tests `5da3b72289718212`:
    - Python 3.13.9: `.venv/bin/pytest --numprocesses auto -p no:cacheprovider
      -q -p no:warnings`: 429 passed, 0 failed, 0 skipped (420 before, plus the
      9 new rows). Doctests (`--doctest-modules src`): 52 passed, 1 skipped.
    - Python 3.14.10: `UV_CACHE_DIR=$TMPDIR/uv-cache
      UV_PROJECT_ENVIRONMENT=$TMPDIR/venv-py314 uv run --locked --python 3.14
      pytest --numprocesses auto -q -p no:warnings -p no:cacheprovider`, with
      PyPI allowed through the sandbox for the fresh environment: 429 passed.
    - Stability: the full suite passed 429 of 429 five times in a row with
      `--numprocesses auto` on these tests.
    - Lint: `ruff check`, `ruff format --check` (124 files), `ty check` and
      `interrogate` (100%) on `scripts src tests` all pass. `ruff check` first
      found one docstring line over 88 characters in a new test; it was
      shortened and every check rerun.
    - Reference pages: `git archive HEAD` into `$TMPDIR/refcheck7`, `git init`
      there, `.venv/bin/python scripts/generate_reference_docs.py` (16 pages),
      then `uv run --locked prek exec prettier-markdown -- prettier --write
      docs/src/content/docs/reference` with `PREK_HOME` and `UV_CACHE_DIR` in
      the scratch folder: no difference from `docs/src/content/docs/reference`
      at `HEAD` (the untracked local `.claude` folder there is not a page).
    - Wheel: `uv build --out-dir $TMPDIR/smoke-dist7`, then
      `PIP_USE_DEPRECATED=legacy-certs .venv/bin/python
      scripts/smoke_installed_wheel.py --wheel
      $TMPDIR/smoke-dist7/pydelity-0.4.0-py3-none-any.whl` with PyPI allowed:
      exit 0, 13 of 13 checks, each provider's CLI and API runs completing
      every step through translation with one upload and 8 model requests to
      the stand-in, which now streams assembly's replies. `UV_TOOL_DIR=$TMPDIR/uv-tools
      uvx --from twine twine check`: wheel and sdist passed (the first try
      without `UV_TOOL_DIR` could not write uv's tool folder in the sandbox).
      macOS arm64 only.
35. Inspection, `5d31512`:
    - `config/schemas.py`: `AssemblyConfig.max_output_tokens` defaults to
      `128_000` and `request_timeout_seconds` to `3_600`; their docstrings
      say what `AC-116` and the design's **Settings** require, and
      `configuration.md` is generated from them (EE 34). Translation's and the
      earlier steps' settings are unchanged (`AssemblyConfig()` and
      `TranslationConfig()` give 128000, 3600, 32000 and 600). Both example
      files hold the new values, and the example-file test passes.
    - Guides, Documenter's: `guides/configuration.md` still lists
      `advanced.assembly.max_output_tokens` `32000` and
      `request_timeout_seconds` `900`, and `guides/models-and-providers.md`
      gives 900 seconds for assembly's timeout. Pending Documenter under
      `AC-116`; not a Testing gap.
    - The 128,000 figure: the `claude-api` skill's reference, cached
      2026-11-03, gives `claude-opus-5-5` a 128K output limit and says the
      SDKs need streaming for values that large; its own example sends
      `max_tokens=128000`. The request bodies recorded in V01 carry
      `max_tokens` 128000, `thinking` `{"type": "adaptive"}` and
      `output_config.effort` `high` on Anthropic, and `max_output_tokens`
      128000 with `reasoning.effort` `high` on OpenAI.
    - Developer's DEV-022 claims match the code and these results:
      `_ignore_events` and `run_agent`'s handler for assembly only,
      `request_stream`'s record on close and `answer_started`, no record for
      a request failing before its stream opens, the reserve and estimate
      following the limit with no code change. Its scratch `check_dev_022.py`
      is not used as evidence. The test changes hold no workflow identifiers.

## Open Findings and Dependencies

- Seventh reverification: no defect found. The 125 failing tests were the
  stand-in's replaced contract (whole JSON replies to streamed requests) and
  pass with its streamed replies; no test assertion was changed for them.
  Not tested, as no condition requires it: a real provider taking a
  128,000-token streamed answer within the timeout, which `AC-117`'s real
  run covers. Linux and Windows smoke runs for the current source wait for
  the next pull request's CI (see `AC-066`); not a Testing gap.
- Pending Documenter: `AC-116`'s guides (EE 35), besides `AC-068` README,
  `AC-070`–`AC-074`, `AC-101`, and the guides of `AC-102` and `AC-110`.
  Pending User: `AC-117` (CAPS Grade 3 through assembly with real Anthropic
  models and no setting changed but the pauses) and `AC-111` (the CAPS
  Grade 3 pages it names). Pending release: `AC-069`.

- Sixth reverification: no defect found. No existing test changed result at
  `91d6d0c`. Not tested, as no condition requires it to fail: an answer that
  keeps the split row's first-page label cell in the merged row and puts the
  label's other pages in a spanning cell beside it passes every check, keeping
  every piece's text (Developer's DEV-021 evidence records it; the design's
  risks name the rows-only checks as the verifier's to guard). The design's
  risk that a later cell going on from a left-out `repeat` cell joins by the
  slot's separator, not its text join, holds in R03; both are `space` there, so
  R03 does not tell them apart. Linux and Windows smoke runs for the current
  source wait for the next pull request's CI (see `AC-066`); not a Testing gap.
- Pending Documenter: `AC-068` README, `AC-070`–`AC-074`, `AC-101`, and the
  guides of `AC-102` and `AC-110` (the split-row rule, if the guides describe
  spanning cells). Pending User: `AC-075`–`AC-077` (closed in the final
  review's G-1) and `AC-111` (CAPS Grade 3 after this fix, with assembly made
  again on a copy of the folder). Pending release: `AC-069`.
- Fifth reverification: no defect found. The three failing rows were the
  replaced messages and are corrected. The design's accepted limitations (a
  continuing cell that stands on no cell is not checked; rows-only checks miss
  a cell taken from another column; a reprinted label over an empty earlier
  cell is kept twice) are not tested, as no condition requires them. Linux and
  Windows smoke runs for the current source wait for the next pull request's CI
  (see `AC-066`); not a Testing gap.
- Pending Documenter: `AC-068` README, `AC-070`–`AC-074`, `AC-101`, and the
  guides of `AC-102` and `AC-110`. Pending User: `AC-075`–`AC-077` and
  `AC-111` (after this fix, with `overwrite` on). Pending release: `AC-069`.
- Fourth reverification: no defect found. The 116 failing tests were the
  replaced contracts and are corrected. Linux and Windows smoke runs for the
  current source wait for the next pull request's CI (see `AC-066`); not a
  Testing gap. No scenario covers a placed picture whose page cell a verdict
  leaves out (EE 21, inspection only); no condition requires one.
- Pending Documenter: `AC-110`'s guides, besides the earlier `AC-068`
  (README), `AC-070`–`AC-074`, `AC-101` and `AC-102`'s guides. Pending User:
  `AC-111`, besides `AC-075`–`AC-077`. Pending release: `AC-069`.
- Third reverification: no defect found. The 20 failing tests were the
  replaced contract and are corrected. Linux and Windows smoke runs for the
  current source wait for the next pull request's CI (see `AC-066`); not a
  Testing gap.
- Pending Documenter: `AC-101`, and `AC-102`'s guides, besides the earlier
  `AC-068` (README), `AC-070`, `AC-071` (guides) and `AC-072`–`AC-074`.

- Corrected and verified at `3196c3f`: ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-001 (J14) and
  ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-002 (J15), and the review's `estimate()` (A29) and `verdict_joins` (J16–J19)
  limitations. Reviewer closes the findings.
- Resolved: the review's `AC-066` gap. The Linux and Windows smoke runs pass
  on draft pull request 30 (EE 13).
- Pending Documenter: `AC-068` (README), `AC-070`, `AC-071` (guides),
  `AC-072`–`AC-074`. Pending User: `AC-075`–`AC-077`. Pending release:
  `AC-069`.

## Resume or Handoff

### Seventh reverification (complete)

Assignment: `FULL`, target `NONE`, at `5d31512`, as a rerun state of recovery
frame 2 (the thirteenth user rework, owner Scoper, `RerunThrough:
DOCUMENTING`, `ResumeAt: REVIEWING_FINAL`), with frame 1 below it. Mode
`REVERIFY`: the acceptance set gains `AC-114` to `AC-117`. Tester had no
unfinished assignment when frame 2 was pushed (the sixth reverification was
`COMPLETE`), so no suspended assignment applies.

Done: the stand-in's streamed replies (EE 31), the prototypes (EE 32), V01–V09
with their controls under the seventh user addition (EE 33), the full suite,
stability, lint, reference pages, wheel and `twine check` (EE 34), and the
inspection of `AC-116` and DEV-022's claims (EE 35). Every current AC is
verified or pending its later owner with the evidence named. No defect, no
Tester-owned obligation and no blocking question remains.

Handoff: `FORWARD` from `TESTING` to Reviewer, review kind `IMPLEMENTATION`,
as the next rerun state of frame 2 (`RerunThrough: DOCUMENTING`), frame 1
kept below it. Tester's changes in `tests/` are not committed.

### Sixth reverification (complete)

Assignment: `FULL`, target `NONE`, at `91d6d0c` with tests
`09d0a8f4d96afcb5` (uncommitted), as a rerun state of recovery frame 2 (the
final review's ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/final-deliverable.md#F-002, owner Architect, `RerunThrough: DOCUMENTING`,
`ResumeAt: REVIEWING_FINAL`), with frame 1 below it. Mode `REVERIFY`. Tester
had no unfinished assignment when frame 2 was pushed (the fifth
reverification was `COMPLETE`), so no suspended assignment applies.

Reconciliation:

- DEV-021 gives a continuing cell that stands on none an anchor in its kept
  later cell, lets a spanning cell hold the tables of a split row whose merged
  row lies within its rows, and counts the cells of spanning cells over the
  merged row in the merged row's first rule. It rewords the chain rules. Scope
  and context are unchanged, so the acceptance set is too; the design changes
  `AC-107`'s criterion. Every earlier scenario passes unchanged at `91d6d0c`
  (EE 26, EE 27), so its evidence holds. EE 23's suite, lint, reference and
  wheel results are replaced by EE 27.
- New evidence: R01–R08 with controls (EE 28) and inspection (EE 29), under
  the user's sixth budget increase. R01–R05 are build step 17's shapes, R06
  and R07 the two failures the `AC-107` criterion adds, and R08 the copied-row
  rule for a later-cell anchor, the shape of the CAPS Grade 3 saved answer.
- Developer's `COMPLETE` plan and DEV-021 were checked against the code and
  EE 26–29.

Conclusion: Testing is complete for the full assessment (`FULL`, target
`NONE`) of `91d6d0c`'s source with tests `09d0a8f4d96afcb5`. Every current AC
has current Testing evidence or a recorded later-role dependency: `AC-068`
README, `AC-070`–`AC-074`, `AC-101`, `AC-102`'s and `AC-110`'s guides
(Documenter), `AC-075`–`AC-077` and `AC-111` real runs (User) and `AC-069`
release (after sign-off and merge). No check is unrun, failed or flaky, no
defect is open, and no question blocks.

Handoff: Implementation Reviewer, review kind `IMPLEMENTATION`, as the next
rerun state of recovery frame 2 (frame kept, then Documenter), in a session
separate from the conversations that produced the scope, design,
implementation, tests and this report. Reviewer checks
`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/final-deliverable.md#F-002`
against R01–R05, the revised `AC-107` criterion against R01–R08 with EE 28,
and the `AC-066` reuse for Linux and Windows. The test changes are not
committed yet. Scratch plugins and scripts (EE 28) are outside the repository.

### Fifth reverification (complete)

Assignment: `FULL`, target `NONE`, at `c5fdd7a` with tests
`7f1fc8c50599e2e4` (uncommitted), as the last rerun state of recovery frame 2
(the fourth re-review's ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-003 and ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-004, owner Architect, `RerunThrough:
TESTING`, `ResumeAt: REVIEWING_IMPLEMENTATION`). Mode `REVERIFY`. Tester had
no unfinished assignment when frame 2 was pushed (the fourth reverification
was `COMPLETE`), so no suspended assignment applies.

Reconciliation:

- DEV-020 restates the spanning-cell rules of `verdict_joins` page by page,
  adds `ChainContext.stands_on` for a label reprinted on a middle page, and
  rewords the chain and verdict rules. Scope and context are unchanged, so the
  acceptance set is too; the design changes only `AC-107`'s criterion and the
  `AC-106` rule sentence. Every earlier scenario passes at `c5fdd7a` after
  W04–W06's message corrections (EE 22, EE 23), so their evidence holds. EE
  19's suite, lint, reference and wheel results are replaced by EE 23.
- New evidence: S01–S12 with controls (EE 24) and inspection (EE 25), under
  the user's fifth budget increase. S01 and S03 are the review's ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-003 and
  ../reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-004 shapes and S05–S12 the limitations the revision settles.

Conclusion: Testing is complete for the full assessment (`FULL`, target
`NONE`) of `c5fdd7a`'s source with tests `7f1fc8c50599e2e4`. Every current AC
has current Testing evidence or a recorded later-role dependency: `AC-068`
README, `AC-070`–`AC-074`, `AC-101`, `AC-102`'s and `AC-110`'s guides
(Documenter), `AC-075`–`AC-077` and `AC-111` real runs (User) and `AC-069`
release (after sign-off and merge). Developer's `COMPLETE` plan and DEV-020
were checked against the code and EE 22–25. No check is unrun, failed or
flaky, no defect is open, and no question blocks.

Handoff: recovery frame 2 (`RerunThrough: TESTING`) closes here, and the
workflow resumes at Reviewer, review kind `IMPLEMENTATION`, with frame 1 still
active, in a session separate from the conversations that produced the scope,
design, implementation, tests and this report. Reviewer rechecks
`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-003`
against S01 and
`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-004`
against S03, the settled limitations against S05–S12, and the revised
`AC-107` criterion against W01–W07 and S01–S12 with EE 24. The test changes
are not committed yet. Scratch plugins and scripts (EE 15, EE 16, EE 20, EE
24) are outside the repository.

### Fourth reverification (complete)

Assignment: `FULL`, target `NONE`, at `1c8caa3` with tests
`c3073538570f9c36` (uncommitted), as a rerun state of recovery frame 1 (the
twelfth user rework, owner Scoper, `RerunThrough: REVIEWING_FINAL`,
`ResumeAt: SYNCHRONIZING`). Mode `REVERIFY`.

Reconciliation:

- The rework adds `continuing_cells` to table pieces (verdict, checks,
  verifier comparison, report), spanning cells in assembly's prompt, joins
  and `verdict_joins`, a joined unit's role and label from its own kind, a
  figure's `cell` (extraction rules, `content`, page file, `item_line`, cell
  figures in `document.json`, `references`), `PageText.images` and the
  `images_dropped` hint. Every earlier scenario passes at `1c8caa3` after the
  116 tests' corrections (EE 19), so their evidence holds. EE 14's suite,
  lint, reference and wheel results are replaced by EE 19 for the current
  source; EE 15 and EE 16 still hold.
- New evidence: W01–W33 with controls (EE 20) and inspection (EE 21), under
  the user's fourth budget increase. W33 tests an image outside the table in
  place of the question's "page without page text" (Scenario Budget).
- Developer's DEV-017 to DEV-019 claims match the code and these results.

Conclusion: Testing is complete for the full assessment (`FULL`, target
`NONE`) of `1c8caa3`'s source with tests `c3073538570f9c36`. Every current AC
has current Testing evidence or a recorded later-role dependency: `AC-068`
README, `AC-070`–`AC-074`, `AC-101`, `AC-102`'s and `AC-110`'s guides
(Documenter), `AC-075`–`AC-077` and `AC-111` real runs (User) and `AC-069`
release (after sign-off and merge). No check is unrun, failed or flaky, no
defect is open, and no question blocks.

Handoff: Implementation Reviewer, review kind `IMPLEMENTATION`, as the next
rerun state of recovery frame 1, in a session separate from the conversations
that produced the scope, design, implementation, tests and this report.
Reviewer checks `AC-103`, `AC-104`, `AC-106`–`AC-108`, `AC-112` and
`AC-113` against W01–W33 and EE 20, `AC-110`'s reference pages against EE
19, and the `AC-066` reuse for Linux and Windows. The test changes are not
committed yet. Scratch plugins and scripts (EE 15, EE 16, EE 20) are outside
the repository.

### Third reverification (complete)

Assignment: `FULL`, target `NONE`, at `2f35ab8` with tests
`cb1cf873c94e5ae3` (uncommitted), as a rerun state of recovery frame 1
(`RerunThrough: DOCUMENTING`, `ResumeAt: REVIEWING_FINAL`). Mode `REVERIFY`.

Reconciliation:

- The rework changes extraction (a required `description_language` on
  figures, its rule, check and copy in standard form), `_figure` in
  `chains.py`, and the estimate (`costs/budget.py`, `pipeline/runner.py`).
  Every earlier scenario passes at `2f35ab8` after the 20 tests' figures gained
  the field (EE 14), so their evidence holds. EE 10's suite, lint, reference
  and wheel results are replaced by EE 14 for the current source; EE 11 and
  EE 6 still hold, since their tests and the code they control are unchanged.
- New evidence: E1–E4 with controls (EE 15) and the real-run measurement
  (EE 16), under the user's third budget increase (E4).
- Developer's DEV-015 and DEV-016 claims match the code and these results.
  Its scratch `check_dev_015.py`, `check_dev_015_direct.py` and
  `check_dev_016.py` are not used as evidence.

Conclusion: Testing is complete for the full assessment (`FULL`, target
`NONE`) of `2f35ab8`'s source with tests `cb1cf873c94e5ae3`. Every current AC
has current Testing evidence or a recorded later-role dependency: `AC-068`
README, `AC-070`–`AC-074`, `AC-101` and `AC-102`'s guides (Documenter),
`AC-075`–`AC-077` real runs (User) and `AC-069` release (after sign-off and
merge). No check is unrun, failed or flaky, no defect is open, and no question
blocks.

Handoff: Implementation Reviewer, review kind `IMPLEMENTATION`, as the next
rerun state of recovery frame 1, in a session separate from the conversations
that produced the scope, design, implementation, tests and this report.
Reviewer checks `AC-098` and `AC-099` against E2–E4, `AC-100` against EE 16
and E1, and the `AC-066` reuse for Linux and Windows. The test changes are not
committed yet. Scratch plugins and scripts (EE 15, EE 16) are outside the
repository.

### Second reverification (complete)

Assignment: `FULL`, target `NONE`, at `3196c3f`, as the last rerun state of
recovery frame 1 before `RESUME` to Reviewer. Mode `REVERIFY`.

Reconciliation:

- The rework changes only `chains.py` (joins, `apply_verdict`, `merged_rows`),
  `validators.py` (`verdict_joins` for tables), `prompts.py` (chain rules and
  the shown `text_join`), `runner.py` (estimate only) and the generated
  `assembly-checks.md`. Every earlier scenario passes unchanged at `3196c3f`
  (EE 10), so its evidence holds. EE 2–5, 7 and 8 are replaced by EE 10.
- New evidence: J14 and J15 (`AC-012`, `AC-018`, `AC-022`, `AC-080`), J16–J19
  (`AC-026`), A29 (`AC-052`), each with a negative control (EE 11), under the
  user's second budget increase. Developer's DEV-014 claims match the code and
  these results; its scratch `check_dev_014.py` is not used as evidence.
- `AC-065` is now Tester-verified (EE 12, EE 13).
- `AC-066` is verified on Linux, macOS and Windows (EE 10, EE 13), which closes
  the review's gap. The user's commit `beef245` changes only Tester's tests and
  `.standards/`, so EE 10–12 hold for it.

Conclusion: Testing is complete for the full assessment (`FULL`, target
`NONE`) of `3196c3f`'s source with tests `67acfd8ca54afa25` (`beef245`). Every
current AC has current Testing evidence or a recorded later-role dependency:
`AC-068` README, `AC-070`–`AC-074` (Documenter), `AC-075`–`AC-077` real runs
(User) and `AC-069` release (after sign-off and merge). Developer's `COMPLETE`
plan and DEV-014 were checked against the code and EE 10–11. No check is unrun,
failed or flaky, no defect is open, and no question blocks.

Handoff: recovery frame 1 (`RerunThrough: TESTING`) closes here, and the
workflow resumes at Reviewer, review kind `IMPLEMENTATION`, in a session
separate from the conversations that produced the scope, design,
implementation, tests and this report. Reviewer rechecks
`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-001`
against J14,
`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-002`
against J15, the `AC-066` gap against EE 13, and the revised design's
`verdict_joins` and estimate rules against J16–J19 and A29. Negative-control
plugins (EE 6, EE 11) are scratch files outside the repository.

### First reverification (history)

Testing was complete for the full assessment (`FULL`, target `NONE`) of
`af82b79`. Every current AC has current Testing evidence, or a recorded
later-role dependency with its owner: `AC-065` branch protection (Reviewer, on
the pull request), `AC-068` README, `AC-070`–`AC-074` (Documenter),
`AC-075`–`AC-077` real runs (User), and `AC-069` release (after sign-off and
merge). Developer's `COMPLETE` plan and its DEV-012 correction were checked
against the repository and EE 7. No check is unrun, failed or flaky, and no
blocking question remains.

Handoff: Reviewer, review kind `IMPLEMENTATION`, in a session separate from
the conversations that produced the scope, design, implementation, tests and
this report. Evidence: Acceptance Evidence and Execution Evidence above; test
paths in Scenario Budget; negative-control plugins in EE 6 are scratch files
outside the repository and are described there.

### Suspended Assignment 1

Restored on Developer's `RESUME` (recovery frame 1 closed) and completed by the
`REVERIFY` pass above; kept as history.

`Recovery Frame`: `1` `Recovery Reason`: `scripts/smoke_installed_wheel.py passes 3 of 13 checks on the built wheel: it gives the stand-in no outline answer and still expects 0.4.0's four model requests, so the installed-wheel smoke test does not run assembly and translation (AC-066).`
`Purpose`: `FULL` `Target`: `NONE`
`Assessed Inputs`: `scope 41773f28d32f413a, design 25b312a5ef078cbf, plan 159f6241b5b0269b, context 9556cdc82e3ca38a; src, scripts, docs, pyproject.toml and uv.lock at 990f502; tests dirty tree 5eaaeca14f7899b3`
`Next Action`: `On RESUME, reconcile what Developer changed (scripts/smoke_installed_wheel.py and anything else, with its content identities); build the wheel and run the smoke script again (EE 7) and twine check (EE 8); rerun EE 2–4 if src, scripts, tests or docs changed; mark AC-066; then, with no other gap, set the report COMPLETE and hand off to Reviewer (IMPLEMENTATION).`
