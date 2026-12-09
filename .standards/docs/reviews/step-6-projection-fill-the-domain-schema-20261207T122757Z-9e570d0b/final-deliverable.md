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
| AC-001 placement, windows by record | Tests ("record window", "keyed-record context"); implementation review; second-pass diagnostics; the Japanese real run | **Finding F-005 (reopened)**: the gazette's promulgation becomes a second cabinet order keyed "政令" |
| AC-002 validation, the fill | Tests ("fill", "nothing filled"); second-pass diagnostics; the Japanese real run | **Finding F-006**: furniture the notes place is never sent, so the gazette's `issue` is missing and `domain.json` fails its schema. F-003 stays resolved for its own case |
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
| AC-038 real runs accepted by the user | Right-to-left PDF: `real-0.6.0c/default/irs_pub1_arabic`, checked, spend $1.66, accepted by the user. Chinese PDF: `real-0.6.0c/default/irs_pub1_chinese_simplified`, checked, spend $1.41, accepted by the user. Japanese PDF: `real-0.6.0c/default/japan_official_gazette_2019_extra_9`, checked, spend $0.65, shows F-005 and F-006. Form: `real-0.6.0c/default/irs_form_w9`, checked, spend $4.07, no new finding, shows F-006 (catalog number). Slide deck: `real-0.6.0c/default/bls_navigating_slides`, checked, spend $4.23, no new finding. CAPS: `real-0.6.0c/default/caps_english_hl_grade_3_fs`, checked, spend $47.00, no new finding. Also checked: GPF math (`real-0.6.0c/default/gpf_math`), spend $64.47, no new finding; IMNCI (`real-0.6.0c/default/imnci`), spend $37.40, shows F-008; Afrikaans (`real-0.6.0c/default/afrikaans_math_grade_1_term_1`), spend $69.08, no new finding, shows F-006 (week labels). Once F-005 to F-008 are fixed, every run must be made again on the fixed code | **Material gap** (below) |
| AC-046 long-PDF real run accepted by the user | Pulaar guide: `real-0.6.0c/default/guide_enseignant_lecture_tome1_ci_pulaar`, checked, spend $92.92, `completed` (the schema read the pages as text, as designed), shows F-005, F-006 and F-007. Must be made again on the fixed code | **Material gap** (below) |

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
- Real run, right-to-left PDF (checked 2026-12-09 on HEAD `0d436e8`, which
  changes only this report and `STATE.md` since `0a7ac34`; `src`,
  `pyproject.toml` and `uv.lock` unchanged since `b9d5751`):
  `pydelity-output/real-0.6.0c/default/irs_pub1_arabic`, PDF
  `tests/fixtures/pdfs/irs_pub1_arabic.pdf`, run `20261209T144943Z-ca3908e8`,
  started 2026-12-09T14:49:43Z, `completed`, steps survey, extraction,
  page_breaks, assembly, schema and projection, default models, verifier off.
  - Spend: $1.66 (`run_usd` 1.657716, estimate $1.70). `cost.jsonl` holds 32
    lines, all from this run. Projection $0.53.
  - Projection: 25 windows, every check passed on the first attempt. No
    projection issue (no `values_differ`, `domain_invalid` or
    `window_uncited`). `domain_coverage.json` lists no section, so every place
    of the reading flow is cited.
  - F-005: `mission_statement` holds its heading "مهمة مؤسسة IRS" and its text
    in their own fields (the 2026-12-08 run left the mission `null`).
  - F-003: root `other_text` is `[]` (the 2026-12-08 run had a
    `domain_invalid` issue for it).
  - Content: the ten rights, each with number, title and text; eight procedure
    topics with their paragraphs, three subtopics and both bullet lists. The
    domain schema is a new proposal, so its field names differ from the earlier
    run's.
  - Review list: 22 extraction issues (12 `text_dropped`, 10 `text_added`),
    the same counts as the 2026-12-08 run. The PDF's text layer stores the
    Arabic out of order (such as "1 املنشور" for "المنشور 1", "االطالع" for
    "الاطلاع"), so the model's correct reading differs from it. Page
    extraction's behavior, not this cycle's work.
  - `publication_label`, `logo_text` and `footer_line` are `null`. Page
    extraction labeled "المنشور 1", the IRS logo and the footer line page
    furniture, and projection never sends page furniture (design, **Placement
    and windows**; `guides/projection.md:252-253`). The domain schema proposed
    those fields and the notes place the logo and footer at
    `/properties/publication`. See limitations.
  - User's acceptance (2026-12-09): "i accept the arabic run", given after the
    three empty fields above were explained.
- Real run, Chinese PDF (checked 2026-12-09, same code):
  `pydelity-output/real-0.6.0c/default/irs_pub1_chinese_simplified`, PDF
  `tests/fixtures/pdfs/irs_pub1_chinese_simplified.pdf`, run
  `20261209T145458Z-aacca3da`, started 2026-12-09T14:54:58Z, `completed`, all
  six steps, default models, verifier off.
  - Spend: $1.41 (`run_usd` 1.413004, estimate $1.34). `cost.jsonl` holds 32
    lines, all from this run. Projection $0.53.
  - Review list: empty, with no issue from any step (the 2026-12-08 run had a
    `heading_left_out` and a `domain_invalid` issue). Projection: 25 windows,
    every check passed on the first attempt. `domain_coverage.json` lists no
    section, conflict or verbatim retry.
  - F-005: `mission.label` "IRS 的使命" and `mission.statement` hold the label
    and the statement. The 2026-12-08 run copied the label into the text field
    and lost the statement.
  - F-003: root `other_text` is `[]`.
  - Content: the ten rights with number, title and text; eleven procedure
    topics with their paragraphs and both lists (three collection items, five
    contact items). "通过邮件", "通过面谈" and "重复审查" are topics of their own,
    not parts of "税务调查（审计）", because this run's outline places them as
    siblings and the proposed `topic` has no subtopics. That is the outline's
    and the schema's shape, which projection follows.
  - Seven `publication` fields (`publication_label`, `publication_code`,
    `revision`, `catalog_number`, `department`, `agency`, `website`) are `null`.
    Page extraction labeled "1 号刊物", the IRS logo and the footer line page
    furniture, the same case as the Arabic run.
  - User's acceptance (2026-12-09): "i accept the chinese run".
- Real run, Japanese PDF (checked 2026-12-09, same code):
  `pydelity-output/real-0.6.0c/default/japan_official_gazette_2019_extra_9`, PDF
  `tests/fixtures/pdfs/japan_official_gazette_2019_extra_9.pdf`, run
  `20261209T145858Z-642d600b`, started 2026-12-09T14:58:58Z, `completed`,
  survey, extraction, assembly, schema and projection (one page, so no page
  breaks), default models, verifier off. File hashes (sha256, first 12):
  `document.json` `35593e02ad11`, `schema_notes.json` `5efb7d0f43e1`,
  `domain.json` `eb24822b395c`, `projection/window-fcc4fac338a49da7.json`
  `c5d216115fe4`.
  - Spend: $0.65 (`run_usd` 0.649145, estimate $0.85). `cost.jsonl` holds 11
    lines, all from this run. Projection $0.28.
  - Projection issues: `domain_invalid` at the root, no `issue` (F-006), and
    `window_uncited` for `section:u-p0000-016`, the heading "告示" alone, which
    the coverage report also lists as sent and uncited. The second is the design
    working: a category heading with no field of its own is reported.
  - F-005: `cabinet_orders` holds two records where the gazette prints one
    order. The first, keyed `order_number` "政令", holds the promulgation
    statement, "御名御璽", the date and the signatory; the second, keyed
    "政令第百四十三号", holds the title, enacting clause, provision and
    supplementary provisions. See F-005.
  - F-006: `issue` is missing. The notes place the running header
    (`u-p0000-001`) and the masthead (`u-p0000-002`, `u-p0000-003`) at
    `/properties/issue`, all page furniture, so no window holds them. `issue`
    requires `publication_title`, a string that cannot be `null`, so the fill
    has no empty value for it. See F-006.
  - Notices: one notice with number, body, the reading "令和（れいわ）", date and
    signatory, all correct. Root `other_text` is `[]` (the notes place three
    furniture marks there, also not sent).
  - Other review issues, not projection's: `heading_left_out` for the order's
    title line `u-p0000-010` (assembly's outline decision), and page
    extraction's `form_fields` (a `Signature1` field) and 7 text-layer
    differences, the same as the 2026-12-08 run. The text layer stores digits
    as private-use characters.
- Real run, tax form (checked 2026-12-09, same code):
  `pydelity-output/real-0.6.0c/default/irs_form_w9`, PDF
  `tests/fixtures/pdfs/irs_form_w9.pdf` (6 pages, blank fillable W-9), run
  `20261209T150124Z-ea08d73d`, started 2026-12-09T15:01:24Z, `completed`, all
  six steps, default models, verifier off.
  - Spend: $4.07 (`run_usd` 4.068431, estimate $4.48). `cost.jsonl` holds 51
    lines, all from this run. Projection $1.10.
  - Review list: one assembly `heading_left_out` (the form-number block beside
    the title). No projection issue: 30 windows, every check passed on the
    first attempt, `domain.json` validates (the 2026-12-08 run had a
    `domain_invalid` issue for `other_text`).
  - Content: the title, the form number "W-9" and revision; the four
    certification statements with their markers "1." to "4." (F-002's case);
    the TIN instructions; 21 instruction sections; tables with every row: line
    3a's guide 5, exempt payee codes 13, the backup-withholding chart 5, FATCA
    codes 13, and the name-and-number guide 16, the same counts as the
    2026-12-08 run.
  - The form's fields are blank in the PDF (no field unit holds a value), so
    name, address, TIN, signature and date are `null` and the line 3b checkbox
    is `false`, which is right. The coverage report lists their printed
    prompts (such as "1 Name of entity/individual…") and three table header
    rows as sent and uncited, as AC-013 asks.
  - F-006 again: `form_header.catalog_number` is `null`. The notes place "Cat.
    No. 10231X" (`u-p0000-052`, page furniture) at `/properties/form_header`.
- Real run, slide deck (checked 2026-12-09, same code):
  `pydelity-output/real-0.6.0c/default/bls_navigating_slides`, PDF
  `tests/fixtures/pdfs/bls_navigating_slides.pdf` (16 slides), run
  `20261209T150813Z-7693276c`, started 2026-12-09T15:08:13Z, `completed`, all
  six steps, default models, verifier off.
  - Spend: $4.23 (`run_usd` 4.228467, estimate $6.98). `cost.jsonl` holds 71
    lines, all from this run. Projection $0.62.
  - Review list: one assembly `heading_left_out` (the title slide's subtitle)
    and 4 extraction `text_dropped` lines (running footers), the same 4 as the
    2026-12-08 run. No projection issue: 34 windows, every check passed on the
    first attempt, `domain.json` validates. The 2026-12-08 run had 6
    `values_differ` on example questions and 2 `domain_invalid`.
  - F-004: all 14 example questions are kept across 7 program slides (3, 2, 0,
    3, 2, 2, 2; the "Other employment surveys" slide prints none). The
    2026-12-08 run lost them.
  - Content: the title slide (title, subtitle, presenters, division, date), the
    division's phone, hours, email and four agenda items, four overview slides
    with every listed program, seven program slides with each program's name
    and description, 14 program contacts with email and phone, and both
    presenters' contacts. The coverage report lists the headings "Contacts" and
    "Contact Information" as sent and uncited (headings of arrays with no field
    of their own).
  - For F-006: the notes place all 32 pieces of page furniture (16 running
    footers "N — U.S. BUREAU OF LABOR STATISTICS • bls.gov" and 16 "BLS" logos)
    at root `other_text`. A correction that sends all placed furniture would
    put them there.
- Real run, CAPS (checked 2026-12-09, same code):
  `pydelity-output/real-0.6.0c/default/caps_english_hl_grade_3_fs`, PDF
  `data/caps_english_hl_grade_3_fs.pdf` (142 pages), run
  `20261209T163532Z-6698af1d`, started 2026-12-09T16:35:32Z, `completed`, all
  six steps, default models, verifier off. File hashes (sha256, first 12):
  `document.json` `f25329a8f909`, `schema_notes.json` `27f259c7bd0b`,
  `domain.json` `27f7804aba5e`.
  - Spend: $47.00 (`run_usd` 46.999686). `cost.jsonl` holds 433 lines, all
    from this run. Projection $6.48.
  - Projection: 97 windows, every check passed on the first attempt,
    `domain.json` validates. Two `values_differ`, both on the `kind` label of
    the same repeated page heading ("heading" and "running heading") in Grade 1
    Term 3's `other_text`; the design working.
  - Content: Grade R and Grades 1 to 3, each with Terms 1 to 4 and each term
    with its three skill areas, no split or doubled record; 932 skills, 696
    assessment criteria, 61 glossary terms, 50 policy sections, each grade's
    resources, the skills overview, the publication details, the foreword and
    the Grade R daily programme. Weekly times match the PDF, including Grade 2
    Term 2 Writing's "5 hours per week", which the PDF itself prints (page
    index 94).
  - Not defects: some times keep the printed label ("Minimum Time: 45 minutes
    per week") and some do not, both copies of the page; a few terms'
    `other_text` holds the repeated "GRADE N HOME LANGUAGE ENGLISH /
    REQUIREMENTS PER TERM" heading, which assembly keeps in the reading flow.
    Other issues are earlier steps' (745 `heading_left_out`, down from 839, one
    extraction `artifacts`, 6 survey `page_number_differs`). The notes place no
    furniture.
- Real run, GPF math (checked 2026-12-09, same code; not a kind AC-038 names):
  `pydelity-output/real-0.6.0c/default/gpf_math`, PDF `data/gpf_math.pdf` (183
  pages), run `20261209T172305Z-01918562`, started 2026-12-09T17:23:05Z,
  `completed`, all six steps. File hashes: `document.json` `8c8cc642f239`,
  `schema_notes.json` `9f558b95f8b1`, `domain.json` `36734b1859ce`.
  - Spend: $64.47 (`run_usd` 64.46662). `cost.jsonl` holds 501 lines, all from
    this run. Projection $9.46.
  - Projection: 51 windows, every check passed on the first attempt, no
    conflict, `domain.json` validates. Four `window_uncited`, each a heading
    alone ("Contributors" and the titles of Tables 3, 4 and 5); the design
    working.
  - Content: every table row the PDF holds has its record: Table 3 123 of 124
    rows, Table 4 278 of 278, the nine grade tables of Table 5 881 of 883,
    the framework structure 35, the glossary 108, the acronyms 16, the
    proficiency levels 4. The three rows without a record are blank in the
    PDF. Skill N1.1.1, Grade 5's first descriptor row and the publication's
    date, ISBN and reference match the PDF. Values such as "Propertie s of
    shapes" and "G1. 1" copy the PDF's text layer.
- Real run, Pulaar guide (checked 2026-12-09, same code):
  `pydelity-output/real-0.6.0c/default/guide_enseignant_lecture_tome1_ci_pulaar`,
  PDF `data/guide_enseignant_lecture_tome1_ci_pulaar.pdf` (204 pages), run
  `20261209T165815Z-ade4f53c`, started 2026-12-09T16:58:15Z, `completed`, all
  six steps, default models, verifier off. File hashes: `document.json`
  `2760bf7a84af`, `schema_notes.json` `bf73fd3a7d8b`, `domain.json`
  `65fa5a9477b0`.
  - Spend: $92.92 (`run_usd` 92.921629, estimate $96.56). `cost.jsonl` holds
    1764 lines, all from this run. Projection $23.40 over 1268 requests.
  - The long-PDF path (AC-046): the schema step's request with the PDF passed
    the context window, so it read pages 1 to 204 as text and said so
    (`pages_as_text`); assembly joined the chain in 18 windows. The 0.6.0 run
    on this PDF failed.
  - Content: the cover, the table of contents (17 entries), 60 home
    activities, and 337 lesson blocks for the 335 sections the notes place at
    `/properties/lesson_blocks/items`, with subject, session, activities,
    durations, textbook pages and board content. The lesson on page index 46
    matches the PDF.
  - F-006: `week`, `day` and `lesson` are `null` in all 337 lesson blocks. See
    F-006.
  - F-005: `/lesson_blocks/54` and `/lesson_blocks/220` are split from their
    lesson blocks. See F-005.
  - F-007: 19 `domain_invalid` issues, no check retry. See F-007.
  - Seven `values_differ` on a lesson block's `subject` or an activity's
    `title` between windows on the same page; the earliest is kept and each is
    listed, the design working. Other issues are earlier steps' (233
    `heading_left_out`, 14 `contents_unmatched`, 63 `text_dropped`, 13
    `text_added`, 4 `artifacts`, one `page_number_differs`).
- Real run, IMNCI chart booklet (checked 2026-12-09, same code; not a kind
  AC-038 names): `pydelity-output/real-0.6.0c/default/imnci`, PDF
  `data/imnci.pdf` (94 pages), run `20261209T175800Z-5b69d681`, started
  2026-12-09T17:58:00Z, `completed`, all six steps, default models, verifier
  off. File hashes: `document.json` `770950eeca76`, `schema_notes.json`
  `e0d7bcc83d4e`, `domain.json` `dca5914ee280`,
  `projection/window-ddc68ba191a02071.json` `97138176017b`.
  - Spend: $37.40 (`run_usd` 37.402323, estimate $45.78). `cost.jsonl` holds
    435 lines, all from this run. Projection $7.96 over 211 requests.
  - Projection: every check passed on the first attempt and `domain.json`
    validates, but `chart_sections` holds 11 records for the 182 sections the
    notes place at `/properties/chart_sections/items`. See F-008. The 22
    `values_differ` issues are its trace: each names one merged record's
    `heading` or `parent_heading` and the many windows that gave it. One
    `window_uncited` for `before_first_heading`.
  - Content otherwise present: the booklet's title, subtitle and date, 8
    growth references, 2 recording forms, and the charts' assessment steps,
    classification rows, tables and lists, now grouped under the 11 chapter
    headings. Other issues are earlier steps' (118 `heading_left_out`, 10
    `reading_order`, one `artifacts`).
  - The other eight runs' notes, checked the same way (sections placed at a
    top-level array's items against its records), show no such merge; the
    Japanese gazette's `notices` holds 1 record for 2 sections because the
    category heading "告示" gives no record, as designed.
- Real run, Afrikaans and English bilingual teacher's guide (checked
  2026-12-09, same code; not a kind AC-038 names):
  `pydelity-output/real-0.6.0c/default/afrikaans_math_grade_1_term_1`, PDF
  `data/afrikaans_math_grade_1_term_1.pdf` (257 pages), run
  `20261209T175552Z-d4a262cd`, started 2026-12-09T17:55:52Z, `completed`, all
  six steps, default models, verifier off. File hashes: `document.json`
  `0f93acafc122`, `schema_notes.json` `94c9bb7491db`, `domain.json`
  `7e625dc47339`.
  - Spend: $69.08 (`run_usd` 69.077769, estimate $108.73). `cost.jsonl` holds
    833 lines, all from this run. Projection $8.31 over 164 requests.
  - Projection: every check passed and `domain.json` validates. `weeks` holds
    10 records, keyed by Afrikaans title, for the 116 sections the notes place
    there, each in the PDF's order (record pages match the "WEEK 1" to "WEEK
    10" tabs), with both titles, the week's plan by day, 49 day records (4 in
    week 1, then 5 a week), videos, notes, concept development and what to
    look out for. Every other array has one record per placed section or per
    keyed item.
  - 57 `values_differ`: the facing Afrikaans and English pages give the same
    field (a video's `title` and `series`, `game_*`, `mental_maths_resources`,
    `game_resources`) with different text where the schema has one field or the
    two cards print it differently; the earliest is kept and each is listed,
    the design working. The schema's single-language fields are the schema
    step's choice.
  - F-006 again: `week_label` is `null` for weeks 2 to 9. "WEEK 2" to "WEEK 9"
    are printed only in the page tabs, which are page furniture, and the notes
    place no furniture; weeks 1 and 10 have labels because their pages also
    print them in the reading flow.
  - Not defects: some weeks' "After this week the learner should be able to"
    checklist is in `aims_*` and others in `assessment_*`, a model choice
    between two fitting fields; nothing is lost. Other issues are earlier
    steps' (85 `heading_left_out`, 50 `contents_unmatched`, 94
    `text_dropped`, 19 `artifacts`, 5 `no_matching_label`, 8
    `page_number_differs`).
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

Four open findings, all shown by real runs on the current code: F-005,
reopened (Japanese and Pulaar runs), F-006, new (Japanese, IRS and Pulaar
runs), F-007, new (Pulaar run), and F-008, new (IMNCI run). F-001 to F-004
stay resolved.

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
- **Correction (2026-12-09, Japanese real run):** the second pass counted the
  gazette's empty `issue` as fixed by the fill. That was wrong: the gazette's
  issue details are printed in its running header and masthead, which the
  notes place at `issue` and projection never sends. An empty `issue` hid that
  loss, and with this run's schema no empty value exists, so `domain.json`
  fails again. That defect is F-006. F-003's own case, a required property no
  notes entry places, stays resolved: root `other_text` is `[]` in all three
  new runs.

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

`Severity`: `P1` `Status`: `OPEN` `Owner`: `ARCHITECT` `FailureType`:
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
- **Reopened (2026-12-09, Japanese real run on `0d436e8`, code as `b9d5751`):**
  the resolution rested on the first pass's notes and left the real-run check
  to AC-038, and the real run fails it. The IRS missions are fixed in both
  runs (label and text in their own fields), but the gazette's promulgation
  again ends up apart from its order.
  - **Failure case:** this run's notes place the section "政令" (`u-p0000-004`,
    the category heading, with the promulgation `u-p0000-005` to `-008`) and
    the section "政令第百四十三号" (`u-p0000-009`) each at
    `/properties/cabinet_orders/items`. `make_windows` on this run's
    `document.json` and `schema_notes.json` gives `section:u-p0000-004` the
    units `-004` to `-008` and no context: it is itself a section placed at the
    items node, so `_nearest_records` adds no heading, and the order's key
    `政令第百四十三号` sits in the next window. The model's first answer left the
    key out, `shape` sent it back ("the object has no `order_number`"), and the
    second answer copied the category heading "政令" as the key
    (`projection/window-fcc4fac338a49da7.json`). The merge keeps two records.
  - **Impact:** `domain.json` lists two cabinet orders where the gazette prints
    one, the first keyed by a heading that is not an order number, with no
    review issue. A paid retry produced the wrong key.
  - **Evidence:** the window file's `sent_back` and answer; the rebuilt windows
    above; `domain.json` `value.cabinet_orders`. The design's own rejected
    alternative names this case ("the Japanese gazette's promulgation sits
    before its order's section, so its key stays out of reach").
  - **Smallest correction:** a window whose entry is a section placed at an
    array's items node, and whose units hold none of the item's key fields, gets
    the nearest records' headings as context, as a part window does, so the
    model can give the key of the record its content belongs to and the merge
    joins them. Architect decides the rule; the check must not force a key the
    window does not hold.
- **Second failure case (2026-12-09, Pulaar real run, same code):** the same
  split where the array is told apart by places, not key fields (`lesson_blocks`
  has `x-key` `"position"`).
  - `/lesson_blocks/54` cites only `u-p0046-004`, the lesson's contents table
    (phonetics, situation, dialogue, structure, vocabulary, conjugation), which
    the notes place as a part at `/$defs/lesson_block/properties/contents`. The
    part window's answer wraps it in a lesson block that cites no place of the
    lesson it belongs to, so it shares no identifying place with that lesson's
    record and stays a block of its own with no `subject`.
  - `/lesson_blocks/220` cites `u-p0144-025`, which the notes place at
    `/$defs/activity` under the lesson "Lecture L1" (`u-p0144-023`). The
    activity window's answer made the activity heading the block's `subject`
    and gave the activity no `title`, so the activity sits in a block of its
    own.
  - Impact: 2 of 337 lesson blocks; a lesson's contents table and one activity
    are apart from their lessons, with `domain_invalid` issues (F-007) but no
    sign of the split. The other 335 blocks match the 335 placed sections.
  - For the correction: the rule must also cover arrays told apart by places,
    where a nested window joins its record only through a cited place the
    record also has; context alone did not lead the model to cite it here.

### F-006 — Page furniture is never sent, so content the schema asks for is lost and `domain.json` can fail its schema

`Severity`: `P1` `Status`: `OPEN` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design **Placement and windows** ("Only placed units are sent.
  Page furniture outside the reading flow is never sent and is not in
  coverage") and **Merge** (the fill: "A property whose nodes allow none of
  these stays missing"); `projecting/places.py` `make_windows`, which builds
  windows from `document.units` only. The domain schema's mapping instructions
  (`proposing/prompts.py:147-148`) place furniture by the same rules as other
  units. AC-002; AC-001.
- **Failure case:** the Japanese gazette's notes place the running header
  `u-p0000-001` ("1 平成３１年４月１日 月曜日 官 報 （号外特第９号）") and the
  masthead `u-p0000-002` and `u-p0000-003` ("官報", "（号 外）", the printer,
  the postal authorization) at `/properties/issue`. All three are page
  furniture, so no window holds them. `issue` is required and requires
  `publication_title`, a string that cannot be `null`, so the fill has no empty
  value and `issue` is missing. In the Arabic and Chinese runs the notes place
  the logo and footer at `/properties/publication`, and the publication label,
  logo text, footer, revision and catalog number stay `null`.
- **Impact:** the issue's date, number and title, and each IRS publication's
  label and footer details, are lost from `domain.json` although the schema
  asks for them and the notes place them. For the gazette `domain.json` fails
  its own schema on a PDF kind AC-038 names, and no check retry can fix it.
  In the IRS runs the loss is silent.
- **Evidence:** the Japanese run's `schema_notes.json` `parts`, its
  `document.json` `furniture`, `domain.json` `issues` (`domain_invalid`: "at
  the root, the object has no \"issue\""), and the rebuilt windows (none holds
  `u-p0000-001` to `-003`); the Arabic and Chinese runs' `domain.json` and
  notes. The 2026-12-08 gazette run had the same missing `issue`, which the
  second pass wrongly counted as fixed by the fill (see F-003's correction).
- **Smallest correction:** send page furniture that a notes entry places by
  its own ID, as any placed unit, and leave other furniture unsent and out of
  coverage. AC-001 says reading-flow units are sent and does not rule out
  furniture, so this need not change the scope; Architect decides. The slide
  deck's notes place all 32 running footers and logos at root `other_text`, so
  the rule must also keep repeated furniture from flooding a catch-all field
  (for example, by sending only furniture placed at a node other than an
  `other_text` array, or one copy of repeated text).
- **Correction of an earlier statement:** this review told the user, after the
  Arabic run, that filling such fields would be a scope change. It need not
  be: the exclusion is the design's, not the scope's.
- **Second failure case (2026-12-09, Pulaar real run, same code), and severity
  raised from P2 to P1:** the guide prints each lesson's week, day and number
  only in the page-header tabs ("Semaine 3", "Leçon 7", "Jour 1" on page index
  46), which the survey and extraction label page furniture (assembly's
  `contents_unmatched` says "the week appears only in running header tabs").
  The schema asks for `week`, `day` and `lesson` on every lesson block, and all
  337 are `null`, with no review issue because the fields allow `null`. Here
  the notes place no furniture at all, so the correction above (send furniture
  a notes entry places) would not fix it. Every lesson of a 204-page teacher's
  guide loses where it sits in the year, which breaks the output's use on a
  core kind of target PDF; hence P1.
  - Third failure case (2026-12-09, Afrikaans real run): `week_label` is
    `null` for weeks 2 to 9, printed only in the "WEEK N" page tabs; the notes
    place no furniture.
  - For the correction: content the schema asks for can sit only in furniture
    whether or not the notes place it. One way: give each window the furniture
    of its pages as context it may cite (not sent to be filled and not in
    coverage), in addition to sending furniture the notes place. Architect
    decides.

### F-007 — An answer that leaves out a required property with no empty value is never sent back, so `domain.json` fails its schema with no retry

`Severity`: `P2` `Status`: `OPEN` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design **Checks** (`shape`: "`required` is not enforced on an
  answer: a window gives only what it holds, and the merge and the fill
  complete the record") and **Merge** (the fill: "A property whose nodes allow
  none of these stays missing and is reported by validation"). AC-002: when
  `domain.json` "still fails after projection's check retries", it is written
  anyway with each failure on the review list.
- **Failure case:** Pulaar real run (`20261209T165815Z-ade4f53c`). The schema's
  `illustration` requires `description`, a string that cannot be `null`.
  `projection/window-f9258de072ee82d7.json` answers the activity at
  `u-p0033-025` with `"illustrations": [{"$cites": ["u-p0033-027"]}]`, no
  description, on its first attempt with nothing sent back, although
  `u-p0033-027` is a figure whose `description` in `document.json` is
  "Pictogramme d'un enseignant montrant le tableau". 16 of the 263
  illustrations end this way; with the two split blocks' missing `subject` and
  one activity's missing `title` (F-005), `domain.json` has 19
  `domain_invalid` issues.
- **Impact:** content the window holds is lost and `domain.json` fails its own
  schema, and the checks never give the model the chance to fix it, so AC-002's
  "after projection's check retries" is not met: no retry was made. Each
  missing value is certain to fail validation once the window's record is
  final, since no other window gives that record's properties.
- **Evidence:** the window file above; `domain.json` `issues` and `objects`
  (each illustration's key path and citations); the schema's `$defs`
  `illustration`, `lesson_block` and `activity`.
- **Smallest correction:** `shape` sends back an answer that leaves out a
  required property with no empty value on a record at or below the target
  whose identity is the window's own (an item told apart by the window's
  places, or by key fields the window gives), where no other window can give
  it. Records above the target, which other windows complete, stay as they
  are. Architect decides the exact rule.

### F-008 — Records from different windows that cite the same context heading are merged into one, so sections lose their headings and their content is pooled

`Severity`: `P1` `Status`: `OPEN` `Owner`: `ARCHITECT` `FailureType`:
`ARCHITECTURE`

- **Reference:** design **Merge**, items told apart by places: "An item's own
  places are its citations plus its own verbatim strings'", its identifying
  places are those no other item of the same answer has, and "an item joins the
  first group whose identifying places overlap its own". The window gets its
  heading path as context, and **Checks** `places` lets an answer cite context.
  AC-001 (each placed unit fills the node its entry gives it); AC-002.
- **Failure case:** IMNCI real run (`20261209T175800Z-5b69d681`). The schema's
  `chart_sections` is told apart by places (`x-key` `"position"`), with
  `heading` and `parent_heading` as verbatim strings. The notes place 182
  sections at `/properties/chart_sections/items`, each its own window. The
  window for "ASSESS THE YOUNG INFANT FOR DIARRHOEA" (`u-p0009-001`, file
  `window-ddc68ba191a02071.json`) answers one record citing `u-p0009-001` and
  `u-p0007-001`, with `heading` a copy of `u-p0009-001` and `parent_heading` a
  copy of `u-p0007-001`, the chapter heading from its heading path. The record
  is the only item in its answer, so `u-p0007-001` is one of its identifying
  places, and every other subsection under that chapter cites it the same way.
  The merge puts them all in one group: `chart_sections` has 11 records, one
  per chapter, for 182 sections.
- **Impact:** 135 of the 182 section headings appear nowhere in `domain.json`
  (among them "ASSESS THE YOUNG INFANT FOR DIARRHOEA", "CHECK THE YOUNG INFANT
  FOR HIV EXPOSURE AND INFECTION" and "CHECK FOR VERY SEVERE DISEASE AND LOCAL
  BACTERIAL INFECTION"). Each chapter's record pools its charts' content:
  record 3 holds 13 assessment steps and 23 classification rows from the
  infection, jaundice, diarrhoea, HIV, feeding and development charts with no
  sign of which chart each belongs to. The review list shows only 22
  `values_differ` issues on `heading` and `parent_heading`; nothing says
  records were merged, and `domain.json` validates.
- **Evidence:** the window file's answer; `domain.json` `objects` (record
  `/chart_sections/3` cites `u-p0007-001`, `u-p0007-002`, `u-p0008-001`,
  `u-p0009-001` and onward); the notes' 182 sections at the items node;
  `issues`.
- **Smallest correction:** a record at the window's target, which the window's
  own units give, is told apart by places in those units only; a context place
  it cites, such as a heading from the heading path copied into a field, does
  not identify it. Records above the target, which nested windows give to join
  their parent record (the Pulaar activities joining their lessons), keep
  joining through the context places they cite. This bears on F-005's
  correction too: more context must not merge separate records. Architect
  decides the rule.

## Questions, Limitations, and Later Dependencies

- **AC-038 and AC-046, material gap (blocks this gate).** Both rest on the
  user's review and acceptance of real runs through projection on Anthropic
  models, with each run's spend from `cost.jsonl`: AC-038 on PDFs covering a
  two-column right-to-left PDF, a Chinese or Japanese PDF, a tax or fillable
  form, a slide deck or image-heavy PDF, and CAPS; AC-046 on the Pulaar guide or
  another PDF whose whole-PDF request passes the context window. The user is
  making these runs during this final review: ten are checked (see Checks).
  The Japanese, Pulaar and IMNCI runs show F-005 to F-008, whose fix will make
  every run stale. No role can make the evidence: real runs use the user's keys
  only with their go-ahead, and the acceptance is the user's. The user asked
  (2026-12-09) to finish the real runs before the findings are routed.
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
  - **Fields only page furniture can fill** (Arabic real run): withdrawn as a
    limitation. The Japanese run showed the same cause losing content the
    notes place and failing `domain.json`'s schema, so it is now F-006.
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
- Real runs so far: the right-to-left PDF (`irs_pub1_arabic`) and the Chinese
  PDF (`irs_pub1_chinese_simplified`), checked and accepted; the Japanese PDF
  (`japan_official_gazette_2019_extra_9`), checked, showing F-005 and F-006;
  the form (`irs_form_w9`), the slide deck (`bls_navigating_slides`), CAPS
  (`caps_english_hl_grade_3_fs`) and GPF math (`gpf_math`), checked, no new
  finding; the Pulaar guide (`guide_enseignant_lecture_tome1_ci_pulaar`),
  checked, showing F-005, F-006 and F-007; IMNCI (`imnci`), checked, showing
  F-008; Afrikaans (`afrikaans_math_grade_1_term_1`), checked, no new finding.
  Across the ten runs, F-001 to F-004 and the IRS half of F-005 hold on real
  output.
- Gate: not passed. F-005 (P1), F-006 (P1), F-007 (P2) and F-008 (P1) are
  open, owned by Architect, and AC-038 and AC-046 lack accepted evidence. Fixing them changes
  the code, so the accepted Arabic and Chinese runs will no longer show the
  delivered code and must be made again after the fix.
- Routing withdrawn (2026-12-09): after the slide-deck run this review routed
  F-005 and F-006 to `ARCHITECTING` (`FAILURE`, `ARCHITECTURE`, recovery frame
  1). Before Architect started, and before the transition was committed, the
  user asked not to send anything to Architect while the review is still
  running, so `STATE.md` is back at `REVIEWING_FINAL` with no recovery frame.
  No Architect work was done.
- Blocking question: none. The user said the runs are done (2026-12-09), and
  `BlockedOn` is cleared.
- Routed (2026-12-09): F-005, F-006, F-007 and F-008 to `ARCHITECTING`
  together, with a `FAILURE` (`ARCHITECTURE`) handoff and recovery frame 1,
  `ResumeAt` `REVIEWING_FINAL`. Architect plans which downstream work reruns.
- Next action on resume: recheck every input identity, rerun
  the checks, recheck F-005 on the Japanese and Pulaar runs' saved
  `document.json` and `schema_notes.json`, F-006 on the Japanese, IRS, slide
  deck and Pulaar runs (furniture the schema asks for reaches `domain.json`, no
  flood of footers), F-007 on the Pulaar run and F-008 on the IMNCI run (182
  chart sections, each with its heading), then ask for the real runs again on
  the fixed code.
- Plain-language summary: the work cannot move on yet. The Japanese gazette
  run shows two problems in projection. First, the gazette prints one cabinet
  order, but `domain.json` lists two: the opening lines that proclaim the order
  land in a separate record named "政令" ("Cabinet Orders"), because that part
  of the page cannot see the order's number. Second, the gazette's issue
  details (date, issue number, title) sit in the page header, which projection
  never reads, so they are missing and `domain.json` fails its own schema. The
  same cause left the IRS label and footer fields empty in the runs you
  accepted. Architect needs to fix these. The fix changes the code, so the real
  runs must be made again afterward, including the Arabic and Chinese ones.
  The form, slide-deck, CAPS and GPF math runs found nothing new. The Pulaar
  run finished, so the long-PDF handling works, but it shows the header-tab
  problem at scale (no lesson knows its week, day or number), two lesson
  blocks split from their lessons, and 19 places where `domain.json` fails its
  schema because projection never asked the model to give a required
  description. The IMNCI run shows the worst problem yet: its 182 chart
  sections come out as 11, one per chapter, because each section copies its
  chapter's heading and the merge treats that shared heading as the same
  record; 135 section headings are gone and each chapter's charts are pooled.
  The Afrikaans run found nothing new; its week numbers are in the page tabs,
  so eight of ten weeks have no week label, the same header-tab problem. These
  wait until you finish the runs you want, then go to Architect together.
