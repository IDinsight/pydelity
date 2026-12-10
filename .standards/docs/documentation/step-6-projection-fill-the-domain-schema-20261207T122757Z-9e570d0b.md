<!-- STANDARDS
Artifact: DOCUMENTATION
Cycle: step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b
-->

# Documentation Record

`Cycle`: `step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b`
`Status`: `COMPLETE` `Collaboration`: `AUTONOMOUS` `Target`: `ACTIVE_CHANGE`
`Target Detail`:
`step-6-projection-fill-the-domain-schema-20261207T122757Z-9e570d0b`
`User Style`: `tony`

## Assessed Inputs and Boundary

### Pass 4 (current): rerun of frame 1 after the whole-record window rework

- Workflow: `STANDARD`, `FULL_DELIVERABLE`, Brownfield. Recovery frame 1 (from
  `REVIEWING_FINAL`, owner `ARCHITECTING`, `FailureType` `ARCHITECTURE`,
  `ResumeAt` `REVIEWING_FINAL`, `RerunThrough` `DOCUMENTING`), entered with a
  `RESUME` handoff from `REVIEWING_IMPLEMENTATION`. No outstanding obligation,
  `BlockedOn` `NONE`. The handoff asks this role for AC-031 (the generator left
  the window context lead-in and list off `projection-checks.md`), AC-032 (the
  projection and costs guides: whole-record windows, the estimate, keyed records
  merging only across answers, windows in reading order), AC-044 and AC-054.
- Reopened: pass 3's `COMPLETE` no longer held. `check.mjs` reported that the
  record did not account for AC-052 to AC-056. The scope added AC-052 to AC-056
  and retired AC-051 (replaced by AC-056). The design replaced windows per
  section, unit or box with one window per top-level section of the outline that
  fills the schema from its root. The code changed in `0a7ac34..e847c27`.
- Code changes reconciled (`0a7ac34..e847c27` outside `.standards/`): `98ef642`
  (placed page furniture sent, context, figure descriptions), `eab2622`,
  `1a3570b` (identifying places, never page furniture), `80d42da`, `376501e`,
  `0822570` (record headings, later replaced), `d56c87e` (array order by first
  unit, then the model's order), `27ddc55` (the proposal's field rules),
  `8a91c3d` (one window per top-level section, filled from the root, cut at half
  of `max_output_tokens`), `8f01c90` (the estimate with cache reads and output
  by printed characters), `b06ee86` (one answer's records kept apart, windows in
  reading order), and their tests (`fc7ad25`, `b97964d`, `b57c550`, `817557b`).
  Every page that describes projection's windows, merge, estimate or reuse was
  checked again against the code at `e847c27`.
- Inputs at HEAD `e847c27`, as git blob IDs (first 12 hex digits), rechecked
  unchanged at the gate check:
  - scope `.standards/docs/scope/<cycle>.md` `45b1d59fc25c`
  - design `.standards/docs/specs/<cycle>.md` `70548bf48cac`
  - plan `.standards/docs/development/<cycle>.md` `cc6842e44ad8`
  - verification `.standards/docs/verification/<cycle>.md` `65cc97399134`
  - implementation review `.standards/docs/reviews/<cycle>/implementation.md`
    `24803688c7f7` (passed, with the docs dependencies named in the handoff)
  - final review `.standards/docs/reviews/<cycle>/final-deliverable.md`
    `e1396726d262`
  - `.standards/CONTEXT.md` `f1ed59cd42a7`, `.standards/STATE.md` `9ca61d95170d`
    (before this pass's handoff update)
  - user style `.standards/user-styles/documenter/tony.md` `fe0837c6a97b`
  - code read for behavior: `projecting/places.py` `bcf5daa723e6`,
    `projecting/merging.py` `4d081492b2c5`, `projecting/prompts.py`
    `c82b0f24fe31`, `projecting/validators.py` `b9159c0aa6e6`,
    `projecting/projection.py` `4c1b6a44e21f`, `projecting/schemas.py`
    `79d1326e8ad9`, `costs/budget.py` `a6201d09e128`, `costs/pricing.py`
    `b64506397fa9`, `proposing/prompts.py` `c66dad5e08c4`, `api.py`
    `ad753624041b`, `config/schemas.py` `ecfbfe4c9b47`,
    `scripts/generate_reference_docs.py` `e9e2ddafaed7` (the last four as at
    HEAD, before this pass's prose edits).
- Baseline: `main` merge-base `477d215`. This pass's changes are the uncommitted
  working tree on top of `e847c27`.
- Editing boundary: prose in `docs/`, docstrings, and the generated-docs source
  `scripts/generate_reference_docs.py`. Changed in `src/`: three docstrings,
  prose only. Not changed: behavior, tests, `pyproject.toml`, `examples/`, error
  and log messages.
- Styles: `.claude/skills/documenter/styles/universal.md`, `styles/python.md`,
  user style `tony`. Project references: `NONE`.
- Examples come from no-cost stand-in runs of the CLI (`.venv/bin/pydelity`)
  through `tests/fixtures/mock_providers.py` with the committed canned answers,
  driven by scratch scripts outside the repository, on
  `tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf`:
  - `--no-pause --verbose`: exit 0. The first estimates (projection about $0.07,
    up to 3 requests), the log lines, one window `section:u-p0000-001` with 31
    units, 14 objects, 26 strings, 18 uncited places, 0 issues, the summary
    part, `domain.json` (`value` with `"dependents": []` and `"other_text": []`,
    the root object with no citations of its own, the `/lines/0` object), and
    the coverage entry for `u-p0001-007`.
  - the same with a `null` projection answer: the `window_uncited` line ("cites
    no place in the window's 31 units") and its summary.
  - a second run on the first output folder: "projection reused (1 window, 0
    asked, 1 reused; …)", cost $0.00 this run.
  - `pydelity.estimate` on an output folder with the notes and no saved answers:
    projection 0.086808 (about $0.09), 3 requests; with
    `advanced.projection.verify` on, 0.187032 (about $0.19), 6 requests.
  - the projector's user message built with `plan_projection`, quoted shortened
    in the guide.

### Earlier passes (history)

- Pass 3 (on `24035ed`, user rework during final review): the FAQ answer "What
  if my PDF is too long for the model?" listed every case that stops the run
  (AC-044), the chain-window target example in `guides/costs.md` used page
  indexes the target can hold (AC-032), and "Large PDFs" in
  `guides/models-and-providers.md` matched the FAQ. Those pages were checked
  again in this pass. Their stop lists still hold, apart from the "Other
  requests are not split" item, which this pass updates.
- Pass 2 (on `34428ce`, rerun of the earlier architecture frame): the generator
  read `places.py`'s docstring again, `window_uncited` got its section, the
  `LedgerEntry.target` docstring named the targets, the projection guide
  described the rules of that time, and the pages for requests too long for the
  context window were written (AC-041 to AC-044, AC-047 to AC-049). The long-PDF
  pages are unaffected by the window rework and keep that evidence.
- Pass 1 (committed as `e7ac1c3`) documented projection as first designed. Its
  content is superseded where later passes changed the pages.

## Documentation Work and Evidence

Saved identities are git blob IDs (first 12 hex digits) after this pass's last
`just lint-markdown` and `just lint-python` runs, which left them unchanged.

**Generated reference pages (AC-031).** Audience: users looking up exact checks
and settings.

- `scripts/generate_reference_docs.py` `42a1a995c2a0`: `projection_checks_page`
  now reads six paragraphs of `places.py`'s docstring after the summary (place
  names, placement, windows, order, the context lead-in and its list) and writes
  the list with `_bullets`. `" (`place_furniture`)"` is added to
  `_CHECK_REFERENCES`, so no code name reaches the page.
- `src/pydelity/projecting/places.py` `b022c4cc1c79` (module docstring, prose):
  the size limit is named as half of `advanced.projection.max_output_tokens`,
  with the cuts before a section's heading and between units, and the context
  list items are capitalized sentences, as in the project's other docstring
  lists.
- `src/pydelity/api.py` `4bd04a5f0b99` (`aproject` docstring, prose): each
  top-level section, and the text before the first heading, is one window, cut
  in parts when long.
- `src/pydelity/config/schemas.py` `312dcc83d8ff`
  (`ProjectionConfig.max_output_tokens` docstring, prose): a window holds at
  most half this many printed characters, unless one unit alone holds more. The
  field's description is read only by the generator, for
  `reference/configuration.md` (no code in `src/` reads `model_fields`).
- Regenerated with `just docs-reference` and formatted by `just lint`:
  `reference/projection-checks.md` `4de698d6af83` (the windows, size limit,
  order, context lead-in and list, no code names), `reference/python-api.md`
  `65f31d2a353f`, `reference/configuration.md` `796fb4eb23bd`. The other 18
  pages came out unchanged.

**Projection guide (AC-032, AC-056).** `guides/projection.md` `8c123bf06597`,
audience: users running projection and reading `domain.json`. Checked against
the code, the regenerated reference page and the stand-in runs:

- What you get: the answer gave no dependent and no other text, and the fill
  gives `[]`. The root object, ID `[]`, need not cite a place, and in the tax
  form its citations are those of the objects inside it. `$n` is explained with
  two records one answer gives with the same key fields, linking the merge
  section. A place includes page furniture.
- Coverage: the example's window is `section:u-p0000-001`, and page furniture is
  left out of the report.
- What is sent: one window per top-level section, or the text before the first
  heading, wherever the reading order puts the units. Page furniture is sent
  only when its own `parts` entry or a box's entry places it, once per printed
  text per node. The size limit is half of `max_output_tokens`, 64,000 printed
  characters by default, cut before section headings, then between units, never
  inside a unit. Windows run concurrently, sent and merged in the reading order
  of their first unit of the reading flow. The window ID, the piece line of a
  cut window, the context (headings above the first unit that the window doesn't
  hold, then page furniture on its pages) and the real request text, shortened
  to three unit lines with `node`. Unit line fields, `artifact` as the role of
  page furniture, figure descriptions sent but never copied, and what is not
  sent.
- Each answer fills the schema from its root, and a window that goes on with a
  record gives it again with its key fields and cites its heading from the
  context.
- AC-056: a heading placed inside a list or table, with an `x-verbatim` string
  field on the object holding it, fills that field, is cited there and goes in
  no item. A heading field of another type isn't filled this way. Matches
  `prompts.py`'s heading-field instruction and the verification report's AC-056
  evidence.
- Checks: `places` includes page furniture; `citations` covers every object
  other than the root; `window_uncited` quotes the real 31-unit line.
- Merge: window order follows the reading order; two items one answer gives are
  never one item; keyed records join only across answers, and a record from a
  later answer joins the first of the equal-key records that holds no record of
  its own answer (`merging.py` "holds no item from a window it came from");
  identifying places come from the window's units and its context's headings,
  never page furniture; a continued record joins through the heading; array
  order follows the first of an item's own window's units it cites, then the
  model's order, or window order across answers.
- New "What it costs": the shared part priced at the input price for the first
  `concurrent_requests` windows and at the cache-read price for the others, the
  window's text at the input price, output of one token per printed character
  plus 1,000 up to `max_output_tokens` (`costs/budget.py` `estimate_projection`,
  `TYPICAL_WINDOW_OUTPUT_TOKENS`); the tax form's $0.09 for up to 3 requests and
  $0.19 for 6 with the verifier, from `pydelity.estimate`.
- Answers are saved: the reuse inputs as a list (the window's text as sent apart
  from its ID, the answer form, the model and settings, the built-in
  instructions), and a new `max_output_tokens` cuts the windows again.

**Domain schema guide (AC-054).** `guides/domain-schema.md` `0f0dbd81fe99`, new
section "Text printed more than once, and headings of lists and tables": a field
per language for every field, list and record; a description saying which
printed place fills a value printed in more than one place and whether a label
is part of it; a heading printed above a list or table gets an `x-verbatim`
string field outside the items, with the no-second-field and own-record cases.
The verifier follows the rules, no check tests them, and a mapping never changes
the user's schema. Checked against `proposing/prompts.py::proposer_instructions`
and the verification report's AC-052 and AC-053 evidence.

**Other pages for whole-record windows and the estimate (AC-032, AC-044).**

- `guides/costs.md` `2ef88a2b75d4`: the projection estimate line ($0.09, up to
  3), and the estimate paragraph (output by printed characters plus 1,000, cache
  reads after the first `concurrent_requests` windows, $0.07 on the first
  `--no-pause` run and $0.09 after the domain schema, a cache write the first
  time).
- `guides/command-line.md` `7c70c7902ca3`: the projection log lines and summary
  part as the stand-in run printed them, and the `window_uncited` example.
- `guides/reruns.md` `9364bfd30c10`: the reuse inputs (each unit's node, which
  window of a cut section, the context) and the reused summary.
- `guides/verifiers.md` `fb47ae7e370b`: projection about $0.09, and $0.19 for up
  to 6 requests with its verifier.
- `guides/models-and-providers.md` `f388333024c5` (AC-044): what projection
  sends, and "Other requests are not split" now says projection cuts a top-level
  section over half of `max_output_tokens` into several windows, in place of the
  old 60,000-character chunks.
- `guides/configuration.md` `5d030a829d45`: a lower projection
  `max_output_tokens` sends more, smaller windows.
- `faq.md` `4e3310308436`: what projection sends, and its estimate for the tax
  form is now about $0.09, not $0.21.
- `start/first-survey.md` `c7a3c9c588cf`: the projection estimate line and "one
  top-level section at a time".
- Checked, no change needed: `README.md` and `index.md` (pipeline text without
  window details); `guides/outputs.md` and `guides/python.md` (no window size,
  estimate or merge rule); `guides/translation.md:45` (figure descriptions in
  translation's own context). A search of `docs/src/content/docs` and
  `README.md` for "heading path", "around it", "nearest", "60,000" and "chunk"
  finds no stale projection text. In `src/`, "chunk" remains only as field names
  of `Window`, and `projection.py:594` ("the structure around it") is about the
  answer, which is still accurate.

**AC dispositions.** Current ACs: AC-001 to AC-036, AC-038, AC-041 to AC-050,
AC-052 to AC-056. Retired: AC-037 (by AC-038), AC-039 (by AC-047 and AC-048),
AC-040 (by AC-049), AC-051 (by AC-056). Behavior and test evidence is in the
verification report and the implementation review.

- AC-031, AC-032, AC-044, AC-054: this role's, evidence above and under Checks.
- AC-001 (what each unit fills, what is sent), AC-002 (`domain.json`'s value,
  the fill), AC-003 (citations and pages), AC-004 (no PDF sent), AC-005
  (verbatim strings), AC-006 (`strings`' plain versions and translations),
  AC-007 (pages in citations): the projection guide's "What is sent", "What you
  get" and checks, `reference/domain-json.md`, `reference/projection-checks.md`,
  updated for whole-record windows and page furniture.
- AC-056 (a heading's `x-verbatim` field): the projection guide, linked from the
  domain schema guide.
- AC-008, AC-026 (reuse): the guide's "Answers are saved", `guides/reruns.md`.
- AC-009 (IDs), AC-010 (merge, combined lists, `null`), AC-011 (items told apart
  by places), AC-012 (order): the guide's merge section and
  `reference/projection-checks.md`, with this pass's rules.
- AC-013, AC-014 (coverage): the guide's coverage section and
  `reference/domain-coverage-json.md`, with the current window ID.
- AC-015 (providers), AC-019 (model and effort), AC-021 (instructions): the
  guide's model and instructions sections and `guides/models-and-providers.md`,
  unchanged by the rework apart from what is sent.
- AC-016, AC-017 (when a run stops, saved answers kept): the guide's last
  section, unchanged; the output-token stop message was checked unchanged.
- AC-018 (which notes are filled from): the guide's "Run it", unchanged.
- AC-020 (verifier): the guide and `guides/verifiers.md`, with the new estimate.
- AC-022 (pause), AC-023 (`schema_only`): the guide, `guides/command-line.md`,
  `guides/domain-schema.md` and the walkthrough, unchanged.
- AC-024 (estimate), AC-025 (`max_cost`): the guide's "What it costs",
  `guides/costs.md`, with this pass's estimates.
- AC-027 (Python), AC-028 (CLI), AC-029 (`run.json` and `cost.jsonl`), AC-030
  (report): `guides/python.md`, `guides/command-line.md`, `guides/outputs.md`,
  `guides/costs.md`, the `aproject` docstring and the regenerated reference
  pages.
- AC-041, AC-042, AC-043, AC-047, AC-048, AC-049 (requests too long for the
  context window): `guides/models-and-providers.md` "Large PDFs" and the FAQ,
  kept from passes 2 and 3; this pass updates only projection's item.
- AC-052, AC-053 (the proposal's instructions): no page quotes the instructions.
  The domain schema guide describes their effect under AC-054.
- AC-033, AC-035, AC-045, AC-050: tests, neutrality and prompt classes, no
  documentation impact.
- AC-034: owner evidence in the verification report. This role's `just lint`,
  `just test` and `just docs-build` runs are under Checks.
- AC-036: every added line was searched for process terms (see Checks).
- AC-038, AC-046, AC-055: the user's real runs, made during final review after
  this docs update. No documentation impact.

## Checks and Applicability

Run on 2026-12-10 in the repository root on macOS with `.venv` (Python 3.13), on
HEAD `e847c27` plus this pass's working tree. Commands using `uv` or `pnpm` ran
unsandboxed: the sandboxed `just lint` failed at once ("Could not create
temporary file … ~/.cache/uv", "Operation not permitted").

- `node .standards/bin/check.mjs` before the work: exit 1, five problems, all in
  this record (`COMPLETE` without AC-052 to AC-056). Fixed by this rewrite.
- `just lint`: exit 0. It regenerated 21 reference pages, prettier formatted
  them, markdownlint passed, the STANDARDS check passed, ruff, ruff format, ty,
  interrogate (100%) and zizmor (no findings) passed. The only warnings are four
  STANDARDS files prettier leaves unformatted by design.
- Stale-page check, as CI runs it: hashes of the reference pages taken,
  `just docs-reference` and the prettier step run again, hashes compared:
  "STABLE". After the last docstring edit, `just docs-reference`,
  `just lint-markdown` and `just lint-python` passed, and only
  `projection-checks.md`, `python-api.md` and `configuration.md` differ from
  HEAD among the reference pages.
- `just docs-build` after the last edit: exit 0, 44 pages built, "Checked local
  links and fragments in 44 HTML pages", which covers the new anchors
  `#text-printed-more-than-once-and-headings-of-lists-and-tables`,
  `#how-the-answers-are-merged`, `#what-is-sent` and `../costs/#the-estimate`.
- `just test`: exit 0. 550 tests passed, then the docstring examples in `src/`
  (84 passed, 1 skipped), total coverage 95%. `coverage_badge.svg` and
  `interrogate_badge.svg` unchanged. It ran before the last `places.py` edit,
  which only capitalizes two docstring list items and holds no example, so the
  result still applies.
- `git diff -- src/`: three docstrings, prose only.
- Style and process search of every added line in `docs/`, `src/` and `scripts/`
  (`git diff -U0`): no `AC-`, `DEV-`, `DOC-`, `F-0`, STANDARDS, role names, em
  dashes, "wins over", "trip", "simply", "exactly", "ever", "chunk" or British
  spellings. The only semicolons are in program output quoted in `text` blocks
  (the run summary).
- Messages quoted unchanged from the code: the verbatim failure,
  `domain_invalid: at /lines/0, the object has no "prompt"`, the output-token
  stop, and the cut window's piece line in `prompts.py`.

## Discrepancies, Dependencies, and Remaining Work

- Discrepancies: `NONE`.
- Observation for Developer, not blocking: `projection.py`'s `_log_plan` prints
  "Projection: 1 windows" for one window. The docs quote the real output. It is
  a log message, not a docs defect, and doesn't prevent this gate.
- The implementation review's limitations are behavior as built. The guides
  describe what the code does and promise no more. The estimate's limits (cache
  writes priced as plain input, answers that differ from the typical length) are
  stated in `guides/costs.md`.
- Reassessment dependency: Reviewer reconciles this pass's pages in the resumed
  final review. AC-038, AC-046 and AC-055 stay with the user's real runs.

## Resume and Conclusion

- Gate: inputs rechecked unchanged at HEAD `e847c27` after the edits; every
  changed page and docstring saved and read back in `git diff`; every check
  above passed; every current AC has a disposition; no discrepancy, Documenter
  obligation or blocking question is open. The full Documenter gate is complete
  for the active change. This is not cycle completion or sign-off.
- The changes are uncommitted: the 10 guide, FAQ and walkthrough pages and 3
  reference pages listed above, `scripts/generate_reference_docs.py`, three
  docstrings in `src/`, and this record.
- Handoff: this pass is the `RerunThrough` boundary of recovery frame 1. The
  frame is popped, and the workflow resumes at `REVIEWING_FINAL` (final
  deliverable review) with `RESUME`. Recovery is then inactive.
- Blocking question: `NONE`.
