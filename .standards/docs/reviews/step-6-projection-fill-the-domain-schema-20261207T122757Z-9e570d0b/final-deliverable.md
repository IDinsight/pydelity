<!-- STANDARDS
Artifact: REVIEW
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `ReviewKind`: `FINAL_DELIVERABLE`
`Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

This is the second pass. The first pass ended on 2026-12-08 with F-001 to F-005
open and routed to Architect (recovery frame 1, rerun through `DOCUMENTING`).
That frame came back on `bcfe424`. Then the user's rework (frame 1 again, owner
`DEVELOPING`, rerun through `TESTING`) changed three stop messages and the
package description, and came back here with `RESUME` on `b9d5751`. Both
returns are legal under the protocol's recovery rules: each frame's owner set
its rerun boundary, and the Full Verification Boundary holds (plan `COMPLETE`,
verification report `COMPLETE` with purpose `FULL`, on the current code).

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Recovery and outstanding obligations inactive. Current
  acceptance set: AC-001 to AC-036, AC-038, AC-041 to AC-050. Retired: AC-037
  (replaced by AC-038), AC-039 (by AC-047 and AC-048), AC-040 (by AC-049).
- Inputs at HEAD `b9d5751` on `tz6/step6`, clean tree (git blob, first 12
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
    `cd0521e01f72` (`COMPLETE`, on `34428ce`)
  - context `.standards/CONTEXT.md` `f1ed59cd42a7`
- Range: `main...HEAD`, merge base `477d215`. The first pass assessed `e7ac1c3`.
  Since then: the scope, design, plan and verification changes of the recovery,
  and `e7ac1c3..b9d5751` in `src`, `tests`, `scripts`, `docs`, `README.md` and
  `pyproject.toml` (69 files outside `.standards/`). The implementation review
  assessed the code through `1f5f866`. After it: `bcfe424` (docs, the reference
  generator, the `LedgerEntry.target` docstring), `bcf4aa9` (three stop
  messages), `f2e9f39` (the package description), `b9d5751` (tests of those
  messages).
- Source blobs assessed directly: `projecting/merging.py` `209694eb7713`,
  `projecting/validators.py` `acec01d1577a`, `projecting/places.py`
  `d9e196a7c0e8`, `assembling/llm.py` `07c089e8a6a5`, `surveying/survey.py`
  `21df36abfcdb`, `pyproject.toml` `5335b4999496`,
  `tests/pydelity/test_context_window.py` `5ae2f33c8ae5`. Docs:
  `guides/projection.md` `7b6d6ebfcce8`, `guides/models-and-providers.md`
  `33aeaca05ea0`, `README.md` `71b68eb39e03`, and the other pages the
  documentation record lists.
- Real-run folders: the eleven runs of the first pass, all made by pydelity 0.6.0
  on 2026-12-08 before the fixes, and `pydelity-output/guide_enseignant_lecture_tome1_ci_pulaar`
  (run `20261208T195336Z-87021b90`, `failed`, the long-PDF case behind work item
  10). No folder holds a run on the current code.
- User style `.standards/user-styles/reviewer/tony.md` `f522cb51e7db`: no
  backwards compatibility. Saved survey files no longer validating is not a
  finding. No compatibility code was found in the changed lines.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Session: this chat began with the Reviewer invocation and holds no authoring
  history. One helper agent, started fresh with the code and docs and no
  conclusions, checked the docs against the code. The authoring sessions'
  models are not known.
- The scope's review rule applies: a finding must make the delivered output
  wrong, lose money, fail a run, or break a function the acceptance review
  relies on, on input the release targets. Smaller problems are limitations.

## Contract and Evidence Assessment

"Tests" are Tester's formal evidence. "Diagnostics" are this review's runs (see
**Checks and Results**). For code the implementation review assessed and that
has not changed since `1f5f866`, its conclusions are kept: the only later source
changes are three message strings, one field docstring and the package
description, and the full suite passes on HEAD.

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001 placement, windows by record | Tests ("record window", "keyed-record context"); implementation review; diagnostics: new windows for the Japanese gazette and the IRS Arabic and Chinese notes | Supported. F-005 resolved at the code level (see F-005) |
| AC-002 validation, the fill | Tests ("fill", "nothing filled"); diagnostics: the eleven saved runs merged again | Supported. F-003 resolved: no `domain_invalid` issue in any of the eleven, root `other_text` is `[]` |
| AC-003, AC-004, AC-006, AC-007, AC-008 | Tests; implementation review | Supported |
| AC-005 verbatim, markers | Tests ("markers"); diagnostics: `_quote_problem` on real entries | Supported. F-002 resolved at the code level |
| AC-009 IDs | Tests; implementation review | Supported |
| AC-010 merge, combined lists | Tests ("combined lists", array-key scenarios); diagnostics | Supported. F-004 resolved on the saved runs |
| AC-011 identifying places | Tests ("identifying places"); diagnostics | Supported. F-001 resolved on the saved runs |
| AC-012 to AC-030 | Tests; implementation review; suite on HEAD | Supported |
| AC-031 reference pages | Diagnostics: `just lint` regenerates every page and leaves the tree unchanged; docs check (hand-written `projection-checks`, `window_uncited`, `ranges`, `pages_as_text` text) | Supported |
| AC-032 guide, sidebar, README, package description | Diagnostics: `just docs-build`; `just build` (description 269 characters, `twine check --strict`); docs check (`guides/projection.md` in full) | Supported. The `costs.md` chain-window example is a limitation |
| AC-044 docs for requests too long | Docs check (`models-and-providers.md` "Large PDFs", the other changed guides, every quoted stop message) | Supported. No page says a request stops when its text fits. The FAQ's "only" is a limitation |
| AC-033, AC-045 mocked tests | Tests; suite on HEAD | Supported |
| AC-034 quality gates | Diagnostics: `just lint`, the suite and doctests, `just build`, wheel smoke test, `just docs-build` | Supported. CI's Python 3.14 job not run here |
| AC-035, AC-036 | Implementation review; docs check of every added line in `README.md`, `docs`, `scripts`, `src`, `pyproject.toml` since `e7ac1c3` | Supported, no process term |
| AC-041, AC-043, AC-047, AC-048, AC-049, AC-050 | Tests; implementation review | Supported. The survey verifier cut is a limitation (below) |
| AC-042 text too long stops; messages name a setting | Tests ("text too long", "one-page range", "two-page window"); diagnostics: the three messages and `AdvancedConfig` | Supported. The survey has no `advanced.survey.model`, so `model` is right; `advanced.assembly` and `advanced.schema` have `model` |
| AC-038 real runs accepted by the user | None on the current code | **Material gap** (below) |
| AC-046 long-PDF real run accepted by the user | None on the current code; the Pulaar folder holds a failed run from before work item 10 | **Material gap** (below) |

Technical acceptance criteria: the implementation review found them held on
`1f5f866`; nothing they cover changed since. The diagnostics below confirm the
merge, fill and quote criteria (AC-002, AC-005, AC-010, AC-011) on the eleven
real documents' saved answers. The survey verifier cut differs from AC-047's
"lists the same checks a whole answer would" (see limitations).

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on HEAD `b9d5751`, clean
tree, macOS, Python 3.13.9 from `.venv`, 2026-12-09. No provider or network call
was made. Scripts are in `/private/tmp/claude-501/s/173923401767/scratchpad/fr/`.

- `node .standards/bin/check.mjs`: passed.
- `.venv/bin/pytest --numprocesses auto -q -p no:randomly tests`: exit 0, 535
  passed. `.venv/bin/pytest --doctest-modules src -q -p no:randomly`: 87 passed,
  1 skipped.
- `just lint`: exit 0 (run outside the sandbox, which blocks uv's cache).
  Reference pages regenerated; `git status --porcelain` empty afterward, so
  CI's stale-page check passes.
- `just build`: exit 0; `twine check --strict` passed for the wheel and sdist;
  the 512-character check passed. `tomllib` gives a 269-character description
  that names filling the domain schema with the document's content.
- `.venv/bin/python scripts/smoke_installed_wheel.py --wheel dist/pydelity-0.6.0-py3-none-any.whl`:
  13 of 13 passed.
- `just docs-build`: exit 0, 44 pages built, "Checked local links and fragments
  in 44 HTML pages". The two `i18n` warnings come from content config this work
  did not touch.
- Stop messages: `assembling/llm.py:428-430` and `:1484-1487`,
  `surveying/survey.py:517-519`. `AdvancedConfig` has `assembly.model` and
  `schema.model`; `SurveyConfig` has no `model`, and `Config.survey_model` reads
  `model`. Tester's scenarios 10, 11 and 19 assert each message in full.
- `remerge.py`: for each of the eleven saved real runs, loads `document.json`,
  `schema_notes.json` and every kept answer in `projection/`, orders the answers
  by their earliest cited place, and merges them with the current
  `merge_answers`, then lists coverage with `coverage_sections`. The windows are
  the old ones, so this checks the merge and fill rules, not placement:
  - `gpf_math`: no issue (was 57 `values_differ` and one `domain_invalid`).
    Table 4 `meets_descriptors` 278 rows (was 17); `other_text` `[]`;
    `key_knowledge_skills` 123, `grade_descriptor_tables` rows 881, `glossary`
    108, as before.
  - `gpf_reading`: 3 `values_differ`, all `listening_examples/*/criteria` across
    two windows (the F-005 case, which the new windows address). Table 4: 76
    rows (was 8). `complexity_grades/0/notes_paragraphs` holds both paragraphs
    (was `[]`).
  - `imnci`: no issue (was 25 `values_differ`). Page 6's
    `parts/4/classification_rows`: 3 rows (was 1).
  - CAPS: no issue (was 86 and one `domain_invalid`). `time_blocks` 15,
    `activity_lists` 5, `skill_groups` 30, `content_groups` 187,
    `informal_suggestions` 94, `formal_activities` 129: every record the
    answers gave.
  - Afrikaans workbook: 15 `values_differ` (was 483). `exercises` 264,
    `photo_sequence` 199, `rows` 33, `questions` 31, `plan_rows` 20: every
    record given. In `week_overviews`, 4 of 60 lists are `[]`, all
    `mental_maths_description` and `what_to_look_out_for` of the two
    introductory weeks, which have none. 14 of the issues are real differences
    in printed values (ISBN, version, series name, categories, games). The
    fifteenth is `written_assessments/4/other_text`, keyed by `text`, where one
    answer gives the running label "WEEK • WEEK 4" from two pages: equal keys
    are one item, as the design says for arrays keyed by fields.
  - Wolof: one `values_differ` (`competence_framework.heading`, the F-005
    case), no `domain_invalid`.
  - The five test runs: no issue in any (the Japanese gazette's `issue` and the
    slide deck's `listed_programs` now get the fill's empty value). The slide
    deck's `example_questions` hold 14 questions in 6 lists (were lost).
- Windows (`make_windows` on the current notes, no request):
  - Japanese gazette: the promulgation units `u-p0000-005` to `-008` are one
    window, `part:u-p0000-005` at
    `/properties/cabinet_orders/items/properties/promulgation`, with the order's
    heading `u-p0000-010` as context, so the model can give the order's key.
  - IRS Arabic and Chinese: the mission label and text `u-p0000-026` and `-027`
    are one window at the mission object.
- Quotes (`_quote_problem` on real places with `entry_markers`):
  `"•"` and `"• "` pass on `imnci` `u-p0001-007.1` and the W-9's
  `u-p0001-004`; `"3.1"`, `"3.1 GRADE R"` and `"GRADE R"` pass on CAPS
  `u-p0035-002`; `"1.1"` passes on the CAPS contents entry `u-p0005-003.2`;
  `"1"` passes on the Afrikaans exercise `u-p0045-005`. Quotes that are not in
  the text (`"•  Ask"`, `"1 Omkring."`) still fail.
- `estimate` on each saved folder's `run.json` settings (writes nothing, calls
  no model; folder contents hashed before and after, unchanged): no step is
  reused, because the saved survey files no longer validate, so each rerun is a
  full run. Expected: `imnci` $45.78, `gpf_math` $86.94, `gpf_reading` $95.14,
  CAPS $69.98, Afrikaans $108.73, Wolof $27.28, Pulaar $96.56, IRS Arabic
  $1.70, IRS Chinese $1.34, Japanese gazette $0.85, W-9 $4.48, slide deck
  $6.98.
- Docs check (helper agent, fresh, read-only, no network; its scratch files in
  `/private/tmp/claude-501/s/173923401767/scratchpad/docs-agent/`): read
  `guides/projection.md` in full and the changed lines of every other guide, the
  FAQ, `first-survey.md`, README and the description against the code; ran
  `merge_answers` on made-up answers for IDs, `$n`, combined lists, `null`
  giving way, `values_differ` and the `domain_invalid` text; regenerated the
  reference pages into its scratch folder (same as committed apart from
  whitespace). Every quoted stop message matches the code, and no page names
  `survey_model`, `assembly_model` or `schema_model`. It found two mistakes,
  which I checked and record as limitations: `faq.md:315-318` and
  `guides/costs.md:276-277`. It could not check how pydantic_ai classifies a
  real provider's PDF size or page-count rejection, the tax-form example
  outputs, or how `report.html` looks.
- Not run: CI's Python 3.14 job; `prek` (its hooks are the lint, format and
  STANDARDS checks above, which passed; Tester's run on the same code passed);
  real providers.
- Superseded: the first pass's runs on `e7ac1c3`.

## Findings

No open findings. F-001 to F-005 are resolved in this pass. Each was a design
rule, corrected by Architect, built by Developer, tested by Tester, and
reassessed in the implementation review's fourth pass.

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
  "identifying places" scenario covers it.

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
  markers and numbers shows only in a real run (AC-038).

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
  Tester's "fill" and "nothing filled" scenarios cover it.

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
  "combined lists" scenario covers it.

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
  (AC-038).

## Questions, Limitations, and Later Dependencies

- **AC-038 and AC-046, material gap (blocks this gate).** Both rest on the
  user's review and acceptance of real runs through projection on Anthropic
  models, with each run's spend from `cost.jsonl`: AC-038 on PDFs covering a
  two-column right-to-left PDF, a Chinese or Japanese PDF, a tax or fillable
  form, a slide deck or image-heavy PDF, and CAPS; AC-046 on the Pulaar guide or
  another PDF whose whole-PDF request passes the context window. No run on the
  current code exists, and the eleven earlier runs were made before F-001 to
  F-005 were fixed, so they cannot support acceptance. Earlier phases recorded
  these as "at sign-off", but the protocol forbids sign-off readiness while any
  current AC lacks evidence, and this gate cannot pass with them open. No role
  can make the evidence: real runs use the user's keys only with their
  go-ahead, and the acceptance is the user's. Required: run folders on HEAD
  `b9d5751` or a successor that changes no code, covering the five kinds and a
  long PDF, and the user's stated acceptance. Each rerun is a full run (see the
  estimates above): the five small test PDFs and CAPS come to about $85, and the
  Pulaar guide about $97. Next check: confirm the kinds are covered and that
  each run completed projection on the code under review, read the spend from
  each `cost.jsonl`, recheck F-002 (markers and numbers filled) and F-005 (the
  promulgation and the IRS mission in their own fields), and record the user's
  acceptance.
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
    never split (page extraction, page-break verification, projection,
    translation), still stop with the provider's error and name no setting
    (Tester's note). The user's rework named only the three messages that
    named `Config` properties.
  - The implementation review's other limitations (bridging records, arrays
    that change to places, chain windows stopping after a failing window, the
    text form's retries, survey range details, AC-045 depth, old run folders)
    stand; none changed since `1f5f866`.
  - Example estimates and messages in the docs come from Documenter's stand-in
    runs.
  - **FAQ "only"** (`faq.md:315-318`, "What if my PDF is too long for the
    model?"): it says the run stops only when the text alone is too long or one
    survey page or two chain pages still are, then "choose a model with a
    larger context window for that step". A chain verifier's request that is
    too long, a request that is never split, and a PDF the provider rejects for
    its size or page count also stop the run, and the survey has no model of
    its own. `guides/models-and-providers.md:280-295`, which the answer links,
    says all of this correctly. No output, spend or run depends on it. The user
    asked for it to be fixed (2026-12-09); routed to Documenter as user rework.
  - **Chain-window example** (`guides/costs.md:276-277`): `u-p0003-007, page
    indexes 0 to 2` cannot occur, since the target holds PDF page indexes
    (`assembling/llm.py:784-785`) and that unit starts on index 3.
    `reference/cost-jsonl.md` gives a consistent example. The user asked for
    it to be fixed (2026-12-09); routed to Documenter as user rework.
- Earlier dependencies resolved: AC-031, AC-032 and AC-044 (Documenter) have
  current evidence. Permitted later dependencies: `NONE`.

## Progress and Conclusion

- Done: inputs reconciled since the first pass; F-001 to F-005 reassessed on the
  current code and the eleven saved real runs, and resolved; the stop messages
  and the package description checked; quality gates run on HEAD; the docs
  checked against the code; estimates for the reruns.
- Gate: not passed. No open finding, but AC-038 and AC-046 have no evidence on
  the current code, and only the user can give it.
- The user's answer (2026-12-09): they will make the real runs as part of this
  final review, after the docs update. They also asked Documenter to update the
  docs, including the FAQ "only" and the chain-window example above. Routed as
  `USER_REWORK` (`DOCUMENTATION`) to `DOCUMENTING`, recovery frame 1 with
  `ResumeAt` `REVIEWING_FINAL`. The blocking question is cleared; AC-038 and
  AC-046 stay a material gap until the runs and the acceptance arrive.
- Next action on resume: reconcile the Documenter's changes (the FAQ answer,
  the `costs.md` example and anything else it changed) against the code and
  rerun `just lint` and `just docs-build`. Check that `src`, `tests` and
  `pyproject.toml` are unchanged since `b9d5751` (else reconcile them). Then,
  for each new
  run folder: the PDF's kind, pydelity's commit or version, `status`
  `completed` with projection in `steps`, the spend from `cost.jsonl`, F-002
  (list markers and section or exercise numbers filled where the schema has
  them) and F-005 (the Japanese promulgation filled, each IRS mission's label
  and text in their own fields), and any new `values_differ`, `domain_invalid`
  or `window_uncited` issue. Record the user's acceptance of each, then apply
  the full gate and hand off to Synchronizer.
- Plain-language summary: the work cannot move on yet, but nothing is broken.
  The five problems from the first real runs are fixed. Merging the saved
  answers again with the new rules keeps every table row and list item (the
  GPF math framework's Table 4 now keeps all 278 rows), combines lists spread
  over several parts (the Afrikaans workbook's paragraphs are back), and gives
  `domain.json` a value for every required field, so it passes its own schema.
  List markers and section numbers now pass the word-for-word check, and a
  record split over several pieces is now sent in one request. Tests, lint,
  build and docs all pass. The docs match the code apart from two small slips
  (one FAQ sentence and one example), noted for later. What is missing is your
  acceptance of real runs on the fixed code: the five kinds of PDF the scope
  names and one long PDF. The old runs predate the fixes. Each rerun redoes the
  whole pipeline because the saved surveys no longer load: about $85 for the
  five small test PDFs and CAPS, and about $97 for the Pulaar guide.
