<!-- STANDARDS
Artifact: DOCUMENTATION
Cycle: keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec
-->

# Documentation Record

`Cycle`: `keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec`
`Status`: `COMPLETE` `Collaboration`: `AUTONOMOUS` `Target`: `ACTIVE_CHANGE`
`Target Detail`:
`keep-text-styles-and-add-gemini-models-20261216T013851Z-0f64aaec` `User Style`:
`tony`

## Assessed Inputs and Boundary

- Contract and owner records (git blob hash, first 12 characters), where
  `<cycle>` is the cycle ID above:
  - scope `.standards/docs/scope/<cycle>.md` `77ed595c720b`
  - architecture `.standards/docs/specs/<cycle>.md` `bf2ca8bef541`
  - development plan `.standards/docs/development/<cycle>.md` `2b51e50adf5c`
  - verification report `.standards/docs/verification/<cycle>.md` `9d412d319180`
  - implementation review `.standards/docs/reviews/<cycle>/implementation.md`
    `05ec38ec5eef` (`PASS` on `92e709a`, committed in `91769e4`)
  - project context `.standards/CONTEXT.md` `02d99ef5a6ef`
  - `artifacts/decisions_and_backlog.md` before this role's edits `ce4639cf9861`
- Comparison range `a7c73ad..HEAD` (the cycle's work), HEAD `91769e4`, plus this
  role's uncommitted edits listed below. Nothing was staged. The only untracked
  path is this record's folder.
- Behavior sources inspected: `src/pydelity/config/schemas.py` (`styles`, step
  defaults), `providers/profiles.py` (Google profile, thinking levels, 48-hour
  uploads, no image limit), `providers/factory.py` and the step runners
  (streaming everywhere but page-break verification), `extracting/text_layer.py`
  and `extracting/validators.py` (hints, `_COLOR_MARGIN` 32, `_NEAR_BLACK` 48,
  measured pages, five listed items), `extracting/schemas.py`
  (`PageContext.styles`), the inputs records of assembly, plain versions,
  translation, the domain schema and projection (`styles` in each), and the
  plain and translation keys (text, runs, language). Real outputs in
  `pydelity-output/` (`imnci_styles_anthropic`, `imnci_gemini`) supplied the
  guide examples. IMNCI is a public chart booklet with no personal data.
- Generation sources: `scripts/generate_reference_docs.py` (the
  `just docs-reference` body) and the pinned Prettier hook
  (`scripts/format_markdown.mjs`).
- Editing boundary: user and project documentation (`README.md`,
  `docs/src/content/docs/`, prose and comments in `examples/`,
  `artifacts/decisions_and_backlog.md`) and docstrings. No behavior, test,
  configuration value or tooling changed. `CHANGELOG.md` belongs to
  release-please and was not touched.
- Styles: `.claude/skills/documenter/styles/universal.md`, `styles/python.md`
  (docstrings), and the user style `.standards/user-styles/documenter/tony.md`
  `fe0837c6a97b`. Project references: `NONE`.

## Documentation Work and Evidence

Saved outcomes, hashed after final formatting, uncommitted on `91769e4`:

- Reference pages, `docs/src/content/docs/reference/` (16 changed), generated.
  Users reading fields, settings and checks: the `styles` setting and
  `--styles`/`-st`, the `google` provider, 128,000-token and 3,600-second
  defaults, runs and fills in page files, `document.json` and `domain.json`, and
  `styles_differ`/`fills_differ`. AC-030, AC-031, AC-038.
- `guides/page-extraction.md` `d1f7bf007ea9`. "Styles and fills" (turning it on
  from the CLI, YAML and Python, the run fields, a real IMNCI cell, pieces and
  the `content` check, the rerun rule) and "Styles compared with the PDF"
  (measured pages, color rules, known limits). AC-030, AC-038.
- `guides/outputs.md` `641adb8dda65`. Runs and fills in page files,
  `document.json`'s four style lists and fills, `domain.json` strings, and the
  two hints. AC-030.
- `guides/assembly.md` `74942d5c1c41` and `guides/translation.md`
  `43e05269f6e8`. Style lists in the examples, joins keeping runs, plain
  versions and translations with styles, and resending when styles change.
  AC-030.
- `guides/domain-schema.md` `4b04f45f2295` and `guides/projection.md`
  `3d2ee3ce742f`. Stretches and fills in the evidence pack and windows, fields
  for a style's meaning, and a real `domain.json` string with runs and fill.
  AC-030.
- `guides/models-and-providers.md` `9e122cf1f479`. The Gemini prefix, the three
  models, `GOOGLE_API_KEY` (not `GEMINI_API_KEY`), no Vertex AI, effort as
  thinking level, the Gemini 3 output cap, uploads (48 hours, `expiry_hours`,
  processing wait, fallback), image sizes, streaming and timeouts, and what
  `styles` adds to requests. AC-031, AC-030.
- `guides/configuration.md` `c8e2f6a560cb`. Extraction, survey and translation
  at 128,000 tokens and 3,600 seconds, and the `styles` pointer. AC-038.
- `guides/reruns.md` `b470083d1fe2`. `styles` in the page, document and
  translation reuse lists, and changing it re-extracts every page and reruns
  every later step. AC-038.
- `guides/command-line.md` `17bde019129e`. `--styles` and Gemini examples.
  AC-038, AC-031.
- `guides/verifiers.md` `5e5ce036574e`. The hints table gains `styles_differ`
  and `fills_differ`. AC-030.
- `README.md` `25b193137f09`, `index.md` `f08a1daea940`, `faq.md`
  `93a0848486ba`, `start/install.md` `db73fe6ad913`. Every provider list names
  Google Gemini, the key table has a `GOOGLE_API_KEY` row, and the FAQ covers
  Gemini models, Google's 48-hour uploads and styles in what is sent. AC-031,
  AC-038.
- `examples/config.yaml` `a8188c8bcf51` and `examples/walkthrough.ipynb`
  `531c847234dc`. The provider comment and notebook prose name Google. The
  notebook's JSON still parses. AC-031.
- `artifacts/decisions_and_backlog.md` `be325ecb7f0e`. New **Styles and fills**
  and **Gemini models** rules, prompted output for Google under **Design
  rules**, an acceptance note and the review bar, the issue 27 item updated,
  postponed work from this cycle (styles in the report, false hints, aiohttp
  upload errors), and **Next cycle** removed with a pointer to `91769e4`.
  AC-032.
- `src/pydelity/extracting/text_layer.py` `4d1f8bd049dc` and
  `src/pydelity/projecting/merging.py` `af462e532e1b`. Docstring order only
  (DOC-001). AC-030.

The other current ACs are behavior that Tester verified and Reviewer passed (see
the verification report and implementation review). Each one's user-facing
effect is described where named, and none needs a document of its own:

- AC-033, AC-002, AC-003, AC-004, AC-005: runs, fills, scanned pages and literal
  asterisks, in `page-extraction.md` ("Styles and fills") and `page-json.md`.
- AC-006: the style and fill hints, in `page-extraction.md` ("Styles compared
  with the PDF"), `outputs.md`, `verifiers.md` and `extraction-checks.md`.
- AC-007, AC-017: text hints, marker and repeat checks, the enum check and the
  verbatim checks give the same results with or without styles. No user-facing
  change, so no documentation impact.
- AC-008, AC-009: runs and fills in `document.json`, in `assembly.md`,
  `outputs.md` and `document-json.md`.
- AC-010, AC-011, AC-012: styled plain versions and translations and their
  resend rule, in `assembly.md`, `translation.md` and `reruns.md`.
- AC-013, AC-014: stretches and fills in the evidence pack and windows, in
  `domain-schema.md` and `projection.md`.
- AC-015, AC-016: `domain.json` strings' runs and fills, in `projection.md`,
  `outputs.md` and `domain-json.md`.
- AC-018, AC-019, AC-020: naming a Gemini model, effort as thinking level, and
  `GOOGLE_API_KEY`, in `models-and-providers.md`, `install.md` and `faq.md`.
- AC-021, AC-022, AC-023: Gemini uploads and fallback, prices from genai-prices
  (provider-neutral text in `costs.md`, unchanged), and context errors
  (provider-neutral text in `models-and-providers.md`, unchanged).
- AC-024, AC-025, AC-027: prompted output and image sizes, in
  `models-and-providers.md` and `page-extraction.md`. AC-027's native-schema
  request is not needed, since no Gemini request sends a schema natively.
- AC-026: the CI smoke check, internal, no documentation impact.
- AC-028, AC-029: real acceptance runs, no documentation impact. They supplied
  the guides' IMNCI examples and are noted in
  `artifacts/decisions_and_backlog.md`.
- AC-035, AC-036, AC-037, AC-039: the `styles` setting off by default, empty
  fields while off, and re-extraction on change, in `page-extraction.md`,
  `configuration.md` (reference), `reruns.md` and `cli.md`.
- AC-001 and AC-034 are retired.

The implementation review's limitations (black text on colored pages, near-black
counts, matcher false hints, aiohttp, the Gemini 3.x cap) are documented as
limits in `page-extraction.md` and `models-and-providers.md`, or recorded as
postponed work.

## Checks and Applicability

All from the repository root on `91769e4` plus the edits above, 2026-12-16.

- `.venv/bin/python scripts/generate_reference_docs.py`, then
  `.venv/bin/prek exec prettier-markdown -- node scripts/format_markdown.mjs`:
  21 pages written. A second regeneration and format left `git diff`
  byte-identical, so CI's lint diff check holds. `just docs-reference` could not
  take uv's cache lock in the sandbox, so its body ran without uv. Prettier ran
  outside the sandbox, which blocks prek's log file.
- `.venv/bin/prek run markdownlint-cli2 --all-files`: passed.
- `.venv/bin/ruff check`, `ruff format --check`, `ty check` and `interrogate`
  over `examples scripts src tests`: all passed, interrogate 100.0%.
- `.venv/bin/python -m pytest -q -p no:cacheprovider -p no:randomly --doctest-modules src`:
  124 passed, 1 skipped.
- `.venv/bin/python -m pytest -q -n auto -p no:cacheprovider`: 619 passed.
- `pnpm run build` and `pnpm run check-links` in `docs/`: 44 pages built, and
  local links and fragments checked with no error. `pnpm install` was not rerun,
  since `docs/node_modules` was present.
- Inspection: grep across the docs, README and examples for two-provider
  wording, filler words, AC and DEV IDs, dates and role names in shipped files
  found none left. "Anthropic and OpenAI both accept" in `page-extraction.md` is
  about image size limits and is correct, since Google states none.
- `node .standards/bin/check.mjs`: passed.
- No real provider request was made.

## Discrepancies, Dependencies, and Remaining Work

### DOC-001 — new docstring paragraphs displaced generated reference text

`Status`: `RESOLVED` `Owner`: `Documenter`

The generator reads module docstrings by paragraph position. A styles paragraph
added to `extracting/text_layer.py` moved "How text is compared" out of
`extraction-checks.md` and `page-break-checks.md`, and a styles paragraph in
`projecting/merging.py` pushed the object-ID paragraph out of
`projection-checks.md` (AC-030). Fixed by moving the text-layer paragraph after
the comparison paragraph and making the merging paragraph a merge-rule bullet.
The only wording change is "not alike" to "not like". The regenerated pages show
both paragraphs, and the other positional reads match 0.8.0's.

Remaining work: `NONE`. Final review and the cycle's sign-off belong to their
owners.

## Resume and Conclusion

- The full Documenter gate passed for the current inputs. Normal handoff to
  `REVIEWING_FINAL`, Reviewer kind `FINAL_DELIVERABLE`, under
  `FULL_DELIVERABLE`.
- Blocking question: `NONE`.
- On resumption, compare the input hashes above. A change to the code or
  docstrings needs the reference pages regenerated and formatted again.
