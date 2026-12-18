---
title: Command line
description: The pydelity command's argument, options and exit codes.
sidebar:
  order: 2
---

<!-- Generated from pydelity's code by scripts/generate_reference_docs.py. Run `just docs-reference` instead of editing this file. -->

Turn a PDF into faithful, structured JSON.

```sh
pydelity [OPTIONS] [pdf]
```

## Argument and options

- `pdf`: The PDF to process. Overrides pdf in the config file.
- `--config`, `-c` `FILE`: A JSON or YAML file of settings.
- `--language`, `-l` `TAG`: A language of the PDF as a BCP-47 tag, such as en;
  repeat for more.
- `--pages`, `-p` `PAGES`: Pages to extract, numbered from 1, such as 1-5,8; all
  pages if unset.
- `--output-dir`, `-d` `DIR`: The output folder. Default:
  `pydelity-output/<PDF name>`.
- `--model`, `-m` `MODEL`: The model for every step, as
  &lt;provider&gt;:&lt;model-id&gt; with provider anthropic, google or openai.
  If unset, the survey uses anthropic:claude-opus-5-5, page extraction uses
  anthropic:claude-opus-5-5, page-break verification uses
  anthropic:claude-opus-5-5, assembly uses anthropic:claude-opus-5-5,
  translation uses anthropic:claude-opus-5-5, the domain schema uses
  anthropic:claude-opus-5-5 and projection uses anthropic:claude-opus-5-5.
  advanced.extraction.model, advanced.page_breaks.model,
  advanced.assembly.model, advanced.translation.model, advanced.schema.model and
  advanced.projection.model in the config file override it for their step.
- `--max-cost`, `-mc` `USD`: The most the output folder's model requests may
  cost, in US dollars.
- `--overwrite`, `-o`: Redo steps whose outputs could be reused.
- `--recover-obscured`, `-ro`: Allow recovery even of deliberately concealed
  content in this PDF.
- `--no-recover-obscured`, `-nro`: Forbid recovery even if the config grants
  permission.
- `--no-pause`, `-np`: Run every step without stopping after a step that wrote
  new output.
- `--verify`, `-vf`: Have a verifier check each step's answer, at extra cost.
  Page breaks are judged a second time and the two verdicts compared.
- `--styles`, `-st`: Keep the styles printed in the text and the colors behind
  table cells and boxes. Changing it extracts the pages again.
- `--translate-to`, `-t` `TAG`: Translate the text in document.json into this
  language, as a BCP-47 tag such as fr; no translation if unset.
- `--no-plain-text`, `-npt`: Give the text in document.json no new plain
  versions. Plain versions it already holds are kept.
- `--schema`, `-s` `FILE`: A JSON file holding your own domain schema. pydelity
  checks it and maps the document to it instead of proposing a schema.
- `--document-only`, `-do`: End the run once document.json is written, and
  translated with --translate-to, with no domain schema.
- `--schema-only`, `-so`: End the run once the domain schema is made, with no
  projection into domain.json.
- `--yes`, `-y`: Go ahead without asking, even over max_cost (after its
  warning).
- `--verbose`, `-v`: Also show progress and details, such as the settings in
  use.
- `--version`, `-V`: Show the version and exit.
- `-h`, `--help`: Show the options and exit.

## Exit codes

- `0`: The run completed, with or without review issues.
- `1`: The run failed: a provider error, a survey, page extraction, page-break
  verification, assembly, translation, domain schema or projection error, or an
  unexpected error.
- `2`: A setting, the API key, the PDF or a domain schema the user gave is
  invalid.
- `3`: The run stopped at the user's answer, or because input is not a terminal
  and `--yes` was not given.
- `130`: The run was interrupted with Ctrl+C.
