"""Fixtures for runs on blank pages: page answers, verdicts and a stand-in for them.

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
from tests.fixtures.mock_providers import MockProviders, RequestSize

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

# The outline of the long document: its one heading.
_LONG_OUTLINE: dict[str, object] = {
    "left_out": [],
    "nodes": [{"parent": None, "unit": "u-p0000-001"}],
    "unmatched": [],
}

# A verdict that nothing continues.
_NOTHING_CONTINUES = {
    "caption_links": [],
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
            "caption_links": [],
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
def long_pdf(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    survey_verdict: Callable[..., dict[str, object]],
) -> Callable[..., tuple[MockProviders, DocumentFile]]:
    """Return a function that runs every step on a four-page document of one chain.

    The first page has the heading ``u-p0000-001`` and the start of a text that goes
    on over every break to the last page, so assembly joins one chain,
    ``u-p0000-002``, of the items ``p0000-002``, ``p0001-001``, ``p0002-001`` and
    ``p0003-001``. The chain's answers suit windows of pages 0 to 2 and 2 to 3.

    Returns
    -------
    Callable[..., tuple[MockProviders, DocumentFile]]
        Takes the stand-in's ``too_long`` test, as ``run`` other settings for the
        run, and the stand-in's other options, such as ``mapping_answers``, and
        returns the stand-in and the document.
    """

    texts = ["A text that starts here", "goes on", "and on", "and ends here."]
    pages = [
        page_answer(
            page_item(label="Heading", role="heading", text="Long text"),
            page_item(text=texts[0]),
        ),
        *(page_answer(page_item(text=text)) for text in texts[1:]),
    ]
    items = ["p0000-002", "p0001-001", "p0002-001", "p0003-001"]
    verdicts = {
        index: continuing(
            piece("continue_text", items[index], items[index + 1], text_join="space")
        )
        for index in range(3)
    }

    def window(*sources: str) -> dict[str, object]:
        """Write a chain answer that joins these items into one text unit."""

        return {
            "joined": True,
            "reason": "The text goes on over the breaks.",
            "units": [
                {
                    "entries": None,
                    "item": None,
                    "kind": "text",
                    "table": None,
                    "text": {"separator": None, "sources": list(sources)},
                }
            ],
        }

    def run(
        *,
        run: dict[str, object] | None = None,
        too_long: Callable[[RequestSize], bool],
        **options: object,
    ) -> tuple[MockProviders, DocumentFile]:
        """Run every step with this test of what is too long."""

        return assemble_pdf(
            pages,
            verdicts,
            chain_answers={"u-p0000-002": [window(*items[:3]), window(*items)]},
            outline_answers=[_LONG_OUTLINE],
            run=run,
            survey_verdicts=[survey_verdict()],
            too_long=too_long,
            **options,
        )

    return run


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
                    "fill": None,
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
            "caption_of_page": None,
            "container": None,
            "entries": None,
            "field": None,
            "figure": None,
            "kind": kind,
            "label": "Body",
            "language": "en",
            "latex": None,
            "role": "body",
            "styles": None,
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
            "level_change": 0 if join == "new_entry" else None,
            "markers": [],
            "repeated_header_rows": None,
            "repeated_items": [],
            "text_join": None,
        }
        return data | fields

    return write


@pytest.fixture
def style_piece() -> Callable[..., dict[str, object]]:
    """Return a function that writes one style piece of a model's answer.

    Returns
    -------
    Callable[..., dict[str, object]]
        Takes the piece's text and the styles it has, such as ``bold=True`` or
        ``color="#c00000"``, and returns the piece, with every other style off.
    """

    def write(text: str, **styles: object) -> dict[str, object]:
        """Write the piece."""

        unstyled: dict[str, object] = {
            "bold": False,
            "color": None,
            "italic": False,
            "strikethrough": False,
            "underline": False,
        }
        return unstyled | styles | {"text": text}

    return write


@pytest.fixture
def table() -> Callable[..., dict[str, object]]:
    """Return a function that writes a table for a page answer's item.

    Returns
    -------
    Callable[..., dict[str, object]]
        Takes the rows of cell texts and how many header rows there are (one by
        default), and returns the table, each cell spanning one row and column and
        with no reading that crosses cells.
    """

    def write(rows: Sequence[Sequence[str]], *, header_rows: int = 1) -> dict:
        """Write the table."""

        return {
            "header_rows": header_rows,
            "readings": [],
            "rows": [
                [
                    {
                        "col_span": 1,
                        "fill": None,
                        "row_span": 1,
                        "styles": None,
                        "text": text,
                    }
                    for text in row
                ]
                for row in rows
            ],
        }

    return write
