<!-- STANDARDS
Artifact: DOCUMENTATION
Cycle: build-step-3-page-break-verification-of-20261122T170208Z-00fe2896
-->

# Documentation Record

`Cycle`: `build-step-3-page-break-verification-of-20261122T170208Z-00fe2896`
`Status`: `COMPLETE` `Collaboration`: `AUTONOMOUS` `Target`: `ACTIVE_CHANGE`
`Target Detail`: `the active cycle` `User Style`: `tony`

## Assessed Inputs and Boundary

- History. The first pass (2026-11-22, HEAD `acee8e2`) covered `AC-001` to
  `AC-051`. The first rerun (2026-11-28, committed as `9dbe230`) covered the
  second, independent judgment and the verdict format additions (`AC-052` to
  `AC-062`). The second rerun (committed as `767dad1`) covered the paragraph-end
  cue (`AC-063`) and the re-review's L5 to L7. The third rerun (committed as
  `b5fc7ef`) covered the finished-row cue (`AC-064`). The fourth rerun
  (2026-11-29, committed as `9176e86`) covered the new-line cell join, the
  page-index hints heading and the boxed one-column rule (`AC-065` to `AC-068`).
  Final review then reread the user's whole-CAPS runs on those prompts and the
  user asked for the fifth rework (R-7). The fifth rerun (2026-11-29, committed
  as `63272a8`) covered the neighboring pages, the one-form rule and boxes in
  two forms (`AC-069` to `AC-074`).
- This pass is the user's twelfth rework. After the eleventh rework, the eleven
  reworks' changes were committed (`9ceb461`), final review's seventh pass
  passed (`084d311`, C74 to C77), frame 1 was popped and synchronization
  resumed. Before any reconciliation ran, the user asked on 2026-11-30 for two
  entries under "Pushed to later steps" in `artifacts/next_cycle_inputs.md` to
  change, and to record them only, with no code or prompt change. Synchronizer
  routed it here (`59f5027`) with a new frame 1 (`From` `SYNCHRONIZING`, `Owner`
  `DOCUMENTING`, `FailureType` `DOCUMENTATION`, `ResumeAt` `SYNCHRONIZING`,
  `RerunThrough` `NONE`), the only frame. The request is the last part of
  `Active Work.Request`. It also replaces the final review's wording of the
  survey self-check ("The step 4 direction", under **Questions, Limitations, and
  Later Dependencies**). HEAD `59f5027`, clean tree at entry,
  `next_cycle_inputs.md` at `038750a1b068b14e`.
- The eleventh rework ran under an earlier frame 2 (`From` `REVIEWING_FINAL`,
  `Owner` `DOCUMENTING`, `FailureType` `DOCUMENTATION`, `ResumeAt`
  `REVIEWING_FINAL`, `RerunThrough` `NONE`), popped when it passed, with the old
  frame 1 below it. On 2026-11-30, right after the tenth rework returned to
  final review, and before any review ran, the user asked in this conversation,
  in the same words, for `artifacts/next_cycle_inputs.md` to be reviewed again
  for correctness, major errors only. The inputs were the tenth rework's, plus
  `next_cycle_inputs.md` at `038750a1b068b14e`.
- The tenth rework ran under the earlier frame 2 with those fields, popped when
  it passed. Its fields matched the four before it (`From` `REVIEWING_FINAL`,
  `Owner` `DOCUMENTING`, `FailureType` `DOCUMENTATION`, `ResumeAt`
  `REVIEWING_FINAL`, `RerunThrough` `NONE`), with frame 1 below it. On
  2026-11-30, right after the ninth rework returned to final review, and before
  any review ran, the user asked in this conversation for
  `artifacts/next_cycle_inputs.md` to be reviewed again for correctness, looking
  for major errors only, not nitpicks, nice-to-haves or minor issues. The inputs
  were the ninth rework's, plus `next_cycle_inputs.md` at `c6d34f212cf9918e`.
- The ninth rework ran under the earlier frame 2 with those fields, popped when
  it passed. Its fields matched the three before it (`From` `REVIEWING_FINAL`,
  `Owner` `DOCUMENTING`, `FailureType` `DOCUMENTATION`, `ResumeAt`
  `REVIEWING_FINAL`, `RerunThrough` `NONE`), with frame 1 below it. Right after
  the eighth rework returned to final review, and before any review ran, the
  user asked in this conversation, in the same words, for
  `artifacts/next_cycle_inputs.md` to be reviewed again for correctness. The
  inputs were the eighth rework's, plus `next_cycle_inputs.md` at
  `df712640ac5f088b`.
- The eighth rework ran under the earlier frame 2 with those fields, popped when
  it passed. Right after the seventh rework returned to final review, and before
  any review ran, the user asked in this conversation for
  `artifacts/next_cycle_inputs.md` to be reviewed again for correctness. The
  inputs were the seventh rework's, plus `next_cycle_inputs.md` at
  `f272ac818c142f7e`.
- The seventh rework ran under the earlier frame 2 with those fields, popped
  when it passed. Right after the sixth rework returned to final review, and
  before any review ran, the user asked in this conversation, in the same words,
  for `artifacts/next_cycle_inputs.md` to be reviewed again for correctness and
  kept short. The request is in `Active Work.Request`. The inputs are the sixth
  rework's, with the same record hashes listed below, plus
  `next_cycle_inputs.md` at `c3d35389c181fe00`.
- The sixth rework ran under the earlier frame 2 with those fields, popped when
  it passed. Right after the sixth rerun below handed off to final review, and
  before any review ran, the user asked in this conversation for
  `artifacts/next_cycle_inputs.md` to be reviewed again for correctness and made
  short, concise and to the point, with repetition and redundancy removed. The
  request is in `Active Work.Request`. The inputs are the sixth rerun's, with
  the same record hashes listed below, plus `next_cycle_inputs.md` at
  `46f85f202d76abc7` and the code at HEAD `3c1d536`, unchanged.
- The sixth rerun ran under recovery frame 1 (`From` `SYNCHRONIZING`, `Owner`
  `SCOPING`, `FailureType` `SCOPING`, `ResumeAt` `SYNCHRONIZING`, `RerunThrough`
  `REVIEWING_FINAL`), the only frame then. It answers the synchronization
  finding
  `.standards/docs/synchronization/build-step-3-page-break-verification-of-20261122T170208Z-00fe2896.md#D-001`.
  After the real runs, the user chose on 2026-11-29 that step 4 joins what
  crosses pages with one model call per chain, checked by code, and that no pass
  extracts pages again before assembly. Scoper changed the repair-pass non-goal
  to match (`1b6ba74`, no AC changed), and Architect the design's Build Plan
  note, two Risks entries and one Alternatives line (`3c1d536`). That pass
  carried the direction into `artifacts/next_cycle_inputs.md` (`AC-049`).
- Started 2026-11-29 on `tz6/pipeline-step-3`, HEAD `3c1d536`, clean tree. The
  comparison is HEAD against the working tree. `git diff --stat 63272a8 HEAD`
  changes only `.standards/` records (the final review, the synchronization
  record, the scope, the design and `STATE.md`). Nothing under `src/`, `tests/`,
  `scripts/`, `docs/`, `examples/`, `.github/`, `README.md`, `pyproject.toml` or
  `uv.lock` changed after the fifth rerun, so no behavior changed. This pass's
  one change is unstaged on top of `3c1d536`.
- Sources for the direction, read in this pass: the final review's "The step 4
  direction", L17 and L19 under **Questions, Limitations, and Later
  Dependencies**, with C54, C64 to C66 and C72 for the run figures, the
  finding's required correction and its two non-blocking notes, the scope's
  changed non-goal, the design's changed lines, and `artifacts/design_brief.md`
  "Step 4 (assembly) design points" (`46de720d7a0f4d25`). The GPF math page
  index 32 figure count was read from
  `pydelity-output/gpf-math-0.3.0-nbr/pages/0032.json` (0 figures) and
  `pydelity-output/gpf-math-0.3.0/default/pages/0032.json` (6), both local and
  untracked.
- Records, by the first 16 hex digits of their SHA-256, at the twelfth rework.
  The first six were unchanged from the start of the sixth rerun:
  - scope `.standards/docs/scope/<cycle>.md` `3565b27a97c30f79`
  - design `.standards/docs/specs/<cycle>.md` `ff19a44dd8149caa`
  - plan `.standards/docs/development/<cycle>.md` `47aa02e052e7c726`
  - verification `.standards/docs/verification/<cycle>.md` `56ac42dcaf03ed31`
  - implementation review `.standards/docs/reviews/<cycle>/implementation.md`
    `f24f7d0b1d35272c`
  - context `.standards/CONTEXT.md` `0e940ffe605aecff`
  - final-deliverable review
    `.standards/docs/reviews/<cycle>/final-deliverable.md` `294cee3d56a86f8a`
    (`COMPLETE`, seventh pass). It was `b77b382d9f34d42c` from the sixth rerun
    to the end of the eleventh rework.
  - synchronization record `.standards/docs/synchronization/<cycle>.md`
    `214a218672851ea3` (`IN_PROGRESS`,
    `.standards/docs/synchronization/<cycle>.md#D-001` still open, its
    2026-11-30 note routing this rework). It was `f058118259c689fa` through the
    eleventh rework.
- Behavior sources read for the twelfth rework, unchanged since the fifth rerun:
  `src/pydelity/extracting/prompts.py` `df861836dd8094d3` (`_LABELS_HEADING`,
  `_labels`, which sends each label's role, kinds and description, and both
  prompts, which put `_RULES` before the labels) and
  `src/pydelity/surveying/schemas.py` `6ece5e586653be70` (`ItemRole.ARTIFACT`,
  `Label`, `Proposal.artifacts`).
- Fifth rerun's records, kept as history: started on HEAD `0883e38`, with these
  hashes unchanged through that pass:
  - scope `.standards/docs/scope/<cycle>.md` `83f6b2494421460e`
  - design `.standards/docs/specs/<cycle>.md` `bcaef8618a72118a`
  - plan `.standards/docs/development/<cycle>.md` `47aa02e052e7c726`
  - verification `.standards/docs/verification/<cycle>.md` `56ac42dcaf03ed31`
  - implementation review `.standards/docs/reviews/<cycle>/implementation.md`
    `f24f7d0b1d35272c`
  - final-deliverable review (interrupted, `IN_PROGRESS`)
    `.standards/docs/reviews/<cycle>/final-deliverable.md` `031e1199e8dbcde5`
  - context `.standards/CONTEXT.md` `0e940ffe605aecff`
- Behavior sources inspected in the fifth rerun, in `cafa54b` and at `0883e38`,
  unchanged since:
  - `src/pydelity/extracting/prompts.py`: the "Neighboring pages." paragraph and
    the one-form sentence in `_RULES`, `_images_line` (the closing line of both
    user messages), `neighbor_label`, `_turn` and `Neighbor`.
  - `extracting/llm.py` and `extracting/extraction.py`: each request gives the
    page before, the page and the page after in page order, each image after its
    label; neighbors come from the PDF, not from `pages`; they reach no
    fingerprint.
  - `costs/budget.py`: `PageRequestSize.images` (1 to 3) and
    `estimate_extraction` adding `images * image_tokens` to both agents' input.
  - `verifying/schemas.py` (`MismatchedBox`, `BreakVerdict.mismatched_boxes`,
    the `BreakFile.issues` docstring), `verifying/prompts.py` ("Boxes in two
    forms"), `verifying/validators.py` (`_box_form`, `_box_duplicates`,
    `_box_issue`, `_box_issues`, the `ids` and `duplicates` checks), `review.py`
    (`BreakIssueName`, the `ReviewIssue.details` docstring) and `report/html.py`
    (`_box_part`, the "Boxes in two forms" heading, the `two forms <n>` labels
    and the caption).
  - The earlier passes' sources still apply. Generated reference pages under
    `docs/src/content/docs/reference/` are a generation output, not edited.
- Editing boundary: README, the docs site's guides, start pages, FAQ and
  overview, and `artifacts/next_cycle_inputs.md`. No source, test, fixture,
  example, package or release config was changed.
- Collaboration, target and user style are reused from this record. User style
  `tony` (`.standards/user-styles/documenter/tony.md` `e93537bf4a93ad0c`),
  selected by the user in earlier passes and reloaded for this one. Technology
  style: Python, for the code examples in earlier passes. This pass changed no
  code example, so it loaded no technology style.
- Project references: `NONE` (`.standards/project-references/documenter/` does
  not exist).

## Documentation Work and Evidence

Audiences: users who run pydelity from the command line or Python, and, for
`artifacts/next_cycle_inputs.md`, the next cycle's roles and the user. Each
surface below was edited, saved, formatted and read back. Hashes are the final
content.

### Twelfth rework: two entries under "Pushed to later steps"

- `artifacts/next_cycle_inputs.md` `9f6277b1ca2e7559` (620 lines and 6,172
  words). AC: `AC-049`, which asks the file to hold what is pushed to later
  steps.
- New entry "Layout rules before label descriptions (page extraction, not yet
  scheduled)", placed after "Two box rules for the page prompt", as the user
  asked. It proposes a sentence for `_LABELS_HEADING` saying an item's kind
  follows the layout rules, never a label's description, with the example
  wording "An item's kind follows the rules above, never a label's
  description.". "Above" holds because both prompts put `_RULES` before the
  labels. Evidence read for it:
  - `_labels` sends each label's description with its role and kinds, in both
    page extraction prompts.
  - The surveys of `pydelity-output/caps-0.3.0-nbr` and `caps-0.3.0-nbr-verify`
    (the latest whole-CAPS runs, without and with verifiers) describe the boxes
    as "the boxed per-term requirement and assessment tables" and "the per-term
    requirement tables with their CONTENT/CONCEPTS/SKILLS and ASSESSMENT parts".
    The four earlier whole-CAPS surveys also call them tables.
  - At breaks 0065-0066, 0085-0086 and 0097-0098 of the run with verifiers, one
    page gives the box as a table and the other as a container, and each break
    records it in `mismatched_boxes`. In the run without verifiers, page indexes
    66, 86 and 98 hold no table, pages 65, 85 and 97 give the box's body as text
    items and containers, and no break records a box in two forms. The entry
    keeps the user's caution that one pair of runs can't separate this from
    run-to-run variation.
- Changed entry "A check of the survey's profile in code (the survey, not yet
  scheduled)", narrowed to the page furniture check. The label-description part
  is replaced by one sentence on why code can't check it, with the user's
  reasons. Evidence read for it:
  - `Proposal.artifacts` holds the page furniture the survey found, and
    `ItemRole.ARTIFACT` is the page furniture role.
  - `pydelity-output/caps-0.3.0-box-verify`: `proposal.artifacts` has 4 entries,
    no label has the role `artifact`, and the page files hold 140
    `no_matching_label` issues. The check would catch it.
  - `pydelity-output/real/anthropic/japan_official_gazette_2019_extra_9`:
    `proposal.artifacts` has 4 entries, no `artifact` label, and 3
    `no_matching_label` issues. The check would catch it too. In the gazette
    runs that kept a furniture label, the one `no_matching_label` issue left is
    about a field item with role body, which this check doesn't cover and the
    entry doesn't claim.
- Nothing else in the file names the description idea, and the observation on a
  missing furniture label and the **Risks** entry on the box rules still agree
  with both entries. No other line changed.

### Eleventh rework: no major error found

- `artifacts/next_cycle_inputs.md` `038750a1b068b14e`, unchanged by this pass.
  AC: `AC-049`.
- Method. Two subagents checked the whole file read-only, split this time by
  kind of claim rather than by line. One traced every claim about code behavior
  through the function bodies under `src/pydelity/` (file shapes, IDs,
  fingerprints and reuse, checks, hints, the verifier comparison and the review
  list, settings, CLI options, output modes, cost and spend, the test stand-in,
  threading, and the limits under **Risks** and **Observations left for
  later**). The other checked every claim about decisions, history and evidence
  against the brief, this cycle's records, the earlier cycles' records in
  `83743ef` and `af1b2d1`, git history, release config, KGForEdGlobal and the
  local run folders. Both were given the major-error bar and not the earlier
  passes' conclusions.
- Result. Neither found a claim that is false and would lead step 4 to a wrong
  decision, wrong code or a wrong assumption, so the file is unchanged.
- Raised by the checkers as below the bar, and left as written:
  - "The survey and page extraction were accepted on Anthropic and OpenAI runs"
    is true of 0.2.0. Page extraction's 0.3.0 changes (the neighboring pages and
    the one-form rule) ran on Anthropic only. The same section already asks the
    user which providers step 4's runs use.
  - "Spend control measures each real request, so `max_cost` still holds": the
    per-request bound in `LedgerModel._upper_bound` uses the same 4 characters a
    token and plain input rate as the estimate, so a request of mostly non-Latin
    text could in principle go slightly over. The bound prices the whole output
    allowance at the output rate, which leaves room in practice, and the same
    bullet already names both approximations.
  - A `no_content` break has no verifier judgment, so its `verification` is
    `null` with the verifier on. The file already says such a break is written
    with no request.

### Tenth rework: major errors only

- `artifacts/next_cycle_inputs.md` `038750a1b068b14e` (603 lines and 5,987
  words). AC: `AC-049`, unchanged in substance.
- Method. As in the ninth rework, two subagents each took half of the file
  (lines 1–260 and 261–603) with the evidence sources but not the earlier
  passes' conclusions, and checked it read-only. Each was told to report only
  claims that are false and would lead step 4 to a wrong decision, wrong code or
  a wrong assumption, and to leave out wording, precision and small counts.
- The one error found, confirmed here before the edit: the `repeats` bullet
  under "From page-break verification's reviews" said a wrongly named repeated
  item is dropped "with no review line when no verifier runs", which implies a
  verifier would list it. The comparison of two verdicts leaves out repeated
  items (`compare_verdicts` docstring and the module docstring in
  `verifying/validators.py`, and `_pair_differences`, which compares only the
  end, start, join, text join, cell joins and repeated header rows), and
  `review_issues` does not list the checks the verifier's verdict fails. So the
  item gets no review line either way. The bullet now says so.
- No major error in the first half. The checker confirmed the releases and
  commits, the step 4 direction and its departure from the brief, the provider
  and review-bar decisions, the hint and check rules, the output-mode rule, the
  input shapes, ID rules, reuse rules, test stand-in routing and the cost
  figures. It could not settle the W-9 page pairs from the stored text and
  judged that no decision depends on them.
- AC: `AC-049`.

### Ninth rework: two independent checks

- `artifacts/next_cycle_inputs.md` `c6d34f212cf9918e` (602 lines and 5,977
  words). AC: `AC-049`, unchanged in substance.
- Method. Two subagents, each given the file's half and the evidence sources but
  not the earlier passes' conclusions, checked every claim read-only and
  reported only what was wrong. Each finding below was then confirmed here
  against the code or record named beside it before the file changed.
- Errors fixed in the first half:
  - The brief has design points for steps 1, 2, 4, 5 and 6, and only "options to
    consider; not decided" for step 3 (`design_brief.md` heading at line 334).
    The opening now says so.
  - "The user styles for each role": `artifacts/user-styles/` holds seven roles,
    with none for Auditor or Synchronizer. "For each role" is cut.
  - The step 4 direction said the brief's "Step 4 (assembly) design points" join
    pieces in code. That section covers the outline, `section_path`, the
    consistency check, the table grid and grouping. The code joins are in the
    brief's step table under "Agreed design directions" (row 4, "Chains from
    verdicts only, text/table joins"). The line now names both. The final
    review's "The step 4 direction" carries the same attribution, which is
    Reviewer's to correct if it chooses, and no AC depends on it.
  - Hints go on the review list "unless that step's verifier passed the answer
    or its correction was kept". Page-break verification lists them unless the
    second judgment matches the kept verdict (`review_issues` in
    `verifying/validators.py`,
    `if verification is None or verification.differences`). Added.
  - Checks test consistency "against itself and the survey's profile". A verdict
    is also checked against the two page files (`check_ids`, and the scope's
    wording). Added.
  - "Page extraction sends no stored text beyond the page's repeated lines and
    form field values". Its verifier's request also quotes the stored lines a
    text difference is about (`extracting/text_layer.py` and
    `extracting/prompts.py` module docstrings). Added.
  - "Native output on OpenAI": `output_mode` in `providers/factory.py` gives
    prompted output to an OpenAI model whose profile lacks
    `supports_json_schema_output`. The rule now reads per model, with that
    fallback.
  - "A fingerprint covers only what an output is made from, so a changed input
    reruns its own outputs": a neighboring page's rotation and the provider
    image limits are inputs outside the fingerprint, as the file's own Risks and
    Observations say. The bullet now points to those.
  - The comparison form keeps only letters, marks and digits, so punctuation and
    line breaks drop out as well as spaces (`comparison_form` in
    `extracting/text_layer.py`). Fixed.
  - The W-9 sentence breaks are now labelled PDF pages, since break files use
    page indexes.
- Errors fixed in the second half:
  - Per-step settings listed "a pause after the step" as something page-break
    verification has. A run pauses only after a new survey or new page files
    (`pipeline/runner.py` module docstring), so page-break verification, the
    last step, has no pause after it. The lead-in now names page extraction
    only, and the pause bullet says page-break verification has none yet.
  - "Page extraction gives them as containers" (the CAPS requirement boxes):
    where a box starts, page extraction gives its title and heading row as a
    table, sometimes with the body (final review C65 and R-7, 36 box-start
    pages). The adapter sentence now says it builds the one-column table from
    those parts.
  - `repeats`: `_repeat_matches` accepts containment either way against whole
    printed texts (item text, list entry, joined row cells), so a word inside a
    longer line does not match, while a text contained in a longer one does. The
    bullet now says that.
  - "Single-word misreadings never reach the review list" held only for long
    lines (`_unmatched` flags a short line with most trigrams missing). It now
    says "such misreadings".
  - "Nothing beyond the checks catches … a wrong reading order": `reading_order`
    and `text_dropped` are page extraction hints, listed without verifiers. It
    now says "the checks and hints".
  - The Japanese gazette's 8 and 7 issues include its `Signature1` issue (0.2.0
    final review in `af1b2d1`), so the text differences are 6–7, and the line
    says so.
  - The field-use counts are counts of matching lines, as the record already
    said. The file now says lines.
  - The GPF math pages 57, 65, 73, 83, 94 and 50, 57, 65 are PDF pages (L7 and
    C72, where C72 gives page indexes 49, 56 and 64). Now labelled.
- Raised and kept as recorded:
  - "33 of the 70 `append_rows` verdicts … with and without the neighboring
    pages": the checker found 32 or 33 in the later run, depending on whether
    width counts spanned columns. C72 gives 33, so the line keeps it.
  - "From 8 to none … from 13 to 3": the final review's own figures (its AC
    table and C65), after it set aside one false hit of its `mismatch.py`.
  - "Nine breaks" with illustrations after a table: C24's count, which a rough
    script cannot separate from other figures.
  - Page 1 of the W-9 instructions ends with a lead-in ("…if:") to page 2's
    numbered list. The note names sentences that cross pages, and that one ends
    in a colon, so it is left out.
- Not checkable from the repository, and left as recorded: as in the eighth
  rework, plus "Server-side refusal fallbacks are off", which no code under
  `src/` names, in the notes since `c63d891`, and whether pull requests 4 and 14
  hold `83743ef` and `af1b2d1` (no network in the checker's sandbox, and the
  eighth rework found both commits locally).
- AC: `AC-049`.

### Eighth rework: every claim checked

- `artifacts/next_cycle_inputs.md` `df712640ac5f088b` (594 lines and 5,860
  words). AC: `AC-049`, unchanged in substance.
- Errors fixed:
  - The merged message limit from the seventh rework said a `box_forms_differ`
    issue can call "a table's missing ID" the container. `_box_issue` in
    `verifying/validators.py` calls the other ID "the container" when one ID is
    a table and the other is not, as when it is missing from its page. The
    bullet now says that, as the line before the seventh rework did, and opens
    "Some messages are loose", since it lists four.
  - The per-step settings entry tied effort `high` to the default model
    constant. Effort is its own setting, `advanced.<step>.effort`, default
    `high` (`config/schemas.py`), and the model constant is in
    `providers/profiles.py`.
  - "`pdf_facts.json`'s structure summary holds only counts": `StructureFacts`
    in `surveying/schemas.py` also holds flags (`tagged`, `marked`, `truncated`)
    and a quality rating. It now says "counts and flags but no tags".
  - The W-9 instructions were said to carry "a sentence from page 2 to page 3".
    Read with PyMuPDF, sentences cross pages 2–3, 4–5 and 6–7, and the note now
    names all three.
- Checked and found right, beyond the seventh rework's list:
  - Opening: tags `v0.1.0`, `v0.1.1` and `v0.2.0`, the cycle records in the
    trees of `83743ef` and `af1b2d1`, `artifacts/user-styles/`, the MIT license.
  - User decisions: the scope's retired `AC-050` and `AC-051` (Anthropic runs
    only) and its review bar, `check_retries`, what the extraction prompt sends
    (`extracting/prompts.py` module docstring), `PromptedOutput` and
    `NativeOutput` in `providers/factory.py`, `max_cost` with no default,
    `allow_over_max_cost`, `BudgetExceededError`, `--yes`/`-y`, every CLI
    option's short form (including `-V` and `-h`), the PyMuPDF issue numbers
    (from the survey cycle's notes in `c63d891`), CI's Python 3.13 and 3.14
    jobs, fixture PDFs under 500 KB (largest 386,617 bytes), the brief's
    questions 1 and 8.
  - What step 4 builds on: `PageFile` and `BreakVerdict` fields, null
    `container` and `caption_of` on an unmatched ref (`extraction.py`), item,
    entry and container ID formats, boxes in points with origin top left,
    `IssueName` and `StepName`, the four agent names, CI's check for stale
    reference pages (`ci.yml` after `just lint`), and that page-break
    verification needs a current page file for every page (guide
    `page-breaks.md`).
  - KGForEdGlobal: pydantic-ai 1.63.0 and PyMuPDF 1.26.7 in its `uv.lock`,
    `DocumentIR` on a `BaseSchema` with `extra="forbid"`, `TextUnit.language`,
    and the field-use counts, which reproduce from `kgs/` and `evals/` as
    substring line counts (223, 72, 53, 31) and whole-word line counts (38, 23,
    46, 19).
  - Risks and observations: `genai-prices`, `advanced.models`, `detail`
    `"original"`, `LedgerModel.request_stream` with no test, `asyncio.to_thread`
    in the report and the probe, `PROMPT_CHARS_PER_TOKEN = 4`, no cache-write
    pricing in `costs/budget.py`, `max_output_tokens` 32,000,
    `REPEATED_MAX_LINES = 1000`, `STRUCTURE_ELEMENT_CAP = 20_000`, no neighbor
    in `PageContext` (so not in the fingerprint), `_MATCH_DICE = 0.8`, the issue
    and check names, Dependabot's setuptools ignore, uv's `required-version`,
    Node `24.22.3`, `engines.node` equal to Astro's, and the `0.2.0` manifest.
- Not checkable from the repository, and left as recorded: the 0.2.0 cost
  figures (in the 0.2.0 notes at `0c7e5ce`, not in that cycle's records), the
  release types release-please treats as releasable (its defaults, with no
  override in `release-please-config.json`), Anthropic's 90-day upload expiry,
  and the required checks on `main`. The "unless `fill_down` is off" wording has
  been in the notes since `cb48b8d`, and the brief's settings column
  ("keep_headers_footers, fill_down: off") does not settle the default.
- AC: `AC-049`.

### Seventh rework: a second check and further cuts

- `artifacts/next_cycle_inputs.md` `f272ac818c142f7e` (593 lines and 5,844
  words, against 604 and 5,931 after the sixth rework). AC: `AC-049`, unchanged
  in substance.
- Errors fixed, each checked against the code:
  - "While a step's verifier is on, an output no verifier reviewed is made
    again" is not true of page-break verification. `_needs_verifier` in
    `verifying/verification.py` keeps the judge's verdict and runs only the
    verifier. The bullet now says so. The survey (`saved_survey` in `survey.py`)
    and page extraction (`_reusable_page` in `extraction.py`) do run again.
  - "A break's judge and verifier get the same answers" misread the stand-in
    server. They send the same request, so they take that break's answers in
    turn (`tests/fixtures/mock_providers.py`, module docstring).
  - A `newline` cell join was said to join "with a line break, as for code".
    Code is the `newline` text join. The cell join puts the later text on a new
    line (reference page `page-break-json.md`, `cell_joins`).
  - A `no_content` break is now described by its `judgment` field, since the
    verdict itself is not called `no_content`.
  - The risk that `docs/pnpm-lock.yaml` may approach the large-file hook's 500
    KB limit is removed. The file is 109,702 bytes.
- Cut or merged:
  - The record paths pattern in the opening is now "under `.standards/docs/` at
    those commits".
  - The opening's "the code and the docs site's reference pages describe what
    was built" repeated the first line of "What step 4 builds on" and is gone.
  - The release rule no longer repeats that STANDARDS is uninstalled before a
    merge, which the opening says.
  - The Arabic and Japanese misreading examples are gone, with the count kept.
  - Three page-break message limits (`joins`, `item_id` and `box_forms_differ`,
    `ProviderError`) are one bullet.
  - The `Signature1` widget observation is one sentence.
- Checked and kept as they are: every version constant (`PROMPT_VERSION` 1 in
  the three prompt modules, `PROBE_VERSION` 1, every `*_SCHEMA_VERSION` "1.0" in
  `schema_versions.py`), the step folders and their modules, Python and PyMuPDF
  bounds in `pyproject.toml`, the `onnxruntime` lock entry, the exported async
  functions and sync `load`, the CLI's `-np` and `-vf`, the
  `Config.verify_<step>` properties, the default model constants,
  `page_context`, `PdfWorker.page_image` and `crop`, `GRID = 1000`, the text
  layer's NFKC, case-folding and trigrams, the stand-in server's patterns and
  the one PDF with canned answers, `_walk_structure`, Node `24.22.3` in two
  hooks and `docs.yml`, the KGForEdGlobal source paths, and evidence up to E23
  in the brief.
- AC: `AC-049`.

### Sixth rework: the next-cycle notes checked and condensed

- `artifacts/next_cycle_inputs.md` `c3d35389c181fe00` (604 lines and 5,931
  words, against 641 and 6,414 at HEAD, before the sixth rerun added to it). AC:
  `AC-049`, which still holds: "Pushed to later steps" lists the chain join and
  the other work moved to later steps, and no step 3 entry.
- Errors fixed, each checked against the code or the records:
  - The title and opening said the file holds inputs for page-break verification
    and that two steps are built. It now holds inputs for assembly (step 4), and
    the opening lists this cycle with where its records will be. The final
    review's L4 had left this to the next cycle's start, and the user's request
    to check correctness brings it forward.
  - "Each step gets one folder ... `verifying/`, `assembling/`, ... come next":
    `verifying/` exists (`src/pydelity/verifying/`), so the list starts at
    `assembling/`. Step nouns add `page_breaks` (`StepName` in `review.py`).
  - Agents in `cost.jsonl` add `judge` (`verifying/llm.py` `JUDGE`).
  - The stand-in server does not read a page request's first text line. It
    searches for `Page index N (` (`_PAGE_LINE.search` in
    `tests/fixtures/mock_providers.py`), which matters now that neighbor labels
    come first, and it routes break requests by
    `Page break between page indexes N and`.
  - PyMuPDF calls run on `PdfWorker` in page-break verification too
    (`verifying/verification.py` imports and opens it).
  - Rate limits name `concurrent_breaks` beside `concurrent_pages`
    (`config/schemas.py`).
  - The verifier rule now says page-break verification's verifier judges again
    and code compares, where only the survey's and page extraction's verifiers
    return a correction.
  - The risk that the hint rule "was not tried on the GPF reading and math PDFs"
    is removed. 0.3.0's runs on both used it, and on GPF math the tables hold
    the grade columns' marks one per cell (final review C72: "the header
    '123456789', which the tables hold in order, one mark per cell").
  - The whole-CAPS drop from 8 and 13 to none and 3 is attributed to the
    neighboring pages and the one-form rule together, since both came in the
    same rework, and the GPF split-table counts name their two runs.
- Repetition and step 3 leftovers removed or merged:
  - Removed as settled by this cycle: "Open for step 3's Scoper and Architect",
    the step 3 bullet of the pipeline outcomes (its assembly parts, dropping
    repeated header rows and items and folding markers, moved to the assembly
    bullet), the step 3 KGForEdGlobal source, the brief's step 3 terms, the
    survey-continuation inputs and option B notes, and the answers to the
    brief's questions 3, 7, 9 and 12, which the built steps settle.
  - "What step 3 builds on" became "What step 4 builds on", with the verdict
    files beside the page files and a short "What a verdict holds" from
    `BreakFile` and `BreakVerdict` (reference page `page-break-json.md`).
  - The step 4 direction is stated once in "User decisions" and once in the
    chain-join entry. The pointers to it from "Risks" and four observations are
    gone.
  - Merged: the four per-step settings entries into one; the version rule, the
    "new output folders or `--overwrite`" line and the "Raising internal
    versions again" entry into the backwards-compatibility rule; PyMuPDF's hang
    fixes into the PyMuPDF rule; the two page furniture label observations; the
    three header-row observations under one lead; the two GPF math
    column-and-figure observations; the two lists of page-break check limits;
    the box issue wording note into the `item_id` note; and the pre-survey
    estimate note into the estimate risk. The assembly items (`repeat`,
    `newline`, `no_content`, differing verdicts, pages that do not follow each
    other, "continued on the next page" notes) are one "Applying the verdicts"
    entry.
  - Dropped as detail no later step needs: sign-off dates, the `git show`
    example, the 2026-11-20 per-page costs, the survey verifier's output-token
    range, the list of KGForEdGlobal parts page extraction did not port, and the
    Japanese gazette test note.
- Kept as they were, apart from wording: the design rules, platform and release
  rules, constraints and non-goals, the other risks, the observations from page
  extraction's and the verifier cycle's reviews, the loose ends, and the
  not-yet-scheduled entries.
- AC: `AC-049`.

### Sixth rerun: the step 4 direction

- `artifacts/next_cycle_inputs.md` (`46f85f202d76abc7` after that pass, final
  content in the sixth rework above), answering the finding's three items:
  - "User decisions that apply to later steps" gains an "Assembly (step 4)"
    group with the direction: one model call per chain of pieces the verdicts
    join, checked by code; no pass extracts pages again before assembly, a box
    in two forms included; 0.3.0 ships as it stands; and the departure from the
    brief's "Step 4 (assembly) design points", which step 4's Scoper and
    Architect revise.
  - "Pushed to later steps": "Joining each chain of pieces with one model call
    (assembly, step 4)" replaces "Extracting a box's pages again (before
    assembly, step 4)". It names the four jobs (tables of different widths, a
    header row printed again, a box from `mismatched_boxes`, figures after a
    table), the code checks on each answer, and that a failing chain goes on
    assembly's review list and stays split. It says it replaces the dropped
    pass.
  - "Risks": the neighbors' cost bullet now gives the measured cost (69% more on
    the whole CAPS PDF without verifiers, 86% with them, 39% on the five PDFs of
    the acceptance runs) against the design's estimate, in place of "about 60%
    ... The first real runs with them report the actual cost". The box rule
    bullet adds that assembly's chain join joins a box a verdict records and a
    box no verdict records stays in two parts.
  - "Observations left for later", "From the user's real runs": the final
    review's L17 (the survey's verifier dropping the page furniture label in one
    whole-CAPS run, 140 `no_matching_label` issues, kept in a later run), and
    L19's three run observations (the 3 breaks with a box in two forms with
    verifiers and none without, the CAPS excerpt 0000-0001 header row counted as
    0, and GPF math page index 32 losing its six illustrations with nothing to
    note it). The GPF math entry points to the chain join and adds the later
    run's counts (three split tables, the same 33 width mismatches). L19's cost
    item is under "Risks" above.
  - "Pushed to later steps" also gains, as not yet scheduled, the two ideas the
    final review records from the same discussion: a check of the survey's
    profile in code, and a stage that fixes review issues after each step.
  - The finding's non-blocking notes: "Acceptance and reviews" now says the
    survey and page extraction were accepted on Anthropic and OpenAI runs and
    page-break verification on Anthropic runs only, that step 3's reviews kept
    the major-issues bar, and asks the user about both for step 4. The title
    still says the file holds inputs for step 3. The final review's L4 leaves
    it, with "What step 3 builds on" and "Open for step 3's Scoper and
    Architect", to the next cycle's start, and retitling alone would leave those
    sections mismatched.
  - AC: `AC-049`.
- User docs, checked and left unchanged. The docs site and README describe a box
  in two forms as recorded and listed, and name no repair pass or step 4 plan
  (`grep -rn -i -E "repair|extract.{0,20}again|two forms|later step"` over
  `README.md` and `docs/src/content/docs` outside `reference/`). Every guide,
  start page, FAQ, README and `astro.config.mjs` hash listed below for the fifth
  rerun matches the current file, rechecked in this pass. Their evidence still
  applies, since no behavior, code example, setting or output changed after it.

### Fifth rerun: neighboring pages, one form per box, and boxes in two forms

- `guides/page-extraction.md` `414470215731519c`:
  - "What you get": after the boxed one-column rule, a box or table that runs
    across pages gets the same form on every page, decided by how its body runs,
    not by a heading row at its top. Each request shows the page before and the
    page after to help. Page-break verification records a box that continues,
    and lists the break when the two pages still give it different forms, with a
    link to the page-break guide. ACs: `AC-072`, `AC-074`.
  - "How a page is read", steps 1, 2 and 4: the page and its neighbors are drawn
    and turned upright, each by its own rotation; the request gives them in page
    order, with a short text naming each; the first and last pages have one
    neighbor and a one-page PDF none; neighbors are shown even when `pages`
    doesn't select them; they are context only and the answer holds only the
    page's own content; the verifier gets the same images. ACs: `AC-071`,
    `AC-074`.
- `guides/models-and-providers.md` `e410d4a56a74547b`: "What is sent to the
  provider" adds the neighbors' images, each named as context only, to page
  extraction's request, and the PDF-limits paragraph says up to three page
  images per request in place of "one page image at a time". This answers the
  implementation review's note on line 142. ACs: `AC-071`, `AC-074`.
- `guides/page-breaks.md` `422eebf82b899274`:
  - "What you get": `mismatched_boxes`, the table's item ID and the container's
    ID, and that no piece joins its content (`AC-069`).
  - "How a verdict is checked": the `ids` check's box condition and the
    `duplicates` check's table-or-container condition (`AC-069`).
  - New section "A box in two forms": why a box can still come out in two forms,
    what the model records, that the model decides whether the two are one box,
    that a container on both pages goes in `containers` and a box in two forms
    alone doesn't make `continues` true, the `box_forms_differ` listing from
    both verdicts whatever the checks, hint and comparison found, that it never
    sends a verdict back or fails a break, the report card, and that a box
    neither verdict records is not listed (design **Risks and Follow-up**). ACs:
    `AC-069`, `AC-070`, `AC-074`.
  - "Judge each break twice": boxes in two forms are not compared and are listed
    from both verdicts instead (`AC-070`).
- `guides/outputs.md` `9ba7aaa81f9fc607`: the report paragraph adds each box in
  two forms' table and container and the card's list; the verdict file's
  `verdict` names `mismatched_boxes`; the review list gains a "Boxes in two
  forms" paragraph with `details.earlier`, `details.later`, `details.verdict`
  and `item_id`. ACs: `AC-069`, `AC-070`, `AC-074`.
- `guides/verifiers.md` `47452f1fd5543b7d`: page extraction's verifier gets the
  neighbors' images; the page-break table gains the `box_forms_differ` row,
  listed in every column, with a line that it is listed whichever verdict
  records it; the quoted estimates are now `about $0.27, at most $4.94` for
  extraction, `about $0.54, at most $10.66` with its verifier, and
  `about $0.29, at most $4.99` for page-break verification with its verifier
  (check 4). ACs: `AC-070`, `AC-071`, `AC-073`, `AC-048`.
- `guides/costs.md` `32a4cbd807c7c2b0` and `start/first-survey.md`
  `98398b4854229874`: the quoted extraction estimate line is now
  `about $0.27, at most $4.94`, and the costs guide says page extraction's
  estimate counts each page's image and its neighbors' images. ACs: `AC-073`,
  `AC-048`.
- `faq.md` `7718eca6725f2d5d`: "What does pydelity send to the provider?" adds
  the neighbors' images for context, and "How much does a run cost?" says each
  page request carries up to three page images. ACs: `AC-071`, `AC-048`.
- `artifacts/next_cycle_inputs.md` (`52606ab0676af0cd` after the fifth rerun,
  final content in the sixth rerun above):
  - "Risks": the boxed-rule bullet now covers both rules, the neighbors, that
    `box_forms_differ` lists a box only when a verdict records it, copying from
    a neighbor, and that a neighbor's rotation is not in a page's fingerprint. A
    new bullet gives the neighbors' cost from the design (about 60% without the
    verifier, three quarters with it).
  - "Observations left for later": the implementation review's L17 (a box issue
    calls a missing ID "the container") and L18 (the pre-survey allowance on a
    large profile).
  - "Pushed to later steps": "Extracting a box's pages again (before assembly,
    step 4)", the repair pass the scope's non-goals then sent here. This
    answered the implementation review's note. The sixth rerun replaced it.
  - AC: `AC-049`.
- Checked and left unchanged:
  - `README.md` `619edeafa74b140c` and `index.md` `df6c9af2751bcb2b`: they name
    page extraction's output and the verifiers, with no image count, join value
    or box handling.
  - `guides/reruns.md`: the page file reuse list is right as it stands, since
    neighbors are in no fingerprint. Saved page files made before the change are
    reused, and no doc gives migration notes (user style).
  - `guides/python.md` `5d1abd060c15a670`, `guides/command-line.md`
    `4157ba376a838dd8`: their examples read `continues`, `reason`, `pieces` and
    review issues, all unchanged, and build no `BreakVerdict`.
  - `guides/page-breaks.md` and `guides/costs.md` page-break estimate without
    the verifier (`about $0.14, at most $2.49`) and the survey estimates: the
    same in this pass's runs (check 4).

### Fourth rerun: new-line cell joins, page-index hints and boxed layouts

- `guides/page-breaks.md` (final content above), "What you get": `cell_joins` as
  a sub-list with `newline` and `repeat`; "How a break is judged": the hints
  heading's page indexes and the new-line cell cue. ACs: `AC-065`, `AC-066`,
  `AC-067`.
- `guides/page-extraction.md` (final content above): the boxed one-column rule.
  AC: `AC-068`.
- `guides/verifiers.md` (final content above): page extraction's verifier checks
  the table-versus-container mistake both ways. AC: `AC-068`.
- `artifacts/next_cycle_inputs.md` (final content above): KGForEdGlobal
  compatibility for CAPS's boxes, the boxed-rule risk, and "Keeping a `newline`
  cell's line break". AC: `AC-049`.

### Third rerun: the finished-row cue

- `guides/page-breaks.md` (final content above), "How a break is judged": a row
  ending with blank space after it is finished, so rows are appended. AC:
  `AC-064`.

### Second rerun: the paragraph-end cue and the re-review's limits

- `guides/page-breaks.md` (final content above): the paragraph-end cue. AC:
  `AC-063`.
- `guides/verifiers.md` (final content above): prompt caching in "What a
  verifier costs" (L6). ACs: `AC-048`, `AC-060`.
- `guides/outputs.md` (final content above): `details.cell` (L5). AC: `AC-059`.
- `artifacts/next_cycle_inputs.md` (final content above): the three GPF math
  page-file shapes (L7). AC: `AC-049`.

### First rerun: the second judgment and verdict format additions

- `guides/page-breaks.md`, `guides/verifiers.md`, `guides/outputs.md`,
  `guides/command-line.md`, `guides/python.md`,
  `guides/models-and-providers.md`, `guides/costs.md`, `guides/reruns.md`
  `a0eeead892da56a2`, `faq.md`, `index.md`, `README.md`, `start/first-survey.md`
  and `artifacts/next_cycle_inputs.md`: the second judgment and its comparison,
  `new_entry` from a text item, `repeat` cells, the unfinished-text rule, the
  narrower `start_markers` hint, retrying only the verifier, estimates and
  failures. ACs: `AC-044`, `AC-046`, `AC-048`, `AC-049`, `AC-052` to `AC-060`.

### Surfaces checked and left unchanged

- `guides/configuration.md` `af45581b53f307cd`: no setting changed.
- `contributing/development.md` `0e6c96c3cbc10e21`: the smoke test and test
  commands are unchanged.
- `docs/astro.config.mjs` `be3ee3c7729d01e9`: no new page, so the sidebar and
  description stay. The new "A box in two forms" is a section of an existing
  page.

### Reference pages

Developer regenerated `page-break-checks.md`, `page-break-json.md`,
`page-json.md`, `pdf-survey-json.md` and `run-json.md` for `mismatched_boxes`
and `box_forms_differ` (DEV-022), and Tester regenerated all 13 pages on
`cafa54b` with no change. This pass regenerated them again and they match the
committed pages byte for byte, with no git change: `page-break-json`
`e43a1e9dfcf26ff5`, `page-break-checks` `dc8117027c547532`, `run-json`
`e924d5f1ed0a345d`, `page-json` `cdad3bf35f87f822`, `pdf-survey-json`
`d32aefbe067efb72`. The pages hold no prompt text, so the neighboring pages
paragraph and the one-form rule do not appear there. AC: `AC-047`.

### Every current AC, by where the docs cover it

These ACs belong to other owners. The docs describe the behavior they set, as
the verification report and the stand-in runs show it, without restating the
criteria.

- Running the step in the pipeline: `AC-001`, `AC-002`, `AC-003`, `AC-004`,
  `AC-005`, `AC-006`, `AC-007`, `AC-008`, `AC-009`, `AC-010`. Unchanged by the
  reworks. Covered in `guides/page-breaks.md` ("Check the page files first",
  "Every page needs a page file"), `guides/command-line.md`, `guides/python.md`,
  `guides/outputs.md` and `start/first-survey.md`.
- Judging each break: `AC-011`, `AC-012`, `AC-013`, `AC-014`, `AC-015`,
  `AC-016`, `AC-017`, `AC-018`, `AC-019`, `AC-020`, `AC-021`, `AC-022`,
  `AC-052`, `AC-053`, `AC-054`, `AC-063`, `AC-064`, `AC-065`, `AC-066`,
  `AC-069`. Covered in `guides/page-breaks.md` ("What you get", "How a break is
  judged", "A box in two forms"), `guides/models-and-providers.md` and
  `guides/outputs.md` ("Verdict files").
- Checking every verdict: `AC-023`, `AC-024`, `AC-027`, `AC-028`, `AC-031`,
  `AC-055`, `AC-056`, `AC-057`, `AC-058`, `AC-059`, `AC-067`, `AC-070`. Covered
  in `guides/page-breaks.md` ("How a break is judged", "How a verdict is
  checked", "A box in two forms", "Judge each break twice"),
  `guides/verifiers.md`, `guides/outputs.md`, `guides/python.md` and
  `guides/command-line.md`.
- Paying for, resuming and stopping the step: `AC-032`, `AC-033`, `AC-034`,
  `AC-035`, `AC-037`, `AC-038`, `AC-039`, `AC-060`. Covered in
  `guides/costs.md`, `guides/reruns.md`, `guides/verifiers.md`,
  `guides/models-and-providers.md` and `guides/page-breaks.md` ("Breaks run at
  the same time").
- Release and docs: `AC-044` (README), `AC-046` and `AC-048` (every guide and
  example above), `AC-047` (regeneration), `AC-049` (next cycle inputs),
  `AC-074` (the fifth rerun's surfaces above).
- Page extraction's box forms and neighboring pages: `AC-068`, `AC-071`,
  `AC-072`, `AC-073`. Covered in `guides/page-extraction.md` ("What you get",
  "How a page is read"), `guides/models-and-providers.md`,
  `guides/verifiers.md`, `guides/costs.md` and `faq.md`.

### No documentation change needed

- `AC-040`, `AC-041` and `AC-042`: tests and CI, owned by Tester and CI. The
  contributing page already describes how to run them.
- `AC-043`, `AC-045`: the wheel check and release setup. The release docs
  (`contributing/releases.md`) need no change for 0.3.0.
- `AC-061`, `AC-062`: the user's real runs, not documentation.
- Retired IDs, kept as history and not documented: `AC-025` (now `AC-055`),
  `AC-026` (`AC-056`), `AC-029` (`AC-057`, `AC-058`), `AC-030` (`AC-059`),
  `AC-036` (`AC-060`), `AC-050` (`AC-061`), `AC-051` (`AC-062`). No doc names an
  AC ID.

## Checks and Applicability

### Twelfth rework

All commands ran from the repository root on macOS on 2026-11-30, against HEAD
`59f5027` plus this pass's unstaged changes.

1. `node .standards/bin/check.mjs` at entry: "STANDARDS check passed.", exit 0.
2. Claims. Read here, not by subagents: the code named under **Assessed Inputs
   and Boundary**, and the run folders' `pdf_survey.json` and page files through
   short read-only Python and `grep` scripts, with the results stated under
   "Twelfth rework" above. Every `no_matching_label` issue appears twice in a
   page file, as its `check` and in its `message`, so the 280 matches in
   `caps-0.3.0-box-verify` are 140 issues.
3. `node scripts/format_markdown.mjs artifacts/next_cycle_inputs.md` left the
   file as written (`9f6277b1ca2e7559`). The same script formatted this record
   and `STATE.md`, and its own check run passed.
   `markdownlint-cli2 "**/*.md" "#node_modules" "#docs/node_modules"`: 244
   files, 0 issues, exit 0.
4. `node .standards/bin/check.mjs` after this record was completed and the state
   moved to `REVIEWING_FINAL`: "STANDARDS check passed.", exit 0. The input
   hashes listed above were taken again at that point and all match, with the
   notes at `9f6277b1ca2e7559`.

### Eleventh rework

All commands ran from the repository root on macOS on 2026-11-30, against HEAD
`3c1d536` plus the sixth rerun's and the five reworks' changes, all unstaged.

1. `node .standards/bin/check.mjs` at entry: "STANDARDS check passed.", exit 0.
   `artifacts/next_cycle_inputs.md` was at `038750a1b068b14e`, as the tenth
   rework left it.
2. Claims. The two read-only subagent checks described under "Eleventh rework"
   above. The one below-bar point that touched code was read here in
   `providers/ledger_model.py` (`_input_tokens`, `_upper_bound`).
3. No edit to `artifacts/next_cycle_inputs.md`, so no format or lint rerun was
   needed for it. This record was formatted with
   `node scripts/format_markdown.mjs` and linted with `markdownlint-cli2`, see
   the result below.
4. `node .standards/bin/check.mjs` after this record was completed and the state
   moved to `REVIEWING_FINAL`: "STANDARDS check passed.", exit 0. The input
   hashes listed above were taken again at that point and all match, with the
   notes still at `038750a1b068b14e`.

### Tenth rework

All commands ran from the repository root on macOS on 2026-11-30, against HEAD
`3c1d536` plus the sixth rerun's and the five reworks' changes, all unstaged.

1. `node .standards/bin/check.mjs` at entry: "STANDARDS check passed.", exit 0.
   `artifacts/next_cycle_inputs.md` was at `c6d34f212cf9918e`, as the ninth
   rework left it.
2. Claims. Two read-only subagents checked lines 1–260 and 261–603 against the
   code, tests, config, the brief, this cycle's records, the earlier cycles'
   records in `83743ef` and `af1b2d1`, the local real-run folders and
   KGForEdGlobal, reporting major errors only. The one finding was confirmed
   with `sed` on `verifying/validators.py` before the edit.
3. Formatting. `node scripts/format_markdown.mjs` from the cached prek hook env:
   "1 file(s) formatted", then "STANDARDS check passed.", exit 0.
4. Lint. `markdownlint-cli2` v0.24.1: 244 files, 0 issues, exit 0.
5. Unchanged surfaces. Only `artifacts/next_cycle_inputs.md` changed outside
   `.standards/`, so the sixth rerun's check 6 still applies.
6. `node .standards/bin/check.mjs` after this record was completed and the state
   moved to `REVIEWING_FINAL`: "STANDARDS check passed.", exit 0. The input
   hashes listed above were taken again at that point and all match, with the
   notes at `038750a1b068b14e`.

### Ninth rework

All commands ran from the repository root on macOS on 2026-11-29, against HEAD
`3c1d536` plus the sixth rerun's and the four reworks' changes, all unstaged.

1. `node .standards/bin/check.mjs` at entry: "STANDARDS check passed.", exit 0.
   Every input hash listed above matched before any edit.
2. Claims. Two read-only subagents checked lines 1–262 and 264–594 against the
   code, tests, config, the brief, this cycle's records, the earlier cycles'
   records in `83743ef` and `af1b2d1`, the local real-run folders and
   KGForEdGlobal. Each finding listed under "Ninth rework" above was confirmed
   with `sed` and `grep` on the named file before the edit.
3. Formatting. `node scripts/format_markdown.mjs` from the cached prek hook env:
   "1 file(s) formatted" (`artifacts/next_cycle_inputs.md`), then "STANDARDS
   check passed.", exit 0.
4. Lint. `markdownlint-cli2` v0.24.1: 244 files, 0 issues, exit 0.
5. Style. The same scan as the seventh rework, with the same kept hits only.
6. Unchanged surfaces. Only `artifacts/next_cycle_inputs.md` changed outside
   `.standards/`, so the sixth rerun's check 6 still applies.
7. `node .standards/bin/check.mjs` after this record was completed and the state
   moved to `REVIEWING_FINAL`: "STANDARDS check passed.", exit 0. The input
   hashes listed above were taken again at that point and all match, with the
   notes at `c6d34f212cf9918e`.

### Eighth rework

All commands ran from the repository root on macOS on 2026-11-29, against HEAD
`3c1d536` plus the sixth rerun's and the three reworks' changes, all unstaged.

1. `node .standards/bin/check.mjs` at entry: "STANDARDS check passed.", exit 0.
2. Claims. `grep`, `sed`, `stat` and `git grep` against the files and commits
   named under "Eighth rework" above. The W-9 page text was read with the
   project's `.venv` Python and PyMuPDF, and the KGForEdGlobal counts with a
   short Python script over `backend/src/kgfeg/kgs` and `evals`, read-only.
3. Formatting. `node scripts/format_markdown.mjs` from the cached prek hook env:
   "1 file(s) formatted" (`artifacts/next_cycle_inputs.md`), then "STANDARDS
   check passed.", exit 0.
4. Lint. `markdownlint-cli2` v0.24.1: 0 issues, exit 0.
5. Style. The same scan as the seventh rework, with the same kept hits only.
6. Unchanged surfaces. Only `artifacts/next_cycle_inputs.md` changed outside
   `.standards/`, so the sixth rerun's check 6 still applies.
7. `node .standards/bin/check.mjs` after this record was completed and the state
   moved to `REVIEWING_FINAL`: "STANDARDS check passed.", exit 0. The input
   hashes listed above were taken again at that point and all match, with the
   notes at `df712640ac5f088b`.

### Seventh rework

All commands ran from the repository root on macOS on 2026-11-29, against HEAD
`3c1d536` plus the sixth rerun's, the sixth rework's and this pass's changes,
all unstaged.

1. `node .standards/bin/check.mjs` at entry: "STANDARDS check passed.", exit 0.
2. Claims. `grep`, `sed` and `stat` against the files named under "Seventh
   rework" above. The four errors listed there were the only ones found.
3. Formatting. `node scripts/format_markdown.mjs` from the cached prek hook env,
   as before: "1 file(s) formatted" (`artifacts/next_cycle_inputs.md`), then
   "STANDARDS check passed.", exit 0.
4. Lint. `markdownlint-cli2` v0.24.1: 244 files, 0 issues, exit 0.
5. Style. Scanned for semicolons and the filler words "exactly", "simply",
   "just" and "ever". The hits are the same kept lines as in the sixth rework:
   `just` twice as the command runner, "exactly once" as a count, and the
   semicolons that separate the non-goals.
6. Unchanged surfaces. Only `artifacts/next_cycle_inputs.md` changed outside
   `.standards/`, so the sixth rerun's check 6 still applies.
7. `node .standards/bin/check.mjs` after this record was completed and the state
   moved to `REVIEWING_FINAL`: "STANDARDS check passed.", exit 0. The input
   hashes listed above were taken again at that point and all match, with the
   notes at `f272ac818c142f7e`.

### Sixth rework

All commands ran from the repository root on macOS on 2026-11-29, against HEAD
`3c1d536` plus the sixth rerun's and this pass's changes, all unstaged.

1. Claims. Each claim the rewrite keeps or changes about the code was read
   against the source named beside it under "Sixth rework" above: `StepName`,
   the agent names, `concurrent_breaks`, `PdfWorker` in `verifying/`, the
   stand-in server's routing patterns, `BreakFile` and `BreakVerdict`, and
   `PROMPT_VERSION`. Run figures were checked against the final review (C54, C64
   to C66, C72), as in the sixth rerun's check 4.
2. Formatting. `node scripts/format_markdown.mjs` from the cached prek hook env,
   as in the sixth rerun. It reflowed `artifacts/next_cycle_inputs.md` and then
   ran `check.mjs`: "STANDARDS check passed.", exit 0. The notes' hash
   `c3d35389c181fe00` was taken after the last run and again after this record
   was completed.
3. Lint. `markdownlint-cli2` v0.24.1 from the cached hook env: 0 issues, exit 0.
4. Saved content. The rewritten file was read in full after formatting, and
   `git diff HEAD -- artifacts/next_cycle_inputs.md` was read to confirm that
   every removed line is either restated once elsewhere, settled by this cycle,
   or named under "Dropped as detail" above.
5. Style. The file was scanned for semicolons, British spellings and the filler
   words "exactly", "simply", "just" and "ever". The only hits are lines this
   pass kept as they were: `just` twice as the name of the command runner, one
   "exactly once" that states a count, and the semicolons that separate the
   non-goals.
6. Unchanged surfaces. No file under `docs/`, `src/`, `scripts/`, `tests/` or
   `examples/` changed, and `README.md` is unchanged, so the sixth rerun's check
   6 still applies.
7. `node .standards/bin/check.mjs` after this record was completed and the state
   moved to `REVIEWING_FINAL`: "STANDARDS check passed.", exit 0. The input
   hashes listed above were taken again at that point and all match, with the
   notes at `c3d35389c181fe00`.

### Sixth rerun

All commands ran from the repository root on macOS on 2026-11-29, against HEAD
`3c1d536` plus this pass's one change.

1. `node .standards/bin/check.mjs` at entry: "STANDARDS check passed.", exit 0.
2. Formatting. `node scripts/format_markdown.mjs` with Prettier 3.10.1 and Node
   24.22.3 from the cached prek hook envs
   (`PATH=~/.cache/prek/hooks/node-pej5…/bin:~/.cache/prek/tools/node/24.22.3-Krypton/bin:$PATH`),
   as in the fifth rerun. Two runs, each "1 file(s) formatted"
   (`artifacts/next_cycle_inputs.md`), each followed by "STANDARDS check
   passed.", exit 0. The hash above was taken after the second run. Later runs
   after this record's edits formatted only this record, and the notes' hash
   stayed `46f85f202d76abc7`.
3. Lint. `markdownlint-cli2` v0.24.1 from the cached hook env: 244 files, 0
   issues, exit 0, after each formatting run.
4. Saved content. `git diff artifacts/next_cycle_inputs.md` read in full after
   formatting. Every run figure was checked against the final review: C66 for
   the costs, C65 for the 8-to-none and 13-to-3 counts and the three breaks, C64
   for CAPS excerpt 0000-0001, C54 for L17's 140 issues, and C72 for the GPF
   math counts. GPF math page index 32 was checked in the two page files named
   above (0 figures against 6). The GPF math pages named for split tables (50,
   57 and 65) are page indexes 49, 56 and 64 plus one, matching the entry's use
   of PDF page numbers.
5. Style. The added lines (`git diff -U0`) were scanned for semicolons, British
   spellings and the filler words "exactly", "simply" and "ever". One hit, "kept
   exactly", was reworded to "kept word for word". The added paragraphs were
   read against the `tony` style. Colons only open lists. Step numbers, dates
   and "the user" notes are kept, since the file numbers steps and dates
   decisions throughout and ships nowhere.
6. Unchanged surfaces. `shasum -a 256` of every guide, start page, FAQ,
   `README.md`, `index.md` and `docs/astro.config.mjs` listed for the fifth
   rerun: all equal to that pass's hashes. No docs build, link check, reference
   regeneration, estimate run or example run was repeated, because no file under
   `docs/`, `src/`, `scripts/` or `examples/` changed after the fifth rerun's
   runs of them, and `artifacts/` is not part of the docs site.
7. `node .standards/bin/check.mjs` after this record was completed and the state
   moved to `REVIEWING_FINAL`. The first run found one problem in this record, a
   finding ID written without its record's path, fixed by naming the path. The
   next run: "STANDARDS check passed.", exit 0. The input hashes listed above
   were taken again at that point and all match.

### Fifth rerun

All commands ran from the repository root on macOS with the project's `.venv`
unless noted. Every check below was run in that pass against HEAD `0883e38` plus
that pass's edits.

1. Formatting. `node scripts/format_markdown.mjs` with Prettier 3.10.1, the
   version `.pre-commit-config.yaml` pins, from the cached prek hook env
   (`PATH=<prek node-pej5…>/bin:<prek node 24.22.3>/bin:$PATH`), since the
   sandbox blocks `prek exec` from writing its log. It formatted the changed
   files and then ran `check.mjs`, whose only problems (exit 1) were this
   record's missing `AC-069` to `AC-074`, fixed here (check 8). A second run,
   after the last wording edits and the first draft of this record, reflowed
   this record, `next_cycle_inputs.md` and `guides/page-breaks.md`, and its
   `check.mjs` passed (exit 0). The hashes above were taken after that run. A
   third run after the final record edits changed no deliverable. `git status`
   showed no change under `docs/src/content/docs/reference/`.
2. Lint. `markdownlint-cli2` v0.24.1 from the cached hook env: 243 files, 0
   issues, exit 0.
3. Build. `pnpm run build` in `docs/`: 32 pages built, exit 0.
   `pnpm run check-links`: local links and fragments in 32 pages checked, none
   broken, exit 0 (its "failed to copy trust settings of system certificate"
   lines are sandbox noise). The built pages hold the new text:
   `guides/page-breaks/index.html` has the `a-box-in-two-forms` anchor,
   `mismatched_boxes` and `box_forms_differ`; `guides/page-extraction/` has
   "neighboring page" and the link to that section; `guides/outputs/` and
   `guides/verifiers/` have `box_forms_differ`; `guides/models-and-providers/`
   has "up to three page images".
4. Estimates and CLI runs. `<scratchpad>/estimates.py` (not kept) started
   `MockProviders` with the fixture survey, page and break answers for
   `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf` (2 pages, so each page
   request carries 2 images), and ran `.venv/bin/pydelity` three times per
   output folder with the pause on: once with the verifiers off, and once with a
   config file setting `advanced.extraction.verify` and
   `advanced.page_breaks.verify` to `true`. The editable install links to `src/`
   (checked by `readlink` and by finding the new rule and field in the linked
   files). Every run exited 0. Estimate lines:
   - verifiers off: survey about $0.24, at most $2.53; extraction about $0.27,
     at most $4.94 (was $0.23 and $4.82); page breaks about $0.14, at most $2.49
     (1 break, up to 3 requests), unchanged.
   - verifiers on: extraction with its verifier about $0.54, at most $10.66 (was
     $0.46 and $10.42, up to 12 requests); page breaks with its verifier about
     $0.29, at most $4.99 (was $0.28 and $4.98, up to 6 requests), from the
     boxes rule and the `mismatched_boxes` field.

   The docs now quote these figures. The survey-with-verifier estimate
   (`at most $5.46`) was not rerun, because no survey verdict fixture exists for
   the stand-in. The survey's prompt and estimate code did not change in this
   rework, so the earlier passes' figure still applies.

5. Python examples. Not rerun. The `averify_breaks` example in
   `guides/python.md` and the functions it calls keep their signatures in
   `9176e86..0883e38`. The example reads no `mismatched_boxes` and builds no
   verdict. The second rerun's in-process run of the example against
   `MockProviders` still applies, and check 4 ran the full CLI flow on the
   current code.
6. Reference pages. `.venv/bin/python scripts/generate_reference_docs.py` (the
   `just docs-reference` recipe runs the same script through `uv run --locked`):
   "Wrote 13 reference pages", then the formatter. `git status` showed no change
   under `docs/src/content/docs/reference/`.
7. Style. The 175 added lines (`git diff -U0`) were scanned for semicolons in
   prose, colons that set up a reveal, British spellings, filler words, and
   process references (step numbers, AC or DEV IDs). The only hits are colons
   that open a list, the quoted estimate log lines, and "step 4" in
   `artifacts/next_cycle_inputs.md`, a workflow note that numbers steps
   throughout. The added paragraphs were read in full against the `tony` style,
   and two sentences were reworded so the one-form rule reads as an instruction
   to the model, not a guarantee.
8. `node .standards/bin/check.mjs`, after this record was completed and the
   state moved to `REVIEWING_FINAL` with frame 2 popped: "STANDARDS check
   passed.", exit 0. No problem in this record or any other file.

Limits:

- The stand-in providers return fixture answers and made-up costs. The estimate
  quotes use real prices and the fixture PDF, not a real model call.
- These checks show the docs match the code and its prompt text. Whether real
  models give each box one form, record the boxes that still differ, and leave
  other tables as they were is `AC-061` and `AC-062`.

## Discrepancies, Dependencies, and Remaining Work

`NONE` for documentation. No `DOC-NNN` entry is open. Dependencies outside this
role, none of which blocks this gate:

- Final review reruns on the twelfth rework's change to
  `artifacts/next_cycle_inputs.md`, which its seventh pass read at
  `038750a1b068b14e` (C75) for `AC-049`. Its "The step 4 direction" still words
  the survey self-check the old way. That report is Reviewer's, and this record
  doesn't change it. Then frame 1 returns to synchronization, which reconciles
  the changed file and the review and rechecks
  `.standards/docs/synchronization/build-step-3-page-break-verification-of-20261122T170208Z-00fe2896.md#D-001`.
  The finding stays open in the synchronization record for Synchronizer to
  close.
- `AC-042` passed on pull request 20 at `63272a8` (final review C59), and HEAD's
  content outside `.standards/` and `artifacts/` still equals it. `AC-045` (the
  0.3.0 release pull request) happens after merge, as the scope says.
- `AC-061` and `AC-062` are closed by the user's acceptance of the runs (final
  review G-2).
- The final review's L4 (the title of `next_cycle_inputs.md`) is done in the
  sixth rework, which the user's request for correctness brought forward. L18
  (two loose phrases in `outputs.md` and `page-breaks.md`) is a limitation the
  final review leaves to a later docs pass and no AC requires, so this pass,
  which the frame scopes to `next_cycle_inputs.md`, leaves it.

## Resume and Conclusion

- Next: this pass owns frame 1, whose `ResumeAt` is `SYNCHRONIZING`. The gate
  passes. The final review's seventh pass relied on the file this pass changed,
  so final review must rerun before synchronization. Frame 1 keeps
  `RerunThrough: REVIEWING_FINAL`, and the cycle moves forward to
  `REVIEWING_FINAL` (kind `FINAL_DELIVERABLE`). Final review is the boundary.
  When it passes, it pops frame 1 and resumes `SYNCHRONIZING`. On a further
  rework, compare the hashes above with the current files first.
- Sixth to eleventh reworks, kept as history: each owned an earlier frame 2,
  popped it and resumed `REVIEWING_FINAL`, and the next rework came before any
  review ran, until final review's seventh pass passed after the eleventh.
- Sixth rerun, kept as history: it ran inside frame 1 and took the forward
  handoff to `REVIEWING_FINAL`. The user's sixth rework came before any review
  ran.
- Fifth rerun, kept as history: frame 2's boundary was `DOCUMENTING`, so that
  gate popped frame 2 and resumed `REVIEWING_FINAL`.
- Blocking question: `NONE`.
- The selected target and the full Documenter gate are both complete. Full
  documentation completion is not cycle completion or sign-off. See
  `.standards/STATE.md` for routing.
