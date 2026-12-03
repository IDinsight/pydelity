<!-- STANDARDS
Artifact: REVIEW
Cycle: remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204`
`ReviewKind`: `FINAL_DELIVERABLE` `Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Entered from `DOCUMENTING` with a `FORWARD` handoff; recovery
  and outstanding obligations inactive, `BlockedOn`, `BaselineReconciliation`
  and `PendingVerificationCadence` all `NONE`. Current acceptance set: `AC-001`
  to `AC-015`; the scope has no retired IDs.
- Range: baseline `1f47420` (0.5.0 plus pull requests 26 to 29) to `HEAD`
  `5ea3907` on `tz6/max-cost-removal`, with a clean tree at entry apart from
  this report. Commits in range: `07fd86d` (STANDARDS install), `06161b4`,
  `95ce164`, `3ce978c` (records), `540db89` (the fix), `2faefec` (the tests),
  `eb9f143` (implementation review), `5ea3907` (the docs and notes).
- Contract and owner records at `5ea3907` (blob ids, 10 hex digits): scope
  `.standards/docs/scope/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
  `1dd0038782`, design
  `.standards/docs/specs/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
  `1b09a79745`, development plan `1b97b85638` (`COMPLETE`), verification report
  `1c3c087ee7` (`COMPLETE`, `FULL`), implementation review
  `.standards/docs/reviews/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204/implementation.md`
  `71b48b1f96` (`COMPLETE`), documentation record
  `.standards/docs/documentation/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
  `f2827cc124` (`COMPLETE`), context `.standards/CONTEXT.md` `b17dcf2e0d`.
  Each matches the identities the later records name.
- Implementation and tests, unchanged since the implementation review
  (`git diff --stat eb9f143 HEAD` touches only the docs pages below,
  `next_cycle_inputs.md`, `STATE.md` and the documentation record): trees `src`
  `7f4ffb51e4`, `examples` `2a47268b26`, `docs/src/content/docs/reference`
  `5d4a74128b`; `costs/schemas.py` `5fdccc7010`, `costs/budget.py`
  `5c860d9e14`, `pipeline/runner.py` `bdf0f92102`, `assembling/assembly.py`
  `45382d95e3`, `tests/pydelity/costs/test_budget.py` `a3fe330a6a`,
  `tests/pydelity/test_cli.py` `66e287061d`.
- Documentation at `5ea3907`: `docs/src/content/docs/guides/costs.md`
  `f9dbb47515`, `start/first-survey.md` `84ed44c484`, `guides/verifiers.md`
  `e84ae783b2`, `guides/python.md` `8075177087`, `guides/assembly.md`
  `132bc71cba`, `faq.md` `7288b098bd`, `artifacts/next_cycle_inputs.md`
  `f4a4f92dfa`. These match the documentation record's table.
- Sources for the notes: step 4's records at `aa4a5c3` (present locally; its
  `STATE.md` reads `SIGNED_OFF`), the step 4 final review's R56 to R60 there,
  commits `06be310` and `73be7ed`, tag `v0.5.0`, PyPI and the docs site.
- Environment: macOS, Python 3.13.9 from `.venv` (installed from `uv.lock`),
  Node and pnpm from the docs' lock file.
- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist).
- Excluded: the STANDARDS install files in the range (`AGENTS.md`, `CLAUDE.md`,
  `.codex/hooks.json`, `.claude/`, `.agents/`, `.standards/`), which are
  framework files removed on uninstall. `CHANGELOG.md` and the version in
  `pyproject.toml` belong to the release pull request, as the scope says.
- Session and model: this review ran in a chat opened with the Reviewer skill
  alone, holding none of the scope, design, implementation, test or
  documentation work. The client gives no session metadata, so freshness is not
  machine-certified. The models that produced the earlier records are not
  recorded, so whether this review used a different model is unknown.

## Contract and Evidence Assessment

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| `AC-001` / field lists; no `max_usd` from `estimate`, `aestimate` or a run's confirmation | Tester E5 and `test_an_estimate_and_a_run_s_confirmation_hold_no_maximum_cost`; implementation review R3, R5; FR3 | Supported. Code and tests are byte-identical to what Tester and the implementation review assessed, and FR3 passes on them. |
| `AC-002` / no maximum calculation | Implementation review R4 and its diff reading; FR4 | Supported. `git grep max_usd` finds only the notes' record of the removal. Unchanged since the implementation review. |
| `AC-003` / remaining fields equal 0.5.0 | Tester E5 (341 cases), implementation review R5 (36 cases); FR3 | Supported. Inputs unchanged, so that evidence still applies. |
| `AC-004` / priced line | Tester's full-line CLI assertions and E6; FR3; Documenter C4 | Supported. The docs' example lines match the template: FR1 shows each changed line drops only ", at most $Y". |
| `AC-005` / unpriced, reused and spend lines | Tester evidence and the implementation review's inspection of the reused line | Supported. Unchanged since the implementation review. The docs do not show the unpriced line, as in 0.5.0. |
| `AC-006` / `max_cost` as in 0.5.0 | Tester E9, implementation review R6; FR1 | Supported. The docs' "Set a spending limit" section is unchanged. The `assembly.md` sentence on the spend held matches `SpendGuard.reserve` and `LedgerModel._upper_bound` (input plus `max_tokens` of output, held while the request runs and its answer is recorded). |
| `AC-007` / docstrings and comments | Implementation review R4; FR4 | Supported. Unchanged since the implementation review. |
| `AC-008` / reference pages | Implementation review R2; FR2 | Supported. The pages are unchanged since R2 showed regeneration leaves the tree clean, and the site builds from them. |
| `AC-009` / hand-written pages describe the expected cost and the request count, no maximum; line format of `AC-004`; Python examples use existing fields; spend held alone where it was paired with the maximum; site builds with links checked | FR1 reading of each changed page against `costs/budget.py` and `pipeline/runner.py`; FR2 build and link check; FR4 greps; FR5 markdownlint; Documenter C3 to C5 | Supported. Each example line is 0.5.0's line with ", at most $Y" removed. The new "Up to N requests" bullet matches `requests_max` (`check_retries + 1` attempts for each agent, provider retries not counted). The assembly paragraph matches `estimate_assembly`: a quarter of each possible chain in the likely cost, each possible chain and, with page-break verification's verifier on, each possible decision in the request count, and the outline's PDF at `min(3,000, pdf_tokens_per_page)`. The Python examples use `expected_usd`, `requests_max`, `verifier`, `pages` and `breaks`, which exist. `assembly.md` and `costs.md` describe only the spend held against `max_cost`. |
| `AC-010` / notes describe no maximum as computed or shown; request-count and per-request bound notes stay | FR1 reading of the notes diff; FR4 grep of the notes | Supported. Every remaining "maximum" or "at most" in the notes is the record of the removal, 0.5.0's "at most $18.65" naming that version, the request count, a model's output-token limit, "at most once per run", or a measured answer size. The Risks entry now gives the spend held for each assembly request (128,000 output tokens, $2.56 at Claude Opus 5.5's price), which matches the per-request bound. |
| `AC-011` / user decision recorded | Notes lines 151 to 168, under **User decisions that apply to later steps** | Supported. The block records no maximum, the reason in the user's words, that the request count and `max_cost` stay, no replacement figure, and the date 2026-12-03. |
| `AC-012` / 0.5.0 entry names pull requests 31 and 32, tag `v0.5.0` and the records commit | Notes lines 27 to 30; FR6 | Supported. `aa4a5c3` is the parent of pull request 31's head `4c07ea0` and holds step 4's signed-off records; the entry's form matches the 0.4.0 entry. |
| `AC-013` / CAPS Grade 3 result and acceptance added; item leaves **Loose ends** | Notes lines 1092 to 1111 against step 4's final review R57 to R60 at `aa4a5c3` | Supported. Every figure (36 requests, $5.14, 4 minutes 18 seconds, 1,680 units, 32,344 and 396,023 tokens, $2.63, 2,774 and 2,357, 78 nodes, 843 heading units) and the acceptance of PDF pages 28–35 and 89–90 on 2026-12-03 match R57 to R60. The item is gone from **Loose ends**, and the Risks entry that pointed to it now points to **Observations left for later**. |
| `AC-014` / 0.5.0 release check removed once confirmed | FR6 | Supported. Pull requests 31 and 32 merged as `06be310` and `73be7ed`, tag `v0.5.0` is `73be7ed`, PyPI's latest is 0.5.0 with a wheel and an sdist, and the docs site names `v0.5.0`. The item is removed. |
| `AC-015` / this cycle listed for 0.5.1; release check in **Loose ends** | Notes lines 31 to 35 and 1115 to 1119 | Supported. The cycle ID, release 0.5.1 and the records' location are named; **Loose ends** holds the check that release-please proposes 0.5.1 from a `fix:` title not marked breaking. |

Tester's evidence is the formal acceptance evidence for `AC-001` to `AC-008`;
Documenter's checks C1 to C7 are its evidence for `AC-009` to `AC-015`. FR1 to
FR6 below are Reviewer diagnostics that confirm both and do not replace them.

## Checks and Results

All run from the repository root on 2026-12-03 against `5ea3907`, with only
this report untracked.

- FR1 Reading: `git diff eb9f143 HEAD -- docs/ artifacts/next_cycle_inputs.md`,
  each changed passage checked against `estimate_*` and `estimate_run` in
  `costs/budget.py`, `SpendGuard.reserve`, `LedgerModel._upper_bound`, the
  `check_retries` and `max_output_tokens` settings in `config/schemas.py`, and
  the surrounding text of each page.
- FR2 `pnpm run build` then `node scripts/check-links.mjs` in `docs/`: 37 pages
  built; "Checked local links and fragments in 37 HTML pages.", exit 0, so
  `costs/#set-a-spending-limit` resolves. `grep -rl -E 'max_usd|at most \$'
  --include='*.html' docs/dist`: 0 files.
- FR3 `.venv/bin/pytest --numprocesses auto -q -p no:cacheprovider`: 433
  passed. `.venv/bin/pytest --doctest-modules src -q -p no:cacheprovider`: 52
  passed, 1 skipped.
- FR4
  `git grep -n -I -i -E 'max_usd|at most \$|worst case|worst-case|largest cost|estimate.s maximum|maximum cost|likely and (largest|maximum)|and a maximum|the maximum (counts|assumes)' -- . ':!.standards' ':!.claude' ':!.agents' ':!CHANGELOG.md'`,
  then `git grep -n -I -i -E 'maximum|at most|largest|worst'` over the
  hand-written docs pages and `README.md`:
  hits only in the notes' record of the removal. The hand-written docs and
  `README.md` hold "maximum" only for a model's output-token limit. Added lines
  in `docs`, `src`, `examples` and `README.md` since `1f47420` hold no `AC-` or
  `DEV-` IDs, no dates, no KGForEdGlobal notes and none of the British spellings
  searched for.
- FR5 `.venv/bin/prek run markdownlint-cli2 --all-files` (outside the sandbox,
  which blocks prek's log in `~/.cache`): Passed.
- FR6 `git rev-parse 'v0.5.0^{commit}'`: `73be7ed`. `git log` shows `06be310`
  "feat: assemble document.json and add optional translation (#31)" and
  `73be7ed` "chore(main): release 0.5.0 (#32)"; `.release-please-manifest.json`
  holds `0.5.0`. `https://pypi.org/pypi/pydelity/json`: version 0.5.0, wheel
  and sdist uploaded 2026-12-03 19:27 UTC. `https://idinsight.github.io/pydelity/`
  names `v0.5.0`, and `/guides/assembly/` returned 200. `git log -1 aa4a5c3`
  and `4c07ea0`: the step 4 sign-off commit and the uninstall commit above it.
- `node .standards/bin/check.mjs`: passed at entry and before the handoff.
- Reused evidence: Tester's E1 to E9 and the implementation review's R1 to R6
  still apply, because `src`, `tests`, `examples`, `scripts` and the reference
  pages have no diff since `eb9f143`, and the contract blobs are unchanged.

## Findings

No material findings.

The no-backwards-compatibility preference was checked: the docs and notes add
no alias, deprecation note or fallback for `max_usd`, and the code holds none.

## Questions, Limitations, and Later Dependencies

- Later dependencies: `NONE`. The implementation review's dependencies
  `AC-009` to `AC-015` on Documenter are resolved by the evidence in their rows
  above.
- The example lines for page extraction, page-break verification, assembly and
  translation were not regenerated from a real run (Documenter C4). Their
  likely costs rest on `AC-003`'s evidence that expected costs are unchanged,
  and FR1 confirms the only change to each is the removed maximum. This does not
  prevent assessing the gate.
- No paid provider was called.
- The 0.5.1 release check can be done only after the merge; it is recorded in
  **Loose ends** as `AC-015` asks.
- No blocking user question.

## Progress and Conclusion

- Inspection is complete for the docs pages, the notes, their sources and the
  code they describe, and the earlier evidence was reconciled against unchanged
  inputs. No area in scope remains unchecked.
- The gate passes. Every current AC has sufficient current evidence, no
  finding, gap, dependency or obligation of this state remains, and the
  records agree with each other and with the repository.
- Plain-language summary: the work can move forward. The maximum cost is gone
  from the code, the estimate lines, the guides, the getting-started page, the
  FAQ and the project notes, and nothing else about the estimate or the
  `max_cost` limit changed. The notes now also record the 0.5.0 release and the
  CAPS Grade 3 result, both checked against their sources. Nothing needs
  fixing. Passing this review does not finish the cycle: synchronization and
  your sign-off come next.
- Next: Synchronizer, under `FULL_DELIVERABLE`.
