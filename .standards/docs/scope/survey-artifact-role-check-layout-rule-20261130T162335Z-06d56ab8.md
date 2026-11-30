<!-- STANDARDS
Artifact: SCOPE
Cycle: survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8
-->

# pydelity survey check, label rule and neighboring pages setting (release 0.4.0)

## Goal

pydelity 0.3.0 surveys a PDF, extracts its pages and verifies its page breaks.
Its real runs showed three things worth fixing before assembly is built:

- The survey, or the survey's verifier, sometimes leaves out the label for page
  furniture although the answer lists page furniture. Page extraction then
  labels running headers and footers `other` and lists `no_matching_label`
  issues, 140 of them in one whole-CAPS run with verifiers. Code can catch this
  from the survey answer alone.
- Page extraction gets each label's description, and surveys have described
  one-column requirement boxes as tables. Nothing tells the model that an item's
  kind comes from page extraction's layout rules rather than from a description.
- Each page extraction request shows the page before and the page after. That
  cut the CAPS boxes given two forms from 8 to none without verifiers, but
  raised page extraction's cost by 39% to 86% in 0.3.0's runs. The count is
  fixed, so a user can't turn the neighboring pages off for a PDF whose pages
  stand alone, or show more of them.

This cycle adds a survey check for the furniture label, with its rule stated in
the survey's instructions, a sentence in page extraction's label instructions,
and a setting for how many neighboring pages each page extraction request shows.
It ships them as 0.4.0. These are the two entries "A check of the survey's
profile in code" and "Layout rules before label descriptions" under "Pushed to
later steps" in `artifacts/next_cycle_inputs.md`, plus the setting.

## Constraints

- Baseline: pydelity 0.3.0 as on `main` (`4910257`, pull request 21, and
  `7b4808c`, pull request 22). Behavior this scope doesn't name stays as 0.3.0
  has it, and the changes must not worsen a limitation 0.3.0 records.
- Target maturity: Level 3 (internally testable), as for earlier releases.
- Python 3.13 and 3.14. Every request this cycle changes must work with
  Anthropic and OpenAI models, with one structured-output mode per provider
  (prompted on Anthropic, native on OpenAI).
- Document-type agnostic: the new check and its rule, the page extraction
  sentence and the setting assume no document type, language or writing
  direction, and name no document or label.
- The furniture-label comparison is a check, not a hint (the user's choice on
  2026-11-30). Like the survey's checks C1–C7, it may send the survey's or its
  verifier's answer back within the survey's check retries, and a final answer
  still failing it is kept and listed while the run goes on. It sits in
  `src/pydelity/surveying/validators.py`.
- The setting is `advanced.extraction.neighbor_pages`, a whole number from 0 to
  2 with default 1, where 0 turns neighboring pages off (the user's choices on
  2026-11-30). It is set from Python or the config file, with no CLI option, as
  for the other `advanced.extraction` settings. One number applies to both sides
  of the page. Any other new name, such as the check's, is the user's to approve
  before the build step that creates it.
- No backwards compatibility is kept. A setting, function, output field or file
  format this cycle changes is replaced outright, with no aliases, deprecation
  warnings, migrations, fallbacks for old files or defaults kept for older
  calls. Output folders written by 0.3.0 may stop being reused.
- Page extraction's and the survey's `PROMPT_VERSION` stay at 1 though this
  cycle changes both steps' instructions, and `PROBE_VERSION` and every output
  `schema_version` stay where they are (the user's choice on 2026-11-30). Real
  runs after the change use new output folders or `--overwrite`.
- Automated tests mock every model call and make no network calls to model
  providers. Real runs use the user's own API keys, only with the user's
  go-ahead, and record the spend.
- Acceptance rests on short real runs with Anthropic models on PDFs of the
  user's choice (the user's choice on 2026-11-30). Mocked tests alone show that
  the changed requests work with OpenAI models. Cost is reported with no
  pass/fail target.
- Reviews raise only major issues (confirmed by the user for this cycle on
  2026-11-30). On input the release targets, a finding must make the delivered
  output wrong, lose money, fail a run, or break a function the acceptance
  review relies on. Smaller problems are recorded as limitations.
- The release is 0.4.0 (tag `v0.4.0`), chosen by the user for this cycle. Once
  the cycle is signed off, its work reaches `main` as one non-breaking `feat:`
  commit (the squash-merged pull request's title). In-cycle evidence covers
  release readiness, not the upload or the docs site's deployment.
- Shipped code, config, docstrings and docs never mention the development
  process: no dates, DEV or AC IDs, cycles, STANDARDS roles, KGForEdGlobal or
  numbered steps.
- The repo setup stays as it is. Scripts, `just` recipes, hooks and CI work
  without `.standards/`. "Lint and test" and "TruffleHog secret scan" stay
  required checks on `main`. Commits follow Conventional Commits and carry no
  `Co-Authored-By` trailer or other AI attribution.

## Non-goals

- Assembly, and every entry under "Pushed to later steps" in
  `artifacts/next_cycle_inputs.md` other than the two this cycle completes.
- Catching a missing furniture label when the survey answer lists no page
  furniture. The check applies only when the answer lists at least one artifact.
- A check of label descriptions against page extraction's layout rules, which
  code can't judge without the page images, or any other new survey check or
  hint.
- Changing page extraction's other rules, the box rule and the one-form rule
  included, or its checks, hints and review issues.
- A different count before and after the page, a count chosen per page or per
  PDF by pydelity, smaller neighboring page images, and a CLI option for the
  setting.
- Rendering each page once for all the requests that show it, and adding a
  neighboring page's rotation to what makes a page file current. Both stay
  limitations as in 0.3.0.
- Raising `PROMPT_VERSION`, `PROBE_VERSION` or a `schema_version`, and deciding
  when pydelity starts keeping backwards compatibility.
- Showing that the new sentence reduces boxes given two forms. One pair of runs
  can't separate its effect from run-to-run variation.
- Real runs with OpenAI models for this cycle's acceptance.
- Any change to KGForEdGlobal.

## Work

### 1. Check that a survey with page furniture has a label for it

**Intent:** Stop a survey or survey verifier that leaves out the page furniture
label from reaching page extraction unnoticed, as happened with the Japanese
gazette and in a whole-CAPS run with verifiers. The survey's instructions state
the rule, so the model meets it before an answer is sent back for it.

**Done when:**

- `AC-001`: A survey answer, the survey verifier's correction included, that
  lists at least one artifact fails a new survey check when none of its labels
  has role `artifact`. An answer that lists no artifact, or that has a label
  with role `artifact`, passes it. The `other` label that pydelity adds never
  counts.
- `AC-022`: The survey's instructions, both the surveyor's and the survey
  verifier's, say that an answer listing at least one artifact gives at least
  one label the role `artifact`. The rule is the same for every PDF and names no
  document, label or language.
- `AC-002`: Like the survey's other checks, a surveyor's answer failing the new
  check is sent back within the survey's check retries, with a message saying
  what is missing alongside any other failures. A final answer still failing it
  is kept, the failure goes on the review list, and the run goes on.
- `AC-003`: A survey verifier's correction that fails the new check is sent back
  within the survey's check retries like the surveyor's answer, and a correction
  still failing it after the retries is not kept, as for the other checks. When
  the surveyor's answer has a label with role `artifact`, that label then
  reaches page extraction.
- `AC-004`: `pdf_survey.json` records the new check's result with the other
  checks' results, and its review issue, `run.json` and the HTML report name the
  check under a name the user approved.

**Depends on:** None.

### 2. Tell page extraction that an item's kind follows its layout rules

**Intent:** Keep page extraction's model from taking an item's kind, such as
table or container, from a label's description, as the CAPS surveys' "tables"
descriptions may have done. The change adds no model call.

**Done when:**

- `AC-005`: The label instructions in both page extraction prompts, the
  extractor's and the extraction verifier's, say that an item's kind follows
  page extraction's rules and never a label's description, in a sentence such as
  "An item's kind follows the rules above, never a label's description." The
  sentence is the same for every PDF and names no document, label or language.

**Depends on:** None.

### 3. Set how many neighboring pages each page extraction request shows

**Intent:** Let a user weigh the neighboring pages' help with boxes and tables
that run across pages against their cost: off for a PDF whose pages stand alone,
one on each side as in 0.3.0, or two on each side.

**Done when:**

- `AC-006`: `advanced.extraction.neighbor_pages` accepts 0, 1 or 2, defaults to
  1, and can be set from Python, through keywords or `config`, and in the JSON
  or YAML config file. Any other value is a settings error that names the
  setting.
- `AC-007`: With `neighbor_pages` set to N, each extractor and extraction
  verifier request also carries up to N pages before its own page and up to N
  after it, those the PDF has, whether or not `pages` selects them. As in 0.3.0,
  they come in page order as images for context only, each reads upright as the
  request's own page does, each follows text saying which page it shows, and the
  answer covers only the request's own page. With 0, a request carries only its
  own page's image. With the default, each request shows the same pages as in
  0.3.0.
- `AC-008`: The "Neighboring pages." paragraph of page extraction's instructions
  matches what the requests carry under the setting: it describes up to one page
  on each side at 1 and up to two at 2, and at 0 the instructions describe no
  neighboring page images.
- `AC-009`: A saved page file made with a different `neighbor_pages` value is
  not current. Page extraction extracts that page again, and page-break
  verification treats the file as it treats any page file that isn't current. A
  run with the same value reuses page files as before.
- `AC-010`: Page extraction's cost estimate, before and after the survey, counts
  every page image each extractor and extraction verifier request carries under
  the setting, and spend control counts them toward `max_cost` as in 0.3.0.
- `AC-011`: `examples/config.json` and `examples/config.yaml` hold
  `neighbor_pages` at its default, and pydelity reads both without a settings
  error.

**Depends on:** None.

### 4. Test across providers and Python versions

**Intent:** Prove the changes work without paying for model calls.

**Done when:**

- `AC-012`: Automated tests cover items 1–3 with both providers' responses
  mocked and no network calls to model providers. They include an answer with
  artifacts and no `artifact` label sent back and then passing, one still
  failing after the retries, a verifier correction that drops the label, an
  answer with no artifacts and no `artifact` label passing, the new sentence in
  both prompts, each `neighbor_pages` value at the PDF's first, middle and last
  pages and on a one-page PDF, an out-of-range value, the instructions at each
  value, page files made again after the value changes, and the estimate at each
  value.
- `AC-013`: CI's checks pass on Python 3.13 and 3.14, and "Lint and test" and
  "TruffleHog secret scan" still gate merges to `main`.

**Depends on:** 1, 2, 3.

### 5. Document the changes

**Intent:** Let a user understand the new check and choose the setting from the
docs alone.

**Done when:**

- `AC-014`: The docs describe the new survey check: what it checks, that it can
  send the survey's or its verifier's answer back, and what is listed when a
  final answer still fails it.
- `AC-015`: The docs describe `neighbor_pages`: its values and default, what a
  request shows at each, that it applies to the extractor and its verifier, how
  it changes cost, and that changing it makes page extraction extract pages
  again. No docs page, generated reference page or docstring still says that a
  request shows at most one page on each side.
- `AC-016`: The generated reference pages cover the new setting and check and
  match the code, and every command and code example in the README and the docs
  matches 0.4.0's behavior.
- `AC-017`: `artifacts/next_cycle_inputs.md` no longer lists "A check of the
  survey's profile in code" or "Layout rules before label descriptions" under
  "Pushed to later steps", lists there any work this cycle moves to a later
  step, records this cycle's user decisions that apply to later steps, and its
  risks and observations about the survey's furniture label and the neighboring
  pages describe 0.4.0.

**Depends on:** 1, 2, 3.

### 6. Prepare release 0.4.0

**Intent:** Ship the changes to PyPI as 0.4.0 once the cycle is signed off and
merged.

**Done when:**

- `AC-018`: The built wheel installs with pip into a clean environment and
  provides the package, its runtime dependencies and the `pydelity` command, and
  the wheel and sdist pass a package metadata check.
- `AC-019`: The release setup produces 0.4.0. With the release-please manifest
  at `0.3.0`, this cycle's work reaching `main` as a non-breaking `feat:` commit
  makes release-please open a release pull request for 0.4.0 (tag `v0.4.0`).

**Depends on:** 4, 5.

### 7. User review of real runs

**Intent:** Confirm on real documents that the changed survey and requests work
at a provider and what the setting costs, which mocked tests can't show.

**Done when:**

- `AC-020`: The user runs the survey, page extraction and page-break
  verification with default settings, with real Anthropic models on PDFs of
  their choice, reviews the outputs, review lists and HTML reports, and accepts
  them, with every issue they raise resolved.
- `AC-021`: The user runs page extraction with `neighbor_pages` set to at least
  one value other than 1, with real Anthropic models on PDFs of their choice,
  reviews the page files, review lists, HTML reports and the spend against the
  estimate, and accepts them, with every issue they raise resolved.

**Depends on:** 1, 2, 3.

## Assumptions

- Architect decides the new check's place among the survey's checks, its message
  and its proposed name, the wording of its rule in the survey's instructions,
  how a page file records the `neighbor_pages` value it was made with, how the
  setting reaches each request, the wording of the "Neighboring pages."
  paragraph at each value, and whether the estimate's fixed request sizes before
  the survey change.
- Whether page files saved by 0.3.0 are reused depends on that design. No
  compatibility is kept for them either way.
- A request with two pages on each side carries up to 5 images, assumed to be
  within both providers' per-request limits. pydelity checks no per-model limit,
  and a provider's error shows as usual.
- From the step 3 design's figure of about 4,700 input tokens for one full-size
  page image on Anthropic, each step of the setting adds about 9,600 input
  tokens to every extractor and extraction verifier request. 0.3.0's real runs
  cost more than that figure predicted.
- At 2, a page is rendered for its own request and for up to four others, and up
  to four neighboring pages' rotations stay outside a page's fingerprint, the
  same limitations 0.3.0 has at 1.
