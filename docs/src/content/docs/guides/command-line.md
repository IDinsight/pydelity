---
title: Use the command line
description:
  Run pydelity from a terminal or a script, read what it prints and act on its
  exit codes.
---

The `pydelity` command takes one PDF and any options:

```sh
pydelity [OPTIONS] [pdf]
```

Run `pydelity --help` to list the options, or see the
[Command line reference](../../reference/cli/). If the command is not on your
path, `python -m pydelity` runs the same thing.

If you're using uv without a permanent installation, prefix each command with
`uvx`. For example, `uvx pydelity --help` lists the available options.

## Common options

```sh
# Say which languages the PDF is in.
pydelity document.pdf --language en --language ar

# Extract only pages 1 to 5 and page 8.
pydelity document.pdf --pages 1-5,8

# Run every step without stopping in between.
pydelity document.pdf --no-pause

# Use an OpenAI model. It needs OPENAI_API_KEY.
pydelity document.pdf --model openai:gpt-6.2-astra

# Use a Gemini model. It needs GOOGLE_API_KEY.
pydelity document.pdf --model google:gemini-4-neon

# Keep the text's bold, italics, underline, strikethrough and color, and the
# colors behind table cells and boxes.
pydelity document.pdf --styles

# Have a verifier check each step's answer, at extra cost.
pydelity document.pdf --verify

# Translate document.json into French.
pydelity document.pdf --translate-to fr

# Make no new plain versions. Those document.json already holds are kept.
pydelity document.pdf --no-plain-text

# Map the document to your own domain schema.
pydelity document.pdf --schema my_schema.json

# Stop once document.json is written, with no domain schema.
pydelity document.pdf --document-only

# Stop once the domain schema is made, with no domain.json.
pydelity document.pdf --schema-only

# Let page extraction recover content covered in this PDF, for this run only.
pydelity document.pdf --recover-obscured

# Write the results to a folder of your choice.
pydelity document.pdf --output-dir results/document

# Read the settings from a file, but run on another PDF.
pydelity other.pdf --config report.yaml
```

Options you leave out come from the config file if you give one, and otherwise
from pydelity's defaults. Some settings, such as each step's instructions, have
no option and come only from the config file. See
[Settings and config files](../configuration/).

Read
[Covered and concealed content](../page-extraction/#covered-and-concealed-content)
before you use `--recover-obscured`. Recovered content reaches every later
step's provider and the output files. `--no-recover-obscured` keeps recovery off
whatever the config file says.

## Six runs or one

By default, the first run on a PDF stops after the survey, so you can check it
before paying for page extraction. The second run reuses the survey, extracts
the pages and stops again, so you can check them before paying for page-break
verification. The third run judges the page breaks and stops again, so you can
check the verdicts before paying for assembly. The fourth run assembles the
document and stops again when assembly asked the model to decide a break, join a
chain or make the outline, so you can check the document before paying for the
domain schema. The fifth run makes the domain schema and stops again when it
wrote a new proposal or mapping, so you can check the schema before paying for
projection. The sixth run fills the domain schema. With `--translate-to`, the
fifth run translates the document and stops again when it made new translations,
and the domain schema and projection follow in the sixth and seventh runs. A run
that has nothing new to check goes on to the next step. Add `--no-pause` (or
`-np`) to do everything in one run.
[Check the survey first](../page-extraction/#check-the-survey-first),
[Check the page files first](../page-breaks/#check-the-page-files-first),
[Check the verdicts first](../assembly/#check-the-verdicts-first),
[Check the document first](../domain-schema/#check-the-document-first) and
[Check the domain schema first](../projection/#check-the-domain-schema-first)
explain why.

## What it prints

By default, pydelity prints only warnings, errors, a notice about concealed
content, the cost estimate and the summary at the end. Add `--verbose` (or `-v`)
to also see each step as it happens: each step's model and effort, what was
measured in the PDF, the survey's verifier outcome, each page's number of items
and review issues, verifier outcome and cost, and each page break's verdict,
review issues, verifier outcome and cost, each of assembly's, translation's, the
domain schema's and projection's requests and answers, and what assembly made.
The outcome is `no verifier` when the verifier is off. With page-break
verification's verifier on, a page break's outcome is `verifier agrees`, or
`verifier differs in 2 places` with the number of differences. A page break's
line looks like this:

```text
Break after page 1 (pages 1 and 2): nothing continues, 0 review issues, no verifier, $0.02 for 1 request
```

Assembly's last lines look like this:

```text
Assembly: 31 units in the reading flow, 0 page-furniture units outside it, 0 decisions, 0 chains (0 split), 2 headings in the outline, 36 texts with a plain version, 0 pieces left out as repeats, 0 verdict values not applied
Assembly: wrote document.json
```

The domain schema's lines say which schema it uses, whether it asks the model
and what it writes:

```text
Domain schema: no saved proposal for these inputs; asking the model
Domain schema: wrote proposal-680d9b83f9c9bd09.json
Domain schema: wrote schema_proposed.json
Domain schema: wrote schema_notes.json
```

Projection's lines say how many windows it sends, whether each answer passed the
checks and what it writes:

```text
Projection: 1 windows, 0 with saved answers, 1 to ask for
Projection window section:u-p0000-001, answer 1, check failures 0, passed the checks
Projection: wrote projection/window-9b1df20cfb72d0f4.json
Projection: published domain.json and domain_coverage.json
```

[Review answers with a verifier](../verifiers/#read-what-the-verifier-found)
lists the verifier outcomes.

The summary's first line lists each step's outcome and cost:

```text
Run completed: survey reused, extraction reused (2 pages selected: 0 extracted, 2 reused), page_breaks reused (1 break: 0 judged, 1 reused), assembly reused (31 units in the reading flow, 0 outside it; outline of 2 headings, reused; 0 plain versions made), translation completed (36 texts into fr: 36 sent, 0 reused, 0 already in it; 36 plain versions made), schema completed (proposed schema; 2 sections mapped, 0 left out; 0 units and boxes placed on their own; 0 issues); ...
```

The domain schema's part names its schema, `proposed schema`, `edited schema` or
`user schema`, how many sections of the outline it maps and leaves out, how many
units and boxes it places on their own (its entries in `parts`), and its review
issues. Projection's part names how many windows it has, asks for and reuses,
how many objects `domain.json` holds, how many places it leaves out in full or
in part, and its review issues. Places that `schema_notes.json` leaves out on
purpose are not counted:

```text
projection completed (1 window, 1 asked, 0 reused; 14 objects; 18 uncited places; 0 issues)
```

Next, the summary counts the review issues by check and lists the first 10, each
with its step, its page number from 1 and its check:

```text
Review issues by check: heading_left_out 1, window_uncited 1, section_uncited 2
  assembly, page 1, heading_left_out
  projection, window_uncited
  projection, page 1, section_uncited
  projection, page 2, section_uncited
See run.json for review details.
```

`run.json` and `report.html` hold each issue's message, with the item or unit it
is about. No review issues doesn't mean that the results are right. See
[How far to trust the results](../outputs/#how-far-to-trust-the-results).

Everything goes to standard error, the cost question included. To save it to a
file with `2>`, add `--yes`. Otherwise the question goes to the file too, and
the command waits for an answer with nothing shown:

```sh
pydelity document.pdf --verbose --yes 2> pydelity.log
```

With `--yes`, pydelity doesn't ask before spending, so check the estimate first,
for example with `pydelity.aestimate`. See [Control costs](../costs/).

The same information is saved in the output folder whatever you choose here.
[Read the outputs](../outputs/) covers where.

## Run it in a script

pydelity asks before it spends money. When its input is not a terminal, as in a
script, a scheduled job or CI, it can't ask, so it stops with exit code 3
instead. Add `--yes` (or `-y`) to go ahead without asking, and `--no-pause` to
run every step:

```sh
pydelity document.pdf --yes --no-pause --max-cost 10
```

`--yes` covers the work the estimate lists, for the PDF and pages of that run.
It doesn't turn on recovery or verifiers. If the run needs a request outside the
estimate, it stops with exit code 3. Running it again without `--overwrite`
estimates the rest.

With `--yes`, `--max-cost` does not stop the run. If the run could go over it,
pydelity prints a warning and carries on. To stop a script at `max_cost`, call
pydelity from Python instead, where going over it raises an error unless you
allow it. See [Control costs](../costs/).

To run every PDF in a folder on macOS or Linux:

```sh
for pdf in pdfs/*.pdf; do
  pydelity "$pdf" --yes --no-pause || echo "Failed: $pdf (exit code $?)"
done
```

In Windows PowerShell:

```powershell
Get-ChildItem pdfs\*.pdf | ForEach-Object {
    pydelity $_.FullName --yes --no-pause
    if ($LASTEXITCODE -ne 0) { Write-Host "Failed: $($_.Name) (exit code $LASTEXITCODE)" }
}
```

Each PDF gets its own output folder named after its file. Two PDFs with the same
file name in different folders would share one output folder, so give them
different names or set `--output-dir` for each.

## Exit codes

| Code  | Meaning                                                                                                                                                                                                                                                                          | What to do                                                                                                                                                                          |
| ----- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `0`   | The run completed, or paused after a step to be checked. It may still have review issues.                                                                                                                                                                                        | Read the review issues in the report. After a pause, run again without `--overwrite` to go on to the next step                                                                      |
| `1`   | The run failed: the provider returned an error, the survey, a page, a page break, assembly, translation, the domain schema or projection had no usable answer, the assembled document didn't hold every piece of page content once, or a file in the output folder can't be used | Read the error. The [models guide](../models-and-providers/) covers provider errors, and [Damaged or leftover files](../reruns/#damaged-or-leftover-files) covers the output folder |
| `2`   | A setting is invalid, both recovery options are given, `recover_obscured` names another PDF, the API key is not set, the PDF can't be opened, or your domain schema or an edited `schema_proposed.json` fails its checks                                                         | Fix what the error names and run again                                                                                                                                              |
| `3`   | The run stopped: you answered no, input is not a terminal and `--yes` was not given, or the next request was outside the plan you confirmed                                                                                                                                      | Run again without `--overwrite`. In a script, add `--yes` only if you accept the whole plan, including going over `max_cost`                                                        |
| `130` | You pressed Ctrl+C                                                                                                                                                                                                                                                               | Run again without `--overwrite` to continue                                                                                                                                         |

Once the PDF is open and the output folder is ready, a run that stops or fails
still writes `run.json` and `report.html`, and keeps whatever it finished,
including every page file, verdict file and model answer of assembly,
translation, the domain schema and projection already written. To go on from
there, run the same command again without `--overwrite`, and with
`overwrite: false` if your config file turns it on. A run with `overwrite` on
redoes and pays for every step, including the ones that finished. With `--yes`,
it does so without asking. See
[After a run that stopped or failed](../reruns/#after-a-run-that-stopped-or-failed).

A settings error found before the output folder is ready writes no `run.json` or
`report.html`. These include a `--pages` value past the PDF's last page, a
`recover_obscured` digest for another PDF, and a domain schema of yours or an
edited `schema_proposed.json` that fails its checks. An output path that can't
be used, such as one that runs through a file, writes neither file and ends with
exit code `1`.
