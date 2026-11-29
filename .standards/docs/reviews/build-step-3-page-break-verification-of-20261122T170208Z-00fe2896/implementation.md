<!-- STANDARDS
Artifact: REVIEW
Cycle: build-step-3-page-break-verification-of-20261122T170208Z-00fe2896
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `build-step-3-page-break-verification-of-20261122T170208Z-00fe2896`
`ReviewKind`: `IMPLEMENTATION` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

This is the second implementation review of this cycle. It first ran inside
recovery frame 1 of the first rework (2026-11-28), then again inside recovery
frame 2 after Developer fixed limitation L6. The earlier review (2026-11-22,
HEAD `8201e2e`, AC-001 to AC-051) is superseded; see **Progress and
Conclusion**.

It was rerun twice more on 2026-11-28, each time inside a recovery frame 1 that
the user pushed from final review to ask for a prompt cue: the paragraph-end cue
(`AC-063`, R-5 in the final-deliverable review), then the finished-row cue
(`AC-064`, R-6). Documenter popped each frame, final review resumed, and it
passed.

The current frame 1 came during synchronization on 2026-11-29 (`Owner: SCOPING`,
`ResumeAt: SYNCHRONIZING`, `RerunThrough: REVIEWING_FINAL`). In the user's runs
on the whole CAPS PDF, every split cell of a `merge_split_row` piece joined a
finished line to a new bullet or sub-heading with `space`, the judge read the
survey's page indexes as page numbers, and page extraction gave CAPS's
one-column bordered boxes as a table on some pages and a container on others.
The user asked for a `newline` cell join and its cue (`AC-065`, `AC-066`), a
hints heading that says the survey's page numbers are page indexes (`AC-067`),
and a page extraction rule that makes such a box a container (`AC-068`), with
the extraction verifier's review list checking the table-versus-container
mistake both ways. The inputs below are the ones of this rerun.

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Current acceptance set: `AC-001` to `AC-024`, `AC-027`,
  `AC-028`, `AC-031` to `AC-035`, `AC-037` to `AC-049`, `AC-052` to `AC-068`.
  Retired: `AC-025`, `AC-026`, `AC-029`, `AC-030`, `AC-036`, `AC-050`, `AC-051`.
  The design's technical acceptance criteria use the same IDs.
- Records, by the first 16 hex digits of their SHA-256. Each matches what Tester
  assessed:
  - scope `75364579be23bd8d`, which adds `AC-065` to `AC-068` and item 9 (the
    finished-row rerun assessed `277246151c00ecfd`)
  - design `d12b7a9dca647b53`, which adds their coverage to decisions 2 and 4,
    **Verdict contract**, `joins`, **Judge request**, **Cost estimate**, a new
    **Page extraction rule**, **Build Plan**, its risks and six rejected
    alternatives (earlier `89fcbd202e4097ca`)
  - plan `35f3627298374ae1` (`COMPLETE`, `AFTER_IMPLEMENTATION`,
    `Current Increment: NONE`, DEV-001 to DEV-020 `DONE`). DEV-019 and DEV-020
    are new; the user approved them on 2026-11-29. Earlier `db4a631db0cb1528`.
  - context `0e940ffe605aecff`, unchanged
  - verification report `956f4573fcfa5aec` (`REVERIFY`, `COMPLETE`, `FULL`,
    `NONE`), as committed in `d867a2c`. Earlier `a014bd1890c22682`.
  - documentation record `708f1a38c111e698`, still `COMPLETE` from the
    finished-row rerun and not yet accounting for `AC-065` to `AC-068`.
    Documenter reruns next.
- Change: `main...HEAD` on `tz6/pipeline-step-3`, merge base `7dc2cba` (0.2.0),
  HEAD `d867a2c`, which `origin/tz6/pipeline-step-3` also points at. The working
  tree was clean before this report. Pull request 18 is closed at `ce12105`, and
  no pull request is open.
  - `4c3507f` (DEV-019): `src/pydelity/verifying/schemas.py`
    (`504c9a6d0325e7a9`), `validators.py` (`0a4ab4f7d569fe31`), `prompts.py`
    (`0eb43a9a25e9c193`), `verification.py` (`d006d561c7a0124a`, the allowance
    comment only), and the regenerated `reference/page-break-json.md` and
    `reference/page-break-checks.md`.
  - `210b40b` (DEV-020): `src/pydelity/extracting/prompts.py`
    (`ecafc377566719c8`).
  - `d867a2c` (Tester): V19 and the `earlier_rows` option of `_curriculum_pages`
    in `tests/pydelity/verifying/test_validators.py` (`187a870198761c1e`).
  - Every source and test hash above matches the verification report.
  - Documenter's `b5fc7ef` changed only `guides/page-breaks.md`, for the
    finished-row cue, and final review assessed it. The other commits since this
    review's finished-row rerun (`fb69147`, `cb166a8`, `751c56d`, `ce12105`,
    `4fb2fdb`) change only STANDARDS records.
  - Earlier passes reviewed the finished-row cue (`7e32f23`), the paragraph-end
    cue (`457cdab`), the L6 fix (`e1d8cb9`, `b8a31b7`) and the first rework
    (`50229ba` to `bc56b21` from Developer, `5f5e75d` from Tester), as recorded
    under **Checks and Results**.
  - `uv.lock`, `pyproject.toml`, `.github/`, `release-please-config.json` and
    `.release-please-manifest.json` are unchanged since the earlier review.
- Source read for the fourth rework:
  - the whole diff of `src`, `tests` and `docs` from `ced2732` to `d867a2c`
  - `verifying/validators.py`: `_cell_join_problems`, `_cell_join_values`,
    `_continue_entry_problems` and the `continue_text` text join check (the only
    other places that test `newline`), `check_joins`, and the signatures of
    `compare_verdicts` and `run_checks`
  - `verifying/prompts.py`: the built "Joins", "Text joins", "When text carries
    on" and "Tables" rules, `_hints`, the first line of `judge_break`'s user
    content (page indexes and page numbers) and `judge_instructions`
  - `verifying/verification.py`: `_break_context`, `request_sizes` and
    `request_sizes_before_pages`, the allowance's one user
  - `extracting/prompts.py`: `_REVIEW`, `_RULES` and where `extract_page` and
    `verify_page` put them; `extracting/extraction.py`: the two allowances,
    `request_sizes` and `request_sizes_before_survey`
  - `report/html.py`, which writes any cell join value as text on a break card
  - `surveying/facts.py`, which tells the survey model that page indexes start
    at 0
- Source read for the finished-row cue:
  - `verifying/prompts.py`: `_RULES` from "Text joins" to "Continuation
    markers", `judge_break` and `judge_instructions`
  - `verifying/verification.py`: `_judge_break`, which sends one request to the
    judge and then the verifier; `request_sizes_before_pages`, the one user of
    the allowance; and the `request_sizes` branch that measures the built
    instructions once a survey exists
  - `verifying/validators.py`: `check_markers`, `_marker_carrier`,
    `_marker_place_problem`, the join field table and the `append_rows` skip in
    `check_start_markers`, to see whether any check rejects the answer the cue
    asks for
  - the final-deliverable review's C34, C35 and R-6, for the case the cue
    targets, and R-3 (CAPS pages 2–3), the split row it must leave alone
- Source read for the paragraph-end cue: `_RULES` around "When text carries on",
  `verifying/llm.py` `ask_model`, the allowance's two users, and the
  final-deliverable review's C25, C26 and R-5.
- Source read in the earlier passes, in full or in the changed parts:
  - `verifying/verification.py` (the rework diff: `_judge_break`,
    `_break_input`, `_verified_file`, `_matching_break`, `_needs_verifier`,
    `plan_breaks`, `request_sizes`, `request_sizes_before_pages`, the tail of
    `verify_breaks`)
  - `verifying/agents.py` and `verifying/llm.py` in full
  - `verifying/prompts.py` (the rework diff: the `new_entry`, `repeat` and "When
    text carries on" rules, the removed verifier prompt)
  - `verifying/schemas.py` in full
  - `verifying/validators.py` `review_issues`, `_issue`, `_issue_item`, and for
    the L6 recheck `_point`, `_pair_differences`, `_pair_pieces` and
    `_piece_difference`
  - `extracting/extraction.py`, where item IDs (`p0003-004`), container IDs
    (`p0003-c01`) and entry IDs (`p0003-004.2`) are built
  - `costs/budget.py` (`BreakRequestSize`, `estimate_page_breaks`)
  - `pipeline/runner.py` `_breaks_estimate`, `_breaks_estimate_before_survey`,
    the step's `StepModel` (`verify=config.verify_page_breaks`)
  - `report/html.py` `_break_verifier_text`
  - `review.py`, `cli.py` (`--verify` help), `config/schemas.py`,
    `examples/config.yaml`, `scripts/smoke_installed_wheel.py` (diffs)
- The rest of `verifying/validators.py` (`joins`, `repeats`, `start_markers`,
  `compare_verdicts`) was checked by an independent subagent briefed with the
  design and scope, not with this review's conclusions. See **Checks and
  Results**.
- Tests read: the scenario list in the verification report, and in
  `tests/pydelity/verifying/test_verification.py` F3', F5'/F7', F9 and A3', to
  see what they assert. For the L6 recheck, C7 in
  `tests/pydelity/verifying/test_validators.py`. For the fourth rework, V19 and
  `_curriculum_pages` there. Neither cue changed a test.
- Project references: `NONE` (`.standards/project-references/` does not exist).
- User style `tony`: no compatibility code was added. `_CELL_JOINS` and the
  `newline` cell failure are removed outright, and both `PROMPT_VERSION`s stay 1
  by the user's choice, not to keep older files working.
- Session: this Reviewer conversation holds no authoring history. The client
  gives no session or model metadata, so freshness and the authoring models are
  not known.
- Excluded: the docs-site guides, the README and
  `artifacts/next_cycle_inputs.md` (Documenter reruns them next), and real model
  runs (the user's).

## Contract and Evidence Assessment

Tester evidence is in the verification report (scenario IDs as named there).
Reviewer diagnostics are under **Checks and Results**. "Supported" means the
code does what the AC asks and the evidence shows it. ACs the rework did not
touch were rechecked against the rework diff for side effects; their earlier
evidence stands where its source is unchanged.

| Obligation                                                     | Assessed evidence                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | Current disposition                                                                              |
| -------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| AC-001, AC-002, AC-003, AC-004, AC-005, AC-006, AC-007, AC-008 | Run flow, current page files, pause, API, `load` and model settings are unchanged by the reworks and cues. R1, R3, R4, R7, U4–U7, U11, API1, API2, CFG1 all pass on `d867a2c`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | Supported                                                                                        |
| AC-009                                                         | `ask_model` builds one request from `judge_break` for both agents; the step's instructions go last. F2+P3; F5'/F7' assert the verifier's body equals the judge's.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | Supported                                                                                        |
| AC-010                                                         | `examples/config.yaml` comments changed only. Example-config completeness test passes.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 | Supported                                                                                        |
| AC-011, AC-012                                                 | Verdict and verdict file fields unchanged apart from `verification`. F1, V1, V7.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       | Supported                                                                                        |
| AC-013, AC-014                                                 | `joins` matches the design's join table (subagent reference check, pass and fail). V1, V2, V11, V13. Since `4c3507f`, `newline` in `text_join` still passes only between code items: `_continue_entry_problems` and the `continue_text` check are unchanged, and the joins that set no text join still reject any. Reviewer's one-off check on `d867a2c`: `newline` as a text `continue_text`'s `text_join` gives one `joins` failure, as before the rework; Tester's one-off check covers `continue_entry` and `merge_split_row` too.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 | Supported. L7 notes messages that leave out a second reason.                                     |
| AC-052                                                         | `new_entry` ends in a list or text item and starts in a list item; the rule is in `_RULES`. V10, V11; subagent.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        | Supported                                                                                        |
| AC-053                                                         | `TextJoin` holds `repeat`; `joins` allows it only in `cell_joins`; `repeats` checks each `repeat` cell against the split row, in any script. V12–V14; subagent (Chinese, Arabic, Japanese, NFKC).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | Supported. L1 covers the design-accepted looseness of matching any cell.                         |
| AC-065                                                         | `_cell_join_problems` checks only the number of cell joins, and nothing else in `validators.py` tests a cell join's value, so `newline` passes in `cell_joins`. `_cell_join_values` pairs cell joins by position whatever their value. The `cell_joins` docstring, which the model reads in the verdict format, names `newline`. V19 (`repeat`, `newline` on a split row whose earlier cell ends a finished line) passes every check and fails on `7e32f23` (Tester). Reviewer's one-off check: `[null, "newline"]` passes every check, as `[null, "space"]` does; `compare_verdicts` gives one `cell_joins` difference for `newline` against `space` and none for `newline` against itself; it fails against `git archive 7e32f23 src`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | Supported                                                                                        |
| AC-054                                                         | Read `_RULES` "When text carries on": unfinished text only; a paragraph broken between sentences with no new paragraph is unfinished; a complete entry then a newly numbered one is `new_entry`. The `AC-063` cue sits between the second and third sentences and limits the second without changing the others. The `AC-064` cue is in the "Tables" rule and leaves this rule as it was. Sent in both agents' requests.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | Supported (prompt rule; code cannot enforce it, as the design says)                              |
| AC-063                                                         | Read the built rule: a sentence ending on a line that stops short, with room left for the next word or character, ends its paragraph, so nothing carries on, even with no other sign of a new paragraph; the room is judged against the same text's lines on the earlier page, not the wider later page (R-5's narrow column). `ask_model` sends it in the judge's and the verifier's requests, and user instructions are appended after it. Tester's cue check with its negative control (Execution Evidence 15, passed again in 16). Reviewer's finished-row check found it still in place.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | Supported (prompt rule; the user's runs C34 and C35 fixed R-5; acceptance is for AC-061, AC-062) |
| AC-064                                                         | Read the built "Tables" rule: after the split-row sentence, a row that ends on the earlier page with blank space after it, before that page runs out of room for the table, is finished, so when the table carries on, the later page's first row after the repeated header rows is a new row (`append_rows`, not `merge_split_row`), even when its label carries a continuation marker for its section. Blank space is room left for more rows in the direction the rows follow, not the margin or page furniture, and the cue leaves whether the table carries on, its repeated items and its markers as they were. That is R-6: page 5's last row ends with the rest of the sideways page blank. A row cut where the page runs out of room, R-3's at CAPS pages 2–3, still reads as split, with `repeat` for its label. No check rejects the cue's answer: `markers` tests a marker's text against its carrier for any join, `append_rows` takes only `repeated_header_rows`, and `start_markers` skips `append_rows` pieces (V15). Both agents get one request built by `judge_break`, and user instructions come after the rules. Reviewer's cue check with a negative control; Tester's (Execution Evidence 16). | Supported (prompt rule; whether it fixes R-6 without moving R-3 is for AC-061, AC-062)           |
| AC-066                                                         | Read the built "Text joins" rule: its `newline` entry says the later piece carries on, on a new line, for code in `text_join` and for cells in `cell_joins` only, and its `cell_joins` sentence ends with the cue: a cell's join is `newline`, not `space`, when its text before the break ends with a finished line and its text after the break starts a new line, such as a new bullet or sub-heading. "Use it for code only" is gone. The cue sits in the join rules, not in "When text carries on", so it leaves the `AC-054` and `AC-063` rules on prose as they were, and the finished-row cue (`AC-064`) still decides whether a row is split. Both agents get it through `judge_instructions`, and user instructions come after it. Reviewer's one-off check finds it once, with and without user instructions, and not in `7e32f23`'s prompt; Tester's check (Execution Evidence 17) with its negative control.                                                                                                                                                                                                                                                                                              | Supported (prompt rule; whether it gives `newline` on real split cells is for AC-061, AC-062)    |
| AC-015, AC-024                                                 | `header_rows` unchanged. V1, V4.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       | Supported. L4 stands.                                                                            |
| AC-016                                                         | `repeated_items` and `repeats` unchanged for items. V1, V5.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | Supported. L1, L2 stand.                                                                         |
| AC-017, AC-018                                                 | Unchanged. V1, V6, V7, H1.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             | Supported. L5 stands.                                                                            |
| AC-019, AC-020, AC-021                                         | Unchanged checks, rotation and rendering. V3, P1, P2, V8; subagent fuzzing on self-contradicting page files raised nothing.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | Supported                                                                                        |
| AC-022                                                         | Greps of `verifying/*.py`: the only direction text is a statement chosen from each page's own value; the start-marker exceptions read only the verdict's join, markers and the start item's kind. Reviewer's word scan of the paragraph-end cue's paragraph: no language, script, punctuation, marker, direction or document word; its one "left" is "room left". Reviewer's scan of the whole "Tables" rule with the finished-row cue for 39 language, script, direction, document-type and label words: its one "left" is "room left for more rows". The cue drops the design's "at its foot", which names a side of the page. Reviewer's read of the fourth rework's added text (the `newline` entry, the new-line cell cue, the `cell_joins` docstring and the hints heading): no language, script, direction, document or label word and no marker symbol. Its "bullet" and "sub-heading" are the scope's own examples of a new line (`AC-065`, `AC-066`) and no code acts on them.                                                                                                                                                                                                                               | Supported                                                                                        |
| AC-023                                                         | One output validator for both agents; `ModelRetry` only for `run_checks` failures; last verdict kept. A1, L1, A3'.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     | Supported                                                                                        |
| AC-055                                                         | Hints sit under their heading. `start_markers` skips `append_rows` and a piece with a marker on its start item (and start row for a table). V9, V15–V18; subagent.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     | Supported. L9 notes two loose spots in the design's wording.                                     |
| AC-067                                                         | `_hints` opens with the scope's heading word for word, ending "Their page numbers are page indexes, which start at 0." and a newline, right before "How content continues from one page to the next:". `judge_instructions` puts it after the rules and before the user's instructions, for every break. The survey's facts tell its model that page indexes start at 0, and each break's user content names the break by page index and by page number, so the model can match the two. Reviewer's one-off check finds the heading once, with and without user instructions, and not in `7e32f23`'s prompt; Tester's check (Execution Evidence 17).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | Supported (prompt text; L16 notes a survey that writes page numbers)                             |
| AC-056                                                         | `review_issues` lists hint differences unless a verification exists with no differences; `hints` keeps them; no retry message holds one. V9, F5'/F7', A2.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              | Supported. L6, which could overstate a verifier match, is fixed.                                 |
| AC-027, AC-028                                                 | `verification=None` without the verifier; `verify_page_breaks` wiring unchanged (`StepModel.verify`). R1, CFG2, U12, U13.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              | Supported                                                                                        |
| AC-057                                                         | `_judge_break` sends the same request for `VERIFIER` after the judge's file is written, through the same agent factory and validator. F5'/F7' (equal bodies, ledger judge then verifier), A3' (sent back within `check_retries`).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      | Supported                                                                                        |
| AC-058                                                         | `compare_verdicts(kept, verifier)` with the judge's verdict kept; pairing, field order and uncompared fields match the design (subagent reference over 202,000 fuzzed pairs, plus C1–C6). Ends and starts are compared by item and entry since `e1d8cb9` (C7; Reviewer's L6 recheck). No third request exists in the code.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             | Supported. L6 is fixed.                                                                          |
| AC-059                                                         | `BreakVerification` holds `attempts`, `checks`, `differences`, `verdict`; written by `_verified_file`. F5', F7', A3'.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  | Supported                                                                                        |
| AC-031                                                         | Issues name the step, both pages and the item. F7', A1, H1; subagent. `item_id` can hold a container ID (L8, unchanged since the earlier pass).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        | Supported                                                                                        |
| AC-032, AC-034                                                 | Each agent's request goes through `model.model.for_page(agent=..., page_index=earlier)`, so the ledger and `SpendGuard` cover verifier requests. U6, U12, F3', F9, R6 (corrected).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     | Supported                                                                                        |
| AC-033                                                         | `estimate_page_breaks` prices `int(judge) + int(verify)` agents per break; `request_sizes` sets `judge=planned.unverified is None`; the runner passes unreused breaks only. U8, F3', E1, R5, U9. The allowance used before a survey exists, 17,000, covers the longest instructions and verdict format Reviewer measured with the fourth rework on the 80 local surveys that load, 16,741 (`real-hints/openai/verify/irs_form_w9`, 16,273 before the rework). The `cell_joins` docstring adds 151 characters to the verdict format and the cue and heading 317 to the instructions. Once a survey exists, `request_sizes_before_pages` and `request_sizes` measure the built instructions, so they need no allowance. Correction kept from the paragraph-end rerun: the first pass did not check the old 14,000 against the first rework's longer rules, which had already reached 15,229 on one survey; DEV-017 fixed that.                                                                                                                                                                                                                                                                                           | Supported                                                                                        |
| AC-035                                                         | Fingerprint and `_matching_break` unchanged in substance. U4, F1, F2, Tester's one-off check (Execution Evidence 9).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | Supported                                                                                        |
| AC-060                                                         | `_needs_verifier` (model judgment, no verification, verifier on) sets `PlannedBreak.unverified`; `_judge_break` skips the judge and `_verified_file` keeps `verdict`, `checks`, `hints`. Another step's verifier reaches a break only through page bytes. F3', F9, F1.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 | Supported                                                                                        |
| AC-037, AC-038                                                 | Two atomic writes per verified break; the judge's file is saved before the verifier's request. `_run` maps errors for either agent. F8, L1–L4, F9.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     | Supported                                                                                        |
| AC-039                                                         | `_break_verifier_text` says matches, lists each difference, or no verifier ran; text goes through the existing escaping. H1, H2, U10, F5'/F7'.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | Supported                                                                                        |
| AC-040                                                         | 263 tests, run by Reviewer on `d867a2c`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | Supported                                                                                        |
| AC-041                                                         | `.github/` unchanged; Tester's ruleset read and Python 3.14 run.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       | Supported                                                                                        |
| AC-042                                                         | macOS smoke run by Tester on `210b40b`, which holds `d867a2c`'s source. No CI run covers `210b40b` or `d867a2c`: pull request 18 closed at `ce12105`, whose source is `7e32f23`'s, after `Wheel install` passed there on `ubuntu-latest`, `macos-latest` and `windows-latest`. Tester reuses those Linux and Windows runs. Reviewer accepts that for this gate: DEV-019 and DEV-020 change prompt text, docstrings and one pure-Python check, and no dependency, packaging, path or platform code.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     | Supported for this gate; final review rechecks CI on its HEAD                                    |
| AC-043                                                         | Tester's build and `twine check --strict` on `210b40b`; the wheel's package matches `src/pydelity`, so it holds the rework.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | Supported                                                                                        |
| AC-044                                                         | `pyproject.toml` text unchanged and correct. The README is unchanged since Documenter's `9dbe230`, which final review assessed; Documenter's record still has to account for the rerun.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                | Package text supported; README is a permitted later dependency (Documenter rerun)                |
| AC-045                                                         | Release config and the `0.2.0` manifest unchanged.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     | Readiness supported; the release follows sign-off and merge                                      |
| AC-046, AC-048, AC-049                                         | `guides/page-breaks.md` describes the finished-row cue (Documenter's `b5fc7ef`), but its join list (lines 43–53) still says `newline` is "for code" and gives cell joins without it, and the guide does not say the survey's page numbers are page indexes. `artifacts/next_cycle_inputs.md` line 312 still speaks of "CAPS requirement boxes as one-column tables", which `AC-068` now makes containers. No guide yet says how page extraction gives a boxed one-column layout.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       | Permitted later dependency (Documenter, rerun next)                                              |
| AC-047                                                         | DEV-019 regenerated `page-break-json.md` and `page-break-checks.md`; their new text equals the `cell_joins` and `check_joins` docstrings. Tester regenerated all 13 pages on `210b40b`, unchanged, and `d867a2c` changes only a test. The pages do not hold the instructions.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | Supported in code; Documenter regenerates only if the docs work changes the code                 |
| AC-061, AC-062                                                 | The user's whole-CAPS runs, which led to this rework, used the prompts before it. None on the changed prompts yet.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     | Permitted later dependency (the user's real runs)                                                |
| AC-068                                                         | `_RULES` in `extracting/prompts.py` ends its "Containers" paragraph with the scope's two sentences word for word, once. `extract_page` and `verify_page` both carry `_RULES`, so the extractor and the extraction verifier get it. `_REVIEW` item 5 reads as the design's **Page extraction rule** says, naming a table given as a container and a container given as a table, and only the verifier's prompt carries `_REVIEW`. Item 7's "a grid read as a single column" stays. Neither names a document, label or language. Page extraction's `PROMPT_VERSION` is 1, the user's choice. Reviewer measured both allowances on the 3,271 local page files that load: the largest extractor request is 19,175 characters and the largest verifier request 23,190 (12 labels, `data/gpf_reading/pages/0062.json`), under 20,000 and 24,000; with the smallest profile, 4 labels, 16,301 and 20,316. Before the rework, 18,946 and 22,918. Developer's and Tester's figures match. Reviewer's one-off check finds the rule and item once each; Tester's check (Execution Evidence 17) with its negative control.                                                                                                         | Supported (prompt rule; whether it gives one form on real pages is for AC-061, AC-062; L15)      |

## Checks and Results

Fourth rework (current recovery frame 1), from the repo root on HEAD `d867a2c`
with a clean tree before this report, macOS arm64, Python 3.13.9 in `.venv`, on
2026-11-29:

- `node .standards/bin/check.mjs` before starting: four problems, all in this
  report (`COMPLETE` but not accounting for `AC-065` to `AC-068`). Reconciled by
  this rerun.
- Read the diff and the code around it (see **Assessed Inputs and Scope**).
  `newline` is tested only in the `text_join` checks of `continue_text` and
  `continue_entry`, which are unchanged, and in the `cell_joins` failure, which
  is removed. No other check, the comparison or the report treats a cell join's
  value specially. The `_CELL_JOINS` constant is removed rather than given
  `newline`, as the design's **Build Plan** said; it fed only the removed
  message, and DEV-019 records this in the user-approved plan.
- Reviewer script `review_rework4_measure.py` (scratchpad, read only), run once
  with `src` and once with `git archive 7e32f23 src` first on the path, printing
  which `pydelity` it loaded, over the git-ignored `pydelity-output/`:
  - page breaks, the instructions as `request_sizes_before_pages` builds them
    once a survey exists, with no user instructions, plus the verdict format: 80
    surveys load and 42 older ones do not. Verdict format 5,421 (5,270 before).
    Totals 13,594 to 16,741 (13,126 to 16,273 before), the largest
    `real-hints/openai/verify/irs_form_w9`. None is over 17,000.
  - page extraction, each request as `extracting/extraction.py` `request_sizes`
    builds it from a page file's saved context: 3,271 page files load and 132 do
    not. Largest extractor request 19,175 and verifier request 23,190 (18,946
    and 22,918 before), both on `data/gpf_reading/pages/0062.json` with 12
    labels. With the smallest profile, 4 labels: 16,092 to 16,301 and 20,107 to
    20,316. None is over 20,000 or 24,000.
  - These match DEV-019's, DEV-020's and Tester's figures.
- Reviewer one-off test file `test_review_rework4.py` (scratchpad, copied into
  `tests/pydelity/verifying/` for the run and removed after; `git status` clean
  afterwards). It uses the test module's `_curriculum_pages`, `_piece` and
  `_verdict` builders. 3 of 3 passed on `d867a2c`:
  - a split row with `cell_joins` `[null, "newline"]` passes every check, with
    the same results as `[null, "space"]`; `compare_verdicts` gives one
    difference, with `field` `cell_joins`, for `newline` against `space`, and
    none for `newline` against itself
  - `newline` as the `text_join` of a `continue_text` piece between two text
    items gives one `joins` failure
  - the built page-break instructions, with and without user instructions, hold
    the hints heading once, immediately followed by "How content continues from
    one page to the next:", hold "Their page numbers" once and the new-line cell
    cue once, no longer hold "Use it for code only", and put the heading before
    the user's instructions; page extraction's `_RULES` holds the box rule once,
    `_REVIEW` names "a container given as a table" once, and page extraction's
    `PROMPT_VERSION` is 1

  Negative control: with `git archive 7e32f23 src` first on `PYTHONPATH`, the
  first and third tests fail and the second, which checks what the rework keeps,
  passes. A first draft of the second test named a list item as the later end,
  which gave a second `joins` failure for the wrong kind; it was corrected to
  name a text item, and only that run is counted.

- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`: 263
  passed, exit 0, with the 70 warnings the verification report explains.
- `.venv/bin/python -m pytest -q --doctest-modules src -p no:cacheprovider`: 40
  passed, 1 skipped.
- `.venv/bin/ruff check scripts src tests`,
  `.venv/bin/ruff format --check scripts src tests` (101 files),
  `.venv/bin/ty check scripts src tests` and
  `.venv/bin/interrogate scripts src tests` (100%): all passed. The tracked
  `interrogate_badge.svg` stayed unchanged.
- `gh pr list --head tz6/pipeline-step-3 --state all` and the check-runs API for
  `d867a2c`, outside the sandbox because gh's TLS check fails inside it: pull
  requests 16, 17 and 18 are closed, and no check run exists for `d867a2c`.
- Reused without rerunning: Tester's Python 3.14 run, build,
  `twine check --strict`, macOS wheel smoke test and reference-page regeneration
  on `210b40b` (Execution Evidence 17). `d867a2c` changes only a test and
  records after `210b40b`, and Reviewer ran the suite with that test.

Finished-row cue (the second cue's recovery frame 1), from the repo root on HEAD
`ced2732` with a clean tree before this report, macOS arm64, Python 3.13.9 in
`.venv`, on 2026-11-28:

- `node .standards/bin/check.mjs` before starting: one problem, in this report
  (`COMPLETE` but not accounting for `AC-064`). Reconciled by this rerun.
- Read the built "Tables" rule. The cue's five sentences follow the sentence on
  split rows and end the rule, which still sits between "When text carries on"
  and "Repeated items". The cue opens with "But", so it limits the split-row
  sentence only when the earlier page's last row ends with blank space after it.
  A row cut where the page runs out of room still reads as split, which R-3
  needs: "PHONICS (contd)" at CAPS pages 2–3 repeats a split row's label. In R-6
  page 5's last row ends with the rest of the sideways page blank, so the cue's
  "in the direction the table's rows follow" is what lets the model see the
  space. "When the table carries on" and the cue's last sentence keep it to the
  join.
- The last sentence differs from the wording the user approved for DEV-018, and
  the cue leaves out the design's "at its foot". DEV-018's notes give the reason
  for both: each named a side of the page, which `AC-022` and the design's own
  item 7 rule out. The meaning is the same.
- No check rejects the answer the cue asks for. `check_markers` tests only that
  a marker's text is in the text of the item, row or cell it names, whatever the
  join. The join field table lets `append_rows` take `repeated_header_rows` and
  nothing else, and `check_start_markers` skips `append_rows` pieces (V15). So
  an `append_rows` piece with "(contd)" on its first row's label passes.
- `_judge_break` sends one request built by `judge_break`, whose system message
  is `judge_instructions`, to the judge and then the verifier, so both get the
  cue.
- Reviewer script `review_row_cue.py` (scratchpad, read only, `PYTHONPATH=src`)
  built the instructions with and without user instructions. All nine checks
  passed:
  - the cue's five sentences are present and in order, after the split-row
    sentence and before "Repeated items", and nothing follows them in the rule
  - the "Tables" rule still sits between "When text carries on" and "Repeated
    items", and the paragraph-end cue and the `repeat` cell join are still there
  - the cue is kept when user instructions are set, and those come after it
  - `PROMPT_VERSION` is 1
  - a scan of the whole "Tables" rule for 39 language, script, direction,
    document-type and label words ("Arabic", "right-to-left", "bottom", "foot",
    "above", "vertical", "report", "CAPS", "contd", "READING", "strand" and
    others) found only "left", in "room left for more rows"

  Negative control: against `git archive 2bfaf91 src`, the code before the cue,
  the script does not find it.

- Reviewer script `review_measure.py`, as in the paragraph-end rerun below. 62
  surveys load and 42 do not (older formats). With both cues: 13,126 to 16,273,
  the largest `real-hints/openai/verify/irs_form_w9`. 1 survey is over the old
  16,000 and none over 17,000. Against `2bfaf91`'s source: 12,495 to 15,642, so
  the cue adds 631 characters. This matches DEV-018 and Tester's Execution
  Evidence 16.
- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`: 262
  passed, exit 0, with the 70 warnings the verification report explains.
- `.venv/bin/python -m pytest -q --doctest-modules src -p no:cacheprovider`: 40
  passed, 1 skipped.
- `.venv/bin/ruff check scripts src tests`,
  `.venv/bin/ruff format --check scripts src tests` (101 files) and
  `.venv/bin/ty check scripts src tests`: all passed.
- `gh pr view 18` and `gh pr checks 18`, outside the sandbox: pull request 18 is
  an open draft with head `7e32f23`. `Wheel install` passed on `macos-latest`,
  `ubuntu-latest` and `windows-latest`, and so did `Test (Python 3.14)`,
  `Build the docs` and `TruffleHog secret scan`. `Lint and test (Python 3.13)`
  failed, and the `Lint and test` job that sums up the needed jobs failed with
  it. `gh run view 46215855089 --log-failed` shows the failure is in "Run every
  git hook" only: the Markdown hook runs `check.mjs`, which reported the
  verification report as `COMPLETE` without `AC-064`. Tester's `ced2732`
  reconciled that report. This is not a code fault, but CI fails the same way on
  any pushed commit whose `COMPLETE` records lag a handoff, including this
  review's commit while Documenter's record lags.
- Reused without rerunning, because `ced2732` holds the same source as
  `7e32f23`: Tester's Python 3.14 run, build, `twine check --strict`, macOS
  wheel smoke test and reference-page regeneration (Execution Evidence 16).

Paragraph-end cue (the first cue's recovery frame 1), from the repo root on HEAD
`6d87030` with a clean tree before this report, macOS arm64, Python 3.13.9 in
`.venv`, on 2026-11-28:

- `node .standards/bin/check.mjs` before starting: one problem, in this report
  (`COMPLETE` but not accounting for `AC-063`). Reconciled by this rerun.
- Read the built "When text carries on" rule. The cue's two sentences follow the
  sentence on a paragraph broken between two sentences and come before the
  sentence on new entries. The cue opens with "But", so it limits that sentence
  only when the sentence before the break ends on a short line. A sentence cut
  off by the break, or a full last line, still reads as unfinished. Judging the
  room against the earlier page's own lines is what R-5 needs: page 107 sets the
  passage in a narrow column beside a picture, and page 108 runs it full width.
- `ask_model` in `verifying/llm.py` builds both agents' requests from
  `judge_break`, so the verifier gets the same cue. `judge_instructions` appends
  user instructions after the rules, so the cue stays when they are set.
- Reviewer script `review_measure.py` (scratchpad, read only, `PYTHONPATH=src`)
  built the instructions the way `request_sizes` does once a survey exists, with
  no user instructions, plus the verdict format (5,270 characters), for every
  `pdf_survey.json` under the git-ignored `pydelity-output/`. 50 surveys load
  and 42 do not (older formats). Range 12,495 to 15,642, the largest
  `real-hints/openai/verify/irs_form_w9`. None is over 16,000. This matches
  Tester's Execution Evidence 15. DEV-017's evidence counts 54 loading and 41
  not, with the same range; the counts do not affect the allowance.
- Reviewer word scan of the cue's paragraph for 31 language, script,
  punctuation, marker, direction and document words ("Arabic", "right-to-left",
  "full stop", "indent", "margin", "contd", "report" and others): only "left",
  in "room left".
- Greps of `docs`, `src`, `scripts`, `tests`, `README.md` and `artifacts` for
  the old and new allowance figures: only the constant itself. No test pins the
  rule's text or the allowance.
- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`: 262
  passed, exit 0, with the 70 warnings the verification report explains.
- `.venv/bin/python -m pytest -q --doctest-modules src -p no:cacheprovider`: 40
  passed, 1 skipped.
- `.venv/bin/ruff check scripts src tests`,
  `.venv/bin/ruff format --check scripts src tests` (101 files) and
  `.venv/bin/ty check scripts src tests`: all passed.
- `gh pr list --head tz6/pipeline-step-3 --state all` and the check-runs API for
  `6d87030`, outside the sandbox: pull requests 16 and 17 are closed, and no
  check run exists for `6d87030`.
- Reused without rerunning, because the cue changes only prompt text and one
  constant: Tester's Python 3.14 run, build, `twine check --strict`, macOS wheel
  smoke test, reference-page regeneration and cue check with its negative
  control on `457cdab` (Execution Evidence 15). `457cdab` and `6d87030` hold the
  same source.

L6 recheck (recovery frame 2), from the repo root on HEAD `b8a31b7` with a clean
tree apart from this report, macOS arm64, Python 3.13.9 in `.venv`, on
2026-11-28:

- `node .standards/bin/check.mjs` before starting: passed.
- A Reviewer script (not kept) built the review's L6 verdicts and ran
  `compare_verdicts`, once with `PYTHONPATH=src` and once against
  `git archive b34a4b8 src` (the code before the fix). It printed each module's
  path to confirm which code ran.
  - End case, the kept piece ending in `p0007-004` / `p0007-004.2` and the
    verifier's in `p0007-002` / `p0007-004.2`: one `end` difference at HEAD,
    with `kept` `p0007-004.2` and `verifier` `p0007-002 (entry p0007-004.2)`.
    Nothing before the fix.
  - Start case, `p0008-002` / `p0008-002.1` against `p0008-003` / `p0008-002.1`:
    one `start` difference at HEAD, nothing before the fix.
  - The same piece on both sides: no difference at HEAD or before.
  - `_point` over 5 item IDs (including `p0003-00`, a prefix without the dot,
    and the container ID `p0003-c01`) and 5 entry values (including none): 25
    distinct values at HEAD, 16 clashes before the fix.
- Entry IDs are built as `<item ID>.<position>` and item IDs hold no dot, so
  `entry.startswith(f"{item}.")` is true exactly when the entry belongs to the
  item. Pairing (`_pair_pieces`) already compared the item and entry and did not
  change. The new value appears only where a piece names an entry outside its
  item, which already fails `ids`.
- `docs/src/content/docs/reference/page-break-checks.md` describes the
  `verdicts_differ` details keys but not the shape of `kept` and `verifier` for
  an end, so no page changes. Tester's regeneration on `e1d8cb9` agrees.
- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`: 262
  passed, exit 0, C7 included.
- `.venv/bin/python -m pytest -q --doctest-modules src -p no:cacheprovider`: 40
  passed, 1 skipped, `_point`'s new example included.
- `.venv/bin/ruff check scripts src tests`,
  `.venv/bin/ruff format --check scripts src tests` (101 files) and
  `.venv/bin/ty check scripts src tests`: all passed.
- `gh api .../commits/<HEAD>/check-runs` and
  `gh pr list --head tz6/pipeline-step-3 --state open`, outside the sandbox: no
  check runs and no open pull request for `b8a31b7`.
- `node .standards/bin/check.mjs` after this report and the resume to
  `DOCUMENTING`: no problem in Reviewer's files. Its 11 problems are all
  Documenter's record, still `COMPLETE` from before the rework and not
  accounting for AC-052 to AC-062. Documenter reconciles that record on its
  frame 1 rerun, which is the next state.
- Reused without rerunning, because `b8a31b7` changes only a test and records
  since `e1d8cb9`: Tester's Python 3.14 run, build, `twine check --strict`,
  macOS wheel smoke test and reference-page regeneration on `e1d8cb9` (Execution
  Evidence 14).

First pass, from the repo root on HEAD `5f5e75d` with a clean tree (apart from
this report), macOS arm64, Python 3.13.9 in `.venv`, on 2026-11-28:

- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider`: 261
  passed, exit 0. The 70 warnings are the ones the verification report explains.
  This repeats Tester's Execution Evidence 2.
- `.venv/bin/python -m pytest -q --doctest-modules src -p no:cacheprovider`: 40
  passed, 1 skipped.
- `.venv/bin/ruff check scripts src tests`,
  `.venv/bin/ruff format --check scripts src tests` (101 files),
  `.venv/bin/ty check scripts src tests` and
  `.venv/bin/interrogate scripts src tests` (100%): all passed. The tracked
  `interrogate_badge.svg` stayed unchanged.
- `BreakVerdict` through PydanticAI's `OpenAIJsonSchemaTransformer(strict=True)`
  after `TextJoin` gained `repeat`: strict-compatible, so native output on
  OpenAI still takes it.
- Greps of the lines the rework adds to `src`, `scripts` and `examples`: no
  compatibility code, and no DEV/AC IDs, KGForEdGlobal, step numbers, STANDARDS
  or dates.
- `gh pr list --head tz6/pipeline-step-3 --state all` and `gh pr checks 16`, run
  outside the sandbox because gh's TLS check fails inside it: pull request 16 is
  closed, head `d2e8cca`, with every check passed there, `Wheel install` on
  ubuntu, macOS and Windows included. `d2e8cca` predates the rework's source
  changes, so this is not evidence for the current code. The check-runs API
  returns nothing for `5f5e75d`.
- Independent subagent check of `verifying/validators.py` against the design's
  **Verdict contract**, **Checks and hints**, **Verdict comparison** and
  **Review issues**:
  - About 100 hand-written cases and 282,000 fuzzed verdict pairs on four
    page-file pairs, including page files that break their own rules and
    Chinese, Arabic and Japanese text. No exception.
  - Matched references built from the design for `joins`, `repeat` cells,
    `start_markers` and the comparison's pairing and field order. Invariants
    that held: a verdict compared with itself gives nothing; every difference
    has the earlier page and the `verdicts_differ` prefix; changing repeated
    items, markers, containers or reason changes no difference; piece order does
    not matter when ends and starts are unique.
  - One departure from the design, which Reviewer reproduced with the subagent's
    script (`compare_verdicts` returned `[]`; recorded as L6), and three smaller
    ones (L7–L9).
  - Not covered by it: the report, the step flow and the prompts. Reviewer read
    those.
- `node .standards/bin/check.mjs`: passed with this report `COMPLETE`, after
  naming each AC in the table (a first run read `AC-001 – AC-008` as two IDs).
- Reused without rerunning, because `5f5e75d` changes neither the source nor the
  packaging, scripts or docs inputs since `bc56b21`:
  - Tester's Python 3.14 run, wheel build, `twine check --strict` and macOS
    wheel smoke test (Execution Evidence 3, 6, 7).
  - Tester's regeneration of the reference pages (Execution Evidence 8).

## Findings

No material findings.

## Questions, Limitations, and Later Dependencies

Limitations (not findings). Under this cycle's major-issues-only bar, a finding
must make the delivered output wrong, lose money, fail a run or break a function
the acceptance review relies on. None of these does on its own: each needs a
model to have erred already, or only changes a message or a review-list line,
never the kept verdict. The real runs (AC-061, AC-062) are where to see whether
any matters.

Carried over from the earlier review, still present:

- **L1 — `repeats` accepts containment of any length** (`_repeat_matches`,
  `_printed_forms`). A wrongly named repeated item passes when its text holds a
  word printed on page N, such as the page number. The same matching now serves
  `repeat` cells, which can match any cell of the split row (the design's Risks
  section accepts this).
- **L2 — `repeats` skips repeated items with no text** (`_repeat_problems`), as
  designed.
- **L3 — `duplicates` is per item** (`check_duplicates`). A list whose last
  entry carries on as a text item and then goes on as a list on page N+1 needs
  two pieces ending in the same list item, so the correct verdict fails
  `duplicates` and is kept and listed.
- **L4 — `header_rows` uses only text similarity.** A repeated header row with a
  continuation word in a short cell can score below 0.8 and fail a correct
  count. The design's Risks section accepts this.
- **L5 — a symbol-only marker such as "→" always passes `markers`**, because its
  comparison form is empty.

New in this review:

- **L6 — fixed: an end or start that differed only in its item was no
  difference** (`validators.py` `_pair_differences` with `_point`). Before
  `e1d8cb9`, `_point` named an end or start by its entry ID when the piece named
  one, and ignored the item then.
  - Case: the kept piece ends in `p0007-004` / `p0007-004.2`, and the verifier's
    ends in `p0007-002` / `p0007-004.2`. `compare_verdicts` returns nothing. The
    same holds for starts.
  - Such a verifier verdict names an entry that is not in its item, so it fails
    `ids`. The verifier gets `check_retries` chances to fix it, and only its
    last verdict is compared.
  - Effect: the break reads "verifier agrees", and any start-marker hint
    difference on the kept verdict leaves the review list. The verifier's `ids`
    failure stays in `verification.checks`. The kept verdict, which assembly
    uses, is not changed and passes its checks.
  - The AC-058 text says the items and entries are compared, so this departs
    from its letter. It stays a limitation under the bar above because both
    verdicts name the same entry and nothing assembly uses is wrong. Developer
    could compare the item and the entry both, if the user wants it fixed.
  - The user chose on 2026-11-28 to have Developer fix it, after this review
    passed. It went to `DEVELOPING` as user rework (`IMPLEMENTATION`, recovery
    frame 2). Required outcome: two paired pieces whose `earlier_item` or
    `later_item` differ give an `end` or `start` difference even when their
    entries are the same, with both verdicts' item and entry in the difference.
    The case above reproduces it. Reviewer rechecks it on the rerun.
  - Fixed in `e1d8cb9`, rechecked by Reviewer on `b8a31b7` (see **Checks and
    Results**). `_point` returns the entry ID alone only when the entry belongs
    to the item, and otherwise `<item> (entry <entry>)`. The case above now
    gives one `end` difference, and the start case one `start` difference. The
    difference holds the kept piece's `item` and `entry` in `details` and each
    verdict's point in `kept` and `verifier`, so both items and entries are
    there. Values for verdicts that pass `ids` are unchanged. C7 covers the end
    case and fails on the code before the fix. Nothing about L6 is open.
- **L7 — `joins` messages can leave out a second reason.** `repeat` in a
  `text_join` whose end item is missing fails for the other reason first. The
  verdict is still sent back or listed. Only the message is incomplete. The
  earlier second example, `newline` in `cell_joins` with a wrong header-row
  count, no longer applies: since `4c3507f`, `newline` passes in `cell_joins`.
- **L8 — `item_id` can hold a container ID** (`_issue_item` falls back to
  `container`), as in the earlier pass and as its docstring says. The design
  says `item_id` is the item. The issue still names the break and points at the
  box concerned.
- **L9 — two loose spots in the `start_markers` design text.** For a list start
  with no `later_entry`, the code reads the list's first entry, which the design
  does not list but which fits its intent. Whether a start is "a table" for the
  marker exception is decided by the start item's kind, not the join. The two
  readings differ only on verdicts that already fail `joins`.
- **L10 — withdrawn.** It said the plan records no approval of the rework's new
  names (`repeat`, `verdicts_differ`, `BreakVerification`'s fields, the
  difference `details` keys, `compare_verdicts`, `BreakRequestSize`'s fields,
  `BreakComparisonName`, `create_break_agent`, `ask_model`, `BreakAnswer`). The
  user confirmed on 2026-11-28 that they approved these names, so nothing is
  open.
- **L11 — older verdict files are reused with the older prompt.** The judge's
  rules changed (DEV-012) and `PROMPT_VERSION` stays 1, as the scope sets for
  0.3.0. A verdict file without a verifier in an earlier real-run folder still
  matches and is reused. Real runs for AC-061 and AC-062 need new output folders
  or `--overwrite`, as the scope's Assumptions say. The paragraph-end cue keeps
  `PROMPT_VERSION` at 1 too, so the verdict files in C23 to C25's folders still
  match and would be reused with verdicts made without the cue. The finished-row
  cue keeps it at 1 as well, so the same holds for C34 and C35's folders. The
  fourth rework keeps page-break verification's `PROMPT_VERSION` at 1, and page
  extraction's too (the user's choice, though 0.2.0 released it at 1), so the
  whole-CAPS folders' page files are reused without the box rule and their
  verdict files with `space` in split cells. Real runs on the changed prompts
  need new output folders or `--overwrite`.

New in the paragraph-end cue rerun:

- **L12 — the cue is a prompt rule, and both judgments can share a misreading.**
  Code cannot see where a page's last line ends, so a model that ignores the cue
  is caught only when the two judgments differ. R-5 shows they can make the same
  mistake. The design's Risks section also names lines that stop short without
  ending a paragraph, such as verse or an address set line by line, where the
  cue could split text that carries on. The user's runs C34 and C35 fixed GPF
  reading pages 107–108, and the only other verdict that changed was R-6.

New in the finished-row cue rerun:

- **L13 — the finished-row cue is a prompt rule too, and both judgments can
  share its misreading.** Page files give a table one box and say nothing about
  how far the page's room reaches, so code cannot check the cue, and the
  comparison flags a misreading only when the two judgments differ. R-6 shows
  they can agree on a wrong merge. The design's Risks section names where the
  cue could mislead: a row that is cut but leaves space on the earlier page,
  such as a cell whose next block, an image or a formula, moved whole to the
  next page while the other cells ended, and a wide bottom margin read as blank
  space. CAPS pages 5–6 has changed with every prompt so far (merge, then
  append, then merge), so the cue may move other breaks too. Real runs on the
  changed prompt (AC-061, AC-062) show whether either matters: at least CAPS
  pages 5–6 and 2–3, GPF reading pages 107–108, and every break whose verdict
  differs from C34 or C35.

New in the fourth rework's rerun:

- **L14 — the new-line cell cue is a prompt rule, and both judgments can share
  its misreading.** Telling a new bullet or sub-heading from a line that only
  wraps would take marker or language rules, so no check can test it. A cell
  whose earlier part is a long bullet cut by the break should still join with
  `space`; `newline` there leaves a line break inside a sentence. A `newline`
  against a `space` for the same cell is a `cell_joins` difference, so the
  comparison flags it only when the two judgments differ. The design's Risks
  section names this.
- **L15 — the box rule is a prompt rule shared by every PDF, and no extraction
  check enforces it.** A model may still give a boxed one-column layout as a
  table on some pages, and the rule can move layouts the whole-CAPS runs did not
  show: a one-column data grid could become a container and lose its rows, and a
  box in two columns of bullets could read as a table. The extraction verifier
  now checks the mistake both ways. Page extraction was released in 0.2.0, so
  this can change a shipped step's output for any PDF. The scope and the design
  accept all of this, and the user's real runs on the changed prompt check it:
  the whole CAPS PDF with and without verifiers, at the breaks where a table met
  a container (page indexes 40 and 131 among them), and the other test PDFs'
  tables.
- **L16 — the hints heading assumes the survey writes page indexes.** The
  survey's facts tell its model that page indexes start at 0, and the user
  decided the heading from the whole-CAPS and imnci notes. A survey model that
  writes a printed page number in a note now leads the judge one page late. The
  pages still override the hints, and only the hint's reading changes, never a
  check.

Later dependencies, each still needing evidence under its own ID before final
review can pass:

| AC                     | Owner              | Evidence still required                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| ---------------------- | ------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AC-044                 | Documenter (rerun) | The README still describes the three steps and each step's verifier, with the page-break verifier as a second judgment.                                                                                                                                                                                                                                                                                                                                                      |
| AC-046, AC-048, AC-049 | Documenter (rerun) | As the verification report lists. `guides/page-breaks.md` gives `newline` as a cell join and no longer says it is for code only, and says the survey's hints give page indexes; a guide says how page extraction gives a boxed one-column layout; `artifacts/next_cycle_inputs.md` no longer calls CAPS's requirement boxes one-column tables, or says why it still does.                                                                                                    |
| AC-047                 | Documenter         | Regenerated pages that still match, if the docs work changes the code.                                                                                                                                                                                                                                                                                                                                                                                                       |
| AC-061, AC-062         | User               | Accepted real runs on the changed prompts with the verifiers off and on, in new output folders or with `--overwrite` (L11): the whole CAPS PDF, with split cells that start a new bullet joined by `newline` and the breaks where a table met a container (page indexes 40 and 131 among them); the other test PDFs' tables (L15); and, as before, CAPS pages 5–6 and 2–3, GPF reading pages 107–108, and every break whose verdict differs from the earlier runs (L12–L14). |

No blocking user question is open. `Active Work.BlockedOn` is `NONE`.

## Progress and Conclusion

- Superseded: the review of 2026-11-22 (HEAD `8201e2e`, scope
  `c0f8b54a9851b32c`, design `e9006fbf2a78ee99`) passed AC-001 to AC-051 with no
  material findings and limitations L1–L5. The rework replaced the verifier,
  changed `joins`, `repeats` and `start_markers`, and retired seven ACs, so that
  conclusion no longer applies. Its validators fuzzing and its reading of
  unchanged run, estimate and report code were rechecked against the rework diff
  and still apply where the code is unchanged.
- Done: the inputs were reconciled with Tester's, and none changed. The rework
  was read against every current AC and the design's technical criteria. The
  suite and static checks were rerun on `5f5e75d`. The validators were checked
  by an independent read with fuzzing, and its one departure was reproduced.
- Rerun in recovery frame 2: the user had Developer fix L6 after this review
  first passed. The inputs were reconciled with Tester's at `b8a31b7`. Only
  `_point`, C7 and the plan and verification records changed. Scope, design and
  context are unchanged, so the other ACs' conclusions still hold. The fix was
  rechecked against the original case, the start case and the code before it,
  and the suite and static checks were rerun.
- Rerun in the first cue's recovery frame 1: final review found R-5 and the user
  asked for a paragraph-end cue. The inputs were reconciled with Tester's at
  `6d87030`. Only the "When text carries on" rule, the instructions allowance
  and the scope, design, plan and verification records changed, so the other
  ACs' conclusions still hold. AC-063 was added to the table, and AC-022, AC-033
  and AC-054 were rechecked against the cue. The allowance was measured again,
  and the suite and static checks were rerun. The AC-033 row corrects the first
  pass, which had not checked the allowance against the first rework's longer
  rules.
- Rerun in the second cue's recovery frame 1: final review found R-6 and the
  user asked for a finished-row cue. The inputs were reconciled with Tester's at
  `ced2732`. Only the "Tables" rule, the instructions allowance and the scope,
  design, plan and verification records changed, so the other ACs' conclusions
  still hold. AC-064 was added to the table, AC-022, AC-033, AC-054 and AC-063
  were rechecked against the cue, the allowance was measured again, and the
  suite and static checks were rerun. AC-042 is now supported by pull request
  18's wheel runs on `7e32f23`.
- Rerun in the current recovery frame 1: the user's whole-CAPS runs led to the
  fourth rework during synchronization. The inputs were reconciled with Tester's
  at `d867a2c`. The scope adds `AC-065` to `AC-068`; the code changes are the
  `newline` cell join and its docstrings, the "Text joins" rule, the hints
  heading, the allowance comment and page extraction's `_RULES` and `_REVIEW`,
  plus V19. AC-065 to AC-068 were added to the table, and AC-013, AC-014,
  AC-022, AC-033, AC-040, AC-042, AC-043, AC-046 to AC-049, AC-061 and AC-062
  were rechecked against the change. Both allowances were measured again,
  Reviewer's one-off checks ran with a negative control, and the suite and
  static checks were rerun. The other ACs' conclusions still hold: the run,
  estimate, comparison, report and file code they rest on is unchanged, and only
  prompt text that their rows do not depend on changed around them.
- The gate passes:
  - no material finding or assessment gap is open;
  - every current AC is supported or has a permitted later dependency, with its
    owner and the evidence needed;
  - no blocking question is open, and no obligation belongs to this state;
  - `check` reports no problem in this report, and the inputs were rechecked
    against the hashes and HEAD above just before marking it `COMPLETE`.
- Next: `REVIEWING_IMPLEMENTATION` is a rerun state of recovery frame 1, whose
  `RerunThrough` is `REVIEWING_FINAL`, so the workflow moves forward to
  Documenter with the frame kept. Documenter reruns the docs: `newline` as a
  cell join and the hints' page indexes in `guides/page-breaks.md`, the box rule
  in whichever guide says how page extraction gives tables and boxes, and
  `artifacts/next_cycle_inputs.md`. Final review then reads the user's real runs
  on the changed prompts, rechecks CI on its HEAD, resolves every later
  dependency above, and at the frame's boundary pops it and resumes
  synchronization.

Plain-language summary: the fourth rework can move on to documentation, and
nothing needs fixing first. Three things changed. A split table cell can now
join its two parts on a new line, so a bullet that starts on the next page keeps
its own line instead of running into the line before it; the checks accept that,
and the judge and the verifier are told when to use it. The hints from the
survey now say their page numbers count from 0, which is how the survey writes
them. And page extraction is told that a bordered box running down the page in
one column is a box of headings and lists, not a table, so the same box gets the
same form on every page; its verifier now checks that mistake in both
directions. I measured the request sizes again: the cost estimates made before a
survey exists still cover the longest requests. Tests, lint and type checks
pass. Not checked yet: the guides and next-cycle notes, which still describe the
old behavior (Documenter, next); CI, which has not run on this code; and whether
real runs now join CAPS's split cells on new lines and keep its boxes in one
form without moving other tables (you, in new output folders or with
`--overwrite`, since neither prompt version changed).
