<!-- STANDARDS
Artifact: REVIEW
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
ReviewKind: IMPLEMENTATION
-->

# Review Report

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c` `ReviewKind`: `IMPLEMENTATION`
`Status`: `BLOCKED` `User Style`: `tony`

## Assessed Inputs and Scope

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

At `0550db9` all 18 approved steps are DONE. The plan is COMPLETE with
AFTER_IMPLEMENTATION and no active increment. Developer reopened DEV-003
and rechecked DEV-018. Tester completed FULL REVERIFY with target NONE.
I checked the selected inputs, new assertions, controlled failures,
recorded execution and reuse decisions. The records cover this checkout
and all 35 conditions. The new scenarios establish the correction for
F-010. They both replace the survey. Z and AA show why this leaves an
unresolved AC-028 defect when a run reuses the survey.

I compared the current scope, technical criteria, baseline and local
decisions with the previous assessment. All still apply. Survey publication,
page selection and break loading changed. I rechecked those paths and
their effect on permission, interruption, estimates, edits, reuse and
downstream output. The earlier request, geometry, reading, attribution and
provider evidence still applies to its inputs. Their source, fixtures,
dependencies and test setup match. The five approved runs in three folders
completed with pauses off and did not replace a survey over old pages.
The historical comparisons describe those runs only. The latest suite
supersedes previous suite counts. R, S and U below supersede the old
survey replacement results.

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
| AC-003 | Permission and saved results, CLI, configuration, sync and async entry points, `current.bind`, CLI and API tests | Supported. Defaults, short forms, digest checks, explicit denial and the separate spend decision agree. A grant for another PDF is rejected. |
| AC-004 | Same section, ordinary run notice, log and report assertions in `test_cli.py` | Supported. The notice covers intentional concealment without identifying values, detecting redactions or promising sanitization. |
| AC-005 | Same section, directory selection, index and asset checks, API recovery isolation | Supported for cross-mode reuse and guarded reads. Recovered answers and edits stay separate from ordinary results. Both modes count root spend. |
| AC-005 | What reaches a page request, visibility, facts, prompt and correction paths, D, visibility and refresh tests | Supported in the checked cases. F-004 resolved. Neither prompt contains the invisible digits. Hidden modes, later paint, visible lines and saved results have controls. See limits on hint retention. |
| AC-006 | Authorized view, extraction content ordering and supplement hash tests, Tester's authorized index 0 comparison and saved run E | Supported. Both agents received the paired evidence. Tester confirmed six numbers and email characters were legible and 14 cited strings survived. I checked the indexed files without viewing private contacts. |
| AC-007 | Authorized view, `replay.py`, six replay tests, Tester's redaction and clip controls | Supported. Placed scans, turns, clips, annotations, cropped and absent detail exercise isolation and visible-only fallback. |
| AC-008 | Page verifier overlays, `mark_proposals`, extraction request checks, Tester pixel and correction comparisons | Supported. Both sheets and clean page are available. The scan's low heading and short table were identified and corrected on indexes 2 and 7. |
| AC-009 | Same design, `test_overlays.py`, turned-page and extraction image pricing cases | Supported. Reference, invalid bounds, collision and overlap cases, grid alignment and no sheet or charge when disabled. |
| AC-010 | A reading that crosses cells, `resolve_readings`, styled and text-only answers, `test_readings.py` | Supported. Ordered slices can revisit a cell. Missing, single-cell or overlapping sequences cannot replace the grid. Ordinary adjacent answers stay independent. |
| AC-011 | Same section, `chains._readings`, `checked_reading`, `_reading_string`, chain and quote tests, DEV-012 and E | Supported. The baseline join is row 12. The new join is row 13, still page 1 item `p0001-002` row 7. Five pieces retain cells 1,2,1,2,2. Tester observed one ordered quote excluding the unchecked option, with both states. |
| AC-012 | Shared evidence, `assembling/evidence.py`, pack, window and reviewer inputs, joined-table test and E | Supported. Five page 59 cells have 2,3,3,2,2 linked figures. Tester traced independent records, pages and citations. All 69 figure supports and 12 associations remain distinct. |
| AC-013 | Window ownership and citations, `local_places`, merge and retry validation, exclusion, conflict and span tests | Supported. Linked pictures follow placed tables once. Broken, conflicting and excluded edges are distinguished. Unseen places cannot be credited. |
| AC-014 | Shared evidence, outline decisions, pack and window serializers, Tester's saved window reconstruction | Supported. `u-p0056-001` keeps its omission reason. A title can still use the heading without implying section membership. |
| AC-015 | Same section, container parents, pack and projection checks, reconstructed pages 55–56 | Supported. `u-p0056-002` retains direct box `c-p0055-c01` and section heading `u-p0055-017` in child `c-p0055-c03`. |
| AC-016 | Same section, field serialization, equal-label radio and checkbox test, saved `get_photo_p7` | Supported. The five types survive into both request families and reviews. Tester confirmed both signatures on index 6 without widgets. |
| AC-017 | Shared evidence, printed-text, enum, place and ordering checks, supplied and edited schema tests | Supported for metadata separation, ordinary same-PDF edits and explicit mapping on completion. AC-028 addresses which results remain visible on interruption. |
| AC-017 | Reuse and publication, proposal selection, A, G, H and J, new correction and schema tests, edit controls | Supported. F-001, F-005 and F-006 resolved. Resume publishes the saved correction. At the tested translation pause a change of schema hides the old notes. W and P preserve genuine edits. See F-011 for an earlier failure. |
| AC-018 | Support and coverage, contributors, fragments, DEV-016, DEV-017, C and Tester replays | Supported. F-003 resolved. Distinct amounts need distinct ranges. The 17 states and removal cases including false values still apply. The current replays shed redundant record support without changing values or gaps. |
| AC-019 | Same section, per-component inventory, figure, link, checked and blank cases in replay and DEV-017 | Supported. All 60 cited description-only pictures get independent support. Removing support exposes the omission, as does an unrepresented state. Empty cells carry no obligation. |
| AC-020 | Same section, leaf traversal, parent and partial quotes, equal-value and split contributor cases, C | Supported. F-003 resolved. The shorter number stays missing. Partial quotes, mark gaps, deliberate exclusions and placement reasons survive. |
| AC-021 | Same section, coverage sections, issues, load, CLI, escaped HTML tests and refresh evidence | Supported. The corrected range, gap and issue agree. Saved window answers can rebuild coverage without a projection request or coverage retry. |
| AC-022 | Providers and prices, `pyproject.toml`, lock, installed packages and Tester's lock check | Supported. Both minimums resolve exactly. Model profiles and default prices come from upstream. |
| AC-023 | Same section, ledger model and upload tests, projection output and streaming cases, DEV-018 mixed matrix | Supported offline. Seven steps, step overrides and verifiers across Claude, Astra and Gemini, native vs prompted formats, free-form strictness, upload and fallback, effort, streaming and cache boundaries. |
| AC-024 | Same section, pricing implementation and tier tests, Astra response assertions, E | Supported. Requested estimates and returned-model spend use distinct inputs. The whole-request switch at 272000/272001, cache deductions, source and absence of unknown warnings agree. |
| AC-025 | Same section, ledger, budget, retry, CLI and report tests, DEV-005 closed stream, E | Supported. Explicit zero, unknown subtotal, partial cumulative usage and one ledger line per response are distinct. Saved step, run and folder reconciliation is consistent with per-line rounding. |
| AC-026 | Same section, Tester's independent calculation, E | Supported. Exact per-request agreement across 14 rows, step subtotals and total. Historical prices unchanged. |
| AC-027 | Planning and spending, estimate and concurrency tests, DEV-006, DEV-018, B, F and G | Supported for allowances, retries, prior spend, reservations, estimates, cache assumptions and refusal. F-005 resolved. The interrupted correction resumed with zero requests. Tester also measured zero pending schema cost. |
| AC-028 | Reuse and publication, DEV-003, DEV-018, runner tests, R, S, U, T, W, X | F-010 resolved. Replacing a survey hides unchecked pages and dependents. Changed hints prevent reuse of a stale break. |
| AC-028 | Same section, A, B, G–N, P, Z and AA | **F-011 open.** After survey reuse an early interruption or failure can expose obsolete outputs under changed settings. The earlier fixes for schema edits, budget stops, translation pauses, document replacement and compatible reuse pass their controls. |
| AC-029 | Decisions and corrections, measurements, strict failures, retry, retained-answer and correction tests, G | Supported. Hints alone do not require retries. Unusable results, repeated failures and rejected corrections retain their distinct outcomes. An accepted correction survives interruption in G. |
| AC-030 | Same section, chain, heading, caption, styled and unstyled, translation and citation tests, saved values, I–N and P | Supported. F-008 resolved. The cited whole string retains all three variants and language after page, break or assembly changes. Joins, order, title conventions, fills and source citations remain supported. |
| AC-031 | Same section, change comparison including version declarations, API and language tests | Supported. PDF-only use and model decisions remain. No compatibility shim or migration for replaced forms found. Version values and comments retained. |
| AC-032 | Technical criteria, earlier four-document comparisons, current three acceptance replays, hint counts, DEV-018, E and F | Supported offline. Saved answers isolate deterministic changes. Verification, token, cache and cost comparisons distinguish estimates from recorded usage. No controlled model accuracy claim. |
| AC-033 | Technical criteria, suite, doctest, CLI, sync, async, configuration, lint, packaging and platform checks | Supported for exercised paths. Reviewer reran 704 tests on 3.13. Tester recorded 704 on both 3.13 and 3.14, 123 doctests passed and one skipped on each, lint and build passed. Earlier wheel smoke evidence only for fresh runs. |
| AC-034 | Technical criteria, approval record Q1–Q5 in verification at `24617c7`, selected and complete runs, reports and E | Supported for five approved Claude Opus 5.5 runs across three folders. Tester checked source, actual verification, outstanding issues and spend. The full `imnci` run reused the verified survey and page 60 with verification then off. Other providers stayed offline for acceptance. |
| AC-035 | Acceptance coverage, no architecture change | **Pending Documenter**. See later dependency below. |

## Checks and Results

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

`Severity`: `P1` `Status`: `OPEN` `Owner`: `Developer` `FailureType`: `IMPLEMENTATION`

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

## Questions, Limitations, and Later Dependencies

- No open user question, other material gap or separate obligation.
  The two new tests exercise survey replacement and changed continuation
  notes. Neither checks changed settings in an interrupted run with a
  reused survey. Tester owns formal re-verification after Developer fixes
  F-011. Local stand-ins show request and reuse decisions. They cannot
  predict future model choices, translation quality or invoices.
- An unchanged replacement survey can temporarily hide matching pages
  and cause local reassembly. Reuse after validation took no requests
  in U. A changed assembly timestamp alone does not establish wrong output
  or repeat spending.
- With matching schema inputs in J, the paused return omits notes for the
  skipped step while `load` can still return the valid earlier notes.
  AA covers a different exit with changed inputs.
- I reran the offline suite on Python 3.13 and relied on Tester's local
  3.14, doctest, lint, lock and packaging results for these sources and
  tests. I have no new CI evidence for this revision. Only the earlier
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
