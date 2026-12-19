"""Trace final projection values to the parts of the document they represent."""

# Standard Library
import json
import re
import unicodedata

from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Literal

# Third Party Library
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError

# Package Library
from pydelity.projecting.places import Place
from pydelity.projecting.schemas import Component, CoverageComponent, CoverageSupport
from pydelity.proposing.validators import escape
from pydelity.utils.text import starts_with_bullet

_CELL_DEPTH = 2
_HANGUL_JAMO = 0x1100
_WORD = re.compile(r"\S+")

type _Basis = Literal["copy", "quote", "value", "record"]
type _Position = tuple[str, int]
type _Scalar = bool | float | int | str


class _Attribution(BaseModel):
    """One direct scalar reference from the model's answer."""

    model_config = ConfigDict(extra="forbid", strict=True)

    cell: str | None = None
    checked: bool | None = None
    occurrence: int | None = Field(default=None, ge=0)
    place: str
    pointer: str
    text: str | None = None

    def valid(self) -> bool:
        """Check the mutually exclusive forms, including explicit nulls."""

        given = self.model_fields_set - {"pointer", "place"}
        if any(getattr(self, name) is None for name in given):
            return False
        return given in (set(), {"cell"}, {"checked"}, {"text", "occurrence"})


@dataclass(frozen=True)
class _Range:
    """One run of printed text or one distinct mark."""

    component: Component
    end: int
    start: int


@dataclass
class Contributions:
    """Keep support by original scalar pointer until the merge knows final order."""

    failures: list[tuple[Literal["shape", "places"], str, str]] = field(
        default_factory=list
    )
    values: dict[str, list[CoverageSupport]] = field(default_factory=dict)


def _attribute(  # noqa: PLR0913 - record and source locations for this entry
    raw: JsonValue,
    *,
    at: str,
    cell: str | None,
    claimed: set[str],
    direct: Mapping[str, _Scalar],
    path: str,
    places: Mapping[str, Place],
    result: Contributions,
) -> None:
    """Reject malformed, indirect or invisible attributions on reads and retries."""

    if isinstance(raw, dict) and isinstance(pointer := raw.get("pointer"), str):
        claimed.add(pointer)
    try:
        entry = _Attribution.model_validate(raw)
    except ValidationError:
        result.failures.append(
            ("shape", path, "expected pointer and place with valid qualifiers")
        )
        return
    if not entry.valid() or entry.pointer not in direct:
        result.failures.append(
            (
                "shape",
                path,
                "use one direct scalar pointer and one valid qualifier or none",
            )
        )
        return
    support = _explicit(entry, cell=cell, places=places, value=direct[entry.pointer])
    if not support:
        result.failures.append(
            (
                "places",
                path,
                "cite a visible leaf with a matching fragment, state or picture link",
            )
        )
        return
    saved = result.values.setdefault(at + entry.pointer, [])
    saved.extend(part for part in support if part not in saved)


def _characters(text: str) -> Iterator[tuple[int, int]]:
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


def _checked(place: Place) -> bool | None:
    """Return the recorded state, including an unchecked field."""

    return place.unit.field.checked if place.unit and place.unit.field else None


def _components(place: Place) -> Iterator[_Range]:
    """Separate the text components without duplicating row or table content."""

    offset = 0
    for index, text in enumerate(place.texts):
        if place.leaves and place.leaves[index] != place.id:
            continue
        component: Component = "text"
        if place.unit and place.unit.field:
            source = place.unit.field
            if text is source.prompt:
                component = "prompt"
            elif text is source.value:
                component = "value"
            else:
                component = "options"
        yield from _parts(text.text, component=component, offset=offset)
        offset += len(text.text) + 1


def _direct(
    record: Mapping[str, JsonValue], *, cite: str, name: str
) -> dict[str, _Scalar]:
    """Enumerate legal pointers without descending into another record."""

    def scalars(child: JsonValue, *, at: str) -> Iterator[tuple[str, _Scalar]]:
        """Include scalar array elements at their canonical indices."""

        if isinstance(child, list):
            for index, item in enumerate(child):
                yield from scalars(item, at=f"{at}/{index}")
        elif isinstance(child, str | int | float):
            yield at, child

    return dict(
        pair
        for key, child in record.items()
        if key not in (cite, name)
        for pair in scalars(child, at=f"/{escape(key)}")
    )


def _explicit(
    entry: _Attribution,
    *,
    cell: str | None,
    places: Mapping[str, Place],
    value: _Scalar,
) -> list[CoverageSupport]:
    """Check the source independently of the answer's object citation union."""

    place = places.get(entry.place)
    if place is None or place.leaves:
        return []
    if entry.cell is not None:
        return (
            _picture(place, basis="value", cell=entry.cell)
            if entry.cell == place.cell and entry.cell in places
            else []
        )
    if entry.checked is not None:
        matches = entry.checked is _checked(place) and (
            not isinstance(value, bool) or entry.checked is value
        )
        return [_support(place, basis="value", component="checked")] if matches else []
    if entry.text is not None and entry.occurrence is not None:
        return _fragment(entry, place=place, value=value)
    if place.unit and place.unit.figure:
        return _picture(place, basis="value", cell=cell)
    return _scalar(place, basis="value", value=value)


def _fragment(
    entry: _Attribution, *, place: Place, value: _Scalar
) -> list[CoverageSupport]:
    """Resolve an overlapping occurrence in the original component."""

    text = entry.text or ""
    if not text.strip():
        return []
    start = -1
    printed = place.text
    for _ in range((entry.occurrence or 0) + 1):
        start = printed.find(text, start + 1)
        if start < 0:
            return []
    end = start + len(text)
    # Reject fragments that cut through a symbol's combining characters.
    if not any(
        part.start <= start
        and end <= part.end
        and (part.component != "mark" or (start, end) == (part.start, part.end))
        for part in _components(place)
    ):
        return []
    if isinstance(value, bool):
        return [_support(place, basis="value", component="mark", end=end, start=start)]
    return _scalar(place, basis="value", span=(start, end), value=value)


def _hits(text: str, *, needle: str) -> Iterator[int]:
    """Yield every match start, including overlapping matches."""

    start = text.find(needle)
    while start >= 0:
        yield start
        start = text.find(needle, start + 1)


def _lines(
    sources: Sequence[Place],
) -> Iterator[tuple[str, str, int]]:
    """Give each printed line its source leaf and offset, excluding entry markers."""

    for source in sorted(sources, key=lambda part: part.position):
        offset = 0
        for index, line in enumerate(source.lines):
            leaf = source.leaves[index] if source.leaves else source.id
            printed = source.texts[index].text
            base = offset if leaf == source.id else 0
            yield line, leaf, base - (len(line) - len(printed))
            offset += len(printed) + 1


def _mapped(
    lines: Iterator[tuple[str, str, int]], *, markers: Sequence[str] | None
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
            for start, end in _characters(kept):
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
    sources: Sequence[Place], *, markers: Sequence[str] | None, quote: str
) -> set[_Position] | None:
    """Credit only positions common to every possible reading of a quote."""

    needle, _ = _mapped(iter([(quote, "", 0)]), markers=markers)
    if not needle:
        return None
    text, positions = _mapped(_lines(sources), markers=markers)
    common = None
    for start in _hits(text, needle=needle):
        hit = {
            pair for group in positions[start : start + len(needle)] for pair in group
        }
        common = hit if common is None else common & hit
        if not common:
            break
    return common


def _missing(
    part: _Range, *, covered: set[int], text: str
) -> Iterator[tuple[int, int]]:
    """Combine split quotes and report the precise unsupported stretches."""

    start = None
    end = 0
    for index in range(part.start, part.end):
        if (
            part.component != "mark"
            and unicodedata.category(text[index])[0] not in "LMN"
        ):
            continue
        if index not in covered:
            if start is None:
                start = index
            end = index + 1
        elif start is not None:
            yield start, end
            start = None
    if start is not None:
        yield start, end


def _parts(text: str, *, component: Component, offset: int) -> Iterator[_Range]:
    """Separate marks and punctuation-only tokens from words."""

    start = 0
    for token in _WORD.finditer(text):
        word = token.group()
        punctuation = all(unicodedata.category(c)[0] in "PSM" for c in word)
        for a, b in _characters(word):
            if not punctuation and not unicodedata.category(word[a]).startswith("S"):
                continue
            left, right = token.start() + a, token.start() + b
            if start < left and text[start:left].strip():
                yield _Range(
                    component=component, end=offset + left, start=offset + start
                )
            yield _Range(component="mark", end=offset + right, start=offset + left)
            start = right
    if text[start:].strip():
        yield _Range(component=component, end=offset + len(text), start=offset + start)


def _picture(place: Place, *, basis: _Basis, cell: str | None) -> list[CoverageSupport]:
    """Keep the picture and the exact assembled association independent."""

    found = [_support(place, basis=basis, component="figure")]
    if cell is not None and place.cell == cell:
        found.append(_support(place, basis=basis, cell=cell, component="figure_link"))
    return found


def _printed(
    place: Place, *, basis: _Basis, offsets: set[int]
) -> list[CoverageSupport]:
    """Group adjacent source characters without bridging unsupported content."""

    found = []
    text = place.text
    for part in _components(place):
        start = None
        end = 0
        for index in range(part.start, part.end):
            if index in offsets:
                if start is None:
                    start = index
                end = index + 1
            elif not text[index].isspace() and start is not None:
                found.append(
                    _support(
                        place,
                        basis=basis,
                        component=part.component,
                        end=end,
                        start=start,
                    )
                )
                start = None
        if start is not None:
            found.append(
                _support(
                    place, basis=basis, component=part.component, end=end, start=start
                )
            )
    return found


def _record(
    direct: Mapping[str, _Scalar], *, cell: str | None, sources: Sequence[Place]
) -> Iterator[tuple[str, list[CoverageSupport]]]:
    """Pair only unambiguous direct payloads within this original record."""

    figures = [
        (part, part.unit.figure.description.text)
        for part in sources
        if part.unit and part.unit.figure
    ]
    booleans = [key for key, value in direct.items() if isinstance(value, bool)]
    for key, value in direct.items():
        if any(value == description for _, description in figures):
            continue
        if isinstance(value, bool) and len(booleans) != 1:
            continue
        choices = [
            hit
            for place in sources
            if not place.leaves and (hit := _scalar(place, basis="record", value=value))
        ]
        if len(choices) == 1:
            yield key, choices[0]
    if len(figures) == 1:
        picture, description = figures[0]
        strings = {
            key: v for key, v in direct.items() if isinstance(v, str) and v.strip()
        }
        matches = [key for key, v in strings.items() if description == v]
        if len(matches) == 1:
            yield matches[0], _picture(picture, basis="record", cell=cell)


def _record_cell(
    at: str, *, parents: Mapping[str, str | None], sources: Sequence[Place]
) -> str | None:
    """Find the nearest record directly naming a single cell."""

    cells = [source.id for source in sources if len(source.within) == _CELL_DEPTH]
    if cells:
        return cells[0] if len(cells) == 1 else None
    while at:
        at = at.rpartition("/")[0]
        if at in parents:
            return parents[at]
    return None


def _scalar(
    place: Place, *, basis: _Basis, value: _Scalar, span: tuple[int, int] | None = None
) -> list[CoverageSupport]:
    """Compare a nonverbatim scalar only within the specific source leaf."""

    parts = list(_components(place))
    if isinstance(value, bool):
        if _checked(place) is value:
            return [_support(place, basis=basis, component="checked")]
        if len(parts) == 1 and parts[0].component == "mark" and _checked(place) is None:
            part = parts[0]
            return [
                _support(
                    place, basis=basis, component="mark", end=part.end, start=part.start
                )
            ]
        return []
    text = value if isinstance(value, str) else json.dumps(value)
    printed = place.text
    left, right = span or (0, len(printed))
    # Count across the whole cited fragment. A mark or field boundary must
    # not let the same word in the value count again for another component.
    offsets = {
        left + index for index in _word_positions(printed[left:right], value=text)
    }
    if span or len(parts) == 1:
        # A mark alongside words needs a specific fragment.
        for part in parts:
            if (
                part.component == "mark"
                and (part.start, part.end) == (left, right)
                and (printed[left:right] == text or span)
            ):
                offsets.update(range(left, right))
    return _printed(place, basis=basis, offsets=offsets)


def _support(  # noqa: PLR0913 - source range or linked cell
    place: Place,
    *,
    basis: _Basis,
    component: Component,
    cell: str | None = None,
    end: int | None = None,
    start: int | None = None,
) -> CoverageSupport:
    """Defer the final pointer until the array and conflict choices are settled."""

    return CoverageSupport(
        basis=basis,
        cell=cell,
        component=component,
        end=end,
        pages=list(place.pages),
        place=place.id,
        pointer="",
        start=start,
    )


def _word_positions(source: str, *, value: str) -> set[int]:
    """Credit a repeated word only when the scalar accounts for every occurrence."""

    given = _words(value)
    return {
        index
        for word, spans in _words(source).items()
        if len(spans) <= len(given.get(word, ()))
        for span in spans
        for index in span
        if unicodedata.category(source[index])[0] in "LMN"
    }


def _words(text: str) -> dict[str, list[range]]:
    """Group complete words by normalized spelling and keep their original offsets."""

    words: dict[str, list[range]] = {}
    for part in _parts(text, component="text", offset=0):
        if part.component == "mark":
            continue
        for match in _WORD.finditer(text, part.start, part.end):
            word = "".join(
                c
                for c in unicodedata.normalize("NFC", match.group())
                if unicodedata.category(c)[0] in "LMN"
            )
            if word:
                words.setdefault(word, []).append(range(*match.span()))
    return words


def contributions(
    records: Mapping[str, Mapping[str, JsonValue]],
    *,
    cite: str,
    name: str,
    places: Mapping[str, Place],
    infer: bool,
) -> Contributions:
    """Validate optional attributions and keep record evidence local to each answer."""

    result = Contributions()
    parents: dict[str, str | None] = {}
    for at, record in records.items():
        direct = _direct(record, cite=cite, name=name)
        listed = record.get(cite)
        sources = (
            [
                places[key]
                for key in dict.fromkeys(
                    key for key in listed if isinstance(key, str) and key in places
                )
            ]
            if isinstance(listed, list)
            else []
        )
        cell = _record_cell(at, parents=parents, sources=sources)
        parents[at] = cell
        entries = record.get(name, [])
        path = f"{at}/{escape(name)}"
        if not isinstance(entries, list):
            result.failures.append(("shape", path, "expected an array of attributions"))
            continue
        claimed: set[str] = set()
        for index, raw in enumerate(entries):
            _attribute(
                raw,
                at=at,
                cell=cell,
                claimed=claimed,
                direct=direct,
                path=f"{path}/{index}",
                places=places,
                result=result,
            )
        if infer:
            other = {key: v for key, v in direct.items() if key not in claimed}
            for key, support in _record(other, cell=cell, sources=sources):
                result.values.setdefault(at + key, []).extend(support)
    return result


def reading_support(
    place: Place, *, end: int, page: int, start: int
) -> list[CoverageSupport]:
    """Use the recorded page and offsets even for a return to an earlier cell."""

    return [
        part.model_copy(update={"pages": [page]})
        for part in _printed(place, basis="quote", offsets=set(range(start, end)))
    ]


def unsupported(
    place: Place, *, support: Sequence[CoverageSupport]
) -> Iterator[CoverageComponent]:
    """Find uncovered characters, field states and pictures independently."""

    covered = {
        index
        for item in support
        if item.start is not None and item.end is not None
        for index in range(item.start, item.end)
    }
    pages = list(place.pages)
    text = place.text
    for part in _components(place):
        for start, end in _missing(part, covered=covered, text=text):
            yield CoverageComponent(
                component=part.component,
                end=end,
                pages=pages,
                place=place.id,
                start=start,
            )
    kinds = {item.component for item in support}
    if _checked(place) is not None and "checked" not in kinds:
        yield CoverageComponent(component="checked", pages=pages, place=place.id)
    if place.unit and place.unit.figure and "figure" not in kinds:
        yield CoverageComponent(component="figure", pages=pages, place=place.id)


def verbatim_support(
    sources: Sequence[Place],
    *,
    markers: Sequence[str],
    places: Mapping[str, Place],
    quote: str | None,
) -> list[CoverageSupport]:
    """Resolve unambiguous parts of copies and quotes in source order."""

    if quote is None:
        if len(sources) != 1 or len(sources[0].texts) != 1:
            return []
        source = sources[0]
        leaf = places[source.leaves[0]] if source.leaves else source
        return _printed(leaf, basis="copy", offsets=set(range(len(leaf.text))))
    common = _matching(sources, markers=None, quote=quote)
    if common is None:
        common = _matching(sources, markers=markers, quote=quote)
    grouped: dict[str, set[int]] = {}
    for key, index in common or ():
        grouped.setdefault(key, set()).add(index)
    return [
        part
        for key in sorted(grouped, key=lambda k: places[k].position)
        for part in _printed(places[key], basis="quote", offsets=grouped[key])
    ]


def without_marker(line: str, *, markers: Sequence[str]) -> str:
    """Drop a recorded entry marker or leading bullet for quote comparisons."""

    for marker in markers:
        if line.startswith(marker) and line[len(marker) : len(marker) + 1].isspace():
            return line[len(marker) :]
    if starts_with_bullet(line):
        return line[1:]
    return line
