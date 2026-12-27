"""Tests for page-break verification's checks and hint on a verdict for one break.

Most tests use one break between two pages of a statistics report: a running header
and a page number on each page, a Chinese table whose title repeats with a
continuation marker on the later page, and an Arabic sentence that carries on. Each
check must pass a right verdict and find the problems of its kind, naming the item
they are about. The hint must find a piece that starts with a start marker and never
reach a retry message.

Other tests use a break in a school's weekly plan: a table whose "PHONICS" row is cut
by the break and printed again as "PHONICS (contd)", and a list whose first entry page
extraction read as text. The comparison of two verdicts needs no pages.

The tests of boxes in two forms use a break in a list of learning goals, where page
extraction gave each of two boxes as a table on one page and as a container on the
other.
"""

# Standard Library
from collections.abc import Callable, Sequence

# Third Party Library
import pytest

# Package Library
from pydelity.extracting.schemas import Item, PageFile
from pydelity.review import CheckFailure
from pydelity.verifying.prompts import judge_break
from pydelity.verifying.schemas import BreakContext, BreakVerdict, BreakVerification
from pydelity.verifying.validators import (
    CHECKS,
    check_ids,
    check_joins,
    check_results,
    compare_verdicts,
    compare_with_hints,
    hint_results,
    retry_message,
    review_issues,
    run_checks,
)

# What every check finds in a verdict that passes them all.
_NO_FAILURES = {name: [] for name in CHECKS}

# The joins that carry a table on, whose pieces list the cells that go on.
_TABLE_JOINS = ("append_rows", "merge_split_row")


def _box_pages(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> tuple[PageFile, PageFile]:
    """Build the pages on either side of a break where two boxes change form.

    Parameters
    ----------
    page_file
        The fixture that builds a page file.
    page_item
        The fixture that builds an item.

    Returns
    -------
    tuple[PageFile, PageFile]
        Page index 5, with plain text (``p0005-001``), a one-column table
        (``p0005-002``) and the text inside a container (``p0005-c01``), and page
        index 6, with a list
        inside a container (``p0006-c01``), a one-column table (``p0006-002``) and
        plain text (``p0006-003``). The first box is a table on page index 5 and a
        container on page index 6, and the second the other way round.
    """

    earlier = page_file(
        5,
        page_item("p0005-001", text="Reading comes first"),
        page_item("p0005-002", rows=[["Reading"], ["Reads aloud with expression"]]),
        page_item("p0005-003", container="p0005-c01", text="Writes a short note"),
        containers=[("p0005-c01", "Writing box")],
    )
    later = page_file(
        6,
        page_item(
            "p0006-001", container="p0006-c01", entries=["Builds a sight vocabulary"]
        ),
        page_item("p0006-002", rows=[["Writes a longer paragraph"]]),
        page_item("p0006-003", text="Plain text after both boxes"),
        containers=[("p0006-c01", "Reading box")],
    )
    return earlier, later


def _caption_pages(
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
    *,
    flag: str | None = "after",
) -> tuple[PageFile, PageFile]:
    """Build the pages on either side of a break in an economic report with charts.

    Parameters
    ----------
    page_file
        The fixture that builds a page file.
    page_item
        The fixture that builds an item.
    flag
        The ``caption_of_page`` of the caption at the foot of the earlier page.

    Returns
    -------
    tuple[PageFile, PageFile]
        Page index 17: a paragraph (``p0017-001``), a table (``p0017-002``), the
        caption "Figure 2: Growth projections" (``p0017-003``, with ``flag``) and the
        page number (``p0017-004``). Page index 18: a running header
        (``p0018-001``), the source line of the earlier page's table
        (``p0018-002``, ``caption_of_page`` ``before``), the chart Figure 2 names
        (``p0018-003``), a paragraph (``p0018-004``) and a logo drawn as a figure
        that is page furniture (``p0018-005``).
    """

    def figure(item_id: str, description: str, **fields: object) -> Item:
        """Build a figure item."""

        return page_item(
            item_id,
            **{
                "figure": {
                    "cell": None,
                    "crop": f"figures/{item_id}.png",
                    "description": description,
                    "description_language": "en",
                    "styles": [],
                    "text": None,
                },
                "kind": "figure",
                "label": "Figure",
                "language": None,
                "text": None,
            }
            | fields,
        )

    earlier = page_file(
        17,
        page_item("p0017-001", text="Growth is expected to pick up next year."),
        page_item("p0017-002", rows=[["Year", "Growth"], ["2025", "5.1"]]),
        page_item(
            "p0017-003",
            caption_of_page=flag,
            label="Caption",
            role="caption",
            text="Figure 2: Growth projections",
        ),
        page_item("p0017-004", label="Page number", role="artifact", text="17"),
    )
    later = page_file(
        18,
        page_item("p0018-001", label="Header", role="artifact", text="Fiscal paper"),
        page_item(
            "p0018-002",
            caption_of_page="before",
            label="Caption",
            role="caption",
            text="Source: National Treasury",
        ),
        figure("p0018-003", "A line chart of growth by country."),
        page_item("p0018-004", text="The region grows faster than the world."),
        figure("p0018-005", "The county's logo.", label="Logo", role="artifact"),
    )
    return earlier, later


def _code_and_list_pages(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> tuple[PageFile, PageFile]:
    """Build the pages on either side of a break in a manual with code and steps.

    Parameters
    ----------
    page_file
        The fixture that builds a page file.
    page_item
        The fixture that builds an item.

    Returns
    -------
    tuple[PageFile, PageFile]
        Page index 5, ending in a code listing and a list of two steps, and page
        index 6, starting with the rest of the listing and a list of one step. Each
        page has one container.
    """

    earlier = page_file(
        5,
        page_item("p0005-001", kind="code", language=None, text="total = sum(val"),
        page_item("p0005-002", entries=["Open the file.", "Read each row."]),
        containers=[("p0005-c01", "Note box")],
    )
    later = page_file(
        6,
        page_item("p0006-001", kind="code", language=None, text="ues)"),
        page_item("p0006-002", entries=["Close the file."]),
        containers=[("p0006-c01", "Note box")],
    )
    return earlier, later


def _curriculum_pages(
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
    *,
    earlier_rows: list[list[str | None]] | None = None,
    later_rows: list[list[str | None]] | None = None,
) -> tuple[PageFile, PageFile]:
    """Build the pages on either side of a break in a school's weekly plan.

    Parameters
    ----------
    page_file
        The fixture that builds a page file.
    page_item
        The fixture that builds an item.
    earlier_rows
        The earlier table's rows, to replace the default ones.
    later_rows
        The later table's rows, to replace the default ones.

    Returns
    -------
    tuple[PageFile, PageFile]
        Page index 7, ending in a table whose last row "PHONICS" is cut by the break
        and in a list's first entry, which page extraction read as text. Page index
        8, starting with the table's header row again and the split row's later part
        under "PHONICS (contd)", then the list's later entries as a list item, then
        a paragraph that starts "Part 2".
    """

    earlier = page_file(
        7,
        page_item(
            "p0007-001",
            header_rows=1,
            rows=earlier_rows
            or [["Subject", "Activity"], ["PHONICS", "Blend the short"]],
        ),
        page_item("p0007-002", text="1. Bring a pencil."),
    )
    later = page_file(
        8,
        page_item(
            "p0008-001",
            header_rows=1,
            rows=later_rows
            or [
                ["Subject", "Activity"],
                ["PHONICS (contd)", "vowel sounds"],
                ["WRITING (contd)", "Copy the letters"],
            ],
        ),
        page_item("p0008-002", entries=["Bring a ruler.", "Bring paper."]),
        page_item("p0008-003", text="Part 2 (continued) of the plan."),
    )
    return earlier, later


def _found(failures: list[CheckFailure]) -> list[tuple[object, bool, str]]:
    """Reduce one check's failures to the item each names, its strictness and message.

    Parameters
    ----------
    failures
        The failures.

    Returns
    -------
    list[tuple[object, bool, str]]
        Each failure's item, whether it is strict, and its message.
    """

    return [
        (failure.details.get("item"), failure.strict, failure.message)
        for failure in failures
    ]


def _nested_list_pages(
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
    *,
    opens_page: bool = False,
) -> tuple[PageFile, PageFile]:
    """Build the pages on either side of a break in a nested list.

    Parameters
    ----------
    page_file
        The fixture that builds a page file.
    page_item
        The fixture that builds an item.
    opens_page
        Whether the earlier page's list opens its page, after only its running
        header. Otherwise a paragraph comes first.

    Returns
    -------
    tuple[PageFile, PageFile]
        Page index 9, ending in a list (``p0009-002``) whose entry "1." is at level 0
        and its sub-entry "a." at level 1. Page index 10, opening with a list
        (``p0010-001``) whose entries "b." and "c." are at level 0 there.
    """

    def entries(item: Item, markers: list[tuple[str, int]]) -> Item:
        """Give the list item's entries these markers and levels."""

        assert item.entries is not None
        return item.model_copy(
            update={
                "entries": [
                    entry.model_copy(update={"level": level, "marker": marker})
                    for entry, (marker, level) in zip(
                        item.entries, markers, strict=True
                    )
                ]
            }
        )

    lead = (
        page_item("p0009-001", label="Header", role="artifact", text="Fiscal paper")
        if opens_page
        else page_item("p0009-001", text="The paper sets these aims.")
    )
    earlier = page_file(
        9,
        lead,
        entries(
            page_item("p0009-002", entries=["Collect revenue:", "Raise local taxes."]),
            [("1.", 0), ("a.", 1)],
        ),
    )
    later = page_file(
        10,
        entries(
            page_item("p0010-001", entries=["Collect fees.", "Report each quarter."]),
            [("b.", 0), ("c.", 0)],
        ),
    )
    return earlier, later


def _piece(
    earlier_item: str, later_item: str, join: str, **changes: object
) -> dict[str, object]:
    """Write one continuing piece as a model would answer it.

    Parameters
    ----------
    earlier_item
        The item where the piece ends on the earlier page.
    later_item
        The item where the piece starts on the later page.
    join
        The piece's join.
    **changes
        Other fields to set; the rest are null or empty.

    Returns
    -------
    dict[str, object]
        The piece, as JSON-ready data.
    """

    piece: dict[str, object] = {
        "cell_joins": None,
        "continuing_cells": [] if join in _TABLE_JOINS else None,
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
    piece.update(changes)
    return piece


def _plan_pages(
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
    *,
    later_label: str | None,
) -> tuple[PageFile, PageFile]:
    """Build the pages on either side of a break in a plan whose week label spans rows.

    Parameters
    ----------
    page_file
        The fixture that builds a page file.
    page_item
        The fixture that builds an item.
    later_label
        The text of the later table's cell under the label, ``None`` for an empty
        cell.

    Returns
    -------
    tuple[PageFile, PageFile]
        Page index 7, whose table has a header row, then "Week 1" spanning its last
        two rows beside "Counting" and "Number bonds". Page index 8, whose table
        repeats the header row, then a cell under the label spanning its last two
        rows beside "Shapes" and "Patterns".
    """

    def table(item_id: str, rows: Sequence[Sequence[tuple[str | None, int]]]) -> Item:
        """Build a table item with one header row and these cells and row spans."""

        return page_item(
            item_id,
            kind="table",
            table={
                "header_rows": 1,
                "readings": [],
                "rows": [
                    [
                        {
                            "col_span": 1,
                            "fill": None,
                            "row_span": span,
                            "styles": [],
                            "text": text,
                        }
                        for text, span in row
                    ]
                    for row in rows
                ],
            },
            text=None,
        )

    header = [("Week", 1), ("Topic", 1)]
    earlier = page_file(
        7,
        table(
            "p0007-001",
            [header, [("Week 1", 2), ("Counting", 1)], [("Number bonds", 1)]],
        ),
    )
    later = page_file(
        8,
        table(
            "p0008-001",
            [header, [(later_label, 2), ("Shapes", 1)], [("Patterns", 1)]],
        ),
    )
    return earlier, later


def _statistics_pages(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> tuple[PageFile, PageFile]:
    """Build the pages on either side of a break in a statistics report.

    Parameters
    ----------
    page_file
        The fixture that builds a page file.
    page_item
        The fixture that builds an item.

    Returns
    -------
    tuple[PageFile, PageFile]
        Page index 3 and page index 4. Each has a running header, a table title, a
        table with one header row, a sentence in Arabic and a page number, in that
        order, inside one shaded box. The earlier table's last row is cut by the
        break, and the later page repeats the title after "续表" (continued table)
        and the header row.
    """

    header = "Annual Statistics 2025"
    earlier = page_file(
        3,
        page_item("p0003-001", label="other", role="artifact", text=header),
        page_item(
            "p0003-002", language="zh-Hans", role="heading", text="表 3-1 各地区人口"
        ),
        page_item(
            "p0003-003",
            header_rows=1,
            language="zh-Hans",
            rows=[["地区", "人口"], ["北京", "2189"], ["上海", "24"]],
        ),
        page_item("p0003-004", language="ar", text="وتستمر الجملة التي تبدأ هنا"),
        page_item("p0003-005", role="artifact", text="4"),
        containers=[("p0003-c01", "Shaded box")],
    )
    later = page_file(
        4,
        page_item("p0004-001", role="artifact", text=header),
        page_item(
            "p0004-002",
            language="zh-Hans",
            role="heading",
            text="续表 3-1 各地区人口",
        ),
        page_item(
            "p0004-003",
            header_rows=1,
            language="zh-Hans",
            rows=[["地区", "人口"], [None, "87"], ["广州", "1868"]],
        ),
        page_item("p0004-004", language="ar", text="في الصفحة التالية دون انقطاع."),
        page_item("p0004-005", role="artifact", text="5"),
        containers=[("p0004-c01", "Shaded box")],
    )
    return earlier, later


def _styled(page: PageFile) -> PageFile:
    """Give a page file's texts a bold red run and its cells and boxes a fill.

    Parameters
    ----------
    page
        The page file.

    Returns
    -------
    PageFile
        A copy made with ``styles`` on, whose item texts, entries and table cells each
        have one bold red run over every character, and whose cells and boxes are
        filled.
    """

    def run(text: str) -> list[dict[str, object]]:
        """Write one bold red run over a whole text."""

        return [
            {
                "bold": True,
                "color": "#c00000",
                "end": len(text),
                "italic": False,
                "start": 0,
                "strikethrough": False,
                "underline": False,
            }
        ]

    data = page.model_dump(mode="json")
    data["inputs"]["context"]["styles"] = True
    for container in data["containers"]:
        container["fill"] = "#ffff00"
    for item in data["items"]:
        if item["text"] is not None:
            item["styles"] = run(item["text"])
        for entry in item["entries"] or []:
            entry["styles"] = run(entry["text"])
        for row in [] if item["table"] is None else item["table"]["rows"]:
            for cell in row:
                cell["fill"] = "#f4b6c2"
                if cell["text"] is not None:
                    cell["styles"] = run(cell["text"])
    return PageFile.model_validate(data)


def _table_piece(**changes: object) -> dict[str, object]:
    """Write the right piece for the statistics report's table.

    Parameters
    ----------
    **changes
        Fields to replace.

    Returns
    -------
    dict[str, object]
        The table's split row merged after one repeated header row, with the
        repeated title and its "续表" marker.
    """

    return _piece(
        "p0003-003",
        "p0004-003",
        "merge_split_row",
        cell_joins=[None, "no_space"],
        markers=[{"cell": None, "item": "p0004-002", "row": None, "text": "续表"}],
        repeated_header_rows=1,
        repeated_items=["p0004-002"],
    ) | dict(changes)


def _verdict(
    *pieces: dict[str, object],
    caption_links: Sequence[tuple[str, list[str]]] | None = None,
    containers: list[tuple[str, str]] | None = None,
    mismatched_boxes: list[tuple[str, str]] | None = None,
) -> BreakVerdict:
    """Write a verdict with these pieces, caption links, containers and boxes.

    Parameters
    ----------
    *pieces
        The continuing pieces, from `_piece`.
    caption_links
        The caption links, as ``(caption, items)`` pairs.
    containers
        The continuing containers, as ``(earlier, later)`` ID pairs.
    mismatched_boxes
        The boxes given as a table on one page and a container on the other, as
        ``(earlier, later)`` ID pairs.

    Returns
    -------
    BreakVerdict
        The verdict, with ``continues`` true when it has a piece.
    """

    return BreakVerdict.model_validate(
        {
            "caption_links": [
                {"caption": caption, "items": items}
                for caption, items in caption_links or []
            ],
            "containers": [
                {"earlier": earlier, "later": later}
                for earlier, later in containers or []
            ],
            "continues": bool(pieces),
            "mismatched_boxes": [
                {"earlier": earlier, "later": later}
                for earlier, later in mismatched_boxes or []
            ],
            "pieces": list(pieces),
            "reason": "The table and the sentence carry on.",
        }
    )


def test_a_right_verdict_with_several_pieces_passes_every_check_and_hint(
    break_context: Callable[..., BreakContext],
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
) -> None:
    """A right verdict with a split Chinese table and an Arabic sentence passes.

    The table piece repeats one header row, drops the repeated title and folds its
    "续表" marker, and the shaded box continues. Page furniture sits between the
    pieces on both pages. No check fails, no start marker begins a piece, and the
    break has no review issue.
    """

    earlier, later = _statistics_pages(page_file, page_item)
    verdict = _verdict(
        _table_piece(),
        _piece("p0003-004", "p0004-004", "continue_text", text_join="space"),
        containers=[("p0003-c01", "p0004-c01")],
    )
    context = break_context(
        start_markers=[("الفصل", "Starts a chapter."), ("第", "Starts a chapter.")]
    )

    failures = run_checks(verdict, earlier, later)
    differences = compare_with_hints(verdict, earlier, later, context)

    assert failures == _NO_FAILURES
    assert differences == {"start_markers": []}
    assert (
        review_issues(
            checks=check_results(failures, attempts=1),
            earlier=earlier,
            hints=hint_results(differences),
            later=later,
            verdict=verdict,
            verification=None,
        )
        == []
    )


def test_a_join_that_breaks_its_rules_fails_the_joins_check(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """Code that is dehyphenated and a new entry with a text join fail ``joins``.

    Code joins only with a newline, and ``new_entry`` sets no text join. Every
    other check passes.
    """

    earlier, later = _code_and_list_pages(page_file, page_item)
    verdict = _verdict(
        _piece("p0005-001", "p0006-001", "continue_text", text_join="dehyphenate"),
        _piece("p0005-002", "p0006-002", "new_entry", text_join="space"),
    )

    failures = run_checks(verdict, earlier, later)

    assert failures == _NO_FAILURES | {
        "joins": [
            CheckFailure(
                details={"item": "p0005-001"},
                left_because=None,
                message="joins: piece 1 (p0005-001 to p0006-001) joins code with "
                "text_join dehyphenate, but code joins with newline",
                page_index=5,
                strict=True,
            ),
            CheckFailure(
                details={"item": "p0005-002"},
                left_because=None,
                message="joins: piece 2 (p0005-002 to p0006-002) uses new_entry, so "
                "text_join must be null",
                page_index=None,
                strict=True,
            ),
        ]
    }


def test_a_new_entry_from_a_text_item_and_a_repeated_row_label_pass_every_check(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """A list read as text on the earlier page can start a new entry on the later one.

    The second piece starts a new entry from the text item "1. Bring a pencil." The
    first piece merges the split row, whose label is printed again as "PHONICS
    (contd)", so that cell only repeats the cell above it and its cell join is
    ``repeat``, with the marker folded. No check fails.
    """

    earlier, later = _curriculum_pages(page_file, page_item)
    verdict = _verdict(
        _piece(
            "p0007-001",
            "p0008-001",
            "merge_split_row",
            cell_joins=["repeat", "space"],
            markers=[{"cell": 0, "item": "p0008-001", "row": 1, "text": "(contd)"}],
            repeated_header_rows=1,
        ),
        _piece("p0007-002", "p0008-002", "new_entry"),
    )

    assert run_checks(verdict, earlier, later) == _NO_FAILURES


def test_a_newline_cell_join_after_a_finished_line_passes_every_check(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """A split cell that ends a finished line can join its later part on a new line.

    The "PHONICS" row's activity cell ends with the finished line "Blend the short
    vowel sounds." on the earlier page, and its later part starts the new bullet
    "• Read the word list." So the label cell repeats and the activity cell joins
    with ``newline``. No check fails.
    """

    earlier, later = _curriculum_pages(
        page_file,
        page_item,
        earlier_rows=[
            ["Subject", "Activity"],
            ["PHONICS", "Blend the short vowel sounds."],
        ],
        later_rows=[
            ["Subject", "Activity"],
            ["PHONICS (contd)", "• Read the word list."],
            ["WRITING (contd)", "Copy the letters"],
        ],
    )
    verdict = _verdict(
        _piece(
            "p0007-001",
            "p0008-001",
            "merge_split_row",
            cell_joins=["repeat", "newline"],
            markers=[{"cell": 0, "item": "p0008-001", "row": 1, "text": "(contd)"}],
            repeated_header_rows=1,
        )
    )

    assert run_checks(verdict, earlier, later) == _NO_FAILURES


def test_a_new_entry_into_text_and_a_repeat_text_join_fail_the_joins_check(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """``new_entry`` must start in a list item, and ``repeat`` is for cells only.

    The first piece starts a new entry in the paragraph "Part 2 (continued) of the
    plan.", and the second joins that paragraph's text with ``repeat``. Each fails
    ``joins`` and nothing else.
    """

    earlier, later = _curriculum_pages(page_file, page_item)
    new_entry = _verdict(_piece("p0007-002", "p0008-003", "new_entry"))
    repeat = _verdict(
        _piece("p0007-002", "p0008-003", "continue_text", text_join="repeat")
    )

    assert [run_checks(verdict, earlier, later) for verdict in (new_entry, repeat)] == [
        _NO_FAILURES
        | {
            "joins": [
                CheckFailure(
                    details={"item": "p0008-003"},
                    left_because=None,
                    message="joins: piece 1 (p0007-002 to p0008-003) uses new_entry, "
                    "which starts in list items, but it starts in p0008-003, a text "
                    "item",
                    page_index=8,
                    strict=True,
                )
            ]
        },
        _NO_FAILURES
        | {
            "joins": [
                CheckFailure(
                    details={"item": "p0007-002"},
                    left_because=None,
                    message="joins: piece 1 (p0007-002 to p0008-003) joins text with "
                    "text_join repeat, but text joins with space, no_space or "
                    "dehyphenate. repeat is only for cells, in cell_joins and "
                    "continuing_cells",
                    page_index=7,
                    strict=True,
                )
            ]
        },
    ]


@pytest.mark.parametrize("marker", ["1.", " "], ids=["numbered", "blank"])
def test_a_lead_in_joined_into_a_numbered_entry_fails_the_joins_check(
    marker: str, page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """A lead-in may carry on into a list's first entry only when it has no marker.

    The earlier page ends with the lead-in "Before you start, do these steps:" and
    the later page starts with a list. The piece carries the lead-in on into the
    list's first entry. When that entry's marker is "1.", a printed number starts a
    new entry, so the piece fails ``joins``, which is not strict. When its marker is
    blank, every check passes.
    """

    steps = page_item("p0006-001", entries=["Open the file.", "Read each row."])
    assert steps.entries is not None
    first, second = steps.entries
    earlier = page_file(
        5, page_item("p0005-001", text="Before you start, do these steps:")
    )
    later = page_file(
        6,
        steps.model_copy(
            update={"entries": [first.model_copy(update={"marker": marker}), second]}
        ),
    )
    verdict = _verdict(
        _piece(
            "p0005-001",
            "p0006-001",
            "continue_entry",
            later_entry="p0006-001.1",
            text_join="space",
        )
    )

    expected = (
        []
        if not marker.strip()
        else [
            CheckFailure(
                details={"entry": "p0006-001.1", "item": "p0006-001"},
                left_because=None,
                message="joins: piece 1 (p0005-001 to p0006-001) uses continue_entry, "
                "but p0006-001.1 has its own marker '1.', and a printed number or "
                "bullet starts a new entry, so no text carries on into it",
                page_index=6,
                strict=False,
            )
        ]
    )
    assert run_checks(verdict, earlier, later) == _NO_FAILURES | {"joins": expected}


@pytest.mark.parametrize(
    ("join", "fields", "opens_page", "expected"),
    [
        pytest.param(
            "new_entry",
            {"level_change": None},
            False,
            [("p0009-002", True, "uses new_entry, so level_change must be set")],
            id="new-entry-without-a-level-change",
        ),
        pytest.param(
            "continue_entry",
            {
                "earlier_entry": "p0009-002.2",
                "later_entry": "p0010-001.1",
                "level_change": 0,
                "text_join": "space",
            },
            False,
            [
                (
                    "p0009-002",
                    True,
                    "uses continue_entry, so level_change must be null",
                ),
                ("p0010-001", False, "but p0010-001.1 has its own marker 'b.'"),
            ],
            id="level-change-on-another-join",
        ),
        pytest.param(
            "new_entry",
            {"level_change": 2},
            False,
            [
                (
                    "p0010-001",
                    True,
                    "has level_change 2, but an entry sits at most one level below "
                    "the entry before it, so level_change is at most 1",
                )
            ],
            id="two-levels-deeper",
        ),
        pytest.param(
            "new_entry",
            {"level_change": -2},
            False,
            [
                (
                    "p0009-002",
                    False,
                    "has level_change -2, but the entry it ends in, in p0009-002, is "
                    "at level 1 on its page, so the entry after the break goes back "
                    "out at most 1 level and level_change is at least -1",
                )
            ],
            id="out-past-the-page-s-outermost-list",
        ),
        pytest.param(
            "new_entry",
            {"level_change": -2},
            True,
            [],
            id="out-past-a-list-that-opens-its-page",
        ),
    ],
)
def test_a_level_change_outside_its_limits_fails_the_joins_check(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    expected: list[tuple[object, bool, str]],
    fields: dict[str, object],
    join: str,
    opens_page: bool,
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
) -> None:
    """``level_change`` is set on ``new_entry`` only, and within the page's depth.

    The earlier page's list ends in the sub-entry "a.", at level 1, and the later
    page's list opens with "b." at level 0. A ``new_entry`` with no level change, or
    a level change on ``continue_entry``, fails ``joins`` strictly, as does a new
    entry two levels deeper. Going back out two levels from an entry at level 1
    fails ``joins``, but not strictly, unless the earlier list opens its page after
    only page furniture, since that list may carry on from the page before.
    """

    earlier, later = _nested_list_pages(page_file, page_item, opens_page=opens_page)
    verdict = _verdict(_piece("p0009-002", "p0010-001", join, **fields))

    failures = run_checks(verdict, earlier, later)

    assert failures | {"joins": []} == _NO_FAILURES
    found = _found(failures["joins"])
    assert len(found) == len(expected), found
    for (item, strict, message), (want_item, want_strict, words) in zip(
        found, expected, strict=True
    ):
        assert (item, strict) == (want_item, want_strict), message
        assert words in message


def test_caption_links_in_either_direction_pass_every_check(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """A caption on either page can be linked to a table or figure on the other.

    "Figure 2: Growth projections", at the foot of the earlier page and flagged
    ``after``, names the chart on the later page, and the source line at the top
    of the later page, flagged ``before``, names the earlier page's table. Page
    furniture sits between them on both pages. Nothing continues, and no check
    fails.
    """

    earlier, later = _caption_pages(page_file, page_item)
    verdict = _verdict(
        caption_links=[("p0017-003", ["p0018-003"]), ("p0018-002", ["p0017-002"])]
    )

    assert run_checks(verdict, earlier, later) == _NO_FAILURES


@pytest.mark.parametrize(
    ("links", "flag", "expected"),
    [
        pytest.param(
            [("p0017-003", [])],
            "after",
            [("p0017-003", True, "the caption link of p0017-003 names no item")],
            id="no-items",
        ),
        pytest.param(
            [("p0017-003", ["p0018-003", "p0018-003"])],
            "after",
            [("p0018-003", True, "names p0018-003 2 times. Name each item once")],
            id="an-item-twice",
        ),
        pytest.param(
            [("p0017-099", ["p0018-003"])],
            "after",
            [
                (
                    "p0017-099",
                    True,
                    "names p0017-099 as its caption, which is not an item on either "
                    "page",
                ),
                ("p0017-003", False, "no caption link names it"),
            ],
            id="a-caption-on-neither-page",
        ),
        pytest.param(
            [("p0017-001", ["p0018-003"])],
            "after",
            [
                ("p0017-001", True, "but its role is body. Only an item with role"),
                ("p0017-003", False, "no caption link names it"),
            ],
            id="a-caption-that-is-body-text",
        ),
        pytest.param(
            [("p0017-003", ["p0018-099"])],
            "after",
            [
                (
                    "p0018-099",
                    True,
                    "names p0018-099, which is not an item on either page",
                )
            ],
            id="an-item-on-neither-page",
        ),
        pytest.param(
            [("p0017-003", ["p0017-002"])],
            "after",
            [
                (
                    "p0017-002",
                    True,
                    "names p0017-002, which is on the page before the break, the "
                    "same page as its caption",
                )
            ],
            id="an-item-on-the-caption-s-page",
        ),
        pytest.param(
            [("p0017-003", ["p0018-004"])],
            "after",
            [
                (
                    "p0018-004",
                    True,
                    "names p0018-004, which is a text item. A link names only tables "
                    "and figures",
                )
            ],
            id="a-text-item",
        ),
        pytest.param(
            [("p0017-003", ["p0018-005"])],
            "after",
            [("p0018-005", True, "which is page furniture (role artifact)")],
            id="page-furniture",
        ),
        pytest.param(
            [("p0017-003", ["p0018-003"]), ("p0017-003", ["p0018-003"])],
            "after",
            [("p0017-003", True, "p0017-003 is the caption of 2 caption links")],
            id="a-caption-in-two-links",
        ),
        pytest.param(
            [("p0017-003", ["p0018-003"])],
            None,
            [
                (
                    "p0017-003",
                    False,
                    "links p0017-003, on the page before the break, to the page "
                    "after the break, but page extraction gave it caption_of_page "
                    "null, not after",
                )
            ],
            id="a-caption-not-flagged-across-the-break",
        ),
        pytest.param(
            [],
            "after",
            [
                (
                    "p0017-003",
                    False,
                    "p0017-003, on the page before the break, is a caption with "
                    "caption_of_page after, but no caption link names it",
                )
            ],
            id="a-flagged-caption-with-no-link",
        ),
    ],
)
def test_a_caption_link_that_breaks_a_rule_fails_the_caption_links_check(
    expected: list[tuple[object, bool, str]],
    flag: str | None,
    links: list[tuple[str, list[str]]],
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
) -> None:
    """Each broken rule of a caption link is one ``caption_links`` failure.

    A link must name items, each once, and its caption must be an item with role
    caption on either page, in one link only. Each item must be a table or figure
    on the caption's other page that is not page furniture. These failures are
    strict. A caption whose ``caption_of_page`` does not point across the break, and
    a caption flagged across the break that no link names, fail but not strictly.
    The source line at the top of the later page is linked to its table in every
    verdict, and no other check fails.
    """

    earlier, later = _caption_pages(page_file, page_item, flag=flag)
    verdict = _verdict(caption_links=[*links, ("p0018-002", ["p0017-002"])])

    failures = run_checks(verdict, earlier, later)

    assert failures | {"caption_links": []} == _NO_FAILURES
    found = _found(failures["caption_links"])
    assert len(found) == len(expected), found
    for (item, strict, message), (want_item, want_strict, words) in zip(
        found, expected, strict=True
    ):
        assert (item, strict) == (want_item, want_strict), message
        assert words in message


@pytest.mark.parametrize(
    ("join", "cells", "cell_joins", "message", "page_index"),
    [
        pytest.param(
            "append_rows",
            [
                {
                    "earlier_cell": 5,
                    "earlier_row": 1,
                    "later_cell": 0,
                    "text_join": "space",
                }
            ],
            None,
            "continuing_cells[0] names cell 5 of row 1 of p0007-001, which p0007-001 "
            "does not have",
            7,
            id="an earlier cell the table does not have",
        ),
        pytest.param(
            "append_rows",
            [
                {
                    "earlier_cell": 1,
                    "earlier_row": 1,
                    "later_cell": None,
                    "text_join": None,
                }
            ],
            None,
            "continuing_cells[0] names cell 1 of row 1 of p0007-001, whose rows end at "
            "row 1, but a cell that goes on past the break reaches row 2, the last row "
            "of p0007-001",
            7,
            id="an earlier cell whose rows end above the last row",
        ),
        pytest.param(
            "append_rows",
            [
                {
                    "earlier_cell": 0,
                    "earlier_row": 1,
                    "later_cell": 2,
                    "text_join": "space",
                }
            ],
            None,
            "continuing_cells[0] names cell 2 as its later cell, but row 1 of "
            "p0008-001, its first row after the repeated header rows, has 2 cells",
            8,
            id="a later cell the first row after the header does not have",
        ),
        pytest.param(
            "append_rows",
            [
                {
                    "earlier_cell": 0,
                    "earlier_row": 1,
                    "later_cell": None,
                    "text_join": "space",
                }
            ],
            None,
            "continuing_cells[0] has no later cell, so its text_join must be null",
            7,
            id="a text join with no later cell",
        ),
        pytest.param(
            "append_rows",
            [
                {
                    "earlier_cell": 0,
                    "earlier_row": 1,
                    "later_cell": 0,
                    "text_join": "space",
                },
                {
                    "earlier_cell": 0,
                    "earlier_row": 1,
                    "later_cell": None,
                    "text_join": None,
                },
            ],
            None,
            "names cell 0 of row 1 of p0007-001 in 2 continuing cells, and each cell "
            "goes on in one at most",
            7,
            id="an earlier cell named twice",
        ),
        pytest.param(
            "merge_split_row",
            [
                {
                    "earlier_cell": 0,
                    "earlier_row": 1,
                    "later_cell": 0,
                    "text_join": "space",
                }
            ],
            ["space", "space"],
            "continuing_cells[0] names cell 0 of row 1 of p0008-001 as its later cell, "
            "so that cell's value in cell_joins must be null, not space",
            8,
            id="a named later cell with a value in cell_joins",
        ),
    ],
)
def test_a_continuing_cell_that_breaks_its_rules_fails_the_joins_check(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    cell_joins: list[str] | None,
    cells: list[dict[str, object]],
    join: str,
    message: str,
    page_file: Callable[..., PageFile],
    page_index: int,
    page_item: Callable[..., Item],
) -> None:
    """A continuing cell must name cells its two tables have, each once.

    The week label spans the earlier table's last two rows and goes on beside the
    later table's first row after its repeated header row. Each verdict names one
    continuing cell wrongly, and ``joins`` alone fails, naming the problem.
    """

    earlier, later = _plan_pages(page_file, page_item, later_label="and patterns")
    verdict = _verdict(
        _piece(
            "p0007-001",
            "p0008-001",
            join,
            cell_joins=cell_joins,
            continuing_cells=cells,
            repeated_header_rows=1,
        )
    )

    failures = run_checks(verdict, earlier, later)

    assert failures == _NO_FAILURES | {"joins": failures["joins"]}
    assert [(failure.message, failure.page_index) for failure in failures["joins"]] == [
        (f"joins: piece 1 (p0007-001 to p0008-001) {message}", page_index)
    ]


def test_a_title_cut_by_the_break_joins_two_headings_and_passes_every_check(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """A heading carries on into the heading that opens the later page.

    The break cuts a two-line title. Its first line ends the earlier page and its
    second line opens the later page, both with role heading. Joining them with
    ``continue_text`` fails no check.
    """

    earlier = page_file(
        11,
        page_item("p0011-001", text="Revenue rose in every quarter."),
        page_item(
            "p0011-002",
            label="Heading",
            role="heading",
            text="Revenue by County and",
        ),
    )
    later = page_file(
        12,
        page_item("p0012-001", label="Heading", role="heading", text="Sector, 2025"),
        page_item("p0012-002", text="Each county reports its own revenue."),
    )
    verdict = _verdict(
        _piece("p0011-002", "p0012-001", "continue_text", text_join="space")
    )

    assert run_checks(verdict, earlier, later) == _NO_FAILURES


def test_a_piece_that_ends_in_page_furniture_fails_the_furniture_check(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """A sentence joined from the page number fails ``furniture`` and nothing else."""

    earlier, later = _statistics_pages(page_file, page_item)
    verdict = _verdict(
        _piece("p0003-005", "p0004-004", "continue_text", text_join="space")
    )

    failures = run_checks(verdict, earlier, later)

    assert failures == _NO_FAILURES | {
        "furniture": [
            CheckFailure(
                details={"item": "p0003-005"},
                left_because=None,
                message="furniture: piece 1 (p0003-005 to p0004-004) ends in "
                "p0003-005, which is page furniture (role artifact). Page furniture "
                "does not continue across a break",
                page_index=3,
                strict=True,
            )
        ]
    }


def test_header_rows_that_do_not_repeat_the_earlier_header_fail_header_rows(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """Counting the merged row as a second header row fails ``header_rows``.

    The later table's second row matches none of the earlier table's first three
    rows after the one its first row matched.
    """

    earlier, later = _statistics_pages(page_file, page_item)
    verdict = _verdict(
        _piece("p0003-003", "p0004-003", "append_rows", repeated_header_rows=2)
    )

    failures = run_checks(verdict, earlier, later)

    assert failures == _NO_FAILURES | {
        "header_rows": [
            CheckFailure(
                details={"item": "p0004-003", "row": 1},
                left_because=None,
                message="header_rows: piece 1 (p0003-003 to p0004-003) says the first "
                "2 rows of p0004-003 repeat the header of p0003-003, but row 1 of "
                "p0004-003 matches none of the first 3 rows of p0003-003, in order",
                page_index=4,
                strict=False,
            )
        ]
    }


def test_a_repeated_item_the_earlier_page_did_not_print_fails_repeats(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """Naming the Arabic sentence as a repeat of the table's title fails ``repeats``.

    It comes after the continuation starts, and its text is not on the earlier page.
    The repeated title itself, whose text holds the earlier title, passes.
    """

    earlier, later = _statistics_pages(page_file, page_item)
    verdict = _verdict(_table_piece(repeated_items=["p0004-002", "p0004-004"]))

    failures = run_checks(verdict, earlier, later)

    assert failures == _NO_FAILURES | {
        "repeats": [
            CheckFailure(
                details={"item": "p0004-004", "later_item": "p0004-003"},
                left_because=None,
                message="repeats: piece 1 (p0003-003 to p0004-003) names p0004-004 as "
                "a repeated item, but it follows p0004-003. Repeated items must come "
                "before the continuation starts",
                page_index=4,
                strict=True,
            ),
            CheckFailure(
                details={"item": "p0004-004"},
                left_because=None,
                message="repeats: piece 1 (p0003-003 to p0004-003) names p0004-004 as "
                "a repeated item, but its text matches no text printed on the earlier "
                "page",
                page_index=4,
                strict=False,
            ),
        ]
    }


def test_repeat_cells_with_no_text_or_another_text_fail_the_repeats_check(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """A ``repeat`` cell must hold text that some cell of the split row printed.

    The merged row's first cell is empty and its second holds "vowel sounds", which
    neither "PHONICS" nor "Blend the short" holds. Both cells' ``repeat`` fail
    ``repeats``.
    """

    earlier, later = _curriculum_pages(
        page_file,
        page_item,
        later_rows=[["Subject", "Activity"], [None, "vowel sounds"]],
    )
    verdict = _verdict(
        _piece(
            "p0007-001",
            "p0008-001",
            "merge_split_row",
            cell_joins=["repeat", "repeat"],
            repeated_header_rows=1,
        )
    )

    failures = run_checks(verdict, earlier, later)

    assert failures == _NO_FAILURES | {
        "repeats": [
            CheckFailure(
                details={"cell": 0, "item": "p0008-001", "row": 1},
                left_because=None,
                message="repeats: piece 1 (p0007-001 to p0008-001) gives cell 0 of "
                "row 1 of p0008-001 the cell join repeat, but that cell has no text",
                page_index=8,
                strict=True,
            ),
            CheckFailure(
                details={"cell": 1, "item": "p0008-001", "row": 1},
                left_because=None,
                message="repeats: piece 1 (p0007-001 to p0008-001) gives cell 1 of "
                "row 1 of p0008-001 the cell join repeat, but its text matches no "
                "cell of the split row, the last row of p0007-001",
                page_index=8,
                strict=False,
            ),
        ]
    }


@pytest.mark.parametrize(
    ("later_label", "problem", "strict"),
    [
        pytest.param(None, "that cell has no text", True, id="an empty later cell"),
        pytest.param(
            "Week 2",
            "its text does not match the text of cell 0 of row 1 of p0007-001",
            False,
            id="another text",
        ),
    ],
)
def test_a_continuing_cell_repeat_with_no_text_or_another_text_fails_repeats(
    later_label: str | None,
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
    problem: str,
    strict: bool,
) -> None:
    """A continuing cell's ``repeat`` needs a later cell printing its earlier text.

    The verdict says the week label goes on and the cell under it only repeats it,
    but that cell is empty or holds another week. ``repeats`` alone fails. An empty
    cell is strict, since no page makes it right. Another text is not strict, since
    the pages may show the cell repeats it anyway.
    """

    earlier, later = _plan_pages(page_file, page_item, later_label=later_label)
    verdict = _verdict(
        _piece(
            "p0007-001",
            "p0008-001",
            "append_rows",
            continuing_cells=[
                {
                    "earlier_cell": 0,
                    "earlier_row": 1,
                    "later_cell": 0,
                    "text_join": "repeat",
                }
            ],
            repeated_header_rows=1,
        )
    )

    failures = run_checks(verdict, earlier, later)

    assert failures == _NO_FAILURES | {
        "repeats": [
            CheckFailure(
                details={"cell": 0, "item": "p0008-001", "row": 1},
                left_because=None,
                message="repeats: piece 1 (p0007-001 to p0008-001) continuing_cells[0] "
                "gives cell 0 of row 1 of p0008-001 the text join repeat, but "
                f"{problem}",
                page_index=8,
                strict=strict,
            )
        ]
    }


def test_a_marker_its_table_cell_does_not_hold_fails_the_markers_check(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """A "续" marker put on the cell "广州" fails ``markers``; the title's passes."""

    earlier, later = _statistics_pages(page_file, page_item)
    verdict = _verdict(
        _table_piece(
            markers=[
                {"cell": None, "item": "p0004-002", "row": None, "text": "续表"},
                {"cell": 0, "item": "p0004-003", "row": 2, "text": "续"},
            ]
        )
    )

    failures = run_checks(verdict, earlier, later)

    assert failures == _NO_FAILURES | {
        "markers": [
            CheckFailure(
                details={"cell": 0, "item": "p0004-003", "row": 2},
                left_because=None,
                message="markers: piece 1 (p0003-003 to p0004-003) has the marker "
                "'续' on row 2, cell 0 of p0004-003, but the text of row 2, cell 0 "
                "of p0004-003 does not contain it",
                page_index=4,
                strict=False,
            )
        ]
    }


def test_styled_pages_give_every_check_and_hint_the_results_unstyled_pages_give(
    break_context: Callable[..., BreakContext],
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
) -> None:
    """Styles and fills on both pages change no check's or hint's result.

    Every text and cell of the statistics report gets a bold red run over all of it,
    and every cell and box a fill. A right verdict, one with a "续" marker its cell
    does not hold, and one that names the Arabic sentence as a repeated item give the
    same check failures and hint differences on the styled pages as on the plain
    ones.
    """

    earlier, later = _statistics_pages(page_file, page_item)
    styled = (_styled(earlier), _styled(later))
    assert [
        (item.styles[0].bold, item.styles[0].end == len(item.text))
        for item in styled[0].items
        if item.text is not None
    ] == [(True, True)] * 4
    context = break_context(
        start_markers=[("الفصل", "Starts a chapter."), ("第", "Starts a chapter.")]
    )
    verdicts = [
        _verdict(
            _table_piece(),
            _piece("p0003-004", "p0004-004", "continue_text", text_join="space"),
            containers=[("p0003-c01", "p0004-c01")],
        ),
        _verdict(
            _table_piece(
                markers=[
                    {"cell": None, "item": "p0004-002", "row": None, "text": "续表"},
                    {"cell": 0, "item": "p0004-003", "row": 2, "text": "续"},
                ]
            )
        ),
        _verdict(_table_piece(repeated_items=["p0004-002", "p0004-004"])),
    ]

    plain_failures = [run_checks(verdict, earlier, later) for verdict in verdicts]
    styled_failures = [run_checks(verdict, *styled) for verdict in verdicts]
    plain_hints = [
        compare_with_hints(verdict, earlier, later, context) for verdict in verdicts
    ]
    styled_hints = [
        compare_with_hints(verdict, *styled, context) for verdict in verdicts
    ]

    assert [
        sorted(name for name, found in failures.items() if found)
        for failures in plain_failures
    ] == [[], ["markers"], ["repeats"]]
    assert styled_failures == plain_failures
    assert styled_hints == plain_hints


def test_an_unknown_item_an_entry_of_another_item_and_a_container_fail_ids(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """``ids`` names each ID that is not where the verdict puts it.

    The first piece ends in an item the earlier page does not have, the second ends
    in an entry of the later page's list, and the container named on the later page
    does not exist there.
    """

    earlier, later = _code_and_list_pages(page_file, page_item)
    verdict = _verdict(
        _piece("p0005-007", "p0006-001", "continue_text", text_join="newline"),
        _piece(
            "p0005-002",
            "p0006-002",
            "continue_entry",
            earlier_entry="p0006-002.1",
            later_entry="p0006-002.1",
            text_join="space",
        ),
        containers=[("p0005-c01", "p0006-c02")],
    )

    assert check_ids(verdict, earlier, later) == [
        CheckFailure(
            details={"item": "p0005-007"},
            left_because=None,
            message="ids: piece 1 (p0005-007 to p0006-001) ends in p0005-007, which "
            "is not an item on the earlier page",
            page_index=5,
            strict=True,
        ),
        CheckFailure(
            details={"entry": "p0006-002.1", "item": "p0005-002"},
            left_because=None,
            message="ids: piece 2 (p0005-002 to p0006-002) ends in the entry "
            "p0006-002.1, which is not an entry of p0005-002",
            page_index=5,
            strict=True,
        ),
        CheckFailure(
            details={"container": "p0006-c02"},
            left_because=None,
            message="ids: containers names p0006-c02, which is not a container on "
            "the later page",
            page_index=6,
            strict=True,
        ),
    ]


def test_boxes_in_two_forms_either_way_round_pass_every_check(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """A box given as a table on one page and a container on the other passes.

    One box is a table before the break and a container after it, the other a
    container before and a table after. With nothing else carrying on, no check
    fails, so no box can send the verdict back.
    """

    earlier, later = _box_pages(page_file, page_item)
    verdict = _verdict(
        mismatched_boxes=[("p0005-002", "p0006-c01"), ("p0005-c01", "p0006-002")]
    )

    assert run_checks(verdict, earlier, later) == _NO_FAILURES


@pytest.mark.parametrize(
    ("box", "reason", "details", "page_index"),
    [
        (("p0005-002", "p0006-002"), "both tables", {"item": "p0005-002"}, 5),
        (("p0005-c01", "p0006-c01"), "both containers", {"container": "p0005-c01"}, 5),
        (
            ("p0005-002", "p0006-c09"),
            "not a table item or a container on the later page",
            {"container": "p0006-c09"},
            6,
        ),
        (
            ("p0005-002", "p0006-003"),
            "not a table item or a container on the later page",
            {"item": "p0006-003"},
            6,
        ),
    ],
    ids=["two-tables", "two-containers", "missing-id", "text-item"],
)
def test_a_box_in_two_forms_that_is_not_one_table_and_one_container_fails_ids(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    box: tuple[str, str],
    details: dict[str, str],
    page_file: Callable[..., PageFile],
    page_index: int,
    page_item: Callable[..., Item],
    reason: str,
) -> None:
    """A box in two forms must pair a table item on one page with a container.

    Two tables, two containers, an ID the later page does not have and a text item
    each fail ``ids`` once, naming the ID under ``item`` for an item and
    ``container`` otherwise, on the page it is named for. No other check fails.
    """

    earlier, later = _box_pages(page_file, page_item)

    failures = run_checks(_verdict(mismatched_boxes=[box]), earlier, later)

    (failure,) = failures["ids"]
    assert reason in failure.message
    assert (failure.details, failure.page_index) == (details, page_index)
    assert {name: found for name, found in failures.items() if name != "ids"} == {
        name: [] for name in CHECKS if name != "ids"
    }


def test_an_id_named_as_a_continuing_container_and_a_box_in_two_forms_fails_duplicates(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """One container cannot carry on both as itself and as a box in two forms.

    The later page's container is named in ``containers`` and in
    ``mismatched_boxes``. Each entry alone is right, so only ``duplicates`` fails,
    once, naming the container on the later page.
    """

    earlier, later = _box_pages(page_file, page_item)
    verdict = _verdict(
        containers=[("p0005-c01", "p0006-c01")],
        mismatched_boxes=[("p0005-002", "p0006-c01")],
    )

    failures = run_checks(verdict, earlier, later)

    assert failures == _NO_FAILURES | {
        "duplicates": [
            CheckFailure(
                details={"container": "p0006-c01"},
                left_because=None,
                message="duplicates: p0006-c01 is named more than once on the later "
                "page across containers and mismatched_boxes",
                page_index=6,
                strict=True,
            )
        ]
    }


def test_page_files_that_break_their_own_rules_go_through_every_check_and_prompt(
    break_context: Callable[..., BreakContext],
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
) -> None:
    """Page files page extraction could not fix are checked and sent without error.

    The pages have a failed check of their own, a column order that does not fit
    their direction, items in a container that does not exist or captioning one that
    does not, a table item with no table, list items with no entries or none at all,
    a figure with no figure, a repeated ID and a ragged table with more header rows
    than rows. Start markers with no letters or digits are skipped. The checks
    report what they can, and the prompt lists every item.
    """

    failed_check = {
        "attempts": 3,
        "failures": [{"details": {}, "message": "boxes: overlap", "page_index": 1}],
        "name": "boxes",
        "passed": False,
    }
    earlier = page_file(
        1,
        page_item("p0001-001", caption_of=["p0001-099"], container="p0001-c07"),
        page_item("p0001-002", kind="table", table=None, text=None),
        page_item("p0001-003", entries=None, kind="list", text=None),
        page_item("p0001-001", text="The same ID again."),
        page_item("p0001-005", figure=None, kind="figure", text=None),
        column_order="right_to_left",
    ).model_copy(update={"checks": [failed_check]})
    later = page_file(
        2,
        page_item("p0002-001", header_rows=5, rows=[["a", "b"], ["c"]]),
        page_item("p0002-002", entries=[]),
    )
    verdict = _verdict(
        _piece("p0001-002", "p0002-001", "append_rows", repeated_header_rows=1),
        _piece(
            "p0001-003",
            "p0002-002",
            "continue_entry",
            earlier_entry="p0001-003.1",
            markers=[{"cell": 1, "item": "p0002-001", "row": 1, "text": "x"}],
            text_join="space",
        ),
    )
    context = break_context(start_markers=[("", "Nothing."), ("—", "A dash.")])

    failures = run_checks(verdict, earlier, later)
    differences = compare_with_hints(verdict, earlier, later, context)
    issues = review_issues(
        checks=check_results(failures, attempts=3),
        earlier=earlier,
        hints=hint_results(differences),
        later=later,
        verdict=verdict,
        verification=None,
    )
    judged = judge_break(context, earlier=earlier, later=later)

    messages = [failure.message for found in failures.values() for failure in found]
    assert messages == [
        "ids: piece 2 (p0001-003 to p0002-002) ends in the entry p0001-003.1, which "
        "is not an entry of p0001-003",
        "ids: piece 2 (p0001-003 to p0002-002) has the marker 'x' on row 1, cell 1 "
        "of p0002-001, but row 1 of p0002-001 has no cell 1",
        "joins: piece 2 (p0001-003 to p0002-002) uses continue_entry, but p0001-003 "
        "is a list item with no entries",
        "joins: piece 2 (p0001-003 to p0002-002) uses continue_entry, but p0002-002 "
        "is a list item with no entries",
        "header_rows: piece 1 (p0001-002 to p0002-001) says the first 1 rows of "
        "p0002-001 repeat the header of p0001-002, but p0001-002 has no table",
    ]
    assert differences == {"start_markers": []}
    assert len(issues) == len(messages)
    for item_id in ("p0001-002", "p0001-003", "p0001-005"):
        assert f'"id": "{item_id}"' in judged.earlier_text
    assert '"id": "p0002-002", "kind": "list"' in judged.later_text


def test_a_piece_that_starts_with_a_start_marker_is_a_hint_difference_only(
    break_context: Callable[..., BreakContext],
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
) -> None:
    """A start marker at a piece's start is a difference, never a retry message.

    The Arabic sentence on the later page begins with the survey's start marker
    "في". The difference names the piece's start, and the retry message for the
    verdict's check failure leaves it out. The difference is a review issue when no
    verifier ran or the verifier's verdict differs, and not when it matches.
    """

    earlier, later = _statistics_pages(page_file, page_item)
    verdict = BreakVerdict.model_validate(
        {
            "caption_links": [],
            "containers": [],
            "continues": False,
            "mismatched_boxes": [],
            "pieces": [
                _piece("p0003-004", "p0004-004", "continue_text", text_join="space")
            ],
            "reason": "The sentence carries on.",
        }
    )
    context = break_context(start_markers=[("في", "Starts a new section.")])

    failures = run_checks(verdict, earlier, later)
    differences = compare_with_hints(verdict, earlier, later, context)
    message = retry_message(failures)
    checks = check_results(failures, attempts=3)
    hints = hint_results(differences)
    continuing = verdict.model_copy(update={"continues": True})
    matched, differed = (
        BreakVerification(
            attempts=1,
            checks=check_results(run_checks(other, earlier, later), attempts=1),
            differences=compare_verdicts(verdict, other, page_index=3),
            verdict=other,
        )
        for other in (verdict, continuing)
    )

    assert differences == {
        "start_markers": [
            CheckFailure(
                details={"entry": None, "item": "p0004-004", "marker": "في"},
                left_because=None,
                message="start_markers: piece 1 (p0003-004 to p0004-004) starts with "
                "'في', which the survey found marks where a new unit of content "
                "starts, and the verdict joins it to the earlier page",
                page_index=4,
                strict=False,
            )
        ]
    }
    assert [name for name, found in failures.items() if found] == ["continues"]
    assert "continues is false" in message
    assert "start_markers" not in message
    assert "في" not in message
    assert [
        issue.check
        for issue in review_issues(
            checks=checks,
            earlier=earlier,
            hints=hints,
            later=later,
            verdict=verdict,
            verification=None,
        )
    ] == ["continues", "start_markers"]
    assert [
        [
            issue.check
            for issue in review_issues(
                checks=checks,
                earlier=earlier,
                hints=hints,
                later=later,
                verdict=verdict,
                verification=verification,
            )
        ]
        for verification in (matched, differed)
    ] == [["continues"], ["continues", "start_markers", "verdicts_differ"]]
    assert check_joins(verdict, earlier, later) == []


@pytest.mark.parametrize(
    ("piece", "differs"),
    [
        (
            _piece("p0007-001", "p0008-001", "append_rows", repeated_header_rows=1),
            False,
        ),
        (
            _piece(
                "p0007-002",
                "p0008-003",
                "continue_text",
                markers=[
                    {
                        "cell": None,
                        "item": "p0008-003",
                        "row": None,
                        "text": "continued",
                    }
                ],
                text_join="space",
            ),
            False,
        ),
        (
            _piece(
                "p0007-001",
                "p0008-001",
                "merge_split_row",
                cell_joins=["repeat", "space"],
                markers=[{"cell": 0, "item": "p0008-001", "row": 1, "text": "(contd)"}],
                repeated_header_rows=1,
            ),
            False,
        ),
        (
            _piece(
                "p0007-001",
                "p0008-001",
                "merge_split_row",
                cell_joins=["repeat", "space"],
                markers=[{"cell": 0, "item": "p0008-001", "row": 2, "text": "(contd)"}],
                repeated_header_rows=1,
            ),
            True,
        ),
    ],
    ids=[
        "append-rows",
        "marker-on-start-item",
        "marker-on-start-row",
        "marker-on-other-row",
    ],
)
def test_appended_rows_and_a_marked_start_are_no_start_marker_difference(
    break_context: Callable[..., BreakContext],
    differs: bool,
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
    piece: dict[str, object],
) -> None:
    """A start that begins with a start marker is no difference in two cases.

    The survey's start markers are "PHONICS" and "Part". An ``append_rows`` piece is
    skipped, since new rows can begin with a start marker while the table carries
    on. So is a piece whose verdict names a continuation marker on its start item
    and, for a table, on the row its start text comes from. A marker on another
    row of the table leaves the difference.
    """

    earlier, later = _curriculum_pages(page_file, page_item)
    context = break_context(
        start_markers=[("PHONICS", "Starts a subject."), ("Part", "Starts a part.")]
    )

    differences = compare_with_hints(_verdict(piece), earlier, later, context)

    assert [difference.details for difference in differences["start_markers"]] == (
        [{"entry": None, "item": "p0008-001", "marker": "PHONICS"}] if differs else []
    )


def test_each_box_in_two_forms_the_kept_verdict_records_is_listed_after_its_failures(
    page_file: Callable[..., PageFile], page_item: Callable[..., Item]
) -> None:
    """With no verifier, each box in two forms is listed, also one that fails ``ids``.

    The first box is a table and a container, so its issue names the table as its
    item. The second names a text item on the later page, so it fails ``ids``,
    which is listed first, and its issue still follows, with no item. The retry
    message names the check failure and no box.
    """

    earlier, later = _box_pages(page_file, page_item)
    verdict = _verdict(
        mismatched_boxes=[("p0005-002", "p0006-c01"), ("p0005-c01", "p0006-003")]
    )

    failures = run_checks(verdict, earlier, later)
    issues = review_issues(
        checks=check_results(failures, attempts=3),
        earlier=earlier,
        hints=hint_results({"start_markers": []}),
        later=later,
        verdict=verdict,
        verification=None,
    )

    assert [name for name, found in failures.items() if found] == ["ids"]
    assert "box_forms_differ" not in retry_message(failures)
    assert [
        (issue.check, issue.item_id, issue.details, issue.page_index, issue.step)
        for issue in issues
    ] == [
        ("ids", "p0006-003", {"item": "p0006-003"}, 5, "page_breaks"),
        (
            "box_forms_differ",
            "p0005-002",
            {"earlier": "p0005-002", "later": "p0006-c01", "verdict": "kept"},
            5,
            "page_breaks",
        ),
        (
            "box_forms_differ",
            None,
            {"earlier": "p0005-c01", "later": "p0006-003", "verdict": "kept"},
            5,
            "page_breaks",
        ),
    ]
    assert issues[1].message == (
        "pages 6 and 7: box_forms_differ: the table p0005-002 on page 6 and the "
        "container p0006-c01 on page 7 are one box that page extraction gave a "
        "different form on each page, so no join links its content."
    )


def test_a_box_only_the_verifier_records_is_listed_after_the_kept_boxes(
    break_context: Callable[..., BreakContext],
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
) -> None:
    """A box only a differing verifier records follows the kept boxes.

    The kept verdict joins the earlier page's plain text to the later page's text,
    which starts with a start marker, and records the first box. The verifier's
    verdict joins nothing and records both boxes. The issues are the hint
    difference, the kept box, the box only the verifier records, which names its
    table and says only the second judgment records it, then the difference on
    whether content continues. The box both record is listed once.
    """

    earlier, later = _box_pages(page_file, page_item)
    kept = _verdict(
        _piece("p0005-001", "p0006-003", "continue_text", text_join="space"),
        mismatched_boxes=[("p0005-002", "p0006-c01")],
    )
    verifier = _verdict(
        mismatched_boxes=[("p0005-002", "p0006-c01"), ("p0005-c01", "p0006-002")]
    )
    context = break_context(start_markers=[("Plain", "Starts a new part.")])
    verification = BreakVerification(
        attempts=1,
        checks=check_results(run_checks(verifier, earlier, later), attempts=1),
        differences=compare_verdicts(kept, verifier, page_index=5),
        verdict=verifier,
    )

    failures = run_checks(kept, earlier, later)
    issues = review_issues(
        checks=check_results(failures, attempts=1),
        earlier=earlier,
        hints=hint_results(compare_with_hints(kept, earlier, later, context)),
        later=later,
        verdict=kept,
        verification=verification,
    )

    assert failures == _NO_FAILURES
    assert [
        (issue.check, issue.item_id, issue.details.get("verdict")) for issue in issues
    ] == [
        ("start_markers", "p0006-003", None),
        ("box_forms_differ", "p0005-002", "kept"),
        ("box_forms_differ", "p0006-002", "verifier"),
        ("verdicts_differ", "p0005-001", None),
    ]
    assert issues[2].details == {
        "earlier": "p0005-c01",
        "later": "p0006-002",
        "verdict": "verifier",
    }
    assert issues[2].message == (
        "pages 6 and 7: box_forms_differ: the container p0005-c01 on page 6 and the "
        "table p0006-002 on page 7 are one box that page extraction gave a "
        "different form on each page, so no join links its content. Only the "
        "second judgment records it."
    )


def test_verdicts_that_differ_only_in_what_is_not_compared_match() -> None:
    """Repeated items, markers, containers, the reason and piece order are not compared.

    The verifier's verdict names the same two pieces in the other order, with no
    repeated item, marker or container and another reason.
    """

    kept = _verdict(
        _table_piece(),
        _piece("p0003-004", "p0004-004", "continue_text", text_join="space"),
        containers=[("p0003-c01", "p0004-c01")],
    )
    verifier = _verdict(
        _piece("p0003-004", "p0004-004", "continue_text", text_join="space"),
        _table_piece(markers=[], repeated_items=[]),
    ).model_copy(update={"reason": "Both carry on."})

    assert compare_verdicts(kept, verifier, page_index=3) == []


def test_only_one_verdict_continuing_is_the_one_difference() -> None:
    """When only the kept verdict continues, that alone is the difference.

    The difference names both of the kept verdict's pieces and points at the first
    one's end.
    """

    kept = _verdict(
        _table_piece(),
        _piece("p0003-004", "p0004-004", "continue_text", text_join="space"),
    )

    assert compare_verdicts(kept, _verdict(), page_index=3) == [
        CheckFailure(
            details={
                "entry": None,
                "field": "continues",
                "item": "p0003-003",
                "kept": True,
                "verifier": False,
            },
            left_because=None,
            message="verdicts_differ: the kept verdict says content continues, in "
            "piece 1 (p0003-003 to p0004-003) and piece 2 (p0003-004 to p0004-004), "
            "and the verifier's says nothing continues",
            page_index=3,
            strict=False,
        )
    ]


def test_pieces_pair_by_end_then_by_start_and_unpaired_pieces_come_first() -> None:
    """Pieces pair by where they end, then by where they start.

    The kept verdict's first piece pairs by its start only, its second by its end
    only, and its third with nothing. The verifier's third piece pairs with
    nothing. The unpaired pieces come first, the kept verdict's before the
    verifier's, then each pair's differences in the kept verdict's order.
    """

    kept = _verdict(
        _piece("p0003-001", "p0004-001", "continue_text", text_join="space"),
        _piece("p0003-002", "p0004-002", "continue_text", text_join="space"),
        _piece("p0003-003", "p0004-003", "continue_text", text_join="space"),
    )
    verifier = _verdict(
        _piece("p0003-002", "p0004-009", "continue_text", text_join="space"),
        _piece("p0003-008", "p0004-001", "continue_text", text_join="space"),
        _piece("p0003-007", "p0004-007", "continue_text", text_join="space"),
    )

    differences = compare_verdicts(kept, verifier, page_index=3)

    assert [
        (
            difference.details["field"],
            difference.details["kept"],
            difference.details["verifier"],
            difference.details["item"],
        )
        for difference in differences
    ] == [
        ("piece", "p0003-003 to p0004-003", None, "p0003-003"),
        ("piece", None, "p0003-007 to p0004-007", "p0003-007"),
        ("end", "p0003-001", "p0003-008", "p0003-001"),
        ("start", "p0004-002", "p0004-009", "p0003-002"),
    ]
    assert differences[1].message == (
        "verdicts_differ: the verifier's piece 3 (p0003-007 to p0004-007), joined "
        "with continue_text, matches no piece of the kept verdict"
    )


def test_an_end_naming_the_same_entry_under_another_item_is_an_end_difference() -> None:
    """An end is compared by its item and its entry, not by its entry alone.

    Both pieces end in list entry ``p0003-004.2`` and start in the same item. The
    verifier's names the entry under item ``p0003-002``, which does not hold it.
    The pieces pair by their start, and the end is their one difference, naming
    both the item and the entry for the verifier's end.
    """

    kept = _verdict(
        _piece(
            "p0003-004",
            "p0004-001",
            "continue_entry",
            earlier_entry="p0003-004.2",
            text_join="space",
        )
    )
    verifier = _verdict(
        _piece(
            "p0003-002",
            "p0004-001",
            "continue_entry",
            earlier_entry="p0003-004.2",
            text_join="space",
        )
    )

    (difference,) = compare_verdicts(kept, verifier, page_index=3)

    assert difference.details == {
        "entry": "p0003-004.2",
        "field": "end",
        "item": "p0003-004",
        "kept": "p0003-004.2",
        "verifier": "p0003-002 (entry p0003-004.2)",
    }
    assert difference.message == (
        "verdicts_differ: in piece 1 (p0003-004 to p0004-001), the end is "
        "p0003-004.2 in the kept verdict and p0003-002 (entry p0003-004.2) in the "
        "verifier's"
    )


def test_a_pair_with_the_same_join_differs_in_each_text_join_cell_and_header_row() -> (
    None
):
    """With the same join, the text join, each cell join and the header rows count.

    The table pieces differ in both cell joins and in the number of repeated header
    rows, and the text pieces in their text join. Each is one difference, and a
    cell's difference names the cell.
    """

    kept = _verdict(
        _table_piece(),
        _piece("p0003-004", "p0004-004", "continue_text", text_join="space"),
    )
    verifier = _verdict(
        _table_piece(cell_joins=["repeat", "space"], repeated_header_rows=0),
        _piece("p0003-004", "p0004-004", "continue_text", text_join="no_space"),
    )

    differences = compare_verdicts(kept, verifier, page_index=3)

    assert [difference.details for difference in differences] == [
        {
            "cell": 0,
            "entry": None,
            "field": "cell_joins",
            "item": "p0003-003",
            "kept": None,
            "verifier": "repeat",
        },
        {
            "cell": 1,
            "entry": None,
            "field": "cell_joins",
            "item": "p0003-003",
            "kept": "no_space",
            "verifier": "space",
        },
        {
            "entry": None,
            "field": "repeated_header_rows",
            "item": "p0003-003",
            "kept": 1,
            "verifier": 0,
        },
        {
            "entry": None,
            "field": "text_join",
            "item": "p0003-004",
            "kept": "space",
            "verifier": "no_space",
        },
    ]
    assert differences[0].message == (
        "verdicts_differ: in piece 1 (p0003-003 to p0004-003), the join of cell 0 is "
        "null in the kept verdict and repeat in the verifier's"
    )


def test_a_pair_with_different_joins_differs_in_the_join_alone() -> None:
    """A different join is the pair's one difference, since the rest follows from it.

    The verifier appends the table's rows instead of merging the split row, so it
    has no cell joins.
    """

    kept = _verdict(_table_piece())
    verifier = _verdict(_table_piece(cell_joins=None, join="append_rows"))

    assert compare_verdicts(kept, verifier, page_index=3) == [
        CheckFailure(
            details={
                "entry": None,
                "field": "join",
                "item": "p0003-003",
                "kept": "merge_split_row",
                "verifier": "append_rows",
            },
            left_because=None,
            message="verdicts_differ: in piece 1 (p0003-003 to p0004-003), the join "
            "is merge_split_row in the kept verdict and append_rows in the verifier's",
            page_index=3,
            strict=False,
        )
    ]


def test_cell_joins_of_another_length_are_one_difference() -> None:
    """Cell-join lists of different lengths differ once, as whole lists."""

    kept = _verdict(_table_piece())
    verifier = _verdict(_table_piece(cell_joins=[None, "no_space", "space"]))

    (difference,) = compare_verdicts(kept, verifier, page_index=3)

    assert difference.details == {
        "entry": None,
        "field": "cell_joins",
        "item": "p0003-003",
        "kept": [None, "no_space"],
        "verifier": [None, "no_space", "space"],
    }


@pytest.mark.parametrize(
    ("verifier_cells", "verifier_value"),
    [
        pytest.param(
            [
                {
                    "earlier_cell": 0,
                    "earlier_row": 1,
                    "later_cell": 0,
                    "text_join": "no_space",
                }
            ],
            {"later_cell": 0, "text_join": "no_space"},
            id="another text join",
        ),
        pytest.param([], None, id="a cell the verifier does not name"),
    ],
)
def test_a_continuing_cell_that_differs_is_one_difference(
    verifier_cells: list[dict[str, object]],
    verifier_value: dict[str, object] | None,
) -> None:
    """Each earlier cell whose continuing cell differs between verdicts differs once.

    The kept verdict says the week label goes on and joins the cell under it with a
    space. The verifier joins it with no space, or does not say it goes on.
    """

    cell = {"earlier_cell": 0, "earlier_row": 1, "later_cell": 0, "text_join": "space"}
    kept = _verdict(
        _piece(
            "p0007-001",
            "p0008-001",
            "append_rows",
            continuing_cells=[cell],
            repeated_header_rows=1,
        )
    )
    verifier = _verdict(
        _piece(
            "p0007-001",
            "p0008-001",
            "append_rows",
            continuing_cells=verifier_cells,
            repeated_header_rows=1,
        )
    )

    (difference,) = compare_verdicts(kept, verifier, page_index=7)

    assert difference.details == {
        "cell": 0,
        "entry": None,
        "field": "continuing_cells",
        "item": "p0007-001",
        "kept": {"later_cell": 0, "text_join": "space"},
        "row": 1,
        "verifier": verifier_value,
    }
    assert compare_verdicts(kept, kept, page_index=7) == []
