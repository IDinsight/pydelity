<!-- STANDARDS
Artifact: SYNCHRONIZATION
Cycle: keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec
-->

# Synchronization Record

`Cycle`: `keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec`
`Status`: `COMPLETE` `User Style`: `NONE`

## Assessed Inputs

- Workflow context: `STANDARD`, `FULL_DELIVERABLE`, `BROWNFIELD`. Forward
  handoff from `REVIEWING_FINAL` (`d6108f2`). Recovery inactive, outstanding
  obligations inactive, `BaselineReconciliation`, `BlockedOn`, `PromotionReason`
  and `PendingVerificationCadence` all `NONE`.
- Owner records, git blob hashes (first 12 characters) at `HEAD` `d6108f2`, each
  equal to the working file and to the identity every later record assessed,
  where `<cycle>` is the cycle ID above:
  - scope `.standards/docs/scope/<cycle>.md` `77ed595c720b`
  - architecture `.standards/docs/specs/<cycle>.md` `bf2ca8bef541`
  - development plan `.standards/docs/development/<cycle>.md` `2b51e50adf5c`
    (`COMPLETE`, DEV-001 to DEV-022 `DONE`, `AFTER_IMPLEMENTATION`,
    `Current Increment` `NONE`)
  - verification report `.standards/docs/verification/<cycle>.md` `9d412d319180`
    (`REVERIFY`, `COMPLETE`, `FULL`, on `572ec7c` plus the test changes later
    committed in `92e709a`)
  - implementation review `.standards/docs/reviews/<cycle>/implementation.md`
    `05ec38ec5eef` (`COMPLETE`, on `92e709a`)
  - documentation record `.standards/docs/documentation/<cycle>.md`
    `ccb7f282fdd9` (`COMPLETE`, edits committed in `20de61d`)
  - final review `.standards/docs/reviews/<cycle>/final-deliverable.md`
    `9f510b9c0f1b` (`COMPLETE`, on `20de61d`)
  - project context `.standards/CONTEXT.md` `02d99ef5a6ef`
  - `artifacts/decisions_and_backlog.md` `be325ecb7f0e`
- Provenance: every record's block names this cycle and its path; both review
  reports carry the kind their path gives. `node .standards/bin/check.mjs`
  passed before this work.
- Comparison range `a7c73ad..d6108f2` on `tz6/issues-to-fix`. `a7c73ad` installs
  STANDARDS on release 0.8.0 (`2dd74be`, the merge base with `main`); the
  cycle's first commit is `38f6d77`. Working tree clean before this record:
  nothing staged, unstaged, untracked or deleted. Since the final review's
  assessed commit `20de61d`, only `d6108f2` (the final review report and the
  `STATE.md` handoff) changed. Since the implementation review's `92e709a`,
  outside `docs/`, `.standards/`, `artifacts/`, `README.md` and `examples/`,
  only docstrings in `src/pydelity/extracting/text_layer.py` `4d1f8bd049dc` and
  `src/pydelity/projecting/merging.py` `af462e532e1b` changed (one paragraph
  moved in each, "not alike" to "not like"), read here in full. No test, script,
  CI file, `justfile`, `pyproject.toml` (version `0.8.0`) or `uv.lock` changed
  since `92e709a`.
- Code and test identities the implementation review and verification report
  name, rechecked at `HEAD`: `src/pydelity/styles.py` `d790e85b7407`,
  `src/pydelity/extracting/validators.py` `8b356669c84a`, and
  `tests/pydelity/extracting/` `conftest.py` `858718f3a771`,
  `test_extraction.py` `4d36e153c829`, `test_text_layer.py` `207f2ecd8c70`,
  `test_validators.py` `e5acf90fa04f`. All match.
- Documentation identities the documentation record lists, rechecked at `HEAD`:
  the 11 guides, `index.md`, `faq.md`, `start/install.md`, `README.md`,
  `examples/config.yaml` and `examples/walkthrough.ipynb` all match. `20de61d`
  changes exactly the files the record names, with the 16 reference pages.
- Real-run evidence, ignored by git (`.gitignore:26`):
  `pydelity-output/imnci_styles_anthropic`, `imnci_styles_openai`,
  `imnci_styles_gemini` (newest file 01:36 to 01:38 UTC on 2026-12-17) and
  `imnci_gemini` (23:18 UTC on 2026-12-16). Each `run.json` is `completed`, and
  the times match the verification report, so the outputs are unchanged since
  they were assessed.
- Environment for this record's checks: macOS, Python 3.13.9 in `.venv`
  (editable install), the versions the final review lists.
- Project references loaded: `NONE` (no `.standards/project-references/`).
- Boundary: this record and the legal `STATE.md` transition are this role's
  writes, not deliverable inputs. `scripts/format_markdown.mjs` names STANDARDS
  but dates from `cb48b8d` on `main`, outside this cycle's change.

## Completion and Evidence References

Each current AC (`AC-002` to `AC-033`, `AC-035` to `AC-039`; 37 in all) is
defined in the scope and appears in the architecture's coverage, the
verification report, the implementation review, the documentation record and the
final review (mechanical cross-check of all five). `AC-001` and `AC-034` are
retired and are history only.

- Behavior ACs, by area: page answers and page files (`AC-033`, `AC-002`,
  `AC-003`, `AC-004`, `AC-005`, `AC-006`, `AC-007`), `document.json` (`AC-008`,
  `AC-009`, `AC-010`, `AC-011`, `AC-012`), the domain schema and projection
  (`AC-013`, `AC-014`, `AC-015`, `AC-016`, `AC-017`), Gemini (`AC-018`,
  `AC-019`, `AC-020`, `AC-021`, `AC-022`, `AC-023`, `AC-024`, `AC-025`,
  `AC-026`, `AC-027`) and the setting (`AC-035`, `AC-036`, `AC-037`, `AC-039`).
  Evidence: verification report, **Acceptance Evidence**, with the
  implementation review's **Contract and Evidence Assessment** and the final
  review's table. It remains applicable: every code and test identity it rests
  on is unchanged at `HEAD`, the only later source change is docstrings that no
  model request reads (`_Style` is a `NamedTuple`, not a Pydantic model), and
  the final review reran the suite on `20de61d`. `AC-027` is not triggered, as
  the architecture's coverage states, since no Gemini request sends a native
  schema.
- `AC-028`, `AC-029`: user-confirmed real runs, unchanged on disk (above).
  `imnci_gemini` predates build steps 12 and 13 and keeps white fills and the
  older hints (verification N-6). It stays applicable because the architecture
  keeps that run as made (the user's choice, 2026-12-16), the user accepted its
  output, and build step 13 leaves IMNCI's measurement unchanged on all 94
  pages. The `AC-002` criterion "no stored fill is `#ffffff`" rests on the
  extraction test and the `AC-028` runs made on `cbe0a23`.
- Documentation ACs (`AC-030`, `AC-031`, `AC-032`, `AC-038`): the implementation
  review's permitted Documenter dependencies, resolved under the same IDs by the
  documentation record and assessed by the final review (reference pages
  regenerated byte-identical, docs build and link check, every provider list).
  The decisions file has no **Next cycle** section and holds **Styles and
  fills**, **Gemini models** and **From the styles and Gemini cycle**.
- Technical acceptance criteria (architecture, **Technical Acceptance
  Criteria**): each maps to the same verification rows, including the three
  `AC-006` criteria added for
  `.standards/docs/reviews/keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec/implementation.md#F-001`
  and `#F-002` there.
- Implementation review applicability: assessed `92e709a`; later changes are
  documentation, records and the two docstrings above, which the final review
  checked against the generated reference pages. Both findings are resolved in
  that report, and no finding is open in either review.
- Final review applicability: assessed `20de61d`, the current deliverable
  content. Only its own report and `STATE.md` changed after it.

Checks run for this record, from the repository root on `d6108f2`:

- `node .standards/bin/check.mjs`: passed (exit 0), before this work.
- `git status --porcelain=v1 --untracked-files=all`: empty.
- `git hash-object` against `git rev-parse HEAD:<path>` for every identity
  above: all equal.
- `git diff 92e709a HEAD -- src tests scripts pyproject.toml uv.lock justfile .github`:
  the two docstring files only, read in full.
- `git log a7c73ad..HEAD` messages: no `BREAKING` footer or `!` marker.
- `git grep` for AC, DEV or DOC IDs and STANDARDS names in `src`, `docs/src`,
  `examples`, `README.md`, `scripts`, `justfile`, `.github` and
  `pyproject.toml`: only the pre-existing formatter above.
- `.venv/bin/python -m pytest -q --numprocesses auto -p no:cacheprovider -p no:randomly`,
  run four times on 12 cores: 618 passed and 1 failed in the first (74.8 s, a
  busier machine), then 619 passed three times (45.4 s, 43.2 s, and 62.0 s
  beside the stress run below). The failure was
  `tests/pydelity/extracting/test_extraction.py::test_no_more_pages_run_at_once_than_the_limit`.
- That test alone, five times: 5 passed. Then 30 times (10 parallel processes of
  3 runs each) beside a full suite run: 27 passed, 3 failed, each with
  `assert 1 == 2` on `mock.max_in_flight`. Every failure saw fewer requests in
  flight than the limit, none more, so `concurrent_pages` was never exceeded.
  See Limitations.

## Discrepancies and Dispositions

`NONE`. Every identity matches what each later record assessed, every completion
claim agrees with the repository, and every current AC and technical criterion
has current evidence.

## Limitations and Remaining Work

- `test_no_more_pages_run_at_once_than_the_limit` fails now and then when the
  machine is busy (above). It dates from `0c7e5ce4` (2026-11-22, on `main`), and
  neither it nor the stand-in's in-flight count
  (`tests/fixtures/mock_providers.py`, the `route == "model"` branch) changed in
  this cycle. It asserts that exactly two of five pages overlap within the
  stand-in's 0.2 s delay; under load the second page's request can start after
  the first has answered. Unrelated to this cycle's acceptance and not a
  delivered-output defect, so it does not block. Whether this cycle made it more
  likely is not established: `main` was not run for comparison. It may fail a CI
  job on the pull request, where a rerun clears it. Fixing it is test work
  outside this cycle's scope.
- The branch has no upstream, so CI has not run on it. Its jobs' commands ran
  locally: this record's suite runs, and the final review's lint, type, doctest,
  reference-page and docs-build checks on `20de61d`.
- Not rerun here: real provider requests (they spend the user's keys; the
  `AC-028` and `AC-029` outputs are unchanged on disk), the docs build and
  reference-page regeneration (inputs unchanged since the final review), and the
  `AC-025` comparison and `AC-026` smoke script (inputs unchanged since Tester's
  runs).
- The implementation and final reviews' limitations (N-2 to N-8, black text on
  colored pages, near-black counts, mixed OCR pages, dark greys, aiohttp upload
  errors, the Gemini 3.x output cap, the two wording gaps) stand as recorded
  there. No input they rest on has changed.
- Blocking question: `NONE`.

## Resume and Synchronization Conclusion

The work can go to user sign-off. The scope, design, plan, verification report,
both reviews, documentation record and context all describe the content at
`d6108f2`, and every identity they assessed is unchanged. Every current AC and
technical criterion has current evidence, the Documenter dependencies the
implementation review left are resolved under the same IDs, and no finding,
discrepancy, dependency or question is open. The full Synchronizer gate passed.
Recovery is inactive with an empty stack, so no return is needed before sign-off
readiness.

The standard completion requirements under `FULL_DELIVERABLE` hold: every role
gate passed, context is valid, `BaselineReconciliation` and
`PendingVerificationCadence` are `NONE`, and outstanding obligations are
inactive. Next state: `AWAITING_USER_SIGNOFF`. Readiness is not acceptance; at
sign-off, recompare the identities above. Any change to the deliverable after
`d6108f2` needs its owners to reassess before sign-off.
