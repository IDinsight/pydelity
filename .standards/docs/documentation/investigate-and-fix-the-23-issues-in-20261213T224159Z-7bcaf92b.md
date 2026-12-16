<!-- STANDARDS
Artifact: DOCUMENTATION
Cycle: investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b
-->

# Documentation Record

`Cycle`: `investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b`
`Status`: `COMPLETE` `Collaboration`: `AUTONOMOUS` `Target`: `ACTIVE_CHANGE`
`Target Detail`: `active cycle` `User Style`: `tony`

## Assessed Inputs and Boundary

Current pass (third pass, a rerun under recovery frame 1):

- Workflow: `STANDARD`, `FULL_DELIVERABLE`, `BROWNFIELD`, state `DOCUMENTING`
  after a `FORWARD` from `REVIEWING_IMPLEMENTATION`. Recovery active with frame
  1 (`From` `SYNCHRONIZING`, `Owner` `SCOPING`, `ResumeAt` `SYNCHRONIZING`,
  `RerunThrough` `REVIEWING_FINAL`), which holds the user's rework from real
  runs: issue 25 updated (headings, titles and labels get no whole-text field)
  and issue 28 added (pages with no guide lines get no rule to write drawn
  symbols). This state is a rerun inside the frame, not its owner or boundary.
  No outstanding obligations, `BlockedOn: NONE`. `STATE.md` at entry: blob
  `a76ec92e81f7`.
- Inputs at entry (blob prefixes): scope `df258a2ff572` (current set `AC-001` to
  `AC-053` without the retired `AC-024`, `AC-025` and `AC-047`; new since the
  last pass `AC-050` to `AC-053`, with `AC-052` replacing `AC-047`), technical
  design `f0d4ae79e2d1` ("Symbols on every page", "Schema rules for table rows
  and text split by language"; `AC-053` has no architectural impact),
  development plan `2041023b55e6` (`COMPLETE`, `DEV-001` to `DEV-026` `DONE`),
  verification report `2aa4f44467ee` (`REVERIFY`, `COMPLETE`, `FULL`),
  implementation review `fabb538259ac` (`COMPLETE`, later dependencies `AC-037`,
  `AC-043`, `AC-048`, `AC-053` on this role), final review `f083297ebc8c`
  (`COMPLETE` before this frame, read for context), context `3fb5c1416883`,
  `artifacts/issues_to_fix.md` `3f116defe864`. No synchronization record exists
  for this cycle.
- Code read for this pass (blob prefixes): `extracting/prompts.py`
  `e8b29feac9ba` (`_RULES_LAST` Text paragraph, field line and "The whole page";
  `_SPELLING_GUIDE`; `_rules`, which adds `_RULES_LAST` for every page and the
  guide paragraphs only when guided), `proposing/prompts.py` `f061faf1142a`
  ("Text printed more than once" in `proposer_instructions`). Tests
  `tests/pydelity/extracting/test_extraction.py` `902719fa29a8` read only for
  what the rules are checked to contain.
- Repository: `HEAD` `bcea2ce` on `tz6/issues-to-fix`, clean at entry. Changes
  since this record's last pass (`1e372fd`): `9d2c6d4` (`DEV-025`, `DEV-026`),
  `48ae3e7` (tests), scope, design, review and state commits, and the user's
  `0ca12df` and `4fc3905` (`artifacts/issues_to_fix.md`, `.template.env`). No
  file under `docs/` changed after `1e372fd`. The cycle's comparison range stays
  `e36f414..HEAD`.
- Unrelated and left as is: `0ca12df` adds an empty `GOOGLE_API_KEY=` line to
  `.template.env`. pydelity reads only `ANTHROPIC_API_KEY` and `OPENAI_API_KEY`
  (`config/loading.py:32-35`), and no guide lists the template's keys
  (`contributing/development.md` says only that `.template.env` and `.env` are
  checked to match). No doc change.
- Collaboration, target and user style: the saved `AUTONOMOUS`, `ACTIVE_CHANGE`
  and `tony` (`.standards/user-styles/documenter/tony.md`, named again in this
  invocation).
- Styles loaded: `styles/universal.md`, user style `tony`. No technology style
  applies, since only Markdown guides changed. Project references: `NONE`
  (`.standards/project-references/` is absent).

Second pass (commit `1e372fd`), kept for history: rerun under an earlier frame 1
(`From` `REVIEWING_FINAL`, `Owner` `SCOPING`, `RerunThrough` `DOCUMENTING`) for
issues 24 to 27; inputs scope `ced38a81134f`, design `56db3d07e1fb`, plan
`9c29b2f74f26`, verification `32ceb1c3e0fd`, implementation review
`9750fdb14a82`; `HEAD` `e820786`.

First pass (commit `210159a`), kept for history: entry after a `FORWARD` from
`REVIEWING_IMPLEMENTATION` with recovery inactive; inputs scope `9ed5f961132e`,
design `2c38c0b971ea`, plan `85b1badf1b44`, verification `d35c89c79acd`,
implementation review `45d7af681427`, context `3fb5c1416883`; `HEAD` `cc18c9e`.

## Documentation Work and Evidence

Audiences: people who run pydelity from the command line or Python and read its
outputs (`docs/` site guides), and people who configure it. The generated
reference pages (`docs/src/content/docs/reference/`) come from code through
`scripts/generate_reference_docs.py`.

### This pass: issue 25's update and issue 28

Changed files, under `docs/src/content/docs/`, with final blob prefixes:

- `guides/page-extraction.md` (`438bf960ba90`):
  - "What you get": a new paragraph after the item fields. Page extraction's
    instructions ask the model to write every symbol the image shows, with the
    character the image shows, such as a check box, an arrow, a pointer or a
    star drawn as a graphic, on every page, with or without the spelling guide.
    Drawn lines and rules are left out. A field's `prompt` keeps the symbols
    printed with it, such as a pointer to the entry space. Checked against the
    Text paragraph, the field line and "The whole page" in `_RULES_LAST`, which
    `_rules` sends with and without guide lines. The paragraph says the
    instructions ask, since the real runs in issue 28 show the model can still
    drop a symbol.
  - "The spelling guide": the every-symbol sentence moved out, as it did in the
    code. The section keeps the guide's own sentence that a symbol the stored
    text lacks is still written, with the character the image shows, matching
    `_SPELLING_GUIDE`.
- `guides/domain-schema.md` (`774e45922f02`), "Text printed more than once": the
  whole-text field's examples now name a heading, a title and a label as well as
  a table cell and a figure's text, matching `proposer_instructions`.

Assessed with no change needed in this pass:

- `guides/page-extraction.md`, the guide-off paragraph: a page that sends no
  guide lines gets the guide-off instructions. Still true, and those
  instructions now carry the symbol and field-prompt sentences, which the new
  "What you get" paragraph states for every page.
- `guides/page-extraction.md`, "Pictures inside tables": images under 18 points,
  such as checkboxes, are left out of the `images_dropped` comparison. That is
  the image comparison, not the transcription rule, and is unchanged.
- `faq.md`: the guide decides which letter, digit or symbol each character is.
  Still true for a page with a guide.
- `guides/projection.md`, `guides/verifiers.md`, `guides/outputs.md`,
  `guides/costs.md`, `guides/models-and-providers.md`: no sentence on drawn
  symbols, field prompts or the whole-text field's examples. The new prompt text
  adds no setting, field, check or cost rule.
- Generated reference pages: regenerated with no diff after formatting.
  `DEV-025` and `DEV-026` changed prompt text only, which no generated page
  shows.

### Second pass (commit `1e372fd`), still applicable

`guides/projection.md` (`57625cf27d12`) is unchanged since: "with its failures
listed", and its table-row text gives the full-width rule. The second pass's
`page-extraction.md` and `domain-schema.md` text (guide-off instructions for a
page with no guide lines, the guide's rules in the request size, the full-width
row kept as one cell, the whole-text field for any text split by language) is
kept in this pass's blobs, apart from the two changes above.

### First pass (commit `210159a`), still applicable

None of these files changed after `210159a` except as listed above, and the code
each row was checked against is unchanged apart from the prompt text the second
and third passes cover.

| File (under `docs/src/content/docs/`) | Blob           | What changed                                                                                                                                                                                                                                                                            |
| ------------------------------------- | -------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `guides/models-and-providers.md`      | `9fc458caeb77` | New "When an answer fails a check" section: strict and non-strict failures, the four outcomes of the retry rule, the `left_because` marks and report labels, a table of every non-strict failure, the verifier correction rule. Survey, assembly and translation failures named strict. |
| `guides/page-extraction.md`           | `26f8d6a85765` | New "The spelling guide" and "Notation and ruby" sections; `caption_of` as a list; hidden form fields; 12-point crop margin; one-cell heading and list row; dedupe of stored lines; `text_outside_box` hint; retry rule link. Superseded by `438bf960ba90` above.                       |
| `guides/outputs.md`                   | `f5d95be0154b` | `left_because` on the review list; printed page number agreement; `text_outside_box`; `section_left_out` in the schema findings; crop margin.                                                                                                                                           |
| `guides/page-breaks.md`               | `bbe6d85fe5ed` | Entry IDs only for `continue_entry`; marked-entry rule and its `joins` check; retry rule.                                                                                                                                                                                               |
| `guides/domain-schema.md`             | `999c67c4810b` | When a section may be left out and its `section_left_out` issue; language and whole-cell rules; table rows, mixed content, form prompts; `enums` and `reach` non-strict. Superseded by `774e45922f02` above.                                                                            |
| `guides/projection.md`                | `c4e6d52705fc` | Corrected the Developer's `section_uncited` example to the real summary line; "another window"; `shape` non-strict; table rows and bulleted text; retry rule. Superseded by `57625cf27d12` above.                                                                                       |
| `guides/verifiers.md`                 | `d712ab4e0783` | A correction a check sent back is not sent back again; `text_outside_box` in the hint table.                                                                                                                                                                                            |
| `guides/command-line.md`              | `cbea80e6c793` | The summary names the unit of any issue whose `details` give one; the uncited count includes places cited only in part.                                                                                                                                                                 |
| `guides/assembly.md`                  | `eec00df708af` | A caption can name several units, one per part.                                                                                                                                                                                                                                         |
| `guides/costs.md`                     | `2e6b3548c487` | The extraction estimate counts the spelling guide's characters.                                                                                                                                                                                                                         |
| `guides/configuration.md`             | `9fc521de3cb0` | `advanced.extraction.spelling_guide` row.                                                                                                                                                                                                                                               |
| `guides/reruns.md`                    | `e26956039046` | `spelling_guide` among the settings that start extraction again.                                                                                                                                                                                                                        |
| `faq.md`                              | `13e7ec7b74c2` | Stored text and what pydelity sends now mention the spelling guide.                                                                                                                                                                                                                     |

Docstring: `src/pydelity/pipeline/runner.py` (`c3dd07ef589f`, unchanged since),
`_issue_place` says the place names the unit any issue's details give. Prose
only.

Assessed with no change in the first pass and still so: `README.md`, `index.md`,
`start/*.md`, `guides/python.md`, `guides/translation.md`, `examples/config.*`.

### Acceptance conditions

- `AC-037`: met. Spelling guide setting in `page-extraction.md`,
  `configuration.md`, `reruns.md`, `costs.md`, `faq.md`. Captions naming several
  items in `page-extraction.md` and `assembly.md`. Notation and ruby in
  `page-extraction.md`. Partly covered places in `projection.md` and
  `command-line.md`. New hints (`text_outside_box`) in `page-extraction.md`,
  `outputs.md`, `verifiers.md`; new issues (`section_left_out`,
  `section_uncited`) in `domain-schema.md`, `outputs.md`, `projection.md`.
  Rechecked in this pass: moving the symbol sentence keeps the setting's
  description right.
- `AC-043`: met. `models-and-providers.md` states when a sent-back answer is
  kept, lists every non-strict failure (all others strict), and gives the
  `left_because` values and their `report.html` labels. Step guides link to it.
  Rechecked: `DEV-025` and `DEV-026` add no check and change no strictness.
- `AC-048`: met. Symbol the stored text lacks, and the guide-off instructions
  for a page with no guide lines: `page-extraction.md` (The spelling guide).
  Full-width row kept as one cell by both steps: `domain-schema.md` (the
  table-row bullet, linking to projection) and `projection.md` (What is sent).
  Whole-text field for any text split by language: `domain-schema.md`, now with
  a heading, a title and a label among its examples.
- `AC-053`: met in this pass. Every symbol the image shows, a pointer included,
  on every page with or without the guide, and a field's prompt keeping its
  printed symbols: `page-extraction.md` (What you get), checked against
  `_RULES_LAST` and `_rules`.
- Other criteria, each checked against the code before writing:
  - `AC-001`: Printed page number agreement: `outputs.md`.
  - `AC-002`: Survey prompt rule for continuation notes. Prompt-only, no setting
    or output of its own: no doc change.
  - `AC-003`: Survey prompt rule for region boxes. Prompt-only: no doc change.
  - `AC-004`: Spelling guide sent when stored text is `good`:
    `page-extraction.md` (The spelling guide), `models-and-providers.md`,
    `faq.md`.
  - `AC-005`: The image decides a symbol's count: `page-extraction.md` (The
    spelling guide).
  - `AC-044`: A symbol the stored text lacks is written: `page-extraction.md`
    (The spelling guide), checked against `_SPELLING_GUIDE`.
  - `AC-050`: The symbol rule every page gets, the lines rule kept:
    `page-extraction.md` (What you get), checked against the Text paragraph and
    "The whole page" in `_RULES_LAST`.
  - `AC-051`: A field's prompt keeps its printed symbols: `page-extraction.md`
    (What you get), checked against the field line in `_RULES_LAST`.
  - `AC-006`: `spelling_guide` setting, on by default: `page-extraction.md`,
    `configuration.md`, `reruns.md`, `costs.md`.
  - `AC-045`: A page with no guide lines gets the guide-off rules:
    `page-extraction.md` (The spelling guide), checked against
    `_rules(guided=…)`.
  - `AC-007`: Raised and lowered text: `page-extraction.md` (Notation and ruby).
  - `AC-008`: Notation with no Unicode form: `page-extraction.md` (Notation and
    ruby).
  - `AC-009`: Ruby readings: `page-extraction.md` (Notation and ruby).
  - `AC-010`: Notation raises no text hint: `page-extraction.md` (text
    comparison).
  - `AC-011`: One-cell heading and list row fails `content`:
    `page-extraction.md` (checks).
  - `AC-012`: Repeated stored lines counted once: `page-extraction.md` (text
    comparison).
  - `AC-013`: 12-point figure crop margin: `page-extraction.md` (How a page is
    read), `outputs.md`.
  - `AC-014`: `text_outside_box` hint: `page-extraction.md`, `outputs.md`,
    `verifiers.md`.
  - `AC-015`: Hidden form fields left out: `page-extraction.md` (How a page is
    read, hints).
  - `AC-016`: `caption_of` is a list: `page-extraction.md`.
  - `AC-017`: Captions of one or two items pass: `page-extraction.md`; the rule
    is listed in the generated `extraction-checks` page.
  - `AC-018`: Assembly links each listed ref: `assembly.md`.
  - `AC-019`: Joining a text item to a marked list entry fails `joins`:
    `page-breaks.md`.
  - `AC-020`: Entry IDs only for `continue_entry`: `page-breaks.md`.
  - `AC-021`: Two languages share a record only inside one top-level section:
    `domain-schema.md`.
  - `AC-022`: When a section may be left out: `domain-schema.md`.
  - `AC-023`: `section_left_out` issue: `domain-schema.md`, `outputs.md`,
    `command-line.md`.
  - `AC-046`: Table row gives one cell per column, full-width row one cell:
    `domain-schema.md`, checked against the "Table rows" paragraph of
    `proposer_instructions`.
  - `AC-052`: Whole-text field wherever a record splits a text by language, with
    a heading, a title and a label among the examples: `domain-schema.md`,
    checked against the "Text printed more than once" paragraph.
  - `AC-026`: A form field's prompt is content: `domain-schema.md`.
  - `AC-027`: Mixed sections: `domain-schema.md`.
  - `AC-028`: Sort place of an item that cites nothing: `projection.md` (How the
    answers are merged).
  - `AC-029`: Repeated plain values kept: `projection.md` (How the answers are
    merged).
  - `AC-030`: `required` for a window's own record: `projection.md` (How an
    answer is checked), `models-and-providers.md` table.
  - `AC-031`: Each bulleted line is its own quote, without its marker:
    `projection.md`.
  - `AC-032`: Table rows in projection: `projection.md`.
  - `AC-033`: Table rows and cells covered only by a copy or quote:
    `projection.md` (The coverage report).
  - `AC-034`: `partly_cited` places: `projection.md` (The coverage report),
    `command-line.md`.
  - `AC-035`: `section_uncited` issue: `projection.md`, `outputs.md`,
    `command-line.md`.
  - `AC-049`: Non-strict native output for projection on OpenAI. No doc change:
    no guide describes how a step asks for its answer's format, and every guide
    already treats OpenAI models as usable for projection.
  - `AC-038`: The retry rule in every step that checks answers:
    `models-and-providers.md` (When an answer fails a check), linked from each
    step guide.
  - `AC-039`: Strict failures always go back: `models-and-providers.md`.
  - `AC-040`: What the send-back message lists: `models-and-providers.md`.
  - `AC-041`: `left_because` and the report labels: `models-and-providers.md`,
    `outputs.md`.
  - `AC-042`: A verifier correction is not sent back again: `verifiers.md`,
    `models-and-providers.md`.
- `AC-036`: Tester-owned evidence in the verification report. Not redefined
  here.
- Retired `AC-024`, `AC-025` and `AC-047` are history. Their guide text was
  replaced by the `AC-046` and `AC-052` text above.

## Checks and Applicability

This pass, from the repository root on `bcea2ce` plus the edits, 2026-12-15:

- `node .standards/bin/check.mjs` at entry: 4 problems, all in this record
  (`COMPLETE` without `AC-050` to `AC-053`). Reopened as `IN_PROGRESS` and fixed
  by this pass. Result before handoff under Resume and Conclusion.
- `uv run --locked --offline python scripts/generate_reference_docs.py`
  (`UV_CACHE_DIR=$TMPDIR/uv-cache`): "Wrote 21 reference pages", exit 0.
- `uv run --locked --offline prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  (outside the sandbox, which blocks `~/.cache/prek`): 24 files formatted,
  exit 0. Afterward `git status` shows no change under `reference/`, so the
  reference pages match the code. The run also reflowed the user's
  `artifacts/issues_to_fix.md`, which is outside this role's editing boundary
  and was clean at entry, so it was restored with `git checkout` (see the
  non-blocking limit below).
- `uv run --locked --offline prek run markdownlint-cli2 --all-files` (outside
  the sandbox): Passed.
- From `docs/`: `pnpm run build`: 44 pages built, exit 0.
  `pnpm run check-links`: "Checked local links and fragments in 44 HTML pages.",
  exit 0. Run after the last guide edit. `pnpm install` not run; the existing
  `node_modules` served.
- Inspection: each changed sentence read against the code named in Assessed
  Inputs. A scan of the added lines for workflow IDs, role and cycle names,
  issue numbers, British spellings and stock phrasing found nothing.
- Not run: `just test`, `pytest` and `ruff`. No code or test changed in this
  pass, and Tester and implementation Reviewer ran the suite on `48ae3e7`, whose
  code and tests are the current ones.
- After this record was written: the formatter and
  `markdownlint-cli2 --all-files` again, results under Resume and Conclusion.

Earlier passes' runs (reference generation, Markdown format and lint, docs build
and link check, and `ruff` on `runner.py`) are superseded for the guides above
by this pass's runs, and still apply to `runner.py`, which has not changed.

## Discrepancies, Dependencies, and Remaining Work

- Open discrepancies: `NONE`.
- The Developer edited `guides/projection.md` and `guides/outputs.md` in the
  first development pass. Those edits were adopted after checking them.
- Dependency: final review of the deliverable (`REVIEWING_FINAL`,
  `FINAL_DELIVERABLE`), next in frame 1's rerun, then synchronization when the
  frame resumes. Neither is claimed here.
- Non-blocking limit: `artifacts/issues_to_fix.md` (user-owned, blob
  `3f116defe864`) is not in Prettier's format, and the issue 28 "After the fix"
  note ends with a stray `vvvvvvv`. The Markdown formatter reflows the file
  whenever it runs, including from the commit hook, which checks every Markdown
  file when a commit touches one. Left for the user. It does not affect the
  guides or their checks.
- Not shown by these checks: whether the model keeps the symbols on real PDFs.
  Those are the user's real runs, outside acceptance as the scope says, and the
  guides state the instructions, not those outcomes.

## Resume and Conclusion

- The full documentation gate passes for the current inputs. This state is a
  rerun inside frame 1, before its `RerunThrough` (`REVIEWING_FINAL`), so the
  handoff is a `FORWARD` to `REVIEWING_FINAL` with the frame kept.
- Final checks after this record and `STATE.md` were written: the formatter
  reformatted this record and again reflowed `artifacts/issues_to_fix.md`, which
  was restored. `markdownlint-cli2 --all-files`: Passed. `check.mjs` on a copy
  of `.standards/` with the state set back to `DOCUMENTING`: "STANDARDS check
  passed." `check.mjs` on the repository after the handoff reports 4 problems,
  all in the final review report (`COMPLETE` without `AC-050` to `AC-053`),
  which Reviewer reconciles on entry. None is in a file this role owns.
- Blocking question: `NONE`.
