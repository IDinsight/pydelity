<!-- STANDARDS
Artifact: REVIEW
Cycle: build-step-3-page-break-verification-of-20261122T170208Z-00fe2896
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `build-step-3-page-break-verification-of-20261122T170208Z-00fe2896`
`ReviewKind`: `FINAL_DELIVERABLE` `Status`: `IN_PROGRESS` `User Style`: `tony`

## Assessed Inputs and Scope

This is the fifth pass of final review. The fourth pass passed on 2026-11-28 and
handed off to Synchronizer. During synchronization the user ran the whole CAPS
PDF and asked for the fourth rework (`AC-065` to `AC-068`), which pushed
recovery frame 1 (`From: SYNCHRONIZING`, `Owner: SCOPING`,
`ResumeAt: SYNCHRONIZING`, `RerunThrough: REVIEWING_FINAL`). Documenter handed
off here on 2026-11-29, so this review is the frame's rerun boundary. **Fifth
pass** below lists what changed and what was rechecked. The fourth, third and
second passes are kept beneath it, and their conclusions hold except where a
later pass says otherwise. The first pass (2026-11-22 to 2026-11-28, scope
`c0f8b54a9851b32c`, HEAD `1a0cae1`) is superseded. Its full text is in git as
`bef0daacb0a35a8b` (committed in `53e978d`), and **Progress and Conclusion**
says what carries over.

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
evidence, rerun in C45 to C47.

| Obligation                     | Assessed evidence                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        | Current disposition                                            |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------- |
| AC-001, AC-002, AC-003, AC-004 | Verification report and implementation review, unchanged code. Docs: `page-breaks.md` ("Check the page files first", "Every page needs a page file"), `command-line.md`, `first-survey.md`, unchanged by the rework. C18 shows the pause after each step and the next run going on.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | Supported                                                      |
| AC-005, AC-006, AC-007, AC-008 | As above. Docs: `python.md`, `outputs.md`, `page-breaks.md` model section, which now says the verifier judges a second time.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             | Supported                                                      |
| AC-009, AC-010                 | As above. `examples/config.yaml` comments describe the second judgment. The example-config test passes (C13).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | Supported                                                      |
| AC-011, AC-012, AC-013, AC-014 | As above. Docs: `page-breaks.md` "What you get", `outputs.md` "Verdict files". Join values match `ContinuingPiece` and the reference page. Fifth pass: `newline` in `text_join` still joins only code, and the `continue_text` and `continue_entry` checks that reject it are unchanged (Tester, Execution Evidence 17).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 | Supported                                                      |
| AC-052                         | As above. `page-breaks.md` says `new_entry` can end in a text item when page extraction read the list's earlier part as text, and `continue_entry` covers a text item carrying on in a list entry.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       | Supported                                                      |
| AC-053                         | As above. `page-breaks.md` lists `repeat` and `null` for `cell_joins`, as `ContinuingPiece.cell_joins` says. The checks list includes the `repeat` cell check.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           | Supported                                                      |
| AC-065                         | Read here: `_cell_join_problems` checks only the number of cell joins, so `newline` passes in `cell_joins`, and `_cell_join_values` compares cell joins by position whatever their value. The `cell_joins` docstring, which the model reads in the verdict format and the reference page shows, names `newline`. V19 passes, and fails on the code before the rework (Tester, Execution Evidence 17). The implementation review's one-off check agrees. The report prints the value as given. `page-breaks.md` "What you get" lists `newline` for cells in the same terms, and `next_cycle_inputs.md` pushes keeping the line break to assembly.                                                                                                                                                                                                                         | Supported                                                      |
| AC-054                         | Prompt rule read by the implementation review and here. The paragraph-end cue sits between its second and third sentences and leaves them as they were. The finished-row cue is in the "Tables" rule and does not touch this one. `page-breaks.md` "How a break is judged" states it and says code cannot check it.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | Supported (prompt rule, as designed)                           |
| AC-063                         | Read here in `prompts.py`: a sentence ending on a line that stops short, with room left for the next word or character, ends its paragraph, so nothing carries on, judged against the same text's other lines on the earlier page. Every judge and verifier request holds it. Tester's cue check with its negative control (Execution Evidence 15, passed again in 16). `page-breaks.md` states the cue in the same terms. C35 shows it fixing R-5.                                                                                                                                                                                                                                                                                                                                                                                                                      | Supported (prompt rule, as designed)                           |
| AC-064                         | Read here in `prompts.py`: the "Tables" rule ends with the cue. A row ending on the earlier page with blank space after it, before that page runs out of room for the table, is finished, so when the table carries on, the later page's first row after the repeated header rows is a new row (`append_rows`, not `merge_split_row`), even when its label carries a continuation marker. Blank space is room for more rows in the direction the rows follow, not the margin or page furniture. The cue leaves whether the table carries on, and its repeated items and markers, as they were, and names no language, script, document type or direction. Every judge and verifier request holds it. Tester's cue check with its negative control (Execution Evidence 16). `page-breaks.md` states it in the same terms. Whether it fixes R-6 without moving R-3 is G-2. | Supported (prompt rule, as designed)                           |
| AC-066                         | Read here in `prompts.py`: the "Text joins" rule's `newline` entry now says it serves code in `text_join` and cells in `cell_joins` only, and its `cell_joins` sentence ends with the cue: a cell's join is `newline`, not `space`, when its text before the break ends with a finished line and its text after the break starts a new line, such as a new bullet or sub-heading. The paragraph-end and finished-row cues are unchanged. Every judge and verifier request holds it. Tester's check with its negative control (Execution Evidence 17). `page-breaks.md` "How a break is judged" states it, adds that a line running across the break joins as text does, and says code can't tell a bullet or sub-heading apart. Whether it gives `newline` on real split cells is G-2.                                                                                   | Supported (prompt rule, as designed)                           |
| AC-015, AC-016, AC-017, AC-018 | As above, unchanged by the rework.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       | Supported                                                      |
| AC-019, AC-020, AC-021, AC-022 | As above, unchanged by the rework. Fifth pass: the `newline` entry, the new-line cell cue, the `cell_joins` docstring and the hints heading name no language, script, direction, document or label, and add no pattern or word list (read here, and Tester's and the implementation review's scans). Their "bullet" and "sub-heading" are the scope's own examples, and no code acts on them.                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | Supported                                                      |
| AC-023, AC-024                 | As above. `page-breaks.md` "How a verdict is checked".                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | Supported                                                      |
| AC-055, AC-056                 | As above. `page-breaks.md`, `outputs.md` and `verifiers.md` say `start_markers` skips `append_rows` pieces and pieces with a continuation marker at their start, and that a hint difference stays off the list only when the verifier ran and its verdict matches. This matches `check_start_markers` and `review_issues`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | Supported                                                      |
| AC-067                         | Read here: `_hints` opens with the scope's heading word for word, ending "Their page numbers are page indexes, which start at 0." and a newline, right before the continuation notes. The survey's prompt tells its model that page indexes start at 0, and each break's user content names the break by page index and page number. Tester's check with its negative control (Execution Evidence 17). `page-breaks.md` says the survey names pages by page index from 0 and that pydelity tells the model so. The implementation review's L16 notes a survey model that writes a printed page number.                                                                                                                                                                                                                                                                   | Supported (prompt text, as designed)                           |
| AC-027, AC-028                 | As above. C18: with the verifier off the break line ends `no verifier`. `configuration.md` and `config/schemas.py` describe `advanced.page_breaks.verify`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | Supported                                                      |
| AC-057, AC-058, AC-059         | As above. "Judge each break twice" in `page-breaks.md`, `verifiers.md`, `outputs.md` and `models-and-providers.md` match `_judge_break`, `compare_verdicts` and `BreakVerification`. C18: `verifier agrees`, `its verdict matches`, a `continues` difference listed as `verdicts_differ`, the first verdict kept, and the second verdict's failed `joins` check saved in `verification.checks` and not listed.                                                                                                                                                                                                                                                                                                                                                                                                                                                           | Supported                                                      |
| AC-031                         | As above. C18 shows the `verdicts_differ` issue in the CLI summary with the step, both pages and the item.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | Supported                                                      |
| AC-032, AC-033, AC-034, AC-035 | As above. `costs.md` and `verifiers.md` quote estimates that C29 and C38 reproduce exactly on each cue's code: $0.24 / $2.53 for the survey, $0.23 / $4.81 for extraction, $0.14 / $2.49 for one break, $0.28 / $4.98 with the verifier (was $4.97 before the cues). The instructions allowance, 17,000 characters, covers the longest measured with both cues, 16,273 (Execution Evidence 16). `cost.jsonl` agents are `judge` and `verifier` (C18). Fifth pass: the allowance still covers the longest measured with the new cue, docstring and heading, 16,741 (Tester, Execution Evidence 17), and C46 reproduces every quoted estimate.                                                                                                                                                                                                                             | Supported                                                      |
| AC-060                         | As above. C18: turning the page-break verifier on over a saved folder logs the "judges it now" line, estimates only the verifier's request, makes 1 request and keeps the judge's verdict. The next run makes none. `reruns.md`, `verifiers.md`, `costs.md` and the FAQ say so.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | Supported                                                      |
| AC-037, AC-038, AC-039         | As above. `models-and-providers.md` and `page-breaks.md` say a failed verifier request leaves the first verdict saved. C18 shows the report's verifier lines.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | Supported                                                      |
| AC-040                         | Tester's scenario allocation, read by the implementation review. C45: 263 passed on `9176e86`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           | Supported                                                      |
| AC-041                         | `.github/` unchanged from `main`. Tester ran Python 3.14 on the fourth rework's code (Execution Evidence 17). `Test (Python 3.14)` last ran in CI on pull request 18 at `ce12105`, with the code before the rework (C48).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                | Supported                                                      |
| AC-042                         | Pull request 19, a draft to `main` at `c0eb10f`, whose content outside `.standards/` equals `9176e86`'s: `Wheel install` passes on `ubuntu-latest`, `windows-latest` and `macos-latest`, with lint, both test jobs and the docs build (C52). Tester's macOS smoke run on `210b40b` passes (Execution Evidence 17). The fourth pass's C40 and C48's empty check list are history.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | Supported                                                      |
| AC-043                         | Tester rebuilt the wheel and sdist on `210b40b` and ran `twine check --strict` (passed) and the clean-install smoke test on macOS (Execution Evidence 17). Only the test, docs and records changed since.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                | Supported                                                      |
| AC-044                         | `pyproject.toml` description and classifiers (Tester). The README names the three steps and each step's verifier, with the page-break verifier as a second judgment.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     | Supported                                                      |
| AC-045                         | Release config and the `0.2.0` manifest unchanged from `main`. The scope limits in-cycle evidence to release readiness.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  | Supported for release readiness. The release PR follows merge. |
| AC-046                         | The guides cover running the step, the every-page rule, verdict files, the second judgment and its differences, the review list, the report, model, instructions (with the paragraph-end, finished-row and new-line cell cues, and the hints' page indexes), verifier, spend (with the prompt cache), resume and rerun, and page extraction's rule for boxed one-column layouts. `python.md` leads with async functions. C14, C15, C30, C39 and C47.                                                                                                                                                                                                                                                                                                                                                                                                                     | Supported                                                      |
| AC-047                         | C47: the generator rewrites all 13 reference pages on `9176e86`, and after formatting they are byte-identical to HEAD, including `newline` in `cell_joins` and the `joins` rule.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | Supported                                                      |
| AC-048                         | C46 for every quoted estimate on the current code, including page extraction's `at most $4.82` (the rule added about 270 characters to each page request) and, with its verifier, `at most $10.42`. C18 for the other CLI lines (that code is unchanged). Documenter's run of the `averify_breaks` example. The README quick start matches the CLI.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | Supported                                                      |
| AC-049                         | `next_cycle_inputs.md` "Pushed to later steps" holds the `repeat` cell, the `newline` cell (new) and the differing-verdicts entries for assembly. "Risks" adds that the boxed one-column rule is in the instructions only and that page files from before it are reused. The KGForEdGlobal note now says page extraction gives CAPS's requirement boxes as containers, which the adapter turns into one-column tables. "Observations left for later" holds L7's GPF math shapes next to R-2.                                                                                                                                                                                                                                                                                                                                                                             | Supported. See L4 for the stale title.                         |
| AC-061, AC-062                 | The user's runs on the changed prompts, with page files extracted again: the five PDFs with the page-break verifier off and on (C53) and the whole CAPS PDF without and with verifiers (C54). Every run completed. The five PDFs pass every check with no difference between the two judgments, and split cells that start a new bullet join with `newline`. On the whole CAPS PDF the boxed rule gives one form on most pages but not all, and about 8 breaks without verifiers and 13 with them still meet a table on one side and a container on the other (R-7). The user has not yet accepted the runs.                                                                                                                                                                                                                                                             | Gap G-2: runs read, R-7 raised for rework                      |
| AC-068                         | Read here in `extracting/prompts.py`: `_RULES`, which the extractor's and the extraction verifier's instructions both carry, ends its "Containers" paragraph with the scope's two sentences word for word, once. `_REVIEW` item 5 names a table given as a container and a container given as a table, as the design says. Neither names a document, label or language, and page extraction's `PROMPT_VERSION` is 1. Tester's check with its negative control and the allowance measurement (Execution Evidence 17). The estimates the docs quote match (C46). `page-extraction.md` and `verifiers.md` state the rule and the review item. Whether the rule gives one form on real pages is G-2.                                                                                                                                                                         | Supported (prompt rule, as designed)                           |

The implementation review's later dependencies for the fourth rework stand as
follows: AC-044, AC-046, AC-047, AC-048 and AC-049 are resolved by the
documentation above. AC-042's CI on the reviewed head passes on pull request 19
(C52, G-1 closed). AC-061 and AC-062 have the user's real runs on the changed
prompts (C53, C54) but not yet the user's acceptance (G-2). The fourth pass's
resolutions (C40, C42, C43) are kept below as history.

## Checks and Results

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

One gap blocks this gate. No defect is established. The user raised R-7, so
accepted runs on the reworked code are still needed.

- **G-2, `AC-061` and `AC-062`, fifth pass: the runs are read, and the user
  raised R-7.** The user ran everything G-2 asked for below (C53, C54).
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

`Active Work.BlockedOn` is `NONE`: the user raised R-7, which routes the cycle
to Scoper. Before that it held G-2's call (fifth pass, on resume), and before
the runs G-1's and G-2's user actions. In the fourth pass it was `NONE` once the
user accepted the runs in C42 and C43.

Limitations (not findings). Under the scope's major-issues-only bar, none makes
delivered output wrong, loses money, fails a run or breaks a function the
acceptance review relies on.

- First pass L1 (`continue_entry` wording), L2 (the FAQ leaving out start
  markers) and L3 (`python.md` on which error names the break): resolved.
  `page-breaks.md`, `faq.md` and `python.md` now say it right (read in this
  pass).
- **L4, partly resolved.** The `next_cycle_inputs.md` loose end now asks to
  check the 0.3.0 release pull request from the `0.2.0` manifest. The file's
  title still says it holds inputs for step 3. `AC-049` covers only "Pushed to
  later steps", and the next cycle's start should refresh the title.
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
  `next_cycle_inputs.md`.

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
- The gate does not pass. No material finding is established, and the code,
  tests and docs for `AC-065` to `AC-068` hold up. `AC-042` now has its CI.
  `AC-061` and `AC-062` need accepted runs on the reworked code.
- Status `IN_PROGRESS`. The user's rework moves the cycle to `SCOPING`. Recovery
  frame 1 stays on the stack, and frame 2 is pushed with
  `ResumeAt: REVIEWING_FINAL`. When frame 2's reruns return here, this review is
  again frame 1's rerun boundary.
- Next, on resume: reconcile every input against the reworked scope, design,
  plan, verification report, implementation review and documentation record.
  Rerun the suite and `check.mjs`, read CI on the new head, read the new real
  runs as G-2 lists, and ask the user to accept them. Then close G-2, mark this
  report `COMPLETE`, pop frame 1 and resume Synchronizer.

Plain-language summary: the wheel tests pass on Linux, Windows and macOS, and
the five test PDFs came out clean, with the new line join working on the split
cells it was meant for. The whole CAPS PDF improved but isn't fixed. The rule
that a one-column box is a container works on most pages, but when a box opens
with a two-cell heading row ("LISTENING AND SPEAKING (ORAL)" beside "SUGGESTED
CONTACT TIME"), page extraction sometimes makes that whole first page a table.
So about 8 breaks without verifiers and 13 with them still say nothing carries
on where the box does, down from 25 and 21, and pages 116–117 still fail a
check. Nothing is wrong with how the code follows the rule as written. The cause
is that page extraction sees one page at a time. You chose to fix it: page
extraction will also see the pages on either side, a general rule will say which
form a box that carries on takes on both pages, and page-break verification will
flag any break where the forms still differ instead of saying nothing. The cycle
goes back to Scoper, and final review picks up again after it, with fresh real
runs for you to accept.
