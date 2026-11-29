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
  user asked for the fifth rework (R-7).
- This pass is the fifth rerun, under recovery frame 2 (`From`
  `REVIEWING_FINAL`, `Owner` `SCOPING`, `RerunThrough` `DOCUMENTING`), with
  frame 1 still below it. It covers page extraction showing the neighboring
  pages (`AC-071`), the one-form rule (`AC-072`), counting their images in the
  estimate (`AC-073`), page-break verification recording a box in two forms
  (`AC-069`) and listing it (`AC-070`), and the docs requirement for all three
  (`AC-074`). Every conclusion below was rechecked against the current inputs.
- Started 2026-11-29 on `tz6/pipeline-step-3`, HEAD `0883e38`, clean tree. The
  comparison is HEAD against the working tree. The behavior change under
  documentation is `9176e86..0883e38`: `cafa54b` (neighboring pages, the
  one-form rule, image counting, `mismatched_boxes`, `box_forms_differ` and the
  regenerated reference pages), `9ea00a5` (tests), and the Scoper, Architect,
  Developer, Tester and implementation Reviewer records. This pass's
  documentation changes are unstaged on top of `0883e38`.
- Records, by the first 16 hex digits of their SHA-256, unchanged from the start
  of this pass to its end:
  - scope `.standards/docs/scope/<cycle>.md` `83f6b2494421460e`
  - design `.standards/docs/specs/<cycle>.md` `bcaef8618a72118a`
  - plan `.standards/docs/development/<cycle>.md` `47aa02e052e7c726`
  - verification `.standards/docs/verification/<cycle>.md` `56ac42dcaf03ed31`
  - implementation review `.standards/docs/reviews/<cycle>/implementation.md`
    `f24f7d0b1d35272c`
  - final-deliverable review (interrupted, `IN_PROGRESS`)
    `.standards/docs/reviews/<cycle>/final-deliverable.md` `031e1199e8dbcde5`
  - context `.standards/CONTEXT.md` `0e940ffe605aecff`
- Behavior sources inspected in this pass, in `cafa54b` and at HEAD:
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
  selected again by the user for this pass. Technology style: Python, for the
  code examples.
- Project references: `NONE` (`.standards/project-references/documenter/` does
  not exist).

## Documentation Work and Evidence

Audiences: users who run pydelity from the command line or Python. Each surface
below was edited, saved, formatted and read back. Hashes are the final content.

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
- `artifacts/next_cycle_inputs.md` `52606ab0676af0cd`:
  - "Risks": the boxed-rule bullet now covers both rules, the neighbors, that
    `box_forms_differ` lists a box only when a verdict records it, copying from
    a neighbor, and that a neighbor's rotation is not in a page's fingerprint. A
    new bullet gives the neighbors' cost from the design (about 60% without the
    verifier, three quarters with it).
  - "Observations left for later": the implementation review's L17 (a box issue
    calls a missing ID "the container") and L18 (the pre-survey allowance on a
    large profile).
  - "Pushed to later steps": "Extracting a box's pages again (before assembly,
    step 4)", the repair pass the scope's non-goals send here. This answers the
    implementation review's note.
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

All commands ran from the repository root on macOS with the project's `.venv`
unless noted. Every check below was run in this pass against HEAD `0883e38` plus
this pass's edits.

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

`NONE` for documentation. Dependencies outside this role, none of which blocks
this gate:

- `AC-042` (CI on Linux, macOS and Windows) and `AC-045` (the 0.3.0 release pull
  request) happen after merge, as the scope says. CI has not run on `cafa54b`.
- `AC-061` and `AC-062` are the user's real runs on the changed requests, in new
  output folders or with `--overwrite`. Any issue they raise may need doc
  changes in a later rework.
- Final review resumes with frame 2 popped and must recheck this record and the
  documentation against the scope with `AC-069` to `AC-074`. Frame 1 then
  returns to synchronization.
- The re-review's L4 (the title of `next_cycle_inputs.md`) stays for the next
  cycle's start, as that review says.

## Resume and Conclusion

- Next: frame 2's rerun boundary is `DOCUMENTING`, so this gate pops frame 2 and
  resumes `REVIEWING_FINAL` (kind `FINAL_DELIVERABLE`) with
  `Handoff.Kind: RESUME`. Frame 1 (`RerunThrough` `REVIEWING_FINAL`, `ResumeAt`
  `SYNCHRONIZING`) stays. On a further rework, compare the hashes above with the
  current files first.
- Blocking question: `NONE`.
- The selected target and the full Documenter gate are both complete. Full
  documentation completion is not cycle completion or sign-off. See
  `.standards/STATE.md` for routing.
