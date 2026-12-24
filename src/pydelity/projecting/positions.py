"""Find the original positions behind a window's ordinary copies and quotes."""

# Standard Library
import unicodedata

from collections import defaultdict, deque
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from itertools import groupby

# Package Library
from pydelity.assembling.schemas import Text
from pydelity.projecting.places import Place, _Printed, whitespace_free_form
from pydelity.styles import StyledText, StyleRun, quote_runs

_HANGUL_JAMO = 0x1100

type _Position = tuple[str, int]


@dataclass(frozen=True)
class _Match:
    """Bounds shared by every match and the path of the first occurrence."""

    start: int
    end: int
    unique: bool
    omissions: dict[int, tuple[int, int]]

    def indices(self, length: int) -> Iterator[int]:
        """Retrace the first match, skipping only markers it left out."""

        if not self.omissions:
            return iter(range(self.end - length, self.end))

        end = self.end
        path = []
        while length:
            if end in self.omissions:
                before, skipped = self.omissions[end]
                if skipped & (1 << (length - 1)):
                    end = before
                    continue
            end -= 1
            path.append(end)
            length -= 1
        return reversed(path)


@dataclass(frozen=True)
class _Passage:
    """The cited texts in document order and the positions a value proves.

    An unmatched value has no offsets. An ambiguous match can have an empty
    mapping when no character is common to every occurrence.
    """

    parts: tuple[_Printed, ...]
    offsets: dict[str, set[int]] | None
    whole: Text | None = None
    runs: tuple[StyleRun, ...] = ()


@dataclass
class _Source:
    """The normalized text and original positions of the distinct cited parts."""

    chunks: list[str] = field(default_factory=list)
    complete: dict[tuple[int, int], Text] = field(default_factory=dict)
    groups: list[tuple[_Position, ...]] = field(default_factory=list)
    markers: dict[int, int] = field(default_factory=dict)
    origins: list[tuple[int, ...]] = field(default_factory=list)

    def append(self, part: _Printed, *, base: int, offset: int, styles: bool) -> None:
        """Add one printed text, keeping its optional prefix separate."""

        start = len(self.groups)
        prefix = whitespace_free_form(part.prefix)
        self.chunks.append(prefix)
        self.groups.extend([()] * len(prefix))
        if styles:
            self.origins.extend([()] * len(prefix))
        body = len(self.groups)
        # A leading marker can already be left out by starting at the body.
        if start and prefix:
            self.markers[start] = body

        text = part.text.text
        for a, b in character_groups(text):
            normalized = whitespace_free_form(text[a:b])
            if normalized:
                self.chunks.append(normalized)
                group = tuple((part.leaf, offset + i) for i in range(a, b))
                self.groups.extend([group] * len(normalized))
                if styles:
                    self.origins.extend(
                        _origins(text[a:b], form=normalized, start=base + a)
                    )
        end = len(self.groups)
        if body < end:
            self.complete[body, end] = self.complete[start, end] = part.text


def _bounds(
    needle: str, *, markers: Mapping[int, int], styles: bool, text: str
) -> _Match | None:
    """Find the latest start, earliest end and whether both are unique."""

    if not needle or len(needle) > len(text):
        return None
    if not markers:
        first = text.find(needle)
        if first < 0:
            return None
        last = text.rfind(needle)
        return _Match(
            end=first + len(needle), omissions={}, start=last, unique=first == last
        )

    omissions: dict[int, tuple[int, int]] = {}
    ends = _ends(
        needle, markers=markers, omissions=omissions if styles else None, text=text
    )
    end = next(ends, None)
    if end is None:
        return None
    reverse = {len(text) - b: len(text) - a for a, b in markers.items()}
    starts = _ends(needle[::-1], markers=reverse, text=text[::-1])
    start = len(text) - next(starts)
    # A marker can also match the preceding text when the marker is
    # omitted. Both readings end together but only one copies a single text.
    unique = next(starts, None) is None and next(ends, None) is None
    return _Match(end=end, omissions=omissions, start=start, unique=unique)


def _ends(
    needle: str,
    *,
    markers: Mapping[int, int],
    omissions: dict[int, tuple[int, int]] | None = None,
    text: str,
) -> Iterator[int]:
    """Give each match end allowing each printed marker to be omitted."""

    # Shift-And tracks all matching prefixes in one integer. Bit i means
    # the last i + 1 characters matched the first i + 1 of the quote.
    masks: dict[str, int] = {}
    for index, char in enumerate(needle):
        masks[char] = masks.get(char, 0) | (1 << index)
    complete = 1 << (len(needle) - 1)
    active = before = saved = resume = 0
    for index, char in enumerate(text):
        if index in markers:
            before = index
            saved = active
            resume = markers[index]
        active = ((active << 1) | 1) & masks.get(char, 0)
        if active & complete:
            yield index + 1
        # Record the prefixes that could only have matched by skipping
        # this marker. Where both paths work, prefer the printed marker.
        if index + 1 == resume:
            if omissions is not None and saved & ~active:
                omissions[resume] = before, saved & ~active
            active |= saved


def _origins(text: str, *, form: str, start: int) -> Iterator[tuple[int, ...]]:
    """Map each NFC character's decomposed parts to their original offsets."""

    if text == form or text.isascii():
        for index, char in enumerate(text, start):
            if not char.isspace():
                yield (index,) * len(unicodedata.normalize("NFD", char))
        return

    # Canonical ordering can move a mark past a different mark. Identical
    # characters keep their order, including repeated vowels and accents.
    offsets: dict[str, deque[int]] = defaultdict(deque)
    for index, char in enumerate(text, start):
        for piece in unicodedata.normalize("NFD", char):
            offsets[piece].append(index)
    for char in form:
        yield tuple(
            offsets[piece].popleft() for piece in unicodedata.normalize("NFD", char)
        )


def _quote(
    distinct: Mapping[_Position, _Printed], *, quote: str, styles: bool
) -> _Passage:
    """Resolve the quoted characters and credit only positions all matches share."""

    parts = tuple(distinct.values())
    styled = styles and any(part.text.styles for part in parts)
    source = _Source()
    base = 0
    for (_, offset), part in distinct.items():
        source.append(part, base=base, offset=offset, styles=styled)
        base += len(part.text.text)

    needle = whitespace_free_form(quote)
    match = _bounds(
        needle, markers=source.markers, styles=styled, text="".join(source.chunks)
    )
    if match is None:
        return _Passage(offsets=None, parts=parts)

    # Only markers can be skipped. Every match includes the body
    # characters between the latest start and the earliest end.
    offsets: dict[str, set[int]] = {}
    for group, _ in groupby(source.groups[match.start : match.end]):
        for key, index in group:
            offsets.setdefault(key, set()).add(index)
    whole = source.complete.get((match.start, match.end)) if match.unique else None
    runs = ()
    if styled:
        runs = tuple(
            quote_runs(
                quote,
                positions=_style_positions(
                    match, form=needle, origins=source.origins, quote=quote
                ),
                sources=(
                    StyledText(runs=tuple(part.text.styles), text=part.text.text)
                    for part in parts
                ),
            )
        )
    return _Passage(offsets=offsets, parts=parts, runs=runs, whole=whole)


def _style_positions(
    match: _Match, *, form: str, origins: Sequence[tuple[int, ...]], quote: str
) -> Iterable[tuple[int, int]]:
    """Pair the original offsets on either side of the verified match."""

    targets = _origins(quote, form=form, start=0)
    positions: dict[int, int] = {}
    for target, index in zip(targets, match.indices(len(form)), strict=True):
        printed = origins[index]
        if not printed:
            continue
        for dest, src in zip(target, printed, strict=True):
            # A composed character takes the style of its first contributor.
            positions.setdefault(dest, src)
    return positions.items()


def character_groups(text: str) -> Iterator[tuple[int, int]]:
    """Keep combining characters with their base, including composed Hangul."""

    start = 0
    for index in range(1, len(text)):
        if unicodedata.category(text[index]).startswith("M"):
            continue
        if ord(text[index]) >= _HANGUL_JAMO and (
            unicodedata.normalize("NFC", text[start : index + 1])
            != unicodedata.normalize("NFC", text[start:index]) + text[index]
        ):
            continue
        yield start, index
        start = index
    if text:
        yield start, len(text)


def resolve_text(
    references: Sequence[str],
    *,
    places: Mapping[str, Place],
    quote: str | None,
    styles: bool = False,
) -> _Passage | None:
    """Resolve a copy or quote once per printed position in the cited places.

    Parameters
    ----------
    references
        The places named in the answer.
    places
        Places visible to the window.
    quote
        The quoted text, or ``None`` for a copy.
    styles
        Whether to project styles through the verified quote positions.

    Returns
    -------
    _Passage | None
        The distinct texts and matching offsets, or ``None`` for unseen places.
    """

    if any(key not in places for key in references):
        return None
    sources = sorted(
        (places[key] for key in dict.fromkeys(references)), key=lambda p: p.position
    )
    # A parent sorts before its children and already includes their texts in
    # order. Different parts of a field can share a leaf but have distinct starts.
    distinct: dict[_Position, _Printed] = {}
    for source in sources:
        for part, offset in source.offsets():
            if part.leaf not in places:
                return None
            distinct.setdefault((part.leaf, offset), part)

    if quote is not None:
        return _quote(distinct, quote=quote, styles=styles)

    parts = tuple(distinct.values())
    if len(parts) != 1:
        return _Passage(offsets=None, parts=parts)
    ((leaf, start),) = distinct
    whole = parts[0].text
    return _Passage(
        offsets={leaf: set(range(start, start + len(whole.text)))},
        parts=parts,
        whole=whole,
    )
