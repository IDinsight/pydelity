<!-- STANDARDS
Artifact: REVIEW
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `ReviewKind`: `FINAL_DELIVERABLE`
`Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

This is the fourth pass. The third pass (2026-12-09, on `0d436e8`) left F-005
to F-008 open and routed them to Architect as recovery frame 1 (`ResumeAt`
`REVIEWING_FINAL`). Since then the user reworked the step twice inside that
frame: the bilingual and list-heading rules (AC-052 to AC-056, AC-051 retired),
then whole-record windows in place of per-section windows, then the merge fixes
for one answer's keyed records and window order (DEV-029). Architect, Developer,
Tester and implementation Reviewer passed their gates (implementation review
eighth pass `COMPLETE` on `817557b`), and Documenter's pass 4 reached the frame's
`RerunThrough` and returned with `RESUME` on `3879d62`, popping frame 1. The
return is legal: Documenter's state was the frame's last rerun state, and the
stack is empty. The Full Verification Boundary holds: plan `COMPLETE`
(DEV-001 to DEV-029 `DONE`, increment `NONE`), verification report `COMPLETE`,
`FULL`, on `b06ee86`, and `src` has changed since only in three docstrings.

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Recovery and outstanding obligations inactive. Current
  acceptance set: AC-001 to AC-036, AC-038, AC-041 to AC-050, AC-052 to AC-056.
  Retired: AC-037, AC-039, AC-040, AC-051.
- Inputs at HEAD `3879d62` on `tz6/step6`, clean tree (git blob, first 12
  characters):
  - scope `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `45b1d59fc25c`
  - design `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `70548bf48cac`
  - plan `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `cc6842e44ad8`
  - verification `.standards/docs/verification/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `65cc97399134`
  - implementation review `.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md`
    `24803688c7f7`
  - documentation record `.standards/docs/documentation/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `b869e08e8532` (`COMPLETE`, pass 4)
  - context `.standards/CONTEXT.md` `f1ed59cd42a7`
  - docs: `guides/projection.md` `8c123bf06597`, `guides/domain-schema.md`
    `0f0dbd81fe99`, `guides/costs.md` `2ef88a2b75d4`,
    `guides/models-and-providers.md` `f388333024c5`, `faq.md` `4e3310308436`,
    `reference/projection-checks.md` `4de698d6af83`, and the other pages
    `3879d62` changes (`command-line.md`, `configuration.md`, `reruns.md`,
    `verifiers.md`, `first-survey.md`, `reference/configuration.md`,
    `reference/python-api.md`)
  - code read for the docs: `projecting/places.py` `b022c4cc1c79`,
    `projecting/merging.py` `4d081492b2c5`, `projecting/prompts.py`
    `c82b0f24fe31`, `projecting/projection.py` `4c1b6a44e21f`,
    `costs/budget.py` `a6201d09e128`, `proposing/prompts.py` `c66dad5e08c4`
- Range: `main...HEAD`, merge base `477d215`. Since the third pass
  (`816b368`): the two reworks' design, code and tests (`6885da5` to
  `817557b`), the implementation review passes, and Documenter's `3879d62`
  (13 docs pages, the generator, three docstrings in `src`, the record).
- Real-run data, read only, gitignored: the 12 runs under
  `pydelity-output/real-0.6.0f/default/`. Each holds a new domain schema and
  projection; the survey, extraction, page breaks and assembly are reused from
  an earlier run's outputs (code unchanged in those steps since `b9d5751`), so
  each folder's `cost.jsonl` holds only the schema and projection requests.
  The Afrikaans, W-9 and gazette folders were merged again on `b06ee86`'s code
  at 20:26Z with no request.
- User style `.standards/user-styles/reviewer/tony.md` `f522cb51e7db`: no
  backwards compatibility. Run folders from earlier builds not matching is not
  a finding. No compatibility code in the changed lines.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Session: this chat began with the Reviewer invocation and holds no authoring
  history. No helper agent. Scripts are in
  `/private/tmp/claude-501/s/342576145654/scratchpad/`. The authoring sessions'
  models are not known.
- The scope's review rule applies: a finding must make the delivered output
  wrong, lose money, fail a run, or break a function the acceptance review
  relies on, on input the release targets. Smaller problems are limitations.

## Contract and Evidence Assessment

"Tests" are Tester's formal evidence. "Probe" is this pass's re-merge of the
real runs' saved answers on HEAD. "Runs" are the `real-0.6.0f` folders.

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001 placement, whole-record windows, furniture sent by its own or a box's entry, context | Tests (W1, W2, W3, N1, N9, placement); implementation review; runs | Supported. The gazette's issue details, sent as placed furniture, fill `issue`. F-005 and F-006 resolved |
| AC-002 validation, the fill | Tests (N3, N9); runs | Supported. 11 runs validate; Pulaar has one `domain_invalid`, the page-47 lesson the user placed outside projection. F-007 resolved |
| AC-003, AC-004, AC-005, AC-006, AC-007, AC-008 | Tests; implementation review | Supported |
| AC-009, AC-010, AC-011 IDs, merge, identifying places | Tests (K1, scenario 1, 2); implementation review probe; this probe; runs | Supported. No run has a record that pools several placed sections. F-008 resolved |
| AC-012 order | Tests (W3, M2/M3, K1); runs | Supported. The gazette merges 政令 before 告示 |
| AC-013, AC-014 coverage | Tests; runs (`domain_coverage.json` per run) | Supported |
| AC-015, AC-016, AC-017, AC-018, AC-019, AC-020, AC-021, AC-022, AC-023, AC-024, AC-025, AC-026, AC-027, AC-028, AC-029, AC-030 | Tests; implementation review; suite on HEAD | Supported |
| AC-031 reference pages | `just lint` regenerates every page and leaves the tree clean; `reference/projection-checks.md` read against `places.py` | Supported. The page now has the window order, the context lead-in and its list |
| AC-032 guide, sidebar, README, package description | `guides/projection.md` read in full against the code; `just docs-build`; `just build` (description within 512 characters) | Supported |
| AC-044 docs for requests too long | `models-and-providers.md` "Other requests are not split", `faq.md`, checked against `make_windows` and `_window_limit` | Supported. Projection's item now says it cuts a top-level section over half of `max_output_tokens`; the rest unchanged since the third pass |
| AC-054 domain schema guide | `guides/domain-schema.md` new section against `proposer_instructions` | Supported |
| AC-033, AC-045 mocked tests | Tests; suite on HEAD | Supported |
| AC-034 quality gates | `just lint`, `just test`, `just build`, `just docs-build` on HEAD | Supported. CI's Python 3.14 job not run here |
| AC-035, AC-036 | Implementation review and Tester for `src`; this pass's search of the 281 lines `3879d62` adds under `docs/`, `src/` and `scripts/` | Supported, no process term |
| AC-041, AC-042, AC-043, AC-047, AC-048, AC-049, AC-050 | Tests; implementation review | Supported. The Pulaar run lists `pages_as_text` for the proposer (AC-041, AC-048) |
| AC-052, AC-053 proposal rules | Tests (P1, P2, P3); `proposer_instructions` read | Supported |
| AC-056 heading in the holding record's `x-verbatim` field | Test V1; runs (gpf_reading, gpf_math, Wolof) | Supported |
| AC-038 real runs accepted by the user | Runs checked (see Checks): right-to-left `irs_pub1_arabic`, Chinese `irs_pub1_chinese_simplified`, Japanese `japan_official_gazette_2019_extra_9`, form `irs_form_w9`, slide deck `bls_navigating_slides`, CAPS `caps_english_hl_grade_3_fs`, with spend; the user's acceptance | Supported. Accepted by the user on 2026-12-10 ("I accept all 12") |
| AC-046 long-PDF real run accepted by the user | Run checked: `guide_enseignant_lecture_tome1_ci_pulaar`, `completed`, the proposer read pages 1 to 204 as text, spend $26.34; the user's acceptance | Supported. Accepted by the user on 2026-12-10 |
| AC-055 real runs with the default instructions accepted by the user | Runs checked: `afrikaans_math_grade_1_term_1` (0 conflicts, weeks 1 to 10 with "WEEK 1" to "WEEK 10", English fields kept, back cover's version label), and `gpf_reading`, `gpf_math`, `math_wolof_OA_fixed` (each heading above a list or table in its own field); the user's acceptance | Supported. Accepted by the user on 2026-12-10 |

Technical acceptance criteria: the implementation review's eighth pass found
them held on `817557b`. `src` changed since only in three docstrings
(`places.py`, `api.py`, `config/schemas.py`), and the suite passes on HEAD.
This pass checked the criteria the docs describe (windows, size limit, cuts,
context, order, merge, fill, estimate, proposal rules) against the code; each
holds as the design states.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on HEAD `3879d62`, clean
tree, macOS, Python 3.13 from `.venv`, 2026-12-10. No provider or network call
was made.

- `node .standards/bin/check.mjs`: passed before the work.
- `.venv/bin/pytest --numprocesses auto -q -p no:randomly -p no:cacheprovider tests`:
  550 passed. `--doctest-modules src`: 84 passed, 1 skipped.
- `just lint` (unsandboxed; the sandbox denies uv's cache): exit 0. Pages
  regenerated, prettier, markdownlint, the STANDARDS check, ruff, ruff format
  (148 files unchanged), ty, interrogate (100%) and zizmor passed. `git status
  --porcelain` empty afterward, so the generated pages are current (AC-031).
- `just docs-build` (unsandboxed): exit 0, "Checked local links and fragments
  in 44 HTML pages". The two warnings are the existing `i18n` ones.
- `just test` then `just build` (unsandboxed): both exit 0. Coverage 95%,
  badge unchanged; `twine check --strict` passed for the wheel and sdist; the
  description check passed. Tree clean afterward.
- Docs against code, read in full:
  - `guides/projection.md` "What is sent": windows by top-level section, cut
    before section headings and then between units, never inside a unit, limit
    `max_output_tokens // 2` (`places.py` `_cut`, `_pack`, `make_windows`;
    `projection.py:597`); window order by the first unit of the reading flow
    (`_window_position`); context headings then furniture (`_context`); the
    quoted window text matches `prompts.py:665-671`; unit line fields and
    `artifact` role (`_EVIDENCE`); a continued record given again with its key
    fields (`_ANSWER`).
  - Checks, merge and fill sections against `merging.py`'s module docstring
    and the design's **Merge**: one answer's items never one item, keyed
    records join the first equal group holding no record of their answer,
    identifying places from window units and context headings, never furniture;
    array order by the first own-window unit, ties in the model's order.
  - "What it costs" and `guides/costs.md` against `estimate_projection`
    (`budget.py:863-943`): shared part at input price for the first
    `concurrent_requests` windows and cache read after, window text at input
    price, output printed characters plus `TYPICAL_WINDOW_OUTPUT_TOKENS`
    (1,000) up to `max_output_tokens`, requests `(asked + reviews) ×
    (check_retries + 1)`, so 3 and 6 for one window.
  - "Answers are saved" and `guides/reruns.md` against the design's
    **Answer files and reuse** (`WindowInputs`).
  - `guides/domain-schema.md` against `proposer_instructions`
    (`proposing/prompts.py:507-525`).
  - `reference/projection-checks.md` "Places and windows" against `places.py`'s
    module docstring, its source.
- Process and style search of every added line of `3879d62` under `docs/`,
  `src/` and `scripts/` (281 lines) for ID prefixes, role and workflow terms,
  dates, em dashes, "wins over", "trip", "simply" and British spellings: no hit.
  The two semicolons are in quoted program output.
- Probe `remerge.py` (copied from the implementation review's scratchpad, run
  with `.venv/bin/python -I`, pydelity from `src` at HEAD): for each of the 12
  runs, plans projection with the run's own settings and merges the saved
  answers with no request. Every window of every run finds its saved answer,
  so HEAD would send the requests these runs answered, and every run's merge
  equals its saved `domain.json`: same `value`, object IDs, answer order and
  issues. So all 12 folders show what the delivered code makes from those
  answers, including the 9 written before `b06ee86`.
- Probe `records.py`: for each run, the sections the notes place at an array's
  items, and objects citing two or more of their headings. None but parent
  headings copied into a field (IMNCI's `group_heading` "THEN ASK ABOUT MAIN
  SYMPTOMS:", Wolof's "PLANIFICATION DES APPRENTISSAGES") and the root.
- Real runs (`pydelity-output/real-0.6.0f/default/`, all `completed`, default
  models and instructions, verifier off). Spend is each folder's `cost.jsonl`
  total (schema plus projection; the earlier steps were reused):

  | Run (kind) | `run_id` of the requests | Spend | Projection | Result |
  | --- | --- | --- | --- | --- |
  | `irs_pub1_arabic` (right-to-left) | `20261210T183637Z-df8e2487` | $0.36 | 1 window, $0.16 | No issue. `publication_label` "المنشور 1" and `footer_line` filled from furniture; mission heading and text in their own fields |
  | `irs_pub1_chinese_simplified` (Chinese) | `20261210T183643Z-cb7d86bf` | $0.29 | 1 window, $0.13 | No issue. Publication number label and footer filled; mission label and statement apart |
  | `japan_official_gazette_2019_extra_9` (Japanese) | `20261210T183650Z-312edea1`, merged again by `20261210T202604Z-fec9163d` | $0.34 | 3 windows, $0.23 | No issue. `issue` filled from the running header and masthead; one cabinet order "政令第百四十三号" with the promulgation on its category record; 政令 before 告示 |
  | `irs_form_w9` (form) | `20261210T183657Z-4baf5246`, merged again by `20261210T202609Z-6e0152e0` | $1.52 | 4 windows, $1.00 | No issue, nothing uncited |
  | `bls_navigating_slides` (slide deck) | `20261210T183705Z-db73491c` | $0.96 | 16 windows, $0.64 | No issue, nothing uncited |
  | `caps_english_hl_grade_3_fs` (CAPS) | `20261210T183716Z-96f3bf8b` | $9.20 | 10 windows, $5.50 | One `values_differ` on an `other_text` item's `kind` between the cut windows `#1` and `#2`; 34 uncited places |
  | `guide_enseignant_lecture_tome1_ci_pulaar` (long PDF) | `20261210T183750Z-3ff128ca` | $26.34 | 400 windows, $16.33 | `pages_as_text` for the proposer (pages 1 to 204); 336 sessions for 335 placed sections, the extra one the page-47 lesson with no printed title, whose missing `title` is the one `domain_invalid`; 33 uncited places |
  | `afrikaans_math_grade_1_term_1` | `20261210T174853Z-bbfb23d3`, merged again by `20261210T202600Z-b6bf2a71` | $11.37 | 25 windows, $6.67 | No issue, 0 conflicts (47 in the 0.6.0d schema test). 10 weeks, `week_label` "WEEK 1" to "WEEK 10", Afrikaans and English fields side by side, video cards 1.12, 1.13, 1.15 and 1.16 kept |
  | `gpf_reading` | `20261210T174900Z-3dd50277` | $11.36 | 16 windows, $6.99 | No issue. "Contributors", "TABLE 3…", "TABLE 4…", "TABLE 5…" and "APPENDIX C…" each fill a `heading` field |
  | `gpf_math` | `20261210T191207Z-116157c2` | $12.70 | 14 windows, $8.33 | No issue, nothing uncited; contributors, tables and grade tables keep their headings |
  | `math_wolof_OA_fixed` | `20261210T174847Z-863a1ac3` | $4.89 | 7 windows, $3.52 | No issue. 4 domains, each with its "Apprentissages ponctuels — …" heading and "Paliers du niveau CE1/CE2" level headings |
  | `imnci` | `20261210T183740Z-8a3c8544` | $9.61 | 16 windows, $6.30 | No issue, nothing uncited. 23 chart records for 24 sections placed at the charts, one heading kept as the next chart's `group_heading` |

  The Afrikaans run's 42 uncited places are table header rows, check-mark
  cells, two score-table headers and eight subheadings on PDF pages 192 and 193
  ("Hoofrekene", "Mental Maths" and the like) whose content is cited. The
  coverage report lists each, as designed.
- Not run: CI's Python 3.14 job; `prek` (its hooks are the lint, format and
  STANDARDS checks above); real providers.

## Findings

No new finding in this pass. F-005 to F-008, open after the third pass, are
resolved on the current code. F-001 to F-004 stay resolved.

### F-001 — Items that share one cited place are merged even when they cite different rows

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** first pass: design **Merge**, `merging.py` `8f212599ffba`
  `_groups`. AC-011.
- **Failure case:** `imnci` page 6's three classification rows cited the
  shared label `u-p0006-007` and were merged into one; `gpf_math` Table 4 kept
  17 of 278 rows.
- **Impact:** rows and list items lost from `domain.json`.
- **Evidence:** the first pass's saved runs.
- **Smallest correction:** tell items apart by identifying places; never merge
  items of one answer.
- **Reassessment:** resolved on `b9d5751`, and still on HEAD: items of one
  answer are never one item (`merging.py` docstring, K1). The current
  `gpf_math` and IMNCI runs have no conflict and nothing uncited.

### F-002 — A quote of a leading marker or number can never pass, so list markers and section numbers are lost

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** first pass: design **Checks**, `validators.py` `_quote_problem`.
  AC-005.
- **Failure case:** a quote `"•"` or `"3.1"` from "3.1 GRADE R" never passed.
- **Impact:** markers and numbers `null`; paid retries.
- **Evidence:** the first pass's runs.
- **Smallest correction:** check quotes against printed lines with markers.
- **Reassessment:** resolved on `b9d5751`. On HEAD no run has a verbatim retry
  (`verbatim_retries` empty in all 12), and the W-9's markers "1." to "4." and
  its bullet markers are filled.

### F-003 — A required array that nothing is placed in is left out, so `domain.json` fails its schema

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** first pass: design **Merge**, no fill rule. AC-002, AC-016.
- **Failure case:** root `other_text`, required, placed by no entry.
- **Impact:** `domain.json` failed its schema in every run.
- **Evidence:** the first pass's `domain_invalid` issues.
- **Smallest correction:** fill required properties with their empty value.
- **Reassessment:** resolved on `b9d5751` (the fill). The third pass's
  correction moved the gazette's empty `issue` to F-006, now also resolved. No
  current run has a `domain_invalid` but Pulaar's one, which is not this case.

### F-004 — Lists of values from several windows are not combined, so an earlier empty or partial list replaces the rest

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** first pass: design **Merge**. AC-010.
- **Failure case:** `gpf_reading` kept an earlier `[]`; the slide deck lost 14
  questions.
- **Impact:** paragraphs and questions missing.
- **Evidence:** the first pass's runs.
- **Smallest correction:** combine arrays holding no record.
- **Reassessment:** resolved on `b9d5751`; the rule is unchanged on HEAD and
  no current run lists a conflict on a list.

### F-005 — A record split over several windows cannot be filled, so its content is dropped or copied into the wrong field

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** third pass: design **Placement and windows** (per-section
  windows). AC-001.
- **Failure case:** the gazette's promulgation became a second cabinet order
  keyed "政令"; two Pulaar lesson blocks split from their lessons.
- **Impact:** a cabinet order doubled with a wrong key; lesson parts apart from
  their lessons.
- **Evidence:** the third pass's Japanese and Pulaar runs.
- **Smallest correction:** let a window see the record its content belongs to.
- **Reassessment:** resolved by the whole-record windows (design revision
  `3f17d9f`, code `8a91c3d`, Tester W1 and W2). One window holds a top-level
  section and fills the schema from its root, so a record and its parts go in
  one request. Gazette run: one cabinet order, "政令第百四十三号", with the
  promulgation, imperial sign, date and signatory on its category record.
  Pulaar run: 336 sessions for 335 placed sections, no session without its
  subject; the one extra is the lesson on PDF page 47 with no printed session
  title, which the user's rework names as outside projection.

### F-006 — Page furniture is never sent, so content the schema asks for is lost and `domain.json` can fail its schema

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** third pass: design **Placement and windows** (furniture never
  sent). AC-001, AC-002.
- **Failure case:** the gazette's `issue` missing and `domain.json` invalid;
  IRS labels and footers `null`; Pulaar and Afrikaans week labels only in page
  tabs `null`.
- **Impact:** content the schema asks for lost.
- **Evidence:** the third pass's runs.
- **Smallest correction:** send furniture the notes place; give each window
  its pages' furniture as context.
- **Reassessment:** resolved (design `6885da5`, code `98ef642`, Tester N1).
  Placed furniture is sent once per printed text per node, and every window
  gets its pages' furniture as context. Gazette: `issue` holds the date,
  weekday, issue number, title, postal permit and publisher, and validates.
  Arabic: `publication_label` "المنشور 1" and `footer_line`; Chinese: the
  publication number label and footer. Afrikaans: `week_label` "WEEK 1" to
  "WEEK 10", printed only in page tabs for weeks 2 to 9. The current Pulaar
  schema asks for no week, day or lesson number, so that case is not shown
  again; the Afrikaans tabs are the same case. The slide deck's 32 footers and
  logos no longer flood `other_text` (it is empty).

### F-007 — An answer that leaves out a required property with no empty value is never sent back, so `domain.json` fails its schema with no retry

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** third pass: design **Checks** (`shape` does not enforce
  `required`). AC-002.
- **Failure case:** 16 Pulaar illustrations answered with no `description`,
  and 19 `domain_invalid` issues, with no retry.
- **Impact:** content the window held lost; `domain.json` invalid.
- **Evidence:** the third pass's Pulaar window file.
- **Smallest correction (third pass):** send back a missing required property
  of a record only the window gives.
- **Reassessment:** resolved, though not by that correction. The user's rework
  removed that send-back (it made the model invent records in their test) and
  kept `required` checked on `domain.json`, as AC-002 allows. With
  whole-record windows a record's content is in one window, and the case does
  not recur: the Pulaar run has one `domain_invalid` (the page-47 lesson's
  title, which the PDF does not print), and no other run has any.

### F-008 — Records from different windows that cite the same context heading are merged into one, so sections lose their headings and their content is pooled

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** third pass: design **Merge**, context places identifying
  items. AC-001, AC-002.
- **Failure case:** IMNCI's 182 chart sections became 11 records.
- **Impact:** 135 section headings lost; charts pooled.
- **Evidence:** the third pass's IMNCI run.
- **Smallest correction:** a context place must not merge separate records.
- **Reassessment:** resolved. Whole-record windows put the sections of one
  chapter in one answer, whose items are never one item, and DEV-029 keeps
  apart keyed records one answer gives. IMNCI run: every placed section's
  heading is cited, nothing is uncited, and no record cites two headings
  placed at the same array but a parent heading kept as `group_heading`. No
  other run has a pooled record (`records.py`).

## Questions, Limitations, and Later Dependencies

- **AC-038, AC-046 and AC-055: resolved.** Each rests on the user's review and
  acceptance of real runs on Anthropic models with spend from `cost.jsonl`. The
  12 `real-0.6.0f` runs above cover every kind the three ACs name: right-to-left
  (`irs_pub1_arabic`), Chinese and Japanese (`irs_pub1_chinese_simplified`,
  `japan_official_gazette_2019_extra_9`), a form (`irs_form_w9`), a slide deck
  (`bls_navigating_slides`) and CAPS for AC-038; the Pulaar guide, whose
  whole-PDF request passes the context window, for AC-046; the Afrikaans guide
  and `gpf_reading`, `gpf_math` and `math_wolof_OA_fixed` for AC-055. The probe
  shows each matches the delivered code. Asked whether they accept these runs
  or make new ones, the user answered on 2026-12-10: "I accept all 12".
  `Active Work.BlockedOn` is cleared.
- Limitations, not findings under the scope's rule:
  - **Spend in the run folders:** each `real-0.6.0f` folder's `cost.jsonl`
    holds only the schema and projection requests, because the earlier steps'
    outputs were reused. The spend reported above is what these runs paid.
  - **Afrikaans subheadings:** eight subheadings on PDF pages 192 and 193 have
    no field and are uncited; their content is cited and the coverage report
    lists them.
  - **CAPS:** one `values_differ` on an `other_text` item's `kind` between two
    cuts of one section; the first is kept and listed.
  - **Pulaar's page-47 lesson** keeps a session of its own with no `title`; the
    user named it outside projection.
  - **Log line:** `_log_plan` prints "Projection: 1 windows" for one window; the
    docs quote the real output.
  - The implementation review's limitations stand (a later record whose key
    values several records share, one record given twice in one answer, items
    citing page furniture, old run folders, and the earlier passes' list), and
    the survey verifier cut from the third pass.
  - Example estimates and messages in the docs come from Documenter's stand-in
    runs.
- Earlier dependencies resolved: AC-031, AC-032, AC-044 and AC-054
  (Documenter) have current evidence. Permitted later dependencies: `NONE`.

## Progress and Conclusion

- Done in this pass: inputs reconciled since `816b368`; every page `3879d62`
  changes read against the code; `check`, the suite and doctests, `just lint`,
  `just test`, `just build` and `just docs-build` run on HEAD; added lines
  searched for process terms; the 12 real runs checked, merged again on HEAD and
  probed for pooled or split records; F-005 to F-008 reassessed and resolved.
- The user accepted all 12 runs (2026-12-10). Inputs rechecked just before
  marking this report `COMPLETE`: HEAD `3879d62`, no change under `src`,
  `tests`, `scripts`, `docs`, `pyproject.toml`, `uv.lock` or the cycle records
  this review assessed, and no run folder file written since the checks.
- Gate: passed. No open finding or material gap; every current AC and
  technical criterion has current evidence; no blocking question or obligation
  remains. Recovery is inactive.
- Next: forward handoff to `SYNCHRONIZING`. Passing this gate does not finish
  the cycle; synchronization and the user's sign-off follow.
- Plain-language summary: the work can move forward. The four problems from my
  last pass are fixed: the Japanese gazette has one cabinet order and its issue
  details, the IRS pages keep their labels and footers, the Afrikaans weeks keep
  their "WEEK N" tabs, and IMNCI keeps every chart section. The docs match the
  code, every check passes, and you accepted the 12 real runs, which match what
  the current code produces. Next, Synchronizer checks that this review and the
  other records still apply to the work, and then the cycle waits for your
  sign-off.
