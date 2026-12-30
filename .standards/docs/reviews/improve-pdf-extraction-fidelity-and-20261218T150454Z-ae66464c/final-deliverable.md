<!-- STANDARDS
Artifact: REVIEW
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c`
`ReviewKind`: `FINAL_DELIVERABLE` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

### Resumed final review at `455d0c2`

- `STANDARD`, `FULL_DELIVERABLE`. Documenter returned after the rerun for
  F-003 and F-004, including [F-045](implementation.md#F-045). Both frames
  have closed. No obligations, pending decisions or user question. Entry
  `.standards/STATE.md` SHA-256 prefix `5eb2b42dbd498133`, incoming final
  report `0e866d1e3c501140`. No authoring history visible here. Hidden
  sessions and author models cannot be verified. A different model of equal
  or higher capability is advisable when known. Project references loaded
  — `NONE`. Selected style `tony`.
- The return describes uncommitted changes. Inspection found a clean index
  and working tree on `tz6/evals`, no untracked files or deletions. Compare
  `94d29ff` with `455d0c2e47fadc6017196a9df6a4a0665437e20f`. The cycle
  baseline is still `66d4bf6`. The contract, context, backlog, issue reports,
  scripts, site configuration and dependency files match the identities
  below. For the same cycle paths, the development plan now hashes to
  `0d0c0ef45f665a14`, verification to `984e1bc7ac4a7e47`, implementation
  review to `0d97fa987bf480e2` and documentation record to `3264898880740f90`.
  Current Git trees are `bc594b09` for src, `1b3ccd82` for tests and
  `6d68ef25` for docs. Only the `apropose_schema` docstring changed in src
  after `4e66536`.
- I checked both original risks, page selection, guide quotations and the
  generated reference. All 30 paths and hashes in Documenter's **Saved
  outcome** match. Since `42996ec` the only other changes under `src` are
  in the four message paths named in F-003 and F-004. I compared the test
  changes separately. The earlier input records below describe those passes.

### Return from Documenter at `94d29ff`

- The `RESUME` handoff brings AC-035 back to final review. No active recovery
  frame, outstanding obligation, pending decision or change in scope. The entry
  state hashes to `02e04e8877049637`. The incoming report at `9fc92f1` hashes to
  `07f251c73709ca7f`. This session shows no authoring history. Hidden sessions
  and author model choices remain unverifiable. Same selected style and no
  project references.
- The correction was committed before inspection as
  `94d29ffbdee6535652723780e45314597f033497`. Clean index and working tree,
  including untracked paths. Since `cc96898` only 13 site pages, coordination,
  the review and the documentation record changed. All 30 project paths since
  `42996ec` match the revised record (`9f25ebffedf4e46a`), including their
  hashes. The new docs tree is `b51f1153`. The implementation, tests,
  dependencies and earlier technical records still match the identities below.
- Rechecked the original refusals on each side of schema publication, repeated
  charges and the settings that control them. Checked mixed results after an
  interrupted refresh and the separate stop message in
  [DOC-002](../../documentation/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#DOC-002).
  The checks below cover all criteria and the rebuilt site.

### First assessment at `cc96898`

- `STANDARD`, `FULL_DELIVERABLE`, `REVIEWING_FINAL`. The request in
  `.standards/STATE.md` (entry SHA-256 prefix `79b343f3333e6d89`) sets the
  major-only bar. No recovery, obligations or blocking question at entry. The
  scope has AC-001 through AC-035 and no retired IDs.
- On `tz6/evals`, the behavior baseline is
  `42996ecf6fb97f0810de965f9e0f7d6f672c8a7b`. `10f10ac` adds only the
  implementation review update and handoff. The incoming handoff describes
  uncommitted work. At inspection the index and working tree were clean, with no
  untracked files or deletions. `cc968986df1c7bc4e0e2b67da5fd6e98518538f9`
  contains the saved changes. The 30 project paths and all 30 SHA-256 prefixes
  match **Saved outcome** in
  [Documenter's record](../../documentation/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md)
  (`a2e2824ab7f2456d`). This review uses those exact files.
- Under `.standards/docs/` use the cycle ID above for `scope/<cycle>.md`
  (`3b46a2b06efc5746`), `specs/<cycle>.md` (`aa5ba83f3892c6d4`),
  `development/<cycle>.md` (`e306b016bd4493b3`), `verification/<cycle>.md`
  (`ffa13973077cff6e`) and [implementation review](implementation.md)
  (`b643dbb3fde4fa44`). `.standards/CONTEXT.md` (`3ca8d32462a98cf7`) describes
  the original `66d4bf6` baseline. The scope and later design govern changes
  since then.
- Git trees for `src` changed from `6074585a` to `5f22f2c8`. The saved `docs`
  tree is `7491997a`. Tests and scripts remain `10dd30ed` and `830af1e5`.
  SHA-256 prefixes for `pyproject.toml`, `uv.lock` and `docs/pnpm-lock.yaml` are
  `b1e10d4510b12dbf`, `deeeb0fdfe09fab4` and `d0705fe448fac921`. CI, task
  recipes and site configuration are unchanged.
- Reviewed `graveyard/decisions_and_backlog.md` (`3ad365ffa85105a0`),
  `artifacts/issues_to_fix.md` (`33af226c65e87237`),
  `artifacts/issues_validation.md` (`2a5630af3517b70b`) and
  `artifacts/post_testing_refactors.md` (`2064b9490eb38745`). The private
  comparison and variance summaries named in the documentation record match
  `dcbaa86db67e0b88` and `78805de94cf0d7ff`. I used only non-disclosing
  evidence. I left recovered runs closed and did not regenerate concealed
  material. Postponed work and changes during a call remain outside this review.
- Project references loaded — `NONE`. The selected style is `tony`. No authoring
  history is visible in this conversation. I cannot certify hidden history or
  compare author models. A different model of equal or higher capability is
  advisable when known. I used persisted evidence.

## Contract and Evidence Assessment

**Passed at `455d0c2`.** All 35 acceptance conditions have sufficient
evidence within the limits below. No material defect or evidence gap remains.
The program and guides now agree on how to reuse paid work after a stop
and when an edited schema can be replaced. Both decisions depend on the
effective settings, including settings retained in a file.

### Applicability at `455d0c2`

- I matched the nine traces and alternatives in the Auditor context and
  design to current scope, plan, verification, reviews and documentation.
  The 95 steps are done under the approved revisions, including the
  DEV-016 exception and the latest DEV-018 and DEV-025 corrections.
  The approved rerun order in the plan at lines 140–159 puts DEV-070
  before DEV-002 and DEV-079 before DEV-005. I used that order when
  checking dependencies. The 77 primary assignments and I-12 still match
  all 18 verification batches. Earlier exclusions and controls stand.
- Tester's `REVERIFY` is complete for purpose `FULL`, target `NONE`.
  I reproduced the SHA-256 prefixes of `git diff 47be500 bd4bad7 -- src`
  (`44016f359b11930d`) and `git diff 5500f10 -- tests`
  (`edbce8aea301e73c`). The first isolates the last page selection
  correction. The second includes the new CLI and Python checks. I checked
  their assertions against the recorded 144 restart and schema probes
  on `c869c91` and 18 page selection probes on `bd4bad7`. On their earlier
  controls 69 and 15 respectively failed on message text. The new warnings
  leave consent, dispatch, file selection and publication rules intact.
- I rechecked the [implementation report](implementation.md) through
  [F-045](implementation.md#F-045). All 45 resolutions hold. The earlier
  transport, pricing, strict failure, reuse and publication evidence still
  applies to those decisions. Since `4e66536` the API docstring change has
  no effect on calls or generated response schemas. The evidence for
  permission and historical live comparisons has narrower limits below.
- On Python 3.14.10 Tester's empty-environment subprocess lost the path to
  the wheel. The four package tests passed once the wheel was available
  inside that environment. I checked the subprocess setup against the test
  and the subsequent full runs on both versions in the implementation
  review. This resolves the one failure among 718 in that Tester run.
- For AC-035 I matched Documenter's W and S checks to the walkthrough and
  disclosure rules, R1–R8 to the refresh cases, and M1–M12 to the changed
  instructions and reference. M1 supersedes the old R7 text. The guides
  cover both selected and current pages, a selection spanning all pages,
  and moving a file aside after a partial refresh (O-17). The independent
  [return checks](#return-checks-at-455d0c2) below supersede the earlier
  conclusions on the program messages. The historical findings retain the
  failure examples and their resolutions.

### Earlier assessment through `94d29ff`

- All 95 active Developer steps are DONE. Earlier suspended assignments are
  history. Each of the 77 open catalogue entries has one primary assignment. The
  18 batches in **Acceptance Evidence** cover those 77 and the I-12 control. The
  repeated mention of I-60 describes Q-1. I-11 and I-51 remain duplicates. I-06,
  I-24, I-46, I-49, I-50 and I-54 retain the dispositions after **Primary
  assignments**.
- Tester completed FULL reverification. The source at `62a1478` and the
  additional projection regression test match `42996ec`. Developer self-checks
  explain the design. For outcomes I used Tester's **Acceptance Evidence**,
  **Execution Evidence**, corrective batches, both maintenance passes and
  **Final prompt pass**, then checked the changed paths and the assertions
  independently.
- The [implementation report](implementation.md) has 44 resolved findings,
  [F-001](implementation.md#F-001) through [F-044](implementation.md#F-044). The
  changes leave request construction, local validation, pricing, permission
  checks, storage and tests intact. The diagnostic comparisons below include
  generated schema descriptions because docstrings can affect what Pydantic
  sends. No changed behavior undermines the resolutions. In particular the
  spending and publication failures below arise from following instructions that
  conflict with intended refresh behavior.
- On return I matched all 35 scope conditions with the design, step assignments,
  full verification, both reviews and the documentation record. I rechecked the
  approved revisions, the two source and test diffs recorded by Tester
  (`6901102c441f591a`, `8e97e1b9add26c96`), 95 step dispositions, 44
  implementation resolutions and the 77 primary catalogue assignments plus I-12.
  The 18 batches still match. I checked the earlier approval and comparison
  record at `24617c7` for AC-034. The nine traces and alternatives still fit the
  Auditor baseline. No project reference supplied evidence.
- `git diff cc96898 -- docs` confines this correction to explanations of reuse,
  costs, interruption and edits. The contract, code, tests, fixture inputs,
  lock, site tooling and recorded execution assumptions are unchanged. The
  earlier 715-test result and the other unchanged evidence in this table still
  support the specific behaviors they exercised. I supersede the previous
  assessment of the corrected instructions, including the claim that only the
  guides need work. `git grep` at `66d4bf6` confirms that the program messages
  predate this change. They directly contradict the safe restart and edit
  guidance required in this deliverable. These findings concern what the
  operator is told to do. Intentional refresh should keep its present behavior.

### Current criteria

Read each row against the scope and the design's **Technical Acceptance
Criteria** and **Offline cases for saved answers**. Batch numbers refer to
Tester. Guide names refer to `docs/src/content/docs/guides/`. The implementation
dispositions include the stated limits.

| Obligation                   | Evidence examined                                                                                                      | Disposition                                                                                                                                                                                                          |
| ---------------------------- | ---------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AC-001                       | Context, nine issue traces, design **From source to request**, private comparisons                                     | Supported. The traces distinguish missing model inputs, variable readings and repeatable losses through verification and publication.                                                                                |
| AC-002                       | Design **Alternatives**, risks, approved changes and dependency order                                                  | Supported. Disclosure, token and cache costs and regression tradeoffs are addressed without an unexplained Postponed dependency.                                                                                     |
| AC-003                       | CLI, config and API precedence, batch 4, denial and load controls                                                      | Supported. The PDF digest binds permission. A direct refusal wins. Spending permission grants no recovery.                                                                                                           |
| AC-004                       | Log and HTML notice, CLI tests, first survey                                                                           | Supported. The default notice covers intentional concealment without implying detection.                                                                                                                             |
| AC-005                       | Visibility, saved selection and batches 1, 3, 4 and 14                                                                 | Supported. Covered states stay out of hints and downstream reuse. Cross-PDF reuse and disclosure through logging are checked. Whole-PDF exposure remains separate.                                                   |
| AC-006                       | Earlier authorized index 0 evidence, paired recipient assertions                                                       | Supported within that grant. Both requests had the clean and supplemental views for all six numbers and email, with accepted readings traceable downstream.                                                          |
| AC-007                       | Six retained replay cases and rendering selection                                                                      | Supported within those fixtures. Placement, orientation, annotations, bounds and inseparable evidence retain their checks.                                                                                           |
| AC-008                       | Overlay and extraction tests, earlier indexes 2 and 7, verifiers guide                                                 | Supported. The second reader can compare placed references against a clean upright view.                                                                                                                             |
| AC-009                       | Overlay geometry, batch 15 and image estimates                                                                         | Supported. Rotation, overlaps, invalid references and absence of the extra view when disabled are covered.                                                                                                           |
| AC-010                       | Reading tests and batches 7–8                                                                                          | Supported. Cross-cell reading order coexists with separate answers, spans, blanks and option marks.                                                                                                                  |
| AC-011                       | Assembly and projection, index 1 and row 12 evidence                                                                   | Supported. One quote uses both source ranges, excludes the option and preserves both states.                                                                                                                         |
| AC-012                       | Shared proposal, mapping, projection and review input, index 59                                                        | Supported. The five cells retain 2, 3, 3, 2 and 2 separately cited figures.                                                                                                                                          |
| AC-013                       | Batches 7 and 15, assembly and projection guides                                                                       | Supported. Join, span and window boundaries preserve visible endpoints and distinguish exclusions from missing links.                                                                                                |
| AC-014                       | Outline evidence at indexes 55–56, assembly and schema guides                                                          | Supported. The continuation heading retains its omission reason and title use without forcing a section.                                                                                                             |
| AC-015                       | Local ancestry, windows and reload, batch 15                                                                           | Supported. The outer holder stays distinct from the path through the child heading. Parent and fill stay local.                                                                                                      |
| AC-016                       | Field requests, signatures at index 6, batch 14 and DEV-092                                                            | Supported within O-14. All five types can reach both request families and reviews. Blank signatures and units can survive.                                                                                           |
| AC-017                       | Schema selection, batches 10 and 17, merge and order tests                                                             | Supported. Edits, supplied inputs, printed evidence, key paths, repeated records, distinct numbers and ordering retain their checks. See F-002 and F-004 for guidance.                                               |
| AC-018                       | Mark and state evidence, three rows, conflict controls and DEV-016                                                     | Supported. The 17 states have specific support. A surviving boolean cannot take the loser's mark. A citation alone does not prove accuracy.                                                                          |
| AC-019                       | Picture removal and field cases, batches 9 and 18                                                                      | Supported. The 60 description-only figures can count independently. Missing links, unsupported states and true blanks have distinct outcomes.                                                                        |
| AC-020                       | Partial ranges, numeric citations, mixed marks, row and table controls                                                 | Supported within O-4 and O-16. Broad context cannot discharge specific unquoted content. Conflict, placement and exclusion are separate.                                                                             |
| AC-021                       | Coverage pair, inspection, issues, HTML and 30 conflict cases                                                          | Supported. Removed support is visible in the results. Coverage does not request a retry.                                                                                                                             |
| AC-022                       | Project requirements, lock and Tester offline lock check                                                               | Supported. The dependency floors of 2.82.0 for pydantic-ai-slim and 0.4.0 for genai-prices are met.                                                                                                                  |
| AC-023                       | Seven steps on three stand-ins, overrides, reviews and 3,983 captured requests across 437 tests                        | Supported offline. Astra, PDF and text choices, fallback, caching, streaming and free-form output are covered. Tester found only the intended instruction changes.                                                   |
| AC-024                       | Pricing and budget tests, estimates and ledger                                                                         | Supported. Requested and returned models, cache components, context tiers, rounding and price source agree on priced Astra requests.                                                                                 |
| AC-025                       | Batches 5 and 12, accounting, CLI, report and interrupted writes                                                       | Supported. Retry and partial charges, explicit zero, unknown cost, missing rows and simultaneous completions retain separate checks.                                                                                 |
| AC-026                       | Tester independent calculation and both pricing paths                                                                  | Supported under the recorded tier and retention assumptions. All 14 private usage rows agree by request and step, USD 2.189201 total.                                                                                |
| AC-027                       | Budget and context window tests, DEV-083, [F-044](implementation.md#F-044)                                             | Supported within O-11. Plans bind jobs and prices. Estimates include conditional growth, images, reviews, retries and prior spend. Consent and reservations precede dispatch. See F-003 on the message after a stop. |
| AC-028                       | Batches 3, 5, 12 and 13, 470 reuse cases, 239 interrupted runs, failure check below                                    | Supported within O-9 and O-12. Copies, restored hashes, edits, stale proofs and permissions are rechecked between runs. See F-003 and F-004 on the instructions for deliberate refresh.                              |
| AC-029                       | Verification and correction paths, batch 6, DEV-095 and T-6                                                            | Supported. Hints are advisory. A strict failure, repeated choice and unusable reply differ. A failed correction preserves a usable original.                                                                         |
| AC-030                       | Batches 7, 8, 11 and 16, variant and citation checks                                                                   | Supported within Q-1. Roles, titles, heading order, caption targets, styles, fills and whole-text variants remain traceable.                                                                                         |
| AC-031                       | PDF-only entry, versions, prompts, public shapes, syntax comparison                                                    | Supported. No new alias, migration, version change or document, language, direction or provider rule.                                                                                                                |
| AC-032                       | Four documents with verification off and on, earlier usage and cache comparison                                        | Supported offline. The revised wording kept request counts and added at most USD 0.0088 per document in these forecasts. Private run variance does not establish a deterministic loss.                               |
| AC-033                       | Tester and implementation review, macOS 3.13.9 and 3.14.10, lock, lint, typing, wheel, CLI and both Python APIs        | Supported within G-3. Implementation Reviewer passed all 718 selected tests on both versions. Tester passed 124 doctests with one skip on each. See the package check above.                                         |
| AC-034                       | Verification at `24617c7`, Q1 through Q5, five authorized Opus 5.5 runs in three folders                               | Supported for the approved comparisons. Pages, verifier choices, remaining errors and spend are traceable. The runs do not establish accuracy for later prompts.                                                     |
| AC-035 install and access    | README, start pages, CLI, Python, configuration, example pair, notebook, wheel smoke evidence and Documenter W         | Supported. Clean setup, keys, ordinary pauses, scripts and both Python interfaces match the examples.                                                                                                                |
| AC-035 disclosure            | Page extraction lines 689 onward, models, configuration, CLI, Python, FAQ, notices and Documenter S                    | Supported. Default off, digest, direct denial, original upload, later recipients, saved data and separate folders are covered.                                                                                       |
| AC-035 fidelity and coverage | Outputs, assembly, verifiers, projection lines 226–354, coverage reference and walkthrough                             | Supported. Readers can check positions, states, partial quotes, gaps, exclusions and disagreements against the PDF. Model and measurement limits are explicit.                                                       |
| AC-035 cost and reuse        | Costs, models, reruns, verifiers and output references                                                                 | Supported for ordinary runs. Conditional counts, caching, prices, incomplete charges, ranges, changed instructions and stale files are explained.                                                                    |
| AC-035 interrupted refresh   | Guides, CLI, YAML, Python, refusal and pause, missing pages, R1–R8 and M1–M2, M9                                       | Supported. The warnings explain repeat charges and automatic approval. Turning overwrite off and clearing page selection allowed reuse and completion. F-001 and F-003 resolved.                                     |
| AC-035 schema edits          | Rejection, backup, ordinary retry, full and partial refresh, supplied copy and publication, M3–M8 and M10–M12          | Supported within the missing index limit below. Both errors warn before replacement. Selection, publication and file retention match the guides and Python reference. F-002 and F-004 resolved.                      |
| AC-035 reference and checks  | O-10, generator, API docstring, examples, formatting and site                                                          | Supported within the generator limit below. All 21 reference pages regenerated identically, including the page and Python references. The 44-page site and local links passed.                                       |

### Checks spanning several criteria

- **AC-003, AC-005, AC-017, AC-023, AC-028.** Compared the design's between-call
  cases with `pipeline/current.py`, the CLI and API tests, and the schema tests.
  The candidate must match the PDF, permission, supplied or edited schema and
  fingerprints before reuse. Neutral facts and survey can be shared. The child
  needs a digest for inspection. Moving the trusted folder or restoring
  identical bytes alone requires no new request. A missing binding cannot
  authorize an implicit edit.
- **AC-023, AC-025, AC-027, AC-028.** The first maintenance pass and survey
  correction cover job prices, concurrent reservations and split ranges. The
  second covers shared prompt construction, readers, review attribution and
  discovery. Checked the saved-answer controls for changed estimates, decline,
  interrupted writes, missing indexes, cleanup and restoration. Inputs are
  checked between calls. A job still passes spending checks before dispatch. A
  price change alone does not redo an answer. Completed writes and responses
  remain separately accountable.
- **AC-027, AC-028, AC-029.** The retained window, break, chain and wording
  controls distinguish a changed producer and review (two sends), a stale
  enabled review (one), and a disabled review (zero), assuming no other change.
  A new strict failure schedules one job for the affected unit under its retry
  limit. The saved exhausted failure does not cause another charge on an
  unchanged run. Invalid corrections can revert locally. Missing request or
  decoding proof cannot be inferred from a version number.
- **AC-018, AC-020, AC-021, AC-028 through AC-031.** Checked numeric, quoted and
  mixed-mark claims against `projecting/support.py`,
  `tests/pydelity/projecting/test_projection.py` and Tester controls. The `3,0`
  correction keeps the cited positions. Split, discarded and conflicting support
  stay separate. The additional four rows exercise the lost mark. Tester also
  checked 27,000 generated documents. The local support change can rebuild from
  retained answers without dispatch. A prompt change can require fresh work even
  with unchanged versions. Withheld pairs, reports, variants and inspection
  follow publication evidence, including interrupted writes.

## Checks and Results

### Return checks at `455d0c2`

On 2026-12-30 from the repository root, macOS, Python 3.13.9 in `.venv`.
The following are Reviewer diagnostics. The public 1965 scan ran in
temporary folders with dummy keys, loopback stand-ins, repository source
checks and both recovery functions blocked. Counts are attempts on the
stand-in's model route. They exclude file operations. Prices are simulated.
All completed commands exited 0, including assertions for expected CLI errors.

- Repeated [Offline regression suite](#offline-regression-suite) exactly.
  718 passed with 48 warnings in 157.81 seconds. The same ten recovery
  cases stayed out. Repeated [Failed refresh and controls](#failed-refresh-and-controls)
  through the first shell block. Same eight rows. Refusal of the proposal
  kept the edit. Refusal in projection came after replacement. A repeat
  refresh by flag or file cost USD 0.192 for eight requests. Ordinary
  resume cost USD 0.024 for one, then nothing.
- Repeated [Reference regeneration and site](#reference-regeneration-and-site).
  Regenerating and formatting reproduced all 21 pages. Prettier, the
  44-page build and all local links and fragments passed.
- Repeated both [source and example checks](#source-examples-and-generated-schema-comparison).
  In the first use `4e66536` in place of `42996ec`. Only the API docstring
  changed. The configuration pair and notebook agreed, and 40 Python,
  15 JSON and 29 YAML blocks parsed. In the second keep `42996ec` and
  insert `for name in sorted(files): importlib.import_module(name)`
  immediately before `out={}`. The earlier command assumed the schema
  imports alone loaded every changed module. Its assertion failed on
  the wider range. With explicit imports all 252 models matched apart
  from seven description changes. No answer or verdict changed.
- I checked the quotes in the guides against actual stderr. The stop
  reminder matched for a new folder, a finished one and no terminal.
  After a refusal in YAML with overwrite on, repeating with `--yes`
  took eight requests in each folder. Turning overwrite off took seven
  in the new folder and zero in the finished one. A normal repeat took
  zero in both. After a one-page refresh the warning in stderr,
  `run.json` and HTML said to clear the selection. Doing so with overwrite
  off finished in six requests. Refreshing the second page separately
  repeated the survey and left five requests for ordinary resume.
- The unknown-origin and invalid-keyword quotes matched. Broken JSON,
  an unsupported keyword and an unbound proposal all stopped with exit 2
  before any request. The copy warning came first. With pages selected,
  the cost and page instructions came before the replacement command.
  No schema value or keyword leaked into verbose CLI errors. With page
  1 alone, overwrite took two requests and kept the file. Moving it
  aside and resuming with overwrite off took zero for the completed
  folders or six for the new folder. Full refresh took eight and kept
  each external backup. Repair took a mapping and a projection, then zero.
- Python estimate, proposal and projection gave the same ordered advice.
  With the pause on, `apropose_schema` and `aproject` returned `None`
  after two requests for page 1. With `pages=None` they took seven and
  eight respectively. Supplying the copy kept both files. Omitting
  it replaced the edit. The source docstring and generated reference
  now distinguish these cases from the full run's survey pause.

#### Repeating the two message checks

Use the first [Failed refresh and controls](#failed-refresh-and-controls)
command twice. In each, replace everything from `key=next(...)` through
the closing quote with one block below. Keep the leading space.

````text
 import re
 docs=Path(pydelity.__file__).resolve().parents[2]/"docs/src/content/docs/guides"
 def quote(page,start):
  return next(t.strip() for t in re.findall(r"```text\n(.*?)```",(docs/page).read_text(),re.S) if t.startswith(start))
 stop=quote("reruns.md","With overwrite on")
 resume=stop.split(" The next run")[0]
 mock=server(**responses)
 def check(out,*flags,code=0,n,**kwargs):
  before=len(mock.requests)
  result=attempt(out,*flags,**kwargs)
  sent=[r.agent for r in mock.requests[before:] if r.route=="model"]
  assert result.exit_code==code and len(sent)==n
  if code==3:
   assert stop in result.stderr
  if code==0 and n in (7,0):
   assert "surveyor" not in sent and Path(out,"domain.json").exists()
  return result.stderr
 for old in (False,True):
  out="case"+str(old)
  if old: check(out,"--no-pause",n=8)
  c=Path("refresh.yaml")
  c.write_text("pause: false\nmax_cost: 4\noverwrite: true\n")
  flags=("-c",str(c))
  err=check(out,*flags,yes=False,inp="y\nn\n",n=2,code=3)
  assert "Review the estimate with overwrite off" in err and "--yes accepts the full plan" in err
  shutil.copytree(out,out+"again")
  check(out+"again",*flags,n=8)
  c.write_text(c.read_text().replace("true","false"))
  check(out,*flags,n=0 if old else 7)
  check(out,*flags,n=0)
 assert "Only pass --yes if" in check("none","-o",yes=False,n=0,code=3)
 assert resume in check("pause","-o",n=1)
 check("pause","--no-pause",n=7)
 c.write_text("overwrite: true\npages: \"1\"\npause: false\n")
 err=check("part","-c",str(c),n=2)
 assert resume in err and "Omit --pages" in err
 assert "Omit --pages" in Path("part/run.json").read_text()
 assert "Omit --pages" in Path("part/report.html").read_text()
 shutil.copytree("part","both")
 check("part","--no-pause",n=6)
 check("both","-c",str(c),"-p","2",n=2)
 assert not Path("both/domain.json").exists()
 check("both","--no-pause",n=5)
 assert Path("both/domain.json").exists()
 print("stop, pause, unknown terminal, selections and ordinary reuse passed")'
````

````text
 import re
 docs=Path(pydelity.__file__).resolve().parents[2]/"docs/src/content/docs/guides"
 def quote(page,start):
  return next(t.strip() for t in re.findall(r"```text\n(.*?)```",(docs/page).read_text(),re.S) if t.startswith(start))
 proposal=responses["proposal_answers"][0]
 responses["mapping_answers"]=[{k:v for k,v in proposal.items() if k!="domain_schema"}]
 mock=server(**responses)
 edit=quote("domain-schema.md","The domain schema in /path")
 unbound=quote("domain-schema.md","Cannot confirm")
 c=Path("pages.yaml")
 c.write_text("pages: \"1\"\n")
 def check(out,*args,code=0,n):
  start=len(mock.requests)
  result=attempt(out,"--no-pause",*args)
  sent=[r.agent for r in mock.requests[start:] if r.route=="model"]
  assert result.exit_code==code and len(sent)==n
  if n==0: assert len(mock.requests)==start
  return result.stderr
 check("base",n=8)
 name="schema_proposed.json"
 original=Path("base",name).read_bytes()
 valid=json.dumps(dict(json.loads(original),description="marker_only")).encode()
 invalid=json.dumps(dict(json.loads(valid),allOf=[{"type":"object"}])).encode()
 for d,content in [("edited",invalid),("broken",b"{"),("unbound",valid)]:
  if d=="unbound": Path(d).mkdir()
  else: shutil.copytree("base",d)
  p=Path(d,name)
  p.write_bytes(content)
  err=check(d,code=2,n=0)
  if d=="edited": assert edit.replace("/path/to/pydelity-output/document",str(p.absolute().parent)) in err
  if d=="unbound": assert unbound in err
  err=check(d,"-c",str(c),"-v",code=2,n=0)
  order=["Copy schema_proposed.json","even if a later step fails","requires all pages","can cost money","remove pages","pages=None","--overwrite --no-pause"]
  assert all(err.index(a)<err.index(b) for a,b in zip(order,order[1:]))
  assert "marker_only" not in err and "allOf" not in err
  assert p.read_bytes()==content
  backup=Path(d+".json")
  shutil.copyfile(p,backup)
  partial=d+"part"
  shutil.copytree(d,partial)
  check(partial,"-c",str(c),"-o",n=2)
  q=Path(partial,name)
  assert q.read_bytes()==content
  check(partial,code=2,n=0)
  q.rename(partial+".json")
  check(partial,n=6 if d=="unbound" else 0)
  check(d,"-o",n=8)
  assert p.read_bytes()==original and backup.read_bytes()==content
 shutil.copytree("base","missing")
 Path("missing/current.json").rename("detached.json")
 check("missing",code=2,n=0)
 assert "Cannot replace an unrecognized output" in check("missing","-o",code=1,n=0)
 assert Path("missing",name).read_bytes()==original
 shutil.copytree("base","fix")
 p=Path("fix",name)
 p.write_bytes(invalid)
 check("fix","--document-only",n=0)
 assert p.read_bytes()==invalid
 p.write_bytes(valid)
 check("fix","-c",str(c),n=2)
 assert p.read_bytes()==valid
 check("fix",n=0)
 check("fix","--schema","unbound.json","-o",n=8)
 assert p.read_bytes()==Path("unbound.json").read_bytes()==valid
 import asyncio
 from loguru import logger
 logger.disable("pydelity")
 p.write_bytes(invalid)
 for fn in (pydelity.estimate,pydelity.propose_schema,pydelity.aproject):
  seen=len(mock.requests)
  try:
   val=fn(pdf,config=c,output_dir="fix")
   if fn==pydelity.aproject: asyncio.run(val)
   raise AssertionError("expected rejection")
  except pydelity.ConfigError as ex:
   assert all(str(ex).index(a)<str(ex).index(b) for a,b in zip(order,order[1:]))
   assert len(mock.requests)==seen and p.read_bytes()==invalid
 p.write_bytes(valid)
 opts=dict(config=c,overwrite=True,pause=True,output_dir="fix")
 for fn in (pydelity.apropose_schema,pydelity.aproject):
  for extra in ({},{"pages":None,"schema":"unbound.json"},{"pages":None}):
   p.write_bytes(valid)
   seen=len(mock.requests)
   value=asyncio.run(fn(pdf,**opts,**extra))
   count=sum(r.route=="model" for r in mock.requests[seen:])
   print(fn.__name__,extra,value is None,count,p.read_bytes()==valid)
   assert (value is None)==(not extra)
   assert count==(2 if not extra else 7 if fn==pydelity.apropose_schema else 8)
   assert p.read_bytes()==(valid if not extra or "schema" in extra else original)
   assert Path("unbound.json").read_bytes()==valid
 print("schema and API checks passed")'
````

### Return checks at `94d29ff`

On 2026-12-30, repository root on macOS, Python 3.13.9 in `.venv`. The final
commands for these return checks exited 0. Individual runs inside the fixture
include expected failures. Used the public two-page 1965 scan, dummy
credentials, temporary folders, a loopback-only socket guard and recovery
disabled. No paid or live request. Prices below are simulated.

- Repeated both **Source, examples and generated schema comparison** commands
  and **Reference regeneration and site** below. The same five Python files
  differ only in documentation. Seven of 252 schemas differ only in
  descriptions. No answer or verdict schema changed. Example settings and
  notebook code match. The updated count is 40 Python, 15 JSON and 29 YAML
  blocks parsed. All 21 regenerated pages matched after formatting. Prettier,
  the 44-page build and the local link and fragment checks passed.
- Repeated **Failed refresh and controls** through the first shell command. All
  eight rows below reproduced, including both exit-1 cases. The separate
  unknown-charge terminal control remains applicable because the code and its
  execution inputs did not change. Both cost and restart pages now describe that
  choice.
- Repeated **Offline regression suite** with the final `tests` argument in the
  pytest command replaced by the following selection. 29 passed, 25 warnings in
  17.85 s. The suite checks choices and results. In particular
  `tests/pydelity/test_cli.py:997–1012` checks only the start of the stop
  instruction without overwrite and before any paid work.

```text
-k 'overwrite or run_continues or over_max_cost or without_a_terminal or pages_and_no_pause or a_run_stopped or an_edited_proposal or proposed_schema_that_is_not_json' tests/pydelity/test_cli.py tests/pydelity/test_api.py tests/pydelity/pipeline/test_runner.py tests/pydelity/proposing/test_domain_schema.py
```

| Independent comparison                                    | CLI outcome and requests                                                                                                                                       | Consequence                                                                                                        |
| --------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| Budget refusal, earlier finished folder, CLI flag or YAML | Exit 3 after two requests. With automatic approval, eight on refresh versus zero with overwrite off. Direct Python `overwrite=False` over YAML also took zero. | An unchanged older result can qualify. A new estimate appears on refresh. `--yes` skips all prompts.               |
| Same refusal, initially empty folder, YAML                | Exit 3 after two. Eight on refresh (USD 0.192), seven on resume (USD 0.168), both exit 0.                                                                      | The survey alone accounts for the difference. No older reading could have supplied it.                             |
| Follow the missing-page suggestion                        | Two requests for page 1 including the survey, two for page 2 including another survey. No domain after either. Five remaining requests with overwrite off.     | Selecting the missing page alone with overwrite cannot finish.                                                     |
| Supply the backed-up edit                                 | Exit 1 after eight requests including a mapping. One on resume, eight on another refresh.                                                                      | Both files retained their bytes and the notes used the supplied schema.                                            |
| Reject malformed JSON or an unsupported keyword           | Exit 2 with no request, then exit 0 with eight on overwrite.                                                                                                   | The file changed from the rejected edit to the generated proposal.                                                 |
| Refuse page 2 after changing the first reading            | Three requests on the failed refresh and five on ordinary resume. In a fresh folder three on failure and six on resume.                                        | The first resume used the changed page and the prior second page. The separate run kept every earlier file intact. |

An initial fixture inspection assumed a list under each page and raised
`KeyError: 0`. The fixture keys are the agent names. All page checks below used
the actual `extractor` entry.

### First checks at `cc96898`

Checked on 2026-12-30 from the repository root on macOS, Python 3.13.9 in
`.venv`. Completed commands exited 0 unless stated. Reviewer diagnostics support
the assessment independently of Tester's formal results.

- `node .standards/bin/check.mjs` passed at entry. Compared the range, hashes,
  active steps, assessments and status of every implementation finding.
  `git diff --check 42996ec` and `git diff --cached --check` passed. The
  comparison covered `git diff 42996ec -- . ':!.standards'`, index, untracked
  paths and both intervening commits.
- The five Python files match the baseline syntax trees after excluding
  documentation strings. JSON and YAML settings agree, and neither the notebook
  code nor outputs changed. All 39 Python, 15 JSON and 29 YAML blocks outside
  the reference parsed, including top-level await.
- Comparing 252 local Pydantic classes defined in `schemas.py` files exposed
  seven changed schemas, all confined to descriptions in coverage, its
  destinations and the enclosing result. The answer and verdict schemas in this
  set were identical. A first comparison loaded current source lines for
  baseline field comments and failed to parse them. I fixed the inspection to
  give Python the correct source lines for each revision and compared each in
  its own process.
- The isolated build used the installed site dependencies. Prettier passed on
  README and the site. The site built 44 pages and the internal links and
  fragments passed. Regenerating and formatting all 21 reference pages
  reproduced their bytes.
- Guarded suite with fixture providers on loopback, external connections and
  obscured-content recovery blocked. 715 passed, 48 warnings in 151.08 s. The
  six rendering cases and four authorization cases were excluded.
- The focused CLI failure test used the public two-page scan and scripted
  replies in a temporary folder. All money below is simulated. No live provider
  call, spend or recovery of obscured content. The file after the second failure
  was compared with both the edit and the generated schema. Copies at that point
  had the same saved work and spending history. An earlier mixed API and CLI
  probe left logging attached to a closed capture stream. The isolated CLI check
  below supersedes that probe.

| Action in order                                        | CLI exit | Model calls | Observed outcome           |
| ------------------------------------------------------ | -------- | ----------- | -------------------------- |
| Generate up to the schema, then change its description | 0        | 7           | Valid edit saved           |
| Overwrite with pauses                                  | 0        | 1           | Survey paused, edit kept   |
| Overwrite without pauses, proposal refused             | 1        | 7           | Edit kept                  |
| Overwrite without pauses, projection refused           | 1        | 8           | Edit replaced              |
| Repeat failed command on original folder               | 0        | 8           | USD 0.192                  |
| Disable overwrite on first copy                        | 0        | 1           | Only projection, USD 0.024 |
| Use file with overwrite on second copy                 | 0        | 8           | USD 0.192                  |
| Repeat ordinary run on first copy                      | 0        | 0           | Complete, USD 0            |

A separate provider error control left one unresolved attempt after a 503 with
zero provider retries. With `--max-cost 100` the terminal offered a choice
without `--yes`. Affirmative input admitted the survey and paused. See the
qualification under limitations.

### Reproducing the checks

The following commands are local diagnostics from the repository root. They use
the installed environment and temporary outputs. The executable paths in the
build command identify this machine's Node 24.22.3 and Prettier 3.10.1. External
links and live services were outside these checks.

#### Failed refresh and controls

```sh
.venv/bin/python -B -c 'import sys, tempfile, shutil, json, os
from pathlib import Path
from contextlib import ExitStack, contextmanager
def limit(event,args):
 if event=="socket.connect":
  address=args[1]
  if not isinstance(address,tuple) or address[0] not in ("127.0.0.1","::1"): raise RuntimeError("No external connections")
sys.addaudithook(limit)
import pydelity, pytest
from tests import conftest as f
from tests.fixtures.mock_providers import REFUSAL
import pydelity.extracting.rendering as r
def forbid(*args,**kwargs):
 raise AssertionError("Recovery forbidden")
r._supplement=r.replay=forbid
for p in Path("src/pydelity").rglob("*.py"):
 assert (Path(pydelity.__file__).parent / p.relative_to("src/pydelity")).samefile(p)
with ExitStack() as stack:
 tmp=Path(stack.enter_context(tempfile.TemporaryDirectory()))
 monkey=stack.enter_context(pytest.MonkeyPatch.context())
 stack.enter_context(contextmanager(f._no_provider_access.__wrapped__)(monkey,tmp))
 server=stack.enter_context(contextmanager(f.mock_providers.__wrapped__)(monkey))
 cli=stack.enter_context(contextmanager(f.run_cli.__wrapped__)(monkey))
 name="irs_form_1040a_1965_scan.pdf"
 pdf=f.pdf_path.__wrapped__()(name)
 responses=f.canned_answers.__wrapped__()(name)
 def attempt(path, *flags, yes=True, inp=None):
  prev=len(mock.requests)
  result=cli([str(pdf),"-d",path,*(["--yes"] if yes else []),*flags],input=inp,terminal=bool(inp))
  agents=[q.agent for q in mock.requests[prev:] if q.route=="model"]
  print(path,flags,result.exit_code,len(agents),agents,"status",json.loads(Path(path,"run.json").read_bytes())["status"] if Path(path,"run.json").exists() else None)
  if result.exit_code and result.exit_code!=3: print(result.stderr[-255:])
  return result
 key=next(iter(responses["projection_answers"]))
 proposal=responses["proposal_answers"][0]
 responses["proposal_answers"]=[proposal,REFUSAL,proposal]
 responses["projection_answers"][key]=[REFUSAL,responses["projection_answers"][key]]
 mock=server(**responses)
 assert attempt("out","--no-pause","--schema-only").exit_code==0
 path=Path("out/schema_proposed.json")
 generated=json.loads(path.read_text())
 edit=dict(generated,description="My saved edit")
 path.write_text(json.dumps(edit))
 assert attempt("out","--overwrite").exit_code==0 and json.loads(path.read_text())==edit
 assert attempt("out","--overwrite","--no-pause").exit_code==1 and json.loads(path.read_text())==edit
 print("pause and proposal refusal kept edit")
 assert attempt("out","--overwrite","--no-pause").exit_code==1 and json.loads(path.read_text())==generated
 print("projection refusal lost edit")
 shutil.copytree("out","resume")
 shutil.copytree("out","from-config")
 Path("refresh.yaml").write_text("overwrite: true\npause: false\n")
 for d,args in [("out",["--overwrite","--no-pause"]),("resume",["--no-pause"]),("from-config",["--config","refresh.yaml"]),("resume",["--no-pause"])]:
  assert attempt(d,*args).exit_code==0
  print("stand-in subtotal",json.loads(Path(d,"run.json").read_text())["cost"]["run_usd"])
'
```

For the separate terminal control I used the same command through
`return result`, replacing everything from `key=next(...)` through the closing
quote with these lines, retaining the leading space.

```text
 mock=server(**responses)
 mock.add_fault(route="model",status=503,times=1)
 Path("no.yaml").write_text("advanced:\n  provider_retries: 0\n")
 assert attempt("maybe","--config","no.yaml").exit_code==1
 print(json.loads(Path("maybe/run.json").read_bytes())["cost"]["accounting"])
 for inp in ("n\n","y\n"):
  result=attempt("maybe","--config","no.yaml","--max-cost","100",yes=False,inp=inp)
  print([s for s in result.stderr.splitlines() if "limit" in s or "max_cost" in s][-4:])'
```

#### Source, examples and generated schema comparison

````sh
.venv/bin/python -B -c 'import ast,json,re,yaml,subprocess
from pathlib import Path
git="/Library/Developer/CommandLineTools/usr/bin/git"
def base(f):
 return subprocess.check_output([git,"show","42996ec:"+str(f)])
def ast_excluding_doc(s):
 t=ast.parse(s,type_comments=True)
 for n in ast.walk(t):
  if isinstance(n,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):
   n.body=[b for b in n.body if not (isinstance(b,ast.Expr) and isinstance(b.value,ast.Constant) and isinstance(b.value.value,str))]
 return ast.dump(t)
for f in subprocess.check_output([git,"diff","--name-only","42996ec","--","src"],text=True).splitlines():
 assert ast_excluding_doc(base(f))==ast_excluding_doc(Path(f).read_bytes()),f
 print(f,"same AST apart from documentation")
f=Path("examples/config.yaml")
assert yaml.safe_load(base(f))==yaml.safe_load(f.read_bytes())==json.loads(Path("examples/config.json").read_bytes())
f=Path("examples/walkthrough.ipynb")
a,b=json.loads(base(f)),json.loads(f.read_bytes())
for n in (a,b):
 for c in n["cells"]:
  if c["cell_type"]=="markdown": c.pop("source")
  else: assert not c.get("outputs")
assert a==b
print("same config data and notebook outside prose")
from collections import Counter
total=Counter()
for f in [Path("README.md"),*Path("docs/src/content/docs").rglob("*.md")]:
 if "reference" in f.parts: continue
 for lang,code in re.findall(r"^```(python|json|yaml)\s*\n([\s\S]*?)^```",f.read_text(),re.M):
  if lang=="python": compile(code,str(f),"exec",flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
  if lang=="json": json.loads(code)
  if lang=="yaml": yaml.safe_load(code)
  total[lang]+=1
print(total)'
````

```sh
.venv/bin/python -B -c 'import subprocess as sp, sys, json
check = """
import importlib.abc, importlib.util, inspect, json, sys, subprocess
from pathlib import Path
from pydantic import BaseModel
def offline(event,args):
 if event=="socket.connect": raise RuntimeError("offline")
sys.addaudithook(offline)
class Baseline(importlib.abc.MetaPathFinder,importlib.abc.Loader):
 def find_spec(self,name,path=None,target=None):
  if name in files:
   return importlib.util.spec_from_file_location(name,files[name],loader=self)
 def exec_module(self,module):
  p=files[module.__name__]
  code=subprocess.check_output(["/Library/Developer/CommandLineTools/usr/bin/git","show","42996ec:"+p])
  import linecache
  for key in (p,module.__file__):
   linecache.cache[key]=(len(code),None,code.decode().splitlines(True),key)
  exec(compile(code,module.__file__,"exec"),module.__dict__)
files={p[4:-3].replace("/","."):p for p in subprocess.check_output(["/Library/Developer/CommandLineTools/usr/bin/git","diff","42996ec","--name-only","--","src"],text=True).splitlines()}
if sys.argv[1]=="base": sys.meta_path.insert(0,Baseline())
out={}
for p in sorted(Path("src/pydelity").rglob("schemas.py")):
 module=importlib.import_module(".".join(p.with_suffix("").parts[1:]))
 for name,obj in vars(module).items():
  if inspect.isclass(obj) and issubclass(obj,BaseModel) and obj.__module__==module.__name__:
   out[module.__name__+"."+name]=obj.model_json_schema()
assert files.keys()<=sys.modules.keys()
print(json.dumps(out,sort_keys=True))
"""
old,new=(json.loads(sp.check_output([sys.executable,"-B","-c",check,version])) for version in ("base","current"))
print(len(old),len(new),old.keys()^new.keys())
print("differences",[(m,sorted(k for k in old[m].keys() | new[m].keys() if old[m].get(k)!=new[m].get(k))) for m in old if old[m]!=new[m]])
print("answer or verdict",[m for m in old if ("Answer" in m or "Verdict" in m) and old[m]!=new[m]])
def structure(x):
 if isinstance(x,list): return [structure(y) for y in x]
 if isinstance(x,dict): return {k:structure(v) for k,v in x.items() if not (k=="description" and isinstance(v,str))}
 return x
assert structure(old)==structure(new)
print("description changes only")'
```

#### Reference regeneration and site

```sh
.venv/bin/python -B -c 'import os, shutil, subprocess as sp, sys, tempfile
from pathlib import Path
def offline(event,args):
 if event=="socket.connect": raise RuntimeError("offline")
sys.addaudithook(offline)
import scripts.generate_reference_docs as ref
env=dict(PATH="/Users/tzz/.cache/pre-commit/repo8dntpqba/node_env-24.22.3/bin:/usr/bin:/bin",ASTRO_TELEMETRY_DISABLED="1",CI="1")
with tempfile.TemporaryDirectory() as tmp:
 root=Path(tmp)
 env["HOME"]=tmp
 site=root/"docs"
 shutil.copytree("docs",site,symlinks=True,ignore=lambda p,n:{"dist",".astro"} if Path(p)==Path("docs") else set())
 for name in (".prettierrc.yaml",".prettierignore","README.md"):
  shutil.copy(name,root)
 ref._ROOT=root
 ref.OUTPUT_DIR=site/"src/content/docs/reference"
 saved={p.name:p.read_bytes() for p in ref.OUTPUT_DIR.glob("*.md")}
 assert len(saved)==21
 assert ref.main()==0
 def run(args,cwd=site):
  c=sp.run(args,cwd=cwd,env=env,stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
  print(args,c.returncode,c.stdout[-900:],flush=True)
  c.check_returncode()
 run(["/Users/tzz/.cache/prek/hooks/node-pej5dWVVS6BEzqF78DTP/bin/prettier","--write","src/content/docs/reference/*.md"])
 assert saved=={p.name:p.read_bytes() for p in ref.OUTPUT_DIR.glob("*.md")}
 print("identical to saved pages")
 run(["/Users/tzz/.cache/prek/hooks/node-pej5dWVVS6BEzqF78DTP/bin/prettier","--check","README.md","docs/src/content/docs/**/*.md"],root)
 run(["node","node_modules/astro/bin/astro.mjs","build"])
 run(["node","scripts/check-links.mjs"])'
```

#### Offline regression suite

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

#### Additional return checks

Each block below replaces everything from `key=next(...)` through the closing
quote in the first **Failed refresh and controls** command. Keep the leading
space. Each starts in its own temporary directory.

**Refuse the limit increase with overwrite on the command line**

```text
 mock=server(**responses)
 assert attempt("done","--no-pause").exit_code==0
 flags=("--overwrite","--no-pause","--max-cost","4")
 stop=attempt("done",*flags,yes=False,inp="y\nn\n")
 print([s for s in stop.stderr.splitlines() if "Go ahead" in s or "Run pydelity" in s or "Run stopped" in s])
 assert stop.exit_code==3
 for branch in ("ordinary","again","decline"):
  shutil.copytree("done",branch)
 check=attempt("decline",*flags,yes=False,inp="n\n")
 print([s for s in check.stderr.splitlines() if "estimate" in s or "Go ahead" in s or "Run pydelity" in s or "Spent so far" in s])
 assert check.exit_code==3
 for d,args in [("ordinary",flags[1:]),("again",flags)]:
  assert attempt(d,*args).exit_code==0
  print("stand-in subtotal",json.loads(Path(d,"run.json").read_text())["cost"]["run_usd"])
'
```

**Refuse the limit increase with overwrite in YAML**

```text
 mock=server(**responses)
 cfg=Path("work.yaml")
 cfg.write_text("pause: false\nmax_cost: 4\noverwrite: true\n")
 flags=("--config",str(cfg))
 assert attempt("work","--no-pause").exit_code==0
 stop=attempt("work",*flags,yes=False,inp="y\nn\n")
 assert stop.exit_code==3
 print([s for s in stop.stderr.splitlines() if "Run stopped" in s or "Run pydelity" in s or "To continue" in s or "overwrite" in s])
 for d in ("resume","again","api"): shutil.copytree("work",d)
 for d,on in (("again",True),("resume",False)):
  if not on: cfg.write_text(cfg.read_text().replace("true","false"))
  result=attempt(d,*flags)
  assert result.exit_code==0
  print("prompts",result.stderr.count("Go ahead"),"estimate shown","Survey cost estimate:" in result.stderr,"USD",json.loads(Path(d,"run.json").read_text())["cost"]["run_usd"])
 import asyncio
 from loguru import logger
 logger.disable("pydelity")
 cfg.write_text(cfg.read_text().replace("false","true"))
 before=len(mock.requests)
 res=asyncio.run(pydelity.arun(pdf,config=cfg,output_dir="api",overwrite=False,pause=False))
 print("arun",res.record.status,len(mock.requests)-before)
'
```

For the empty-folder comparison I ran the same command without the
`assert attempt("work","--no-pause").exit_code==0` line, copied to
`("resume","again")` only, and ended the command just before `import asyncio`
with the closing single quote.

**Select the missing page and reject an unsupported schema keyword**

```text
 mock=server(**responses)
 for d,pages,refresh in [("s","1",True),("s","2",True),("s","1",False)]:
  out=attempt(d,"--no-pause","--pages",pages,*(["--overwrite"] if refresh else []))
  assert out.exit_code==0
  print([s for s in out.stderr.splitlines() if "current page file" in s or "overwrite" in s])
  print("domain exists",Path(d,"domain.json").exists())
 assert attempt("check","--no-pause","--schema-only").exit_code==0
 path=Path("check/schema_proposed.json")
 proposal=json.loads(path.read_text())
 invalid=json.dumps(dict(proposal,description="Keep this edit",allOf=[{"type":"object"}]))
 path.write_text(invalid)
 stopped=attempt("check","--no-pause")
 assert stopped.exit_code==2 and path.read_text()==invalid
 print([s for s in stopped.stderr.splitlines() if "never replaces" in s or "Failed checks" in s])
 assert attempt("check","--overwrite","--no-pause",yes=False,inp="y\n").exit_code==0
 assert json.loads(path.read_text())==proposal
 print("edited JSON replaced")
'
```

**Supply a copy, then reject broken JSON without the copy**

```text
 key=next(iter(responses["projection_answers"]))
 proposal=responses["proposal_answers"][0]
 responses["mapping_answers"]=[{k:v for k,v in proposal.items() if k!="domain_schema"}]
 responses["projection_answers"][key]=[REFUSAL,responses["projection_answers"][key]]
 mock=server(**responses)
 assert attempt("out","--no-pause","--schema-only").exit_code==0
 path=Path("out/schema_proposed.json")
 copy=Path("my_schema.json")
 edit=dict(json.loads(path.read_text()),description="Keep this")
 path.write_text(json.dumps(edit))
 shutil.copyfile(path,copy)
 assert attempt("out","--overwrite","--no-pause","--schema",str(copy)).exit_code==1
 for refresh in (False,True):
  assert path.read_bytes()==copy.read_bytes()==json.dumps(edit).encode()
  assert attempt("out","--no-pause","--schema",str(copy),*(["--overwrite"] if refresh else [])).exit_code==0
  assert path.read_bytes()==copy.read_bytes()==json.dumps(edit).encode()
  assert json.loads(Path("out/schema_notes.json").read_text())["schema_source"]=="user"
 print("supplied copy and edit intact")
 path.write_text("{")
 assert attempt("out","--no-pause").exit_code==2 and path.read_text()=="{"
 assert attempt("out","--no-pause","--overwrite").exit_code==0
 assert json.loads(path.read_text())==proposal["domain_schema"]
 assert json.loads(copy.read_text())==edit
 print("invalid edit replaced only on deliberate refresh, copy retained")
'
```

**Compare a partial refresh with an independent new folder**

```text
 from copy import deepcopy
 pages=responses["page_answers"]
 first=pages[0]["extractor"]
 second=pages[1]["extractor"]
 new=deepcopy(first)
 new["items"][0]["text"]+=" UPDATED"
 pages[0]["extractor"]=[first,new]
 pages[1]["extractor"]=[second,REFUSAL,REFUSAL,second]
 mock=server(**responses)
 Path("one.yaml").write_text("pause: false\nadvanced:\n  extraction:\n    concurrent_pages: 1\n")
 args=("--config","one.yaml")
 assert attempt("saved",*args).exit_code==0
 def read(d):
  return [p.read_bytes() for p in sorted(Path(d,"pages").glob("*.json"))]
 original=read("saved")
 assert attempt("saved",*args,"--overwrite").exit_code==1
 after=read("saved")
 print("changed pages",[x!=y for x,y in zip(original,after)])
 assert after[1]==original[1] and b"UPDATED" in after[0]
 assert attempt("saved",*args).exit_code==0
 assert read("saved")==after and b"UPDATED" in Path("saved/document.json").read_bytes()
 snapshot={p:p.read_bytes() for p in Path("saved").rglob("*") if p.is_file()}
 assert attempt("new",*args).exit_code==1
 assert attempt("new",*args).exit_code==0
 assert snapshot=={p:p.read_bytes() for p in Path("saved").rglob("*") if p.is_file()}
 print("new folder completed, previous folder intact")
'
```

## Findings

### F-001 — Following the restart instructions can buy every completed step again

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Documenter` `FailureType`:
`DOCUMENTATION`

- **Where** — AC-035, safe resume and refresh, with AC-027 and AC-028. Under
  `docs/src/content/docs/` at `cc96898`, see
  [reruns.md:281–298](../../../../docs/src/content/docs/guides/reruns.md#after-a-run-that-stopped-or-failed),
  [command-line.md:252–256](../../../../docs/src/content/docs/guides/command-line.md#exit-codes)
  and
  [faq.md:487–495](../../../../docs/src/content/docs/faq.md#a-run-stopped-partway-is-my-work-lost).
  All three tell a reader to repeat the same command to finish only missing
  work. The same assumption appears in `guides/costs.md:267–271` after a budget
  stop.
- **Trigger and impact** — A refresh with `--overwrite --no-pause` stops during
  projection. The reader wants only the missing result. Repeating that command
  buys even the completed survey, pages, break, assembly and schema again. A
  script with `--yes` can pay without another question. The same risk applies
  when the file supplies `overwrite: true`.
- **Evidence** — In the failed refresh above, two copies of the same failed run
  needed eight model requests with overwrite and just one without. The stand-in
  recorded USD 0.192 and USD 0.024 respectively. Setting `overwrite: true` in a
  file also gave eight. A subsequent ordinary resume gave zero.
  `src/pydelity/cli.py:266–273,473` and `config/schemas.py:684` select refresh
  on each invocation. See also `pipeline/runner.py:1490–1512,2677–2682` and
  `proposing/domain_schema.py:758–767,1492–1498` under that package. The warning
  about a paused survey in the rerun guide is correct but does not qualify its
  separate failure instructions.
- **Smallest correction** — Qualify the restart directions in all four places.
  To resume, keep the same inputs, folder and permissions and turn overwrite
  off, including in configuration or Python. Give the failed refresh and resume
  commands together. Reserve another overwrite for a deliberate new refresh.
  Check the request counts across that boundary and update the documentation
  record. No behavior change is needed.
- **Resolved at `94d29ff`.** The four cited sections now say to turn overwrite
  off. The guide pairs the two commands, covers the config file and Python
  override, and explains that an older compatible page may survive a partial
  refresh. It recommends a fresh folder to avoid that mixture. The command-line,
  FAQ, first survey, Python, models and step guides agree about the cost of
  starting again. I reproduced the eight, one, eight and zero requests above.
  The stop message itself is assessed in F-003.

### F-002 — A failed refresh can already have replaced the user's edited schema

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Documenter` `FailureType`:
`DOCUMENTATION`

- **Where** — AC-035, overwrite risk, with AC-017 and AC-028, design **Protect
  edits and publish atomically**. At `cc96898`,
  [domain-schema.md:568–573](../../../../docs/src/content/docs/guides/domain-schema.md#answers-are-saved)
  says “an `overwrite` run that fails keeps your edit.” Compare
  [lines 242–297](../../../../docs/src/content/docs/guides/domain-schema.md#edit-the-proposed-schema),
  including the advice to copy the file.
- **Trigger and impact** — The only copy of a user's change is in
  `schema_proposed.json`. With no supplied schema, the refresh publishes a new
  proposal, then projection fails. Even though the command exits 1, the edit is
  gone. A reader relying on that promise can lose the edit and later fill the
  wrong schema. No retry is necessary to lose the edit.
- **Evidence** — Under `src/pydelity/`,
  `proposing/domain_schema.py:758–790,1431–1452` preserves the edit during the
  request and writes the replacement before the notes.
  `pipeline/runner.py:1809–1816` then starts projection. There is no rollback of
  the whole run. The failure check kept the edit through a survey pause and a
  refused proposal. A refused projection gave the same failure code as a refused
  proposal, with the original generated content back in the file. See also
  `tests/pydelity/proposing/test_domain_schema.py:1182,1356,1396,1560,1590` and
  `tests/pydelity/test_cli.py:1015`. An invalid edit blocks ordinary use but
  does not prevent deliberate replacement either.
- **Smallest correction** — Explain that the edit survives only until a new
  proposal is written. Qualify the absolute statements about keeping and
  validating edits in both sections. Before refreshing, save a copy outside the
  output folder or use another folder. Select the copy with `--schema` to keep
  using it. Check the file after a later failure. Verify both sides of
  publication and preserve the separate guidance for ordinary resume and
  explicitly supplied schemas.
- **Resolved at `94d29ff` for the failed refresh.** The table in
  `guides/domain-schema.md:299–332` now places replacement at the write, and
  lines 603–609 no longer promise rollback. The FAQ, Python and rerun guidance
  agree. The proposal refusal preserved my edit and the projection refusal
  replaced it. With a separate supplied copy, both files survived failure,
  resume and refresh. F-004 covers the instruction printed for an unusable edit.

### F-003 — The program tells users to continue in a way that repeats paid work

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`:
`IMPLEMENTATION`

- **Where** — AC-027, AC-028 and AC-035, design **What confirmation covers** and
  **Reuse and publication**. At `94d29ff`, under `src/pydelity/`,
  `pipeline/runner.py:2756–2762` promises reuse on a stop.
  `costs/budget.py:1033–1037` then offers `--yes` to continue.
  `cli.py:59–85,266–273,473–496` accepts the new estimate without a question and
  retains the file setting. Compare the pause warning at
  `pipeline/runner.py:2677–2682`.
- **Trigger** — An operator runs with `overwrite: true` in YAML and declines a
  higher limit after the survey. The last two messages say the saved files are
  reused and offer adding `--yes`. Following both instructions leaves overwrite
  enabled. The next plan includes a new survey. Its estimate appears, but the
  operator gets no chance to decline it.
- **Impact and evidence** — In a fresh folder the stopped run had a saved
  survey. Adding `--yes` sent eight requests including a second survey. Turning
  overwrite off sent seven, starting at extraction. The avoidable charge was USD
  0.024 in the stand-in. Both runs still needed the two pages. No part of this
  finding depends on saving work in flight (O-9). With an earlier complete
  result the same comparison was eight versus zero. Declining the new plan
  without `--yes` sent zero.
- **Same assumption after a page selection** — `pipeline/runner.py:1689–1695`
  suggests selecting the missing pages. With overwrite still on, selecting page
  1 and then the requested page 2 paid for two surveys and two extractions,
  exited 0 twice and alternated which page was missing. Neither run produced a
  domain. `extracting/extraction.py:2130–2134` skips saved pages and
  `verifying/verification.py:946–974` cannot count the other page. With
  overwrite off both files qualified and the remaining five requests completed
  the document.
- **Why this blocked at `94d29ff`** —
  [DOC-002](../../documentation/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#DOC-002)
  notes the estimate and confirmation. I checked the exception it names. The
  program itself suggests bypassing that confirmation while promising reuse. The
  extra request is for proven, completed work. This meets the financial loss
  threshold. The grant, accounting and explicit refresh behaved as designed.
  [F-017](implementation.md#F-017) stays resolved.
- **Smallest correction** — Make the continuation messages agree with
  `guides/reruns.md:276–287,331–378`. Say how to turn overwrite off, including
  in a settings file, before resuming. Make clear that leaving it on starts paid
  work again and that `--yes` accepts that work. Keep the existing spending
  decisions, page selection and deliberate refresh. Check both messages
  together, the missing-page warning, normal stops and pauses, and a file that
  supplies overwrite. Documenter should then reconcile the quotation at lines
  357–359 and the documentation record.
- **Resolved at `455d0c2`.** In `src/pydelity/pipeline/runner.py` at lines
  278–282, 1696–1712, 2685–2703 and 2778–2790 the setting controls the
  warning at a stop, pause or incomplete page set. `cli.py:79–84` and
  `costs/budget.py:884–888,1033–1039` explain approval and the limit.
  I followed the instructions on identical copies. The [return checks](#return-checks-at-455d0c2)
  confirm that clearing overwrite in the file avoids a repeat survey
  and that clearing both settings can finish after a partial refresh.
  The stop quotation in `guides/reruns.md:369–380` matches, and the
  costs and CLI guides qualify automatic approval. F-001 stays resolved.

### F-004 — The schema error promises to keep an edit its suggested command discards

`Severity`: `P1` `Status`: `RESOLVED` `Owner`: `Developer` `FailureType`:
`IMPLEMENTATION`

- **Where** — AC-017, AC-028 and AC-035, design **Protect edits and publish
  atomically**. At `94d29ff`, see
  `src/pydelity/proposing/domain_schema.py:140–145,1013–1029`. `_EDITED_WAYS_ON`
  appears in both the CLI diagnostic and Python exception. It says pydelity
  “never replaces” the file and offers `--overwrite --no-pause` as a way to
  proceed.
- **Trigger and impact** — A user adds a description and a valid JSON Schema
  keyword outside the supported subset, such as `allOf`, to their only copy of
  `schema_proposed.json`. The ordinary command exits 2. An operator trusting the
  preservation promise and choosing the printed alternative loses the entire
  edit, including unrelated valid changes. This is a different decision from
  F-002. The loss occurs even on success.
- **Evidence** — The validation stop sent zero requests and preserved the bytes.
  Following the suggestion after confirming the estimate made eight requests and
  restored the generated proposal in place of the edit. Malformed JSON behaved
  the same. At lines 1563–1599 a supplied file wins, then overwrite selects a
  new proposal before reading an implicit edit. Lines 1431–1452 publish the
  replacement. A separate supplied schema survived. The controls at
  `tests/pydelity/test_cli.py:1015` and
  `tests/pydelity/proposing/test_domain_schema.py:930` check replacement and the
  options offered. They do not establish that the promise is true.
- **Smallest correction** — Tell CLI and Python users the rejected edit is safe
  on this stop. Distinguish repairing it from discarding it. Warn that a new
  proposal replaces it and advise copying it outside the output folder first.
  Keep details private in the CLI. Preserve existing validation, ordinary
  resume, explicit schema selection and overwrite. Verify the wording and file
  contents for the two kinds of rejection, an ordinary retry and a deliberate
  replacement. Documenter should update the quotation and qualify “every run” at
  `docs/src/content/docs/guides/domain-schema.md:284–297` to cover runs that
  actually select the edit. The current example reproduces the program
  accurately and the nearby warning explains the exception.
- **Resolved at `455d0c2`.** `proposing/domain_schema.py:668–682,1004–1041,1575–1612`
  ties preservation to the rejection, gives the backup and replacement
  risk before the command and includes the effective page setting.
  The [return checks](#return-checks-at-455d0c2) cover the original
  `allOf` case, broken JSON, uncertain ownership and the selection
  interaction from [F-045](implementation.md#F-045). A supplied schema
  still wins. The guide at `guides/domain-schema.md:270–355`, FAQ,
  Python guide and `apropose_schema` reference now distinguish selection,
  pausing, reuse and replacement at publication. F-002 stays resolved.

## Questions, Limitations, and Later Dependencies

- **Blocking questions, evidence gaps and later dependencies** — NONE.
  The approved comparisons at `24617c7` satisfy AC-034 within their original
  scope. The implementation review's [remaining documentation work](implementation.md#remaining-documentation-work)
  for AC-035 is covered by the current guides, checked quotations, examples
  and regenerated reference. F-003 and F-004 are resolved.
- **Authorization and evidence** — The six rendering tests and four integration
  and permission tests passed in the earlier authorized `481c79e` runs.
  I retained them only for placement, delivery, binding and isolation.
  The change since then includes the shared reader in `pipeline/current.py`
  (DEV-088). I checked the page and survey branches against the earlier
  checks for ownership, hashes, PDF identity, page permission and survey
  history. A shared read cannot authorize a page. The view construction,
  attachment order and denial controls still support those specific results.
  The earlier 725 count includes synthetic rendering. Documenter's W and S
  runs produced no supplement. I did not infer new permission, open recovered
  folders or repeat the ten tests.
- **Environment and accuracy** — No live model evaluation, spend, external link
  checks, Windows or hosted CI here. G-3 remains. The current changes leave
  platform-specific code, dependency versions and packaging intact. The
  two-version evidence covers these interfaces on macOS. Scripted answers
  establish transport and retention. They cannot measure real accuracy, cache
  hits or bills. Older examples retain their original prompt and sample limits.
- **Known behavior** — Q-1 concerns a model swapping columns in a joined row.
  O-4 covers ambiguous numbers. O-14 and O-16 cover field recognition in cells
  and uncommon marks. The guides point readers to the original page and explain
  limitations of hints and citations. O-9 and O-12 permit charges for work in
  flight or unsaved ranges. O-11 is a provisional estimate until a split
  finishes. O-13 concerns a generic warning before the run protects an
  unrecognized file. These limits survive the review and are distinct from
  charging for already saved work on another deliberate refresh.
- **Smaller documentation limits** —
  [DOC-001](../../documentation/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#DOC-001)
  remains a gap in the generated introductions to checks. The output reference
  and the guides explain `rechecked` and `container_ancestry`. This leaves
  readers a working reference for both. The earlier omission about interactive
  approval for an unknown charge is corrected in `guides/reruns.md:313–318` and
  `guides/costs.md:338–344`. The F-003 correction also resolves
  [DOC-002](../../documentation/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#DOC-002).
- **Missing index** —
  [DOC-003](../../documentation/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c.md#DOC-003)
  remains a small discrepancy. Removing `current.json` from a finished copy
  produced the unknown-origin error (exit 2). The suggested overwrite then
  stopped at the output guard (exit 1). I confirmed both attempts sent zero
  requests and the proposal was intact. The second message and
  `guides/domain-schema.md:278–282` direct the user to a fresh folder. The
  extra failed attempt is avoidable, but leaves the protection against
  spending or replacing unrecognized results intact. Under the requested
  major-only threshold this needs no corrective handoff.

## Progress and Conclusion

**Final review passed at `455d0c2`.** No material finding, unresolved
dependency or outstanding review obligation remains. All 35 acceptance
conditions have supporting evidence. The four final findings are resolved.

At `cc96898` F-001 and F-002 blocked the review on guide wording. Documenter
corrected those guides at `94d29ff`. Following the program's own instructions
then exposed F-003 and F-004. The changes to DEV-018 and DEV-025, including
the page selection correction for [F-045](implementation.md#F-045), now
match the published guidance. The return checks cover both using saved
work and deliberately replacing it. They also cover failures before and
after a proposal is written.

The next step under `FULL_DELIVERABLE` is Synchronizer's reconciliation
of the assembled work and evidence. Synchronization and user sign-off are
pending. Reviewer changed only this report and the workflow handoff. No
implementation, test, source PDF, saved run or other role's record changed.
