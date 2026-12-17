<!-- STANDARDS
Artifact: REVIEW
Cycle: keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec
ReviewKind: FINAL_DELIVERABLE
-->

# Review Report

`Cycle`: `keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec` `ReviewKind`: `FINAL_DELIVERABLE`
`Status`: `COMPLETE` `User Style`: `tony`

## Assessed Inputs and Scope

- Cycle mode `STANDARD`, completion policy `FULL_DELIVERABLE`. Current
  acceptance set: `AC-002` to `AC-033` and `AC-035` to `AC-039`. `AC-001` and
  `AC-034` are retired and are history only.
- Contract and owner records (git blob hashes, first 12 characters): scope
  `77ed595c720b`, architecture `bf2ca8bef541`, development plan `2b51e50adf5c`
  (`COMPLETE`), verification report `9d412d319180` (`COMPLETE`, `FULL`),
  implementation review `05ec38ec5eef` (`COMPLETE`, on `92e709a`), documentation
  record `ccb7f282fdd9` (`COMPLETE`), `.standards/CONTEXT.md` `02d99ef5a6ef`,
  `artifacts/decisions_and_backlog.md` `be325ecb7f0e`. Every hash the
  documentation record lists for the files it changed matches the committed
  file.
- Repository: `HEAD` `20de61d` on `tz6/issues-to-fix`, a clean tree apart from
  this report. Comparison range `a7c73ad..20de61d` (`a7c73ad` installs STANDARDS
  on release 0.8.0, `2dd74be`, the merge base with `main`). Since the
  implementation review's assessed commit `92e709a`: `91769e4` changes only
  STANDARDS records, and `20de61d` holds Documenter's work. Outside `docs/`,
  `.standards/`, `artifacts/` and `README.md`, `20de61d` changes
  `examples/config.yaml` and `examples/walkthrough.ipynb` (prose), and
  docstrings only in `src/pydelity/extracting/text_layer.py` `4d1f8bd049dc` and
  `src/pydelity/projecting/merging.py` `af462e532e1b` (a paragraph moved, a
  paragraph turned into a bullet, "not alike" to "not like"). Neither docstring
  feeds a model request: `_Style` is a `NamedTuple`, not a Pydantic model with
  attribute docstrings. No test, fixture, script, CI file, `pyproject.toml` or
  `uv.lock` changed since `92e709a`.
- Documentation assessed: the 16 reference pages and 14 guide, start and FAQ
  pages the record lists, `README.md` `25b193137f09`, `examples/config.yaml`
  `a8188c8bcf51`, `examples/walkthrough.ipynb` `531c847234dc`. Also read for
  provider lists and stale claims: every other page under
  `docs/src/content/docs/`, `examples/walkthrough.py`, `examples/config.json`
  and `pyproject.toml`'s description.
- Behavior sources checked against the docs: `config/schemas.py` (`styles`, step
  defaults), `config/loading.py` (`_expiry_problem`), `providers/uploads.py`
  (Google upload and wait), `providers/profiles.py` (48-hour expiry),
  `extracting/text_layer.py` and `styles.py` (`_LINE_END_REACH` 2,
  `_COLOR_MARGIN` 32, `_NEAR_BLACK` 48), `extracting/validators.py`
  (`check_fills_differ`, five listed parts), `cli.py` (`--styles`, `-st`),
  `api.py` (`arun` with `**settings`), the inputs records holding `styles`, the
  stream setup in `surveying/llm.py`, `extracting/llm.py` and
  `assembling/llm.py`, and the style wording in `proposing/prompts.py` and
  `projecting/prompts.py`. Real outputs: `pydelity-output/imnci_styles_anthropic`,
  `imnci_styles_gemini`, `imnci_styles_openai` and `imnci_gemini` (IMNCI is a
  public chart booklet; no personal data).
- Project references loaded: `NONE` (no `.standards/project-references/`).
- Session: this conversation holds only this final review, with none of the
  authoring history of the scope, design, code, tests or documentation. The
  authoring sessions' models are not recorded, so no model comparison is made.

## Contract and Evidence Assessment

"Tester" means the formal evidence in the verification report. "Impl review"
means `.standards/docs/reviews/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec/implementation.md`.
"Documenter" means the documentation record. "Reviewer" means this review's own
inspection and diagnostics, which support the review and do not replace Tester's
evidence.

The implementation evidence rests on `92e709a`. Since then only docstrings in
two source files changed, so every behavior row below keeps its evidence, and
this review's rerun of the suite on `20de61d` (619 passed) confirms it still
holds.

| Obligation / criterion | Assessed evidence | Current disposition |
| --- | --- | --- |
| AC-033, AC-005 / pieces to runs, text unchanged | Tester: styled-answer and bad-pieces tests. Impl review: supported. Docs: `page-extraction.md` "Styles and fills" (run fields, code points, no marks, `content` check), `page-json.md` | Supported; docs accurate. The guide's cell example matches `imnci_styles_anthropic/pages/0007.json` byte for byte in its fields |
| AC-002, AC-004 / fills, white as no fill | Tester: styled-answer test, AC-028 runs. Docs: fill rule in `page-extraction.md` and `outputs.md` | Supported; docs match the design's white rule |
| AC-003 / scanned pages | Tester: blank-page test. Docs: "a scanned page gets them too" and OCR'd scans get no hints | Supported |
| AC-006 / hints and their rules | Tester and impl review (`.standards/docs/reviews/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec/implementation.md#F-001` and `#F-002`, both resolved). Docs: `page-extraction.md` "Styles compared with the PDF", `outputs.md`, `verifiers.md`, `extraction-checks.md` | Supported. Margin 32, near-black 48, 2-point line ends, measured pages and the five-part message all match the code |
| AC-007, AC-017 / checks read text only | Tester; impl review | Supported; no user-facing change, so no documentation needed |
| AC-008, AC-009 / joins and fills in `document.json` | Tester; impl review. Docs: `assembly.md`, `outputs.md`, `document-json.md` | Supported; the separator rule and first-page container fill match the design |
| AC-010, AC-011, AC-012 / plain versions, translations, keys | Tester; impl review. Docs: `assembly.md`, `translation.md`, `reruns.md` | Supported; `styles` in `AssemblyInputs`, `PlainInputs` and `TranslationInputs` matches the reuse lists |
| AC-013, AC-014 / pack and windows | Tester; impl review. Docs: `domain-schema.md`, `projection.md` | Supported. Reviewer rebuilt unit `u-p0009-014` of `imnci_gemini` with `unit_line(styles=True)`: keys, stretches and fills match the guide's line, whose texts are shortened as it says. The guides' prompt paraphrases match `proposing/prompts.py:110` and `projecting/prompts.py:216` |
| AC-015, AC-016 / `domain.json` strings | Tester; impl review. Docs: `projection.md`, `outputs.md`, `domain-json.md` | Supported. The guide's `DYSENTERY` string equals the string at that pointer in `imnci_gemini/domain.json` |
| AC-018, AC-019, AC-024 / Gemini every step, thinking levels, prompted output | Tester; impl review; real runs | Supported |
| AC-020 / `GOOGLE_API_KEY` | Tester; impl review | Supported |
| AC-021 / Gemini uploads | Tester; impl review. Docs: the 48-hour table row, the expiry check, the wait and the fallback | Supported. `_expiry_problem` checks only the survey's provider, so the guide's "kept 48 hours whatever `expiry_hours` says" holds for other steps on Google |
| AC-022 / pricing, ledger, `max_cost`, estimate | Tester; impl review. `costs.md` unchanged and provider-neutral; its prompt-cache sentence holds, since Gemini 4 caches implicitly (`CONTEXT.md`) | Supported |
| AC-023 / context-window fallbacks | Tester; impl review | Supported |
| AC-025 / page images unchanged | Tester (reused, inputs unchanged); impl review | Supported |
| AC-026 / CI smoke on Gemini | Tester (reused); impl review. Script, stand-in, CI, `pyproject.toml` and `uv.lock` unchanged since | Supported |
| AC-027 / native schema check | Tester: no Gemini request carries a native schema | Not triggered, as the design says |
| AC-028 / IMNCI pages 8 and 27 on three providers | User confirmed on review; Tester inspected the runs | Supported |
| AC-029 / every step on `gemini-4-neon` | User accepted the output as made; Tester inspected it | Supported (N-6 stays a limitation, as the design keeps the run) |
| AC-030 / docs on runs and fills; reference pages match the code | Documenter. Reviewer: generator in a scratch copy of `20de61d`, then the pinned Prettier 3.10.1: all 21 pages byte-identical to the committed ones | Supported. Resolves the impl review's Documenter dependency |
| AC-031 / Gemini naming, models, key; every provider list | Documenter. Reviewer: `models-and-providers.md`, `install.md`, `faq.md`, `README.md`, `index.md`, `cli.md`, `configuration.md`, `cost-jsonl.md`, `uploads-json.md`, `examples/`, `pyproject.toml`; grep for two-provider lists finds one left, the image-limit sentence in `page-extraction.md`, which is correct since Google states no limit | Supported. Resolves the dependency |
| AC-038 / off by default, CLI, file, Python, re-extraction | Documenter. Reviewer: `page-extraction.md` (all three ways), `command-line.md`, `reruns.md`, `cli.md`, `configuration.md`, `examples/config.yaml` (`styles: false`); `--styles`/`-st` at `cli.py:290`, `arun(**settings)` in `api.py` | Supported. Resolves the dependency |
| AC-032 / decisions file | Documenter. Reviewer: new **Styles and fills** and **Gemini models** under **Rules and decisions**, design rule for Google, acceptance note, postponed work under **From the styles and Gemini cycle**, and no **Next cycle** section left | Supported. Resolves the dependency |
| AC-035, AC-036 / setting off | Tester; impl review. Docs say no request mentions styles and outputs keep empty lists and null fills | Supported |
| AC-037 / changing the setting reruns | Tester; impl review. Docs: `page-extraction.md`, `reruns.md` | Supported |
| AC-039 / setting, keyword, CLI flag | Tester; impl review. Docs as AC-038 | Supported |

Technical acceptance criteria in the design map to the same evidence. The
design's documentation needs (code-point offsets, `#rrggbb`, the `google`
prefix, the setting's name, option and re-extraction rule) are all in the docs.

## Checks and Results

All from the repository root on `20de61d`, 2026-12-16, macOS, Python 3.13.9 in
`.venv` (editable install linked to `src/`), pydantic-ai 2.81.0, google-genai
3.10.0, PyMuPDF 2.1.

- `node .standards/bin/check.mjs`: passed, before the review and before the
  handoff.
- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`:
  619 passed, 71 warnings, exit 0. Same count as Tester's and the impl review's.
- `.venv/bin/python -m pytest -q -p no:cacheprovider -p no:randomly --doctest-modules src`:
  124 passed, 1 skipped.
- `ruff check`, `ruff format --check` (155 files), `ty check` and `interrogate`
  (100%) over `examples scripts src tests`: all pass. `interrogate` rewrote its
  badge with identical bytes; the tree stayed clean.
- `.venv/bin/prek run markdownlint-cli2 --all-files`: passed. Run outside the
  sandbox, which blocks prek's log file.
- `pnpm run build` and `pnpm run check-links` in `docs/`: 44 pages built, local
  links and fragments checked with no error.
- Reference pages: `scripts/generate_reference_docs.py` in a scratch copy of
  `20de61d` (`git archive`, session scratchpad, not kept), then Prettier 3.10.1
  from prek's hook environment over the 21 pages. `diff -rq` with the committed
  folder: identical. The only extra entry in the repo's folder is an empty,
  untracked `.claude/.cc-writes` directory left by a tool, which git does not
  track and the site build ignores.
- `examples/walkthrough.ipynb` parses as JSON.
- Scratch Python against real outputs: the `DYSENTERY` string in
  `imnci_gemini/domain.json`, the `CRITICAL ILLNESS` cell in the three
  `imnci_styles_*` page files, and `unit_line(styles=True)` for `u-p0009-014`.
- Not run: real provider requests (none is needed for documentation, and they
  spend the user's keys). The AC-026 smoke run and the AC-025 comparison are
  reused, since none of their inputs changed. Google's own docs were not
  fetched again; the Gemini facts in the guides rest on `CONTEXT.md` (Google's
  docs, 2026-12-15) and the code, and the real AC-028 and AC-029 runs show them
  working.

## Findings

**No material findings.**

## Questions, Limitations, and Later Dependencies

Blocking questions: `NONE`.

Limitations, below the review bar (they do not make the delivered output wrong,
lose money, fail a run, or break a function acceptance relies on):

- The underline rule in `page-extraction.md` and in the decisions file gives the
  2-point line-end condition, which both of the code's routes need, but neither
  mentions the second route (a line PyMuPDF leaves unmarked counts when nothing
  else is drawn at its ends). The guide's sentence states a true necessary
  condition and points to the extraction-checks reference, which gives the exact
  rule.
- The evidence-pack example in `domain-schema.md` shortens its third cell to its
  last line, `► Refer to hospital`. The guide says the texts are shortened.
- The implementation review's limitations (black text on colored pages, split
  near-black counts, matcher false hints N-4, N-5, N-8, mixed OCR pages, dark
  greys, aiohttp upload errors, the Gemini 3.x output cap, N-2, N-3, N-6, N-7)
  are unchanged, since no behavior changed. The guides and the decisions file
  now state each one a user can meet.

Later dependencies: `NONE`. The impl review's Documenter dependencies (`AC-030`,
`AC-031`, `AC-032`, `AC-038`) are resolved by the evidence above.

## Progress and Conclusion

- Inspected: every documentation change in `20de61d` against the code and the
  design, the two source docstring changes, every other page for stale provider
  lists, the reference pages regenerated from the code, the decisions file, and
  the implementation and verification conclusions against the current content.
  Nothing is left to check.
- Gate: passes. Every current AC has current evidence, no finding or material
  gap is open, no dependency remains, and there is no blocking question.
- Next: Synchronizer, under `FULL_DELIVERABLE`. Passing this review does not
  complete the cycle; synchronization and the user's sign-off follow.
- Plain summary: the work can move on. The docs describe styles and fills, the
  `styles` setting and Gemini correctly, the examples in the guides come from
  the real IMNCI runs and match them, and the generated reference pages match
  the code exactly. All 619 tests pass, and the docs site builds with no broken
  link. Two small gaps in wording are noted above and need no fix. No real
  provider run was made in this review.
