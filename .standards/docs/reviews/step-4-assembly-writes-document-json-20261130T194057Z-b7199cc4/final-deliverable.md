<!-- STANDARDS
Artifact: REVIEW
Cycle: step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4`
`ReviewKind`: `FINAL_DELIVERABLE` `Status`: `IN_PROGRESS` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Handoff `FORWARD` from `DOCUMENTING`. Recovery and outstanding
  obligations are inactive. `BaselineReconciliation` and
  `PendingVerificationCadence` are `NONE`. `check` passed at entry.
- Contract and records at HEAD `18ed378` (= `origin/tz6/step4`), clean working
  tree apart from this report (git blob IDs, first 12 hex digits): scope
  `b918ad9cbb49`, design `0e605a57175f`, plan `005bc05b2335` (`COMPLETE`),
  verification `fdc848c9f1ab` (`COMPLETE`, `FULL`), implementation review
  `5ca9580f7ba0` (`COMPLETE`), documentation record `e6cf2c675ea1`
  (`COMPLETE`), `.standards/CONTEXT.md` `f334dfab526c`. These match the
  identities the documentation record lists. The implementation review and
  verification report give SHA-256 prefixes for the same files.
- Deliverable: `README.md` `b599cedd3135`, `artifacts/next_cycle_inputs.md`
  `a49f2ea93671`, `pyproject.toml` `a4313e6046e1`, `docs/astro.config.mjs`
  `47bd1a213c02`, `src/pydelity/config/schemas.py` `64bbba509357`; trees `src`
  `7ae6a0364c91`, `tests` `8cbf458df0b4`, `docs/src/content/docs`
  `7501a4366913`, `scripts` `5fed4f52aca5`, `examples` `6b29ffdb7f15`,
  `.github` `5cc03340a06e`.
- Range: `main` (`6875199`, tag `v0.4.0`) to `18ed378`. Since the
  implementation review's assessed head `b50aa19`, the only change outside
  `.standards/` and the docs is the `pages` docstring in `config/schemas.py`
  (two lines, now naming assembly), so the implementation review's and
  verification report's conclusions on code and tests still apply. Commits
  after `b50aa19`: `d6f88d4` (implementation review record) and `18ed378`
  (docs, README, notes, docstring).
- Real runs: `pydelity-output/` holds only `irs_form_w9/`, a default run
  (`pause` off) on Anthropic `claude-opus-5-5` from 16:57 to 16:59 UTC on
  2026-12-01, before the source fix `3196c3f` (22:15 UTC). It is prior evidence
  only. `pydelity-output/real-0.4.0/`, which 0.4.0's final review read, is no
  longer there.
- 0.4.0 records for `AC-073`: `c8b8701`, final review R9 to R12 and L3.
- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist).
- Session: opened by a fresh `/reviewer` invocation; this conversation holds no
  scoping, design, implementation, test or documentation authoring. The client
  gives no session metadata, so freshness is not machine-certified. This review
  runs on Claude Opus 5.5; the models that wrote the work are not recorded.
  Three read-only subagents checked the guides against the code (R5); their
  reports were rechecked here before use.

## Contract and Evidence Assessment

"Implementation review" means
`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md`
and its Tester references. "Reused" means the row's evidence rests on code and
tests unchanged since `b50aa19` (range above), with the full suite passing again
here (R1). Documentation pages named in the documentation record were read for
each row's behavior (R5).

| Obligation | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-001–AC-010 | Implementation review rows; R1; guides `assembly.md`, `first-survey.md`, `python.md`, `configuration.md`, `models-and-providers.md` (R5) | Supported. Reused. |
| AC-011–AC-015, AC-078, AC-079 | Implementation review rows; R1; `outputs.md` "document.json", `assembly.md`, reference `document-json.md` (R2, R5) | Supported. Reused. |
| AC-017–AC-019 | Implementation review rows; R1; R6 (no process words, no compatibility code) | Supported. Reused. |
| AC-020–AC-022, AC-024–AC-027, AC-080, AC-095 | Implementation review rows (`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/implementation.md#F-001` and `#F-002` resolved); R1; `assembly.md` joins sections, reference `assembly-checks.md` (R2, R5) | Supported. Reused. |
| AC-028, AC-030, AC-031, AC-081, AC-082, AC-097 | Implementation review rows; R1; `assembly.md` "The outline" (R5) | Supported. Reused. |
| AC-087, AC-089, AC-092, AC-096 | Implementation review rows; R1; `assembly.md` "Plain versions", `command-line.md`, `reruns.md` (R5) | Supported. Reused. |
| AC-039–AC-044, AC-085, AC-091, AC-093 | Implementation review rows; R1; `translation.md` (R5) | Supported. Reused. |
| AC-045–AC-048 | Implementation review rows; R1; `verifiers.md` (R5) | Supported. Reused. |
| AC-049–AC-054, AC-056–AC-059, AC-094 | Implementation review rows; R1; `costs.md`, `reruns.md`, `outputs.md` (R5) | Supported. Reused. |
| AC-064 | Implementation review row; R1 (366 passed) | Supported. Reused. |
| AC-065, AC-066 | CI on pull request 30 at `b50aa19` (R4): both Python versions, "Lint and test", "TruffleHog secret scan", wheel install on ubuntu, macOS and Windows | Supported. `18ed378` changes only a docstring outside docs and records; R1 to R3 rerun locally. |
| AC-067 | Implementation review row (Tester EE 10) | Supported. Reused. |
| AC-068 | README intro and bullets, `pyproject.toml` description (R5) | Supported. The implementation review's later dependency on Documenter is resolved. |
| AC-069 | Manifest `0.4.0`, release-please files unchanged from `main` | Supported for release readiness, as the scope limits in-cycle evidence. The release follows sign-off and merge. See L2. |
| AC-070 | New guides `assembly.md`, `translation.md`; changed guides and start pages (R5); docs build and link check (R3) | Supported. Dependency resolved. |
| AC-071 | Reference pages regenerated from `HEAD` match the committed pages (R2); guides link to them (R3) | Supported. Dependency resolved. |
| AC-072 | README and docs commands and examples (R5); documentation record C2, C6 | Supported. Dependency resolved. |
| AC-073 | `next_cycle_inputs.md` 0.4.0 entry and "From 0.4.0's real runs" read against `c8b8701`'s final review R9–R12, L3 | Supported. Records at `c8b8701`, pull requests 24 and 25, the release-please loose end for 0.4.0 gone, and every figure matches. |
| AC-074 | `next_cycle_inputs.md` diff read in full against the scope, design, implementation review and code (spot checks: unit and entry IDs, agent names, stand-in routes) | Supported. |
| AC-075 | `pydelity-output/irs_form_w9` only, before `3196c3f` | Gap G-1. No real run on current code; one of the five required kinds; no acceptance. |
| AC-076 | none | Gap G-1. No real run with verifiers on. |
| AC-077 | none | Gap G-1. No real translation run. |

## Checks and Results

All from `/Users/tzz/Projects/private/idi/pydelity` at `18ed378`, macOS arm64,
`.venv` CPython 3.13, on 2026-12-01. Reviewer diagnostics; they do not replace
Tester's formal evidence.

- **R0.** `node .standards/bin/check.mjs`: "STANDARDS check passed." (exit 0).
- **R1.** `.venv/bin/pytest --numprocesses auto -p no:cacheprovider -q`: 366
  passed (70 warnings: PyMuPDF SWIG and the expected `missing_page_files`).
  `--doctest-modules src`: 49 passed, 1 skipped. `ruff check`,
  `ruff format --check` (124 files), `ty check` on `scripts src tests`: pass.
  `interrogate`: 100%.
- **R2.** `git archive HEAD` into `$TMPDIR/fr-ref`,
  `scripts/generate_reference_docs.py` there ("Wrote 16 reference pages"),
  pinned Prettier 3.10.1 from prek's cache on the reference pages, then
  `diff -r` against the working tree: no difference.
- **R3.** In `docs/`: `pnpm run build` (37 pages, complete), `pnpm run
  check-links` ("Checked local links and fragments in 37 HTML pages."). `.venv/bin/prek
  run markdownlint-cli2 --all-files` (outside the sandbox, which blocks prek's
  log): Passed.
- **R4.** `gh pr view 30`, `gh pr checks 30` (outside the sandbox): pull request
  30 is a closed draft whose head is `b50aa19`; every check passed there.
  `18ed378` is pushed to `origin/tz6/step4` but has no CI run.
- **R5.** Documentation against code. Subagents read `assembly.md`,
  `outputs.md`, `page-breaks.md`; `translation.md`, `verifiers.md`,
  `costs.md`, `reruns.md`; and the README, `index.md`, `first-survey.md`,
  `faq.md`, `contributing/development.md`, `command-line.md`,
  `configuration.md`, `models-and-providers.md`, `python.md`, each against the
  code they describe. Results under **Findings** and L1.
- **R6.** `grep -rn -E "AC-[0-9]|DEV-[0-9]|KGForEdGlobal|2026-[0-9]|STANDARDS|\bcycle\b|step [0-9]"`
  over `README.md`, `docs/src/content/docs` (generated pages aside), `src`,
  `examples`, `pyproject.toml`: only graph cycles in three docstrings. Added
  lines in `src`, `docs/src` and the README since `6875199` hold no legacy,
  compatibility, deprecation, migration, alias or fallback code.
- **R7.** Real-run search: `pydelity-output/` holds only `irs_form_w9/`
  (default settings, `pause` off, 6 pages, $2.54 with assembly $0.51, 161
  units, 2 joined, 24 outline nodes, 5 page extraction `text_added` issues,
  none from assembly). Made before `3196c3f`, so not evidence for current code.
- **R8.** Planning aid, not evidence: `pydelity.aestimate` with no API key and a
  fresh output folder, `pause` off, for a whole run: slides about $8.63, W-9
  $3.98, CAPS excerpt $4.63, Arabic $1.33, Chinese $1.18, Japanese gazette $0.61
  (about $20.36 for the six). With `verify` on: CAPS excerpt $9.33, W-9
  instructions $9.24. Adding translation to a default run: about $0.25 to $1.06
  a PDF (French).
- **R9.** The user's default runs, read on resume (2026-12-01): HEAD `18ed378`
  with `src` unchanged (tree `7ae6a0364c91`; the editable install links to
  `src/`, refreshed 19:42 local), between 19:55 and 20:05 local, into
  `pydelity-output/real-0.5.0/default/<pdf>` with `-np -y`, terminal output in
  `logs/`. Read with scratch `<scratchpad>/runs.py` (not in the repository) and
  `pydelity.load`.
  - All six `completed`: survey, extraction, page breaks (`skipped` on the
    one-page gazette) and assembly. `load` returns each `document.json`, and
    each report has its Document section.
  - Independent accounting from the page files: every item and list entry is in
    exactly one unit, furniture entry or `left_out` record, and no unit names an
    unknown item. Every single-piece unit's text, entries and table cells equal
    the page file's.
  - Joins follow the verdicts. W-9: a sentence across pages 1–2 (`space`) and a
    list across pages 3–4 (`new_entry`, entry IDs `u-p0002-034.1`–`.13`). CAPS
    excerpt (rotation 90 on every page): seven `continues` verdicts make one
    table across all eight pages, 7 rows of width 5 from 16 page rows; the 7
    repeated titles and header rows are in `left_out`; both split rows are
    merged cell by cell as the verdicts say (`newline` where a cell carries on,
    empty later cells adding nothing); the "PHONICS (contd)" cell is dropped as
    a `repeat` and listed in `left_out` and `markers`; "READING AND VIEWING
    (contd)", which starts an appended row, stays as printed and is listed in
    `markers`. Slides, Arabic and Chinese: every verdict `continues: false`, so
    no chain. No decision ran (no verifier).
  - Outlines: slides 28 headings, W-9 24 (three levels), CAPS 1, Arabic 24,
    Chinese 24, gazette 5 (vertical text, columns right to left). `section_path`
    and `section_path_text` agree everywhere. `heading_left_out` 1 to 3 a run,
    each with a fitting reason (a subtitle, the W-9's masthead lines, a
    publication badge, a title's second line). No unmatched contents entry.
  - Plain versions: every text has one. 19 differ from their text, all on the
    W-9 (footnote marks ¹ ² ³ ⁴, `*`, `**` removed). The model answered "no
    change" for all 46 CAPS texts, including the cell holding "Recognises
    digraphs making /f/, e.g. ‘ph’ as in elephant)", the case the scope gives as
    its example. The contract lets the model decide and keeps the example out of
    the prompt (`AC-089`, `AC-096`), so this is the user's call under `AC-075`,
    not an established defect.
  - Review lists: slides `text_dropped` 4 and `no_matching_label` 1, W-9
    `text_added` 5, Arabic `text_dropped` 12 and `text_added` 10, Chinese
    `text_added` 1, gazette `form_fields` 1, `text_dropped` 1 and `text_added`
    6, CAPS none; plus the `heading_left_out` issues above. Against 0.4.0's runs
    (unchanged extraction code): equal for slides, Arabic, gazette and CAPS, W-9
    `text_added` 1 to 5, Chinese none to 1, and slides gain `no_matching_label`.
  - Spend against the printed estimates: slides $3.19 ($8.63), W-9 $2.51
    ($3.98), CAPS $2.19 ($4.64), Arabic $0.92 ($1.34), Chinese $0.84 ($1.19),
    gazette $0.25 ($0.60); $9.90 against $20.38. Assembly $1.55 against $7.76:
    before page files exist its estimate assumes a chain across every break,
    and these PDFs had 3 chains in 32 breaks (a recorded estimate limit, and an
    overestimate). Assembly's requests: 3 `joiner`, 6 `outliner`, 10
    `simplifier`, all passing every check on the first attempt.
  - Page files read the Arabic PDF as right to left with no column order. It is
    the PDF earlier cycles' acceptance runs used for the two-column
    right-to-left kind; whether it serves for `AC-075` is the user's call.
  - `verify/caps_english_hl_pages_28_35` (`-vf`, read with the same script):
    completed, $3.45 against about $9.31 estimated. Assembly's verifier reviewed
    the chain answer and both plain answers and passed them; no break's
    judgments differ, so no decision ran; review list empty; accounting clean.
    The joined table holds page 2's header row as a body row (row 2 of 8), and
    the cause is upstream of assembly. Page 1's extractor answer matched the
    default run's (an empty corner cell over a separate "LISTENING AND SPEAKING"
    cell). The extraction verifier rejected it ("no line divides it at the
    header row") and its correction was applied (`correction_applied: true`):
    "LISTENING AND SPEAKING" became one cell with `row_span` 2 starting in the
    header row. Every bullet stays in its grade's column. Page 1's header row
    then no longer matched the repeated header on pages 2 to 8. The page-break
    judge and its verifier both kept page 2's header row (`repeated_header_rows`
    0), the verifier's reason saying it "does not match the earlier header rows
    as extracted". Assembly applied the verdict as written; the later pages'
    header rows match each other and are in `left_out`. The same PDF without
    verifiers joined cleanly. Extraction, page-break code and prompts are
    unchanged from 0.4.0. With no heading unit (extraction labeled the title as
    a caption), no outline request ran, as the design says. The user decided
    (2026-12-01) to record this neither as an issue nor as a limitation.
  - `verify/irs_w9_instructions` (`-vf`): completed, $4.40 against about $9.24
    estimated. Five breaks carry content (three sentences, a lead-in sentence
    into the next page's list, a list entry into the next page's text), one
    doesn't; all five chains joined as the verdicts say, each with one space at
    the seam and the text on both sides intact. Assembly's verifier reviewed 10
    answers (5 chains, the outline, 4 plain batches) and passed them all.
    Outline 26 headings, two levels, two `heading_left_out`; `section_path_text`
    agrees. Plain versions: 225 made, none differ from the text. Accounting
    clean, `left_out` and `markers` empty, review list holds only the two
    `heading_left_out`.
  - In neither `verify/` run did a break's two judgments differ, so no decision
    ran on real models; the decision path rests on the tests.
  - `translate/irs_pub1_arabic` and `translate/irs_pub1_chinese_simplified`
    (copies of the `default/` folders, `-t en`, verifier off): both completed;
    every earlier step reused, one `translator` and one `simplifier` request
    each, $0.19 and $0.17 against about $0.35 and $0.34 estimated. Every text
    has a translation and a plain version of it (65 and 67 texts), no answer
    needed a second attempt, `translation.verified` is false, review lists
    unchanged. Read in full against the source: headings, paragraphs, list
    entries, numbers and phone numbers carried over; names printed in English
    inside the Arabic and Chinese text kept once. The English follows the
    official English Publication 1 closely, in one place over the Chinese
    text's own wording (the Chinese says disputes are settled in inexpensive
    court trials; the English says without expensive ones, as the Arabic and the
    original do).
  - One text per run is left untranslated: the IRS logo's figure description
    (page furniture, written by the extractor in Arabic or Chinese) is copied as
    its own translation. Assembly gives a figure's description the item's
    language (`_figure`, `chains.py`), here `en` from the letters "IRS"
    inside the logo, so translation counts it as already in English
    (`_in_language`, `translation.py`) and lists nothing. Any figure whose
    printed text is in the target language while its description isn't gets
    the same result. The user keeps it recorded (L6).
  - `translate/caps_english_hl_pages_28_35` and `translate/irs_w9_instructions`
    (copies of the `verify/` folders, `-vf -t fr`): both completed; every
    earlier step reused; $0.52 and $1.63 against about $1.15 and $2.34
    estimated. Every text has a translation and a plain version of it (63 and
    237 texts; identical texts asked once, 17 and 12 copied from their twin).
    The verifier reviewed every answer (4 and 9) on the first attempt and
    rejected three W-9 translation batches, each for one real error: "beginning
    no later than 7 business days" lost "beginning", a 403(b)(7) custodial
    account became a deposit account, and "dealer" took the word used for
    "broker" in the same list. Each correction passed the check and is the text
    in `document.json`. `translation.verified` is true, review lists unchanged.
    Numbers match the source in every text. Read against the source (CAPS in
    full, W-9 headings, figures and the corrected passages): sound. Phonics
    examples (big, beg, bag; sh, ch, th; ph as in elephant) stay English, as
    they should. Names kept: GRADE R to 3, CAPS, "Department of the Treasury
    Internal Revenue Service". Terms vary between batches: "backup withholding"
    is "retenue de sauvegarde" 25 times and "retenue de réserve" 11 times, and
    the CAPS grades are "grades" in the table and "classes" in the page
    footers. French plain versions match their translations everywhere, the
    /f/ cell included, as on the English side.
  - Paragraphs that carry on into the next column of the same page stay two
    units (the Chinese PDF's page 2 splits one word, 包 and 括, across two). The
    default runs hold the same units. Assembly joins only across page breaks,
    as scoped.

## Findings

**No material findings.** R5 found no wrong command, option, function,
signature, keyword, attribute path, setting name, default, exit code, file name
or JSON field. The statements it found true only in some cases are listed in L4;
none makes `document.json` or another output wrong, loses money, fails a run or
breaks a function the acceptance review relies on, so under the review bar the
user confirmed for this cycle they are limitations, not findings.

## Questions, Limitations, and Later Dependencies

- **G-1, `AC-075` to `AC-077`: open, owned by the user.** On resume: the
  default runs exist and are read (R9); Reviewer finds nothing to raise in them,
  and they wait on the user's acceptance, with the plain versions on the CAPS
  excerpt the point for the user to judge. The two `verify/` runs and the two
  translation runs with the verifier off exist and are read (R9); the figure
  description they leave untranslated is kept as L6 by the user's decision. The
  translation runs with the verifier on exist and are read (R9). Every run G-1
  needs is read. Asked to accept them, the user instead raised three issues for
  this cycle (2026-12-01): fix L6 properly, fix L4, and make assembly's
  estimate closer to what assembly costs (L7). They are the eleventh user
  rework, routed to Scoper. The runs are not accepted yet. On resume, after
  the corrections, ask again; still open for `AC-075` then: whether the CAPS
  plain versions (no change, `/f/` cell included) and the Arabic PDF as the
  two-column right-to-left kind are acceptable. Whether the corrections need
  new real runs (a translation run whose figure description differs from its
  printed text's language; the printed estimates for a new PDF) is decided on
  resume against the corrected contract. As first recorded:
  no real run of assembly or translation existed on current code; the W-9 run in
  R7 predates the text-join fixes.
  - Needed, with real Anthropic models, in new output folders (each
    `PROMPT_VERSION` stays 1, so a folder from an earlier build reuses its
    answers):
    - `AC-075`: every step through assembly with default settings (no verifier,
      no translation) on a two-column right-to-left PDF, a Chinese or Japanese
      PDF, a tax or fillable form, a slide deck or image-heavy PDF, and CAPS.
    - `AC-076`: every step with verifiers on, on PDFs whose breaks carry content
      across pages, so that assembly's verifier reviews answers and any break
      whose judgments differ is decided.
    - `AC-077`: translation with its verifier off and on, into a language of the
      user's choice.
  - Planning note, not a requirement (the PDFs and language are the user's
    choice): from the repository root, with the Anthropic key set as before,
    `uv run pydelity tests/fixtures/pdfs/<pdf>.pdf -np -y -d pydelity-output/real-0.5.0/<kind>/<pdf>`,
    keeping terminal output in `pydelity-output/real-0.5.0/logs/`. `-np` runs
    every step in one go; `-y` skips the spending question, and the estimate is
    still printed. For `AC-075` (`default/`): the slides, the W-9, the CAPS
    excerpt, the Arabic and the Chinese PDFs and the Japanese gazette, as 0.4.0
    used, about $20 (R8). For `AC-076` (`verify/`, add `-vf`): the CAPS excerpt
    and the W-9 instructions, whose tables and sentences cross pages, about $19.
    Whether a break's two judgments differ is the models' call, so the arbiter
    may not run. For `AC-077` with the verifier off: copy `default/` for the
    Arabic and Chinese PDFs to `translate/` and run them with `-t en`, which
    makes only translation requests; with it on: run the two `verify/` folders
    again with `-vf -t fr`, which reruns no earlier step. 0.4.0's runs cost
    about 70% of their estimates.
  - Next check, once the runs exist: each `run.json` and `document.json`
    (steps, units joined across pages against the verdicts, `left_out`,
    `markers`, outline and `section_path_text`, plain versions, translations,
    `issues`, verifier outcomes, `decisions`), the review lists and reports, and
    `cost.jsonl` against the printed estimate. Then ask the user to accept the
    runs or raise issues. An issue the user raises goes to its owner, and the
    ACs pass only once every raised issue is resolved.
- **L2: release.** Pull request 30 is closed, so the work reaches `main`
  through a new pull request after sign-off and the STANDARDS reset or
  uninstallation. Its squash title must be a non-breaking `feat:` commit for
  release-please to propose 0.5.0 (`next_cycle_inputs.md` "Loose ends" says
  so). Not material to this gate: the scope limits in-cycle evidence to release
  readiness.
- **L3: outputs of a stopped step.** A run stopped at the cost question before
  assembly lists `assembly/` and `document.json` as that step's outputs in
  `run.json` and the summary though neither was written. This repeats 0.4.0's
  recorded behavior for `pages/`, `figures/` and `page_breaks/`, writes no wrong
  `document.json`, and is recorded in `next_cycle_inputs.md`. Not material under
  the review bar.
- **L4: guide statements true only in some cases (Documenter's pages,
  non-material; raised by the user for correction in this cycle,
  2026-12-01).** Each was rechecked here against the code cited. On resume,
  recheck each item below against the corrected guides and code.
  - `guides/outputs.md` "What assembly found" says assembly's issues carry
    `details.file` and `details.kind`. `verdict_not_applied` issues carry
    neither (`_BreakPages.skip`, `chains.py`), so a script reading `file` from
    every assembly issue fails on them. The same section, and `assembly.md`,
    describe `verdict_not_applied` only as a value naming missing content; the
    code also raises it for a `repeat` text join, extra repeated header rows, a
    `cell_joins` count that doesn't fit the merged row, a repeated item where a
    piece starts, and a box pair that is a table on both pages.
  - `guides/assembly.md` "How an answer is checked" says the outline checks
    account for every contents entry. Only heading units are accounted for
    (`headings`); `navigation` checks only that each unmatched ref names
    contents-page content, as the generated `assembly-checks.md` says. A
    contents entry the model neither matches nor lists gets no issue.
  - `guides/assembly.md` says code changes no other character of a copied text.
    At each join `_join` removes the earlier text's trailing whitespace and the
    later text's leading whitespace (only blank lines for `newline`), as the
    design's **Joining text** decides.
  - `guides/assembly.md` and `translation.md` say each remaining failure of a
    plain-version or translation batch goes on the review list. A failure about
    an ID the batch never sent stays only in the answer's record
    (`_plain_issues`, translation's `_issues`), as `translation-checks.md` says.
  - `guides/outputs.md` says `assembly` and `translation` appear in `run.json`'s
    `steps` when the run reaches them. After a pause `_skip_steps` lists them as
    `skipped`, as the same bullet says earlier.
  - `guides/translation.md` says a text already in the target language is not
    sent. It is not sent for translation, but with `plain_text` on its copy goes
    to translation's simplifier for `translation_plain` (the cost limitation
    below).
  - `guides/costs.md` says translation's estimate counts every page's stored
    text before `document.json` exists. It does so whenever assembly will
    rebuild `document.json` in that run (`_translation_estimate`), as
    `run_estimate`'s docstring says, so the estimate can be higher than the
    texts actually sent.
  - `guides/verifiers.md` says `verified` tells whether the verifier reviewed
    every answer used. It is also false whenever the step's verifier is off, as
    the `document-json.md` reference says.
  - `guides/command-line.md` (a fifth run "after you check the document") and
    `start/first-survey.md` say a run with `--translate-to` stops after
    assembly. It stops only when assembly asked for a decision, chain or outline
    (`runner.py`), as `python.md` says; a PDF with no headings and nothing
    across pages is assembled and translated in one run, after one cost
    question.
  - `guides/command-line.md` ("no plain versions") and the README ("leave out
    the plain versions") describe `--no-plain-text` as removing them. It stops
    new ones and keeps those `document.json` holds, as `--help`, `faq.md` and
    `python.md` say.
  - `guides/command-line.md` says a run that fails once the PDF is open still
    writes `run.json` and `report.html`. A `--pages` value past the last page
    ends with a settings error (exit 2) before the output folder exists.
  - The README and `configuration.md` say the example config files hold every
    setting at its default. Both also hold a placeholder `advanced.models` price
    entry (the YAML marks it as one); every other key matches `Config`.
- **L5: upload expiry range (code, non-material).** `_expiry_problem` in
  `config/loading.py` checks `advanced.uploads.expiry_hours` against the
  survey's provider only, and its docstring says only the survey uploads the
  PDF. Assembly's outline now uploads it too. With the survey on Anthropic,
  assembly on OpenAI and an expiry above OpenAI's range (1 to 720 hours in
  `providers/profiles.py`), pydelity asks OpenAI for that expiry. A rejection
  other than 401 or 413 makes the outline request send the PDF inline, with an
  `upload_fallback` warning (`providers/uploads.py`), so the run goes on; it needs mixed providers and a non-default expiry,
  neither of which the acceptance runs use.
- **L6: a figure description's language (code; raised by the user for a
  proper fix in this cycle, 2026-12-01).** Assembly
  gives a figure's description the item's language (`_figure`, `chains.py`),
  which follows the text printed inside the figure, while the extractor writes
  the description in the document's language. When the printed text is in the
  target language and the description isn't, translation copies the
  description as its own translation and lists nothing (`_in_language`,
  `translation.py`). Seen in both `translate/` runs on the IRS logo (R9). The
  user first kept it recorded, then raised it for a proper fix in this cycle.
  On resume, check that a figure description whose language differs from the
  text printed in the figure carries its own language and is translated.
- **L7: assembly's estimate before page files exist (raised by the user for
  correction in this cycle, 2026-12-01).** It assumes one chain across every
  page break (`next_cycle_inputs.md` records this limit). The default runs
  spent $1.55 on assembly against $7.76 estimated; the six PDFs had 3 chains in
  32 breaks (R9). On resume, check the corrected estimate against the corrected
  contract and the real runs' measured costs.
- The implementation review's limitations (list-entry boundaries in chain
  answers, references with leading zeros, saved answers after the rework, the
  pause before translation after a later verifier correction, the simplifier
  cost on text already in the target language, OpenAI coverage of the arbiter
  and verifiers) still apply: the code is unchanged. `next_cycle_inputs.md`
  records each.
- Earlier later dependencies: `AC-068`, `AC-070` to `AC-074` resolved by
  Documenter (rows above). `AC-069`'s release follows sign-off and merge.

## Progress and Conclusion

- Done: inputs recorded; tests, lint, reference pages, docs build, links and
  markdownlint rerun (R0 to R3); CI read (R4); every changed guide, start page,
  the README and `next_cycle_inputs.md` checked against the code and the 0.4.0
  records (R5, rows `AC-068` to `AC-074`); shipped-file search (R6); real-run
  search (R7); planning estimates (R8). Every current AC except `AC-075` to
  `AC-077` has sufficient current evidence, and the implementation review's
  later dependencies on Documenter are resolved.
- Status `IN_PROGRESS`: interrupted by the eleventh user rework (L4, L6, L7),
  routed to Scoper with recovery frame 1 (`ResumeAt` `REVIEWING_FINAL`). G-1
  stays open: the runs are read but not accepted.
- Resumed 2026-12-01: inputs unchanged (HEAD `18ed378`, clean `src`, `docs`,
  `tests`; the only other dirty paths are `artifacts/user-styles/`, staged as
  deleted and present again untracked, which this review does not use). The
  default, `verify/` and `translate/` runs read in R9, all of G-1's runs. Inputs
  rechecked after the last read: every identity under Assessed Inputs matches,
  HEAD is still `18ed378`, and no deliverable path is dirty.
- Next, on `RESUME`: compare every input with the identities above and reassess
  what the rework changed (scope, design, code, tests, verification, docs, the
  implementation review if rerun) against the corrected contract, including
  any changed or new ACs; recheck L4, L6 and L7 as their entries say; decide
  which real runs the corrections need; then ask the user to accept the runs
  and settle G-1's open questions. On acceptance with every raised issue
  resolved, close G-1, set `COMPLETE` and hand off to Synchronizer.
- Summary: the code, tests and docs hold up. No material problem was found;
  twelve small inaccuracies in the guides and two narrow code gaps are
  recorded as limitations (L4, L5, L6). All your real runs are read: default
  settings, verifiers on, and translation with its verifier off and on. They
  cost about half their estimates, and translation's verifier fixed three real
  errors. You asked for three fixes in this cycle: the figure description's
  language, the twelve guide statements, and a closer assembly estimate. They
  go back through Scoper, and this review picks up again once they're done.
  Still unvalidated: a decision on a break whose judgments differ, which no
  real run needed.
