<!-- STANDARDS
Artifact: ARCHITECTURE
Cycle: survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8
-->

# Technical Design: survey check, label rule and neighboring pages setting (0.4.0)

## Context

- Scope:
  `.standards/docs/scope/survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8.md`
  (`AC-001`–`AC-022`). Baseline: pydelity 0.3.0 on `main` (`4910257`,
  `7b4808c`), as `.standards/CONTEXT.md` records it.
- Design mode: Feature. Three bounded changes inside existing boundaries: the
  survey's checks, page extraction's prompts, and one `advanced.extraction`
  setting that reaches page extraction's requests, fingerprint and estimate. No
  compatibility is kept for 0.3.0 outputs (scope constraint and the user's
  style); what stops working is listed under Risks.
- Settled by the scope and not reopened here: the furniture-label comparison is
  a check in `surveying/validators.py` that may send an answer back; the setting
  is `advanced.extraction.neighbor_pages`, a whole number from 0 to 2, default
  1, with no CLI option; `PROMPT_VERSION`, `PROBE_VERSION` and every
  `schema_version` stay as they are; release 0.4.0; reviews raise major issues
  only.
- Existing mechanisms this design relies on unchanged:
  - Survey: each agent's output validator runs `run_checks` and sends a failing
    answer back with `retry_message` while `check_retries` remain;
    `ask_verifier` runs `run_checks` on the correction; `_kept_answer` keeps a
    correction only when every check in `CHECKS` passes; `check_results` and
    `review_issues` iterate `CHECKS`; the HTML report and `run.json` show
    `ReviewIssue.check` as given.
  - Page extraction: `_content` puts each `NeighborImage` before or after the
    page's text and image by page index, in the order `PlannedPage.neighbors`
    lists them; `request_sizes` counts `1 + len(page.neighbors)` images and the
    neighbor labels' text; `LedgerModel` reserves every image a request carries;
    `current_pages` decides currency through `plan_pages` and the page
    fingerprint, which covers all of `PageInputs`.
  - `scripts/generate_reference_docs.py` builds the survey checks page from each
    `check_*` function in `surveying/validators.py` whose docstring starts with
    `C<n>:`, and the configuration page from attribute docstrings.
- No project reference applies; `.standards/project-references/architect/` does
  not exist.

## Decision

1. **The check is C8, `artifact_label` (proposed name).** A new
   `check_artifact_label(answer, facts)` in `surveying/validators.py` is
   registered last in `CHECKS`, after `languages`, so C1–C7 keep their numbers.
   It returns one failure when `answer.artifacts` is not empty and no label in
   `answer.labels` has role `artifact`, and none otherwise. Being in `CHECKS` is
   all that the retries, the verifier's correction rule, `pdf_survey.json`
   `checks`, the review list, `run.json` and the HTML report need. The `other`
   label is added to the profile after the checks run, so it is never in
   `answer.labels` and never counts. Rationale: same mechanism as C1–C7, no new
   path, and appending avoids renumbering C6 and C7 in docs and docstrings.
2. **The survey's rule goes in the shared `_RULES`.** One sentence at the end of
   the Artifacts paragraph of `surveying/prompts.py` `_RULES`, which both the
   surveyor's and the verifier's instructions include.
3. **The label sentence goes at the end of `_LABELS_HEADING`** in
   `extracting/prompts.py`. Both page extraction prompts put the labels list
   after `_RULES`, so "the rules above" reads correctly in each.
4. **The setting is copied into `PageContext.neighbor_pages`.**
   `ExtractionConfig.neighbor_pages` holds the user's value; `page_context`
   copies it into the page's context, as it already copies `instructions`. The
   context is what the prompts are built from and is inside `PageInputs`, so one
   field gives the prompts their wording, puts the value in every page file
   (`inputs.context.neighbor_pages`) and changes the fingerprint when the value
   changes. Every other place that needs the count reads it from the context,
   except the pre-survey estimate, which has no context and takes it as a
   parameter from the config.
5. **The paragraph and image lines are built from the count.** The constant
   `_RULES` in `extracting/prompts.py` becomes a function of the count, so the
   "Neighboring pages." paragraph is absent at 0 and worded for one or two pages
   at 1 and 2. The instructions stay the same for every page of a run, so
   caching is unchanged. At 1 every text is word for word as in 0.3.0.
6. **The pre-survey estimate keeps its fixed text allowances**
   (`_EXTRACTOR_ALLOWANCE_CHARS`, `_VERIFIER_ALLOWANCE_CHARS`) and counts images
   by the setting. The text that varies with the count, about 700 characters at
   most, is small beside the 4,700 or so input tokens of each image.

## Acceptance Coverage

- `AC-001`: Decision 1. `check_artifact_label` reads only `answer.artifacts` and
  each label's `role`, so it applies alike to the surveyor's answer and the
  verifier's `corrected` answer.
- `AC-022`: Decision 2. The sentence is in `_RULES`, which `survey_pdf` and
  `verify_survey` both include; it names no document, label or language.
- `AC-002`: Existing survey agent output validator and `retry_message` over
  `CHECKS`; the check's message joins the other failures in `CHECKS` order. The
  kept answer's failures become review issues through `check_results` and
  `review_issues`.
- `AC-003`: Existing verifier output validator and `_kept_answer`: a correction
  failing C8 is sent back while retries remain and is not kept if it still
  fails, so the surveyor's answer, with its `artifact` label, builds the
  profile.
- `AC-004`: `CHECKS` registration fills `pdf_survey.json` `checks` and the
  review issue; `SurveyCheckName` gains the name so `CheckResult.name` and
  `ReviewIssue.check` accept it; `run.json` and the HTML report show it with no
  change. The name `artifact_label` needs the user's approval before the build
  step that creates it.
- `AC-005`: Decision 3.
- `AC-006`: `ExtractionConfig.neighbor_pages`, declared like `check_retries`
  (bounded `int` field with an attribute docstring), set through keywords,
  `config` or the JSON or YAML file by the existing loading; an out-of-range
  value fails validation with the existing settings error, which names the
  field's path.
- `AC-007`: Decisions 4 and 5; `_neighbor_indexes` and `_neighbors` take the
  count from the context; `_content` and rendering are unchanged.
- `AC-008`: Decision 5 and the wording under Interfaces and Contracts.
- `AC-009`: Decision 4. `current_pages` uses `plan_pages`, so page-break
  verification follows the fingerprint with no change of its own.
- `AC-010`: Decisions 4 and 6. After the survey, `request_sizes` already counts
  `PlannedPage.neighbors` and their labels; before it,
  `request_sizes_before_survey` counts the setting's neighbors. `LedgerModel`
  needs no change.
- `AC-011`: `examples/config.json` and `examples/config.yaml` gain
  `neighbor_pages: 1` in alphabetical place, with the YAML comment stating the
  range and that 0 turns neighboring pages off.
- `AC-012`, `AC-013`: Technical support only: the behavior sits in pure
  functions (`check_artifact_label`, `_neighbor_indexes`, the prompt builders,
  `request_sizes_before_survey`) and in requests the stand-in provider already
  serves. Tests and CI evidence are Tester's.
- `AC-014`, `AC-015`: Developer updates docstrings and the generated reference
  pages with the code (criteria below); the guides and README are Documenter's.
- `AC-016`: The survey checks page picks up C8 from its docstring and the
  configuration page picks up the setting from its attribute docstring; the
  generator's fixed text that says "C1 to C7" changes with the code. Checking
  the README's and guides' examples against 0.4.0 is Documenter's.
- `AC-017`: No architectural impact. Documenter updates
  `artifacts/next_cycle_inputs.md`.
- `AC-018`, `AC-019`: No architectural impact. The existing build, smoke test
  and release-please setup produce 0.4.0 from a non-breaking `feat:`
  squash-merge; `pyproject.toml` keeps `0.3.0` for release-please to raise.
- `AC-020`, `AC-021`: No architectural impact. They rest on the user's real runs
  and review.

## Components

- `src/pydelity/surveying/validators.py`: owns C8 and its message.
- `src/pydelity/review.py`: `SurveyCheckName`, part of the `run.json` contract.
- `src/pydelity/surveying/prompts.py`: the survey's rule.
- `src/pydelity/config/schemas.py`: the setting.
- `src/pydelity/extracting/schemas.py`: `PageContext.neighbor_pages`, the one
  copy of the count that page extraction reads.
- `src/pydelity/extracting/extraction.py`: neighbor selection, context, planning
  and request sizes.
- `src/pydelity/extracting/prompts.py`: the label sentence, the rules by count,
  the images line and the neighbor labels.
- `src/pydelity/pipeline/runner.py`: passes the setting to the pre-survey
  estimate.

## Interfaces and Contracts

- **C8 `artifact_label`.** Docstring first line
  `C8: an answer that lists page furniture has a label for it.`, followed by a
  sentence that the `other` label pydelity adds is not part of the answer and
  never counts. Failure: `page_index` `None`; `details`
  `{"artifacts": <len(answer.artifacts)>, "proposed": <sorted distinct roles of answer.labels>}`;
  message, after the prefix `artifact_label:` and a space, which `_failure`
  adds:
  `the answer lists <n> artifact(s), but no label has role artifact; give the page furniture a label with role artifact`,
  with "artifact" or "artifacts" by count.
- **Survey rule** (end of the Artifacts paragraph of `surveying/prompts.py`
  `_RULES`, with the role value from `ItemRole.ARTIFACT`):
  `When you list at least one artifact, give at least one label the role artifact, for the page furniture.`
- **Label sentence** (end of `_LABELS_HEADING`):
  `An item's kind follows the rules above, never a label's description.`
- **Setting.**
  `ExtractionConfig.neighbor_pages: Annotated[int, Field(ge=0, le=2)] = 1`,
  between `model` and `request_timeout_seconds`. Its attribute docstring says
  how many pages before and how many after each page extraction request shows
  for context, from 0 to 2, that 0 turns them off, and that changing it makes
  page extraction extract pages again.
- **Page file.** `PageContext.neighbor_pages: int`, between `languages` and
  `page_count`, documented as the most pages before and the most pages after the
  page that its requests show, from `advanced.extraction.neighbor_pages`. It
  appears in `pages/<NNNN>.json` as `inputs.context.neighbor_pages`. The field
  name, like the check's, needs the user's approval before its build step.
- **Neighbor selection.** For count `N`, page `i` and page count `P`, the
  neighbors are the indexes from `i − N` to `i + N`, excluding `i`, that are
  inside `0..P−1`, in page order, whether or not `pages` selects them; each
  takes its rotation from the profile as in 0.3.0. One function gives this list
  to both `_neighbors` and `request_sizes_before_survey`. The images line counts
  the same pages: `min(N, i)` before and `min(N, P − 1 − i)` after.
- **"Neighboring pages." paragraph.**
  - At 0: absent. Every other paragraph of the rules is unchanged, the one-form
    rule in Containers included.
  - At 1: word for word as in 0.3.0.
  - At 2: as at 1, with the first sentence
    `The image of the page to extract comes between images of up to two pages before it and up to two pages after it, where the PDF has them, in page order.`
- **Images line** (`_images_line`, the user message's last line). It starts with
  `The image right after this text is the page to extract.` Then, for `b` pages
  before and `a` after:
  - before part: `The image before this text shows the page before it` (b = 1)
    or `The two images before this text show the two pages before it` (b = 2);
  - after part, following a before part:
    `, and the last image the page after it` or
    `, and the last two images the two pages after it`; standing alone:
    `The last image shows the page after it` or
    `The last two images show the two pages after it`;
  - ending: `, both for context only.` when b = a = 1, `, all for context only.`
    when both parts are present otherwise, `, for context only.` when only one
    is; with no neighbors the line ends after its first sentence. At most one
    page on each side, this is the 0.3.0 text.
- **Neighbor labels** (`neighbor_label`). A page next to the page keeps the
  0.3.0 text (`The page before the page to extract: …`). A page two away starts
  `Two pages before the page to extract:` or
  `Two pages after the page to extract:`; the rest is unchanged and keeps "page
  index" in lower case, so the stand-in provider's `Page index <i> (` route
  never matches a label.
- **Pre-survey estimate.** `request_sizes_before_survey` gains a keyword
  `neighbor_pages: int`; both runner call sites pass
  `config.advanced.extraction.neighbor_pages`.
- **Unchanged contracts.** `PROMPT_VERSION` 1 in both steps; `PROBE_VERSION`;
  `PAGE_SCHEMA_VERSION` and `SURVEY_SCHEMA_VERSION` `"1.0"`; no CLI option; no
  new review issue, hint or warning code.

## Data and Control Flow

- **Survey.** Surveyor answer → `run_checks` (C1–C8) → while retries remain, a
  failing answer goes back with every failure → accepted answer → verifier, if
  on, sees the still-failing checks in its user message → correction →
  `run_checks` → sent back while retries remain → `_kept_answer` keeps the
  correction only if all eight pass → `build_survey` records eight
  `CheckResult`s and the kept answer's failures as review issues → `_labels`
  appends `other`.
- **Page extraction.** Config → `page_context` copies `neighbor_pages` →
  `page_inputs` → fingerprint → `plan_pages` reuses a page file only on an equal
  fingerprint, so a file made at another count, or by 0.3.0, is extracted again
  → `_neighbors` from the context → `_extract_page` renders the page and each
  neighbor → `_content` orders them → `extract_page` and `verify_page` build the
  instructions and the images line from the context.
- **Page-break verification.** `current_pages` → `plan_pages(quiet=True)` → a
  page file at another count is not current → the existing `missing_page_files`
  handling.
- **Estimate.** Before the survey: one image per request plus the setting's
  neighbors that the PDF has. After it: `request_sizes` from
  `PlannedPage.neighbors`. Spend control reserves each request's images as in
  0.3.0.

## Technical Acceptance Criteria

- `AC-001`: `check_artifact_label` fails exactly when `answer.artifacts` is not
  empty and no element of `answer.labels` has role `artifact`, regardless of
  label names, and returns at most one failure.
- `AC-002`, `AC-003`, `AC-004`: `artifact_label` is the last key of `CHECKS` and
  the last member of `SurveyCheckName`; no survey code path lists check names
  apart from these two.
- `AC-022`: `survey_pdf(...).system_message` and
  `verify_survey(...).system_message` both contain the survey rule sentence.
- `AC-005`: Both `extract_page(context).system_message` and
  `verify_page(context, ...).system_message` contain the label sentence once,
  after the rules and before the first label line.
- `AC-006`: `ExtractionConfig()` gives 1; 0, 1 and 2 are accepted from keywords,
  `config` and both file formats; -1 and 3 raise the existing settings error
  naming `advanced.extraction.neighbor_pages`.
- `AC-007`: At count N, `PlannedPage.neighbors` lists the indexes from the rule
  above in page order; at 0 it is empty and a request's content is the text, the
  page image and the cache point; at 1 it equals 0.3.0's list.
- `AC-008`: The instructions contain no "Neighboring pages." paragraph at 0, the
  0.3.0 paragraph at 1, and the two-page paragraph at 2; the images line agrees
  with the neighbors each request carries.
- `AC-009`: `page_fingerprint(page_inputs(...))` differs between two counts and
  is equal for the same count; page files carry `inputs.context.neighbor_pages`.
- `AC-010`: Before the survey, each page's `images` is
  `1 + min(N, i) + min(N, P − 1 − i)`; after it, `1 + len(page.neighbors)`.
- `AC-011`: Both example files hold `neighbor_pages` at 1 and load without a
  settings error.
- `AC-014`–`AC-016`: No docstring or generated reference page says "C1 to C7",
  or that a request shows at most one page on each side, or that a request
  carries 1 to 3 images. `just docs-reference` leaves no change after each build
  step.

## Build Plan

Steps 1 and 2 are independent; step 3 follows step 2 because both edit
`extracting/prompts.py`. Each step leaves `just lint` and the doctests passing,
with the reference pages regenerated.

1. **Survey check and rule** (`AC-001`–`AC-004`, `AC-022`; ask the user to
   approve the name `artifact_label` first).
   - MODIFY `src/pydelity/surveying/validators.py`: add `check_artifact_label`,
     register it last in `CHECKS`, and update the module and function docstrings
     that say C1 to C7.
   - MODIFY `src/pydelity/review.py`: add the name to `SurveyCheckName`.
   - MODIFY `src/pydelity/surveying/prompts.py`: add the rule sentence.
   - MODIFY the "C1 to C7" docstrings in `src/pydelity/surveying/agents.py`,
     `surveying/llm.py` and `surveying/schemas.py` (`PdfSurvey.checks`), and the
     fixed text in `scripts/generate_reference_docs.py`.
   - MODIFY the generated pages under `docs/src/content/docs/reference/`
     (regenerated).
2. **Label sentence** (`AC-005`). MODIFY `src/pydelity/extracting/prompts.py`
   `_LABELS_HEADING`.
3. **Neighboring pages setting** (`AC-006`–`AC-011`; ask the user to approve the
   page-file field name `neighbor_pages` first).
   - MODIFY `src/pydelity/config/schemas.py`: `ExtractionConfig.neighbor_pages`.
   - MODIFY `src/pydelity/extracting/schemas.py`: `PageContext.neighbor_pages`.
   - MODIFY `src/pydelity/extracting/extraction.py`: `page_context`,
     `_neighbor_indexes` (count parameter, doctests at each count),
     `_neighbors`, `PlannedPage` and `plan_pages` docstrings,
     `request_sizes_before_survey` (new keyword) and the module docstring.
   - MODIFY `src/pydelity/extracting/prompts.py`: rules built from the count,
     `_images_line`, `neighbor_label` and the module docstring.
   - MODIFY `src/pydelity/extracting/llm.py`: docstrings of the module and
     `_content`.
   - MODIFY `src/pydelity/costs/budget.py`: `PageRequestSize.images` docstring
     ("1 to 5").
   - MODIFY `src/pydelity/pipeline/runner.py`: pass the setting at both
     `request_sizes_before_survey` call sites.
   - MODIFY `examples/config.json`, `examples/config.yaml`.
   - MODIFY the generated pages under `docs/src/content/docs/reference/`
     (regenerated).

## Risks and Follow-up

- **What stops working (no compatibility kept).**
  - Page files written by 0.3.0 lack `inputs.context.neighbor_pages` and no
    longer validate as `PageFile`. Page extraction warns `damaged_output` for
    each one and extracts the page again; page-break verification counts it as
    not current until then; `load_run` on a 0.3.0 folder holding them raises
    `OutputError`.
  - A `pdf_survey.json` written by 0.3.0 is still reused, because the survey's
    fingerprint and `PROMPT_VERSION` do not change. Its `checks` lack
    `artifact_label`, and neither the new rule nor the check ran on it. Real
    runs after the change use new output folders or `--overwrite`, as the scope
    says.
- A label with role `artifact` that the profile then drops (empty name, a name
  an earlier label already uses, or a model-made `other`) passes C8 without
  reaching page extraction. C1 reports the first two; the instructions forbid
  the third, which 0.3.0 also drops silently.
- At 2 the pre-survey text allowance counts up to about 350 characters too few
  per request (two more neighbor labels); at 0 it counts the paragraph and
  labels it no longer sends. Both are small beside one image.
- Cost: each step of the setting adds about 9,600 input tokens to every
  extractor and extraction verifier request on Anthropic, by the step 3 design's
  figure; 0.3.0's real runs cost more than that figure predicted.
- A request at 2 carries up to 5 images; pydelity checks no per-model limit.
- At 2 a page is rendered for its own request and up to four others, and up to
  four neighbors' rotations stay outside its fingerprint, the 0.3.0 limitations
  at a larger count.
- Existing tests whose survey answers list artifacts without an `artifact`
  label, and tests counting seven checks, may need Tester's updates.

## Alternatives

- **The count in `ExtractionSettings` instead of `PageContext`.** It reads
  naturally as a setting in the page file, but the prompt builders,
  `ask_extractor`, `ask_verifier` and `PageInput` would each need a new
  parameter. The context already carries `instructions` for the same reason.
- **Mixing the count into the fingerprint without recording it.** The page file
  would not say how it was made.
- **C8 placed next to C5, renumbering C6 and C7.** Grouping gains nothing a
  reader needs and renumbers checks in docs and docstrings.
- **Counting only labels the profile keeps.** It would also catch the dropped
  `artifact` label above, but it departs from `AC-001`'s wording for an edge
  case the instructions already forbid.
- **Scaling the pre-survey allowances by the count.** More code for a difference
  under one percent of a request's input.
