<!-- STANDARDS
Artifact: DOCUMENTATION
Cycle: investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b
-->

# Documentation Record

`Cycle`: `investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b`
`Status`: `COMPLETE` `Collaboration`: `AUTONOMOUS` `Target`: `ACTIVE_CHANGE`
`Target Detail`: `active cycle` `User Style`: `tony`

## Assessed Inputs and Boundary

Current pass (rerun under recovery frame 1):

- Workflow: `STANDARD`, `FULL_DELIVERABLE`, `BROWNFIELD`, state `DOCUMENTING`
  after a `FORWARD` from `REVIEWING_IMPLEMENTATION`. Recovery active with frame
  1 (`From` `REVIEWING_FINAL`, `Owner` `SCOPING`, `ResumeAt` `REVIEWING_FINAL`,
  `RerunThrough` `DOCUMENTING`), which holds final review
  `.standards/docs/reviews/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b/final-deliverable.md#F-001`
  and `#F-002` and the user's rework adding issues 24 to 27. No outstanding
  obligations, `BlockedOn: NONE`. `STATE.md` at entry: blob `63ca1e2ad7ed`.
- Inputs at entry (blob prefixes): scope `ced38a81134f` (current set `AC-001` to
  `AC-049`; `AC-024` and `AC-025` retired, replaced by `AC-046` and `AC-047`),
  technical design `56db3d07e1fb`, development plan `9c29b2f74f26` (`COMPLETE`,
  `DEV-001` to `DEV-024` `DONE`), verification report `32ceb1c3e0fd`
  (`COMPLETE`, `FULL`), implementation review `9750fdb14a82` (`COMPLETE`, later
  dependencies `AC-037`, `AC-043`, `AC-048` on this role), final review
  `5d2bb831ce5e` (`BLOCKED`, read for its findings and notes), context
  `3fb5c1416883`, `artifacts/issues_to_fix.md` `8d91ea469653`.
- Code read for this pass (blob prefixes): `extracting/prompts.py`
  `1b15f88433cd` (`_SPELLING_GUIDE`, `_rules(guided=…)`, `extract_page`,
  `verify_page`), `extracting/llm.py` `07a8b2ae86a0`, `extracting/extraction.py`
  `9f0b2bd3c4aa` (`request_sizes`), `proposing/prompts.py` `ebdb16edca04`
  (whole-text and "Table rows" paragraphs), `projecting/prompts.py`
  `082cc577f062` (`_TABLE_ROWS`), `projecting/agents.py` `95e19a51e898`,
  `providers/factory.py` `630966d8e9ff` (`structured_output(strict=…)`).
- Repository: `HEAD` `e820786` on `tz6/issues-to-fix`, clean at entry. Changes
  since the first pass's commit `210159a`: `62599b9`, `e8e7eb5`, `f88cb38`
  (code), `139eff8` (tests), scope, design and issues-file commits. No file
  under `docs/` changed between `210159a` and `e820786`. The cycle's comparison
  range stays `e36f414..HEAD`.
- Collaboration, target and user style: the saved `AUTONOMOUS`, `ACTIVE_CHANGE`
  and `tony` (`.standards/user-styles/documenter/tony.md`, named again in this
  invocation).
- Styles loaded: `styles/universal.md`, user style `tony`. No technology style
  applies, since only Markdown guides changed. Project references: `NONE`
  (`.standards/project-references/` is absent).

First pass (commit `210159a`), kept for history: entry after a `FORWARD` from
`REVIEWING_IMPLEMENTATION` with recovery inactive; inputs scope `9ed5f961132e`,
design `2c38c0b971ea`, plan `85b1badf1b44`, verification `d35c89c79acd`,
implementation review `45d7af681427`, context `3fb5c1416883`; `HEAD` `cc18c9e`.

## Documentation Work and Evidence

Audiences: people who run pydelity from the command line or Python and read its
outputs (`docs/` site guides), and people who configure it. The generated
reference pages (`docs/src/content/docs/reference/`) come from code through
`scripts/generate_reference_docs.py`.

### This pass: issues 24 to 27

Changed files, under `docs/src/content/docs/`, with final blob prefixes:

- `guides/page-extraction.md` (`72c5cc04fff9`), "The spelling guide": every
  symbol the image shows is written even when the stored text lacks it; a page
  that sends no guide lines with the guide on gets the guide-off instructions;
  the guide's rules, not only its lines, add to the request size the estimate
  counts.
- `guides/domain-schema.md` (`b4597e105ff2`): the whole-cell field widened to a
  whole-text field for any text split by language, a figure's text included, and
  only that field may hold two languages; a full-width row stays one cell,
  matching projection, and the description states it; "with its failures listed"
  (see below).
- `guides/projection.md` (`57625cf27d12`): "with its failures listed" in place
  of "with every failure listed". Its table-row text already gave the full-width
  rule and matches `_TABLE_ROWS`.

The wording change in `domain-schema.md` and `projection.md` follows final
review's note that "every failure listed" was not accurate on a second
send-back, where the message leaves out a non-strict failure it already listed.
The new phrase matches the generated checks pages and links to the full rule.

Assessed with no change needed in this pass:

- `faq.md`: says the image decides what the page holds and the guide decides
  each character. Still true, and it links to the guide section.
- `guides/costs.md`: says the estimate counts the text sent with each page,
  guide included. Still true; the rules are part of what is sent.
- `guides/models-and-providers.md`: the guide is listed as sent when the stored
  text is readable and the setting is on. Still true. No guide or reference page
  describes how a step asks a provider for its answer's format, and none said
  projection fails on OpenAI, so issue 27's fix changes nothing a reader is
  told. Every guide already presents OpenAI models as usable for every step.
- `guides/configuration.md`, `guides/reruns.md`: the setting, its default and
  its effect on reruns are unchanged.
- Generated reference pages: regenerated with no diff after formatting. The new
  docstrings in `prompts.py`, `llm.py`, `extraction.py`, `agents.py` and
  `factory.py` are the Developer's and appear in no generated page.

### First pass (commit `210159a`), still applicable

None of these files changed between `210159a` and `e820786`, and the code each
row was checked against is unchanged apart from the guide rules, the estimate's
sizing, two schema prompt paragraphs and projection's output request, which this
pass covers above.

| File (under `docs/src/content/docs/`) | Blob           | What changed                                                                                                                                                                                                                                                                            |
| ------------------------------------- | -------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `guides/models-and-providers.md`      | `9fc458caeb77` | New "When an answer fails a check" section: strict and non-strict failures, the four outcomes of the retry rule, the `left_because` marks and report labels, a table of every non-strict failure, the verifier correction rule. Survey, assembly and translation failures named strict. |
| `guides/page-extraction.md`           | `26f8d6a85765` | New "The spelling guide" and "Notation and ruby" sections; `caption_of` as a list; hidden form fields; 12-point crop margin; one-cell heading and list row; dedupe of stored lines; `text_outside_box` hint; retry rule link. Superseded by `72c5cc04fff9` above.                       |
| `guides/outputs.md`                   | `f5d95be0154b` | `left_because` on the review list; printed page number agreement; `text_outside_box`; `section_left_out` in the schema findings; crop margin.                                                                                                                                           |
| `guides/page-breaks.md`               | `bbe6d85fe5ed` | Entry IDs only for `continue_entry`; marked-entry rule and its `joins` check; retry rule.                                                                                                                                                                                               |
| `guides/domain-schema.md`             | `999c67c4810b` | When a section may be left out and its `section_left_out` issue; language and whole-cell rules; table rows, mixed content, form prompts; `enums` and `reach` non-strict. Superseded by `b4597e105ff2` above.                                                                            |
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
  Rechecked in this pass: the guide section's changes keep the setting's
  description right.
- `AC-043`: met. `models-and-providers.md` states when a sent-back answer is
  kept, lists every non-strict failure (all others strict), and gives the
  `left_because` values and their `report.html` labels. Step guides link to it.
  Rechecked: `DEV-022` to `DEV-024` add no check and change no strictness, so
  the table stands; the two step guides now say "with its failures listed".
- `AC-048`: met in this pass. Symbol the stored text lacks, and the guide-off
  instructions for a page with no guide lines: `page-extraction.md` (The
  spelling guide). Full-width row kept as one cell by both steps:
  `domain-schema.md` (the table-row bullet, linking to projection) and
  `projection.md` (What is sent). Whole-text field for any text split by
  language: `domain-schema.md`.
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
  - `AC-006`: `spelling_guide` setting, on by default: `page-extraction.md`,
    `configuration.md`, `reruns.md`, `costs.md`.
  - `AC-045`: A page with no guide lines gets the guide-off rules:
    `page-extraction.md` (The spelling guide), checked against
    `_rules(guided=…)` and both callers passing `guide=` from `guide_lines`.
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
  - `AC-047`: Whole-text field for any text split by language:
    `domain-schema.md`, checked against the same function's paragraph.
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
    already treats OpenAI models as usable for projection. See the no-change
    list above.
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
- Retired `AC-024` and `AC-025` are history. Their first-pass guide text
  (cell-only whole field, table rows without the full-width rule) is replaced by
  the `AC-046` and `AC-047` text above.

## Checks and Applicability

This pass, from the repository root on `e820786` plus the edits, 2026-12-15,
after the last edit unless noted:

- `node .standards/bin/check.mjs` at entry: 6 problems, all in this record
  (`COMPLETE` without `AC-044` to `AC-049`). Reopened as `IN_PROGRESS` and fixed
  by this pass. Result before handoff under Resume and Conclusion.
- `uv run --locked --offline python scripts/generate_reference_docs.py`
  (`UV_CACHE_DIR=$TMPDIR/uv-cache`): "Wrote 21 reference pages", exit 0.
- `uv run --locked --offline prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  (outside the sandbox, which blocks `~/.cache/prek`): 24 files formatted,
  exit 0. Afterward `git status` shows no change under `reference/`, so the
  reference pages match the code. A one-word edit after this run ("also" to
  "even", same length) leaves line wrapping unchanged.
- `uv run --locked --offline prek run markdownlint-cli2 --all-files` (outside
  the sandbox): Passed.
- `docs/`: `pnpm run build`: 44 pages built, exit 0. `pnpm run check-links`:
  "Checked local links and fragments in 44 HTML pages.", exit 0. Run after the
  last guide edit. `pnpm install` not run; the existing `node_modules` served.
- Inspection: each changed sentence read against the code named in Assessed
  Inputs. A scan of the added lines for workflow IDs, role and cycle names,
  issue numbers, British spellings and stock phrasing found nothing.
- Not run: `just test` and `pytest`. No code or test changed in this pass, and
  Tester and implementation Reviewer ran the suite on the current code.
- This record: markdownlint first failed on a table here (MD060, unaligned
  pipes). The table became a list, after which the formatter and
  `markdownlint-cli2 --all-files` passed.
- `node .standards/bin/check.mjs` after `STATE.md` records the resume:
  "STANDARDS check passed.", exit 0.

First pass (on `cc18c9e` plus its edits): reference generation, Markdown format
and lint, docs build and link check all passed, and `ruff` passed on
`runner.py`. Superseded for the files above by this pass's runs. Still
applicable to `runner.py`, which has not changed since.

## Discrepancies, Dependencies, and Remaining Work

- Open discrepancies: `NONE`.
- The Developer edited `guides/projection.md` and `guides/outputs.md` in the
  first development pass. Those edits were adopted after checking them.
- Final review's
  `.standards/docs/reviews/investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b/final-deliverable.md#F-001`
  and `#F-002` stay with final review, which owns their status. This pass gives
  it the guide changes those findings needed (`AC-048`).
- Dependency: final review of the deliverable (`REVIEWING_FINAL`,
  `FINAL_DELIVERABLE`), which frame 1 resumes. Not claimed here.
- Not shown by these checks: whether the model keeps the symbols and whether
  OpenAI accepts the non-strict request on real PDFs. Those are the user's real
  runs, outside acceptance as the scope says, and the guides state the rules,
  not those outcomes.

## Resume and Conclusion

- The documentation gate passes for the current inputs. This state is frame 1's
  `RerunThrough`, so the frame pops and the workflow resumes at
  `REVIEWING_FINAL` with `Handoff.Kind: RESUME`.
- Blocking question: `NONE`.
