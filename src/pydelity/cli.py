"""The ``pydelity`` command.

The command parses its options, sets up logging and calls the Python API. The
library does the rest.
"""

# Standard Library
import asyncio
import sys
import warnings

from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Annotated

# Third Party Library
import typer

from loguru import logger

# Package Library
from pydelity import __version__
from pydelity.api import arun_with_questions
from pydelity.costs.budget import SUMMARY_LOG_KEY, SpendDeclinedError
from pydelity.costs.schemas import CostEstimate, MaxCostWarning
from pydelity.errors import (
    BudgetExceededError,
    ConfigError,
    ExitCode,
    MissingApiKeyError,
    PdfError,
    PydelityError,
    PydelityWarning,
    display_message,
    for_display,
)
from pydelity.providers.profiles import (
    DEFAULT_ASSEMBLY_MODEL,
    DEFAULT_EXTRACTION_MODEL,
    DEFAULT_PAGE_BREAKS_MODEL,
    DEFAULT_PROJECTION_MODEL,
    DEFAULT_SCHEMA_MODEL,
    DEFAULT_SURVEY_MODEL,
    DEFAULT_TRANSLATION_MODEL,
)

if TYPE_CHECKING:
    # Third Party Library
    from loguru import Record

_LOG_FORMAT = "<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}"

# Hide local variables in tracebacks because they can hold API keys.
app = typer.Typer(
    add_completion=False,
    context_settings={"help_option_names": ["-h", "--help"]},
    pretty_exceptions_show_locals=False,
)


def _ask(*, question: str, yes: bool) -> bool:
    """Ask a yes-or-no question on the terminal, with no as the default.

    Parameters
    ----------
    question
        The question.
    yes
        Whether ``--yes`` was given, which answers yes without asking.

    Returns
    -------
    bool
        The answer. ``False`` without asking when input is not a terminal and
        ``--yes`` was not given.
    """

    if yes:
        return True
    if not sys.stdin.isatty():
        logger.error(
            "Input is not a terminal, so pydelity cannot ask for confirmation. "
            "Only pass --yes if you accept the full plan, including repeated work "
            "and spending over max_cost."
        )
        return False
    try:
        return typer.confirm(question, default=False, err=True)
    except typer.Abort as error:
        # Typer translates both Ctrl+C and the end of input to Abort.
        if isinstance(error.__context__, KeyboardInterrupt):
            raise KeyboardInterrupt from None
        return False


def _confirm_spend(estimate: CostEstimate, *, yes: bool) -> bool:
    """Ask whether to go ahead and spend, after the estimate has been logged.

    Parameters
    ----------
    estimate
        The cost estimate, already shown in the log.
    yes
        Whether ``--yes`` was given.

    Returns
    -------
    bool
        Whether to go ahead.
    """

    question = "Go ahead with the model requests?"
    if any(step.conditions for step in estimate.steps):
        question = f"This includes the conditional work shown for this run. {question}"
    return _ask(question=question, yes=yes)


def _decide_over_max_cost(warning: MaxCostWarning, *, yes: bool) -> bool:
    """Ask whether to go over ``max_cost``, after the warning has been logged.

    Parameters
    ----------
    warning
        The warning's details, already shown in the log.
    yes
        Whether ``--yes`` was given.

    Returns
    -------
    bool
        Whether the run may go over ``max_cost``.
    """

    return _ask(
        question="The limit change applies only to this plan. "
        "Go ahead, even though this run could go over max_cost?",
        yes=yes,
    )


def _enable_logging(*, verbose: bool) -> None:
    """Send pydelity's log messages to stderr.

    By default only warnings, errors, the cost estimate and the end-of-run summary
    are shown. With ``--verbose`` the log also shows progress and check counts.

    Parameters
    ----------
    verbose
        Whether to show every message.
    """

    warning = logger.level("WARNING").no

    def shown(record: "Record") -> bool:
        """Tell whether a message is shown when ``--verbose`` is not given."""

        return record["level"].no >= warning or bool(
            record["extra"].get(SUMMARY_LOG_KEY)
        )

    logger.remove()
    if verbose:
        logger.add(sys.stderr, format=_LOG_FORMAT, level="DEBUG")
    else:
        logger.add(sys.stderr, filter=shown, format=_LOG_FORMAT, level="INFO")
    logger.enable("pydelity")


def _show_version(value: bool) -> None:
    """Print the version and stop, when ``--version`` is given.

    Parameters
    ----------
    value
        Whether ``--version`` was given.

    Raises
    ------
    typer.Exit
        After printing the version.
    """

    if value:
        typer.echo(f"pydelity {__version__}")
        raise typer.Exit


@app.command(help="Turn a PDF into faithful, structured JSON.")
def _pydelity(  # noqa: PLR0913, PLR0917 - Typer makes each parameter an option
    pdf: Annotated[
        Path | None,
        typer.Argument(
            help="The PDF to process. Overrides pdf in the config file.",
            show_default=False,
        ),
    ] = None,
    config: Annotated[
        Path | None,
        typer.Option(
            "--config",
            "-c",
            help="A JSON or YAML file of settings.",
            metavar="FILE",
            show_default=False,
        ),
    ] = None,
    language: Annotated[
        list[str] | None,
        typer.Option(
            "--language",
            "-l",
            help="A language of the PDF as a BCP-47 tag, such as en; repeat for more.",
            metavar="TAG",
            show_default=False,
        ),
    ] = None,
    pages: Annotated[
        str | None,
        typer.Option(
            "--pages",
            "-p",
            help="Pages to extract, numbered from 1, such as 1-5,8; all pages if "
            "unset.",
            metavar="PAGES",
            show_default=False,
        ),
    ] = None,
    output_dir: Annotated[
        Path | None,
        typer.Option(
            "--output-dir",
            "-d",
            help="The output folder.",
            metavar="DIR",
            show_default="pydelity-output/<PDF name>",
        ),
    ] = None,
    model: Annotated[
        str | None,
        typer.Option(
            "--model",
            "-m",
            help="The model for every step, as <provider>:<model-id> with provider "
            "anthropic, google or openai. If unset, the survey uses "
            f"{DEFAULT_SURVEY_MODEL}, page extraction uses "
            f"{DEFAULT_EXTRACTION_MODEL}, page-break verification uses "
            f"{DEFAULT_PAGE_BREAKS_MODEL}, assembly uses {DEFAULT_ASSEMBLY_MODEL}, "
            f"translation uses {DEFAULT_TRANSLATION_MODEL}, the domain schema uses "
            f"{DEFAULT_SCHEMA_MODEL} and projection uses {DEFAULT_PROJECTION_MODEL}. "
            "advanced.extraction.model, advanced.page_breaks.model, "
            "advanced.assembly.model, advanced.translation.model, "
            "advanced.schema.model and advanced.projection.model in the config file "
            "override it for their step.",
            metavar="MODEL",
            show_default=False,
        ),
    ] = None,
    max_cost: Annotated[
        str | None,
        typer.Option(
            "--max-cost",
            "-mc",
            help="The most the output folder's model requests may cost, in US dollars.",
            metavar="USD",
            show_default=False,
        ),
    ] = None,
    overwrite: Annotated[
        bool | None,
        typer.Option(
            "--overwrite",
            "-o",
            help="Redo steps whose outputs could be reused.",
            show_default=False,
        ),
    ] = None,
    recover_obscured: Annotated[
        bool,
        typer.Option(
            "--recover-obscured",
            "-ro",
            help="Allow recovery even of deliberately concealed content in this PDF.",
        ),
    ] = False,
    no_recover_obscured: Annotated[
        bool,
        typer.Option(
            "--no-recover-obscured",
            "-nro",
            help="Forbid recovery even if the config grants permission.",
        ),
    ] = False,
    no_pause: Annotated[
        bool | None,
        typer.Option(
            "--no-pause",
            "-np",
            help="Run every step without stopping after a step that wrote new output.",
            show_default=False,
        ),
    ] = None,
    verify: Annotated[
        bool | None,
        typer.Option(
            "--verify",
            "-vf",
            help=(
                "Have a verifier check each step's answer, at extra cost. Page breaks "
                "are judged a second time and the two verdicts compared."
            ),
            show_default=False,
        ),
    ] = None,
    styles: Annotated[
        bool | None,
        typer.Option(
            "--styles",
            "-st",
            help=(
                "Keep the styles printed in the text and the colors behind table "
                "cells and boxes. Changing it extracts the pages again."
            ),
            show_default=False,
        ),
    ] = None,
    translate_to: Annotated[
        str | None,
        typer.Option(
            "--translate-to",
            "-t",
            help="Translate the text in document.json into this language, as a "
            "BCP-47 tag such as fr; no translation if unset.",
            metavar="TAG",
            show_default=False,
        ),
    ] = None,
    no_plain_text: Annotated[
        bool | None,
        typer.Option(
            "--no-plain-text",
            "-npt",
            help="Give the text in document.json no new plain versions. Plain "
            "versions it already holds are kept.",
            show_default=False,
        ),
    ] = None,
    schema: Annotated[
        Path | None,
        typer.Option(
            "--schema",
            "-s",
            help="A JSON file holding your own domain schema. pydelity checks it and "
            "maps the document to it instead of proposing a schema.",
            metavar="FILE",
            show_default=False,
        ),
    ] = None,
    document_only: Annotated[
        bool | None,
        typer.Option(
            "--document-only",
            "-do",
            help="End the run once document.json is written, and translated with "
            "--translate-to, with no domain schema.",
            show_default=False,
        ),
    ] = None,
    schema_only: Annotated[
        bool | None,
        typer.Option(
            "--schema-only",
            "-so",
            help="End the run once the domain schema is made, with no projection "
            "into domain.json.",
            show_default=False,
        ),
    ] = None,
    yes: Annotated[
        bool,
        typer.Option(
            "--yes",
            "-y",
            help="Accept the displayed plan and allow going over max_cost.",
        ),
    ] = False,
    verbose: Annotated[
        bool,
        typer.Option(
            "--verbose",
            "-v",
            help="Also show progress, request counts and check outcomes.",
        ),
    ] = False,
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            "-V",
            callback=_show_version,
            help="Show the version and exit.",
            is_eager=True,
        ),
    ] = False,
) -> None:
    """Run pydelity on a PDF from the command line.

    Options left out fall back to the config file, then to the defaults.

    Parameters
    ----------
    pdf
        The PDF to process.
    config
        A JSON or YAML file of settings.
    language
        The PDF's languages as BCP-47 tags.
    pages
        The pages to extract, such as ``1-5,8``.
    output_dir
        The output folder.
    model
        The model for every step, as ``<provider>:<model-id>``.
    max_cost
        The spending limit in US dollars, checked when settings are validated.
    overwrite
        Whether to redo steps whose outputs could be reused.
    recover_obscured
        Permit recovery for this PDF.
    no_recover_obscured
        Veto any permission in the configuration.
    no_pause
        Whether to run every step without stopping after a step that wrote new
        output.
    verify
        Whether a verifier checks each step's answer.
    styles
        Whether page extraction keeps the styles printed in the text and the colors
        behind table cells and boxes.
    translate_to
        The language to translate ``document.json``'s text into, as a BCP-47 tag.
    no_plain_text
        Whether to give the text in ``document.json`` no new plain versions.
    schema
        A JSON file holding the user's own domain schema.
    document_only
        Whether to end the run once ``document.json`` is written.
    schema_only
        Whether to end the run once the domain schema is made.
    yes
        Whether to go ahead without asking.
    verbose
        Whether to show progress and details as well as warnings, errors, the cost
        estimate and the summary.
    version
        Whether to print the version and exit instead (handled by `_show_version`).

    Raises
    ------
    typer.Exit
        With exit code 2 when a setting, the API key, the PDF or a domain schema of
        yours is invalid, 3 when the run stops at an answer or because it cannot ask,
        1 when the run fails, or 130 when it is interrupted with Ctrl+C.
    """

    _enable_logging(verbose=verbose)
    # Each warning is logged when it is issued, so Python's own warning output would
    # print it a second time.
    warnings.filterwarnings("ignore", category=PydelityWarning)
    given = {
        "document_only": document_only,
        "languages": language or None,
        "max_cost": max_cost,
        "model": model,
        "output_dir": output_dir,
        "overwrite": overwrite,
        "pages": pages,
        "pause": False if no_pause else None,
        "plain_text": False if no_plain_text else None,
        "schema": schema,
        "schema_only": schema_only,
        "styles": styles,
        "translate_to": translate_to,
        "verify": verify,
    }
    settings = {name: value for name, value in given.items() if value is not None}
    try:
        if recover_obscured and no_recover_obscured:
            raise for_display(
                ConfigError(
                    "Choose only one of --recover-obscured and --no-recover-obscured"
                )
            )
        asyncio.run(
            arun_with_questions(
                pdf,
                config=config,
                confirm=partial(_confirm_spend, yes=yes),
                decide_over_max_cost=partial(_decide_over_max_cost, yes=yes),
                recover_obscured=recover_obscured
                if recover_obscured or no_recover_obscured
                else None,
                **settings,
            )
        )
    except (ConfigError, MissingApiKeyError, PdfError) as error:
        logger.error(display_message(error))
        raise typer.Exit(code=ExitCode.INVALID_INPUT) from None
    except (BudgetExceededError, SpendDeclinedError) as error:
        logger.error(display_message(error))
        raise typer.Exit(code=ExitCode.STOPPED) from None
    except PydelityError as error:
        logger.error(display_message(error))
        raise typer.Exit(code=ExitCode.FAILED) from None
    except KeyboardInterrupt:
        logger.error("Interrupted")
        raise typer.Exit(code=ExitCode.INTERRUPTED) from None
    except Exception:
        logger.error("The run failed unexpectedly.")
        raise typer.Exit(code=ExitCode.FAILED) from None


def main() -> None:
    """Run the ``pydelity`` command (the console script's entry point)."""

    app(prog_name="pydelity")
