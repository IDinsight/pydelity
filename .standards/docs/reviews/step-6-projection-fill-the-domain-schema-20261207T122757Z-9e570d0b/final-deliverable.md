<!-- STANDARDS
Artifact: REVIEW
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b` `ReviewKind`: `FINAL_DELIVERABLE`
`Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Entered from `DOCUMENTING` by a FORWARD handoff. Recovery and
  outstanding obligations inactive. Current acceptance set: AC-001 to AC-037,
  no retired IDs.
- Inputs, as git blob IDs (first 12 hex digits) at HEAD `e7ac1c3`:
  - scope `.standards/docs/scope/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `f395c36de2b8`
  - design `.standards/docs/specs/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `3d5cc8cd714c`
  - plan `.standards/docs/development/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `a8c84a100398` (`COMPLETE`)
  - verification `.standards/docs/verification/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `d2f6470afea5` (`COMPLETE`, `FULL`)
  - implementation review `.standards/docs/reviews/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b/implementation.md`
    `27346f8c8cd1` (`COMPLETE`, no open findings)
  - documentation record `.standards/docs/documentation/step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b.md`
    `fbf0248b15b0` (`COMPLETE`)
  - context `.standards/CONTEXT.md` `f1ed59cd42a7`
- Range: `main...HEAD`, merge base `477d215`, HEAD `e7ac1c3` on `tz6/step6`,
  clean tree. The implementation review assessed `291a2cd`. Since then:
  `27db0d2` (implementation review and `STATE.md` only) and `e7ac1c3`
  (Documenter's work, now committed: 39 docs and README files, the reference
  generator, and docstrings in five source files).
- Source changed since `291a2cd`: `api.py`, `pipeline/runner.py`,
  `projecting/places.py` (docstrings only, Python AST otherwise identical),
  `assembling/schemas.py` and `projecting/schemas.py` (field docstrings only).
  No test, dependency, configuration, `examples/` or workflow change.
- Docs assessed: `guides/projection.md` `a4cd20064824` in full; the diffs of
  `README.md` `71b68eb39e03`, `scripts/generate_reference_docs.py`
  `3335cec93466` (hand-written sections of `projection-checks` in full),
  `docs/astro.config.mjs`, `guides/costs.md`, `guides/python.md`,
  `guides/outputs.md` and `faq.md`; the other changed guides by search for
  option names, defaults and step lists. The generated reference pages were
  checked by regenerating them.
- Existing local run folders: `pydelity-output/*/run.json` were written by
  0.5.1 and end at the domain schema; `pydelity-output/real-0.6.0b/default/`
  holds earlier real runs. No folder holds a `domain.json`.
- User style `.standards/user-styles/reviewer/tony.md` `f522cb51e7db`: no
  backwards compatibility. No compatibility code was added by the docs work.
- Project references loaded: `NONE` (`.standards/project-references/reviewer/`
  does not exist).
- Session: this chat began with the Reviewer invocation and holds no authoring
  history; no helper agent was used. The authoring sessions' models are not
  known.
- The scope's review rule applies: a finding must make the delivered output
  wrong, lose money, fail a run, or break a function the acceptance review
  relies on, on input the release targets. Smaller problems are limitations.

## Contract and Evidence Assessment

"Tests" are Tester's formal evidence. "Diagnostics" are this review's runs (see
**Checks and Results**). The implementation review's conclusions for AC-001 to
AC-030 and AC-033 to AC-036 still apply: since `291a2cd` only docstrings
changed, and the full suite, lint, build and wheel smoke test pass again on
`e7ac1c3`.

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-003, AC-004, AC-006 to AC-009, AC-012 citations, IDs, order | Verification report; implementation review (its five findings, `implementation.md#F-001` to `implementation.md#F-005`, resolved); suite on `e7ac1c3`; guide text checked against `places.py`, `validators.py`, `merging.py`, `projecting/schemas.py`; the `imnci` and `gpf_math` real runs | Supported. The guide's placement, answer form, four checks, comparison rule, key form, `null` and conflict rules match the code |
| AC-001 each placed unit fills its schema node | Same; the IRS Arabic and Chinese, Japanese gazette, `gpf_reading` and Wolof real runs | **Not met**: F-005. A unit whose record is split over several windows cannot be filled: the model drops it or copies another field's text |
| AC-002 `domain.json` validates against the schema | Same; the `gpf_math` real run | **Not met**: F-003. A required array that no notes entry places anything in is left out, so `domain.json` fails its own schema |
| AC-010 one value kept, conflicts listed | Same; the `gpf_math`, `gpf_reading` and Afrikaans workbook real runs | **Not met**: F-004. Lists of values that several windows give for one field are not combined: the earliest window's list is kept, even when it is empty or only part of the content |
| AC-005 verbatim strings | Same; the `imnci` real run | **Not met**: F-002. A verbatim string that holds a list marker can never pass the check |
| AC-011 position-keyed items told apart by their places | Same; the `imnci` real run | **Not met**: F-001. Items that cite different rows or entries are made one item when they also share a place |
| AC-013, AC-014 coverage report | Same; `CoveragePlace`, `UncitedReason` | Supported. Docs list the four reasons the code gives (`unknown_path` included) |
| AC-015 to AC-018 any schema, imperfect inputs, stops, fresh notes | Same | Supported |
| AC-019 to AC-026 settings, verifier, pause, `schema_only`, estimate, `max_cost`, reuse | Same; `ProjectionConfig` defaults, `_document_steps`, `schema_asked`, `_log_pause`, `estimate_projection`, `window_request_sizes_before_notes`, `WindowInputs` | Supported. The documented defaults (2 retries, 8 requests, `high`, 128,000 tokens, 3,600 s), the pause message, the pause rule (a verifier-only review does not pause) and the reuse inputs match the code |
| AC-027 to AC-030 Python, CLI, `run.json`, `cost.jsonl`, report | Same; `RunResult` (11 fields, `domain`, `domain_coverage`), `aproject`/`project`/`ProjectionError` exported, `--schema-only`/`-so`, `projector` agent | Supported |
| AC-031 reference pages | Diagnostics: `just lint` regenerated 21 pages and left the tree unchanged, so CI's `git diff --exit-code` after `just lint` passes; `domain-json`, `domain-coverage-json`, `projection-checks` built; hand-written `projection-checks` text matches the issue `details` in `merging.py` and `projection.py` | Supported. Earlier permitted dependency resolved |
| AC-032 guide, sidebar, README, docs | Diagnostics: `just docs-build` exit 0, 44 pages, links checked, `/guides/projection/` in the sidebar; guide read in full and checked against code; README and guides list projection with the other steps | Supported. Earlier permitted dependency resolved |
| AC-033 mocked providers | Tests; suite on `e7ac1c3` | Supported |
| AC-034 quality gates | Diagnostics on `e7ac1c3`: `just lint`, `just test` (516 passed; doctests 72 passed, 1 skipped; 95%), `just build`, wheel smoke test (13 of 13), `prek` (18 hooks); `coverage_badge.svg` and tree unchanged | Supported. CI's Python 3.14 job not run here |
| AC-035 neutrality | Implementation review; docs' only document names are worked examples (the tax form) | Supported |
| AC-036 no process terms | Search of every added line in `README.md`, `docs`, `scripts`, `src` since `291a2cd` | Supported, no match |
| AC-037 real runs accepted by the user | Six real runs: `pydelity-output/imnci` (`data/imnci.pdf`, 94 pages, a clinical chart booklet), `pydelity-output/gpf_math` (`data/gpf_math.pdf`, 183 pages) and `pydelity-output/gpf_reading` (`data/gpf_reading.pdf`, 194 pages), two frameworks of tables, `pydelity-output/caps_english_hl_grade_3_fs` (`data/caps_english_hl_grade_3_fs.pdf`, 142 pages), the CAPS kind the scope names, `pydelity-output/afrikaans_math_grade_1_term_1` (`data/afrikaans_math_grade_1_term_1.pdf`, 257 pages, a bilingual Afrikaans and English workbook) and `pydelity-output/math_wolof_OA_fixed` (`data/math_wolof_OA_fixed.pdf`, 59 pages, a French and Wolof curriculum of tables). Five test runs under `pydelity-output/real-0.6.0b/default/` cover the other four kinds: `irs_pub1_arabic` (two-column right-to-left), `irs_pub1_chinese_simplified` and `japan_official_gazette_2019_extra_9` (Chinese, Japanese), `irs_form_w9` (tax and fillable form) and `bls_navigating_slides` (slide deck). Every scoped kind now has a run, all on the code under review | **Material gap**. The runs show F-001 to F-005, so they cannot support acceptance. The estimates are not recorded in the run folders, and the user has not accepted any run. All five kinds need runs on the fixed code |

Technical acceptance criteria: unchanged since the implementation review, which
found them all held; the docstring-only changes do not affect them. **Docs**
(design): the three generated pages, the regenerated CLI, configuration and
Python API pages, the guide in the sidebar and projection in README and docs
are present and checked.

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` on HEAD `e7ac1c3`, clean
tree, macOS, Python 3.13.9 from `.venv`, on 2026-12-08. The `just` recipes and
`prek` ran outside the agent's sandbox, because `uv` and `prek` write to
`~/.cache`.

- `node .standards/bin/check.mjs`: passed.
- `just lint`: exit 0. 21 reference pages regenerated and formatted, ruff, ty,
  interrogate (100%), markdownlint and zizmor passed. `git status --porcelain`
  afterward: empty, so the committed pages match the code. Prettier left the
  implementation review and verification report unformatted with a warning, as
  before.
- `just test`: exit 0. 516 passed; doctests 72 passed, 1 skipped; total
  coverage 95%. Tree unchanged afterward (badge current).
- `just docs-build`: exit 0. 44 pages built, "Checked local links and fragments
  in 44 HTML pages." Two Starlight warnings (`i18n` collection) from content
  config this work did not touch.
- `just build`: exit 0, `twine check --strict` passed (README renders),
  description length check passed.
- `.venv/bin/python scripts/smoke_installed_wheel.py --wheel dist/pydelity-0.6.0-py3-none-any.whl`:
  exit 0, 13 of 13.
- `uv run --locked prek run --all-files --show-diff-on-failure`: exit 0, all
  hooks passed, tree unchanged.
- Source change check: an AST comparison with docstrings removed shows
  `api.py`, `pipeline/runner.py` and `projecting/places.py` unchanged; the two
  schema files differ only in attribute docstrings (read in full).
- `RunResult.model_fields`: 11 fields, including `domain` and
  `domain_coverage`; `pydelity.aproject`, `project` and `ProjectionError`
  exist.
- Not run: CI's Python 3.14 job (no Python 3.14 here); real providers.
- Reused: the implementation review's reproducers and probes on `291a2cd`,
  still valid because no code path changed.
- The user's real run, read on 2026-12-08 at HEAD `1ccda49`, which differs from
  `e7ac1c3` only in this report. Folder `pydelity-output/imnci`: `run.json`
  `24b6dd4a9a67`, `domain.json` `a4ae22d6f32b`, `domain_coverage.json`
  `a53c28ed5f8f`, `cost.jsonl` `1e790783e11d` (SHA-256 prefixes). pydelity
  0.6.0, run `20261208T174131Z-0458a218`, status `completed`, no warnings.
  Survey to the domain schema were reused (schema `proposed`). Projection: 208
  windows, 367 requests to `anthropic:claude-opus-5-5`, $12.78, 7 min 39 s.
  `verified` false. The run folder does not record the estimate, which the CLI
  only logs.
  - Requests by attempt: 208 first ($7.83), 150 second ($4.54), 9 third
    ($0.41). Send-backs by cause: 1,127 missing required properties (the model
    left out empty arrays), 551 verbatim failures on `marker`, 15 `citations`,
    a few other verbatim failures. 141 windows were kept on the second attempt
    and 9 on the third.
  - `domain.json`: 1,990 objects, 3,945 strings, 25 `values_differ` issues and
    no other issue. Coverage: 24 uncited places in 20 sections, all table
    header rows except one heading (`u-p0040-009`).
  - A scratch script (`collapse.py`, in the session's scratch folder) applied
    the design's grouping rule to each saved answer on its own. 8 arrays in
    single answers lose items: 1,579 records become 1,550, so 29 records the
    model gave apart are folded into others (F-001).
  - In `domain.json`, 1,063 of 1,064 list items have `marker` `null`;
    `document.json` records markers for most entries (716 `•`, 96 `-`, 77 `➢`,
    32 `►`, numbers such as `1.` and `2.`) (F-002).
  - `comparison_form` (`validators.py` `8e3eae74f65b`) on the quotes `"•"`,
    `"• "`, `"1."` and `"1. "`: the forms are `•`, empty, `1.` and empty. The
    non-empty ones are not in the entry's text, and the empty ones fail "holds
    no text", so no quote of a marker passes.
- The user's second real run, read on 2026-12-08 at HEAD `1ccda49`. Folder
  `pydelity-output/gpf_math`: `run.json` `008e75c569b7`, `domain.json`
  `3145b12279c0`, `domain_coverage.json` `c1d582bcfc15`, `cost.jsonl`
  `40d224fbf5c5` (SHA-256 prefixes). pydelity 0.6.0, run
  `20261208T192202Z-1e863fe3`, status `completed`, no warnings. Survey to the
  domain schema reused (schema `proposed`). Projection: 52 windows, 52
  requests to `anthropic:claude-opus-5-5`, $9.51, 4 min 56 s, every answer kept
  on its first attempt, no verbatim retries. `verified` false. The run folder
  does not record the estimate.
  - `domain.json`: 1,413 objects, 4,637 strings. Issues: 57 `values_differ`
    and one `domain_invalid` ("at the root, the object has no
    \"other_text\"").
  - Table 4 (`meets_descriptors`, keyed by position): the answers give 278
    rows, and `domain.json` keeps 17, one per window. All 55 `values_differ`
    issues whose values come from one window are these rows (`descriptor`,
    `grade`, `subconstruct_code`, `subconstruct_name`, `illustration`). Each
    row cites its sub-table's heading and the spanned code and name cells, so
    every row of a sub-table shares places (F-001). Arrays keyed by fields keep
    every item: `key_knowledge_skills` 123 of 123, `grade_descriptor_tables`
    rows 881 of 881, `glossary` 108 of 108.
  - The other 2 `values_differ` issues: `publication.disclaimers` and
    `publication.partner_logos`. The `before_first_heading` window gives the
    list, and windows `part:u-p0182-002` and `part:u-p0182-003` give `[]`. The
    list is kept only because its window comes first (F-004).
  - `schema_notes.json` places no unit at `/properties/other_text`, which the
    schema requires at the root (F-003).
  - The schema has no `marker` field, so F-002 does not apply to this run.
  - Coverage: 61 uncited places, nearly all table header rows, grade-number
    rows, table titles and text inside figures. 2 places `left_out` (the table
    of contents, with the notes' reason).
- The user's third real run, read on 2026-12-08 at HEAD `15ac65c`, which
  differs from `e7ac1c3` only in this report and `STATE.md`. Folder
  `pydelity-output/gpf_reading`: `run.json` `1765a80af448`, `domain.json`
  `8345cb811f59`, `domain_coverage.json` `1ca179fd9b4d`, `cost.jsonl`
  `5cd8f3265e6c` (SHA-256 prefixes). pydelity 0.6.0, run
  `20261208T192750Z-f33a9e46`, status `completed`, no warnings. Survey to the
  domain schema reused (schema `proposed`). Projection: 106 windows, 113
  requests to `anthropic:claude-opus-5-5` (7 second attempts, all for left-out
  required properties), $9.15, 4 min 16 s. `verified` false. The estimate is
  not recorded.
  - Issues: 30 `values_differ`, one `domain_invalid` (root `other_text`
    missing again, F-003).
  - Table 4 (`meets_descriptors`): the answers give 76 rows, and `domain.json`
    keeps 8. All 26 single-window `values_differ` issues are these rows
    (F-001).
  - `complexity_grades/0/notes_paragraphs`: window `section:u-p0099-001`, which
    comes first, gives `[]`; window `section:u-p0099-004` gives the two
    paragraphs `u-p0099-005` and `u-p0099-006`. `domain.json` keeps `[]`, and
    the coverage report lists both paragraphs as `uncited` although the model
    cited them (F-004, content lost).
  - `listening_examples/0` to `/2` `criteria` (a required string): the first
    window of each grade gives the criteria paragraph, and later windows of the
    same grade give the grade's heading text instead of `null`. The paragraph
    is kept because it comes first. See the limitation below.
  - Coverage otherwise: uncited table titles, contents headings and back-cover
    text; 3 places `left_out` (the table of contents).
- The user's fourth real run, read on 2026-12-08 at HEAD `15ac65c`. Folder
  `pydelity-output/caps_english_hl_grade_3_fs`: `run.json` `2476008748f6`,
  `domain.json` `dede70b6ba2e`, `domain_coverage.json` `8c636c87e291`,
  `cost.jsonl` `991000adf052` (SHA-256 prefixes). pydelity 0.6.0, run
  `20261208T193249Z-03df4784`, status `completed`, no warnings. Survey to the
  domain schema reused (schema `proposed`). Projection: 80 windows, 98
  requests to `anthropic:claude-opus-5-5` (18 second attempts: 68 marker
  failures, 25 other verbatim failures, 7 left-out properties), $8.71, 7 min
  18 s. `verified` false. The estimate is not recorded.
  - Issues: 86 `values_differ`, all with every value from one window (F-001),
    and one `domain_invalid` (root `other_text` missing, F-003).
  - Records given versus kept in arrays keyed by position: `time_blocks` 15 to
    1 (the Grade R daily programme), `activity_lists` 5 to 1, `skill_groups`
    30 to 24, `content_groups` 187 to 182 (for example "Weeks 1 - 5" and
    "Weeks 6 - 10" of one term, which share the term's heading
    `u-p0059-009`), `informal_suggestions` 94 to 79, `formal_activities` 129
    to 100. 73 records lost in all (F-001). Arrays keyed by fields keep every
    item.
  - Markers: all 128 list items have `marker` `null` (F-002).
  - Section numbers: the schema has verbatim `number` fields for grade plans,
    policy sections and contents entries. Every one is `null` in
    `domain.json`. The model quoted `"3.1"` from the heading `"3.1 GRADE R"`,
    and `"1.1"` from the contents entry `u-p0005-003.2`, whose marker is `1.1`.
    `document.json` records 31 entry markers, among them `1.1` to `3.4`, and
    the comparison drops a recorded marker at the start of any text, so
    `comparison_form("3.1 GRADE R")` is `GRADER` and the quote `3.1` is not in
    it (F-002).
  - Coverage: 20 uncited places, all table labels and repeated headings.
- The user's fifth real run, read on 2026-12-08 at HEAD `c8c5bba`, which
  differs from `e7ac1c3` only in this report and `STATE.md`. Folder
  `pydelity-output/afrikaans_math_grade_1_term_1`: `run.json` `74cbdb740e49`,
  `domain.json` `a1c3878cba4c`, `domain_coverage.json` `726c1e6ff8f1`,
  `cost.jsonl` `c43c2bc49330` (SHA-256 prefixes). pydelity 0.6.0, run
  `20261208T193327Z-c14e9b40`, status `completed`, no warnings. Survey to the
  domain schema reused (schema `proposed`). Projection: 246 windows, 273
  requests to `anthropic:claude-opus-5-5` (27 second attempts), $12.99, 6 min
  59 s. `verified` false. The estimate is not recorded.
  - Issues: 483 `values_differ` (366 with every value from one window, 117
    from several) and one `domain_invalid` (root `other_text` missing, F-003).
  - Records given versus kept in arrays keyed by position: `exercises` 264 to
    111, `photo_sequence` 199 to 49, `rows` 33 to 17, `questions` 31 to 21,
    `plan_rows` 20 to 14. 335 records lost (F-001).
  - Lists of values from several windows: each week's object in
    `week_overviews` is filled by its overview window and by the windows of
    its later sections. The overview window, which comes first, gives `[]` for
    `concept_development`, `mental_maths_description`, `what_to_look_out_for`
    and others, and the later windows give the paragraphs. In 63 such lists
    `domain.json` keeps `[]`, and 258 list items are lost; the coverage report
    lists those paragraphs as `uncited`, for example `u-p0033-012` and
    `u-p0034-011`. In 2 more (`publication.licence_terms`,
    `assessment_plans/0/paragraphs`) the first window's part is kept and the
    later windows' parts are lost. `week_overviews/9/mental_maths_description`
    shows both: `[]` first, then three windows with a part each. 38 more lists
    raise a false `values_differ` issue where the content came first (F-004).
  - Numbers: 18 of 21 `question_number` and 45 of 111 `exercise_number`
    values are `null`. The send-backs show quotes such as `"1"` rejected
    against "1 Omkring." (F-002).
  - The other 14 multi-window issues are real differences in printed values,
    such as the ISBN with and without "ISBN" and two version lines, and are
    reported as AC-010 asks.
  - Coverage: 119 uncited places, of which 63 longer ones are mostly the lost
    paragraphs above; 27 `left_out`.
- The user's sixth real run, read on 2026-12-08 at HEAD `dba79a7`, which
  differs from `e7ac1c3` only in this report and `STATE.md`. Folder
  `pydelity-output/math_wolof_OA_fixed`: `run.json` `e410ce05ab8d`,
  `domain.json` `1bd1aed13a93`, `domain_coverage.json` `c1a403c1a6ca`,
  `cost.jsonl` `3626265c7787` (SHA-256 prefixes). pydelity 0.6.0, run
  `20261208T194327Z-7c143664`, status `completed`, no warnings. Survey to the
  domain schema reused (schema `proposed`). Projection: 57 windows, 59
  requests to `anthropic:claude-opus-5-5` (2 second attempts, for left-out
  required properties), $2.19, 54 s. `verified` false. The estimate is not
  recorded.
  - Issues: one `domain_invalid` (root `other_text` missing, F-003) and one
    `values_differ`: `competence_framework.heading`, where the second window
    gives its own section heading instead of `null`. The right heading is kept
    because its window comes first (see the limitation on `criteria`).
  - Table rows: 234 given, 234 kept. The schema has no marker or number field
    and no list that several windows share, so F-001, F-002 and F-004 do not
    show here.
  - Coverage: no uncited place; 3 places `left_out`, bare part headings, with
    the notes' reason.
- The user's five test runs, read on 2026-12-08 at HEAD `922ad57`, which
  differs from `e7ac1c3` only in this report and `STATE.md` (no change under
  `src`, `tests`, `pyproject.toml` or `uv.lock`). Each reran an earlier
  output folder under `pydelity-output/real-0.6.0b/default/`, reused survey to
  the domain schema (schema `proposed`), and completed with no warnings, on
  `anthropic:claude-opus-5-5`. `verified` false in each, and no folder
  records its estimate. SHA-256 prefixes are for `run.json`, `domain.json`,
  `domain_coverage.json` and `cost.jsonl`.
  - `irs_pub1_arabic` (2 pages; `abd106db8101`, `5a373a52bfb4`,
    `0af0e10f82a0`, `bb480053c35b`; run `20261208T195157Z-be92d0ec`): 26
    windows, 28 requests, $0.54. The Arabic text reads correctly in
    `domain.json`. `domain_invalid` for root `other_text` (F-003). `irs_mission`
    has its text copied into `heading`, and the heading place `u-p0000-026` is
    uncited (F-005).
  - `irs_pub1_chinese_simplified` (2 pages; `b3c18cb17dd9`, `a1c9161dc6ae`,
    `0ce0f75aaee5`, `2e7eb3d822ee`; run `20261208T195203Z-e741ca8f`): 26
    windows, 28 requests, $0.49. `domain_invalid` for `other_text` (F-003).
    `mission_statement` has the label "IRS 的使命" in both `label` and `text`,
    and the mission text `u-p0000-027` is uncited (F-005).
  - `japan_official_gazette_2019_extra_9` (1 page; `1ead7bbc6964`,
    `b797a430f4e5`, `05b394b6bdd9`, `0195364f0b8f`; run
    `20261208T195248Z-94811d95`): 10 windows, 14 requests, $0.48. Two
    `domain_invalid`: root `issue` (the masthead, whose text is page
    furniture and never sent) and `other_text` (F-003). The cabinet order's
    promulgation (`u-p0000-005` to `-008`: the promulgation sentence, 御名御璽,
    the date and the prime minister's signature) is `null` and uncited (F-005).
  - `irs_form_w9` (6 pages; `d6b05df97243`, `3d60467130c7`, `4f88b62027b6`,
    `c2915e71c07c`; run `20261208T195254Z-9797d647`): 29 windows, 37 requests
    (51 marker send-backs), $1.66. 109 of 115 list markers `null`; only
    superscript footnote markers survive (F-002). `domain_invalid` for
    `other_text` (F-003). Uncited: 4 table header rows. Records keyed by
    position all kept (107 blocks).
  - `bls_navigating_slides` (16 pages; `e8dabe7bc1cf`, `0764669f4500`,
    `939063e2d939`, `23ab95603eff`; run `20261208T195319Z-8351d5e7`): 34
    windows, 35 requests, $0.86. Every detail slide's `example_questions` is
    `[]`: the slide's section window comes first with `[]`, and its text-box
    window gives the questions, so 14 questions in 6 lists are lost (F-004).
    `domain_invalid` for `subject_area_overviews/3`'s required
    `listed_programs` and `other_text`, which no window gave (F-003).
  - Total projection spend for the five: $4.03.

## Findings

### F-001 — Items that share one cited place are merged even when they cite different rows

`Severity`: `P1` `Status`: `OPEN` `Owner`: `Architect` `FailureType`:
`ARCHITECTURE`

- **Reference:** design, **Interfaces and Contracts › Merge**, the bullet
  "Records of an array keyed by `"position"` or with no usable `x-key` …
  records whose own citations … share a place are one item, transitively,
  within and across answers"; `merging.py` (`8f212599ffba`) `_groups`, line
  591, which does that. AC-011.
- **Failure case:** `imnci` page 6, "ASSESS THE NEWBORN FOR BIRTH WEIGHT AND
  GESTATIONAL AGE". The model's answer
  (`projection/window-9d63ecc365f99bab.json`) gives three classification rows
  that cite `u-p0006-008/r1`, `/r2` and `/r3`. Each also cites
  `u-p0006-007` ("Classify ALL Newborn Babies"), the label all three rows
  share. Because they share that place, the merge makes them one item.
  `domain.json` keeps only the "VERY LOW BIRTH WEIGHT" row. The other two rows
  appear only as `values_differ` values. List items from one table cell are
  folded in the same way, for example the eight questions in the cell
  `u-p0009-003/r1/c1`, which become one list item.
- **Impact:** wrong output. Rows and list items are lost from `domain.json`
  wherever records share a spanned cell, a common label or one cell's text: 29
  records in `imnci`, 261 of Table 4's 278 rows in `gpf_math` and 68 of its
  76 rows in `gpf_reading`, where every sub-table collapses to one row, and 73
  records in CAPS, where the Grade R daily programme keeps 1 of its 15 time
  blocks, and 335 records in the Afrikaans workbook, where `photo_sequence`
  keeps 49 of 199 photos. Losses where the folded records' values are equal
  raise no issue,
  so the review list understates them. Classification tables are where this happens most, and
  they are the core content of chart booklets like this one. Each loss raises a
  `values_differ` issue that misdescribes it as two requests disagreeing. A
  loss where the values are equal, or fill in each other's missing
  properties, raises nothing.
- **Evidence:** the window answer and `domain.json` `/parts/4/classification_rows`
  (one row); all 25 `values_differ` issues come from this, and every one of
  them has all of its values from a single window; the scratch script's count
  above.
- **Smallest correction:** the rule treats a place that a record cites as
  context (a shared label, a spanned cell, the cell that holds several list
  items) as the record's identity. The general fix is to identify an item by
  the places that set it apart from its siblings:
  - Items of one array in one answer never merge with each other. The model
    gave them apart on purpose. Arrays with `x-key` fields keep merging by key,
    since their keys say what an item is.
  - An item's identifying places are its own places minus every place another
    item of the same array in the same answer also cites.
  - Across answers, two items are one when their identifying places overlap.
    An item with no identifying place, such as each of several list items that
    cite only one cell, merges with nothing.
  - Key path: `{"$place": <earliest identifying place>}`. An item with no
    identifying place needs another unique key, for example its earliest own
    place plus its order among the siblings that share that place. Otherwise
    AC-009 IDs collide once the items stay apart.
  - `domain.json`'s fingerprint does not cover the merge rules (design,
    **Risks and Follow-up**), so `pydelity-output/imnci` would keep its wrong
    `domain.json` after the fix. The Architect decides whether the merge rules
    get a version in that fingerprint. If not, deleting `domain.json`
    re-merges it from the saved answers with no requests.
  Then a Developer change, and Tester cases for records in one answer that
  share a place, items with no identifying place, and the same item from two
  answers. AC-011's wording ("items that cite different places stay apart")
  already calls for this, so no scope change is needed.

### F-002 — A quote of a leading marker or number can never pass, so list markers and section numbers are lost

`Severity`: `P2` `Status`: `OPEN` `Owner`: `Architect` `FailureType`:
`ARCHITECTURE`

- **Reference:** design, **Interfaces and Contracts › Checks**, the
  `verbatim` and "Comparison form" bullets; `validators.py` (`8e3eae74f65b`)
  `_quote_problem` (around line 860) and `comparison_form`. AC-005.
- **Failure case:** the domain schema (`schema_proposed.json`) has `marker`,
  `"x-verbatim": true`, "Printed bullet or number", on list items. The model
  quotes `"•"` from entry `u-p0001-007.1`, whose `document.json` marker is
  `•`. A place's text leaves out the entry's marker, and the comparison drops a
  leading marker from the quote, so the quote is either not in the text or
  empty. The check sends the answer back, and the model then gives `null`.
  The same happens inside a text: a recorded marker such as `3.1` is dropped
  from the start of any cited text, so in CAPS a quote of the section number
  `3.1` from the heading "3.1 GRADE R" fails, and every `number` field ends
  `null`.
- **Impact:** wrong output. 1,063 of 1,064 list items in `domain.json` have no
  marker, so numbered steps lose their numbers. It also costs money: 89 windows
  were sent back for it (551 failures), part of the $4.95 spent on second and
  third attempts. In CAPS, all 128 list markers and every section and
  contents number are `null`. In the Afrikaans workbook, 18 of 21 question
  numbers and 45 of 111 exercise numbers are `null`. In the W-9, 109 of 115
  list markers are `null`. This will happen with any schema that keeps
  markers or numbers, which the step-5 schema proposes for lists and
  numbered sections.
- **Evidence:** the `verbatim_retries` list in `domain_coverage.json`; the
  marker counts and the `comparison_form` results above; the CAPS
  `verbatim` send-backs and `null` numbers.
- **Smallest correction:** a verbatim string is checked only against each
  place's `text`, but `document.json` keeps part of the printed line, the
  entry's marker, outside `text`. The general fix is to check against what is
  printed:
  - The text a quote is checked against puts each cited entry's marker, when
    `document.json` records one, at the start of that entry's line.
  - A quote passes when it is in that text with only whitespace dropped, or in
    the marker-free comparison form used now. So a quote of a marker (`•`,
    `1.`), a leading number (`3.1` from "3.1 GRADE R"), a quote that keeps the
    marker, and one that leaves it out all pass.
  - "Holds no text" tests the quote with only whitespace dropped, so a quote
    that is just a marker is not treated as empty.
  - The window fingerprint does not cover the checks, so saved answers with
    `null` markers would be reused. If the instructions change to say how to
    quote a marker, `PROMPT_VERSION` goes up and the windows are asked again.
    Otherwise the user reruns with `overwrite`. Either way it is a paid rerun
    (about $8 to $13 for `imnci`).
  Then Developer and Tester (a marker-only quote, a numbered marker, a quote
  with and without its marker). AC-005 already allows list markers to differ,
  so no scope change is needed.

### F-003 — A required array that nothing is placed in is left out, so `domain.json` fails its schema

`Severity`: `P2` `Status`: `OPEN` `Owner`: `Architect` `FailureType`:
`ARCHITECTURE`

- **Reference:** design, **Interfaces and Contracts › Merge** (the merged
  `value` is validated and each failure is a `domain_invalid` issue) and
  **Placement and windows**. No rule gives a value to a required property that
  no window fills. AC-002.
- **Failure case:** `gpf_math`'s schema requires `other_text` at the root.
  `schema_notes.json` places no unit there, so no window targets it, the merge
  never creates it, and `domain.json` fails validation with "at the root, the
  object has no \"other_text\"". The same happens to any required property
  above or beside the windows' targets that no notes entry reaches. AC-016
  expects this case: a schema "with record types no entry reaches".
- **Impact:** wrong output. `domain.json` does not validate against the schema
  it was filled from, even though nothing went wrong, so a consumer that
  validates it rejects it. The review list reports an error the user cannot
  fix by rerunning. The domain schema step adds `other_text` catch-alls widely,
  so this will be common.
- **Evidence:** the `domain_invalid` issues in every one of the eleven runs:
  root `other_text` in ten, root `issue` in the Japanese gazette, and fields
  of one record in the slide deck; the notes' paths listed above.
- **Smallest correction:** after merging, give each required property that no
  answer gave the empty value its schema allows: `[]` for an array, `null`
  when the type allows `null`, and for an object, the object made from its
  own required properties by the same rule (the Japanese gazette's `issue`,
  the slide deck's `listed_programs` inside a record). Only a required
  property that allows none of these stays a `domain_invalid` issue. The empty value cites nothing. Then
  Developer and Tester (a required root array with no placed units).

### F-004 — Lists of values from several windows are not combined, so an earlier empty or partial list replaces the rest

`Severity`: `P1` `Status`: `OPEN` `Owner`: `Architect` `FailureType`:
`ARCHITECTURE`

- **Reference:** design, **Interfaces and Contracts › Merge**, the bullets
  "`null` and another value at one location are one" and "Any other two values
  at one location (scalars, arrays holding no record, …) are one when equal …
  Otherwise the earliest window's value is kept"; the `shape` check, which
  sends back an answer that leaves out a required property. AC-010.
- **Failure case:** several windows fill one object when the notes place its
  sections in different entries. Each window gives only the part of a list of
  paragraphs (or other values) that it holds, and `[]` when it holds none,
  because the shape check rejects a missing required array. The merge treats
  each list as one value and keeps the earliest window's.
  - Empty first: in `gpf_reading`, `complexity_grades/0/notes_paragraphs`
    keeps the earlier window's `[]`, and the later window's two paragraphs
    (`u-p0099-005`, `u-p0099-006`) are lost. In the Afrikaans workbook, each
    week's overview window comes first and gives `[]` for
    `concept_development`, `what_to_look_out_for` and others: 63 lists and
    258 paragraphs lost.
  - Part first: `assessment_plans/0/paragraphs` and
    `publication.licence_terms` in the Afrikaans workbook keep the first
    window's part only, and
    `week_overviews/9/mental_maths_description` loses all three windows'
    parts to an earlier `[]`.
  - Slide deck: each detail slide's section window gives `[]` for
    `example_questions` and its text-box window gives the questions: 14
    questions in 6 lists lost.
  - Content first: in `gpf_math`, `publication.disclaimers` keeps its
    paragraphs only because their window comes first, and raises a false
    `values_differ` issue (38 more of these in the Afrikaans workbook).
- **Impact:** wrong output. Whole paragraphs of teaching content are missing
  from `domain.json` with no sign in it, and the coverage report calls them
  `uncited` although the model cited them. It happens in every document whose
  notes split one record's content across sections, which is common. Arrays of
  records are merged item by item and are not affected.
- **Evidence:** the multi-window `values_differ` issues in `gpf_math`,
  `gpf_reading` and the Afrikaans workbook, with the counts above; the
  `uncited` paragraphs in both coverage reports.
- **Smallest correction:** combine lists instead of choosing one. An array
  holding no record that several answers give at one location becomes the
  union of their items: `[]` adds nothing, items keep the reading order of
  their citations (items without citations follow, in window order), and an
  item given twice with the same value and citations is kept once. This also
  covers `[]` against content, so no separate empty-array rule is needed.
  `values_differ` stays for scalars. Then Developer and Tester (content from a
  later window after an earlier `[]`, parts of one list from three windows,
  and the same item from two windows).

### F-005 — A record split over several windows cannot be filled, so its content is dropped or copied into the wrong field

`Severity`: `P1` `Status`: `OPEN` `Owner`: `Architect` `FailureType`:
`ARCHITECTURE`

- **Reference:** design, **Interfaces and Contracts › Placement and
  windows** (a window is the units one entry places) and **Checks** (the
  `shape` check holds every answer to the schema's required properties; above
  the target, a record that is an item of a keyed array needs its key fields).
  AC-001.
- **Failure case:** the notes give one record's units in several entries, so
  each window holds only part of the record, but the shape check still asks
  for all of it. The model has no valid way to say "not in this window" for a
  required non-null field or a key it cannot see.
  - Japanese gazette: the promulgation lines `u-p0000-005` to `-008` are four
    part entries at `cabinet_orders/items/properties/promulgation`, so four
    one-unit windows. The order's key, `order_number`, is printed after them
    and is not in their windows. The first answer leaves the key out and is
    sent back (the object has no `order_number`); the second answer is
    `null`. The promulgation is gone and the review list does not mention it.
  - IRS Chinese and Arabic: the mission statement's label and text are two
    part entries at one object, so two windows. Each answer gives only its own
    field and is sent back for the other. On retry, one window copies its text
    into both fields and the other answers `null`. Chinese keeps the label as
    the text and loses the mission text; Arabic keeps the text as the heading
    and loses the heading.
  - `gpf_reading` `listening_examples` `criteria` and the Wolof
    `competence_framework.heading`: a later window fills the required field
    with its own heading. The right value survived only because its window
    came first.
- **Impact:** wrong output with no issue on the review list: content is
  dropped, or a field holds text from the wrong place while passing the
  verbatim check. Only the coverage report shows the dropped units, as
  `uncited`. It happens whenever the notes split one record's content over
  part entries, which they do for short structured documents.
- **Evidence:** the window answers and send-backs in the Japanese, Chinese and
  Arabic `projection/` folders; their coverage reports; the `gpf_reading` and
  Wolof `values_differ` issues.
- **Smallest correction:** the general fix is to send a record's content
  together and to let a window leave out what it does not hold:
  - Placement: a part entry whose path lies inside a record that another
    entry of the same section places joins that entry's window, so one window
    holds the whole record, its key included. Parts of one record with no such
    entry are sent together in one window.
  - Shape check: below the target, a window may leave out a required property
    whose content it does not hold. F-003's fill gives the empty value after
    the merge, and the merge takes the value from the window that has it.
  - A kept answer that cites none of its window's units is a review issue, so
    nothing is dropped without a trace.
  Then Developer and Tester (a record split over two part entries, a part
  below a keyed array item whose key is in another entry, and a window whose
  answer is `null`).

## Questions, Limitations, and Later Dependencies

- **AC-037, material gap (blocks this gate).** The scope rests acceptance on
  the user's review of real runs with projection, on Anthropic models, covering
  a two-column right-to-left PDF, a Chinese or Japanese PDF, a tax or fillable
  form, a slide deck or image-heavy PDF, and CAPS, with each run's estimate and
  spend reported, and the user's acceptance. Earlier phases left it "pending at
  sign-off", but the protocol forbids sign-off readiness while any AC lacks
  evidence, and this gate cannot pass with it unresolved. No role can produce
  it: real runs use the user's API keys only with their go-ahead, and the
  acceptance is the user's. Required: the run folders (with `run.json`,
  `cost.jsonl`, `domain.json`, `domain_coverage.json`) on the current code, the
  estimate and spend of each, and the user's stated acceptance. The user is
  running them, so it is no longer a question in `Active Work.BlockedOn`. Next
  check: confirm the five kinds are covered, that
  each run completed projection on Anthropic models on HEAD `e7ac1c3` or
  docs-only successors, read the estimate and spend from each folder, and
  record the user's acceptance.
- Limitations, not findings under the scope's rule:
  - `AnswerProblem.ref`'s docstring (`assembling/schemas.py`) is a field
    description with `use_attribute_docstrings`, so the new wording reaches
    every verifier's answer format sent to the model. It is accurate (it now
    names JSON Pointers and places, which projection's verifier uses), no
    fingerprint includes the answer format, and the suite passes. It changes
    prompt text without a test showing model behavior.
  - `pyproject.toml`'s description, which PyPI shows, lists the steps up to the
    domain schema and not projection (Documenter's note). AC-032 covers README
    and docs only; owner Developer if the user wants it changed.
  - `guides/outputs.md` says projection's issues give `details.window` and
    `details.pointer`; `values_differ` keeps windows inside `details.values`,
    and `domain_invalid` has no window. The reference page gives each issue's
    exact `details`.
  - The guide's "one punctuation mark or symbol" as a list marker: the code
    takes categories `Pd`, `Po`, `Sm` and `So` only, not brackets, quotes or
    currency signs. The reference page states the categories.
  - Example estimates and messages come from Documenter's stand-in runs; they
    were not rerun here.
- Not a finding: 115 windows were sent back at least once because the model
  left out properties the schema requires, nearly all of them empty arrays.
  The design sends these back on purpose, and the second attempt fixed them,
  but they make up most of the $4.95 spent on second and third attempts in
  the `imnci` run. Whether to accept a missing empty array, or to say more
  about it in the instructions, is the user's call.
- Earlier noted here as not a finding: the `gpf_reading` `criteria` and Wolof
  heading cases. The test runs show their cause, and they are now part of
  F-005.
- The Japanese gazette's masthead (`issue`) is page furniture, which
  projection never sends (AC-001), so that object can only come out empty.
  F-003's fill makes `domain.json` valid; whether the masthead should be read
  at all is a placement question for the domain schema step, not a defect
  here.
- Permitted later dependencies: `NONE`. AC-031 and AC-032 are resolved.

## Progress and Conclusion

- Assessment complete for AC-001 to AC-036. The real runs showed four open
  findings, all in the design's merge and check rules and all owned by the
  Architect: F-001 (P1, AC-011) and F-002 (P2, AC-005) from `imnci`, and F-003
  (P2, AC-002) and F-004 (P1, AC-010) from `gpf_math`, which also showed
  F-001 at a much larger scale. `gpf_reading` shows F-001, F-003 and F-004
  again, F-004 with content lost. CAPS shows F-001, F-002 (markers and section
  numbers) and F-003. The Afrikaans workbook shows F-001 (335 records),
  F-002 (question and exercise numbers), F-003 and F-004 at its largest (258
  paragraphs), so F-004 is now P1 and its correction covers partial lists
  too. The Wolof run shows only F-003. The five test runs cover the
  remaining scoped kinds and add F-005 (P1, AC-001): when a record's content
  is split over several windows, it is dropped or copied into the wrong field
  (the Japanese promulgation, the IRS mission statements). They also show
  F-002 (W-9 markers), F-003 (every run) and F-004 (slide questions). The rest is supported: the documentation
  matches the code it describes, the generated pages are current, and every
  CI-equivalent check except Python 3.14 passes on `e7ac1c3`.
- Gate: not passed. F-001 to F-005 are open, and AC-037 still has no evidence
  that it accepts.
- Routed: failure handoff to `ARCHITECTING` (`FailureType` `ARCHITECTURE`),
  recovery frame 1 with `ResumeAt` `REVIEWING_FINAL`. F-003 and F-004 were
  added to the same handoff after the `gpf_math` run, before any Architect
  work. The Architect owns the rerun plan (Developer, Tester, implementation
  review and Documenter as the corrections require).
- Next action on resume: compare inputs with the identities above, then
  recheck each finding against the saved runs. F-001: re-merged from saved
  answers, `imnci`'s page 6 table has three rows, Table 4 has 278 rows in
  `gpf_math` and 76 in `gpf_reading`, and no `values_differ` issue has all its
  values from one window, and the Afrikaans workbook keeps all 199 photos.
  F-003 and F-004: re-merged `gpf_math`, `gpf_reading` and the Afrikaans
  workbook have `other_text` and no `domain_invalid` issue, no `values_differ`
  issue for a list, `gpf_reading`'s `complexity_grades/0/notes_paragraphs`
  holds its two paragraphs, and the Afrikaans `week_overviews` hold their
  paragraphs, with no long paragraph `uncited`. F-002: a
  rerun's list items have their markers, and CAPS's section and contents
  numbers are filled. F-005: a rerun of the Japanese gazette has the
  promulgation, and the IRS runs have the mission label and text in their own
  fields, with no long unit `uncited`. After that, assess AC-037 from the
  user's runs of the five scoped kinds on the fixed code, with each run's
  estimate and spend and the user's acceptance.
- Plain-language summary: the work cannot move on yet. Eleven real runs finished,
  but their output loses content. When several table rows or list items point
  at the same piece of the page, such as a shared heading, they are merged into
  one and the rest are lost: in the GPF math framework, Table 4 kept 17 of its
  278 rows. No list keeps its bullets or numbers, because the word-for-word
  check cannot accept a marker. A required list that nothing fills is left out,
  so `domain.json` fails its own schema. And when a list of paragraphs is
  spread over several parts of the document, only the first part's share is
  kept, even when that share is empty: the Afrikaans workbook lost 258
  paragraphs this way. Finally, when the notes split one record over several
  small pieces, each piece is asked for the whole record, so the model drops
  the piece or copies text into the wrong field: the Japanese gazette lost its
  promulgation this way. All four come from rules in the design, so the Architect fixes
  the rules first, then the code, tests and docs follow. Three of the four can
  be fixed in the saved runs without paying again; the markers need a paid
  rerun. Real runs on the five kinds of PDF the scope names, on the fixed
  code, are still needed for your acceptance.
