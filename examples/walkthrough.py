"""Run every pydelity step on a PDF and print what each step produces.

This script makes the same pydelity calls as ``walkthrough.ipynb`` in this folder, in
the same order and with the same settings. It estimates the cost, runs each step from
the survey to projection, runs the survey through assembly and then every step with
one call each, and prints what the walkthrough cost. ``walkthrough.ipynb`` explains
each step and shows the other options each step takes.

pydelity needs Python 3.13 or later. Install it, set your Anthropic API key in the
``ANTHROPIC_API_KEY`` environment variable, then run the script::

    pip install pydelity
    export ANTHROPIC_API_KEY=[API_KEY]
    python walkthrough.py

With no argument, the script runs on a 1965 U.S. tax return form with two scanned
pages, which the pydelity repository keeps at
``tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf``. To run it on another PDF, pass
the PDF's path::

    python walkthrough.py path/to/document.pdf

pydelity writes each step's results to ``pydelity-output/<PDF name>/`` in the folder
you run the script from. Running the script again reuses the saved results and sends
no model requests for them.
"""

# Standard Library
import asyncio
import json
import textwrap

from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Any

# Third Party Library
import typer

# Package Library
import pydelity

from pydelity import (
    BreakFile,
    CostEstimate,
    DocumentFile,
    DomainFile,
    PageFile,
    PdfSurvey,
    RunResult,
    SchemaNotesFile,
)

# The PDF the script runs on when it is given none, found from the script's folder in
# the pydelity repository.
_DEFAULT_PDF = (
    Path(__file__).parent / "../tests/fixtures/pdfs/irs_form_1040a_1965_scan.pdf"
)

# The settings every call gets, as in the notebook. `translate_to` turns translation
# on, and `pause=False` runs every step without stopping.
SETTINGS: dict[str, Any] = {"pause": False, "translate_to": "fr"}

# Hide local variables in tracebacks because they can hold API keys.
app = typer.Typer(
    add_completion=False,
    context_settings={"help_option_names": ["-h", "--help"]},
    pretty_exceptions_show_locals=False,
)


def _heading(title: str) -> None:
    """Print a heading line that names a step or a run.

    Parameters
    ----------
    title
        The step or run.
    """

    print(f"\n== {title} ==")


def _print_assembly(document: DocumentFile) -> None:
    """Print the document's outline and its first units.

    Parameters
    ----------
    document
        The assembled document.
    """

    print(f"{len(document.units)} units from {document.page_count} pages")
    # A heading in the outline can be a unit of the content or of the page furniture.
    units = {unit.id: unit for unit in [*document.units, *document.furniture]}
    print("Outline:")
    for node in document.outline.nodes:
        heading = units.get(node.unit)
        if heading is None:
            # Assembly keeps an outline that still fails its checks after every retry,
            # and such an outline can name a unit that does not exist.
            print(f"  {node.unit}: names no unit")
            continue
        indent = "  " * (len(heading.section_path_text) + 1)
        # A heading with no text, such as a form field, shows its label instead.
        title = heading.text.text if heading.text is not None else ""
        print(f"{indent}{textwrap.shorten(title, 70) or heading.label}")
    print("The first units:")
    for unit in document.units[:6]:
        shown = unit.text.text if unit.text is not None else ""
        if unit.field is not None and unit.field.prompt is not None:
            shown = unit.field.prompt.text
        if unit.table is not None:
            shown = f"a table with {len(unit.table.rows)} rows"
        print(f"  {unit.id}  {unit.kind:<8} {textwrap.shorten(shown, 60)}")


def _print_breaks(breaks: list[BreakFile]) -> None:
    """Print each page break's verdict, its reason and the items it joins.

    Parameters
    ----------
    breaks
        The verdict files, in break order.
    """

    for page_break in breaks:
        verdict = page_break.verdict
        earlier = page_break.earlier_page_index + 1
        later = page_break.later_page_index + 1
        print(f"Pages {earlier} and {later}: content continues: {verdict.continues}")
        print(" ", textwrap.shorten(verdict.reason, 200))
        for piece in verdict.pieces:
            print(f"  {piece.earlier_item} joins {piece.later_item} ({piece.join})")


def _print_cost(result: RunResult) -> None:
    """Print the requests and their cost by step, from the output folder's ledger.

    Parameters
    ----------
    result
        What `pydelity.load` read from the output folder.
    """

    costs: defaultdict[str, Decimal] = defaultdict(Decimal)
    requests: Counter[str] = Counter()
    for entry in result.ledger:
        # A request to a model pydelity has no price for has no cost, so it counts as 0.
        costs[entry.step] += entry.cost_usd or 0
        requests[entry.step] += 1
    print(f"{'Step':<12} {'Requests':>8}  Cost")
    for step, cost in costs.items():
        print(f"{step:<12} {requests[step]:>8}  {_usd(cost)}")
    total = sum(costs.values(), Decimal(0))
    print(f"{'Total':<12} {len(result.ledger):>8}  {_usd(total)}")


def _print_domain(domain: DomainFile) -> None:
    """Print the start of the filled schema and where its first objects come from.

    Parameters
    ----------
    domain
        The filled domain schema.
    """

    _show_json(domain.value)
    print("Where the first objects come from:")
    for entry in domain.objects[:5]:
        places = ", ".join(citation.place for citation in entry.citations)
        print(f"  {entry.pointer or '/'}: {textwrap.shorten(places, 70)}")


def _print_estimate(estimate: CostEstimate) -> None:
    """Print each step's model and likely cost, the total and what was spent.

    Parameters
    ----------
    estimate
        The cost estimate.
    """

    for step in estimate.steps:
        print(f"{step.name:<12} {step.model:<28} {_usd(step.expected_usd)}")
    print(f"Likely total: {_usd(estimate.expected_usd)}")
    print(f"Already spent in the output folder: {_usd(estimate.spent_usd)}")


def _print_pages(pages: list[PageFile]) -> None:
    """Print how many items each page has and the first few items.

    Parameters
    ----------
    pages
        The page files, in page order.
    """

    for page in pages:
        print(f"Page {page.page_number}: {len(page.items)} items. The first ones:")
        for item in page.items[:6]:
            shown = item.text or ""
            if item.field is not None:
                shown = f"{item.field.prompt} = {item.field.value or '(blank)'}"
            if item.table is not None:
                shown = f"a table with {len(item.table.rows)} rows"
            shown = textwrap.shorten(shown, 60)
            print(f"  {item.id}  {item.kind:<8} {item.label}: {shown}")


def _print_run(result: RunResult) -> None:
    """Print a run's status, how each step ended and what the run cost.

    Parameters
    ----------
    result
        What the run returned.

    Raises
    ------
    RuntimeError
        If the result holds no run record.
    """

    record = _require(result.record, "run record")
    print("Run status:", record.status)
    for step in record.steps:
        print(f"  {step.name:<12} {step.status}")
    print("This run cost:", _usd(record.cost.run_usd))


def _print_schema(notes: SchemaNotesFile) -> None:
    """Print the start of the domain schema and where each section goes.

    Parameters
    ----------
    notes
        The domain schema's notes.
    """

    print("Schema source:", notes.schema_source)
    _show_json(notes.domain_schema)
    print("Where each section goes:")
    for section in notes.sections:
        # A note for an ID that is no section of the outline has an empty heading path.
        # When there is no heading text to show, the line shows the ID instead.
        last = section.heading_path[-1] if section.heading_path else ""
        heading = textwrap.shorten(last, 60) or section.unit
        # A path of "" is the schema's root, and None means the section is left out.
        if section.path is None:
            print(f"  {heading}: left out, {section.reason}")
        else:
            print(f"  {heading}: {section.path or 'the root'}")


def _print_survey(survey: PdfSurvey) -> None:
    """Print the PDF's languages, labels, page numbering and continuation notes.

    Parameters
    ----------
    survey
        The survey.
    """

    profile = survey.profile
    print("Languages:", ", ".join(profile.languages))
    print("Labels:")
    for label in profile.labels:
        print(f"  {label.name}: {textwrap.shorten(label.description, 80)}")
    print("Page numbering:")
    for numbering in profile.page_numbering:
        # Page indexes start at 0, so add 1 for the page numbers a PDF viewer shows.
        first = numbering.first_page_index + 1
        last = numbering.last_page_index + 1
        if numbering.offset is None:
            print(f"  pages {first} to {last}: no printed numbers")
        else:
            print(f"  pages {first} to {last}: {numbering.style} numbers")
    print("How content continues across pages:")
    for note in profile.continuation_notes:
        print(" ", textwrap.shorten(note, 100))


def _print_translation(document: DocumentFile) -> None:
    """Print the language and the first few texts with their translations.

    Parameters
    ----------
    document
        The translated document.

    Raises
    ------
    RuntimeError
        If the document holds no translation.
    """

    translation = _require(document.translation, "translation")
    print("Translated into:", translation.language)
    texts = [unit.text for unit in document.units if unit.text is not None]
    for text in texts[:5]:
        print(textwrap.shorten(text.text, 70))
        print("  ->", textwrap.shorten(text.translation or "", 70))


def _require[T](value: T | None, what: str) -> T:
    """Return a value that a step left out only when something went wrong.

    Parameters
    ----------
    value
        The value, or ``None`` when the step did not produce it.
    what
        What the value is, for the error message.

    Returns
    -------
    T
        The value.

    Raises
    ------
    RuntimeError
        If the value is ``None``.

    Examples
    --------
    >>> _require(3, "number")
    3
    """

    if value is None:
        raise RuntimeError(f"pydelity returned no {what}")
    return value


def _show_json(value: object, lines: int = 30) -> None:
    """Print the first lines of a value as indented JSON.

    Parameters
    ----------
    value
        The value to print.
    lines
        How many lines to print.
    """

    text = json.dumps(value, ensure_ascii=False, indent=2).splitlines()
    print("\n".join(text[:lines]))
    if len(text) > lines:
        print(f"... and {len(text) - lines} more lines")


def _usd(amount: Decimal | None) -> str:
    """Format an amount in US dollars, or say that it has no price.

    Parameters
    ----------
    amount
        The amount, or ``None`` when it has no price.

    Returns
    -------
    str
        The amount to four decimal places, or ``"no price"``.

    Examples
    --------
    >>> _usd(Decimal("1.5"))
    '$1.5000'
    >>> _usd(None)
    'no price'
    """

    return "no price" if amount is None else f"${amount:,.4f}"


async def _walk(pdf: Path) -> None:
    """Run every pydelity step on a PDF and print what each one produces.

    Parameters
    ----------
    pdf
        The PDF to run on.

    Raises
    ------
    RuntimeError
        If a step returns no result where it should have one.
    """

    _heading("Estimate the cost")
    estimate = await pydelity.aestimate(pdf, **SETTINGS)
    _print_estimate(estimate)

    _heading("The survey")
    survey = await pydelity.asurvey(pdf, **SETTINGS)
    _print_survey(survey)

    _heading("Page extraction")
    pages = await pydelity.aextract(pdf, **SETTINGS)
    _print_pages(pages)

    _heading("Page-break verification")
    breaks = await pydelity.averify_breaks(pdf, **SETTINGS)
    _print_breaks(breaks)

    _heading("Assembly")
    document = await pydelity.aassemble(pdf, **SETTINGS)
    _print_assembly(_require(document, "document"))

    _heading("Translation")
    translated = await pydelity.atranslate(pdf, **SETTINGS)
    _print_translation(_require(translated, "translated document"))

    _heading("The domain schema")
    notes = await pydelity.apropose_schema(pdf, **SETTINGS)
    _print_schema(_require(notes, "domain schema notes"))

    _heading("Projection")
    domain = await pydelity.aproject(pdf, **SETTINGS)
    _print_domain(_require(domain, "domain"))

    _heading("The survey through assembly with one call")
    run = await pydelity.arun(pdf, document_only=True, pause=False)
    _print_run(run)
    run_document = _require(run.document, "document")
    units = len(run_document.units)
    print(f"Document: {units} units from {run_document.page_count} pages")

    _heading("Every step with one call")
    full_run = await pydelity.arun(pdf, **SETTINGS)
    _print_run(full_run)
    full_document = _require(full_run.document, "document")
    language = _require(full_document.translation, "translation").language
    print(f"Document: {len(full_document.units)} units, translated into {language}")
    full_domain = _require(full_run.domain, "domain")
    print(f"Domain: {len(full_domain.objects)} objects with citations")
    print("Run record:", full_run.output_dir / "run.json")
    print("Report:", full_run.output_dir / "report.html")

    _heading("What the walkthrough cost")
    result = pydelity.load(Path("pydelity-output") / pdf.stem)
    _print_cost(result)


@app.command(help="Run every pydelity step on a PDF and print what each step produces.")
def main(
    pdf: Annotated[
        Path,
        typer.Argument(
            help=(
                "The PDF to run on. By default, the 1965 IRS form in the pydelity"
                " repository."
            ),
            show_default=False,
        ),
    ] = _DEFAULT_PDF,
) -> None:
    """Run the walkthrough on the PDF given on the command line.

    Parameters
    ----------
    pdf
        The PDF to run on.
    """

    asyncio.run(_walk(pdf))


if __name__ == "__main__":
    app()
