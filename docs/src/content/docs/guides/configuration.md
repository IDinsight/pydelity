---
title: Settings and config files
description:
  Keep pydelity's settings in a JSON or YAML file, and learn which setting wins
  when the same one is given twice.
---

pydelity's settings can be given in three places:

- as a command-line option, such as `--model` or `--max-cost`
- as a keyword argument to a Python function, such as `model=` or `max_cost=`
- in a JSON or YAML config file

The settings under `advanced`, such as each step's instructions, have no
command-line option. Set them in a config file or from Python.

The [Configuration reference](../../reference/configuration/) lists every
setting with its type, default and meaning.

## Start from an example file

The repository's
[`examples/`](https://github.com/IDinsight/pydelity/tree/main/examples) folder
holds `config.yaml` and `config.json`, beside the walkthrough notebook and
script described in
[Use pydelity from Python](../python/#walk-through-every-step). Each config file
sets `pdf`, which has no default, to `document.pdf`, and lists every other
setting at its default value, with the YAML file explaining each one in a
comment. Each also holds a placeholder price under `advanced.models`, for a
model ID that doesn't exist, to show the format. Copy one next to your PDFs,
delete the settings you don't need to change, including the placeholder price,
and edit the rest.

A small config file might look like this:

```yaml
# report.yaml
pdf: reports/annual-report-2025.pdf
languages: [en, fr]
pages: 1-20
max_cost: 20
advanced:
  survey:
    instructions: >-
      The appendix tables run sideways on landscape pages.
```

Then run:

```sh
pydelity --config report.yaml
```

The same settings as JSON:

```json
{
  "pdf": "reports/annual-report-2025.pdf",
  "languages": ["en", "fr"],
  "pages": "1-20",
  "max_cost": 20,
  "advanced": {
    "survey": {
      "instructions": "The appendix tables run sideways on landscape pages."
    }
  }
}
```

The file must end in `.json`, `.yaml` or `.yml`. A setting pydelity does not
know, such as a misspelled name, is an error rather than being ignored. Never
put an API key in the file. Keys come only from the environment. See
[Models and providers](../models-and-providers/).

## Which setting wins

When a setting is given in more than one place, the most specific one wins:

1. A command-line option or Python keyword argument.
2. The config file.
3. pydelity's default.

For example, `pydelity other.pdf --config report.yaml` runs on `other.pdf`, not
the PDF named in the file, and keeps the file's other settings. The same holds
inside `advanced`: a Python keyword argument that sets one advanced setting
keeps the file's other advanced settings.

`recover_obscured` takes different values in each place. In a config file it is
`false` or the SHA-256 digest of one PDF, so using the file with another PDF is
an error. On the command line and in Python it is a yes or no for the PDF the
call opens. To use a file that names one PDF's digest on another PDF, add
`--no-recover-obscured`, or `recover_obscured=False` in Python. See
[Allow recovery for one PDF](../page-extraction/#allow-recovery-for-one-pdf).

## Relative paths

The `pdf`, `output_dir` and `schema` settings are paths.

- In a config file, a relative path is relative to the folder that holds the
  config file, not the folder you run pydelity from. This lets you keep a config
  file next to its PDFs and run it from anywhere.
- On the command line or in Python, a relative path is relative to the current
  folder.

A path starting with `~` means your home folder in both cases.

When `output_dir` is not set, the output goes to `pydelity-output/<PDF name>/`
in the current folder, where `<PDF name>` is the PDF's file name without `.pdf`.

## Invalid settings

pydelity checks the settings before it opens the PDF or calls a model, and lists
every invalid one at once. For a file with `max_cost: -1` and the misspelled
name `modle`, the command prints:

```text
07:05:40 | ERROR    | 2 invalid settings:
- max_cost: invalid
- (settings): invalid
```

It then exits with code 2. The command leaves out what is wrong, since a setting
can hold private text. For a name pydelity doesn't know, it gives the group that
holds the name, such as `advanced.survey`, or `(settings)` at the top level. In
Python, the `pydelity.ConfigError` gives the reasons too:

```text
2 invalid settings:
- max_cost: Input should be greater than 0 (got -1)
- modle: not a setting pydelity knows
```

Two settings are checked just after the PDF is opened, and still before anything
is sent: a `pages` value that names a page past the end of the PDF, and a
`recover_obscured` digest that belongs to another PDF.

## Advanced settings

Settings under `advanced:` tune each step and how pydelity talks to the models.
Most runs never need them.

| Setting                                        | Default  | What it changes                                                                                |
| ---------------------------------------------- | -------- | ---------------------------------------------------------------------------------------------- |
| `advanced.assembly.check_retries`              | `2`      | How often a model may try again after failing assembly's checks                                |
| `advanced.assembly.concurrent_requests`        | `8`      | How many of assembly's requests run at the same time, from 1 to 32                             |
| `advanced.assembly.effort`                     | `high`   | How hard the model thinks: `low`, `medium` or `high`                                           |
| `advanced.assembly.instructions`               | not set  | What is unusual about the PDF's structure or notation, in your words                           |
| `advanced.assembly.keep_page_furniture`        | `false`  | Keeps page furniture in the reading flow of `document.json`                                    |
| `advanced.assembly.max_output_tokens`          | `128000` | The longest answer a model may give for one request, thinking included                         |
| `advanced.assembly.model`                      | not set  | The model for assembly only, in place of `model`                                               |
| `advanced.assembly.request_timeout_seconds`    | `3600`   | How long to wait for each part of one of assembly's answers                                    |
| `advanced.assembly.verify`                     | not set  | Turns assembly's verifier on or off, in place of `verify`                                      |
| `advanced.extraction.check_retries`            | `2`      | How often a model may try again after failing the page checks                                  |
| `advanced.extraction.concurrent_pages`         | `8`      | How many pages are extracted at the same time, from 1 to 32                                    |
| `advanced.extraction.effort`                   | `high`   | How hard the models think: `low`, `medium` or `high`                                           |
| `advanced.extraction.instructions`             | not set  | What is unusual about the PDF, in your words, for page extraction                              |
| `advanced.extraction.max_output_tokens`        | `128000` | The longest answer a model may give for one page, thinking included                            |
| `advanced.extraction.model`                    | not set  | The model for page extraction only, in place of `model`                                        |
| `advanced.extraction.neighbor_pages`           | `1`      | How many pages on each side of a page its requests show, from 0 to 2                           |
| `advanced.extraction.request_timeout_seconds`  | `3600`   | How long to wait for each part of one page's answer                                            |
| `advanced.extraction.spelling_guide`           | `true`   | Sends a page's stored text as a spelling guide when it is readable                             |
| `advanced.extraction.verify`                   | not set  | Turns page extraction's verifier on or off, in place of `verify`                               |
| `advanced.models`                              | none     | Your own prices for a model                                                                    |
| `advanced.page_breaks.check_retries`           | `2`      | How often a model may try again after failing the page-break checks                            |
| `advanced.page_breaks.concurrent_breaks`       | `8`      | How many page breaks are judged at the same time, from 1 to 32                                 |
| `advanced.page_breaks.effort`                  | `high`   | How hard the models think: `low`, `medium` or `high`                                           |
| `advanced.page_breaks.instructions`            | not set  | What is unusual about the PDF's page breaks, in your words                                     |
| `advanced.page_breaks.max_output_tokens`       | `32000`  | The longest answer a model may give for one break, thinking included                           |
| `advanced.page_breaks.model`                   | not set  | The model for page-break verification only, in place of `model`                                |
| `advanced.page_breaks.request_timeout_seconds` | `600`    | How long to wait for one page-break request                                                    |
| `advanced.page_breaks.verify`                  | not set  | Turns page-break verification's verifier on or off, in place of `verify`                       |
| `advanced.projection.check_retries`            | `2`      | How often a model may try again after failing projection's checks                              |
| `advanced.projection.concurrent_requests`      | `8`      | How many of projection's requests run at the same time, from 1 to 32                           |
| `advanced.projection.effort`                   | `high`   | How hard the model thinks: `low`, `medium` or `high`                                           |
| `advanced.projection.instructions`             | not set  | Which content belongs in which record, in your words                                           |
| `advanced.projection.max_output_tokens`        | `128000` | The longest answer a model may give for one request, thinking included                         |
| `advanced.projection.model`                    | not set  | The model for projection only, in place of `model`                                             |
| `advanced.projection.request_timeout_seconds`  | `3600`   | How long to wait for each part of one of projection's answers                                  |
| `advanced.projection.verify`                   | not set  | Turns projection's verifier on or off, in place of `verify`                                    |
| `advanced.provider_retries`                    | `2`      | Retries after a temporary provider failure, such as a timeout                                  |
| `advanced.schema.check_retries`                | `2`      | How often a model may try again after failing the domain schema's checks                       |
| `advanced.schema.effort`                       | `high`   | How hard the model thinks: `low`, `medium` or `high`                                           |
| `advanced.schema.instructions`                 | not set  | Which records the domain schema should hold, or its language, in your words                    |
| `advanced.schema.max_output_tokens`            | `128000` | The longest answer a model may give for one request, thinking included                         |
| `advanced.schema.model`                        | not set  | The model for the domain schema only, in place of `model`                                      |
| `advanced.schema.request_timeout_seconds`      | `3600`   | How long to wait for each part of one of the domain schema's answers                           |
| `advanced.schema.verify`                       | not set  | Turns the domain schema's verifier on or off, in place of `verify`                             |
| `advanced.survey.check_retries`                | `2`      | How often the model may try again after failing the survey checks                              |
| `advanced.survey.effort`                       | `high`   | How hard the model thinks: `low`, `medium` or `high`                                           |
| `advanced.survey.instructions`                 | not set  | What is unusual about the PDF, in your words, for the survey                                   |
| `advanced.survey.max_output_tokens`            | `128000` | The longest answer the model may give, thinking included                                       |
| `advanced.survey.request_timeout_seconds`      | `3600`   | How long to wait for each part of the survey's answer                                          |
| `advanced.survey.verify`                       | not set  | Turns the survey's verifier on or off, in place of `verify`                                    |
| `advanced.translation.check_retries`           | `2`      | How often a model may try again after failing translation's checks                             |
| `advanced.translation.concurrent_requests`     | `8`      | How many of translation's requests run at the same time, from 1 to 32                          |
| `advanced.translation.effort`                  | `high`   | How hard the model thinks: `low`, `medium` or `high`                                           |
| `advanced.translation.instructions`            | not set  | What the translation should keep or how it should read, in your words                          |
| `advanced.translation.max_output_tokens`       | `128000` | The longest answer a model may give for one batch, thinking included                           |
| `advanced.translation.model`                   | not set  | The model for translation only, in place of `model`                                            |
| `advanced.translation.request_timeout_seconds` | `3600`   | How long to wait for each part of one of translation's answers                                 |
| `advanced.translation.verify`                  | not set  | Turns translation's verifier on or off, in place of `verify`                                   |
| `advanced.uploads.expiry_hours`                | not set  | How long the provider keeps the PDF uploaded for the survey, the outline and the domain schema |

Lowering `effort` or `check_retries` makes a run cheaper and faster, and can
make the answer less reliable. `check_retries` goes from 0 to 5, and
`provider_retries` from 0 to 10. Every step but page-break verification allows
answers of up to 128,000 tokens, since assembly's outline answer lists every
heading in the PDF, the domain schema's answer holds a whole schema and each of
projection's answers fills that schema with one window of the document. A window
holds at most half as many printed characters as projection's
`max_output_tokens`, so a lower value sends more, smaller windows.
[Choose the model](../assembly/#choose-the-model) says when to lower
`advanced.assembly.max_output_tokens`. [Extract pages](../page-extraction/)
covers page extraction's settings, instructions, `styles` and
`recover_obscured`, [Verify page breaks](../page-breaks/) covers page-break
verification's, [Assemble the document](../assembly/) covers assembly's and
`plain_text`, [Translate the document](../translation/) covers translation's and
`translate_to`, [Make the domain schema](../domain-schema/) covers the domain
schema's, `schema` and `document_only`, [Fill the domain schema](../projection/)
covers projection's and `schema_only`,
[Review answers with a verifier](../verifiers/) covers `verify` and each step's
override, [Models and providers](../models-and-providers/) covers retries and
uploads, and [Control costs](../costs/) covers prices.

On the command line, advanced settings can only come from a config file. In
Python, pass them as a nested mapping:

```python
import pydelity

# Only the settings given here change; the rest keep their defaults.
result = await pydelity.arun(
    "document.pdf",
    advanced={"extraction": {"effort": "medium"}, "provider_retries": 4},
)
```
