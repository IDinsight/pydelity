<!-- STANDARDS
Artifact: REVIEW
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `ReviewKind`: `FINAL_DELIVERABLE`
`Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

This is the third pass. The first pass ended on 2026-12-08 with F-001 to F-005
open and routed to Architect. The second pass, on `b9d5751`, resolved them and
blocked on AC-038 and AC-046. The user then asked for a docs update (the FAQ's
"only" and the `costs.md` chain-window example, both limitations of the second
pass) before making the real runs, routed as `USER_REWORK` to `DOCUMENTING`
(recovery frame 1, `ResumeAt` `REVIEWING_FINAL`). Documenter passed its full
gate and returned with `RESUME` on `0a7ac34`, popping the frame. That return is
legal: the frame's owner had `RerunThrough` `NONE` and nothing between
`DOCUMENTING` and `REVIEWING_FINAL` needed a rerun. The Full Verification
Boundary still holds (plan `COMPLETE`, verification report `COMPLETE` with
purpose `FULL`, and no code changed since either).

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Recovery and outstanding obligations inactive. Current
  acceptance set: AC-001 to AC-036, AC-038, AC-041 to AC-050. Retired: AC-037
  (replaced by AC-038), AC-039 (by AC-047 and AC-048), AC-040 (by AC-049).
- Inputs at HEAD `0a7ac34` on `tz6/step6`, clean tree (git blob, first 12
  characters):
  - scope `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `482815d293b4`
  - design `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `f3ab1cedc2d2`
  - plan `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `3c8ba2684f7d` (`COMPLETE`, DEV-001 to DEV-019 `DONE`)
  - verification `.standards/docs/verification/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `9ef211d4e164` (`COMPLETE`, `REVERIFY`, `FULL`)
  - implementation review `.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md`
    `321e0fb45eb2` (`COMPLETE`, fourth pass on `1f5f866`)
  - documentation record `.standards/docs/documentation/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `ff31a941ee1d` (`COMPLETE`, current pass on `24035ed` plus three pages)
  - context `.standards/CONTEXT.md` `f1ed59cd42a7`
  - docs changed in this rework: `faq.md` `f72514c311cc`, `guides/costs.md`
    `d3a8c47c9a0a`, `guides/models-and-providers.md` `70ece1edad21`
- Range: `main...HEAD`, merge base `477d215`. Since the second pass (`b9d5751`):
  `bda9af0` and `24035ed` (this report and `STATE.md`), `0a7ac34` (the three
  docs pages, the documentation record and `STATE.md`). `git diff --quiet
  b9d5751 HEAD -- src tests scripts pyproject.toml uv.lock README.md` succeeds,
  so no code, test, script, configuration, lock file or README change since the
  second pass.
- Source read in this pass to check the docs: `assembling/llm.py`
  `07c089e8a6a5`, `surveying/survey.py` `21df36abfcdb`, `proposing/llm.py`
  `e6a55d2487c8`, `config/schemas.py` `ecfbfe4c9b47`, `translating/llm.py`
  `6d427412e260`, `projecting/llm.py` `28e5f8cdb3e8`, `extracting/llm.py`
  `3711fd124efb`, `verifying/llm.py` `18968f493c40`. The second pass's source
  blobs are unchanged.
- Real-run folders: no `run.json` under `pydelity-output/` or elsewhere in the
  repository was written after 2026-12-08 16:00. The newest are the eleven runs
  of the first pass and the failed Pulaar run (`20261208T195336Z-87021b90`), all
  made before F-001 to F-005 were fixed. No folder holds a run on the current
  code.
- User style `.standards/user-styles/reviewer/tony.md` `f522cb51e7db`: no
  backwards compatibility. Saved survey files no longer validating is not a
  finding. No compatibility code in the changed lines.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Session: this chat began with the Reviewer invocation and holds no authoring
  history. No helper agent was used in this pass. The authoring sessions'
  models are not known.
- The scope's review rule applies: a finding must make the delivered output
  wrong, lose money, fail a run, or break a function the acceptance review
  relies on, on input the release targets. Smaller problems are limitations.

## Contract and Evidence Assessment

"Tests" are Tester's formal evidence. "Diagnostics" are this review's runs (see
**Checks and Results**). No code changed since the second pass, so its
dispositions for code-backed ACs stand, and the suite passes again on HEAD.

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001 placement, windows by record | Tests ("record window", "keyed-record context"); implementation review; second-pass diagnostics on the Japanese gazette and the IRS Arabic and Chinese notes | Supported. F-005 resolved at the code level |
| AC-002 validation, the fill | Tests ("fill", "nothing filled"); second-pass diagnostics (eleven saved runs merged again) | Supported. F-003 resolved |
| AC-003, AC-004, AC-006, AC-007, AC-008 | Tests; implementation review | Supported |
| AC-005 verbatim, markers | Tests ("markers"); second-pass diagnostics (`_quote_problem` on real entries) | Supported. F-002 resolved at the code level |
| AC-009 IDs | Tests; implementation review | Supported |
| AC-010 merge, combined lists | Tests ("combined lists", array-key scenarios); second-pass diagnostics | Supported. F-004 resolved |
| AC-011 identifying places | Tests ("identifying places"); second-pass diagnostics | Supported. F-001 resolved |
| AC-012 to AC-030 | Tests; implementation review; suite on HEAD | Supported |
| AC-031 reference pages | `just lint` regenerates every page and leaves the tree unchanged | Supported |
| AC-032 guide, sidebar, README, package description | `just docs-build`; second-pass `just build` (description 269 characters, `twine check --strict`); `costs.md:277` checked against `llm.py:784-785` | Supported. The chain-window example now reads `u-p0003-007, page indexes 3 to 5`, which the target can hold |
| AC-044 docs for requests too long | `faq.md:309-334` and `models-and-providers.md:198-313` read in full against the code (see Checks) | Supported. The FAQ lists every case that stops the run and names the right setting for each |
| AC-033, AC-045 mocked tests | Tests; suite on HEAD | Supported |
| AC-034 quality gates | `just lint`, the suite and doctests, `just docs-build` on HEAD; second-pass `just build` and wheel smoke test on the same code | Supported. CI's Python 3.14 job not run here |
| AC-035, AC-036 | Second-pass check of every added line since `e7ac1c3`; this pass's search of every line `0a7ac34` adds under `docs/` | Supported, no process term |
| AC-041, AC-043, AC-047, AC-048, AC-049, AC-050 | Tests; implementation review | Supported. The survey verifier cut is a limitation (below) |
| AC-042 text too long stops; messages name a setting | Tests ("text too long", "one-page range", "two-page window"); the three messages; `models-and-providers.md:269-277` quotes the outline message in full | Supported |
| AC-038 real runs accepted by the user | None on the current code | **Material gap** (below) |
| AC-046 long-PDF real run accepted by the user | None on the current code; the Pulaar folder holds a failed run from before work item 10 | **Material gap** (below) |

Technical acceptance criteria: the implementation review found them held on
`1f5f866`, and nothing they cover changed since. The second pass confirmed the
merge, fill and quote criteria (AC-002, AC-005, AC-010, AC-011) on the eleven
real documents' saved answers. The survey verifier cut differs from AC-047's
"lists the same checks a whole answer would" (see limitations).

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on HEAD `0a7ac34`, clean
tree, macOS, Python 3.13 from `.venv`, 2026-12-09. No provider or network call
was made.

- `node .standards/bin/check.mjs`: passed, before the work and before the
  handoff.
- `just lint`: the sandboxed run failed at once (`uv` could not create a
  temporary file in `~/.cache/uv`, "Operation not permitted"); unsandboxed, exit
  0. Reference pages regenerated, prettier, markdownlint, STANDARDS check, ruff,
  ruff format (148 files unchanged), ty, interrogate (100%) and zizmor (no
  findings) passed. `git status --porcelain` empty afterward.
- `just docs-build` (unsandboxed, for `pnpm`): exit 0, "Checked local links and
  fragments in 44 HTML pages", which covers the FAQ's link to `#large-pdfs`. The
  two warnings are the existing `i18n` content-config ones.
- `.venv/bin/pytest --numprocesses auto -q -p no:randomly tests`: 535 passed.
  `.venv/bin/pytest --doctest-modules src -q -p no:randomly`: 87 passed, 1
  skipped.
- FAQ stop list (`faq.md:317-334`) against the code, case by case:
  - Text too long for the outline, the domain schema or the verifier of either:
    the outliner and its verifier (`assembling/llm.py:1105`, `:1700`) and the
    mapper, proposer and their verifiers (`proposing/llm.py:267`, `:351`, `:464`,
    `:574`) all go through `run_with_pdf_or_text`, which raises `AssemblyError`
    or `SchemaError` when the text form is too long too (`llm.py:1478-1487`).
  - One page of the survey or its verifier: `survey.py` returns the error for a
    too-long range from both the survey and the verifier request (`:317`,
    `:362`) and raises `_cannot_cut` for a one-page range (`:224-225`).
  - A window of two pages of a chain: `_InWindows.ask` calls `_cut_in_two`
    (`llm.py:278-281`), which raises `_cannot_cut` at two pages (`:497-500`).
  - Assembly's verifier about a chain: `_review_chain` (`llm.py:607`) catches no
    `ProviderError`, so the provider's error stops the run.
  - Requests never split: the arbiter and decision verifier
    (`llm.py:992`, `:1600`), the simplifier and plain verifier (`:1160`,
    `:1775`), translation (`translating/llm.py:97`, `:170`), projection
    (`projecting/llm.py:222`, `:285`), page extraction (`extracting/llm.py:175`)
    and page-break verification (`verifying/llm.py:146`) have no
    `context_window_exceeded` handling. No other request site exists in `src`.
  - A PDF rejected for its size or page count: every handling site re-raises a
    `ProviderError` that is not `context_window_exceeded` (`llm.py:1464-1465`,
    `survey.py:317-318`, `:362-363`), so such a rejection stops the run.
  - Settings: every step but the survey has `advanced.<step>.model`
    (`config/schemas.py:267`, `:307`, `:371`, `:412`, `:455`, `:525`), and
    `survey_model` reads only `model` (`:764-767`), so "Use `model` for the
    survey, and the step's own setting for the other steps" is right.
- "Large PDFs" (`models-and-providers.md:267-302`): the quoted outline message
  matches the string `llm.py:1484-1487` builds with `where` "Outline,
  outliner", the step `assembly` and `anthropic:claude-opus-5-5`. The survey and
  chain messages it describes match `survey.py:517-519` and `llm.py:428-430`.
  The FAQ and this section say the same thing.
- `costs.md:277`: the target is `f"{unit_id}, page indexes {first} to {last}"`
  with PDF page indexes (`llm.py:784-785`). A unit `u-p0003-...` starts on page
  index 3, as `reference/cost-jsonl.md:52` (`u-p0000-002, page indexes 0 to 2`)
  confirms for index 0, so a first window `3 to 5` can occur.
- Process and style search of every added line under `docs/` in
  `b9d5751..HEAD` for `AC-`, `DEV-`, `DOC-`, `F-0`, STANDARDS, recovery, role
  names, semicolons, em dashes, "wins over", "simply" and British spellings: no
  hit.
- Run folders: `find . -name run.json -newermt '2026-12-08 16:00'` (excluding
  `.venv` and `node_modules`) found none. The run folders under
  `pydelity-output/` were last written on 2026-12-08.
- Reused from the second pass, still applicable because no code, test, script,
  configuration or README changed: `just build` (exit 0, `twine check
  --strict`, 512-character check), the wheel smoke test (13 of 13), the
  `remerge.py`, window and quote diagnostics on the saved real answers, the
  stop-message checks, and the rerun estimates (`imnci` $45.78, `gpf_math`
  $86.94, `gpf_reading` $95.14, CAPS $69.98, Afrikaans $108.73, Wolof $27.28,
  Pulaar $96.56, IRS Arabic $1.70, IRS Chinese $1.34, Japanese gazette $0.85,
  W-9 $4.48, slide deck $6.98).
- Not run: CI's Python 3.14 job; `prek` (its hooks are the lint, format and
  STANDARDS checks above, which passed); real providers.

## Findings

No open findings. F-001 to F-005 were resolved in the second pass and stay
resolved: no code changed since.

### F-001 — Items that share one cited place are merged even when they cite different rows

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** first pass: design **Merge** (records sharing any place are one
  item), `merging.py` `8f212599ffba` `_groups`. AC-011.
- **Failure case:** `imnci` page 6's three classification rows each cite the
  shared label `u-p0006-007` and were merged into one; `gpf_math` Table 4 kept
  17 of 278 rows.
- **Impact:** rows and list items lost from `domain.json`, with misleading
  `values_differ` issues.
- **Evidence:** the first pass's saved runs and counts.
- **Smallest correction:** tell items apart by identifying places; never merge
  items of one answer.
- **Reassessment:** resolved on `b9d5751`. The design's **Merge** now computes
  identifying places within an answer and never merges items of one answer;
  `merging.py` applies it. Merged again from the saved answers: `imnci` page 6
  has 3 rows, Table 4 has 278 rows in `gpf_math` and 76 in `gpf_reading`,
  CAPS and the Afrikaans workbook keep every record the answers gave, and no
  `values_differ` issue anywhere has all its values from one window except the
  Afrikaans running label, which is an array keyed by `text`. Tester's
  "identifying places" scenario covers it. Unchanged on `0a7ac34`.

### F-002 — A quote of a leading marker or number can never pass, so list markers and section numbers are lost

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** first pass: design **Checks**, `validators.py` `8e3eae74f65b`
  `_quote_problem`, `comparison_form`. AC-005.
- **Failure case:** a quote `"•"` of an entry's marker, or `"3.1"` from "3.1
  GRADE R", was never in the compared text, or was empty once compared.
- **Impact:** list markers and section and exercise numbers `null`; paid
  retries.
- **Evidence:** the first pass's runs and `comparison_form` results.
- **Smallest correction:** check quotes against the printed lines with markers,
  whitespace-free; keep the marker-free form as a second rule.
- **Reassessment:** resolved at the code level on `b9d5751`. Places' printed
  lines now include the entry marker, and a quote passes by the whitespace-free
  or the comparison rule (`validators.py` `_quote_problem`). On the real
  documents, `"•"`, `"3.1"`, `"1.1"` and `"1"` pass and quotes not in the text
  still fail. Tester's "markers" scenario covers it. Whether models now give
  markers and numbers shows only in a real run (AC-038). Unchanged on
  `0a7ac34`.

### F-003 — A required array that nothing is placed in is left out, so `domain.json` fails its schema

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** first pass: design **Merge**, no rule for a required property
  no window fills. AC-002, AC-016.
- **Failure case:** root `other_text`, required, placed by no notes entry.
- **Impact:** `domain.json` failed its own schema in every run.
- **Evidence:** the first pass's `domain_invalid` issues.
- **Smallest correction:** fill each required property no answer gave with the
  empty value its schema allows.
- **Reassessment:** resolved on `b9d5751`. The design's fill and `merging.py`
  `_fill` give `null`, `[]` or an object of empty values. Merged again, none of
  the eleven runs has a `domain_invalid` issue; `other_text` is `[]`, and the
  Japanese gazette's `issue` and the slide deck's `listed_programs` are filled.
  Tester's "fill" and "nothing filled" scenarios cover it. Unchanged on
  `0a7ac34`.

### F-004 — Lists of values from several windows are not combined, so an earlier empty or partial list replaces the rest

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** first pass: design **Merge** (the earliest window's value is
  kept). AC-010.
- **Failure case:** `gpf_reading` `complexity_grades/0/notes_paragraphs` kept an
  earlier `[]`; the Afrikaans workbook lost 258 paragraphs in 63 lists; the
  slide deck lost 14 questions.
- **Impact:** paragraphs and questions missing from `domain.json`.
- **Evidence:** the first pass's runs.
- **Smallest correction:** combine arrays holding no record, item by item.
- **Reassessment:** resolved on `b9d5751`. The design's **Merge** combines such
  arrays and never raises `values_differ` for one. Merged again:
  `notes_paragraphs` holds both paragraphs, 56 of the Afrikaans workbook's 60
  week lists hold content and the other 4 are genuinely empty, the slide deck
  keeps all 14 questions, and no `values_differ` issue names a list. Tester's
  "combined lists" scenario covers it. Unchanged on `0a7ac34`.

### F-005 — A record split over several windows cannot be filled, so its content is dropped or copied into the wrong field

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** first pass: design **Placement and windows** and **Checks**
  (`shape` held every answer to `required`). AC-001.
- **Failure case:** the Japanese gazette's promulgation in four one-unit
  windows without the order's key; the IRS mission label and text in two
  windows.
- **Impact:** content dropped or copied into the wrong field, with no issue.
- **Evidence:** the first pass's answers and send-backs.
- **Smallest correction:** send a record's parts in one window; let `shape`
  leave `required` to the merge and the fill; list an answer that cites none of
  its window's units.
- **Reassessment:** resolved at the code level on `b9d5751`. The design's window
  entries gather part entries inside one record, `shape` no longer holds
  `required`, keyed-record context gives the nearest records' headings, and
  `window_uncited` lists answers that cite nothing. On the current notes, the
  promulgation is one window with the order's heading as context, and each IRS
  mission is one window. Tester's "record window" and "keyed-record context"
  scenarios cover it. What the model now answers shows only in a real run
  (AC-038). Unchanged on `0a7ac34`.

## Questions, Limitations, and Later Dependencies

- **AC-038 and AC-046, material gap (blocks this gate).** Both rest on the
  user's review and acceptance of real runs through projection on Anthropic
  models, with each run's spend from `cost.jsonl`: AC-038 on PDFs covering a
  two-column right-to-left PDF, a Chinese or Japanese PDF, a tax or fillable
  form, a slide deck or image-heavy PDF, and CAPS; AC-046 on the Pulaar guide or
  another PDF whose whole-PDF request passes the context window. No run on the
  current code exists. The user said (2026-12-09) they would make these runs as
  part of this final review, after the docs update, and the docs update is now
  done. No role can make the evidence: real runs use the user's keys only with
  their go-ahead, and the acceptance is the user's. Blocking question persisted
  in `Active Work.BlockedOn`.
  - Required: run folders made on HEAD `0a7ac34`, or a successor that changes
    nothing in `src`, `pyproject.toml` or `uv.lock`, covering the five kinds and
    a long PDF, and the user's stated acceptance of each. The saved runs used
    `irs_pub1_arabic.pdf` (right-to-left), `irs_pub1_chinese_simplified.pdf` or
    `japan_official_gazette_2019_extra_9.pdf` (Chinese or Japanese),
    `irs_form_w9.pdf` (form), `bls_navigating_slides.pdf` (slide deck),
    `data/caps_english_hl_grade_3_fs.pdf` (CAPS) and
    `data/guide_enseignant_lecture_tome1_ci_pulaar.pdf` (long PDF). Each rerun is
    a full run: about $85 for the five small PDFs and CAPS, about $97 for the
    Pulaar guide.
  - The package version is still 0.6.0, so `pydelity_version` cannot tell new
    runs from old ones. New runs are told apart by `started_at` after
    2026-12-09 09:11 (`b9d5751`, the last code change) and a new `run_id`.
  - Next check on each new folder: the PDF's kind, `started_at` and `run_id`,
    `status` `completed` with projection in `steps`, the spend from
    `cost.jsonl`, F-002 (list markers and section or exercise numbers filled
    where the schema has them), F-005 (the Japanese promulgation filled, each
    IRS mission's label and text in their own fields), and any new
    `values_differ`, `domain_invalid` or `window_uncited` issue. For the Pulaar
    run, whether it needed page ranges, chain windows or text in place of the
    PDF (`pages_as_text`). Then record the user's acceptance.
- Limitations, not findings under the scope's rule:
  - **Survey verifier cut** (implementation review, `s7_cut_hides_failures.py`):
    when a whole survey answer is kept and its verifier request is too long,
    the verifier's ranges are cut from that answer, and a failure on a page
    past the end of the PDF is clipped away without a review issue. This
    differs from AC-047's criterion "lists the same checks a whole answer
    would". The output is not wrong (the clipped data names pages that do not
    exist), no money is lost and the run finishes, and it needs a whole survey
    that fits with a verifier that does not, so it stays a limitation.
  - **Repeated key values in one answer:** in an array keyed by fields, two
    items one answer gives with equal keys are one item, as the design says
    (the Afrikaans running label "WEEK • WEEK 4" on two pages). Only repeated
    labels were affected in the eleven runs.
  - **Other too-long stops:** a chain verifier request, and requests that are
    never split, still stop with the provider's error and name no setting in
    their message. The docs now list each such stop and say which setting to
    change, so a user can act on it.
  - The implementation review's other limitations (bridging records, arrays
    that change to places, chain windows stopping after a failing window, the
    text form's retries, survey range details, AC-045 depth, old run folders)
    stand; none changed since `1f5f866`.
  - Example estimates and messages in the docs come from Documenter's stand-in
    runs.
  - How pydantic_ai classifies a real provider's PDF size or page-count
    rejection, as against a context-window rejection, is not observed here; it
    shows only with a real provider.
- Resolved since the second pass: the **FAQ "only"** limitation
  (`faq.md` now lists every stop and its setting) and the **chain-window
  example** limitation (`costs.md:277` now uses page indexes 3 to 5). Both
  checked against the code above.
- Earlier dependencies resolved: AC-031, AC-032 and AC-044 (Documenter) have
  current evidence. Permitted later dependencies: `NONE`.

## Progress and Conclusion

- Done in this pass: inputs reconciled since `b9d5751` (only three docs pages,
  the documentation record, this report and `STATE.md` changed); the FAQ stop
  list, "Large PDFs" and the `costs.md` example checked line by line against
  the code; `just lint`, `just docs-build`, the suite and doctests run on HEAD;
  every added docs line searched for process terms; run folders searched for
  runs on the current code (none).
- Gate: not passed. No open finding and no docs gap, but AC-038 and AC-046 have
  no evidence on the current code, and only the user can give it.
- Blocking question (in `Active Work.BlockedOn`): the user makes the real runs
  for AC-038 and AC-046 on the current code and reports the run folders and
  whether they accept each run.
- Next action on resume: clear `BlockedOn` once the answer is in. Check that
  `src`, `pyproject.toml` and `uv.lock` are unchanged since `b9d5751` (else
  reconcile them and rerun the checks). Apply the next check above to each new
  run folder, record the spend and the user's acceptance under AC-038 and
  AC-046, recheck every input identity, then apply the full gate and hand off to
  Synchronizer. A problem a run shows goes to its owner as a finding first.
- Plain-language summary: the work cannot move on yet, but nothing is broken.
  The docs fix you asked for is in and correct: the FAQ answer now lists every
  way a run can stop on a PDF that is too long, with the setting to change for
  each, and the cost guide's example now uses page numbers that can really
  occur. Tests, lint and the docs build all pass, and no code changed since the
  last check. What is missing is your acceptance of real runs on the fixed code:
  the five kinds of PDF the scope names (a right-to-left PDF, a Chinese or
  Japanese PDF, a form, a slide deck and CAPS) and one long PDF such as the
  Pulaar guide. The old runs were made before the fixes. Each rerun redoes the
  whole pipeline: about $85 for the five small PDFs and CAPS, and about $97 for
  the Pulaar guide.
