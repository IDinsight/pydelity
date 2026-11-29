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
  cue (`AC-063`) and the re-review's L5 to L7. The third rerun (2026-11-28, HEAD
  `fb69147`, committed as `b5fc7ef`) covered the finished-row cue (`AC-064`,
  R-6). Final review then passed, and during synchronization the user ran the
  whole CAPS PDF and asked for the fourth rework.
- This pass is the fourth rerun, under the current recovery frame 1 (`From`
  `SYNCHRONIZING`, `Owner` `SCOPING`, `RerunThrough` `REVIEWING_FINAL`). It
  covers a cell join on a new line (`AC-065`) and its cue (`AC-066`), the hints
  heading that says the survey's page numbers are page indexes (`AC-067`), and
  page extraction's rule that a one-column bordered or shaded box is a container
  (`AC-068`), with the extraction verifier's review item that checks the
  table-versus-container mistake both ways. Every conclusion below was rechecked
  against the current inputs.
- Started 2026-11-29 on `tz6/pipeline-step-3`, HEAD `ff78027`, clean tree. The
  comparison is HEAD against the working tree, and the behavior change under
  documentation is `b5fc7ef..ff78027`: `4c3507f` (join, cue and heading),
  `210b40b` (extraction rule and review item), `d867a2c` (test), and the Scoper,
  Architect, Developer, Tester and implementation Reviewer records. This pass's
  documentation changes are unstaged on top of `ff78027`.
- Records, by the first 16 hex digits of their SHA-256, unchanged from the start
  of this pass to its end:
  - scope `.standards/docs/scope/<cycle>.md` `75364579be23bd8d`
  - design `.standards/docs/specs/<cycle>.md` `d12b7a9dca647b53`
  - plan `.standards/docs/development/<cycle>.md` `35f3627298374ae1`
  - verification `.standards/docs/verification/<cycle>.md` `956f4573fcfa5aec`
  - implementation review `.standards/docs/reviews/<cycle>/implementation.md`
    `f9bf36de33a6529d`
  - final-deliverable review (the review that passed before this rework)
    `.standards/docs/reviews/<cycle>/final-deliverable.md` `73a05abed6f8c139`
  - context `.standards/CONTEXT.md` `0e940ffe605aecff`
- Behavior sources inspected in this pass, in the `b5fc7ef..ff78027` diff and at
  HEAD: the "Text joins" rule and `_hints` in
  `src/pydelity/verifying/prompts.py`; the `TextJoin` comment and the
  `cell_joins` docstring in `verifying/schemas.py`; `_cell_join_problems` and
  `check_joins` in `verifying/validators.py`, where `newline` now passes in
  `cell_joins`; `_INSTRUCTIONS_ALLOWANCE_CHARS`, still 17,000, in
  `verification.py`; and `_RULES` ("Containers") and `_REVIEW` item 5 in
  `src/pydelity/extracting/prompts.py`. The survey's prompt
  (`surveying/prompts.py`) tells the survey model that page indexes start at 0.
  The earlier passes' sources still apply. Generated reference pages under
  `docs/src/content/docs/reference/` are a generation output, not edited.
- Editing boundary: README, the docs site's guides, start pages, FAQ and
  overview, and `artifacts/next_cycle_inputs.md`. No source, test, fixture,
  example, package or release config was changed.
- Collaboration, target and user style are reused from this record. User style
  `tony` (`.standards/user-styles/documenter/tony.md`), selected again by the
  user for this pass. Technology style: Python, for the code examples.
- Project references: `NONE`.

## Documentation Work and Evidence

Audiences: users who run pydelity from the command line or Python. Each surface
below was edited, saved, formatted and read back. Hashes are the final content.

### Fourth rerun: new-line cell joins, page-index hints and boxed layouts

- `guides/page-breaks.md` `58f01a446101b302`:
  - "What you get": the `cell_joins` bullet is now a sub-list, one value per
    cell, like the `text_join` list above it: `space`, `no_space` or
    `dehyphenate` as for text, `newline` when the earlier cell ends with a
    finished line and the later cell starts a new line, such as a new bullet or
    sub-heading, `repeat`, and `null`. The `text_join` entry for `newline` still
    says it is for code, which matches the rule (`newline` in `text_join` joins
    code only). ACs: `AC-065`, `AC-066`.
  - "How a break is judged": the hints bullet says the survey names pages by
    page index, from 0, so pydelity tells the model that the page numbers in the
    hints are page indexes (`AC-067`). A new paragraph after the table rows rule
    gives the new-line cell cue, and says a cell whose line runs across the
    break joins as text does (`AC-066`). The "Code can't check these rules"
    paragraph now also names telling a bullet or sub-heading apart, the design's
    reason for leaving the choice to the model.
- `guides/page-extraction.md` `7ded0cf4509d3dae`, "What you get": a new
  paragraph after the containers paragraph gives the rule from page extraction's
  instructions (a table has cells lined up in two or more columns, and a box
  whose content runs down the page in one column as headings, paragraphs and
  lists is a container, even when lines or shaded bands divide it), and says
  that such a box running across pages is then a container on each page, so
  page-break verification can record it as one box that continues. AC: `AC-068`.
- `guides/verifiers.md` `eb29bfaeee542910`: page extraction's verifier also
  looks for a table given as a container and a container given as a table
  (`_REVIEW` item 5). The quoted extraction estimate is now `at most $4.82`
  (check 4). ACs: `AC-068`, `AC-048`.
- `guides/costs.md` `51f642f39d6ee046` and `start/first-survey.md`
  `25795365ab396700`: the quoted extraction estimate line is now
  `about $0.23, at most $4.82`. The extraction rule adds about 270 characters to
  each page request, which moved the maximum by one cent (check 4). AC:
  `AC-048`.
- `artifacts/next_cycle_inputs.md` `13895fbc0c82613b`:
  - "Pipeline outcomes", KGForEdGlobal compatibility: no longer calls CAPS's
    requirement boxes one-column tables. It says KGForEdGlobal reads them as
    one-column tables, page extraction gives them as containers, and the adapter
    has to build the table from the container (the brief's open question 10,
    option a). This answers the implementation review's note on line 312.
  - "Risks": the boxed rule is in the instructions only, so a box can still come
    back as a table on some pages, a one-column data grid can become a
    container, and page files extracted before the rule are reused without it,
    since page extraction's `PROMPT_VERSION` stayed 1 (from the design's **Risks
    and Follow-up**).
  - "Pushed to later steps": "Keeping a `newline` cell's line break (assembly,
    step 4)", which the design lists for this file.
  - AC: `AC-049`.
- Checked and left unchanged:
  - `guides/outputs.md` `03c45a87e0d595a5`: it names `cell_joins` only as a
    compared field and a difference's `details.cell`, both still right.
  - `guides/models-and-providers.md` `70f9c019e7877212`, `guides/reruns.md`,
    `faq.md` `d4c35b1b9f1fd1fb`: they list "the survey's notes" among what a
    break's request carries, with no claim about page numbers. The page-break
    guide is the one place that explains the hints, so the page-index note goes
    there only.
  - `README.md` `619edeafa74b140c`, `index.md` `df6c9af2751bcb2b`: no join
    values, hints or box handling.
  - `guides/page-breaks.md` estimate quotes, `guides/verifiers.md` page-break
    and survey quotes: unchanged by the rework (check 4).
  - No doc mentions reuse of page files across a page extraction prompt change,
    so `PROMPT_VERSION` staying 1 needs no user-facing note. The user style asks
    for no migration or breaking-change notes.

### Third rerun: the finished-row cue

- `guides/page-breaks.md` (final content in the fourth-rerun section), "How a
  break is judged": a paragraph after the text rules says that a table row
  ending with blank space after it, before the page runs out of room for the
  table, is finished, so the later page's first row is a new row and the rows
  are appended (`append_rows`), even when that row's label carries a marker such
  as "(continued)". A row cut off where the page runs out of room is still a
  split row, and the rule decides how rows join, not whether the table carries
  on. The closing paragraph on what code can't check covers both the text and
  table rules. AC: `AC-064`.

### Second rerun: the paragraph-end cue and the re-review's limits

- `guides/page-breaks.md` (final content in the fourth-rerun section): a
  sentence ending on a line that stops short, with room left for the next word
  or character, ends its paragraph, judged against the earlier page's lines. AC:
  `AC-063`.
- `guides/verifiers.md` (final content in the fourth-rerun section): the quoted
  estimate with the page-break verifier is `at most $4.98`, and "What a verifier
  costs" says a verifier request can be read mostly from a provider's prompt
  cache (the re-review's L6). ACs: `AC-048`, `AC-060`.
- `guides/outputs.md` `03c45a87e0d595a5`: the `verdicts_differ` paragraph names
  `details.cell` (the re-review's L5). AC: `AC-059`.
- `artifacts/next_cycle_inputs.md` (final content in the fourth-rerun section):
  the three GPF math page-file shapes under "Observations left for later" (the
  re-review's L7). AC: `AC-049`.

### First rerun: the second judgment and verdict format additions

- `guides/page-breaks.md`: the opening describes the verifier as a second
  judgment compared by pydelity; "What you get" covers `continue_entry` into a
  list entry (L1), `new_entry` from a text item (`AC-052`) and `repeat` cells
  (`AC-053`); "How a break is judged" gives the unfinished-text rule (`AC-054`);
  "How a verdict is checked" covers `repeat` cells and the narrower
  `start_markers` hint (`AC-055`, `AC-056`); "Judge each break twice" covers the
  second judgment and the comparison (`AC-057`, `AC-058`, `AC-059`); "Breaks run
  at the same time" covers retrying only the verifier (`AC-060`).
- `guides/verifiers.md`, `guides/outputs.md`, `guides/command-line.md`
  `4157ba376a838dd8`, `guides/python.md` `5d1abd060c15a670`,
  `guides/models-and-providers.md`, `guides/costs.md`, `guides/reruns.md`
  `a0eeead892da56a2`: the second judgment, the comparison, its report and log
  lines, the verdict file's `verification`, estimates, reruns and failures, and
  the `PageBreakError` and `ProviderError` sentence (L3). ACs: `AC-048`,
  `AC-055` to `AC-060`.
- `faq.md`, `index.md`, `README.md`, `start/first-survey.md`: the verifier
  answers and the second-judgment sentence, and the survey's start markers in
  "what is sent" (L2). ACs: `AC-044`, `AC-046`, `AC-048`.
- `artifacts/next_cycle_inputs.md`: "Pushed to later steps" for `repeat` cells
  and for breaks whose two verdicts differ, observations from R-2 and the
  review, and the release loose end (part of L4). AC: `AC-049`.

### Surfaces checked and left unchanged

- `guides/configuration.md` `af45581b53f307cd`: no setting changed.
- `contributing/development.md` `0e6c96c3cbc10e21`: the smoke test and test
  commands are unchanged.
- `docs/astro.config.mjs` `be3ee3c7729d01e9`: no new page, so the sidebar and
  description stay.

### Reference pages

Developer regenerated `page-break-json.md` and `page-break-checks.md` for the
`cell_joins` and `check_joins` docstrings (DEV-019), and Tester regenerated all
pages on `210b40b` with no change. This pass regenerated them again and they
match the committed pages byte for byte, with no git change: `page-break-json`
`f5ed5010ea9f0f87`, `page-break-checks` `ec427d0849c91435`, `python-api`
`3b3e4c3b46daf996`, `run-json` `72a1264e9d3ee916`, `configuration`
`60398d3cf47c9c4d`, `cost-jsonl` `f87926238d3d8519`, `cli` `1c9f57dbb771c684`,
`extraction-checks` `97bffb506d5d8d63`, `page-json` `0c771b8661c0e09f`. The
pages hold no prompt text, so the extraction rule and the hints heading do not
appear there. AC: `AC-047`.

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
  `AC-052`, `AC-053`, `AC-054`, `AC-063`, `AC-064`, `AC-065`, `AC-066`. Covered
  in `guides/page-breaks.md` ("What you get", "How a break is judged"),
  `guides/models-and-providers.md` and `guides/outputs.md` ("Verdict files").
- Checking every verdict: `AC-023`, `AC-024`, `AC-027`, `AC-028`, `AC-031`,
  `AC-055`, `AC-056`, `AC-057`, `AC-058`, `AC-059`, `AC-067`. Covered in
  `guides/page-breaks.md` ("How a break is judged", "How a verdict is checked",
  "Judge each break twice"), `guides/verifiers.md`, `guides/outputs.md`,
  `guides/python.md` and `guides/command-line.md`.
- Paying for, resuming and stopping the step: `AC-032`, `AC-033`, `AC-034`,
  `AC-035`, `AC-037`, `AC-038`, `AC-039`, `AC-060`. Covered in
  `guides/costs.md`, `guides/reruns.md`, `guides/verifiers.md`,
  `guides/models-and-providers.md` and `guides/page-breaks.md` ("Breaks run at
  the same time").
- Release and docs: `AC-044` (README), `AC-046` and `AC-048` (every guide and
  example above), `AC-047` (regeneration), `AC-049` (next cycle inputs).
- Page extraction's boxed one-column layout: `AC-068`. Covered in
  `guides/page-extraction.md` ("What you get") and `guides/verifiers.md`.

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
unless noted. Every check below was run in this pass against HEAD `ff78027` plus
this pass's edits.

1. Formatting. `node scripts/format_markdown.mjs` with Prettier 3.10.1, the
   version `.pre-commit-config.yaml` pins, run from the cached prek hook env
   (`PATH=<prek node env>/bin:<prek node 24.22.3>/bin:$PATH`), since the sandbox
   blocks `prek exec` from writing its log. It formatted the two changed files
   that needed it and then ran `check.mjs`, whose only problems (exit 1) were
   this record's missing `AC-065` to `AC-068`, fixed here (check 8). A second
   formatter run, cut short by a `head` pipe, left eight reference pages
   unformatted. A full rerun restored them, and `git status` then showed no
   change under `docs/src/content/docs/reference/`.
2. Lint. `markdownlint-cli2` v0.24.1 from the cached hook env: 243 files, 0
   issues, exit 0.
3. Build. `pnpm run build` in `docs/`: 32 pages built. `pnpm run check-links`:
   local links and fragments in 32 pages checked, none broken. The built
   `guides/page-breaks/index.html` holds "on a new line" twice and "page numbers
   in these hints are page indexes", `guides/page-extraction/index.html` holds
   "is a container, not a table", and `guides/verifiers/index.html` holds "a
   container given as a table".
4. Estimates and CLI runs. A scratch script (`<scratchpad>/estimates.py`, not
   kept) started `MockProviders` with the fixture survey, page and break answers
   for `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf`, and ran the installed
   `pydelity` command three times per output folder with the pause on: once with
   the verifiers off, and once with a config file setting
   `advanced.extraction.verify` and `advanced.page_breaks.verify` to `true`.
   Every run exited 0. Estimate lines:
   - verifiers off: survey about $0.24, at most $2.53; extraction about $0.23,
     at most $4.82 (was $4.81); page breaks about $0.14, at most $2.49 (1 break,
     up to 3 requests).
   - verifiers on: extraction with its verifier about $0.46, at most $10.42 (up
     to 12 requests); page breaks with its verifier about $0.28, at most $4.98
     (up to 6 requests).

   The docs now quote these figures. The survey-with-verifier estimate
   (`at most $5.46`) was not rerun, because no survey verdict fixture exists for
   the stand-in. The survey's prompt and estimate code did not change in this
   rework, so the earlier passes' figure still applies.

5. Python examples. Not rerun. The `averify_breaks` example in
   `guides/python.md` and the functions it calls are unchanged in
   `b5fc7ef..ff78027`, and the rework changes only prompt text, a docstring and
   which `cell_joins` values pass `joins`. The second rerun's in-process run of
   the example against `MockProviders` still applies.
6. Reference pages. `.venv/bin/python scripts/generate_reference_docs.py` (the
   `just docs-reference` recipe runs the same script through `uv run --locked`),
   then the full formatter run. `git status` showed no change under
   `docs/src/content/docs/reference/`. Their hashes are in the list above.
7. Style. The added lines (`git diff -U0`) were scanned for semicolons in prose,
   colons that set up a reveal, British spellings, filler words, and process
   references (step numbers, AC or DEV IDs). The only hits are definition-list
   colons that follow the guide's existing join lists, the quoted estimate log
   lines, and "step 4" in `artifacts/next_cycle_inputs.md`, which is a workflow
   note that numbers steps throughout. The added paragraphs were also read in
   full against the `tony` style.
8. `node .standards/bin/check.mjs`, after this record was completed and the
   state moved to `REVIEWING_FINAL`: no problem in this record or any other
   Documenter-owned file. It reports four problems, all in the final-deliverable
   review, which is `COMPLETE` from before this rework and does not yet account
   for `AC-065` to `AC-068`. That report is Reviewer's to reconcile on entry.

Limits:

- The stand-in providers return fixture answers and made-up costs. The estimate
  quotes use real prices and the fixture PDF, not a real model call.
- These checks show the docs match the code and its prompt text. Whether real
  models give `newline` for finished cell lines, read the survey's page indexes
  correctly, and give CAPS's boxes one form is `AC-061` and `AC-062`.

## Discrepancies, Dependencies, and Remaining Work

`NONE` for documentation. Dependencies outside this role, none of which blocks
this gate:

- `AC-042` (CI on Linux, macOS and Windows) and `AC-045` (the 0.3.0 release pull
  request) happen after merge, as the scope says.
- `AC-061` and `AC-062` are the user's real runs on the changed prompts. Any
  issue they raise may need doc changes in a later rework.
- Final review must recheck this record and the documentation against the scope
  with `AC-065` to `AC-068`, since its last pass came before this rework.
  Synchronization then resumes.
- The re-review's L4 (the title of `next_cycle_inputs.md`) stays for the next
  cycle's start, as that review says.

## Resume and Conclusion

- Next: final review (`REVIEWING_FINAL`, kind `FINAL_DELIVERABLE`) as the rerun
  boundary of recovery frame 1, which then resumes `SYNCHRONIZING`. On a further
  rework, compare the hashes above with the current files first.
- Blocking question: `NONE`.
- The selected target and the full Documenter gate are both complete. Full
  documentation completion is not cycle completion or sign-off. See
  `.standards/STATE.md` for routing.
