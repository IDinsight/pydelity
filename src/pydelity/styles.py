r"""Text styles: how they are stored, written by a model, shown to a model and joined.

A text's styles are stored as runs (`StyleRun`). A run names a stretch of the text by
its ``start``, the index of its first character, and its ``end``, the index after its
last, counted in Unicode code points as Python indexes strings, so ``text[start:end]``
is the stretch. It gives the stretch's whole style: bold, italic, underline,
strikethrough and text color. A text's runs are sorted by ``start``, do not overlap and
are not empty, and each has at least one style. Text with no style has no run, and two
touching runs with the same style are one run. `normalize_runs` puts runs in this form.

A model writes styles as pieces (`StylePiece`). It splits the text in order wherever the
style changes, so the pieces' texts joined give the text. `runs_from_pieces` turns
pieces into runs, and gives none when the pieces do not join to the text. A model reads
styles as stretches (`stretches`), each styled stretch's characters with only the styles
it has, and no positions.

A color is stored as ``#rrggbb`` with lowercase hex digits (`parse_color`). A text
color is kept when it differs from the page's ordinary text color, and a fill when it
differs from the page's background. White is never a fill, even for a white cell or
box inside a colored one, so a fill of white is stored as ``None`` (`parse_fill`). A
text color keeps white, since white text is printed on a colored fill. Two colors are
alike when none of their red, green and blue values differ by more than a small margin,
or when both are near-black (`colors_alike`).

Code that cuts, strips or joins a styled text works on `StyledText`, which moves the
runs along with the characters. A separator added between two joined texts takes the
style of the characters on both sides of it when the two have the same style, and no
style otherwise. `quote_runs` gives a quote the styles of the text it quotes.

With the ``styles`` setting off, each answer class that holds styles or fills has a
text-only subclass that declares them again as `Hidden`, so a model is neither shown
nor asked for them, and declares each field that holds another answer class again
with that class's text-only subclass and the same description (`described`). A
request about text and structure that sends a stored model leaves its style and fill
fields out (`without_styles`), whatever the setting.

Examples
--------
>>> pieces = [
...     StylePiece(
...         bold=True,
...         color=None,
...         italic=False,
...         strikethrough=False,
...         text="URGENTLY",
...         underline=False,
...     ),
...     StylePiece(
...         bold=False,
...         color=None,
...         italic=False,
...         strikethrough=False,
...         text=" refer",
...         underline=False,
...     ),
... ]
>>> runs = runs_from_pieces(pieces, text="URGENTLY refer")
>>> [(run.start, run.end, run.bold) for run in runs]
[(0, 8, True)]
>>> stretches("URGENTLY refer", runs=runs)
[{'text': 'URGENTLY', 'bold': True}]
"""

# Standard Library
import itertools
import re
import unicodedata

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import Annotated, Any, NamedTuple, Self

# Third Party Library
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field
from pydantic.json_schema import SkipJsonSchema

# A color as stored: ``#`` and six lowercase hex digits.
_COLOR = re.compile(r"#[0-9a-f]{6}")

# How far apart two colors' red, green or blue values, from 0 to 255, may be while the
# colors still count as alike. It allows for a model reading a printed color a little
# off. Pale yellow (#fff2cc) and pale green (#d9ead3) differ by 38 in red, so the
# margin stays below that.
_COLOR_MARGIN = 32

# The highest red, green and blue value of a near-black color. PDFs print black text
# in several near-blacks, such as #000000, #212721 and #231f20, which differ by more
# than the margin. Dark navy (#002434) and dark green (#0d3512) have a value of 51 or
# more, and dark grey (#3f3f3f) 63, so they stay colors.
_NEAR_BLACK = 48

# The fields of pydelity's models that hold styles or fills.
_STYLE_FIELDS = frozenset(
    {
        "fill",
        "option_styles",
        "plain_styles",
        "prompt_styles",
        "styles",
        "translation_plain_styles",
        "translation_styles",
        "value_styles",
    }
)

# White, which is never stored as a fill.
_WHITE = "#ffffff"

# Each run of whitespace.
_WHITESPACE = re.compile(r"\s+")

# A style or fill field that a text-only answer class leaves out. It is not in the
# class's JSON schema or its own dumps, and a value a model gives anyway is dropped,
# so it is always null. A record field typed by the styled class dumps it as null.
Hidden = SkipJsonSchema[
    Annotated[None, BeforeValidator(lambda _value: None), Field(exclude=True)]
]


class _Output(BaseModel):
    """Base for the style models in model answers and in the files pydelity writes."""

    model_config = ConfigDict(use_attribute_docstrings=True)


class _Style(NamedTuple):
    """A whole style, as a run or a piece gives it.

    Attributes
    ----------
    bold
        Whether the text is bold.
    color
        The text color as ``#rrggbb``, or ``None``.
    italic
        Whether the text is italic.
    strikethrough
        Whether the text is struck through.
    underline
        Whether the text is underlined.
    """

    bold: bool
    color: str | None
    italic: bool
    strikethrough: bool
    underline: bool


def _character_styles(
    runs: Iterable["StyleRun"], *, length: int
) -> list[_Style | None]:
    """Give each character of a text the style of the run that covers it.

    Parameters
    ----------
    runs
        The text's runs. Where two overlap, the later one gives the style.
    length
        The text's length.

    Returns
    -------
    list[_Style | None]
        One style for each character, ``None`` for a character with no style.
    """

    styles: list[_Style | None] = [None] * length
    for run in runs:
        start, end = max(run.start, 0), min(run.end, length)
        if start < end:
            styles[start:end] = [_style(run)] * (end - start)
    return styles


def _clusters(text: str) -> list[tuple[int, int, str]]:
    r"""Split a text into its characters that are not whitespace.

    Each combining mark stays with the character before it, so that each part can be
    put in Unicode NFC form on its own, as the whitespace-free form of the ``verbatim``
    check puts the whole text.

    Parameters
    ----------
    text
        The text.

    Returns
    -------
    list[tuple[int, int, str]]
        For each part, in order, its start and end in the text and its NFC form.

    Examples
    --------
    >>> _clusters("ca\u0301 b")
    [(0, 1, 'c'), (1, 3, 'á'), (4, 5, 'b')]
    """

    bounds: list[list[int]] = []
    for index, character in enumerate(text):
        if character.isspace():
            continue
        if bounds and bounds[-1][1] == index and unicodedata.combining(character):
            bounds[-1][1] = index + 1
        else:
            bounds.append([index, index + 1])
    return [
        (start, end, unicodedata.normalize("NFC", text[start:end]))
        for start, end in bounds
    ]


def _runs(styles: Sequence[_Style | None]) -> list["StyleRun"]:
    """Turn each character's style into runs.

    Parameters
    ----------
    styles
        One style for each character of a text, ``None`` for a character with no
        style.

    Returns
    -------
    list[StyleRun]
        One run for each stretch of characters that share a style, in order.
    """

    runs: list[StyleRun] = []
    start = 0
    for style, group in itertools.groupby(styles):
        end = start + sum(1 for _ in group)
        if style is not None:
            runs.append(
                StyleRun(
                    bold=style.bold,
                    color=style.color,
                    end=end,
                    italic=style.italic,
                    start=start,
                    strikethrough=style.strikethrough,
                    underline=style.underline,
                )
            )
        start = end
    return runs


def _style(run: "StyleRun") -> _Style | None:
    """Give a run's style.

    Parameters
    ----------
    run
        The run.

    Returns
    -------
    _Style | None
        The run's style, or ``None`` when it sets no style.
    """

    style = _Style(
        bold=run.bold,
        color=run.color,
        italic=run.italic,
        strikethrough=run.strikethrough,
        underline=run.underline,
    )
    return style if any(style) else None


def _style_whitespace(styles: list[_Style | None], *, text: str) -> list[_Style | None]:
    """Style each stretch of whitespace like the characters on both sides of it.

    Parameters
    ----------
    styles
        One style for each character of the text.
    text
        The text.

    Returns
    -------
    list[_Style | None]
        The styles, where each stretch of whitespace with a character on both sides
        that have the same style takes that style.
    """

    styled = list(styles)
    for found in _WHITESPACE.finditer(text):
        start, end = found.span()
        if start > 0 and end < len(text) and styled[start - 1] == styled[end]:
            styled[start:end] = [styled[end]] * (end - start)
    return styled


class StylePiece(_Output):
    """A stretch of a text printed in one style."""

    bold: bool
    """Whether the stretch is printed in bold."""

    color: str | None
    """The stretch's text color as ``#rrggbb`` when it differs from the page's ordinary
    text color, else null."""

    italic: bool
    """Whether the stretch is printed in italics."""

    strikethrough: bool
    """Whether the stretch is struck through."""

    text: str
    """The stretch's characters as printed. The pieces of a text, joined in order,
    give the text."""

    underline: bool
    """Whether the stretch is underlined."""


class StyleRun(_Output):
    """A stretch of a text printed in one style, by its place in the text."""

    bold: bool
    """Whether the stretch is bold."""

    color: str | None
    """The stretch's text color as ``#rrggbb``, or ``None`` when it is the page's
    ordinary text color."""

    end: int
    """Where the stretch ends: the index of the first character after it, counted in
    Unicode code points from 0."""

    italic: bool
    """Whether the stretch is italic."""

    start: int
    """Where the stretch starts: the index of its first character, counted in Unicode
    code points from 0."""

    strikethrough: bool
    """Whether the stretch is struck through."""

    underline: bool
    """Whether the stretch is underlined."""


@dataclass(frozen=True)
class StyledText:
    """A text with its runs, which keep their characters when the text is changed.

    Attributes
    ----------
    text
        The text.
    runs
        The text's runs, in the form `normalize_runs` gives.
    """

    text: str
    runs: tuple[StyleRun, ...] = ()

    def _styles(self) -> list[_Style | None]:
        """Give each character's style.

        Returns
        -------
        list[_Style | None]
            One style for each character, ``None`` for a character with no style.
        """

        return _character_styles(self.runs, length=len(self.text))

    @classmethod
    def join(cls, parts: Sequence[Self], *, separator: str) -> Self:
        r"""Join texts with a separator between each two.

        A separator takes the style of the characters on both sides of it when the two
        have the same style, and no style otherwise. One that joins an empty text has
        no style.

        Parameters
        ----------
        parts
            The texts, in order.
        separator
            What goes between each two texts, such as ``" "``, ``"\n"`` or ``""``.

        Returns
        -------
        StyledText
            The joined text, its runs moved with their characters.

        Examples
        --------
        >>> bold = StyleRun(
        ...     bold=True,
        ...     color=None,
        ...     end=6,
        ...     italic=False,
        ...     start=0,
        ...     strikethrough=False,
        ...     underline=False,
        ... )
        >>> joined = StyledText.join(
        ...     [StyledText("URGENT", (bold,)), StyledText("REFER", (bold,))],
        ...     separator=" ",
        ... )
        >>> stretches(joined.text, runs=joined.runs)
        [{'text': 'URGENT REFER', 'bold': True}]
        >>> joined = StyledText.join(
        ...     [StyledText("URGENT", (bold,)), StyledText("refer")], separator=" "
        ... )
        >>> stretches(joined.text, runs=joined.runs)
        [{'text': 'URGENT', 'bold': True}]
        """

        text = ""
        styles: list[_Style | None] = []
        for number, part in enumerate(parts):
            part_styles = part._styles()
            if number:
                shared = (
                    styles[-1]
                    if text and part.text and styles[-1] == part_styles[0]
                    else None
                )
                text += separator
                styles += [shared] * len(separator)
            text += part.text
            styles += part_styles
        return cls(runs=tuple(_runs(styles)), text=text)

    def slice(self, *, end: int | None = None, start: int = 0) -> Self:
        r"""Cut out a stretch of the text, as ``text[start:end]`` does.

        Parameters
        ----------
        end
            Where the stretch ends, as a Python slice takes it, or ``None`` for the
            end of the text.
        start
            Where the stretch starts, as a Python slice takes it.

        Returns
        -------
        StyledText
            The stretch, with the runs that fall in it cut to it and moved with it.

        Examples
        --------
        >>> bold = StyleRun(
        ...     bold=True,
        ...     color=None,
        ...     end=7,
        ...     italic=False,
        ...     start=0,
        ...     strikethrough=False,
        ...     underline=False,
        ... )
        >>> cut = StyledText("infor-\n", (bold,)).slice(end=5)
        >>> cut.text, [(run.start, run.end) for run in cut.runs]
        ('infor', [(0, 5)])
        """

        return type(self)(
            runs=tuple(_runs(self._styles()[start:end])), text=self.text[start:end]
        )

    def strip(self, *, leading: bool = True, trailing: bool = True) -> Self:
        r"""Remove whitespace from the start or the end of the text, or both.

        Parameters
        ----------
        leading
            Whether to remove the whitespace at the start.
        trailing
            Whether to remove the whitespace at the end.

        Returns
        -------
        StyledText
            The text without that whitespace, its runs moved with their characters.

        Examples
        --------
        >>> StyledText("  total \n").strip(trailing=False).text
        'total \n'
        """

        start = len(self.text) - len(self.text.lstrip()) if leading else 0
        end = len(self.text.rstrip()) if trailing else len(self.text)
        return self.slice(end=max(start, end), start=start)


def colors_alike(first: str, second: str) -> bool:
    """Tell whether two colors are close enough to count as the same color.

    Parameters
    ----------
    first
        A color as ``#rrggbb``.
    second
        Another color as ``#rrggbb``.

    Returns
    -------
    bool
        Whether none of their red, green and blue values differ by more than 32, out
        of 255, or both colors are near-black, with no value above 48.

    Examples
    --------
    >>> colors_alike("#f4b6c2", "#f0bcc4")
    True
    >>> colors_alike("#fff2cc", "#d9ead3")
    False
    >>> colors_alike("#000000", "#212721")
    True
    >>> colors_alike("#000000", "#002434")
    False
    """

    first_values = [int(first[index : index + 2], 16) for index in (1, 3, 5)]
    second_values = [int(second[index : index + 2], 16) for index in (1, 3, 5)]

    if max(first_values + second_values) <= _NEAR_BLACK:
        return True
    return all(
        abs(first_value - second_value) <= _COLOR_MARGIN
        for first_value, second_value in zip(first_values, second_values, strict=True)
    )


def described(model: type[BaseModel], name: str) -> Any:  # noqa: ANN401 - as pydantic.Field
    """Declare a required field with the description of a field of another class.

    A text-only answer class declares again each field that holds another answer
    class, and keeps its description, so its JSON schema describes it as the styled
    class's schema does.

    Parameters
    ----------
    model
        The styled class.
    name
        The field's name.

    Returns
    -------
    Any
        The field's `pydantic.Field`, with no default.
    """

    return Field(description=model.model_fields[name].description)


def normalize_runs(runs: Iterable[StyleRun]) -> list[StyleRun]:
    """Put a text's runs in the stored form.

    The runs come out sorted by ``start``, with no overlap, no empty run and no run
    without a style, and with each two touching runs of the same style made one.

    Parameters
    ----------
    runs
        The runs, in any order. Where two overlap, the later one gives the style.

    Returns
    -------
    list[StyleRun]
        The runs in the stored form.

    Examples
    --------
    >>> runs = [
    ...     StyleRun(
    ...         bold=True,
    ...         color=None,
    ...         end=start + 4,
    ...         italic=False,
    ...         start=start,
    ...         strikethrough=False,
    ...         underline=False,
    ...     )
    ...     for start in (4, 0)
    ... ]
    >>> [(run.start, run.end) for run in normalize_runs(runs)]
    [(0, 8)]
    """

    listed = list(runs)
    length = max((run.end for run in listed), default=0)
    return _runs(_character_styles(listed, length=length))


def parse_color(value: str) -> str | None:
    """Read a color given as ``#rrggbb``.

    Parameters
    ----------
    value
        The color, with hex digits in either case.

    Returns
    -------
    str | None
        The color with lowercase hex digits, or ``None`` when the value is in any
        other form.

    Examples
    --------
    >>> parse_color("#F4B6C2")
    '#f4b6c2'
    >>> parse_color("pink") is None
    True
    """

    color = value.lower()
    return color if _COLOR.fullmatch(color) else None


def parse_fill(value: str | None) -> str | None:
    """Read the fill a model gives a table cell or a box.

    White is never a fill, so a fill of white reads as no fill, the same as the
    page's background.

    Parameters
    ----------
    value
        The fill as ``#rrggbb``, with hex digits in either case, or ``None``.

    Returns
    -------
    str | None
        The fill with lowercase hex digits, or ``None`` for no fill, for white, and
        for a value in any other form.

    Examples
    --------
    >>> parse_fill("#F4B6C2")
    '#f4b6c2'
    >>> parse_fill("#FFFFFF") is None, parse_fill("pink") is None, parse_fill(None)
    (True, True, None)
    """

    color = None if value is None else parse_color(value)
    return None if color == _WHITE else color


def quote_runs(quote: str, *, source: StyledText) -> list[StyleRun]:
    r"""Give a quote the styles of the text it quotes.

    The quote and the source are compared without whitespace, each character in
    Unicode NFC form, as the ``verbatim`` check compares them. Each character of the
    quote that is not whitespace takes the style of the source character it matches,
    at the first place in the source where the whole quote matches. Whitespace in the
    quote takes the style of the characters on both sides of it when the two have the
    same style.

    Parameters
    ----------
    quote
        The quote.
    source
        The text it quotes.

    Returns
    -------
    list[StyleRun]
        The quote's runs, or no runs when the quote does not match the source.

    Examples
    --------
    >>> bold = StyleRun(
    ...     bold=True,
    ...     color=None,
    ...     end=14,
    ...     italic=False,
    ...     start=0,
    ...     strikethrough=False,
    ...     underline=False,
    ... )
    >>> source = StyledText("URGENTLY\nrefer to hospital", (bold,))
    >>> quote = "URGENTLY refer to"
    >>> [quote[run.start : run.end] for run in quote_runs(quote, source=source)]
    ['URGENTLY refer']
    """

    quoted = _clusters(quote)
    printed = _clusters(source.text)
    quoted_form = "".join(form for _, _, form in quoted)
    found = "".join(form for _, _, form in printed).find(quoted_form)
    if not quoted_form or found < 0:
        return []

    # The style of each character of the source's whitespace-free form.
    source_styles = _character_styles(source.runs, length=len(source.text))
    form_styles = [source_styles[start] for start, _, form in printed for _ in form]

    styles: list[_Style | None] = [None] * len(quote)
    position = found
    for start, end, form in quoted:
        styles[start:end] = [form_styles[position]] * (end - start)
        position += len(form)
    return _runs(_style_whitespace(styles, text=quote))


def runs_from_pieces(
    pieces: Sequence[StylePiece] | None, *, text: str | None
) -> list[StyleRun]:
    """Turn a model's pieces of a text into the text's runs.

    Each piece starts where the one before it ends. A color that is not ``#rrggbb``
    is left out, and pieces with no style give no run. Pieces that do not join to the
    text give no runs at all, since the step's check reports them.

    Parameters
    ----------
    pieces
        The pieces, in order, or ``None`` for a text with no style.
    text
        The text they style, or ``None``, which has no runs.

    Returns
    -------
    list[StyleRun]
        The runs, in the form `normalize_runs` gives.
    """

    if text is None or "".join(piece.text for piece in pieces or ()) != text:
        return []
    runs: list[StyleRun] = []
    start = 0
    for piece in pieces or ():
        end = start + len(piece.text)
        runs.append(
            StyleRun(
                bold=piece.bold,
                color=None if piece.color is None else parse_color(piece.color),
                end=end,
                italic=piece.italic,
                start=start,
                strikethrough=piece.strikethrough,
                underline=piece.underline,
            )
        )
        start = end
    return normalize_runs(runs)


def stretches(text: str, *, runs: Sequence[StyleRun]) -> list[dict[str, bool | str]]:
    """Show a text's styles as a model reads them.

    Parameters
    ----------
    text
        The text.
    runs
        Its runs.

    Returns
    -------
    list[dict[str, bool | str]]
        For each run, in order, its characters as ``text`` and only the styles it has,
        such as ``{"text": "URGENTLY", "bold": True}``.

    Examples
    --------
    >>> run = StyleRun(
    ...     bold=False,
    ...     color="#c00000",
    ...     end=6,
    ...     italic=True,
    ...     start=0,
    ...     strikethrough=False,
    ...     underline=False,
    ... )
    >>> stretches("Severe signs", runs=[run])
    [{'text': 'Severe', 'italic': True, 'color': '#c00000'}]
    """

    shown: list[dict[str, bool | str]] = []
    for run in runs:
        flags = {
            "bold": run.bold,
            "italic": run.italic,
            "underline": run.underline,
            "strikethrough": run.strikethrough,
        }
        stretch: dict[str, bool | str] = {"text": text[run.start : run.end]}
        stretch.update({name: True for name, value in flags.items() if value})
        if run.color is not None:
            stretch["color"] = run.color
        shown.append(stretch)
    return shown


def without_styles(value: object) -> object:
    """Leave out every style and fill field of a model's dump, at any depth.

    Parameters
    ----------
    value
        A model's dump, from ``model_dump(mode="json")``, or any part of one.

    Returns
    -------
    object
        The same value without the keys that hold styles or fills.

    Examples
    --------
    >>> without_styles({"text": "Yes", "styles": [], "cells": [{"fill": None}]})
    {'text': 'Yes', 'cells': [{}]}
    """

    if isinstance(value, dict):
        return {
            key: without_styles(item)
            for key, item in value.items()
            if key not in _STYLE_FIELDS
        }
    if isinstance(value, list):
        return [without_styles(item) for item in value]
    return value
