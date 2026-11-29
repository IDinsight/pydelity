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
  `AC-051`. The first rerun (2026-11-28, HEAD `ac3ca0d`, committed as `9dbe230`)
  covered the user's rework of page-break verification after real Anthropic
  runs: verdict format additions, a prompt rule, a narrower start-marker hint,
  and a second, independent judgment (`AC-052` to `AC-062`). The second rerun
  (2026-11-28, HEAD `2de7139`, committed as `767dad1`) covered the paragraph-end
  cue (`AC-063`) and the re-review's L5 to L7. Final review then read the user's
  real runs on that prompt (`e3cebcf`) and raised R-6.
- This pass is the third rerun, under the current recovery frame 1 (`From`
  `REVIEWING_FINAL`, `Owner` `SCOPING`, `RerunThrough` `DOCUMENTING`). The user
  asked for a prompt cue after both judgments merged a new table row into the
  row above at CAPS pages 5–6 (R-6): a table row with blank space after it on
  the earlier page is finished (`AC-064`). Every conclusion below was rechecked
  against the current inputs.
- Started 2026-11-28 on `tz6/pipeline-step-3`, HEAD `fb69147`, clean tree. The
  comparison is HEAD against the working tree. The only documentation change in
  this pass is unstaged on top of `fb69147`. HEAD holds the cue (`7e32f23`, the
  "Tables" rule in `src/pydelity/verifying/prompts.py` and the estimate's
  instructions allowance in `verification.py`) and the Scoper, Architect, Tester
  and implementation Reviewer records for it.
- Records, by the first 16 hex digits of their SHA-256, unchanged from the start
  of this pass to its end:
  - scope `.standards/docs/scope/<cycle>.md` `277246151c00ecfd`
  - design `.standards/docs/specs/<cycle>.md` `89fcbd202e4097ca`
  - plan `.standards/docs/development/<cycle>.md` `db4a631db0cb1528`
  - verification `.standards/docs/verification/<cycle>.md` `a014bd1890c22682`
  - implementation review `.standards/docs/reviews/<cycle>/implementation.md`
    `ee0acffa7aa60695`
  - final-deliverable review (the real-run review before R-6's rework)
    `.standards/docs/reviews/<cycle>/final-deliverable.md` `656f328707fde603`
  - context `.standards/CONTEXT.md` `0e940ffe605aecff`
- Behavior sources inspected in this pass: the finished-row cue in the "Tables"
  rule of `judge_instructions` (`src/pydelity/verifying/prompts.py`), and
  `_INSTRUCTIONS_ALLOWANCE_CHARS`, now 17,000, used only before the survey
  exists (`verification.py`). The earlier passes' sources still apply:
  `src/pydelity/verifying/`, `src/pydelity/api.py`, `costs/pricing.py`, the
  CLI's verbose and summary lines, and the stand-in providers in
  `tests/fixtures/mock_providers.py`. Generated reference pages under
  `docs/src/content/docs/reference/` are a generation output, not edited.
- Editing boundary: README, the docs site's guides, start pages, FAQ and
  overview, and `artifacts/next_cycle_inputs.md`. No source, test, fixture,
  example, package or release config was changed.
- Collaboration, target and user style are reused from this record. User style
  `tony` (`.standards/user-styles/documenter/tony.md`), selected by the user in
  this conversation and reloaded for this pass. Technology style: Python, for
  the code examples.
- Project references: `NONE`.

## Documentation Work and Evidence

Audiences: users who run pydelity from the command line or Python. Each surface
below was edited, saved, formatted and read back. Hashes are the final content.

### Third rerun: the finished-row cue

- `guides/page-breaks.md` `4461d57644c5ad30`, "How a break is judged": a new
  paragraph after the text rules says that a table row ending with blank space
  after it, before the page runs out of room for the table, is finished. When
  the table carries on, its first row on the later page is a new row and the
  rows are appended (`append_rows`), even when that row's label carries a marker
  such as "(continued)" for its section. Blank space is not the margin or page
  furniture, a row cut off where the page runs out of room is still a split row,
  and the rule decides how rows join, not whether the table carries on. The
  closing sentence on what code can't check is now its own paragraph and covers
  both the text and table rules. It gives the reason from the design: code would
  need each language's sentence rules, and a page file gives each item one box,
  not one per line or row. AC: `AC-064`.
- Checked and left unchanged: no other doc states when a table row is finished.
  "What you get" still defines `append_rows` and `merge_split_row` correctly.
  `next_cycle_inputs.md` needs no change, since the cue pushes nothing to later
  steps. The quoted estimates still match (check 5). The allowance change from
  16,000 to 17,000 moves only the estimate made before the survey exists, which
  no doc quotes. `PROMPT_VERSION` stays 1, so nothing about reuse changed.

### Second rerun: the paragraph-end cue and the re-review's limits

- `guides/page-breaks.md` (final content in the third-rerun section), "How a
  break is judged": the unfinished-text paragraph now says that a sentence
  ending on a line that stops short, with room left for the next word or
  character, ends its paragraph, even when the later page shows no other sign of
  a new paragraph, and that the model judges that room against the earlier
  page's lines. AC: `AC-063`.
- `guides/verifiers.md` `ec08ee436c14eb36`: the quoted estimate with the
  page-break verifier is `at most $4.98`, which the stand-in still gives with
  both cues. "What a verifier costs" says that a verifier request sent soon
  after the first judgment can be read mostly from a provider's prompt cache, as
  on Anthropic, and costs much less, and that the estimate doesn't count caching
  (the re-review's L6, from its C23 to C25). ACs: `AC-048`, `AC-060`.
- `guides/outputs.md` `03c45a87e0d595a5`: the `verdicts_differ` paragraph names
  `details.cell`, the cell's position in its row from 0, given when both
  verdicts have the same number of cell joins (the re-review's L5). AC:
  `AC-059`.
- `artifacts/next_cycle_inputs.md` `0625d440ac5b24ea`: "Observations left for
  later" holds the three GPF math page-file shapes that assembly has to handle
  (a grade table split at its figures, pages of one table with different column
  layouts, and cell illustrations extracted as figures after the table), as the
  re-review's L7 suggested. AC: `AC-049`.

### Verify page breaks guide

`docs/src/content/docs/guides/page-breaks.md` (first rerun; final content in the
third-rerun section):

- The opening paragraph describes the verifier as a second judgment that doesn't
  see the first verdict, compared by pydelity.
- "What you get": `continue_entry` now also covers a text item carrying on in
  the next page's first list entry (the first-pass final review's L1).
  `new_entry` can end in a text item when page extraction read the list's part
  on the earlier page as text (`AC-052`). `cell_joins` lists `repeat`, with the
  "(continued)" row label example, and `null` (`AC-053`).
- "How a break is judged": a new paragraph gives the unfinished-text rule, the
  paragraph that breaks between sentences, the new-number rule, and that code
  can't check it (`AC-054`).
- "How a verdict is checked": the checks list includes `repeat` cells. The hint
  paragraph says `start_markers` skips `append_rows` pieces and pieces whose
  verdict names a continuation marker at their start, and that a hint difference
  is listed unless the verifier ran and its verdict matches (`AC-055`,
  `AC-056`).
- New section "Judge each break twice": the second request is the same request,
  sent after the first verdict is saved, with nothing from it. The section lists
  what is compared and what isn't, says the first verdict is always kept, that
  each difference is a `verdicts_differ` issue with no third request, that the
  second verdict's own check failures are saved and not listed, and that a match
  doesn't prove the verdict right (`AC-057`, `AC-058`, `AC-059`).
- "Breaks run at the same time": when only the verifier's request failed, the
  first verdict is already saved and the next run asks only for the second
  judgment (`AC-060`).

### Guides changed for the rework

- `guides/verifiers.md` (final content in the second-rerun section): the intro
  separates the survey's and page extraction's verifiers from the page-break
  verifier. "What each verifier does" and "What the verifier changes" describe
  the second judgment and the comparison. The review-list table is split, with a
  page-break table (No verifier, Verdicts match, Verdicts differ). The cost
  section adds the page-break estimate with its verifier. "Read what the
  verifier found" gives the new report, log and `verification` fields. "Turn a
  verifier on or off later" says only the second judgment is requested for saved
  verdicts. The failure section says the first verdict is already saved. The two
  renamed headings had no incoming links. ACs: `AC-055`, `AC-056`, `AC-057`,
  `AC-058`, `AC-059`, `AC-060`.
- `guides/outputs.md` (final content in the second-rerun section): the report
  card's verifier line, when a `start_markers` difference is listed, a new
  "Places where the two verdicts for a break differ" paragraph (`details.field`,
  `kept`, `verifier`, `item`, `entry`), the verdict file's `verdict` (always the
  first judgment's) and `verification` (`verdict`, `attempts`, `checks`,
  `differences`). ACs: `AC-056`, `AC-058`, `AC-059`.
- `guides/command-line.md` `4157ba376a838dd8`: the `--verify` comment, and the
  page-break outcomes `verifier agrees` and `verifier differs in 2 places`. ACs:
  `AC-058`, `AC-059`.
- `guides/python.md` `5d1abd060c15a670`: the `averify_breaks` example prints
  each difference from `verification.differences`. The error sentence now says a
  `PageBreakError` names the break and a `ProviderError` from page-break
  verification names the page before it (the first-pass final review's L3). ACs:
  `AC-048`, `AC-059`.
- `guides/models-and-providers.md` `70f9c019e7877212`: the verifier's request is
  the same request sent a second time with nothing from the first verdict, and
  the failure section says the next run retries only the verifier. ACs:
  `AC-057`, `AC-060`.
- `guides/costs.md` `28d7c14f7239c928`: the estimate quote corrected to
  `at most $2.49` (the stand-in run below), a saved verdict with no second
  judgment counts only the verifier's request, and the page-break verifier in
  "Spend less". AC: `AC-060`.
- `guides/reruns.md` `a0eeead892da56a2`: turning the page-break verifier on
  keeps saved verdicts and asks only for the second judgment. AC: `AC-060`.

### Start pages, FAQ, overview and README

- `faq.md` `d4c35b1b9f1fd1fb`: the verifier answer, "what is sent" (now with the
  survey's start markers, the first-pass final review's L2, and the page-break
  verifier), cost and rerun answers.
- `index.md` `df6c9af2751bcb2b`, `README.md` `619edeafa74b140c`: the verifier
  paragraph says the page-break verifier judges each break a second time. ACs:
  `AC-044`, `AC-048`.
- `start/first-survey.md` `eab607808e9695ea`: the `--verify` sentence. AC:
  `AC-046`.

### Surfaces checked and left unchanged

- `guides/configuration.md` `af45581b53f307cd`: `advanced.page_breaks.verify` is
  unchanged in name, type and default.
- `guides/page-extraction.md` `d856bc91d121530d`: nothing about page extraction
  changed.
- `contributing/development.md` `0e6c96c3cbc10e21`: the smoke test and test
  commands are unchanged.
- `docs/astro.config.mjs` `be3ee3c7729d01e9`: no new page, so the sidebar and
  description stay.

### Reference pages

No generator, docstring or schema changed in this pass. The reference pages were
regenerated anyway and match the committed pages byte for byte, with no git
change: `page-break-json` `9619dee615a570a1`, `page-break-checks`
`02045e0957ef71ae`, `python-api` `3b3e4c3b46daf996`, `run-json`
`72a1264e9d3ee916`, `configuration` `60398d3cf47c9c4d`, `cost-jsonl`
`f87926238d3d8519`, `cli` `1c9f57dbb771c684`. AC: `AC-047`.

### Next cycle inputs

`artifacts/next_cycle_inputs.md` (first rerun; final content in the second-rerun
section):

- "Pushed to later steps" adds "Keeping a `repeat` cell's text once (assembly,
  step 4)" and "A break whose two verdicts differ (assembly, step 4)". AC:
  `AC-049`.
- "Observations left for later" adds that a `repeat` cell matches any cell of
  the split row, that the `joins` message gives one reason when two apply, that
  `item_id` can hold a container ID, and the CAPS header-row page-file fault
  from the user's real runs (R-2).
- The stale loose end now asks to check the 0.3.0 release pull request from the
  `0.2.0` manifest (part of the first-pass final review's L4). The file's title
  is left for the next cycle's start, as that review suggested.

### Every current AC, by where the docs cover it

These ACs belong to other owners. The docs describe the behavior they set, as
the verification report and the stand-in runs show it, without restating the
criteria.

- Running the step in the pipeline: `AC-001`, `AC-002`, `AC-003`, `AC-004`,
  `AC-005`, `AC-006`, `AC-007`, `AC-008`, `AC-009`, `AC-010`. Unchanged by the
  rework. Covered in `guides/page-breaks.md` ("Check the page files first",
  "Every page needs a page file"), `guides/command-line.md`, `guides/python.md`,
  `guides/outputs.md` and `start/first-survey.md`.
- Judging each break: `AC-011`, `AC-012`, `AC-013`, `AC-014`, `AC-015`,
  `AC-016`, `AC-017`, `AC-018`, `AC-019`, `AC-020`, `AC-021`, `AC-022`,
  `AC-052`, `AC-053`, `AC-054`, `AC-063`, `AC-064`. Covered in
  `guides/page-breaks.md` ("What you get", "How a break is judged"),
  `guides/models-and-providers.md` and `guides/outputs.md` ("Verdict files").
- Checking every verdict: `AC-023`, `AC-024`, `AC-027`, `AC-028`, `AC-031`,
  `AC-055`, `AC-056`, `AC-057`, `AC-058`, `AC-059`. Covered in
  `guides/page-breaks.md` ("How a verdict is checked", "Judge each break
  twice"), `guides/verifiers.md`, `guides/outputs.md`, `guides/python.md` and
  `guides/command-line.md`.
- Paying for, resuming and stopping the step: `AC-032`, `AC-033`, `AC-034`,
  `AC-035`, `AC-037`, `AC-038`, `AC-039`, `AC-060`. Covered in
  `guides/costs.md`, `guides/reruns.md`, `guides/verifiers.md`,
  `guides/models-and-providers.md` and `guides/page-breaks.md` ("Breaks run at
  the same time").
- Release and docs: `AC-044` (README), `AC-046` and `AC-048` (every guide and
  example above), `AC-047` (regeneration), `AC-049` (next cycle inputs).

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

All commands ran from the repository root on macOS with the project's `.venv`
unless noted. Each passed with exit code 0. Every check below was rerun in the
third rerun against HEAD `fb69147` plus this pass's edit, because the cue
changed the instructions each break's request carries.

1. Formatting.
   `PATH=<cached prek node env>/bin:$PATH node scripts/format_markdown.mjs` with
   Prettier 3.10.1, the version `.pre-commit-config.yaml` pins. The sandbox
   blocks `prek exec` from writing its log, so the cached hook binaries were run
   directly. It formatted the changed guide and ran `check.mjs`, whose only
   problem was this record's missing `AC-064`, fixed here (check 9).
2. Lint. `markdownlint-cli2` from the cached hook env: 243 files, 0 issues.
3. Build. `pnpm run build` in `docs/`: 32 pages built, with the existing warning
   that the `i18n` collection is empty. `pnpm run check-links`: local links and
   fragments in 32 pages checked, none broken. The built
   `guides/page-breaks/index.html` holds the new "is still a split row"
   sentence.
4. CLI behavior. A scratch script ran the installed `pydelity` command against
   `MockProviders` on `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf`, with
   fixture survey, page and break answers, four times:
   - verifier off, one run: break line
     `nothing continues, 0 review issues, no verifier`, 4 model requests and one
     upload.
   - the page-break verifier turned on over the same folder: the "judges it now"
     line shows only with `--verbose`, the estimate is
     `about $0.14, at most $2.49 (1 break, up to 3 requests …)`, 1 model
     request, and the break line ends `verifier agrees`.
   - verifier on with a second answer that differs: `1 review issues`,
     `verifier differs in 1 place`, 2 requests, and the summary lists
     `verdicts_differ` with the message the docs quote.
   - the same folder again: everything reused, 0 requests.
5. Paused flow and estimates. A scratch script ran three paused runs with the
   verifier off and on, and gave the estimates the docs quote, unchanged from
   the second rerun: survey about $0.24, at most $2.53; extraction about $0.23,
   at most $4.81; page breaks about $0.14, at most $2.49 (1 break, up to 3
   requests); page breaks with the verifier about $0.28, at most $4.98 (up to 6
   requests). The CLI run in check 4 also showed the estimates before the survey
   exists, which the allowance sets (page breaks about $0.15, at most $2.51) and
   no doc quotes.
6. Python examples. A scratch script ran the `averify_breaks` example from
   `guides/python.md` in process against `MockProviders`. It printed
   `differs: verdicts_differ: …` for a differing second answer, and a quiet
   verifier-on run showed no "judges it now" line.
7. Reference pages. `.venv/bin/python scripts/generate_reference_docs.py` (the
   `just docs-reference` recipe runs the same script through `uv run --locked`),
   then formatting. `git status` showed no change under
   `docs/src/content/docs/reference/`. Their hashes match the list above.
8. Style. The added paragraphs were read for semicolons in prose, colons that
   set up a reveal, British spellings, process references (step numbers, AC or
   DEV IDs), filler and AI-sounding phrases. None found.
9. `node .standards/bin/check.mjs`: passed, after this record was completed.

Limits:

- The stand-in providers return fixture answers and made-up costs. The estimate
  quotes use real prices and the fixture PDF, not a real model call.
- The prompt-cache sentence in `verifiers.md` rests on the costs the final
  re-review recorded from the user's real Anthropic runs (its C23 to C25) and on
  `costs/pricing.py`. pydelity sets no caching itself, so the docs say a
  provider "can" read the request from its cache, not that it will.
- These checks show the docs match the code's behavior with canned answers.
  Whether real models follow the cue, fixing CAPS pages 5–6 without moving CAPS
  pages 2–3 or GPF reading pages 107–108, and how often two judgments differ, is
  `AC-061` and `AC-062`.

## Discrepancies, Dependencies, and Remaining Work

`NONE` for documentation. Dependencies outside this role, none of which blocks
this gate:

- `AC-042` (CI on Linux, macOS and Windows) and `AC-045` (the 0.3.0 release pull
  request) happen after merge, as the scope says.
- `AC-061` and `AC-062` are the user's real runs on the changed prompt. Any
  issue they raise may need doc changes in a later rework.
- Final review must recheck this record and the documentation against the scope
  with `AC-064`, since its real-run review came before the cue.
- The re-review's L4 (the title of `next_cycle_inputs.md`) stays for the next
  cycle's start, as that review says.

## Resume and Conclusion

- Next: final review (`REVIEWING_FINAL`, kind `FINAL_DELIVERABLE`), resumed when
  recovery frame 1 is popped at its rerun boundary. On a further rework, compare
  the hashes above with the current files first.
- Blocking question: `NONE`.
- The selected target and the full Documenter gate are both complete. Full
  documentation completion is not cycle completion or sign-off. See
  `.standards/STATE.md` for routing.
