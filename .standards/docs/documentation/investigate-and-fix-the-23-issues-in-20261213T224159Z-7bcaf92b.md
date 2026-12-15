<!-- STANDARDS
Artifact: DOCUMENTATION
Cycle: investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b
-->

# Documentation Record

`Cycle`: `investigate-and-fix-the-23-issues-in-20261213T224159Z-7bcaf92b`
`Status`: `COMPLETE` `Collaboration`: `AUTONOMOUS` `Target`: `ACTIVE_CHANGE`
`Target Detail`: `active cycle` `User Style`: `tony`

## Assessed Inputs and Boundary

- Workflow: `STANDARD`, `FULL_DELIVERABLE`, `BROWNFIELD`, state `DOCUMENTING`
  after a `FORWARD` from `REVIEWING_IMPLEMENTATION`. Recovery inactive, no
  outstanding obligations, `BlockedOn: NONE`. `STATE.md` at entry: blob
  `0ff503fa8d8c`.
- Inputs at entry (blob prefixes): scope `9ed5f961132e`, technical design
  `2c38c0b971ea`, development plan `85b1badf1b44` (`COMPLETE`), verification
  report `d35c89c79acd` (`COMPLETE`, `FULL`), implementation review
  `45d7af681427` (`COMPLETE`), context `3fb5c1416883`.
- Repository: `HEAD` `cc18c9e` on `tz6/issues-to-fix`, clean apart from this
  record. Comparison range `e36f414..HEAD` (the range the implementation review
  uses; `e36f414` holds no `src/` change since `v0.7.1`).
- Collaboration and target: no saved choice and none in the request or scope, so
  the defaults for new work, `AUTONOMOUS` and `ACTIVE_CHANGE`. User style `tony`
  selected in the invocation (`.standards/user-styles/documenter/tony.md`).
- Styles loaded: `styles/universal.md`, user style `tony`, `styles/python.md`
  only where docstrings are read. Project references: `NONE`
  (`.standards/project-references/` is absent).

## Documentation Work and Evidence

Audiences: people who run pydelity from the command line or Python and read its
outputs (`docs/` site guides), and people who configure it. The generated
reference pages (`docs/src/content/docs/reference/`) come from code through
`scripts/generate_reference_docs.py`. The Developer regenerated them during the
cycle and they already state each check's strictness and the new fields.

Hand-written surfaces changed, with final blob prefixes:

| File (under `docs/src/content/docs/`) | Blob           | What changed                                                                                                                                                                                                                                                                            |
| ------------------------------------- | -------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `guides/models-and-providers.md`      | `9fc458caeb77` | New "When an answer fails a check" section: strict and non-strict failures, the four outcomes of the retry rule, the `left_because` marks and report labels, a table of every non-strict failure, the verifier correction rule. Survey, assembly and translation failures named strict. |
| `guides/page-extraction.md`           | `26f8d6a85765` | New "The spelling guide" and "Notation and ruby" sections; `caption_of` as a list; hidden form fields; 12-point crop margin; one-cell heading and list row; dedupe of stored lines; `text_outside_box` hint; retry rule link.                                                           |
| `guides/outputs.md`                   | `f5d95be0154b` | `left_because` on the review list; printed page number agreement; `text_outside_box`; `section_left_out` in the schema findings; crop margin.                                                                                                                                           |
| `guides/page-breaks.md`               | `bbe6d85fe5ed` | Entry IDs only for `continue_entry`; marked-entry rule and its `joins` check; retry rule.                                                                                                                                                                                               |
| `guides/domain-schema.md`             | `999c67c4810b` | When a section may be left out and its `section_left_out` issue; language and whole-cell rules; table rows, mixed content, form prompts; `enums` and `reach` non-strict.                                                                                                                |
| `guides/projection.md`                | `c4e6d52705fc` | Corrected the Developer's `section_uncited` example to the real summary line; "another window"; `shape` non-strict; table rows and bulleted text; retry rule. Merge order and `partly_cited` text came from the Developer and was checked against `projecting/merging.py`.              |
| `guides/verifiers.md`                 | `d712ab4e0783` | A correction a check sent back is not sent back again; `text_outside_box` in the hint table.                                                                                                                                                                                            |
| `guides/command-line.md`              | `cbea80e6c793` | The summary names the unit of any issue whose `details` give one; the uncited count includes places cited only in part.                                                                                                                                                                 |
| `guides/assembly.md`                  | `eec00df708af` | A caption can name several units, one per part.                                                                                                                                                                                                                                         |
| `guides/costs.md`                     | `2e6b3548c487` | The extraction estimate counts the spelling guide's characters.                                                                                                                                                                                                                         |
| `guides/configuration.md`             | `9fc521de3cb0` | `advanced.extraction.spelling_guide` row.                                                                                                                                                                                                                                               |
| `guides/reruns.md`                    | `e26956039046` | `spelling_guide` among the settings that start extraction again.                                                                                                                                                                                                                        |
| `faq.md`                              | `13e7ec7b74c2` | Stored text and what pydelity sends now mention the spelling guide.                                                                                                                                                                                                                     |

Docstring: `src/pydelity/pipeline/runner.py` (`c3dd07ef589f`), `_issue_place`
now says the place names the unit any issue's details give. Prose only.

Assessed with no change needed: `README.md`, `index.md`, `start/*.md` (the
survey's failures are all strict, so "up to two more times" stays right),
`guides/python.md` (its uncited count matches the summary's),
`guides/translation.md` (all failures strict, nothing new), `examples/config.*`
(the Developer added `spelling_guide`), and the generated reference pages
(regenerated with no diff).

Acceptance criteria:

- `AC-037`: met. Spelling guide setting in `page-extraction.md`,
  `configuration.md`, `reruns.md`, `costs.md`, `faq.md`. Captions naming several
  items in `page-extraction.md` and `assembly.md`. Notation and ruby in
  `page-extraction.md`. Partly covered places in `projection.md` and
  `command-line.md`. New hints (`text_outside_box`) in `page-extraction.md`,
  `outputs.md`, `verifiers.md`; new issues (`section_left_out`,
  `section_uncited`) in `domain-schema.md`, `outputs.md`, `projection.md`.
- `AC-043`: met. `models-and-providers.md` states when a sent-back answer is
  kept, lists every non-strict failure (all others strict), and gives the
  `left_because` values and their `report.html` labels. Step guides link to it.
- Other criteria, each checked against the code before writing:
  - `AC-001`: Printed page number agreement: `outputs.md`.
  - `AC-002`: Survey prompt rule for continuation notes. Prompt-only, no setting
    or output of its own: no doc change.
  - `AC-003`: Survey prompt rule for region boxes. Prompt-only: no doc change.
  - `AC-004`: Spelling guide sent when stored text is `good`:
    `page-extraction.md` (The spelling guide), `models-and-providers.md`,
    `faq.md`.
  - `AC-005`: The image decides a symbol's form: `page-extraction.md` (The
    spelling guide).
  - `AC-006`: `spelling_guide` setting, on by default: `page-extraction.md`,
    `configuration.md`, `reruns.md`, `costs.md`.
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
  - `AC-024`: Table row gives one cell per column: `domain-schema.md`.
  - `AC-025`: Whole-cell field rule: `domain-schema.md`.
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

## Checks and Applicability

All from the repository root unless noted, after the last edit:

- `python scripts/generate_reference_docs.py` (`UV_CACHE_DIR=$TMPDIR/uv-cache`,
  `uv run --locked --offline`): "Wrote 21 reference pages", exit 0; no diff
  after formatting, so the reference pages match the code.
- `prek exec prettier-markdown -- node scripts/format_markdown.mjs` (outside the
  sandbox, which blocks `~/.cache/prek`): exit 0, "0 file(s) formatted" on the
  final run.
- `prek run markdownlint-cli2 --all-files` (outside the sandbox): Passed.
- `.venv/bin/ruff check` and `ruff format --check` on `runner.py`: passed.
  `uv run` could not fetch ruff offline, so the project venv's ruff was used.
- `docs/`: `pnpm run build` exit 0, 44 pages; `pnpm run check-links` exit 0,
  "Checked local links and fragments in 44 HTML pages."
- Inspection: each claim checked against the code named in Assessed Inputs
  (`utils/check_retries.py`, `pipeline/runner.py` `_issue_place` and
  `_projection_summary`, `report/html.py`, the step validators and prompts). A
  scan of the added lines found no workflow terms, IDs or stock phrasing.
- Not run: `just test` and `pytest` (no behavior changed), and `pnpm install`
  (`--frozen-lockfile --offline` stops without a TTY; the existing
  `docs/node_modules` served the build). The empty `.pnpm-store/` it left was
  removed.

## Discrepancies, Dependencies, and Remaining Work

- Open discrepancies: `NONE`.
- The Developer edited `guides/projection.md` and `guides/outputs.md` during the
  cycle. Those edits were adopted after checking them, and one example line was
  corrected to match the summary format.
- Dependency: final review of this documentation (`REVIEWING_FINAL`,
  `FINAL_DELIVERABLE`). Not claimed here.

## Resume and Conclusion

- The documentation gate passes. Next: forward handoff to Reviewer for the final
  deliverable review.
- Blocking question: `NONE`.
