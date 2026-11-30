<!-- STANDARDS
Artifact: DEVELOPMENT
Cycle: survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8
-->

# Development Plan

`Cycle`: `survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8`
`Mode`: `STEPWISE` `User Style`: `tony` `User Style Locked`: `true` `Status`:
`COMPLETE` `Verification Cadence`: `AFTER_IMPLEMENTATION` `Current Increment`:
`NONE`

## Implementation Contract

- `Scope`:
  `.standards/docs/scope/survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8.md`
- `Architecture`:
  `.standards/docs/specs/survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8.md`
- `Request`: pydelity 0.4.0: survey check C8 for the page furniture label with
  its rule in the survey's instructions, a label sentence in page extraction's
  instructions, and `advanced.extraction.neighbor_pages` (0 to 2, default 1).

## Build Steps

### DEV-001 — Survey check C8 `artifact_label` and its rule

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`:
`AC-001, AC-002, AC-003, AC-004, AC-022`

**Goal**

Add the furniture-label check to the survey's checks and state its rule in the
survey's shared instructions.

**Affected Area**

- `src/pydelity/surveying/validators.py`: `check_artifact_label(answer, facts)`
  in alphabetical place among the public `check_*` functions, registered last in
  `CHECKS`; docstrings that say "C1 to C7" (module, `check_results`,
  `review_issues`, `run_checks`, the `CHECKS` comment).
- `src/pydelity/review.py`: `"artifact_label"` last in `SurveyCheckName` and its
  comment.
- `src/pydelity/surveying/prompts.py`: the rule sentence at the end of the
  Artifacts paragraph of `_RULES`, with the role from `ItemRole.ARTIFACT`.
- "C1 to C7" docstrings in `surveying/agents.py`, `surveying/llm.py` and
  `surveying/schemas.py` (`PdfSurvey.checks`), and the fixed text in
  `scripts/generate_reference_docs.py`.
- Regenerated pages under `docs/src/content/docs/reference/` (survey checks,
  `pdf_survey.json`, `run.json` where they list check names).

**Expected Outcome**

An answer listing at least one artifact and no label with role `artifact` fails
C8 with one failure: `page_index` `None`, `details`
`{"artifacts": <n>, "proposed": <sorted distinct roles>}`, and the design's
message with "artifact" or "artifacts" by count. Any other answer passes. The
surveyor's and the verifier's agents send a failing answer back through the
existing `CHECKS` path; `pdf_survey.json` records eight check results; the
review list, `run.json` and the HTML report show `artifact_label`. Both survey
system messages hold the sentence
`When you list at least one artifact, give at least one label the role artifact, for the page furniture.`
No source or generated page says "C1 to C7".

**Self-Check**

From the repository root: `just lint`, then `just docs-reference` and
`git status` showing no further change;
`uv run --locked pytest --doctest-modules src`;
`uv run --locked pytest tests/pydelity/surveying tests/pydelity/report tests/pydelity/pipeline`
(failures expected where tests count seven checks or use answers with artifacts
and no `artifact` label; each is listed here, none fixed); a scratch script in
the session scratchpad that runs `check_artifact_label` and `run_checks` on the
four cases (artifacts with and without an `artifact` label, no artifacts with
and without one) and prints both prompts' rule sentence; a stand-in-provider
survey run in the scratchpad showing a failing answer sent back and the kept
answer's `artifact_label` result in `pdf_survey.json`.

**Self-Check Evidence**

Assessed content: `1748560` plus the uncommitted DEV-001 changes to
`scripts/generate_reference_docs.py`, `src/pydelity/review.py`,
`src/pydelity/surveying/{agents,llm,prompts,schemas,validators}.py` and the
regenerated
`reference/{page-break-json,page-json,pdf-survey-json,run-json,survey-checks}.md`.
All commands ran from the repository root outside the sandbox, which blocks uv's
cache.

- `just lint`: passed (reference pages written, markdownlint, ruff check and
  format, `ty check`, interrogate 100%, zizmor). A second `just docs-reference`
  plus Markdown formatting changed no further file.
- `uv run --locked pytest --doctest-modules src`: 42 passed, 1 skipped.
- `uv run --locked pytest tests --numprocesses auto`: 275 passed, 1 failed. The
  failure is expected and left for Tester:
  `tests/pydelity/surveying/test_validators.py::test_a_well_formed_answer_passes_every_check`
  asserts the seven 0.3.0 check names, and `run_checks` now also returns
  `artifact_label`. The `survey_answer` fixture's docstring in
  `tests/conftest.py` still says it passes "C1 to C7"; it has no artifacts, so
  it passes C8 too.
- Scratch `dev001_check.py` (session scratchpad), on the CAPS test PDF's facts:
  `CHECKS` order ends with `artifact_label`; an answer with one artifact and
  only a `body` label fails with details
  `{"artifacts": 1, "proposed": ["body"]}` and the design's message, two
  artifacts give "2 artifacts", and the other three cases (artifacts with an
  `artifact` label, no artifacts with or without one) pass every check; the
  retry message lists the C8 failure. Both `survey_pdf` and `verify_survey`
  system messages hold the rule sentence once.
- Same script, stand-in provider, for `anthropic:claude-opus-5-5` and
  `openai:gpt-6.2-astra`: an answer missing the label is sent back once with the
  C8 message and the fixed answer is kept (`artifact_label` passed, 2 attempts,
  no issue); an answer missing it on all 3 attempts is kept with
  `artifact_label` failed and one `artifact_label` review issue, and the survey
  finishes; with the verifier on, a correction dropping the label is sent back
  until the retries run out, is not kept (`correction_failures` names
  `artifact_label`), and the surveyor's `Furniture` label with role `artifact`
  stays in the profile.
- Scratch `dev001_report.py`: `pydelity.run` on the stand-in (pausing after the
  survey) writes `run.json` and `report.html`, and both name `artifact_label`.

**Implementation Notes**

The user approved the name `artifact_label` with the plan.
`check_artifact_label` sits in alphabetical place before `check_artifacts`;
`CHECKS` and `SurveyCheckName` list it last.

---

### DEV-002 — Label sentence in page extraction's instructions

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`: `AC-005`

**Goal**

Tell page extraction's models that an item's kind follows the layout rules,
never a label's description.

**Affected Area**

`src/pydelity/extracting/prompts.py` `_LABELS_HEADING`.

**Expected Outcome**

`_LABELS_HEADING` ends with
`An item's kind follows the rules above, never a label's description.`, so both
`extract_page(context).system_message` and `verify_page(...).system_message`
hold it once, after the rules and before the first label line.

**Self-Check**

`just lint`; `uv run --locked pytest --doctest-modules src`;
`uv run --locked pytest tests/pydelity/extracting` (failures expected only where
a test fixes the old heading text); a scratch script printing the labels part of
both system messages.

**Self-Check Evidence**

Assessed content: the DEV-001 commit plus the uncommitted change to
`src/pydelity/extracting/prompts.py` (`_LABELS_HEADING` only). Commands ran from
the repository root outside the sandbox.

- `just lint`: passed; the reference pages did not change.
- `uv run --locked pytest --doctest-modules src`: 42 passed, 1 skipped.
- `uv run --locked pytest tests --numprocesses auto`: 275 passed, 1 failed, the
  same expected DEV-001 failure
  (`test_validators.py::test_a_well_formed_answer_passes_every_check`). No
  extraction test fixes the old heading text.
- Scratch `dev002_check.py` (session scratchpad): with the extraction tests'
  labels, `extract_page(...).system_message` and
  `verify_page(...).system_message` each hold the sentence once, after the
  rules' last paragraph and before the first label line.

---

### DEV-003 — `neighbor_pages` reaches each page's context and requests

`Status`: `DONE` `Depends On`: `NONE` `Acceptance`:
`AC-006, AC-007, AC-009, AC-011`

**Goal**

Add the setting, copy it into each page's context so it is in the page file and
the fingerprint, and choose each request's neighboring pages from it.

**Affected Area**

- `src/pydelity/config/schemas.py`:
  `ExtractionConfig.neighbor_pages: Annotated[int, Field(ge=0, le=2)] = 1`
  between `model` and `request_timeout_seconds`, with its attribute docstring.
- `src/pydelity/extracting/schemas.py`: `PageContext.neighbor_pages: int`
  between `languages` and `page_count`, with its attribute docstring.
- `src/pydelity/extracting/extraction.py`: `page_context` copies the setting;
  `_neighbor_indexes` takes the count (doctests at 0, 1 and 2 at the first,
  middle and last pages and on a one-page PDF); `_neighbors` reads it from the
  context; docstrings of the module, `PlannedPage` and `plan_pages`.
- `src/pydelity/extracting/llm.py`: docstrings of the module and `_content`.
- `examples/config.json`, `examples/config.yaml`: `neighbor_pages: 1` in
  alphabetical place, the YAML comment giving the range and that 0 turns
  neighboring pages off.
- Regenerated `reference/configuration.md` and `reference/page-json.md`.

**Expected Outcome**

`ExtractionConfig()` gives 1; 0, 1 and 2 load from keywords, `config` and both
file formats; -1 and 3 raise the existing settings error naming
`advanced.extraction.neighbor_pages`. Page files carry
`inputs.context.neighbor_pages`, and the page fingerprint differs between
counts. At count N, `PlannedPage.neighbors` lists the pages from `i − N` to
`i + N` inside the PDF, without `i`, in page order; at 0 it is empty; at 1 it
equals 0.3.0's list. Request content order and rendering are unchanged.

**Self-Check**

`just lint`; `uv run --locked pytest --doctest-modules src`;
`uv run --locked pytest tests/pydelity/config tests/pydelity/extracting tests/pydelity/verifying tests/pydelity/pipeline`
(failures expected where tests build a `PageContext` without the new field or
call `_neighbor_indexes` without the count; listed here, none fixed); a scratch
script loading both example files and the out-of-range values, and printing
`PlannedPage.neighbors` and the fingerprint at each count on a stand-in survey.

**Self-Check Evidence**

Assessed content: `e7c9d17` plus the uncommitted DEV-003 changes to
`examples/config.{json,yaml}`, `src/pydelity/config/schemas.py`,
`src/pydelity/extracting/{extraction,llm,schemas}.py` and the regenerated
`reference/configuration.md` and `reference/page-json.md`. Commands ran from the
repository root outside the sandbox.

- `just lint`: passed (ruff, `ty check` on `scripts src tests`, interrogate
  100%, markdownlint, zizmor).
- `uv run --locked pytest --doctest-modules src`: 42 passed, 1 skipped,
  including `_neighbor_indexes` at 0, 1 and 2 at the first, middle and last
  pages and on a one-page PDF.
- `uv run --locked pytest tests --numprocesses auto`: 223 passed, 53 failed, all
  expected and left for Tester. 52 fail because test helpers build a
  `PageContext` without `neighbor_pages`
  (`tests/pydelity/extracting/conftest.py:155`, `page_context` fixture: 24 in
  `extracting/test_validators.py`, 1 each in `extracting/test_extraction.py` and
  `extracting/test_text_layer.py`) or a `PageFile` whose context lacks it
  (`tests/pydelity/verifying/conftest.py:151`: 25 in
  `verifying/test_validators.py`, 1 in `verifying/test_prompts.py`). The 53rd is
  DEV-001's
  `surveying/test_validators.py::test_a_well_formed_answer_passes_every_check`.
  The stand-in neighbor tests in `test_extraction.py` pass at the default.
- Scratch `dev003_check.py` (session scratchpad):
  - Loading: both example files and the default give 1; a YAML file gives 0; a
    `config` mapping gives 2; keywords 0, 1 and 2 load; -1, 3, 1.5 and "two"
    each raise `ConfigError` naming `advanced.extraction.neighbor_pages`.
  - Planning on the 8-page CAPS excerpt (stand-in survey) for pages 0, 1, 3, 6
    and 7: N=0 gives no neighbors; N=1 gives `[1]`, `[0, 2]`, `[2, 4]`,
    `[5, 7]`, `[6]` (0.3.0's lists); N=2 gives `[1, 2]`, `[0, 2, 3]`,
    `[1, 2, 4, 5]`, `[4, 5, 7]`, `[5, 6]`. Each context holds the count, and
    every page's fingerprint differs between the three counts. A one-page PDF
    has no neighbors at any count.
  - Page files on the 2-page scan with canned stand-in answers: at N=1 each page
    request carries 2 images and the page file holds
    `inputs.context.neighbor_pages` 1; a second run at 1 makes no page request;
    a run at 0 extracts both pages again with 1 image each and saves 0;
    `current_pages` then counts both pages current at 0 and neither at 2; a run
    at 2 extracts both again with 2 images each.

**Implementation Notes**

The user approved the page-file field name `neighbor_pages` with the plan. Until
DEV-005, `request_sizes_before_survey` passes `neighbor_pages=1`, so the
pre-survey estimate counts 0.3.0's images whatever the setting. Until DEV-004,
the instructions, images line and neighbor labels describe at most one page on
each side.

---

### DEV-004 — Page extraction's texts follow the count

`Status`: `DONE` `Depends On`: `DEV-002, DEV-003` `Acceptance`: `AC-007, AC-008`

**Goal**

Build the "Neighboring pages." paragraph, the images line and the neighbor
labels from the context's count.

**Affected Area**

`src/pydelity/extracting/prompts.py`: `_RULES` becomes a function of the count
used by `extract_page` and `verify_page`; `_images_line`; `neighbor_label`; the
module docstring.

**Expected Outcome**

At 0 the instructions have no "Neighboring pages." paragraph and every other
paragraph is unchanged; at 1 every text is word for word as in 0.3.0; at 2 the
paragraph's first sentence is the design's two-page sentence. The images line
names the same pages each request carries, in the design's wording, and a
neighbor two pages away is labeled `Two pages before the page to extract:` or
`Two pages after the page to extract:` with "page index" kept in lower case.

**Self-Check**

`just lint`; `uv run --locked pytest --doctest-modules src`;
`uv run --locked pytest tests/pydelity/extracting` (all existing tests should
pass at the default count); a scratch script that diffs the 0.3.0 texts at 1
against the new ones and prints the instructions, images lines and labels at 0
and 2 for the first, middle and last pages of a five-page PDF and a one-page
PDF; a stand-in-provider page extraction run at 0 and 2 checking each request's
images against its images line.

**Self-Check Evidence**

Assessed content: `6864664` plus the uncommitted change to
`src/pydelity/extracting/prompts.py`. Commands ran from the repository root
outside the sandbox.

- `just lint`: passed; the reference pages did not change.
- `uv run --locked pytest --doctest-modules src`: 42 passed, 1 skipped.
- `uv run --locked pytest tests --numprocesses auto`: 223 passed, 53 failed, the
  same expected failures as after DEV-003 (52 from test helpers without
  `neighbor_pages`, 1 from DEV-001). The stand-in neighbor tests in
  `extracting/test_extraction.py`, whose `_IMAGES_LINE` helper fixes the 0.3.0
  wording, pass at the default.
- Scratch `dev004_check.py` (session scratchpad):
  - At count 1, both prompts' system and user messages and the neighbor labels
    equal those of the committed module (`git show HEAD:...prompts.py`) for
    every page of 1-, 2- and 5-page PDFs.
  - At 0 the instructions have no "Neighboring pages." paragraph, keep the
    Containers one-form rule, and the images line is only its first sentence on
    every page. At 2 the paragraph opens with the design's two-page sentence,
    the verifier's instructions hold the same rules, the images lines on pages 0
    to 4 of a 5-page PDF read as the design gives them (for example, page 1:
    "The image before this text shows the page before it, and the last two
    images the two pages after it, all for context only."), and pages two away
    are labeled "Two pages before/after the page to extract:" with "page index"
    in lower case. A one-page PDF gets the first sentence alone.
  - Stand-in page extraction on the 8-page CAPS excerpt at 0 and 2, for
    `anthropic:claude-opus-5-5` and `openai:gpt-6.2-astra`: in all 32 page
    requests, the page's image follows its text, the images before and after
    match `min(N, i)` and `min(N, 7 − i)`, the labels name the expected pages in
    page order, and the images line matches.

**Implementation Notes**

`_RULES` is split into `_RULES_FIRST` and `_RULES_LAST`, and `_rules(count)`
puts the neighboring-pages paragraph between them. `_NEIGHBORS_SHOWN`,
`_IMAGES_BEFORE`, `_IMAGES_AFTER` and `_IMAGES_AFTER_JOINED` hold the wording by
count, so a count outside 1 and 2 raises `KeyError` rather than producing wrong
text.

---

### DEV-005 — Cost estimate counts the setting's images

`Status`: `DONE` `Depends On`: `DEV-003` `Acceptance`: `AC-010`

**Goal**

Make the pre-survey estimate count the setting's neighboring pages.

**Affected Area**

- `src/pydelity/extracting/extraction.py`: `request_sizes_before_survey` gains
  the keyword `neighbor_pages: int` and passes it to `_neighbor_indexes`; its
  docstring.
- `src/pydelity/pipeline/runner.py`: both `request_sizes_before_survey` call
  sites pass `config.advanced.extraction.neighbor_pages`.
- `src/pydelity/costs/budget.py`: `PageRequestSize.images` docstring ("1 to 5").
- Regenerated reference pages, if any quote these docstrings.

**Expected Outcome**

Before the survey, each page's `images` is `1 + min(N, i) + min(N, P − 1 − i)`;
after it, `request_sizes` keeps `1 + len(page.neighbors)`. The fixed text
allowances stay as they are. Spend control is unchanged.

**Self-Check**

`just lint`; `uv run --locked pytest --doctest-modules src`;
`uv run --locked pytest tests/pydelity/costs tests/pydelity/pipeline tests/pydelity/extracting`
(failures expected only where tests call `request_sizes_before_survey` without
the keyword); a scratch script printing the pre- and post-survey sizes and
estimates at 0, 1 and 2 on a five-page and a one-page PDF; a final repo-wide
search for "C1 to C7", "1 to 3" images and "at most one page" wording in `src/`,
`scripts/` and the generated reference pages.

**Self-Check Evidence**

Assessed content: `5d13aac` plus the uncommitted DEV-005 changes to
`src/pydelity/costs/budget.py`, `src/pydelity/extracting/extraction.py` and
`src/pydelity/pipeline/runner.py`. Commands ran from the repository root outside
the sandbox.

- `just lint`: passed; the reference pages did not change.
- `uv run --locked pytest --doctest-modules src`: 42 passed, 1 skipped.
- `uv run --locked pytest tests --numprocesses auto`: 223 passed, 53 failed, the
  same expected failures as after DEV-003 and DEV-004. No test calls
  `request_sizes_before_survey` directly.
- Search of `src/`, `scripts/` and `docs/src/content/docs/reference/` for "C1 to
  C7", "1 to 3", "page before and the page after", "at most one page" and "one
  page on each side": no match outside the 0.3.0 wording `_NEIGHBORS_SHOWN[1]`
  and `_IMAGES_*[1]` keep on purpose.
- Scratch `dev005_check.py` (session scratchpad):
  - Before the survey, on the 8-page CAPS excerpt, images per page are `[1]*8`
    at 0, `[2, 3, 3, 3, 3, 3, 3, 2]` at 1 and `[3, 4, 5, 5, 5, 5, 4, 3]` at 2,
    equal to `1 + min(N, i) + min(N, P − 1 − i)`; a one-page PDF gives `[1]` at
    every count.
  - `estimate_extraction` before the survey on CAPS: expected $1.11, $1.38 and
    $1.61 at 0, 1 and 2 with the verifier off, $2.09, $2.63 and $3.09 with it
    on; `pydelity.estimate` on a fresh folder (`pause=False`, the runner's
    pre-survey path) gives the same expected costs as the direct call.
  - After a stand-in survey, `request_sizes` gives the same image lists, each
    equal to `1 + len(page.neighbors)`.

**Implementation Notes**

The fixed allowances `_EXTRACTOR_ALLOWANCE_CHARS` and
`_VERIFIER_ALLOWANCE_CHARS` stay as they are, as the design decides; their
comment now says they size one neighbor on each side. The runner's other
pre-survey call site (inside `run`, when page extraction follows a survey that
is about to run) passes the same setting; the scratch script reached only the
`estimate` path.

---

## Plan Notes

- Order: DEV-001, DEV-002 and DEV-003 are independent. DEV-004 follows DEV-002,
  since both edit `extracting/prompts.py`, and DEV-003, whose context field it
  reads. DEV-005 follows DEV-003. Work runs in plan order.
- Developer does not edit tests. Tests of a replaced contract fail until Tester
  updates them; each step records which ones. The user makes the commits and
  skips the `ty` commit hook where tests no longer type-check.
- Self-checks use the stand-in provider and PydanticAI test models, with scratch
  scripts in the session scratchpad, never in pydelity code. No real model call
  is made in this phase.
- Guides, README and `artifacts/next_cycle_inputs.md` are Documenter's; this
  plan changes only docstrings and the generated reference pages.
- `PROMPT_VERSION`, `PROBE_VERSION` and every `schema_version` stay as they are.
- Project references loaded: `NONE` (`.standards/project-references/developer/`
  does not exist).

### Handoff to Tester

- Implementation: `f5932e8` (DEV-001), `e7c9d17` (DEV-002), `6864664` (DEV-003),
  `5d13aac` (DEV-004) and DEV-005, uncommitted at handoff for the user to
  commit. All five steps are `DONE`; each step's Self-Check Evidence records its
  commands and results.
- Claims: `AC-001`–`AC-004` and `AC-022` (DEV-001), `AC-005` (DEV-002),
  `AC-006`, `AC-007`, `AC-009`, `AC-011` (DEV-003), `AC-007`, `AC-008` (DEV-004)
  and `AC-010` (DEV-005) are implemented as the design's interfaces give them.
  `AC-012`–`AC-021` belong to Tester, Documenter, release and the user's real
  runs; Developer changed only docstrings and the generated reference pages for
  `AC-014`–`AC-016`.
- Tests left for Tester (Developer edits no tests): 53 tests fail at handoff.
  `tests/pydelity/surveying/test_validators.py::test_a_well_formed_answer_passes_every_check`
  expects the seven 0.3.0 check names. 26 tests fail where the `page_context`
  fixture (`tests/pydelity/extracting/conftest.py:155`) builds a `PageContext`
  without `neighbor_pages`, and 26 where
  `tests/pydelity/verifying/conftest.py:151` builds a `PageFile` whose context
  lacks it. The `survey_answer` fixture's docstring in `tests/conftest.py` still
  says "C1 to C7". The stand-in tests that fix the 0.3.0 neighbor wording
  (`_IMAGES_LINE` in `extracting/test_extraction.py`) pass at the default.
- Known effects the design lists under Risks: page files from 0.3.0 lack
  `inputs.context.neighbor_pages` and are warned `damaged_output` and extracted
  again; a 0.3.0 `pdf_survey.json` is still reused, without an `artifact_label`
  result; at 2 the pre-survey text allowance counts about 350 characters too few
  per request and at 0 slightly too many.
- No real model call was made. Scratch scripts in the session scratchpad
  (`dev001_check.py` to `dev005_check.py`) used the stand-in provider from
  `tests/fixtures/mock_providers.py`; they are not part of the repository.
