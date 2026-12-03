<!-- STANDARDS
Artifact: SCOPE
Cycle: remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204
-->

# Remove the maximum cost estimate

## Goal

Before a run, pydelity estimates each step's cost and shows two figures: the
expected cost ("about $X") and the maximum ("at most $Y"). The maximum assumes
every check retry, each with the longest answer allowed, so it sits far above
what runs spend. In the docs' example, assembly's estimate is about $0.10, at
most $18.65. The user decided on 2026-12-03 that the maximum is too inaccurate
and more likely to give users sticker shock than to help.

This change removes the maximum cost from the estimate: its calculation, the
`max_usd` fields that return it, the "at most $Y" in each step's estimate line,
and the docs and project notes that describe it. Everything else about the
estimate and the `max_cost` spend limit stays as it is in 0.5.0. The change also
brings the project notes up to date for 0.5.0 and for this change, and ships as
0.5.1.

## Constraints

- Baseline: pydelity 0.5.0 as merged to `main` through pull request 31
  (`06be310`) and released through pull request 32 (`73be7ed`, tag `v0.5.0`),
  plus the dependency updates of pull requests 26 to 29 (`1f47420`), on branch
  `tz6/max-cost-removal`.
- No backwards compatibility is kept. `max_usd` is removed from `CostEstimate`
  and `StepEstimate` outright, with no alias, deprecation warning, replacement
  field or fallback. Code that reads `max_usd` stops working.
- The change is not marked breaking: no `!` after the commit type and no
  `BREAKING CHANGE:` footer. The squash-merge title is a `fix:` Conventional
  Commit, so release-please proposes 0.5.1. The release pull request, not this
  change, sets the version in `pyproject.toml` and writes `CHANGELOG.md`.
- `PROBE_VERSION`, each `PROMPT_VERSION` and every output `schema_version` stay
  as they are.
- The project's conventions apply, including no process notes (cycle IDs,
  `AC-`/`DEV-` IDs, decision dates) in shipped code and docs.

## Non-goals

- Step 5, the domain schema.
- Any other change to how costs are estimated. The expected cost, its typical
  answer sizes and other heuristics, and the request count stay as they are.
- Removing the request count. `requests_max` stays on `StepEstimate`, and the
  estimate lines keep "up to N requests" and, for a model with no known price,
  "at most N requests" (the user's choice, 2026-12-03).
- Changing the `max_cost` spend limit. Its check before the run, its check
  before each model request against that request's highest possible cost, its
  warnings and its questions stay as they are, and so do the docs that describe
  that per-request cost (the user's choice, 2026-12-03).
- A new figure in place of the maximum.
- Changes to output files. No output file holds an estimate, and none changes.

## Work

### 1. The estimate no longer has a maximum cost

**Intent:** Python callers and a run's spend confirmation get only the figures
the user wants to keep.

**Done when:**

- `AC-001`: `CostEstimate` and `StepEstimate`, as `estimate` and `aestimate`
  return them and as a run passes them to its spend confirmation, have no
  `max_usd` field and no other field that holds a maximum cost.
- `AC-002`: No code computes a maximum cost for a step or a run. Code that
  served only the maximum cost is gone. Code that also serves the expected cost,
  the request count or the `max_cost` check stays.
- `AC-003`: For the same PDF, settings, prices and saved output, every remaining
  field of `CostEstimate` and `StepEstimate` has the value 0.5.0 gives,
  `expected_usd`, `requests_max`, `priced`, `over_max_cost` and `warnings`
  included.

**Depends on:** None.

### 2. The estimate lines before a run show no maximum

**Intent:** People see the expected cost before a run, without a worst case that
alarms more than it informs.

**Done when:**

- `AC-004`: A priced step's estimate line reads
  `<Step> cost estimate: about $X (<amount>up to R requests to <model>)`, with
  no "at most $Y". The amount ("2 pages, ", "1 break, " or nothing) and the
  step's name, such as `Extraction with its verifier`, are as in 0.5.0.
- `AC-005`: The other estimate lines are as in 0.5.0: a step with no known price
  (`<Step> cost estimate: unknown, no price is known for <model> (at most R requests)`),
  a reused step, and the line with the output folder's spend and `max_cost`.

**Depends on:** 1.

### 3. The `max_cost` spend limit works as in 0.5.0

**Intent:** Removing the estimate's maximum must not weaken spend control, which
uses its own bound for each request.

**Done when:**

- `AC-006`: `max_cost` behaves as in 0.5.0: the check before the run on the
  folder's spend plus the expected cost (or a model with no known price), the
  check before each model request against that request's highest possible cost,
  the `max_cost_exceeded` warning with its `MaxCostWarning` details, the CLI's
  question and `--yes`, and in Python `BudgetExceededError` unless
  `allow_over_max_cost=True`.

**Depends on:** 1.

### 4. The code's docs and the generated reference pages match the code

**Intent:** Docstrings, comments and the reference pages generated from them
describe the estimate as it now is.

**Done when:**

- `AC-007`: Docstrings and comments in `src/`, and the comments in the example
  config files in `examples/`, describe no maximum cost estimate and no
  `max_usd`. Where they described the spend held against `max_cost` together
  with the estimate's maximum, they describe only the spend held.
- `AC-008`: The reference pages generated from the code
  (`docs/src/content/docs/reference/`) show no `max_usd` and no maximum cost
  estimate, and regenerating them with the lint recipes changes no file.

**Depends on:** 1, 2.

### 5. The hand-written docs describe the estimate without a maximum

**Intent:** The guides, the getting-started pages and the FAQ show what users
now see.

**Done when:**

- `AC-009`: The docs site's pages outside `reference/` (the guides, `start/`,
  the FAQ and any other) describe each step's estimate as the expected cost and
  the request count, with no maximum cost, "at most $X" or `max_usd`. Example
  estimate lines use the line format of `AC-004`, and Python examples use only
  fields that exist. Where a page described the spend held against `max_cost`
  together with the estimate's maximum, it describes only the spend held. The
  docs site builds with its links checked.

**Depends on:** 2.

### 6. The project notes are current for 0.5.0 and this change

**Intent:** Step 5 starts from notes that match the code and the releases, as
the notes themselves ask of the next cycle.

**Done when:**

- `AC-010`: `artifacts/next_cycle_inputs.md` describes no maximum cost estimate
  as something pydelity computes or shows. Its notes on the request count and on
  the `max_cost` check's bound for each request stay. A record of a real run may
  still quote an earlier version's "at most" figure when it names that version.
- `AC-011`: Its **User decisions** record that the estimate shows no maximum
  cost, why (too inaccurate and more likely to give users sticker shock than to
  help), that the request count and the `max_cost` check stay, and the date of
  the decision, 2026-12-03.
- `AC-012`: Its 0.5.0 entry names the pull requests that merged and released
  0.5.0 (31 and 32, tag `v0.5.0`) and the commit that holds step 4's cycle
  records, from pull request 31's head, as the earlier entries do.
- `AC-013`: The result of the CAPS Grade 3 run through assembly with the default
  settings and the 128,000 limit, and the user's acceptance of its PDF pages
  28–35 and 89–90, are added from step 4's records, and that item leaves **Loose
  ends**.
- `AC-014`: The **Loose ends** item that asks to check the 0.5.0 release is
  removed once the release pull request, tag `v0.5.0` and the publication to
  PyPI and the docs site are confirmed, or is narrowed to what could not be
  confirmed.
- `AC-015`: The notes list this change's cycle, with its cycle ID, for release
  as 0.5.1, with its records in the last commit of branch `tz6/max-cost-removal`
  before STANDARDS is uninstalled. **Loose ends** holds the check after the
  merge that release-please proposes 0.5.1 from the `fix:` squash-merge title.

**Depends on:** 1, 2, 3, since the notes describe the finished change.

## Assumptions

- Step 4's records at pull request 31's head (`git fetch origin pull/31/head`)
  hold the commit for the 0.5.0 entry, the CAPS Grade 3 result and the user's
  acceptance of its pages. If they do not, the role that needs them asks the
  user.
