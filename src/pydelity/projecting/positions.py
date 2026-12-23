"""Find the original positions behind a window's ordinary copies and quotes."""

# Standard Library
import unicodedata

from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from itertools import groupby

# Package Library
from pydelity.projecting.places import Place, _Printed
from pydelity.styles import StyledText
from pydelity.utils.text import starts_with_bullet

_HANGUL_JAMO = 0x1100

type _Position = tuple[str, int]


@dataclass(frozen=True)
class _Passage:
    """The cited texts in document order and the positions a value proves.

    An unmatched value has no offsets. An ambiguous match can have an empty
    mapping when no character is common to every occurrence.
    """

    parts: tuple[_Printed, ...]
    offsets: dict[str, set[int]] | None

    def styled(self) -> StyledText:
        """Keep the same printed lines and markers when looking up styles."""

        lines = []
        for part in self.parts:
            printed = StyledText(runs=tuple(part.text.styles), text=part.text.text)
            lines.append(
                StyledText.join(parts=[StyledText(part.prefix), printed], separator="")
            )
        return StyledText.join(parts=lines, separator="\n")


def _covered(groups: Sequence[tuple[_Position, ...]]) -> set[_Position]:
    """Count each source group once even when it produced several characters."""

    return {position for group, _ in groupby(groups) for position in group}


def _mapped(
    lines: Iterable[tuple[str, str, int]], *, markers: Sequence[str] | None
) -> tuple[str, list[tuple[_Position, ...]]]:
    """Map normalized characters back to original offsets across line breaks."""

    output: list[str] = []
    positions: list[tuple[_Position, ...]] = []
    for line, key, offset in lines:
        base = offset
        for part in line.splitlines(keepends=True):
            kept = (
                part
                if markers is None
                else without_marker(part.rstrip("\r\n").lstrip(), markers=markers)
            )
            skipped = len(part if markers is None else part.rstrip("\r\n")) - len(kept)
            for start, end in character_groups(kept):
                normalized = unicodedata.normalize("NFC", kept[start:end])
                if normalized.isspace():
                    continue
                output.append(normalized)
                group = tuple(
                    (key, base + skipped + i)
                    for i in range(start, end)
                    if base + skipped + i >= 0
                )
                positions.extend([group] * len(normalized))
            base += len(part)
    return "".join(output), positions


def _matching(
    lines: Sequence[tuple[str, str, int]], *, markers: Sequence[str] | None, quote: str
) -> set[_Position] | None:
    """Credit only positions common to every possible reading of a quote."""

    needle, _ = _mapped([(quote, "", 0)], markers=markers)
    if not needle:
        return None
    text, positions = _mapped(lines, markers=markers)
    first = text.find(needle)
    if first < 0:
        return None
    # Each source position occupies one contiguous group. If the first and
    # last matches both include it, every match between them does too.
    common = _covered(positions[first : first + len(needle)])
    last = text.rfind(needle)
    if last != first:
        common.intersection_update(_covered(positions[last : last + len(needle)]))
    return common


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
    markers: Sequence[str],
    places: Mapping[str, Place],
    quote: str | None,
) -> _Passage | None:
    """Resolve a copy or quote once per printed position in the cited places.

    Parameters
    ----------
    references
        The places named in the answer.
    markers
        Entry markers used for comparison.
    places
        Places visible to the window.
    quote
        The quoted text, or ``None`` for a copy.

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

    parts = tuple(distinct.values())
    if quote is None:
        if len(parts) != 1:
            return _Passage(offsets=None, parts=parts)
        ((leaf, start),) = distinct
        return _Passage(
            offsets={leaf: set(range(start, start + len(parts[0].text.text)))},
            parts=parts,
        )

    lines = [
        (part.line, leaf, offset - len(part.prefix))
        for (leaf, offset), part in distinct.items()
    ]
    matched = _matching(lines, markers=None, quote=quote)
    if matched is None:
        matched = _matching(lines, markers=markers, quote=quote)
    if matched is None:
        return _Passage(offsets=None, parts=parts)

    offsets: dict[str, set[int]] = {}
    for key, index in matched:
        offsets.setdefault(key, set()).add(index)
    return _Passage(offsets=offsets, parts=parts)


def without_marker(line: str, *, markers: Sequence[str]) -> str:
    """Drop a recorded entry marker or leading bullet for quote comparisons."""

    for marker in markers:
        if line.startswith(marker) and line[len(marker) : len(marker) + 1].isspace():
            return line[len(marker) :]
    if starts_with_bullet(line):
        return line[1:]
    return line
