"""Tests for the HTML report written at the end of each run."""

# Standard Library
import copy
import html as html_text
import os
import re

from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

# Package Library
import pydelity

from pydelity.assembling.schemas import DocumentFile
from pydelity.surveying.schemas import Facts
from tests.fixtures.mock_providers import MockProviders

# The survey's labels in the tests of break cards: tables and titles.
_BREAK_LABELS = [
    {
        "description": "Running text and tables.",
        "kinds": ["table", "text"],
        "name": "Body",
        "role": "body",
    },
    {
        "description": "Titles of tables.",
        "kinds": ["text"],
        "name": "Heading",
        "role": "heading",
    },
]

# The 6-page fillable test form, with form fields and two repeated lines.
_FORM = "irs_form_w9.pdf"

# The 2-page scanned test PDF, with no text layer.
_SCAN = "irs_form_1040a_1965_scan.pdf"

# A verdict that the second item of a page carries on as the next page's first item.
_SENTENCE_CONTINUES = {
    "caption_links": [],
    "containers": [],
    "continues": True,
    "mismatched_boxes": [],
    "pieces": [
        {
            "cell_joins": None,
            "continuing_cells": None,
            "earlier_entry": None,
            "earlier_item": "p0000-002",
            "join": "continue_text",
            "later_entry": None,
            "later_item": "p0001-001",
            "level_change": None,
            "markers": [],
            "repeated_header_rows": None,
            "repeated_items": [],
            "text_join": "space",
        }
    ],
    "reason": "The sentence carries on to the next page.",
}

# HTML elements that have no end tag.
_VOID_TAGS = frozenset({"br", "hr", "img", "input", "link", "meta", "source", "wbr"})


class _Ancestry(HTMLParser):
    """Find an element by its ID, with its tag and classes and those of its parents."""

    def __init__(self, element_id: str) -> None:
        """Look for the element with this ID.

        Parameters
        ----------
        element_id
            The element's ``id``.
        """

        super().__init__()
        self._element_id = element_id
        self._open: list[tuple[str, frozenset[str]]] = []
        self.chain: list[tuple[str, frozenset[str]]] = []

    def handle_endtag(self, tag: str) -> None:
        """Close the most recent element with this tag.

        Parameters
        ----------
        tag
            The tag's name.
        """

        for index in range(len(self._open) - 1, -1, -1):
            if self._open[index][0] == tag:
                del self._open[index:]
                return

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Open an element, and keep the chain when it is the one looked for.

        Parameters
        ----------
        tag
            The tag's name.
        attrs
            Its attributes.
        """

        values = dict(attrs)
        element = (tag, frozenset((values.get("class") or "").split()))
        if values.get("id") == self._element_id:
            self.chain = [*self._open, element]
        if tag not in _VOID_TAGS:
            self._open.append(element)


@dataclass
class _Cell:
    """One cell of an HTML table, as written."""

    col_span: int
    row_span: int
    tag: str
    text: str = ""


class _Links(HTMLParser):
    """Collect the image sources, link targets and tags of an HTML page."""

    def __init__(self) -> None:
        """Start with nothing collected."""

        super().__init__()
        self.images: list[str] = []
        self.links: list[str] = []
        self.tags: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Record the tag and any ``src`` or ``href`` it carries.

        Parameters
        ----------
        tag
            The tag's name.
        attrs
            Its attributes.
        """

        self.tags.add(tag)
        for name, value in attrs:
            if name == "src" and value is not None:
                self.images.append(value)
            elif name == "href" and value is not None:
                self.links.append(value)


class _TableCells(HTMLParser):
    """Collect the cells of a page's item tables, by row group and row."""

    def __init__(self) -> None:
        """Start with no cell read."""

        super().__init__()
        self._cell: _Cell | None = None
        self._in_table = False
        self.groups: list[list[list[_Cell]]] = []

    def handle_data(self, data: str) -> None:
        """Add text to the cell being read.

        Parameters
        ----------
        data
            The text.
        """

        if self._cell is not None:
            self._cell.text += data

    def handle_endtag(self, tag: str) -> None:
        """Finish a cell or an item table.

        Parameters
        ----------
        tag
            The tag's name.
        """

        if tag in {"td", "th"}:
            self._cell = None
        elif tag == "table":
            self._in_table = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Start an item table, a row group, a row or a cell.

        Parameters
        ----------
        tag
            The tag's name.
        attrs
            Its attributes.
        """

        values = dict(attrs)
        if tag == "table":
            self._in_table = "item-table" in (values.get("class") or "").split()
        elif not self._in_table:
            return
        elif tag in {"tbody", "tfoot", "thead"}:
            self.groups.append([])
        elif tag == "tr":
            if not self.groups:
                self.groups.append([])
            self.groups[-1].append([])
        elif tag in {"td", "th"}:
            self._cell = _Cell(
                col_span=int(values.get("colspan") or 1),
                row_span=int(values.get("rowspan") or 1),
                tag=tag,
            )
            self.groups[-1][-1].append(self._cell)


def _break_answers_page(title: str, rows: list[list[str]]) -> dict[str, object]:
    """Write a page answer with a title and a table, inside one shaded box.

    Parameters
    ----------
    title
        The title's text, item ``t1``.
    rows
        The table's rows of cell texts, item ``t2``, whose first row is its header.

    Returns
    -------
    dict[str, object]
        The answer, as JSON-ready data.
    """

    item: dict[str, object] = {
        "caption_of": None,
        "caption_of_page": None,
        "container": "c1",
        "entries": None,
        "field": None,
        "figure": None,
        "language": "en",
        "latex": None,
        "table": None,
        "text": None,
    }
    table = {
        "header_rows": 1,
        "readings": [],
        "rows": [
            [{"col_span": 1, "row_span": 1, "text": text} for text in row]
            for row in rows
        ],
    }
    return {
        "column_order": None,
        "containers": [
            {"box": [50, 50, 950, 950], "container": None, "label": "Body", "ref": "c1"}
        ],
        "items": [
            item
            | {
                "box": [100, 100, 900, 150],
                "kind": "text",
                "label": "Heading",
                "ref": "t1",
                "role": "heading",
                "text": title,
            },
            item
            | {
                "box": [100, 200, 900, 600],
                "kind": "table",
                "label": "Body",
                "ref": "t2",
                "role": "body",
                "table": table,
            },
        ],
    }


def _columns(groups: list[list[list[_Cell]]]) -> dict[str, int]:
    """Place each cell in its column, as HTML does.

    Cells fill each row from the left, skipping places that a cell above still
    spans. A row span ends at the end of its row group.

    Parameters
    ----------
    groups
        The table's row groups, each a list of rows of cells.

    Returns
    -------
    dict[str, int]
        Each cell's text and its first column, counted from 0.
    """

    columns = {}
    for rows in groups:
        taken: set[tuple[int, int]] = set()
        for row_number, cells in enumerate(rows):
            column = 0
            for cell in cells:
                while (row_number, column) in taken:
                    column += 1
                columns[cell.text] = column
                taken.update(
                    (row, place)
                    for row in range(row_number, row_number + cell.row_span)
                    for place in range(column, column + cell.col_span)
                )
                column += cell.col_span
    return columns


def _css_rules(stylesheet: str) -> list[tuple[str, dict[str, str]]]:
    """Read a stylesheet's rules, counting rules inside media queries as always on.

    Parameters
    ----------
    stylesheet
        The CSS.

    Returns
    -------
    list[tuple[str, dict[str, str]]]
        Each rule's selector list and its declarations by property.
    """

    text = re.sub(r"/\*.*?\*/", "", stylesheet, flags=re.DOTALL)
    # Drop each media query's wrapper and keep the rules inside it.
    text = re.sub(r"@media[^{]*\{((?:[^{}]*\{[^{}]*\})*)\s*\}", r"\1", text)
    rules = []
    for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", text):
        declarations = {
            name.strip(): value.strip()
            for name, value in (
                part.split(":", 1) for part in body.split(";") if ":" in part
            )
        }
        rules.append((" ".join(selectors.split()), declarations))
    return rules


def _lines_page(*lines: tuple[str, str]) -> dict[str, object]:
    """Write a page answer with one text item per line, top to bottom.

    Parameters
    ----------
    *lines
        Each line's label, ``Heading`` or ``Body``, and its text.

    Returns
    -------
    dict[str, object]
        The answer, as JSON-ready data.
    """

    items = [
        {
            "box": [100, 100 + 100 * index, 900, 150 + 100 * index],
            "caption_of": None,
            "caption_of_page": None,
            "container": None,
            "entries": None,
            "field": None,
            "figure": None,
            "kind": "text",
            "label": label,
            "language": "en",
            "latex": None,
            "ref": f"t{index + 1}",
            "role": label.lower(),
            "table": None,
            "text": text,
        }
        for index, (label, text) in enumerate(lines)
    ]
    return {"column_order": None, "containers": [], "items": items}


def _matches(selector: str, chain: list[tuple[str, frozenset[str]]]) -> bool:
    """Tell whether a selector can apply to the last element of a chain.

    Only tags, classes, and the descendant and child combinators are judged;
    pseudo-classes, IDs and attribute selectors count as matching, so the answer
    errs toward a rule applying.

    Parameters
    ----------
    selector
        One selector, such as ``.items > .item:target``.
    chain
        The element's tag and classes, after those of its parents from the root.

    Returns
    -------
    bool
        Whether the selector matches.
    """

    parts = re.split(r"\s*(>)\s*|\s+", selector.strip())
    tokens = [part for part in parts if part]

    def compound_fits(compound: str, element: tuple[str, frozenset[str]]) -> bool:
        """Tell whether one compound selector fits one element."""

        bare = re.sub(r"::?[\w-]+(\([^)]*\))?|\[[^]]*\]|#[\w-]+", "", compound)
        tag = re.match(r"[a-z][\w-]*|\*", bare)
        classes = set(re.findall(r"\.([\w-]+)", bare))
        tag_fits = tag is None or tag[0] in {"*", element[0]}
        return tag_fits and classes <= element[1]

    def fits(position: int, depth: int) -> bool:
        """Match the tokens up to a position against the chain up to a depth."""

        if not compound_fits(tokens[position], chain[depth]):
            return False
        if position == 0:
            return True
        if tokens[position - 1] == ">":
            return depth > 0 and fits(position - 2, depth - 1)
        return any(fits(position - 1, above) for above in range(depth))

    return fits(len(tokens) - 1, len(chain) - 1)


def _parse(path: Path) -> _Links:
    """Parse an HTML file.

    Parameters
    ----------
    path
        The file.

    Returns
    -------
    _Links
        What it holds.
    """

    parser = _Links()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser


def _run_through_page_breaks(pdf: Path, **options: object) -> None:
    """Run the survey, page extraction and page-break verification into ``out``.

    Each run pauses after its new step, so the third run stops before assembly.

    Parameters
    ----------
    pdf
        The PDF.
    **options
        Other settings for each run.
    """

    for _ in range(3):
        pydelity.run(pdf, config={**options, "output_dir": "out"})


def test_a_break_card_shows_its_pieces_beside_both_pages_with_links_from_issues(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict],
) -> None:
    """A break's card draws what its verdict names and lists every verdict field.

    A table carries on with its header repeated, below a repeated title marked
    "(continued)", in a box that carries on. The verifier's verdict counts no
    repeated header row. That difference is flagged on the table's end, given in
    the card's verifier line, listed on the card, and linked to the card from the
    review section. The runs stop before assembly, which the card does not need.
    """

    piece = {
        "cell_joins": None,
        "continuing_cells": [],
        "earlier_entry": None,
        "earlier_item": "p0000-002",
        "join": "append_rows",
        "later_entry": None,
        "later_item": "p0001-002",
        "level_change": None,
        "markers": [
            {"cell": None, "item": "p0001-001", "row": None, "text": "(continued)"}
        ],
        "repeated_header_rows": 1,
        "repeated_items": ["p0001-001"],
        "text_join": None,
    }
    verdict = {
        "caption_links": [],
        "containers": [{"earlier": "p0000-c01", "later": "p0001-c01"}],
        "continues": True,
        "mismatched_boxes": [],
        "pieces": [piece],
        "reason": "Table 4 carries on.",
    }
    second = verdict | {"pieces": [piece | {"repeated_header_rows": 0}]}
    difference = (
        "in piece 1 (p0000-002 to p0001-002), the number of repeated header rows is "
        "1 in the kept verdict and 0 in the verifier's"
    )
    mock_providers(
        answers=[survey_answer(labels=_BREAK_LABELS)],
        break_answers={0: [verdict, second]},
        page_answers={
            0: {
                "extractor": _break_answers_page(
                    "Table 4. Results", [["Name", "Score"], ["Ana", "9"]]
                )
            },
            1: {
                "extractor": _break_answers_page(
                    "Table 4. Results (continued)", [["Name", "Score"], ["Ben", "7"]]
                )
            },
        },
    )

    _run_through_page_breaks(blank_pdf(2), advanced={"page_breaks": {"verify": True}})

    html = Path("out/report.html").read_text(encoding="utf-8")
    parsed = _parse(Path("out/report.html"))
    card = html[html.index('<article class="break" id="break-0000">') :]
    card = card[: card.index("</article>")]
    assert "<h3>Pages 1 and 2</h3>" in card
    for label in ("end 1 !", "container 1", "repeat 1, marker 1", "start 1"):
        assert f'<span class="box-label">{label}</span>' in card
    for term, value in (
        ("Content continues", "yes"),
        ("Verifier", html_text.escape(f"its verdict differs in 1 place: {difference}")),
        ("Join", "append_rows"),
        ("Ends in", "p0000-002"),
        ("Starts in", "p0001-002"),
        ("Continuing cells", "none"),
        ("Repeated header rows", "1"),
        ("Repeated items", "p0001-001"),
        ("Markers", html_text.escape('"(continued)" on p0001-001')),
    ):
        assert f"<dt>{term}</dt><dd>{value}</dd>" in card
    assert "container 1: p0000-c01 on page 1 carries on as p0001-c01 on page 2" in card
    assert html_text.escape(f"pages 1 and 2: verdicts_differ: {difference}") in card
    assert "#break-0000" in parsed.links


def test_a_break_with_an_empty_page_and_markup_in_a_verdict_show_safely(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict],
) -> None:
    """A ``no_content`` break says no request was made; a verdict's markup is shown.

    The first break's verdict quotes markup, which its card shows as text. The
    third page has no items, so the second break is judged without a request, and
    assembly outlines the two titles with nothing from the third page.
    """

    reason = "<script>alert(1)</script> The title <b>Notes</b> starts a new part."
    mock_providers(
        answers=[survey_answer(labels=_BREAK_LABELS)],
        break_answers={
            0: {
                "caption_links": [],
                "containers": [],
                "continues": False,
                "mismatched_boxes": [],
                "pieces": [],
                "reason": reason,
            }
        },
        page_answers={
            0: {
                "extractor": _break_answers_page(
                    "Table 4. Results", [["Name", "Score"], ["Ana", "9"]]
                )
            },
            1: {
                "extractor": _break_answers_page(
                    "Notes", [["Name", "Note"], ["Ben", "Late"]]
                )
            },
            2: {"extractor": {"column_order": None, "containers": [], "items": []}},
        },
        outline_answers={
            "left_out": [],
            "nodes": [
                {"parent": None, "unit": "u-p0000-001"},
                {"parent": None, "unit": "u-p0001-001"},
            ],
            "unmatched": [],
        },
    )

    pydelity.run(blank_pdf(3), output_dir="out", pause=False)

    html = Path("out/report.html").read_text(encoding="utf-8")
    parsed = _parse(Path("out/report.html"))
    second = html[html.index('id="break-0001"') :]
    second = second[: second.index("</article>")]
    assert (
        "<dt>Requests</dt><dd>none, because a page of the break has no content "
        "items</dd>" in second
    )
    assert "<dt>Content continues</dt><dd>no</dd>" in second
    assert "The verdict names no items or containers on these pages." in second
    assert "Page 3 has no content items, so nothing can carry on" in second
    assert "<script>alert(1)</script>" not in html
    assert "<b>Notes</b>" not in html
    assert html_text.escape(reason) in html
    assert "script" not in parsed.tags


def test_a_decision_at_a_break_is_shown_with_its_reason_and_issues_link_to_units(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict],
) -> None:
    """Assembly's decision at a break whose judgments differ is shown with its reason.

    The judge says the sentence carries on and the verifier says it does not, so
    assembly decides, and the document's decisions table links to the break's card
    and gives the decision's reason. The outline leaves the one heading out, and
    that review issue links to the heading's unit card and to its page.
    """

    reason = "The second page starts a new paragraph."
    mock_providers(
        answers=[survey_answer(labels=_BREAK_LABELS)],
        break_answers={
            0: [
                _SENTENCE_CONTINUES,
                _SENTENCE_CONTINUES | {"continues": False, "pieces": []},
            ]
        },
        decision_answers={
            0: _SENTENCE_CONTINUES
            | {"continues": False, "pieces": [], "reason": reason}
        },
        outline_answers=[
            {
                "left_out": [{"reason": "It titles a box.", "unit": "u-p0000-001"}],
                "nodes": [],
                "unmatched": [],
            }
        ],
        page_answers={
            0: {
                "extractor": _lines_page(
                    ("Heading", "Part one"), ("Body", "The first part ends")
                )
            },
            1: {"extractor": _lines_page(("Body", "A new paragraph starts."))},
        },
    )

    pydelity.run(
        blank_pdf(2),
        advanced={"page_breaks": {"verify": True}},
        output_dir="out",
        pause=False,
    )

    html = Path("out/report.html").read_text(encoding="utf-8")
    decisions = html[
        html.index("<h3>Decisions at breaks whose judgments differ</h3>") :
    ]
    decisions = decisions[: decisions.index("</table>")]
    assert '<a class="ref" href="#break-0000">1 and 2</a>' in decisions
    assert f"<td>no</td><td>none</td><td>{html_text.escape(reason)}</td>" in decisions
    assert 'id="break-0000"' in html
    review = html[html.index('id="review-title"') :]
    row = review[review.index("<tr><td>heading_left_out</td>") :]
    row = row[: row.index("</tr>")]
    assert '<a class="ref" href="#page-0">1 (index 0)</a>' in row
    assert '<a class="ref" href="#unit-u-p0000-001">u-p0000-001</a>' in row
    assert 'id="page-0"' in html
    assert 'id="unit-u-p0000-001"' in html


def test_a_header_cell_spanning_into_the_body_keeps_each_body_cell_in_its_column(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """A table's rows share one row group, so a header cell can span the body.

    The header row's first cell spans all three rows. Placed as a browser places
    them, the report's cells land in the columns the page file gives them, header
    cells as ``th`` and body cells as ``td``.
    """

    def cell(text: str, row_span: int = 1) -> dict[str, object]:
        """Write one table cell."""

        return {"col_span": 1, "row_span": row_span, "text": text}

    table = {
        "header_rows": 1,
        "readings": [],
        "rows": [
            [cell("Section", row_span=3), cell("Item"), cell("Amount")],
            [cell("b1"), cell("c1")],
            [cell("b2"), cell("c2")],
        ],
    }
    item = dict.fromkeys(
        [
            "caption_of",
            "caption_of_page",
            "container",
            "entries",
            "field",
            "figure",
            "latex",
            "text",
        ]
    ) | {
        "box": [100, 100, 900, 400],
        "kind": "table",
        "label": "Table",
        "language": "en",
        "ref": "tab",
        "role": "body",
        "table": table,
    }
    labels = [
        {"description": "Text.", "kinds": ["text"], "name": "Body", "role": "body"},
        {"description": "Grid.", "kinds": ["table"], "name": "Table", "role": "body"},
    ]
    mock_providers(
        answers=[survey_answer(labels=labels)],
        page_answers={
            0: {
                "extractor": {
                    "column_order": None,
                    "containers": [],
                    "items": [item],
                }
            }
        },
    )

    pydelity.run(
        pdf_path("irs_form_1040a_1965_scan.pdf"),
        output_dir="out",
        pages="1",
        pause=False,
    )

    (page,) = pydelity.load("out").pages
    (saved,) = [item.table for item in page.items if item.table is not None]
    rows = [
        [
            _Cell(col_span=c.col_span, row_span=c.row_span, tag="", text=c.text or "")
            for c in row
        ]
        for row in saved.rows
    ]
    parser = _TableCells()
    parser.feed(Path("out/report.html").read_text(encoding="utf-8"))
    assert _columns([rows]) == {
        "Section": 0,
        "Item": 1,
        "Amount": 2,
        "b1": 1,
        "c1": 2,
        "b2": 1,
        "c2": 2,
    }
    assert _columns(parser.groups) == _columns([rows])
    cells = [cell for group in parser.groups for row in group for cell in row]
    assert [(cell.text, cell.tag) for cell in cells] == [
        ("Section", "th"),
        ("Item", "th"),
        ("Amount", "th"),
        ("b1", "td"),
        ("c1", "td"),
        ("b2", "td"),
        ("c2", "td"),
    ]


def test_a_page_no_verifier_reviewed_says_so_in_the_report(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """With the verifiers off, every step's cards say so.

    The scan has two pages and one break, so with the survey and assembly five cards
    say no verifier ran, and so do the domain schema's and projection's sections. The
    rows for assembly's outline and plain versions answers, the domain schema's
    proposal and projection's one window answer say the same.
    """

    answers = canned_answers("irs_form_1040a_1965_scan.pdf")
    page_answers = answers["page_answers"]
    break_answers = answers["break_answers"]
    assert isinstance(page_answers, dict)
    assert isinstance(break_answers, dict)
    mock_providers(
        **answers
        | {
            "page_answers": {
                index: {"extractor": by_agent["extractor"]}
                for index, by_agent in page_answers.items()
            }
        }
    )

    pydelity.run(
        pdf_path("irs_form_1040a_1965_scan.pdf"), output_dir="out", pause=False
    )

    html = Path("out/report.html").read_text(encoding="utf-8")
    assert html.count("<dt>Verifier</dt><dd>no verifier ran</dd>") == 7
    assert html.count("<td>no verifier ran</td>") == 4


def test_item_boxes_take_only_the_box_styles_and_the_item_list_keeps_its_own(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """The item list's styles stay off the boxes drawn over the page image.

    No rule that can apply to an item's box gives it padding, which would draw a
    short item taller than its box, and the box a review issue links to is shaded
    with the see-through target color. The item's entry in the list keeps its
    padding and its own highlight.
    """

    mock_providers(**canned_answers("irs_form_1040a_1965_scan.pdf"))
    pydelity.run(
        pdf_path("irs_form_1040a_1965_scan.pdf"),
        output_dir="out",
        pages="1",
        pause=False,
    )
    html = Path("out/report.html").read_text(encoding="utf-8")
    stylesheet = html[html.index("<style>") + 7 : html.index("</style>")]
    rules = _css_rules(stylesheet)

    def applied(element_id: str) -> list[tuple[str, dict[str, str]]]:
        """List the rules with a selector that can apply to an element."""

        finder = _Ancestry(element_id)
        finder.feed(html)
        assert finder.chain, element_id
        return [
            (selectors, declarations)
            for selectors, declarations in rules
            if any(_matches(one, finder.chain) for one in selectors.split(","))
        ]

    box = applied("box-p0000-001")
    entry = applied("item-p0000-001")

    assert any(".box.item" in selectors for selectors, _ in box)
    assert [
        (selectors, name)
        for selectors, declarations in box
        for name in declarations
        if name.startswith("padding")
    ] == []
    assert [
        declarations.get("background")
        for selectors, declarations in box
        if ":target" in selectors
    ] == ["var(--target)"]
    assert any("padding-block" in declarations for _, declarations in entry)
    assert "var(--highlight)" in [
        declarations.get("background")
        for selectors, declarations in entry
        if ":target" in selectors
    ]


def test_page_images_are_rendered_only_when_missing(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A rerun keeps the page images it has and renders only a missing one.

    The rerun reuses the survey and goes on to extract the pages.
    """

    mock_providers(**canned_answers("irs_form_1040a_1965_scan.pdf"))
    pydelity.run(pdf_path("irs_form_1040a_1965_scan.pdf"), output_dir="out")
    first, second = Path("out/report/pages/0000.jpg"), Path("out/report/pages/0001.jpg")
    os.utime(first, (1_000_000_000, 1_000_000_000))
    os.utime(second, (1_000_000_000, 1_000_000_000))
    second.unlink()

    pydelity.run(pdf_path("irs_form_1040a_1965_scan.pdf"), output_dir="out")

    assert first.stat().st_mtime == 1_000_000_000
    assert second.is_file()
    assert second.stat().st_mtime > 1_000_000_000


def test_report_draws_extracted_items_numbered_with_links_from_their_issues(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """An extracted page shows its items' numbered boxes, containers and item list.

    Each box links to the item's entry, which shows its content and, for a figure,
    the crop. A review issue about an item, here the verifier's, marks its box and
    links to it, and the page's details give the verifier's outcome.
    """

    def item(**fields: object) -> dict[str, object]:
        """Write one answer item: body text unless the fields say otherwise."""

        empty = dict.fromkeys(
            [
                "caption_of",
                "caption_of_page",
                "container",
                "entries",
                "field",
                "figure",
                "latex",
                "table",
            ]
        )
        return (
            empty
            | {
                "kind": "text",
                "label": "Body",
                "language": "en",
                "role": "body",
                "text": None,
            }
            | fields
        )

    labels = [
        {"description": "Text.", "kinds": ["text"], "name": "Body", "role": "body"},
        {"description": "Art.", "kinds": ["figure"], "name": "Figure", "role": "body"},
        {"description": "Other.", "kinds": ["text"], "name": "other", "role": "body"},
    ]
    answer = {
        "column_order": None,
        "containers": [
            {
                "box": [50, 150, 950, 700],
                "container": None,
                "label": "Body",
                "ref": "c1",
            }
        ],
        "items": [
            item(box=[100, 50, 900, 100], ref="t1", text="<i>Income</i> & tax"),
            item(
                box=[100, 200, 900, 650],
                container="c1",
                figure={
                    "cell": None,
                    "description": "A seal.",
                    "description_language": "en",
                    "text": None,
                },
                kind="figure",
                label="Figure",
                language=None,
                ref="pic",
            ),
        ],
    }
    verdict = {
        "corrected": None,
        "passed": False,
        "problems": [
            {"category": "box", "description": "The seal is larger.", "item_ref": "pic"}
        ],
    }
    mock_providers(
        answers=[survey_answer(labels=labels)],
        page_answers={0: {"extractor": answer, "verifier": verdict}},
    )

    pydelity.run(
        pdf_path("irs_form_1040a_1965_scan.pdf"),
        advanced={"extraction": {"verify": True}},
        output_dir="out",
        pages="1",
        pause=False,
    )

    report = Path("out/report.html")
    html = report.read_text(encoding="utf-8")
    parsed = _parse(report)
    assert 'class="box item" id="box-p0000-001" href="#item-p0000-001"' in html
    assert '<span class="box-label">1</span>' in html
    assert 'class="box item flagged" id="box-p0000-002" href="#item-p0000-002"' in html
    assert '<span class="box-label">2 !</span>' in html
    assert 'class="box container" id="box-p0000-c01"' in html
    assert '<li class="item" id="item-p0000-002">' in html
    assert "in container" in html
    assert "figures/p0000-002.png" in parsed.images
    assert Path("out/figures/p0000-002.png").is_file()
    assert "&lt;i&gt;Income&lt;/i&gt; &amp; tax" in html
    assert "verifier: The seal is larger." in html
    assert "#box-p0000-002" in parsed.links
    assert "found 1 problem, listed for review" in html
    assert "box-p0001-001" not in html


def test_report_escapes_text_from_the_pdf_the_user_and_the_model(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """Markup in instructions and in the model's labels is shown, never run."""

    labels = [
        {
            "description": "<img src=x onerror=alert(2)>",
            "kinds": ["text"],
            "name": "<b>Bold</b>",
            "role": "body",
        }
    ]
    mock_providers(answers=[survey_answer(labels=labels)])

    pydelity.run(
        pdf_path("irs_form_1040a_1965_scan.pdf"),
        advanced={"survey": {"instructions": "<script>alert(1)</script>"}},
        output_dir="out",
    )

    html = Path("out/report.html").read_text(encoding="utf-8")
    parsed = _parse(Path("out/report.html"))
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    assert "<b>Bold</b>" not in html
    assert "&lt;b&gt;Bold&lt;/b&gt;" in html
    assert "x" not in parsed.images
    assert "script" not in parsed.tags


def test_report_shows_caption_links_and_level_changes_across_breaks(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """The report shows a caption linked across a break and a list's level change.

    The second page opens with the source line of the chart that ends the first
    page, flagged and linked across the break, and holds a second chart with its
    caption beside it. A sub-list opens the third page at level 0 below the lead-in
    that ends the second, with a level change of 1. The flagged item says which
    page its table or figure is on, the break card lists the caption link and the
    level change, the caption's unit names the chart's unit as the on-page
    caption's unit names its chart's, and the sub-list's entries sit one level in.
    """

    def figure(description: str) -> dict[str, object]:
        """Write a chart."""

        return page_item(
            "figure",
            figure={
                "cell": None,
                "description": description,
                "description_language": "en",
                "text": None,
            },
            label="Figure",
            language=None,
            text=None,
        )

    pages = [
        page_answer(
            page_item(label="Heading", role="heading", text="Outlook"),
            page_item(text="Growth picks up next year."),
            figure("A line chart of growth by country."),
        ),
        page_answer(
            page_item(
                caption_of_page="before",
                label="other",
                role="caption",
                text="Source: National Treasury",
            ),
            page_item(
                caption_of=["t3"],
                label="other",
                role="caption",
                text="Figure 3: Revenue by year",
            ),
            figure("A bar chart of revenue by year."),
            page_item(
                "list",
                entries=[
                    {"level": 0, "marker": "9.", "text": "Raise revenue."},
                    {"level": 0, "marker": "10.", "text": "The paper aims to:"},
                ],
            ),
        ),
        page_answer(
            page_item(
                "list",
                entries=[
                    {"level": 0, "marker": "i.", "text": "cut waste;"},
                    {"level": 0, "marker": "ii.", "text": "pay arrears."},
                ],
            )
        ),
    ]
    verdicts = {
        0: {
            "caption_links": [{"caption": "p0001-001", "items": ["p0000-003"]}],
            "containers": [],
            "continues": False,
            "mismatched_boxes": [],
            "pieces": [],
            "reason": "The source line names the chart on the page before.",
        },
        1: continuing(piece("new_entry", "p0001-004", "p0002-001", level_change=1)),
    }
    chain = {
        "joined": True,
        "reason": "The list carries on.",
        "units": [
            {
                "entries": [
                    {"separator": None, "sources": [source]}
                    for source in (
                        "p0001-004.1",
                        "p0001-004.2",
                        "p0002-001.1",
                        "p0002-001.2",
                    )
                ],
                "item": None,
                "kind": "list",
                "table": None,
                "text": None,
            }
        ],
    }

    assemble_pdf(
        pages,
        verdicts,
        chain_answers={"u-p0001-004": chain},
        outline_answers=[
            {
                "left_out": [],
                "nodes": [{"parent": None, "unit": "u-p0000-001"}],
                "unmatched": [],
            }
        ],
    )

    html = Path("out/report.html").read_text(encoding="utf-8")

    def section(anchor: str, end: str) -> str:
        """Return the report's HTML from an element's id to the end tag after it."""

        start = html.index(f'id="{anchor}"')
        return html[start : html.index(end, start)]

    assert (
        '<a href="#box-p0001-001">p0001-001</a>, text, caption, other, en, caption of '
        "a table or figure on the page before</p>" in html
    )
    first = section("break-0000", "</article>")
    assert first.count('<span class="box-label">caption link 1</span>') == 2
    assert (
        "<h4>Caption links</h4><ul><li>caption link 1: p0001-001 on page 2 names "
        "p0000-003 on page 1</li></ul>" in first
    )
    assert "<dt>Level change</dt><dd>1</dd>" in section("break-0001", "</article>")
    for caption, chart in (
        ("u-p0001-001", "u-p0000-003"),
        ("u-p0001-002", "u-p0001-003"),
    ):
        assert (
            f'page 2, caption of <a class="ref" href="#unit-{chart}">{chart}</a>, in '
            in section(f"unit-{caption}", "</p>")
        )
    entries = section("unit-u-p0001-004", "</ul>")
    assert re.findall(
        r'--level:(\d)"[^>]*><span class="marker">([^<]+)</span>', entries
    ) == [
        ("0", "9."),
        ("0", "10."),
        ("1", "i."),
        ("1", "ii."),
    ]


def test_report_shows_each_unit_s_translations(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """With ``translate_to`` set, each unit's card shows its texts' translations.

    The document's counts give how many texts were translated, and into which
    language.
    """

    mock_providers(**canned_answers("irs_form_1040a_1965_scan.pdf"))

    result = pydelity.run(
        pdf_path("irs_form_1040a_1965_scan.pdf"),
        output_dir="out",
        pause=False,
        translate_to="fr",
    )

    html = Path("out/report.html").read_text(encoding="utf-8")
    assert result.document is not None
    unit = result.document.units[0]
    assert unit.text is not None
    card = html[html.index(f'id="unit-{unit.id}"') :]
    card = card[: card.index("</li>", card.index('class="item-translation"'))]
    assert (
        '<div class="item-translation"><p>Translation into fr:</p>'
        f'<ul><li dir="auto" lang="fr">{html_text.escape(f"[fr] {unit.text.text}")}'
    ) in card
    assert re.search(r"<dt>Translations</dt><dd>(\d+) of \1 texts into fr", html)


def test_report_shows_every_page_with_findings_and_needs_no_network(
    facts_of: Callable[[str], Facts],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """The report shows each page with its boxes, plus the profile, cost and issues.

    It has no script and no outside address, so it opens from disk offline.
    """

    region = {
        "bbox": {"x0": 0.05, "x1": 0.95, "y0": 0.1, "y1": 0.3},
        "label": "Body",
        "note": "Name and address lines.",
        "page_index": 0,
    }
    answer = survey_answer(facts_of(_FORM), languages=["en", "zz"], regions=[region])
    mock_providers(answers=[answer])

    result = pydelity.run(
        pdf_path(_FORM), advanced={"survey": {"check_retries": 0}}, output_dir="out"
    )

    report = Path("out/report.html")
    html = report.read_text(encoding="utf-8")
    parsed = _parse(report)
    assert "script" not in parsed.tags
    assert not [
        target
        for target in parsed.images + parsed.links
        if target.startswith(("http:", "https:", "//"))
    ]
    assert parsed.images == [f"report/pages/{index:04d}.jpg" for index in range(6)]
    for image in parsed.images:
        assert (Path("out") / image).is_file()
    assert '<div class="box region"' in html
    assert '<span class="box-label">Body</span>' in html
    assert html.count('<div class="box field"') == 23
    assert result.record is not None
    (issue,) = result.record.review
    assert html_text.escape(issue.message) in html
    assert "$0.02" in html
    assert result.survey is not None
    for label in result.survey.profile.labels:
        assert html_text.escape(label.name) in html
    assert result.facts is not None
    for line in result.facts.summary:
        assert html_text.escape(line) in html


def test_report_shows_the_document_with_its_outline_joins_plain_versions_and_verifier(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict],
) -> None:
    """The document section shows the outline, the units, joins and plain versions.

    A sentence carries on to the second page, so its unit is marked as joined
    across both pages, and the item it joins has no card of its own. A text with a
    different plain version shows it. With assembly's verifier on, the verifier
    passes the chain and the plain versions and finds a problem in the outline,
    which each answer's row and the document's counts say.
    """

    mock_providers(
        answer_verdicts={
            "outliner": {
                "corrected": None,
                "passed": False,
                "problems": [
                    {"description": "The heading is a box title.", "ref": None}
                ],
            }
        },
        answers=[survey_answer(labels=_BREAK_LABELS)],
        break_answers={0: _SENTENCE_CONTINUES},
        chain_answers={
            "u-p0000-002": {
                "joined": True,
                "reason": "The sentence reads on across the pages.",
                "units": [
                    {
                        "entries": None,
                        "item": None,
                        "kind": "text",
                        "table": None,
                        "text": {
                            "separator": None,
                            "sources": ["p0000-002", "p0001-001"],
                        },
                    }
                ],
            }
        },
        outline_answers=[
            {
                "left_out": [],
                "nodes": [{"parent": None, "unit": "u-p0000-001"}],
                "unmatched": [],
            }
        ],
        page_answers={
            0: {
                "extractor": _lines_page(
                    ("Heading", "1. Rules"), ("Body", "The first rule carries")
                )
            },
            1: {
                "extractor": _lines_page(
                    ("Body", "on to the next page."), ("Body", "Say /f/ as in fish.")
                )
            },
        },
        plain_texts={"Say /f/ as in fish.": "Say f as in fish."},
    )

    pydelity.run(
        blank_pdf(2),
        advanced={"assembly": {"verify": True}},
        output_dir="out",
        pause=False,
    )

    html = Path("out/report.html").read_text(encoding="utf-8")
    assert (
        '<h3>Outline</h3><ol><li><a class="ref" href="#unit-u-p0000-001">'
        "u-p0000-001</a> 1. Rules</li></ol>"
    ) in html
    cards = [
        html.index(f'id="unit-{unit_id}"')
        for unit_id in ("u-p0000-001", "u-p0000-002", "u-p0001-002")
    ]
    assert cards == sorted(cards)
    assert 'id="unit-u-p0001-001"' not in html
    joined = html[cards[1] : cards[2]]
    assert "pages 1, 2, joined across pages" in joined
    assert "The first rule carries on to the next page." in joined
    plain = html[cards[2] :]
    plain = plain[: plain.index("</li></ul></div>")]
    assert (
        html_text.escape("Say /f/ as in fish.")
        + " &rarr; "
        + html_text.escape("Say f as in fish.")
    ) in plain
    assert (
        "<dt>Verifier</dt><dd>3 of 3 answers reviewed: 2 passed, 0 corrected, 1 "
        "listed for review</dd>"
    ) in html
    answers = html[html.index("<h3>Model answers</h3>") :]
    answers = answers[: answers.index("</table>")]
    verdicts = re.findall(
        r"<tr><td>(chain|outline|plain)</td>.*?<td>([^<]*)</td><td>assembly/", answers
    )
    assert sorted(verdicts) == [
        ("chain", "passed"),
        ("outline", "found 1 problem, listed for review"),
        ("plain", "passed"),
    ]


def test_report_shows_projection_s_domain_coverage_and_review_issues(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """The report shows projection's counts, the filled domain and the uncited places.

    With half of ``max_output_tokens`` below the form's printed characters, its
    section is cut at the dependents' heading into two windows. They fill 14 objects
    and leave 41 components uncited and 2 cited in part, each listed under its
    section with why, as the loaded coverage report counts them. The answer
    for the dependents' window cites none of its units, so the review section lists
    that window under projection, and each of the two sections with uncited places.
    The fill gives every required property no answer gave, so the domain is valid.
    """

    answers = canned_answers(_SCAN)
    projection = answers["projection_answers"]
    assert isinstance(projection, dict)
    filled = projection["section:u-p0000-001"]["value"]
    mock_providers(
        **answers
        | {
            "projection_answers": {
                "section:u-p0000-001#1": {"value": {"lines": filled["lines"]}},
                "section:u-p0000-001#2": {"value": {"dependents": []}},
            }
        }
    )

    pydelity.run(
        pdf_path(_SCAN),
        advanced={"projection": {"max_output_tokens": 4000}},
        output_dir="out",
        pause=False,
    )

    coverage = pydelity.load("out").domain_coverage
    assert coverage is not None
    assert Counter(
        place.reason for part in coverage.sections for place in part.places
    ) == {"partly_cited": 2, "uncited": 41}
    html = Path("out/report.html").read_text(encoding="utf-8")
    start = html.index('id="projection-title"')
    section = html[start : html.index("</section>", start)]
    assert (
        "<dt>Windows</dt><dd>2</dd><dt>Objects</dt><dd>14</dd>"
        "<dt>Verbatim strings</dt><dd>26</dd>"
        "<dt>Missing or excluded components</dt><dd>41 sent in a window and not "
        "cited, 2 sent in a window and cited in part</dd>"
        "<dt>Review issues</dt><dd>3 issues</dd>"
    ) in section
    assert "<h3>Filled domain</h3>" in section
    assert html_text.escape('"number": "1.",', quote=True) in section
    assert (
        "<caption>1040A U.S. Individual Income Tax Return (Less than $10,000 total "
        "income)</caption>"
    ) in section
    assert (
        '<tr><td><a class="ref" href="#unit-u-p0000-002">u-p0000-002</a></td>'
        '<td>1</td><td>text [0, 4)</td><td><span dir="auto">1965</span></td>'
        "<td>uncited in window section:u-p0000-001#1 at /properties/lines/items"
        "</td></tr>"
    ) in section
    start = html.index('id="review-title"')
    review = html[start : html.index("</section>", start)]
    projection = review[review.index("<h3>Projection</h3>") :]
    assert "<dt>window_uncited</dt><dd>1</dd>" in review
    assert "<dt>section_uncited</dt><dd>2</dd>" in review
    assert "domain_invalid" not in review
    assert (
        html_text.escape(
            "window_uncited: the answer for section:u-p0000-001#2 cites no place in "
            "the window's 7 units"
        )
        in projection
    )


def test_report_shows_the_domain_schema_its_source_and_where_each_entry_goes(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """The report shows where the schema came from, the schema and each entry.

    The schema is shown whole, with an annotation pydelity does not use. Each
    section shows its heading path, a link to its unit and the schema node it goes
    to as code, and a section mapped to the root shows ``the root``. A unit placed on
    its own shows the heading path it sits under, a link and its node. With no text
    before the first heading, the facts say so.
    """

    answers = canned_answers(_SCAN)
    (proposal,) = answers["proposal_answers"]  # ty: ignore[not-iterable]
    proposal = copy.deepcopy(proposal)
    proposal["sections"][1]["path"] = ""
    proposal["parts"] = [{"id": "u-p0001-006", "path": "/properties/dependents/items"}]
    mock_providers(**answers | {"proposal_answers": [proposal]})

    result = pydelity.run(pdf_path(_SCAN), output_dir="out", pause=False)

    html = Path("out/report.html").read_text(encoding="utf-8")
    start = html.index('id="domain-schema-title"')
    section = html[start : html.index("</section>", start)]
    assert "proposed by the model" in section
    assert "schema_proposed.json" in section
    assert "<dt>Sections</dt><dd>2 mapped, 0 left out</dd>" in section
    assert "<dt>Before the first heading</dt><dd>none</dd>" in section
    assert "<dt>Units and boxes</dt><dd>1 placed on its own</dd>" in section
    assert html_text.escape('"x-review": "line numbers"') in section
    notes = result.schema_notes
    assert notes is not None
    assert notes.issues == []
    (part,) = notes.parts
    assert part.heading_path is not None
    rows = [
        (note.heading_path, note.unit, note.path or "the root")
        for note in notes.sections
    ]
    rows.append((part.heading_path, part.id, part.path))
    assert [path for _, _, path in rows] == [
        "/properties/lines/items",
        "the root",
        "/properties/dependents/items",
    ]
    for heading_path, unit, path in rows:
        assert (
            f"<tr><td>{html_text.escape(' / '.join(heading_path))}</td>"
            f'<td><a class="ref" href="#unit-{unit}">{unit}</a></td>'
            f'<td><code dir="ltr">{path}</code></td></tr>'
        ) in section
