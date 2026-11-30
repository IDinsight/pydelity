<!-- STANDARDS
Artifact: DOCUMENTATION
Cycle: survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8
-->

# Documentation Record

`Cycle`: `survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8`
`Status`: `COMPLETE` `Collaboration`: `AUTONOMOUS` `Target`: `ACTIVE_CHANGE`
`Target Detail`: `active cycle` `User Style`: `tony`

## Assessed Inputs and Boundary

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, recovery
  inactive, no outstanding obligations, `BlockedOn: NONE`. Current acceptance
  set `AC-001` to `AC-022`, none retired.
- Contract and owner evidence (SHA-256, first 16 hex digits), `<id>` the cycle
  ID:
  - Scope `.standards/docs/scope/<id>.md`: `d6681f173515781d`.
  - Design `.standards/docs/specs/<id>.md`: `7e3a89d3bb1e7e36`.
  - Plan `.standards/docs/development/<id>.md`: `36f9e5b372cfcc03`
    (`COMPLETE`).
  - Verification `.standards/docs/verification/<id>.md`: `217d218a1a240afc`
    (`COMPLETE`, `FULL`).
  - Implementation review `.standards/docs/reviews/<id>/implementation.md`:
    `c3f8c9b695061187` (`COMPLETE`, no material findings).
  - Context `.standards/CONTEXT.md`: `2b1de2d3b51542e9`.
- Range: baseline `4910257` (0.3.0 code on `main`; `7b4808c` adds only the
  release) to HEAD `25c4b50` on `tz6/step4`, clean tree at the start of this
  pass. This pass's changes are unstaged: the ten files below plus this record.
  No staged, untracked (other than this record), moved or deleted content.
- Behavior sources read: `surveying/validators.py` (`check_artifact_label`,
  `CHECKS`), `surveying/survey.py` (`_labels`, `survey_fingerprint` inputs),
  `extracting/validators.py` (`unmatched_labels`), `extracting/prompts.py`
  (`neighbor_label`, `_images_line`), `extracting/extraction.py` (module
  docstring, `_saved_page` damage warning), `utils/files.py`
  (`load_model`), `pipeline/runner.py` (`load_run`), `surveying/schemas.py`
  (`Artifact`), the generated reference pages `survey-checks.md`,
  `configuration.md` and `page-json.md`. `git diff --stat 4910257 HEAD` over
  `src/pydelity/api.py`, `pipeline/`, `cli` and the schemas shows only
  `extracting/schemas.py` (the new field), `pipeline/runner.py` (estimate call
  sites) and `review.py` (the check name) changed among the public API.
- Editing boundary: the README, the docs site's guides, start pages and FAQ, and
  `artifacts/next_cycle_inputs.md`. Generated reference pages, docstrings,
  examples and config stay Developer's. No source, test, config or tooling file
  was changed.
- Styles: `styles/universal.md`, user style `tony`
  (`.standards/user-styles/documenter/tony.md`), and `styles/python.md` for the
  new Python example. `references/readme.md` not loaded: no README restructure
  and no API contract change in the README.
- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist).
- Session: this record's author also wrote the documentation. Final review needs
  a fresh session.

## Documentation Work and Evidence

Audience: pydelity users who run the CLI or Python API and read the docs site;
for `artifacts/next_cycle_inputs.md`, the next cycle's roles.

Saved outcomes (SHA-256, first 16 hex digits, after formatting):

| File | Identity | Change |
| --- | --- | --- |
| `docs/src/content/docs/guides/page-extraction.md` | `a6064669706957d5` | New section "Choose the neighboring pages": values 0, 1, 2 and default 1, what a request shows at each, edges of the PDF, unselected pages still shown, the verifier gets the same images, cost and up to 3 or 5 images, YAML and Python examples, no CLI option, the settings error, and that a change extracts every selected page again but not the survey. "What you get" and "How a page is read" no longer say a request shows one page on each side. "Check the survey first" explains an `artifact_label` issue. |
| `docs/src/content/docs/guides/outputs.md` | `c17540d5c176a2d6` | "The review list" gains a paragraph on `artifact_label`: what it checks, that `other` doesn't count, the effect on page extraction, that it sends the surveyor's answer back and the verifier's correction back, that a still-failing correction isn't kept, and the review issue and its `details` when the kept answer still fails. |
| `docs/src/content/docs/guides/models-and-providers.md` | `47f7f5ca322692cc` | Request contents name the neighboring pages and the setting; "up to three page images" now gives up to five at 2. |
| `docs/src/content/docs/guides/costs.md` | `d02bdb5777355821` | The estimate counts the neighboring pages the setting asks for; "Spend less" adds `neighbor_pages` 0. |
| `docs/src/content/docs/guides/configuration.md` | `252713cd69cac1d7` | Advanced settings table row for `advanced.extraction.neighbor_pages`, default `1`, in alphabetical place. |
| `docs/src/content/docs/guides/reruns.md` | `b2431fd58916b53f` | A page file's reuse inputs include `neighbor_pages`. |
| `docs/src/content/docs/guides/verifiers.md` | `0e37e8c3b3c23afb` | Page extraction's verifier gets the same neighboring page images. The quoted extraction-with-verifier estimate is now "at most $10.67" (check 4). |
| `docs/src/content/docs/guides/page-breaks.md` | `ede7d279a879c1f9` | "A box in two forms" notes no neighboring pages at 0. |
| `docs/src/content/docs/faq.md` | `c3c597a282a5826c` | "What does pydelity send" and "How much does a run cost?" no longer fix one page on each side, and link the new section. |
| `artifacts/next_cycle_inputs.md` | `42452d7166e01a8f` | See `AC-017` below. |

Checked and left unchanged: `README.md` (`619edeafa74b140c`), `index.md`
(`df6c9af2751bcb2b`), `start/first-survey.md` (`98398b4854229874`),
`guides/python.md` (`5d1abd060c15a670`), `guides/command-line.md`
(`4157ba376a838dd8`), `start/install.md`, `need-help.md` and `contributing/`.
None describes the survey's checks one by one, the neighboring pages or the
furniture label, and their commands and code use no API or CLI option this
cycle changed (checks 4 and 6).

Acceptance accounting:

- `AC-014`: `guides/outputs.md` "The review list" (what it checks, sent back for
  the surveyor and the verifier, correction not kept, issue listed with its
  `details`), `guides/page-extraction.md` "Check the survey first", and the
  generated `reference/survey-checks.md` C8 (Developer's, matches the code).
  Checks 1–3, 5.
- `AC-015`: `guides/page-extraction.md` "Choose the neighboring pages" (values,
  default, what a request shows, extractor and verifier, cost, re-extraction),
  plus `costs.md`, `models-and-providers.md`, `reruns.md`, `verifiers.md`,
  `page-breaks.md`, `faq.md`, `configuration.md`. No docs page, reference page
  or docstring says a request shows at most one page on each side (check 5).
  Values, the settings error and the cost ordering checked in check 4.
- `AC-016`: Reference pages match the code (`just lint` regenerates them with no
  change, check 1). Every quoted CLI estimate line in `first-survey.md`,
  `costs.md`, `verifiers.md` and `faq.md` was rerun on 0.4.0 (check 4); one
  changed and was corrected. The new YAML and Python example forms were run
  through `pydelity.aestimate` (check 4). Other commands and examples use
  unchanged APIs and options (check 6).
- `AC-017`: In `artifacts/next_cycle_inputs.md`, the two entries "Layout rules
  before label descriptions" and "A check of the survey's profile in code" are
  gone from "Pushed to later steps", and their content that still matters moved
  to "Observations left for later". No work moved to a later step this cycle:
  the scope's non-goals were excluded at scoping, not deferred, and the
  remaining limits are recorded as risks. "User decisions that apply to later
  steps" records 0.4.0's choices: `artifact_label` is a check, not a hint;
  `PROMPT_VERSION`, `PROBE_VERSION` and every `schema_version` stay 1 after
  0.4.0's prompt changes; the `neighbor_pages` range, default, both-sides rule,
  no CLI option and page-file field; Anthropic-only real runs; the major-issues
  review bar. Risks and observations about the furniture label and the
  neighboring pages describe 0.4.0: C8 and its rule and their edge, the label
  sentence and its unmeasured effect, page files written before 0.4.0 failing
  to load and being extracted again, a 0.3.0 survey reused without C8, the
  pre-survey text allowance at 0 and 2, the per-step token figure, up to 5
  images, rendering up to five times, and 0.3.0's figures marked as one page on
  each side. The step 3 records' commit and 0.3.0's release are filled in, and
  the release loose end now names 0.4.0 (check 7).
- `AC-001`, `AC-002`, `AC-003`, `AC-004`, `AC-022`: behavior verified by
  Tester and Reviewer. User docs: covered under `AC-014`.
- `AC-005`: the prompt sentence is internal wording. No user doc describes
  prompt text, so no user-doc change. Recorded for the next cycle in
  `next_cycle_inputs.md` under `AC-017`.
- `AC-006`, `AC-007`, `AC-008`, `AC-009`, `AC-010`, `AC-011`: behavior verified
  by Tester and Reviewer. User docs: covered under `AC-015`. The example config
  files are Developer's (`AC-011`).
- `AC-012`, `AC-013`: tests and CI, no documentation impact.
- `AC-018`, `AC-019`: packaging and release setup unchanged, so
  `contributing/releases.md` needs no change. No documentation impact.
- `AC-020`, `AC-021`: the user's real runs. No documentation impact now (see
  Discrepancies).

## Checks and Applicability

All commands ran from the repository root on macOS on 2026-11-30, against HEAD
`25c4b50` plus this pass's unstaged changes. `uv`-based recipes ran outside the
sandbox, which blocks uv's cache. `gh` ran outside it too, since the sandbox's
proxy fails TLS verification for `api.github.com`.

1. `node .standards/bin/check.mjs` at entry: "STANDARDS check passed.", exit 0.
   `just lint`, exit 0: reference pages regenerated, Markdown formatted, then
   STANDARDS check passed, markdownlint passed, ruff, `ty check`, interrogate
   100% and zizmor with no findings. `git status` afterwards showed no change
   under `docs/src/content/docs/reference/`, so the reference pages match the
   code.
2. After the last edits, `just lint-markdown`: "0 file(s) formatted", STANDARDS
   check passed, markdownlint-cli2 passed. A stray `just docs-reference` run
   left the reference pages unformatted, and a further `just lint-markdown`
   restored them; `git status` then listed only the ten files above and this
   record. Later, a direct `node scripts/format_markdown.mjs` run (meant for
   this record) used Homebrew's Prettier 3.3.3 instead of prek's, reformatted
   every Markdown file, added blank lines to `AGENTS.md`, `CLAUDE.md` and
   `artifacts/design_brief.md`, and added one before a nested list in
   `next_cycle_inputs.md`. The three files were restored with `git checkout`
   (they had no other changes), the blank line was removed, and
   `just lint-markdown` passed. Every hash in the table matches after that.
3. Site build in `docs/`: `pnpm run build`, 32 pages built, exit 0 (one
   existing `i18n` collection warning). `pnpm run check-links`: "Checked local
   links and fragments in 32 HTML pages.", exit 0. The built
   `guides/page-extraction/` has the `choose-the-neighboring-pages` anchor, and
   `guides/outputs/` and `guides/page-extraction/` hold `artifact_label`.
4. Scratch `<scratchpad>/doc_checks.py` (not kept), run with `.venv/bin/python`.
   The editable install links to `src/`. It started `MockProviders` from
   `tests/fixtures/mock_providers.py` with the 1040A scan's survey, page and
   break answers and ran `.venv/bin/pydelity <scan> --output-dir <tmp> --yes`
   three times with the pause on, all exit 0:
   - verifiers off: survey "about $0.24, at most $2.53", extraction "about
     $0.27, at most $4.94 (2 pages, up to 6 requests …)", page breaks "about
     $0.14, at most $2.49 (1 break, up to 3 requests …)", as quoted in
     `first-survey.md`, `costs.md` and `verifiers.md`.
   - extraction and page-break verifiers on (config file): extraction with its
     verifier "about $0.54, at most $10.67" where `verifiers.md` quoted $10.66,
     now corrected; page breaks with its verifier "about $0.29, at most $4.99",
     as quoted.
   - `pydelity.aestimate`: the scan's survey with `verify=True` 0.47 and 5.46,
     as `verifiers.md` quotes; `irs_form_w9.pdf` (6 pages) survey 0.36 and 2.90,
     as `faq.md` quotes; the 8-page CAPS excerpt with `pause=False` and
     `advanced={"extraction": {"neighbor_pages": N}}`, the docs' Python form,
     gives extraction 1.11, 1.38 and 1.61 expected at 0, 1 and 2; with 3 it
     raises `ConfigError` "advanced.extraction.neighbor_pages: Input should be
     less than or equal to 2 (got 3)".
5. Wording sweeps over `README.md`, `docs/src/content/docs`, `src`, `scripts`
   and `examples` for "C1 to C7", "one page on each side", "1 to 3 images",
   "page before and the page after", "pages before and after it" and "up to
   three page images": the remaining hits say "by default", name the setting,
   or are docstrings that already give the count
   (`extracting/extraction.py` module docstring, `_images_line`, `plan_pages`).
   The added lines in `docs/` hold no plan, acceptance or finding IDs, cycle or
   role names, dates, release numbers or numbered steps, and no British
   spellings.
6. Unchanged examples, by inspection: the README's and `guides/python.md`'s
   Python examples use `arun`, `RunResult.pages`, `breaks` and `record.review`,
   and the CLI examples use options whose code did not change in
   `4910257..25c4b50`. The CLI's `--help` lists no new option.
7. `artifacts/next_cycle_inputs.md` claims checked against code and records:
   `_labels` drops empty, repeated and model-made `other` names; `load_model`
   reports a `ValidationError` as damage and `_saved_page` warns
   `damaged_output`; `load_run`'s docstring raises `OutputError` on a page file
   that doesn't match its schema; the survey's fingerprint holds
   `PROMPT_VERSION`, not the prompt text; neighbor labels say "page index" in
   lower case. The 140-issue run is `caps-0.3.0-box-verify` in the step 3
   documentation record at `5dd1686`. Release: PyPI's JSON lists 0.3.0, `gh
   release view v0.3.0` shows it published 2026-11-30T15:45:31Z, and the Docs
   workflow succeeded on tag `v0.3.0`.
8. `node .standards/bin/check.mjs` after this record was completed and the
   state moved to `REVIEWING_FINAL`: see the Resume section.

Not run: the docs site's deployment and the GitHub CI run (no pull request
exists), and real model runs (the user's, `AC-020`, `AC-021`).

## Discrepancies, Dependencies, and Remaining Work

`NONE` open for Documenter.

Non-blocking dependencies, owned elsewhere:

- `AC-020`, `AC-021` (user): if the real runs bring observations worth keeping,
  such as the cost at `neighbor_pages` 0 or 2 or a survey failing
  `artifact_label`, they belong in `artifacts/next_cycle_inputs.md` through user
  rework to Documenter. The current text makes no claim about those runs.
- `AC-013` (user, then final Reviewer): CI on the pull request to `main`.
- `AC-019` (release after sign-off): release-please's 0.4.0 pull request.

## Resume and Conclusion

- The full Documenter gate passes for the current inputs. Every input hash
  listed above was taken again before the handoff and matches.
- Next: final review, kind `FINAL_DELIVERABLE`, in a fresh session.
- Blocking question: `NONE`.
- No guided step is pending.
- Commit suggestion for the user:
  `docs: describe the furniture-label check and the neighbor_pages setting`.
