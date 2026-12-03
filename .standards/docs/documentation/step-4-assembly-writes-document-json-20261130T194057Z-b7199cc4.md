<!-- STANDARDS
Artifact: DOCUMENTATION
Cycle: step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4
-->

# Documentation Record

`Cycle`: `step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4`
`Status`: `COMPLETE` `Collaboration`: `AUTONOMOUS` `Target`: `ACTIVE_CHANGE`
`Target Detail`:
`step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4` `User Style`:
`tony`

## Assessed Inputs and Boundary

Thirteenth rework pass (2026-12-03, current):

- Workflow: `STANDARD`, `FULL_DELIVERABLE`, `DOCUMENTING`, handoff `FORWARD`
  from `REVIEWING_IMPLEMENTATION`. Recovery frame 1 (`Owner: SCOPING`, `From`
  and `ResumeAt: SYNCHRONIZING`, `RerunThrough: REVIEWING_FINAL`) and frame 2
  (`Owner: SCOPING`, the thirteenth user rework, `From` and
  `ResumeAt: REVIEWING_FINAL`, `RerunThrough: DOCUMENTING`) are active, no
  outstanding obligations. Documenter is frame 2's last rerun state, so the full
  gate applies. `check` at entry reported only that this `COMPLETE` record did
  not account for the new `AC-114` to `AC-117`, which this pass addresses.
- Choices: `AUTONOMOUS` and `ACTIVE_CHANGE` kept; the invocation selected user
  style `tony` again.
- Contract inputs at HEAD `e8b7859`, tree clean before editing (git blob IDs,
  first 12 hex digits): scope `964fffd4276e` (revised in `c969ff1`: `AC-114` to
  `AC-117`, a constraint, two non-goals, three notes), design `34b55863ce26`
  (revised in `2e642e6`: decision 26, **Defaults**, **Settings**, **Requests**,
  criteria for `AC-114` to `AC-116`, build step 18, risks, alternatives), plan
  `b6d8cec05a96` (`COMPLETE`, DEV-022), verification `3458e3005178` (`COMPLETE`,
  V01 to V09, EE 30 to EE 35), implementation review `e5b3794ca2bf` (`COMPLETE`,
  seventh re-review; its note for this rerun and its two limitations read),
  final review `cfa899acff16` (`BLOCKED`; R45 to R48 and G-2 read),
  `.standards/CONTEXT.md` `f334dfab526c`. Trees: `src` `eb42f36123ad`,
  `examples` `052d3ecc02e1`, `scripts` `d32b6dd52a8c`, reference pages
  `9f81f3d7d891`.
- Code read for this pass: `config/schemas.py` `126946e19c78`
  (`AssemblyConfig.max_output_tokens` and `request_timeout_seconds`),
  `assembling/llm.py` `7c859d1b4bc7` (`run_agent`, `_ignore_events`, the error
  for used-up output tokens), `providers/ledger_model.py` `7017ff5f4577`
  (`request_stream`, `_provider_error`'s `answer_started`), `costs/budget.py`
  `750820e45574` (`estimate_assembly`'s `longest` and `min(longest, typical)`),
  `providers/factory.py` (`max_tokens` from the step's setting), and
  PydanticAI's `profiles/anthropic.py` (`anthropic_max_output_tokens`, lowering
  a `max_tokens` above it).
- Documentation inputs before editing: the files as `c9d436b` saved them
  (`assembly.md` `5a49964e963e`, `next_cycle_inputs.md` `aa17a3a004e0`, the
  other guides as at `d2435b8`). Comparison range: `c9d436b` (the split-row
  rerun's commit) to `e8b7859`. Among documentation files only the generated
  `reference/configuration.md` and the example config files changed, from the
  docstrings (Developer, `5d31512`).
- Editing boundary: as in the earlier passes. No docstring, generator literal or
  generated page changed in this pass.
- Styles: `styles/universal.md` `19cc923ea184`, user style `tony.md`
  `fe0837c6a97b`. `styles/python.md` not loaded, since no Python example or
  docstring changed. Project references: `NONE`.

Split-row label rerun pass (2026-12-03):

- Workflow: `STANDARD`, `FULL_DELIVERABLE`, `DOCUMENTING`, handoff `FORWARD`
  from `REVIEWING_IMPLEMENTATION`. Recovery frame 1 (`Owner: SCOPING`, `From`
  and `ResumeAt: SYNCHRONIZING`, `RerunThrough: REVIEWING_FINAL`) and frame 2
  (`Owner: ARCHITECTING`, for
  `.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/final-deliverable.md#F-002`,
  `From` and `ResumeAt: REVIEWING_FINAL`, `RerunThrough: DOCUMENTING`) are
  active, no outstanding obligations. Documenter is frame 2's last rerun state,
  so the full gate applies. `check` passed at entry.
- Choices: `AUTONOMOUS` and `ACTIVE_CHANGE` kept; the invocation selected user
  style `tony` again.
- Contract inputs at HEAD `2b0d2c9`, tree clean before editing (git blob IDs,
  first 12 hex digits): scope `9e8c67902e96` (unchanged since the twelfth pass,
  so the acceptance set is unchanged), design `60a7cf0762b4` (revised in
  `9c69cfa`: decision 23, **Joining text**, **Checks** `verdict_joins`, the
  `AC-107` criterion, build step 17, risks, rejected alternatives), plan
  `052dd1f8515a` (DEV-021), verification `7529b3a0378f`, implementation review
  `099177a31ac1` (`COMPLETE`, sixth re-review; its note for this rerun and the
  limitation on a label split at a split row read), final review `6c5abdec08dd`
  (`BLOCKED`; its finding on split rows, G-2, R34 to R38 and L13 read),
  `.standards/CONTEXT.md` `f334dfab526c`. Trees: `src` `a97d7f80665b`,
  `examples` `6b29ffdb7f15`, `scripts` `d32b6dd52a8c`, guides `469549b26037`,
  reference pages `9ddc2bac2cfb`.
- Code read for this pass: `assembling/prompts.py` `37242b02bdaf` (the chain
  request's joins, `merge_split_row` and `continuing_cells` rules),
  `assembling/validators.py` `5fd8cfac9453` (`_Continuing.anchor`,
  `check_verdict_joins`' docstring), `assembling/chains.py` `6aa8031d7bbe`
  (`ChainContext.joins`, `_cell_joins`, `stands_on`), `assembling/assembly.py`
  (`chain_request_sizes`, which counts `joiner_instructions`), and
  `extracting/extraction.py` (`_saved_page` before `_reusable_page`).
- Documentation inputs before editing: `assembly.md` `ea599e2851c3` and
  `artifacts/next_cycle_inputs.md` `db1a81055d8a`, both as the twelfth pass
  saved them. Comparison range: `d2435b8` (the twelfth pass's commit) to
  `2b0d2c9`. Among documentation files only the generated
  `reference/assembly-checks.md` changed, regenerated by Developer in `91d6d0c`.
- Editing boundary: as in the earlier passes. No docstring, generator literal or
  generated page changed in this pass.
- Styles: `styles/universal.md` `19cc923ea184`, user style `tony.md`
  `fe0837c6a97b`. `styles/python.md` not loaded, since no Python example or
  docstring changed. Project references: `NONE`.

Twelfth rework pass (2026-12-02):

- Workflow: `STANDARD`, `FULL_DELIVERABLE`, `DOCUMENTING`, handoff `FORWARD`
  from `REVIEWING_IMPLEMENTATION`, recovery frame 1 active (`Owner: SCOPING`,
  `From` and `ResumeAt: SYNCHRONIZING`, `RerunThrough: REVIEWING_FINAL`), no
  outstanding obligations. Documenter is a rerun state on that frame's route, so
  the full gate applies. `check` at entry reported only that this `COMPLETE`
  record did not account for the new ACs (`AC-103`, `AC-104`, `AC-106` to
  `AC-108`, `AC-110` to `AC-113`), which reopening it addresses.
- Choices: `AUTONOMOUS` and `ACTIVE_CHANGE` kept; the invocation selected user
  style `tony` again.
- Contract inputs at HEAD `9c1574c`, tree clean (git blob IDs, first 12 hex
  digits): scope `9e8c67902e96`, design `a66d140c2c70`, plan `6e9a60b501b2`,
  verification `fb54c7fb9ae6`, implementation review `813b12b17807` (`COMPLETE`,
  fifth re-review), final review `600475596c03` (`COMPLETE` before the rework;
  R22 to R25 and L12 read), `.standards/CONTEXT.md` `f334dfab526c`. Trees: `src`
  `1e44e3cc2b42`, `examples` `6b29ffdb7f15`, `scripts` `bd5c6226d9af`, guides
  `be09c5647897`, reference pages `011a26199d09` (regenerated by Developer and
  Tester this rework).
- Documentation inputs before editing: `README.md` `f187bfdeae0d`,
  `artifacts/next_cycle_inputs.md` `e0f05e2b034b` (Scoper's three entries at the
  end of "Pushed to later steps"), guides as at `9c1574c` (unchanged since the
  final-review correction). Comparison range: `1796771` (the final review's
  pass, before the rework) to `9c1574c`.
- Editing boundary: as in the earlier passes (guides, start pages, overview,
  FAQ, sidebar, `README.md`, `artifacts/next_cycle_inputs.md`, docstrings and
  prose literals that the reference generator renders, regenerated and never
  edited by hand).
- Styles: `styles/universal.md` `19cc923ea184`, user style `tony.md`
  `fe0837c6a97b`. Project references: `NONE`.

Final-review correction (2026-12-02):

- Workflow: `STANDARD`, `FULL_DELIVERABLE`, `DOCUMENTING`, handoff `FAILURE`
  from `REVIEWING_FINAL` (`FailureType: DOCUMENTATION`), recovery frame 1 active
  (`Owner: DOCUMENTING`, `ResumeAt: REVIEWING_FINAL`, `RerunThrough: NONE`), no
  outstanding obligations. `check` passed at entry. Documenter owns the frame.
- Choices: `AUTONOMOUS` and `ACTIVE_CHANGE` kept; the invocation selected user
  style `tony` again.
- Contract inputs at HEAD `8906985`, unchanged at completion (git blob IDs,
  first 12 hex digits): scope `84eb3129d34d`, design `270de70455d5`, plan
  `4871fcad928e`, verification `1c3ad191b0c0`, implementation review
  `a73cd96d0ecb`, final review `4d54d19cd9a4` (`IN_PROGRESS`, its finding and L8
  read), `.standards/CONTEXT.md` `f334dfab526c`. Trees `src` `55ba96452170` and
  `examples` `6b29ffdb7f15`, both as the final review assessed them.
- Code read for this pass: `assembling/assembly.py` `b85dc342ec5c`,
  `assembling/schemas.py` `c9cfed84390b`, `translating/translation.py`
  `c3860b3d0644`, `pipeline/runner.py` `d77f9a768a58`, `costs/budget.py`
  `750820e45574`, `config/schemas.py` `64bbba509357`, `examples/config.yaml`
  `f9cc96f19001`, `examples/config.json` `ae873a302c93`.
- Documentation inputs before editing: the files as at `8906985`, with the blob
  IDs the finding names (`README.md` `dfd259de65c8`, `verifiers.md`
  `9c117144fdaa`, `costs.md` `317898ee9ee4`, `command-line.md` `a91a5a804616`,
  `configuration.md` `fc0945e7f77e`) and `outputs.md` `d3c6dd07408e`. Nothing
  outside this record and those six files changed since the eleventh rework pass
  apart from the final review report.
- Editing boundary: as in the earlier passes. No docstring or generated page
  changed in this pass.
- Styles: `styles/universal.md` `19cc923ea184`, user style `tony.md`
  `fe0837c6a97b`. `styles/python.md` not loaded, since no Python example or
  docstring changed. Project references: `NONE`.

Eleventh rework pass (2026-12-02):

- Workflow: `STANDARD`, `FULL_DELIVERABLE`, `DOCUMENTING`, handoff `FORWARD`
  from `REVIEWING_IMPLEMENTATION`, recovery frame 1 active (`Owner: SCOPING`,
  `ResumeAt: REVIEWING_FINAL`, `RerunThrough: DOCUMENTING`), no outstanding
  obligations. Documenter is the frame's last rerun state.
- Choices: `AUTONOMOUS` and `ACTIVE_CHANGE` kept from the earlier pass; the
  invocation selected user style `tony` again.
- Contract inputs at HEAD `9452a14`, unchanged at completion (git blob IDs,
  first 12 hex digits): scope `84eb3129d34d`, design `270de70455d5`, plan
  `4871fcad928e`, verification `1c3ad191b0c0`, implementation review
  `a73cd96d0ecb` (`COMPLETE`), final review `d32afce42b1b` (`IN_PROGRESS`; L4,
  L6, L7 and R9 read), `.standards/CONTEXT.md` `f334dfab526c`.
- Code read for this pass, unchanged at completion: `costs/budget.py`
  `750820e45574`, `assembling/chains.py` `8f7b1481ac9b`, `extracting/schemas.py`
  `90add1ecba46`, `translating/translation.py` `c3860b3d0644`,
  `pipeline/runner.py` `d77f9a768a58`.
- Documentation inputs before editing: the files as at `9452a14` (`README.md`
  `b599cedd3135`, `artifacts/next_cycle_inputs.md` `a49f2ea93671`, guides as
  under **Earlier pass** outputs below). Comparison range: `18ed378` (the
  earlier documentation commit) to `9452a14`. Among documentation files, only
  generated reference pages (`cost-jsonl.md`, `document-json.md`,
  `extraction-checks.md`, `page-json.md`, regenerated by Developer) and
  `artifacts/user-styles/developer/tony.md` changed.
- Editing boundary: as in the earlier pass, plus the prose literal in
  `scripts/generate_reference_docs.py` that renders into
  `reference/assembly-checks.md`. It is the owned source of that generated
  sentence, and the edit changes no logic. The page was regenerated, not edited
  by hand.
- Styles: `styles/universal.md` `19cc923ea184`, user style `tony.md`
  `fe0837c6a97b`, `styles/python.md` `0903dbe34f84`. Project references: `NONE`.

First pass (2026-12-01):

- Workflow: `STANDARD`, `FULL_DELIVERABLE`, `DOCUMENTING`, handoff `FORWARD`
  from `REVIEWING_IMPLEMENTATION`, recovery inactive, no outstanding
  obligations. `check` passed at entry.
- Choices: no collaboration or target was given, so the defaults for new work
  apply (`AUTONOMOUS`, `ACTIVE_CHANGE`). The user selected user style `tony` in
  the invocation.
- Contract inputs at HEAD `d6f88d4`, tree clean apart from this record (git blob
  IDs, first 12 hex digits):
  - scope `b918ad9cbb49`, design `0e605a57175f`, plan `005bc05b2335`,
    verification `fdc848c9f1ab` (`COMPLETE`), implementation review
    `5ca9580f7ba0` (`COMPLETE`), `.standards/CONTEXT.md` `f334dfab526c`.
- Documentation inputs before editing: `README.md` `2951eb280d52`,
  `artifacts/next_cycle_inputs.md` `183cdceed79a`, `docs/astro.config.mjs`
  `07145830b1c4`, `pyproject.toml` `a4313e6046e1` (description changed by
  Developer this cycle), guides and start pages under `docs/src/content/docs/`
  as at `d6f88d4` (unchanged from `main`), generated reference pages as at
  `d6f88d4` (regenerated by Developer, verified current by Tester EE 10 and the
  implementation review).
- Comparison range: `main` (`6875199`, release 0.4.0) to `d6f88d4`. Only the
  reference pages, `pyproject.toml`'s description and `next_cycle_inputs.md`
  (Scoper's edits under "Pushed to later steps") changed among documentation
  files on the branch.
- 0.4.0 records for `AC-073`: final review at `c8b8701`
  (`.standards/docs/reviews/survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8/final-deliverable.md`),
  R9 to R12 and L3.
- Editing boundary: the docs site's guides, start pages, overview and FAQ, the
  sidebar and site description in `docs/astro.config.mjs`, `README.md`,
  `artifacts/next_cycle_inputs.md`, and docstrings whose text the reference
  generator renders (regenerated with `just docs-reference`, never edited by
  hand). Out of the boundary: code behavior, tests, `CHANGELOG.md` (written by
  release-please), release-please files.
- Styles: `styles/universal.md` `19cc923ea184`, user style
  `.standards/user-styles/documenter/tony.md` `fe0837c6a97b`, `styles/python.md`
  `0903dbe34f84` (Python examples and docstrings).
- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist).

## Documentation Work and Evidence

### Thirteenth rework (2026-12-03)

Outputs, by git blob ID of the saved file after the final format run:
`artifacts/next_cycle_inputs.md` `4112d1d8427d`, `start/first-survey.md`
`240b6017dd7c`, and the guides `assembly.md` `b4f3d3fd61a1`, `configuration.md`
`ed3b1d9b408d`, `costs.md` `b1d66f580d3b`, `models-and-providers.md`
`b6f657fbe13f`, `verifiers.md` `557eb5a37a19`. Each was read back after saving
(`git diff`). Where this entry changes a statement in an earlier entry below,
this one is current.

- **`AC-116`** (assembly's limit, its source, lowering it, and the estimate and
  reserve that follow it). Checked against decision 26 and the code named (C38):
  - `assembly.md` "Choose the model" gains a paragraph. Each assembly answer may
    hold up to 128,000 output tokens, thinking included, which is
    `advanced.assembly.max_output_tokens`. The default is the most
    `anthropic:claude-opus-5-5` gives in one answer and is the same with any
    model. A model that gives fewer needs the setting lowered to its maximum.
    Otherwise its provider can reject the request, or the request goes out at
    the model's own maximum (PydanticAI lowers a `max_tokens` above a Claude
    model's maximum) and an answer that uses that up stops the run. The
    estimate's maximum and the spend held against `max_cost` count the setting
    for each assembly request (`estimate_assembly`'s `longest`, `SpendGuard`'s
    reserve, Tester V09). A second paragraph says the requests stream and the
    timeout limits each wait, and links to the provider guide.
  - `configuration.md`'s table gives `128000` and `3600`, with the timeout's
    meaning as each part of an answer, and a sentence after the table points to
    "Choose the model" for when to lower the limit.
  - `costs.md`: the "At most" bullet says each step's answers may be as long as
    its `max_output_tokens` (128,000 for assembly, 32,000 for the others by
    default), so assembly's maximum is far higher than its likely cost, and the
    likely cost counts typical answers, changing with the setting only below
    that (`min(longest, typical)`). The `max_cost` bullet says the most a
    request could cost counts an answer of the step's `max_output_tokens`, so
    during assembly a run can count as possibly over `max_cost` while its spend
    is far below it.
  - `models-and-providers.md` "When assembly fails" no longer advises raising
    the limit first. It says to lower `effort`, and that the error's advice to
    raise `max_output_tokens` helps only with a model that gives more than the
    setting, since the default is already the default model's maximum (the error
    text in `run_agent`, the design's risk).
- **`AC-115`'s user-facing effects** (behavior is Developer's and Tester's).
  `models-and-providers.md` "Failed requests and retries" says assembly's
  requests stream, that one that fails after its answer has started is not tried
  again and stops the run with a `ProviderError` saying so, with the next run
  asking again (`_provider_error`, Tester V06 and V07, the review's Q1 and Q2),
  and that assembly's timeout, 3,600 seconds, bounds each wait and not the whole
  answer, with the model sending nothing while it thinks (the docstring, the
  review's Q3 and Q4). The sentence on unrecorded spend now says that an
  assembly request stopped after its answer started is recorded with the tokens
  reported until then (`request_stream`'s `finally`), here and in `costs.md`
  "What a run spent".
- **`AC-072`** (examples match 0.5.0). The assembly estimate lines in
  `first-survey.md`, `costs.md` and `verifiers.md` are pydelity's own output at
  `e8b7859` (C39). The `--no-plain-text` sentence in `costs.md` quotes only the
  likely costs, which are unchanged.
- **`AC-074`** (this cycle in `next_cycle_inputs.md`). "User decisions" gains
  the decision of 2026-12-03 (the default model's maximum as assembly's default,
  one setting, streamed requests and the timeout's meaning as design choices,
  other steps unchanged), and its date range ends 2026-12-03. Risks: the
  unrecorded-spend bullet adds streamed assembly requests; the streaming bullet
  now says only assembly streams, how a later step can, the non-streamed timeout
  rule, and the retry and hang limits; new bullets give the maximum's growth
  ($7.68 an answer, CAPS Grade 3 over $1,000 against about $270, $4.83 to $18.65
  on the stand-in) and what happens with models that give fewer tokens; the
  old-files bullet adds that every saved assembly answer is asked again.
  "Observations left for later" gains the CAPS Grade 3 rerun (R46 to R48: its
  spend, the stop at 32,000, the overview table joined on a real model, outline
  sizes across the real runs). "Loose ends" now points at the CAPS Grade 3 run
  with the 128,000 limit. "Pushed to later steps" gains an outline longer than
  one answer, which the scope's non-goal leaves out (C42).
- **`AC-114`, `AC-115`, `AC-117`**: behavior and the user's run. `AC-114` and
  `AC-115` are Developer's and Tester's (verification and implementation review
  at the identities above), described in the pages named under `AC-116` and
  `AC-115` above. `AC-117` is the user's CAPS Grade 3 run, read at the final
  review, and `next_cycle_inputs.md` points at it.
- **`AC-068`, `AC-070`, `AC-071`, `AC-073`, `AC-101`, `AC-102`, `AC-110`**:
  rechecked. The README makes no claim on assembly's limit, timeout or ledger,
  so it is unchanged. `costs.md`'s account of assembly's estimate before and
  after the verdicts (`AC-102`) holds, since `budget.py` is unchanged. A search
  of the README, guides, start pages and FAQ for assembly's old limit, timeout
  and estimate figures, and for claims on timed-out requests and the ledger,
  finds only the edited sentences (C42). The reference pages regenerate
  unchanged (C40), and the build and link check pass (C41).
- The other ACs keep the dispositions in the earlier entries, since their
  conditions and the pages describing them are unchanged.

### Split-row label rerun (2026-12-03)

Outputs, by git blob ID of the saved file after the final format run:
`docs/src/content/docs/guides/assembly.md` `5a49964e963e` and
`artifacts/next_cycle_inputs.md` `aa17a3a004e0`. Each was read back after saving
(`git diff`). Where this entry changes a statement in the twelfth rework entry
below, this one is current.

- **`AC-110`** (how assembly joins a cell that goes on past a break). Checked
  against decision 23, **Joining text** and the risks in the design, and the
  code named (C31):
  - `assembly.md` "How the pages are joined" gains a paragraph. A label in a row
    cut by the break before or after the one it goes on past is one cell over
    all its pages, its rows include the merged row, and the merged row's other
    cells hold the rest of the cut row (the chain request's `continuing_cells`
    rule). Its two parts in the cut row join by the later part's entry in
    `cell_joins` (`_cell_joins` pairs every cell of the split row by the later
    cell's value, leaving out only cells the same piece's continuing cells
    name). When the cut row comes first and its verdict leaves out the reprinted
    label as a repeat, the continuing cell at the next break stands on no cell
    (`stands_on`), no pair holds its later cell, and that text joins by the
    slot's separator.
  - "How an answer is checked" adds a label split into two cells at a row cut by
    a break to the wrong answers that pass, from the implementation review's
    sixth re-review (E1, E2) and the design's risk.
  - The generated `reference/assembly-checks.md` already holds the split-row
    rules (Developer, `91d6d0c`) and regenerates unchanged (C33).
- **`AC-107`** behavior is Developer's and Tester's (DEV-021, Tester R01 to R08,
  the implementation review's sixth re-review). The guide describes it as above.
- **`AC-074`** (this cycle in `next_cycle_inputs.md`), following the
  implementation review's note for this rerun:
  - "User decisions": the continuing-cell decision now names a label in a row
    split at the break before or after among the labels that keep one cell.
  - Risks: a folder assembled before `91d6d0c` reuses its `document.json`, so a
    chain like CAPS Grade 3's overview table stays split, and removing
    `document.json` and `assembly/` from a copy makes assembly ask every chain
    again (the design's risk). The spanning-cell bullet adds the model errors
    that pass at a split row (a cell of another column in place of the label's
    cell, from the design's risk; a label split into two cells, from E1 and E2),
    and now says a continuing cell that stands on no cell makes the cell holding
    its later cell a spanning cell that is checked, and goes unchecked only when
    the verdicts keep no later cell (`_Continuing.anchor`). The Afrikaans
    pictures' shorter sides are corrected to 19 to 107 points, here and under
    the extra runs (the final review's L13, C34).
  - "Observations left for later" gains the 2026-12-03 reruns from the final
    review's R35 to R38: their costs, the three PDFs the user accepted, GPF
    math's empty row at PDF page 22 accepted as it is, the joined-role fix shown
    by no real run, CAPS Grade 3's overview table and its fix, and the
    `damaged_output` warnings an `overwrite` run still gives (`_saved_page`
    loads a saved file before `_reusable_page` looks at `overwrite`).
  - "Loose ends" now points at CAPS Grade 3's remaining rerun and how to make
    it, since the other three are read. No work moved to a later step, so
    "Pushed to later steps" is unchanged.
- **`AC-072`** (examples match 0.5.0). The chain request's size counts
  `joiner_instructions`, which DEV-021 lengthened, but the stand-in PDF has no
  chain, so every assembly estimate line the guides quote is unchanged (C32).
- **`AC-068`, `AC-070`, `AC-071`, `AC-073`, `AC-101`, `AC-102`**: rechecked.
  Nothing they rest on changed apart from the two files above, whose earlier
  statements stay. The reference pages regenerate unchanged (C33), and the build
  and link check pass (C35).
- The other ACs keep the dispositions in the twelfth rework entry, since the
  scope is unchanged. `AC-111` is the user's, and `next_cycle_inputs.md` points
  at its remaining rerun.

### Twelfth rework (2026-12-02)

Where this pass changes a statement recorded in an earlier pass below (a joined
unit's role and label, the figures offered to a chain, the extraction and
page-break estimates), this entry is the current one.

Outputs, by git blob ID of the saved file after the final format run:
`artifacts/next_cycle_inputs.md` `db1a81055d8a`, `start/first-survey.md`
`ad6ddb07ca0d`, and the guides `assembly.md` `ea599e2851c3`, `costs.md`
`8fb002c06b39`, `outputs.md` `7f9f7261370d`, `page-breaks.md` `255eb3592106`,
`page-extraction.md` `a9b1ae2eeb31`, `verifiers.md` `9f4cd13f1d96`;
`scripts/generate_reference_docs.py` `3a41a4c4109f` (prose literal only),
regenerated into `reference/page-break-checks.md` `efba0bc09d14` (5 lines).
`README.md` is unchanged (`f187bfdeae0d`). Each was read back after saving
(`git diff`).

- **`AC-110`** (docs and reference pages for the rework). Each statement was
  checked against the code named (C24):
  - Continuing cells in the verdict: `page-breaks.md` "What you get" lists
    `continuing_cells` (`earlier_row` and `earlier_cell`, `later_cell`,
    `text_join`), null for joins other than `append_rows` and `merge_split_row`,
    and `null` in `cell_joins` for that later cell in a split row
    (`ContinuingPiece`, `ContinuingCell`). A paragraph gives the instruction for
    label columns printed one cell per row (`verifying/prompts.py`). The checks
    paragraph lists the `joins` and `repeats` checks on continuing cells
    (`_continuing_cell_problems`, `_continuing_repeat_problems`), and the
    comparison paragraph says continuing cells are compared by later cell and
    text join. The generated `reference/page-break-checks.md` already lists the
    new checks and, through the generator's prose literal, now names the `row`
    and `cell` of a continuing cell's `verdicts_differ` issue (`_later_value`).
    `outputs.md` names `continuing_cells` among the compared fields and that
    issue's `details.row` and `details.cell`, and the report's break card lists
    the cells that go on past the break (`html.py`, "Continuing cells").
  - Assembly's join: `assembly.md` "How the pages are joined" says a continuing
    cell is one spanning cell whose `row_span` covers its rows on both pages,
    that a label printed again under it is left out as a repeat (`repeat_cell`
    in `left_out`), that every row after the break keeps its other cells, and
    how labels over several breaks and nested labels come out. "Repeats and
    markers" adds that repeat and the two new `verdict_not_applied` cases (a
    `cell_joins` value for a later cell a continuing cell names; a continuing
    cell naming a cell the earlier table lacks, a later cell outside the first
    row after the header rows, or a cell already named), as `_continuing_cells`
    skips them. "How an answer is checked" says spanning cells are checked page
    by page and by rows only, and that some wrong answers pass, such as a label
    split in two at a middle page, with assembly's verifier as the guard
    (`verdict_joins`).
  - Role and label: `assembly.md`'s `kind`, `role` and `label` bullet and the
    paragraph on a joined table whose first piece is a heading follow
    `_answer_unit`'s `own_kind` (the earliest item of the unit's kind, else the
    earliest item). The outline and `section_path` claims follow from the unit's
    role.
  - Pictures in table cells: `page-extraction.md` "What you get" describes
    `figure.cell` (`table`, `row`, `cell`, from 0, cells counted as listed) and
    `null` for other figures (`FigureCell`); the checks sentence adds the
    `content` check (`_figure_cell_problem`). `assembly.md` describes a cell's
    `figures` (the answer's first, then placed ones), the cases a cell lists no
    picture (a repeat-left-out cell, a list entry), that a picture keeps its own
    unit and that role `artifact` sits in `furniture` unless
    `keep_page_furniture` is on; chains are not offered placed figures, and
    `references` fails a cell naming one. `outputs.md`'s `document.json`
    paragraph says the same in short. The generated `page-json.md` and
    `document-json.md` hold `cell` and `figures` from their docstrings (C26).
  - `images_dropped`: `page-extraction.md` lists the hint and a new section
    "Pictures inside tables" gives the center rule, the cover rule, what it
    leaves out (under 18 points, an image holding the whole table, vector
    graphics), the clipping caveat and that it never sends the answer back
    (`check_images_dropped`, `_MIN_IMAGE_SIDE`, `PageText.images`). `outputs.md`
    gives its `item_id` and `details.box`, and `verifiers.md`'s hint row names
    it.
- **`AC-072`** (examples match 0.5.0). The changed estimate lines in
  `first-survey.md`, `costs.md` and `verifiers.md` are pydelity's own output at
  `9c1574c` (C25). A search for the old figures ($4.94, $2.49, $0.54, $10.67,
  $4.99, $0.14) in the README and docs finds none.
- **`AC-074`** (this cycle in `next_cycle_inputs.md`). "User decisions" records
  the three decisions of 2026-12-02 (continuing cells, a joined unit's role and
  label, pictures in table cells with a hint rather than a check). The versions
  note says the 2026-12-02 reworks kept extraction's and page-break
  verification's versions at 1. "What step 5 builds on" extends the
  `document.json` bullet with cell `figures`, and the real-run costs add
  2026-12-02. Risks extend the old-files bullet (`cell` and `continuing_cells`,
  the `c5fdd7a` folders, `overwrite`) and add the limits of the spanning-cell
  checks, of placed figures and of `images_dropped`. "Observations left for
  later" gains the 2026-12-02 runs (the final review's R22 to R25) and the extra
  runs with the three faults, step 4's reviews gain L12, and "Loose ends" points
  at the `AC-111` reruns. Scoper's three "not yet scheduled" entries at the end
  of "Pushed to later steps" are removed, since this rework did them. Evidence:
  C29.
- **`AC-068`, `AC-070`, `AC-071`, `AC-073`, `AC-101`, `AC-102`**: rechecked. The
  README intro, the 0.4.0 entry and the earlier guide topics are unchanged apart
  from the edits above; `AC-101`'s and `AC-102`'s statements are untouched by
  them; the reference pages regenerate with only the expected change (C26); the
  build and link check pass (C27).
- Behavior ACs of the rework (`AC-103`, `AC-104`, `AC-106`, `AC-107`, `AC-108`,
  `AC-112`, `AC-113`) belong to Developer and Tester (verification and
  implementation review at the identities above). The docs describe them in the
  pages named under `AC-110`. `AC-105` and `AC-109` are retired (replaced by
  `AC-112` and `AC-113`). `AC-111` (the user's real reruns) is read at the final
  review, and `next_cycle_inputs.md` points at it.

### Final-review correction (2026-12-02)

Outputs, by git blob ID of the saved file after the final format run:
`README.md` `f187bfdeae0d`, and the guides `command-line.md` `604728daa99c`,
`configuration.md` `cd3aae4f25e3`, `costs.md` `34c06f7a1b59`, `outputs.md`
`d78989f3f873`, `verifiers.md` `5415069994ee`. Each was read back after saving
(`git diff`). The final review's
`.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/final-deliverable.md#F-001`
cases, each checked against the code named (C16):

- **(a) `verified`, `AC-101` statement 8.** `verifiers.md` now says
  `assembly.verified` is `true` only when assembly's verifier was on in the run
  that assembled the document and every answer used has a verifier review, that
  a later run reusing the assembled document keeps the value, so it can stay
  `true` with the verifier off, that `translation.verified` works the same way
  for the run that made the translations, and that it keeps its value when
  assembly makes `document.json` again and keeps the earlier translations, until
  translation runs again. It links to "Turn a verifier on or off later", which
  already says turning a verifier off keeps the outputs made with it.
  `outputs.md`'s `assembly` bullet now says the verifier was on in the run that
  assembled the document. Code: `plan_assembly`'s reuse test
  (`saved.assembly.verified or not config.verify_assembly`), the new record's
  `verified=config.verify_assembly and all(...)`, `_hold_translations` (keeps
  the earlier record with only `answers`, `fingerprint` and `inputs` cleared),
  `plan_translation`'s reuse test and translation's record. The docstrings that
  render into `reference/document-json.md` ("Whether assembly's verifier was on
  and reviewed every model answer used") describe the run that made the record
  and stay as they are.
- **(b) Translation's estimate, `AC-101` statement 7.** `costs.md` now says it
  counts every page's stored text when assembly will write a new `document.json`
  and the estimate is made before that, names where that happens (`aestimate` or
  `estimate`, an earlier step that sends requests, assembly before its first
  request), and that when assembly makes `document.json` again from saved
  answers alone it makes no estimate, so translation estimates from the new
  document and counts only texts with no saved translation. Code:
  `_translation_estimate`, `_ask_assembly_model` (estimate only while
  `run.estimated` is false, translation added through `_translation_ahead`),
  `run_assembly_step`'s `model=None` path, `_ask_translation_model`,
  `_ask_before_spending` (sets `run.estimated`).
- **(c) Example files, `AC-101` statement 12.** `README.md` and
  `configuration.md` now say each file sets `pdf`, which has no default, to
  `document.pdf`, lists every other setting at its default value and holds the
  placeholder price. Evidence: C18.
- **(d) Failed runs, `AC-101` statement 11.** `command-line.md` now says a run
  writes `run.json` and `report.html` on stopping or failing once the PDF is
  open and the output folder is ready, and names the two failures before that
  which write neither: a `--pages` value past the last page (exit 2, before the
  folder is created or changed) and an output folder that can't be created
  (Python's error, exit 1). Code: `_open_run` (`_open`, `_selected_pages`, then
  `_prepare_folder`, before the run record exists). Evidence: C17, and C10 for
  `--pages`.
- **(e) Assembly's maximum, `AC-102`.** `costs.md` now says the maximum counts a
  decision at each break only before the verdicts exist, with page-break
  verification's verifier on, and that once they exist both the likely cost and
  the maximum count a decision only at each break whose two judgments differ.
  Code: `decision_request_sizes_before_verdicts` (every break, only with
  `verify_page_breaks`), `_assembly_before_verdicts` (passes them as
  `possible_decisions`), `_planned_estimate` (`possible_decisions=[]`,
  `decisions=decision_request_sizes(plan)`), `decision_request_sizes`
  (`plan.decisions_to_send`), and the expected-cost loop in `budget.py`, which
  counts `decisions` in full and leaves `possible_decisions` to the maximum.
- **Other statements.** A search of the README, guides, start pages and FAQ for
  the same claims (stored text in the estimate, the example files' defaults,
  writing `run.json` on failure, a decision at each break, `verified`) finds no
  other copy (C22). The surrounding sentences in each edited paragraph are
  unchanged.
- **The final review's L8.** This record's duplicate headings now differ, and
  markdownlint passes on every file (C21).
- ACs: `AC-101` and `AC-102` now have every statement the finding named stated
  as the code has it. The other ACs' dispositions below are unchanged, since no
  other page changed.

### Eleventh rework (2026-12-02)

Statements 7, 8, 11 and 12 below and the sentence on assembly's maximum under
`AC-102` are superseded by the final-review correction above.

Outputs, by git blob ID of the saved file after the final format run:
`README.md` `dfd259de65c8`, `artifacts/next_cycle_inputs.md` `948f579fff2e`,
`faq.md` `3e180686acf7`, `start/first-survey.md` `db5717afab8f`, and the guides
`assembly.md` `0364280d1542`, `command-line.md` `a91a5a804616`,
`configuration.md` `fc0945e7f77e`, `costs.md` `317898ee9ee4`, `outputs.md`
`d3c6dd07408e`, `page-extraction.md` `233a32b4cc22`, `python.md` `bda6e040256a`,
`translation.md` `0615c9a84b6e`, `verifiers.md` `9c117144fdaa`;
`scripts/generate_reference_docs.py` `4adf1d4c6fa6`, regenerated into
`reference/assembly-checks.md` `24824be8d776` (3 lines). Each was read back
after saving (`git diff`).

- **`AC-101`** (the final review's L4: twelve statements true only in some
  cases). Each statement now covers every case the code has, checked against the
  code named:
  1. Issue details and `verdict_not_applied` (`_BreakPages.skip`, `chains.py`):
     `outputs.md` "What assembly found" says every issue except
     `verdict_not_applied` names `details.file` and `details.kind`, and gives
     `verdict_not_applied`'s own detail fields; `assembly.md` "Repeats and
     markers" lists every case that raises it (content not on its page or page
     furniture, a container not on its page, a marker not on an item, a row
     without a cell or a cell the item lacks, a repeated item that is missing,
     page furniture or where a piece starts, more repeated header rows than the
     table has, a `cell_joins` count that doesn't fit, a `repeat` text join on
     `continue_text` or `continue_entry`, a mismatched box that is neither a
     table nor a container, is page furniture or is a table on both pages); the
     generator's sentence for `assembly-checks.md` names the exception.
  2. Outline checks (`headings`, `navigation`): `assembly.md` "How an answer is
     checked" says every heading unit is accounted for but not every contents
     entry or bookmark, and an entry the model neither matches nor lists gets no
     issue.
  3. Join whitespace (`_join`): `assembly.md` "How the pages are joined" says
     code removes the earlier text's trailing and the later text's leading
     whitespace, only blank lines for a join on a new line, and changes no other
     character.
  4. Batch failures (`_plain_issues`, translation's `_issues`): `assembly.md`,
     `translation.md` "How an answer is checked" and `outputs.md` say only a
     failure about a text the document holds goes on the review list, and the
     rest stay in the answer's `checks`.
  5. `run.json` `steps` (`_skip_steps`): `outputs.md` says a run lists every
     step up to the last it is to run, steps after a pause as `skipped`,
     `translation` only while `translate_to` is set, and no step after the one a
     failed or stopped run ended in.
  6. Text already in the target language (`_in_language`): `translation.md`
     "What you get" says it is not sent for translation but, with `plain_text`
     on, its copy still goes out for its plain version; `faq.md` matches.
  7. Translation's estimate (`_translation_estimate`): `costs.md` says it counts
     every page's stored text when assembly will make `document.json` again in
     the same run.
  8. `verified`: `verifiers.md` and `outputs.md` say it is true only when the
     verifier is on and reviewed every answer, so false whenever it is off.
  9. The stop before translation (`_document_steps`): `command-line.md`,
     `start/first-survey.md`, `assembly.md` and `translation.md` "Check the
     document first" say a run with `translate_to` stops after assembly only
     when assembly asked for a decision, chain or outline, and otherwise
     translates in the same run.
  10. `--no-plain-text`: `README.md`, the `command-line.md` and `python.md`
      example comments say it stops new plain versions and keeps those
      `document.json` holds.
  11. Failed runs (`_open_run`, `_selected_pages`): `command-line.md` says a
      `--pages` value past the last page ends with a settings error (exit 2)
      before the output folder is created or changed and writes no `run.json` or
      `report.html` (C10).
  12. Example config files: `README.md` and `configuration.md` say they also
      hold a placeholder price under `advanced.models` to change or remove.
- **`AC-102`** (figure description languages and assembly's estimate).
  `page-extraction.md` lists `language`, says a figure holds its printed text, a
  description and an image, explains `description_language` with the logo
  example, and says the checks cover each description's tag. `assembly.md` "What
  you get" says a figure's description `Text` carries its own language.
  `translation.md` says each text is compared on its own language, with the logo
  example. `costs.md` describes assembly's estimate before and after the
  verdicts exist (a two-page chain per break, a quarter of it in the likely
  cost, all of it in the maximum; real chains in full once the verdicts exist),
  the outline's PDF at 3,000 tokens a page or the provider's lower figure in the
  likely cost and the provider's figure in the maximum, the survey on the
  provider's figure, and decisions unchanged. The generated `page-json.md` and
  `document-json.md` already describe `description_language` (Developer, at
  `2f35ab8`), and C11 shows them current.
- **`AC-072`** (examples match 0.5.0). The changed estimate lines in
  `first-survey.md`, `costs.md`, `verifiers.md` and `command-line.md` are
  pydelity's own output at `9452a14` (C9). A search for the old figures ($0.31,
  $0.68, $0.25, $0.55, $0.23) finds none.
- **`AC-074`** (this cycle in `next_cycle_inputs.md`). "User decisions" records
  the two decisions of 2026-12-02 (a description's own language, assembly's
  expected cost within half to one and a half times the measured spend, closer
  estimates for other steps left out). "What step 5 builds on" says a
  description has its own language and gives the 2026-12-01 spend. Risks
  describe the estimate's measured sizes, the quarter share and what stays
  unmeasured, and that page files with figures written before
  `description_language` are extracted again while those without are reused.
  "Observations left for later" gains the 2026-12-01 real runs from the final
  review's R9 (runs, joins, outlines, plain versions, review lists, translation,
  the logo description now fixed, columns within a page, the Arabic PDF's
  layout, spend against estimates with the new estimate's $1.91 and $1.43, and
  which folders' page files hold figures). "Loose ends" asks the next cycle to
  add the runs made again. No work moved to a later step, so "Pushed to later
  steps" is unchanged. Evidence: C14.
- **`AC-068`, `AC-070`, `AC-071`, `AC-073`**: rechecked. The README intro, the
  0.4.0 entry and the guides' coverage are unchanged apart from the edits above,
  which keep every earlier topic; the reference pages regenerate with only the
  expected change (C11); the link check passes (C12).
- Behavior ACs of the rework (`AC-098`, `AC-099`, `AC-100`) belong to Developer
  and Tester (verification and implementation review above). The docs describe
  them in the pages named under `AC-102`.

### First pass (2026-12-01)

Outputs, by git blob ID (first 12 hex digits) of the saved file after the final
format run:

- New guides: `guides/assembly.md` `fc13eaaa1cca`, `guides/translation.md`
  `bc92f2b0ca9b`.
- Changed pages: `index.md` `2b14b384643c`, `start/first-survey.md`
  `d57c59953c7a`, `faq.md` `ac5e35871d6e`, `contributing/development.md`
  `f039eec95f04`, and the guides `command-line.md` `fb29cd7b12d7`,
  `configuration.md` `48ebbb1a2ac1`, `costs.md` `51a5153e05e3`,
  `models-and-providers.md` `525fac35c358`, `outputs.md` `8a8c9bd56b2e`,
  `page-breaks.md` `3574ae1220a2`, `python.md` `83560f9e509a`, `reruns.md`
  `2ab2456c8ade`, `verifiers.md` `40eb94d3a5dd`.
- `docs/astro.config.mjs` `47bd1a213c02`, `README.md` `b599cedd3135`,
  `artifacts/next_cycle_inputs.md` `a49f2ea93671`.
- Docstring: `src/pydelity/config/schemas.py` `64bbba509357` (the `pages`
  setting now names assembly), regenerated into `reference/configuration.md`
  `fc195802ae73` (2 lines).
- Unchanged, inspected: `guides/page-extraction.md` `8323b9e80b3f` (no claim
  about later steps or the last step), `pyproject.toml`'s description (already
  names every step, Developer's edit).

Behavior sources read before writing: `runner.py` (`_steps`, `_document_steps`,
`_assembly`, `_translation`, `_review`, `_issue_place`, `run_estimate`), the
module and function docstrings of `assembling/assembly.py`, `chains.py` and
`translating/translation.py`, `assembling/schemas.py`, `config/schemas.py`,
`costs/budget.py`, `costs/schemas.py`, the report's HTML, `errors.py` and
`tests/fixtures/mock_providers.py`.

- **`AC-068`** (README and package description). Audience: someone deciding
  whether to use pydelity. `README.md`'s intro now says pydelity turns a PDF
  into one JSON document in reading order, in steps; its bullets add assembly
  (with plain versions) and translation; the verifier sentence covers each step;
  the text about later releases is gone. `pyproject.toml`'s description was
  already updated by Developer and matches. Evidence: inspection against the
  steps the runner runs; C3, C5.
- **`AC-070`** (the docs site alone lets a user run and read the new steps).
  Audience: users of the CLI and Python. `guides/assembly.md` covers what
  `document.json` holds (JSON example of a joined unit with its plain version),
  the pause after page-break verification, the page-file requirement, the model,
  instructions, how pages are joined, breaks whose verdicts differ, repeats and
  markers, page furniture and `keep_page_furniture`, the outline and its PDF
  upload, plain versions and turning them off (what is kept), checks, verifiers,
  saved answers and concurrency. `guides/translation.md` covers turning it on,
  what it adds, the pause before it, the model, instructions, batching, checks,
  changing the language or turning it off (what is kept), saved answers and
  failures. `guides/outputs.md` gains a `document.json` section, the new files,
  report sections and review issues; `guides/costs.md`, `reruns.md`,
  `verifiers.md`, `models-and-providers.md`, `configuration.md`,
  `command-line.md` and `page-breaks.md` cover per-step settings, spend and the
  estimate, resume and reuse, the review list and report. `guides/python.md`
  lists `aassemble` and `atranslate` with the other async functions before the
  sync ones and adds their examples and errors. Sidebar entries added. Evidence:
  C2, C4, C5, C6.
- **`AC-071`** (generated reference pages cover every new setting, option,
  function and field and match the code). Developer generated the pages this
  cycle (Tester EE 10 and the implementation review verified them). This
  record's only docstring change is the `pages` setting; the pages regenerated
  with it and match the code (C1). Inspection: `reference/document-json.md`,
  `assembly-checks.md`, `translation-checks.md`, `cli.md`, `configuration.md`,
  `python-api.md`, `cost-jsonl.md` and `run-json.md` hold the new fields,
  settings, options, functions, checks and agents; the guides link to them and
  the link check passes (C4).
- **`AC-072`** (README quick start and every example match 0.5.0). The README's
  commands (a fourth run, `--translate-to fr`, `--no-plain-text`) and its Python
  example match the CLI options and functions in code. Estimate and pause lines
  in `first-survey.md`, `costs.md`, `verifiers.md`, `assembly.md`,
  `translation.md` and `command-line.md` are pydelity's own output from the
  stand-in runs and the estimate runs (C2). The attribute paths the Python
  examples use resolve on a loaded result (C6).
- **`AC-073`** (0.4.0 entry and results). `next_cycle_inputs.md`'s 0.4.0 entry
  now says released through pull requests 24 and 25, records at `c8b8701`
  (`git fetch origin pull/24/head`), ending at the final review, with
  synchronization and sign-off not committed. The release-please loose end for
  0.4.0 is gone. "Observations left for later" gains 0.4.0's real-run results
  from that cycle's final review (R9 to R12, L3: runs, review lists, comparison
  with 0.3.0, neighboring pages, spend against estimate, check retries), and
  "What step 5 builds on" and Risks carry the 0.4.0 totals and the measured
  4,800 tokens a page image. Evidence: read against
  `git show c8b8701:.standards/docs/reviews/survey-artifact-role-check-layout-rule-20261130T162335Z-06d56ab8/final-deliverable.md`.
- **`AC-074`** (this cycle in `next_cycle_inputs.md`). The title now names step
  5; the intro lists this cycle with its records' place, as for earlier cycles;
  "User decisions" records this cycle's decisions later steps rely on (model
  decides and code keeps the books, model points and code copies, chains,
  arbiter, `no_content` and continued notes, outline PDF, `section_path_text`,
  plain versions and translation with what turning them off keeps, verifiers, no
  KGForEdGlobal mapping, grouping and fill-down later, providers, review bar,
  versions at 1, release and names); "What step 5 builds on" describes
  `document.json`; the KGForEdGlobal compatibility outcome is retired; Risks and
  Observations gain the design's and reviews' limitations; "Pushed to later
  steps" drops the four entries this cycle completes (joining chains, applying
  the verdicts, translation, per-step settings for assembly and translation),
  keeps per-step settings for steps 5 and 6 and content between pages that do
  not follow each other, and adds a stop after `document.json`, windowed long
  chains, and one request for a translation and its plain version. Loose ends
  ask the next cycle to copy this cycle's real-run results in, and to check the
  0.5.0 release after merge. Evidence: claims checked against the scope, design,
  implementation review and code (C7).

The other current ACs are behavior, tests, release or the user's runs, owned by
Developer, Tester and the user. Their evidence is in the verification report and
the implementation review (identities above), and this record claims none of it.
Where the docs describe that behavior, the page is named below, checked against
the code as described above:

- Running assembly, pauses, `assemble()`, `load()`, model and instructions
  (`AC-001`, `AC-002`, `AC-003`, `AC-004`, `AC-005`, `AC-006`, `AC-007`,
  `AC-008`, `AC-009`): `guides/assembly.md`, `start/first-survey.md`,
  `guides/page-breaks.md`, `guides/python.md`, `guides/command-line.md`,
  `guides/configuration.md`, `guides/models-and-providers.md`. `AC-010` (example
  config files): no docs change, since the guides link to `examples/` and the
  configuration reference lists every setting.
- `document.json` contents (`AC-011`, `AC-012`, `AC-013`, `AC-014`, `AC-015`,
  `AC-078`, `AC-079`): `guides/outputs.md` "document.json", `guides/assembly.md`
  "What you get" and "Page furniture", and the generated
  `reference/document-json.md`. `AC-017` (writing directions and rotation),
  `AC-018` (inputs that break their rules) and `AC-019` (document-type
  agnostic): no user-facing claim beyond what the guides say about sideways
  pages in the outline and listed failures; recorded for later steps in
  `next_cycle_inputs.md`.
- Joins (`AC-020`, `AC-021`, `AC-095`, `AC-022`, `AC-080`, `AC-024`, `AC-025`,
  `AC-026`, `AC-027`): `guides/assembly.md` "How the pages are joined", "Breaks
  whose verdicts differ", "Repeats and markers" and "How an answer is checked",
  `guides/page-breaks.md`, `reference/assembly-checks.md`.
- Outline (`AC-028`, `AC-081`, `AC-030`, `AC-031`, `AC-097`, `AC-082`):
  `guides/assembly.md` "The outline", `guides/outputs.md`,
  `guides/models-and-providers.md` (the PDF upload),
  `reference/document-json.md`.
- Plain versions (`AC-089`, `AC-096`, `AC-087`, `AC-092`): `guides/assembly.md`
  "Plain versions", `guides/command-line.md`, `guides/costs.md`,
  `guides/reruns.md`, `README.md`.
- Translation (`AC-093`, `AC-085`, `AC-039`, `AC-040`, `AC-041`, `AC-042`,
  `AC-043`, `AC-044`, `AC-091`): `guides/translation.md`, `guides/python.md`,
  `guides/command-line.md`, `guides/configuration.md`,
  `reference/translation-checks.md`.
- Verifiers (`AC-045`, `AC-046`, `AC-047`, `AC-048`): `guides/verifiers.md`.
- Review, cost, resume, failures and the report (`AC-049`, `AC-050`, `AC-051`,
  `AC-052`, `AC-053`, `AC-054`, `AC-094`, `AC-056`, `AC-057`, `AC-058`,
  `AC-059`): `guides/outputs.md`, `guides/costs.md`, `guides/reruns.md`,
  `guides/models-and-providers.md` "When assembly fails" and "When translation
  fails", `guides/command-line.md`, `faq.md`.
- Tests, CI and the wheel (`AC-064`, `AC-065`, `AC-066`, `AC-067`): no user
  docs; `contributing/development.md` now says the smoke test runs every step.
  `AC-069` (the release): after merge; `next_cycle_inputs.md` "Loose ends".
- The user's real runs (`AC-075`, `AC-076`, `AC-077`): read at the final review;
  no docs depend on them.

## Checks and Applicability

### Checks for the thirteenth rework (2026-12-03)

All from the repository root on macOS arm64 at HEAD `e8b7859` with the edits
above. `prek` and `pnpm` ran outside the sandbox, which blocks `~/.cache/prek`'s
lock.

- **C38.** Code read for `AC-116`, `AC-115` and `AC-074`, at the identities
  under **Assessed Inputs and Boundary**: the functions named there.
- **C39.** Stand-in runs:
  `/private/tmp/claude-501/s/528638669030/scratchpad/stand_in_runs.py` (a copy
  of C32's script, not in the repository) runs `.venv/bin/pydelity <pdf> --yes`
  six times into `$TMPDIR/doc15/run`, the sixth with `-t fr`. All exited 0.
  Survey, extraction, page-break and translation lines as in C32; assembly
  "about $0.10, at most $18.65 (up to 6 requests …)" (was $4.83). Estimate-only
  runs on copies of that folder, with a placeholder key, base URLs
  `http://127.0.0.1:9` and stdin `/dev/null`, each exit 3 with nothing sent:
  without `document.json`, `assembly/` and `translation/` and with
  `advanced.assembly.verify: true`, "Assembly with its verifier cost estimate:
  about $0.20, at most $40.38 (up to 12 requests …)" (was $10.43); the same
  without the config and with `--no-plain-text`, assembly "about $0.06, at most
  $9.42" (was $2.51); without `translation/`, with
  `advanced.translation.verify: true` and `-t fr`, translation "about $0.44, at
  most $10.05", and with `--no-plain-text -t fr` "about $0.17, at most $2.32",
  both unchanged. The guides quote these lines. The survey, extraction and
  page-break verifier lines were not measured again, since DEV-022 changed no
  code of those steps (C25's lines stand).
- **C40.** `.venv/bin/python scripts/generate_reference_docs.py` ("Wrote 16
  reference pages"), then the pinned Prettier: `git status` shows no change
  under `reference/`.
- **C41.** In `docs/`, after the last edit: `pnpm run build` (37 pages, exit 0),
  `pnpm run check-links` ("Checked local links and fragments in 37 HTML pages.",
  exit 0).
- **C42.**
  `.venv/bin/prek exec prettier-markdown -- node scripts/format_markdown.mjs`:
  the first run formatted `next_cycle_inputs.md` and `configuration.md` (the
  table's widened default column), the last formatted none.
  `.venv/bin/prek run markdownlint-cli2 --all-files`: Passed. On the 114 added
  lines of `git diff -U0 -- README.md docs` (most of them the realigned table):
  `grep -E "step [0-9]|AC-[0-9]|DEV-[0-9]|F-00|KGForEdGlobal|2026-|STANDARDS|\bcycle\b"`
  and
  `grep -wiE "exactly|simply|just|ever|basically|actually|really|wins?|trips?"`
  find nothing, and `grep -E "; |: [a-z]"` finds only the quoted estimate lines.
  `grep -rn` over the README and `docs/src/content/docs` outside `reference/`
  for `4.83`, `10.43`, `2.51`, `32,000`, `32000`, `900`, `max_output_tokens`,
  `request_timeout`, `timed out`, `in flight` and `in progress when` finds only
  the edited sentences, statements about other steps, the `costs.md` sentences
  on canceled requests, and the rerun statements that count assembly's
  `max_output_tokens` among its inputs, which still hold. `next_cycle_inputs.md`
  claims checked by inspection against the scope (`AC-114` to `AC-117`, its
  constraint, non-goals and notes), decision 26 and its risks, the final
  review's R46 to R48 and the implementation review's seventh re-review.
- **C43.** `node .standards/bin/check.mjs`: result under **Resume and
  Conclusion**.

### Checks for the split-row label rerun (2026-12-03)

All from the repository root on macOS arm64 at HEAD `2b0d2c9` with the edits
above. `prek` and `pnpm` ran outside the sandbox, which blocks `~/.cache/prek`'s
lock.

- **C31.** Code read for `AC-110` and `AC-074`, at the identities under
  **Assessed Inputs and Boundary**: the functions named there.
- **C32.** Stand-in runs: scratch `stand_in_runs.py` in the session scratchpad
  (not in the repository) starts `MockProviders` with the canned answers for
  `irs_form_1040a_1965_scan.pdf` and runs `.venv/bin/pydelity <pdf> --yes` six
  times into `$TMPDIR/doc14/run`, the sixth with `-t fr`. All exited 0. Lines:
  survey "about $0.24, at most $2.53", extraction "about $0.27, at most $4.95",
  page breaks "about $0.15, at most $2.50", assembly "about $0.10, at most
  $4.83", translation "about $0.20, at most $4.64". With `--no-plain-text` into
  `$TMPDIR/doc14n/run`: assembly "about $0.06, at most $2.51", translation
  "about $0.17, at most $2.32". An estimate-only run on a copy of the first
  folder without `document.json`, `assembly/` and `translation/`, with
  `advanced.assembly.verify: true`, base URL `http://127.0.0.1:9` and stdin
  `/dev/null`: exit 3, nothing sent, "Assembly with its verifier cost estimate:
  about $0.20, at most $10.43". Each matches the guides. A stand-in run with
  `--verify` exits 1 at the survey, since the canned answers hold no survey
  verifier answer, so the other verifier lines were not measured again. Their
  prompts and code are unchanged since C25 and C9 (DEV-021 changed only
  `assembling/validators.py` and `assembling/prompts.py`), and the default
  translation line is unchanged, so C25's and C9's verifier lines stand.
- **C33.** `.venv/bin/python scripts/generate_reference_docs.py`, then the
  pinned Prettier through `scripts/format_markdown.mjs`: `git status` shows no
  change under `reference/`.
- **C34.** PyMuPDF on `data/afrikaans_math_grade_1_term_1.pdf` pages 8, 11 and
  212 (`get_image_info`): 110 images. Those whose shorter side is 18 points or
  more run from 19.4 to 107.1 points on that side (144.5 at most on the longer
  side), and the rest are 10.9, 12.9, 13.2 and 15.3 points.
- **C35.** In `docs/`: `pnpm run build` (37 pages, exit 0),
  `pnpm run check-links` ("Checked local links and fragments in 37 HTML pages.",
  exit 0).
- **C36.**
  `.venv/bin/prek exec prettier-markdown -- node scripts/format_markdown.mjs`:
  the last run formatted none.
  `.venv/bin/prek run markdownlint-cli2 --all-files`: Passed. On the 13 added
  lines of `git diff -U0 -- README.md docs`: the two `grep` lists of C28 find
  nothing, and `grep -E "; |: [a-z]"` finds nothing.
- **C37.** `node .standards/bin/check.mjs`: result under **Resume and
  Conclusion**.

### Checks for the twelfth rework (2026-12-02)

All from the repository root on macOS arm64 at HEAD `9c1574c` with the edits
above. `prek` and `pnpm` ran outside the sandbox, which blocks `~/.cache/prek`'s
lock.

- **C24.** Code read for `AC-110`, at the identities under **Assessed Inputs and
  Boundary**: the functions and constants named under each statement above.
- **C25.** Stand-in runs: scratch `<scratchpad>/stand_in_runs.py` (not in the
  repository), as in C9, into `$TMPDIR/doc13`. Runs 1 to 5 exited 0; the seven
  estimate-only runs exited 3 with nothing sent. Changed from C9: extraction
  "about $0.27, at most $4.95" (was $4.94) and with its verifier "about $0.55,
  at most $10.68" (was $0.54 and $10.67); page-break verification "about $0.15,
  at most $2.50" (was $0.14 and $2.49) and with its verifier "about $0.29, at
  most $5.01" (was $4.99). Survey, assembly and translation lines, with and
  without verifiers and with `plain_text` off, are unchanged. The guides quote
  these lines.
- **C26.** `.venv/bin/python scripts/generate_reference_docs.py` (the
  `uv run --locked` form failed on `~/.cache/uv`'s lock in the sandbox), then
  the pinned Prettier: against HEAD only `reference/page-break-checks.md`
  differs, 5 lines, the generator sentence. `page-json.md` holds `cell` and
  `document-json.md` holds `figures`.
- **C27.** In `docs/`: `pnpm run build` (37 pages, exit 0),
  `pnpm run check-links` ("Checked local links and fragments in 37 HTML pages.",
  exit 0).
- **C28.**
  `.venv/bin/prek exec prettier-markdown -- node scripts/format_markdown.mjs`:
  the last run formatted `page-extraction.md`; a second run formatted none.
  `.venv/bin/prek run markdownlint-cli2 --all-files`: Passed.
  `.venv/bin/ruff check` and `ruff format --check` on
  `scripts/generate_reference_docs.py`: pass. On the 174 added lines of
  `git diff -U0 -- README.md docs scripts`:
  `grep -E "step [0-9]|AC-[0-9]|DEV-[0-9]|F-00|KGForEdGlobal|2026-|STANDARDS|\bcycle\b"`
  and
  `grep -wiE "exactly|simply|just|ever|basically|actually|really|wins?|trips?"`:
  no hit. `grep -E "; |: [a-z]"`: only the quoted estimate lines.
- **C29.** `next_cycle_inputs.md` claims checked by inspection against the scope
  (`AC-103` to `AC-113`, the user's decisions), the design, the final review's
  R22 to R25 and L12, the implementation review's limits, and commit `c5fdd7a`.
- **C30.** `node .standards/bin/check.mjs`: result under **Resume and
  Conclusion**.

### Checks for the final-review correction (2026-12-02)

All from the repository root on macOS arm64 at HEAD `8906985` with the edits
above. `prek` and `pnpm` ran outside the sandbox, which blocks `~/.cache/prek`'s
lock.

- **C16.** Code read for (a) to (e), at the identities under **Assessed Inputs
  and Boundary**: the functions named under each case above.
- **C17.** With `$TMPDIR/doc12/afile` an empty file,
  `ANTHROPIC_API_KEY="[API_KEY]" .venv/bin/pydelity tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf --output-dir $TMPDIR/doc12/afile/out -y`:
  exit 1, a Python traceback ending in
  `NotADirectoryError: [Errno 20] Not a directory`, and `$TMPDIR/doc12` still
  holds only `afile`, so no `run.json` or `report.html`.
- **C18.** A scratch script on stdin (not in the repository) listed
  `Config.model_fields` that are required (`['pdf']`), read
  `examples/config.yaml` and `config.json` (both `pdf: document.pdf`), replaced
  `pdf` with the fixture PDF, validated each with `Config` and compared the
  result with `Config(pdf=...)`'s defaults. The only difference in each file is
  the placeholder price `anthropic:your-model-id` under `advanced.models`.
- **C19.**
  `.venv/bin/prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  (the pinned Prettier, as `just lint` runs it): the first run formatted
  `configuration.md` and `costs.md`; a second run formatted none.
- **C20.** In `docs/`: `pnpm install --frozen-lockfile` (exit 0),
  `pnpm run build` (37 pages, exit 0), `pnpm run check-links` ("Checked local
  links and fragments in 37 HTML pages.", exit 0).
- **C21.** `.venv/bin/prek run markdownlint-cli2 --all-files`, after this record
  was saved: result under **Resume and Conclusion**.
- **C22.** On the 43 added lines of `git diff -U0 -- README.md docs`:
  `grep -E "step [0-9]|AC-[0-9]|DEV-[0-9]|F-00|KGForEdGlobal|2026-|STANDARDS|\bcycle\b"`,
  `grep -wiE "exactly|simply|just|ever|basically|actually|really|wins?|trips?"`
  and `grep -E ";|: [a-z]"`: no hit. `grep -rn` over the README, guides, start
  pages and FAQ for "stored text", "every setting at", "default value", "still
  writes", "decision at each" and "false whenever": only the edited sentences
  and unrelated uses of "stored text" (the PDF's text layer).
- **C23.** `node .standards/bin/check.mjs`: result under **Resume and
  Conclusion**.

### Checks for the eleventh rework (2026-12-02)

C12's markdownlint result was recorded before this record's last save, which
added the duplicate headings the final review's R14 found (L8). C21 replaces it.

All from the repository root on macOS arm64 at HEAD `9452a14` with the edits
above. `prek` and `pnpm` ran outside the sandbox, which blocks `~/.cache/prek`'s
lock.

- **C9.** Stand-in runs: scratch `<scratchpad>/stand_in_runs.py` (not in the
  repository) started `MockProviders` with the committed answers for
  `irs_form_1040a_1965_scan.pdf` and a placeholder key `[API_KEY]`, and ran
  `pydelity <pdf> --yes` five times into `$TMPDIR/doc11`, the fifth with
  `-t fr`. All exited 0. Run 4 printed "Assembly cost estimate: about $0.10, at
  most $4.83 (up to 6 requests …)" (was $0.31) and its summary reads "outline of
  2 headings, made; 36 plain versions made"; run 5 printed "Translation cost
  estimate: about $0.20, at most $4.64" (was $0.25) and its summary matches
  `command-line.md`. Estimate-only runs on copies with config files, base URL
  `http://127.0.0.1:9` and stdin `/dev/null` (exit 3, nothing sent): with
  verifiers, assembly "about $0.20, at most $10.43" (12 requests) and
  translation "about $0.44, at most $10.05"; with `plain_text` off, assembly
  "about $0.06, at most $2.51" (3 requests) and translation "about $0.17, at
  most $2.32". Survey ($0.24/$2.53), extraction ($0.27/$4.94), page breaks
  ($0.14/$2.49) and their verifier lines are unchanged. The guides quote these
  lines.
- **C10.**
  `ANTHROPIC_API_KEY="[API_KEY]" .venv/bin/pydelity tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf --pages 5 --yes --output-dir $TMPDIR/doc11-pages/new`
  (the PDF has 2 pages): exit 2, "pages: 5 goes past the last page;
  irs_form_1040a_1965_scan.pdf has 2 pages", folder not created. The same into
  an existing empty folder: exit 2, the folder still empty.
- **C11.** `uv run --locked python scripts/generate_reference_docs.py`, then the
  pinned Prettier through
  `.venv/bin/prek exec prettier-markdown -- node scripts/format_markdown.mjs`:
  against HEAD only `reference/assembly-checks.md` differs, 3 lines, the
  generator sentence. `page-json.md` and `document-json.md` hold
  `description_language`.
- **C12.** In `docs/`: `pnpm install --frozen-lockfile` (exit 0),
  `pnpm run build` (37 pages, exit 0), `pnpm run check-links` ("Checked local
  links and fragments in 37 HTML pages.", exit 0).
  `.venv/bin/prek run markdownlint-cli2 --all-files`: Passed.
- **C13.**
  `grep -rnE "step [0-9]|AC-[0-9]|DEV-[0-9]|KGForEdGlobal|2026-|STANDARDS|\bcycle\b"`
  over `README.md`, `faq.md`, `guides/` and `start/`: no hit. A filler and
  wording search over the added lines of `README.md` and `docs/` (`exactly`,
  `simply`, `ever`, `just`, `basically`, `actually`, `really`, "win over",
  "trip"): no hit. `.venv/bin/ruff check`, `ruff format --check` and `ty check`
  on `scripts/generate_reference_docs.py`: all pass.
- **C14.** `next_cycle_inputs.md` claims checked by inspection against the scope
  (`AC-098` to `AC-100`, non-goals), the design's decisions 21 and 22 and Risks,
  the final review's R9 and L6 to L7, `budget.py`'s constants and the real-run
  folders under `pydelity-output/real-0.5.0/`, whose page files hold figures on
  the slides (16), the Arabic (1) and Chinese (1) PDFs, the gazette (2) and the
  W-9 instructions (4), and none on the CAPS excerpt or the W-9 form.
- **C15.** `node .standards/bin/check.mjs`: passed after this record was saved.

### Checks for the first pass (2026-12-01)

All from the repository root on macOS arm64 at HEAD `d6f88d4` with the edits
above, on 2026-12-01. `prek` and `pnpm` ran outside the sandbox, which blocks
`~/.cache/prek`'s lock.

- **C1.** `.venv/bin/python scripts/generate_reference_docs.py` ("Wrote 16
  reference pages"), then the pinned Prettier through
  `.venv/bin/prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  (as `just lint` runs them): `git diff --stat docs/src/content/docs/reference/`
  shows only `configuration.md`, 2 lines, the `pages` docstring change. So the
  reference pages match the code.
- **C2.** Stand-in runs: scratch script `<scratchpad>/stand_in_runs.py` (not in
  the repository) started `tests/fixtures/mock_providers.MockProviders` with the
  committed answers for `irs_form_1040a_1965_scan.pdf` and ran
  `.venv/bin/pydelity <pdf> --yes --output-dir $TMPDIR/standin-out` five times,
  the last two with `-t fr`, at `d6f88d4`. All exited 0. Runs 1 to 3 paused
  after the survey, page extraction and page-break verification; run 4 printed
  "Assembly cost estimate: about $0.31, at most $4.83 (up to 6 requests to
  anthropic:claude-opus-5-5)", ran assembly and paused before translation; run 5
  printed "Translation cost estimate: about $0.25, at most $4.64 (up to 6
  requests to anthropic:claude-opus-5-5)" and completed. Estimate runs on copies
  of that folder with a placeholder key, base URL `http://127.0.0.1:9` and stdin
  `/dev/null` (exit 3, nothing sent) printed the quoted lines with verifiers
  ("about $0.68, at most $10.43" and "about $0.55, at most $10.05", 12 requests
  each) and with `--no-plain-text` ("about $0.23, at most $2.51" and "about
  $0.17, at most $2.32", 3 requests each). Costs in these runs are the
  stand-in's token counts, not real spend; the estimate lines are pydelity's own
  and do not depend on the provider.
- **C3.** `.venv/bin/prek run markdownlint-cli2 --all-files`: Passed. The format
  run in C1 reported "STANDARDS check passed." and left two records not owned
  here unformatted (implementation review, verification), as before this record.
- **C4.** In `docs/`: `pnpm install --frozen-lockfile`, `pnpm run build` (37
  pages, exit 0), `pnpm run check-links` ("Checked local links and fragments in
  37 HTML pages.", exit 0). `dist/guides/assembly/` and
  `dist/guides/translation/` exist.
- **C5.**
  `grep -rn -E "step [0-9]|steps [0-9]|AC-[0-9]|DEV-[0-9]|KGForEdGlobal|2026-|STANDARDS|\bcycle\b"`
  over `README.md` and `docs/src/content/docs` (generated pages aside): no hit.
  `grep -wE "exactly|simply|just|ever"` over the two new guides and the README:
  no hit.
- **C6.** Scratch `$TMPDIR/check_examples.py` (not in the repository) loaded
  C2's folder with `pydelity.load` and read the attribute paths the examples use
  (`unit.id`, `kind`, `role`, `pages`, `section_path_text`, `text.text`,
  `text.plain`, `text.translation`, `text.translation_plain`, `entries`,
  `outline.nodes`, `node.unit`, `node.parent`, `translation.language`,
  `table.rows`, `furniture`, `issues`, `record.status`, `record.cost.run_usd`,
  `record.review`): all resolve, translation `fr`. The folder has no list or
  figure unit, so `entry.id`, `entry.text` and `figure.crop` were checked in
  `assembling/schemas.py` instead.
- **C7.** `next_cycle_inputs.md` claims checked by inspection: the scope's
  decisions and dates, the design's Risks, the implementation review's
  limitations, `review.py`'s step and issue names, the agents in `cost.jsonl`,
  `costs/schemas.py` (`target` required), `assembling/schemas.py` (unit and
  entry IDs), `config/schemas.py` (`concurrent_requests`), the stand-in's
  routes, `src/pydelity/translating/` and `assembling/`, the Node pin and the
  `0.4.0` manifest.
- **C8.** `.venv/bin/ruff check`, `ruff format --check` and `ty check` on
  `src/pydelity/config/schemas.py`: all pass.

Not run: the docs site's deployment and the release, which follow sign-off and
merge.

## Discrepancies, Dependencies, and Remaining Work

No discrepancy is open, and none blocks the documentation. The final review's
earlier finding was corrected in the pages it names (final-review correction
above).

Non-blocking notes for the final review:

- Thirteenth rework: the error for used-up output tokens still advises raising
  `advanced.assembly.max_output_tokens`, which cannot help at the default
  model's maximum. The design records this as a risk and keeps the error, which
  is Developer's. `models-and-providers.md` says when the advice helps and
  points to lowering `effort`.
- Thirteenth rework: the guides state the provider-side facts the design rests
  on (the default model's 128,000 maximum, the time Anthropic's SDK expects such
  an answer to take) as the design and the reviews read them. The live provider
  page was not fetched (the implementation review's limitation), and whether a
  real answer that long finishes in time rests on the user's run for `AC-117`.
- Split-row label rerun: no page other than `assembly.md` and
  `next_cycle_inputs.md` states what DEV-021 changed. `page-breaks.md` and
  `outputs.md` describe continuing cells in verdicts, which DEV-021 leaves as
  they were. The design's context still gives the Afrikaans pictures as "19 to
  145 points on their shorter side" (the final review's L13, not material). The
  design is Architect's, so this pass corrected only `next_cycle_inputs.md`
  (C34).
- Split-row label rerun: `assembly.md`'s earlier sentence that a continuing
  cell's text "joins as the verdict says" does not hold for one that stands on
  no cell, whose later text joins by the slot's separator, as before DEV-021.
  The new paragraph gives that case where it arises, after a split row whose
  verdict leaves out the reprinted label.
- Twelfth rework: this pass edited the prose literal for `verdicts_differ` in
  `scripts/generate_reference_docs.py` (no logic change) and regenerated
  `reference/page-break-checks.md` from it, rather than editing the generated
  page (C26). The FAQ, `README.md`, start pages other than
  `start/first-survey.md`, and the guides not listed under the twelfth rework
  make no claim the rework changed, so they are unchanged.
- Twelfth rework: the limits that the implementation review and the final
  review's R22 to R25 found in the spanning-cell checks, placed figures and
  `images_dropped` are recorded in `next_cycle_inputs.md`'s Risks. The guides
  carry only what a user needs: the rows-only spanning-cell check with its
  example, and `images_dropped`'s gaps.
- Final-review correction: the exit-code table's row for `1` lists the run's own
  failures and still does not name an output folder that can't be created. The
  paragraph under the table now gives that case and its exit code. The final
  review's L11 items outside the finding are unchanged.
- Boundary (eleventh rework pass): that pass edited the prose literal in
  `scripts/generate_reference_docs.py` (no logic change) and regenerated
  `reference/assembly-checks.md` from it, rather than editing the generated page
  (C11, C13).
- Translation's estimate also changed in this rework ($0.25 to $0.20 on the
  stand-in), because it shares `TYPICAL_PLAIN_OUTPUT_TOKENS` with assembly,
  though the scope leaves a closer translation estimate out. The implementation
  review read and accepted it. The docs quote the current output, and
  `next_cycle_inputs.md` says the plain-version size is shared.
- The scope's assumptions give 32 breaks and say no page file made before is
  reused; the design gives 29 breaks and reuses page files without figures, as
  the code does. `next_cycle_inputs.md` follows the design and the code.
- The final review's R9 result on the CAPS excerpt's verifier run (page 2's
  header row kept as a body row) is left out of `next_cycle_inputs.md`, since
  the user decided on 2026-12-01 to record it neither as an issue nor as a
  limitation.
- From the earlier pass, owned by Developer: a run stopped at the cost question
  before assembly records `"outputs": ["assembly/", "document.json"]` on the
  stopped assembly step in `run.json`, and the summary names `document.json`,
  though neither was written. The docs make no claim it contradicts, and
  `next_cycle_inputs.md` records it.

Dependencies: `AC-075`, `AC-076` and `AC-077` were accepted at the final review
(its G-1). `AC-111` and `AC-117` are the user's: CAPS Grade 3 run through
assembly on `e8b7859` or later with the default settings, and the acceptance of
its PDF pages 28–35 and 89–90, are read at the final review (its G-2). Their
result goes into `next_cycle_inputs.md` in the next cycle, which its "Loose
ends" asks for.

## Resume and Conclusion

- Thirteenth rework pass, 2026-12-03, the last rerun state of recovery frame 2
  (`Owner: SCOPING`, the thirteenth user rework, `From` and
  `ResumeAt: REVIEWING_FINAL`, `RerunThrough: DOCUMENTING`), with frame 1 under
  it. Done: `AC-116` and `AC-074` with saved changes, `AC-115`'s user-facing
  effects, the estimate lines for `AC-072`, the rechecks of `AC-068`, `AC-070`,
  `AC-071`, `AC-073`, `AC-101`, `AC-102` and `AC-110`, and checks C38 to C43.
  C42: markdownlint passed after this record was saved. C43: `check.mjs` passed.
  Every input identity under **Assessed Inputs and Boundary** matched at
  completion (HEAD `e8b7859`, only the seven outputs and this record changed).
- Rerun boundary: this is frame 2's `RerunThrough`, so with the full gate
  passed, frame 2 is popped and the workflow resumes at `REVIEWING_FINAL` with
  handoff `RESUME`. The final review reads these pages again and the user's CAPS
  Grade 3 run for `AC-111` and `AC-117`. Frame 1 stays, with the final review as
  its last rerun state, and resumes `SYNCHRONIZING` when the final review
  passes.
- Status `COMPLETE`. Blocking question: `NONE`.

- Split-row label rerun pass, 2026-12-03, the last rerun state of recovery frame
  2 (`Owner: ARCHITECTING`, `From` and `ResumeAt: REVIEWING_FINAL`,
  `RerunThrough: DOCUMENTING`), with frame 1 under it. Done: `AC-110` and
  `AC-074` with saved changes, the estimate lines for `AC-072`, the rechecks of
  `AC-068`, `AC-070`, `AC-071`, `AC-073`, `AC-101` and `AC-102`, and checks C31
  to C37. C36: markdownlint passed after this record was saved. C37: `check.mjs`
  passed. Every input identity under **Assessed Inputs and Boundary** matched at
  completion (HEAD `2b0d2c9`, only the two outputs and this record changed).
- Rerun boundary: this is frame 2's `RerunThrough`, so with the full gate
  passed, frame 2 is popped and the workflow resumes at `REVIEWING_FINAL` with
  handoff `RESUME`. The final review reassesses its finding and reads these
  pages again. Frame 1 stays, with the final review as its last rerun state, and
  resumes `SYNCHRONIZING` when the final review passes.
- Status `COMPLETE`. Blocking question: `NONE`.

- Twelfth rework pass, reopened 2026-12-02 for the twelfth user rework, as a
  rerun state of recovery frame 1 (`Owner: SCOPING`, `From` and
  `ResumeAt: SYNCHRONIZING`, `RerunThrough: REVIEWING_FINAL`). Done: `AC-110`,
  `AC-074` and `AC-072` with saved changes, the rechecks of `AC-068`, `AC-070`,
  `AC-071`, `AC-073`, `AC-101` and `AC-102`, and checks C24 to C30. C28:
  markdownlint passed after this record was saved. C30: `check.mjs` passed.
  After the handoff to `REVIEWING_FINAL`, it reports only that the `COMPLETE`
  final review does not account for the new ACs, which the final review's
  reopening addresses. Every input identity under **Assessed Inputs and
  Boundary** matched at completion (HEAD `9c1574c`, only the outputs above
  changed).
- Rerun plan: frame 1's owner (Scoper) planned the rerun through
  `REVIEWING_FINAL`. The next state is the final review, which reads these pages
  and `next_cycle_inputs.md` again; frame 1 stays on the stack until the final
  review passes at its boundary and resumes `SYNCHRONIZING`.
- Status `COMPLETE`. Blocking question: `NONE`.
- Reopened 2026-12-02 for
  `.standards/docs/reviews/step-4-assembly-writes-document-json-20261130T194057Z-b7199cc4/final-deliverable.md#F-001`,
  routed with recovery frame 1 (`From` and `ResumeAt` `REVIEWING_FINAL`,
  `RerunThrough: NONE`, owner Documenter). Done: (a) to (e) corrected in
  `verifiers.md`, `outputs.md`, `costs.md`, `README.md`, `configuration.md` and
  `command-line.md`, the record's duplicate headings (L8), and checks C16 to
  C23. C21: `prek run markdownlint-cli2 --all-files` passed. C23: `check.mjs`
  passed. Every input identity under **Assessed Inputs and Boundary** matched at
  completion.
- Rerun plan: the correction changes only those pages. The final review is the
  interrupted state and rechecks the finding on resume. No synchronization
  record exists yet, so no other produced work depends on the changed pages, and
  no rerun is needed. Frame 1 is popped and the workflow resumes at
  `REVIEWING_FINAL` with handoff `RESUME`.
- Status then `COMPLETE`. Blocking question: `NONE`.
- Eleventh rework pass, reopened 2026-12-02 for the eleventh user rework, as the
  last rerun state of recovery frame 1 (`RerunThrough: DOCUMENTING`,
  `ResumeAt: REVIEWING_FINAL`). Done: `AC-101` (all twelve L4 statements),
  `AC-102`'s guides, the estimate lines quoted in the docs, and
  `next_cycle_inputs.md` for the rework and the 2026-12-01 real runs, with
  checks C9 to C15. Every input identity under **Assessed Inputs and Boundary**
  matched at completion.
- Earlier pass (2026-12-01), done: every Documenter AC (`AC-068`, `AC-070` to
  `AC-074`) had saved changes and checks C1 to C8; this pass rechecked them.
- Boundary note (earlier pass): an unpinned Prettier run touched `AGENTS.md`,
  `CLAUDE.md`, `artifacts/design_brief.md` and `next_cycle_inputs.md` early on;
  all four were restored with `git checkout --` before any edit to them, and
  only the pinned run was used afterward.
- That pass ended `COMPLETE` at the rerun boundary of the earlier frame 1, which
  was popped for a resume at the final review.
