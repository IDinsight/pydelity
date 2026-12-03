<!-- STANDARDS
Artifact: DOCUMENTATION
Cycle: remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204
-->

# Documentation Record

`Cycle`: `remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204`
`Status`: `COMPLETE` `Collaboration`: `AUTONOMOUS` `Target`: `ACTIVE_CHANGE`
`Target Detail`: `active cycle` `User Style`: `tony`

## Assessed Inputs and Boundary

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`, project mode
  `BROWNFIELD`. Entered from `REVIEWING_IMPLEMENTATION` with a `FORWARD`
  handoff; recovery and outstanding obligations inactive.
- Contract and owner evidence, all committed at `HEAD` `eb9f143` (blob ids, 10
  hex digits): scope
  `.standards/docs/scope/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
  `1dd0038782`, design
  `.standards/docs/specs/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204.md`
  `1b09a79745`, development plan `1b97b85638`, verification report `1c3c087ee7`,
  implementation review
  `.standards/docs/reviews/remove-the-maximum-cost-estimate-both-20261203T195017Z-16fad204/implementation.md`
  `71b48b1f96`, context `.standards/CONTEXT.md` `b17dcf2e0d`. These match the
  identities the implementation review recorded. Current acceptance set `AC-001`
  to `AC-015`; no retired IDs.
- Behavior sources at `eb9f143`: tree `src` `7f4ffb51e4`, `examples`
  `2a47268b26`, generated `docs/src/content/docs/reference` `5d4a74128b`;
  `costs/schemas.py` `5fdccc7010`, `costs/budget.py` `5c860d9e14`,
  `pipeline/runner.py` `bdf0f92102`, `assembling/assembly.py` `45382d95e3` (the
  blobs Reviewer assessed). `src` and `examples` were not changed in this phase.
- Range: baseline `1f47420` (0.5.0 plus pull requests 26 to 29) to `eb9f143`,
  plus this phase's uncommitted edits. The working tree was clean at entry.
- Release and step 4 sources (read 2026-12-03): `git fetch origin pull/31/head`
  gave head `4c07ea0`, whose parent `aa4a5c3` is the last commit before
  STANDARDS was uninstalled and holds step 4's records (`STATE.md` there reads
  `SIGNED_OFF`). Step 4's final review at `aa4a5c3`, R56 to R60, holds the CAPS
  Grade 3 run with the 128,000 limit and the user's acceptance. `gh` (run
  outside the sandbox, which blocks its keychain certificate check): pull
  request 31 merged 2026-12-03 19:20 UTC as `06be310` from `tz6/step4`; pull
  request 32 "chore(main): release 0.5.0" merged 19:24 UTC as `73be7ed`; release
  `v0.5.0` published 19:25 UTC; workflow runs at `73be7ed`: Release (jobs "Build
  the release" and "Publish to PyPI" success) and Docs (job "Publish to GitHub
  Pages" success). PyPI JSON for `pydelity`: latest 0.5.0, wheel and sdist
  uploaded 19:27 UTC. The docs site `https://idinsight.github.io/pydelity/`
  returned 200 and names `v0.5.0`; `/guides/assembly/`, new in 0.5.0,
  returned 200. `.release-please-manifest.json` holds `0.5.0`.
- Editing boundary: the hand-written docs site pages (outside `reference/`),
  `README.md` and `artifacts/next_cycle_inputs.md`. Docstrings, comments,
  `examples/` and the generated reference pages were Developer's and were
  checked by Tester and Reviewer (`AC-007`, `AC-008`); none was changed here.
  `CHANGELOG.md` belongs to the release pull request.
- Styles: `.claude/skills/documenter/styles/universal.md`, user style
  `.standards/user-styles/documenter/tony.md` (`fe0837c6a9`, selected in the
  invocation), `.claude/skills/documenter/styles/python.md` (`0903dbe34f`) for
  the Python examples. `references/readme.md` not needed: no README was
  restructured and no API contract document was rewritten.
- Project references loaded: `NONE` (`.standards/project-references/` does not
  exist).

## Documentation Work and Evidence

Saved content (blob ids after formatting):

| File                                          | Blob           |
| --------------------------------------------- | -------------- |
| `docs/src/content/docs/guides/costs.md`       | `f9dbb4751580` |
| `docs/src/content/docs/start/first-survey.md` | `84ed44c48472` |
| `docs/src/content/docs/guides/verifiers.md`   | `e84ae783b227` |
| `docs/src/content/docs/guides/python.md`      | `807517708701` |
| `docs/src/content/docs/guides/assembly.md`    | `132bc71cba7b` |
| `docs/src/content/docs/faq.md`                | `7288b098bd94` |
| `artifacts/next_cycle_inputs.md`              | `f4a4f92dfade` |

- `AC-009`, users reading the guides, start page and FAQ:
  - `guides/costs.md`: the five example estimate lines drop "at most $X"; the
    "At most" bullet is replaced by one for "Up to N requests" (check retries
    and the verifier's requests counted, provider retries not); the note that
    the likely cost changes with `max_output_tokens` only below typical answer
    sizes moves to the "About" bullet; the assembly paragraph describes the
    request count where it described the maximum (possible chains in full,
    possible decisions with page-break verification's verifier on, none in the
    likely cost), and the outline's PDF counts 3,000 tokens a page or the
    provider's lower figure, as `estimate_assembly` does; the Python example
    prints `expected_usd` and `requests_max`. The `max_cost` section, which
    describes the per-request bound, is unchanged (`AC-006`, scope non-goal).
  - `start/first-survey.md`: four example lines drop "at most $X"; the two
    sentences about the maximum now describe the likely cost and the request
    count.
  - `guides/verifiers.md`: the cost comparisons and five example lines drop the
    maximum figures; the likely costs are unchanged.
  - `guides/python.md`: the example prints `estimate.expected_usd` only; the
    `None` note names only `expected_usd`.
  - `guides/assembly.md`: the `max_output_tokens` paragraph names only the spend
    held against `max_cost`, linking to `costs/#set-a-spending-limit`.
  - `faq.md`: "How much does a run cost?" gives the likely cost only.
  - No change needed: `README.md`, `index.md`, `guides/command-line.md` and
    `guides/page-extraction.md` mention only the likely cost or the estimate in
    general (grep below).
  - Behavior checked against `_log_estimate` (priced and unpriced templates),
    `estimate_assembly` and `estimate_survey` in `costs/budget.py`, and
    `StepEstimate`/`CostEstimate` fields, then by C3 and C4 below. The
    likely-cost figures are 0.5.0's, which `AC-003` keeps (Tester E5, Reviewer
    R5); the example lines are 0.5.0's lines with "at most $X, " removed, which
    is the only change `AC-004` makes, and C3 reproduces the two survey lines.
- `AC-010`, the next cycle's agents: `next_cycle_inputs.md` no longer describes
  a maximum cost as something pydelity computes or shows. The step 4 decision
  bullet says "request count" where it said "maximum"; the Risks entry on
  assembly's 128,000 limit now covers only the spend held against `max_cost`
  ($2.56 a request at Claude Opus 5.5's output price, C5); the heuristic entry
  drops "Maximums assume every retry" and the maximum's share of a possible
  chain. The request-bound notes stay. The new decision block quotes 0.5.0's "at
  most $18.65" naming the version, which `AC-010` allows.
- `AC-011`: a "The cost estimate" block under **User decisions** records the
  removal, the user's reason, that the request count and `max_cost` stay, no
  replacement figure, the 0.5.1 `fix:` release, and the date 2026-12-03.
- `AC-012`: the 0.5.0 entry names pull requests 31 and 32, tag `v0.5.0`, and
  commit `aa4a5c3` with `git fetch origin pull/31/head`, in the earlier entries'
  form.
- `AC-013`: **Observations left for later** gains the CAPS Grade 3 run with the
  128,000 limit from R57 to R60 (36 requests, $5.14, 4 minutes 18 seconds, 1,680
  units, the outline's 32,344 output tokens, the overview table and PDF pages
  89–90, the user's acceptance on 2026-12-03). The item leaves **Loose ends**,
  and the Risks sentence that pointed to it now states what the run showed and
  what is still unmeasured.
- `AC-014`: release 0.5.0 confirmed in full (see inputs), so the 0.5.0 release
  item is removed from **Loose ends**.
- `AC-015`: the cycle list names this cycle with its ID, for release as 0.5.1,
  records in the last commit of `tz6/max-cost-removal` before STANDARDS is
  uninstalled; **Loose ends** holds the 0.5.1 release check from the `fix:`
  squash-merge title. "What step 5 builds on" now says the code and reference
  pages describe 0.5.1.
- `AC-001`, `AC-002`, `AC-003`, `AC-004`, `AC-005`, `AC-006`, `AC-007`,
  `AC-008`: no hand-written documentation work. They are implementation,
  docstring and generated-page conditions with Tester evidence and Reviewer
  confirmation in the records above; the docs edits rely on them (`AC-003` for
  the unchanged likely costs, `AC-004` and `AC-005` for the line formats,
  `AC-006` for the unchanged `max_cost` text).
- Nothing was pushed to later steps, so **Pushed to later steps** is unchanged.

## Checks and Applicability

All from the repository root on 2026-12-03, macOS, `.venv` Python 3.13.9, Node
and pnpm from the docs' lock file.

- C1 `.venv/bin/prek exec prettier-markdown -- node scripts/format_markdown.mjs`
  (outside the sandbox, which blocks prek's log in `~/.cache`): formatted the
  edited pages. Its trailing STANDARDS check failed only on this record's
  unfilled template fields while it was being written; rerun before handoff
  (C7).
- C2 `.venv/bin/prek run markdownlint-cli2 --all-files`: Passed, on the final
  content.
- C3 `pnpm run build` then `pnpm run check-links` in `docs/` (after
  `pnpm install --frozen-lockfile`): 37 pages built; "Checked local links and
  fragments in 37 HTML pages.", exit 0, on the final content.
  `grep -rl -E 'max_usd|at most \$' --include='*.html' docs/dist`: 0 files; the
  new survey line is in `start/first-survey/` and `guides/costs/`.
- C4 Spot check of the example lines:
  `echo n | ANTHROPIC_API_KEY=placeholder .venv/bin/pydelity tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf --output-dir $TMPDIR/spot`,
  and again with `--verify`: printed
  `Survey cost estimate: about $0.24 (up to 3 requests to anthropic:claude-opus-5-5)`
  and
  `Survey with its verifier cost estimate: about $0.47 (up to 6 requests to anthropic:claude-opus-5-5)`,
  matching the docs character for character; exit 3, no `cost.jsonl`, nothing
  sent. The later steps' lines need saved outputs from a real run and were not
  regenerated; see the `AC-009` evidence note above.
- C5 The Python examples run as written with no API key against the same PDF
  (`pages="1-2"` in place of `"1-10"`, which the 2-page form rejects):
  `expected_usd` 0.779618; survey, extraction, page breaks and assembly with
  `requests_max` 3, 6, 3 and 9; `hasattr(..., "max_usd")` False for the estimate
  and each step. `price_usage` for `anthropic:claude-opus-5-5` gives 2.56 for
  128,000 output tokens and 0.64 for 32,000.
- C6 Greps: `git grep -n -I -i -E 'maximum|largest|worst|max_usd|at most'` over
  everything outside `.standards`, `.claude`, `src`, `tests`, the reference
  pages, lock files and `CHANGELOG.md`, and over `next_cycle_inputs.md`: what
  remains is the model's output-token maximum, `examples/config.yaml`'s provider
  maximum for uploads, the reference generator's `le` label, "at most once per
  run", the unpriced line's request count, and the notes' record of the removal.
  Added lines in shipped docs hold no workflow IDs, dates or role names.
- C7 `node .standards/bin/check.mjs`: passed at entry; rerun after this record
  was completed, before the handoff.

## Discrepancies, Dependencies, and Remaining Work

`NONE`. No discrepancy was found between the docs, the code and the owners'
evidence. Final review and synchronization of this documentation are the normal
next phases, not dependencies of this gate.

Non-blocking limits: the example lines for page extraction, page-break
verification, assembly and translation were not regenerated from a real run
(C4); their likely costs rest on `AC-003`'s evidence that expected costs are
unchanged. The 0.5.1 release check in **Loose ends** can be done only after the
merge.

## Resume and Conclusion

- Next action: final review (`REVIEWING_FINAL`, `FINAL_DELIVERABLE`). Reconcile
  on resumption: the blob ids above and `HEAD`.
- Blocking question: `NONE`.
- The selected target (the active change) and the full Documenter gate are
  complete. Completion policy `FULL_DELIVERABLE`; nothing is intentionally
  omitted. This is not cycle completion or sign-off.
