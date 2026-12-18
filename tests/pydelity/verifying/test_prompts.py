"""Tests for page-break verification's prompts: what each page's text says about it."""

# Standard Library
import re

from collections.abc import Callable

# Package Library
from pydelity.assembling.prompts import arbiter_instructions
from pydelity.extracting.schemas import Item, PageFile
from pydelity.verifying.prompts import judge_break
from pydelity.verifying.schemas import BreakContext


def test_right_to_left_and_vertical_pages_state_their_direction_and_column_order(
    break_context: Callable[..., BreakContext],
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
) -> None:
    """Each page's text gives the direction the survey found and its column order.

    The earlier page is written right to left and the later page in vertical
    columns read from right to left. Text in any script is sent as it is, and no
    page is said to be written left to right.
    """

    earlier = page_file(
        2,
        page_item("p0002-001", language="ar", text="ويستمر النص في الصفحة التالية"),
        writing_direction="rtl",
    )
    later = page_file(
        3,
        page_item("p0003-001", language="ja", text="次の頁に続く文章"),
        column_order="right_to_left",
        writing_direction="ttb",
    )

    prompts = judge_break(break_context(), earlier=earlier, later=later)

    assert "The survey found the page written right to left." in prompts.earlier_text
    assert "vertical columns" not in prompts.earlier_text
    assert "ويستمر النص في الصفحة التالية" in prompts.earlier_text
    assert (
        "The survey found the page written top to bottom, in vertical columns. "
        "Page extraction read its vertical columns from right to left."
        in prompts.later_text
    )
    assert "次の頁に続く文章" in prompts.later_text
    for text in (prompts.earlier_text, prompts.later_text, prompts.system_message):
        assert "left to right" not in text


def test_the_verdict_rules_say_how_captions_link_and_nested_lists_keep_their_depth(
    break_context: Callable[..., BreakContext],
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
) -> None:
    """The judge's and the decision model's rules cover caption links and list depth.

    Both sets of instructions say when a caption and a table or figure on the other
    page get a link, how deep a new entry sits with ``level_change``, and that
    entries carrying on a nested list keep its depth. Neither paragraph names a
    side or direction of the page. A caption's item line gives its
    ``caption_of_page``.
    """

    earlier = page_file(
        4,
        page_item(
            "p0004-001",
            caption_of_page="after",
            label="Caption",
            role="caption",
            text="Growth projections",
        ),
    )
    later = page_file(5, page_item("p0005-001"))

    judge = judge_break(break_context(), earlier=earlier, later=later)
    decision = arbiter_instructions(None)

    captions = (
        "Captions across the break. A caption that ends the page before the break "
        "and names a table or figure that starts the page after it, or a table or "
        "figure that ends the page before the break and whose caption, such as its "
        "title or source line, starts the page after it, goes in caption_links"
    )
    nested = (
        "A list that opens the page after the break, under an entry that ends the "
        "page before the break with a lead-in to it, is a sub-list of that entry: "
        "use new_entry with level_change 1. Entries after the break that carry on a "
        "nested list keep the depth of the list they carry on, whatever level their "
        "own page gives them"
    )
    new_entry = (
        "Set level_change to how many levels deeper the first entry on the page "
        "after the break sits than the entry the piece ends in"
    )
    for system in (judge.system_message, decision):
        for words in (captions, nested, new_entry):
            assert words in system
        for heading in ("Captions across the break. ", "Nested lists. "):
            (paragraph,) = [
                part for part in system.split("\n\n") if part.startswith(heading)
            ]
            words_used = set(re.findall(r"[a-z]+", paragraph.lower()))
            assert not words_used & {"above", "below", "bottom", "left", "right", "top"}
    assert '"caption_of": null, "caption_of_page": "after"' in judge.earlier_text


def test_the_verdict_rules_keep_each_piece_between_items_of_one_role(
    break_context: Callable[..., BreakContext],
    page_file: Callable[..., PageFile],
    page_item: Callable[..., Item],
) -> None:
    """The judge's and the decision model's rules join only items of one role.

    The earlier page ends with a lettered heading and the later page opens with a
    list. Both sets of instructions say that a piece joins items of one role, that a
    heading carries on only into a heading and is never a list entry, that content
    opening the later page under an item of another role gets no piece, and that
    caption links are not pieces. The paragraph names no document type, language,
    printed word or side of the page. Each page's item lines give the item's role.
    """

    earlier = page_file(
        74,
        page_item(
            "p0074-001",
            label="Heading",
            role="heading",
            text="i) Industrial Deepening",
        ),
    )
    later = page_file(75, page_item("p0075-001", entries=["Build two parks"]))

    judge = judge_break(break_context(), earlier=earlier, later=later)
    decision = arbiter_instructions(None)

    rules = (
        "Both ends of a piece are items of the same role, as their item lines give it",
        "An item with role heading carries on only into another heading, with "
        "continue_text, such as a title that the break cuts. A heading is never a "
        "list entry, even when it is numbered or lettered like one",
        "So when content opens the page after the break under an item of another "
        "role, such as a list under a heading that ends the page before the break, "
        "give it no piece. It follows that item in reading order",
        "a caption carries on only into a caption, and a footnote only into a "
        "footnote. Caption links are not pieces",
    )
    for system in (judge.system_message, decision):
        (paragraph,) = [
            part for part in system.split("\n\n") if part.startswith("Roles. ")
        ]
        for words in rules:
            assert words in paragraph
        words_used = set(re.findall(r"[a-z]+", paragraph.lower()))
        assert not words_used & {
            "above",
            "annex",
            "appendix",
            "below",
            "bottom",
            "chapter",
            "english",
            "left",
            "paper",
            "report",
            "right",
            "section",
            "top",
        }
    assert '"id": "p0074-001", "kind": "text", "role": "heading"' in judge.earlier_text
    assert '"id": "p0075-001", "kind": "list", "role": "body"' in judge.later_text
