<!-- STANDARDS
Artifact: REVIEW
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `ReviewKind`: `IMPLEMENTATION`
`Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

### Page selection and proposal replacement at `4e66536`

- `STANDARD`, `FULL_DELIVERABLE`, AC-001 through AC-035. Tester returned
  the F-045 correction to implementation review. Frame 1 still runs through
  Documenter before final review resumes. No outstanding obligation or
  user question. Project references loaded — `NONE`. No upstream authoring
  visible in this chat. Hidden history and author models are unverifiable.
  A different model of equal or higher capability is advisable when known.
- On `tz6/evals`, compare `685c5fb` and its review in `47be500` with
  `4e66536d3cf18b12ea3421096da59f7255e6c145`. Clean checkout at entry,
  including index and untracked paths. No deletions. Developer changed
  `src/pydelity/proposing/domain_schema.py` in `bd4bad7`. Tester's changes
  to `tests/pydelity/test_cli.py` and `tests/pydelity/proposing/test_domain_schema.py`
  are now committed. Git trees for src `c014fcdd`, tests `1b3ccd82`.
  Scripts, guides, README, examples, fixtures and configuration match
  the preceding assessment.
- SHA-256 prefixes under `.standards/docs/` for the cycle's development
  plan `0d0c0ef45f665a14`, verification `984e1bc7ac4a7e47` and incoming
  review `02a70d0e40c173d7`. Entry `.standards/STATE.md` `85e91fd5ba7cf08e`.
  Scope, design, context, documentation record, final review, pyproject
  and lock match the identities at `685c5fb` below. Source diff from
  `47be500` and tests diff from `5500f10` match Tester's `44016f359b11930d`
  and `edbce8aea301e73c`.

### Restart and schema messages at `685c5fb`

- `STANDARD`, `FULL_DELIVERABLE`, AC-001 through AC-035. Frame 1 from
  final review requires implementation review after Tester, then
  Documenter. No blocker or outstanding obligation. Project references
  loaded — `NONE`. No upstream authoring is visible in this chat. I
  cannot certify hidden history or compare author models. A different
  model of equal or higher capability is advisable when known.
- On `tz6/evals` compare the last implementation pass at `42996ec`
  (recorded in `10f10ac`) with `685c5fbf0291fc2939c4b0229607048f4133195f`.
  Documentation through `94d29ff` includes descriptions in five source
  files. The final review in `0c8cf6f` triggered corrections in four
  other modules through `c869c91`. Tester's three changed test files
  are now committed. Clean index and worktree on entry, no deletions,
  conflicts or untracked files. Trees for src `84c547d9`, tests
  `87441ad4`, scripts `830af1e5`, docs `b51f1153`, examples `1cc33fdd`
  and README blob `b7cdf7e8`.
- SHA-256 prefixes for this cycle under `.standards/docs/` — scope
  `3b46a2b06efc5746`, specs `aa5ba83f3892c6d4`, development
  `73005d8546bd2a85`, verification `101ee108a33abd9c`, documentation
  `9f25ebffedf4e46a`, incoming implementation review `b643dbb3fde4fa44`
  and final review `0e866d1e3c501140`. Under `.standards/`, CONTEXT
  `3ca8d32462a98cf7` and entry STATE `9384fa04934664bf`. At root,
  pyproject `b1e10d4510b12dbf` and uv.lock `deeeb0fdfe09fab4`.
  Source diff since `0c8cf6f` and tests diff since `5500f10` match
  Tester's `a862df01881440d8` and `c9d5b2a42bf7f64c`.

### Prompt and coverage changes at `42996ec`

- `STANDARD`, `FULL_DELIVERABLE`, AC-001 through AC-035. Frame 1
  requires this rerun before Documenter resumes. No blocker or
  outstanding obligation. Project references loaded — `NONE`.
  I see no upstream authoring history here. Hidden session history
  and author models are unverifiable. A different model of equal or
  higher capability is advisable when known.
- On `tz6/evals`, compare the last passing source at `1596c93` (review
  in `036c971`) with `62a1478` and the incoming test, verification and
  state changes. At entry those were staged with a further line wrap
  in state. During inspection they became commit
  `42996ecf6fb97f0810de965f9e0f7d6f672c8a7b`. The assessed bytes
  stayed the same. Clean index and worktree then, no deletions or
  untracked files. Git trees `6074585a` (src), `10dd30ed` (tests),
  `830af1e5` (scripts), `0191b22d` (docs).
- SHA-256 prefixes for this cycle's scope `3b46a2b06efc5746`, design
  `aa5ba83f3892c6d4`, context `3ca8d32462a98cf7`, plan
  `e306b016bd4493b3`, verification `ffa13973077cff6e`, incoming review
  `d0da9138abd43d5c` and state `9ce726633da16d58`. The three prompt
  modules in survey, extraction and projection and `projecting/support.py`
  match Tester's source diff `6901102c441f591a` from `036c971`.
  `tests/pydelity/projecting/test_projection.py` hashes to
  `48ad60e046382c69`. The tests diff since `5500f10` matches
  `8e97e1b9add26c96`. README, guides, fixtures, configuration,
  pyproject and lock match the preceding review.

### Second maintenance pass at `1596c93`

- `STANDARD`, `FULL_DELIVERABLE`, AC-001 through AC-035. The active
  Developer frame from Documenter requires a fresh implementation review
  of DEV-086 through DEV-091 after full verification. No blocker or
  outstanding obligation. Project references loaded — `NONE`. This chat
  shows no upstream authoring work. I cannot verify other sessions or
  author models. A different model of equal or higher capability is
  advisable when known.
- On `tz6/evals` compare `dac60c2`, reviewed in `3dc79e7`, with
  `1596c930531bc9c877b36e4c2c45361485d0105a`. Clean index and working
  tree at entry. No untracked or deleted files. Git trees `2e4f53f2`
  (src), `830af1e5` (scripts), `094caa53` (tests), `0191b22d` (docs).
  Ten package files and the generator match Tester's source diff
  `aac2a5dc77ec4e90`. The four test additions are now committed.
  The tests diff since `5500f10` matches `df06ca4d74c23056`.
- SHA-256 prefixes of this cycle's plan `21cdc5f0cb495331`, verification
  `f62eb95403935e44`, incoming report `ce117b58682f7259` and state
  `a6b2f384be7242bb`. Scope `3b46a2b06efc5746`, design `aa5ba83f3892c6d4`,
  Auditor context `3ca8d32462a98cf7`, README `e431fb8a4d1902a8`,
  pyproject `b1e10d4510b12dbf`, lock `deeeb0fdfe09fab4`, decisions,
  catalogues, prior proposals, fixtures and configuration are unchanged.
  No Documenter or final review record yet.

### Return after the survey correction at `dac60c2`

- `STANDARD`, `FULL_DELIVERABLE`, AC-001 through AC-035. Tester returned
  from the F-044 correction. On entry the remaining frame belonged to
  Developer and required this review before Documenter could resume. No user
  question or outstanding obligation. Project references loaded — `NONE`.
  No upstream authoring history is visible here. Other sessions and
  author models are unverifiable. A different model of equal or higher
  capability is advisable where known.
- On `tz6/evals`, the installed baseline is `66d4bf6` and the passing
  maintenance baseline is `64167c2`. Since the review at `484b6fd`,
  `1c5d945` changed only `costs/budget.py`, `providers/ledger_model.py`
  and `surveying/survey.py` in the package. The new tests are committed
  in `tests/pydelity/test_context_window.py` at
  `dac60c2702e2adca082d2a1235479cf9f78eb899`. Git trees `e2553bbf`
  (src) and `00d5c254` (tests). Clean index and worktree on entry,
  no deletions or untracked files. Docs, scripts, README, dependencies,
  configuration, fixtures and reference inputs match the assessment below.
- SHA-256 prefixes for this cycle's plan `8efd600a4109db2a`, verification
  `ac671fb5e7bb43f1`, incoming review `cc86aa559cada76c` and state
  `f7705845dd0ccb5e`. Scope, design, context, decisions, issue reports and
  refactor proposals retain the hashes below. The source and test diffs
  match Tester's `0c4c938e187921cb` and `b823b5d657bf48ca`. All 85 current
  steps are done under the approved plan. Earlier pending entries in Plan
  Notes are history. Tester recorded a full assessment with no increment.

### Maintenance after the passing review

- Frame 1 from `DOCUMENTING` stops for implementation review after full
  verification. `STANDARD`, `FULL_DELIVERABLE`, AC-001 through AC-035.
  The user requested three behavior-preserving changes before AC-035.
  No outstanding obligations or user question. Style `tony`. Project
  references loaded — `NONE`. I see no upstream authoring conversation.
  Other sessions and author models cannot be verified here. Where known,
  a different model of equal or higher capability is recommended.
- On `tz6/evals`, compare the last passing source `64167c2` with
  `481c79e` and test commit `484b6fd77d700e8104d5f02819ed17a481ed2aa8`.
  The index and worktree were clean on entry, with no deleted or untracked
  paths. The 15 changed source files and one added test give Git trees
  `556adc2b` (src), `6a265c00` (tests). Scripts `cf1b26ea`, README,
  pyproject and lock are unchanged. Separate reference edits in
  `d2ba7d6` (docs tree `0191b22d`) and the coverage badge are outside
  the refactors. No final review or Documenter record yet.
- SHA-256 prefixes for this cycle's development plan `358abc5c04462167`,
  verification `e61a367f33579b89`, incoming review `0723894ce1a65afa`,
  incoming state `511de173c84cb31a` and
  `artifacts/post_testing_refactors.md` `2064b9490eb38745`.
  The scope, spec, context and decisions match the identities below.
  Issue reports `artifacts/issues_to_fix.md` and `issues_validation.md`
  are `33af226c65e87237` and `2a5630af3517b70b`. The implementation and
  test diffs match Tester's `d99e79162d1e236b` and `168b202ba692bee0`.
  The test described as uncommitted at verification is now committed.

### Resumption at `64167c2`

- `STANDARD`, `FULL_DELIVERABLE`, unchanged scope AC-001 through AC-035.
  Tester returned from the stable-files revision through full verification.
  No recovery frame, pending decision or outstanding obligation at entry.
  Project references loaded — `NONE`. No upstream authoring history visible.
  I cannot certify other sessions or identify the author models. A different
  model of equal or higher capability is advisable when known.
- Compared installed baseline `66d4bf6` and previous review at `3bf3db2`
  with `64167c2b8977640358114d69b4f8e97a75d693d3` on `tz6/evals`. I
  reassessed the 102 source and test files changed since prior review.
  Generated reference and script changes are included. No deleted or
  untracked paths. The index holds Tester’s report and state. Only state
  wrapping differs further in the working tree (incoming blob `f957ca84`).
  The incoming staged changes remain in place.
- SHA-256 prefixes of current cycle scope `3b46a2b06efc5746`, design
  `aa5ba83f3892c6d4`, plan `d06eac4e6dd62e1b`, verification
  `f84ed0ebab5c9c10`, incoming implementation review `1efaaa02ad1a5b42`
  and Auditor context `3ca8d32462a98cf7`. The source and script diff
  from `98405ac` and test diff from `5500f10` match `e654a3296d74b27f`
  and `acd942e6763ff8c3`. Git trees for src, tests and docs are
  `2407a4fb`, `afb24f1a` and `9a6fbc1a`. README, pyproject and lock
  blobs are `31801ac2`, `237e21f6` and `e5d42a16`. The decisions file
  (`3ad365ffa85105a0`) and both issue reports match the prior inputs.
- The plan records approval of the revision at `98405ac`, 82 distinct
  steps marked done and no increment. The full Tester report covers
  the same implementation and acceptance set. I assessed stable
  files during each call, hash checks between calls and the selected
  output folder. The current assessment supersedes earlier conclusions.

### Resumption at `3bf3db2`

- `STANDARD`, `FULL_DELIVERABLE`. All 35 ACs and the linked criteria still
  apply. No retired IDs. The F-011 frame saved at `f1c4219` ran through
  Testing. Its full `RESUME` closed that frame. No open frame, user
  decision, pending change or outstanding obligation. Project references
  loaded — `NONE`.
- Compared the installed baseline `66d4bf6` to
  `3bf3db2a7ecb6939b7de9f295b948bcc3abe91c1` on `tz6/evals` and isolated
  the changes since `0550db9`. No staged, unstaged, untracked or deleted
  files at entry. Scope, design, context, decisions, guides, examples,
  CI, toolchain, lock and fixtures match the previous review.
- SHA-256 prefixes for the cycle plan, verification and incoming report
  are `ed12444340f22379`, `36867857342dd76a` and `5177c7bd287b0e86`.
  The package diff since `d4563a3` is `d0c8d12853acc15b`. Only
  `pipeline/current.py` (`26b6992902f7613e`) and `pipeline/runner.py`
  (`d5466f2cfb87b63c`) changed. Tester's new scenario is committed in
  `tests/pydelity/pipeline/test_runner.py` (`b40690aad931f9da`). Test
  diffs from `f1c4219` and `b749645` match `e7c7b799e47008e6` and
  `e26c411af886d66d`. The supplementary `artifacts/issues_to_fix.md`
  (`33af226c65e87237`) and `artifacts/issues_validation.md`
  (`2a5630af3517b70b`) were added at `d4563a3`. They supply candidate
  cases for independent review. The cycle contract still governs.
- No upstream authoring conversation visible. I cannot verify other
  sessions or author models. A different model of equal or higher
  capability is recommended when known. Offline only.

### Resumption at `0550db9`

- `STANDARD`, `FULL_DELIVERABLE`, AC-001 through AC-035, no retired IDs.
  The frame for F-010 at `aaf372e` belonged to Developer and required
  rerunning through Testing. Tester returned full verification and popped
  the frame. The saved `RESUME` has no remaining frame, obligation,
  pending decision or blocker. Project references loaded — `NONE`.
- Compared the pre-audit installation `66d4bf6` with
  `0550db990dbffef5b1bc635dd396462bb3a257ca` on `tz6/evals`.
  No staged, unstaged or untracked changes at entry. Since the last
  assessment at `5172d82`, only the review and coordination, plan,
  verification and four files below changed. No deletions. Scope, design,
  context and local decisions match **First assessment**. Fixtures,
  guides, examples, CI, build inputs and dependency files are unchanged.
- SHA-256 prefixes for the cycle's development, verification and prior
  implementation review files are `e7908ae5a0c01586`, `10c830d55508460b`
  and `aa1f4a110da31531`. The package diff from `5172d82` matches
  `d1ac38c98e57f43a`. It covers `pipeline/current.py` (`01d9f253760fde34`),
  `pipeline/runner.py` (`16297c4b783bdb08`) and `surveying/facts.py`
  (`3dde3d35e3a8d4ce`). The two new scenarios in
  `tests/pydelity/pipeline/test_runner.py` (`75a7c14817ef8c81`) are now
  committed. The test diffs from `aaf372e` and `b749645` match Tester's
  `2509e9d53caa9a8e` and `c8ce6f8c7b28b3a3`.
- No upstream authoring history is visible in this chat. I cannot verify
  other sessions or author models. A different model of equal or greater
  capability is recommended when known. Offline review only.

### Resumption at `5172d82`

- `STANDARD`, `FULL_DELIVERABLE`, AC-001 through AC-035. No retired IDs.
  The last frame at `c4514d4` returned F-008 and F-009 through full
  testing. The `RESUME` at `5172d82` closed the frame. No outstanding
  obligations or pending change. The user confirmed `tony` and the
  temporary style blocker is cleared. Project references loaded — `NONE`.
- Compared `66d4bf6..5172d82effcb9f99b4db57711e11a450e69a40b7` on
  `tz6/evals` and isolated `477384a..5172d82` since the last report.
  No staged, unstaged, untracked or deleted files at review entry.
  The contract, context and local decisions match **First assessment**.
  Guides, examples, reference, fixtures, CI, tooling and dependencies
  remain unchanged since `477384a`. SHA-256 prefixes for `pyproject.toml`
  and `uv.lock` are `b1e10d4510b12dbf` and `deeeb0fdfe09fab4`.
- Source diff from `b749645` is `793f5a21b22cd2df`. Only
  `assembling/assembly.py` (`1c8db1884d054bb4`), `pipeline/current.py`
  (`d6014d1adc295a0e`), `pipeline/runner.py` (`8936dd82607da07d`) and
  `translating/translation.py` (`e8a805e7477f1353`) changed. The test
  change since `c4514d4` is committed in
  `tests/pydelity/translating/test_translation.py` (`35f4e9e2a9312b34`).
  Its diff `69fb487954ea42e5` and cumulative test diff from `b749645`
  `c2dfa9c6ec4537b6` match the verification record. The development plan
  is `e85707a69c8b0809`, verification `3a68c8d5ee429355` and the prior
  implementation report `11f3b8c018f4d811`.
- No upstream authoring history is visible in this conversation. Other
  sessions and author models are unavailable. A different model of equal
  or greater capability is recommended when known. No live calls or new
  recovery of private content authorized here.

### Resumption at `b749645`

- `STANDARD`, `FULL_DELIVERABLE`, AC-001 through AC-035, no retired IDs.
  Full verification returned to implementation review. The frame saved at
  `b749645` for F-005 through F-007 reached its boundary at `TESTING`.
  The staged `RESUME` closed it. Only line wrapping differs in the working
  state. No active frame, blocker, obligation or pending change.
- Compared `66d4bf6..b749645ddcee60e433b4d9601e8ac5ea5239775b` on
  `tz6/evals` plus the working tree. Since `603c45e`, the only package
  changes are `assembling/assembly.py` (`4511daae6a335caf`),
  `pipeline/current.py` (`3650578a12ce2174`), `pipeline/runner.py`
  (`b5e7226eaf1f9242`) and `proposing/domain_schema.py` (`a23e1aca8c9dc7b2`).
  Source diff from `54ec791` matches `d9f8188fbc08bbd9`.
- At entry the index also contains the full verification report
  (`78538631d3cee492`) and two tests under `tests/pydelity/`,
  `proposing/test_domain_schema.py` (`91ff42436ac235f3`) and
  `translating/test_translation.py` (`795d2d0dfab4d2d9`). Test diff
  over HEAD `f495f7970d4b648b`, cumulative over `684636c` `090fe2bb090995cb`.
  No untracked files or deletions. Development plan `dbc55aeed1be36c6`,
  prior report `6ab9319b13dfb2dc`. All identities are SHA-256 prefixes.
  Context, scope, design and decisions match the first assessment.
  Dependencies, guides, examples, tooling and CI are unchanged from
  `603c45e`. Project references loaded — NONE.
- No authoring conversation is visible. Other session history and author
  models are unavailable. Use a different model of equal or greater
  capability for review when known. No live calls or new recovery of
  private content.

### Inputs at `603c45e`

- `STANDARD`, `FULL_DELIVERABLE`, AC-001 through AC-035. Tester returned
  via `RESUME` after full verification. The stack is empty with no outstanding
  obligation, pending change or user blocker. The first report at
  `603c45e` had SHA-256 prefix `2bf3adec973ffb12`.
- Compared `66d4bf6..603c45e7ba9003220dd5d1acbef5ed0e701c1d5c` on `tz6/evals`
  and isolated `24617c7..603c45e` for re-review. No staged, unstaged, deleted
  or untracked changes at re-entry. The four fixes end at `684636c`,
  tests at `0acf39c`. Only workflow records changed after that. The recorded
  source hashes for all seven changed modules and the test diff
  `579e1cdab7059f9e` match. The plan is now `4af9d38468ff94da` and full
  verification `3a3d6b73fe0e27d6`. Context, scope, design, local decisions,
  dependency files, examples, reference, guides, CI and other project inputs
  below are unchanged.
- Project references loaded — `NONE`. No prohibited history visible in this
  chat. Other session history and author models are unavailable. A different
  model of equal or greater capability is recommended where known.
  No new permission to recover private content or call providers.
- Rechecked A–F and tested interruption and pause boundaries G–J.
  The results and conclusion for `603c45e` remain for comparison.
  The matrix reflects the latest review. All 35 IDs and their linked
  technical criteria are unchanged. No retired IDs.

### First assessment

- `STANDARD`, `FULL_DELIVERABLE`, AC-001 through AC-035. At entry
  `.standards/STATE.md` records a forward handoff from full testing, no
  recovery, obligations, pending changes or blockers. No previous review.
- The comparison starts at `66d4bf6` (installation immediately before this
  cycle's audit) and ends at `24617c7c54c74b95712f97f633c9adc5cc6af5ac` on
  `tz6/evals`. The last source change is `6777a44`, tests and generated
  reference pages end at `fe43b67`, and the badge at `70ff076`. Only the
  verification report and state changed since then. No staged, unstaged,
  deleted or untracked project changes at entry.
- In `.standards/docs/`, the cycle's `scope`, `specs`, `development` and
  `verification` Markdown files have SHA-256 prefixes `3b46a2b06efc5746`,
  `f147feb7a3ce38f1`, `815a7605a8fb7821` and `fbfda0dc7fc58347`.
  `.standards/CONTEXT.md` is `3ca8d32462a98cf7`. The same revision identifies
  `src/pydelity/`, `tests/`, `examples/`, `docs/`, `justfile`, CI, `pyproject.toml`
  and `uv.lock`. Local `graveyard/decisions_and_backlog.md` is `3ad365ffa85105a0`.
  Paths to Python package modules below are relative to `src/pydelity/`.
- Project references loaded — `NONE`. Neither upstream record lists any.
  The visible conversation contains no authoring work. Earlier client
  history and author models are unavailable, so independence beyond this
  view and a different model of equal or higher capability cannot be certified.
  No live calls or new recovery of private documents.

## Contract and Evidence Assessment

### Rechecking F-045 at `4e66536`

**The corrected instructions work for both errors.** The cost of a
replacement depends on the pages the next invocation can actually use.
An ordinary run can use saved pages outside the selection. Overwrite
cannot. Turning pauses off alone cannot supply a missing page.

I compared the source at `685c5fb`, `bd4bad7` and `4e66536` and followed
the messages on the approved two-page scan. Paths below are under `src/pydelity/`.

- `cli.py:216–226,465–511` omits unset options. A file selection stays
  in force until cleared. A Python override, including `pages=None`,
  survives `api.py:150` and `config/loading.py:179–202,331–355,434–439`.
  `pipeline/runner.py:3919–3953` checks the range before selecting
  a schema for steps, estimates and runs at 2958–2959, 4678–4679
  and 4949–4952. A document-only run skips the schema. A schema-only
  run still reaches it. The two standalone APIs run their own steps
  without pausing (5069–5074, 5140–5144).
- `proposing/domain_schema.py:668–682,1004–1041,1575–1612` uses the
  resolved setting in both the unknown-origin and rejected-edit paths.
  The copy and replacement warnings precede the page requirement,
  the risk of paying for an incomplete attempt and the instructions
  for clearing the selection. Only then does the user see the overwrite command.
  The CLI keeps the details private. Python gets the same advice
  with its validation detail. With no selection, both messages
  kept their earlier wording.
  An explicit full range still works. A bad supplied file gets no
  replacement instruction.
- `extracting/extraction.py:2130–2134`, `verifying/verification.py:946–974`
  and `pipeline/runner.py:1395–1407,1517–1529,1696–1712,3696–3704`
  explain why a partial overwrite can finish without a proposal.
  The estimates and the observed requests agreed. Clearing the limit
  before spending avoided buying the survey and one page twice.
  The messages do not change selection, consent, holds or prices.
- `pipeline/current.py:2371–2399,2795–2809,3277–3292` and
  `proposing/domain_schema.py:768–799,1439–1462` still protect edits
  on rejection and replace them when a new proposal is written.
  Refusal before that write kept the edit. Refusal in projection came
  too late. The next ordinary run then asked only the projector.
  Supplying an external copy selected mapping and kept both copies.

**Full verification boundary.** Only DEV-025 reopened within the approved
schema selection and safe error work. I checked its change against DEV-018,
the plan notes on page selection and the earlier restart checks. All 95
steps are done under locked `tony`, `STEPWISE`, `AFTER_IMPLEMENTATION`,
current increment `NONE`. The full Tester return is `REVERIFY`, `FULL`,
target `NONE` on the same source. Both records are complete. Neither
used project references. The 18 batches still match the 77 primary
entries and the I-12 control. No change to the earlier exclusions or
the dispositions of F-001 through F-044.

The two new rows at `tests/pydelity/test_cli.py:687–748` combine an
invalid edit with YAML and an unbound file with `-p`. They observe
the warning order, absence of requests, unchanged bytes, one survey,
two extractions and the replacement itself. They use the final two of
five scenarios allocated to `proposing/domain_schema.py`. `tests/pydelity/proposing/test_domain_schema.py:931–1010`
also checks the no-selection cases. Tester reports both rows failed
on `47be500`. Separate checks cover the cost warning, eight Python
entry points, the full range and actual replacement. I checked those
outcomes independently below.

#### Acceptance on this return

I compared the current scope, design **Acceptance Coverage**, **Technical
Acceptance Criteria** and **Offline cases for saved answers** against the
full verification table and [the preceding assessment](#acceptance-at-685c5fb).
All 35 conditions remain current. The following dispositions supersede
the earlier ones for the affected criteria. The program paths behind
[final F-003](final-deliverable.md#F-003) and
[final F-004](final-deliverable.md#F-004) pass these checks. Final
Reviewer owns their status.

| Criteria | Current evidence and disposition |
| --- | --- |
| AC-017 | Supported. The supplied schema wins. Implicit edits require proof. Invalid input stops before requests. Repair, an external copy and replacement lead to distinct outcomes. No change to record identity or printed support. |
| AC-023, AC-025 | Supported. All seven steps with verification and translation on three stand-ins, exact full-run ledger sums and the stopped-run trace below. No change to provider selection, transport or receipts. |
| AC-027 | Supported. The warning distinguishes possible spend from actual replacement before the command. Estimates, consent, limit refusal and holds retain their effect. |
| AC-028 | Supported. Both F-045 reproductions, the all-pages control, no-cost subset reuse, refusal on either side of publication and recovery after a stop agree with **Protect edits and publish atomically**. |
| AC-033 | Supported within G-3. Both Python versions passed all 718 selected cases here. Tester also reports 124 doctests with one skip on each, passing static checks, offline lock, build and distribution checks and 108 matching packaged files. |
| AC-035 | Pending Documenter. The existing restart and edit guidance must cover the corrected messages and the Python reference. See [remaining documentation work](#remaining-documentation-work). |

For AC-001 and AC-002 the nine source traces and alternatives still
address the audited losses, tradeoffs and exclusions. I retain the
preceding table's evidence for AC-003 through AC-016, AC-018 through
AC-022, AC-024, AC-026 and AC-029 through AC-032. The only production
difference from `685c5fb` builds schema errors. No change to rendering,
requests, validators, save or reload logic, pricing, dependencies,
fixtures or execution settings affects those checks. This also preserves
the evidence for unchanged parts of the rows above, including the 470
folder cases, 239 interruption cases, strict exhaustion, recovery of a
usable original and the 14-row offline calculation.

For AC-034 I checked the verification record at `24617c7` again. Its
five approved Opus runs in three folders identify the pages, settings,
remaining errors and spend for those runs only. The two partial runs
and their ordinary continuations illustrate why page reuse matters.
They provide no new grant or measure of the current prompts' accuracy.

### Restart and schema decisions at `685c5fb`

The original cases pass. F-045 blocks the combined case. The earlier
instructions assumed that starting another run kept the work the user
wanted. Two decisions matter. The new run takes its effective overwrite
setting from the command, Python or the file. A new proposal can replace
the edit before the rest of the run succeeds.

I checked the full Developer and Tester gates against this checkout.
DEV-025 and DEV-018 reopened within their approved selection and
integration work. The plan records the stepwise continuation, offline
checks on both versions, the source changes and the return route.
All 95 steps are done, with locked `tony`, `STEPWISE`,
`AFTER_IMPLEMENTATION` and no current increment. Tester finished
`REVERIFY`, `FULL`, target `NONE` for the same source, then added the
test changes now in `685c5fb`. The plan and verification records are
complete. Neither uses project references. I matched the 77 primary
cases and I-12 across all 18 batches. The earlier dispositions of
F-001 through F-044 still hold.

#### Following the restart instructions

[Final F-003](final-deliverable.md#F-003) concerns AC-027 and AC-028.
Paths here and below are under `src/pydelity/`.

- `cli.py:76–85,266–275,465–511` retains file settings for omitted
  options. Automatic approval covers both questions. The nonterminal
  error now names repeated work and spending over the limit.
  `pipeline/runner.py:749–820,4198–4263` separates a refusal before
  the first request from a later limit decision. The first refusal
  promises only saved measurements.
- `costs/budget.py:882–888,1032–1039,1423–1490` and
  `pipeline/runner.py:278–282,2685–2704,2778–2790` now agree about
  the new plan. The stop says matching earlier results can return,
  explains how to clear both sources of overwrite and keeps earlier
  charges in the limit. A pause also warns about the cost before
  suggesting a restart. A Python caller can override a file with
  `overwrite=False`. Consent, holds, ledger writes and actual reuse
  rules did not change.
- In the fresh folder the stopped survey was worth USD 0.024 in the
  stand-in. Accepting a second refresh sent eight requests for USD
  0.192. Clearing overwrite sent seven for USD 0.168, starting with
  extraction. With a complete earlier result it took eight versus
  zero. The asynchronous override also needed zero. Refusing without
  a terminal sent nothing. A survey pause with both flag and file set
  needed only two page requests at the next step after clearing both.
- `pipeline/runner.py:1645–1712` takes the overwrite branch before
  recommending any page selection. `verifying/verification.py:946–974`
  checks the other pages using the same settings. Refreshing page 1
  and then page 2 bought two surveys and left the document incomplete.
  The warning in the terminal, run record and HTML now directs the
  user to clear overwrite and the selection. That completed the run
  with five remaining requests, or six directly after page 1. An
  ordinary selection could still finish by naming page 2 alone.
- A request in flight can still cost again. Delaying one response
  left one confirmed survey and one possible charge. Even a USD 400
  limit required another decision. Declining sent nothing. Accepting
  sent seven requests, retained the uncertainty and reused the survey.
  F-016, F-017 and F-044 stay resolved. This is the O-9 distinction
  between a paid request and a saved answer.

#### Protecting the edited file

[Final F-004](final-deliverable.md#F-004) concerns AC-017 and AC-028.

- `proposing/domain_schema.py:140–150,999–1035,1568–1604` checks
  supplied input first. Without it, overwrite asks for a proposal.
  Otherwise proof of a generated file or an edit controls selection.
  Both edit errors put the instruction to copy the file outside the
  output folder before the overwrite command. The preservation promise
  covers this rejection only. The CLI with and without verbose logging
  omitted our synthetic text and unsupported keyword. Python kept the
  instructions in the detailed exception. A bad supplied copy received
  no suggestion to replace the proposal.
- Malformed JSON and a schema with `allOf` each stopped twice with
  exit 2. Estimate, run, proposal and projection in Python refused too.
  No request, byte or modification time change to the file. Deliberate
  replacement took eight requests in each case and left the backup
  intact. Repair took one mapping and one projection, then zero.
  A valid file with no ownership record also stopped before work.
  Its backup survived replacement. Explicit selection of the copy
  mapped it and preserved both files.
- `pipeline/current.py:2378–2382,2795–2809,3277–3292` and
  `proposing/domain_schema.py:763–795,1431–1458` distinguish an
  unchanged generated file from a real edit. A survey pause and a
  refused proposal kept the edit. A refused projection returned the
  same failure code as the refused proposal, but the new proposal
  was already in place. Ordinary resume sent only the projector.
  This preserves the controls for F-001, F-005, F-014 and F-015.

#### Evidence for the combined case

I followed the two messages in sequence because each assumes the next
run can reach the step in question. DEV-025 checked the file before
and after publication. DEV-018 checked the cost of a restart and
the warning after a partial refresh. Tester's **Restart and schema
messages** compares 144 checks against `0c8cf6f` and `c869c91`.
The 69 changed outcomes were wording. Those checks support the two
corrections in isolation.

Under `tests/pydelity/`, `costs/test_budget.py:532–579` and
`test_cli.py:1003–1053` exercise refusal, resume and replacement.
`proposing/test_domain_schema.py:931–994,1431–1461` checks origin,
malformed input, the warning and the effect of a pause. Five tests
were strengthened and one added. Neither that diff nor the reported
probes follow a replacement from an error with a page limit still
in force. The original restart case has no blocking edit. The
original edit case uses a complete document.

I compared that combination with clearing the page limit before
the first refresh. Both the CLI and Python resolved the schema
before requests, even with one page selected. The partial refresh
then did paid work without ever reaching the proposal. With ordinary
reuse a subset can still yield both pages and a domain for free.
F-045 concerns the advice before purchase. I found no independent
error in the cost calculation, permission check or file handling.

#### Acceptance at `685c5fb`

The scope and **Technical Acceptance Criteria** are unchanged. No
added or retired ID. I compared the current full verification with
**Current acceptance and technical criteria** at `42996ec`, including
the earlier checks of saved answers and the 18 batches. Batch numbers
refer to Tester. The retained evidence below exercises the same
processing, fixtures, settings and dependencies. Only the advice,
its tests and five modules' documentation changed since that pass.
The next section distinguishes my own checks from the owners' runs.

| Criteria | Evidence and current disposition |
| --- | --- |
| AC-001, AC-002 | Supported. The nine traces from the audit, the design's **From source to request** and **Alternatives** and the approved plan distinguish withheld evidence from variable readings. Costs, exposure and dependencies remain accounted for. |
| AC-003, AC-004, AC-005 | Supported. The suite, visibility and denial cases and batches 1–4 and 14 retain the separate permission, digest, off notices, hidden-state and saved-file controls. The CLI changes leave refusal precedence alone. |
| AC-006, AC-007 | Supported within the earlier grant. Index 0 and both recipients' recorded inputs cover delivery and citations. The six rendering cases cover placement, orientation, bounds and inseparable evidence. See limits below. |
| AC-008, AC-009 | Supported. The two verifier views, references, rotation, overlaps and image counts retain the index 2 and 7 checks, batch 15 and the disabled control. |
| AC-010, AC-011 | Supported. Batches 7–8, index 1 and row 12 retain the grid, spans, crossing order and two-range quotation without absorbing the option or losing either state. |
| AC-012, AC-013 | Supported. The five cells at index 59 keep 2, 3, 3, 2 and 2 citations. Batch 15, joins, cuts, exclusions and windows preserve the differences between missing and out-of-window links. |
| AC-014, AC-015 | Supported. Indexes 55–56, reload and ancestry checks preserve omission reasons separately from parentage, the outer table, the heading path and fills. |
| AC-016 | Supported within O-14. Batch 14, DEV-092 and the two signature spaces at index 6 retain five possible types, blank fields, units and review inputs. |
| AC-017 | Selection and protection supported. Batches 10 and 17, the tests and my replacement and repair checks retain explicit choice, printed support, identity, ordering and the user's bytes on rejection. Replacement advice is blocked by F-045. |
| AC-018, AC-019 | Supported within O-16. The 17 states, conflict and pointer controls from DEV-016, and all 60 description-only pictures with the two-removal control still distinguish supported marks and missing evidence. |
| AC-020, AC-021 | Supported within O-4. The 27,000 generated documents, numeric scale, partial quotes, split ranges, blank cells, conflicts and reload checks in the suite and batches 9 and 18 agree with the revised coverage descriptions. |
| AC-022, AC-023 | Supported offline. Lock, version floors and provider paths match. Tester compared actual requests. I exercised all seven steps with review on each provider. Earlier override, streaming, cache and fallback checks still apply. |
| AC-024, AC-025, AC-026 | Supported within O-9 and O-12. Rates and tiers, requested and reported models, zero and unknown costs, killed runs and 14 rows at USD 2.189201 retain the original pricing and accounting. The delayed response check preserves uncertainty. |
| AC-027 | Estimates, approvals, limit, holds, retry counts and split forecasts supported within O-11. F-044 stays resolved. The advice to purchase a partial run for a replacement fails F-045. |
| AC-028 | Ordinary reuse, interrupted work and edits supported. Tester's earlier 470 folder cases and 239 interruption checks still apply to the same identity and publication rules. F-045 blocks the instruction for deliberate replacement with a page limit. |
| AC-029, AC-030 | Supported within Q-1. Hint-only differences, strict retry and exhaustion, unusable corrections, mark variants, numeric citations and joins keep the same decisions. A failed review can still leave a usable original. |
| AC-031 | Supported. Same PDF inputs and provider, language and direction boundaries. No interface, format, version or compatibility branch added. |
| AC-032 | Supported offline. Tester repeated the four forecasts with and without review. Same counts and costs as `62a1478`. Earlier token and cache comparisons remain bounded by their inputs. |
| AC-033 | Supported on macOS within G-3. Tester passed 716 tests, 124 doctests with one skip and 19 wheel checks per version on 3.13.9 and 3.14.10. Static checks, 108 packaged files and installed dependencies cover the same source. |
| AC-034 | Supported as historical evidence only. I checked the record at `24617c7` for the five approved Opus 5.5 runs in three folders. Page coverage, errors, review choices and costs belong to those inputs and prompts. |
| AC-035 | Pending Documenter on frame 1. Reconcile the three quotations and the page requirement with the corrected program. See limits below. |

### Decision at `42996ec`

**No material findings.** The two defects had distinct causes. The
instructions could lead to a rejected correction. Separately, a valid
answer could hide a lost checkbox after merging. Both fixes hold on
the affected paths.

I matched the active request and frame to the plan approvals
`f65bab457461607c` for DEV-092 through DEV-095 and `132d2a933388129c`
for the one-file DEV-016 exception. The final wording and support
logic at `62a1478` supersede the interim results on `d026e97` and
`ff701db`. The plan is COMPLETE with all 95 steps DONE, STEPWISE,
locked `tony`, AFTER_IMPLEMENTATION and no increment. Tester completed
the suspended assignment with REVERIFY, FULL, target NONE, including
the approved four extra scenarios. The new test is now committed in
`42996ec`. Both gates cover the current contents. Neither role cites a
project reference. Reviewer style `.standards/user-styles/reviewer/tony.md`
has SHA-256 prefix `ae344ccc131a64d2`.

The catalogue reconciliation at `1596c93` still holds. I compared
**Primary assignments** with **Corrective batches and catalogue
entries** again. The 77 primary cases and I-12 match, including the
single assignment for the caption case. The other controls, duplicates
and exclusions retain their prior dispositions. No AC changed or
retired. F-001 through F-044 remain resolved.

#### What can be asked, accepted and credited

Paths below are relative to `src/pydelity/` unless stated otherwise.

- **DEV-092 through DEV-094.** `surveying/prompts.py:72` permits an
  empty field. `extracting/prompts.py:158–178,234–261,573–584` separates
  independent controls, blank signing spaces, completed signatures and
  printed titles. Units stay with prompts through `projecting/prompts.py:186`
  unless the schema separates them. Alignment across columns supplies
  the row boundary. A line break within a cell does not. Spans, crossing
  fragments, option marks and cell-linked figures retain their rules.
  A section heading stays outside even a single-item section's figure
  or table. Captions name their subject. Internal panel titles, axes
  and legends belong to the transcription. The image still decides
  when a hint disagrees and `description_language` is still required.
  I checked both review and production messages, whole and split survey
  instructions and the page checkers. Tester's three-provider example
  also follows the selected representation through later requests.
- **DEV-095, T-6 and O-15.** The old instruction could require the
  reviewer to attach a separate list marker, a letter or part of a
  numeric expression to a boolean. One invalid source could disqualify
  an otherwise useful correction. `projecting/prompts.py:106–128,256`
  now directs both agents to the owning object, relative pointer,
  visible leaf, exact eligible mark and occurrence, including false.
  A structured field uses `checked`. The review explicitly covers
  source links. Compare `projecting/support.py:392–453,932–950`.
  The second plus in `1 + 2 Yes + No` is occurrence 1 even though
  occurrence 0 belongs to the number. A combining stroke belongs to
  its symbol. A separate marker is outside the searched text. Omitting
  a link can leave a gap without rejecting the answer. Tester's 15
  spellings, initial answers and corrections and my qualification
  checks support the correction. See O-16 below.
- **DEV-016.** Removing an explicitly linked value from the candidates
  left its source available to the remaining boolean. The same error
  arose with a copy, quote or matching literal. By the time the first
  value lost a conflict the second already had credit. In
  `projecting/support.py:1025–1066,1202–1211,1271–1288,1468–1528`
  the original record now reserves those sources before inferring
  support. A single eligible boolean still needs a unique matching
  source. Resolution follows the actual leaves of a quote, the nearest
  record and the literal match regardless of property order. A printed
  symbol and a structured state in one place are distinct. A printed
  mark can be inferred for a boolean only when it is the sole component
  and there is no structured state. Mixed marks still need precise
  links. This explains why reserving a printed leaf suffices here.
- **Retention and reuse.** `projecting/validators.py:2479` and
  `projecting/projection.py:1065` turn inference off. It cannot add a
  retry. `projecting/merging.py:2176` runs it per window before `_read`.
  Combination, `_with_support` and emission carry surviving contributors
  to their final pointers. `projecting/projection.py:389,496` rebuilds
  both files and compares them on inspection. Developer's interrupted
  pairs, corrections and three-window merges exercise this boundary.
  I checked it against the conflict example and the field, row, array,
  escaped pointer and occurrence cases below. These also exercise the
  distinctions behind F-003, F-027–F-029, F-031 and F-041.
- **Test sensitivity.** `tests/pydelity/projecting/test_projection.py:1265`
  uses two sections with conflicting Blue values and a surviving
  false Red. It asserts the loaded values, sole credited pointer and
  source, gap on page two and conflict issue. It would detect a false
  credit even if the accepted values were unchanged. All four rows
  passed here. Tester reports all four failed before the correction,
  and five of seven injected faults were caught. The other two remove
  valid credit. Tester's 27,000 generated documents caught those as
  well. My separate positive controls check that a quoted label leaves
  the other cell or the field's state available. The copy case and
  both orders are also in the saved example. Tester's 30 conflicts
  check issues and HTML beyond the permanent assertions.

#### Current acceptance and technical criteria

I compared the design's **Technical Acceptance Criteria**, **Support
and coverage** and **Offline cases for saved answers** with the current
plan, tests and verification. This table updates **Decision at
`1596c93`** and **Previous assessment at `64167c2`**. I retain earlier
controls where the contract, processing, inputs and dependencies they
exercise are unchanged. Scripted readings establish what survives once
supplied. Old prompts do not establish how a model follows new wording.

| Criteria | Evidence and disposition |
| --- | --- |
| AC-001, AC-002 | Supported. The nine Auditor traces, tradeoffs, costs, disclosure and alternatives stand. The two older private runs show variable readings. The merge conflict is independently reproducible. No new dependency. |
| AC-003, AC-004, AC-005 | Supported. Batches 1–4 and the entry, visibility and saved-result checks protect denial, PDF identity, off notices and hidden hints. The change to field instructions adds no source of hidden states. See the retained tests below. |
| AC-006, AC-007 | Supported within earlier authorization. The paired index 0 views, placement, downstream citations and inseparable-content checks still apply to the same evidence generation and delivery paths. |
| AC-008, AC-009 | Supported. Unchanged clean and marked views, verification switch, overlap, rotation, invalid references and image accounting. Suite, batch 15 and prior indexes 2 and 7. |
| AC-010, AC-011 | Supported. Grid, crossing, order, quote and join controls in batches 7–8. The index 1 reading survives once in row 12 beside both states. The new row rule preserves multiline cells. |
| AC-012, AC-013 | Supported. Panel text is separate from the cell association. Index 59's 12 picture links, joins, span, cut, exclusion and endpoint controls retain the same mapping and validation. |
| AC-014, AC-015 | Supported. Heading omissions and box ancestry remain independent. Indexes 55–56, window and reload checks retain the reason, outer table holder, child heading path and fills. |
| AC-016, AC-017 | Supported within O-14. Five field types and both photo signatures can reach proposal, mapping, projection and reviews. The supplied schema, edits, printed evidence, keys, numeric identity, ordering and collisions retain batches 10 and 17's protections. |
| AC-018, AC-019, AC-020, AC-021 | Supported within O-4 and O-16. The 17 states and 60 description-only figures, removal, numeric scale, split ranges and blank-cell controls still apply. The changes above preserve independent support for surviving positions. Gaps, exclusions, conflicts, loaded results, issues and HTML agree in the exercised cases. |
| AC-022, AC-023 | Supported offline. Same floors and lock. Tester compared 3,983 requests from 437 tests before adding the new rows. The three providers saw changes confined to instructions and their repetitions. Overrides, Astra, cache, stream, fallback and answer forms retain the earlier seven-step checks. |
| AC-024, AC-025, AC-026 | Supported within O-9 and O-12. Requested and returned model rates, tiers, zero, unknowns, interruptions and ledger handling are unchanged. The independent 14-row calculation still gives USD 2.189201. |
| AC-027 | Supported within O-11. Survey scheduling and pricing rules are unchanged. Survey text and forecast amounts did change. Budget and context-window tests retain F-044's split, replacement and reservation controls. No extra stage or retry. |
| AC-028 | Supported. Same between-call identity, trusted folder, interruption, moved run, edit and stale proof checks. Local coverage changes can rebuild from intact answers for free. Actual prompt changes can invalidate paid work even with unchanged versions. See Limits. |
| AC-029, AC-030 | Supported within Q-1. Hint differences, strict exhaustion, repeated decisions and unusable reviews keep distinct outcomes. Earlier retention, numeric, variant, style, join and caption controls plus T-6 and the new merge checks cover changed decisions. |
| AC-031 | Supported. PDF-only input and no new provider, document, language or direction rule. No changes to interfaces, schemas, versions or version comments. No legacy path added. |
| AC-032 | Supported offline. Tester's eight four-document forecasts retain request counts with review off and on. The wording adds at most USD 0.0088 per document in those estimates. The earlier token and cache comparisons retain their original settings. |
| AC-033 | Supported on macOS within G-3. The two-version suite, doctests, CLI, sync and async API, static checks, package and installed wheel evidence cover this change. |
| AC-034 | Supported for the five approved Opus 5.5 runs across three folders at `24617c7`. The recorded pages, review choices, open errors and costs remain comparable. No new live run authorized. |
| AC-035 | Pending Documenter. See **Limits at `42996ec`** for the required outputs and checks. |

### Decision at `1596c93`

**No material findings.** DEV-086 through DEV-090 preserve the behavior
I checked. DEV-091 fixes O-10 in the generator. The reference page on
disk still needs regeneration under AC-035.

The plan records the approved revision at `523403d` and separate
authorizations for the six steps. I matched `25a93d3`, `cc5f3f6`,
`6639398`, `93b609c`, `2e4b680` and `b34167f` to those steps.
Developer's recheck at `1d5432b` left all 91 steps DONE, COMPLETE,
STEPWISE, locked `tony`, AFTER_IMPLEMENTATION, no increment. Tester
returned COMPLETE, REVERIFY, FULL, target NONE. The source is unchanged
since that recheck. Four additional tests explain the increase from
707 to 711. Both full gates passed for this work.

I read the decisions and both historical issue reports and compared
the plan's **Primary assignments** with Tester's **Entries** column
across all 18 batches. Each catalogue lists the same 86 items. The
50 cases under F-012 through F-043 and the 27 requested additions
appear once each. The note on I-60 in the results column and the
continuation of F-034 in batch 15 add no cases. F-001 through F-011
and I-12 remain controls. I-11 and I-51 are duplicates. The prior
dispositions of I-06, I-24, I-46, I-49, I-50, I-54 and the smaller
observations stand. I applied the later decision on stable files to
I-14 and the PDF checks. The selected folder is trusted. Observable
changes between calls must still be detected. F-001 through F-044
all remain RESOLVED.

#### What each caller must preserve

The main risk in sharing these functions is losing information that
only the caller has. I checked the old branches against the new calls,
then followed the results into dispatch, saving, inspection and reuse.
Source paths below are relative to `src/pydelity/` and test paths to
`tests/pydelity/`.

- **DEV-086.** `proposing/llm.py:82,186` uses `_schema_messages` in
  request reconstruction and all four sending paths. An empty schema
  still selects mapping. An empty submission still selects review.
  The evidence precedes the submission and ordered failures. User
  instructions occur once. The cache marker, answer types, canonical
  schema, attachment and independent PDF fallback choices still reach
  their respective request identities. Selection in
  `proposing/domain_schema.py` still checks the actual submission and
  review proof. The producer and verifier keep distinct checks.
  `proposing/test_domain_schema.py:1921` checks instructions and order.
  Tester's 24 combinations and 837 matching requests, Developer's
  edited-schema and retry comparisons and my mixed-form check cover
  the transport and reuse behavior beyond that assertion.
- **DEV-087.** All ten calls to `assembling/schemas.py:161` preserve an
  absent review and a typed `RejectedCorrection`. Ordinary summaries
  take attempts, correction status and failures from the verification,
  pass and problems from its verdict. I checked that `_without_texts`
  still filters records for retained wording and `report/html.py:282`
  counts individual chain windows, including unreviewed windows in the
  total. `projecting/test_projection.py:2286` checks the loaded reason,
  location, problem and three attempts after a nonfinite correction.
  The neighboring retention test and Developer's overflow comparison
  check the original value. Tester's 9,000 summary comparisons and the
  five-window control cover callers outside projection.
- **DEV-088.** `pipeline/current.py:2425,3840` admits a private survey
  through the same indexed location, ownership, content hash, strict
  decoding, dependency and request-history checks. Inspection excludes
  suspended files. The cached schema and projection decoder stays
  confined to those paths. A survey always needs a matching PDF
  digest. The window and text-only exceptions do not apply. Pages
  also need matching permission. A neutral survey can survive a
  permission change. Missing proofs keep their positions. Reading a
  candidate alone cannot publish it. `surveying/survey.py` still
  replays ranges against current facts and actual requests. I compared
  the rejection paths and checked changed identity, suspension and
  permission independently of Tester's 296 reader comparisons.
- **DEV-089.** `assembling/wording.py:408` maps a failure by submitted
  ID and then by the retained text key. Missing and foreign IDs stay
  on the batch. Unused texts are skipped. `_apply_plain` and `_records`
  still determine the first holder and the step. The first piece,
  pages, reason, details, 60-character snippet and check order survive.
  Simplified translations keep the translation label. Verifier issues
  remain separate. Both stale helper descriptions are gone.
  `assembling/test_assembly.py:798` checks a foreign ID alongside a
  retained text. Tester's 6,000 batches against independent rules and
  Developer's shared and replaced texts cover first use and omission.
- **DEV-090.** `assembling/replay.py:777` reads the requested kind
  lazily in sorted filename order. Quiet mode bypasses damage warnings.
  Both callers still require the prompt version and schema major
  version. Chains validate cuts before indexing parts. Outlines keep
  the last eligible file per fingerprint. Each preserves gaps in the
  review history. `assembling/test_reruns.py:188` changes effort, so
  the two malformed files yield one warning each and the new answers
  have different destinations. I also tried the original destination
  below. The 21-file comparison and window controls cover incompatible
  versions, invalid bounds, duplicate keys and partial reuse.
- **DEV-091.** `scripts/generate_reference_docs.py:140,595` resolves
  each model before walking its fields. Rebuilding only the root would
  miss the later type in `extracting/schemas.py:840`. The existing
  traversal visits each model once per page. The two answer forms now have
  separate links and a field restricted to null has a JSON type name.
  Resolution occurs while assembling the pages, before the write
  loop. The failure and recursive-type controls below check that
  boundary. This changes generated reference content only.

#### Acceptance at this revision

No AC was added or retired. I compared the design's **Technical
Acceptance Criteria** and **Offline cases for saved answers** with
the assessment at `64167c2`, the correction at `dac60c2` and the
current evidence. The table updates those records. The earlier
examples remain applicable where the original source inputs,
contract, processing rules, dependencies and execution conditions
still match. For changed paths I also used the caller checks above,
the guarded suite and the independent comparisons below.

| Criteria | Evidence and disposition |
| --- | --- |
| AC-001, AC-002 | Supported. The nine traces in context, design alternatives, disclosure, cost and dependency analysis still agree with the request. No postponed prerequisite emerged. |
| AC-003, AC-004, AC-005 | Supported. Permission and saved results, batches 1–4, visibility and entry-point tests. Explicit denial, PDF mismatch, default notices, disclosure controls and separate page histories hold. |
| AC-006, AC-007 | Supported within the prior authorized evidence under Limits. The paired index 0 views, placement, failure handling and delivery paths retain their original scope. |
| AC-008, AC-009 | Supported. The verifier's clean and marked views, rotation, overlap, invalid references and image counting are unchanged. Suite and prior indexes 2 and 7. |
| AC-010, AC-011 | Supported. Grid and join checks, batches 7–8 and index 1 replay preserve a single crossing answer, both states and source positions. |
| AC-012, AC-013, AC-014, AC-015, AC-016 | Supported. The evidence pack, ancestry and window checks retain 12 picture associations, omitted heading and parent paths in IMNCI, the five field types and both signatures in the photo example. DEV-086 preserves the pack in both request families. |
| AC-017 | Supported. Proposal ownership, edits, mapping and reviewer identity survive separate transport choices. Strict schema reading, key resolution, ordering and merge rules stand. Batches 10, 13 and 17. |
| AC-018, AC-019, AC-020, AC-021 | Supported within O-4. The number, conflict, quote and removal controls still apply to the same support calculation. They distinguish 17 states, 60 description-only pictures, lost links and missing ranges. Loaded results and HTML keep the review evidence. |
| AC-022, AC-023, AC-024 | Supported offline. Same dependency floors, lock, seven-step provider rotations, Astra tier, requested and returned model pricing. The current comparisons include overrides, caching, fallback and review. |
| AC-025, AC-026 | Supported within O-9 and O-12. Unchanged ledger, intent, interruption and pricing paths. The 14 historical Astra rows still reconcile to USD 2.189201. My refusal and resume check reconciled each new response. |
| AC-027 | Supported within O-11. Job prices, conditional growth, retries, concurrency and reservations retain the F-044 spending checks. The guarded suite covers replacement ranges. A missing review adds only its own pending work. |
| AC-028 | Supported. Folder moves, edits, interrupted writes, partial results, matching restores and paired publication retain the earlier controls. Tester's 470 damaged-file or missing-proof cases and my combined case check the changed readers. See O-13. |
| AC-029, AC-030 | Supported within Q-1. The strict-failure, exhaustion, correction, hint and local reconstruction rules are unchanged. The saved-answer controls and batches 6–8, 11 and 16 cover retained originals, joins, styles, variants and warnings. |
| AC-031 | Supported. PDF-only input, language and provider independence, interfaces, saved formats, version values and comments stand. No compatibility shim or migration. |
| AC-032 | Supported offline. The eight current forecasts with French translation agree across the two revisions. The earlier four-document replays and cost comparison retain their own settings. Forecasts do not establish cache hits or charges. |
| AC-033 | Supported on macOS. The current two-version suite, CLI and Python checks, types, lint, doctests, builds and wheel evidence are sufficient within G-3. |
| AC-034 | Supported for the five approved Opus 5.5 runs across three folders at `24617c7`. The report still connects source pages, reviews, unresolved issues and spend. No fresh live comparison. |
| AC-035 | Pending Documenter. See Limits for the required guides, examples, reference and checks. |

Tester compared 696 tests with fixed IDs and time on both sources.
All 3,897 requests agreed. Of 8,751 files, differences concerned five
tests with varying PDF IDs or times that also varied on the baseline.
This is strong evidence for unchanged requests. The simultaneous
loss of three reviews tests a different failure mode across steps.
Nine of Tester's 20 injected faults were detected only by separate
comparisons, including PDF and permission mismatches, old versions,
bounds, absent proof, text attribution and report counts. Those rules
were checked directly in this pass. The permanent suite alone would
miss those regressions. I found no material gap in this gate.

### Decision at `dac60c2`

**F-044 is resolved. No material findings remain.** The survey can
finish at the corrected limit. It rejects the same work one millionth
of a dollar below that limit without changing the ledger. Cutting a
review alone keeps the other reviews. The next unchanged call is free.

The plan records approval of the revision and of DEV-083, DEV-084 and
DEV-085 in turn. All 85 steps are DONE. Developer returned COMPLETE,
STEPWISE, locked `tony`, AFTER_IMPLEMENTATION, no increment. Tester
returned COMPLETE, REVERIFY, FULL, target NONE. I checked their inputs,
scenario boundaries and evidence separately. The new checks below
supersede the survey result at `484b6fd`. The earlier decision tables
are history, including the open status there. No acceptance ID or
design criterion changed. I read the decisions, the issue catalogue
and its validation in full. Both issue reports describe the same 86
entries. The 18 batches account once each for the 50 cases
under F-012 through F-043 and the 27 requested additions. F-034 keeps
one disposition across batches 7 and 15. I-12 and F-001 through F-011
remain controls. I-11 and I-51 remain duplicates. The exclusions and
stable-file decisions in the earlier reconciliation still apply.

The following table updates the detailed technical assessment at
`64167c2` and the maintenance checks at `484b6fd`. I retained evidence
where the contract, inputs, code path, dependencies and conditions of
execution still match. The suite here means the 707 guarded tests.
Risk numbers refer to Tester's **Three regression-risk areas**, with
the survey part of risk 1 replaced by the current spending checks.

| Criterion | Design and current evidence | Disposition |
| --- | --- | --- |
| AC-001, AC-002 | From source to request, Alternatives and Risks. The nine traces, rejected options and user decisions still agree with context and scope. No new interpretation or dependency on postponed work. | Supported |
| AC-003, AC-004, AC-005 | Permission and saved results. No change to digest checks, refusal, default notice, hints, reports or protected paths. I checked that consent for a range cannot change permission to recover content. Suite and batches 1 and 4. | Supported |
| AC-006, AC-007 | Page evidence and paint replay. The ten prior fixture cases and authorized index 0 observation remain applicable for the reasons under Limits. | Supported within that evidence |
| AC-008, AC-009 | Verifier views and separate image pricing. Unchanged drawing and rotation, actual image counts at reservation, unequal page prices in the suite. | Supported |
| AC-010, AC-011 | Crossing readings, joins and quote positions. Batches 7–8 and the earlier index 1 replay still exercise the same text, order, cell links and independent marks. | Supported |
| AC-012, AC-013, AC-014, AC-015, AC-016 | Shared evidence, ancestry and window ownership. Risk 3, suite, earlier IMNCI and signature replays. The same packs carry independent picture citations, heading omissions, physical parents and typed fields. | Supported |
| AC-017 | Edited schema authority and publication. Checked separate proposal and mapping decisions, exact reviewer inputs, saved proof and validation with risk 3 and rerun tests. | Supported |
| AC-017, AC-018, AC-019, AC-020, AC-021 | Projection input, record identity and final support. Decoding, merge, residual numbers and links unchanged. The earlier removals expose the missing state and both pictures. Suite and batches 9, 10, 17 and 18. | Supported within O-4 |
| AC-022, AC-023, AC-024 | Provider and price contracts. Same floors, lock, seven-step rotations, requested and returned model pricing and tier checks. Three-provider diagnostics and package checks exercise current survey dispatch. | Supported offline |
| AC-025, AC-026 | Root accounting. Ledger, stop and reload checks, uncertain costs after interruption. Same 14 Astra rows and unchanged pricing support the independent USD 2.189201 comparison. | Supported within O-9 and O-12 |
| AC-027 | Planning and spending, What confirmation covers. Verified job prices, conditional counts, scope, retries, holds, removal of displaced reviews, retained siblings and repricing. See spending checks and F-044. | Supported within O-11 |
| AC-028 | Measure and survey, reuse and publication. Refusal preserves earlier work. Matching ranges are free, changed instructions refresh, corrections change dependent inputs, completion survives reload. Tester's 192 interruptions add to the earlier between-call and folder checks. | Supported within O-12 |
| AC-029, AC-030 | Decisions and corrections. Risks 2 and 3, strict and advisory checks, saved-answer selection, wording and join cases. Original, correction, order, sources, styles, fills and variants keep their distinct roles. | Supported within Q-1 |
| AC-031 | Same PDF-only input, public calls, formats, versions and version comments. The survey correction changes internal planning and dispatch. No new alias, migration or compatibility reader. | Supported |
| AC-032 | Eight initial forecasts on the four named documents, review off and on, agree with the earlier comparison. Earlier replayed examples and saved usage remain distinct from new forecasts during execution. | Supported offline |
| AC-033 | CLI and Python tests, both supported Python versions, lint, types, 124 passed doctests and one skip per version, offline lock, package and 19 wheel checks per version. See G-3. | Supported on macOS |
| AC-034 | Approved Opus 5.5 comparisons at `24617c7` and unchanged inspection and report paths. All five earlier runs remain evidence for the settings, issues, pages and spend they recorded. | Supported for those runs only |
| AC-035 | Guides, examples and reference. See the required checks under Limits. | Pending Documenter |

### Previous decision at `484b6fd`

**Blocked on F-044.** When a saved survey needs a new answer and the
provider asks for smaller ranges, the spending check can count reviews
that have been replaced. I reproduced the same failure at `64167c2`.
The comparison supports preservation of behavior in this case. It also
shows why matching the baseline alone cannot clear the spending criterion.

I checked the approval and results for all three new steps, dependencies,
the 85 completed entries and the full Tester return against this checkout.
Developer's plan is COMPLETE, STEPWISE, locked to `tony`,
AFTER_IMPLEMENTATION with no increment. Tester returned COMPLETE, REVERIFY,
FULL, target NONE. The later test changes no implementation or dependency.
The existing 18-batch reconciliation and its 77 primary assignments still
apply, including the duplicate and resolved controls and the exclusions
for changes during a call. I used the catalogue and its independent
validation as history. The later stable-file decisions and the current
scope and design govern.

The rows below update the detailed assessment at `64167c2`. Keep its
separate technical criteria and supporting examples where the same
contract, evidence paths and dependency versions still apply. No
acceptance ID was added or retired. Risk numbers refer to Tester's
**Three regression-risk areas**. Checks here are my own unless attributed.

| Criterion | Evidence and reason | Current disposition |
| --- | --- | --- |
| AC-001, AC-002 | From source to request, Alternatives, Risks and Follow-up. The nine traces and choices still apply. The changes move pricing, grouping and proof checks without changing interpretation or adding a Postponed dependency. | Supported |
| AC-003, AC-004, AC-005 | Permission and saved results. The CLI, API, mode selection, visibility filters, diagnostic and report boundaries are unchanged. Reviewed the planner and dispatch paths for any new way to authorize or expose evidence. Suite, Tester batches 1 and 4 and the prior AB controls apply. | Supported |
| AC-006, AC-007 | What reaches a page request. Supplement generation, delivery and failure handling are unchanged. Retain the earlier approved comparison and Tester's ten separately authorized fixture cases. | Supported within that evidence |
| AC-008, AC-009 | Page verifier views, context and image cost. Existing overlay and request tests still exercise separate roles. Extraction attaches the actual page to its price. The guard still sizes the actual images. | Supported |
| AC-010, AC-011 | A reading that crosses cells. No change to grid, joined readings, source references or quote placement. Suite, batches 7 and 8 and the replay of `handwritten` at index 1 still apply. | Supported |
| AC-012, AC-013, AC-014, AC-015, AC-016 | Shared evidence, ancestry and window ownership. Traced outline selection into the same packs, omissions, figure edges, parents and field evidence. Suite, risk 3 and prior IMNCI and signature replays use the same payloads and validators. | Supported |
| AC-017 | Protect edits and publish atomically. Proposal and mapping retain separate typed sources, local checks and publication. Risk 3, schema reruns, fresh and saved reviews and F-001, F-005, F-006 and F-014 cover edits, interruptions and ownership. | Supported |
| AC-017, AC-018, AC-019, AC-020, AC-021 | Lossless projection input, record identity, numeric citations and final support. Projection adds pricing identity. Decoding, merge, source ranges, exclusion, gaps and conflict links are unchanged. Suite and prior removal controls remain applicable. | Supported |
| AC-022, AC-023, AC-024 | Providers and prices. Unchanged dependency lock, model choice, pricing tables and request builders. Compared request size and dispatch identities across seven steps, fallbacks and reviewers with the provider rotations and risk 1. | Supported offline |
| AC-025, AC-026 | Root accounting and interrupted requests. Receipts and prior history remain separate from forecast updates. Survey controls, suite, Tester stops and unchanged pricing support the earlier 14-row USD 2.189201 recalculation. | Supported within O-9 |
| AC-027 | Planning and spending, What confirmation covers. Distinct known prices, conditional counts, retries, reservations and ordinary review reuse are supported by risk 1, the new page test and inspection. | Supported for those paths |
| AC-027, AC-028 | Plan a fresh invocation before use, Measure and survey. Both revisions inflated the revised plan after the original and its clipped reviews were replaced. A second call under the same limit failed again. | **F-044 open** |
| AC-028 | Reuse and publication, folder boundary and file checks. Traced changed evidence, prior decisions, revalidation and binding before use. Risks 2 and 3, the restart tests and Tester's 239 interruptions support the remaining selection and publication paths. | Supported |
| AC-029, AC-030 | Decisions and corrections. Checked strict exclusions, whole corrections, omitted values, null copies, mixed languages, style and warning retention, review form and origin. Suite, risks 2 and 3, selection check below and earlier join controls. | Supported with Q-1 |
| AC-031 | Public interfaces, stored formats, versions, language choices, existing folder contract and dependencies. No migration or legacy reader added. The three paths retain their stage-specific inputs. | Supported |
| AC-032 | Tester's eight estimates with and without review on the four named documents match the baseline. These cover the same starting forecasts and leave the new mid-run case to F-044. | Supported offline |
| AC-033 | Suite, CLI and API, Tester's lint, types, doctests, package and wheel checks. See G-3 for Windows. | Supported on the exercised platforms |
| AC-034 | The five approved Opus 5.5 runs and E remain evidence of their recorded results, settings, costs and unresolved issues. No new model observations. | Historical evidence only |
| AC-035 | Guides, examples and reference require checked documentation after this gate. | Pending Documenter |

### Previous assessment at `64167c2`

**No material findings remain.** The changed implementation satisfies
the implementation gate. The current documentation dependency is AC-035.
The findings retain the original triggers below their current dispositions.
Earlier assessments and counts describe the versions named there.

I checked the active request against the scope, the design's Acceptance
Coverage, Technical Acceptance Criteria and Evidence to reassess, the
Auditor traces, Developer's approved revision and Tester's full return.
The eleven reopened steps ended with DEV-018. The plan is COMPLETE,
STEPWISE, locked to `tony`, AFTER_IMPLEMENTATION, increment NONE. Tester
reports COMPLETE, REVERIFY, FULL, target NONE. Both concern this source.
There are no new or retired acceptance IDs. The reviewed boundary includes
the changes since the prior assessment and the earlier work on all nine
Open issues. The scope and design still agree under the later decisions
about strict failures and stable files.

The matrix uses the design section names, code under `src/pydelity/`
and the corresponding AC and batch rows in the current verification
report. DEV numbers refer to Developer self-checks. Lettered checks,
Numbers, Selection and Merge refer to my diagnostics below. Supported
means sufficient for this stage within the stated limits.

| Condition | Evidence and independent assessment | Disposition |
| --- | --- | --- |
| AC-001 | From source to request, context and E. Traced all nine losses to page evidence, geometry, reading order, relationship or field serialization, final support or price lookup. The saved figures already had cell IDs. The earlier schema choice and the later omission of links are distinct. | Supported |
| AC-002 | Alternatives and Risks and Follow-up. Compared paired and marked views, grid plus fragments, shared context, link ownership, source positions, upstream pricing and separate request records with their disclosure, token, cache, storage and refresh costs. No necessary Postponed dependency. | Supported |
| AC-003 | Permission and saved results, config resolution, API, CLI and Tester batches 3–4. Default off, explicit PDF grant, short options, direct veto and digest rejection agree across sync and async calls. Consent to spend cannot grant disclosure. T-2 cuts open independent readers on the selected bytes. | Supported |
| AC-004 | CLI and HTML tests, AE and retry logging. Startup and report state intentional recovery is off. The warning promises no redaction detection. Retry decisions no longer echo evidence. | Supported |
| AC-005 | What reaches a page request, visibility tests, AB and F-004. Checked attributable paint, crop, absent appearance, both page prompts and explicit denial on repeat. Unknown is preserved for an obscured state. | Supported |
| AC-005 | Permission and saved results and folder boundary. Binding, dependencies, schema selection and image checks separate ordinary and authorized results and edits. Tester checked the opposing-mode repeat. Root spend still counts both modes. The original PDF can still be uploaded. | Supported |
| AC-006 | Authorized view and paired request tests. Tester's authorized comparison on 2026-12-27 matched index 0 supplement `babe28c7ff81` to the approved run. Verification at `24617c7` records legibility of all six numbers and email characters and 14 whole-cell strings. E confirms the historical identities. | Supported by bounded authorized evidence |
| AC-007 | Replay, worker, page planning, six fixture cases and DEV-008. Placement, turns, clip, annotations, missing paint, failed isolation and changed evidence have distinct outcomes. See F-019 on repeated failure. | Supported |
| AC-008 | Page verifier overlays, extraction tests and prior saved comparison at indexes 2 and 7. Checked clean image, item and container sheets and proposal legend. The observed heading and table errors were visible and corrected. | Supported |
| AC-009 | Overlay and extraction tests, malformed and shared references, quarter turns, overlaps, sheet dimensions, disabled verifier and image estimates. Invalid geometry is diagnosable. No sheet cost with review off. | Supported |
| AC-010 | A reading that crosses cells, readings tests, grid validation and AG. Recurring cells are legal. Missing text, overlap, one-cell readings, interior holes and invalid spans cannot replace the source grid. | Supported |
| AC-011 | Joined readings, quote test, E and Tester replay. Row 12 identifies the earlier example. The approved output's row 13 maps to the same page 1 item `p0001-002`, row 7, cells 1,2,1,2,2. One ordered answer excludes the option and keeps both states. | Supported by source identity |
| AC-012 | Shared evidence, proposal, mapping, projection and reviews. E and replay agree on 2,3,3,2,2 figures at index 59 and 12 independent associations. AG restores a new edge on a repeated label. | Supported |
| AC-013 | Window ownership and citations, placement and chain validators, tight window and exclusion tests. Checked coordinate types, physical overlap, covered pages, spans, conflict, unseen endpoints and explicit exclusion. Merge distinguishes blank reasons. | Supported |
| AC-014 | Shared evidence, omission and section placement, replay of `u-p0056-001`. Its reason survives. Printed heading text can still title a block. Its role alone cannot create a section. | Supported |
| AC-015 | Physical ancestry after a join, AO and replay at indexes 55–56. Table `u-p0056-002` has box `c-p0055-c01` and section via `u-p0055-017` in `c-p0055-c03`. Conflicting local parents retain their paths through reload. | Supported |
| AC-016 | Shared evidence, identical printed checkbox and radio test, AK, option and signature checks. Five types, values, states and options survive the relevant requests. Both signatures on index 6 survive without widgets. | Supported |
| AC-017 | Protect edits and publish atomically, AC, AA, F-001, F-005, F-006 and batch 13. Explicit choice wins. Selection and inspection share strict UTF-8, unique names and canonical comparison. Ownership is needed to treat a different file as an edit. | Supported |
| AC-017 | Lossless projection input and Record identity and publication, AI, AM, Numbers and Merge. Printed values, context and metadata stay separate. Checked verbatim inheritance, branch fills, direct headings, key order, nested records and unique IDs. | Supported |
| AC-018 | Support and coverage, AE, Numbers, T-1 and state-removal replay. All 17 states on the three specified rows have direct support. Removing one exposes it. Blank values and unrelated booleans cannot claim printed numbers. | Supported |
| AC-019 | Component inventory, state and picture replay. The 60 description-only figures among 76 cited pictures have independent support. Removing two exposes both. A missing field state or edge has its own obligation. Empty cells have none. | Supported |
| AC-020 | Numeric citations, positions, AE, Numbers and Merge. Parent overlap cannot reorder a quote. Partial marks, signs, changed scale, cuts of 1010, distinct amounts, exclusions and missing placement stay visible. | Supported |
| AC-021 | Final support, coverage sections, conflict sources, AK, Merge, load and HTML tests. A discarded alternative keeps its own explanation and earns no final credit. Coverage diagnostics never initiate retries. | Supported |
| AC-022 | Providers and prices, dependency declarations, lock, installed distributions and Tester's offline lock check. Both requested floors resolve exactly. Profiles and default prices remain upstream. | Supported |
| AC-023 | Provider factory, uploads, ledger model, projection decoder, all-step Astra test, DEV-018 rotations and Tester wheel checks. Examined step overrides, review evidence, upload and inline transport, output strictness, prompted fallback, streaming, effort and cache boundaries for Anthropic, OpenAI and Gemini. | Supported offline |
| AC-024 | Pricing tests and E. The whole-request tier changes at 272,001 input tokens. Count reads and writes once. Estimates use the requested model. Spend uses the returned model. Priced Astra rows carry the source without an unknown-price warning. | Supported |
| AC-025 | Root accounting and interrupted requests, AC, stream, retry, CLI and report tests. Checked explicit zero, unknown price, cumulative partial usage, intent, confirmation and incomplete history through budget and reload. | Supported |
| AC-026 | E and independent Tester calculation. All 14 historical rows agree by response, step and total under the short tier. Original unpriced ledger unchanged. | Supported |
| AC-027 | Planning and spending and What confirmation covers. AL3, AC, budget and context tests, DEV-031 and Tester's risk area 1. Conditional work is disclosed. Added jobs require scope and cap checks. Reservations include concurrent work. The CLI asks and Python requires explicit authority. | Supported |
| AC-028 | What a saved answer proves, Reuse and publication, Selection, Z, AA, AF and F-001 through F-011. Checked evidence before use, off/on changes, local rebuilding, failed saves, pause, refusal, cancellation, restoration, and the paired domain and coverage publication. | Supported |
| AC-028 | Output folder as the trust boundary and File checks and call boundaries. T-3 through T-5, AK and Tester crash and folder checks. Copies and identical restorations resume. Observable conflicts block unsafe use. Reads and receipts are shared within the call. Interrupted writes require proof of the intended or previous bytes. | Supported |
| AC-029 | Decisions and corrections, Selection, AE, Numbers and retry tests. Advisory hints, fresh strict failures, repeated decisions, exhausted checks, unusable replies and rejected corrections have distinct outcomes. Passing corrections and eligible originals survive independently. | Supported |
| AC-030 | Chain, caption, preceding heading, title, field, fill, language and wording paths. AF, AG, AJ, AK, AO, AI, AM and the variant controls. Retained content keeps sources, order, offsets, eligible whole-text variants and objections. | Supported with Q-1 below |
| AC-031 | Version declarations, dependency diff, provider and language cases. PDF-only input remains sufficient. Found no new legacy reader, migration or alias. Existing version values and comments stand. Superseded folders can require a fresh root. | Supported |
| AC-032 | E and Tester's four-document comparison with review off and on. Separate real saved usage from replayed choices and the eight estimates. Changes in cache-write pricing explain most of the increase. | Supported offline |
| AC-033 | Suite, API and CLI assertions, packaging and platform inspection. Tester ran both supported Python versions, lint, types, build and wheel checks. See G-3. | Supported with platform limit |
| AC-034 | Approved Opus 5.5 records at `24617c7`, E, report code, CLI and HTML tests and AK. Five approved runs across three folders support comparison of source, review settings, unresolved issues and spend on the approved versions. | Supported for those runs only |
| AC-035 | Guides, examples and reference. The present guidance needs the changes below. | Pending Documenter |

#### Reconciliation of the 18 batches

I compared each entry in the plan's Primary assignments with the Entries
column of Tester's Corrective batches table. They agree. Excluding I-12
as a control leaves 77 distinct entries, 50 covered by the 32 findings
and 27 additional cases. The two parts of F-034 have one disposition.
The previous eleven resolutions still hold. In particular Z, AA and AF
exercise cancellation, failed preparation and partial work, while Numbers
and the projection suite exercise the earlier F-003 over-credit case.

- Batches 1–11 and the findings in 12–16 are assessed individually below.
  I traced each common decision through its use on fresh, corrected and
  retained work. A passing validator alone would miss a bad retained
  answer. A successful resume alone would miss obsolete public data.
- Batch 12 also covers I-08, I-44, I-59 and I-72. Checked private
  producer and verifier evidence, pending writes, settlement, plan
  revision and actual chain and mapped window counts against DEV-029,
  DEV-031 and the current fault checks. A lost row and a lost answer
  have different remedies. A missing receipt cannot authorize further spending under a cap.
- Batch 13 includes I-14, I-45 and I-55. Checked canonical schema reads
  and aliases between calls, exact temporary names, destinations and
  digests, and preservation of unrelated files. The in-call part of I-14
  was superseded. The same boundary applies to F-013.
- Batches 14–15 include I-41, I-57, I-83, I-86, I-16, I-81 and I-61.
  Checked non-strict structured repeats, distinct state and picture
  furniture, option-only language, explicit cell separators, integer
  coordinates, disjoint boxes and page ownership including spanning
  sources. These checks preserve model discretion on uncertain joins.
- Batches 16–18 include I-47, I-48, I-68, I-27, I-29, I-53, I-58, I-78,
  I-85, I-34, I-35, I-67 and I-80. Checked raw and rejected output,
  required branches, key resolution, array sorting before identity,
  shared heading locality versus local order, source exclusions, malformed
  copies, repeated cuts and conflict pages. See Numbers and Merge.
- I-11 and I-51 remain duplicate controls. Preserve the agreed boundaries
  for I-24, I-46, I-49 and I-50. I-06 lacks a supported total-only final
  response, I-54 uses conflicting unsupported input, and L-01 through L-19
  and unrelated Postponed items do not establish new material defects.

### Historical assessment at `3bf3db2`

**Blocked at `3bf3db2`.** All 18 approved steps are DONE, and Developer
records COMPLETE, AFTER_IMPLEMENTATION and no active increment. DEV-003
was reopened and completed for F-011. Tester records COMPLETE, REVERIFY,
FULL and target NONE. These records and the checked-in test match the
assessed sources. The full return meets the review entry requirement.

The prior F-010 scenarios replaced the survey. The new test instead fails
before page prompts after reusing the survey. It checks the inspection
result, the specific requests on resume and equality with reload. Tester's
pre-fix and disabled-check controls and my Z and AA reruns support closing
F-011. AF also clears the partial break case. The checked settings changes
withhold invalid results and preserve matching work on normal resume.

I reconciled all 35 conditions against the same scope, design, decisions
and baseline. The previous request, geometry, reading, attribution and
provider comparisons still apply to their particular inputs. Dependencies,
fixtures, versions and the relevant serializers and computations match.
I rechecked the changed publication and selection code and its downstream
effects. The five approved runs in three folders had pauses off. They did
not exercise the interruption and source-replacement cases below.
The current suite and reruns supersede earlier counts and observations
for the same checks.

The matrix distinguishes passing controls from open failures. The new
findings narrow the earlier Developer and Tester claims. For example, the
visibility tests cover invisible text and missing appearances, but AB
uses one widget to cover another. Successful saved merges do not test all
source ranges. A normal ledger has no failed append. These are demonstrated
implementation defects. No change to the acceptance IDs, planned scope,
model authority or compatibility policy is needed.

The stricter filter kept zero of ten hints on `handwritten`. Tester's
last offline merge of 23 windows (16 `imnci_p60`, five `get_photo_p7`,
two `handwritten_ro`) retained values, objects, strings, conflicts and
coverage sections. Support counts changed from 8,190 to 8,122, 264 to
264 and 692 to 684 respectively. Removed record ranges already had
quote or copy support. These supersede the original counts for these
inputs. The older Astra run supplies historical usage evidence.

The middle column refers to the named design sections, source and
Tester's AC entries and execution evidence unless identified as Developer
self-checks (DEV) or my checks below. “Supported” applies to the indicated
criterion and evidence, subject to the limits below.

| Condition | Design and assessed evidence | Disposition |
| --- | --- | --- |
| AC-001 | From source to request, all nine Open entries, Auditor traces and four baseline identities (E) | Supported. Traced the missing views, relationships, context, support and rates to the first affected request or computation. The layout and quote examples separate model choices from deterministic omissions. |
| AC-002 | Alternatives, Risks and follow-up, plan decisions and approved names | Supported. Paired views, fragment ranges, shared evidence, attribution and upstream prices address distinct losses. Alternatives account for disclosure, tokens, reuse and regressions. No Postponed dependency or new private fixture needed. |
| AC-003 | Permission and saved results, CLI, configuration, sync and async entry points, `current.bind`, CLI and API tests | Controls passed. Defaults, short forms, digest checks, explicit denial and the separate spend decision agree. A grant for another PDF is rejected. **Open.** F-013 leaves replacement during the run open. |
| AC-004 | Same section, ordinary run notice, log and report assertions in `test_cli.py` | Controls passed. The notice covers intentional concealment without identifying values, detecting redactions or promising sanitization. **Open.** F-018 concerns verbose diagnostics outside that notice. |
| AC-005 | Same section, directory selection, index and asset checks, API recovery isolation | Supported for cross-mode reuse and guarded reads. Recovered answers and edits stay separate from ordinary results. Both modes count root spend. **Open.** F-013 and F-018 affect other disclosure paths. |
| AC-005 | What reaches a page request, visibility, facts, prompt and correction paths, D, visibility and refresh tests | **F-012 open.** A covered checkbox state reaches both prompts in AB. F-004 remains resolved for the invisible digit case. |
| AC-006 | Authorized view, extraction content ordering and supplement hash tests, Tester's authorized index 0 comparison and saved run E | Supported. Both agents received the paired evidence. Tester confirmed six numbers and email characters were legible and 14 cited strings survived. I checked the indexed files without viewing private contacts. |
| AC-007 | Authorized view, `replay.py`, six replay tests, Tester's redaction and clip controls | Tested cases passed. Placed scans, turns, clips, annotations, cropped and absent detail exercise isolation and visible-only fallback. **Open.** F-019 blocks the tiled fallback case. |
| AC-008 | Page verifier overlays, `mark_proposals`, extraction request checks, Tester pixel and correction comparisons | Supported. Both sheets and clean page are available. The scan's low heading and short table were identified and corrected on indexes 2 and 7. |
| AC-009 | Same design, `test_overlays.py`, turned-page and extraction image pricing cases | Supported. Reference, invalid bounds, collision and overlap cases, grid alignment and no sheet or charge when disabled. |
| AC-010 | A reading that crosses cells, `resolve_readings`, styled and text-only answers, `test_readings.py` | Controls passed. Ordered slices can revisit a cell. Missing, single-cell or overlapping sequences cannot replace the grid. Ordinary adjacent answers stay independent. **Open.** F-023 affects the grid on which these readings depend. |
| AC-011 | Same section, `chains._readings`, `checked_reading`, `_reading_string`, chain and quote tests, DEV-012 and E | Supported. The baseline join is row 12. The new join is row 13, still page 1 item `p0001-002` row 7. Five pieces retain cells 1,2,1,2,2. Tester observed one ordered quote excluding the unchecked option, with both states. |
| AC-012 | Shared evidence, `assembling/evidence.py`, pack, window and reviewer inputs, joined-table test and E | Controls passed. Five page 59 cells have 2,3,3,2,2 linked figures. Tester traced independent records, pages and citations. All 69 figure supports and 12 associations remain distinct. **Open.** F-021 loses the edge on a repeated label. |
| AC-013 | Window ownership and citations, `local_places`, merge and retry validation, exclusion, conflict and span tests | Controls passed. Linked pictures follow placed tables once. Broken, conflicting and excluded edges are distinguished. Unseen places cannot be credited. **Open.** F-021 and F-023 affect repeated cells and invalid spans. |
| AC-014 | Shared evidence, outline decisions, pack and window serializers, Tester's saved window reconstruction | Supported. `u-p0056-001` keeps its omission reason. A title can still use the heading without implying section membership. |
| AC-015 | Same section, container parents, pack and projection checks, reconstructed pages 55–56 | Controls passed. `u-p0056-002` retains direct box `c-p0055-c01` and section heading `u-p0055-017` in child `c-p0055-c03`. **Open.** F-033 loses a later parent when only the inner box continues. |
| AC-016 | Same section, field serialization, equal-label radio and checkbox test, saved `get_photo_p7` | Controls passed. The five types survive into both request families and reviews. Tester confirmed both signatures on index 6 without widgets. **Open.** F-041 exposes an inconsistent signature state. |
| AC-017 | Shared evidence, printed-text, enum, place and ordering checks, supplied and edited schema tests | Supported for metadata separation, ordinary same-PDF edits and explicit mapping on completion. AC-028 addresses which results remain visible on interruption. **Open.** F-014 and F-015 affect schema provenance and protection. F-024 to F-026 and F-031 to F-033 affect printed evidence, styles, identity, choices or context. |
| AC-017 | Reuse and publication, proposal selection, A, G, H and J, new correction and schema tests, edit controls | Supported. F-001, F-005 and F-006 resolved. Resume publishes the saved correction. At the tested translation pause a change of schema hides the old notes. W and P preserve genuine edits. F-011 is resolved. |
| AC-018 | Support and coverage, contributors, fragments, DEV-016, DEV-017, C and Tester replays | Controls passed. F-003 resolved. C exposes a missing distinct amount. The 17 states and removal cases including false values still apply. The current replays shed redundant record support without changing values or gaps. **Open.** F-024, F-027, F-028 and F-031 show incorrect credit. |
| AC-019 | Same section, per-component inventory, figure, link, checked and blank cases in replay and DEV-017 | Controls passed. All 60 cited description-only pictures get independent support. Removing support exposes the omission, as does an unrepresented state. Empty cells carry no obligation. **Open.** F-021 and F-028 lose an association or hide a missing state. |
| AC-020 | Same section, leaf traversal, parent and partial quotes, equal-value and split contributor cases, C | Controls passed. F-003 resolved. The shorter number stays missing. Partial quotes, mark gaps, deliberate exclusions and placement reasons survive. **Open.** F-024, F-025, F-027, F-028 and F-031 leave other omissions hidden or misattributed. |
| AC-021 | Same section, coverage sections, issues, load, CLI, escaped HTML tests and refresh evidence | Controls passed. The corrected range, gap and issue agree. Saved window answers can rebuild coverage without a projection request or coverage retry. **Open.** F-029 can prevent coverage publication. |
| AC-022 | Providers and prices, `pyproject.toml`, lock, installed packages and Tester's lock check | Supported. Both minimums resolve exactly. Model profiles and default prices come from upstream. |
| AC-023 | Same section, ledger model and upload tests, projection output and streaming cases, DEV-018 mixed matrix | Supported offline. Seven steps, step overrides and verifiers across Claude, Astra and Gemini, native vs prompted formats, free-form strictness, upload and fallback, effort, streaming and cache boundaries. **Open.** F-013 affects attachment identity during replacement. |
| AC-024 | Same section, pricing implementation and tier tests, Astra response assertions, E | Supported. Requested estimates and returned-model spend use distinct inputs. The whole-request switch at 272000/272001, cache deductions, source and absence of unknown warnings agree. |
| AC-025 | Same section, ledger, budget, retry, CLI and report tests, DEV-005 closed stream, E | Controls passed. Explicit zero, unknown subtotal, partial cumulative usage and one ledger line per response are distinct. Intact entries reconcile across step, run and folder with per-line rounding. **Open.** F-016 breaks reconciliation on a damaged or failed append. |
| AC-026 | Same section, Tester's independent calculation, E | Supported. Exact per-request agreement across 14 rows, step subtotals and total. Historical prices unchanged. |
| AC-027 | Planning and spending, estimate and concurrency tests, DEV-006, DEV-018, B, F and G | Supported for allowances, retries, prior spend, reservations, estimates, cache assumptions and refusal. F-005 resolved. The interrupted correction resumed with zero requests. Tester also measured zero pending schema cost. **Open.** F-016, F-017, F-039 and F-042 affect prior spend, reuse and confirmed counts. |
| AC-028 | Reuse and publication, DEV-003, DEV-018, runner tests, R, S, U, T, W, X, X2 and AF | F-010 resolved. Replacing a survey hides unchecked pages and dependents. Changed hints prevent reuse of a stale break. |
| AC-028 | Same section, A, B, G–N, P, Z and AA | F-011 resolved. Z and AA withhold unchecked results until resume validates them. AF confirms correct break selection after one missing page. The earlier fixes for schema edits, budget stops, translation pauses, document replacement and compatible reuse pass their controls. **Open.** F-013 to F-015, F-017, F-019, F-020, F-022, F-025, F-029, F-030, F-040, F-042 and F-043 affect binding, retention, restart, cost or inspection. |
| AC-029 | Decisions and corrections, measurements, strict failures, retry, retained-answer and correction tests, G | Controls passed. Hints alone do not require retries. Unusable results, repeated failures and rejected corrections retain their distinct outcomes. An accepted correction survives interruption in G. **Open.** F-020, F-022, F-023, F-029, F-030, F-032, F-034 to F-036, F-038 and F-041 affect retained decisions and corrections. |
| AC-030 | Same section, chain, heading, caption, styled and unstyled, translation and citation tests, saved values, I–N and P | Controls passed. F-008 resolved. The cited whole string retains all three variants and language after page, break or assembly changes. The tested joins, order, title conventions, fills and source citations pass. **Open.** F-020, F-025, F-026, F-031 and F-034 to F-038 affect variants, attribution and joined content. |
| AC-031 | Same section, change comparison including version declarations, API and language tests | Controls passed. PDF-only use and model decisions remain. No compatibility shim or migration for replaced forms found. Version values and comments retained. **Open.** F-026 and F-037 affect language independence. |
| AC-032 | Technical criteria, earlier four-document comparisons, current three acceptance replays, hint counts, DEV-018, E and F | Supported offline. Saved answers isolate deterministic changes. Verification, token, cache and cost comparisons distinguish estimates from recorded usage. No controlled model accuracy claim. |
| AC-033 | Technical criteria, suite, doctest, CLI, sync, async, configuration, lint, packaging and platform checks | Supported for exercised paths. Reviewer ran 702 on 3.13, omitting the three fixture recovery tests below. Tester recorded 705 on both 3.13 and 3.14, 123 doctests passed and one skipped on each, lint and build passed. Earlier wheel smoke evidence only for fresh runs. |
| AC-034 | Technical criteria, approval record Q1–Q5 in verification at `24617c7`, selected and complete runs, reports and E | Supported for five approved Claude Opus 5.5 runs across three folders. Tester checked source, actual verification, outstanding issues and spend. The full `imnci` run reused the verified survey and page 60 with verification then off. Other providers stayed offline for acceptance. **Open.** F-013 and F-043 affect source and report identity in other runs. |
| AC-035 | Acceptance coverage, no architecture change | **Pending Documenter**. See later dependency below. |

## Checks and Results

### Independent checks at `4e66536`

From `/Users/tzz/Projects/private/idi/pydelity` on macOS Darwin 27.2.0,
2026-12-30. These are Reviewer diagnostics. Formal verification remains
in [Tester's record](../../verification/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md).

- Entry and progress `node .standards/bin/check.mjs` passed. I inspected
  `git diff 685c5fb HEAD -- src tests` and the plan and verification
  changes. The macOS Git launcher could not cache a lookup in the
  sandbox. Direct Git from `/Library/Developer/CommandLineTools/usr/bin`
  and working-file hashes agreed.
- Ran the [offline suite](final-deliverable.md#offline-regression-suite)
  verbatim on Python 3.13.9 from the strict editable install, then the
  3.14.10 command below. Exit 0 each, 718 passed with 48 warnings in
  153.85 and 153.70 seconds respectively. Both used four workers, seed
  484, loopback only, recovery disabled and the same exclusions.
  `tests/pydelity/test_package.py:36–68` runs a child interpreter with
  the import path cleared. This explains why a wheel available only
  via the parent's environment could miss that test. Tester reran all
  four package tests successfully. My isolated install passed them in
  the same run as the other 714.
- Repeated [Partial refresh](#partial-refresh),
  [Publication and a separate supplied schema](#publication-and-a-separate-supplied-schema)
  and [Stops, pauses and matching pages](#stops-pauses-and-matching-pages)
  in that order, using the recorded commands under `set -e`. Exit 0.
  Both original reproductions now print the all-pages instruction.
  On ordinary repair the mapper and projector ran once, then nothing.
  From a stopped fresh run, clearing overwrite took seven requests
  versus eight with another survey. From a previously complete folder,
  zero versus eight. The warning about repeated work appeared in the
  CLI, run record and HTML. O-9 still applies to unfinished requests.
- One stop showed two survey labels on the stand-in. I traced admission
  and parsed body size separately. The second admission was an extractor.
  The cancelled request reached the server without decodable fields.
  `tests/fixtures/mock_providers.py:1296–1314,1452–1505` labels such a
  request as a survey. The ledger recorded one confirmed survey
  and one unresolved attempt. When both replies finished it recorded
  two charges. No duplicate survey was admitted.
- The eight Python interfaces rejected both inputs on each of three
  providers, 48 rejections in all. No requests or file
  changes on rejection. The partial estimate had two steps and clearing
  the selection restored seven. With verification and French translation
  each replacement sent 20 requests. The simulated USD totals matched
  the controls at 0.480 for Anthropic, 0.360 for Google and 0.960 for
  OpenAI Astra. Ordinary subset reuse then sent nothing.
- The standalone proposal check used a valid edit. Ordinary mapping
  preserved it. Partial overwrite asked for the survey and one page
  and returned no proposal. A full overwrite sent seven requests and
  replaced it. Supplying a copy selected mapping and preserved both.
  Schema-only CLI runs with a full overlapping range, JSON null or
  both selection sources cleared each finished in seven requests.

#### Comparing the records at `4e66536`

I ran `.venv/bin/python -B -c` with
[Incoming records and changed functions](#incoming-records-and-changed-functions)
as the argument, with two changes. I used
`items = [(n,v) for n,v in entries(body,k) if n<=count]` to separate
the 44 prior findings and replaced the final loop starting at
`for f in diff(` with the block below. The read-only shell could not
create a temporary file for the first attempt with standard input.
The command with `-c` exited 0. The 35 conditions, 95 steps, 18 batches,
two catalogues of 86 entries, 30 documentation hashes and five installed
versions matched. F-045 was open on entry. Production changes were limited to
`_overwrite_warning`, `_unusable`, `resolve_schema_source` and the
message constants they replace. To repeat the entry comparison,
use the incoming implementation report at `4e66536` for `I`.

```python
for f in diff("diff","--name-only","685c5fb","--","src","tests").splitlines():
    old = functions(diff("show","685c5fb:"+f))
    new = functions(Path(f).read_text())
    print(f, sorted(name for name in new.keys()|old.keys() if new.get(name)!=old.get(name)))
def acs(txt):
    return set(re.findall(r"\bAC-\d{3}\b",txt))
assert acs(A.split("## Acceptance Coverage\n")[1].split("## Components\n")[0])==expected
assert acs(V.split("## Acceptance Evidence\n")[1].split("### Corrective batches")[0])==expected
assert acs(I.split("#### Acceptance at ")[1].split("### Decision at")[0])==expected
findings = entries(I,"F")
assert [n for n,v in findings]==list(range(1,46))
print("F-045",re.search(r"\x60Status\x60:\s*\x60(\w+)",findings[-1][1][:300])[1])
assert diff("rev-parse","bd4bad7:src")==diff("rev-parse","HEAD:src")
assert not diff("diff","--name-only","685c5fb","--","tests/fixtures","scripts","docs","examples","README.md","pyproject.toml","uv.lock")
for f in ("issues_to_fix","issues_validation"):
    body=Path("artifacts/"+f+".md").read_text()
    sections=re.split(r"(?m)^### (I-\d{2})\b",body)
    assert len(sections)==173 and all(len(part)>160 for part in sections[2::2])
    assert set(sections[1::2])-set(sum(x,[]))=={"I-06","I-11","I-24","I-46","I-49","I-50","I-51","I-54"}
    print(f,len(body.splitlines()),"I entries",len(set(sections[1::2])))
print("scope, architecture, implementation table, Tester table and records matched")
```

#### Clean install on Python 3.14.10

```sh
env PYTHONDONTWRITEBYTECODE=1 PYDANTIC_AI_NO_BANNER=1 .venv/bin/python -B - <<'PY'
import os, tempfile, subprocess, shlex, shutil
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    for filename in ("pyproject.toml","uv.lock","README.md","LICENSE"):
        shutil.copy2(filename,root/filename)
    shutil.copytree("src/pydelity",root/"src/pydelity",ignore=shutil.ignore_patterns("__pycache__","*.pyc"))
    subprocess.run(["uv","sync","--frozen","--offline","--no-editable","--no-python-downloads","--python","3.14","--quiet"],cwd=root,env=dict(os.environ,UV_PROJECT_ENVIRONMENT=str(root/".venv")),check=True)
    py = str(root/".venv/bin/python")
    subprocess.run([py,"-V"],check=True)
    Path(tmp, "review_guard.py").write_text("""import sys
from pathlib import Path
def limit(event, args):
    if event == "socket.connect":
        addr = args[1]
        if not isinstance(addr, tuple) or addr[0] not in ("127.0.0.1", "::1"):
            raise RuntimeError("Only loopback stand-ins allowed")
sys.addaudithook(limit)
import pydelity
import pydelity.extracting.rendering as r
def forbidden(*args, **kwargs):
    raise AssertionError("Recovery disabled for this assessment")
r.replay = r._supplement = forbidden
package = Path(pydelity.__file__).parent
assert package.is_relative_to(sys.prefix)
for p in Path("src/pydelity").rglob("*"):
    if p.is_file() and p.suffix in (".py",".css",".typed"):
        assert (package / p.relative_to("src/pydelity")).read_bytes()==p.read_bytes()
""")
    raise SystemExit(subprocess.call([py]+shlex.split("""-B -m pytest -q -n 4 -p review_guard --show-capture=no --randomly-seed=484 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings --ignore=tests/pydelity/extracting/test_replay.py --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests"""), env=dict(os.environ, PYTHONPATH=tmp)))
PY
```

#### Replacement, selection and accounting

Run each block separately using the command line and setup in
[Local diagnostic setup](#local-diagnostic-setup) without changes.
Append one block and close with `PY` on its own line. All exited 0.

**Eight entry points, two errors and three providers**

```python
    logger.disable("pydelity")
    warnings.simplefilter("ignore")
    from pydelity.config.schemas import Config
    import inspect
    def ordered(s):
        phrases = ["Copy schema_proposed.json", "even if a later step fails",
                   "requires all pages", "can cost money without replacing the file",
                   "Omit --pages (-p)", "remove pages from your config file",
                   "pages=None in Python", "--overwrite --no-pause"]
        return all(s.index(x)<s.index(y) for x,y in zip(phrases,phrases[1:]))
    def calls(n):
        return [r.agent for r in mock.requests[n:] if r.route=="model"]
    select = Path("subset.yaml")
    select.write_text("pages: 2\npause: true\n")
    fns = (pydelity.estimate,pydelity.aestimate,pydelity.run,pydelity.arun,
           pydelity.propose_schema,pydelity.apropose_schema,pydelity.project,pydelity.aproject)
    for model,source in [
        ("anthropic:claude-opus-5-5",select),("google:gemini-4-neon",{"pages":"2"}),
        ("openai:gpt-6.3-astra",Config(pdf=pdf,pages="2"))]:
        mock = server(**canned(name),survey_verdicts=[f.survey_verdict.__wrapped__()()])
        d = model.split(":")[0]
        opts = dict(model=model,verify=True,translate_to="fr",pause=False)
        first = pydelity.run(pdf,output_dir=d,**opts)
        assert len(first.ledger)==20 and len({r.step for r in first.ledger})==7
        fname = "schema_proposed.json"
        good = Path(d,fname).read_bytes()
        n = len(mock.requests)
        control = asyncio.run(pydelity.arun(pdf,config=source,output_dir=d,**opts))
        assert len(control.pages)==2 and control.domain and len(mock.requests)==n
        unbound = d+"-unknown"
        Path(unbound).mkdir()
        Path(unbound,fname).write_bytes(good+b"\n")
        Path(d,fname).write_bytes(b"{")
        for folder in (d,unbound):
            p = Path(folder,fname)
            old = p.read_bytes(),p.stat().st_mtime_ns
            kw = dict(opts,config=source,output_dir=folder)
            n = len(mock.requests)
            for fn in fns:
                try:
                    x = fn(pdf,**kw)
                    if inspect.isawaitable(x): asyncio.run(x)
                except ConfigError as e:
                    assert ordered(str(e)) and ordered(e._diagnostic)
                else: raise AssertionError(fn)
            assert len(mock.requests)==n and (p.read_bytes(),p.stat().st_mtime_ns)==old
            partial = pydelity.estimate(pdf,**kw,overwrite=True)
            full = pydelity.estimate(pdf,**kw,overwrite=True,pages=None)
            assert len(partial.steps)==2 and len(full.steps)==7 and len(mock.requests)==n
            assert (p.read_bytes(),p.stat().st_mtime_ns)==old
            backup=Path(folder+".json")
            shutil.copyfile(p,backup)
            result=asyncio.run(pydelity.arun(pdf,**kw,overwrite=True,pages=None))
            assert result.domain and result.domain.value==first.domain.value
            assert len(calls(n))==20 and calls(n).count("surveyor")==1
            assert sum(r.cost_usd for r in result.ledger[-20:])==first.accounting.cost_usd
            assert p.read_bytes()==good and backup.read_bytes()==old[0]
            n=len(mock.requests)
            assert pydelity.run(pdf,**kw).domain and len(mock.requests)==n
            print(folder,"8 stops, 2/7 planned steps, 20 paid stand-ins",first.accounting.cost_usd,"then zero")
```

**An edited proposal, a supplied copy and schema-only runs**

```python
    logger.disable("pydelity")
    warnings.simplefilter("ignore")
    data=canned(name)
    original=data["proposal_answers"][0]
    data["mapping_answers"]=[{k:v for k,v in original.items() if k!="domain_schema"}]
    mock=server(**data)
    path="schema_proposed.json"
    attempt("seed","-so","-np")
    p=Path("seed",path)
    good=p.read_bytes()
    edit=json.dumps(dict(json.loads(good),description="ValidLocalEdit")).encode()
    p.write_bytes(edit)
    backup=Path("external.json")
    backup.write_bytes(edit)
    cfg=Path("job.json")
    cfg.write_text(json.dumps(dict(overwrite=True,pages="2",pause=True)))
    for d,overrides in [("ordinary",dict(overwrite=False)), ("subset",{}),
                        ("refresh",dict(pages=None)), ("supplied",dict(pages=None,schema=backup))]:
        shutil.copytree("seed",d)
        n=len(mock.requests)
        notes=asyncio.run(pydelity.apropose_schema(pdf,config=cfg,output_dir=d,**overrides))
        agents=[r.agent for r in mock.requests[n:] if r.route=="model"]
        saved=Path(d,path).read_bytes()
        print(d,agents,"new",saved==good,"preserved",saved==edit,"source",notes.schema_source if notes else None)
        assert saved==(good if d=="refresh" else edit) and backup.read_bytes()==edit
        if d=="subset":
            assert notes is None and agents==["surveyor","extractor"]
        elif d=="refresh":
            assert notes.schema_source=="proposed" and agents[-1]=="proposer"
        else:
            assert notes.domain_schema==json.loads(edit) and agents[-1]=="mapper"
    for d in ("all","no","both"):
        shutil.copytree("seed",d)
        p=Path(d,path)
        p.write_bytes(b'{"ValidLocalEdit":')
        cfg.write_text(json.dumps(dict(pages="2",schema_only=True)))
        args=["-c",str(cfg),"-v"]
        if d=="no": cfg.write_text(json.dumps(dict(pages=None,schema_only=True)))
        if d=="both": args+=["-p","1"]
        if d=="all": args+=["--pages","2,1-2"]
        s,_=attempt(d,*args,code=2)
        assert "ValidLocalEdit" not in s and ("requires all pages" in s)==(d!="no")
        assert ("--overwrite --no-pause" in s) and p.read_bytes()==b'{"ValidLocalEdit":'
        if d=="both":
            args=args[:-2]
            cfg.write_text(json.dumps(dict(schema_only=True)))
        s,c=attempt(d,*args,"--overwrite","--no-pause",yes=False,inp="y\n")
        assert len(c)==7 and c.count("surveyor")==1 and c.count("extractor")==2 and c[-1]=="proposer"
        assert p.read_bytes()==good and not pydelity.load(d).domain
    print("schema-only controls passed")
```

**Requests at refusal and resuming after a partial replacement attempt**

```python
    from contextlib import asynccontextmanager
    from pydelity.costs.budget import SpendGuard
    import time
    mock = server(**canned(name))
    seen=[]
    dispatch=SpendGuard._dispatch
    @asynccontextmanager
    async def track(self,**kw):
        async with dispatch(self,**kw) as ticket:
            job=kw["request"].job
            seen.append((job.agent,job.page_index))
            yield ticket
    patch.setattr(SpendGuard,"_dispatch",track)
    for i in range(4):
        seen.clear()
        start=len(mock.requests)
        folder="limited"+str(i)
        s,c=attempt(folder,"-o","-np","-mc","4",yes=False,inp="y\nn\n",code=3)
        time.sleep(0.15)
        network=[(r.agent,len(r.body)) for r in mock.requests[start:] if r.route=="model"]
        a=pydelity.load(folder).accounting
        print("admitted",seen,"received field counts",network,"unresolved",a.unresolved_attempts)
        assert [j for j,p in seen].count("surveyor")==1
        assert a.requests+a.unresolved_attempts==len(seen)
        assert sum(j=="surveyor" and size>0 for j,size in network)==1
        if ("surveyor",0) in network: break
    p=Path("loose/schema_proposed.json")
    p.parent.mkdir()
    p.write_text('{"type":"object","properties":{}}')
    original=p.read_bytes()
    s,c=attempt("loose","-o","-np","-p","1")
    assert len(c)==2 and p.read_bytes()==original and "remove pages" in s
    s,c=attempt("loose","-np",code=2)
    assert "--overwrite --no-pause" in s and "Cannot confirm" in s
    p.rename("outside.json")
    s,c=attempt("loose","-np")
    assert len(c)==6 and c.count("extractor")==1 and "surveyor" not in c
    assert pydelity.load("loose").domain and Path("outside.json").read_bytes()==original
    assert not attempt("loose","-np")[1]
```

### Independent review at `685c5fb`

From `/Users/tzz/Projects/private/idi/pydelity` on macOS, 2026-12-30.
Python 3.13.9 in `.venv`. These are Reviewer diagnostics. The formal
results belong to Tester.

- Entry `node .standards/bin/check.mjs` exited 0. Inspected the
  history, worktree and `git diff 42996ec HEAD -- src tests` against
  both reviews and the inputs above. The macOS Git launcher could
  not write its lookup cache in the sandbox. The command-line tools'
  Git read the same checkout directly.
- Ran [Offline regression suite](final-deliverable.md#offline-regression-suite)
  verbatim. Exit 0, 716 passed, 48 warnings, 152.74 seconds. Four
  workers, seed 484, loopback only, both recovery functions blocked,
  no paid tests, six replay and four permission cases excluded.
- Ran the second shell block of
  [Source, examples and generated schema comparison](final-deliverable.md#source-examples-and-generated-schema-comparison).
  Exit 1 at the loaded-module assertion. Collecting schemas no longer
  imports all nine changed modules. Inserted
  `for name in files: importlib.import_module(name)` immediately
  before `out={}` and ran again. Exit 0. All 252 model structures
  agree with `42996ec`. Only descriptions changed for `RunResult`,
  `CoverageComponent`, `Place`, `Section`, `Support`, `DomainCoverageFile`
  and `_Destination`. No answer or verdict difference.
- Checked the new descriptions against `_table_problems` and
  `_field_mismatch` in `extracting/validators.py`, the surviving
  positions in `projecting/merging.py:707–729,2104–2134` and
  `projecting/support.py:1213`, plus
  `pipeline/runner.py:1928–1936,3629,4999`. The latter collects even
  unselected current pages, then sorts them for HTML and Python.
  The three provider checks below also exercised this behavior.

#### Incoming records and changed functions

Ran `.venv/bin/python -B -c` with the block as its last argument
before adding F-045. To repeat after this addition, read the incoming
implementation report at `685c5fb` for `I`. An initial name filter
encountered an AST node for a type alias and failed. Restricting
the comparison to classes and functions gave exit 0. All 35 criteria
occur across the records. All 95 steps were done and 44 implementation
findings resolved. In final review, [F-001](final-deliverable.md#F-001)
and [F-002](final-deliverable.md#F-002) were resolved,
[F-003](final-deliverable.md#F-003) and [F-004](final-deliverable.md#F-004)
open. All 18 batches matched with 77 primary entries and I-12 alone
in its control batch. All 30 documentation hashes matched. The installed
versions matched the lock. I inspected the changed function bodies
and the module constants separately. Only the text of decisions or
which instruction to show changed.

```python
import re, subprocess, hashlib, ast, tomllib, importlib.metadata as meta
from pathlib import Path
git = "/Library/Developer/CommandLineTools/usr/bin/git"
def diff(*args):
    return subprocess.check_output([git,*args],text=True)
base = ".standards/docs/"
cycle = "improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c"
records = [Path(base+q+"/"+cycle+".md").read_text() for q in ("scope","specs","development","verification","documentation")]
S,A,D,V,M = records
I,F = [Path(base+"reviews/"+cycle+"/"+kind+".md").read_text() for kind in ("implementation","final-deliverable")]
expected = {f"AC-{i:03}" for i in range(1,36)}
assert sorted(re.findall(r"^- .(AC-\d{3}).:",S,re.M))==sorted(expected)
for b in [*records,I,F]:
    assert set(re.findall(r"\bAC-\d{3}\b",b))==expected
def entries(b,k):
    parts = re.split(r"^### "+k+r"-(\d{3})\b",b,flags=re.M)
    return [(int(n),v) for n,v in zip(parts[1::2],parts[2::2])]
for k,body,count,state in [("DEV",D,95,"DONE"),("F",I,44,"RESOLVED")]:
    items = entries(body,k)
    assert sorted(n for n,v in items)==list(range(1,count+1))
    assert all(re.search(r"\x60Status\x60:\s*\x60"+state+r"\x60",v[:300]) for n,v in items)
    print(k,count,state)
print("final",[(n,re.search(r"\x60Status\x60:\s*\x60(\w+)",v)[1]) for n,v in entries(F,"F")])
assigned = D.split("### Primary assignments\n")[1].split("[The interruption controls]")[0]
listed = V.split("### Corrective batches and catalogue entries")[1].split("Controls [F-001]")[0]
def rows(lst):
    return [sorted(re.findall(r"\bI-\d\d\b",b)) for b in lst]
x = rows(re.split(r"(?m)^- \*\*Batch \d+ · ",assigned)[1:])
y = rows(re.findall(r"(?m)^\| \d+ [^|]+\|([^|]+)\|",listed))
assert x==y and len(x)==18 and len(sum(x,[]))==len(set(sum(x,[])))==78 and x[1]==["I-12"]
print("batches",len(x),"primary",len(sum(x,[]))-1)
saved = re.findall(r"^  - \x60((?:README|examples/|src/|docs/)[^\x60]+)\x60 \x60([0-9a-f]{16})\x60",M,re.M)
assert len(saved)==30 and all(hashlib.sha256(Path(f).read_bytes()).hexdigest().startswith(h) for f,h in saved)
assert sorted(f for f,h in saved)==sorted(diff("diff","--name-only","42996ec","0c8cf6f","--","README.md","docs","examples","src").splitlines())
print("Documenter hashes",len(saved))
for name in ("pydantic-ai-slim","genai-prices","pymupdf","pydantic","pytest"):
    pin=next(p["version"] for p in tomllib.loads(Path("uv.lock").read_text())["package"] if p["name"]==name)
    assert meta.version(name)==pin
    print(name,pin)
def functions(code):
    t=ast.parse(code,type_comments=True)
    for n in ast.walk(t):
        if isinstance(n,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):
            n.body=[a for a in n.body if not (isinstance(a,ast.Expr) and isinstance(a.value,ast.Constant) and isinstance(a.value.value,str))]
    return {n.name:ast.dump(n) for n in t.body if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))}
for f in diff("diff","--name-only","42996ec","--","src").splitlines():
    old = functions(diff("show","42996ec:"+f))
    new = functions(Path(f).read_text())
    assert old.keys()==new.keys()
    print(f,[name for name in new if new[name]!=old[name]])
```

#### Local diagnostic setup

For each of the following five cases, start a fresh shell command
with the line below. Append the setup block and one case verbatim,
preserving indentation, then close the input with `PY` on its own
line. The publication case specifies two setup changes. Each completed
command exited 0, including the two that demonstrate F-045. The
assertions in these last two describe current behavior.

```sh
env PYTHONDONTWRITEBYTECODE=1 PYDANTIC_AI_NO_BANNER=1 .venv/bin/python -B -u - <<'PY'
```

```python
import asyncio, hashlib, json, shutil, sys, tempfile, warnings
from contextlib import ExitStack, contextmanager
from decimal import Decimal
from pathlib import Path
def guard(event, args):
    if event == "socket.connect":
        a = args[1]
        if not isinstance(a,tuple) or a[0] not in ("127.0.0.1","::1"):
            raise RuntimeError("Loopback only")
sys.addaudithook(guard)
import pytest, pydelity
import pydelity.extracting.rendering as rendering
from loguru import logger
from tests import conftest as f
from tests.fixtures.mock_providers import REFUSAL
from pydelity.errors import ConfigError
def deny(*a, **k):
    raise AssertionError("No supplemental view")
rendering._supplement = rendering.replay = deny
for path in Path("src/pydelity").rglob("*.py"):
    assert (Path(pydelity.__file__).parent / path.relative_to("src/pydelity")).samefile(path)
with ExitStack() as stack:
    tmp = Path(stack.enter_context(tempfile.TemporaryDirectory()))
    patch = stack.enter_context(pytest.MonkeyPatch.context())
    stack.enter_context(contextmanager(f._no_provider_access.__wrapped__)(patch,tmp))
    server = stack.enter_context(contextmanager(f.mock_providers.__wrapped__)(patch))
    cli = stack.enter_context(contextmanager(f.run_cli.__wrapped__)(patch))
    name = "irs_form_1040a_1965_scan.pdf"
    pdf = f.pdf_path.__wrapped__()(name)
    assert hashlib.sha256(pdf.read_bytes()).hexdigest().startswith("a0efe68d8c1e0666")
    canned = f.canned_answers.__wrapped__()
    def attempt(folder,*opts,inp=None,code=0,yes=True):
        first = len(mock.requests)
        result = cli([str(pdf),"-d",folder,*(["-y"] if yes else []),*opts],
                     input=inp, terminal=bool(inp))
        logger.disable("pydelity")
        calls = [r.agent for r in mock.requests[first:] if r.route=="model"]
        assert result.exit_code==code,(folder,result.exit_code,calls,repr(result.exception))
        if code!=2:
            rec = json.loads(Path(folder,"run.json").read_bytes(),parse_float=Decimal)
            cost = rec["cost"]
            ledger = Path(folder,"cost.jsonl")
            rows = [json.loads(line,parse_float=Decimal) for line in ledger.read_text().splitlines()] if ledger.exists() else []
            current = [r for r in rows if r["run_id"]==rec["run_id"]]
            if len(current)!=len(calls):
                print("dispatch/ledger",folder, calls, [r["agent"] for r in current],
                      cost["accounting"].get("unresolved_attempts"),[(r.route,r.status) for r in mock.requests[first:]])
            if len(current)<len(calls):
                assert code==3 and cost["accounting"]["unresolved_attempts"]>=len(calls)-len(current)
            for key,subset in [("run_usd",current),("output_folder_usd",rows)]:
                assert Decimal(cost[key])==sum(Decimal(r["cost_usd"]) for r in subset)
            print(folder,code,rec["status"],len(calls),calls[:1],cost["run_usd"])
        else:
            assert not mock.requests[first:]
        return result.stderr,calls
```

#### Stops, pauses and matching pages

Earlier drafts stopped with exit 1. The first assumed immediate equality
of dispatch and receipt counts. It lacked a trace to attribute the
difference. The next compared a binary float with the exact amount.
An accidental extra argument in the fixture hash check then failed
before any request. The completed check parses amounts as decimals
and distinguishes a pending attempt. Run and folder totals matched
the ledger. Observations are under **Following the restart instructions**.

```python
    mock = server(**canned(name))
    cfg = Path("job.yaml")
    flags = ("-c",str(cfg))
    on = "pause: false\nmax_cost: 4\noverwrite: true\n"
    off = on.replace("true","false")
    def advice(s):
        return all(x in s for x in ("paid work starts again at the survey",
            "--yes (-y) accepts that work", "omit --overwrite", "set overwrite to false",
            "overwrite=False in Python"))
    for state in ("empty","done"):
        if state=="done":
            attempt(state,"--no-pause")
        cfg.write_text(on)
        s,c = attempt(state,*flags,yes=False,inp="y\nn\n",code=3)
        assert advice(s) and "allows spending over max_cost" in s
        assert "including earlier results" in s and "saved files are reused" not in s
        assert c and c[0]=="surveyor"
        for next_run in ("repeat","resume","api"):
            shutil.copytree(state,next_run+state)
        s,c = attempt(state,*flags,yes=False,code=3)
        assert not c and advice(s) and "Only pass --yes" in s
        s,c = attempt("repeat"+state,*flags)
        assert c[0]=="surveyor" and len(c)==8 and "Go ahead" not in s
        if state=="done":
            n = len(mock.requests)
            out = asyncio.run(pydelity.arun(pdf,config=cfg,output_dir="apidone",overwrite=False))
            assert not mock.requests[n:] and out.domain and len(out.pages)==2
        cfg.write_text(off)
        s,c = attempt("resume"+state,*flags)
        assert "surveyor" not in c and len(c)==(7 if state=="empty" else 0)
        assert pydelity.load("resume"+state).domain
        assert not attempt("resume"+state,*flags)[1]
    cfg.write_text("overwrite: true\n")
    s,c = attempt("pause","-o",*flags)
    assert advice(s) and c==["surveyor"] and "Paused after" in s
    cfg.write_text("overwrite: false\n")
    s,c = attempt("pause",*flags)
    assert not advice(s) and len(c)==2 and "surveyor" not in c
    j = Path("partial.json")
    args = ("-c",str(j))
    j.write_text(json.dumps(dict(pause=False,pages="1",overwrite=True)))
    s,c = attempt("partial",*args)
    assert advice(s) and "remove pages" in s and len(c)==2
    for file in ("report.html","run.json"):
        assert "paid work starts again" in Path("partial",file).read_text()
    shutil.copytree("partial","both")
    s,c = attempt("both",*args,"-p","2")
    assert advice(s) and len(c)==2 and not pydelity.load("both").domain
    j.write_text(json.dumps(dict(pause=False,overwrite=False)))
    for d,count in [("partial",6),("both",5)]:
        s,c = attempt(d,*args)
        assert not advice(s) and len(c)==count and "surveyor" not in c
        assert pydelity.load(d).domain
    s,c = attempt("plain","-p","1","-np")
    assert "without --pages" in s and not advice(s)
    assert len(attempt("plain","-np","-p","2")[1])==6
    print("restart and ledger checks passed")
```

#### A response outstanding at refusal

The delay isolates an independent failure path. A receipt for the
survey and an unresolved extractor both survived. Timing can affect
dispatch order. I checked the stand-in after the delay as well.

```python
    from contextlib import asynccontextmanager
    from pydelity.costs.budget import SpendGuard
    import time
    dispatch = SpendGuard._dispatch
    @asynccontextmanager
    async def stagger(self, **kwargs):
        job = kwargs["request"].job
        if job.agent=="extractor" and job.page_index==1:
            await asyncio.sleep(0.12)
        async with dispatch(self,**kwargs) as attempt_id:
            yield attempt_id
    patch.setattr(SpendGuard,"_dispatch",stagger)
    mock = server(**canned(name),delay_seconds=0.4)
    cfg = Path("job.yaml")
    cfg.write_text("pause: false\nmax_cost: 4\noverwrite: true\n")
    s,c = attempt("late","-c",str(cfg),yes=False,inp="y\nn\n",code=3)
    time.sleep(0.6)
    sent = [r.agent for r in mock.requests if r.route=="model"]
    loaded = pydelity.load("late")
    a = loaded.accounting
    print("server",sent,"ledger",a.requests,"unknown",a.unresolved_attempts)
    print("stop", "paid work starts again" in s, "incomplete" in s)
    assert sent==["surveyor","extractor"] and a.requests==a.unresolved_attempts==1
    assert not loaded.pages and loaded.survey
    mock.delay_seconds = 0
    cfg.write_text("pause: false\nmax_cost: 400\noverwrite: false\n")
    s,c = attempt("late","-c",str(cfg),yes=False,inp="n\n",code=3)
    assert not c and "max_cost" in s
    s,c = attempt("late","-c",str(cfg),yes=False,inp="y\n")
    assert len(c)==7 and "surveyor" not in c
    out = pydelity.load("late")
    assert out.domain and out.accounting.unresolved_attempts==1 and out.accounting.requests==8
    print("incomplete response and saved survey handled separately")
```

#### Publication and a separate supplied schema

In the setup, use `if r.route=="model" and r.status!=404` for the
model filter. Replace the two-line `if len(current)<len(calls):`
branch with the following assertion at the same indentation.

```python
            assert len(current)==len(calls) and not cost["accounting"]["unresolved_attempts"]
```

The first probe stopped at the pause because a second stand-in
did not recognize an earlier upload. I had counted the rejected
attempt as a charge. I checked `providers/ledger_model.py:321–340`
and `tests/fixtures/mock_providers.py:2278` and required the exact
404, upload and successful response sequence. Both failures on
either side of publication then gave the file outcomes above.

```python
    data = canned(name)
    original = data["proposal_answers"][0]
    data["mapping_answers"]=[{k:v for k,v in original.items() if k!="domain_schema"}]
    mock = server(**data)
    copy = "Copy schema_proposed.json outside the output folder"
    command = "--overwrite --no-pause"
    def backup_first(s):
        return 0<=s.find(copy)<s.find("even if a later step fails")<s.find(command)
    attempt("base","-np","-so")
    def prop(d):
        return Path(d,"schema_proposed.json")
    good = json.loads(prop("base").read_bytes())
    edited = dict(good,description="SyntheticChange")
    def frozen(p):
        return p.read_bytes(),p.stat().st_mtime_ns
    for d,raw in [("broken",b'{"SyntheticChange":'),("unsupported",
            json.dumps(dict(edited,allOf=[{"type":"object"}])).encode())]:
        shutil.copytree("base",d)
        p = prop(d)
        p.write_bytes(raw)
        old = frozen(p)
        for flags in (["-v","-np"],["-np"]):
            s,c = attempt(d,*flags,code=2)
            assert backup_first(s) and "This run left your edit unchanged" in s
            assert "SyntheticChange" not in s and "allOf" not in s and frozen(p)==old
        n = len(mock.requests)
        for fn in (pydelity.estimate,pydelity.run,pydelity.propose_schema,pydelity.project):
            try:
                fn(pdf,output_dir=d)
            except ConfigError as exc:
                assert backup_first(str(exc)) and "left your edit unchanged" in str(exc)
            else:
                raise AssertionError(fn)
            assert frozen(p)==old and len(mock.requests)==n
        backup = Path(d+".json")
        shutil.copyfile(p,backup)
        s,c = attempt(d,"-s",str(backup),"-o","-np",code=2)
        assert command not in s and "left your edit" not in s and frozen(p)==old
        s,c = attempt(d,"--overwrite","--no-pause",yes=False,inp="y\n")
        assert len(c)==8 and "proposer" in c and json.loads(p.read_bytes())==good
        assert backup.read_bytes()==raw
        print(d,"backup preserved, proposal replaced")
    for d in ("repair","implicit","explicit"):
        shutil.copytree("base",d)
        prop(d).write_text(json.dumps(edited))
    prop("repair").write_text("{")
    attempt("repair",code=2)
    prop("repair").write_text(json.dumps(edited))
    s,c = attempt("repair","-np")
    assert len(c)==2 and "mapper" in c and json.loads(prop("repair").read_text())==edited
    assert not attempt("repair","-np")[1]
    prop("unknown").parent.mkdir()
    p = prop("unknown")
    p.write_text(json.dumps(edited))
    old = frozen(p)
    s,c = attempt("unknown","-np",code=2)
    assert "Cannot confirm" in s and backup_first(s) and frozen(p)==old
    backup = Path("external.json")
    shutil.copyfile(p,backup)
    s,c = attempt("unknown","-o","-np")
    assert json.loads(p.read_bytes())==good and backup.read_bytes()==old[0]
    s,c = attempt("explicit","-o","-np","-s",str(backup))
    assert "mapper" in c and "proposer" not in c and prop("explicit").read_bytes()==backup.read_bytes()==old[0]
    key = next(iter(data["projection_answers"]))
    data["proposal_answers"] = [REFUSAL,original]
    data["projection_answers"][key] = [REFUSAL,data["projection_answers"][key]]
    mock = server(**data)
    p = prop("implicit")
    before = frozen(p)
    attempt("implicit","-o")
    assert [(r.route,r.status) for r in mock.requests]==[("model",404),("upload",200),("model",200)]
    assert frozen(p)==before
    assert "proposer" in attempt("implicit","-o","-np",code=1)[1] and frozen(p)==before
    assert "projector" in attempt("implicit","-o","-np",code=1)[1]
    assert json.loads(p.read_bytes())==good and backup.read_bytes()==before[0]
    assert attempt("implicit","-np")[1]==["projector"]
    assert pydelity.load("implicit").domain
    print("schema checks passed")
```

#### Partial refresh

This is the CLI reproducer for F-045. After the rejection each
partial command sent only the survey and one page. Each subsequent
normal retry returned exit 2 with no work. Both complete replacements
succeeded, including the control that removed the limit immediately.
The edited folders finished with 18 versus 16 requests including the
initial eight. The folders of unknown origin finished with ten versus
eight. The external copies stayed intact.

```python
    mock = server(**canned(name))
    cfg = Path("pages.yaml")
    cfg.write_text("pages: '1'\npause: false\n")
    attempt("edit","-np")
    path = "schema_proposed.json"
    good = json.loads(Path("edit",path).read_bytes())
    invalid = json.dumps(dict(good,allOf=[{"type":"object"}],description="SyntheticEdit")).encode()
    Path("edit",path).write_bytes(invalid)
    Path("unknown").mkdir()
    Path("unknown",path).write_text(json.dumps(good))
    for folder,flags in [("edit",("-c",str(cfg))),("unknown",("-p","1"))]:
        p = Path(folder,path)
        before = p.read_bytes()
        s,c = attempt(folder,*flags,code=2)
        assert "--overwrite --no-pause" in s and "Copy schema_proposed.json" in s
        print("schema advice",s[s.index("Copy schema_proposed.json"):].strip())
        shutil.copyfile(p,folder+".json")
        shutil.copytree(folder,folder+"-full")
        s,c = attempt(folder,*flags,"--overwrite","--no-pause",yes=False,inp="y\n")
        print("incomplete",c,[t for t in s.splitlines() if "current page file" in t])
        assert c==["surveyor","extractor"] and "remove pages" in s
        assert p.read_bytes()==before and not pydelity.load(folder).domain
        s,c = attempt(folder,"--no-pause",code=2)
        assert "--overwrite --no-pause" in s and p.read_bytes()==before
        for d in (folder,folder+"-full"):
            s,c = attempt(d,"--overwrite","--no-pause",yes=False,inp="y\n")
            assert len(c)==8 and c[:3]==["surveyor","extractor","extractor"] and "proposer" in c
            result = pydelity.load(d)
            assert result.domain and json.loads(Path(d,path).read_bytes())==good
            print("total",d,result.accounting.requests,result.accounting.cost_usd)
        assert Path(folder+".json").read_bytes()==before
    print("narrow selection did not reach a new proposal")
```

#### Python selection and provider controls

With verification and French translation, each full run recorded 20
requests covering the seven steps. Simulated USD totals in provider
order were 0.480, 0.360 and 0.960. Selecting page 1 without overwrite
then returned both pages without work. With a malformed edit all four
entry points refused before dispatch. Each partial estimate contained
only survey and extraction. Each asynchronous proposal sent surveyor,
verifier, extractor and verifier, returned `None` and kept the edit.

```python
    logger.disable("pydelity")
    warnings.simplefilter("ignore")
    for model in ("anthropic:claude-opus-5-5","google:gemini-4-neon","openai:gpt-6.3-astra"):
        mock = server(**canned(name),survey_verdicts=[f.survey_verdict.__wrapped__()()])
        d = model.split(":")[0]
        opts = dict(model=model,output_dir=d,verify=True,translate_to="fr",pause=False)
        result = pydelity.run(pdf,**opts)
        print(d,len(result.ledger),result.accounting.cost_usd, sorted({r.step for r in result.ledger}))
        n = len(mock.requests)
        control = asyncio.run(pydelity.arun(pdf,**opts,pages="1"))
        assert len(control.pages)==2 and control.domain and len(mock.requests)==n
        edit = Path(d,"schema_proposed.json")
        edit.write_bytes(b"{")
        for fn in (pydelity.estimate, pydelity.run,pydelity.propose_schema,pydelity.project):
            try: fn(pdf,**opts,pages="1")
            except ConfigError as e: assert "--overwrite --no-pause" in str(e)
            else: raise AssertionError(fn)
        assert len(mock.requests)==n
        plan = pydelity.estimate(pdf,**opts,pages="1",overwrite=True)
        print([s.name for s in plan.steps])
        partial = asyncio.run(pydelity.apropose_schema(pdf,**opts,pages="1",overwrite=True))
        print(partial is None,[r.agent for r in mock.requests[n:] if r.route=="model"],edit.read_bytes()==b"{")
```

### Reviewer checks at `42996ec`

From the repository root on macOS with Python 3.13.9 in `.venv`.
Content as identified above. These are independent checks of Tester's
evidence. No edits to the implementation, tests or saved examples.

- `node .standards/bin/check.mjs` exited 0 at entry and after reopening
  this report.
- Ran **Guarded suite** under [Commands for the maintenance
  review](#commands-for-the-maintenance-review) verbatim. Exit 0,
  715 passed, 48 warnings in 156.04 seconds. The guard checks the
  imported source, permits only loopback connections and blocks both
  recovery functions. Seed 484, four workers, no paid tests, ten
  recovery cases excluded. Includes all four new rows.
- Ran the shell command under **Run the checkbox conflict example**
  in [the current plan](../../development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#run-the-checkbox-conflict-example)
  verbatim. Exit 0. Both window orders for the boolean, copy, quote
  and literal gave only `/blue` credit and exposed the other mark
  with one conflict. The command takes its Python input from that
  section, unchanged at `42996ec`.

For each of the next four checks the exact command was
`env PYDANTIC_AI_NO_BANNER=1 .venv/bin/python -B -c` with the block
as its single remaining argument. Each exited 0.

#### Survey, page, projection and review messages

All three survey forms included the clarification. All eight combinations
of styles, guide and representation passed the page checks. Only the
four cell-only answers left a hint unmatched. Both projection messages
carried the mark and unit rules with either style setting and occupied
metadata names. This checks message construction and admissibility.
The synthetic answers supply the readings.

```python
from itertools import product
from pydelity.extracting import prompts as e, validators as v
from pydelity.extracting.schemas import PageAnswer
from pydelity.surveying import prompts as s
from pydelity.projecting import prompts as p
from tests.pydelity import conftest as f
from tests.pydelity.extracting import conftest as ef

args = dict(facts_summary=[], instructions=None, languages=[],
            repeated_lines=[], page_count=3)
for message in [s.survey_pdf(**args).system_message, s.review_instructions(),
                s.survey_range(first=0, last=1, lines_through=1,
                               so_far=None, **args).system_message]:
    assert message.count("blank or filled") == 1
item = f.page_item.__wrapped__()
page = f.page_answer.__wrapped__()
hint = dict(name="a", checked=False, type="checkbox", page_index=0,
            bbox=[400, 150, 440, 175], options=[], value=None)
def field(name, prompt, checked=None):
    return item("field", label="Form item",
                field=dict(checked=checked, field_type=name, options=[],
                           fillable_name="a" if checked is not None else None,
                           prompt=prompt, value=None, value_styles=None,
                           prompt_styles=None, option_styles=[]))
def answer(typed):
    cell = lambda t: dict(col_span=1, row_span=1, text=t, styles=None, fill=None)
    rows = [[cell("A"), cell(None if typed else "☐")],
            [cell("B"), cell("one\ntwo")]]
    table = item("table", box=[100, 175, 900, 235],
                 table=dict(rows=rows, header_rows=0, readings=[]))
    box = field("checkbox", None, False) | dict(box=[660,180,710,200],
                                               language=None)
    chart = item("figure", label="Figure",
                 figure=dict(cell=None, description="Two panels",
                             description_language="en", styles=None,
                             text="I x 0 1\nII y 0 2"))
    return PageAnswer.model_validate(page(
        item(label="Heading", role="heading", text="Observations"),
        table, *([box] if typed else []), field("text", "Mass kg"),
        field("signature", "Sign"), chart))
for styles, guide, typed in product((False, True), repeat=3):
    ctx = ef.page_context.__wrapped__()(styles=styles, form_fields=[hint])
    a = answer(typed)
    errors = [k for k,x in v.run_checks(a, ctx, None).items() if x]
    diffs = v.check_form_fields(a,ctx,ef.no_page_text.__wrapped__())
    print(styles, guide, typed, errors, len(diffs))
    assert not errors and len(diffs) == int(not typed)
    g = ["Mass kg"] if guide else []
    first = e.extract_page(ctx, guide=g)
    review = e.verify_page(ctx, guide=g, answer=a, failures={},
                           differences={"form_fields":diffs})
    for pair in (first,review):
        for clause in ("one field item", "without a ruled line",
                       "aligned across columns", "inset labels", "measurement units"):
            assert pair.system_message.count(clause) == 1
        assert "not checked" in pair.user_message
form = p.answer_form(dict(type="object", properties={
    "$supports":{"type":"string"}, "$cites":{"type":"string"}}))
assert "$supports2" in form["properties"]
for send, styles in product((p.projector_instructions, p.verifier_instructions),
                            (False,True)):
    msg = send(None, citation="$cites2", form=form, styles=styles)
    assert msg.count("whole mark") == msg.count("printed measurement units") == 1
    assert ("which sources it links" in msg) == (send is p.verifier_instructions)
```

#### Ownership within a record and the position of a mark

Twelve field and row combinations, sixteen qualification checks and two
equal-value cases passed. These use the relevant attributes of synthetic
places, including a marker prefix, and go through validation and merge.
They isolate source components from PDF reading and list assembly.
The permanent test independently loads results from the pipeline.

```python
from dataclasses import replace
from itertools import product
from pydelity.assembling.schemas import Text, Unit, UnitField
from pydelity.projecting.places import Place, Window, _Printed
from pydelity.projecting.merging import merge_answers
from pydelity.projecting.support import unsupported
from pydelity.projecting.validators import run_projection_checks

def src(key, text, index, checked=None, prefix=""):
    t = Text(language="en", plain=None, plain_styles=[], source_languages=["en"],
             styles=[], text=text, translation=None, translation_plain=None,
             translation_plain_styles=[], translation_styles=[])
    unit = None
    if checked is not None:
        field = UnitField(prompt=t, field_type="radio", checked=checked,
                          value=None, options=[], fillable_name=None)
        unit = Unit.model_construct(field=field, figure=None)
    return Place(id=key, pages=(0,), furniture=False, holders=(), unit=unit,
                 position=(index,), within=(),
                 parts=(_Printed(leaf=key, text=t, prefix=prefix),))

def run(places, schema, obj, refuse=False, styles=False):
    w = Window(chars=25, chunk=1, chunks=1, context=(), id="one", nodes={},
               shared_headings=(), units=tuple(p.id for p in places if not p.within))
    by = {p.id:p for p in places}
    checks = run_projection_checks(obj, places=by, schema=schema, window=w)
    assert {k for k,x in checks.items() if x} == ({"places"} if refuse else set())
    if refuse:
        return
    m = merge_answers([(w,obj)], places=by, schema=schema, styles=styles)
    return {(s.pointer,s.place,s.component,s.start,s.end) for s in m.support}, {
        (p.id,g.component,g.start,g.end) for p in places if not p.leaves
        for g in unsupported(p,support=[s for s in m.support if s.place==p.id])}

copy = dict(type="string", **{"x-verbatim":True})
flag = dict(type="boolean")
schema = dict(type="object", properties={"q":copy, "a/~":flag})
for state, styles in product((False,True), repeat=2):
    # A prompt owns its printed symbol independently of a checked state.
    a = src("a","☐",0,state)
    links,gaps = run([a],schema,{"$cites":["a"],"q":{"copy":"a"},"a/~":state},
                     styles=styles)
    assert links == {("/q","a","mark",0,1),("/a~1~0","a","checked",None,None)}
    assert not gaps
    # Quoting the row's label must leave its other leaf available.
    cells = [replace(src(f"t/r0/c{i}",s,i),within=("t","t/r0"))
             for i,s in enumerate(("Label","☐"))]
    row = replace(src("t/r0","",0), parts=tuple(c.parts[0] for c in cells),
                  within=("t",))
    places = [replace(row,id="t",within=()),row,*cells]
    for quote in ("Label","☐"):
        links,gaps = run(places,schema,{"$cites":[row.id,cells[1].id],
            "a/~":state,"q":{"quote":quote,"from":[row.id]}},styles=styles)
        assert {k for k,_,c,*_ in links if c=="mark"} == (
            {"/q"} if quote=="☐" else {"/a~1~0"})
        assert not any(g[1]=="mark" for g in gaps)
schema = dict(type="object",properties={"b":dict(type="array",items=flag)})
def entry(i, mark, n):
    return dict(pointer=f"/b/{i}",place="x",text=mark,occurrence=n)
for text,mark,n,ok in [("1 + 2 Yes + No","+",1,True),("1 + 2 Yes + No","+",0,False),
                       ("☐\u0338 OK","☐\u0338",0,True),("☐\u0338 OK","☐",0,False),
                       ("[X] OK","[X]",0,False),("〇 OK","〇",0,False),
                       ("○ OK","○",0,True),("☑️ OK","☑️",0,True)]:
    place = src("x",text,0)
    obj = {"$cites":["x"],"b":[False]}
    links,gaps = run([place],schema,obj)
    assert not links and gaps
    got = run([place],schema,obj|{"$supports":[entry(0,mark,n)]},refuse=not ok)
    if ok:
        start = text.rfind(mark)
        assert got[0] == {("/b/0","x","mark",start,start+len(mark))}
for n in (0,1):
    x = src("x","☐ A ☐ B",0,prefix="☐ ")
    obj = {"$cites":["x"],"b":[False,False],"$supports":[entry(n,"☐",1-n)]}
    links,gaps = run([x],schema,obj)
    i = 4*(1-n)
    assert links == {(f"/b/{n}","x","mark",i,i+1)}
    assert {g[2] for g in gaps if g[1]=="mark"} == {4*n}
print("12 field and row cases, 16 qualification cases, 2 occurrence cases passed")
```

#### Private examples under the previous instructions

I compared ordinary outputs only. In each pair the PDF digest and
settings apart from the output folder matched. SHA-256 prefixes over
the run and selected pages in order, acceptance then variance, were
`c5b3c0a22ec194f3` and `c09cfad63f0ab2b0` for `get_photo`,
`388f29c8fd2eddc7` and `a1f0743508edf1ae` for `imnci`.

- Photo page 7 had three empty text fields in both runs and zero vs
  two blank signatures. Page 8 had eight empty text fields in both.
- IMNCI page 17 had 577 vs 462 figure characters. Page 72 had one
  heading and two table rows each. Pages 85–88 differed in row or
  field counts. Page 86 had 35 rows vs three fields and no table,
  page 87 zero vs nine fields with 13 rows in both. On pages 89–92
  figure counts were 3, 3, 1, 2 vs 2, 2, 1, 1. Only the first run
  found headings on 89 and 90, two on each page.

```python
from pathlib import Path
import json, hashlib
root = Path("pydelity-output")
for doc,pages in (("get_photo",[7,8]),("imnci",[17,72,*range(85,93)])):
    reference = None
    for key in ("acceptance-036c971","variance-036c971-b"):
        folder = root/key/doc
        digest = hashlib.sha256()
        def read(path):
            data = (folder/path).read_bytes()
            digest.update(data)
            return json.loads(data)
        r = read("run.json")
        cfg = r["settings"]
        assert cfg["recover_obscured"] is False
        cfg.pop("output_dir")
        pair = (r["pdf"]["sha256"],cfg)
        assert reference is None or reference == pair
        reference = pair
        for p in pages:
            page = read(f"pages/{p-1:04}.json")
            assert page["inputs"]["recover_obscured"] is False
            assert page["inputs"]["pdf_sha256"] == pair[0]
            items = page["items"]
            fields = [i["field"] for i in items if i["kind"]=="field"]
            print(doc,p,len(fields),*[sum(f["field_type"]==k and not f["value"]
                  for f in fields) for k in ("text","signature")],
                  sum(i["role"]=="heading" for i in items),
                  [len(i["table"]["rows"]) for i in items if i["kind"]=="table"],
                  [len(i["figure"]["text"] or "") for i in items if i["kind"]=="figure"])
        print(key,digest.hexdigest()[:16])
```

#### Acceptance, findings and corrective batches

Each of five records referenced exactly the same 35 ACs. All 95
step headings and 44 findings had the expected nearby status. Both
historical catalogues had all 86 IDs. The 18 lists matched by batch,
with 78 distinct IDs including the interruption control I-12. This
checks the inventory. The assessment above addresses its meaning.

```python
from pathlib import Path
import re
def read(p):
    return Path(p).read_text()
s,a,d,t,r = map(read, [".standards/docs/scope/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md",".standards/docs/specs/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md",".standards/docs/development/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md",".standards/docs/verification/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md",".standards/docs/reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md"])
for name,b in zip(("scope","design","plan","verification","review"),(s,a,d,t,r)):
    ids = set(re.findall(r"\bAC-\d{3}\b",b))
    print(name,len(ids),sorted(ids ^ {f"AC-{i:03}" for i in range(1,36)}))
for body,key,count,status in ((d,"DEV",95,"DONE"),(r,"F",44,"RESOLVED")):
    ids = [(int(m[1]),status in body[m.end():m.end()+180]) for m in
           re.finditer(r"(?m)^### "+key+r"-(\d{3})\b",body)]
    print(key,len(ids),sorted(set(range(1,count+1)) ^ {i for i,ok in ids if ok}))
for p in ("artifacts/issues_to_fix.md","artifacts/issues_validation.md"):
    ids = re.findall(r"(?m)^### I-(\d\d)\b",read(p))
    print(p,len(ids),sorted(set(range(1,87)) ^ {int(n) for n in ids}))
assigned = d.split("### Primary assignments\n")[1].split("[The interruption controls]")[0]
listed = t.split("### Corrective batches and catalogue entries")[1].split("Controls [F-001]")[0]
def rows(lst):
    return [sorted(re.findall(r"\bI-\d\d\b",b)) for b in lst]
x = rows(re.split(r"(?m)^- \*\*Batch \d+ · ",assigned)[1:])
y = rows(re.findall(r"(?m)^\| \d+ [^|]+\|([^|]+)\|",listed))
print("batches",len(x),len(y),x==y)
ids = sum(x,[])
print(len(ids),len(set(ids)),sorted({f"I-{i:02}" for i in range(1,87)}-set(ids)))
```

### Independent checks at `1596c93`

I ran these at `/Users/tzz/Projects/private/idi/pydelity` on macOS with
the project environment, Python 3.13.9. The exact **Guarded suite**
command under **Commands for the maintenance review** below exited 0.
711 passed, 48 warnings, 153.08 seconds. The guard checked the imports,
restricted connections to loopback and blocked recovery. Pytest used
four workers and seed 484. I checked the dummy credentials, temporary
working directories and server teardown in `tests/conftest.py`.
The replay module and four integration cases were excluded. Neither
this run nor the probes below replace Tester's independent evidence.

**Simultaneous loss of three reviews.** A common mistake in F-005,
F-017 and F-020 was losing a usable answer or part of its evidence
when another decision changed. The single-file comparisons in Tester's
report do not alone show what survives several losses and a refusal
in one folder. I used the approved two-page scan (`a0efe68d8c1e0666`)
and a fresh temporary run for each of the three provider stand-ins.
The outliner used the PDF and its verifier fell back to text. The
proposer fell back to text and its verifier used the PDF. The captured
schema messages contained the instructions and pack once, with the
submission after the pack.

- Each run began with 12 successful responses. I removed only the
  review records for the outline, proposal and first projection window
  in the scratch index. Load withheld the document and domain. Read-only
  inspection and planning preserved every file's bytes and modification
  time. With retries set to zero, each affected step planned one request.
  A USD 0.000001 cap blocked all sends with no ledger addition.
- On all three providers, resume obtained exactly those three verdicts
  in order. The three producer records stayed equal, the ledger grew
  by three rows and the reloaded domain equalled the returned one.
  Another estimate planned zero and the repeat made no requests.
- I tested the reader separately inside inspection. An in-memory
  permission mismatch rejected the page and kept the neutral survey.
  Changing the index PDF rejected both and the text proposal with
  a PDF review. Suspension hid the three answers. After restoration
  each missing review left the producer proof in position.
- In a separate copy I added a single space to the outline answer.
  With the same destination, each run warned once, stopped, preserved
  the file and sent nothing. See O-13 below.
- The first probe exited 1 at its own assertion setup. I expected a
  text proposal with two missing proofs on a different PDF and tried
  to index `None`. Its reviewer had actually received a PDF.
  `utils/pdf.py:_attachment_sha256` rejects that mismatch and
  `pipeline/current.py:_page_result` returns no candidate. I checked
  for absence of usable evidence and used a positive cap as required
  by configuration. The complete probe exited 0.

**Reference generation.** A fresh import left `PageOriginal` incomplete.
The generator resolved it during discovery. Two in-memory runs gave
the same 21 pages and raw digest `7385532f085aea8c`, matching Developer's
two Python versions. All 355 local fragment links matched unique headings
in the raw pages. The page file has 51 sections, 298 fields and a
required answer with two alternative types. The eight style and fill
fields of the text-only types have a null default. No page contained
raw `ForwardRef` or `NoneType` text.
A recursive list union linked back to its root and to its other type.
A missing type on the last page raised before any page write. The shell
initially refused temporary input in the read-only sandbox (exit 1).
The same check with temporary input enabled exited 0. The sink kept
all generated content in memory. Formatted pages and the built site
still need Documenter's checks.

#### Reproduction at `1596c93`

I ran each block separately with
`env PYTHONDONTWRITEBYTECODE=1 PYDANTIC_AI_NO_BANNER=1 .venv/bin/python -B -u -`.
Standard input in each case starts with the exact contents of
`review_guard.py` from **Guarded suite** below, followed by the block.

```python
import tempfile, warnings, json, shutil
from contextlib import ExitStack, contextmanager
import pytest
from loguru import logger
from tests import conftest as fx
from pydelity.pipeline import current as pub
from pydelity.errors import OutputError, PydelityWarning, BudgetExceededError
from pydelity.extracting.schemas import PageFile
from pydelity.proposing.prompts import evidence_pack
from pydelity.proposing.schemas import ProposalAnswerFile
from pydelity.assembling.schemas import OutlineAnswerFile
from pydelity.assembling.assembly import _outline_sources
from pydelity.projecting.schemas import WindowAnswerFile
scan="irs_form_1040a_1965_scan.pdf"
pdf=fx.pdf_path.__wrapped__()(scan)
with ExitStack() as stack:
    tmp=Path(stack.enter_context(tempfile.TemporaryDirectory()))
    patch=stack.enter_context(pytest.MonkeyPatch.context())
    stack.enter_context(contextmanager(fx._no_provider_access.__wrapped__)(patch,tmp))
    start=stack.enter_context(contextmanager(fx.mock_providers.__wrapped__)(patch))
    logger.disable("pydelity")
    warnings.simplefilter("ignore")
    def read(path):
        return json.loads(path.read_bytes())
    def snapshot(out):
        return {p:(p.stat().st_mtime_ns,p.read_bytes()) for p in out.rglob("*") if p.is_file()}
    def counts(cfg):
        return {s.name:s.planned_requests for s in pydelity.estimate(pdf,config=cfg).steps if s.planned_requests}
    def sent():
        return [r for r in mock.requests if r.route=="model" and r.status==200]
    for model in ("anthropic:claude-opus-5-5","google:gemini-4-neon","openai:gpt-6.3-astra"):
        out=tmp/model.split(":")[0]
        token="Keep each heading in its original script."
        adv={s:dict(verify=True,check_retries=0) for s in ("assembly","schema","projection")}
        adv["schema"]["instructions"]=token
        cfg=dict(output_dir=str(out),model=model,pause=False,advanced=adv)
        mock=start(**fx.canned_answers.__wrapped__()(scan),too_long=lambda s:s.pdf_pages>0 and (s.agent=="proposer" or s.reviews=="outliner"))
        run=pydelity.run(pdf,config=cfg)
        assert run.document and run.domain and run.record
        pack=evidence_pack(run.document).text
        prod,rev=[x for x in sent() if x.agent=="proposer" or x.reviews=="proposer"]
        assert not prod.file_ids and rev.file_ids
        for req in (prod,rev):
            text="\n".join(req.texts)
            assert text.count(token)==1 and text.count(pack)==1
        assert text.index(pack)<text.index("The answer to review:")
        names=["assembly/outline-","schema/proposal-","projection/window-"]
        index=out/"current.json"
        raw=read(index)
        chosen=[next(k for k in raw["outputs"] if k.startswith(prefix)) for prefix in names]
        assert not counts(cfg)
        print(model,"setup",len(sent()),"proofs",[len(raw["outputs"][k]["requests"]) for k in chosen])
        with pub.inspection(out,digest=None) as selected:
            ix=pub._ACTIVE.get().indexes[selected]
            page=selected/"pages/0000.json"
            survey=selected/"pdf_survey.json"
            check=lambda p:pub._page_result(model_type=PageFile,path=p)
            assert all(check(page)[1]) and all(pub._survey_candidate(survey)[1])
            ix.recover_obscured=True
            assert check(page) is None and all(pub._survey_candidate(survey)[1])
            ix.recover_obscured=False
            digest=ix.pdf_sha256
            ix.pdf_sha256="f"*64
            assert check(page) is None and pub._survey_candidate(survey) is None
            other=pub._page_result(model_type=ProposalAnswerFile,path=selected/chosen[1])
            assert other is None or not any(other[1])
            print("different PDF", "miss" if other is None else "no proofs")
            ix.pdf_sha256=digest
            for k,typ in zip(chosen,[OutlineAnswerFile,ProposalAnswerFile,WindowAnswerFile]):
                assert all(pub._page_result(model_type=typ,path=selected/k)[1])
                e=ix.outputs[k]
                ix.candidates[k]=ix.outputs.pop(k)
                assert pub._page_result(model_type=typ,path=selected/k) is None
                ix.outputs[k]=ix.candidates.pop(k)
                e.requests.pop()
                proof=pub._page_result(model_type=typ,path=selected/k)[1]
                assert proof[0] and proof[1] is None
        assert read(index)==raw
        broken=tmp/(out.name+"-damaged")
        shutil.copytree(out,broken)
        target=broken/chosen[0]
        target.write_bytes(target.read_bytes()+b" ")
        before=len(mock.requests)
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always",PydelityWarning)
            try: pydelity.run(pdf,config=cfg|dict(output_dir=str(broken)))
            except OutputError as exc: assert "unrecognized output" in str(exc)
            else: raise AssertionError("wrong damage disposition")
        assert len(mock.requests)==before and target.read_bytes()==(out/chosen[0]).read_bytes()+b" "
        print("damage",sum("Asking for its answer again" in str(w.message) for w in ws),"warned, protected")
        for k in chosen:
            raw["outputs"][k]["requests"].pop()
        index.write_text(json.dumps(raw))
        snap=snapshot(out)
        loaded=pydelity.load(out)
        assert loaded.document is None and loaded.domain is None
        print("estimate",counts(cfg))
        assert snap==snapshot(out)
        ledger=out/"cost.jsonl"
        old=len(ledger.read_bytes().splitlines())
        try: pydelity.run(pdf,config=cfg|dict(max_cost="0.000001"))
        except BudgetExceededError: pass
        else: raise AssertionError("budget")
        assert before==len(mock.requests) and old==len(ledger.read_bytes().splitlines())
        n=len(sent())
        again=pydelity.run(pdf,config=cfg)
        print("restored",[(x.agent,x.reviews) for x in sent()[n:]],len(ledger.read_bytes().splitlines())-old)
        assert [x.reviews for x in sent()[n:]]==["outliner","proposer","projector"]
        assert old+3==len(ledger.read_bytes().splitlines()) and again.domain and pydelity.load(out).domain==again.domain
        assert not counts(cfg)
        restored=read(index)
        for k in chosen: assert restored["outputs"][k]["requests"][0]==raw["outputs"][k]["requests"][0]
        n=len(mock.requests)
        pydelity.run(pdf,config=cfg)
        assert n==len(mock.requests)
        print("unchanged repeat free")
```

```python
import re, hashlib, typing
from scripts import generate_reference_docs as g
from pydelity.extracting.schemas import PageAnswer, TextOnlyPageAnswer, PageOriginal
from pydantic import BaseModel, PydanticUndefinedAnnotation
pages = {}
class Sink:
    def mkdir(self, **kw): pass
    def __truediv__(self, name):
        class Target:
            def write_text(self, text, **kw): pages[name] = text
        return Target()
    def glob(self, pattern): return []
    def relative_to(self, root): return "memory"
g.OUTPUT_DIR = Sink()
print("Initially complete",PageOriginal.__pydantic_complete__)
assert g.main()==0 and len(pages)==21
assert typing.get_args(PageOriginal.model_fields["answer"].annotation)==(PageAnswer,TextOnlyPageAnswer)
def digest():
    return hashlib.sha256(b"".join(n.encode()+b"\0"+v.encode() for n,v in sorted(pages.items()))).hexdigest()
d = digest()
assert g.main()==0 and d==digest()
print(d)
links = 0
for name, value in pages.items():
    assert not any(word in value for word in ("ForwardRef(", "NoneType"))
    heads = [re.sub(r"[^\w\- ]","",h.lower()).replace(" ","-") for h in re.findall(r"^#+ (.*)$",value,re.M)]
    refs = re.findall(r"\]\(#([^)]+)\)",value)
    assert all(heads.count(h)==1 for h in refs), (name,[h for h in refs if heads.count(h)!=1])
    links += len(refs)
print("links",links)
page=pages["page-json.md"]
lines=page.splitlines()
print([s for s in lines if s.startswith(("- "+chr(96)+"answer"+chr(96),"## "+chr(96)+"original.answer")) or "(null;" in s])
print("sections", page.count("\n## "), "fields",page.count("\n- "+chr(96)))
assert "(#originalanswer)" in page and "(#originalanswer-textonlypageanswer)" in page
assert sum("(null;" in s for s in lines) == 8
class Late(BaseModel):
    values: list["Late | Leaf"]
class Leaf(BaseModel):
    value: str
body = g._models_page_body(Late, "root", {})
assert body.count("## ")==2 and "(#root)" in body and "(#values)" in body
class Broken(BaseModel):
    wrong: "NeverBound"
g.Uploads=Broken
pages.clear()
try: g.main()
except PydanticUndefinedAnnotation as exc: assert "NeverBound" in str(exc) and not pages
else: raise AssertionError
print("recursive and missing reference passed")
```

### Spending checks at `dac60c2`

On 2026-12-28 I used the repository root, Python 3.13.9, Darwin 27.2.0
arm64 and the same locked environment as at `484b6fd`. The guarded suite
command under **Commands for the maintenance review** ran unchanged.
Exit 0, 707 passed, 48 warnings in 147.47 s. All four new scenarios ran.
The six replay tests and four permission tests stayed excluded. All
amounts here are simulated USD. No private PDF, live provider or recovered
content was used.

**Replaced reviews and the limit**

I ran the public entry points on temporary blank PDFs with the same
guard and stand-ins. At each split I compared the unsent jobs in the
two maps. At admission I checked what was left after removing the
job actually sent. Each of the four-page replacements left only two
survey requests and their two reviews at a combined 0.569740.

| Earlier reviews | Prior spend | Cap and observed result | Spend after success |
| --- | ---: | --- | ---: |
| Two halves | 0.072 | 0.641739 stopped twice. 0.641740 paused normally. | 0.168 |
| Four individual pages | 0.120 | 0.86 paused normally. Every old review had different bounds from the replacements. | 0.216 |
| Whole | 0.048 | 0.617739 stopped twice. 0.617740 paused normally. | 0.144 |
| Whole with higher usage | 0.072 | 0.641739 stopped twice. 0.641740 paused normally. | 0.216 |
| Two halves, no new split | 0.072 | 0.75 ran one survey and both reviews. | 0.144 |

The successful split cases each sent the refused whole request followed
by survey, review, survey, review. At each lower limit only the rejected
whole request went out. The warning gave the revised total and the ledger
was unchanged. Each completed survey was then reusable without traffic.

On eight pages the first replacement left all five jobs for the other
half. Cutting only one review left three sibling reviews. Seven nested
cuts finished in order. With eight previously saved single pages,
a change of instructions sent eight producers and eight reviews without
claiming any new cut. All four returned the same result without another
request on repeat.

**Exact diagnostic**

Use the opening shell line and Python prefix described under **Two
current-source checks for F-044** through the return in `calls`, followed
by this body and the closing `PY`. Exit 0. My first attempt exited 1
at `cuts[0]` in the four-review case. I had applied the lower-limit loop
to that case too. Its initial plan plus prior spend was 0.736460, so a
cap of 0.689739 stopped it before any split. The command below uses
the original 0.86 control for that case.

```python
    D = Decimal
    split, admit = b._Grant._split, b._Grant._admit
    cuts = []
    def on_split(g, parent, **options):
        before = g._pending | g._parts
        result = split(g, parent, **options)
        assert not g._pending.keys() & g._parts.keys()
        cuts.append((parent, before, dict(g._pending), dict(g._parts), g._expected()))
        return result
    def on_admit(g, request):
        before = g._pending | g._parts
        admit(g, request)
        if request.step == "survey":
            before.pop(request.job, None)
            assert before == g._pending | g._parts
    patch.setattr(b._Grant, "_split", on_split)
    patch.setattr(b._Grant, "_admit", on_admit)
    opts = dict(check_retries=0, max_output_tokens=2000, effort="low", verify=True)
    new = dict(survey=dict(opts, instructions="Use the new guidelines."))
    pdf = blank(4)
    for name, old, limit, prior, boundary, cap in [
        ("same",2,2,".072",".641740",".75"),
        ("finer",1,2,".120",".689740",".86"),
        ("whole",4,2,".048",".617740",".75"),
        ("matched",4,2,".072",".641740",".75"),
        ("nocut",2,4,".072",None,".75")
    ]:
        changed = False
        extra = dict(input_tokens=4500, output_tokens=900) if name=="matched" else {}
        m = start(answers=[answer()], survey_verdicts=[verdict()], **extra,
                  too_long=lambda s: s.pdf_pages>limit if changed else s.agent=="verifier" and s.pdf_pages>old)
        pydelity.survey(pdf, advanced={"survey":opts}, output_dir=name)
        saved = pydelity.load(name)
        assert saved.accounting.cost_usd == D(prior)
        changed = True
        def attempt(cost):
            n = len(calls(m))
            cuts.clear()
            try:
                status = pydelity.run(pdf, output_dir=name, advanced=new, max_cost=cost).record.status
            except pydelity.BudgetExceededError:
                status = "blocked"
            view = pydelity.load(name)
            sent = calls(m)[n:]
            print(name, cost, status, len(sent), view.accounting.cost_usd)
            if boundary:
                _, before, pending, parts, total = cuts[0]
                assert len(before)==4//old and not pending and len(parts)==4
                assert total==D(".569740") and total+D(prior)==D(boundary)
            if status=="blocked":
                assert sent==[("surveyor",400)] and view.ledger==saved.ledger
                warnings_=[w for w in view.record.warnings if w.code=="max_cost_exceeded"]
                assert D(str(warnings_[-1].details["projected_usd"]))==D(boundary)
            else:
                assert sent == ([("surveyor",400)] + [("surveyor",200),("verifier",200)]*2 if boundary
                                else [("surveyor",200),("verifier",200),("verifier",200)])
            return status
        if boundary and name!="finer":
            for _ in range(2):
                assert attempt(D(boundary)-D(".000001"))=="blocked"
        assert attempt(D(cap if name=="finer" else boundary or cap))=="paused"
        n = len(m.requests)
        pydelity.survey(pdf, output_dir=name, advanced=new, max_cost=cap)
        assert len(m.requests)==n
    pdf = blank(8)
    for name, oldlimits, newlimits, retained in [
        ("other", (4,1),(2,2),5), ("review", (8,2),(8,1),3),
        ("nested", (8,1),(2,1),0), ("planned", (1,1),(1,1),None)
    ]:
        limits = oldlimits
        m=start(answers=[answer()], survey_verdicts=[verdict()],
                too_long=lambda s:s.pdf_pages>limits[int(s.agent=="verifier")])
        pydelity.survey(pdf, output_dir=name, advanced={"survey":opts})
        limits=newlimits
        cuts.clear()
        n=len(calls(m))
        result=pydelity.survey(pdf, output_dir=name, advanced=new)
        sent=calls(m)[n:]
        if retained is None:
            assert not cuts
        else:
            assert len(cuts[0][2])==retained
            if name=="review":
                assert all(p.agent=="verifier" for p,*_ in cuts)
        assert sum(status==200 for _,status in sent)==8//limits[0]+8//limits[1]
        assert sum(r.last_page_index-r.first_page_index+1 for r in result.ranges)==8
        n=len(m.requests)
        assert pydelity.survey(pdf, output_dir=name, advanced=new)==result
        assert len(m.requests)==n
        print(name, len(cuts), "splits", len(sent), "attempts", len(result.ranges), "ranges")
```

**A correction that changes a later price**

Using the same prefix and closing `PY` as the exact diagnostic, I ran
the body below. Exit 0. I saved two ranges of two pages, changed the
instructions, refused the cost, then restored the old instructions.
The earlier survey still loaded without a request. Next I forced only
the first range to split again and changed the second one-page answer
at review. Adding or removing 4,000 characters at USD 4 per million
estimated input tokens moved the next two-page price by USD 0.004
each way. The actual prompt followed the correction. Each folder ended
with ten ledger entries, four earlier and six new. Both load and repeat
returned the same result without traffic.

| Stand-in | Shorter prefix | Longer prefix |
| --- | ---: | ---: |
| Anthropic Opus 5.5 | 0.076568 | 0.080568 |
| Google Gemini 4 Neon | 0.023256 | 0.027256 |
| OpenAI GPT-6.3 Astra | 0.062296 | 0.066296 |

I observed the earlier price while the first range was being replaced
and the new price at admission of pages 3–4. This isolates O-11. The
next job keeps its identity even though the text it will receive changes.

```python
    pdf = blank(4)
    opts = dict(verify=True, check_retries=0, max_output_tokens=5000)
    later = b._Job(agent="surveyor", target="pages 3 to 4 (indexes 2 to 3)")
    seen = []
    admit = b._Grant._admit
    def trace(g, req):
        seen.append((req.job, g._pending.get(later)))
        admit(g, req)
    patch.setattr(b._Grant, "_admit", trace)
    for model in ("anthropic:claude-opus-5-5","google:gemini-4-neon","openai:gpt-6.3-astra"):
        base = dict(models={model:dict(input_usd_per_mtok="4",output_usd_per_mtok="0")})
        old = dict(base, survey=opts)
        new = dict(base, survey=dict(opts,instructions="New survey."))
        for grow in (True, False):
            folder = model.split(":")[0]+str(grow)
            args = dict(output_dir=folder, model=model)
            cut = False
            def reject(size):
                global cut
                if size.pdf_pages>2:
                    return True
                if cut and size.pdf_pages==2:
                    cut=False
                    return True
                return False
            short = answer(notes=["unit"])
            long = answer(notes=["unit"+"ABCD"*1000])
            before, after = (short,long) if grow else (long,short)
            correction = verdict(("other","Change the note.",1), corrected=after)
            m = start(answers=[before,answer(),answer(),before,answer()],
                      survey_verdicts=[verdict()]*3+[correction,verdict()],too_long=reject)
            original = pydelity.survey(pdf, advanced=old, **args)
            n = len(m.requests)
            with pytest.raises(pydelity.BudgetExceededError):
                pydelity.survey(pdf, advanced=new, max_cost="0.001", **args)
            assert pydelity.survey(pdf, advanced=old, **args)==original and len(m.requests)==n
            seen.clear()
            cut = True
            survey = pydelity.survey(pdf, advanced=new, max_cost="5", **args)
            good = [r for r in m.requests[n:] if r.route=="model" and r.status==200]
            assert [r.agent for r in good]==["surveyor","verifier"]*3
            assert any("ABCD"*3 in t for t in good[4].texts)==grow
            prices = [v for _,v in seen if v is not None]
            print(folder, prices, len(pydelity.load(folder).ledger))
            assert prices[-1]-prices[0]==Decimal(".004")*(1 if grow else -1)
            count=len(m.requests)
            assert pydelity.load(folder).survey==survey
            assert pydelity.survey(pdf, advanced=new, **args)==survey
            assert len(m.requests)==count
```

**What changed in the forecast and the authority to send**

Source references below are under `src/pydelity/` at `1c5d945`.

- `surveying/survey.py:778–850,2086–2136` associates a producer with
  all reviews of its answer. The first cut gets those pending targets
  by unit identity. A cut of one review preserves its neighbors.
  `_InRanges.each` at 283–365 gives subsequent cuts their own bounds.
  In `costs/budget.py:421–446,593–631,1541–1561` the locked revision
  removes the displaced prices from both maps, installs both child
  forecasts and checks the total. The chain path still clears only its
  own unit. Deferred costs stay in the forecast without enabling sends.
- `providers/ledger_model.py:1110–1187,1430–1469` and
  `surveying/survey.py:436,493,539,1306–1347,1776` distinguish a
  planned range from a new fallback. The former consumes its named job.
  A new survey cut must be disclosed and have an unsent child price.
  A transport change requires a previous attempt. Model, pages, role,
  request fingerprint, retry allowance and original consent still
  constrain admission at `costs/budget.py:265–385`. The later split
  condition at `surveying/survey.py:883–940` covers ranges that a new
  answer could invalidate without charging them up front. I checked
  this against the chain and survey conditions in `pipeline/runner.py`.
- `surveying/survey.py:186–230,337–364,500–560` measures the submitted
  proposal for its verifier and carries clipped or corrected answers
  into the remaining cuts. Only pending children can be repriced
  (`costs/budget.py:543–560,1507–1519`). With one left the next
  reservation checks the actual request before dispatch. It also counts
  the remaining forecast, holds and earlier spend (1423–1464,1596–1648).
  After a saved unit settles, `_finish_survey` at 1350–1375 compares
  later jobs **and** their earlier answers and revises the plan before
  the next dependent request. This covers equal bounds and changed text.
- I rechecked the other two maintenance changes against the earlier
  **DEV-084 and DEV-085** inspection below. The ordering, eligibility,
  omissions and review grouping in `assembling/wording.py:493–574`
  still leave language and exact source and styled target keys to their
  callers. `utils/fingerprints.py:242–245` distinguishes different
  batches with the same number. The actual proposal, ordered findings
  and independent producer and reviewer evidence in `utils/answers.py`
  still reach the outline and schema checks in their own request forms.
  Neither the selection code nor its inputs changed. The prior selection
  diagnostic, provider comparisons and fresh suite support those paths.

**Strength of the checks**

Developer's 703 passing guarded tests preceded the new cases. Tester
ran 707 on **each** of Python 3.13.9 and 3.14.10, the latter with the
built wheel, on macOS. I checked the four new scenarios in
`tests/pydelity/test_context_window.py:618–761`. The first pair prices
each successful call at one dollar, asserts the rejected parent,
the exact order of subsequent attempts and the spend on both sides
of a cap. The refusal alone also passes on the broken version. The
third compares planned calls, actual sends, page order and free reuse.
The fourth observes successful requests with long and short notes.
It suppresses the budget exception and filters failed requests, so I
used the independent traces above to check refusal, warnings, receipts
and the price change directly. The worker and unequal image prices in
`tests/pydelity/costs/test_budget.py:123–190` still expose a swapped
price even when the initial sum matches.

Tester's current **Survey spending after the correction** and **Execution
Evidence** add 18 provider and limit comparisons, 320 settings changes,
360 lost-proof cases, 513 sends, a later cut, upload loss, CLI decisions,
cancellation and 94 single-page ranges. These challenge lost sibling
prices, unauthorized growth and failures in earlier controls F-016,
F-017, F-039 and F-042. Of 192 interruptions, 54 left an uncertain charge
and stopped new work under a cap. A planted omission of one intermediate
check had no visible effect. I traced the separate reservation check
above. The changed-prefix case that forced a later cut used an edited
index. It is evidence about that branch only. No new formal tests or
scenario allocations by Reviewer.

**Inventory cross-check**

Repository root and environment as above. I checked the scope list
against design coverage, verification and the decision table, then
checked the plan, both catalogues, the 18 assignments and the finding
register. The first drafts of this read-only check stopped on two
counting assumptions. AC-001 and AC-002 are design criteria. The
implementation steps start at AC-003. The result column repeats I-60
in a note on Q-1. I compared only the entries column. Corrected command
below, exit 0. It returned 35 criteria, 85 completed steps, 18 batches,
77 assignments, 27 additions, 43 resolved findings and one open on entry.
After reassessment the same check found all 44 resolved.

```sh
.venv/bin/python -B -c '
import collections, pathlib, re
cycle="improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c"
root=pathlib.Path(".standards/docs")
s,a,d,t,r=[(root/name).read_text() for name in (
    f"scope/{cycle}.md",f"specs/{cycle}.md",f"development/{cycle}.md",
    f"verification/{cycle}.md",f"reviews/{cycle}/implementation.md")]
ac=re.findall(r"^- \x60(AC-\d+)\x60:",s,re.M)
assert ac==[f"AC-{i:03d}" for i in range(1,36)]
for doc in [a.split("## Acceptance Coverage")[1].split("## Components")[0],
            t.split("## Acceptance Evidence")[1].split("###")[0],
            r.split("### Decision at ")[1].split("###")[0]]:
    assert set(re.findall(r"\bAC-\d+\b",doc))==set(ac)
assert set(re.findall(r"\bAC-\d+\b",d.split("## Plan Notes")[0]))==set(ac[2:])
steps=re.findall(r"^### (DEV-\d+) .*?^\x60Status\x60: \x60(\w+)",d.split("## Plan Notes")[0],re.M|re.S)
assert sorted(steps)==[(f"DEV-{n:03d}","DONE") for n in range(1,86)]
catalogues=[pathlib.Path("artifacts",name).read_text() for name in
            ("issues_to_fix.md","issues_validation.md")]
for report in catalogues:
    assert sorted(re.findall(r"^### (I-\d+)\b",report,re.M))==[f"I-{i:02d}" for i in range(1,87)]
primary=d.split("### Primary assignments")[1].split("[The interruption controls]")[0]
batches=re.split(r"^- \*\*Batch \d+ · ",primary,flags=re.M)[1:]
table=t.split("### Corrective batches")[1].split("### Survey spending")[0]
rows=re.findall(r"^\| (\d+) .*?$",table,re.M)
assert rows==list(map(str,range(1,19))) and len(batches)==18
def entries(x):
    return sorted(re.findall(r"\bI-\d{2}\b",x))
seen=[]
for n,batch in enumerate(batches,1):
    row=next(line for line in table.splitlines() if line.startswith(f"| {n} "))
    assert entries(batch)==entries(row.split("|")[2])
    seen+=entries(batch)
assert len(seen)==len(set(seen))==78 and entries(batches[1])==["I-12"]
extra=entries("\n".join(re.findall(r"  - User rework.*?(?=\n  - |\n- |\n\n)",primary,re.S)))
state=pathlib.Path(".standards/STATE.md").read_text()
assert extra==entries(state.split("user-requested cases")[1].split("Use the 18")[0])
assert len(extra)==len(set(extra))==27
assert set([f"I-{i:02d}" for i in range(1,87)])-set(seen)==set("I-06 I-11 I-24 I-46 I-49 I-50 I-51 I-54".split())
findings=re.findall(r"^### (F-\d+) .*?^\x60Severity\x60: \x60P\d\x60 \x60Status\x60: \x60(\w+)",r,re.M|re.S)
assert sorted(f for f,v in findings)==[f"F-{n:03d}" for n in range(1,45)]
print(len(ac),len(steps),len(batches),len(seen)-1,len(extra),collections.Counter(v for f,v in findings))
'
```

### Independent review at `484b6fd`

On 2026-12-28 from `/Users/tzz/Projects/private/idi/pydelity` on
Darwin 27.2.0 arm64, I used Python 3.13.9 in `.venv`, pytest 9.2.0,
PyMuPDF 2.1, pydantic-ai-slim 2.82.0, genai-prices 0.4.0 and OpenAI
3.73.0. I compared the 15 modules and the added test against the earlier
pass, including how unchanged code prepares prompts, checks the original
and any correction, records the actual request and loads the chosen files.
I checked both issue reports and the decisions against the later scope,
spec and recovery notes. Source paths below are under `src/pydelity/`.

**Who checked what**

- Developer recorded the individual step comparisons, the combined
  seven-stage provider rotations and 702 guarded tests before the new
  scenario. The source diff matches the final Developer checks.
- Tester reports 703 plus ten separately authorized recovery cases on
  each of Python 3.13.9 and 3.14.10, 124 doctests and one skip each,
  static checks, offline build and 19 wheel checks on each. I assessed
  the role and output checks in the suite, the paired source comparisons,
  eight estimates, restart evidence and fault probes. Two planted faults
  had no observed effect. I checked deferred admission and saved inputs
  directly below. Comparisons test agreement. A shared error can survive.
- My four-worker guarded run passed 703 tests with 47 warnings in
  151.74 seconds, exit 0. The six replay and four individual grant
  cases were excluded. Checked discovery, the strict editable source,
  loopback fixtures, scope of the exclusions, request and ledger
  assertions and reload behavior. The new test is included. My additional
  probes are diagnostics only. Amounts below are simulated USD.

#### DEV-083 and F-044

- `costs/schemas.py:25–48,108` and `costs/budget.py:216–231,482–570,960–987`
  carry the job on its price through execution. Unknown and deferred
  work stays in the total without authorizing a send. A new plan installs
  the new jobs even when its public totals compare equal. Traced the
  seven planners, including independent break judgments, assembly after
  arbitration, corrected translations, separate projection prefixes,
  saved reviewers and PDF or text fallbacks. Retry counts stay with the
  invocation. Admission consumes the named job under the reservation
  lock. Unsent work, holds and receipts are counted separately.
- In `tests/pydelity/costs/test_budget.py:123–190`, one worker, three
  versus two image prices, a narrow warning interval and no further
  sends distinguish a swap even if the initial total agrees. In
  `tests/pydelity/test_context_window.py:472,615` the tests observe a
  clipped review and a refused range separately. Risk 1 compares 24
  cases across providers and concurrency settings. I combined a changed
  producer with *previously split reviews* and a new range split.
- When a producer covers several existing review ranges, replacing the
  producer also replaces those reviews. The survey creates both halves
  and checks the revised plan in `surveying/survey.py:227–270` before
  writing the replacement units. The budget drops an exact review
  target. That works for one review, including a reviewer-only cut.
  Chain updates explicitly clear the affected unit, and full revisions
  replace all current prices. Neither mechanism runs for this survey
  split. F-039 concerned a conditional request count. F-017 concerned
  losing reusable work after refusal. F-042 concerned identical facts.
  None accounts for the obsolete prices here.

All six public cases gave the same results at `64167c2` and on this
checkout, exit 0. “Initial” excludes prior spend. A pause is the normal
successful return after the new survey. The stand-in refused the whole
producer with HTTP 400 in all cases except `no_cut`. Each refusal at the
budget check occurred before the first new child request.

| Case | Previous review pages per call | New page limit | Prior | Initial | Cap | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| same | 2 | 2 | 0.072 | 0.492470 | 0.75 | Stopped twice at 0.921510. Expected 0.641740. |
| finer | 1 | 2 | 0.120 | 0.616460 | 0.86 | Stopped twice at 1.093500. The old and new review ranges have no equal keys. |
| whole | 4 | 2 | 0.048 | 0.440080 | 0.75 | Paused after two producers and two reviews. |
| no_cut | 2 | 4 | 0.072 | 0.492470 | 0.75 | Paused after one producer and two reviews. |
| small | 4 | 2 | 0.048 | 0.440080 | 0.60 | Correctly stopped at 0.617740. |
| large | 2 | 2 | 0.072 | 0.492470 | 0.95 | Paused after two producers and two reviews. |

- On `same` and `finer`, removing the cap in the disposable control
  allowed four successful requests in producer, review, producer, review
  order. The ledger then totaled 0.168 and 0.216 respectively. Repeating
  with the original cap sent nothing.
- In the separate current-source trace, exit 0, the two pairs at
  0.135095 and 0.149775 each totaled 0.569740. The remaining cost just
  after splitting was 0.849510. It still included two old reviews at
  0.139885 each. After each admission it fell to 0.714415, 0.424755,
  0.289660 and zero. Matching review keys consumed two prices on each
  review admission. The trace changed servers and also saw a stale
  upload rejection. The public controls used one server per case and
  reproduced the bad forecast without that extra rejection.
- To isolate prior spend, I increased the simulated usage of each
  earlier whole response to 4,500 input and 900 output tokens. Two
  receipts now cost the same 0.072 as three ordinary ones. With one
  earlier whole review the same four new jobs stopped at 0.641739
  with a projected 0.641740. At exactly 0.641740 and at 0.75 they
  reached the normal pause, ledger 0.216. Exit 0. This also checks
  the per-request holds on the successful path.

#### DEV-084 and DEV-085

- `assembling/wording.py:493–574` indexes eligible members after
  checking the whole submitted batch. Both planners choose the first
  usable value in reviewed, newest and fingerprint order. An omitted
  answer stays reviewable. Null in a plain answer copies the source.
  Missing keys and reviews each retain first-use order. The original
  review keeps all submitted IDs, its number and total.
  `assembling/assembly.py:2584–2632` and
  `translating/translation.py:1194–1340,1599–1660,2319–2357` keep
  language checks, source and styled target identities, request inputs
  and rebuilding after new translations or corrections local.
  The translation, assembly and rerun tests exercise reuse, blanks,
  styles and warnings. Tester risk 2 includes 48 compared values and
  12 stops. F-007 through F-009, F-020 and F-037 through F-038 hold.
- `utils/answers.py:300–326,663–716,908–984` requires matching inputs
  and producer proof, prioritizes the original key, checks the proposal
  digest and reproduces the ordered findings in the reviewer's own
  form. The selected source follows the review through publication.
  `assembling/llm.py:212–283` and `proposing/llm.py:82–150` bind PDF,
  settings, evidence, answer form and permissions to the request.
  `assembling/assembly.py:3522–3620` and
  `proposing/domain_schema.py:1147–1298` still validate their own
  corrections, including the mapping's selected schema. A local schema
  can be current without a model answer. Tester risk 3 covers all four
  independent producer and reviewer forms, changed findings, edits
  and reviewer-only recovery. The fallback and schema tests exercise
  actual request construction with stand-ins.
- My in-memory selection check exited 0. With repeated keys, two tied
  reviewed sources, a blank, an omitted member and a blocked member,
  both indexes scheduled only X then B and the original batches 6 then
  2 for review when enabled. Regional French was eligible for copying,
  a French and English join was not. The matcher preferred the original,
  skipped absent proof, rejected changed findings or a wrong proposal
  and selected another matching form. Synthetic records isolate the
  selection decisions. They do not test stored-file parsing or transport.

#### Commands for the maintenance review

**Guarded suite**

```sh
env PYTHONDONTWRITEBYTECODE=1 PYDANTIC_AI_NO_BANNER=1 .venv/bin/python -B - <<'PY'
import os, tempfile, subprocess, shlex
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    Path(tmp, "review_guard.py").write_text("""import sys
from pathlib import Path
def limit(event, args):
    if event == "socket.connect":
        addr = args[1]
        if not isinstance(addr, tuple) or addr[0] not in ("127.0.0.1", "::1"):
            raise RuntimeError("Only loopback stand-ins allowed")
sys.addaudithook(limit)
import pydelity
import pydelity.extracting.rendering as r
def forbidden(*args, **kwargs):
    raise AssertionError("Recovery disabled for this assessment")
r.replay = r._supplement = forbidden
for p in Path("src/pydelity").rglob("*.py"):
    assert (Path(pydelity.__file__).parent / p.relative_to("src/pydelity")).samefile(p)
""")
    raise SystemExit(subprocess.call(shlex.split(""".venv/bin/python -B -m pytest -q -n 4 -p review_guard --show-capture=no --randomly-seed=484 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings --ignore=tests/pydelity/extracting/test_replay.py --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests"""), env=dict(os.environ, PYTHONPATH=tmp)))
PY
```

**Public comparison for F-044**

The child `-c` argument is shown as a multiline Python string for
readability. The command encoded that same argument as one JSON string
with escaped line breaks. Each import was checked against its source.

```sh
env PYTHONDONTWRITEBYTECODE=1 PYDANTIC_AI_NO_BANNER=1 .venv/bin/python -B -u - <<'PY'
import io, subprocess, sys, tarfile, tempfile
from pathlib import Path
script = """import sys
from pathlib import Path
root=Path(sys.argv[1])
if sys.argv[2]!="worktree": sys.path.insert(0,str(root.parent))
print(sys.argv[2], flush=True)
import sys
from pathlib import Path
def limit(event, args):
    if event == "socket.connect":
        addr = args[1]
        if not isinstance(addr, tuple) or addr[0] not in ("127.0.0.1", "::1"):
            raise RuntimeError("Only loopback stand-ins allowed")
sys.addaudithook(limit)
import pydelity
import pydelity.extracting.rendering as r
def forbidden(*args, **kwargs):
    raise AssertionError("Recovery disabled for this assessment")
r.replay = r._supplement = forbidden
for p in root.rglob("*.py"):
    assert (Path(pydelity.__file__).parent / p.relative_to(root)).samefile(p)
import os, tempfile, warnings
from contextlib import ExitStack, contextmanager
from decimal import Decimal
import pytest
from loguru import logger
from tests import conftest as fixtures
from pydelity.costs import budget as b
warnings.simplefilter("ignore")
with ExitStack() as stack:
    tmp = Path(stack.enter_context(tempfile.TemporaryDirectory()))
    patch = stack.enter_context(pytest.MonkeyPatch.context())
    stack.enter_context(contextmanager(fixtures._no_provider_access.__wrapped__)(patch, tmp))
    start = stack.enter_context(contextmanager(fixtures.mock_providers.__wrapped__)(patch))
    logger.disable("pydelity")
    blank = fixtures.blank_pdf.__wrapped__()
    answer = fixtures.survey_answer.__wrapped__()
    verdict = fixtures.survey_verdict.__wrapped__()
    def calls(mock):
        return [(r.agent, r.status) for r in mock.requests if r.route == "model"]
    pdf = blank(4)
    opts = dict(check_retries=0, max_output_tokens=2000, effort="low", verify=True)
    for label, old_limit, new_limit, cap in [
        ("same",2,2,"0.75"), ("finer",1,2,"0.86"), ("whole",4,2,"0.75"),
        ("no_cut",2,4,"0.75"), ("small",4,2,"0.60"), ("large",2,2,"0.95")
    ]:
        changed = False
        def reject(s):
            return s.pdf_pages > new_limit if changed else s.agent == "verifier" and s.pdf_pages > old_limit
        mock = start(answers=[answer()], survey_verdicts=[verdict()], too_long=reject)
        pydelity.survey(pdf, output_dir=label, advanced={"survey": opts})
        ledger = pydelity.load(label).ledger
        prior = sum(row.cost_usd for row in ledger)
        changed = True
        now = {"survey": dict(opts, instructions="Use the new guidelines.")}
        start_at = len(calls(mock))
        est = pydelity.estimate(pdf,output_dir=label,advanced=now)
        charge = est.steps[0].expected_usd
        def run_once():
            i = len(calls(mock))
            try:
                result = pydelity.run(pdf,output_dir=label,advanced=now,max_cost=cap)
                status = result.record.status
            except pydelity.BudgetExceededError:
                status = "blocked"
            record = pydelity.load(label).record
            details = [w.details for w in record.warnings if w.code=="max_cost_exceeded"]
            return status, calls(mock)[i:], details
        print(label, prior, "first plan", charge, "cap",cap, run_once())
        if label in ("same","finer"):
            print(label, "repeat",run_once())
            i = len(calls(mock))
            result = pydelity.survey(pdf, output_dir=label,advanced=now)
            print("uncapped", calls(mock)[i:], "spent",sum(row.cost_usd for row in pydelity.load(label).ledger))
            i = len(calls(mock))
            pydelity.survey(pdf,output_dir=label,advanced=now,max_cost=cap)
            print("repeat complete", calls(mock)[i:])"""
with tempfile.TemporaryDirectory() as tmp:
    code = subprocess.check_output(["/Library/Developer/CommandLineTools/usr/bin/git","archive","64167c2","src/pydelity"])
    with tarfile.open(fileobj=io.BytesIO(code)) as archive:
        archive.extractall(tmp, filter="data")
    for root, version in [(Path.cwd(), "worktree"),(Path(tmp), "64167c2")]:
        subprocess.run([sys.executable, "-B", "-u", "-c",script,str(root/"src/pydelity"), version],check=True)
PY
```

**Two current-source checks for F-044**

Both used the same opening `env` line with `-B -u -` and closing `PY`
as the public comparison. The bodies each start with the contents of
`review_guard.py` in the suite command, followed by the lines from
`import os, tempfile, warnings` through the return inside `calls` in
the public comparison. Append the following body for the trace.

```python
    pdf = blank(4)
    opts = dict(check_retries=0, max_output_tokens=2000, effort="low", verify=True)
    first = start(answers=[answer()], survey_verdicts=[verdict()],
                  too_long=lambda s: s.agent=="verifier" and s.pdf_pages>2)
    pydelity.survey(pdf, output_dir="out", advanced={"survey":opts})
    print("original", calls(first))
    second = start(answers=[answer()], survey_verdicts=[verdict()],
                   too_long=lambda s: s.pdf_pages>2)
    opts["instructions"]="Use the new guidelines."
    def inspect(g, label):
        print(label, "remaining", g._expected(), "pending", list(g._pending.items()), "split", list(g._parts.items()))
    split, admit = b._Grant._split, b._Grant._admit
    def show_split(g,*a,**kw):
        e = split(g,*a,**kw)
        print("new split group", e.expected_usd)
        inspect(g, "after split")
        return e
    def show_admit(g, request):
        admit(g,request)
        inspect(g,"reserved " + str(request.job))
    patch.setattr(b._Grant,"_split",show_split)
    patch.setattr(b._Grant,"_admit",show_admit)
    pydelity.survey(pdf,output_dir="out",advanced={"survey":opts})
    print("new",calls(second))
    print("total",sum(x.cost_usd for x in pydelity.load("out").ledger))
```

For the equal-spend check append this body to the same prefix.

```python
    pdf = blank(4)
    opts = dict(check_retries=0, max_output_tokens=2000, effort="low", verify=True)
    for label, cap in [("below","0.641739"),("equal","0.641740"),("above","0.75")]:
        changed = False
        mock = start(answers=[answer()],survey_verdicts=[verdict()],input_tokens=4500,output_tokens=900,
                     too_long=lambda s: changed and s.pdf_pages>2)
        pydelity.survey(pdf,output_dir=label,advanced={"survey":opts})
        prior = sum(x.cost_usd for x in pydelity.load(label).ledger)
        assert prior==Decimal("0.072")
        changed = True
        i = len(calls(mock))
        try:
            status = pydelity.run(pdf,output_dir=label,max_cost=cap,
                advanced={"survey":dict(opts,instructions="Use the new guidelines.")}).record.status
        except pydelity.BudgetExceededError:
            status = "blocked"
        result = pydelity.load(label)
        print(label, cap, status, prior, calls(mock)[i:], sum(x.cost_usd for x in result.ledger),
              [w.details for w in result.record.warnings if w.code=="max_cost_exceeded"])
```

**Wording and review selection**

My first attempt exited 1 at the D assertion. I had put an invalid
null into the translation stand-in. `TranslatedText.translation`
requires a string. That attempt used `translation=v` and
`assert found["D"].given == (index is w.plain_index)` in place of
the two corresponding expressions below. I kept null in the plain
answer and supplied a string for translation. Both checks passed.

```sh
env PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 PYDANTIC_AI_NO_BANNER=1 .venv/bin/python -B -c 'import sys
def stop(event, args):
    if event == "socket.connect":
        raise AssertionError("offline")
sys.addaudithook(stop)
from types import SimpleNamespace as N
from pydelity.assembling import wording as w
from pydelity.translating import translation as t
from pydelity.utils.answers import _PdfSubmission, _matching_pdf_review, prompt_hash
def text(s, tags=("en",)):
    return w.Text(text=s, language=tags[0], source_languages=list(tags), styles=[],
        plain=None, plain_styles=[], translation=None, translation_styles=[],
        translation_plain=None, translation_plain_styles=[])
def saved(keys, vals, n, reviewed=False, blocked=()):
    sent = w.plain_batches(styles=False, texts=[(k, text(k)) for k in keys])[0].texts
    batch = w.PlainBatch(number=n, total=7, styles=False, texts=sent)
    kept = [N(id=s.id, plain=v, plain_styles=None, translation="word" if v is None else v, translation_styles=None)
            for s,v in zip(sent,vals)]
    file = N(inputs=N(texts=sent), kept=N(texts=kept), answered_at=n,
             verification=True if reviewed else None)
    return w.CheckedBatch(batch=batch, file=file, original=file, checks=[], shown="",
                          blocked=frozenset(blocked))
a = dict(old=saved("ACD",["ok","kept",None],2), new=saved("ABE",["  ","bad"],6,False,["t2"]),
         z=saved("CF",["verified"],1,True), y=saved("C",["tie"],1,True))
for index in [w.plain_index,t._translation_index]:
    found = index(a)
    assert {k:v.fingerprint for k,v in found.items()} == dict(A="old",C="z",D="old",E="new",F="z")
    assert found["C"].value=="verified" and found["A"].value=="ok" and not found["E"].given
    assert found["D"].given and found["D"].value == (None if index is w.plain_index else "word")
    for verify in [False,True]:
        seq = [(k,text(k)) for k in "EXABDXCFBA"]
        batches,reviews = w.plan_batches(answers=a,found=found,styles=False,texts=seq,verify=verify)
        assert [[s.key for s in b.texts] for b in batches]==[["X","B"]]
        assert list(reviews)==(["new","old"] if verify else [])
        if verify:
            assert reviews["new"] is a["new"] and (reviews["new"].batch.number,reviews["new"].batch.total)==(6,7)
            assert [s.id for s in reviews["new"].batch.texts]==["t1","t2","t3"]
assert t._in_language(text("x",("fr","fr-CA")),translate_to="fr")
assert not t._in_language(text("x",("fr","en")),translate_to="fr")
print("wording OK")
orig=N(fingerprint="own",answer=dict(x=1),checks=[N(name="check",failures=["a","b"])])
def render(answer,*,failures):
    return prompt_hash(answer, failures)
def prompt(*,as_text,review):
    return prompt_hash(as_text,review)
def source(form, shown=None):
    review=N(pdf_sha256=None if form else "pdf")
    p=prompt_hash(orig.answer)
    q=prompt(as_text=form,review=shown or render(orig.answer,failures={"check":["a","b"]}))
    return _PdfSubmission(file=N(verification=review),records=[None,N(proposal_sha256=p,prompt_sha256=q)])
def pick():
    return _matching_pdf_review(original=orig,render=render,request=N(_prompt=prompt),sources=sources)[0]
sources=dict(other=source(False), stale=source(True,"old"), own=source(True))
assert pick()=="own"
sources["own"].records[1]=None
assert pick()=="other"
orig.checks[0].failures.reverse()
assert pick() is None
orig.checks[0].failures.reverse()
sources["other"].records[1].proposal_sha256=prompt_hash(dict(x=2))
assert pick() is None
sources["after"]=source(True)
assert pick()=="after"
print("review OK")'
```

### Reassessment at `64167c2`

On 2026-12-28 I worked from `/Users/tzz/Projects/private/idi/pydelity`
on Darwin 27.2.0 arm64. Python 3.13.9 in `.venv`, pytest 9.2.0, PyMuPDF
2.1, pydantic-ai-slim 2.82.0, genai-prices 0.4.0, OpenAI 3.73.0.
The strict editable install matched 106 Python source files by file
identity. The entry workflow check passed. These are Reviewer checks.
Tester owns the independent formal evidence.

#### Current suite and inspection

```sh
.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings --ignore=tests/pydelity/extracting/test_replay.py --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant --deselect=tests/pydelity/extracting/test_extraction.py::test_an_authorized_page_sends_its_supplement_after_the_clean_page_to_both_models --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests
```

Exit 0, 702 passed, 47 warnings, 148.48 s. The six replay cases and four
individual grants were excluded. I checked the test fixture limits,
loopback routing, discovery and the assertions on actual requests,
response rows, outputs and reload. No new test allocation. The counted
authorized fixture results come only from Tester's 2026-12-28 execution
on 3.13 and 3.14. The earlier accidental fixture runs supply no evidence.

- Inspected the source and test changes since `3bf3db2` against the full
  cycle and current staged verification. Checked the exact scope, design,
  plan, context, approval, cycle and issue identities above. Compared
  `git diff 98405ac 64167c2 -- scripts src | shasum -a 256` and
  `git diff 5500f10 -- tests | shasum -a 256`. Both match the return.
  The catalogue count uses the Entries column only. Counting the Result
  column as well initially double-counted Q-1's mention of I-60. Joining
  wrapped assignment lines retained the final I-78. The corrected
  comparison passed for all batches and all 35 IDs in the four inputs.
- I compared the changed fixtures with the claims they observe. In
  particular a drawn radio border, valid table geometry, actual upload
  provenance and conditional counts make those inputs meaningful.
  The concurrent limit assertion still tests refusal. A canceled request
  can independently produce an incomplete-history warning. Tester's
  earlier seven injected faults support sensitivity in these areas.
  The current suite supersedes previous pass counts.
- Checked the distinction between acquisition proof, actual model input,
  terminal decision and published file. `utils/answers.py` matches
  evidence and request separately from `_select_answer`. Traced this
  through survey ranges, extraction, the independent judgments and
  arbiter, chain replay, outline, wording members, schema and windows.
  Checked that revalidation precedes selection and reconstruction precedes
  merge. A surviving review must still match what was shown. A saved
  receipt alone cannot prove a usable answer. Checked pending renames
  and paired writes in `pipeline/current.py`, temporary writes in
  `utils/files.py`, worker snapshots and ledger admission and settlement.
- Developer's DEV-018 mixed rotations and Tester's three risk comparisons
  complement the suite. The first covers each provider at each of the
  seven steps with optional review. The second compares 25 and 50
  planned first attempts to dispatch, changed wording batches and
  proposal and review matching across PDF and text. On this revision
  Tester recorded 184 successful resumes around 92 replacements, 68
  folder checks and 35 between-call checks. On 96 blank pages, a free
  repeat opened 300 files in 8.8 seconds against 66,966 opens
  in 22.6 seconds on the old path.

#### Reviewer observations

- **AB, AF, AG, AJ, AK, AO and AL3.** The first AB and the combined
  run each exited 0. No caught case errors. The initial empty unoutlined
  control had no visible negative evidence. Adding a border supplied the
  visible negative control. Under a cover the two states produced identical
  samples at 72, 144, 200 and 300 dpi, no state in either prompt, identical
  saved and repeated pages per case and zero new requests. The visible
  pair differed. AF retained the unchanged first break when restoring
  page three and hid it on changed instructions or verification. AG and
  AJ compared valid joins against lost sources. AK and AO reached the
  diagnostic and reload paths. AL3 recorded the conditional extra work.
  Individual results are in the finding reassessments.
- **AC, Z and AA.** The combined process exited 0 with one caught
  `FileExistsError` in AC. The first `valid` folder already held the
  ledger control. The incomplete append, budget, input protection,
  invalid UTF-16 and duplicate-name cases had run. Both invalid edits
  withheld schema notes and domain. Execution stopped with no sends.
  Restoring the bytes cost nothing. AC did **not** reach its formatting
  or missing-index cases. Automatic approval review rejected a retry
  because the script creates relative folders and would delete a test
  index. I left those two cases to source inspection and Tester's
  independent folder and between-call evidence. Generation proof is
  required before implicit selection. Formatting alone leaves the
  canonical dependency unchanged. This is sufficient to assess both
  cases without another destructive diagnostic.
- Z and AA ran to completion separately within that process. All four
  cancellations and five failures after survey reuse had no sends and
  withheld unchecked work. A fresh survey sent once before failure.
  Repeating unchanged settings after either failure path sent nothing.
  Changing neighbors required both pages. Changing language required
  only translator and simplifier. A supplied schema needed only the
  mapper. Styles also refreshed dependent work. Completed resumes matched
  reload and the cancellation estimates left the index unchanged.
- **AE, AI and AM.** First combined run exited 1 because my local retry
  stand-in omitted `max_retries`. Adding the current field gave exit 0.
  The optional SKU example does not establish equality of a required
  key. I used Numbers to exercise the supported required form. Both
  list quotes carried two supports. Matching adjacent styles coalesced
  without printed markers. All six ambiguous contributor orders agreed.
- **Numbers, Merge and Selection.** Each exited 0. Duplicate escaped
  names, overflow and a fraction losing precision failed decoding and
  gave safe rejected corrections. Both spellings of 9007199254740993
  retained the exact integer. Two failed copies stayed separate. User
  `$n` values 1,1,2 yielded three unique IDs. Both citation modes
  matched decimal comma, Arabic and fullwidth examples and scientific
  notation. They left unsupported signs, percentages and grouping
  marks for review. A bare malformed copy gave no support.
  Missing or blank exclusion reasons gave `not_placed`. A real reason
  gave `left_out`. The possible required arrays filled together, an
  impossible branch stayed invalid. Both array key orders resolved to
  distinct AB and BA records. The two conflicting values cited pages
  2 and 4 separately. Only the retained value credited page 2.
  A new strict cause or extra occurrence required a producer. An early
  or missing record could not prove exhaustion. An exhausted occurrence
  survived changed prose. A passing correction supplied the
  result. A bad correction left an eligible original and a failed verdict.
  A stale required review needed only the reviewer on that original.
- **E.** Reran the historical E command unchanged, exit 0. Checked output
  digests and non-disclosing counts only. The four source hashes still
  start `3ccebc38365d`, `a518eea1cb7e`, `5e02f4480c74`, `f1ec425e569a`
  in E order. All 14 original Astra rows remain unpriced (ledger
  `7ecec2d0e234e915`). Independently subtract reads and writes from
  input, then use USD 8, 0.40, 10 and 40 per million ordinary input,
  read, write and output tokens respectively. All fit the short tier with
  the design's 30-minute cache write assumption.
  Both price paths agreed per response. Survey, extraction, page breaks,
  assembly, schema and projection give USD 0.183210, 0.758501,
  0.422102, 0.403858, 0.232280 and 0.189250. Total USD 2.189201.
  This is a recalculation. It establishes no invoice amount.

| Earlier approved Opus folder | Index / root ledger prefixes | Rows | Last run review setting / issues | USD last run / folder |
| --- | --- | ---: | --- | --- |
| `handwritten_ro` | `a3795df7bd419eeb` / `cf288e2df1bb5d71` | 59 | on / 23 | 10.902039 / 10.902039 |
| `imnci_p60` | `6bff5525d1f08e3a` / `c3164c53bf6adf07` | 237 | off / 374 | 37.618836 / 40.795791 |
| `get_photo_p7` | `a330a7820a17df51` / `1dfcbe93bee3397c` | 57 | on / 5 | 6.622497 / 7.368099 |

#### Diagnostic command record

I used `.venv/bin/python -B -c '<body>'` from the same root, each body
a single shell argument. To avoid copying earlier commands, the references
below identify their literal source lines in the historical Checks and
Results section beginning at `3bf3db2`. Use original line endings, count
from zero and exclude the upper endpoint. Each replacement in the same
block refers to the original line numbers. The bodies describe the
executions, including the incomplete one.

- E uses the earlier E shell block verbatim. The temporary checks used
  A's Python prefix through `canned=...` plus the following five lines.

```python
    from pydelity.extracting import rendering
    def no_supplement(*args,**kwargs):
        raise AssertionError("No supplementary views")
    p.setattr(rendering,"replay",no_supplement)
    p.setattr(rendering,"_supplement",no_supplement)
```

- First body after the prefix was `ab0`. Second was `ab af ag aj ak ao al`
  in that order. Third was `ac z aa`. For each name in the second and third
  bodies I used the following wrapper, substituting the name in double
  quotes and indenting each original body four more spaces. Each case
  stayed inside the fixture's temporary directory.

```python
    print("name")
    (temp/"name").mkdir()
    p.chdir(temp/"name")
    try:
        # body
    except Exception as error:
        import traceback
        traceback.print_exc(limit=3)
```

- `ab0` and `ab` start from AB. `af`, `ag`, `al`, `ac`, `z` and `aa`
  start from AF, AG, AL3, AC, Z and AA. `aj` and `ak` each start with
  AG[:4] followed by AJ or AK respectively. `ao` starts with AG[:4],
  AK[:4], the first line of the AO2 amendment, then AO. `proj` is a
  separate body without the temporary prefix, concatenating AE, AI and
  AM in that order. Its initial failed run omitted `max_retries=2,`.
  The remaining lines are unchanged from the named blocks.

```text
@@ ab0[2:3]
    for cover in (False,True,'clipped'):
@@ ab0[15:16]
                if cover=='clipped':
                    page.set_cropbox(m.Rect(65,0,200,150))
                elif cover:
@@ ab[2:3]
    for cover in (False,True,'clipped'):
@@ ab[13:13]
                w.border_width=1
                w.border_color=(0,0,0)
@@ ab[15:16]
                if cover=='clipped':
                    page.set_cropbox(m.Rect(65,0,200,150))
                elif cover:
@@ ab[35:35]
            saved=pydelity.load(label)
            n=len(mock.requests)
            again=pydelity.extract(path,output_dir=label,recover_obscured=False,advanced={"extraction":{"verify":True}})
            print("reuse",len(mock.requests)-n,pages==again==saved.pages)
@@ ag[8:9]
    for key in ("base","swap","within","span","headers","repeat","negative"):
@@ ag[14:14]
        if split:
            pages[1]["items"][0]["box"]=[10,10,990,990]
@@ ag[23:24]
        if key=="within":
            rows[0]["cells"].reverse()
        chain=ch._chain(ch._table_unit(rows,header_rows=9 if key=="headers" else 0))
@@ aj[7:8]
    for k in ("ordered","squash","omit","keep","lang","same"):
@@ ao[4:4]
    from pydelity.assembling.evidence import Evidence
@@ ao[42:43]
                print(Evidence(doc).box_lines(["c-p0000-c02"]),doc.units[-1].pieces[-1])
@@ al[9:10]
        print(verify,[[(s.name,s.planned_requests,s.requests_max,s.conditions) for s in a.steps if s.planned_requests] for a in asked],[(x.agent,x.reviews) for x in mock.requests[before:] if x.route=="model"],tr._red(r.document),[(e.agent,e.cost_usd) for e in r.ledger if e.run_id==r.record.run_id])
@@ ac[2:3]
    from pydelity.costs import accounting as ledger_model
@@ ac[8:9]
        a=z.accounting
        return (a.cost_usd,a.missing_cost_usd,a.unresolved_attempts,a.history_incomplete,len(z.ledger))
@@ ac[28:29]
        try:
            complete(mode,translate_to="es",max_cost="100")
        except Exception as e:
            print(mode,type(e).__name__)
@@ ac[33:34]
        def fail(*,entry,path,**kwargs):
@@ ac[36:37]
                append(entry=entry,path=path,**kwargs)
@@ ac[50:51]
    with pytest.raises(Exception) as e:
@@ ac[52:53]
    print("user schema intact",type(e.value).__name__,source.read_bytes()==data,len(mock.requests)-sent)
@@ ac[57:58]
    try:
        print("overwrite",pydelity.run(sample,output_dir=folder,pause=False,overwrite=True).record.status)
    except Exception as e:
        print("overwrite",type(e).__name__)
    print("kept",sample.read_bytes()==scan.read_bytes())
    import json,hashlib
    for bad in ("utf16","dup","valid"):
        copytree("out",bad)
        f=Path(bad,"schema_proposed.json")
        orig=f.read_bytes()
        edit=orig.decode()
        key=next(iter(json.loads(edit)))
        edit=edit.replace("{","{"+json.dumps(key)+":null,",1) if bad=="dup" else " "+edit
        f.write_bytes(edit.encode("utf-16" if bad=="utf16" else "utf-8"))
        n=len(mock.requests)
        loaded=pydelity.load(bad)
        print(bad,loaded.domain is not None,loaded.schema_notes is not None)
        try:
            complete(bad,translate_to="fr")
        except Exception as e:
            print(type(e).__name__)
        print(bad,len(mock.requests)-n)
        f.write_bytes(orig)
        complete(bad,translate_to="fr")
        print("restore",len(mock.requests)-n)
@@ ac[62:64]
    with pytest.raises(Exception) as e:
        result=pydelity.run(second,output_dir="out",pause=False,schema_only=True)
    print("missing index",type(e.value).__name__,len(new.requests))
@@ proj[0:1]
from pydelity.projecting.places import Place,Window,_Printed
@@ proj[14:16]
    t=Text(source_languages=["en"],language="en",text=text,styles=[],plain=None,plain_styles=[],translation="FULL",translation_styles=[],translation_plain=None,translation_plain_styles=[])
    return Place(furniture=False,holders=(),id=f"u/r0/c{i}",parts=(_Printed(leaf=f"u/r0/c{i}",text=t),),pages=(0,),position=(0,1,0,i),within=("u","u/r0"))
@@ proj[29:30]
            row=replace(p,id="u/r0",within=("u",),position=(0,1,0),parts=p.parts+other.parts)
@@ proj[34:35]
    kw=dict(places=places,schema=schema)
@@ proj[39:40]
            r=RetryRule().decide(checks,run=SimpleNamespace(run_id="z",retry=0,max_retries=2,last_attempt=last),subject="demo",kept="kept")
@@ proj[59:60]
        places[ref]=replace(p,within=(),id=ref,parts=(replace(p.parts[0],leaf=ref),),position=(0,i))
@@ proj[61:62]
    kw=dict(schema=schema,places=places)
@@ proj[77:78]
from itertools import permutations
for order in permutations(range(3)):
@@ proj[98:100]
p=replace(p,parts=(replace(p.parts[0],leaf="u.1",prefix="- "),),id="u.1",within=("u",))
q=replace(q,parts=(replace(q.parts[0],leaf="u.2",prefix="- "),),id="u.2",within=("u",))
@@ proj[101:102]
    kw=dict(places={p.id:p,q.id:q},schema=obj({"v":{"type":"string","x-verbatim":True}}))
```

- For Numbers and Merge I used the completed `proj` body up to but
  excluding `for text,q,kind`, followed by its lines from
  `from tests.pydelity.projecting.test_projection` up to but excluding
  `for key in ("position"`. Numbers replaces
  `[(s.whole,len(s.styles)) for s in m.strings]` in that prefix with
  `[(o.id,o.pointer) for o in m.objects]`. The three separate bodies
  finish as follows. Selection uses no prefix.

**Numbers**

```python
from pydelity.projecting.decoding import _decode
for token in ('1,"\\u0078":2','1e400','19.99999999999999999999','9007199254740993.0','9007199254740993','1.25'):
    reply='{"value":{"x":'+token+'}}'
    verdict='{"passed":false,"problems":[{"description":"check","ref":null}],"corrected":'+reply+'}'
    for raw,review in ((reply,False),(verdict,True)):
        try:
            ans=_decode(raw,verifier=review)
            print(token,review,str(ans)[:130])
        except ValueError as err:
            print(token,review,type(err).__name__)
for field,kind,numbers in (("sku",{"type":"integer"},(1,1.0)),("sku",copied,({"copy":"unknown1"},{"copy":"unknown2"}))):
    schema=obj({"items":arr(obj({field:kind})|{"required":[field]},[field])})
    go(schema,[{"items":[{"$cites":[f"u{i}"],field:n}]} for i,n in enumerate(numbers)],("1","1"))
schema=obj({"items":arr(obj({"$n":{"type":"integer"}})|{"required":["$n"]},["$n"])})
go(schema,[{"items":[{"$cites":["u0"],"$n":n} for n in (1,1,2)]}],("1 1 2",))
for t,n in [("3,0",3),("١٢٫٥٠",12.5),("− 3.0",-3),("− 3.0",3),("१२，０ %",12),("2.500",2.5),("1.250,00",1250),("1.25e+4",12500),("1.25e+4",4),("10 100",100),("1010",10),("☑",True),("Source","Never Source")]:
    p=leaf(0,t)
    kw=dict(schema=obj({"v":copied if isinstance(n,str) else {"type":"boolean" if isinstance(n,bool) else "number"}}),places={p.id:p})
    for mode in ("record","value"):
        v={"v":n,"$cites":[p.id]}
        if mode=="value":
            v["$supports"]=[dict(place=p.id,pointer="/v",**f) for f in ([dict(text="10",occurrence=i) for i in range(2)] if t=="1010" else [{}])]
        checks=run_projection_checks(v,window=w,**kw)
        m=merge_answers([(w,v)],styles=False,**kw)
        print(t,n,mode,[k for k,x in checks.items() if x],[(s.start,s.end) for s in m.support],[(g.start,g.end) for g in unsupported(p,support=m.support)])
```

**Merge**

```python
from pydelity.projecting.places import _outcome,_Entry
import inspect
for reason in [None,"   ","not in scope"]:
    print("outcome",repr(reason),_outcome(_Entry(path=None,reason=reason),nodes={}))
for branch in ("tags","required"):
    fields={"notes":arr({"type":"string"}),"tags":arr({"type":"string"}),"required":{"type":"string"}}
    choice={"type":"object","properties":{branch:fields[branch]},"required":[branch]}
    details=obj(fields)|{"required":["notes"],"anyOf":[choice]}
    schema=obj({"details":details})|{"required":["details"]}
    go(schema,[{"$cites":["u0"]}],("A",))
def trial(schema,words,values,units):
    places={}
    pairs=[]
    for i,word in enumerate(words):
        ref=f"u{i}"
        p=leaf(i,word)
        places[ref]=replace(p,within=(),id=ref,parts=(replace(p.parts[0],leaf=ref),),position=(i,1),pages=(i,))
    for i,v in enumerate(values):
        pairs.append((replace(w,id=f"w{i}",units=units[i]),v))
    kw=dict(schema=schema,places=places)
    m=merge_answers(pairs,styles=False,**kw)
    print([[k for k,x in run_projection_checks(v,window=z,**kw).items() if x] for z,v in pairs],m.value,[(o.id,o.pointer) for o in m.objects],[(s.pointer,s.place,s.pages) for s in m.support],[(x.check,x.details.get("values")) for x in m.issues])
trial(obj({"v":{"type":"integer"}}),["heading","10","heading","12"],[{"$cites":["u"+str(2*i)],"v":10+2*i,"$supports":[{"pointer":"/v","place":"u"+str(2*i+1)}]} for i in range(2)],[("u0","u1"),("u2","u3")])
schema=obj({"items":arr(obj({"keys":arr(copied)})|{"required":["keys"]},["keys"])})
for reverse in (True,False):
    trial(schema,["A","B","B","A"],[{"items":[{"$cites":[f"u{j}"],"keys":[{"copy":f"u{k}"} for k in indexes]}]} for j,indexes in [(0,(0,1)),(2,((3,2) if reverse else (2,3)))]],[("u0","u1"),("u2","u3")])
```

**Selection**

```python
from types import SimpleNamespace as State
from pydelity.review import CheckFailure
from pydelity.utils.check_retries import _strict_digests
from pydelity.utils.answers import _select_answer
from pydelity.projecting.validators import check_results
def occurrence(key="a",strict=True,message="A"):
    return CheckFailure(details={"pointer":"/a"},left_because=None,message=message,page_index=0,strict=strict)._with_condition(key)
a=occurrence()
def run(label,now,*,before=(),attempts=1,limit=0,fix=None,require=False,matches=True):
    def check(*,answer,attempts,correction):
        return check_results({"places":fix if correction else now},attempts=attempts)
    review=None
    if fix is not None:
        class Review(State):
            def model_copy(self,*,update):
                return Review(**(vars(self)|update))
        review=Review(verdict=State(corrected="edit"),attempts=1,correction_failures=[])
    selected=_select_answer(check=check,check_retries=limit,original=State(answer="base",attempts=attempts,checks=[]),
        review=review,review_matches=matches,require_review=require,
        exhausted_strict=None if before is None else _strict_digests({"places":before}))
    print(label,selected.answer,selected.jobs,[f.left_because for c in selected.checks for f in c.failures],getattr(selected.verification,"correction_applied",None))
run("fresh",[a])
run("needed",[a],require=True)
run("limit",[a],before=[a])
run("reword",[occurrence(message="B")],before=[a])
run("cause",[occurrence("b")],before=[a])
run("extra",[a,a],before=[a])
run("advisory",[occurrence(strict=False)])
run("early",[a],before=[a],limit=2)
run("final",[a],before=[a],limit=2,attempts=3)
run("missing",[],before=None)
run("ok",[a],fix=[],require=True)
run("bad",[],fix=[a],require=True)
run("stale",[],fix=[],matches=False,require=True)
run("both",[a],fix=[a])
```

### Reassessment at `3bf3db2`

I ran the checks from the repository root on macOS 27.2.1 arm64 with
Python 3.13.9, pytest 9.2.0, PyMuPDF 2.1, pydantic-ai-slim 2.82.0,
genai-prices 0.4.0 and OpenAI 3.73.0. The strict editable install
matched all 103 package files by file identity. The entry check passed.
These are Reviewer diagnostics. Tester supplies formal verification.

- Ran Z, AA, R, S, U, T and W from the earlier report, joined with
  `&&`, each using A through the canned answers line and prefixing
  `print("<letter>")`. Exit 0. All four public cancellations in Z
  recorded a reused survey and zero requests. Reload withheld pages,
  breaks, document, notes, domain and coverage. Estimates left the
  index unchanged. AA produced the same result on all five early
  failures after reuse, including a supplied schema. The replacement
  control made only the survey request before failure. Unchanged resume
  sent nothing. Spanish needed only translation and simplification,
  the supplied schema only mapping. Zero neighbors needed both pages
  and the break. Enabling styles refreshed pages and dependents.
  Every completed resume matched reload.
- R, S and U withheld the previous pages after survey replacement on
  pause, interruption, cancellation and standalone survey reuse. The
  90° and unchanged resumes made four and zero requests respectively.
  T retained both pages and suppressed the old break for changed hints.
  W preserved the exact schema edit, source keys and all 36 sets of
  variants. Both budget stops made zero requests. Only the turned page
  needed extraction. Both repeats made zero requests.
- **AB. Visible and covered checkbox controls.** Use the same shell
  prefix as Z with label AB, then the following block inside its quote.
  Exit 0. The uncovered pair had different samples, the covered pair
  identical samples. With recovery false all four requests for the
  covered pair included the corresponding checked or unchecked state.

```python
    import pymupdf as m, json
    from tests.pydelity.extracting.test_extraction import _PASSED
    for cover in (False,True):
        images=[]
        for state in (False,True):
            label=f"case{cover}{state}"
            path=Path(label+".pdf")
            with m.open() as doc:
                page=doc.new_page(width=200,height=150)
                w=m.Widget()
                w.field_type=m.PDF_WIDGET_TYPE_CHECKBOX
                w.field_name="consent"
                w.field_value=state
                w.rect=m.Rect(50,50,80,80)
                page.add_widget(w)
                if cover:
                    t=m.Widget()
                    t.field_type=m.PDF_WIDGET_TYPE_TEXT
                    t.field_name="cover"
                    t.field_value="NO"
                    t.fill_color=(1,1,1)
                    t.text_fontsize=14
                    t.rect=m.Rect(48,48,82,82)
                    page.add_widget(t)
                doc.save(path)
            with m.open(path) as doc:
                images.append([doc[0].get_pixmap(dpi=z).samples for z in (72,144,200,300)])
            mock=start(answers=[b.survey_answer.__wrapped__()()],page_answers={0:{"extractor":d.page_answer.__wrapped__()(d.page_item.__wrapped__()("text",text="NO")),"verifier":_PASSED}})
            pages=pydelity.extract(path,output_dir=label,advanced={"extraction":{"verify":True}})
            ctx=pages[0].inputs.context
            print(label,pages[0].inputs.recover_obscured,[(f.name,f.checked) for f in ctx.form_fields])
            for r in mock.requests:
                if r.agent in ("extractor","verifier"):
                    msg=json.dumps(r.body)
                    print(r.agent,[part[:60] for part in msg.split("\\n") if "consent" in part])
        print("same pixels",images[0]==images[1])
```

- `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings --deselect=tests/pydelity/test_api.py::test_aextract_keeps_authorized_pages_apart_and_a_denial_overrides_a_grant --deselect=tests/pydelity/test_cli.py::test_a_run_without_permission_never_reuses_recovered_results --deselect=tests/pydelity/test_cli.py::test_recover_obscured_keeps_results_in_a_folder_named_by_the_pdf_s_digest tests`
  exited 0 with **702 passed**, three deselected, 34 warnings in
  117.92 s. I left the three fixture recovery cases to Tester's full
  suite. The added test at `tests/pydelity/pipeline/test_runner.py:442–500`
  exercises a preparation failure after reuse, inspection, resume and
  exact requests. Z separately exercises public cancellation.
- Ran A, B, G, H, I, J, K, L, M, N, P together and C, D, E, F together
  with `&&`, same variants as at `0550db9` and labels except for A
  and C–F. Exit 0 for both groups. The observations in the next
  reassessment for these controls repeated, including the two budget
  stops, 36 retained sets, interrupted writes, PDF and permission
  separation, invisible digits, six variant controls, saved indexes
  and all 14 Astra rows for USD 2.189201. E checks saved records and
  hashes. F blocked network access and left no output directory.
- X2 used X with label X2 and `scan=b.blank_pdf.__wrapped__()(2)`
  inserted after the canned answers line. Supplement disabled as in X.
  Exit 0. Interrupted child results withheld pages, breaks and all four
  later outputs. Resumes restored both pages at 90°, matched reload and
  left the ordinary index byte-identical in both cases.
- **AC. Spend, edits and output paths.** Same invocation as AB with
  label AC and the body below. Exit 0. All edits, truncations, cleanup
  and path collisions concern disposable copies in the temporary folder.
  Ten simulated responses cost USD 0.240. A torn row gave USD 0.216
  before and 0.264 after two further responses, with nine then eleven
  entries. Removing the row gave the same counts. The intact final row
  without newline gave USD 0.240 then 0.288 and ten then twelve entries.
  All reported zero unknowns. See the findings for other results.

```python
    from shutil import copytree
    from tests.pydelity.proposing.test_domain_schema import _write_user_schema
    from pydelity.providers import ledger_model
    mock=start(**canned)
    def complete(folder,**kw):
        return pydelity.run(scan,output_dir=folder,pause=False,**kw)
    def spent(folder):
        z=pydelity.load(folder)
        return (z.record.cost.output_folder_usd,z.record.cost.output_folder_unpriced_requests,len(z.ledger))
    first=complete("out",translate_to="fr")
    print("first",spent("out"))
    for change in ("survey","extraction"):
        copytree("out",change)
        sent=len(mock.requests)
        advanced={change:{"verify":True} if change=="extraction" else {"instructions":"Check rotation."}}
        with pytest.raises(pydelity.BudgetExceededError):
            complete(change,translate_to="fr",advanced=advanced,max_cost="0.01")
        denied=len(mock.requests)
        done=complete(change,translate_to="fr")
        print(change,denied-sent,[r.agent for r in mock.requests[denied:] if r.route=="model"],done==pydelity.load(change))
    for mode in ("torn","lost","valid"):
        copytree("out",mode)
        f=Path(mode,"cost.jsonl")
        lines=f.read_bytes().splitlines()
        lines[-1]={"torn":lines[-1][:35],"lost":b"","valid":lines[-1]}[mode]
        f.write_bytes(b"\n".join(lines))
        before=spent(mode)
        sent=len(mock.requests)
        done=complete(mode,translate_to="es",max_cost="100")
        print(mode,before,spent(mode),len(mock.requests)-sent)
    for stage in ("before","after"):
        charges=[]
        append=ledger_model.append_entry
        def fail(*,entry,path):
            charges.append(entry.cost_usd)
            if stage=="after":
                append(entry=entry,path=path)
            raise OSError("mock append failure")
        with pytest.MonkeyPatch.context() as q:
            q.setattr(ledger_model,"append_entry",fail)
            try:
                complete(stage)
            except Exception as exc:
                print(stage,type(exc).__name__,charges,spent(stage))
    folder=Path("alias")
    folder.mkdir()
    source=folder/"run.json"
    data=_write_user_schema().read_bytes()
    source.write_bytes(data)
    sent=len(mock.requests)
    with pytest.raises(pydelity.BudgetExceededError):
        complete(folder,schema=source,max_cost="0.01")
    print("user schema intact",source.read_bytes()==data,len(mock.requests)-sent)
    folder=Path("overwrite")
    (folder/"schema").mkdir(parents=True)
    sample=folder/"schema"/"scan.pdf"
    sample.write_bytes(scan.read_bytes())
    print("overwrite",pydelity.run(sample,output_dir=folder,pause=False,overwrite=True).record.status,sample.exists())
    Path("out/current.json").unlink()
    second=b.blank_pdf.__wrapped__()(1)
    body=d.page_item.__wrapped__()("text",text="Different document")
    new=start(answers=[b.survey_answer.__wrapped__()()],page_answers={0:{"extractor":d.page_answer.__wrapped__()(body)}})
    result=pydelity.run(second,output_dir="out",pause=False,schema_only=True)
    print("new",result.schema_notes.schema_source,result.schema_notes.domain_schema==first.schema_notes.domain_schema,[e.agent for e in result.ledger if e.run_id==result.record.run_id])
```

- **AD. Source changes.** Same invocation as AB with label AD and the
  body below. Exit 0. Independent changes on local synthetic files gave
  a one-page count with a two-page digest, a measured width of 320
  instead of 460, and replacement bytes at the mocked upload. The
  manifest had the original digest but aspect ratio 0.640 instead of
  0.920. On restoring the source the same survey was returned for free.

```python
    import hashlib,json,pymupdf as m
    from pydelity.utils import pdf as identity
    from pydelity.surveying import facts
    from pydelity.providers import uploads
    from pydelity.pipeline import runner
    def create(n,w):
        with m.open() as doc:
            for _ in range(n):
                doc.new_page(width=w,height=500)
            return doc.tobytes()
    a,b2=create(1,460),create(2,320)
    sha=lambda data:hashlib.sha256(data).hexdigest()
    path=Path("source.pdf")
    path.write_bytes(a)
    count=identity._count_pages
    def swap(src):
        num=count(src)
        path.write_bytes(b2)
        return num
    with pytest.MonkeyPatch.context() as q:
        q.setattr(identity,"_count_pages",swap)
        info=identity.open_pdf(path)
        print("count",info.page_count,info.sha256==sha(b2),count(path))
    other=create(1,320)
    path.write_bytes(a)
    def during(fn):
        def call(*args,**kw):
            path.write_bytes(other)
            try:
                return fn(*args,**kw)
            finally:
                path.write_bytes(a)
        return call
    with pytest.MonkeyPatch.context() as q:
        q.setattr(facts,"probe_pdf",during(facts.probe_pdf))
        measured=pydelity.measure(path,output_dir="measure")
        print("facts",measured.pdf.sha256==sha(a),measured.facts.pages[0].width_pt)
    mock=start(answers=[b.survey_answer.__wrapped__()()])
    ask=runner._ask_before_spending
    upload=uploads._upload
    async def confirm(**kw):
        await ask(**kw)
        path.write_bytes(other)
    async def receive(**kw):
        print("attachment",kw["pdf"].sha256==sha(a),sha(kw["data"])==sha(other))
        path.write_bytes(a)
        return await upload(**kw)
    with pytest.MonkeyPatch.context() as q:
        q.setattr(runner,"_ask_before_spending",confirm)
        q.setattr(uploads,"_upload",receive)
        q.setattr(runner,"render_pages",during(runner.render_pages))
        result=pydelity.run(path,output_dir="swap")
    root=Path("swap")
    manifest=json.loads((root/"report/manifest.json").read_text())
    page=manifest["pages"][0]
    print(result.record.status,sha(a) in (root/"uploads.json").read_text(),manifest["pdf_sha256"]==sha(a),page["width_px"]/page["height_px"])
    sent=len(mock.requests)
    print(pydelity.survey(path,output_dir="swap")==result.survey,len(mock.requests)-sent)
```

- **AE. Quote, attribution, variant and diagnostic controls.** Ran
  `.venv/bin/python -B -c '<body>'` with the following literal body.
  Exit 0. The bad quote produced a verbatim failure and both sample
  values appeared at debug level for both outcomes. The overlapping
  citation passed, as did the sign and checkbox additions. The quantity
  passed only with the unrelated marker. The partial signed quote
  inherited FULL despite its reported gap. Attached punctuation,
  incomplete combining groups, a boolean over two amounts and a blank
  answer all left no gap. The intact sign, complete glyph, spaced
  percentage and genuine false state distinguish the cases.

```python
from pydelity.projecting.places import Place,Window
from pydelity.assembling.schemas import Text
from pydelity.projecting.merging import merge_answers
from pydelity.projecting.validators import run_projection_checks
from pydelity.projecting.support import unsupported
from loguru import logger
from types import SimpleNamespace
from dataclasses import replace
from pydelity.utils.check_retries import RetryRule
logs=[]
logger.remove()
logger.add(logs.append,level="DEBUG")
logger.enable("pydelity")
def leaf(i,text):
    t=Text(language="en",text=text,styles=[],plain=None,plain_styles=[],translation="FULL",translation_styles=[],translation_plain=None,translation_plain_styles=[])
    return Place(furniture=False,holders=(),id=f"u/r0/c{i}",lines=(text,),pages=(0,),position=(0,1,0,i),texts=(t,),within=("u","u/r0"))
w=Window(chars=60,chunk=1,chunks=1,context=(),id="w",nodes={},shared_headings=(),units=("u",))
for text,q,kind in [("SOURCE-MARKER","NOT-IN-SOURCE","quote"),("North","South North","overlap"),("100","− 100","quote"),("Consent","☑ Consent","quote"),("cartons","12 cartons","quote"),("cartons","12 cartons","marker"),("− 100","100","quote"),("− 100","− 100","quote"),("-100","100","quote"),("75%","75","quote"),("75 %","75","quote"),("1.25",125,"integer"),("1.25",12.5,"number"),("☐\u0338","☐","quote"),("☐\u0338","☐\u0338","quote"),("10 100",True,"boolean"),("☑"," ","string"),("☐",False,"boolean")]:
    p=leaf(0,text)
    places={p.id:p}
    field={"type":kind}
    value={"$cites":[p.id],"answer":q}
    if kind in ("boolean","string"):
        value["$supports"]=[dict(place=p.id,pointer="/answer",text=text,occurrence=0)]
    if kind in ("overlap","marker","quote"):
        field={"type":"string","x-verbatim":True}
        refs=[p.id]
        if kind=="overlap":
            other=leaf(1,"South")
            row=replace(p,id="u/r0",within=("u",),position=(0,1,0),lines=(text,"South"),texts=p.texts+other.texts,leaves=(p.id,other.id))
            places.update({other.id:other,row.id:row})
            refs.append(row.id)
        value["answer"]={"quote":q,"from":refs}
    schema={"type":"object","properties":{"answer":field},"required":["answer"],"additionalProperties":False}
    kw=dict(markers=("12",) if kind=="marker" else (),places=places,schema=schema)
    checks=run_projection_checks(value,window=w,**kw)
    if text=="SOURCE-MARKER":
        for last in (False,True):
            logs.clear()
            r=RetryRule().decide(checks,run=SimpleNamespace(run_id="z",retry=0,last_attempt=last),subject="demo",kept="kept")
            print(r.outcome,"SOURCE-MARKER" in "".join(logs),"NOT-IN-SOURCE" in "".join(logs))
    m=merge_answers([(w,value)],styles=False,**kw)
    print(text,repr(q),[k for k,v in checks.items() if v],[(s.whole,s.translation) for s in m.strings],[(s.place,s.component,s.start,s.end) for s in m.support],[(g.start,g.end) for g in unsupported(p,support=[s for s in m.support if s.place==p.id])])
```

- **AF. Partial page work and retained review.** Same invocation as
  AB with label AF and this body. Exit 0. With page three missing, each
  pause made one extraction, with three pages on reload. Only unchanged
  settings exposed the first break. This independently clears I-12
  at `pipeline/runner.py:1761–1774`. Reassembly kept all nine translations
  after one joiner call. Switching plain text off kept all nine versions
  of each kind without requests. In both cases all verifier objections
  disappeared from review and stayed absent on reload.

```python
    from tests.pydelity.translating import test_translation as tr
    from tests.pydelity.verifying import test_verification as br
    from shutil import copytree
    answer=b.survey_answer.__wrapped__()
    pdf=b.blank_pdf.__wrapped__()(3)
    mock=br._start(start,answer,break_answers=dict.fromkeys(range(2),br._NOTHING_CONTINUES),pages=br._text(3))
    first=pydelity.verify_breaks(pdf,output_dir="pairs")
    for key,cfg in [("same",{}),("notes",{"instructions":"Check both pages."}),("verify",{"verify":True})]:
        copytree("pairs",key)
        Path(key,"pages/0002.json").unlink()
        before=len(mock.requests)
        r=pydelity.run(pdf,output_dir=key,document_only=True,advanced={"page_breaks":cfg})
        saved=pydelity.load(key)
        print(key,r.record.status,[v.earlier_page_index for v in saved.breaks],len(saved.pages),[x.agent for x in mock.requests[before:]])
    pdf=b.blank_pdf.__wrapped__()(2)
    def objection(kind):
        return {"corrected":None,"passed":False,"problems":[{"description":"Check "+kind,"ref":"t1"}]}
    def show(result):
        return ([s.translation for s in tr._texts(result.document)],[s.plain for s in tr._texts(result.document)],[s.translation_plain for s in tr._texts(result.document)])
    def problems(r):
        return [i.message for i in r.record.review if i.check=="verifier"]
    for key in ("translator","simplifier"):
        mock=tr._start(start,answer,answer_verdicts={key:objection(key)})
        adv={"translation":{"verify":True}}
        if key=="simplifier":
            adv["assembly"]={"verify":True}
        first=pydelity.run(pdf,output_dir=key,pause=False,plain_text=key=="simplifier",translate_to="fr",advanced=adv)
        before=len(mock.requests)
        if key=="translator":
            adv={"assembly":{"instructions":"Keep each list entry whole."}}
        result=pydelity.run(pdf,output_dir=key,pause=False,plain_text=False,translate_to="fr" if key=="simplifier" else None,advanced=adv)
        reload=pydelity.load(key)
        print(key,problems(first),problems(result),problems(reload),[sum(t is not None for t in v) for v in show(first)],show(first)==show(result)==show(reload),[x.agent for x in mock.requests[before:]])
```

- **AG. Grid and source relationships.** Same invocation as AB with
  label AG and this body. Exit 0 including a caught application
  `IndexError`. Both physical rows passed. The control joined A/10,
  B/90 and C/30. The altered answers passed with swapped amounts,
  a zero span or no picture link and no review issue. A negative
  header count reached an invalid list index.

```python
    from tests.pydelity.assembling import test_chains as ch
    from pydelity.extracting.validators import AnswerTable,_table_problems
    page,item,piece,cont,table=(x.__wrapped__() for x in (d.page_answer,d.page_item,d.piece,d.continuing,d.table))
    assemble=d.assemble_pdf.__wrapped__(b.blank_pdf.__wrapped__(),start,b.survey_answer.__wrapped__())
    for i in (["B","90"],["B"]):
        grid=table([["A","10","yes"],i],header_rows=0)
        grid["rows"][0][2]["row_span"]=2
        print(i,_table_problems(AnswerTable.model_validate(grid)))
    for key in ("base","swap","span","repeat","negative"):
        split=key in ("repeat","negative")
        left=[["A","10"],["B","90"]]
        right=[["B","continued"]] if split else [["C","30"]]
        extra=[item("figure",figure={"cell":{"cell":0,"row":0,"table":"t1"},"description":"A drawing.","description_language":"en","text":None},label="Figure")] if split else []
        pages=[page(item("table",table=table(left,header_rows=0))),page(item("table",table=table(right,header_rows=0)),*extra)]
        join="merge_split_row" if split else "append_rows"
        verdict=cont(piece(join,"p0000-001","p0001-001",repeated_header_rows=-2 if key=="negative" else 0,**({"cell_joins":["repeat","newline"]} if split else {})))
        cell=ch._cell
        if split:
            rows=[{"source":"p0000-001/r0"},{"cells":[cell("p0000-001/r1/c0"),cell("p0000-001/r1/c1","p0001-001/r0/c1")]}]
        else:
            flip=key=="swap"
            rows=[{"cells":[cell(f"p0000-001/r{n}/c0"),cell(f"p0000-001/r{1-n if flip else n}/c1")]} for n in (0,1)]
            rows.append({"cells":[cell("p0001-001/r0/c0"),cell("p0001-001/r0/c1",col_span=int(key!="span"))]})
        chain=ch._chain(ch._table_unit(rows,header_rows=0))
        try:
            mock,doc=assemble(pages,{0:verdict},run={"output_dir":key,"document_only":True},chain_answers={"u-p0000-001":chain})
            print(key,[(u.id,u.kind) for u in doc.units],[(c.text.text if c.text else None,c.col_span,c.figures) for row in doc.units[0].table.rows for c in row],[i.check for i in doc.issues],[i.check for i in pydelity.load(key).record.review])
        except Exception as err:
            import traceback
            print(key,type(err).__name__,str(err)[:80],traceback.extract_tb(err.__traceback__)[-1])
```

- **AH and AH2. Tiled fill.** Same invocation as AB with label AH
  and this body. The only source was the generated pattern. The first
  control returned no supplemental image and finished on the third
  call. The fourth needed no request. Repeated as AH2, replacing
  `140 40 re f` with `140 40 re f 0 0 1 rg 24 88 80 18 re f` to
  overlap another rectangle. Each quarter turn now raised
  `Incomplete display replay` despite successful ordinary rendering.
  Each of three calls after the survey bought another extraction,
  saved failed supplement status and paused. Both scripts exited 0.

```python
    import pymupdf as m
    from pydelity.extracting.rendering import _supplement
    pdf=Path("pattern.pdf")
    with m.open() as doc:
        page=doc.new_page(width=180,height=200)
        tile=doc.get_new_xref()
        doc.update_object(tile,"<< /Type /Pattern /PatternType 1 /PaintType 1 /TilingType 1 /BBox [0 0 8 8] /XStep 8 /YStep 8 /Resources << >> >>")
        doc.update_stream(tile,b"0 0 0 rg 0 0 4 4 re f")
        doc.xref_set_key(page.xref,"Resources",f"<< /Pattern << /P {tile} 0 R >> >>")
        stream=doc.get_new_xref()
        doc.update_object(stream,"<< >>")
        doc.update_stream(stream,b"q /Pattern cs /P scn 10 10 160 180 re f Q 1 0 0 rg 20 80 140 40 re f")
        page.set_contents(stream)
        doc.save(pdf)
    with m.open(pdf) as doc:
        print(doc[0].get_pixmap().width)
        for angle in (0,90,180,270):
            try:
                print(angle,_supplement(doc,page_index=0,rotation=angle) is None)
            except ValueError as e:
                print(angle,str(e))
    mock=start(answers=[b.survey_answer.__wrapped__()()],page_answers={0:{"extractor":d.page_answer.__wrapped__()(d.page_item.__wrapped__()("text",text="Pattern"))}})
    for n in range(4):
        sent=len(mock.requests)
        r=pydelity.run(pdf,output_dir="out",recover_obscured=True,document_only=True)
        print(n,r.record.status,[a.inputs.supplement.status for a in r.pages],[req.agent for req in mock.requests[sent:]])
```

- **AI. Record identity, schema and style controls.** Same command as
  AE. Use AE up to but excluding `for text,q,kind`, then append this
  body. Exit 0 including the caught duplicate-key exception. All
  window checks passed except shape for the copy under `anyOf`.
  Nested arrays emitted one object with two supports where flat arrays
  emitted two. Reversing the three plan contributors gave three steps
  instead of two. Numerically equal keys split. Equivalent Hangul and
  Bengali quotes lost their entire styled span including 100 while
  the unchanged and accented Latin controls kept it.

```python
from tests.pydelity.projecting.test_projection import _PLAN_SCHEMA
from pydelity.styles import StyleRun
import unicodedata
def obj(fields):
    return dict(type="object",properties=fields,additionalProperties=False)
def arr(items,key=None):
    return dict(type="array",items=items)|({"x-key":key} if key else {})
def go(schema,values,words=("B","B"),order=None,styled=False):
    pairs=[]
    places={}
    for i,(value,word) in enumerate(zip(values,words)):
        ref=f"u{i}"
        p=leaf(i,word)
        if styled:
            run=StyleRun(start=0,end=len(word),strikethrough=True,underline=False,bold=False,italic=False,color="#aa0000")
            p.texts[0].styles.append(run)
        places[ref]=replace(p,within=(),id=ref,position=(0,i))
        pairs.append((replace(w,id=f"w{i}",units=(ref,)),value))
    kw=dict(schema=schema,places=places,markers=())
    checks=[[k for k,x in run_projection_checks(v,window=z,**kw).items() if x] for z,v in pairs]
    try:
        m=merge_answers([pairs[i] for i in order] if order else pairs,styles=styled,**kw)
        print(checks,m.value,[i.check for i in m.issues],[(s.whole,len(s.styles)) for s in m.strings],[(c.place,c.pointer) for c in m.support])
    except Exception as e:
        print(checks,type(e).__name__,str(e)[:80])
copied={"type":"string","x-verbatim":True}
for key in ("position",["sku"],["sku","sku"]):
    items=obj({"sku":{"type":"integer","enum":[1]}})
    vals=[{"items":[{"$cites":[f"u{i}"],"sku":n}]} for i,n in enumerate((1,1.0) if key==["sku"] else (1,1))]
    go(obj({"items":arr(items,key)}),vals,("1","1"))
for nested in (True,False):
    items=arr(obj({"name":copied}),"position")
    records=[[{"$cites":[f"u{i}"],"name":{"copy":f"u{i}"}}] for i in range(2)]
    go(obj({"items":arr(items) if nested else items}),[{"items":[r] if nested else r} for r in records])
for order in ((0,1,2),(2,1,0)):
    values=[]
    for i in range(3):
        v={"$cites":[f"u{i}"],"title":{"copy":f"u{i}"},"steps":[{"$cites":[f"u{i}"],"name":{"copy":f"u{i}"}}]}
        if i<2:
            v["level"]=1
        values.append({"plan":v})
    go(_PLAN_SCHEMA,values,("B","B","B"),order)
for alternatives in ({"enum":["Rejected","Approved"]},{"anyOf":[{"type":"string","enum":[v]} for v in ("Rejected","Approved")]}):
    go(obj({"v":copied|alternatives}),[{"v":{"copy":"u0"}}],("Rejected",))
for word in ("가 100","e\u0301 100","\u09C7\u09BE 100"):
    for q in (word,unicodedata.normalize("NFC",word)):
        go(obj({"v":copied}),[{"v":{"from":["u0"],"quote":q}}],(word,),styled=True)
```

- **AJ and AK. Continued text and recovery controls.** Use AB's
  invocation with labels AJ and AK. The two bodies below each begin
  after the common start of AG through `assemble=...`. Exit 0 for
  each, with caught application errors. In AJ the caption and signature
  probes produced unrelated survey label issues. AK provided matching
  labels and checked a valid local link. Neither off-page direction on
  a one-page PDF then produced any issue. The signature retained a
  checked state. The mixed field and table produced a content warning,
  then four texts with only two source leaves. Coverage failed both
  directly and in the public run. AJ also compared a correctly carried
  list, a second occurrence of 125 and a fully French join with their
  altered cases. AK reproduced a paid survey after only a timestamp
  change, loss of an unrelated JPEG and stale HTML after standalone
  measurement of another PDF. The latter warned about folder reuse.

```python
    import traceback
    from pydelity.projecting.places import document_places
    from pydelity.projecting.support import unsupported
    for k in ("before","after","mixed","signature","ordered","squash","omit","keep","lang","same"):
        opts={"output_dir":k,"document_only":True,"plain_text":False}
        verdicts={}
        chains={}
        if k in ("before","after"):
            pages=[page(item("figure",**ch._figure("Chart")),item(text="Caption",label="other",role="caption",caption_of_page=k))]
        if k in ("mixed","signature"):
            field=dict(checked=True if k=="signature" else None,field_type="signature" if k=="signature" else "text",fillable_name=None,options=[],option_styles=[],prompt="Label",prompt_styles=None,value="Name",value_styles=None)
            a=item("table",table=table([["A","10"]],header_rows=0),field=field) if k=="mixed" else item("field",field=field)
            pages=[page(a)]
        if k in ("ordered","squash"):
            pages=[page(item("list",entries=ch._entries(("1.",0,"Start"),("a.",1,"First")))),page(item("list",entries=ch._entries(("b.",1,"Next"),("2.",0,"End"))))]
            verdicts[0]=cont(piece("new_entry","p0000-001","p0001-001",level_change=0))
            u=ch._list_unit("p0000-001.1","p0000-001.2","p0001-001.1","p0001-001.2")
            if k=="squash":
                last=u["entries"].pop()
                u["entries"][-1].update(separator="space",sources=["p0001-001.1","p0001-001.2"])
            chains["u-p0000-001"]=ch._chain(u)
        if k in ("omit","keep"):
            pages=[page(item(text="A"),item(text="125"),item(text="Start")),page(item(text="end."),item(text="B"),item(text="125"))]
            verdicts[0]=cont(piece("continue_text","p0000-003","p0001-001",text_join="space",repeated_items=["p0001-003"] if k=="omit" else []))
            chains["u-p0000-003"]=ch._chain(ch._text_unit("p0000-003","p0001-001"))
        if k in ("lang","same"):
            pages=[page(item(text="Bonjour",language="fr")),page(item(text="world" if k=="lang" else "monde",language="en" if k=="lang" else "fr"))]
            opts["translate_to"]="fr"
            verdicts[0]=cont(piece("continue_text","p0000-001","p0001-001",text_join="space"))
            chains["u-p0000-001"]=ch._chain(ch._text_unit("p0000-001","p0001-001"))
        try:
            mock,doc=assemble(pages,verdicts,run=opts,chain_answers=chains)
            print(k,[i.check for i in pydelity.load(k).record.review],[u.caption_of for u in doc.units],[(e.marker,e.level,e.text.text) for u in doc.units for e in u.entries or []],[(u.text.text,u.text.language,u.text.translation) for u in doc.units if u.text],len(doc.left_out),sum(r.agent=="translator" for r in mock.requests))
            if k=="mixed":
                parent=document_places(doc)[doc.units[0].id]
                print(len(parent.texts),len(parent.leaves))
                print(list(unsupported(parent,support=[])))
            if k=="signature":
                print(doc.units[0].field.checked)
        except Exception as err:
            print(k,type(err).__name__,str(err)[:100],traceback.extract_tb(err.__traceback__)[-1])
```

```python
    import traceback
    from pydelity.projecting.places import document_places
    from pydelity.projecting.support import unsupported
    labels=d._LABELS+[dict(name="Caption",role="caption",kinds=["text"],description="Caption"),dict(name="Form",role="body",kinds=["field"],description="Field")]
    for key in ("local","before","after","signature","mixed"):
        if key=="mixed" or key=="signature":
            field=dict(checked=True if key=="signature" else None,field_type="signature" if key=="signature" else "text",fillable_name=None,options=[],option_styles=[],prompt="Label",prompt_styles=None,value="Name",value_styles=None)
            a=item("table",table=table([["A","10"]],header_rows=0),field=field) if key=="mixed" else item("field",label="Form",field=field)
            pages=[page(a)]
        else:
            target={"caption_of":["t1"]} if key=="local" else {"caption_of_page":key}
            pages=[page(item("figure",**ch._figure("Chart")),item(text="Chart 1",label="Caption",role="caption",**target))]
        try:
            mock,doc=assemble(pages,run={"output_dir":key,"document_only":key!="mixed","plain_text":False},survey={"labels":labels})
            print(key,[i.check for i in pydelity.load(key).record.review],[u.caption_of for u in doc.units],[u.field.checked for u in doc.units if u.field])
        except Exception as err:
            print(key,type(err).__name__,str(err)[:100],traceback.extract_tb(err.__traceback__)[-1])
    from shutil import copytree
    mock=start(**canned)
    orig=pydelity.run(scan,output_dir="out",pause=False)
    for key in ("measure","manifest","newpdf"):
        copytree("out",key)
        before=len(mock.requests)
        f=Path(key,"report.html")
        html=f.read_bytes()
        if key=="newpdf":
            pydelity.measure(b.blank_pdf.__wrapped__()(1),output_dir=key)
            print(key,f.exists(),f.exists() and html==f.read_bytes())
            continue
        if key=="measure":
            import json
            facts=Path(key,"pdf_facts.json")
            prev=json.loads(facts.read_bytes())
            pydelity.measure(scan,output_dir=key,overwrite=True)
            print(key,[k for k,v in json.loads(facts.read_bytes()).items() if prev.get(k)!=v])
        if key=="manifest":
            Path(key,"report/manifest.json").unlink()
            jpg=Path(key,"report/pages/photo.jpg")
            jpg.write_bytes(b"disposable")
        done=pydelity.run(scan,output_dir=key,pause=False)
        print(key,[r.agent for r in mock.requests[before:]],done==pydelity.load(key),key!="manifest" or jpg.exists())
```

- **AL3. Confirmation after a change of wording.** Same invocation
  as AB, label AL3. Exit 0. The first call made eight model requests
  under 23. Enabling verification showed two, made four and recorded
  four charges of USD 0.024. The repeat asked nothing and charged
  nothing. Initial diagnostic AL used `tr._red(r) if hasattr(tr,"_red")
  else r.record.status` instead of the last two print arguments. It
  exited 1 because the helper takes a document. AL2 used
  `tr._red(r.document)` alone in their place, exited 0 and reproduced
  the counts. AL3 adds the charge check.

```python
    from tests.pydelity.translating import test_translation as tr
    pdf=b.blank_pdf.__wrapped__()(2)
    fixes={"texts":[{"id":f"t{n}","translation":f"Corrected {n}"} for n in range(1,tr._SENT_COUNT+1)]}
    verdict={"corrected":fixes,"passed":False,"problems":[{"description":"Change","ref":"t1"}]}
    mock=tr._start(start,b.survey_answer.__wrapped__(),answer_verdicts={"translator":verdict})
    for verify in (False,True,True):
        before=len(mock.requests)
        settings={"translate_to":"fr","pause":False,"document_only":True,"advanced":{"translation":{"check_retries":0,"verify":verify}}}
        r,asked=tr._run_asking(pdf,config=settings)
        print(verify,[sum(s.requests_max for s in a.steps) for a in asked],[(x.agent,x.reviews) for x in mock.requests[before:] if x.route=="model"],tr._red(r.document),[(e.agent,e.cost_usd) for e in r.ledger if e.run_id==r.record.run_id])
```

- **AM and AN. Source styles and schema validity.** Same command as
  AI, with AM replacing the portion starting at `for key in ("position"`
  with the following body. Exit 0. The single key passed and merged.
  The repeated key raised one schema problem and a caught merge error.
  Both list quotes passed with two supports. Omitting the markers lost
  both strike runs.

```python
from pydelity.proposing.validators import check_keys
for keys in (["sku"],["sku","sku"]):
    schema=obj({"items":arr(obj({"sku":{"type":"integer"}})|{"required":["sku"]},keys)})
    print(keys,len(check_keys(schema)))
    go(schema,[{"items":[{"$cites":[f"u{i}"],"sku":1}]} for i in range(2)],("1","1"))
p,q=leaf(0,"Red"),leaf(1,"Blue")
for x in (p,q):
    x.texts[0].styles.append(StyleRun(start=0,end=len(x.text),strikethrough=True,underline=False,bold=False,italic=False,color="#aa0000"))
p=replace(p,lines=("- Red",),id="u.1",within=("u",))
q=replace(q,lines=("- Blue",),id="u.2",within=("u",))
for phrase in ("- Red\n- Blue","Red\nBlue"):
    kw=dict(places={p.id:p,q.id:q},schema=obj({"v":{"type":"string","x-verbatim":True}}),markers=("-",))
    v={"v":{"from":[p.id,q.id],"quote":phrase}}
    checks=run_projection_checks(v,window=w,**kw)
    m=merge_answers([(w,v)],styles=True,**kw)
    print(repr(phrase),[k for k,v in checks.items() if v],len(m.strings[0].styles),len(m.support))
```

  AN ran AI up to but excluding `for word in ("ᄀ`, adding
  `|{"required":["sku"]}` to the end of `items=obj({"sku":...})`
  and inserting these lines before `pairs=[]`. Exit 0. Only the
  repeated key failed these three schema checks. The valid numeric,
  nested, plan and verbatim cases retained the same outcomes.

```python
    from pydelity.proposing.validators import check_keywords,check_keys,check_verbatim
    print("schema",[f.message[:160] for fn in (check_keywords,check_keys,check_verbatim) for f in fn(schema)])
```

- **AO and AO2. Ancestry, captions and wording.** Use AK with label
  AO through `labels=...`, then this body. Exit 0. The joined caption
  lost its second local target. Both space-only corrections were saved,
  with no issue even on reload. The box cases raised unrelated label
  warnings. AO2 repeated them with the loop header replaced by
  the two lines following this body. Exit 0. No label or other issues.
  For separate outer boxes only the first appeared in the child's
  ancestry, covering page 0 only. With both parents linked that same
  parent actually covered pages 0 and 1.

```python
    for key in ("boxes","linked","captions","blank","plain"):
        opts={"output_dir":key,"document_only":True,"plain_text":False}
        kwargs={}
        verdicts={}
        if key in ("boxes","linked"):
            pages=[page(item(text="Start",container="b"),containers=[("a","Outside"),("b","Box")]),page(item(text="end",container="b"),item(text="Later",container="b"),containers=[("a","Outside"),("b","Box")])]
            for a in pages:
                a["containers"][0]["box"]=[10,10,990,990]
                a["containers"][1]["container"]="a"
            links=[{"earlier":"p0000-c02","later":"p0001-c02"}]
            if key=="linked":
                links.append({"earlier":"p0000-c01","later":"p0001-c01"})
            verdicts[0]=cont(piece("continue_text","p0000-001","p0001-001",text_join="space"),containers=links)
            kwargs["chain_answers"]={"u-p0000-001":ch._chain(ch._text_unit("p0000-001","p0001-001"))}
        elif key=="captions":
            pages=[page(item("figure",**ch._figure("Chart")),item(text="Figure",role="caption",label="Caption",caption_of=["t1"])),page(item(text="continued",role="caption",label="Caption",caption_of=["t2"]),item("figure",**ch._figure("Chart 2")))]
            verdicts[0]=cont(piece("continue_text","p0000-002","p0001-001",text_join="space"))
            kwargs["chain_answers"]={"u-p0000-002":ch._chain(ch._text_unit("p0000-002","p0001-001"))}
        else:
            pages=[page(item(text="Keep all words."))]
            agent="translator" if key=="blank" else "simplifier"
            field="translation" if key=="blank" else "plain"
            if key=="blank":
                opts["translate_to"]="fr"
            else:
                opts["plain_text"]=True
            opts["advanced"]={"translation" if key=="blank" else "assembly":{"verify":True}}
            kwargs["answer_verdicts"]={agent:{"passed":False,"corrected":{"texts":[{"id":"t1",field:" "}]},"problems":[{"description":"Change","ref":"t1"}]}}
        try:
            mock,doc=assemble(pages,verdicts,run=opts,survey={"labels":labels},**kwargs)
            saved=pydelity.load(key)
            print(key,[i.check for i in saved.record.review],[(u.id,u.container,u.caption_of) for u in doc.units],[(u.text.plain,u.text.translation) for u in doc.units if u.text],[(v.id,v.container,v.pages) for v in doc.containers],doc==saved.document)
            if doc.containers:
                print(Evidence(doc).box_lines(["c-p0000-c02"]))
        except Exception as err:
            print(key,type(err).__name__,str(err)[:100],traceback.extract_tb(err.__traceback__)[-1])
```

```python
    labels+=[dict(name=t,role="body",kinds=["text"],description=t+" content") for t in ("Box","Outside")]
    for key in ("boxes","linked"):
```

### Reassessment at `0550db9`

I ran the checks from the repository root on macOS 27.2.1 arm64,
Python 3.13.9, pytest 9.2.0, PyMuPDF 2.1, pydantic-ai-slim 2.82.0,
genai-prices 0.4.0 and OpenAI 3.73.0. All 103 package files outside
bytecode caches matched the strict editable install by file identity.
`node .standards/bin/check.mjs` passed on entry. These diagnostics
supplement the cycle verification report, especially **This pass**
and **Scenario Budget**.

- `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests`
  exited 0 with **704 passed**, 34 warnings in 122.17 s. The autouse
  fixture isolates keys, endpoints and working folders. I inspected the
  scan answers, stand-ins and new tests at
  `tests/pydelity/pipeline/test_runner.py:117–135,252–288,388–439`.
  One stops before page prompts and checks the new orientation, hidden
  outputs, actual resume requests and reload. The other changes only
  continuation notes in the survey answer, confirms equal pages and
  requires the break to be judged again. Tester's pre-fix failures and
  separate disabled-check controls distinguish these cases.
- I reran the saved commands for A–N and P, R, S and U. For B use the
  two-cap version at `603c45e`. Use J and M with the optional attribute
  prints recorded at `b749645` and `5172d82`. I also repeated S with
  the rotation assignment omitted, as for U. Commands used `&&` in
  groups (R, S, U, unchanged S), (K, L, M, N, P), (AA, A, B, G, H, I, J)
  and (C, D, E, F). For commands using A's prefix I prepended
  `print("<check letter>")` and labeled unchanged S `US`. All exited 0.
- A proposed anew for the other PDF. B stopped without requests or
  obsolete translations at both limits and resumed in Spanish. C left
  [0,2) missing in both two-number cases. D excluded the invisible digits
  from both prompts. E matched the four baseline identities, three saved
  acceptance indexes, issue counts, join, links and ledger sums. The 14
  historical Astra rows still give USD 2.189201 at the design's rates.
  F reproduced the token counts, estimates and request limits with
  verification both off and on. No live calls or new private recovery.
- G published the corrected proposal without another request. H and J
  hid the prior schema at a translation pause with a different schema.
  I and J withheld French for Spanish. K kept 36 sets of variants. L kept
  the cited note, its language and all variants in six cases. M hid
  `Rouge` only on changed instructions. N recovered all 36 sets without
  requests after each interrupted write and none from damaged bytes.
  P isolated PDF and permission bindings and preserved the exact edit.
- R and S at 90° now return **no pages or breaks** on pause, interrupt,
  public cancellation and subsequent standalone survey reuse. All four
  comparisons to the old downstream objects were false. Reusing the
  survey sent nothing. Each full resume asked two extractors, the break
  judge and the outliner, giving [90, 90]. U and unchanged S hid the
  pages at the same points and resumed at [0, 0] with no requests.
- T changed only the notes or markers in the survey answer. Both
  extractions reused both pages and left zero loaded breaks. Each resume
  asked only for the break and outline. An unchanged answer retained the
  break and needed no requests. Each resumed result equaled its reload.
- W failed preparation after survey replacement with an edited schema.
  Both failed loads had no pages, breaks, document, notes, domain or
  coverage. Estimates preserved the index. At a USD 0.01 limit both
  stopped without requests. The unchanged profile restored both pages
  and their break. Turning just page index 1 with neighbors off restored
  only page 0. Selecting page 0 cost no requests. Full resume asked only
  for page 1, the break and outline in addition to the mapper and
  projector needed by both edits. Both kept the edit byte for byte and
  all 36 sets of variants, matched reload and repeated with zero requests.
- X checked the separate result folder with the supplemental renderer
  stubbed to return no image. Direct replacement and copying a changed
  survey from the ordinary folder both left a 90° survey with all old
  results hidden. The copy required no survey request. Both resumed with
  the four requests in R, matched reload and left the ordinary index
  byte-identical.
- Z and AA establish F-011. In Z all four public cancellations succeeded
  with no requests, just the reused survey and all six prior results
  equal on reload. The saved settings showed zero neighbors against one
  in both pages, styles on against off, or Spanish against French.
  Estimates preserved the index and reported pending work for each
  change. Resume requested both pages and the break for zero neighbors,
  re-extracted with styles on for the style change, and asked only the
  translator and simplifier for Spanish. Unchanged resume sent nothing.
  All completed results matched reload.
- In AA all five reused-survey failures also returned all six old
  results, including `proposed` notes when a different schema was
  supplied. That resume used a mapper and returned `user` notes. The
  new-survey control hid the previous results at the identical failure
  point. The unchanged settings and new-survey controls both resumed
  without requests. All six resumes matched reload. Z is timing
  dependent. AA fixes the failure point.

**Additional commands.** Use check A through
`canned=b.canned_answers.__wrapped__()(name)` inclusive, with the label
print above. Replace the rest inside the single quotes with each block
and close the quote. All use separate temporary folders, the committed
scan, dummy credentials and loopback stand-ins. Z and AA are the
reproducers for Developer. T and W ran together first. T passed, then W
exited 1 because my variable `original` replaced the socket callable
with index bytes. W below uses `before` instead. W and X together and
Z separately exited 0. The failed harness supplied no resume evidence.

**Z. Cancel after the new run starts with a reused survey.**

```python
    import asyncio,json
    from shutil import copytree
    mock=start(**canned)
    first=pydelity.run(scan,output_dir="out",pause=False,translate_to="fr")
    for folder,settings in (("changed",{"advanced":{"extraction":{"neighbor_pages":0}}}),("same",{}),("language",{"translate_to":"es"}),("styles",{"styles":True})):
        copytree("out",folder)
        opts=dict(output_dir=folder,pause=False,translate_to="fr") | settings
        path=Path(folder,"run.json")
        sent=len(mock.requests)
        async def cancel():
            task=asyncio.create_task(pydelity.arun(scan,**opts))
            while not task.done():
                if json.loads(path.read_bytes())["status"]=="running":
                    print("cancel",task.cancel())
                    break
                await asyncio.sleep(0.001)
            try:
                await task
            except asyncio.CancelledError:
                print("cancelled")
        asyncio.run(cancel())
        saved=pydelity.load(folder)
        cfg=saved.record.settings
        print(folder,saved.record.status,[(st.name,st.status) for st in saved.record.steps],len(mock.requests)-sent,cfg["advanced"]["extraction"]["neighbor_pages"],cfg["styles"],cfg["translate_to"])
        print("old",[(v.inputs.context.neighbor_pages,v.inputs.context.styles) for v in saved.pages],saved.survey==first.survey,[getattr(saved,k)==getattr(first,k) for k in ("pages","breaks","document","schema_notes","domain","domain_coverage")],getattr(saved.domain,"translation_language",None))
        index=Path(folder,"current.json")
        before=index.read_bytes()
        cost=pydelity.estimate(scan,**opts)
        print("est",[(t.name,t.expected_usd) for t in cost.steps],index.read_bytes()==before)
        resumed=pydelity.run(scan,**opts)
        print("after",resumed.record.status,[(v.inputs.context.neighbor_pages,v.inputs.context.styles) for v in resumed.pages],resumed.domain.translation_language,[r.agent for r in mock.requests[sent:] if r.route=="model"],resumed==pydelity.load(folder))
```

**AA. Fail at prompt preparation with and without survey reuse.**

```python
    from pydelity.pipeline import runner
    from shutil import copytree
    from tests.pydelity.proposing.test_domain_schema import _write_user_schema
    mock=start(**canned)
    first=pydelity.run(scan,output_dir="out",pause=False,translate_to="fr")
    schema=_write_user_schema()
    async def fail(**kwargs):
        raise RuntimeError("page preparation")
    for folder,updates in (("same",{}),("neighbors",{"advanced":{"extraction":{"neighbor_pages":0}}}),("style",{"styles":True}),("language",{"translate_to":"es"}),("custom",{"schema":schema,"schema_only":True}),("new_survey",{"advanced":{"survey":{"instructions":"Check for rotation."}}})):
        copytree("out",folder)
        opts=dict(output_dir=folder,pause=False,translate_to="fr") | updates
        sent=len(mock.requests)
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(runner,"prepare_prompts",fail)
            with pytest.raises(RuntimeError,match="page preparation"):
                pydelity.run(scan,**opts)
        loaded=pydelity.load(folder)
        print(folder,loaded.record.status,[(s.name,s.status) for s in loaded.record.steps],[r.agent for r in mock.requests[sent:] if r.route=="model"])
        print("prior",[getattr(loaded,k)==getattr(first,k) for k in ("pages","breaks","document","schema_notes","domain","domain_coverage")],getattr(loaded.domain,"translation_language",None),getattr(loaded.schema_notes,"schema_source",None))
        sent=len(mock.requests)
        resumed=pydelity.run(scan,**opts)
        print("resume",resumed.record.status,resumed.document.translation.language,resumed.schema_notes.schema_source,[(q.inputs.context.neighbor_pages,q.inputs.context.styles) for q in resumed.pages],[r.agent for r in mock.requests[sent:] if r.route=="model"],resumed==pydelity.load(folder))
```

**T. Check both kinds of break hints.**

```python
    mock=start(**canned)
    first=pydelity.run(scan,output_dir="out",pause=False)
    from copy import deepcopy
    from shutil import copytree
    from pydelity.pipeline import runner
    changed=deepcopy(canned)
    for what in ("continuation_notes","start_markers","same"):
        copytree("out",what)
        changed=deepcopy(canned)
        if what!="same":
            changed["answers"][0][what]=[]
        localmock=start(**changed)
        opts=dict(output_dir=what,advanced={"survey":{"instructions":"Check hints."}})
        pydelity.extract(scan,**opts)
        loaded=pydelity.load(what)
        sent=len(localmock.requests)
        print(what,[r.agent for r in localmock.requests],loaded.pages==first.pages,len(loaded.breaks),loaded.document is None)
        resumed=pydelity.run(scan,pause=False,**opts)
        print(resumed==pydelity.load(what),[r.agent for r in localmock.requests[sent:]])
```

**W. Keep matching pages, edits and whole-text variants.**

```python
    from tests.pydelity.proposing.test_domain_schema import _edit_proposed,_MAPPING
    from shutil import copytree
    from pydelity.assembling.chains import unit_texts
    mock=start(**canned,mapping_answers=[_MAPPING])
    fr=pydelity.run(scan,output_dir="out",pause=False,translate_to="fr",advanced={"extraction":{"neighbor_pages":0}})
    texts=lambda r:[t for u in [*r.document.units,*r.document.furniture] for t in unit_texts(u)]
    keys=lambda r:[(t.text,t.language,t.styles) for t in texts(r)]
    def counts(items):
        return [sum(getattr(t,k) is not None for t in items) for k in ("plain","translation","translation_plain")]
    from pydelity.pipeline import runner
    from copy import deepcopy
    edited=_edit_proposed()
    for folder in ("same","turn"):
        copytree("out",folder)
        changed=deepcopy(canned)
        if folder=="turn":
            changed["answers"][0]["rotation"]=[dict(first_page_index=i,last_page_index=i,degrees=90*i) for i in range(2)]
        localmock=start(**changed,mapping_answers=[_MAPPING])
        opts=dict(output_dir=folder,pause=False,plain_text=False,advanced={"survey":{"instructions":"Check the page turns."},"extraction":{"neighbor_pages":0}})
        async def fail(**kwargs):
            raise RuntimeError("test")
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(runner,"prepare_prompts",fail)
            with pytest.raises(RuntimeError,match="test"):
                pydelity.run(scan,**opts)
        saved=pydelity.load(folder)
        assert all(getattr(saved,k) is None for k in ("document","schema_notes","domain","domain_coverage"))
        print(folder,saved.record.status,len(saved.pages),len(saved.breaks))
        sent=len(localmock.requests)
        index=Path(folder,"current.json")
        before=index.read_bytes()
        cost=pydelity.estimate(scan,**opts)
        print("estimate",[(t.name,t.requests_max) for t in cost.steps],before==index.read_bytes())
        with pytest.raises(pydelity.BudgetExceededError):
            pydelity.run(scan,max_cost="0.01",**opts)
        saved=pydelity.load(folder)
        print(saved.record.status,[v.page_index for v in saved.pages],len(saved.breaks),saved.domain is None,len(localmock.requests)-sent)
        if folder=="turn":
            pydelity.extract(scan,pages="1",**(opts|{"pause":False}))
            print("subset",[v.page_index for v in pydelity.load(folder).pages],len(localmock.requests)-sent)
        resumed=pydelity.run(scan,**opts)
        print("resume",resumed==pydelity.load(folder),[(r.agent,r.page_index) for r in localmock.requests[sent:]],counts(texts(resumed)),keys(fr)==keys(resumed),resumed.schema_notes.schema_source,Path(folder,"schema_proposed.json").read_bytes()==edited)
        sent=len(localmock.requests)
        again=pydelity.run(scan,**opts)
        print("repeat",again==pydelity.load(folder),len(localmock.requests)-sent)
```

**X. Check survey replacement in the selected folder.**

```python
    from pydelity.extracting import rendering
    p.setattr(rendering,"_supplement",lambda *args,**kwargs:None)
    mock=start(**canned)
    first=pydelity.run(scan,output_dir="out",pause=False)
    from copy import deepcopy
    from shutil import copytree
    from pydelity.pipeline import runner
    changed=deepcopy(canned)
    changed["answers"][0]["rotation"][0]["degrees"]=90
    advanced={"survey":{"instructions":"Check the page orientation again."}}
    def show(label,r):
        print(label,r.record.status,[v.degrees for v in r.survey.profile.rotation],[v.rotation for v in r.pages],len(r.breaks),[getattr(r,k) is not None and getattr(r,k)==getattr(first,k) for k in ("document","schema_notes","domain","domain_coverage")])
    show("original",first)
    import json
    root=Path("out")
    digest=json.loads((root/"current.json").read_bytes())["pdf_sha256"]
    pydelity.run(scan,output_dir=root,recover_obscured=True,pause=False)
    for folder in ("child","copy"):
        copytree(root,folder)
        localmock=start(**changed)
        opts=dict(output_dir=folder,advanced=advanced,pause=False)
        if folder=="copy":
            pydelity.run(scan,**opts)
        before=Path(folder,"current.json").read_bytes()
        sent=len(localmock.requests)
        async def stop(**kwargs):
            raise KeyboardInterrupt
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(runner,"prepare_prompts",stop)
            with pytest.raises(KeyboardInterrupt):
                pydelity.run(scan,recover_obscured=True,**opts)
        child=pydelity.load(folder,recover_obscured=digest)
        print(folder,child.record.status,child.survey.profile.rotation[0].degrees,len(child.pages),len(child.breaks),[r.agent for r in localmock.requests[sent:] if r.route=="model"])
        assert all(getattr(child,k) is None for k in ("document","schema_notes","domain","domain_coverage"))
        sent=len(localmock.requests)
        resumed=pydelity.run(scan,recover_obscured=True,**opts)
        print([v.rotation for v in resumed.pages],resumed==pydelity.load(folder,recover_obscured=digest),before==Path(folder,"current.json").read_bytes(),[v.rotation for v in pydelity.load(folder).pages],[r.agent for r in localmock.requests[sent:] if r.route=="model"])
```

### Reassessment at `5172d82`

I worked from the repository root in the same Darwin 27.2.0 environment
as at `b749645`. Python 3.13.9 and the package versions listed there
match. I checked the strict editable install against the checkout.
`node .standards/bin/check.mjs` passed on entry. At the assessed revision
the SHA-256 prefixes of `surveying/facts.py`, `surveying/survey.py` and
`extracting/extraction.py` are `32beca400749b969`, `28c6915b1199a756` and
`bc1a81ee2a3226b3`. The runner and index are identified above.

- `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests`
  exited 0 with **702 passed**, 34 warnings in 125.80 s. The five new
  cases check a break review, changed and matching instructions at a
  pause and changed and matching translations when plain text is off.
  The assertions cover retained fields, requests, reload and report
  visibility. I checked the fixtures and the pre-fix controls in the
  verification record. That record supplies the formal evidence.
- I ran the recorded commands for A–M, with B as at `603c45e` and J as
  at `b749645`. In M's print only, replace
  `loaded.document.translation.inputs` with
  `getattr(loaded.document.translation,"inputs",None)` to permit an absent
  record. K, L, M, G, H, I, J, A, B and separately C, D, E, F ran in that
  order with `&&` within each group. All exited 0.
- A kept the proposals for different PDFs distinct. B made no requests
  at either stop, exposed no document, domain or coverage and resumed
  with only the Spanish translator and simplifier. C kept [0,2) missing
  and [3,6) supported in both two-number cases. The single amount was
  fully covered. D gave `True good [] [False, False]`. E matched the
  earlier digests, issues, join, linked figures and costs including
  USD 2.189201 for 14 independently repriced Astra rows. F matched the
  original estimates, token counts and request bounds across four PDFs
  with verification off and on.
- G resumed with the saved correction and no new request. Its control
  used only the verifier. In H and J a changed schema hid the old notes
  and domain. H resumed with the supplied schema. Matching notes remained
  available on reload in J. I and J showed no French translations for a
  Spanish target. I resumed in Spanish. J retained all 36 with French or
  no target. Results agreed with the checks at `b749645`.
- **K** now kept all three variants on all 36 scan texts after each
  earlier step changed. All source keys and reload comparisons matched.
  The first reruns requested the outliner, one break decision, or two
  extractions and one break decision, respectively. Each identical repeat
  made zero requests. Re-enabling both options made one simplifier request
  in the assembly branch and none in the other two. The zero-request
  retention claim concerns keeping variants with those options off.
  It does not remove the cost of the earlier steps.
- **L** kept the whole note at `/grades/1/note`, its three variants,
  French language, domain value and citations across all six runs.
  Each reloaded domain matched. Re-enabling both options took zero
  requests except for one after assembly review with plain text off.
- **M** kept `Rouge` in the unchanged pause, reload and report, with
  no request on resume. Changing instructions hid it in all three.
  The next pause showed `Red` after both translator and simplifier
  received the new instruction. K–M supersede the failures recorded at
  `b749645`. Tester's additional checks Q and S cover changed model,
  required review, damaged answers and standalone assembly.

**Additional Reviewer checks.** These use the same shell prefix as K–M
through `canned=b.canned_answers.__wrapped__()(name)`, followed by the
specified block inside the shell quote. All ran with temporary folders,
dummy keys and loopback providers. Exit 0 means the diagnostic completed.
R and S both exposed F-010. Check letters below are local to this report.

**N. Interrupt a break review around document publication.** Append K
from `from shutil import copytree` through the body of `counts`, then
the block below. The first attempt used `folder=copytree("out",stage)`
and exited 1 on path arithmetic with a string. The corrected command
exited 0. In each case `load` withheld document, domain and coverage.
The estimate left the index untouched. Resume matched source keys and
the reloaded document, kept [36, 36, 36] and made no requests. Appending
a space to the withdrawn document gave [0, 0, 0].

```python
    import json
    from pydelity.utils import files
    replace=files.replace_bytes
    for stage in ("before","after","index"):
        folder=Path(copytree("out",stage))
        opts=dict(output_dir=folder,plain_text=False,advanced={"page_breaks":{"verify":True}})
        document=folder/"document.json"
        index=folder/"current.json"
        events=[]
        def stop(*,data,path):
            if path.name=="document.json":
                events.append(path.name)
                if stage=="before":
                    raise KeyboardInterrupt
                replace(data=data,path=path)
                if stage=="after":
                    raise KeyboardInterrupt
                return
            if stage=="index" and path.name==index.name and len(events)==1:
                events.append(path.name)
                raise KeyboardInterrupt
            replace(data=data,path=path)
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(files,"replace_bytes",stop)
            try:
                pydelity.run(scan,pause=False,**opts)
            except KeyboardInterrupt:
                pass
            else:
                raise AssertionError(stage)
        state=index.read_bytes()
        saved=pydelity.load(folder)
        print(stage,events,len(json.loads(state)["dependencies"]["document.json"]),saved.document is None,saved.domain is None,saved.domain_coverage is None)
        sent=len(mock.requests)
        pydelity.estimate(scan,**opts)
        print("unchanged",index.read_bytes()==state)
        if stage=="before":
            copytree(folder,"damaged")
        resumed=pydelity.run(scan,pause=False,**opts)
        print(resumed.record.status,counts(texts(resumed)),keys(fr)==keys(resumed),resumed.document==pydelity.load(folder).document,len(mock.requests)-sent)
    path=Path("damaged/document.json")
    path.write_bytes(path.read_bytes()+b" ")
    result=pydelity.run(scan,pause=False,**(opts|{"output_dir":"damaged"}))
    print("damaged",counts(texts(result)))
```

**P. Compare PDF and permission bindings and preserve an edit.** Begin
the block with
`from tests.pydelity.proposing.test_domain_schema import _edit_proposed,_MAPPING`.
Append the same part of K as for N with `mock=start(**canned,mapping_answers=[_MAPPING])`
in place of `mock=start(**canned)`, then the following. Exit 0. Only the
matching ordinary binding could read the previous document. The other
mode was checked at directory selection without recovering PDF content.
A new digest with the same texts gave [0, 0, 0]. On the original, the
edited schema stayed byte-identical and was used as `edited`. Only the
break, mapper and projector ran. All three counts stayed at 36 and both
document and notes matched on reload.

```python
    from pydelity.pipeline import current
    import json
    import pymupdf
    root=Path("out")
    digest=json.loads((root/"current.json").read_bytes())["pdf_sha256"]
    print("digest length",len(digest))
    for key,grant in ((digest,False),("a"*len(digest),False),(digest,digest)):
        with current.session(direct=None,neutral=False):
            selected=current.bind(digest=key,grant=grant,root=root,schema=None)
            print(key==digest,selected==root.resolve(),current.previous_document(selected) is not None,current.previous_document(root.resolve()) is not None)
    copytree("out","other")
    with pymupdf.open(scan) as pdf:
        pdf.set_metadata({"title":"Second scan"})
        pdf.save("other.pdf")
    opts=dict(plain_text=False,pause=False,advanced={"page_breaks":{"verify":True}})
    other=pydelity.run("other.pdf",output_dir="other",**opts)
    print("other",keys(fr)==keys(other),counts(texts(other)))
    edited=_edit_proposed()
    sent=len(mock.requests)
    mapped=pydelity.run(scan,output_dir="out",**opts)
    print(mapped.schema_notes.schema_source,edited==(root/"schema_proposed.json").read_bytes(),counts(texts(mapped)),[r.agent for r in mock.requests[sent:]])
    print("reload",mapped.document==pydelity.load(root).document,mapped.schema_notes==pydelity.load(root).schema_notes)
```

**R. Compare a pause and an interruption after changing orientation.**
Exit 0. The first survey and both pages used 0°. With a new 90° survey,
the pause returned no pages or break on reload. Interrupting before
preparing prompts with pauses off returned both 0° pages, one break and
all four original objects alongside the 90° survey. Both resumes
extracted both pages at 90°, asked about the break and outline, and
completed. Notes still matched the original after resume. The document,
domain and coverage differed.

```python
    mock=start(**canned)
    first=pydelity.run(scan,output_dir="out",pause=False)
    from copy import deepcopy
    from shutil import copytree
    from pydelity.pipeline import runner
    changed=deepcopy(canned)
    changed["answers"][0]["rotation"][0]["degrees"]=90
    advanced={"survey":{"instructions":"Check the page orientation again."}}
    def show(label,r):
        print(label,r.record.status,[v.degrees for v in r.survey.profile.rotation],[v.rotation for v in r.pages],len(r.breaks),[getattr(r,k) is not None and getattr(r,k)==getattr(first,k) for k in ("document","schema_notes","domain","domain_coverage")])
    show("original",first)
    for folder in ("pause","interrupt"):
        copytree("out",folder)
        nextmock=start(**changed)
        opts=dict(output_dir=folder,advanced=advanced)
        if folder=="pause":
            pydelity.run(scan,**opts)
        else:
            async def stop(**kwargs):
                raise KeyboardInterrupt
            with pytest.MonkeyPatch.context() as patch:
                patch.setattr(runner,"prepare_prompts",stop)
                try:
                    pydelity.run(scan,pause=False,**opts)
                except KeyboardInterrupt:
                    pass
                else:
                    raise AssertionError
        show(folder,pydelity.load(folder))
        sent=len(nextmock.requests)
        resumed=pydelity.run(scan,pause=False,**opts)
        show("resume",resumed)
        print([r.agent for r in nextmock.requests[sent:]])
```

**S. Cancel through the public API.** Use R through
`show("original",first)` inclusive, then the following. Exit 0. The
task accepted cancellation. The run was `interrupted`. A reload and
another reload after a standalone survey both returned the same mixture
as R. Standalone reuse made zero requests. Full resume gave the same
result as R. Timing can vary. The test requires cancellation after the
survey changes and before page selection. R fixes that point directly.

```python
    import asyncio,json
    nextmock=start(**changed)
    opts=dict(output_dir="out",advanced=advanced)
    path=Path("out/current.json")
    def published():
        return json.loads(path.read_bytes())["outputs"].get("pdf_survey.json",{}).get("sha256")
    async def cancel():
        prior=published()
        task=asyncio.create_task(pydelity.arun(scan,pause=False,**opts))
        while not task.done() and published() in (prior,None):
            await asyncio.sleep(0.001)
        print("cancel",task.cancel())
        try:
            await task
        except asyncio.CancelledError:
            print("cancelled")
    asyncio.run(cancel())
    show("cancel",pydelity.load("out"))
    sent=len(nextmock.requests)
    pydelity.survey(scan,**opts)
    show("survey only",pydelity.load("out"))
    print("requests",len(nextmock.requests)-sent)
    resumed=pydelity.run(scan,pause=False,**opts)
    show("resume",resumed)
    print([r.agent for r in nextmock.requests[sent:]])
```

**U and V. Controls.** I ran these two commands with `&&`. Both exited 0.

- U repeats R omitting only the line setting `degrees` to 90. The
  instructions changed but the profile stayed the same. Both resumes
  returned both 0° pages with **zero** requests. The pause hid the pages
  before validation. After interruption the original results were still
  visible and in this case still matched.
- V repeats N with `for stage in ("index",):`, ending after the
  `print(resumed.record.status,...)` line. Insert
  `print("at index",len(json.loads(index.read_bytes())["dependencies"]["document.json"]))`
  immediately before the index branch's `raise KeyboardInterrupt` at
  the same indentation. There were two hashes at the attempted write
  as Tester observed, one after handling the exception and recording
  interruption. N saw two after each of the other two interruptions.
  This difference in observation time does not affect the variants or
  zero-request resume.

### Reassessment at `b749645`

I ran the following at repository root on Darwin 27.2.0 with the editable
checkout, Python 3.13.9 in `.venv`, PyMuPDF 2.1, pydantic-ai-slim 2.82.0,
genai-prices 0.4.0, OpenAI 3.73.0 and pytest 9.2.0. These are independent
diagnostics. Tester's formal checks are in the verification report.

- `node .standards/bin/check.mjs` passed on entry.
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests`
  exited 0 with **697 passed**, 34 warnings in 118.78 s. Read the
  staged assertions for the corrected schema contents and request count,
  changed and matching schema pauses, and the language change including
  styles. The suite uses isolated folders and local provider stand-ins.
- Repeated A, C, D, E and F under **First assessment and reproducible
  commands**, B as shortened at `603c45e`, and G–J as printed below.
  For J, replaced `doc.translation.language,doc.translation.fingerprint`
  in the print with `getattr(doc.translation,"language",None),getattr(doc.translation,"fingerprint",None)`
  to allow absence of the old record. All exited 0.
- A gave two different proposed schemas with no mapper for the second PDF.
  B stopped at both limits without new requests or stale outputs. Resume
  used the translator and simplifier for Spanish. C left [0,2) missing
  in both two-number cases and covered the single number. D again gave
  `True good [] [False, False]`. E matched the recorded digests, totals,
  coordinates and counts, including USD 2.189201 for 14 Astra rows.
  F matched the four estimates, token counts and request limits. These
  controls confirm the fixes for F-001 through F-004.
- G stopped after saving an accepted correction with the previous generated
  file unchanged, hash `sha256:d81d532a240190e4…`, and no pending hashes.
  Resume gave `proposed True False []`. The corrected schema replaced the
  file without a request. The uninterrupted copy used only the proposer
  verifier and gave the same correction.
- H and J hid earlier notes and the domain for a different supplied schema
  at the translation pause. H resumed with the matching user schema. J
  retained valid notes on reload in the unchanged control. With Spanish
  selected, I and J showed no held translations and the documents matched
  on reload. I resumed in Spanish. J kept all 36 French translations
  with French selected or the target unset. These results supersede the
  failing G–J outcomes at `603c45e`.

**Checks K–M.** For each, use the shell command for A through
`canned=b.canned_answers.__wrapped__()(name)` inclusive, replace the
rest inside the quotes with the indicated block, then close the shell
quote. Separate temporary folders, dummy credentials and loopback only.
All three exited 0, including a second run of the three commands joined
by `&&`. They print observations. A successful exit alone says nothing
about whether the observed results meet the contract.

**K. Keep variants with both options off.** For the scan, counts in order
are plain, translation and translated plain. The initial document and the
assembly-only control had `[36, 36, 36]`. Page breaks and extraction each
gave `[0, 0, 0]`. All three completed with the original text keys and
matching reloaded documents and domains. An identical repeat in each
folder kept its counts with zero requests. Re-enabling both options gave
`[36, 36, 36]` in all three, with zero requests on the two failing paths
and a simplifier request for the changed assembly instructions. There
were no projected variants on this scan, hence L.

```python
    from shutil import copytree
    from pydelity.assembling.chains import unit_texts
    mock=start(**canned)
    fr=pydelity.run(scan,output_dir="out",pause=False,translate_to="fr")
    texts=lambda r:[t for u in [*r.document.units,*r.document.furniture] for t in unit_texts(u)]
    keys=lambda r:[(t.text,t.language,t.styles) for t in texts(r)]
    def counts(items):
        return [sum(getattr(t,k) is not None for t in items) for k in ("plain","translation","translation_plain")]
    print("first",len(texts(fr)),counts(texts(fr)),counts(fr.domain.strings))
    for step in ("assembly","page_breaks","extraction"):
        copytree("out",step)
        opts=dict(output_dir=step,pause=False,plain_text=False,advanced={step:{"instructions":"Keep all headings."}})
        sent=len(mock.requests)
        off=pydelity.run(scan,**opts)
        saved=pydelity.load(step)
        print(step,off.record.status,keys(fr)==keys(off),off.document==saved.document,off.domain==saved.domain,counts(texts(off)),counts(off.domain.strings),[r.agent for r in mock.requests[sent:]])
        sent=len(mock.requests)
        same=pydelity.run(scan,**opts)
        print("repeated",counts(texts(same)),len(mock.requests)-sent)
        sent=len(mock.requests)
        on=pydelity.run(scan,**(opts|{"translate_to":"fr","plain_text":True}))
        print("restored",counts(texts(on)),[r.agent for r in mock.requests[sent:]])
```

**L. Follow a whole text into the domain.** In the generated grades
fixture, `/grades/1/note` held the complete text `Grade 3 reads aloud.`.
All six runs completed, retained the domain value and citations and
matched the reloaded domain. Assembly review kept all variants. Reviewing
breaks or changing extraction instructions removed both translated fields
and the domain language, with either plain-text setting. With plain text
off, the source plain field was lost too. In each failing case turning
both options on restored the fields with zero requests. A preliminary
variant using `{"verify":True}` for all three steps exited 1 at extraction
because there was no mock page verifier answer for index 1. The complete
run below uses changed extraction instructions for that branch.

```python
    from shutil import copytree
    from tests.pydelity.projecting import conftest as g, test_projection as a
    make=d.assemble_pdf.__wrapped__(b.blank_pdf.__wrapped__(),start,b.survey_answer.__wrapped__())
    grades=g.grades_pdf.__wrapped__(make,d.page_answer.__wrapped__(),d.page_item.__wrapped__(),d.table.__wrapped__())
    mock=grades(projection_answers={a._FIRST:a._FIRST_ANSWER,a._SECOND:a._SECOND_ANSWER},run={"translate_to":"fr"})
    first=pydelity.load("out")
    note=lambda r:next(x for x in r.domain.strings if x.pointer=="/grades/1/note")
    fields=lambda r:(note(r).whole,note(r).plain,note(r).translation,note(r).translation_plain,r.domain.translation_language)
    print("initial",fields(first))
    for step in ("assembly","page_breaks","extraction"):
        for plain in (True,False):
            folder=step+str(plain)
            copytree("out",folder)
            opts=a._SETTINGS|{"output_dir":folder,"plain_text":plain,"advanced":{step:({"instructions":"Keep all headings."} if step=="extraction" else {"verify":True})}}
            sent=len(mock.requests)
            off=pydelity.run("blank.pdf",config=opts)
            saved=pydelity.load(folder)
            print(folder,off.record.status,first.domain.value==off.domain.value,note(first).citations==note(off).citations,off.domain==saved.domain,fields(saved),[(r.agent,r.reviews) for r in mock.requests[sent:]])
            sent=len(mock.requests)
            new=pydelity.run("blank.pdf",config=opts|{"translate_to":"fr","plain_text":True})
            print("on",fields(new),len(mock.requests)-sent)
```

**M. Change instructions with French still selected.** Both runs paused
after assembly and skipped translation. Both returned, reloaded and
reported `Rouge` with no saved translation inputs. With the original
translation instructions, resume completed with `Rouge` and no requests.
With new instructions, resume reached the next pause with `Red` and sent
the instruction in both the translator and simplifier requests. Both
branches had the same replacement answer available. The decision to
reuse a translation differed.

```python
    import json
    from shutil import copytree
    from tests.pydelity.translating.test_translation import _start, _texts
    mock=_start(start,b.survey_answer.__wrapped__(),translation_texts={"Red":"Rouge"})
    pdf=b.blank_pdf.__wrapped__()(2)
    first=pydelity.run(pdf,output_dir="out",pause=False,translate_to="fr")
    red=lambda r:next(t.translation for t in _texts(r.document) if t.text=="Red")
    print("first",red(first))
    for folder in ("same","changed"):
        copytree("out",folder)
        advanced={"assembly":{"instructions":"Keep each list entry whole."}}
        if folder=="changed":
            advanced["translation"]={"instructions":"Keep the color Red in English."}
        opts=dict(output_dir=folder,translate_to="fr",advanced=advanced)
        nextmock=_start(start,b.survey_answer.__wrapped__(),translation_texts={"Red":"Red"})
        paused=pydelity.run(pdf,**opts)
        loaded=pydelity.load(folder)
        report=Path(folder,"report.html").read_text()
        print(folder,paused.record.status,red(paused),red(loaded),"Rouge" in report,[(s.name,s.status) for s in loaded.record.steps],loaded.document.translation.inputs)
        sent=len(nextmock.requests)
        resumed=pydelity.run(pdf,**opts)
        print(folder,resumed.record.status,red(resumed),[(r.agent,"Keep the color Red in English." in json.dumps(r.body)) for r in nextmock.requests[sent:]])
```

### Reassessment at `603c45e`

I ran these diagnostics from the repository root, macOS, using the same
Python 3.13.9 environment as the first pass. The editable package resolves
to this checkout. PyMuPDF 2.1, pydantic-ai-slim 2.82.0, genai-prices 0.4.0,
OpenAI 3.73.0 and pytest 9.2.0. Tester's current formal evidence is in
the cycle's verification report under **This pass** and **Earlier passes**.

- `node .standards/bin/check.mjs` passed on entry and before handoff.
  The pre-handoff `git diff --check` also passed. Compared Git history,
  status including untracked files, the source and test changes and
  SHA-256 identities above. Repeated
  `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests`.
  Exit 0, 693 passed with 34 warnings. Inspected the four added tests and
  the autouse stand-in isolation. Assertions cover actual model selection,
  absence of stale results after a stop, the exact missing range and the
  control line on a page with white digits. These supersede the first
  suite count for this revision.
- Repeated the commands for A, C, D, E and F below unchanged. All exited 0.
  A gave `proposed` both times, unequal schemas and a proposer without a
  mapper for the second document. C credited [3,6) and left [0,2) missing
  in both two-number cases. The single number was fully covered. D gave
  `True good [] [False, False]`. E reproduced every listed digest, cost,
  support count by figure cell and source coordinate on the historical
  files. F reproduced the estimates, token counts and request limits.
  E does not make historical outputs current under the new fingerprints.
- Repeated B with the command for A through `first=pydelity.run(...)`,
  replacing the remainder inside the quoted command with the following.
  Both limits stopped with Spanish selected, all three outputs absent and
  zero new requests. Resume completed in Spanish with one translator and
  one simplifier call. Exit 0.

```python
    fr=pydelity.run(scan,output_dir="out",pause=False,translate_to="fr")
    sent=len(mock.requests)
    for cap in ("0.01","0.25"):
        try:
            pydelity.run(scan,output_dir="out",pause=False,translate_to="es",max_cost=cap)
        except pydelity.BudgetExceededError:
            saved=pydelity.load("out")
            print(cap,saved.record.status,saved.record.settings["translate_to"],saved.document is None,saved.domain is None,saved.domain_coverage is None,len(mock.requests)-sent)
        else:
            raise AssertionError("Expected a stop")
    es=pydelity.run(scan,output_dir="out",pause=False,translate_to="es")
    print(es.record.status,pydelity.load("out").domain.translation_language,[r.agent for r in mock.requests[sent:]])
```

**Check G.** Same command as A through `canned=b.canned_answers.__wrapped__()(name)`,
then the following in place of the rest inside the quotes. Used the fixture's
accepted proposal correction and copied the temporary results as a control.
Only the attempted publication of the corrected schema was interrupted.
Exit 0. The saved answer recorded `correction_applied=True`. The public
file still matched its generated hash `sha256:d81d532a240190e4…` and the
temporary hash list was absent. Resume returned `edited False True` with
mapper and mapper verifier requests. The control returned `proposed True`
after just the proposer verifier. A preliminary diagnostic without the
control looked up a nonexistent verification field `outcome` and exited 1
before resume. It supplied no evidence for the result.

```python
    import json
    from tests.pydelity.proposing.test_domain_schema import _shortening_verdict
    from pydelity.proposing import domain_schema as ds
    verdict=_shortening_verdict(canned["proposal_answers"][0])
    mock=start(**canned,answer_verdicts={"proposer":verdict})
    opts=dict(output_dir="out",pause=False,schema_only=True)
    pydelity.run(scan,**opts)
    file=Path("out/schema_proposed.json")
    before=file.read_bytes()
    opts["advanced"]={"schema":{"verify":True}}
    from shutil import copytree
    copytree("out","control")
    def interrupt(*a,**kw):
        raise KeyboardInterrupt
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(ds,"_write_proposed",interrupt)
        try:
            pydelity.run(scan,**opts)
        except KeyboardInterrupt:
            pass
    answer=json.loads(next(Path("out/schema").glob("proposal-*.json")).read_text())
    index=json.loads(Path("out/current.json").read_text())
    print("interrupted",pydelity.load("out").record.status,file.read_bytes()==before,answer["verification"]["correction_applied"],index["outputs"]["schema_proposed.json"]["proposal_sha256"],index.get("proposal_sha256"))
    sent=len(mock.requests)
    result=pydelity.run(scan,**opts)
    print("resumed",result.schema_notes.schema_source,result.schema_notes.domain_schema==verdict["corrected"]["domain_schema"],file.read_bytes()==before,[(r.agent,r.reviews) for r in mock.requests[sent:]])
    sent=len(mock.requests)
    good=pydelity.run(scan,**(opts|{"output_dir":"control"}))
    print("control",good.schema_notes.schema_source,good.schema_notes.domain_schema==verdict["corrected"]["domain_schema"],[(r.agent,r.reviews) for r in mock.requests[sent:]])
```

**Checks H, I and J.** Each starts a separate copy of A through
`first=pydelity.run(...)` with the following respective replacement inside
the quoted command. All used temporary folders and loopback stand-ins.

**H. Select a supplied schema and pause after translation.** Exit 0. The
first four steps reused their results. Translation completed and schema
was skipped. The saved paused run named `my_schema.json` and French.
The returned run had no notes. On load the notes were `proposed`, exactly
equal to the first run's and different from the supplied schema. No domain
was returned. Resume completed with matching `user` notes.

```python
    from tests.pydelity.proposing.test_domain_schema import _write_user_schema
    import json
    schema=_write_user_schema()
    opts=dict(output_dir="out",translate_to="fr",schema=schema,schema_only=True)
    paused=pydelity.run(scan,**opts)
    saved=pydelity.load("out")
    print("pause",paused.record.status,[(s.name,s.status) for s in paused.record.steps])
    print("now",saved.record.settings.get("schema"),saved.document.translation.language,paused.schema_notes is None,saved.schema_notes is None,saved.domain is None)
    if saved.schema_notes:
        print("notes",saved.schema_notes.schema_source,saved.schema_notes==first.schema_notes,saved.schema_notes.domain_schema==json.loads(schema.read_text()))
    resume=pydelity.run(scan,**opts)
    print("resume",resume.record.status,resume.schema_notes.schema_source,resume.schema_notes.domain_schema==json.loads(schema.read_text()))
```

**I. Select a different language and pause after assembly.** Exit 0.
Survey, extraction and breaks were reused. Assembly completed. Translation,
schema and projection were skipped. Both the returned and reloaded results
gave `es fr 36 True`. The requested target was Spanish, the document
specified French, 36 texts held translations and the domain was absent.
The next identical call delivered Spanish.

```python
    fr=pydelity.run(scan,output_dir="out",pause=False,translate_to="fr")
    opts=dict(output_dir="out",translate_to="es",advanced={"assembly":{"instructions":"Keep all headings."}})
    paused=pydelity.run(scan,**opts)
    saved=pydelity.load("out")
    print("pause",paused.record.status,[(s.name,s.status) for s in paused.record.steps])
    from pydelity.assembling.chains import unit_texts
    for now in (paused,saved):
        lang=now.document.translation.language if now.document and now.document.translation else None
        print(now.record.settings["translate_to"],lang,sum(t.translation is not None for u in now.document.units for t in unit_texts(u)) if now.document else None,now.domain is None)
    print("resume",pydelity.run(scan,**opts).document.translation.language)
```

**J. Compare both pauses with unchanged settings.** Exit 0. The full run
with a new schema path and the run with no change both reloaded the same
old notes and no domain, while neither returned notes directly. With the
target unset, French or Spanish, all three rebuilt documents retained
36 translations and the French language with no translation fingerprint.
Each reloaded document matched the returned document.

```python
    from shutil import copytree
    from tests.pydelity.proposing.test_domain_schema import _write_user_schema
    from pydelity.assembling.chains import unit_texts
    schema=_write_user_schema()
    for folder in ("new","same"):
        copytree("out",folder)
        opts=dict(output_dir=folder,translate_to="fr")
        if folder=="new":
            opts["schema"]=schema
        paused=pydelity.run(scan,**opts)
        saved=pydelity.load(folder)
        print(folder,saved.record.status,saved.record.settings.get("schema"),saved.schema_notes==first.schema_notes,saved.domain is None,paused.schema_notes is None)
    pydelity.run(scan,output_dir="out",pause=False,translate_to="fr")
    for lang in (None,"fr","es"):
        folder="check-"+str(lang)
        copytree("out",folder)
        opts=dict(output_dir=folder,advanced={"assembly":{"instructions":"Keep all headings."}})
        if lang is not None:
            opts["translate_to"]=lang
        paused=pydelity.run(scan,**opts)
        saved=pydelity.load(folder)
        doc=saved.document
        print(lang,saved.record.status,doc.translation.language,doc.translation.fingerprint,sum(t.translation is not None for u in doc.units for t in unit_texts(u)),paused.document==doc)
```

### First assessment and reproducible commands

At repository root, `node .standards/bin/check.mjs` passed (exit 0) before
review. Git history, status and the comparison above establish the inputs.

The following diagnostics ran at the repository root on the same checkout,
macOS, Python 3.13.9 in `.venv`, PyMuPDF 2.1, pydantic-ai-slim 2.82.0 and
genai-prices 0.4.0. These checks supplement Tester's formal evidence.

- `.venv/bin/python -B -m pytest -q -n 4 -p no:cacheprovider -m 'not costs-money' --tb=short --disable-warnings tests` passed 689 tests, 34 warnings, exit 0. The autouse fixture
  isolates outputs, keys and provider endpoints. This establishes regression
  results for exercised cases, including the corrections after initial testing.
- Check A used only the local stand-ins. Exit 0, `proposed` then `edited`,
  schema equality true. A preliminary run with an invalid mock item kind
  `body` instead of `text` stopped at extraction (exit 1) and supplied no
  schema evidence.

```sh
.venv/bin/python -B -c 'import socket, pytest, pydelity
from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from tests import conftest as b
from tests.pydelity import conftest as d
with ExitStack() as s:
    temp=Path(s.enter_context(TemporaryDirectory()))
    p=s.enter_context(pytest.MonkeyPatch.context())
    original=socket.socket.connect
    def local(sock,addr):
        if not isinstance(addr,tuple) or addr[0] not in ("127.0.0.1","::1"):
            raise RuntimeError("No external network")
        return original(sock,addr)
    p.setattr(socket.socket,"connect",local)
    s.enter_context(contextmanager(b._no_provider_access.__wrapped__)(p,temp))
    start=s.enter_context(contextmanager(b.mock_providers.__wrapped__)(p))
    name="irs_form_1040a_1965_scan.pdf"
    scan=b.pdf_path.__wrapped__()(name)
    canned=b.canned_answers.__wrapped__()(name)
    mock=start(**canned)
    first=pydelity.run(scan,output_dir="out",pause=False)
    print("first",first.schema_notes.schema_source)
    second=b.blank_pdf.__wrapped__()(1)
    body=d.page_item.__wrapped__()("text",text="Different document")
    new=start(answers=[b.survey_answer.__wrapped__()()],page_answers={0:{"extractor":d.page_answer.__wrapped__()(body)}})
    result=pydelity.run(second,output_dir="out",pause=False,schema_only=True)
    print("new",result.schema_notes.schema_source,result.schema_notes.domain_schema==first.schema_notes.domain_schema,[e.agent for e in result.ledger if e.run_id==result.record.run_id])'
```

Check B used the same command and temporary stand-ins as check A through
`first=pydelity.run(...)` inclusive, replacing all subsequent Python lines with
the following. Exit 0. The budget guard warned that $0.24 was already spent.
The printed result was `stopped es fr True True`.

```python
    fr=pydelity.run(scan,output_dir="out",pause=False,translate_to="fr")
    try:
        pydelity.run(scan,output_dir="out",pause=False,translate_to="es",max_cost="0.01")
    except pydelity.BudgetExceededError:
        saved=pydelity.load("out")
        print(saved.record.status,saved.record.settings["translate_to"],saved.document.translation.inputs.translate_to,saved.domain==fr.domain,saved.domain_coverage==fr.domain_coverage)
```

A second run with the same prefix replaced the suffix with the following.
Exit 0. A $0.25 cap above the $0.24 already spent stopped at translation.
It printed the same first line, then `completed translation fr True`
and `completed es` after resuming. This isolates the stale interval.

```python
    fr=pydelity.run(scan,output_dir="out",pause=False,translate_to="fr")
    try:
        pydelity.run(scan,output_dir="out",pause=False,translate_to="es",max_cost="0.25")
    except pydelity.BudgetExceededError:
        saved=pydelity.load("out")
        print(saved.record.status,saved.record.settings["translate_to"],saved.document.translation.inputs.translate_to,saved.domain==fr.domain,saved.domain_coverage==fr.domain_coverage)
        print(fr.record.status,saved.record.steps[-1].name,saved.domain.translation_language,saved.domain_coverage is not None)
        es=pydelity.run(scan,output_dir="out",pause=False,translate_to="es")
        print(es.record.status,pydelity.load("out").domain.translation_language)
```

Check C isolated an ordinary leaf in a projection window. All three inputs
passed projection checks. Exit 0. For `10 100`, the support for `/amount`
spanned [0,6) with no gap. For `20 100` it spanned [3,6) with [0,2)
missing. For `100` it spanned [0,3) with no gap.

```sh
.venv/bin/python -B -c 'from pydelity.projecting.places import Place,Window
from pydelity.assembling.schemas import Text
from pydelity.projecting.merging import merge_answers
from pydelity.projecting.validators import run_projection_checks
from pydelity.projecting.support import unsupported
schema={"type":"object","properties":{"amount":{"type":"integer"}},"required":["amount"],"additionalProperties":False}
for text in ("10 100","20 100","100"):
    t=Text(language=None,text=text,styles=[],plain=None,plain_styles=[],translation=None,translation_styles=[],translation_plain=None,translation_plain_styles=[])
    p=Place(furniture=False,holders=(),id="u/r0/c0",lines=(t.text,),pages=(0,),position=(0,1,0,0),texts=(t,),within=("u","u/r0"))
    w=Window(chars=len(text),chunk=1,chunks=1,context=(),id="w",nodes={},shared_headings=(),units=("u",))
    kw=dict(markers=(),places={p.id:p},schema=schema)
    value={"$cites":[p.id],"amount":100}
    checks=run_projection_checks(value,window=w,**kw)
    m=merge_answers([(w,value)],styles=False,**kw)
    print(text,{k:v for k,v in checks.items() if v},m.value,[(s.pointer,s.start,s.end) for s in m.support],[(g.start,g.end) for g in unsupported(p,support=m.support)])'
```

Check D used a synthetic one-page PDF and the ordinary page context with
the measured quality. Exit 0. Identical rasters at 1×, 2× and 4×, quality
`good`, spelling guide `["00000"]`. Both the extractor and verifier user
messages included it. The initial filter-only and guide-only versions also
exited 0 and agreed. No requests sent.

```sh
.venv/bin/python -B -c 'import pymupdf as m
from tests.pydelity.extracting.conftest import page_context
from pydelity.surveying.probe import _page
from pydelity.extracting.text_layer import guide_lines,read_page_text
from pydelity.extracting.prompts import extract_page,verify_page
from pydelity.extracting.schemas import PageAnswer
doc=m.open()
p=doc.new_page(width=200,height=160)
for i in range(5):
    p.draw_circle((30+(i+.5)*m.get_text_length("0",fontsize=24),71.5),1,color=(0,0,0),fill=(0,0,0))
render=lambda:[p.get_pixmap(matrix=m.Matrix(z,z)).samples for z in (1,2,4)]
before=render()
p.insert_text((30,80),"00000",fontsize=24,color=(1,1,1))
doc=m.open(stream=doc.tobytes(),filetype="pdf")
p=doc[0]
facts,_=_page(index=0,label_style=None,page=p)
ctx=page_context.__wrapped__()(width_pt=200,height_pt=160,text_quality=facts.text.quality)
guide=guide_lines(read_page_text(doc,context=ctx),context=ctx)
answer=PageAnswer(column_order=None,containers=[],items=[])
a=extract_page(ctx,guide=guide)
b=verify_page(ctx,answer=answer,differences={},failures={},guide=guide)
print(before==render(),facts.text.quality,guide,["00000" in q.user_message for q in (a,b)])'
```

Check E read the four saved comparisons and the completed acceptance
indexes. Exit 0. Amounts use the design's USD Standard short tier with
30-minute writes. All 14 Astra rows matched independently in both pricing
paths. The historical ledger `7ecec2d0e234e915` still has null prices.
Survey 0.183210, extraction 0.758501, breaks 0.422102, assembly 0.403858,
schema 0.232280 and projection 0.189250 total **2.189201** after line
rounding. An initial check of acceptance totals converted a binary float
directly to Decimal and failed (exit 1). Converting the recorded decimal
representation reproduced both sums exactly.

| Baseline folder | PDF digest | run.json | domain.json |
| --- | --- | --- | --- |
| handwritten | 3ccebc38365d | 2d5fcc58e246 | e62ae2ae99d4 |
| handwritten_indic_astra | a518eea1cb7e | 9229678a8310 | 0cb3f2205d68 |
| imnci | 5e02f4480c74 | a005818234cc | 78835eb30084 |
| get_photo | f1ec425e569a | 8d5f4371e038 | 782b154b2d93 |

All indexed hashes matched. All ledger entries named Claude Opus 5.5 and had
prices. The difference between run and folder includes the earlier selected
page runs. Each saved coverage file listed zero gaps. In the first pass
F-003 limited what could be inferred from that count. See the current
merge comparison above.

| Acceptance folder | current.json | root cost.jsonl | Rows | Run / folder USD | Verify setting | Issues |
| --- | --- | --- | ---: | --- | --- | ---: |
| handwritten_ro | a3795df7bd419eeb | cf288e2df1bb5d71 | 59 | 10.902039 / 10.902039 | on | 23 |
| imnci_p60 | 6bff5525d1f08e3a | c3164c53bf6adf07 | 237 | 37.618836 / 40.795791 | off | 374 |
| get_photo_p7 | a330a7820a17df51 | 1dfcbe93bee3397c | 57 | 6.622497 / 7.368099 | on | 5 |

```sh
.venv/bin/python -B -c 'from pathlib import Path
from decimal import Decimal
from collections import Counter
import json,hashlib
from pydelity.costs.pricing import price_usage,price_response
from pydantic_ai.messages import ModelResponse
from pydantic_ai.usage import RequestUsage
root=Path("pydelity-output")
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ledger=root/"handwritten_indic_astra/cost.jsonl"
totals=Counter()
for x in map(json.loads,ledger.read_text().splitlines()):
    u={k:x[k] for k in ("input_tokens","output_tokens","cache_read_tokens","cache_write_tokens")}
    model="openai:"+x["model"]
    a,b,c,d=(u[k] for k in u)
    assert a<=272000 and x["cost_usd"] is None
    amount=((a-c-d)*8+c*Decimal("0.40")+d*10+b*40)/1000000
    r=ModelResponse(parts=[],usage=RequestUsage(**u),model_name=x["response_model"],provider_name="openai")
    assert price_response(model=model,overrides={},response=r)[0]==price_usage(model=model,overrides={},**u)==amount
    totals[x["step"]]+=amount.quantize(Decimal("0.000001"))
print("astra",len(ledger.read_text().splitlines()),totals,totals.total(),sha(ledger)[:16])
for n in ("handwritten","handwritten_indic_astra","imnci","get_photo"):
    p=root/n
    f=Path("data")/(n.removesuffix("_astra")+".pdf")
    assert sha(f)==json.loads((p/"run.json").read_text())["pdf"]["sha256"]
    print(n,sha(f)[:12],sha(p/"run.json")[:12],sha(p/"domain.json")[:12])
for name in ("handwritten_ro","imnci_p60","get_photo_p7"):
    folder=root/"acceptance"/name
    p=folder if not name.endswith("_ro") else next((folder/"recovered").iterdir())
    read=lambda file:json.loads((p/file).read_text())
    r=read("run.json")
    l=list(map(json.loads,(folder/"cost.jsonl").read_text().splitlines()))
    index=read("current.json")
    assert all("sha256:"+sha(p/path)==entry["sha256"] for path,entry in index["outputs"].items())
    assert set(x["model"] for x in l)=={"claude-opus-5-5"}
    assert all(x["cost_usd"] is not None for x in l)
    total=sum(Decimal(str(x["cost_usd"])) for x in l)
    cost=sum(Decimal(str(x["cost_usd"])) for x in l if x["run_id"]==r["run_id"])
    assert Decimal(str(r["cost"]["run_usd"]))==cost and Decimal(str(r["cost"]["output_folder_usd"]))==total
    print(name,sha(p/"current.json")[:16],sha(folder/"cost.jsonl")[:16],len(l),cost,total,r["status"],r["settings"]["verify"],len(r["review"]))
    c=read("domain_coverage.json")
    print("support",Counter(x["component"] for x in c["support"]),"gaps",sum(len(s["places"]) for s in c["sections"]))
    if name=="handwritten_ro":
        unit=next(u for u in read("document.json")["units"] if u["id"]=="u-p0000-011")
        parts=unit["table"]["readings"][0]["pieces"]
        print([(t["row"],t["cell"],t["source"]["page_index"],t["source"]["item"],t["source"]["row"]) for t in parts])
    if name=="imnci_p60":
        print(Counter(x["cell"] for x in c["support"] if x["component"]=="figure_link"))'
```

Check F compared fresh estimates for all four PDFs with one model and
recovery off, sockets blocked. Exit 0, no outputs written. Input, cache
writes and output are extraction tokens for one expected attempt. There
are no assumed extraction reads. The amount and request limit cover the
whole run including later agents. Only the limit counts retries. These
are projections, independent of historical provider choice or actual
cache hits.

| PDF | Verification off → on, inputs | Writes | Outputs | Total USD | Request limit |
| --- | ---: | ---: | ---: | ---: | ---: |
| handwritten | 400750 → 978330 | 400750 → 852730 | 41040 → 71040 | 14.11 → 29.59 | 114 → 282 |
| handwritten_indic | 145948 → 362829 | 145948 → 312589 | 16617 → 28617 | 6.00 → 12.66 | 51 → 120 |
| imnci | 4006931 → 9751068 | 4006931 → 8570428 | 460780 → 742780 | 157.68 → 326.50 | 1089 → 2736 |
| get_photo | 358248 → 875607 | 358248 → 762567 | 36900 → 63900 | 12.72 → 26.67 | 102 → 252 |

The old unverified extraction ledgers, in the same order, include 59144,
5736, 903090 and 87057 read tokens. They are observations with differing
inputs, models and retries. The paired forecasts isolate the setting.

```sh
.venv/bin/python -B -c 'from pathlib import Path
import json,socket,sys,pydelity
from pydelity.costs import budget
def blocked(*args,**kw):
    raise RuntimeError("No network")
socket.socket.connect=blocked
original=budget.price_usage
def price(**kw):
    if sys._getframe(2).f_code.co_name=="estimate_extraction":
        rows.append(kw)
    return original(**kw)
budget.price_usage=price
out=Path("pydelity-output/reviewer-estimate-ae66464c")
assert not out.exists()
keys=["input_tokens","cache_read_tokens","cache_write_tokens","output_tokens"]
for n in ("handwritten","handwritten_indic_astra","imnci","get_photo"):
    p=Path("pydelity-output")/n
    pdf=Path("data")/(n.removesuffix("_astra")+".pdf")
    r=json.loads((p/"run.json").read_text())
    saved=[x for x in map(json.loads,(p/"cost.jsonl").read_text().splitlines()) if x["run_id"]==r["run_id"] and x["step"]=="extraction"]
    counts=lambda lines:[sum(x[k] for x in lines) for k in keys]
    print(n,"prior",len(saved),counts(saved))
    for verify in (False,True):
        rows=[]
        e=pydelity.estimate(pdf,output_dir=out,model="openai:gpt-6.3-astra",recover_obscured=False,verify=verify,pause=False)
        print(verify,len(rows),counts(rows),e.expected_usd,sum(s.requests_max for s in e.steps))
assert not out.exists()'
```

## Findings

### F-001 — A changed PDF inherits the previous PDF's generated schema

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- AC-017, AC-028, design § Reuse and publication. At `24617c7`,
  `pipeline/current.py:494–499,678–684` drops the prior index on a PDF
  change. `proposing/domain_schema.py:803–818,1521–1537` still reads
  `schema_proposed.json` but can no longer see the saved proposal for comparison.
  `pipeline/runner.py:4597` makes this decision before the new run.
- In check A the first run proposed a schema for a two-page form. With no
  edits, a different one-page PDF in the same folder received that identical
  schema as `edited`. Its ledger showed a mapper and no proposer. The warning
  said the previous results would be replaced.
- Replacing a PDF at the same path or reusing an explicit folder can force the
  new document into an unrelated structure and send the previous schema to
  the new run's provider. The existing other-PDF warning test stops before
  schema selection can demonstrate this.
- Preserve enough provenance to recognize unchanged machine proposals across
  a digest change, including an intervening pause or standalone call. Propose
  afresh for the new PDF while preserving genuine user edits and explicit
  schemas. Keep permission boundaries intact.
- **Resolved at `603c45e`.** In `c78b9d5`,
  `pipeline/current.py:98–108,465–491,722–726` keeps canonical proposal
  identities across digest changes without carrying over current outputs. At
  `proposing/domain_schema.py:811,1526` these participate in selection.
  A now proposes a different schema with no mapper. The new regression
  observes the actual request. Tester's separate edited-file and survey
  pause checks preserve the edit and propose afresh respectively. G
  concerns a different transition on the same PDF.

### F-002 — A stopped language change still publishes the old translation

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- AC-028, design § Reuse and publication. At `24617c7`,
  `src/pydelity/pipeline/runner.py:3970–3994` clears the in-memory document
  for a new translation. Lines 1086–1109 wait until after model setup and
  permission to spend to withdraw the saved one. Lines 2295–2300 load it and
  its dependents from the still-current index.
- Check B completed French, then selected Spanish and stopped on the cost
  limit. The loaded record identified a stopped Spanish run. Its public
  document and domain still specified French, with unchanged coverage.
  A caller can unknowingly consume the earlier language.
  Keeping previous files for resume is valid. The defect is their exposure
  through the current result.
- Withdraw the affected published document and dependent outputs as soon as
  a different translation is required, before setup, confirmation or budget
  checks can end the step. Preserve independently reusable answers. Check a
  stop, a failure and a subsequent successful resume.
- **Resolved at `603c45e`.** In `0176965`,
  `pipeline/runner.py:3983–3998` withdraws a non-reusable document and
  its dependents before model setup or a spending decision. In B both
  stops left the document, domain and coverage absent. Resume used just
  translation and simplification and delivered Spanish. The new test
  and Tester's refusal and missing-key cases agree. The pause in I
  occurs before this step starts.

### F-003 — A single number can count for two different amounts in a cell

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- AC-018, AC-020, design § Support and coverage. At `24617c7`,
  `src/pydelity/projecting/support.py:467–487,513–538` counts substring matches
  independently for each word against one normalized scalar. The same digits
  can satisfy different words. `merging.py:1922–1941` uses those ranges to
  decide whether a gap exists.
- In check C the only emitted amount was 100. A cited cell containing
  `10 100` received support for *both* values. Changing only the first
  amount to 20 correctly exposed the missing range. The projection checks
  accepted both. Users get no indication in coverage or review that 10 is
  missing. Existing quote and equal-contributor cases exercise different paths.
- Keep source word boundaries and require independent evidence for each
  credited range. Do not spend the same occurrence twice or credit ambiguous
  ranges. Retain valid normalized matches, explicit attributions and split
  quotes. The first cell must remain partly cited.
- **Resolved at `603c45e`.** In `684636c`,
  `projecting/support.py:468–485,511–540` counts complete normalized
  words across the cited fragment. C kept the distinct missing number
  visible and preserved both controls. The new test checks support, the
  gap and its issue. `projecting/projection.py:302–316,1027–1050` and
  `pipeline/runner.py:2158` check saved merge validity. Tester's refresh
  rebuilt coverage from saved answers without a projection request and
  the next run needed no requests.

### F-004 — Invisible text enters both ordinary page prompts with recovery off

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- AC-005, design § What reaches a page request. At `24617c7`,
  `src/pydelity/utils/visibility.py:178–184,255–281,299–312` accepts any
  contrast in a glyph's bounding box. Earlier unrelated ink in the box
  qualifies even if the glyph itself leaves the displayed page unchanged.
  `extracting/text_layer.py:816–819,849–858` emits the stored line and
  `extracting/llm.py:340,414` includes it in both requests.
- Check D put five white digits on white paper with a small black dot in
  each opening. The visible samples were identical before and after. Both
  ordinary user messages contained the digits. Blank-background and later
  cover tests do not detect this. No recovered view, PDF upload or provider
  access was involved.
- An extractor can receive concealed characters via a generated hint even
  where only a page image should have shown the dots. The separate whole-PDF
  disclosure does not cover this path. No real disclosure was observed.
- Require evidence of the glyph's own visible paint. Drop uncertain spans
  from hints, comparisons and corrections consistently. Keep genuine visible
  text, including the existing multilingual and rotation cases. Recheck
  reuse of facts and pages made with the old filter.
- **Resolved at `603c45e`.** In `8c9b942`,
  `utils/visibility.py:40–74,255–284,371–435` tests contrast against
  the glyph's own paint at 144 and 200 dpi. D kept the pixels identical
  and excluded all five digits from the guide and both prompts. The new
  test retains a visible line. `surveying/facts.py:316–341,432–479`
  refreshes the filtering inputs. Tester's old-output run requested
  only the affected page again after the survey. Conservative losses
  are recorded below.

### F-005 — Resume ignores a saved schema correction and requests another mapping

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- AC-017, AC-027, AC-028, design § Reuse and publication. At `603c45e`,
  `proposing/domain_schema.py:923–926,1352–1372` saves the reviewed answer
  before publishing its corrected schema. Lines 803–818 and 1519–1535
  decide whether the file on disk is an edit. `pipeline/current.py:456–462,722–726`
  distinguishes the published proposal hash from temporary hashes but
  supplies only the latter for this comparison.
- Check G starts with one unreviewed proposal and enables schema verification
  for the same PDF. Stop after the verifier's accepted correction reaches
  the answer file and before the schema replacement begins. At this point
  the only saved answer identifies the new schema. The index still records
  the earlier file as generated. The reader misses this evidence because
  the PDF has not changed and replacement has not begun.
- The next run treats the untouched file as a user edit, retains the
  uncorrected schema and requests a mapping and its verification even
  though the accepted answer is saved. This changes the schema delivered
  to projection and can incur two avoidable charges. No real charges here.
- Compare the file with the indexed canonical identity of the last published
  generated proposal in this directory as well as pending replacements and
  saved kept answers. Resume should publish the saved correction without
  another request. Preserve real edits, including a user restoring the
  original after successful publication, and keep explicit schemas and
  recovery directories independent.
- The caveat in `docs/src/content/docs/guides/domain-schema.md:251–271`
  describes this interrupted write in earlier versions. I reproduced it on
  a single current installation with the answer and index intact. The
  current AC-028 and design explicitly require interrupted runs to publish
  valid results and reuse saved work. A manual deletion workaround cannot
  establish that outcome. This case involves no manual edit or deletion.
- **Resolved at `b749645`.** `pipeline/current.py:456–462,722–730`
  now supplies the indexed generated hash, falling back to candidate
  hashes across an interrupted replacement. The comparison in
  `proposing/domain_schema.py:802–817,1351–1373,1522–1527` recognizes
  the untouched proposal in G. Resume published the saved correction
  with zero requests. The new test checks the file and result. Tester
  also edited during interruption and restored the original by hand
  after publication. Both genuine edits remained edits.

### F-006 — Loading a paused run returns the wrong schema

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- AC-017 and AC-028, design § Reuse and publication. At `603c45e`,
  `pipeline/runner.py:4601,4610` resolves the supplied schema. Lines
  1612–1616 pause after translation before lines 3383–3385 can withdraw
  the old notes. Lines 2301–2314 and 2344–2353 load the notes by the
  evidence pack, which intentionally omits translations. The dependencies
  at `pipeline/current.py:219–226` still match the old proposal and answer.
- In H and J a user supplies a new schema and requests French on the same
  PDF. The default pause returns no schema notes, but reopening the run
  pairs the new schema path with the old, different generated schema.
  This happens in both a schema-only and a full run. A caller can inspect
  or consume the wrong structure as current. The next run uses the supplied
  schema, confirming that a new mapping was needed.
- Before publishing a pause, hide notes and dependents that disagree with
  the already selected schema inputs. Keep the new document, genuine edits
  and reusable answers intact. Check that the returned and reloaded results
  agree for the changed input and that matching notes can still be reused.
- **Resolved at `b749645`.** `pipeline/runner.py:1601–1614,3618–3631`
  checks reuse through `plan_schema` before a pause and withdraws
  incompatible notes and dependents. See also
  `proposing/domain_schema.py:1411–1448`. H and J hid the previous
  proposal for a supplied schema, including on reload, with and without
  `schema_only`. H resumed with the user's schema. J and the new
  parameterized test confirm that matching notes remain available.

### F-007 — The pause after assembly exposes the previous language

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- AC-028, design § Reuse and publication. At `603c45e`,
  `assembling/assembly.py:917–919,1359–1427` carries translations for
  matching texts into the new document without checking the requested
  target. It clears the translation fingerprint, inputs and answers but
  retains the language and translated text. `pipeline/runner.py:1601–1609`
  can return before the guard at lines 3983–3988 runs.
- Checks I and J changed assembly instructions and selected Spanish after
  French. The default pause leaves 36 translations labeled French in the newly
  assembled document, both directly and through `load`. A consumer of
  the current document gets the wrong language until the next run.
  This precedes the translation step entirely. F-002 concerned a stop
  inside that step and its correction passes B.
- Keeping translations when the user turns translation off is deliberate
  (`docs/src/content/docs/guides/translation.md:188–198`). J distinguishes
  that case and an unchanged target from an explicit change. Only the
  last conflicts with the new selection in this check.
- Keep the assembled text available for inspection at the pause. Do not
  publish the superseded translation record, values or associated plain
  and styled variants as current for an explicitly different target.
  Retain reusable answer files and the documented behavior when disabled.
  Verify the pause, reload and subsequent translation.
- **Resolved at `b749645`.** `assembling/assembly.py:917–919,1385–1391`
  now rejects a different target before copying. I and J returned and
  reloaded zero French translations when Spanish was requested. Resume
  delivered Spanish. The staged test checks translated plain text and
  styles too. The same-language and disabled controls retain all 36 on
  this assembly-only change. K–M test different combinations of
  settings that also affect reuse.

### F-008 — Rechecking pages or page breaks drops saved translations and plain text

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- AC-030 and AC-028, design § Decisions and corrections and § Reuse and
  publication. The same PDF and unchanged texts should keep their existing
  variants when the corresponding option is off, unless overwritten.
  See `assembling/assembly.py:48–56` and the guides under
  `docs/src/content/docs/guides/`, `assembly.md:533–540` and
  `translation.md:188–201`.
- At `b749645`, finish a French run, then leave `translate_to` unset
  and turn on only page-break verification. Alternatively, change
  extraction instructions. Neither run uses overwrite. K and L show the
  same loss after completion and reload. K loses translations and both
  kinds of plain text on all 36 texts when plain text is also off.
  The characters, languages and styles match. L loses the translation
  and its plain version even with plain text on. A cited whole string
  in `domain.json` loses them and the domain loses the language, while
  the extracted values and citations are unchanged. A consumer can
  silently lose an entire set of translated fields. The answer files
  remain usable. Re-enabling the options restored them without requests.
- `pipeline/runner.py:1725–1735,2770–2782` invalidates a page or
  withdraws the document even for a new review of a break. In
  `pipeline/current.py:193–205,474–491,739–742`, withdrawal removes
  the document's entry. `utils/files.py:100–104` then reports it absent.
  `assembling/assembly.py:2626–2640,3616,3747` consequently supplies no
  previous document for the per-text checks at 426–440, 917–919 and
  1385–1407. `projecting/merging.py:1767–1779` and
  `projecting/projection.py:860–873` propagate the missing variants.
  Rebuilding only assembly leaves the previous input available and
  passes, as in `tests/pydelity/translating/test_translation.py:1176–1235`.
- Keep valid per-text variants available to assembly across withdrawal
  and resume, without exposing an obsolete document as current. Require
  the same PDF, permission, text, language and styles. Respect overwrite,
  damage checks and active translation settings. Check the completed and
  reloaded document and cited strings, including verification alone, with
  no need to buy the retained variants again.
- **Resolved at `5172d82`.** The index retains candidate hashes across
  withdrawal and replacement in `pipeline/current.py:229–241,374–405,502–545,772–792`.
  Assembly checks the previous document before matching text, language
  and styles in `assembling/assembly.py:2502–2527,3767–3769`. K kept
  the variants on all 36 scan texts. L kept the whole cited note and
  variants with either plain-text setting. N and P confirm interruption recovery, damage handling, edited
  schema preservation and isolation. Tester also checked deletion,
  overwrite and an end-to-end run in the separate recovery directory.

### F-009 — A pause shows translations made under superseded instructions

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- AC-028, design § Reuse and publication. At `b749645`, translate to
  French, then change assembly instructions and tell translation to
  keep a particular term in English. Leave French selected and accept
  the default pause. M returns and reloads the French term `Rouge`
  for `Red` and shows it in `report.html` even though that wording
  conflicts with the new instruction. The saved document no longer
  identifies the translation inputs. A reader using the current result
  can take the superseded wording as valid.
- `assembling/assembly.py:1314–1329,1385–1431` matches target, source
  text, runs and source language. It copies the translation and variants
  and clears the inputs and fingerprint. `pipeline/runner.py:1601–1609`
  can then pause before the translation step checks the actual request.
  `report/html.py:3038–3071,3383–3396` counts and displays the old text
  as a translation. A date and a skipped step do not say which texts
  are valid for the selected settings.
- Translation itself includes instructions in the answer key at
  `translating/translation.py:492–501,934–943,1170–1184`. On resume
  it rejected reuse and sent the new instructions. With no change to
  translation instructions the same control reused `Rouge` with no
  requests. F-007 concerned changing the target language. This failure
  occurs with the language unchanged and translation still enabled.
- When translation is requested, use its per-text validity rules before
  publishing held values at an assembly pause. Keep incompatible
  translations, plain versions and styles out of the returned and
  reloaded document and report. Preserve the source, compatible reuse,
  disabled-option retention and saved answers. Check both branches in M
  through the pause and resume.
- **Resolved at `5172d82`.** `pipeline/runner.py:3198–3223` checks the
  assembled document before publishing it. The checks in
  `translating/translation.py:1371–1404,1833–1890` consult compatible
  saved answers and required reviews. The checks at `1028–1066,1891–1941`
  keep the plain version available for matching wording and runs. In M,
  a change of instructions hid `Rouge` from the return, reload and HTML.
  Resume requested and kept the new wording. Unchanged instructions
  kept `Rouge` and resumed without a request. The suite also checks
  styled values and both outcomes for the withheld plain version.

### F-010 — Reloading after cancellation pairs a new survey with obsolete pages

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- AC-028, design § Reuse and publication. At `5172d82`, complete the
  two-page scan at 0°. Change the survey instructions. The new accepted
  survey sets both pages to 90°. With pauses off, cancel after the new
  survey is published, before page planning completes. In R and S,
  `pydelity.load` reports interruption and returns the new survey **with
  both 0° pages**, their break, the entire previous document, schema
  notes, extracted values and coverage. The run status does not identify
  which of these objects are obsolete. A consumer reading the latest
  result can use pages and cited outputs based on the wrong orientation.
- S uses public asynchronous cancellation. Even a subsequent successful
  standalone `survey` call with the same settings leaves this mixture on
  reload. A normal pause in R hides the pages and break. Resuming the
  changed survey in either case actually requests both extractions again
  and returns two 90° pages. The unchanged-profile control U resumes
  without any requests. No claim about which angle a real model would
  choose is needed. The saved inputs disagree.
- At this revision `surveying/facts.py:319–325` suspends pages for a
  refresh of the facts. The facts here still match. In
  `pipeline/runner.py:3892–3902,3939–3950` a new survey replaces the
  previous one. `surveying/survey.py:1638–1639` writes it. Page entries
  track their image crops independently of the survey in
  `pipeline/current.py:148–166`. With no pause,
  `pipeline/runner.py:3830–3837` starts preparing prompts before
  `1731–1743` can hide invalid pages. That preparation awaits PDF work for
  every page in `extracting/extraction.py:1592–1626`. The interruption
  handler at `pipeline/runner.py:4676–4678` records the stop. On inspection,
  `pipeline/current.py:674–690` still accepts the earlier page fingerprints.
  `pipeline/runner.py:2197–2211,2304–2309` loads the chain when a survey is
  present. The survey-only path at `4881–4884` suspends pages only for a
  newly completed survey.
- Keep previous page candidates private from inspection **before** a
  replacement survey can become current, including during preparation,
  interruption and failure. Restore only pages and dependents whose
  effective inputs still match. Preserve reusable answers, judgments,
  edits and compatible text variants. Check changed and unchanged
  profiles, ordinary pauses, cancellation, standalone reuse, reload and
  full resume. The existing page suspension and selection mechanisms
  at `pipeline/current.py:919–949,989–999` distinguish inspection from
  possible reuse.
- **Resolved at `0550db9`.** In `aaf372e`, the receiving folder hides
  its pages before a survey is written or copied into it. See
  `pipeline/current.py:374–391,923–954,968–1005`. `surveying/facts.py:319–325`
  targets the folder being refreshed. `pipeline/runner.py:1707–1744`
  restores checked pages and `2029–2056` checks the survey's break hints
  as well as the two page hashes. R, S and U hid both pages and
  the break until validation. W and X checked the absence of all four
  later results. The 90° and 0° resumes respectively made four and
  zero requests. T kept both pages but rejected an obsolete break.
  F-011 occurs without a survey write.

### F-011 — An interrupted run can show results for the previous settings

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- AC-028, design § Reuse and publication and § Technical Acceptance
  Criteria. At `0550db9`, run the two-page scan to completion in French.
  Select Spanish on the same PDF and cancel `arun` during page preparation
  after survey reuse. Z uses the public API. `load` gives an interrupted
  Spanish run with the complete previous French document, domain and
  coverage. The recorded step list contains only the reused survey.
  There is no indication on the returned outputs that they are obsolete.
- Changing only the neighbor count from one to zero or enabling styles
  likewise returns two pages made with the prior settings, the old break
  and the entire dependent result. AA reproduces the mismatch on a
  deterministic preparation failure. With a supplied schema the old
  proposed notes are still returned. Successful resumes use the new
  inputs. The unchanged control needs no requests. A caller inspecting
  progress can consume the wrong language, page readings or schema even
  after the call has ended. This is wrong output under the major-only bar.
- `pipeline/runner.py:4645–4672,3277–3305` resolves the schema and
  publishes the new settings. At `3894–3900` reuse returns without
  writing a survey, so `pipeline/current.py:384–387` never suspends
  anything. At `pipeline/runner.py:3831–3837`, prompt preparation awaits
  PDF work across all pages (`extracting/extraction.py:1592–1626`)
  before page selection at `pipeline/runner.py:1707–1744` or later
  checks can invalidate any result. The handlers at `4676–4681` and
  `1845–1853` record the exit. `pipeline/current.py:679–695` and
  `pipeline/runner.py:2267–2324` still accept the previous outputs as
  a consistent set without reconciling them with the new settings.
- Before exposing changed run settings, withhold incompatible or
  unchecked results and their dependents from inspection. Cover reused
  surveys and early failure as well as cancellation. Only restore
  candidates after validating the inputs that actually affect them.
  Preserve compatible answers, edits, variants and valid progress, with
  zero extra requests on unchanged resume. Check Z and AA through reload
  and resume, including the language-only and supplied-schema cases.
  A fix limited to changed page fingerprints would miss both.
- **Resolved at `3bf3db2`.** `pipeline/runner.py:4755–4759` suspends the
  survey and dependent results before recording the new settings.
  `pipeline/current.py:697–705,839–851,941–968,1008–1023` permits planning
  against intact candidates and keeps them out of inspection. The runner
  restores the survey, pages, break decisions, checked document, notes
  and pair at lines 3983, 1752, 1769, 2799, 3247, 4124, 3461, 3748 and
  3022. Z and AA hid all six results and each completed resume matched
  reload, including language and schema changes. The unchanged control
  required no requests. See the current checks below the matrix.

### F-012 — A covered checkbox discloses its state with recovery off

`Severity`: `P0` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AB compared pixels, facts, both requests
  and explicit denial on repeat. The opaque widget leaves either state
  unknown. Outlined visible controls give false and true. The clipped pair
  is absent. `utils/visibility.py` now isolates the control and compares
  distinguishable appearances. `surveying/probe.py` and
  `extracting/prompts.py` carry only the supported result. See also the
  radio and missing-appearance checks and F-004.

- AC-005, design § What reaches a page request, visible evidence.
  At `3bf3db2`, `surveying/probe.py:591–629` checks ordinary annotations
  but misses a covering widget. Text from the cover qualifies as evidence
  of an underlying check. An Off appearance needs no text at all.
  `extracting/extraction.py:1413–1420` admits this field and
  `extracting/prompts.py:355–362,493–500` spells out its stored state.
- In AB the two covered pages looked identical at four resolutions.
  The actual requests sent to both local agents differed on the concealed
  consent decision. The ordinary page records retained it as well.
  Removing the cover made the drawings different and preserved both
  legitimate readings. This confirms the I-01 case independently of
  whole-PDF transmission. No real document or provider was involved.
  A user can disclose a concealed choice just by running the default
  extraction. The missing-appearance test in
  `tests/pydelity/surveying/test_probe.py:359–388` has no overlapping widget.
- Require visible evidence attributable to the specific control. Withhold
  both positive and negative states when obscured or uncertain, including
  from facts, comparisons and correction messages. Check radio controls
  on the same path. Invalidate affected saved measurements and dependents
  so reuse cannot reintroduce the disclosure. Preserve the visible controls.

### F-013 — Different PDFs can supply the identity, request and report for one run

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** `utils/pdf.py` takes one byte snapshot for
  counting, digest and PDF evidence. Traced it through ranges, `PdfWorker`,
  uploads and inline use to `report/images.py`. The source for AD's mixed
  reads is gone. T-2 and Tester's between-call changes support the current
  guarantee. The user explicitly withdrew the in-call substitution
  requirement. I did not repeat AD or require mutation guards.

- AC-003, AC-005, AC-023, AC-028 and AC-034. At `3bf3db2`,
  `utils/pdf.py:250–256` counts and hashes separate reads. Later
  `pipeline/runner.py:2688–2695,3366–3370,4030,4738–4742`,
  `surveying/facts.py:469–495`, `providers/uploads.py:494–535` and
  `report/images.py:117–148` can reopen a replaced path. The check
  in `extracting/rendering.py:113–120` cannot protect those reads.
- AD changed a file between counting and hashing, then independently
  during measurement, after confirmation and during rendering. The
  mocked upload received the replacement bytes under the original PDF's
  digest. Restoring the original left its cache pointing to that upload.
  Survey reuse took no requests. The report also labeled a page from
  the replacement as original. This can send the wrong file and present
  evidence for another document. No live disclosure or unauthorized
  supplementary image was needed to show it.
- Use one verified source throughout a run or reject any different bytes
  before they are used, sent, cached or published. Include worker reads,
  inline fallback and report assets. Check replacement and restoration
  as well as stable ordinary and authorized inputs.

### F-014 — Losing the index turns another PDF’s proposal into a user edit

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** `proposing/domain_schema.py` requires
  `_proposal_generated` or `_owns_schema_edit` before implicit selection. An
  empty index establishes neither. `pipeline/current.py` binds the original
  write, canonical hash, issuing PDF and permission. Tester's missing-index
  control stopped without a request. See the AC diagnostic limit and the
  intact F-001 and edited-schema controls.

- AC-017 and AC-028. At `3bf3db2`, `pipeline/current.py:117–128,667–673,
  839–851` withholds unbound files on inspection but starts an empty index
  on a new run. `proposing/domain_schema.py:802–817,1518–1534` can no
  longer identify the generated file. `pipeline/runner.py:4742` adopts
  it as a user choice.
- AC removed only `current.json` from a completed run and used a different
  PDF with no supplied schema. The mapper received the first PDF's
  unchanged proposal as an edit. A with an intact binding still proposes
  anew. This is a separate failure from the resolved F-001 and can put
  new data into an unrelated schema.
- Preserve the ambiguous file. Require reliable provenance or an explicit
  choice before adopting or replacing it. Retain same-PDF edits and the
  intact different-PDF control.

### F-015 — A run can replace its supplied schema or delete its source PDF

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** `_check_destination` compares active inputs
  and aliases before replacement. Answer cleanup requires ownership. AC
  returned `ConfigError` for both the supplied schema at `run.json` and the
  PDF under `schema/` with overwrite. Both retained their exact bytes. The
  first sent nothing. See also batch 13.

- AC-017 and AC-028. At `3bf3db2`, `pipeline/runner.py:4738–4759`
  reads a supplied schema before writing the run record to the same
  destination. Under overwrite, `proposing/domain_schema.py:778`
  calls `utils/answers.py:74–94`, which unlinks every direct file.
- AC supplied valid JSON at `alias/run.json`. Even with overwrite off
  and no requests before a budget stop, the original was replaced.
  A separate overwrite run completed and deleted its active input
  `overwrite/schema/scan.pdf`. These exact collisions are uncommon
  but can cost the only copy. The cleanup described in
  `docs/src/content/docs/guides/reruns.md:222` does not protect active inputs or meet
  `docs/src/content/docs/guides/domain-schema.md:296–300` for the supplied schema.
- Check active input identities against output destinations and intended
  cleanup before modifying files or spending. Reject unsafe overlaps.
  Preserve the supported editable proposal and ordinary answer cleanup.

### F-016 — A failed or incomplete ledger write understates spend on resume

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AC's pre-append failure left one unresolved
  attempt. The post-append failure left one confirmed USD 0.024 response. A
  torn or lost row left USD 0.216 confirmed and USD 0.024 missing. Both
  refused further spending under a cap. A complete unterminated row
  survived. Checked `costs/accounting.py`, ledger, budget and Tester's fault
  and cancellation results together.

- AC-025 and AC-027. At `3bf3db2`, `providers/ledger_model.py:514–541`
  has a priced response before appending. `costs/ledger.py:61–68,90–120,
  142–161` skips a torn tail and discards it on append. Only parsed
  entries contribute to cost or uncertainty. The warning at
  `pipeline/runner.py:1664–1676` leaves `costs/budget.py:512–520`
  able to approve spending using a known underestimate.
- AC failed a write before or after a simulated USD 0.024 append. Only
  the latter counted the response. A damaged final row in a completed
  run gave a warning but understated both the previous and resumed
  totals by USD 0.024 with zero unpriced requests. A user can exceed
  a cap without the required decision. The large cap in the probe
  demonstrates continued spending, not an actual invoice or overrun.
- Keep unresolved usage durable across failure and restart. Reconcile
  confirmed entries exactly once and account for outstanding uncertainty
  in displayed totals, estimates and the budget decision before further
  spend. Preserve valid final rows without newlines. This does not
  require detecting arbitrary edits to a valid ledger.

### F-017 — Refusing a new budget destroys reuse of valid paid answers

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AC's two USD 0.01 refusals sent nothing.
  Returning to either original configuration took zero requests and agreed
  with reload. The published selection can be withdrawn without losing the
  intact producer and review evidence used by the next plan.

- AC-027 and AC-028. At `3bf3db2`, `pipeline/runner.py:1749–1752,1822,
  3991,4029` invalidates work before the spending decision.
  `pipeline/current.py:540–552,676–687` removes the entries needed
  to reuse it even if nothing replaces the files.
- AC changed survey instructions or enabled page verification with a
  USD 0.01 cap. Both attempts stopped without requests. Returning to
  the exact original settings on unchanged files bought another survey
  or two extractions and a break judgment. The ordinary unchanged
  control in AA costs nothing. Hiding incompatible outputs is necessary.
  Making users buy the original answers again after refusal is avoidable.
- Keep validated candidates available privately through refusal until
  replacement or explicit discard. Check both refusal paths for no stale
  public results and zero requests on return to the original inputs.

### F-018 — Verbose retry logs expose source text and rejected values

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AE sent the synthetic quote back and then
  exhausted retries. Neither marker reached the DEBUG sink in either ruling.
  `utils/check_retries.py` restricts names and locations and counts failures
  separately from the detailed corrective prompt.

- AC-004 and AC-005, design § Permission and saved results. At
  `3bf3db2`, `projecting/validators.py:1098–1117` includes both the
  quote and the printed lines in its correction. `utils/check_retries.py:
  315–322` logs that message before either ruling. `cli.py:152–155`
  enables this sink for verbose runs.
- AE found both synthetic markers in the log for retry and exhaustion.
  This path also handles authorized text, so logging can expose values
  to anyone collecting stderr even when a later correction succeeds.
  The ordinary startup notice itself was clean.
- Log the check, location, counts and disposition without answer or
  source values. Keep needed correction evidence in the permitted
  request. Check ordinary and verbose output for both rulings.

### F-019 — A tiled page makes paused runs pay for extraction indefinitely

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** Traced AH2's failure through `rendering.py`
  and `extraction.py` at `_producer_record`, page planning and evidence
  preparation. Authorized execution locally rechecks failed evidence. Equal
  failure can reuse the visible answer with a warning. Changed metadata
  misses. An estimate cannot establish the recheck. DEV-008's sentinel
  reached completion on the third call and Tester rechecked I-07. No
  supplementary view was generated here.

- AC-007 and AC-028. At `3bf3db2`, AH2 takes the incomplete replay
  path in `extracting/replay.py:167–184,282–307`. The ordinary image
  works. `extracting/rendering.py:497–518` records failure. Even with
  identical evidence `extracting/extraction.py:989–995,1604–1619`
  never reuses such a page. `pipeline/runner.py:3919–3935` pauses
  again after the replacement.
- A checkerboard with two overlapping rectangles produced three
  successive mock extractor calls and no progress after the survey.
  AH with only one rectangle finished. This requires recovery enabled
  and normal pauses. No real document or spending was involved.
- Preserve visible-only output for effects that cannot be isolated.
  Recheck transient failures locally and avoid purchasing the same
  reading repeatedly for the same unavailable evidence. Never mark
  a failed replay as a successful supplement.

### F-020 — Retained translations and plain wording lose their verifier warnings

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AF retained the translation objection with
  all nine translations after reassembly and while translation was off. Both
  simplifier objections survived with all three sets of nine variants.
  Reload agreed. `assembling/wording.py` reselects the evidence used for
  retained members. Changed instructions still withhold incompatible work.

- AC-028 through AC-030. At `3bf3db2`, `assembling/assembly.py:426–440,
  1397–1425` retains text without its answer records or issues.
  `translating/translation.py:252–257,606–627,1876–1887` can skip
  registration for held wording and discard translation review.
- AF changed assembly instructions with translation off. The objected-to
  translation remained but its unresolved issue vanished. Switching
  plain text off separately dropped both simplification warnings without
  replacing either wording. Reload agreed. A reviewer can no longer
  tell which surviving text was disputed. The checks at
  `tests/pydelity/translating/test_translation.py:894–947,1367–1427`
  cover initial objections and clean retention separately.
- Carry the unresolved decision and source with each retained variant
  through reassembly, pauses and disabled steps. Retire it when the
  wording is discarded or the issue resolved. Check on, off, on again,
  changed wording and unchanged reuse.

### F-021 — A repeated label discards its new picture association

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AG's repeated B now carries `u-p0001-002`
  on the retained cell. The picture also survives as a distinct unit. Traced
  the repeated source in `assembling/chains.py` into the independent place
  and link evidence. Broken and competing claims remain distinguishable.

- AC-012, AC-013 and AC-019. At `3bf3db2`, `assembling/chains.py:
  2102–2106` drops the repeated cell. Lines 839–843 and 3481–3487
  only find placements via retained sources or offered IDs and excuse
  left-out sources. `assembling/validators.py:369–375` disallows
  offering that already placed figure again.
- AG repeated B in the first column and continued the second column.
  The new picture belonged to the later B. The joined row kept both
  texts and the independent figure survived, yet every figures list was
  empty and review was clear. Downstream models and coverage lose the
  association entirely. The joined-picture fixture at
  `tests/pydelity/assembling/test_chains.py:4523–4591` keeps its cells.
- Preserve the explicit placement when the repeat has a known destination.
  Otherwise surface the unresolved association. Keep one independently
  citable figure and avoid inferring a destination from proximity.

### F-022 — A malformed break decision stops assembly with an indexing error

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AG's negative header count now yields
  `joins` and `verdict_not_applied` while preserving the original tables.
  Positive overflow splits the chain. Checked the application bounds
  independently of the initial verdict checks.

- AC-028 and AC-029. At `3bf3db2`, AG gave one later row, a split-row
  join and −2 repeated headers. `assembling/chains.py:2025–2039,2068–2070`
  limits only excessive positive counts, then indexes outside the list.
  This raised `IndexError` from the ordinary public pipeline. A retained
  decision can hit the same path again.
- Validate the bounds before applying the join, including retained
  decisions. Keep usable pieces with the unresolved problem when the
  join cannot be applied. Preserve zero and valid positive counts.

### F-023 — Table checks accept missing cells, zero spans and reassigned amounts

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AG found the interior hole even with the
  last column occupied. The complete grid passed. A zero span or cross-row
  reassignment split the chain with its sources intact. The straight append
  preserved the three pairs. See Q-1 for the distinct within-row model
  decision.

- AC-010, AC-013, AC-029 and AC-030. At `3bf3db2`,
  `extracting/validators.py:1585–1609,2068–2075` compares the furthest
  occupied column. In AG a final column spanning both rows hid a hole
  in the middle of row two. Both the complete and deficient rows passed.
- `assembling/validators.py:1708–1712,1769–1776,1844–1872` counts
  references and checks page order without enforcing the reconstructed
  grid and source row membership. `assembling/chains.py:371–397` copies
  the result. AG published a zero column span and, separately, A/90
  and B/10 in place of A/10 and B/90 for a simple append. Each review
  was empty. These contradictions require no reading of the PDF.
- Check occupied positions and legal spans in extraction and rebuilt
  grids. Validate source membership and relative order for simple row
  appends before accepting replacements. Preserve explicit empty
  cells, genuine split rows and valid column expansion such as
  `tests/pydelity/assembling/test_chains.py:4063–4121`.

### F-024 — Citing a row and one of its cells can reverse a quote

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AE rejected South North on the overlapping
  North cell and North/South row. It gave no support.
  `projecting/positions.py` matches the shared printed sequence by leaf
  before projecting ranges back. Legal ordered multi-source quotes still
  resolve.

- AC-017, AC-018 and AC-020. At `3bf3db2`, `projecting/validators.py:
  1103–1113` deduplicates identifiers and joins lines.
  `projecting/support.py:248–260,634–658` can visit a source again
  through its parent. In AE, citing the row North, South and its first
  cell made South North pass as verbatim with both cells fully credited.
  A correction can therefore assert an order absent from the source.
- Walk each contributing source position once in order, including shared
  ancestors, before checking and resolving the quote. Retain identical
  text at distinct positions and explicit cross-cell readings.

### F-025 — Added markers pass as printed and incomplete quotes inherit whole translations

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AE rejected an invented sign, checkbox and
  quantity. A partial negative amount lost whole-value variants and left the
  minus uncovered. The whole negative retained them. AM matched the real
  list with or without its markers. The current resolver uses the cited
  sources' own prefixes.

- AC-017, AC-020, AC-028 and AC-030. At `3bf3db2`,
  `projecting/validators.py:1111–1113,1897–1919` uses all entry markers
  and removes prefixes from both sides. `projecting/support.py:662–670`
  and `projecting/merging.py:1594–1600,1767–1780` also apply a relaxed
  comparison. `projecting/projection.py:191–196` hashes global markers.
- AE accepted an added minus before 100, a checked box before Consent
  and, with an unrelated marker, 12 before cartons. Quoting 100 from
  − 100 left the sign uncovered but attached the complete signed text's
  translation. These are observable additions and a contradictory
  whole-text claim. No interpretation of the symbol is required.
- Limit marker allowances to the printed source and keep legitimate
  omissions of actual entry markers. Require evidence for additions.
  Decide completeness from actual contributing positions and attach
  variants only for a complete single text. Retain the permitted
  substring with its gap. The symmetric comparison in
  `docs/src/content/docs/reference/projection-checks.md:164–184`
  explains the result. Preserve the design's entry-marker allowance
  without extending that rule to invented content or to variant identity.

### F-026 — Validated quotes can lose the strike over an entire amount

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AI preserved a whole styled run for
  original and NFC Hangul, Bengali and accented Latin text through the
  trailing digits. AM retained styles and two supports in both marker forms.
  Matching and style placement share the original character positions.

- AC-017, AC-030 and AC-031. At `3bf3db2`,
  `projecting/merging.py:1374–1405,1590` builds marked lines for
  `styles.py:198–209,692–708`. Its separate character grouping and
  search cannot align some equivalent strings or omitted list prefixes.
  In AI the Hangul and Bengali equivalents kept full support yet lost
  the strike and color through the trailing 100. Identical spelling
  and composed accented Latin retained them. AM lost both strikes only
  when the quote omitted list markers. A struck amount can look active.
- Use verified source positions including normalization and actual marker
  boundaries when copying styles. Check both spelling directions,
  retained or omitted prefixes, the suffix and disabled styles.

### F-027 — Partial marks and changed numeric scale can leave no coverage gap

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AE left the unquoted slash at [1,2), with
  no gap on the full mark. It exposed attached and spaced signs and percent
  marks as well as the displaced decimal for 125 or 12.5 against 1.25. The
  numeric controls below also exercise inferred and explicit credit.

- AC-018 and AC-020. At `3bf3db2`, `projecting/support.py:279–289,
  299–308` credits an entire combining group to a partial match.
  In AE the box without its combining slash and the complete box each
  got [0,2) with no gap. The unquoted stroke can reverse the reading.
- Lines 321–346 and 525–540 also skip attached punctuation and collapse
  digit groups. A quote of 100 from -100 or 75 from 75% left no gap.
  Both 125 and 12.5 covered all digits of 1.25. The separated percent
  and minus controls exposed omissions. This differs from reusing one
  occurrence to cover two separate amounts in F-003.
- Attribute only matched positions, preserving canonical equivalence
  and real split evidence. Keep omitted strokes, numeric signs,
  separators and scale marks discoverable. Preserve ordinary word
  comparison without imposing a locale or interpreting quantities.

### F-028 — An empty answer or one boolean can cover missing cell content

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AE's blank answer raised `shape`.
  Attributing true to both amounts raised `places` and left the entire text
  missing. A real unchecked mark supported false. Checked the separate mark,
  checked-state and scalar routes in `projecting/support.py`.

- AC-018 through AC-020. At `3bf3db2`,
  `projecting/support.py:159–178,193–208,227–236,476–484,610–619`
  accepts blank payloads and treats a boolean's whole attributed
  fragment as a mark. AE attributed a single true flag to the six
  characters of 10 100. Neither amount appeared in the answer.
  A space attributed to a checked box also passed. Neither left a gap.
- Require a surviving representation for credit. Bound mark attribution
  to actual mark components, keeping ordinary text independently
  accountable. Preserve legitimate blank properties, real false and
  zero values, and mixed cells. Check both fragment and state or picture
  qualifiers. Do not make missing coverage itself a retry condition.

### F-029 — A retained table with additional field content crashes coverage

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AK retained the malformed combination with
  a `content` issue. The public path reached coverage and reload with
  uncited window and section diagnostics. `Place.parts` associates each
  printed contribution with its own leaf, including the extra field.

- AC-021, AC-028 and AC-029. At `3bf3db2`, AJ retained the content
  discrepancy and four texts from a two-cell table and a field.
  `projecting/places.py:828–832,1137–1153` assigned two leaves.
  `projecting/support.py:142–145` indexed once per text. AK reproduced
  the `IndexError` in a full run via `projecting/merging.py:1925–1933`.
  The normal retained-answer path cannot finish.
- Construct content and source associations together. Preserve the
  discrepancy, usable child content and any unassigned evidence without
  a positional overrun. Exercise first publication and resume.

### F-030 — A repeated field in a retained schema key crashes the merge

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AI and AM reproduced the repeated key
  warning. The invalid rule no longer drives destructive key extraction. The
  two records stayed separate and the single required key merged them
  normally. Checked the retained-rule path as well as supplied validation.

- AC-028 and AC-029. At `3bf3db2`, `proposing/validators.py:679,1710`
  screens supplied schemas. A generated proposal can remain with the
  problem in `proposing/domain_schema.py:534–540,580–595`.
  `projecting/merging.py:1120–1129` pops the same field twice.
  AI, AM and AN show the key warning and a `KeyError` merging two
  matching records with a repeated sku key. A single key merges normally.
  This is a merge check on a retained rule, not a claim that supplied
  malformed schemas pass input validation.
- Keep the warning. Treat an invalid identity rule as unusable before
  mutating any contributor. Keep separate records unless a valid rule
  supports combining them. Check retained and reloaded proposals.

### F-031 — Record identity changes with nesting, numeric spelling and window order

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AI retained two records and distinct
  pointers in both flat and nested arrays. All six window orders kept three
  separate steps. Required keys 1 and 1.0 gave one record with both
  contributors. Checked `_groups`, `_prepare_keys`, numbering and final
  order, including unresolved, array-valued and user `$n` keys.

- AC-017, AC-018, AC-020 and AC-030. At `3bf3db2`, AI and AN used
  accepted schemas and window answers. `projecting/merging.py:887–901,
  1656–1660` treats inner arrays as plain values. Equal B records from
  distinct places became one nested object with two supports. Flat
  position-keyed records remained distinct.
- Lines 980–984 and 1634–1636 compare serialized values. The numeric
  keys 1 and 1.0 pass the same integer enum at
  `projecting/validators.py:869–873,944` but create separate records.
  Lines 439–440, 1180–1186 and 2026 combine before knowing the final
  rule. With the plan schema in `tests/pydelity/projecting/test_projection.py:69`,
  the same three contributors gave two steps or three depending on
  which end held the ambiguous choice. No issue explained the loss.
- Apply the common identity rule to original contributors before
  collapsing them. Preserve nested record identities. Use consistent
  numeric equality for keys and IDs, keeping booleans distinct.
  Preserve one answer's separate items, order and attribution.

### F-032 — A valid verbatim correction fails under a schema choice

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AI's flat enum and equivalent `anyOf` both
  accepted the copy of Rejected and emitted it with support. The choice walk
  applies the inherited form. Resolved value validation is still separate.
  Checked required branch fills independently.

- AC-017 and AC-029. At `3bf3db2`,
  `projecting/validators.py:443–449,636–650` trials the choices
  without their outer verbatim setting. In AI and AN, copying Rejected
  passed a flat string enum but failed shape under two equivalent
  string alternatives. Both schemas passed input checks and the
  emitted value validated. A valid correction can be retried and
  discarded solely because it used the requested copy form.
- Carry inherited verbatim context through choice and reference
  checks. Preserve the existing distinction between checking the
  answer form and validating resolved domain values.

### F-033 — A continued box hides the enclosing box on its later page

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AO's continued inner box now exposes both
  page paths and a conflict with no invented common parent. Continuing both
  outer boxes gives the correct shared parent on both pages. Checked
  serialized evidence and reload.

- AC-015 and AC-017. At `3bf3db2`, AO2 continued an inner box
  across two distinct parents. A unit wholly on page 1 was inside
  the second parent. The shared request evidence named only the
  page 0 parent. Explicitly continuing both parents gave the correct
  two-page ancestor. Neither case reported a problem.
- `assembling/chains.py:3857–3865,3892–3914` uses the first parent
  for an entire group. `assembling/evidence.py:83–99,170–184` now
  sends it as the ancestor. `projecting/places.py:286–295` can use
  that chain for placement. A merged ID does not establish identical
  physical ancestry for all pieces.
- Preserve the merged identity. Carry supported parent relationships
  through assembly, request evidence and lookup. Expose conflicting
  ancestry instead of asserting the first parent everywhere. Keep the
  working two-parent continuation and independent outline path.

### F-034 — A caption can lose its target without a review issue

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** Reassessed batches 7 and 15 together. AO's
  joined caption kept both figures. AK retained the valid local target and
  flagged each impossible neighboring-page reference with `captions`.
  `chains.link_captions` and break application also check kept endpoints.

- AC-029 and AC-030. At `3bf3db2`, AO joined two caption fragments,
  each with its own local figure. Both figures survived but only the
  first link did. `assembling/chains.py:3802–3817` reads local targets
  from the first piece only.
- AK's one-page local caption linked correctly. Changing the reference
  to the page before or after left no target and no issue.
  `extracting/validators.py:560–562,2301–2333` accepts either direction
  without checking the page bounds. There is no adjacent judgment to
  recover the missing link.
- Check directions against actual page bounds and keep valid earlier
  links on a failed correction. Collect local targets from every kept
  fragment with explicit cross-page links in source order. Deduplicate
  resolved unit IDs without moving the figures.

### F-035 — A continued list loses a numbered entry and its depth

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AJ's valid join retained four entries at
  depths 0, 1, 1, 0. Combining the last two now splits with `chain_split`
  and preserves all four. Checked application against the explicit entry
  decision.

- AC-029 and AC-030. At `3bf3db2`, AJ kept four entries in the
  control. Combining the later subentry and following numbered item
  into one slot left three, turning the last top-level entry into
  part of the subentry and dropping its marker. Review was clear.
- `assembling/validators.py:854–858,1844–1872` checks the boundary
  pair and source counts. `assembling/chains.py:320–334` uses only
  the first source's marker and depth. Check distinct marked entries
  and order before accepting a chain. Preserve explicit continuing
  entries and real level changes. The page extraction in AJ was intact.

### F-036 — A repeat verdict can silently remove an amount after a continuation

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AJ kept both occurrences of 125 and the
  joined sentence. The late omission produced `repeats` and
  `verdict_not_applied`. The keep control stayed clear. Break checks and
  application use the actual continuation start.

- AC-029 and AC-030. At `3bf3db2`, AJ listed a second 125 after B
  as a repeated item. The document kept A, 125, the joined sentence
  and B. The other 125 was omitted with no issue. The control kept both.
  The later amount follows the continuation, contrary to
  `verifying/schemas.py:292–295`.
- `verifying/validators.py:2993–3037` and
  `assembling/chains.py:1893–1903` do not enforce that order.
  Validate against the actual continuation start. Skip impossible
  omissions with a review issue even after retry exhaustion. Preserve
  real preceding repeats and the model's authority over meaning.

### F-037 — A mixed-language join skips the requested translation

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AJ requested one translation for the mixed
  French and English continuation and none for the all-French control. The
  joined text retains its contributing languages for the translation
  decision.

- AC-030 and AC-031. At `3bf3db2`, AJ joined a French start and a
  separately tagged English continuation. The French translation was
  the unchanged mixed text with zero translator requests, just like
  the all-French control.
- `assembling/chains.py:1401–1424` assigns only the first language.
  `translating/translation.py:831–841,1240–1243,1560–1562` skips
  and copies on that basis. Use the explicit evidence from all
  nonempty contributing texts for copy eligibility. Send a mixed
  unresolved text as one whole. Keep the existing equivalence for
  compatible languages and scripts.

### F-038 — A blank verifier correction can replace a usable text

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AO's space-only corrections left the usable
  translation and original plain wording intact with `verifier` issues
  through reload. The complete batch is checked before selection. See O-3
  for the narrower zero-width case.

- AC-029 and AC-030. At `3bf3db2`, AO used a complete batch with
  a single space as the correction for a substantive sentence.
  Both the translation and original-language plain version were
  reduced to one space in separate runs. Reload agreed and both
  review lists were clear.
- `translating/validators.py:107–144` and
  `assembling/validators.py:2134–2159` validate identifiers and any
  style pieces, allowing the blank. `assembling/assembly.py:2206–2216`
  treats only null as a copy. Reject a blank correction that would
  erase substantive text. Preserve the usable version and flag the
  unresolved problem. Retain null copies and genuinely empty inputs.

### F-039 — The confirmed maximum can be lower than the charged request count

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AL3's reviewed translation now plans two
  requests with an open maximum and states why the plan can grow. The
  changed wording led to four USD 0.024 receipts and the next run needed
  neither confirmation nor requests. Checked dispatch limits separately from
  estimates.

- AC-027. At `3bf3db2`, AL3 kept translation retries at zero and
  enabled review of saved answers. The sole confirmation offered two
  requests. The correction changed the wording. Translation review,
  simplification and two simplification reviews produced four recorded
  charges. Repeating the run produced none. This demonstrates extra
  simulated charges beyond the stated count. This check used no
  dollar cap and establishes no breach of a configured dollar limit.
- `pipeline/runner.py:570–578,2424–2433,2966–2970` confirms the initial
  plan and describes its request count as an upper bound.
  `costs/budget.py:1363` counts work known then.
  `docs/src/content/docs/guides/costs.md:75–78` gives the same promise.
  Account for changes when presenting that bound, or make the uncertain
  count explicit and reconcile extra work before spending under the
  applicable confirmation policy. Retain per-request budget checks
  and noninteractive Python behavior.

### F-040 — A free resume deletes unrelated images with overwrite off

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AK preserved the untracked photo when the
  manifest was missing and the resume was free. `report/images.py` checks
  the image recipe and `pipeline/current.py` checks file ownership and
  report inputs. Tester's folder checks include untracked files and backups.

- AC-028. At `3bf3db2`, AK removed the report manifest from a
  disposable copy and added `report/pages/photo.jpg`. A normal resume
  completed without requests and removed that file.
  `report/images.py:117–125` unlinks every JPEG without a matching
  manifest. The failure is limited to the generated image directory.
- Limit stale cleanup to identifiable generated outputs. Keep the
  ability to regenerate missing images. Protect unrelated files and
  active inputs. Check matching, missing and other-PDF manifests.

### F-041 — A signature can acquire an invalid checked state

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AK recorded `content` and the assembled
  signature carried no checked state. Checked type-specific state and option
  rules against the normal checkbox and radio cases and the saved signature
  comparison.

- AC-016 and AC-029. At `3bf3db2`, AK provided a signature with
  checked set to true and the appropriate survey label. The document
  retained the state and the review list was empty.
  `extracting/schemas.py:143–161` reserves this attribute for checkboxes
  and radios. `extracting/validators.py:1213–1219` checks only the
  converse. The resulting form evidence is inconsistent. This does
  not establish how a later model would interpret the signature.
- Check that recorded attributes fit the field type before accepting
  replacements. Keep valid false and true states, non-widget fields
  and genuine signatures. Do not infer approval from a mark.

### F-042 — Refreshing identical measurements buys another survey

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AK changed only `measured_at`. The ordinary
  run then made zero requests and agreed with reload. The request comparison
  uses the evidence actually sent. Substantive changes still require
  selection again.

- AC-027 and AC-028. At `3bf3db2`, AK requested standalone measurement
  overwrite, then an ordinary run. Only `measured_at` changed. One
  additional survey request was made. No other request was needed.
  The extra cost is bounded to a survey on this path.
- `surveying/facts.py:478–495` rewrites the timestamp.
  `pipeline/current.py:152–157,377–393` withdraws the dependent survey
  on file replacement. Revalidate against effective survey inputs when
  only measurement metadata changes. Preserve changed facts handling
  and explicit full-run overwrite.

### F-043 — Measuring another PDF leaves the previous report in place

`Severity`: `P2` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **Reassessment at `64167c2`.** AK's standalone measurement of another PDF
  removed the prior report. Traced withdrawal through the output session.
  Tester's blocked deletion stopped the call and a later run rebuilt the
  report. See O-2 for the effect on standalone work.

- AC-028 and AC-034. At `3bf3db2`, AK reused an ordinary folder for
  standalone measurement of a different PDF. The call warned about
  replacing results. The normal review file `report.html` remained
  byte-identical for the original PDF. A reviewer opening that path
  gets the previous document. The HTML identifies that earlier run
  and is outside the new index, limiting the scope.
- `pipeline/current.py:117–128` clears the entries before withdrawal
  at lines 521 and 549–555 can see the HTML. Withdraw the stale report
  on identity change even if the step produces no replacement. Check
  both standalone measurement and interrupted report generation.

### F-044 — A resumed survey can count replaced reviews twice and stop below the limit

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **AC-027, AC-028.** Planning and spending, What confirmation covers,
  Plan a fresh invocation before use, DEV-083. Source `481c79e`, unchanged
  at `484b6fd`. A fresh survey can replace a saved producer whose reviews
  covered smaller ranges. If the new producer must itself split, the old
  review jobs no longer describe pending work.
- **Failure.** Save a four-page survey with verification on. Let the survey
  fit but limit each review to two pages. Change the survey instructions
  between calls and have the provider reject all requests over two pages.
  Repeating the run at a USD 0.75 limit raises `BudgetExceededError` on
  both attempts after just the rejected whole survey. The new plan needs
  two producers and two reviews. Prior spend of USD 0.072 plus USD 0.569740
  for those four jobs gives USD 0.641740. The warning says USD 0.921510.
  This can prevent completion or ask a user to waive a sufficient cap.
  The ledger showed no duplicate charge.
- **Cause.** In `src/pydelity/surveying/survey.py:753–775,828–860` the
  replacement producer and both clipped reviews start in the forecast.
  At `1966–2004` the new ranges replace the entire producer unit.
  `src/pydelity/costs/budget.py:572–595` drops only a review with the
  parent's own target (`418–423`). For a whole producer that target is
  null. Both old range prices of USD 0.139885 remain in `_pending` while
  the new prices enter `_parts`. Lines 433–443 sum both and 1301–1317
  check that inflated amount before dispatch. The trace shows both prices on
  the current source. The public API controls under Checks and Results
  reproduce the refusal on the passing baseline too.
- **Smallest correction.** When replacing a survey producer, retire all
  pending reviews belonging to that producer before checking the revised
  total, under the same lock as admission of the replacement forecast.
  Use the actual ownership of the ranges. Removing identical child keys
  alone misses earlier one-page reviews replaced by two-page reviews.
  Preserve unaffected siblings, review-only cuts, later steps, holds,
  receipts, retries and separate dispatch authorization. Recheck the
  reported totals and actual sends at limits on both sides of the
  corrected amount, including on restart. Keep the earlier F-039 count
  control and O-9 interruption boundary unchanged.
- **Reassessment at `dac60c2`.** In `surveying/survey.py:2086–2136`
  and `costs/budget.py:593–631,1541–1561` the revised plan now retires
  the pending reviews belonging to the displaced answer under the lock
  used to check the new cost. I independently reproduced the original
  layout. The two obsolete prices disappeared. Prior spend of 0.072
  plus the four new jobs at 0.569740 gave 0.641740. Twice at 0.641739
  the run stopped before any child and left spend unchanged. At 0.641740
  all four succeeded and the next unchanged call sent nothing. Different
  previous review bounds, nested cuts, another producer's reviews,
  review-only cuts, ordinary saved ranges and changed earlier text also
  passed. See **Spending checks** for the observations and limits.

### F-045 — Following the schema error with a page limit can repeat paid work

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

- **AC-028, AC-027 and AC-017.** DEV-018 and DEV-025, **Reuse and
  publication** and **What confirmation covers**. At `685c5fb` the
  advice assumes that turning off pauses makes a new proposal reachable.
  The selection can still exclude pages. All paths below are under
  `src/pydelity/`.
- **Trigger.** Finish the two-page scan. Put an unsupported `allOf`
  in the proposal between calls. Set `pages: '1'` in YAML. The CLI
  rejects the edit before spending. Copy it out, add the suggested
  `--overwrite --no-pause` and accept the estimate. The run exits 0
  after buying the survey and page 1. It leaves the rejected file
  untouched and produces no schema. Follow the missing-page warning
  and clear overwrite and pages. The same error returns before work.
  The same sequence occurs with `-p 1` and a valid proposal of unknown
  origin in an otherwise empty folder.
- **Impact.** From either rejection, requesting the replacement with
  all pages now repeats both purchases. Ten simulated requests cost
  USD 0.240. Clearing the page limit before the first refresh took
  eight for USD 0.192 from an identical copy. This can repeat a survey
  and every selected page, including reviews. The estimate and consent
  check work. The problem is the recommendation to spend on a run
  that cannot do the advertised job. See [Partial refresh](#partial-refresh)
  and [Python selection and provider controls](#python-selection-and-provider-controls).
- **Cause.** `proposing/domain_schema.py:140–150,1018–1034,1582–1599`
  tells both audiences how to request a replacement. The edit branch
  even says it redoes every step. `cli.py:216–226,465–497` keeps the
  file selection when the flag is absent. `pipeline/runner.py:2958–2959,4678–4679,4949–4952`
  resolves the schema before work even for a subset.
  Overwrite bypasses the edit and also excludes saved pages
  (`extracting/extraction.py:2130–2134`,
  `verifying/verification.py:946–974`). The plan ends before page
  breaks. The warning comes after spending. Without a complete
  document the schema step skips (`pipeline/runner.py:863–866,1395–1407,1492–1529,1669–1712,3014–3017,3696–3704`).
  Ordinary resume meets the original rejection again.
- **Smallest correction.** Before suggesting replacement in either
  error, make clear that a fresh proposal needs all pages. Tell users
  how to remove a selection from `--pages` or `-p`, the configuration
  file and Python. Keep the copy warning first, the other choices and
  the accurate limit on preservation. Leave the user's selection and
  spending controls intact. Check both errors before any request, a
  file setting without a flag, Python, and the full replacement against
  the direct control. Preserve ordinary partial reuse and the warnings
  at a pause, refusal or incomplete run.
- **Resolved at `4e66536`.** I repeated both cases above. The rejected
  command sent nothing and kept the file. Both errors now explain how
  to avoid a paid partial refresh before suggesting replacement. Clearing
  the selection first took eight requests for USD 0.192 in the stand-in.
  Deliberately keeping it took two plus eight for USD 0.240. Both
  external copies survived. The Python checks above also matched the
  full plan with `pages=None`. No change to normal partial reuse.

## Questions, Limitations, and Later Dependencies

### Limits at `4e66536`

No blocking question or implementation evidence gap. No live calls,
spending, recovery of obscured content or inspection of recovered files.
The stand-ins test program decisions. Real accuracy, caching and invoices
remain outside this check. No Windows or hosted CI run (G-3). This
correction uses the existing settings and string handling on both
supported Python versions without changing installation or platform code.
The earlier limits on marks, field recognition, numbers, column alignment,
conditional forecasts and unsaved work still apply.

I retain the ten authorized cases at `481c79e` only for their earlier
placement, delivery, binding and separation checks. Tester's shorthand
about changes since then misses the shared saved-result reader. I checked
the `pipeline/current.py` diff. A page still needs matching PDF and
permission. A survey still needs its PDF and history. Neither the reader
change nor these messages alter the supplementary image or its recipients.
The six replay and four integration cases were outside both new runs.

#### Remaining documentation work

**AC-035 belongs to Documenter in frame 1.** The record at `94d29ff`
predates the corrected messages. Its earlier completion cannot cover
these changes. Reconcile the three quotations, the page requirement
and the scope of the rejection identified under
[the previous dependency](#limits-and-dependency-at-685c5fb).
Check the guide, FAQ, Python examples and reference against both errors,
the actual restart and the edit seen after a failed refresh. Revisit
[DOC-002](../../documentation/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#DOC-002)
against the new output.

- The same preservation promise as [final F-004](final-deliverable.md#F-004)
  also appears in `src/pydelity/api.py:521–527` and generated
  `docs/src/content/docs/reference/python-api.md:680–686`. The
  `apropose_schema` text says neither file is ever written. A caller
  relying on that can lose a valid edit. In the Python control above,
  clearing the page limit with overwrite enabled replaced the edit even
  with `pause=True`. Supplying a copy kept both files. Qualify the
  docstring for ordinary reuse, explicit selection and full overwrite,
  then regenerate the reference from it. The generator reads this text
  in `scripts/generate_reference_docs.py:487–506,1663–1702`. This is
  part of the outstanding guidance on protecting edits. The implemented
  selection and publication match the design.
- O-17 is a useful recovery option after an earlier partial refresh.
  With an unbound proposal, moving the file outside the folder and
  resuming without overwrite or a selection took six requests. Another
  full refresh took eight. Keep the copy safe. The corrected errors warn about
  partial refreshes before the user can act on the replacement advice.
- Refresh the affected examples, reference, site and record checks
  before returning to final review. The final report remains unchanged.

### Limits and dependency at `685c5fb`

**No open user question.** F-045 is reproducible offline. No live
provider, spending, recovery of obscured content or access to recovered
outputs in this assessment. Stand-ins establish which requests are
sent and when a proposal changes. Actual charges and model accuracy
under the current prompts remain unmeasured. The earlier limits on
widget interpretation, decimal matching, unusual marks and within-row
column alignment (Q-1) remain bounded by the same design. In-flight
charges and an unfinished survey still need the O-9 and O-12 caveats.
No platform change makes the missing Windows and CI runs material here.

**Earlier permission evidence.** The ten authorized cases at `481c79e`
are outside the 716. Tester's shorthand about only words changing since then is
too broad for the shared readers, budget and summaries. I compared the
paths and assertions with the prior assessments of those refactors.
The scoped grant, PDF digest and denial tests, placement and rendering,
separate storage, order of the two views and delivery to both models
still use the same checks. DEV-088 shared the reader and retained
the identity conditions. The later prompt and support changes do
not select or store an extra view. I retain the six rendering and four
integration cases only for those claims. They give no new permission.

**AC-035, Documenter after implementation review.** Under
`docs/src/content/docs/guides/`, compare the actual messages with
`domain-schema.md:275,284–297` and `reruns.md:357–359`. Limit “every run”
to a run selecting that edit. Reconcile
[DOC-002](../../documentation/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#DOC-002).
Include the page condition for a new proposal in the related advice
at `domain-schema.md:257–259,297`, `python.md:307–313` and
`../faq.md:214–217`. The partial case at `reruns.md:276–287` explains
why assembly waits. Check its ordinary restart against the case where
a schema error still blocks it. Compare the two paths with the
corrected output before refreshing guide, example, reference and site
checks. Final Reviewer retains the dispositions of
[final F-003](final-deliverable.md#F-003) and
[final F-004](final-deliverable.md#F-004).

### Limits at `42996ec`

**No blocking question or material evidence gap.** No live model,
spend or obscured-content recovery in this review. I did not open
recovered runs. The plan's aggregate comparison of `handwritten_ro`
records six uncovered list marks in the first run and 36 uncovered
mixed-cell marks in the second. I used synthetic marks to assess the
mechanism. The earlier observations and the ordinary counts under
**Private examples under the previous instructions** cannot measure
accuracy with the revised prompts.

- **AC-003, AC-006, AC-007.** The ten authorized cases at `481c79e`
  remain separate from the 715. I rechecked the assertions cited in
  **Limits at `1596c93`**. Six test rendering. The extraction case
  checks the two recipients, order, presence and digest of the view.
  The other three check permission, place of storage, denials, the
  neutral survey and load. Delivery and isolation are unchanged.
  Shared readers and summaries changed in the earlier maintenance
  pass and were assessed there. The new wording does not select views
  or storage. The inference change affects local attribution and
  leaves permission and delivery alone. This reuse is confined to those
  assertions and the earlier approved input.
- **O-14.** A model can treat a widget's answer as cell text and lose
  its field type. I confirmed the advisory difference. The rule
  turns on whether this is an independent control or part of the
  cell's content. A separate typed control inside the same grid passed.
  This probe tested representation with the same name. The hint check
  in `src/pydelity/extracting/validators.py:2733` groups by name, so
  differences need not count widgets individually. The hint cannot force a retry.
  There is no deterministic loss of an existing typed field on the
  path to later models. Recognition and ownership still need review.
- **O-16.** Tester's rare Unicode exceptions limit the wording. I
  confirmed that `〇` (ideographic zero) fails as a mark where `○`
  (white circle) passes. An invalid entry can still cost a correction.
  The boolean and citation without the ineligible entry are accepted,
  and the unmatched evidence remains visible for inspection. No
  observed loss on the requested examples justifies broadening the
  approved coverage rules.
- **AC-027, AC-028, AC-032.** Tester's older photo folder needed an
  estimated 204 requests at USD 9.99 under the new instructions. This
  refresh estimate was never spent. Developer's local
  comparison of 18 pairs with only support logic changed withheld
  12 stale pairs and kept six. Rebuilding made no requests. These
  outcomes follow different request identities. Q-1, O-4, O-9 and
  O-11 through O-13 retain the limits given at `1596c93` for column
  alignment, ambiguous decimals, provisional estimates, interruptions
  and the warning on a damaged file.
- **G-3.** Tester reports 715 passed and 124 doctests passed with
  one skip on each of Python 3.13.9 and 3.14.10, the latter suite
  against the installed wheel. Lint, format, typing, docstring, lock,
  build and package checks passed. No current Windows or hosted CI
  run. The platform boundaries and dependencies are unchanged. The
  macOS results and earlier platform inspection support this gate.
- **AC-035 belongs to Documenter.** Retain **Limits at `1596c93`**
  and the earlier AC-035 requirements. Check clean-install guidance,
  examples and reference for CLI, JSON/YAML and sync and async Python,
  including default-off behavior, original PDF transmission, separate
  authorization, downstream disclosure and storage. Check the account
  of field hints and headings in the page guide. In
  `docs/src/content/docs/guides/projection.md:225–240` replace the
  blanket row and word rules with checked examples of direct support,
  partial quotes, states, mixed marks, conflicts and actionable gaps.
  Explain cost estimates, conditional counts, cache assumptions, edits,
  overwrite risk, interruptions and when changed instructions require
  fresh requests. Include the earlier costs, verification and rerun
  guide checks. O-10 still needs `just docs-reference` to replace the
  stale `ForwardRef` at `docs/src/content/docs/reference/page-json.md:240`.
  Final review needs saved outputs and Documenter's evidence for the
  examples, formatting, site build, links and repeatable regeneration.

### Limits at `1596c93`

**No blocking question or material evidence gap.** I used local stand-ins
and scratch outputs only. No live calls, spend or recovery of obscured
content. The original PDFs, saved runs and issue reports are unchanged.

- **AC-003, AC-006, AC-007.** I retained the ten approved fixture
  results on both Python versions at `481c79e`. That permission applied
  to the earlier runs. The six local replay tests and the integration
  case in `tests/pydelity/extracting/test_extraction.py:1858` depend
  on unchanged rendering, ordering and delivery. The API and CLI cases
  in `tests/pydelity/test_api.py:118` and `test_cli.py:654,1121` also
  reach shared pipeline code. None requires a rejected or replaced
  survey range. The neutral survey and permission checks in DEV-088,
  the mixed requests and the comparisons of downstream reviews cover
  those changed paths without generating a supplement. The earlier
  authorized `handwritten` index 0 observation remains specific to that
  input. These ten cases are separate from this pass's 711 tests.
- **G-3 and AC-034.** No current Windows or hosted CI result. Existing
  path, packaging and platform interfaces are unchanged. Tester passed
  711 tests, 124 doctests with one skip and 79 unpacked-wheel checks
  on each of Python 3.13.9 and 3.14.10 on macOS. I checked the guarded
  suite on 3.13.9. The package and source checks support this gate.
  No current result establishes live model accuracy, actual cache
  behavior or provider bills.
- **Q-1, O-4, O-9, O-11 and O-12.** The limits at `dac60c2` stand.
  Row membership and order are enforced. The model can still misalign
  columns within a row. An ambiguous `2.500` can leave 2.5 unsupported.
  A later survey range can have a provisional price until the earlier
  split settles. A charged response lost before saving can cost again,
  including all ranges of an unfinished survey. The affected policies
  and save boundaries are unchanged.
- **O-13.** I confirmed the misleading retry warning on a changed
  outline. The warning names the file. The final error omits its name.
  At the same destination the run protects the unfamiliar bytes and
  stops before sending. A change of effort can instead produce a new
  filename. The difference explains the new test and my probe. This
  predates DEV-090 and satisfies the design's protection and spending
  conditions. The wording remains a minor limitation.
- **AC-035 belongs to Documenter.** Keep the requirements under
  **Current limits and dependency at `64167c2`** and **Limits at
  `dac60c2`**. Check the guides, examples and reference from a clean
  install across the CLI, JSON/YAML and sync and async Python. Include
  default-off notices, PDF transmission, separate authorization,
  downstream disclosure and storage, citations, gaps, edits, overwrite,
  safe resume and costs. Under `docs/src/content/docs/guides/` revisit
  `costs.md:75–90,133–148` and `verifiers.md` on conditional counts,
  marked sheets and cache writes. Qualify `reruns.md:9–12,221–227,286–293`
  on interrupted work, cleanup and changed files, including O-13.
  `docs/src/content/docs/reference/page-json.md:240` still prints
  `ForwardRef`. Run `just docs-reference`, check the formatted files,
  site build and links, and verify regeneration leaves no further
  difference. The check in `.github/workflows/ci.yml:90` would flag
  stale generated files. Final review needs the saved changes and
  Documenter's evidence for this same criterion.

### Limits at `dac60c2`

**No material evidence gap or blocking question.** The recovery setting
was off. I used no live services, spent nothing and generated no
supplementary views. Tests and probes used isolated fixtures and local
stand-ins. The current instructions exclude new live and obscured-content
checks. No source, saved run, issue report or test was changed.

- **AC-003, AC-006, AC-007.** I retained Tester's ten authorized fixture
  results on both supported Python versions at `481c79e`. The six
  cases in `tests/pydelity/extracting/test_replay.py` exercise local
  rendering. I inspected the four excluded cases in `test_api.py:118`,
  `test_cli.py:654,1121` and `extracting/test_extraction.py:1858` under
  `tests/pydelity/`. Their ordinary whole surveys never exercise a
  rejected request, saved range or replacement. The fixtures, permission
  checks, rendering and delivery paths are unchanged. The authorized
  `handwritten` index 0 comparison and the approved live observations
  still support only their named evidence. Neither current model accuracy,
  actual cache hits nor provider bills can be inferred from this rerun.
- **O-11.** While a saved range is being split, a later saved range
  can still use the previous estimate for the text it will receive.
  The price can move in either direction. Tester measured up to 8%
  above a fresh survey with 62,000 characters of notes. A tight cap
  can therefore stop work early. This job is still needed and counted
  once. Its input is unsettled. I saw the price change before its send
  in all six cases. The design allows provisional estimates and
  requires replanning before dependent work. In F-044 the forecast
  included reviews that would never run.
- **O-9 and O-12.** Interrupting work after a response but before its
  save can require paying for it again. A survey in ranges is saved
  as one result, so this can affect all its ranges. The charge record
  and the completed answer serve different purposes. The existing
  aggregate boundary is explicit in the design under **Plan a fresh
  invocation before use** and **Follow the evidence through the seven
  steps**. Tester observed the same behavior on both sources. O-9 and
  wider restructuring of `pipeline/current.py` remain outside this work.
- **Q-1, O-4 and G-3.** The accepted limits on column alignment within
  one row and ambiguous decimal separators still apply. The checks
  constrain row membership and ordering while leaving column alignment
  to the model. Ambiguous `2.500` can lack support for 2.5. No current
  Windows or hosted CI result. The changed logic uses the existing
  platform-independent planning and provider interfaces, with no change
  to installation, file handling or the Windows CI matrix. The two
  macOS runs and package checks support this gate. Windows execution
  remains unverified until CI runs.
- **AC-035 belongs to Documenter.** The detailed requirements under
  **Current limits and dependency at `64167c2`** still apply. Check the
  saved guides, examples and reference from a clean install through
  CLI, JSON/YAML and sync and async Python. Include the default-off
  notice, whole-PDF transmission, separate permission, downstream
  storage and disclosure, citations and gaps, editing, overwrite and
  safe resume. Under `docs/src/content/docs/guides/`, revisit
  `costs.md:75–90,133–148` on conditional counts, marked images and
  cache assumptions, `verifiers.md` on writes, and `reruns.md:9–12,221–227`
  on repeated charges and cleanup. Explain when changed inputs can
  affect the estimate and when unsaved work can cost again. Final review
  needs the revised files and Documenter's evidence under this same ID.

### Limits at `484b6fd`

No user decision or separate material evidence gap. F-044 is the blocker.
The stand-ins establish how the program handles these responses. They
cannot show how often a provider changes the required split or predict
a real bill. The test uses the default pause after new survey work.
This review used no live service, spend or obscured-content recovery.
I preserved the source PDFs, saved runs, issue reports and earlier
findings. I did not extend Tester's scenario allocation.

The limits recorded at `64167c2` still apply, including Q-1 on alignment,
O-4 on ambiguous numbers, O-9 on interrupted requests and G-3 on Windows
and hosted CI. O-9 and wider changes to `pipeline/current.py` are outside
this assignment. A pair of distinct sources with identical translations
still has two plain-text keys by design. Actual cache hits and current
model accuracy remain unmeasured. The formal macOS results below are
superseded by Tester's 713 cases on each supported Python version.

**AC-035 stays with Documenter.** The detailed requirements below still
apply. In particular, `docs/src/content/docs/guides/costs.md:75` still
calls the displayed count a maximum. Cover conditional counts, changed
estimates, limits and safe restarts alongside the permission and edit
guidance. Final review needs the saved guides, examples and reference
with their clean-install and interface checks.

### Current limits and dependency at `64167c2`

**No blocking question or material evidence gap.** Recovery of obscured
content was off throughout this review. I generated no supplementary
image, contacted no live model and changed no test, private source, prior
run or issue report. One local diagnostic stopped early as recorded in AC.
The matching source checks and Tester's independent results cover the
omitted observations.

- **Q-1, I-60.** I reproduced a swap within one row without a warning.
  The design's Decisions and corrections requires source row membership
  and relative row order for simple appends. The plan explicitly leaves
  column alignment to the model, as does `guides/assembly.md` at the
  table continuation discussion. AG's cross-row swap split safely.
  A wrong column within a valid row remains possible. Tightening that
  rule would change the approved treatment of alignment and expansion.
- **O-9.** Tester's cap stops could leave one or two charged responses
  without a durable answer. Their charges remain in the ledger and
  those jobs can cost again. This is permitted by Plan a fresh invocation
  before use. The implementation must account for both charges and
  preserve completed usable work. Refusal without sending is a different
  case and preserved reuse in AC.
- **O-4 and T-1.** The ambiguity of grouping versus a decimal with three
  places can leave an otherwise plausible amount such as `2.500` for
  2.5 unsupported. A proposed correction can fail on this basis. Numbers
  confirmed the deliberate rule. A supported amount still requires human
  judgment about meaning.
- **G-3.** No current Windows execution or hosted CI result. I inspected
  the installation matrix, binary ledger flags, Windows directory sync
  branch, target checks and closing temporary files before replacement.
  The current Python 3.13.9 and 3.14.10 macOS results include Tester's
  712 tests each, 124 doctests passed and one skipped each, lint, types,
  offline build, package checks and 19 wheel checks each. No platform
  regression emerged. The contract requires continued Windows support.
  CI on the pull request remains the runtime check for that platform.
  Earlier CI and wheel results cannot establish it on this source.
- **AC-032 and AC-034.** The earlier runs show actual provider behavior
  for those inputs only. The completed `imnci` run reused verified survey
  and page work with review then off. Local replays use scripted schema
  and projection choices and add the crossing reading missing from the
  old format. They establish transmission and preservation. They cannot
  estimate the frequency of correct readings or cache hits. Tester's eight
  fresh estimates agree with the prior comparison. Input tokens rose
  2.4–8.9%, estimated cost roughly 14–19%, or 2–6% with writes at ordinary
  input rates. No new live comparison was authorized or needed to assess
  the approved records. The earlier supplement hash and original cited
  strings remain pertinent because their evidence and view generation
  match. They do not demonstrate new model behavior.
- **Other limits.** Filtering can drop uncertain visible hints. Ordinary
  images remain available and whole-PDF disclosure is separate. A standalone
  operation can withdraw a report before a free full run restores it.
  O-3's wording, zero-width input and warning observations, load time,
  reference type display and the three maintenance suggestions in
  `artifacts/post_testing_refactors.md` do not establish a further major
  failure. Fresh folders may be necessary for incompatible files. The
  chosen folder is trusted, files must be stable within a call and an
  indistinguishable manual replacement cannot be detected.
- **AC-035 belongs to Documenter.** Provide checked clean-install guides,
  examples and reference for CLI, JSON/YAML and sync and async Python.
  Cover the default-off notice, whole-PDF transmission, separate
  permission, downstream disclosures and storage, citations and gaps,
  numeric ambiguity, estimates, conditional counts, spend uncertainty,
  verification choices, restoration, reruns, compatibility and overwrite
  of edited proposals. Check the current `guides/costs.md` line 75
  maximum claim and `guides/reruns.md` lines 11 and 222 on repeated costs
  and cleanup. State the interruption and newly strict cases explicitly.
  Change files between calls, including after a returned pause. Include
  Q-1 and the limits of authorizing recovery. Final review needs the
  saved documentation and Documenter's checks under this same ID.

### Historical limitations at `3bf3db2`

- No blocking user decision or separate obligation. Tester owns formal
  verification of affected behavior after corrections. Local stand-ins
  show request contents, counts, selection and saved results. They cannot
  establish provider incidence, linguistic accuracy or actual invoices.
- I used the supplementary catalogues to choose concrete controls. Their
  rankings and suggested remedies have no independent gate effect.
  The findings above give current reproductions, owners and boundaries.
  F-011 and the related I-12 no longer reproduce. The historical I-01
  measurement issue is confirmed through both requests in F-012.
  I-06 still lacks a supported final provider response with only total
  usage. I found no basis for calling ordinary Astra pricing zero.
  The unsupported configuration inputs in I-54 and L-02 do not show
  a bypass with valid options.
- The remaining catalogue examples are leads for related rechecks.
  I did not independently establish all variants or infer their severity
  from the catalogue. Reviewer should reassess them where the repairs
  touch the same behavior, using the corresponding sections of
  `artifacts/issues_validation.md`. In particular, check failed saves,
  simultaneous edits, cleanup and extra work after confirmation
  (I-08, I-11, I-14, I-44, I-45, I-55, I-59, I-72 under AC-017
  and AC-025 to AC-028). Check contradictory figure, field and join
  evidence (I-16, I-41, I-57, I-61, I-81, I-83, I-86 under AC-009,
  AC-010, AC-012, AC-013, AC-016, AC-029 and AC-030). Check retained
  invalid values, alternate keys, heading order and conflict attribution
  (I-27, I-29, I-34, I-35, I-47, I-48, I-53, I-58, I-67, I-68, I-78,
  I-80, I-85 under AC-013, AC-017 to AC-021 and AC-028 to AC-030).
  The linked controls above take precedence over older counts.
  No parallel recovery or additional test quota follows from these leads.
- The smaller usability and reporting observations in the catalogue's
  L entries remain limitations on the tested evidence. Local-only
  credential checks, wording and traceability details merit attention
  when related paths change. The evidence does not establish a separate
  major failure for these on the accepted workflows. Preserve deliberate
  comparison, repeat and review decisions where they apply. Neither
  speculative meaning nor the absence of a model guarantee is a defect.
- An unchanged replacement survey can temporarily hide matching pages
  and cause local reassembly. Reuse after validation took no requests
  in U. A changed assembly timestamp alone does not establish wrong output
  or repeat spending.
- With matching schema inputs in J, the paused return omits notes for the
  skipped step while `load` can still return the valid earlier notes.
  AA covers a different exit with changed inputs.
- I ran the stated subset on Python 3.13. I relied on Tester's full
  3.13 and 3.14 suites, doctest, lint, lock and packaging results. I have no new CI evidence for this revision. Only the earlier
  fresh-folder, pause-disabled wheel smoke checks (run `50428819291`)
  and documentation build (`50428819357`) carry forward from `0acf39c`.
  Packaging and documentation inputs are unchanged. These smoke runs
  had no saved document or proposal and no interruption. Current local
  checks supersede earlier suite and lint results. No live model calls
  or new recovery of private content in this assessment. A refresh of
  saved facts and coverage can be needed under AC-031. I found no new
  compatibility code for old versions.
- Tester measured 14 visible spans dropped by the stricter hint filter
  out of about 120,000 checked, including four on `imnci` indexes 84 and
  86. Filtering took about 1.5–2.2 times as long. The ordinary page
  is still available, uncertain hints may be dropped by design and the
  evidence does not establish an omitted final value. The visibility
  checks do not certify that an uploaded PDF is safe to share.
- Prior limits still apply. Overlap and faint text can lose hints,
  supplements can include rule crossings and `imnci` has 374 recorded
  issues. The compared runs cannot isolate the effect of disabling
  verification. The contract sets no percentage threshold for test
  coverage, recorded at 94%.
  The prices are estimates or recorded spend under the stated assumptions.
- **AC-035, Documenter.** After implementation review passes, provide
  checked clean-install instructions, examples and reference for CLI,
  configuration and Python. Cover ordinary PDF upload, authorized recovery
  and downstream disclosures, stored results, citations and gaps, estimates,
  resume, refresh and loss of edited schemas on deliberate overwrite.
  Reconcile the interrupted-write caveat with the corrected behavior.
  Generated reference changes alone do not establish this later outcome.

## Progress and Conclusion

### Implementation review passed at `4e66536`

**F-045 is resolved. No material implementation finding or evidence gap
remains.** Both errors tell the user to copy the proposal and clear the
page selection before asking for a replacement. Following that advice
avoided two repeat requests on the two-page scan. All 718 selected
tests passed on each Python version. The earlier 44 resolutions stand.

I rechecked the input hashes and Git trees above. Only this report had
changed. `node .standards/bin/check.mjs`, `git diff --check`,
`git diff --cached --check` and `markdownlint-cli2 --no-globs` on this
report and `.standards/STATE.md` passed.

**Next, Documenter owns [AC-035](#remaining-documentation-work).**
Keep frame 1 open. Correct the restart and replacement instructions,
including the Python promise about edits, and verify them against the
program. Final review then resumes for F-003 and F-004 in
[the final report](final-deliverable.md). The cycle remains open.

### Previous conclusion at `685c5fb`

**Developer must correct F-045 before this review can pass.**
A user can pay for the survey and selected pages, get no replacement
schema and face the original error again. Removing the limit before
the first refresh saved two requests on the two-page example.

I finished the source, test and evidence comparison through
`685c5fb`. The original stop and edit cases hold, including failure
on either side of writing a proposal. The combined case invalidates
the broader claim that following the advice is safe. The guarded
suite passed 716 tests. All 44 earlier findings remain resolved.
No additional material defect or evidence gap emerged. The current
limits and AC-035 work are above.

Next, Developer should correct the instruction in both errors. The
changed messages need independent Tester evidence before Reviewer
rechecks F-045, the original cases and the current criteria. Preserve
the earlier return through Documenter and final review. Neither guide
reconciliation nor final disposition has happened in this review.

### Previous conclusion at `42996ec`

**Implementation review passed at `42996ec`. Documentation can
resume.** No material finding, assessment gap, blocking question
or outstanding obligation remains at this gate. All 44 earlier
findings remain resolved.

I checked the prompt revisions for fields, rows, figure text and
marks, the approved coverage correction and the four new test cases.
All 715 guarded tests passed. The independent examples confirmed that
a checkbox lost in a conflict stays visible as a gap. A neighboring
answer keeps its own evidence. The assessment covers all 35 acceptance
conditions and identifies AC-035 as Documenter's remaining work.

See **Limits at `42996ec`** for table widgets, unusual symbols, the
ten earlier authorized tests and the cost of refreshing older work.
No new live calls, spending or recovery of obscured content. Actual
recognition with the revised instructions, Windows and hosted CI
remain unverified.

Before completion I rechecked the revision, index, working tree,
untracked paths, source and test diffs and input hashes. They matched.
From the root, `git diff --check`, `git diff --cached --check`,
`git diff --check 036c971 HEAD -- src tests`, the following lint
command and `node .standards/bin/check.mjs` exited 0.

```sh
/Users/tzz/.cache/pre-commit/repo8dntpqba/node_env-24.22.3/bin/markdownlint-cli2 --no-globs .standards/docs/reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md .standards/STATE.md
```

**Resume Documenter for AC-035.** This completes the required reruns
of the active frame. Final review, synchronization and user sign-off
remain ahead. I changed only the review and workflow coordination.
No staging or commit by Reviewer.

### Previous conclusion at `1596c93`

**Implementation review passed at `1596c93`. Documentation can resume.**
No material finding, evidence gap, blocking question or outstanding
obligation remains at this gate. All 44 findings remain resolved.

I checked the five refactors, reference generator and four new tests
against the previous passing version and reconciled all 35 acceptance
conditions. All 711 guarded tests passed. With three missing reviews,
each provider stand-in saw zero requests at the low limit and exactly
three reviews on resume. The original answers survived. The next run
sent nothing. The retry warning for a damaged answer can mislead, but
the file stayed intact and the run stopped without spending.

I retained earlier authorized evidence for ten cases. I made no live
calls, incurred no charges and recovered no obscured content. Windows,
hosted CI and a fresh live comparison remain unverified.

At the repository root I rechecked HEAD, index, working tree, untracked
paths, source and test diffs and the input hashes above. They matched.
`git diff --check`, `git diff --cached --check`,
`git diff --check dac60c2 HEAD -- scripts src tests`,
`markdownlint-cli2 --no-globs` on the report and `.standards/STATE.md`
and `node .standards/bin/check.mjs` all exited 0. Only the review and
workflow coordination are in scope for these edits. No staging or commit.

**Resume Documenter for AC-035.** This is the last required rerun of
the recovery. See **Limits at `1596c93`** for the remaining work,
including regenerating the stale page reference. Final review,
synchronization and user sign-off are still ahead.

### Previous conclusion at `dac60c2`

**Implementation review passed at `dac60c2`. Documentation can resume.**
No material finding, evidence gap, blocking question or outstanding
obligation remains at this gate. F-044 is resolved and F-001 through
F-043 stay resolved. When a survey is split, the spending check now
counts the new work once and keeps the other pages in the estimate.
In the original case the forecast fell from USD 0.921510 to USD
0.641740. The survey finished at that limit and an unchanged repeat
sent nothing. The original problem affected the estimate. No duplicate
charge appeared in the ledger.

I reviewed all three changes and reconciled all 35 acceptance conditions.
All 707 tests I ran passed. I retained earlier authorized evidence for
ten unchanged fixture cases. The limits above include the temporary
estimate for later pages, possible charges for interrupted work,
Windows and hosted CI, and the absence of new live results.

At the repository root I rechecked HEAD, the index, working tree,
untracked paths, source and test diffs and the input hashes above.
They still matched. `git diff --check`, `git diff --cached --check`,
`markdownlint-cli2 --no-globs` on this report and `.standards/STATE.md`,
and `node .standards/bin/check.mjs` all exited 0. Reviewer changes are
limited to this report and workflow coordination. No staging or commit.

**Resume Documenter for AC-035.** This review completes the last
required rerun. See **Limits at `dac60c2`** for the documentation and
checks still needed. Final review, synchronization and user sign-off
remain ahead.

### Previous conclusion at `484b6fd`

**Blocked at `484b6fd`. Developer owns F-044 (P1).** Do not start
AC-035 yet. A run can stop below its spending limit because the
estimate still includes reviews that the new survey has replaced.
With the same prior spend and new work, the limit check used USD
0.921510 in place of USD 0.641740. I reproduced it before and after
the refactors without a live request. The ledger showed no duplicate
charge. The earlier passing review remains the comparison point.

I reviewed all three changes and the additional test. All 703 permitted
tests passed. No other material finding or evidence gap emerged.
F-001 through F-043 remain resolved. See the maintenance assessment
and limits above, including the excluded recovery tests, historical
live evidence and lack of a current Windows run.

Developer should correct the remaining survey forecast and assess
which verification must run again. On return, compare the original
failure, equal-spend boundary and disjoint ranges with a review-only
cut and unaffected sibling work. Reconcile the full evidence before
resuming documentation. The outer recovery stays in place. No user
question, implementation or test changes, staging or commit.

### Previous conclusion at `64167c2`

**Implementation review passed at `64167c2`. Documentation can proceed.**
No material findings or evidence gaps remain at this gate. F-012 through
F-043 are resolved and F-001 through F-011 remain resolved. I reconciled
all 35 acceptance conditions and all 18 batches. The covered checkbox
no longer discloses its state in either page prompt. The checked restarts
preserved valid paid answers, surfaced uncertain spend and withheld
obsolete results. All 702 tests I selected passed.

I checked the branch, source and test diffs, current artifact hashes,
index and working tree again before completion. They still matched the
assessed inputs. `node .standards/bin/check.mjs`, `git diff --check` and
`git diff --cached --check` passed. Only this report and workflow handoff
are Reviewer changes. No implementation change, live call, recovery of
obscured content or commit. The evidence limits above include current
Windows and CI execution, the interrupted AC diagnostic and the use of
earlier approved runs for their recorded observations only.

**Next owner is Documenter for AC-035.** Explain the disclosure choices,
what the results and estimates mean, and when a restart can cost money
or overwrite an edit. See Current limits and dependency for the checks.
No open recovery frame, outstanding obligation or user decision. Final
review, synchronization and sign-off remain ahead.

### Previous conclusion at `3bf3db2`

**Blocked before documentation at `3bf3db2`.** F-001 through F-011
are resolved. F-012 through F-043 remain open, all owned by Developer
under IMPLEMENTATION. The first priority is F-012. With recovery off,
an opaque widget hid the difference between a checked and an unchecked
box in every rendered view. Both local page agents still received the
actual state. No live provider was used and no private recovery was run.

The other findings cover source identity, saving and resuming work,
spending, review warnings, joined content, quotes, schema handling
and coverage. Each gives the trigger and smallest correction. The
original language-change failure is independently fixed. It does not
establish privacy, cost or fidelity for the new cases.

Route one recovery for F-012 to Developer. Preserve the other findings
in this report. The correcting owner determines affected reruns. On
return, reconcile the then-current full plan and verification against
the files. Repeat AB with visible, covered and uncertain controls and
check both initial and correction evidence, persisted facts, reuse,
reports and denial. Recheck the other open cases against any repairs
and retain Z, AA, R, S, U, T, W, X and the earlier positive controls.
All 35 conditions have a disposition. AC-035 remains with Documenter
after implementation review passes.

I rechecked the assessed revision, contract, records, source, tests,
catalogues and dirty tree. Only the implementation review changed
before routing. No staged, untracked or unmerged files. The macOS Git
launcher could not write its lookup cache in the sandbox. Git reads
succeeded and agreed with direct hashes. `git diff --check`,
`git diff --cached --check` and `node .standards/bin/check.mjs`
passed before handoff. No code, fixture, test or user documentation
changes, staging or commit by Reviewer.

### Previous conclusion at `0550db9`

**Blocked before documentation at `0550db9`.** F-001 through F-010
are resolved. F-011 is the only open finding. All 704 tests passed,
but cancelling a Spanish rerun after survey reuse left the French
results available under the Spanish settings. Changing page settings
or supplying a different schema exposed the same problem. AC-028
requires valid results even after interruption.

Developer needs to prevent inspection from mixing the new request with
incompatible earlier results. On return check full Developer and Tester
evidence against the current files, repeat Z and AA and recheck R, S,
U, T, W and X. Retain the controls for costs, edits, isolation and text
variants. Each current condition and technical criterion has a disposition
above. AC-035 remains with Documenter after implementation review.
No other implementation area remains open for this handoff.

I rechecked HEAD and the assessed input hashes. Only the review report
changed before routing. No staged, untracked or unmerged files.
`git diff --check`, `git diff --cached --check` and
`node .standards/bin/check.mjs` passed. The macOS Git launcher could
not cache its lookup in the sandbox. The Git reads exited 0 and agreed
with direct file hashes.

### Previous conclusion at `5172d82`

**Blocked before documentation at `5172d82`.** F-001 through F-009 are
resolved. The 702 offline tests passed. F-010 is the sole open finding.
The public cancellation check returned the previous pages, document
and domain together with a new survey that changes both pages' rotation.
This breaks AC-028. All 35 conditions and their technical criteria have
a disposition above. AC-035 remains with Documenter after this gate.

Developer owns F-010. Hide affected results across survey replacement
until the effective page inputs have been checked. The finding and
R, S and U give the trigger, controls and required behavior. On return,
reconcile the current full development and verification records. Repeat
the changed and unchanged survey controls, check interrupted reload and
reuse, and recheck affected page selection, cost, permissions, edits
and retention including K–N and P. No other area remains open
for this handoff.

I rechecked HEAD, working tree, staged and untracked files, change
ranges, source and test diffs and the identities above. The macOS Git
launcher warned that it could not write its temporary cache in the
sandbox. The reads returned the expected hashes and status.
`git diff --check`, `git diff --cached --check` and
`node .standards/bin/check.mjs` passed before routing. This review
changes only the report and workflow state.

### Previous conclusion at `b749645`

**Blocked before documentation at `b749645`.** All 35 conditions and
their technical criteria have a disposition above. F-001 through F-007
are resolved. All 697 offline tests passed. Checks K–M exposed two
major failures in AC-028 and AC-030. A completed run can
lose the saved translations and plain versions of unchanged text. A
paused run can display translations made under superseded instructions.

Developer owns F-008 and F-009. Preserve compatible variants when earlier
steps change and withhold incompatible ones at a pause. The findings
give the triggers, controls and smallest corrections. On return, check
the then-current full Developer and Tester evidence and rerun K–M, G–J
and the affected earlier controls, including interruption, disabled
options, edits, costs and PDF and permission isolation. AC-035 remains
with Documenter after implementation review. No other implementation
area remains unassessed for this handoff.

Rechecked HEAD, working tree, staged files, source and test diffs and
the contract and evidence identities above. `git diff --check`,
`git diff --cached --check` and `node .standards/bin/check.mjs` passed
before routing. This review changes only this report and workflow state.

### Previous conclusion at `603c45e`

**Blocked before documentation.** At `603c45e` all 35 conditions and
their technical criteria have a disposition above. F-001 through F-004
are resolved. All 693 offline tests passed. Additional checks found three
major implementation failures. A saved schema correction can be ignored
and two more requests made. At normal pauses users can receive a previous
schema or the previous language despite changing those settings. The
current-results requirement applies during the pause as well as on resume.

Developer owns F-005 through F-007. The smallest corrections and controls
are in the findings. The next review should check full implementation
and verification against current identities, repeat G–J, retain the
original A–D controls and reassess affected output, reuse and cost claims.
AC-035 remains with Documenter. There is no other unassessed implementation
area blocking the handoff. I rechecked HEAD, the working tree, test diff
and contract and evidence hashes before routing. Only the review report
and workflow state are in this handoff.
