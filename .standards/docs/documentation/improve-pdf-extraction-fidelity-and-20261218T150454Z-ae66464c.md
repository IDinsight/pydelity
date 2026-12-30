<!-- STANDARDS
Artifact: DOCUMENTATION
Cycle: improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c
-->

# Documentation Record

`Cycle`: `improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c`
`Status`: `COMPLETE` `Collaboration`: `AUTONOMOUS` `Target`: `ACTIVE_CHANGE`
`Target Detail`: `active cycle, AC-035` `User Style`: `tony`

## Assessed Inputs and Boundary

- **Contract.** `STANDARD`, `FULL_DELIVERABLE`, AC-001 through AC-035, no
  retired IDs. No outstanding obligations. This pass is the last rerun of
  recovery frame 1 (`REVIEWING_FINAL` to `DEVELOPING`, `RerunThrough`
  `DOCUMENTING`) for
  [F-003](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md#F-003)
  and
  [F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md#F-004)
  of the
  [final review](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md)
  (`0e866d1e3c501140`). It does the work listed under
  [Remaining documentation work](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#remaining-documentation-work)
  in the implementation review. SHA-256 prefixes of the other records read:
  - Scope `3b46a2b06efc5746`, spec `aa5ba83f3892c6d4`, plan `0d0c0ef45f665a14`,
    verification `984e1bc7ac4a7e47`, implementation review `0d97fa987bf480e2`
    (**Limits at `4e66536`** and the earlier limits it retains).
- **Supporting private evidence, read only.**
  `pydelity-output/comparison-42996ec.md` `dcbaa86db67e0b88` and
  `pydelity-output/imnci-variance-42996ec.md` `78805de94cf0d7ff`. They support
  the statements about run-to-run variation, the reach of survey decisions, and
  gaps that coverage can't see. No content of either report or of a private PDF
  is in the documentation.
- **Range.** Behavior is `4e66536`, the reviewed implementation. HEAD is
  `c08dbeb`, which adds only the review and state. The source tree at HEAD is
  `c014fcdd` and the tests tree is `1b3ccd82`. At the start of the session the
  review and state changes in `c08dbeb` were not yet committed. The tree was
  clean before the first edit. Since the last documentation pass (`94d29ff`),
  `c869c91`, `0821471` and `bd4bad7` changed program messages and `685c5fb` and
  `4e66536` changed tests. This correction changes README, seven guide pages,
  the FAQ, one docstring in `src/pydelity/api.py` and the reference page made
  from it. It is uncommitted.
- **Behavior sources.** `src/pydelity`, `scripts/generate_reference_docs.py`,
  `scripts/smoke_installed_wheel.py`, `examples/`, `tests/fixtures/`,
  `docs/astro.config.mjs`, `justfile`, `.github/workflows/ci.yml`.
- **Editing boundary.** Guides, README, example prose and comments, and source
  docstrings. Reference pages only through `just docs-reference` and Prettier.
  No behavior, test, configuration, tooling or directive changed. No new page,
  since a page needs an entry in `docs/astro.config.mjs`.
- **Styles.** Universal, `tony`, Python. Project references `NONE`.
- **Saved outcome**, SHA-256 prefixes:
  - `README.md` `0ee2020b1807b330`
  - `docs/src/content/docs/faq.md` `9868f64f7f341512`
  - `docs/src/content/docs/guides/assembly.md` `ebffcb6483103857`
  - `docs/src/content/docs/guides/command-line.md` `392a8da6ba60149b`
  - `docs/src/content/docs/guides/configuration.md` `52cc11cd63be2b34`
  - `docs/src/content/docs/guides/costs.md` `69e54bce879002fa`
  - `docs/src/content/docs/guides/domain-schema.md` `e5b3aa3e54e38562`
  - `docs/src/content/docs/guides/models-and-providers.md` `c417004f2a228c42`
  - `docs/src/content/docs/guides/outputs.md` `2d88da36d34c77d2`
  - `docs/src/content/docs/guides/page-breaks.md` `02524631f7c8a14f`
  - `docs/src/content/docs/guides/page-extraction.md` `b46b0c841a97efae`
  - `docs/src/content/docs/guides/projection.md` `c3d490133151d42d`
  - `docs/src/content/docs/guides/python.md` `2796b9dc620c4218`
  - `docs/src/content/docs/guides/reruns.md` `38116ab10b0f45c1`
  - `docs/src/content/docs/guides/translation.md` `f3b7ce2a74254f69`
  - `docs/src/content/docs/guides/verifiers.md` `ab68542600fecade`
  - `docs/src/content/docs/index.md` `9e44ce75dd2c4108`
  - `docs/src/content/docs/reference/domain-coverage-json.md` `0bfba1d16e9fe633`
  - `docs/src/content/docs/reference/extraction-checks.md` `d143c957e9e5387e`
  - `docs/src/content/docs/reference/page-json.md` `25ecb3193e3643c0`
  - `docs/src/content/docs/reference/python-api.md` `2269f8defabd1f0e`
  - `docs/src/content/docs/start/first-survey.md` `8edab38b728a0fda`
  - `docs/src/content/docs/start/install.md` `42ec38fa652eab86`
  - `examples/config.yaml` `9f560280d328dc85`
  - `examples/walkthrough.ipynb` `306b7b74375655da`
  - `src/pydelity/api.py` `e12834588c7520ec`
  - `src/pydelity/extracting/validators.py` `0199f4d10fa3cbd3`
  - `src/pydelity/pipeline/schemas.py` `da89f02584888c19`
  - `src/pydelity/projecting/schemas.py` `1614a8f1d29135aa`
  - `src/pydelity/report/html.py` `80ac4bd8f1198573`

## Documentation Work and Evidence

Audience is a person who runs pydelity from the command line, a config file or
Python, and a developer who reads its output files. All rows are saved and
inspected.

### AC-035

| Need                                                                                      | Where                                                                                                                                                             | Evidence                                                                                                                                   |
| ----------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| Clean install                                                                             | `start/install.md`, README                                                                                                                                        | Wheel built and installed in a fresh environment, 19 of 19 stand-in checks. Made before the docstring edits, which change no code          |
| First run through all steps                                                               | `start/first-survey.md`, `index.md`                                                                                                                               | Stand-in walk W                                                                                                                            |
| CLI options, output, exit codes                                                           | `guides/command-line.md`                                                                                                                                          | W, and settings errors S                                                                                                                   |
| JSON and YAML configuration                                                               | `guides/configuration.md`, `examples/config.*`                                                                                                                    | Both files load, agree and match the defaults. S                                                                                           |
| Async and sync Python, errors, `load`                                                     | `guides/python.md`, README                                                                                                                                        | 39 Python blocks compile with real names and keywords. Load, coverage and estimate blocks run on W                                         |
| Recovery off by default, permission, second image, storage, later providers, reading back | `guides/page-extraction.md` **Covered and concealed content**, linked from every entry page                                                                       | Source of the permission checks and notices, four permission tests, S. No supplement was made in W or S                                    |
| Original PDF sent with recovery off, no redaction or cleaning                             | The same section, `models-and-providers.md`, `assembly.md`, `domain-schema.md`, FAQ, README                                                                       | Request construction in source, notice text in W                                                                                           |
| Field types, hints, headings, unplaced boxes                                              | `guides/page-extraction.md`, `assembly.md`                                                                                                                        | Checks and prompts in source                                                                                                               |
| Citations, support, partial quotes, states, marks, conflicts, gaps, `2.500` (O-4)         | `guides/projection.md`                                                                                                                                            | Offline experiments for each row of the example table                                                                                      |
| Estimates, conditional counts, cache assumptions, unknown costs, limits                   | `guides/costs.md`, `verifiers.md`                                                                                                                                 | Offline estimates on the public 1965 1040A. The line that called a conditional count a maximum is gone                                     |
| Interruptions, repeated charges, resume, refresh (O-2, O-9, O-12, O-13, O-17)             | `guides/reruns.md`, with the restart advice in `command-line.md`, `costs.md`, `python.md`, `models-and-providers.md`, FAQ, `first-survey.md` and the step guides  | Source, W, an edited answer file in each of the four answer folders, which stopped the run with nothing sent, R1 to R8 and M1 to M12 below |
| Overwrite risk to an edited schema, and the pages it needs                                | `domain-schema.md` **Edit the proposed schema** and **Keep your edit when you use overwrite**, `reruns.md`, `python.md`, FAQ, README, `apropose_schema` docstring | Source, error texts, R1, R3, R5, R6 and M3 to M12 below                                                                                    |
| Column alignment within a joined row (Q-1), fields inside table cells (O-14)              | `assembly.md`, `page-extraction.md`                                                                                                                               | Source                                                                                                                                     |
| Reference, with O-10                                                                      | 21 generated pages                                                                                                                                                | `just docs-reference`. No `ForwardRef` left. Field descriptions added for `domain_coverage.json`                                           |

### Requested explanations

| Point                                               | Main place                                           | Repeated briefly in                                                  |
| --------------------------------------------------- | ---------------------------------------------------- | -------------------------------------------------------------------- |
| Models decide, code prepares, keeps and checks      | `guides/outputs.md` **How far to trust the results** | README, `index.md`, FAQ                                              |
| Runs can differ, and the survey reaches every step  | `outputs.md` **Two runs can differ**                 | README, `index.md`, FAQ, `first-survey.md`, `reruns.md`, walkthrough |
| Measurements are hints, a verifier is a second look | `outputs.md`, `verifiers.md`                         | `index.md`, FAQ                                                      |
| No gaps is not proof of a complete extraction       | `projection.md` **The coverage report**              | `outputs.md`, `index.md`, FAQ, walkthrough, reference                |
| Compare the PDF, text, citations and issues         | `outputs.md` **Check the results against the PDF**   | README, `index.md`, FAQ, `first-survey.md`                           |

### Other acceptance conditions

Their acceptance evidence stays with Tester and Reviewer. This table says only
where a user reads about each one, or why no documentation is needed.

| Condition                      | Documentation                                                                                                                                                                |
| ------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| AC-001, AC-002                 | None. They concern how the design was compared and justified.                                                                                                                |
| AC-003                         | `page-extraction.md` **Allow recovery for one PDF**, `configuration.md`, `command-line.md`, `python.md`.                                                                     |
| AC-004                         | The notice is described in `page-extraction.md`, `command-line.md` and `first-survey.md`.                                                                                    |
| AC-005                         | `page-extraction.md`, separate results folder and what recovery off still sends.                                                                                             |
| AC-006, AC-007                 | `page-extraction.md` **What recovery does**, with when no second image can be made. The private examples in the conditions are not published.                                |
| AC-008, AC-009                 | `verifiers.md` and `page-extraction.md`, marked page copies, and **Boxes that can't be placed**.                                                                             |
| AC-010, AC-011                 | `page-extraction.md` on a table's `readings`, `projection.md` on the `reading` form.                                                                                         |
| AC-012, AC-013                 | `assembly.md` on a cell's figures and `unresolved_figures`, `projection.md` on `figure_link`.                                                                                |
| AC-014, AC-015                 | `domain-schema.md` on what the model is sent, `assembly.md` on headings left out, containers and `container_ancestry`.                                                       |
| AC-016                         | `page-extraction.md` on field types, `domain-schema.md` on the evidence sent.                                                                                                |
| AC-017                         | `domain-schema.md` on proposed, edited and supplied schemas, `projection.md` on its checks.                                                                                  |
| AC-018, AC-019, AC-020, AC-021 | `projection.md` **The coverage report**, `outputs.md`, the coverage reference.                                                                                               |
| AC-022                         | None beyond `start/install.md`. The package installs its own dependencies.                                                                                                   |
| AC-023                         | `models-and-providers.md`, one account for all three providers and every step.                                                                                               |
| AC-024, AC-025                 | `costs.md`, prices from the installed package, `accounting`, unknown and missing prices. Both `gpt-6.2-astra`, used in the examples, and `gpt-6.3-astra` have a price there. |
| AC-026                         | None. It is a check against private usage records.                                                                                                                           |
| AC-027                         | `costs.md`, `python.md`, `command-line.md`.                                                                                                                                  |
| AC-028                         | `reruns.md`, `domain-schema.md` on edits.                                                                                                                                    |
| AC-029                         | `models-and-providers.md` on strict and non-strict failures, `verifiers.md` on corrections, `outputs.md` on hints.                                                           |
| AC-030                         | `assembly.md`, `page-breaks.md`, `translation.md`, `projection.md`. The existing accounts of joins, captions, styles and variants were checked and still hold.               |
| AC-031                         | No compatibility or migration note, since none exists. The first run in `first-survey.md` gives only a PDF and a key.                                                        |
| AC-032, AC-033                 | None. They concern test evidence. `start/install.md` keeps the supported platforms.                                                                                          |
| AC-034                         | None. It concerns approved live runs. The guides make no accuracy claim.                                                                                                     |

No change was needed in `contributing/`, `need-help.md` or `AGENTS.md`. The
commands and support routes they describe are unchanged.

## Checks and Applicability

Run on macOS with Python 3.13, provider keys removed from the environment, and
local stand-ins for the providers. Repository root unless noted.

| Check                                                                                                      | Result                                                                                 |
| ---------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| `scripts/generate_reference_docs.py` with `.venv/bin/python`, then Prettier 3.10.1                         | Exit 0, 21 pages. A second run changed nothing. Only `python-api.md` differs from HEAD |
| Prettier `--check` and markdownlint-cli2 0.24.2 on README and the site                                     | Pass, 0 issues                                                                         |
| Site build and `scripts/check-links.mjs`, in a scratch copy of `docs/`                                     | Pass, 44 pages, local links and fragments checked                                      |
| Offline suite, loopback only, recovery functions blocked, seed 484                                         | 718 passed in three parallel groups (101, 243, 374) covering all 36 test files         |
| `pytest --doctest-modules src`                                                                             | 124 passed, 1 skipped                                                                  |
| `ruff check`, `ruff format --check`, `ty check`, `interrogate`                                             | Pass, docstrings 100%                                                                  |
| Example notebook tests, in the suite above                                                                 | Pass. The notebook hasn't changed since the last record                                |
| Syntax tree of `src/pydelity/api.py`, docstrings removed                                                   | Same as HEAD                                                                           |
| JSON schemas of 64 answer and verdict models, compared at the first documentation pass                     | Still applies. Since `cc96898` no `schemas.py` file has changed                        |
| All fenced Python, JSON and YAML blocks outside the reference                                              | 40, 15 and 29 parse                                                                    |
| Quoted program messages in `reruns.md` and `domain-schema.md`                                              | Every sentence is in the source, and the runs below printed it                         |
| W: eight CLI runs to a finished translated document, one stand-in provider                                 | Each paused or completed as documented                                                 |
| S: invalid settings, both recovery options, another PDF's digest, `--no-recover-obscured` over that digest | Exit codes and text as documented. No folder made before the digest error              |
| Six-word runs shared with text in `pydelity-output/`                                                       | Only pydelity's own field names, messages and general wording                          |
| `node .standards/bin/check.mjs`, `git diff --check`                                                        | Pass                                                                                   |

- W, S and the wheel install were run at the first documentation pass. The later
  source changes affect only error, warning and summary text, and Tester's
  packaging checks passed on them, so those results still apply.
- The sandbox blocks uv's cache, so `just docs-reference` and
  `just lint-markdown` stop before they start. Their commands ran directly, with
  the same pinned versions. `pnpm install` wasn't run. The packages were already
  installed from the lock file.
- The suite leaves out the ten tests that render or authorize covered content,
  as in the implementation review. No covered content was recovered.
- The suite ran after the last source edit. Only the wording of one paragraph in
  `reruns.md` was reformatted after it, and the site checks ran again.
- Not run: Windows, hosted CI (G-3), links to other sites, live models and the
  recovery of covered content. The stand-ins show what is sent, saved and
  printed. They say nothing about model accuracy, cache hits or bills.

### First correction for the final review

Final review found that the restart advice could buy completed steps again
([F-001](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md#F-001))
and that a guide promised an edit survives a failed `overwrite` run
([F-002](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md#F-002)).
Both were wrong as written. The same advice was also in places the review didn't
list, so every statement about running again, the next run and a kept edit was
checked.

These checks were made at `94d29ff`. R is a set of runs of the command and the
Python functions on the public 1965 1040A scan, in temporary folders, with
scripted local replies. Connections other than to the stand-in and recovery of
covered content were blocked. The money is simulated.

To repeat them, start from **Failed refresh and controls** in the final review
and move the refusal to the step the case names. R3 and R5 also need mapping
replies, made from the proposal's own entries. R4 and R8 set
`advanced.extraction.concurrent_pages` to 1, and R4 changes the second reading
of page 1. R7 starts from a finished run and uses `--max-cost 4`, a yes and then
a no.

| Case                                                           | First run with `overwrite`                                      | Next run without it                                      | Next run with it      |
| -------------------------------------------------------------- | --------------------------------------------------------------- | -------------------------------------------------------- | --------------------- |
| R1. Projection refused, edited schema                          | Exit 1, 8 requests, edit replaced, no copy left                 | 1 request, USD 0.024                                     | 8 requests, USD 0.192 |
| R2. `overwrite: true` in the config file, projection refused   | Exit 1, 8 requests                                              | `overwrite=False` in Python over the file, 1 request     | Same file, 8 requests |
| R3. Proposal refused, edited schema                            | Exit 1, 7 requests, edit kept                                   | 2 requests, maps to the edit. File deleted, new proposal | Not run               |
| R4. Page 2 refused after page 1 was read again                 | Exit 1, new page 1, earlier page 2                              | Completes with new page 1 and earlier page 2             | Not run               |
| R5. `--schema` names a copy of the edit, projection refused    | Exit 1, copy and edited file unchanged                          | 1 request, both still unchanged                          | Not run               |
| R6. `aproject` in Python, projection refused, edited schema    | `ProjectionError`, 8 requests, edit replaced                    | 1 request                                                | Not run               |
| R7. No to the limit question after two requests                | Exit 3, prints `Run pydelity again to continue`, since replaced | 0 requests, completes with the earlier results           | 8 requests, USD 0.192 |
| R8. A new `output_dir` in place of `overwrite`, page 2 refused | Exit 1, 3 requests, first folder unchanged                      | Same command, 6 requests, first folder unchanged         | Not applicable        |

R4 and R7 show a limit the review didn't mention. Turning `overwrite` off avoids
the second charge, but earlier results that the failed run hadn't replaced are
reused, so the refresh may not be complete. `reruns.md` says so and gives R8 as
the way to redo everything and still be able to continue.

The final review's smaller point on `reruns.md` was also corrected. The command
can ask about an unknown earlier charge, so `--yes` isn't the only way on.

### Correction for the changed messages

The program's restart and schema messages changed after the guides quoted them.
The implementation review asked for the three quotations, the need for every
page, and which runs reject an edit. It also found that the `apropose_schema`
docstring said an edited file is never written.

M is a set of runs on the public 1965 1040A scan in temporary folders. They used
the reviewer's
[Local diagnostic setup](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/implementation.md#local-diagnostic-setup),
with a rejected upload lookup (status 404) left out of the request count. All
amounts are simulated. Unless noted, a run has the pause off.

| Case                                                                   | Result                                                                                                                                                                                                  |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| M1. `overwrite` on, no to the limit question                           | Exit 3. Prints the reminder quoted in `reruns.md`                                                                                                                                                       |
| M2. `overwrite` on, projection refused                                 | Exit 1 after 8 requests, no reminder. The next run without it sent 1                                                                                                                                    |
| M3. Edit with an unsupported keyword, or broken JSON                   | Exit 2, 0 requests, file unchanged. Text as quoted in `domain-schema.md`                                                                                                                                |
| M4. The same edit with `document_only`, or with `schema` set           | Not read. Exit 0, edit kept                                                                                                                                                                             |
| M5. The same edit, `overwrite` and page 1 only                         | Exit 0, 2 requests, no new proposal, edit kept. The next ordinary run stopped with 0 requests                                                                                                           |
| M6. After M5 from a config file, the edit fixed and that file left out | 2 requests, mapping and projection. Nothing already paid for was repeated                                                                                                                               |
| M7. After M5, file moved out                                           | 0 requests, proposal restored. Another full `overwrite` sent 8                                                                                                                                          |
| M8. Folder holding only a proposal of unknown origin, then as M5       | File moved out: 6 requests. Another full `overwrite`: 8 (O-17)                                                                                                                                          |
| M9. Page 1, then page 2, both with `overwrite`                         | Two surveys, no `document.json`. The run without it sent 5, no survey or page                                                                                                                           |
| M10. Folder reused for another PDF, edit made for the first            | Exit 2. Naming a copy with `--schema` mapped to it and kept the file. Moving the file out gave a new proposal                                                                                           |
| M11. `apropose_schema` and `aproject`, edited file                     | Kept by an ordinary call, with `schema` set, and with `overwrite` on some pages (returns `None`). Replaced by `overwrite` on every page, with `pause` on or off. `pages=None` overrides the config file |
| M12. Finished folder without `current.json`                            | Exit 2 with the message for an unknown origin. `--overwrite` then exits 1 with 0 requests (DOC-003)                                                                                                     |

Two older sentences were also wrong and are corrected. `page-breaks.md` said
`overwrite` with `pages` set never judges breaks, but `--pages 1-2` on this
two-page scan judged its break. `page-extraction.md` said the report covers only
the selected pages, but it shows every page with a current page file.

## Discrepancies, Dependencies, and Remaining Work

### DOC-001 — check pages leave out `rechecked`

`Status`: `OPEN` `Owner`: `Developer`

`scripts/generate_reference_docs.py:748,761` holds the opening text of the
generated check pages. It says a kept failure is `model_kept` or
`retries_ran_out`. A failure found while checking a saved answer again is
`rechecked`. The assembly check page also doesn't list `container_ancestry`. The
type would be `IMPLEMENTATION`, since the text is in the generator. AC-035 isn't
affected. The field descriptions of the output files name `rechecked`, and
`models-and-providers.md`, `outputs.md` and `assembly.md` explain both. It is a
small gap under the major-only bar the request sets, so it needs no recovery.

### DOC-002 — the stop message leaves out `overwrite`

`Status`: `RESOLVED` `Owner`: `Developer`

The stop message promised reuse without mentioning `overwrite`. `c869c91`
changed it, and M1 shows the new text. It says that paid work starts again with
`overwrite` on, how to turn it off, and what `--yes` accepts. `reruns.md` quotes
it.

### DOC-003 — the unknown-origin error offers `overwrite` where it can't work

`Status`: `OPEN` `Owner`: `Developer`

In a finished folder whose `current.json` is missing, the error in
`src/pydelity/proposing/domain_schema.py:1598` ends by offering
`--overwrite --no-pause`. That run then stops with "Cannot replace an
unrecognized output. Choose a separate output folder." (M12). Nothing is sent or
changed, and the second message gives the right way on. The type would be
`IMPLEMENTATION`. No acceptance condition is affected, since `domain-schema.md`
now says to set a new `output_dir` in this case. It is below the major-only bar
the request sets, so it isn't routed.

### Limits that don't block

- The command names an unknown top-level setting only as `(settings)`. Python
  names it. `configuration.md` says so.
- The error for an edited answer file doesn't name the file (O-13), and with
  `overwrite` it comes after earlier steps are paid for. `reruns.md` says so.
- Figures in the guides are estimates at the prices in the installed package.
  They change with prices, prompts and models.

## Resume and Conclusion

- No pending edit, blocking question or Documenter-owned obligation.
- The guidance that
  [F-003](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md#F-003)
  and
  [F-004](../reviews/improve-pdf-extraction-fidelity-and-20261218T150454Z-ae66464c/final-deliverable.md#F-004)
  asked Documenter to reconcile now matches the program and was checked in the
  saved pages. Their status is Reviewer's to change.
- The target and the full Documenter gate are complete for the inputs above.
  This is the last rerun of frame 1, so the frame closes and work returns to
  `REVIEWING_FINAL`, kind `FINAL_DELIVERABLE`. No source behavior or test
  changed, so nothing else needs to run again first. If a source, example or
  generator file changes, regenerate the reference and repeat the checks for the
  pages that describe it.
