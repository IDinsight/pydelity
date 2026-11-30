<!-- STANDARDS
Artifact: REVIEW
Cycle: build-step-3-page-break-verification-of-20261122T170208Z-00fe2896
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `build-step-3-page-break-verification-of-20261122T170208Z-00fe2896`
`ReviewKind`: `FINAL_DELIVERABLE` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

This is the eighth pass of final review. The seventh pass passed on 2026-11-30,
popped frame 1 and resumed synchronization. Before any reconciliation ran, the
user asked for a twelfth rework of two entries under "Pushed to later steps" in
`artifacts/next_cycle_inputs.md`, which also replaces this report's wording of
the survey self-check under "The step 4 direction". Synchronizer routed it to
`DOCUMENTING` with a new frame 1 (`From: SYNCHRONIZING`, `Owner: DOCUMENTING`,
`ResumeAt: SYNCHRONIZING`). Documenter set `RerunThrough: REVIEWING_FINAL` and
handed off here, so this pass is frame 1's rerun boundary. **Eighth pass** below
lists what changed and what was rechecked. The earlier text of this paragraph,
for the passes before it, follows.

This was the seventh pass of final review. The sixth pass passed on 2026-11-29
and resumed synchronization. Synchronizer found that the user's step 4 direction
was in neither the scope nor `artifacts/next_cycle_inputs.md`
(`.standards/docs/synchronization/build-step-3-page-break-verification-of-20261122T170208Z-00fe2896.md#D-001`)
and pushed a new frame 1 (`From: SYNCHRONIZING`, `Owner: SCOPING`,
`ResumeAt: SYNCHRONIZING`, `RerunThrough: REVIEWING_FINAL`). Scoper, Architect
and Documenter followed the direction, and the user then asked for six more
checks of `next_cycle_inputs.md` (the sixth to eleventh reworks), each under a
frame 2 from this state to `DOCUMENTING` and popped when it passed. Documenter
resumed this review on 2026-11-30, so it is frame 1's rerun boundary. **Seventh
pass** below lists what changed and what was rechecked. The earlier text of this
paragraph, for the passes before it, follows.

This was the sixth pass of final review. The fourth pass passed on 2026-11-28
and handed off to Synchronizer. During synchronization the user ran the whole
CAPS PDF and asked for the fourth rework (`AC-065` to `AC-068`), which pushed
recovery frame 1 (`From: SYNCHRONIZING`, `Owner: SCOPING`,
`ResumeAt: SYNCHRONIZING`, `RerunThrough: REVIEWING_FINAL`). The fifth pass read
the user's runs on those prompts, and the user raised R-7 and asked for the
fifth rework (`AC-069` to `AC-074`), which pushed frame 2
(`From: REVIEWING_FINAL`, `Owner: SCOPING`, `ResumeAt: REVIEWING_FINAL`,
`RerunThrough: DOCUMENTING`). Documenter popped frame 2 and resumed this review
on 2026-11-29, so this review is again frame 1's rerun boundary. **Sixth pass**
below lists what changed and what was rechecked. The fifth, fourth, third and
second passes are kept beneath it, and their conclusions hold except where a
later pass says otherwise. The first pass (2026-11-22 to 2026-11-28, scope
`c0f8b54a9851b32c`, HEAD `1a0cae1`) is superseded. Its full text is in git as
`bef0daacb0a35a8b` (committed in `53e978d`), and **Progress and Conclusion**
says what carries over.

**Eighth pass** (2026-11-30, HEAD `81362c9`, clean tree, equal to
`origin/tz6/pipeline-step-3`):

- Current acceptance set: unchanged from the seventh pass. No ID added or
  retired, and the scope and design are unchanged.
- Change since `084d311`, where the seventh pass closed: `59f5027` (the
  synchronization record's 2026-11-30 note and `STATE.md`) and `81362c9` (the
  documentation record, `STATE.md` and `artifacts/next_cycle_inputs.md`). In the
  notes, one entry is added under "Pushed to later steps" ("Layout rules before
  label descriptions", after "Two box rules for the page prompt") and "A check
  of the survey's profile in code" is narrowed to the page furniture label. No
  other line changed. Nothing under `src/`, `scripts/`, `tests/`, `docs/`,
  `examples/`, `.github/`, `README.md`, `pyproject.toml` or `uv.lock` changed.
- Records, by the first 16 hex digits of their SHA-256. Each matches the
  documentation record's list for the twelfth rework:
  - scope `3565b27a97c30f79`, design `ff19a44dd8149caa`, plan
    `47aa02e052e7c726`, verification report `56ac42dcaf03ed31`, implementation
    review `f24f7d0b1d35272c`, context `0e940ffe605aecff` (all unchanged)
  - documentation record `f1adb3b8c89b524e` (`COMPLETE`, as committed in
    `81362c9`)
  - synchronization record `214a218672851ea3` (`IN_PROGRESS`, its one
    discrepancy open, with the note routing the twelfth rework)
  - this report before this pass `294cee3d56a86f8a`
  - `artifacts/next_cycle_inputs.md` `9f6277b1ca2e7559`
  - sources the two entries cite, unchanged since the sixth pass:
    `src/pydelity/extracting/prompts.py` `df861836dd8094d3` and
    `src/pydelity/surveying/schemas.py` `6ece5e586653be70`
  - `artifacts/design_brief.md` `46de720d7a0f4d25`, `README.md`
    `619edeafa74b140c` (both unchanged)
- Read in full: the diff of `next_cycle_inputs.md` against `084d311` and the
  entries around it, the documentation record's twelfth rework, and the
  synchronization record's new note.
- Project references: `NONE`.
- Session: this conversation holds the seventh pass's review history and no
  authoring history for any record or file under review. The client gives no
  metadata on the models that wrote them.
- Not checked: pull request state, as in the seventh pass. CI's evidence still
  applies (C81).

**Seventh pass** (2026-11-30, HEAD `9ceb461`, clean tree, equal to
`origin/tz6/pipeline-step-3`):

- Current acceptance set: unchanged, `AC-001` to `AC-024`, `AC-027`, `AC-028`,
  `AC-031` to `AC-035`, `AC-037` to `AC-049` and `AC-052` to `AC-074`. No ID
  added or retired. Scoper changed only the repair-pass non-goal (`1b6ba74`): no
  such pass will be built, and step 4 joins each chain of pieces with one model
  call, a box in `mismatched_boxes` included.
- Change since `992865f`, where the sixth pass closed: `aa260b8` (the
  synchronization record and `STATE.md`), `1b6ba74` (scope), `3c1d536` (design:
  the Build Plan note, two Risks entries and one Alternatives line, no decision
  changed) and `9ceb461` (documentation record and
  `artifacts/next_cycle_inputs.md`). `git diff --stat 63272a8 HEAD` lists only
  `.standards/` records and `artifacts/next_cycle_inputs.md`. Nothing under
  `src/`, `scripts/`, `tests/`, `docs/`, `examples/`, `.github/`, `README.md`,
  `pyproject.toml` or `uv.lock` changed, so the code, tests and user docs are
  the content the sixth pass assessed.
- Records, by the first 16 hex digits of their SHA-256. Each matches the
  documentation record's list for the sixth rerun to the eleventh rework:
  - scope `3565b27a97c30f79`
  - design `ff19a44dd8149caa`
  - plan `47aa02e052e7c726` (unchanged, `COMPLETE`)
  - verification report `56ac42dcaf03ed31` (unchanged, `COMPLETE`, `FULL`)
  - implementation review `f24f7d0b1d35272c` (unchanged, `COMPLETE`)
  - context `0e940ffe605aecff` (unchanged)
  - documentation record `102891eb49239cd8` (`COMPLETE`, as committed in
    `9ceb461`)
  - synchronization record `f058118259c689fa` (`IN_PROGRESS`, its one
    discrepancy open)
  - this report before this pass `b77b382d9f34d42c`
  - `artifacts/next_cycle_inputs.md` `038750a1b068b14e`, the file the eleventh
    rework checked and left unchanged
  - `artifacts/design_brief.md` `46de720d7a0f4d25`, `README.md`
    `619edeafa74b140c` (both unchanged)
- Read in full: `next_cycle_inputs.md` at HEAD, its word diff against `63272a8`,
  the scope and design diffs, the synchronization record, and the documentation
  record's sixth rerun and sixth to eleventh reworks.
- Project references: `NONE`.
- Session: this conversation was opened for this pass and holds no authoring
  history for any record or file under review. The client gives no metadata on
  the models that wrote them.
- Not checked: pull request state. `gh` could not reach GitHub from the sandbox.
  CI's evidence still applies (C77).

**Sixth pass** (2026-11-29, HEAD `63272a8`, clean tree, equal to
`origin/tz6/pipeline-step-3` and to draft pull request 20's head):

- Current acceptance set: the fifth pass's set plus `AC-069` to `AC-074`, so
  `AC-001` to `AC-024`, `AC-027`, `AC-028`, `AC-031` to `AC-035`, `AC-037` to
  `AC-049` and `AC-052` to `AC-074`. No ID retired. Scope item 9 is rewritten,
  item 7 now depends on it, and a non-goal sends the repair pass to "Pushed to
  later steps".
- Records, by the first 16 hex digits of their SHA-256. Each matches what the
  documentation record and the implementation review list:
  - scope `83f6b2494421460e`
  - design `bcaef8618a72118a` (decisions 17 and 18, decisions 3, 5, 7 and 14
    touched, **Verdict contract**, **Judge request**, **Checks and hints**,
    **Review issues**, **HTML report**, **Page extraction**, both steps'
    estimate sizes, **Build Plan**)
  - plan `47aa02e052e7c726` (`COMPLETE`, DEV-021 and DEV-022 `DONE`)
  - context `0e940ffe605aecff` (unchanged)
  - verification report `56ac42dcaf03ed31` (`REVERIFY`, `COMPLETE`, `FULL`,
    `NONE`, Execution Evidence 18)
  - implementation review `f24f7d0b1d35272c` (`COMPLETE`, no findings, L17 to
    L19 new, `AC-061` and `AC-062` left to the user's real runs, `AC-042`'s CI
    and the docs left to later phases)
  - documentation record `8268e004d0acedcc` (`COMPLETE`, as committed in
    `63272a8`)
- Change since `c0eb10f`, the fifth pass's resume HEAD: seven commits, `7363470`
  to `63272a8`. Outside `.standards/` they change:
  - `cafa54b` (DEV-021, DEV-022): `src/pydelity/extracting/prompts.py`
    `df861836dd8094d3`, `extracting/llm.py` `892627a0b675c3bc`,
    `extracting/extraction.py` `c79c4f1ead6ea53a`, `costs/budget.py`
    `0fd62b199314089c`, `verifying/schemas.py` `3c3adb0400fcbf34`,
    `verifying/prompts.py` `2bb16ac075c5f02b`, `verifying/validators.py`
    `f7ae77d67fab4e9f`, `verifying/verification.py` `f4407f42c562311f` (the
    instructions allowance 17,000 to 19,000), `review.py` `cb8197b4a49c30c6`,
    `report/html.py` `1a84013a99d5ae17`, `scripts/generate_reference_docs.py`
    `97eb7da19ea137b9`, five generated reference pages and the canned break
    answer `tests/fixtures/break_answers/irs_form_1040a_1965_scan.json`
  - `9ea00a5` (Tester): `tests/pydelity/verifying/test_validators.py`
    `ebe711528d5cab0f`, `verifying/test_verification.py` `95b9edf1e52692fa`,
    `extracting/test_extraction.py` `b6a1bbe45362e702`, `costs/test_budget.py`
    `f209dc0e35cf5039`, `report/test_html.py` `ab452fd2244d412e`
  - `63272a8` (Documenter): `guides/page-extraction.md` `414470215731519c`,
    `guides/models-and-providers.md` `e410d4a56a74547b`, `guides/page-breaks.md`
    `422eebf82b899274`, `guides/outputs.md` `9ba7aaa81f9fc607`,
    `guides/verifiers.md` `47452f1fd5543b7d`, `guides/costs.md`
    `32a4cbd807c7c2b0`, `start/first-survey.md` `98398b4854229874`, `faq.md`
    `7718eca6725f2d5d` and `artifacts/next_cycle_inputs.md` `52606ab0676af0cd`.
    `README.md` is unchanged at `619edeafa74b140c`.
  - Nothing under `src/`, `scripts/` or `tests/fixtures/` changed after
    `cafa54b`. No example, dependency, CI or release file changed. All three
    `PROMPT_VERSION`s are still 1 and `BREAK_SCHEMA_VERSION` is `"1.0"`.
- Source read: the whole `src`, `scripts` and `tests/fixtures` diff
  `c0eb10f..HEAD` (page extraction's neighbors, labels, rules and image count;
  `MismatchedBox`, the "Boxes in two forms" rule, `_box_form`,
  `_box_duplicates`, `_mismatched_box_problems`, `_box_issue`, `_box_issues`,
  `review_issues` and both of its callers; the report card), and around it
  `_saved_break`, which warns on a damaged verdict file and judges the break
  again.
- Docs read: the whole diff `c0eb10f..HEAD` of the guides, start page, FAQ and
  `next_cycle_inputs.md`, and every quoted estimate line in the docs.
- Project references: `NONE`.
- Session: this conversation was opened fresh for this pass and holds no
  authoring history for any record or file under review. The client gives no
  metadata on the models that wrote them.
- Real runs: none on the changed requests. No file under `pydelity-output/` is
  newer than `src/pydelity/extracting/llm.py` (written 20:02 UTC). The newest
  folders are C53's and C54's (`real-0.3.0-box/`, `caps-0.3.0-box/`,
  `caps-0.3.0-box-verify/`, by 18:27 UTC), made before `cafa54b`.
- Real runs, on resume the same day: the user ran G-2's runs on HEAD `63272a8`
  with the tree unchanged (only this report and `STATE.md` modified). They are
  `pydelity-output/real-0.3.0-nbr/anthropic/{default,verify}/` (21:38 to 21:47
  UTC), `pydelity-output/caps-0.3.0-nbr/` (21:47 to 21:56 UTC) and
  `pydelity-output/caps-0.3.0-nbr-verify/` (21:56 to 22:10 UTC), read in C64 to
  C66. The user accepted them on 2026-11-29, closing G-2.
- Pull requests: 19 is closed at `cafa54b` with no CI run. Draft pull request 20
  (`tz6/pipeline-step-3` into `main`) was open at `63272a8` when its CI passed
  (C59). The user closed it at 22:03 UTC, as with 16 to 19, and its head is
  still `63272a8`, equal to HEAD and `origin/tz6/pipeline-step-3` when this pass
  closed.

**Fifth pass** (2026-11-29, HEAD `9176e86`, clean tree, equal to
`origin/tz6/pipeline-step-3`):

- Current acceptance set: the fourth pass's set plus `AC-065` to `AC-068`, so
  `AC-001` to `AC-024`, `AC-027`, `AC-028`, `AC-031` to `AC-035`, `AC-037` to
  `AC-049` and `AC-052` to `AC-068`. No ID retired. Scope item 9 is new, and
  item 8 (`AC-061`, `AC-062`) now depends on it.
- Records, by the first 16 hex digits of their SHA-256. Each matches what the
  documentation record lists for this pass:
  - scope `75364579be23bd8d` (adds `AC-065` to `AC-068` and item 9)
  - design `d12b7a9dca647b53` (decisions 2 and 4, **Verdict contract**, `joins`,
    **Judge request**, **Cost estimate**, the new **Page extraction rule**,
    **Build Plan**)
  - plan `35f3627298374ae1` (`COMPLETE`, DEV-019 and DEV-020 `DONE`)
  - context `0e940ffe605aecff` (unchanged)
  - verification report `956f4573fcfa5aec` (`REVERIFY`, `COMPLETE`, `FULL`,
    `NONE`, Execution Evidence 17)
  - implementation review `f9bf36de33a6529d` (`COMPLETE`, no findings, `AC-061`
    and `AC-062` left to the user's real runs, `AC-042`'s CI left to this
    review)
  - documentation record `443640090265d891` (`COMPLETE`)
- Change since `b5fc7ef`, the fourth pass's HEAD: nine commits, `cb166a8` to
  `9176e86`. Outside `.standards/` they change:
  - `src/pydelity/verifying/schemas.py` `504c9a6d0325e7a9` (the `TextJoin`
    comment and the `cell_joins` docstring name `newline` for cells)
  - `src/pydelity/verifying/validators.py` `0a4ab4f7d569fe31` (`_CELL_JOINS`
    gone, `_cell_join_problems` checks only the count, `check_joins` docstring)
  - `src/pydelity/verifying/prompts.py` `0eb43a9a25e9c193` (the `newline` entry,
    the new-line cell cue, the hints heading)
  - `src/pydelity/verifying/verification.py` `d006d561c7a0124a` (the allowance
    comment says 16,741, the value stays 17,000)
  - `src/pydelity/extracting/prompts.py` `ecafc377566719c8` (the boxed
    one-column rule in `_RULES`, `_REVIEW` item 5)
  - `tests/pydelity/verifying/test_validators.py` `187a870198761c1e` (V19)
  - `reference/page-break-json.md` and `reference/page-break-checks.md`
    (generated)
  - `guides/page-breaks.md` `58f01a446101b302`, `guides/page-extraction.md`
    `7ded0cf4509d3dae`, `guides/verifiers.md` `eb29bfaeee542910`,
    `guides/costs.md` `51f642f39d6ee046`, `start/first-survey.md`
    `25795365ab396700` and `artifacts/next_cycle_inputs.md` `13895fbc0c82613b`
  - No script, example, fixture, dependency, CI or release file changed. Both
    `PROMPT_VERSION`s are still 1.
- Source read: the whole `src` and `tests` diff `b5fc7ef..HEAD`, `_hints` and
  the "Text joins" rule in context, `_cell_join_values`, the report's piece
  lines in `report/html.py` (they print join values as given), and the survey
  prompt's page-index rule in `surveying/prompts.py`.
- Docs read: the whole diff `b5fc7ef..HEAD` of the guides, start page and
  `next_cycle_inputs.md`, and a search of all docs for other `newline` and
  one-column wording.
- Session: this conversation was opened fresh for this pass and holds no
  authoring history for any record or file under review. The client gives no
  metadata on the models that wrote them.
- Real runs: none on the changed prompts. The newest folders under
  `pydelity-output/` are the user's whole-CAPS runs
  (`caps_english_hl_grade_3_fs` and `caps-verify`) and the imnci, Afrikaans and
  Wolof runs, all written by 15:37 UTC on 2026-11-29, before the rework's code
  commits (`4c3507f` at 16:48 UTC). They led to the rework and use the earlier
  prompts.
- Pull requests: 16, 17 and 18 are closed (18 at 16:23 UTC on 2026-11-29, head
  `ce12105`). No pull request is open, and `9176e86` has no check run (C48).
- On resume: HEAD `c0eb10f`, which adds only this report and `STATE.md` to
  `9176e86`. Draft pull request 19 at that head (C52). The user's runs on the
  changed prompts, written after `9176e86`:
  `pydelity-output/real-0.3.0-box/anthropic/{default,verify}/` (five PDFs, C53),
  `pydelity-output/caps-0.3.0-box/` and `pydelity-output/caps-0.3.0-box-verify/`
  (whole CAPS, C54).

**Fourth pass** (2026-11-28, HEAD `b5fc7ef`, clean tree, equal to
`origin/tz6/pipeline-step-3` and to pull request 18's head):

- Current acceptance set: the third pass's set plus `AC-064`. No ID retired.
- Records, by the first 16 hex digits of their SHA-256. Each matches what the
  documentation record lists for this pass:
  - scope `277246151c00ecfd` (adds `AC-064`)
  - design `89fcbd202e4097ca` (decision 4, **Judge request** item 7, **Cost
    estimate**, **Build Plan** step 1, a new risk)
  - plan `db4a631db0cb1528` (`COMPLETE`, DEV-018 `DONE`)
  - context `0e940ffe605aecff` (unchanged)
  - verification report `a014bd1890c22682` (`REVERIFY`, `COMPLETE`, `FULL`,
    `NONE`, Execution Evidence 16)
  - implementation review `ee0acffa7aa60695` (`COMPLETE`, no findings, `AC-061`
    and `AC-062` left to the real runs)
  - documentation record `708f1a38c111e698` (`COMPLETE`)
- Change since `e3cebcf`, where this review routed R-6: six commits, `80e70bb`
  to `b5fc7ef`. Outside `.standards/` they change only
  `src/pydelity/verifying/prompts.py` (the cue, five sentences ending the
  "Tables" rule), `src/pydelity/verifying/verification.py`
  (`_INSTRUCTIONS_ALLOWANCE_CHARS` 16,000 to 17,000, from the largest measured
  with both cues, 16,273, and its comment) and `guides/page-breaks.md` (a
  paragraph on when a table row is finished, and the closing paragraph on why
  code can't check these rules). No test, fixture, script, example, dependency,
  CI or release file changed. `PROMPT_VERSION` is still 1.
- Source read: the whole "Tables" rule with the cue in `prompts.py`, and the
  allowance constant.
- Docs read: the whole diff `e3cebcf..HEAD` of `page-breaks.md`.
- Session: this conversation's history is this review's own (all four passes).
  It holds no authoring history for the scope, design, code, tests, docs or
  records of any rework, which other sessions wrote.
- Real runs: none on the changed prompt when this pass started. The newest under
  `pydelity-output/` were C34's and C35's (`real-0.3.0-cue/`,
  `gpf-reading-0.3.0-cue/`), made on `767dad1`, before the cue. The user then
  made them on `b5fc7ef` (2026-11-29 02:53 to 02:58 UTC) in
  `pydelity-output/real-0.3.0-row/anthropic/{default,verify}/` and
  `pydelity-output/gpf-reading-0.3.0-row/{default,verify}/`, through the
  editable install (`.venv/bin/pydelity`), with this report and `STATE.md` the
  only uncommitted files. C42 and C43 read them. GPF math was not rerun.
- Pull request 18: draft, open, into `main`, head `b5fc7ef` (C40).

**Third pass** (2026-11-28, HEAD `767dad1`, clean tree, equal to
`origin/tz6/pipeline-step-3`):

- Current acceptance set: the second pass's set plus `AC-063`. No ID retired.
- Records, by the first 16 hex digits of their SHA-256. Each matches what the
  documentation record lists for this pass:
  - scope `dc25a830c4d95cec` (adds `AC-063`)
  - design `6eec3914c14e4312` (decision 4, **Judge request** item 6, the
    instructions allowance, **Build Plan** step 1)
  - plan `2857e3b37c4b0879` (`COMPLETE`, DEV-017 `DONE`)
  - context `0e940ffe605aecff` (unchanged)
  - verification report `61bdbe00051f0d06` (`REVERIFY`, `COMPLETE`, `FULL`,
    `NONE`, Execution Evidence 15)
  - implementation review `89d07cea485ec4ac` (`COMPLETE`, no findings, `AC-042`,
    `AC-061` and `AC-062` left to final review)
  - documentation record `a9f76a0f353dd156` (`COMPLETE`)
- Change since `c6c1555`, where this review routed R-5: six commits, `bcc0d95`
  to `767dad1`. Outside `.standards/` they change only
  `src/pydelity/verifying/prompts.py` (the cue, 5 added lines in "When text
  carries on"), `src/pydelity/verifying/verification.py`
  (`_INSTRUCTIONS_ALLOWANCE_CHARS` 14,000 to 16,000 and its comment),
  `guides/page-breaks.md`, `guides/outputs.md`, `guides/verifiers.md` and
  `artifacts/next_cycle_inputs.md`. No test, fixture, script, example,
  dependency, CI or release file changed. `PROMPT_VERSION` is still 1.
- Source read: the whole "When text carries on" rule in context in `prompts.py`,
  `_cell_join_values` in `validators.py` (for L5), and the allowance constant.
- Docs read: the whole diff `c6c1555..HEAD` of the three guides and
  `next_cycle_inputs.md`.
- Session: this conversation's history is this review's own (all three passes).
  It holds no authoring history for the scope, design, code, tests, docs or
  records of the rework, which other sessions wrote.
- Real runs: none on the changed prompt when this pass started. The user then
  made them on `767dad1` (23:30 to 23:35 UTC) in
  `pydelity-output/real-0.3.0-cue/anthropic/{default,verify}/` and
  `pydelity-output/gpf-reading-0.3.0-cue/{default,verify}/`, through the
  editable install (`.venv/bin/pydelity`). C34 and C35 read them.
- Pull request 18 (`tz6/pipeline-step-3` into `main`, draft, head `767dad1`),
  opened by the user at 23:28 UTC. C33 reads its checks. The working tree then
  held only this report and `STATE.md` changed, so the head's content equals
  every identity above.

Second pass:

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`.
- Current acceptance set: `AC-001` to `AC-024`, `AC-027`, `AC-028`, `AC-031` to
  `AC-035`, `AC-037` to `AC-049`, `AC-052` to `AC-062`. Retired: `AC-025`,
  `AC-026`, `AC-029`, `AC-030`, `AC-036`, `AC-050`, `AC-051`. The design's
  technical acceptance criteria use the same IDs.
- Records, by the first 16 hex digits of their SHA-256. Each matches what the
  documentation record and the implementation review assessed:
  - scope `f8655478af2060c8`
  - design `5bd367355f1a64b8`
  - plan `9c6b306b3aa87eef` (`COMPLETE`, DEV-001 to DEV-016 `DONE`)
  - context `0e940ffe605aecff`
  - verification report `e790084c2a16150a` (`COMPLETE`, `FULL`, `NONE`)
  - implementation review `858aa293e3809cf8` (`COMPLETE`, no findings)
  - documentation record `27085c81f6cda33b` (`COMPLETE`)
- Change: `main...HEAD` on `tz6/pipeline-step-3`, merge base `7dc2cba` (0.2.0),
  HEAD `9dbe230`, clean tree. `origin/tz6/pipeline-step-3` is also at `9dbe230`.
  - Resumed 2026-11-28: the user committed this report and `STATE.md` as
    `51fd923`
    (`docs(standards): record the final re-review of the page-break rework`) and
    pushed it. `51fd923` changes only those two files, so every conclusion here
    still applies to its content.
  - Since `b8a31b7`, where the implementation review reran the suite, only
    `ac3ca0d` and `9dbe230` were added. They change the README, 12 docs-site
    pages, `artifacts/next_cycle_inputs.md` and STANDARDS records. Nothing under
    `src/`, `scripts/`, `tests/`, `examples/`, `pyproject.toml`, `uv.lock`,
    `.github/` or the release-please files changed.
  - Every doc file the documentation record lists matches its hash there,
    including `guides/page-breaks.md` `cb0fba35c84642a9`, `guides/verifiers.md`
    `7f18778927af53b3`, `README.md` `619edeafa74b140c`,
    `artifacts/next_cycle_inputs.md` `f0233d83dc53f540` and the seven reference
    pages it names.
- Source read to check the docs: `verifying/verification.py` (`_judge_break`,
  `_needs_verifier`, `_verified_file`, `_verifier_outcome`, `plan_breaks`,
  `request_sizes`, `verify_breaks`), `verifying/validators.py`
  (`check_start_markers`, `_start_has_marker`, `_start_text`,
  `compare_verdicts`, `_pair_pieces`, `_pair_differences`, `_cell_join_values`,
  `_difference`, `_continues_difference`, `_piece_difference`, `_point`,
  `review_issues`), `verifying/schemas.py` (`TextJoin`, `ContinuingPiece`),
  `report/html.py` `_break_verifier_text`, `config/schemas.py` (`verify`
  fields), `examples/config.yaml`, the CLI help.
- Docs read: the whole diff `b8a31b7..HEAD` of every changed doc, plus a search
  of all docs for wording left from the reviewing page-break verifier.
- Project references: `NONE` (`.standards/project-references/` does not exist).
- Session: this conversation holds no authoring history for any record or file
  under review. The client gives no metadata on the models that wrote them.
- PR and CI state, read with `gh` on 2026-11-28 (C17): pull request 16 is
  closed, with head `d2e8cca`. No open pull request exists for the branch, and
  no check run exists for `9dbe230`. Later the same day the user opened draft
  pull request 17 (`tz6/pipeline-step-3` into `main`), head `51fd923`, and every
  check passed there (C22).
- Real runs: at the start of this pass `pydelity-output/` held no run made after
  the rework. The newest were the ten pre-rework Anthropic runs in
  `real-0.3.0/anthropic/`, written before 10:10 on 2026-11-28, before the
  rework's code commits. Later the same day the user made ten post-rework runs
  in `pydelity-output/real-0.3.0-rework/anthropic/{default,verify}/` (15:36 to
  15:38) on HEAD `51fd923` through the editable install, whose files link to
  `src/`. C23 reads them. They then ran GPF math in
  `pydelity-output/gpf-math-0.3.0/{default,verify}/` (21:04 to 21:29 UTC) on the
  same code, and C24 reads those runs. GPF reading followed in
  `pydelity-output/gpf-reading-0.3.0/{default,verify}/` (to 21:54 UTC), and C25
  reads those.

## Contract and Evidence Assessment

Formal evidence is Tester's (the verification report, Execution Evidence 15 and
16 for the two cues). Implementation evidence is the implementation review's, on
code that has not changed since, with the suite rerun here (C28, C37).
Documentation evidence is Documenter's record plus this review's reading and
checks. Reviewer diagnostics are under **Checks and Results**. The fourth pass
rechecked every row below against the finished-row cue's changes, as the third
pass did for the paragraph-end cue. Rows neither cue reaches keep the second
pass's evidence, because nothing they rest on changed: each cue adds prompt text
only, and no schema, check, request shape, test, fixture or reference page
changed. The fifth pass rechecked every row against the fourth rework. It
changes one check (`newline` now passes in `cell_joins`), two docstrings, the
page-break and page extraction instructions, and the docs. No request shape,
schema version, fixture or setting changed, so rows it does not reach keep their
evidence, rerun in C45 to C47. The sixth pass rechecked every row against the
fifth rework. It changes what each page extraction request sends (the
neighboring pages' labels and images), page extraction's rules and estimate, the
page-break verdict format (`mismatched_boxes`), two checks (`ids`,
`duplicates`), the review list (`box_forms_differ`), the page-break
instructions, the report card and the docs. No setting, run flow, reuse rule,
comparison, join or schema version changed, so rows it does not reach keep their
evidence, rerun in C56 to C58. Rows marked "Sixth pass" say what it rechecked.
The seventh pass changes only `AC-042` and `AC-049`. Since the sixth pass, the
only content outside `.standards/` that changed is `next_cycle_inputs.md`, and
the scope's acceptance set and design decisions are unchanged, so every other
row keeps its evidence (C74). The eighth pass changes the same two rows, for the
same reason (C79).

| Obligation                     | Assessed evidence                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           | Current disposition                                            |
| ------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| AC-001, AC-002, AC-003, AC-004 | Verification report and implementation review, unchanged code. Docs: `page-breaks.md` ("Check the page files first", "Every page needs a page file"), `command-line.md`, `first-survey.md`, unchanged by the rework. C18 shows the pause after each step and the next run going on.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | Supported                                                      |
| AC-005, AC-006, AC-007, AC-008 | As above. Docs: `python.md`, `outputs.md`, `page-breaks.md` model section, which now says the verifier judges a second time.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                | Supported                                                      |
| AC-009, AC-010                 | As above. `examples/config.yaml` comments describe the second judgment. The example-config test passes (C13).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | Supported                                                      |
| AC-011, AC-012, AC-013, AC-014 | As above. Docs: `page-breaks.md` "What you get", `outputs.md` "Verdict files". Join values match `ContinuingPiece` and the reference page. Fifth pass: `newline` in `text_join` still joins only code, and the `continue_text` and `continue_entry` checks that reject it are unchanged (Tester, Execution Evidence 17).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    | Supported                                                      |
| AC-052                         | As above. `page-breaks.md` says `new_entry` can end in a text item when page extraction read the list's earlier part as text, and `continue_entry` covers a text item carrying on in a list entry.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | Supported                                                      |
| AC-053                         | As above. `page-breaks.md` lists `repeat` and `null` for `cell_joins`, as `ContinuingPiece.cell_joins` says. The checks list includes the `repeat` cell check.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              | Supported                                                      |
| AC-065                         | Read here: `_cell_join_problems` checks only the number of cell joins, so `newline` passes in `cell_joins`, and `_cell_join_values` compares cell joins by position whatever their value. The `cell_joins` docstring, which the model reads in the verdict format and the reference page shows, names `newline`. V19 passes, and fails on the code before the rework (Tester, Execution Evidence 17). The implementation review's one-off check agrees. The report prints the value as given. `page-breaks.md` "What you get" lists `newline` for cells in the same terms, and `next_cycle_inputs.md` pushes keeping the line break to assembly.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | Supported                                                      |
| AC-054                         | Prompt rule read by the implementation review and here. The paragraph-end cue sits between its second and third sentences and leaves them as they were. The finished-row cue is in the "Tables" rule and does not touch this one. `page-breaks.md` "How a break is judged" states it and says code cannot check it.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | Supported (prompt rule, as designed)                           |
| AC-063                         | Read here in `prompts.py`: a sentence ending on a line that stops short, with room left for the next word or character, ends its paragraph, so nothing carries on, judged against the same text's other lines on the earlier page. Every judge and verifier request holds it. Tester's cue check with its negative control (Execution Evidence 15, passed again in 16). `page-breaks.md` states the cue in the same terms. C35 shows it fixing R-5.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | Supported (prompt rule, as designed)                           |
| AC-064                         | Read here in `prompts.py`: the "Tables" rule ends with the cue. A row ending on the earlier page with blank space after it, before that page runs out of room for the table, is finished, so when the table carries on, the later page's first row after the repeated header rows is a new row (`append_rows`, not `merge_split_row`), even when its label carries a continuation marker. Blank space is room for more rows in the direction the rows follow, not the margin or page furniture. The cue leaves whether the table carries on, and its repeated items and markers, as they were, and names no language, script, document type or direction. Every judge and verifier request holds it. Tester's cue check with its negative control (Execution Evidence 16). `page-breaks.md` states it in the same terms. Whether it fixes R-6 without moving R-3 is G-2.                                                                                                                                                                                                                                                                                                                                                                                                                                                    | Supported (prompt rule, as designed)                           |
| AC-066                         | Read here in `prompts.py`: the "Text joins" rule's `newline` entry now says it serves code in `text_join` and cells in `cell_joins` only, and its `cell_joins` sentence ends with the cue: a cell's join is `newline`, not `space`, when its text before the break ends with a finished line and its text after the break starts a new line, such as a new bullet or sub-heading. The paragraph-end and finished-row cues are unchanged. Every judge and verifier request holds it. Tester's check with its negative control (Execution Evidence 17). `page-breaks.md` "How a break is judged" states it, adds that a line running across the break joins as text does, and says code can't tell a bullet or sub-heading apart. Whether it gives `newline` on real split cells is G-2.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | Supported (prompt rule, as designed)                           |
| AC-015, AC-016, AC-017, AC-018 | As above, unchanged by the rework. Sixth pass: `containers` is unchanged, and the new rule says a box that is a container on both pages still goes there.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | Supported                                                      |
| AC-069                         | Read here: `BreakVerdict.mismatched_boxes` is required, and its docstring, which the model reads in the verdict format and the reference page shows, names the table's item ID on its page and the container's ID on the other and says no piece joins its content. The judge's rules gain "Boxes in two forms" right after "Containers", sent in both agents' requests. `ids` fails an entry whose ID is not a table item or container on its page, or whose two IDs are both tables or both containers. `duplicates` fails an ID named twice on one page across `containers` and `mismatched_boxes`. `continues` stays about pieces only. Tester's B1 to B6 and I1 with negative controls (Execution Evidence 18), and the implementation review's one-off checks. `page-breaks.md` ("What you get", "How a verdict is checked", "A box in two forms") and `outputs.md` describe it. Whether the judge records the real boxes is G-2. On resume, C65: both judgments record each of the 3 such boxes in the whole-CAPS run with verifiers, and each is listed as `box_forms_differ`.                                                                                                                                                                                                                                      | Supported (prompt rule and checks, as designed)                |
| AC-019, AC-020, AC-021, AC-022 | As above, unchanged by the rework. Fifth pass: the `newline` entry, the new-line cell cue, the `cell_joins` docstring and the hints heading name no language, script, direction, document or label, and add no pattern or word list (read here, and Tester's and the implementation review's scans). Their "bullet" and "sub-heading" are the scope's own examples, and no code acts on them. Sixth pass: the "Boxes in two forms" rule, page extraction's neighboring-pages paragraph and one-form rule, the closing image line and the neighbor labels name no language, script, direction, document or label, and add no pattern or word list (read here, C60).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | Supported                                                      |
| AC-023, AC-024                 | As above. `page-breaks.md` "How a verdict is checked".                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | Supported                                                      |
| AC-055, AC-056                 | As above. `page-breaks.md`, `outputs.md` and `verifiers.md` say `start_markers` skips `append_rows` pieces and pieces with a continuation marker at their start, and that a hint difference stays off the list only when the verifier ran and its verdict matches. This matches `check_start_markers` and `review_issues`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  | Supported                                                      |
| AC-067                         | Read here: `_hints` opens with the scope's heading word for word, ending "Their page numbers are page indexes, which start at 0." and a newline, right before the continuation notes. The survey's prompt tells its model that page indexes start at 0, and each break's user content names the break by page index and page number. Tester's check with its negative control (Execution Evidence 17). `page-breaks.md` says the survey names pages by page index from 0 and that pydelity tells the model so. The implementation review's L16 notes a survey model that writes a printed page number.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | Supported (prompt text, as designed)                           |
| AC-027, AC-028                 | As above. C18: with the verifier off the break line ends `no verifier`. `configuration.md` and `config/schemas.py` describe `advanced.page_breaks.verify`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  | Supported                                                      |
| AC-057, AC-058, AC-059         | As above. "Judge each break twice" in `page-breaks.md`, `verifiers.md`, `outputs.md` and `models-and-providers.md` match `_judge_break`, `compare_verdicts` and `BreakVerification`. C18: `verifier agrees`, `its verdict matches`, a `continues` difference listed as `verdicts_differ`, the first verdict kept, and the second verdict's failed `joins` check saved in `verification.checks` and not listed.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              | Supported                                                      |
| AC-031                         | As above. C18 shows the `verdicts_differ` issue in the CLI summary with the step, both pages and the item. Sixth pass: a `box_forms_differ` issue has `step: page_breaks`, the break's earlier page, both pages and the table and container in its message, and the table as `item_id`, and it reaches `run.json` and the summary through the break's `issues` like every other (`_box_issue`, Tester's I1).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                | Supported                                                      |
| AC-070                         | Read here: `review_issues` takes the kept verdict and lists one `box_forms_differ` issue per kept entry, then one per verifier entry whose pair the kept verdict lacks (`_box_issues`), after the failing checks and hint differences and before `verdicts_differ`. It does so whether or not the judgments match and whatever the checks and hints found. Neither `run_checks` nor `retry_message` sees it, so it sends no verdict back and sets no status. Both callers in `verification.py` pass the judge's verdict, so a verifier-only run over a saved verdict (`AC-060`) lists the verifier's extra boxes too. Tester's B7, B8 and I1 (Execution Evidence 18). `page-breaks.md`, `outputs.md`, `verifiers.md` and the generated checks page say the same.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | Supported                                                      |
| AC-032, AC-033, AC-034, AC-035 | As above. `costs.md` and `verifiers.md` quote estimates that C29 and C38 reproduce exactly on each cue's code: $0.24 / $2.53 for the survey, $0.23 / $4.81 for extraction, $0.14 / $2.49 for one break, $0.28 / $4.98 with the verifier (was $4.97 before the cues). The instructions allowance, 17,000 characters, covers the longest measured with both cues, 16,273 (Execution Evidence 16). `cost.jsonl` agents are `judge` and `verifier` (C18). Fifth pass: the allowance still covers the longest measured with the new cue, docstring and heading, 16,741 (Tester, Execution Evidence 17), and C46 reproduces every quoted estimate. Sixth pass: C57 reproduces every estimate the docs now quote, and page-break verification's without the verifier is unchanged. The instructions allowance, now 19,000, covers the largest measured with the boxes rule and the `mismatched_boxes` field, 18,053 (Tester, Execution Evidence 18).                                                                                                                                                                                                                                                                                                                                                                               | Supported                                                      |
| AC-060                         | As above. C18: turning the page-break verifier on over a saved folder logs the "judges it now" line, estimates only the verifier's request, makes 1 request and keeps the judge's verdict. The next run makes none. `reruns.md`, `verifiers.md`, `costs.md` and the FAQ say so.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             | Supported                                                      |
| AC-037, AC-038, AC-039         | As above. `models-and-providers.md` and `page-breaks.md` say a failed verifier request leaves the first verdict saved. C18 shows the report's verifier lines. Sixth pass: the card lists boxes in two forms under their own heading, draws their table and container with `two forms <n>` labels and counts them in its caption (`_break_card`, `_break_labels`, Tester's report test). `outputs.md` says so.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | Supported                                                      |
| AC-040                         | Tester's scenario allocation, read by the implementation review. C45: 263 passed on `9176e86`. Sixth pass: C56, 276 passed on `63272a8`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    | Supported                                                      |
| AC-041                         | `.github/` unchanged from `main`. Pull request 20 at `63272a8`, HEAD: `Test (Python 3.14)` passes (C59). Tester also ran Python 3.14 locally (Execution Evidence 18).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       | Supported                                                      |
| AC-042                         | Draft pull request 20 to `main` at `63272a8`, which is HEAD: `Wheel install` passes on `ubuntu-latest`, `windows-latest` and `macos-latest`, with `Lint and test`, both test jobs, the docs build and the secret scan (C59). Tester's macOS smoke run on `cafa54b` passes (Execution Evidence 18). C52 and the implementation review's reuse of `6188dfc`'s runs are history. Seventh pass: HEAD `9ceb461` differs from `63272a8` outside `.standards/` only in `artifacts/next_cycle_inputs.md`, which passes the Markdown format and lint hooks CI runs (C77), so C59 still applies. Eighth pass: the same holds at HEAD `81362c9` (C81).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 | Supported                                                      |
| AC-043                         | Tester rebuilt the wheel and sdist on `210b40b` and ran `twine check --strict` (passed) and the clean-install smoke test on macOS (Execution Evidence 17). Only the test, docs and records changed since. Sixth pass: Tester rebuilt and checked the wheel on `cafa54b` (Execution Evidence 18), and nothing under `src/`, `scripts/` or `pyproject.toml` changed after it.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 | Supported                                                      |
| AC-044                         | `pyproject.toml` description and classifiers (Tester). The README names the three steps and each step's verifier, with the page-break verifier as a second judgment. Sixth pass: the README is unchanged and names no image count, join value or box handling that the fifth rework changed.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                | Supported                                                      |
| AC-045                         | Release config and the `0.2.0` manifest unchanged from `main`. The scope limits in-cycle evidence to release readiness.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     | Supported for release readiness. The release PR follows merge. |
| AC-046                         | The guides cover running the step, the every-page rule, verdict files, the second judgment and its differences, the review list, the report, model, instructions (with the paragraph-end, finished-row and new-line cell cues, and the hints' page indexes), verifier, spend (with the prompt cache), resume and rerun, page extraction's rules for boxed one-column layouts and for a box that carries on across pages, the neighboring pages each page request shows, and how a box in two forms is recorded and listed. `python.md` leads with async functions. C14, C15, C30, C39, C47 and C58. L18 notes two loose phrases.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | Supported                                                      |
| AC-047                         | C58: the generator rewrites all 13 reference pages on `63272a8`, and after formatting they are byte-identical to HEAD, including `mismatched_boxes`, `MismatchedBox`, the `ids` and `duplicates` wording and the `box_forms_differ` section.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                | Supported                                                      |
| AC-048                         | C57 for every quoted estimate on the current code: page extraction `about $0.27, at most $4.94` (the neighbor image and label on the form's two pages), with its verifier `about $0.54, at most $10.66`, page-break verification with its verifier `about $0.29, at most $4.99`, and the survey and page-break lines unchanged. C18 for the other CLI lines (that code is unchanged). Documenter's run of the `averify_breaks` example still applies, since its functions and fields are unchanged. The README quick start matches the CLI.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 | Supported                                                      |
| AC-049                         | Seventh pass: `next_cycle_inputs.md` `038750a1b068b14e`. "Pushed to later steps" replaces the repair pass with step 4's chain joins (one model call per chain, lining up tables of different widths, dropping a reprinted header row, joining a box in `mismatched_boxes`, placing figures after a table, code checking every item used once, text kept word for word, nothing added), as the user's direction and the scope's changed non-goal say. It keeps every entry the sixth pass found (the `repeat` and `newline` cells, `no_content` breaks, differing verdicts, pages that do not follow each other, "continued" notes, translation, per-step settings, structure tags and the page extraction items), and adds the two ideas the user left unscheduled. No completed step 3 entry is still listed as open. "User decisions" holds the direction and how it departs from the brief. "Observations left for later" and "Risks" hold L17, L19 and the measured cost. Every claim checked against the code, the scope, the brief and this report's runs (C75). Eighth pass: `9f6277b1ca2e7559`. The user's twelfth rework adds "Layout rules before label descriptions" and narrows the survey profile check to the page furniture label. Both hold against the code and the runs (C80), and no other line changed. | Supported                                                      |
| AC-061, AC-062                 | The user's runs on the changed requests, read in C64 to C66. The five PDFs with default settings and with page-break verification's verifier on, and the whole CAPS PDF without and with verifiers, all `completed` with no failing check, no hint difference and no difference between the two judgments. Each whole-CAPS run carries on at every break its fifth-pass counterpart carried on, and at 9 and 14 more. The breaks where a box is a table on one page and a container on the other fall from 8 to none and from 13 to 3 (C65), and those 3 are recorded and listed. The fifth pass's runs (C53, C54) are history. L19 notes what the runs leave. The user accepted the runs on 2026-11-29 ("ship 0.3.0 and record the step 4 direction"), closing G-2.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        | Supported (the user accepted the runs, G-2 closed)             |
| AC-068                         | Read here in `extracting/prompts.py`: `_RULES`, which the extractor's and the extraction verifier's instructions both carry, ends its "Containers" paragraph with the scope's two sentences word for word, once. `_REVIEW` item 5 names a table given as a container and a container given as a table, as the design says. Neither names a document, label or language, and page extraction's `PROMPT_VERSION` is 1. Tester's check with its negative control and the allowance measurement (Execution Evidence 17). The estimates the docs quote match (C46). `page-extraction.md` and `verifiers.md` state the rule and the review item. Whether the rule gives one form on real pages is G-2. Sixth pass: unchanged, and `AC-072`'s rule now follows it in the same paragraph.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           | Supported (prompt rule, as designed)                           |
| AC-071                         | Read here: `plan_pages` gives each planned page the page before and the page after the PDF has, from the survey's page count and whatever `pages` selects, each with its own rotation from the profile (`_neighbors`, `_rotation`). `_extract_page` renders each with the same `PdfWorker.page_image` call as the page, and `_content` sends, for both agents, the page before's label and image, the page's text and image, the page after's label and image, then the cache point. The rules' "Neighboring pages." paragraph and each user message's closing line say the neighbors are context only and the answer is this page's content. A one-page PDF's request carries one image. Neighbors are outside `PageInputs`, so fingerprints and page files are unchanged. Tester's N1a, N1b, N2 and N3, the rotation mutation and the fingerprint recheck on 3,623 saved page files (Execution Evidence 18). `page-extraction.md` ("How a page is read"), `models-and-providers.md`, `verifiers.md` and the FAQ describe it. Whether models keep to their own page is G-2. On resume, C66: no run's page files hold text copied from a neighbor.                                                                                                                                                                          | Supported (as designed)                                        |
| AC-072                         | Read here and probed (C60): `_RULES`, which both extraction prompts carry, ends "Containers" with the scope's sentence word for word, once, after `AC-068`'s. It names no document, label or language. Page extraction's `PROMPT_VERSION` stays 1, the scope's constraint. Tester's rule check with its negative control (Execution Evidence 18). `page-extraction.md` states it. Whether it gives one form on real pages is G-2. On resume, C65: whole-CAPS breaks with a box in two forms fall from 8 to none and from 13 to 3, and L19 notes the 3.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | Supported (prompt rule, as designed)                           |
| AC-073                         | Read here: `PageRequestSize.images` (1 to 3) comes from the planned neighbors after the survey and from the PDF's page count before it, and `estimate_extraction` adds `images * image_tokens` to both agents' input, expected and maximum. The labels count in `extractor_chars` and `verifier_chars`. Spend control already reserves every image a request carries (`LedgerModel`). Tester's E2, E3 and ledger check (2, 3 and 2 images on a three-page run). C57 reproduces the docs' figures. The implementation review's L18 (the pre-survey allowance on a large profile) leaves `max_cost` holding.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  | Supported                                                      |
| AC-074                         | C58 and the docs read here: `page-extraction.md` says each request shows the page before and the page after for context, in page order, even when `pages` does not select them, and that a box or table that runs across pages gets one form, decided by how its body runs. `page-breaks.md` "A box in two forms" says how the verdict records such a box, that the model decides whether the two are one box, that every recorded box is listed from either verdict, and that a box neither records is not listed. `outputs.md`, `verifiers.md`, `models-and-providers.md`, `costs.md` and the FAQ match the code. L18 notes two loose phrases.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | Supported                                                      |

The implementation review's later dependencies for the fifth rework stand as
follows: AC-044, AC-046, AC-047, AC-048, AC-049 and AC-074 are resolved by the
documentation above. AC-042's CI on the reviewed head passes on pull request 20
(C59). AC-061 and AC-062 have the user's runs, read in C64 to C66 and accepted
by the user (G-2 closed). The fourth rework's resolutions (C52) and the fourth
pass's (C40, C42, C43) are kept below as history.

## Checks and Results

Eighth pass, from the repository root on 2026-11-30, macOS arm64, on HEAD
`81362c9` with a clean tree before this report. The run folders under
`pydelity-output/` are local and untracked, read with short read-only Python
scripts (not kept).

- **C79.** Reconciliation. `node .standards/bin/check.mjs` at the start:
  "STANDARDS check passed.", exit 0. `shasum -a 256` of every file under
  **Eighth pass**: all match the documentation record. `git diff --stat`
  `084d311 HEAD`: only `STATE.md`, the documentation and synchronization records
  and `artifacts/next_cycle_inputs.md` (23 lines).
  `git diff --stat 63272a8 HEAD` outside `.standards/`: only
  `artifacts/next_cycle_inputs.md`.
- **C80.** The two entries against their sources, major errors only:
  - Code: `_labels` in `extracting/prompts.py` sends each label's role, kinds
    and description under `_LABELS_HEADING`, and both page extraction prompts
    put `_RULES` before the labels, so "the rules above" in the proposed
    sentence holds. `Proposal.artifacts` is the survey's page furniture,
    `pdf_survey.json` holds it under `proposal`, and `ItemRole.ARTIFACT` is
    `artifact`. `no_matching_label` is one issue per role and kind on a page.
  - The latest whole-CAPS surveys (`caps-0.3.0-nbr`, `caps-0.3.0-nbr-verify`,
    C65's runs) describe the boxes as "the boxed per-term requirement and
    assessment tables" and "the per-term requirement tables with their
    CONTENT/CONCEPTS/SKILLS and ASSESSMENT parts". In the run with verifiers,
    breaks 0065-0066, 0085-0086 and 0097-0098 each record one box in
    `mismatched_boxes`, a table on one page and a container on the other, and no
    other break does. The run without verifiers records none.
  - The furniture check would catch both cases the entry names:
    `caps-0.3.0-box-verify` (C54's run, L17) has 4 entries in
    `proposal.artifacts`, no label with the role `artifact` and 140
    `no_matching_label` issues.
    `real/anthropic/japan_official_gazette_2019_extra_9` has 4 entries, no
    `artifact` label and 3 issues. Four more Anthropic run folders have
    furniture and no `artifact` label, each with `no_matching_label` issues for
    role `artifact`: `real-0.2.0/anthropic/default/bls_navigating_slides` (11)
    and `irs_pub1_arabic`, and `irs_pub1_chinese_simplified` in both
    `real-0.3.0-box/anthropic/default` and `verify`. The entry gives its two
    cases as examples, so this is not an error in it. It shows the check would
    fire more often than the two examples suggest.
  - The entries agree with "Observations left for later" (the missing furniture
    label, the later run that kept it) and with the scope and design, which name
    neither idea. The new entry sits right after "Two box rules for the page
    prompt", as the user asked. The dropped label-description check is replaced
    by the user's reasons, and the entry claims nothing a code check of
    descriptions would do.
  - No major error found.
- **C81.** Markdown hooks on `artifacts/next_cycle_inputs.md` with the pinned
  versions from the prek cache: `prettier --check` (3.10.1) "All matched files
  use Prettier code style!", exit 0; `markdownlint-cli2` (v0.24.1, the repo's
  globs, 244 files) "0 issues in 0 files". So CI's lint step still passes on the
  one changed file outside `.standards/`.
- **C82.** `node .standards/bin/check.mjs` after this report and `STATE.md`:
  "STANDARDS check passed.", exit 0. Prettier 3.10.1 and markdownlint-cli2
  v0.24.1 pass on both files.

Seventh pass, from the repository root on 2026-11-30, macOS arm64, Python 3.13.9
in `.venv`, on HEAD `9ceb461` with a clean tree before this report.

- **C74.** Reconciliation. `node .standards/bin/check.mjs` at the start:
  "STANDARDS check passed.", exit 0. `shasum -a 256` of every file under
  **Seventh pass**: all match the documentation record. `git diff --stat`
  `63272a8 HEAD` and `992865f HEAD`: only `.standards/` records and
  `artifacts/next_cycle_inputs.md`. The scope diff changes one non-goal and no
  AC. The design diff changes the Build Plan note, two Risks entries and one
  Alternatives line, and no decision, criterion or coverage line.
- **C75.** `next_cycle_inputs.md` against its sources, major errors only, as the
  scope's review bar asks. Read in full, with its word diff against `63272a8` to
  find each new or changed claim. Each was traced:
  - Code, by reading the source: the verdict's fields (`BreakVerdict`,
    `ContinuingPiece`, `MismatchedBox`), `no_content`, reuse while a verifier is
    on (`_needs_verifier` keeps the judge's verdict and adds the second
    judgment, page extraction's reuse check extracts the page again), break
    fingerprints covering both page files (`BreakInputs`), item and container ID
    formats, `StepName` and `IssueName`, the agent names, `text_layer.py`'s
    normalization, when hint differences reach the review list in all three
    steps, what stored text page extraction sends, output modes per model,
    `PdfWorker` in both later steps, the `repeats` cell check, the 32,000-token
    default, concurrency defaults of 8, the pause flow, per-step settings and
    their defaults, `-np`, `-vf`, `-y`, `allow_over_max_cost`, `_walk_structure`
    and `StructureFacts`, and the mock server's routing lines and canned answers
    (only `irs_form_1040a_1965_scan`). All hold.
  - `irs_w9_instructions.pdf`, read with PyMuPDF: sentences cross PDF pages 2–3,
    4–5 and 6–7, as the file says.
  - Run figures, against this report: GPF math $28.34 ($1.81, $16.79, $9.75) and
    the split grade tables at PDF pages 50, 57 and 65 (C72, indexes 49, 56 and
    64), page index 32's dropped illustrations (C72), the CAPS box breaks
    0065-0066, 0085-0086 and 0097-0098 and the kept furniture label (C65), the
    cost rises of 39%, 69% and 86% (C66), the pre-survey allowance on 12 labels
    (implementation review L18, about 100 tokens). 0.2.0's costs are restated
    from the `63272a8` text unchanged.
  - Decisions: the step 4 direction matches this report's record of the user's
    call and the scope's non-goal. The acceptance and review-bar lines match the
    scope's constraints. The brief's step table, step 4 design points, E9,
    E1–E23 and open questions 1 and 8 read as the file says.
  - KGForEdGlobal, read-only: `backend/src/kgfeg/document_ir/`
    (`stitch_segments.py`) and `entries/stitch_document_ir.py` exist, and its
    lock file pins `pydantic-ai` 1.63.0 with `PyMuPDF>=1.26.7`. pydelity
    requires `pydantic-ai-slim>=2.69.0` and uses `retries={"output": n}`.
  - Nothing lost: every entry under "Pushed to later steps" at `63272a8` is
    still listed, merged (the four per-step settings), moved (raising internal
    versions, now under the design rules) or replaced by the user's direction
    (the repair pass). The removed "Open for step 3's Scoper and Architect" and
    step 3 outcome were settled by this cycle, and the step 3 outcome's marker
    and repeated-row handling now sits in step 4's outcome.
  - No major error found. The lines on release-please and Node are unchanged
    from the text the sixth pass accepted.
- **C76.** The synchronization record's non-blocking notes: the title now says
  the file holds inputs for assembly (step 4), the acceptance line says
  page-break verification was accepted on Anthropic runs only, and the
  review-bar line asks about step 4. L4 is resolved.
- **C77.** Markdown hooks on `artifacts/next_cycle_inputs.md` with the pinned
  versions from the prek cache (`prek` itself could not write its log in the
  sandbox): `prettier --check` (3.10.1) "All matched files use Prettier code
  style!", exit 0; `markdownlint-cli2` (v0.24.1, the repo's globs, 244 files) "0
  issues in 0 files". So CI's lint step, which runs these hooks, passes on the
  one changed file outside `.standards/`.
- **C78.** `node .standards/bin/check.mjs` after this report and `STATE.md`:
  "STANDARDS check passed.", exit 0. Prettier 3.10.1 and markdownlint-cli2
  v0.24.1 pass on both files.

Sixth pass, from the repository root on 2026-11-29, macOS arm64, Python 3.13.9
in `.venv`, on HEAD `63272a8` with a clean tree. The tree was clean after every
check. The scratch scripts named below are in this session's scratchpad. They
are copies of the fifth pass's, plus `table_edit6.py`, which only edits this
report.

- **C56.** Reconciliation. `node .standards/bin/check.mjs` at the start: passed.
  The record, source, test and doc hashes under **Sixth pass** match the
  implementation review and the documentation record.
  `git diff --stat cafa54b HEAD` lists nothing under `src/`, `scripts/`,
  `tests/fixtures/`, `examples/`, `.github/`, `pyproject.toml` or `uv.lock`, so
  the code Tester and the implementation review assessed is the code at HEAD.
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`: 276
  passed, exit 0, in 12.5 s. `pytest -q --doctest-modules src`: 42 passed, 1
  skipped. `ruff check` and `ruff format --check` on `scripts src tests` (101
  files) and `ty check scripts src tests`: all pass. A bare
  `ruff format --check` also flags Python blocks in the skill reference files
  and one block in `guides/verifiers.md` that dates from 0.2.0. Neither the
  hooks, the `just` recipe nor CI format Markdown with ruff, so that is outside
  this gate.
- **C57.** `estimates_check5.py` (C46's script) against the stand-in, with no
  real key: survey about $0.24, at most $2.53; extraction about $0.27, at most
  $4.94; extraction with its verifier about $0.54, at most $10.66; page breaks
  about $0.14, at most $2.49; with the page-break verifier about $0.29, at most
  $4.99. Each matches `costs.md`, `verifiers.md` and `first-survey.md` exactly.
  All eight runs exited 0 with 0 review issues, and the stand-in got 17
  requests. The survey-with-verifier line (`at most $5.46`) has no stand-in
  fixture, and the survey's prompt and estimate code are unchanged since C29
  measured it.
- **C58.** `scripts/generate_reference_docs.py` ("Wrote 13 reference pages"),
  then `node scripts/format_markdown.mjs` with the hook's Prettier 3.10.1 and
  Node 24.22.3 on `PATH` (the sandbox blocks prek's log file): 13 files
  formatted, `check.mjs` passed, and `git status` clean, so the regenerated
  pages equal HEAD. The hook's `markdownlint-cli2`: 243 files, 0 issues.
  `pnpm run build` in `docs/`: 32 pages, exit 0. `pnpm run check-links`: 32 HTML
  pages checked, exit 0.
- **C59.** `gh pr list --head tz6/pipeline-step-3 --state all` and
  `gh pr checks 20`, outside the sandbox for `gh`'s TLS check: pull request 19
  is closed at `cafa54b`. Draft pull request 20 to `main` is open, created 21:23
  UTC, head `63272a8`, which is HEAD. `Wheel install` passes on `ubuntu-latest`,
  `windows-latest` and `macos-latest`. `Lint and test`,
  `Lint and test (Python 3.13)`, `Test (Python 3.14)`, `Build the docs` and
  `TruffleHog secret scan` pass. `Publish to GitHub Pages` is skipped, as on
  every pull request.
- **C60.** A probe of the built prompts: page extraction's shared rules hold the
  `AC-072` sentence once and the "Neighboring pages." paragraph once, page-break
  verification's prompts hold "Boxes in two forms." once, the closing line for a
  middle page names the image after the text as the page to extract and the
  others as context only, and `neighbor_label` writes "page index" in lower
  case, so no label holds the stand-in's `Page index <n> (` prefix. A read of
  every added prompt line and label finds no language, script, direction,
  document type, label text or word list.
- **C61.** Real runs on the changed requests:
  `find pydelity-output -newer src/pydelity/extracting/llm.py -type f` finds
  none. `step_costs.py` sums the fifth pass's runs as a planning aid: the five
  PDFs spent $3.35 on page extraction and $2.49 on the judge with default
  settings, and the whole CAPS PDF $11.08 on extraction without verifiers and
  $17.78 with its verifier.
- **C62.** Reading for the docs' claims against the code. `outputs.md` says a
  `box_forms_differ` issue's `item_id` is `null` "when the entry doesn't name
  one table and one container". `_box_issue` sets it to the table's ID whenever
  exactly one ID is a table item, so an entry pairing a table with a missing ID
  gets the table's ID. That entry also fails `ids`. `page-breaks.md` says the
  checks find a table or container "named twice on one page". `duplicates`
  counts names across `containers` and `mismatched_boxes` only.
  `probe/probe_box_piece.py`, run with `python -I` on the test helpers, gives a
  verdict whose table `p0005-002` both ends an `append_rows` piece and is a box
  in two forms: every check passes. The box is still listed, so a person sees
  the break. Both are L18.
- **C63.** `node .standards/bin/check.mjs`: passed after this report and
  `STATE.md` were written.

On resume the same day, with HEAD `63272a8` and only this report and `STATE.md`
modified, the user's runs were read with the scratch scripts named below, kept
outside the repository. Each reads output folders only.

- **C64.** The five PDFs, in `pydelity-output/real-0.3.0-nbr/anthropic/`
  `{default,verify}/`, read with `runs_summary.py` against C53's
  `real-0.3.0-box/`.
  - All ten `completed`. The default runs spent $7.98 (C53: $6.63), and the
    verifier copies $0.28 more, since each ran right after its default run and
    read the prompt cache.
  - At every break the kept verdict has the same pieces and joins as in C53.
    Slides: nothing at any of the 15 breaks. W-9: `continue_text` at 0000-0001
    and `new_entry` at 0002-0003. Arabic and Chinese: nothing. CAPS excerpt:
    `append_rows` at 0000-0001, 0002-0003, 0004-0005 (R-6's row, with its
    "(contd)" marker), 0005-0006 and 0006-0007, and `merge_split_row` at
    0001-0002 (R-3's `repeat` and a `newline` cell) and 0003-0004 (a `newline`
    cell).
  - No failing check, no hint difference, and the second judgment matches the
    first at every break. No verdict records a box in two forms, and none of
    these PDFs has one.
  - One change: at CAPS excerpt 0000-0001 the verdict counts 0 repeated header
    rows where C53 counted 1. Page 0's table now gives the "LISTENING AND
    SPEAKING" label one cell spanning the header row and the first body row. The
    PDF draws it that way: one shaded band from the header row's top to the
    table's foot, with no border at the header line, where page 1 has one. So
    page 1's header row, whose first cell is empty, does not match page 0's as
    extracted, and both judgments say so in their reason. L19.
  - Page extraction's review issues: as in C53 for the slides (4 `text_dropped`,
    1 `reading_order`) and Arabic (12 and 10). W-9 has 6 `text_added` (C53: 5).
    The new one is "Sign Here", printed on page 0 itself and in no page's text
    layer. Chinese has none (C53: 1 `text_added` and 2 `no_matching_label`).
- **C65.** The whole CAPS PDF, in `pydelity-output/caps-0.3.0-nbr/` (no
  verifier) and `pydelity-output/caps-0.3.0-nbr-verify/` (all verifiers), read
  with `folder_summary.py`, `forms.py`, `mismatch.py`, the new `box_starts.py`,
  reads of single breaks and pages, and the PDF's drawings, against C54's runs.
  - Both `completed`, 142 pages. Without verifiers $31.52 (survey $1.81,
    extraction $18.76, page breaks $10.95). With them $49.20 (survey $3.58,
    extraction $33.07, page breaks $12.55).
  - No failing check on a kept or a verifier verdict, no hint difference, and no
    difference between the two judgments at any break.
  - Pieces: 13 `new_entry`, 5 `append_rows`, 3 `continue_text` and 2
    `merge_split_row` without verifiers, and 12, 5, 3 and 2 with them. A
    continuing container is recorded at 48 and 45 breaks (C54: 38 and 33). Each
    run carries something on (a piece, a continuing container or a box in two
    forms) at every break where its C54 counterpart did, and at 9 and 14 more
    breaks. The two runs agree on every break.
  - Split cells: 0028-0029 joins the PHONICS label with `repeat` and a new
    bullet with `newline`, and 0030-0031 a new bullet with `newline`, in both
    runs.
  - One form: the ASSESSMENT band is in a table cell on 1 page and a heading in
    a box on 47 without verifiers, 4 and 44 with them (C54: 9 and 39, 13 and
    35). `mismatch.py` counts 1 break without verifiers and 4 with them (C54: 8
    and 13). The one without verifiers, 0026-0027, is in both runs and is a
    false hit: page 26 ends with the daily programme's callout boxes and page 27
    opens the overview table, and both judgments rightly say nothing continues.
  - The other 3, with verifiers only, are 0065-0066, 0085-0086 and 0097-0098.
    The extractor gave pages 85 and 97 each as one table holding a box's title,
    heading row and body, and page 66 the rest of a box as a table of one cell,
    while the other side is a container. The extraction verifier changed none of
    the three. The run without verifiers gives all three boxes as containers on
    both sides. Both judgments record each box in `mismatched_boxes` with the
    same pair, and `run.json` lists each as `box_forms_differ` with the table as
    `item_id`, so none passes silently. L19.
  - R-7's spots. Page indexes 39, 56 and 58 are containers in both runs. Of the
    36 pages where a box starts (a table with a "SUGGESTED CONTACT TIME" cell),
    `box_starts.py` finds the table holding more than the heading rows on 4
    without verifiers and 10 with them, against 15 and 25 in C54 by the same
    count. C54's 13 and 20 came from a stricter reading. At 0115-0116 and
    0129-0130 both runs now carry the bullet list on, as a continuing container
    with a `new_entry` piece. In C54, 0115-0116 failed `joins` and 0129-0130
    recorded nothing. 0065-0066 is the same without verifiers and the listed box
    with them. The other tables that hold a box's body end a box that fits on
    its page (0059-0060 in both runs, and 0078-0079, 0084-0085 and 0109-0110
    with verifiers). A new requirements table starts on the next page, and both
    judgments say nothing continues.
  - Survey, not this cycle's code: this time the survey's verifier kept the page
    furniture label, so the run with verifiers lists no `no_matching_label`
    issue. The run without verifiers lists 6 `page_number_differs` from the
    survey and 1 `no_matching_label`.
- **C66.** Copying from a neighbor, and cost.
  - `copied.py` lists every line of 40 or more characters found on two
    neighboring pages. Five PDFs: only the CAPS excerpt has any, 8 lines, the
    same as in C53: the repeated table title and one bullet the PDF prints on
    both pages. Whole CAPS: 333 lines in each of C54's two runs and these two,
    the same set in all four, which is the curriculum repeating itself from term
    to term. No line shows up only once neighbors are sent, and no `text_added`
    issue points at a neighbor's text.
  - Page extraction cost $4.66 on the five PDFs against $3.35 in C53 (39% more).
    On the whole CAPS PDF, $18.76 against $11.08 without verifiers (69% more)
    and $33.07 against $17.78 with them (86% more), where the extraction
    verifier's share doubled ($13.88 against $6.76). The design estimated about
    60% and three quarters. The docs quote no such ratio. All the runs together
    spent $88.98. L19.
- **C67.** `node .standards/bin/check.mjs`: passed after this report and
  `STATE.md` were updated.
- **C68.** An extra run the user chose, beyond G-2: `data/imnci.pdf` (94 pages,
  English and Amharic, many framed boxes and tables) in
  `pydelity-output/imnci-0.3.0-nbr/`, on HEAD `63272a8` (23:00 to 23:09 UTC),
  read against the earlier run `pydelity-output/imnci/`, which predates the
  neighboring pages and `mismatched_boxes`. Read with `folder_summary.py`,
  `mismatch.py`, `copied.py`, reads of single breaks and pages, and page images
  rendered from the PDF.
  - `completed`, $22.54 (survey $1.31, extraction $13.50, page breaks $7.74),
    against $18.11. Page extraction cost 49% more.
  - No failing check and no hint difference. No verdict records a box in two
    forms, and none is missed. `mismatch.py` flags 3 seams (the earlier run had
    2), and all 3 are false hits. At 0072-0073 a self-contained annex ends and a
    new framed section starts. At 0084-0085 and 0085-0086 a rotated recording
    form puts its blank ruled area and closing prompts on the next page, split
    by column, not by row, and the next page then starts a new form. Both runs
    say nothing continues there, and the verdict format has no join for a table
    split by column. The earlier run's 2 seams are gone: at 0086-0087 both pages
    now give a table, joined by `append_rows` as before.
  - Continuing containers at 7 breaks (earlier 6). The page images bear out
    0040-0041 losing one (page 41's boxes are closed and page 42 starts another
    frame) and 0076-0077 and 0077-0078 gaining one (the "TREATMENT INSTRUCTIONS"
    frame carries on with its title repeated). 0082-0083 loses one where the
    "OTP MANAGEMENT OF UNCOMPLICATED SAM" frame carries on in the same way, so
    the judge's calls on these page-wide frames still vary. At 0070-0071 the
    earlier run linked list entry 4 to entry 5, which resumes after a table and
    a paragraph, and this run does not. No text is lost at any of these breaks.
  - Page extraction lists 5 `reading_order` issues, against 11. `copied.py`
    finds 71 lines on two neighboring pages, against 67. The 5 lines found only
    in this run are printed on both pages in the PDF's text layer, so none is
    copied from a neighbor.
- **C69.** `node .standards/bin/check.mjs`: passed after C68 was written.
- **C70.** An extra run the user chose, beyond G-2:
  `data/math_wolof_OA_fixed.pdf` (59 pages, French and Wolof, one data table on
  most pages) in `pydelity-output/wolof-0.3.0-nbr/`, on HEAD `63272a8` (23:22 to
  23:25 UTC), read against the earlier run
  `pydelity-output/math_wolof_OA_fixed/`, which predates the neighboring pages.
  Read with `folder_summary.py`, `mismatch.py`, `copied.py` and a page-by-page
  comparison of forms and text.
  - `completed`, $10.85 (survey $0.82, extraction $6.00, page breaks $4.02),
    against $8.00. Page extraction cost 79% more.
  - Every page file was extracted again (59 requests in this run, new
    timestamps, none byte-identical), and each page's text is the same as
    before. The forms are the same too: 53 tables and no container in both runs,
    with the same number and widths of tables on every page, so the boxed-layout
    rules turned no data table into a container.
  - No failing check and no hint difference. Every break keeps the same pieces,
    26 `append_rows` and 32 with nothing, with the same repeated header rows,
    and all 26 join tables of the same width. No box in two forms is recorded or
    flagged.
  - `copied.py` finds the same 53 lines on two neighboring pages in both runs,
    so nothing is copied from a neighbor. The survey's 16 `page_number_differs`
    issues are as before.
- **C71.** `node .standards/bin/check.mjs`: passed after C70 was written.
- **C72.** An extra run the user chose, beyond G-2: `data/gpf_math.pdf` (120
  pages, grade tables that run across pages, with small illustrations in their
  cells) in `pydelity-output/gpf-math-0.3.0-nbr/`, on HEAD `63272a8` (23:28 to
  23:38 UTC), read against C25's `pydelity-output/gpf-math-0.3.0/default/`,
  which predates the neighboring pages. Read with `folder_summary.py`,
  `mismatch.py`, `copied.py`, a page-by-page comparison of tables and figures,
  and page images rendered from the PDF.
  - `completed`, $28.34 (survey $1.81, extraction $16.79, page breaks $9.75),
    against $22.68. Page extraction cost 51% more.
  - No failing check and no hint difference. The same breaks carry on as before:
    70 `append_rows`, 1 `continue_text` and 48 with nothing. No container on any
    page, and no box in two forms recorded or flagged.
  - Column layouts are no more consistent: 33 of the 70 `append_rows` joins
    still link tables of different widths (3, 4, 6 or 7 columns).
  - Grade tables split at their figures or strand headings: pages 72, 82 and 93
    now give one table each, and page 49 is newly split into three. Pages 56 and
    64 stay split. So breaks counting 0 repeated header rows, where the next
    page's printed header would stay a body row, fall from 5 to 3: 0049-0050,
    0056-0057 and 0064-0065. The 0049-0050 verdict's reason says why.
  - Page 32 drops its six small illustrations (shapes, nets and views of solids)
    with no item for them, where the earlier run gave six figures after the
    table. It is the only page whose figures changed, and no check or review
    issue notes it. L19.
  - `text_dropped` lists the same 70 issues on the same 32 pages, and all 70 are
    false alarms. 65 are lines that run across the grade columns, such as "x x x
    a a" and the header "123456789", which the tables hold in order, one mark
    per cell. The other 5 are the running footer on page indexes 19, 40, 96, 106
    and 114, which are full-page divider pages ("TABLE 4…", "Grade 1", "Grade
    8", "Grade 9", "GLOSSARY"). The footer is in their text layer but covered by
    the page's maroon or grey background, so it is not printed, and page
    extraction, which reads text from the image, rightly leaves it out. The user
    caught this one. `copied.py` finds the same 138 lines on two neighboring
    pages in both runs, so nothing is copied from a neighbor.
- **C73.** `node .standards/bin/check.mjs`: passed after C72 was written.

Fifth pass, from the repository root on 2026-11-29, macOS arm64, Python 3.13.9
in `.venv`, on HEAD `9176e86` with a clean tree. The tree was clean after every
check.

- **C44.** Reconciliation. `node .standards/bin/check.mjs` at the start found
  four problems, all in this report: it was `COMPLETE` and did not account for
  `AC-065` to `AC-068`. This pass accounts for them. The record, source, test
  and doc hashes under **Fifth pass** match the verification report, the
  implementation review and the documentation record.
  `git diff --stat b5fc7ef HEAD` lists the files there and nothing under
  `scripts/`, `examples/`, `tests/fixtures/`, `.github/`, `pyproject.toml` or
  `uv.lock`. The built join, cue, heading and extraction rule, the design and
  the docs say the same thing. Which real runs still apply: none of C42 and C43.
  Every page-break request carries the changed "Text joins" rule and hints
  heading, every page extraction request carries the new rule, and page files
  extracted before it are reused as they are while page extraction's
  `PROMPT_VERSION` is 1.
- **C45.**
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`: 263
  passed, exit 0, in 13.4 s (V19 is the new test).
  `pytest -q --doctest-modules src`: 40 passed, 1 skipped. `ruff check`,
  `ruff format --check` (101 files) and `ty check` on `scripts src tests`: all
  pass.
- **C46.** `estimates_check5.py` in this session's scratchpad: C29's script with
  a third folder that turns on only page extraction's verifier
  (`advanced.extraction.verify: true`). It starts the stand-in with the smoke
  script's fixture answers and runs `.venv/bin/pydelity` on
  `irs_form_1040a_1965_scan.pdf` with no real key. Estimates: survey about
  $0.24, at most $2.53; extraction about $0.23, at most $4.82; extraction with
  its verifier about $0.46, at most $10.42; page breaks about $0.14, at most
  $2.49; with the page-break verifier about $0.28, at most $4.98. Each matches
  `costs.md`, `verifiers.md` and `first-survey.md` exactly. All eight runs
  exited 0 with 0 review issues, and the stand-in got 17 requests.
- **C47.** `scripts/generate_reference_docs.py`, then the prek hook's Prettier
  3.10.1 `--write` on the 13 reference pages: `git status` clean. The hook was
  run by its binary, because the sandbox blocks prek's log file under
  `~/.cache/prek`. Prettier `--check` on every tracked Markdown file but
  `CHANGELOG.md`: all pass. The hook's `markdownlint-cli2`: 243 files, 0 issues.
  `pnpm run build` in `docs/`: 32 pages. `pnpm run check-links`: 32 HTML pages
  checked, exit 0.
- **C48.** `gh pr list --head tz6/pipeline-step-3 --state all` and
  `gh api .../commits/9176e86.../check-runs`, outside the sandbox for `gh`'s TLS
  check: pull requests 16, 17 and 18 are closed, 18 at 16:23 UTC on 2026-11-29
  with head `ce12105`. `9176e86`, local HEAD and the remote branch, has 0 check
  runs.
- **C49.** Reading for the docs' claims. The report prints each cell join as
  given (`report/html.py`), so `newline` needs no new wording there. The survey
  prompt tells its model that page indexes start at 0 and gives page ranges by
  index. A search of all docs for `newline` and one-column wording finds only
  the lines this rework wrote and `page-breaks.md`'s `text_join` entry, which
  still says `newline` is for code, as the code has it. The added doc lines hold
  no AC or DEV IDs, no British spellings and no compatibility wording.
- **C50.** Real runs on the changed prompts:
  `find pydelity-output -newer src/pydelity/verifying/prompts.py -name run.json`
  finds none. The newest folders are the whole-CAPS, imnci, Afrikaans and Wolof
  runs, written from 13:57 to 15:37 UTC on 2026-11-29, before the rework. A
  planning aid (`step_costs.py`, scratchpad) sums their `cost.jsonl`: the whole
  CAPS PDF (142 pages) cost $23.42 with no verifier (survey $1.81, extraction
  $10.64, page breaks $10.97) and $30.22 with all verifiers. The five test PDFs
  cost $7.03 from scratch in `real-0.3.0/anthropic/default/` (slides $2.31, W-9
  $1.86, CAPS excerpt $1.51, Arabic $0.83, Chinese $0.52).
- **C51.** `node .standards/bin/check.mjs`: passed after this report and
  `STATE.md` were written.

Fifth pass, on resume on 2026-11-29, after the user opened draft pull request 19
and ran the commands G-2 lists. HEAD `c0eb10f`, clean tree, equal to
`origin/tz6/pipeline-step-3`. It adds only this report and `STATE.md` to
`9176e86` (`git diff --stat 9176e86 c0eb10f`), so every identity under **Fifth
pass** still holds and C44 to C49 stand. The scratch scripts named below are in
this session's scratchpad and only read the run folders.

- **C52.** `gh pr view 19 --repo IDinsight/pydelity` with its check rollup,
  outside the sandbox for `gh`'s TLS check: a draft to `main`, open, head
  `c0eb10f`. `Wheel install` passes on `ubuntu-latest`, `windows-latest` and
  `macos-latest`. `Lint and test`, `Lint and test (Python 3.13)`,
  `Test (Python 3.14)`, `Build the docs` and `TruffleHog secret scan` pass.
  `Publish to GitHub Pages` is skipped, as on every pull request. G-1 is closed.
- **C53.** The five PDFs, in
  `pydelity-output/real-0.3.0-box/anthropic/{default,verify}/`, read with
  `runs_summary.py`, `verdict_diff.py` against C42's folders, `split_cells.py`
  and `form_counts.py`.
  - `default/` ran all three steps on each PDF for $6.63 (slides $2.19, W-9
    $1.82, CAPS excerpt $1.50, Arabic $0.62, Chinese $0.50). `verify/` reused
    `default/`'s survey and page files and added the second judgment for $2.46,
    about what the judge cost, as a later verifier run does (L6). Every run
    `completed`.
  - At all 29 breaks every kept verdict passes every check, no hint differs,
    page breaks list no review issue, and the second judgment matches the first.
    The judge and the verifier each took a second try at W-9 break 0002-0003.
  - Against C42, two CAPS excerpt verdicts changed, both as `AC-066` intends. At
    break 0001-0002 cell 4 now joins with `newline`: its text before the break
    ends "-ful, -ness)" and after it starts "• Uses words that are pronounced".
    At 0003-0004 cell 2 now joins with `newline` too: "broke a window" ends a
    line and "• Gives an opinion on what was read" starts the next. R-3's
    `repeat` cell at 0001-0002 and R-6's `append_rows` at 0004-0005 stay. Every
    other difference is an item ID that moved with the new page files.
  - Page extraction gives the same tables and columns as before. The Arabic
    first page no longer has a container. Its review issues are dropped and
    added text, one reading order, and two `no_matching_label` on the Chinese
    PDF. None changes a verdict.
- **C54.** The whole CAPS PDF, in `pydelity-output/caps-0.3.0-box/` (no
  verifier) and `pydelity-output/caps-0.3.0-box-verify/` (all verifiers), read
  with `folder_summary.py`, `forms.py`, `mismatch.py`, `table_shape.py`,
  `lost.py` and two page images rendered from the PDF.
  - Both `completed`, 142 pages. Without verifiers $23.78 (survey $1.81,
    extraction $11.08, page breaks $10.89). With them $34.07 (survey $3.68,
    extraction $17.78, page breaks $12.61).
  - Both runs keep the same pieces at 22 of 141 breaks: 11 `new_entry`, 6
    `append_rows`, 3 `continue_text`, 2 `merge_split_row`. A continuing
    container is recorded at 38 and 33 breaks. Before the rework the run with
    verifiers had 17 `merge_split_row` pieces. Most of those boxes are now
    containers, so their lists carry on inside a continuing container instead.
  - Split cells (`AC-065`, `AC-066`): the two left, breaks 0028-0029 and
    0030-0031, join a cell that starts a new bullet with `newline`, and the
    PHONICS label with `repeat`, in both runs.
  - Hints (`AC-067`): no hint differs at any break.
  - The boxed rule (`AC-068`): the ASSESSMENT band is in a table cell on 9 pages
    and a heading in a box on 39 without verifiers, 13 and 35 with them. Before
    the rework it was 12 and 34, and 40 and 8. `mismatch.py` counts the breaks
    where the earlier page's last item and the later page's first are a table on
    one side and an item in a container on the other, and the later page does
    not open a new requirements table. Without verifiers: 25 before, 8 now. With
    verifiers: 21 before, 13 now.
  - **R-7, the body of a box that opens with a two-cell row.** Each requirements
    box opens with its title, its term and a heading row of two cells, such as
    "LISTENING AND SPEAKING (ORAL)" beside "SUGGESTED CONTACT TIME", then runs
    down in one column (CONTENT/CONCEPTS/SKILLS, the grey ASSESSMENT band). The
    rule's "a table has cells lined up in two or more columns" fits the heading
    row, so each page where a box starts keeps a table (36 such pages in each
    run). On most of them page extraction gives only the heading rows as the
    table and the box's body as a container, and the body carries on as a
    container on the next page. But on 13 of the 36 without verifiers and 20
    with them the table also holds the body, such as PDF pages 116 and 130,
    while the next page, all body, is a container. At most of the breaks
    `mismatch.py` counts, the table side is such a page (`table_shape.py`: rows
    of one and two cells). Page indexes 39 and 56 (no verifier) and 58 (with
    verifiers) are one-column tables all the same. At these breaks the verdict
    records nothing, so assembly will not join the box. At 0129-0130 (no
    verifier) and 0065-0066 (with verifiers) the box's bullet list carries on
    with a new bullet, and nothing records it or lists the break. The second's
    reason says it "drops a real continuation". No sentence is cut and no text
    is lost: the bullets on both sides are whole.
  - **0115-0116**, in both runs: the kept verdict is `append_rows` from table
    `p0115-002` to list `p0116-002` in a container, which fails `joins`, so the
    break is listed. With verifiers the second judgment says nothing continues,
    and `verdicts_differ` lists that too. The page images show the ASSESSMENT
    bullets running on.
  - Better than before: breaks 0051, 0059, 0078, 0084 and 0096, where a new
    requirements table starts, now say nothing continues. The old run without
    verifiers carried them on. The breaks the user named: 0130-0131 is
    `new_entry` with a continuing container in both runs. 0039-0040, 0040-0041
    and 0131-0132 say nothing continues, and 0039-0040 records a continuing
    container in the run with verifiers.
  - A verdict with `continues: false` and a continuing container is now common
    (32 breaks and 27, against 16 and 0 before). That fits the contract: the
    instructions list a box that carries on "also when the content inside it
    starts something new", and `continues` is true exactly when a piece is
    listed (design, `continues` check). It reflects more boxes as containers,
    not a defect.
  - Survey, not this cycle's code: with verifiers the survey's verifier
    corrected the profile and dropped its `page_furniture` label, so page
    extraction gives page furniture the label `other` and lists 140
    `no_matching_label` issues. The survey and page files are 0.2.0's behavior
    (L17).
- **C55.** `node .standards/bin/check.mjs`: passed after this report and
  `STATE.md` were written.

Fourth pass, from the repository root on 2026-11-28, macOS arm64, Python 3.13.9
in `.venv`, on HEAD `b5fc7ef` with a clean tree. The tree was clean after every
check. These are history now: C40, C42 and C43 no longer stand for `AC-042`,
`AC-061` and `AC-062` (C44, C48).

- **C36.** Reconciliation. The record hashes under **Fourth pass** match the
  documentation record's list. `git diff --stat e3cebcf HEAD` lists the files
  there and nothing under `tests/`, `scripts/`, `examples/`, `.github/`,
  `pyproject.toml` or `uv.lock`. Every record accounts for `AC-064`, and
  `check.mjs` passes. The built cue, the design's **Judge request** item 7 and
  `page-breaks.md` say the same thing. Which real runs still apply: none of C34
  and C35 for acceptance. Every judge and verifier request carries the changed
  "Tables" rule, so any break with a table could change, not only CAPS pages
  5–6. With `PROMPT_VERSION` still 1, rerunning in those folders would reuse the
  verdicts made without the cue.
- **C37.**
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`: 262
  passed, exit 0, in 10.8 s. `pytest -q --doctest-modules src`: 40 passed, 1
  skipped. `ruff check`, `ruff format --check` (101 files) and `ty check` on
  `scripts src tests`: all pass. `scripts/generate_reference_docs.py`, then
  Prettier 3.10.1 `--write` on the 13 reference pages: `git status` clean.
- **C38.** `estimates_check.py` (C29's scratch script, no real key) again:
  survey about $0.24, at most $2.53; extraction about $0.23, at most $4.81; page
  breaks about $0.14, at most $2.49 (1 break, up to 3 requests); with the
  verifier about $0.28, at most $4.98 (up to 6 requests). Same as C29, and as
  `costs.md`, `verifiers.md` and `first-survey.md` quote. All six runs exited 0
  with 0 review issues, and the stand-in got 11 requests. The allowance change
  moves only the estimate made before a survey exists, which no doc quotes.
- **C39.** Prettier `--check` on every tracked Markdown file but `CHANGELOG.md`:
  all pass. `markdownlint-cli2`: 243 files, 0 issues. `pnpm run build` in
  `docs/`: exit 0, 32 pages. `pnpm run check-links`: 32 HTML pages checked,
  exit 0.
- **C40.** `gh pr view 18` and `gh pr checks 18`, outside the sandbox for `gh`'s
  TLS check, then `git fetch origin tz6/pipeline-step-3`: pull request 18 is a
  draft, open, into `main`, head `b5fc7ef`, equal to local HEAD and the remote
  branch. Every check passed: `Lint and test`, `Lint and test (Python 3.13)`,
  `Test (Python 3.14)`, `Wheel install` on `macos-latest`, `ubuntu-latest` and
  `windows-latest`, `Build the docs` and `TruffleHog secret scan`.
  `Publish to GitHub Pages` is skipped, as on every pull request.
- **C41.** `node .standards/bin/check.mjs`: passed before this pass and after
  this report and `STATE.md` were written.
- **C42.** The user's runs of the five PDFs on the prompt with the finished-row
  cue, in `pydelity-output/real-0.3.0-row/anthropic/{default,verify}/`, read
  with the scratch scripts (`runs_summary.py`, `verdict_diff.py`, next to
  `estimates_check.py`) over `run.json`, `cost.jsonl`, `page_breaks/` and
  `report.html`.
  - Each `default/` folder is a copy of C34's `default/` folder with
    `page_breaks/` deleted, and its `pdf_survey.json` and `pages/` are
    byte-identical to C34's. Each `verify/` folder is a copy of the finished
    `default/` folder, run at once with `verify-page-breaks.yaml`.
  - All ten runs `completed`, with no warning. `default/`: 30 judge requests
    (one W-9 retry at pages 3–4 after a failed check), $2.52. `verify/`: 30
    verifier requests (the same retry), $0.25, with 545,476 of 546,059 input
    tokens read from the prompt cache. Every kept verdict and every second
    judgment passes every check, with no hint difference and no page-break
    review issue. The second judgment matches the first at all 29 breaks, each
    `verify/` report card says `its verdict matches`, and each `default/` card
    says `no verifier ran`. Each `verify/` folder kept the `default/` verdicts.
    The review lists hold only page extraction's issues from the reused page
    files, as in C23 and C34.
  - 28 of the 29 kept verdicts equal C34's, which C34 read as right on the same
    page files. That includes CAPS pages 2–3, still `merge_split_row` with R-3's
    `repeat` label cell. Both judgments' reasons say the row's Grade 3 cell runs
    to the bottom of the table on page 2 with no blank space left, so the row is
    cut. CAPS pages 4–5 also stays `merge_split_row`, as in C23 and C34.
  - **R-6, CAPS pages 5–6: fixed.** Both judgments now give `append_rows` from
    `p0004-003` to `p0005-004`, with one repeated header row, the repeated title
    `p0005-003` and the marker `(contd)` on row 1. Both reasons give the cue:
    page 5's last row ends with "calendar" and blank space below it, so it is
    finished, and the "READING AND VIEWING (contd)" row on page 6 is a new row.
    This is the verdict C23 read as right, except that C23's marker text was the
    whole label and this one is `(contd)` alone, as in C34. Both name the marker
    on the same cell, and the `markers` check passes.
  - Not exercised, as in C23 and C34: no right-to-left or Chinese text join on
    real data.
- **C43.** The user's GPF reading runs on the same prompt, in
  `pydelity-output/gpf-reading-0.3.0-row/{default,verify}/`, read with
  `gpf_summary.py` and `verdict_diff.py` and compared with C35's kept verdicts.
  - `default/` is a copy of C35's `default/` with `page_breaks/` deleted, with
    byte-identical survey and page files. `verify/` is a copy of the finished
    `default/`, run at once with `verify-page-breaks.yaml`.
  - Both runs `completed`, with no warning. `default/`: 152 judge requests (one
    retry) from 02:55:40 to 02:56:58 UTC, $11.16. `verify/`: 152 verifier
    requests (one retry) from 02:57:05 to 02:58:18 UTC, $1.15, with 2,799,923 of
    2,801,029 input tokens read from the cache.
  - 151 breaks: nothing continues at 96, `append_rows` at 52, `continue_text` at
    2 and `new_entry` at 1. Every kept verdict and second judgment passes every
    check, with no hint difference and no page-break review issue. The second
    judgment matches the first at all 151 breaks, each `verify/` card says
    `its verdict matches`, and `verify/` kept the `default/` verdicts.
  - All 151 kept verdicts equal C35's, which C25, C26 and C35 read as right on
    the same page files. Pages 107–108 still say nothing continues, and both
    reasons cite the short last line with room left on it. None of the 52
    `append_rows` breaks moved.

Third pass, on HEAD `767dad1` with a clean tree:

- **C27.** Reconciliation. The record hashes above match the documentation
  record's list. `git diff --stat c6c1555 HEAD` lists the files under **Third
  pass**. Every record accounts for `AC-063`, and `check.mjs` passes. Which real
  runs still apply: none of C23 to C25 for acceptance. Every judge and verifier
  request carries the changed rule, so any verdict could differ with the cue,
  not only at pages 107–108. Narrow table cells and short lines in slides are
  where a short last line is common, so CAPS, the slides and GPF reading are
  where a change would show. With `PROMPT_VERSION` still 1, rerunning in those
  folders would reuse the verdicts made without the cue.
- **C28.**
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`: 262
  passed, exit 0, in 11.3 s. `pytest -q --doctest-modules src`: 40 passed, 1
  skipped. `ruff check`, `ruff format --check` (101 files) and `ty check` on
  `scripts src tests`: all pass.
- **C29.** A scratch script
  (`/private/tmp/claude-501/-Users-tzz--claude-spares-spare-1wt9Mq/54f9961a-8003-4cd7-a228-edf1ea248f01/scratchpad/estimates_check.py`)
  started the stand-in with the smoke script's fixture answers and ran
  `.venv/bin/pydelity` on `irs_form_1040a_1965_scan.pdf` with no real key: three
  paused runs with default settings, then three in a fresh folder with
  `advanced.page_breaks.verify: true`. Estimates: survey about $0.24, at most
  $2.53; extraction about $0.23, at most $4.81; page breaks about $0.14, at most
  $2.49 (1 break, up to 3 requests); with the verifier about $0.28, at most
  $4.98 (up to 6 requests). Each matches `costs.md`, `verifiers.md` and
  `first-survey.md` exactly. All six runs exited 0 with 0 review issues, and the
  stand-in got 11 requests.
- **C30.** `scripts/generate_reference_docs.py`, then Prettier 3.10.1 `--write`
  on the 13 reference pages: `git status` clean. Prettier `--check` on every
  tracked Markdown file but `CHANGELOG.md`: all pass. `markdownlint-cli2`: 243
  files, 0 issues. `pnpm run build` in `docs/`: exit 0, 32 pages.
  `pnpm run check-links`: 32 HTML pages checked, exit 0.
- **C31.** `gh pr list --head tz6/pipeline-step-3 --state all`, the branch API
  and `gh api .../commits/767dad1.../check-runs`, outside the sandbox for `gh`'s
  TLS check: pull requests 16 and 17 are both closed (17 at 20:36 UTC, head
  `51fd923`). The remote branch is at `767dad1`, which has no check run.
- **C32.** `node .standards/bin/check.mjs`: passed before this pass and after
  this report and `STATE.md` were written.
- **C33.** `gh pr view 18` and `gh pr checks 18`, outside the sandbox for `gh`'s
  TLS check, then `git fetch origin tz6/pipeline-step-3`: pull request 18 is a
  draft, open, into `main`, head `767dad1`, equal to local HEAD and the remote
  branch. Every check passed: `Lint and test`, `Lint and test (Python 3.13)`,
  `Test (Python 3.14)`, `Wheel install` on `macos-latest`, `ubuntu-latest` and
  `windows-latest`, `Build the docs` and `TruffleHog secret scan`.
  `Publish to GitHub Pages` is skipped, as on every pull request.
- **C34.** The user's runs of the five PDFs on the changed prompt, in
  `pydelity-output/real-0.3.0-cue/anthropic/{default,verify}/`, read with
  scratch scripts over `run.json`, `cost.jsonl`, `page_breaks/`, `pages/` and
  `report.html`. `verdict_diff.py` (scratchpad, next to `estimates_check.py`)
  compared each kept verdict with C23's, without the reason text.
  - Settings as in C23. Each `default/` folder is a copy of the C23 `default/`
    folder with `page_breaks/` deleted, and its `pdf_survey.json` and `pages/`
    are byte-identical to C23's. Each `verify/` folder is a copy of the finished
    `default/` folder, run at once with `verify-page-breaks.yaml`.
  - All ten runs `completed`, with no warning. `default/`: 30 judge requests
    (one W-9 retry after a failed check), $2.35. `verify/`: 30 verifier requests
    (the same W-9 retry), $0.24, with 540,376 of 540,940 input tokens read from
    the prompt cache. Every kept verdict and every second judgment passes every
    check, with no hint difference and no page-break review issue. The second
    judgment matches the first at all 29 breaks, each `verify/` report card says
    `its verdict matches`, and each `default/` card says `no verifier ran`. Each
    `verify/` folder kept the `default/` verdicts unchanged.
  - 28 of the 29 kept verdicts equal C23's, which C23 read as right on the same
    page files: nothing continues at every slides, Arabic and Chinese break, W-9
    pages 1–2 continue the sentence cut at "because they", W-9 pages 3–4 give
    R-1's `new_entry`, and the CAPS breaks at pages 1–2, 2–3 (R-3's `repeat`
    cell), 3–4, 4–5, 6–7 and 7–8 are as C23 lists.
  - **R-6, CAPS pages 5–6 (R-4's break): wrong.** Both judgments now give
    `merge_split_row` from `p0004-003` to `p0005-004`, with `cell_joins`
    `[null, null, space, null, null]`, one repeated header row, the repeated
    title and the marker `(contd)` on row 1. C23's two judgments gave
    `append_rows`. The model's reason reads "READING AND VIEWING (contd)" as the
    same row resuming. Page 5's last row is the tail of page 4's row: only its
    Grade 1 cell holds text, three bullets ending "e.g. a. calendar". The row
    then ends, with the rest of the page blank. In the PDF the table's text on
    page 5 runs to x 173 of 595 on a page printed sideways, against x 565 on
    page 4. On page 6 the Grade R, 2 and 3 cells, empty on page 5, open new
    sub-sections ("Independent Reading", "Group guided reading"). In one row
    their text would have flowed onto page 5's blank space, as Grade 1's did. So
    page 6's first row is a new row of the strand, and "(contd)" says the strand
    carries on. Assembly would merge two rows, run "calendar" into "Group guided
    reading" in the Grade 1 cell, and could print the strand's label twice. No
    text is lost. The two identical requests agree, so no `verdicts_differ`
    issue flags it. This break has now changed with each prompt: the pre-rework
    judge merged, the first rework's prompt appended, and the cue's prompt
    merges. The prompt says what a split row is, but not that a row ending with
    blank space below it is finished.
  - Not exercised, as in C23: no right-to-left or Chinese text join on real
    data.
- **C35.** The user's GPF reading runs on the changed prompt, in
  `pydelity-output/gpf-reading-0.3.0-cue/{default,verify}/`, read like C25 and
  compared with C25's kept verdicts.
  - `default/` is a copy of C25's `default/` with `page_breaks/` deleted, with
    byte-identical survey and page files. `verify/` is a copy of the finished
    `default/`, run at once with `verify-page-breaks.yaml`.
  - Both runs `completed`, with no warning. `default/`: 152 judge requests (one
    retry) from 23:32:37 to 23:33:55 UTC, $11.07. `verify/`: 153 verifier
    requests (two retries) from 23:34:01 to 23:35:12 UTC, $1.15, with 2,795,391
    of 2,797,486 input tokens read from the cache.
  - 151 breaks: nothing continues at 96, `append_rows` at 52, `continue_text` at
    2 and `new_entry` at 1. Every kept verdict and second judgment passes every
    check, with no hint difference and no page-break review issue. The second
    judgment matches the first at all 151 breaks, each `verify/` card says
    `its verdict matches`, and `verify/` kept the `default/` verdicts.
  - 150 kept verdicts equal C25's, which C25 and C26 read as right on the same
    page files. The one that changed is pages 107–108: nothing continues now,
    and the model's reason names the cue ("a complete sentence on a short last
    line with plenty of room left, so that paragraph is finished"). R-5 is
    fixed. The four breaks where nothing continues and the later page opens with
    body text (pages 83–84, 87–88, 93–94 and 97–98) and the two text joins (8–9
    and 82–83) are unchanged.

Second pass, on HEAD `9dbe230` (later `51fd923`) with a clean tree:

- **C13.**
  `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`: 262
  passed, exit 0, in 11.5 s. Same count as Tester and the implementation review.
  `pytest -q --doctest-modules src`: 40 passed, 1 skipped.
- **C14.** `.venv/bin/python scripts/generate_reference_docs.py` wrote all 13
  reference pages. Prettier 3.10.1 (the pinned hook binary) `--write` on them,
  then `git status`: no change.
- **C15.** `pnpm run build` in `docs/`: 32 pages built. `pnpm run check-links`:
  "Checked local links and fragments in 32 HTML pages", exit 0. Prettier 3.10.1
  `--check` on every tracked Markdown file but `CHANGELOG.md`: all pass.
  `markdownlint-cli2` from the hook env: 243 files, 0 issues.
- **C16.** `.venv/bin/ruff check`, `ruff format --check` (101 files) and
  `ty check` on `scripts src tests`: all pass.
  `UV_CACHE_DIR=$TMPDIR/uvcache uv build --out-dir <scratch>`, then
  `.venv/bin/python -m twine check --strict`: `pydelity-0.2.0-py3-none-any.whl`
  and `pydelity-0.2.0.tar.gz` PASSED. This covers the changed README as the long
  description.
- **C17.** `gh pr list --head tz6/pipeline-step-3 --state all`,
  `gh api repos/IDinsight/pydelity/branches/tz6/pipeline-step-3` and
  `gh api .../commits/9dbe230.../check-runs`, outside the sandbox because `gh`'s
  TLS check fails inside it: pull request 16 closed at head `d2e8cca`, remote
  branch at `9dbe230`, no check runs.
- **C18.** A scratch script (not kept) started
  `tests/fixtures/mock_providers.py` with the fixture survey, page and break
  answers and ran `.venv/bin/pydelity` on `irs_form_1040a_1965_scan.pdf` with no
  real API key. The page-break verifier was turned on through a config file with
  `advanced.page_breaks.verify: true`, since the stand-in has no survey verdicts
  for the global `--verify`.
  - Paused runs 1 and 2 printed the survey estimate (about $0.24, at most $2.53)
    and the extraction estimate (about $0.23, at most $4.81) that `costs.md`
    quotes.
  - Run 3 printed the page-break estimate (about $0.14, at most $2.49, 1 break,
    up to 3 requests), then `nothing continues, 0 review issues, no verifier`,
    with 1 request.
  - Run 4, with the page-break verifier on over the same folder, logged
    `no verifier judged it, so the verifier judges it now and the judge's verdict is kept`,
    estimated only the verifier's request ($0.14 / $2.49), made 1 request and
    ended `verifier agrees`. The verdict file's `verification` holds `attempts`,
    `checks`, `differences` and `verdict`. `cost.jsonl` holds a `judge` and a
    `verifier` line. The report shows `its verdict matches`.
  - Run 5 reused everything with 0 requests.
  - A fresh folder with the verifier on and a second answer that says content
    continues: the estimate was
    `Page-break verification with its verifier cost estimate: about $0.28, at most $4.97 (1 break, up to 6 requests …)`,
    as `verifiers.md` quotes. It made 4 requests (the judge's, then the
    verifier's with 2 retries). The kept verdict says nothing continues. The one
    difference is `continues`, listed once as `verdicts_differ` in the CLI
    summary with the item and both pages. The verifier's failed `joins` check is
    in `verification.checks` and not on the review list. The report shows
    `its verdict differs in 1 place`.
- **C19.** Greps of the 249 lines the rework added to the docs and README: no
  DEV or AC IDs, KGForEdGlobal, STANDARDS, dates or step numbers, no British
  spellings, no compatibility wording and no semicolons in prose. A search of
  all docs for the reviewing verifier's wording (`corrected the verdict`,
  `correction_applied`, `passed the verdict` and similar) finds it only where
  the survey's and page extraction's verifiers are meant.
- **C20.** A planning aid for G-2, not evidence. A scratch script copied each
  `real-0.3.0/anthropic/default/<pdf>` folder without its `page_breaks/` and
  asked `pydelity.aestimate` offline, with no request. Surveys and page files
  are reused. Judging the 29 breaks again costs about $4.07 (slides $2.02, CAPS
  $0.97, W-9 $0.79, Arabic $0.15, Chinese $0.15). With only the page-break
  verifier on it costs about $8.15. The CAPS page files in the `default` folder
  are the ones extracted right (first pass, R-2).
- **C21.** `node .standards/bin/check.mjs`: passed before this pass and after
  this report and `STATE.md` were written.
- **C22.** `gh pr list --head tz6/pipeline-step-3 --state all`,
  `gh pr checks 17` and `gh api .../commits/51fd923.../check-runs`, outside the
  sandbox for `gh`'s TLS check, then `git fetch origin tz6/pipeline-step-3`:
  pull request 17 is a draft, open, into `main`, head `51fd923`, which equals
  local HEAD. Every check run is for `51fd923` and passed: `Lint and test`,
  `Lint and test (Python 3.13)`, `Test (Python 3.14)`, `Wheel install` on
  `macos-latest`, `ubuntu-latest` and `windows-latest`, `Build the docs` and
  `TruffleHog secret scan`. `Publish to GitHub Pages` is skipped, as on every
  pull request. `git diff --stat 9dbe230 51fd923` lists only this report and
  `STATE.md`. This repeats C13, C15 and C16 in CI on the committed content.
- **C23.** The user's post-rework runs, read with scratch scripts (not kept)
  over `run.json`, `cost.jsonl`, `page_breaks/`, `pages/`, `pdf_survey.json` and
  `report.html` in `pydelity-output/real-0.3.0-rework/anthropic/`. HEAD was
  `51fd923`, with only this report and `STATE.md` changed in the tree.
  - Settings: default in `default/` (`model` and `verify` unset, so
    `anthropic:claude-opus-5-5` at effort `high`, no verifier). In `verify/`,
    the same plus `advanced.page_breaks.verify: true` from
    `real-0.3.0-rework/verify-page-breaks.yaml`. Every request went to
    `claude-opus-5-5`.
  - All ten runs `completed`, with no error or warning. The survey and page
    extraction were reused in each, as planned (C20). Every folder's
    `pdf_survey.json` and `pages/` are byte-identical to the pre-rework
    `real-0.3.0/anthropic/default/` folder C12 read, and `verify/` has the same
    page files as `default/`.
  - Breaks: slides 15, CAPS 7, W-9 5, Arabic 1, Chinese 1, 29 in each mode, each
    with a verdict file and a report card beside its two pages.
  - `default/`: 30 judge requests (one W-9 retry), $2.51 this run, against the
    $4.07 estimate. Every kept verdict passes every check. No hint difference
    and no page-break review issue. The review lists hold only page extraction
    issues carried from the reused page files (slides 4 `text_dropped`, W-9 1
    `text_added`, Arabic 13 `text_dropped` and 10 `text_added`). Each report
    says `no verifier ran` for every break.
  - `verify/`: each break kept its first verdict, made no judge request, and got
    one verifier request, with one W-9 retry. That is 30 requests for $0.25,
    because 537,046 of their 537,608 input tokens were read from the prompt
    cache the minutes-old judge requests wrote. Every second judgment passes
    every check and matches the first, so `verification.differences` is empty at
    all 29 breaks, no `verdicts_differ` issue is listed, and each report says
    `its verdict matches`. This is `AC-060` on real data.
  - Against the pre-rework `default` verdicts, only three changed, at exactly
    the breaks R-1, R-3 and R-4 named. The other 26 are the same verdicts on the
    same page files, which C12 read as right: nothing continues at every slides,
    Arabic and Chinese break and at W-9 pages 2–3, 4–5 and 5–6, and W-9 pages
    1–2 continue a sentence cut at "because they" with a space.
  - R-1, W-9 pages 3–4: `new_entry` from text item `p0002-039` (exempt payee
    code 1, ending "section 401(f)(2).") to list `p0003-003`, whose first entry
    is code 2. Right: code 2 is a new entry, which the rework's text-item start
    (`AC-052`) and unfinished-text rule (`AC-054`) allow. Fixed.
  - R-3, CAPS pages 2–3: `merge_split_row` with `cell_joins`
    `[repeat, null, null, null, space]`, one repeated header row, the repeated
    title, and the `(contd)` marker on row 1 of `p0002-003`. Right: "PHONICS
    (contd)" only repeats "PHONICS", the Grade R to 2 cells of the later row are
    empty, and the Grade 3 bullet list carries on (`AC-053`). Fixed.
  - R-4, CAPS pages 5–6: both judgments now give `append_rows`, with the marker
    "READING AND VIEWING (contd)" on row 1 of `p0005-004`. The earlier page ends
    with the Grade 1 tail of the split row, and every column of the later row
    starts a new subsection ("Independent Reading", "Group guided reading"), so
    a new row of the same strand fits. Merging would also keep all text. The
    pre-rework judge merged here. The call is the user's to accept.
  - The other CAPS breaks: `append_rows` at pages 1–2, 3–4, 6–7 and 7–8, and
    `merge_split_row` at pages 4–5 with only the Grade 1 cell joined (`space`).
    Each later page repeats one header row and the overview title, and each
    verdict says so. Right. Every later table here counts one header row, so
    R-2's page file is not involved.
  - The six pre-rework `start_markers` false alarms on CAPS are gone. Each start
    on a strand label is an `append_rows` piece or carries a continuation
    marker, which `AC-055` skips.
  - Not exercised, as in C12: neither the Arabic nor the Chinese PDF carries
    text across its one break, so no right-to-left or Chinese text join ran on
    real data. The mocked tests cover both (`AC-040`).
- **C24.** The user's extra runs on GPF math (`data/gpf_math.pdf`, 120 pages,
  git-ignored), a kind of PDF the ACs do not name. Read with scratch scripts
  (not kept) over the same files as C23, in
  `pydelity-output/gpf-math-0.3.0/{default,verify}/`. HEAD and settings as in
  C23: `default/` ran all three steps from scratch with `-y -np`, and `verify/`
  is a copy of it rerun with `verify-page-breaks.yaml`.
  - Both runs `completed`. `default/` cost $22.68: survey $1.78, page extraction
    $11.10, and page breaks $9.81 for 129 judge requests, 10 of them retries
    after a failed check. `verify/` reused the survey and page files and made
    124 verifier requests (5 retries) for $9.66.
  - 119 breaks: nothing continues at 48, `append_rows` at 70, and
    `continue_text` with a space at 1 (pages 6–7, a sentence cut after
    "(UIS),"). Every kept verdict passes every check, with no hint difference
    and no page-break review issue. The second judgment matches the first at all
    119 breaks, and each card in the `verify/` report says
    `its verdict matches`.
  - A scripted check against the page files. The document repeats a heading at
    the top of each page of a table: the construct in Table 4, the grade in
    Table 5, and "GLOSSARY". 106 verdicts follow it exactly. A table continues
    when the later page repeats the heading above the earlier page's last table.
    Those verdicts name the right end and start tables, list the heading as
    repeated, and count the later header rows when they match the earlier
    header. Nothing continues where the construct or grade changes, at divider
    pages ("Grade 4", "TABLE 3: …") or in the front matter.
  - Reviewer read the other 13 by hand, and each is right. At pages 11–12, Table
    2 continues with no heading and two header rows repeated. At nine breaks,
    illustrations from the table's cells were extracted as figures after the
    table, so the piece ends at the table, since figures fit no join. Three are
    pages where page extraction split the grade table (L7).
  - Not exercised: the PDF is English and mostly tables, with no right-to-left,
    Chinese or form content.
  - Page extraction listed 70 `text_dropped` and 10 `artifacts` issues for this
    PDF. That is step 2, outside this cycle, and Reviewer did not read them.
  - The verifier run started at 21:27:57 UTC, 22 minutes after the judge's last
    request, when the prompt cache had expired. Only 650,490 of its 2,432,124
    input tokens were cache reads, and it cost about what the judge did (L6).
- **C25.** The user's extra runs on GPF reading (`data/gpf_reading.pdf`, 152
  pages, git-ignored), read like C24 in
  `pydelity-output/gpf-reading-0.3.0/{default,verify}/`, with the same HEAD,
  settings and commands.
  - Both runs `completed`. `default/` cost $24.06: survey $2.07, page extraction
    $10.90, and page breaks $11.09 for 152 judge requests (one retry). `verify/`
    started its verifier requests 2 minutes after the judge's last one. Its 152
    requests (one retry) cost $1.15, because 2,757,211 of their 2,758,316 input
    tokens were cache reads.
  - 151 breaks: nothing continues at 95, `append_rows` at 52, `continue_text`
    with a space at 3, and `new_entry` at 1. Every kept verdict passes every
    check, with no hint difference and no page-break review issue. The second
    judgment matches the first at all 151 breaks, and each card in the `verify/`
    report says `its verdict matches`.
  - The scripted check from C24 fits 124 breaks, with no difference. Reviewer
    read the other 27 by hand. In Appendix C each example's item table carries
    on onto the next page with its header row repeated and no caption, and the
    23 `append_rows` verdicts there are right. So are the `new_entry` in the
    list of tables at pages 5–6 and two text joins, at pages 8–9 (cut after
    "Department for") and 82–83 (cut after "A further").
  - Wherever nothing continues and the earlier page ends in body text, that text
    ends complete, as a sentence, a list entry or a reference. Reviewer looked
    at the four whose later page opens with body text (pages 83–84, 87–88, 93–94
    and 97–98) on page images rendered from the PDF. Each earlier page's last
    line stops short with room for the next word, so the paragraph ends there.
    Right.
  - **R-5, pages 107–108: wrong.** Both judgments give `continue_text` with a
    space from "…to supply a few households)." to "It had three wire wheels…",
    reading one paragraph split between sentences. The page image shows the last
    line "households)." stopping short, as at the four breaks above, so the
    paragraph ends. The PDF settles it. Item R3.3.1_M on page 150 asks about
    "The paragraph beginning 'It had three wire wheels …'", and the notes to
    R1.3.1_E count the petrol paragraph before it as the third. Assembly would
    merge the third and fourth paragraphs of "The First Car", though no text is
    lost. The two identical requests made the same mistake, so no
    `verdicts_differ` issue flags it. The prompt's rule, that a paragraph broken
    between two sentences with no new paragraph after the break is unfinished,
    is right. The judge misread whether a new paragraph starts. Page 107 sets
    the passage in a narrow column beside a picture, and page 108 runs it full
    width.
  - Page extraction listed 34 `artifacts`, 70 `text_dropped` and 10 `text_added`
    issues for this PDF. That is step 2, outside this cycle, and Reviewer did
    not read them.
- **C26.** A recheck of C23 to C25 at the user's request, with fresh scratch
  scripts (not kept) that read the raw run files and the two GPF PDFs' text
  layers rather than reusing the earlier scripts.
  - Every figure quoted in C23 to C25 recounted and matching: run status, cost
    per run and per step, requests per agent, joins, failing checks, hint
    differences, page-break review issues, verifier differences and cache reads.
    In each pair of folders the `verify/` kept verdicts are identical to
    `default/`.
  - R-5 confirmed from the PDF's text layer. On page 107 the paragraphs are set
    15 points apart line to line and 24 points apart between paragraphs. The
    last line, "households).", ends at x 145 in a column that reaches x 441,
    where " It had" needs about 31 points. Page 149 places "petrol" at the
    "beginning of third paragraph", and page 150 asks about "The paragraph
    beginning 'It had three wire wheels …'".
  - Text seams in both GPF PDFs where a verdict joins text, or the later page
    opens with body text, measured against the text layer and read where a
    one-line block left the measure open. Every verdict is right except R-5, and
    the four text joins break mid-sentence. At GPF reading pages 10–11 the
    footnote ends on page 10 ("…and assessments."), and "Glossary—" on page 11
    is a new paragraph, not a list entry.
  - One correction: L7 said page extraction split each of five pages into a
    header-only table and section tables. Only page 57 has a header-only part.
    On pages 65, 73, 83 and 94 the first part also holds data rows. L7 now says
    so. Its conclusion is unchanged.
- Reused without rerunning: Tester's Python 3.14 run, clean-install smoke test
  on macOS and the macOS wheel run on `e1d8cb9`, and Documenter's run of the
  `averify_breaks` example. They still apply because the code, scripts, examples
  and packaging inputs they ran are unchanged, apart from the README.

First pass (superseded, kept as history; full text in `53e978d`):

- C1 to C11 ran on `acee8e2` and `1a0cae1`, before the rework. C10 showed
  `Wheel install` passing on all three systems on `1a0cae1`. The rework changed
  the code since, so none of them is evidence now.
- C12 read the user's ten Anthropic runs of 2026-11-28 in
  `pydelity-output/real-0.3.0/anthropic/{default,verify}/`: all completed,
  $12.28 in all, 53 of 58 verdicts right. Issues R-1 to R-4 led to the rework.
  R-2 was a step 2 page-file fault in the `verify` CAPS folder, now recorded in
  `next_cycle_inputs.md`. Those runs used the earlier verdict rules and the
  reviewing verifier, so they cannot accept the reworked step.

## Findings

No material findings.

## Questions, Limitations, and Later Dependencies

Eighth pass: no gap blocks this gate, and no defect is established. The twelfth
rework's two entries hold (C80), and "The step 4 direction" below now words the
survey self-check as the user narrowed it. Pull request state was not rechecked,
as in the seventh pass. `Active Work.BlockedOn` is `NONE`.

- **L20 (new, from C80): the missing furniture label is more common than the
  notes' examples.** Besides the Japanese gazette and the whole-CAPS run, four
  more local Anthropic runs (BLS slides, the Arabic page, and the Chinese page
  with and without verifiers) have page furniture and no `artifact` label. The
  notes give their cases as examples and claim no count, so nothing in them is
  wrong. A Scoper weighing the survey check can count these too. Non-blocking,
  with no AC behind it.

Seventh pass, kept as history: no gap blocks this gate, and no defect is
established. Every item the sixth pass left for Synchronizer to carry into
`next_cycle_inputs.md` is there (C75, C76): the step 4 direction, L17, L19 and
the measured cost, and L4's title. Pull request state was not rechecked (`gh`
could not reach GitHub from the sandbox). That does not affect this gate,
because `AC-042`'s CI evidence still applies to the content (C77).
`Active Work.BlockedOn` is `NONE`.

Sixth pass, kept as history: no gap blocks this gate, and no defect is
established. The fifth rework's code, tests and docs hold up, CI passes on HEAD,
and the user accepted the real runs on the changed requests. Before that call,
G-2 blocked the gate: first because no such run existed, then because the runs
waited on the user's acceptance.

- **G-2, `AC-061` and `AC-062`, sixth pass on resume: closed, the user accepted
  the runs.** The user ran everything listed below on HEAD `63272a8`. C64 to C66
  read them as the next check below asks.
  - Reviewer finds nothing to raise. Every run completes with no failing check,
    no hint difference and no difference between the judgments. The five PDFs
    keep C53's verdicts. On the whole CAPS PDF, breaks with a box in two forms
    fall from 8 to none without verifiers and from 13 to 3 with them, and those
    3 are recorded and listed. R-7's spots carry on or are containers, nothing
    that carried on before stops, and no text is copied from a neighbor. L19
    notes three things the runs show that need no fix in this cycle, and a
    fourth from the extra GPF math run.
  - The user's call (2026-11-29, after C72): "ship 0.3.0 and record the step 4
    direction". The runs are accepted and G-2 is closed. The step 4 direction is
    recorded below, after L19.
- G-2 as it stood in the sixth pass before the runs: no run on the changed
  requests. Every page extraction request now carries the neighboring pages and
  the one-form rule, and every page-break request the boxes rule and
  `mismatched_boxes`, so none of C53 and C54 can stand for these ACs (C56, C61).
  - Owner: the user. An issue they raise goes to its owner first.
  - Needed: page files extracted again on the changed requests, in new output
    folders or with `--overwrite`, since page extraction's `PROMPT_VERSION` and
    fingerprints are unchanged and saved page files would be reused as they are.
    - `AC-061`: the five PDFs the AC names (slides, W-9, CAPS excerpt, Arabic,
      Chinese) with default settings.
    - `AC-062`: the same five with page-break verification's verifier on.
    - The whole CAPS PDF without and with verifiers, where the user raised R-7,
      since `AC-061` and `AC-062` accept the runs only with every raised issue
      resolved. The run with verifiers is the only one that exercises the
      extraction verifier with the neighbors.
    - Optional: GPF reading, for R-5 at pages 107–108, whose page files change
      with the neighbors though the page-break cue does not, and GPF math, the
      widest test of tables across pages.
  - Next check, once the runs exist. On the whole CAPS PDF: count with
    `mismatch.py` the breaks where a table meets a container, against 8 and 13
    in C54. Check that each one the verdict sees is recorded in
    `mismatched_boxes` and listed as `box_forms_differ`, and read the ones it
    misses (L19). Read R-7's spots: PDF pages 116 and 130, page indexes 39, 56
    and 58, and breaks 0065-0066, 0115-0116 and 0129-0130. Count the box-start
    pages whose table still holds the box's body (13 and 20 in C54). Look for
    items copied from a neighboring page (`text_added` hints, the same text at
    the foot of one page and the top of the next). Compare the extraction cost
    with the design's 60% and three quarters. On the five PDFs: check that every
    table keeps its form (`forms.py`), read every verdict that changed from C53
    against its pages, and recheck the `newline` split cells, CAPS excerpt
    breaks 0001-0002 (R-3's `repeat`) and 0004-0005 (R-6's `append_rows`). Then
    ask the user to accept the runs or raise issues.
  - Planning note, not a requirement. From C61 and the design's ratios: about $9
    to $11 for the five PDFs with default settings plus the second judgment,
    about $30 for the whole CAPS PDF without verifiers and about $47 with all of
    them. New folders from scratch keep each folder's `cost.jsonl` to its own
    run. Running each PDF's verifier copy right after its default run lets the
    verifier read the prompt cache (L6). Copying a folder that holds a survey
    and deleting `pages/`, `figures/` and `page_breaks/` saves the survey's cost
    (about $0.80 for the five PDFs and $5.50 for CAPS), but the copied
    `cost.jsonl` keeps the older spend, and the CAPS survey with verifiers keeps
    L17's dropped label.
- **G-1, `AC-042`, sixth pass: closed.** Draft pull request 20 at `63272a8`,
  which is HEAD, passes `Wheel install` on all three systems (C59). Pull request
  19 had closed at `cafa54b` with no run, and the implementation review left
  this check here.
- **G-2, `AC-061` and `AC-062`, fifth pass, now history: the runs are read, and
  the user raised R-7.** The user ran everything G-2 asked for below (C53, C54).
  - The five PDFs are clean: every check passes, the two judgments agree at all
    29 breaks, and the two split cells that start a new bullet now join with
    `newline`. Reviewer finds nothing to raise there.
  - The whole CAPS PDF is better but not fixed (R-7). The boxed rule gives the
    box one form at most breaks, but where a box opens with a two-cell heading
    row, page extraction sometimes puts the box's body into the first page's
    table too, and its continuation page is a container. About 8 breaks without
    verifiers and 13 with them still meet a table on one side and a container on
    the other, against 25 and 21 before, and the verdict records nothing there.
    At 0115-0116 both runs keep an `append_rows` that fails `joins`, which the
    review list shows. That is the failure the fourth rework set out to fix,
    still at about a third of the breaks it counted without verifiers and three
    in five with them.
  - Reviewer's view: R-7 is worth raising. The rule's wording (`AC-068`) is met
    word for word, so this is not a Developer defect: "cells lined up in two or
    more columns" fits a two-cell heading row. A fix is the rule's wording,
    which Scoper owns. One general option: the box is a container even when a
    row at its top puts a heading beside a short note. Accepting the runs as
    they are is also open to the user, as R-7 loses no text.
  - The user's call (2026-11-29, after C54): raise R-7 and fix it, routed as
    `USER_REWORK` to Scoper, because the change reaches page extraction's
    requests and the verdict format, which the scope's acceptance conditions
    define. The plan settled in the session:
    - Page extraction gives each request, the extractor's and the extraction
      verifier's, the pages before and after as images, for context only, and
      extracts only its own page. The user's view, which Reviewer shares: page
      extraction sees one page at a time, so it cannot tell how a box carries
      on.
    - A rule says which form both pages take, with no document's layout as an
      example (the user dropped one that named CAPS's heading row). Starting
      wording from the session: "When a box or table carries on from or onto a
      neighboring page, give it the same form on every page, decided by how its
      body runs, not by a heading row at its top." Reviewer's reason for keeping
      it: each page is still extracted by its own request, and the two requests
      need the same deciding rule, as page 66's two forms in two runs show.
    - Page-break verification records a box that carries on when one page gives
      it as a table and the other as a container, and code lists that break on
      the review list, so no such break passes silently.
    - Not in this rework: page-break verification editing page files, which
      would make each page's two breaks depend on each other and need page
      extraction's text checks, and a repair pass that re-extracts flagged
      pages.
    - Scoper settles with the user: both neighbors or only the next page
      (session recommendation: both), page extraction's `PROMPT_VERSION`
      (session recommendation: 2, as the request itself changes), the rule's
      wording, and whether the repair pass goes to "Pushed to later steps".
  - The user has not accepted the runs in C53 and C54. They are evidence for the
    code before this rework.
  - Next check, after the rework returns here: reconcile every input against the
    changed scope, design, code, tests and docs, read CI on pull request 19's
    new head, then read the user's real runs on the reworked code, at least the
    five PDFs with the page-break verifier off and on and the whole CAPS PDF
    without and with verifiers. Read the breaks R-7 names (0065-0066, 0115-0116,
    0129-0130, page indexes 39, 56 and 58) and count table-to-box breaks with
    `mismatch.py`. Then ask the user to accept the runs.
  - The survey's dropped `page_furniture` label (C54, L17) is outside this cycle
    and does not affect the gate.

- **G-1, `AC-042`, fifth pass: closed on resume.** Pull request 19, a draft at
  `c0eb10f` whose code is `9176e86`'s, passes `Wheel install` on all three
  systems (C52). As recorded before it closed: no Linux or Windows wheel run on
  the fourth rework's code. Pull request 18 closed at `ce12105`, whose code is
  the finished-row cue's, and `9176e86` has no check run (C48). The wheel's
  `verifying/` and `extracting/prompts.py` changed since. Tester's reuse of
  `ce12105`'s runs is reasonable (prompt text and one pure-Python check, no
  dependency, packaging or platform code), but every earlier pass held this AC
  to CI on the reviewed head, and the implementation review left that check
  here.
  - Owner: the user. Opening a pull request is outward-facing. A draft to `main`
    is enough, and Reviewer can open it if the user says so.
  - Needed: `Wheel install` passing on `ubuntu-latest`, `windows-latest` and
    `macos-latest` on a head whose content matches `9176e86` outside
    `.standards/`.
  - Next check: read that head's check runs and compare its content with the
    identities under **Fifth pass**.
- **G-2 as reopened in the fifth pass, before the user's runs: no accepted real
  runs on the changed prompts.** Both the page-break instructions and page
  extraction's changed, and item 8 now depends on item 9, so the runs accepted
  in the fourth pass (C42, C43) cannot stand for these ACs (C44). No run on the
  changed prompts exists (C50).
  - Owner: the user. An issue they raise goes to its owner first.
  - Needed: all three steps on the changed prompts, with page files extracted
    again, since page extraction's `PROMPT_VERSION` is still 1 and reuses saved
    ones. New output folders or `--overwrite`.
    - `AC-061`: the five PDFs the AC names (slides, W-9, CAPS excerpt, Arabic,
      Chinese) with default settings.
    - `AC-062`: the same five with page-break verification's verifier on.
    - The whole CAPS PDF without and with verifiers, because that is where the
      user raised the rework's issues, and `AC-061` and `AC-062` accept the runs
      only with every raised issue resolved.
    - Reviewer then reads at least the whole-CAPS `merge_split_row` pieces (do
      split cells that start a new bullet or sub-heading join with `newline`,
      and do cells cut mid-line still join with `space`), the breaks where a
      table met a container (page indexes 40 and 131 among them), whether the
      boxed requirement tables come back as containers on every page, CAPS
      excerpt pages 5–6 (R-6) and 2–3 (R-3), and every verdict in the five PDFs
      that differs from C42. Then the user accepts or raises issues.
    - Optional: imnci (the page-index hint), GPF reading and GPF math (wider
      tests of the extraction rule on other boxes and grids).
  - Planning note, not a requirement. From C50, about $7 for the five PDFs from
    scratch and about $0.25 more for the page-break verifier when its run
    follows straight after (L6), about $23 for the whole CAPS PDF without
    verifiers and about $30 with them. The survey is unchanged, so copying a
    folder that holds a survey and deleting `pages/`, `figures/` and
    `page_breaks/` saves the survey's cost.

- **G-1 before the fifth pass: no Linux or Windows wheel run on the code with
  the cue (reopened again in the third pass, then closed).** Fourth pass: closed
  for `b5fc7ef`, the head with the finished-row cue, where `Wheel install`
  passes on all three systems (C40). Resolution in the third pass: the user
  opened draft pull request 18 at head `767dad1`, and `Wheel install` passes on
  all three systems (C33). The gap as recorded follows. Pull request 17 is
  closed, and `767dad1` has no check run (C31). The wheel's `prompts.py` and
  `verification.py` changed since the last passing run at `51fd923`, and the
  implementation review left this check to final review on the reviewed HEAD.
  - Owner: the user. A draft pull request to `main` is enough, as before, and
    Reviewer can open it if the user says so.
  - Needed: `Wheel install` passing on `ubuntu-latest`, `windows-latest` and
    `macos-latest` on a head whose content matches `767dad1` outside
    `.standards/`.
  - Next check: read the check runs for that head and compare its content with
    the identities under **Third pass**.
- History of G-1 (second pass): reopened, then closed on 2026-11-28 when the
  user opened draft pull request 17, and `Wheel install` passed on all three
  systems on head `51fd923`, whose content outside `.standards/` matched
  `9dbe230` (C22). The gap as recorded then follows. The first pass closed it
  with CI on pull request 16 at `1a0cae1`. The rework changed `src/` since, and
  pull request 16 is closed at `d2e8cca`. CI runs only on a pull request to
  `main` (or a push to `main`).
  - Owner: the user. Opening a pull request is outward-facing. A draft is
    enough, and the scope still keeps the merge until after sign-off and Project
    Uninstallation. Reviewer can open the draft if the user says so.
  - Needed: `Wheel install` passing on `ubuntu-latest` and `windows-latest` (and
    `macos-latest`) on a head whose content matches `9dbe230` outside
    `.standards/`.
  - Next check: read the check runs for that head and compare its content with
    the identities above.
- **G-2 before the fifth pass, `AC-061` and `AC-062`: no accepted real runs of
  the reworked step (closed in the fourth pass, reopened above).** Resolution
  then: the user accepted the runs in C42 and C43 on 2026-11-28. The gap's
  history follows.
  - `AC-061`: the user runs all three steps with default settings and real
    Anthropic models on PDFs covering a two-column right-to-left document, a
    Chinese or Japanese document, a tax or fillable form, a slide deck or
    image-heavy PDF, and CAPS, reviews verdicts, review lists and reports, and
    accepts them, with every issue raised resolved.
  - `AC-062`: the same with page-break verification's verifier on, reviewing the
    kept verdicts and the differences between the two judgments.
  - Owner: the user. An issue they raise goes to its owner first.
  - Planning note, not a requirement. Earlier verdict files still match under
    `PROMPT_VERSION` 1 (implementation review L11), so the runs need folders
    without them. Copying each `real-0.3.0/anthropic/default/<pdf>` folder to a
    new folder and deleting `page_breaks/` in the copy keeps the surveys and
    page files and judges only the breaks, for about $4.07 (C20). For `AC-062`,
    the cheapest way is to copy the folders from that run once reviewed and
    rerun them with `advanced.page_breaks.verify: true` in a config file. Each
    break then keeps its first verdict and gets only the second judgment, for
    about $4.07 more, and this also exercises `AC-060` on real data. The global
    `--verify` would also turn on the survey's and page extraction's verifiers
    and redo those steps, at more cost. Starting from the `default` folders
    avoids R-2's faulty CAPS page file.
  - Reviewer gave the user commands for that plan on 2026-11-28, after checking
    the copy steps in zsh on a scratch folder. They write to
    `pydelity-output/real-0.3.0-rework/anthropic/default/<pdf>` (verifier off,
    `-y -np`) and then to `.../verify/<pdf>`, copied from the finished `default`
    folders and run with
    `-c pydelity-output/real-0.3.0-rework/verify-page-breaks.yaml`
    (`advanced.page_breaks.verify: true`), `-y -np -v`. The surveys and page
    files come from the pre-rework runs. Survey and page extraction code is
    unchanged since then (`git diff 1a0cae1 9dbe230` lists nothing under
    `surveying/`, `extracting/`, `pipeline/` or `providers/`), and `aestimate`
    reuses them (C20), so these runs exercise all three steps as 0.3.0 runs
    them.
  - The runs (2026-11-28): all ten complete, on the five kinds of PDF both ACs
    name, with the verifier off and on (C23). Reviewer read every verdict
    against its pages and found nothing to raise. R-1 and R-3 are fixed, and R-4
    gets one answer from both judgments, which the user should confirm. R-2
    stays a page extraction fault, recorded under "Observations left for later"
    in `next_cycle_inputs.md` and not involved in these runs.
  - Extra runs on GPF math (2026-11-28, C24): both complete, all 119 verdicts
    right, and the two judgments match everywhere. Nothing to raise for step 3.
    Three page extraction shapes go to later steps (L7).
  - Extra runs on GPF reading (2026-11-28, C25): both complete, and 150 of the
    151 verdicts right. R-5: at pages 107–108 both judgments join two paragraphs
    of a passage that the PDF's own questions treat as separate. Reviewer brings
    it to the user as an issue to raise or accept. One prompt cue (a last line
    that stops short with room for the next word ends the paragraph) would
    target it.
  - The user's call (2026-11-28, after C26): raise R-5 for a prompt fix, routed
    as `USER_REWORK` to Scoper, because `AC-054` defines what the instructions
    say about unfinished text. The instructions gain a cue that a sentence
    ending on a short last line, with room left for the next word, ends the
    paragraph, so nothing continues. `PROMPT_VERSION` stays at 1, as the scope
    already says before 0.3.0. Earlier verdict files therefore still match, and
    real runs on the changed prompt need new output folders or `--overwrite`.
  - The user has not accepted the runs in C23 to C25. They used the earlier
    prompt, so they are evidence for the code before this rework.
  - Third pass: every input reconciled (C27). No run on the changed prompt
    exists, and none of C23 to C25 can stand for the step with the cue (C27).
  - Needed: the five kinds of PDF both ACs name, judged again on the changed
    prompt with the verifier off (`AC-061`) and on (`AC-062`), and GPF reading,
    judged again the same way, to check R-5 at pages 107–108 and the other 150
    breaks. GPF math is optional, since its one text join breaks mid-sentence
    and its tables have few short lines in body text.
  - Planning note, not a requirement. Copy each folder that already holds the
    survey and page files, delete `page_breaks/` in the copy, and run it, so
    only the breaks are judged: the five PDFs from
    `real-0.3.0-rework/anthropic/default/<pdf>` to
    `real-0.3.0-cue/anthropic/default/<pdf>`, and GPF reading from
    `gpf-reading-0.3.0/default` to `gpf-reading-0.3.0-cue/default`. Then copy
    each finished folder to a `verify` folder and run it at once with
    `verify-page-breaks.yaml`, so the verifier's requests read the prompt cache
    (L6). From the C23 and C25 runs, that costs about $2.75 for the five PDFs
    and about $12.25 for GPF reading. Reviewer dry-ran the copy steps in zsh on
    a scratch folder (third pass).
  - The runs (2026-11-28, C34 and C35): all fourteen complete, on the five kinds
    of PDF both ACs name and on GPF reading, with the verifier off and on.
    Reviewer read every verdict that changed from C23 or C25 against its pages,
    and each unchanged verdict is on byte-identical page files that C23, C25 and
    C26 read as right. R-5 is fixed. R-1 and R-3 stay fixed.
  - R-6, CAPS pages 5–6 (C34): both judgments merge page 6's first row, a new
    row of the "READING AND VIEWING" strand, into page 5's last row, which ends
    with the rest of the page blank. No text is lost. Reviewer brings it to the
    user as an issue to raise or accept. A prompt cue that a row ending with
    blank space below it, before the foot of the page, is finished, and that a
    continuation marker on a row's label can mark a strand that carries on in a
    new row, would target it. This break has changed with every prompt change,
    so another cue could also move other breaks, and checking it needs new real
    runs again.
  - The user's call (2026-11-28, after C35): raise R-6 for a prompt fix, routed
    as `USER_REWORK` to Scoper, because the scope's acceptance conditions define
    what the instructions say (`AC-054`, `AC-063`) and a new cue is a new
    condition. The instructions gain a cue that a table row ending on the
    earlier page with blank space below it, before the foot of the page, is
    finished, so the first row on the later page is a new row (`append_rows`),
    even when its label carries a continuation marker for the section it belongs
    to. `PROMPT_VERSION` stays at 1, as the scope says before 0.3.0, so real
    runs on the changed prompt need new output folders or `--overwrite`.
  - The user has not accepted the runs in C34 and C35. They used the prompt
    before this cue, so they are evidence for the code before this rework.
  - Next check, after the rework returns here: reconcile every input against the
    changed scope, design, code, tests and docs, check pull request 18's CI on
    the new head, then read the user's real runs on the changed prompt, at least
    CAPS pages 5–6, GPF reading pages 107–108 and every break whose verdict
    differs from C34 or C35, and ask the user to accept them.
  - Fourth pass: every input reconciled (C36), and CI passes on the new head
    (C40). No run on the prompt with the finished-row cue exists, and C34 and
    C35 cannot stand for it (C36).
  - Needed: the five kinds of PDF both ACs name, judged again on the changed
    prompt with the verifier off (`AC-061`) and on (`AC-062`), and GPF reading,
    judged again the same way, to check that R-5 stays fixed. Reviewer then
    reads at least CAPS pages 5–6 (R-6), CAPS pages 2–3 (R-3's `repeat`, a row
    cut where the page runs out of room, which must stay `merge_split_row`), GPF
    reading pages 107–108 and every break whose verdict differs from C34 or C35,
    and asks the user to accept them. GPF math is optional. It last ran before
    both cues (C24), and its 70 `append_rows` breaks make it the widest test of
    the new cue.
  - Planning note, not a requirement. As before, copy each folder that holds the
    survey and page files, delete `page_breaks/` in the copy and run it, then
    copy the finished folder to a `verify` folder and run it at once with
    `verify-page-breaks.yaml`, so the verifier reads the prompt cache: the five
    PDFs from `real-0.3.0-cue/anthropic/default/<pdf>` to
    `real-0.3.0-row/anthropic/{default,verify}/<pdf>`, GPF reading from
    `gpf-reading-0.3.0-cue/default` to `gpf-reading-0.3.0-row/{default,verify}`,
    and GPF math, if run, from `gpf-math-0.3.0/default` to
    `gpf-math-0.3.0-row/{default,verify}`. From C34, C35 and C24, that costs
    about $2.60 for the five PDFs, $12.25 for GPF reading and $11 for GPF math.
  - The runs (2026-11-29 UTC, C42 and C43): all twelve complete, on the five
    kinds of PDF both ACs name and on GPF reading, with the verifier off and on,
    for $15.08. GPF math was not rerun. The only verdict that changed from C34
    and C35 is CAPS pages 5–6, now `append_rows`: R-6 is fixed. CAPS pages 2–3
    keeps R-3's `merge_split_row` with the `repeat` cell, and GPF reading pages
    107–108 still say nothing continues. Reviewer read the changed break and
    both named breaks against their pages, and every unchanged verdict is on
    byte-identical page files that earlier passes read as right. Reviewer finds
    nothing to raise.
  - The user's call (2026-11-28, after C43): the runs are accepted. G-2 is
    closed.

`Active Work.BlockedOn` is `NONE` again: the user accepted the runs read in C64
to C66. Until then (sixth pass, on resume) it held G-2's user action, the
acceptance of those runs or raised issues, and before the runs it held the runs
themselves as well. In the fifth pass it was `NONE` once the user raised R-7,
which routed the cycle to Scoper. Before that it held G-2's call (fifth pass, on
resume), and before the runs G-1's and G-2's user actions. In the fourth pass it
was `NONE` once the user accepted the runs in C42 and C43.

Limitations (not findings). Under the scope's major-issues-only bar, none makes
delivered output wrong, loses money, fails a run or breaks a function the
acceptance review relies on.

- First pass L1 (`continue_entry` wording), L2 (the FAQ leaving out start
  markers) and L3 (`python.md` on which error names the break): resolved.
  `page-breaks.md`, `faq.md` and `python.md` now say it right (read in this
  pass).
- **L4, resolved in the seventh pass.** The title now names assembly (step 4)
  (C76). As recorded: the `next_cycle_inputs.md` loose end now asks to check the
  0.3.0 release pull request from the `0.2.0` manifest. The file's title still
  says it holds inputs for step 3. `AC-049` covers only "Pushed to later steps",
  and the next cycle's start should refresh the title.
- **L5, resolved in the third pass.** `outputs.md` now says that each differing
  cell of a split row with the same number of cell joins is its own issue, with
  `details.cell` its position from 0, which matches `_cell_join_values`. As
  recorded: `outputs.md` named `details.field`, `kept`, `verifier`, `item` and
  `entry` for a `verdicts_differ` issue, but not `details.cell`, which a
  per-cell `cell_joins` difference adds. The generated reference page describes
  the details, and the message names the cell.
- **L6, resolved in the third pass.** `verifiers.md` now says that a verifier
  request sent soon after the first judgment can read most of its input from a
  provider's prompt cache, such as Anthropic's, and cost much less, and that the
  estimate does not count caching. That matches C23 to C25. As recorded: the
  estimate and `verifiers.md` price page-break verification's verifier request
  like the first judgment ("about as much as the first judgment"). On Anthropic
  the identical request is read from the prompt cache when it follows soon
  after, as it does in a run with the verifier on from the start. In C23 the 30
  verifier requests cost $0.25 against $2.51 for the judge's. In C24 the
  verifier ran 22 minutes after the judge, the cache had expired, and its 124
  requests cost $9.66 against $9.81, as the docs say. In C25 it followed within
  2 minutes and cost $1.15 against $11.09. So the price is right for a later
  verifier run and high for one that follows straight after. Either way the
  estimate never lets spend pass `max_cost` unasked. The cost section of the
  docs could mention the cache.
- **L7 (new, from C24): GPF math page-file shapes that assembly has to handle.**
  These come from page extraction, not from step 3.
  - On five pages (57, 65, 73, 83 and 94), page extraction split one grade table
    into two to four tables at the figures or strand headings inside it. Only
    the first part keeps the header row, and on page 57 that part holds nothing
    else (corrected in C26). The verdict ends at the page's last part, which has
    no header rows, so it counts 0 repeated header rows. The P/M/E header row
    the next page reprints then stays a body row of the later table, and
    assembly would print it again mid-table. The judge's reasons say so, and the
    verdict format cannot name a header row of another table. No text is lost.
  - Pages of one table were extracted with different column layouts (3, 4, 6 or
    7 columns, with the descriptor codes in their own cells or inside the text).
    So 33 of the 70 `append_rows` verdicts join tables of different widths, and
    assembly has to line them up.
  - Illustrations inside table cells were extracted as figures after the table
    (nine breaks). The verdicts rightly end at the table, and assembly decides
    where the figures go.
  - Synchronizer can carry these to "Observations left for later" in
    `next_cycle_inputs.md`, next to R-2. Third pass: Documenter added all three
    there, in the same terms, so nothing is left to carry.
- The implementation review's L14 (the new-line cell cue is the model's to
  apply), L15 (the boxed one-column rule is in the instructions only, shared by
  every PDF) and L16 (the hints heading assumes the survey writes page indexes)
  are new in the fourth rework. The scope and design accept them, and G-2's runs
  are where they show. `next_cycle_inputs.md` records L15 under "Risks".
- The implementation review's L1 to L5, L7 to L9 and L11 stand as recorded
  there. `next_cycle_inputs.md` records the ones that later steps need.
- **L17 (new, from C54): the survey's verifier can drop a label page extraction
  needs.** In the whole-CAPS run with verifiers, the survey's verifier corrected
  the profile and left out `page_furniture`, so page extraction labeled page
  furniture `other` and listed 140 `no_matching_label` issues. Survey and page
  extraction behave as in 0.2.0, and no step 3 verdict depends on the label.
  Synchronizer can carry it to "Observations left for later" in
  `next_cycle_inputs.md`. Sixth pass: that file records a like case, the
  Japanese gazette's survey making no page furniture label, but not this one
  made by the survey's verifier. It is still Synchronizer's to carry. Seventh
  pass: carried, under "Observations left for later", with C65's later run that
  kept the label (C75).
- The implementation review's L17 (a box issue calls a missing ID "the
  container"), L18 (the pre-survey extraction allowance on a large profile) and
  L19 (the neighbors, the one-form rule and the box record rest on the models)
  are new in the fifth rework. `next_cycle_inputs.md` records L17 and L18 under
  "Observations left for later" and L19 under "Risks", and G-2's runs are where
  L19 shows.
- **L18 (new, from C62): two loose phrases in the docs, and one contradiction no
  check catches.** `outputs.md` says a `box_forms_differ` issue's `item_id` is
  `null` when the entry does not name one table and one container, but an entry
  pairing a table with a missing ID gets the table's ID, as the design and the
  generated checks page say. Such an entry also fails `ids`. `page-breaks.md`
  says the checks find a table or container named twice on one page, which holds
  across `containers` and `mismatched_boxes` but not for a table that ends a
  piece and is also a box in two forms. That verdict passes every check, against
  the rule that no piece joins such a box's content. The design asks for no such
  check, the box is still listed, so a person sees the break, and nothing is
  lost. A later docs pass could tighten both sentences.
- **L19 (new, from C64 to C66): what the runs on the fifth rework leave.**
  - The extractor can still give a box that runs across pages two forms, and the
    extraction verifier does not always correct it. In the whole-CAPS run with
    verifiers this happens at 3 breaks, where the run without verifiers gives
    the same boxes one form. Each is recorded and listed, as the scope asks. The
    repair pass in "Pushed to later steps" was where such a box would be fixed,
    and on the user's call step 4 joins it instead (the step 4 direction below).
    This is the implementation review's L19 showing, at a much lower rate than
    before.
  - At CAPS excerpt 0000-0001 the later page's repeated header row is now
    counted as 0 repeated header rows, because page 0's table faithfully gives
    the row label a cell spanning the header row, so the two header rows differ
    as extracted. Assembly would keep page 1's header row ("", GRADE R to
    GRADE 3) as a row. Nothing is lost, and the judgment follows its rule, which
    counts rows that repeat the earlier header as extracted.
  - Page extraction cost 69% more on the whole CAPS PDF without verifiers and
    86% more with them, against the design's estimate of about 60% and three
    quarters. The docs quote no ratio, and the estimate before each run counts
    every image a request carries (`AC-073`).
  - From the extra GPF math run (C72): page extraction can leave out a page's
    small illustrations altogether, as on page 32, and no check catches a
    missing figure, since `text_dropped` covers text only. One page in one run
    is not enough to tie it to the neighboring pages. It is page extraction's
    behavior, outside step 3, and a later check that compares the images a PDF
    places on a page with its figure items could catch it.
- **The step 4 direction (the user's call, 2026-11-29), for Synchronizer to
  carry.** Seventh pass: carried by Scoper, Architect and Documenter after
  synchronization's
  `.standards/docs/synchronization/build-step-3-page-break-verification-of-20261122T170208Z-00fe2896.md#D-001`.
  It is in the scope's non-goal, the design's Build Plan and Risks, and
  `next_cycle_inputs.md` (C75), along with L19's items. As recorded: with the
  runs accepted, the user chose to ship 0.3.0 as it stands and to resolve what
  crosses pages in step 4 with the model, not with a pass that repairs page
  files before assembly. Reviewer changes no planning file. Synchronizer can
  carry this to "User decisions that apply to later steps" in
  `artifacts/next_cycle_inputs.md` and replace the "Extracting a box's pages
  again (before assembly, step 4)" entry under "Pushed to later steps".
  - Step 4 gains one model call per chain of pieces that the verdicts join
    across consecutive breaks. The call gets the chain's page images and items
    and returns the joined unit. It lines up tables of different widths (33 of
    70 GPF math joins, L7), drops a header row a later page prints again (L7's
    split grade tables, L19's CAPS excerpt), joins a box given in two forms from
    the verdict's `mismatched_boxes` (L19's 3 CAPS breaks), and places figures
    page extraction put after a table (L7).
  - Code checks each answer against the page files. Every item of the chain is
    used once, text and cell text are kept exactly, and nothing is added. A
    chain that fails a check, or that the model can't join, goes on step 4's
    review list and stays split.
  - This departs from `artifacts/design_brief.md` "Step 4 (assembly) design
    points", which builds chains in code and calls the model only for the
    outline and the grouping columns. The step 4 cycle's Scoper and Architect
    revise that.
  - Two ideas came up in the same discussion and are not scheduled. One is a
    survey self-check in code: when the survey found page furniture, at least
    one profile label has the role `artifact`, as L17 shows. Eighth pass: the
    user's twelfth rework dropped the earlier second half of this check, that no
    label description contradicts page extraction's rules, because code can't
    tell without the page images, and instead proposed a sentence in page
    extraction's label instructions saying an item's kind follows the layout
    rules, never a label's description. Both are in `next_cycle_inputs.md`
    (C80). The other is a stage after each step in which a model reads that
    step's review list, decides which issues are worth fixing, and fixes them
    with guards (check the fix again, keep the original when the fix is worse,
    record each decision, send the fix to the step that owns the output, and run
    the later steps again).

## Progress and Conclusion

- Superseded: the first pass's conclusions on `AC-001` to `AC-051`. The rework
  changed the verdict format, the prompt, the hint and the verifier, and retired
  seven ACs, so each current AC was assessed again against current content. What
  carries over is history only: C12's reading of the pre-rework runs, which
  explains the rework, and its limitations, rechecked above.
- Done in the second pass: every input reconciled, every changed doc read
  against the code, the checks rerun, the quoted CLI lines and estimates checked
  against a stand-in run, CI on pull request 17 read (G-1 closed then), and the
  user's post-rework runs read (C23 to C25) and rechecked (C26). R-5 led to the
  second rework.
- Done in the third pass: every input reconciled against the second rework
  (C27). `AC-063` and the changed rows read against the code and docs. Suite,
  doctests, static checks (C28), the quoted estimates (C29), reference pages,
  formatting, lint, docs build and link check (C30), and PR and CI state (C31)
  rerun. L5, L6 and L7 are resolved by the docs and `next_cycle_inputs.md`. On
  resume, CI on pull request 18 read and G-1 closed (C33), and the user's runs
  on the changed prompt read (C34, C35).
- Done in the fourth pass: every input reconciled against the third rework
  (C36). `AC-064` and the changed rows read against the code and docs. Suite,
  doctests, static checks and reference pages (C37), the quoted estimates (C38),
  formatting, lint, docs build and link check (C39), and CI on pull request 18's
  new head (C40, G-1 closed again) rerun. The user's runs on the new prompt read
  (C42, C43).
- Fourth pass, kept as history: the user accepted the runs in C42 and C43 on
  2026-11-28, closing G-2, and the gate passed with status `COMPLETE`. The cycle
  then handed off to Synchronizer.
- Done in the fifth pass: every input reconciled against the fourth rework
  (C44). `AC-065` to `AC-068` added to the table and the rows they touch
  rechecked against the code and docs. Suite, doctests and static checks (C45),
  every quoted estimate, now including page extraction with its verifier (C46),
  reference pages, formatting, lint, docs build and link check (C47), PR and CI
  state (C48) and the docs' claims (C49) rerun. Real runs looked for (C50).
- Done on resume: pull request 19's CI read (C52, G-1 closed), and the user's
  runs on the changed prompts read: the five PDFs (C53) and the whole CAPS PDF
  (C54). R-7 and L17 recorded. The user raised R-7 (G-2).
- Fifth pass, kept as history: the gate did not pass. No material finding was
  established, and the code, tests and docs for `AC-065` to `AC-068` held up.
  `AC-061` and `AC-062` needed accepted runs, and the user raised R-7, which
  moved the cycle to `SCOPING` with frame 2 pushed over frame 1.
- Done in the sixth pass: every input reconciled against the fifth rework (C56).
  `AC-069` to `AC-074` added to the table, and the rows the rework touches
  (`AC-015` to `AC-022`, `AC-031` to `AC-035`, `AC-037` to `AC-049` and
  `AC-068`) rechecked against the code and docs. Suite, doctests and static
  checks (C56), every quoted estimate (C57), reference pages, formatting, lint,
  docs build and link check (C58), and CI on pull request 20 (C59, G-1 closed)
  rerun. The built prompts probed (C60), real runs looked for (C61), and the
  docs' claims read against the code, with one probe (C62, L18).
- Done in the sixth pass on resume: the user's runs on the changed requests read
  (C64 to C66), with nothing to raise and three observations (L19). An extra run
  on `data/imnci.pdf` read (C68): no box in two forms, nothing copied from a
  neighbor, and the judge's calls on page-wide frames still vary. An extra run
  on `data/math_wolof_OA_fixed.pdf` read (C70): the same forms, text and
  verdicts as before, so the new rules left its data tables alone. An extra run
  on `data/gpf_math.pdf` read (C72): the same verdicts, column layouts no more
  consistent, fewer split grade tables, and one page's illustrations dropped
  with nothing to note it (L19).
- Sixth pass before the user's call, kept as history: the gate did not pass yet.
  Every current AC but `AC-061` and `AC-062` was supported, and those two had
  their runs and waited on the user's acceptance (G-2), with
  `Active Work.BlockedOn` set to it.
- Done on the user's call (2026-11-29): the user accepted the runs ("ship 0.3.0
  and record the step 4 direction"), so G-2 is closed and `AC-061` and `AC-062`
  are supported. The step 4 direction is recorded after L19. Before closing,
  HEAD, `origin/tz6/pipeline-step-3` and pull request 20's head were rechecked
  and are all still `63272a8`, with only this report and `STATE.md` changed in
  the tree, so every assessed input still matches.
- Sixth pass, kept as history: the gate passed with status `COMPLETE`, frame 1
  was popped, and the cycle resumed `SYNCHRONIZING`. Synchronizer then found
  `.standards/docs/synchronization/build-step-3-page-break-verification-of-20261122T170208Z-00fe2896.md#D-001`,
  which led to this pass.
- Done in the seventh pass: every input reconciled (C74). The scope's changed
  non-goal, the design's changed notes and the documentation record read.
  `next_cycle_inputs.md` read in full and every new or changed claim traced to
  the code, the PDF, the scope, the brief, KGForEdGlobal or this report's runs,
  with nothing dropped from "Pushed to later steps" (C75). The synchronization
  record's notes checked (C76). The Markdown hooks rerun on the changed file
  (C77). `AC-042` and `AC-049` rechecked. Every other row keeps its evidence,
  since nothing it rests on changed.
- Before closing the seventh pass: HEAD and `origin/tz6/pipeline-step-3` were
  still `9ceb461`, and only this report had changed in the tree.
- Seventh pass, kept as history: the gate passed with status `COMPLETE`, frame 1
  was popped and the cycle resumed `SYNCHRONIZING`. The user's twelfth rework
  came before any reconciliation ran, and led to this pass.
- Done in the eighth pass: every input reconciled (C79). The two changed entries
  in `next_cycle_inputs.md` traced to the code and the run folders, with no
  major error (C80, L20). The Markdown hooks rerun on the changed file (C81).
  `AC-042` and `AC-049` rechecked. "The step 4 direction" reworded for the
  narrowed survey check. Every other row keeps its evidence, since nothing it
  rests on changed.
- Before closing: HEAD and `origin/tz6/pipeline-step-3` are still `81362c9`, and
  only this report changed in the tree, so every assessed input still matches.
- The gate passes. No material finding or assessment gap remains, every current
  AC and technical criterion has current evidence, and no question or obligation
  owned by this review is open. Status `COMPLETE`.
- This review is frame 1's rerun boundary (`RerunThrough: REVIEWING_FINAL`), so
  frame 1 is popped and the cycle resumes `SYNCHRONIZING` with
  `Handoff.Kind: RESUME`. The recovery stack is now empty.
- Next: Synchronizer reconciles the changed `next_cycle_inputs.md` and this
  report, rechecks
  `.standards/docs/synchronization/build-step-3-page-break-verification-of-20261122T170208Z-00fe2896.md#D-001`
  against the scope, design, notes and this report, then applies its full gate.

Plain-language summary of the eighth pass: this review passes again. The only
change since the last pass is the two planning-note entries you asked for, plus
the workflow records. No code, test or user doc changed. The survey check now
covers only the page furniture label, and I confirmed it would have caught both
cases it names: the Japanese gazette and the whole-CAPS run with 140 missing
label issues. It would also have caught four other local runs the notes don't
mention, which only strengthens the case for it. The new entry proposes a
sentence telling page extraction that an item's kind follows the layout rules,
not a label's description. Both latest CAPS surveys do call the boxes tables,
and the run with verifiers does have exactly 3 boxes in two forms. I found no
major error, and the notes still pass the repo's Markdown checks. My own note on
the step 4 direction now words the survey check the narrowed way. Synchronizer
comes next.

Plain-language summary of the seventh pass: this review passes again. The only
change since the last pass is to the planning notes for the next step and to the
workflow records. No code, test or user doc changed. I read the rewritten notes
for step 4 in full and checked each new or changed statement against the code,
the test PDFs, the scope, the design brief and the run results. I found no major
error. Your step 4 direction is recorded as you gave it: one model call per
chain of joined pieces, checked by code, and no pass that extracts pages again.
Nothing the old notes pushed to later steps was lost. The notes still pass the
repo's Markdown checks, so CI's result still holds. I couldn't check the pull
request's state from here. Synchronizer comes next. It confirms that its earlier
finding is fixed and that everything still lines up before sign-off.

Plain-language summary of the sixth pass's final call, kept as history: this
review passes. You accepted the runs, so nothing is left open. Page-break
verification and the fifth rework's changes to page extraction are ready to ship
as 0.3.0. The cross-page problems the runs still show are for step 4 to fix, as
you chose. There the model will get each chain of joined pieces with its page
images and join it, lining up columns, dropping a header row printed again,
joining a box given in two forms and placing figures, and code will check that
nothing was lost, changed or added. Synchronizer comes next. It checks that this
review still matches the work and writes your step 4 direction into the notes
for the next cycle.

Plain-language summary of the runs on the fifth rework: they came out well. On
the whole CAPS PDF, boxes that run across pages now keep one form almost
everywhere. Without verifiers no break is left with a box split between a table
and a box of headings and lists, down from 8. With verifiers 3 are left, down
from 13, and all 3 are flagged on the review list. The breaks you pointed to
last time (PDF pages 116 and 130 and their neighbors) now carry the bullet lists
on, no break that carried on before stopped, and the model didn't copy text from
the neighboring pages it was shown. The five test PDFs gave the same verdicts as
before. Three things to know, none needing a fix now. The extractor still
sometimes gives a box two forms when verifiers are on. One table in the CAPS
excerpt keeps its repeated header row as a row, because the PDF draws that
table's first label cell through the header. And page extraction cost about 70%
more without verifiers and 85% more with them, a bit above the design's
estimate. All the runs together cost $88.98.

Plain-language summary of the sixth pass before the runs, kept as history: the
fifth rework can't be signed off yet, but only because it hasn't been tried on
real PDFs. Nothing needs fixing first. Page extraction now shows the model the
page before and the page after as context, tells it to give a box that runs
across pages the same form on every page, and counts the extra pictures in the
cost estimate. Page-break verification now records a box that came out as a
table on one page and a box of headings and lists on the other, and always lists
that break for you, even when both judgments agree. I read every change against
the scope and design, reran the tests, lint, type checks, docs build and link
check, regenerated the reference pages, reproduced every cost figure the docs
quote, and read CI on pull request 20, which passes on Linux, Windows and macOS.
Two sentences in the docs are slightly loose about rare cases, which changes
nothing a run produces. What's left is yours: run the five test PDFs with the
page-break verifier off and on, and the whole CAPS PDF without and with
verifiers, in new output folders, for about $90 in all. I'll then check whether
the CAPS boxes now keep one form, whether the ones that don't get flagged, and
whether the other PDFs' tables stay as they were, and ask you to accept the
runs.

Plain-language summary of the fifth pass, kept as history: the wheel tests pass
on Linux, Windows and macOS, and the five test PDFs came out clean, with the new
line join working on the split cells it was meant for. The whole CAPS PDF
improved but isn't fixed. The rule that a one-column box is a container works on
most pages, but when a box opens with a two-cell heading row ("LISTENING AND
SPEAKING (ORAL)" beside "SUGGESTED CONTACT TIME"), page extraction sometimes
makes that whole first page a table. So about 8 breaks without verifiers and 13
with them still say nothing carries on where the box does, down from 25 and 21,
and pages 116–117 still fail a check. Nothing is wrong with how the code follows
the rule as written. The cause is that page extraction sees one page at a time.
You chose to fix it: page extraction will also see the pages on either side, a
general rule will say which form a box that carries on takes on both pages, and
page-break verification will flag any break where the forms still differ instead
of saying nothing. The cycle goes back to Scoper, and final review picks up
again after it, with fresh real runs for you to accept.
