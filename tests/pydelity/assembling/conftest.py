"""Fixtures for assembly's tests: page answers, verdicts and a stand-in set up for them.

Each test makes a small PDF of blank pages and gives the stand-in a page answer per
page and a verdict per break, so the run's page files and verdict files hold exactly
the items and links the test needs. Items are listed top to bottom, and a page's
items get the IDs ``p<NNNN>-001``, ``p<NNNN>-002`` and so on in that order.
"""

# Standard Library
from collections.abc import Callable, Sequence
from pathlib import Path

# Third Party Library
import pytest

# Package Library
import pydelity

from pydelity.assembling.schemas import DocumentFile, Unit
from tests.fixtures.mock_providers import MockProviders

# The survey's labels: running content of every kind, headings, figures, contents
# pages and page furniture.
_LABELS = [
    {
        "description": "Running text, code, lists and tables.",
        "kinds": ["code", "list", "table", "text"],
        "name": "Body",
        "role": "body",
    },
    {
        "description": "Figures.",
        "kinds": ["figure"],
        "name": "Figure",
        "role": "body",
    },
    {
        "description": "Section titles.",
        "kinds": ["text"],
        "name": "Heading",
        "role": "heading",
    },
    {
        "description": "Contents pages.",
        "kinds": ["list", "text"],
        "name": "Contents",
        "role": "navigation",
    },
    {
        "description": "Running headers and page numbers.",
        "kinds": ["text"],
        "name": "Page furniture",
        "role": "artifact",
    },
]

# A verdict that nothing continues.
_NOTHING_CONTINUES = {
    "containers": [],
    "continues": False,
    "mismatched_boxes": [],
    "pieces": [],
    "reason": "Each page ends with a whole line.",
}


@pytest.fixture
def assemble_pdf(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> Callable[..., tuple[MockProviders, DocumentFile]]:
    """Return a function that runs every step on a PDF of blank pages, without pauses.

    Returns
    -------
    Callable[..., tuple[MockProviders, DocumentFile]]
        Takes each page's answer in page order, the verdict for each break by its
        earlier page index (a break without one gets a verdict that nothing
        continues), and as ``options`` the stand-in's other options. ``run`` holds
        other settings for the run, and ``survey`` survey answer keys to
        replace. It runs into ``out`` and returns the stand-in and the document.
    """

    def assemble(
        pages: Sequence[dict[str, object]],
        verdicts: dict[int, object] | None = None,
        *,
        run: dict[str, object] | None = None,
        survey: dict[str, object] | None = None,
        **options: object,
    ) -> tuple[MockProviders, DocumentFile]:
        """Start the stand-in, run every step and return the stand-in and document."""

        given = verdicts or {}
        mock = mock_providers(
            answers=[survey_answer(**({"labels": _LABELS} | (survey or {})))],
            break_answers={
                index: given.get(index, _NOTHING_CONTINUES)
                for index in range(len(pages) - 1)
            },
            page_answers={
                index: {"extractor": answer} for index, answer in enumerate(pages)
            },
            **options,
        )
        result = pydelity.run(
            blank_pdf(len(pages)),
            config={"output_dir": "out", "pause": False} | (run or {}),
        )
        assert result.document is not None
        return mock, result.document

    return assemble


@pytest.fixture
def continuing() -> Callable[..., dict[str, object]]:
    """Return a function that writes a verdict that content continues.

    Returns
    -------
    Callable[..., dict[str, object]]
        Takes the pieces, each from `piece`, and other fields of the verdict, such
        as ``containers``, and returns the verdict.
    """

    def write(*pieces: dict[str, object], **fields: object) -> dict[str, object]:
        """Write the verdict."""

        data: dict[str, object] = {
            "containers": [],
            "continues": True,
            "mismatched_boxes": [],
            "pieces": list(pieces),
            "reason": "Content carries on across the break.",
        }
        return data | fields

    return write


@pytest.fixture
def find_unit() -> Callable[[DocumentFile, str], Unit]:
    """Return a function that finds a unit of the reading flow by its ID.

    Returns
    -------
    Callable[[DocumentFile, str], Unit]
        Takes the document and the unit's ID, such as ``u-p0000-001``, and returns
        the one unit with that ID.
    """

    def find(document: DocumentFile, unit_id: str) -> Unit:
        """Find the unit."""

        (found,) = [each for each in document.units if each.id == unit_id]
        return found

    return find


@pytest.fixture
def page_answer() -> Callable[..., dict[str, object]]:
    """Return a function that writes a page answer from its items, top to bottom.

    Returns
    -------
    Callable[..., dict[str, object]]
        Takes the items, each from `page_item`, and ``containers`` as
        ``(ref, label)`` pairs of boxes around the whole page, and returns the
        answer. Each item without a ``ref`` or ``box`` gets ``t<n>`` and a box below
        the one before it.
    """

    def write(
        *items: dict[str, object], containers: Sequence[tuple[str, str]] = ()
    ) -> dict[str, object]:
        """Write the page answer."""

        placed = [
            {"box": [100, 100 + 80 * index, 900, 160 + 80 * index]}
            | {"ref": f"t{index + 1}"}
            | item
            for index, item in enumerate(items)
        ]
        return {
            "column_order": None,
            "containers": [
                {
                    "box": [50, 50, 950, 950],
                    "container": None,
                    "label": label,
                    "ref": ref,
                }
                for ref, label in containers
            ],
            "items": placed,
        }

    return write


@pytest.fixture
def page_item() -> Callable[..., dict[str, object]]:
    """Return a function that writes one item of a page answer.

    Returns
    -------
    Callable[..., dict[str, object]]
        Takes the item's kind and the fields to set, and returns the item. By
        default it is body text in English, with no container.
    """

    def write(kind: str = "text", **fields: object) -> dict[str, object]:
        """Write the item."""

        item: dict[str, object] = {
            "caption_of": None,
            "container": None,
            "entries": None,
            "field": None,
            "figure": None,
            "kind": kind,
            "label": "Body",
            "language": "en",
            "latex": None,
            "role": "body",
            "table": None,
            "text": None,
        }
        return item | fields

    return write


@pytest.fixture
def piece() -> Callable[..., dict[str, object]]:
    """Return a function that writes one piece of a page-break verdict.

    Returns
    -------
    Callable[..., dict[str, object]]
        Takes the join, the earlier and later items, and any other fields of the
        piece, and returns the piece. By default it names no entries, cell joins,
        repeats or markers.
    """

    def write(
        join: str, earlier_item: str, later_item: str, **fields: object
    ) -> dict[str, object]:
        """Write the piece."""

        data: dict[str, object] = {
            "cell_joins": None,
            "continuing_cells": (
                [] if join in ("append_rows", "merge_split_row") else None
            ),
            "earlier_entry": None,
            "earlier_item": earlier_item,
            "join": join,
            "later_entry": None,
            "later_item": later_item,
            "markers": [],
            "repeated_header_rows": None,
            "repeated_items": [],
            "text_join": None,
        }
        return data | fields

    return write


@pytest.fixture
def table() -> Callable[..., dict[str, object]]:
    """Return a function that writes a table for a page answer's item.

    Returns
    -------
    Callable[..., dict[str, object]]
        Takes the rows of cell texts and how many header rows there are (one by
        default), and returns the table, each cell spanning one row and column.
    """

    def write(rows: Sequence[Sequence[str]], *, header_rows: int = 1) -> dict:
        """Write the table."""

        return {
            "header_rows": header_rows,
            "rows": [
                [{"col_span": 1, "row_span": 1, "text": text} for text in row]
                for row in rows
            ],
        }

    return write
