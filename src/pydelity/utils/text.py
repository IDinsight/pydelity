"""Helpers for lines of text.

`normalize_line` writes lines so they compare the same whatever their spacing, case
or numbers, `page_span` says which pages a message is about, and `starts_with_bullet`
tells whether a line starts with a bullet.
"""

# Standard Library
import re
import unicodedata

from collections.abc import Sequence

# The Unicode categories of a one-character list marker: dashes, other punctuation,
# math symbols and other symbols, such as "-", "*", "•", "+" and "■".
_BULLET_CATEGORIES = frozenset({"Pd", "Po", "Sm", "So"})


def normalize_line(text: str) -> str:
    """Write a line in the form lines are compared in.

    Lines that differ only in invisible characters, spacing, case, Unicode form or
    the numbers in them, such as a running footer with its page number, become the
    same.

    Parameters
    ----------
    text
        The line as printed.

    Returns
    -------
    str
        Without invisible formatting characters (Unicode category Cf, such as a
        zero-width space), NFKC-normalized, case-folded, whitespace collapsed, each
        run of digits ``#``. A line with nothing visible becomes empty.

    Examples
    --------
    >>> normalize_line("Page  12 of 30"), normalize_line("Page 12\u200b")
    ('page # of #', 'page #')
    >>> normalize_line("\u200b")
    ''
    """

    visible = "".join(char for char in text if unicodedata.category(char) != "Cf")
    folded = unicodedata.normalize("NFKC", visible).casefold()
    return re.sub(r"\d+", "#", " ".join(folded.split()))


def page_span(pages: Sequence[int]) -> str:
    """Say which pages a message is about, counted from 1.

    Parameters
    ----------
    pages
        Sorted page indexes, from 0.

    Returns
    -------
    str
        The first and last page, the one page, or ``on no page``.

    Examples
    --------
    >>> page_span([2, 3, 4])
    'on pages 3 to 5'
    >>> page_span([7])
    'on page 8'
    >>> page_span([])
    'on no page'
    """

    if not pages:
        return "on no page"
    if pages[0] == pages[-1]:
        return f"on page {pages[0] + 1}"
    return f"on pages {pages[0] + 1} to {pages[-1] + 1}"


def starts_with_bullet(line: str) -> bool:
    """Tell whether a line starts with a one-character list marker and whitespace.

    A one-character list marker is a dash, other punctuation, a math symbol or another
    symbol (Unicode categories Pd, Po, Sm and So), such as "-", "*", "•", "+" and
    "■".

    Parameters
    ----------
    line
        The line, its leading whitespace already dropped.

    Returns
    -------
    bool
        Whether the line's first character is such a marker and its second is
        whitespace.

    Examples
    --------
    >>> starts_with_bullet("• Wash hands"), starts_with_bullet("-5 degrees")
    (True, False)
    """

    return line[1:2].isspace() and unicodedata.category(line[0]) in _BULLET_CATEGORIES
