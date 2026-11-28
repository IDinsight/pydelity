<!-- STANDARDS
Artifact: DOCUMENTATION
Cycle: build-step-3-page-break-verification-of-20261122T170208Z-00fe2896
-->

# Documentation Record

`Cycle`: `build-step-3-page-break-verification-of-20261122T170208Z-00fe2896`
`Status`: `COMPLETE` `Collaboration`: `AUTONOMOUS` `Target`: `ACTIVE_CHANGE`
`Target Detail`: `the active cycle` `User Style`: `tony`

## Assessed Inputs and Boundary

- This is the documentation rerun under recovery frame 1 (`From`
  `REVIEWING_FINAL`, `Owner` `SCOPING`, `RerunThrough` `DOCUMENTING`). The user
  reworked page-break verification after real Anthropic runs: verdict format
  additions, a prompt rule, a narrower start-marker hint, and a second,
  independent judgment in place of the verifier's review. The first pass of this
  record (2026-11-22, HEAD `acee8e2`) was `COMPLETE` but did not cover `AC-052`
  to `AC-062`, so it was reopened and every conclusion below was rechecked.
- Rerun started 2026-11-28 on `tz6/pipeline-step-3`, HEAD `ac3ca0d`, clean tree.
  The comparison is HEAD against the working tree. Every documentation change in
  this pass is unstaged on top of `ac3ca0d`. HEAD holds the rework's code, tests
  and the Scoper, Architect, Developer, Tester and implementation Reviewer
  records.
- Records, by the first 16 hex digits of their SHA-256, unchanged from the start
  of this pass to its end:
  - scope `.standards/docs/scope/<cycle>.md` `f8655478af2060c8`
  - design `.standards/docs/specs/<cycle>.md` `5bd367355f1a64b8`
  - plan `.standards/docs/development/<cycle>.md` `9c6b306b3aa87eef`
  - verification `.standards/docs/verification/<cycle>.md` `e790084c2a16150a`
  - implementation review `.standards/docs/reviews/<cycle>/implementation.md`
    `858aa293e3809cf8`
  - final-deliverable review (first pass, before the rework)
    `.standards/docs/reviews/<cycle>/final-deliverable.md` `bef0daacb0a35a8b`
  - context `.standards/CONTEXT.md` `0e940ffe605aecff`
- Behavior sources inspected: `src/pydelity/verifying/` (the second judgment,
  `compare_verdicts`, the `start_markers` hint and its skips, the `repeat` cell
  join, the `new_entry` start from a text item, the unfinished-text prompt rule
  and the `verification` model), `src/pydelity/api.py` (`averify_breaks`,
  `aestimate`), the CLI's verbose and summary lines, and the stand-in providers
  in `tests/fixtures/mock_providers.py`. Generated reference pages under
  `docs/src/content/docs/reference/` are a generation output, not edited.
- Editing boundary: README, the docs site's guides, start pages, FAQ and
  overview, and `artifacts/next_cycle_inputs.md`. No source, test, fixture,
  example, package or release config was changed.
- Collaboration, target and user style are reused from the first pass. User
  style `tony` (`.standards/user-styles/documenter/tony.md`), selected again by
  the user in this invocation. Technology style: Python, for the code examples.
- Project references: `NONE`.

## Documentation Work and Evidence

Audiences: users who run pydelity from the command line or Python. Each surface
below was edited, saved, formatted and read back. Hashes are the final content.

### Verify page breaks guide

`docs/src/content/docs/guides/page-breaks.md` `cb0fba35c84642a9`:

- The opening paragraph describes the verifier as a second judgment that doesn't
  see the first verdict, compared by pydelity.
- "What you get": `continue_entry` now also covers a text item carrying on in
  the next page's first list entry (the first-pass final review's L1).
  `new_entry` can end in a text item when page extraction read the list's part
  on the earlier page as text (`AC-052`). `cell_joins` lists `repeat`, with the
  "(continued)" row label example, and `null` (`AC-053`).
- "How a break is judged": a new paragraph gives the unfinished-text rule, the
  paragraph that breaks between sentences, the new-number rule, and that code
  can't check it in every language (`AC-054`).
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

- `guides/verifiers.md` `7f18778927af53b3`: the intro separates the survey's and
  page extraction's verifiers from the page-break verifier. "What each verifier
  does" and "What the verifier changes" describe the second judgment and the
  comparison. The review-list table is split, with a page-break table (No
  verifier, Verdicts match, Verdicts differ). The cost section adds the
  page-break estimate with its verifier. "Read what the verifier found" gives
  the new report, log and `verification` fields. "Turn a verifier on or off
  later" says only the second judgment is requested for saved verdicts. The
  failure section says the first verdict is already saved. The two renamed
  headings had no incoming links. ACs: `AC-055`, `AC-056`, `AC-057`, `AC-058`,
  `AC-059`, `AC-060`.
- `guides/outputs.md` `77f788f7b9f2bea3`: the report card's verifier line, when
  a `start_markers` difference is listed, a new "Places where the two verdicts
  for a break differ" paragraph (`details.field`, `kept`, `verifier`, `item`,
  `entry`), the verdict file's `verdict` (always the first judgment's) and
  `verification` (`verdict`, `attempts`, `checks`, `differences`). ACs:
  `AC-056`, `AC-058`, `AC-059`.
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

No generator changed in this pass, but docstrings and schemas did in the rework,
so the reference pages were regenerated. They match the committed pages byte for
byte, with no git change: `page-break-json` `9619dee615a570a1`,
`page-break-checks` `02045e0957ef71ae`, `python-api` `3b3e4c3b46daf996`,
`run-json` `72a1264e9d3ee916`, `configuration` `60398d3cf47c9c4d`, `cost-jsonl`
`f87926238d3d8519`, `cli` `1c9f57dbb771c684`. AC: `AC-047`.

### Next cycle inputs

`artifacts/next_cycle_inputs.md` `f0233d83dc53f540`:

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
  `AC-052`, `AC-053`, `AC-054`. Covered in `guides/page-breaks.md` ("What you
  get", "How a break is judged"), `guides/models-and-providers.md` and
  `guides/outputs.md` ("Verdict files").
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
unless noted. Each passed with exit code 0. The first pass's results were not
reused, because the rework changed the behavior they covered.

1. Formatting.
   `PATH=<cached prek node env>/bin:$PATH node scripts/format_markdown.mjs` with
   Prettier 3.10.1, the version `.pre-commit-config.yaml` pins. The sandbox
   blocks `prek exec` from writing its log, so the cached hook binaries were run
   directly. It formatted the changed files and ran `check.mjs`, which passed.
2. Lint. `markdownlint-cli2` from the cached hook env: 243 files, 0 issues.
3. Build. `pnpm run build` in `docs/`: 32 pages built. `pnpm run check-links`:
   local links and fragments in 32 pages checked, none broken. The new anchor
   `#judge-each-break-twice` is present once in the built HTML and is the target
   of the links from `verifiers.md`.
4. CLI behavior. A scratch script ran the installed `pydelity` command against
   `MockProviders` on `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf`, with
   fixture survey, page and break answers, four times:
   - verifier off, one run: break line
     `nothing continues, 0 review issues, no verifier`, 1 request.
   - the page-break verifier turned on over the same folder: the "judges it now"
     line shows only with `--verbose`, the estimate is
     `about $0.14, at most $2.49 (1 break, up to 3 requests …)`, 1 model
     request, and the break line ends `verifier agrees`.
   - verifier on with a second answer that differs: `1 review issues`,
     `verifier differs in 1 place`, 2 requests, and the summary lists
     `verdicts_differ` with the message the docs quote.
   - the same folder again: everything reused, 0 requests. The verdict file's
     `verification` holds `attempts`, `checks`, `differences` and `verdict`. The
     report shows `its verdict matches` and `its verdict differs in 1 place`,
     and `cost.jsonl` agents are `judge` and `verifier`.
5. Paused flow and estimates. A scratch script ran three paused runs and the
   estimates the docs quote: survey about $0.24, at most $2.53; extraction about
   $0.23, at most $4.81; page breaks about $0.14, at most $2.49 (1 break, up to
   3 requests); page breaks with the verifier about $0.28, at most $4.97 (up to
   6 requests). This found the `costs.md` quote off by one cent, now fixed.
6. Python examples. A scratch script ran the `averify_breaks` example from
   `guides/python.md` in process against `MockProviders`. It printed
   `differs: verdicts_differ: …` for a differing second answer.
7. Reference pages. `.venv/bin/python scripts/generate_reference_docs.py` (the
   `just docs-reference` recipe runs the same script through `uv run --locked`)
   wrote 13 pages. After formatting, `git status` showed no change under
   `docs/src/content/docs/reference/`.
8. Style. The added lines were searched for semicolons in prose, colons that set
   up a reveal, British spellings, process references (step numbers, AC or DEV
   IDs), filler and AI-sounding phrases. Two list colons were reworded. The
   remaining colons are in list lead-ins written before this pass. Step numbers
   appear only in `artifacts/next_cycle_inputs.md`, where the project uses them.
9. `node .standards/bin/check.mjs`: passed, after this record was completed.

Limits:

- The stand-in providers return fixture answers and made-up costs. The estimate
  quotes use real prices and the fixture PDF, not a real model call.
- These checks show the docs match the code's behavior with canned answers.
  Whether real models give good verdicts, and how often two judgments differ, is
  `AC-061` and `AC-062`.

## Discrepancies, Dependencies, and Remaining Work

`NONE` for documentation. Dependencies outside this role, none of which blocks
this gate:

- `AC-042` (CI on Linux, macOS and Windows) and `AC-045` (the 0.3.0 release pull
  request) happen after merge, as the scope says.
- `AC-061` and `AC-062` are the user's real runs. Any issue they raise may need
  doc changes in a later rework.
- Final review must recheck this record and the documentation against the
  reworked scope, since its first pass came before the rework.

## Resume and Conclusion

- Next: final review (`REVIEWING_FINAL`, kind `FINAL_DELIVERABLE`), resumed when
  recovery frame 1 is popped at its rerun boundary. On a further rework, compare
  the hashes above with the current files first.
- Blocking question: `NONE`.
- The selected target and the full Documenter gate are both complete. Full
  documentation completion is not cycle completion or sign-off. See
  `.standards/STATE.md` for routing.
