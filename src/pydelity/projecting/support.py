"""Trace final projection values to the parts of the document they represent."""

# Standard Library
import json
import re
import unicodedata

from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import TYPE_CHECKING, Literal

# Third Party Library
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError

# Package Library
from pydelity.projecting.places import Place, whitespace_free_form
from pydelity.projecting.positions import (
    _origins,
    _Partial,
    _Portions,
    character_groups,
    common_positions,
)
from pydelity.projecting.schemas import Component, CoverageComponent, CoverageSupport
from pydelity.proposing.validators import escape
from pydelity.review import _Reason
from pydelity.utils.fingerprints import comparison_value

if TYPE_CHECKING:
    # Package Library
    from pydelity.projecting.validators import AnswerWalk

_CELL_DEPTH = 2
_EXPONENT = re.compile(
    r"(?<![\w.,])(?:(?:0|[1-9][0-9]*)(?:\.[0-9]+)?|\.[0-9]+)[Ee][+-]?[0-9]+(?!\w)"
)
_LEADING_SEPARATOR = re.compile(r"(?<!\w)([.,\u066b\uff0c\uff0e])(?=\d)")
_NUMBER_SEPARATOR = re.compile(r"(?<=\d)[^\S\r\n]*([^\s\d]+)[^\S\r\n]*(?=\d)")
_SCALE = frozenset("%‰‱٪\uff05﹪°℃℉")
_SEPARATORS = frozenset("\u2044\u2215\u2236\u2019")
_SIGNS = frozenset("+\u2212±∓﹢\uff0b")
_WORD = re.compile(r"\S+")

type _Basis = Literal["copy", "quote", "value", "record"]
type _Layout = dict[tuple[int, bool, str], range]
type _Marks = dict[int, list[tuple[range, str]]]
type _Origin = CoverageSupport | _Mark | _Partial | _Words
type _Scalar = bool | float | int | str
type _Span = tuple[int, ...]
type _Spans = dict[str, list[_Span]]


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


@dataclass
class _Evidence:
    """Confirmed source positions and the scalar positions used by this leaf."""

    marks: set[range] = field(default_factory=set)
    positions: set[int] = field(default_factory=set)
    used: set[int] = field(default_factory=set)


@dataclass(frozen=True)
class _Mark:
    """A mark claimed by one scalar before all its citations are known."""

    basis: _Basis
    place: str
    span: range


@dataclass(frozen=True)
class _Payload:
    """The final scalar spelling and its word and numeric mark positions."""

    marks: _Marks
    text: str
    words: _Spans


@dataclass(frozen=True)
class _Range:
    """One run of printed text or one distinct mark."""

    component: Component
    end: int
    start: int


@dataclass(frozen=True)
class _Words:
    """Matching words in one citation, with their original printed positions."""

    basis: _Basis
    fragment: tuple[int, int] | None
    place: str
    spans: _Spans

    def positions(self, common: Mapping[_Span, set[int]]) -> Iterator[int]:
        """Keep only proven positions inside the cited fragment."""

        for spans in self.spans.values():
            for span in spans:
                for index in common.get(span, ()):
                    if (
                        self.fragment is None
                        or self.fragment[0] <= index < self.fragment[1]
                    ):
                        yield index


@dataclass
class Contributions:
    """Keep support by original scalar pointer until the merge knows final order."""

    failures: list[tuple[Literal["shape", "places"], str, _Reason]] = field(
        default_factory=list
    )
    values: dict[str, list[_Origin]] = field(default_factory=dict)


def _adjacent_digit(text: str, *, index: int, step: int) -> int | None:
    """Look past horizontal space and a paired currency or sign."""

    symbol = text[index]
    index += step
    while 0 <= index < len(text):
        char = text[index]
        if char.isdecimal():
            return index
        if step == 1 and (decimal := _LEADING_SEPARATOR.match(text, index)):
            return decimal.end()
        if (_sign(symbol) and unicodedata.category(char) == "Sc") or (
            unicodedata.category(symbol) == "Sc" and _sign(char)
        ):
            symbol = " "
        elif not char.isspace() or char in "\r\n":
            break
        index += step
    return None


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
            (
                "shape",
                path,
                _Reason(
                    condition="attribution_form",
                    message="expected pointer and place with valid qualifiers",
                ),
            )
        )
        return
    if not entry.valid() or entry.pointer not in direct:
        result.failures.append(
            (
                "shape",
                path,
                _Reason(
                    condition="attribution_pointer",
                    message="point to a direct nonblank scalar outside a copy or "
                    "quote and use only the applicable qualifiers",
                ),
            )
        )
        return
    support = _explicit(entry, cell=cell, places=places, value=direct[entry.pointer])
    if not support:
        result.failures.append(
            (
                "places",
                path,
                _Reason(
                    condition="attribution_source",
                    message="cite a visible leaf with a matching fragment, state or "
                    "picture link",
                ),
            )
        )
        return
    saved = result.values.setdefault(at + entry.pointer, [])
    saved.extend(part for part in support if part not in saved)


def _checked(place: Place) -> bool | None:
    """Return the recorded state, including an unchecked field."""

    return place.unit.field.checked if place.unit and place.unit.field else None


def _cited_words(
    printed: str, *, number: str | None, span: tuple[int, int] | None = None
) -> _Spans:
    """Keep equivalent decimal spellings together at their printed positions."""

    left, right = span or (0, len(printed))
    if number is None or not any(c in printed for c in ".eE"):
        return _words(printed[left:right], offset=left)

    words = _number_words(offset=left, text=printed[left:right])
    spelling = number.removeprefix("-")
    magnitude = Decimal(spelling)
    # Only expand the bounded JSON value. An exponent in the document
    # can be arbitrarily large.
    whole, _, fraction = format(magnitude, "f").partition(".")
    # JSON requires the zero before the point in .50. Only the printed
    # characters have source positions.
    prefixes = ("", whole) if whole == "0" else (whole,)

    # A citation can name just the zero fraction, or end midway through it.
    # Use the same occurrence for all its pieces and clip credit afterwards.
    fragment = range(left, right)
    sources = [(printed[left:right], left, words)]
    if span is not None and (left, right) != (0, len(printed)):
        sources.insert(0, (printed, 0, _number_words(offset=0, text=printed)))
    for text, offset, source in sources:
        # Both .50 and 0 .50 can end at the same digit. Keep the full
        # amount so those two readings never compete for the same value.
        decimals = {
            match[-1]: match
            for prefix in prefixes
            for match in _decimal_spans(
                digits=prefix + fraction,
                fragment=fragment,
                point=len(prefix),
                printed=printed,
                words=source,
            )
        }
        matches = [
            *decimals.values(),
            *_exponent_spans(
                fragment=fragment,
                magnitude=magnitude,
                offset=offset,
                printed=printed,
                text=text,
            ),
        ]
        if not matches:
            continue

        # A spaced point can also give a separate match for the whole part.
        # Count the complete amount once, even across several citations.
        used = {index for match in matches for index in match}
        others = [match for match in words.get(spelling, ()) if used.isdisjoint(match)]
        return {spelling: [*others, *matches]}
    return words


def _components(place: Place) -> Iterator[_Range]:
    """Separate the text components without duplicating row or table content."""

    for part, offset in place.offsets():
        if part.leaf == place.id:
            yield from _parts(
                component=part.component, offset=offset, text=part.text.text
            )


def _decimal_spans(
    words: _Spans, *, digits: str, fragment: range, point: int, printed: str
) -> Iterator[_Span]:
    """Match the printed point and digits, including any trailing fractional zeros."""

    for word, spans in words.items():
        if len(word) <= point or not word.startswith(digits):
            continue
        if word[len(digits) :].strip("0"):
            continue
        for span in spans:
            right = span[point]
            left = span[point - 1] + 1 if point else right - 1
            # Check the original boundary even for a fragment of 12.50.
            if not point and not _LEADING_SEPARATOR.match(printed, left):
                continue
            if printed[left:right].strip() != ".":
                continue
            if printed[right : span[-1] + 1] != word[point:]:
                continue
            dot = printed.index(".", left, right)
            if dot not in fragment and not any(i in fragment for i in span):
                continue

            # Other separators and signs still need their own evidence.
            yield (*span[:point], dot, *span[point:])


def _direct(
    record: Mapping[str, JsonValue],
    *,
    at: str,
    bad_forms: frozenset[str],
    cite: str,
    name: str,
) -> dict[str, _Scalar]:
    """Find payloads for both explicit attribution and record inference."""

    def scalars(child: JsonValue, *, pointer: str) -> Iterator[tuple[str, _Scalar]]:
        """Include scalar array elements at their canonical indices."""

        if at + pointer in bad_forms or (isinstance(child, str) and not child.strip()):
            return
        if isinstance(child, list):
            for index, item in enumerate(child):
                yield from scalars(item, pointer=f"{pointer}/{index}")
        elif isinstance(child, bool | int | float | str):
            yield pointer, child

    # A list submitted in place of a copy can contain records of its own.
    # Their scalars still belong to the malformed value.
    if bad_forms:
        parent = at
        while parent and parent not in bad_forms:
            parent = parent.rpartition("/")[0]
        if parent in bad_forms:
            return {}

    return dict(
        pair
        for key, child in record.items()
        if key not in (cite, name)
        for pair in scalars(child, pointer=f"/{escape(key)}")
    )


def _exponent_spans(
    *, fragment: range, magnitude: Decimal, offset: int, printed: str, text: str
) -> Iterator[_Span]:
    """Compare a complete scientific numeral without rounding either quantity."""

    for match in _EXPONENT.finditer(text):
        start, end = offset + match.start(), offset + match.end()
        if end <= fragment.start or start >= fragment.stop:
            continue
        if match[0].startswith(".") and not _LEADING_SEPARATOR.match(printed, start):
            continue
        try:
            if Decimal(match[0]) == magnitude:
                yield tuple(range(start, end))
        except InvalidOperation:
            # The printed exponent exceeds the decimal reader's limits.
            continue


def _explicit(
    entry: _Attribution,
    *,
    cell: str | None,
    places: Mapping[str, Place],
    value: _Scalar,
) -> Sequence[_Origin]:
    """Check the source independently of the answer's object citation union."""

    place = places.get(entry.place)
    if place is None or place.leaves:
        return []
    if entry.cell is not None:
        source = places.get(entry.cell)
        linked = (
            place.unit is not None
            and place.unit.figure is not None
            and entry.cell == place.cell
            and source is not None
            and len(source.within) == _CELL_DEPTH
        )
        return _picture(place, basis="value", cell=entry.cell) if linked else []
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
) -> Sequence[_Origin]:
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
    numeric = _number_fragment(place, start=start, text=text, value=value)
    if numeric is not None:
        return numeric
    for part in _components(place):
        if part.component == "mark":
            if (start, end) == (part.start, part.end):
                return _mark(place, basis="value", part=part, value=value)
        elif part.start <= start and end <= part.end and not isinstance(value, bool):
            break
    else:
        if isinstance(value, bool) or not _marked_fragment(place, end=end, start=start):
            return []
    return _scalar(place, basis="value", span=(start, end), value=value)


def _mark(
    place: Place, *, basis: _Basis, part: _Range, value: _Scalar
) -> Sequence[_Origin]:
    """Limit a literal piece of a mark to its own printed positions."""

    start, end = part.start, part.end
    printed = place.text[start:end]
    if isinstance(value, str) and value in printed and not printed.startswith(value):
        # Only the overlap is certain if the piece occurs several times.
        start += printed.rfind(value)
        end = part.start + printed.find(value) + len(value)
        if start >= end:
            return []
    return [_Mark(basis=basis, place=place.id, span=range(start, end))]


def _mark_positions(
    printed: str, *, given: Counter[str], groups: Mapping[range, str]
) -> Iterator[int]:
    """Compare marks with the same base, giving complete matches priority."""

    needed = Counter(groups.values())
    remaining = given - needed
    common: Counter[str] = Counter()
    if remaining and given.total() >= len(groups):
        # One box with two strokes cannot supply a stroke to another box.
        # Only pieces common to every remaining choice are certain.
        choices = iter(remaining)
        common = Counter(next(choices))
        for choice in choices:
            common &= Counter(choice)

    for span, form in groups.items():
        if given[form] >= needed[form]:
            yield from span
        elif common:
            # An indivisible character needs every piece of its decomposition.
            missing = Counter(form) - common
            for index in span:
                pieces = unicodedata.normalize("NFD", printed[index])
                if missing.keys().isdisjoint(pieces):
                    yield index


def _mark_support(
    place: Place,
    *,
    characters: frozenset[str],
    claims: Sequence[_Mark],
    confirmed: set[range],
    given: Mapping[str, Counter[str]],
) -> Iterator[CoverageSupport]:
    """Count repeated marks once per scalar, including across equal answers."""

    printed = place.text
    spans = {claim.span for claim in claims}
    covered: set[int] = set()
    groups: dict[str, dict[range, str]] = {}
    for span in spans | confirmed:
        form = unicodedata.normalize("NFD", printed[span.start : span.stop])
        # A false state, zero or a description can represent a single mark.
        # A literal symbol already attached to a number stays with that number.
        if len(spans) == 1 and characters.isdisjoint(form):
            covered.update(span)
        elif form[0] in given:
            groups.setdefault(form[0], {})[span] = form

    for base, group in groups.items():
        covered.update(_mark_positions(printed, given=given[base], groups=group))

    for span in confirmed:
        covered.difference_update(span)
    direct = {i for claim in claims if claim.basis == "value" for i in claim.span}
    yield from _printed(place, basis="value", offsets=covered & direct)
    yield from _printed(place, basis="record", offsets=covered - direct)


def _marked_fragment(place: Place, *, end: int, start: int) -> bool:
    """Allow a number and its symbols together inside one printed field."""

    if not any(
        offset <= start and end <= offset + len(part.text.text)
        for part, offset in place.offsets()
    ):
        return False
    # A fragment can stop after a sign whose digit is in the next piece.
    numeric = _numeric_positions(_number_marks(place.text))
    if not numeric:
        return (start, end) == (0, len(place.text)) and all(
            part.component == "mark" for part in _components(place)
        )
    return all(
        part.start in numeric and part.end == part.start + 1
        for part in _components(place)
        if part.component == "mark" and start < part.end and part.start < end
    )


def _matching_words(
    cited: _Spans, *, given: _Spans, printed: str, value: str
) -> _Spans:
    """Use the symbols to distinguish repeated digits such as 1.25 and 12.5."""

    matches: _Spans = {}
    ambiguous = []
    for word in cited.keys() & given.keys():
        if len(cited[word]) <= len(given[word]):
            matches[word] = cited[word]
        elif any(char.isdecimal() for char in word):
            ambiguous.append(word)
    if not ambiguous:
        return matches

    source, supplied = _number_marks(printed), _number_marks(value)
    for word in ambiguous:
        available = Counter(
            frozenset(_word_marks(span, marks=supplied)) for span in given[word]
        )
        layouts = {
            span: frozenset(_word_marks(span, marks=source)) for span in cited[word]
        }
        # Prefer the supplied spelling over an equivalent representation.
        # The signs and separators must agree as well as the digits.
        if word == value.removeprefix("-"):
            exact = {
                span: layout
                for span, layout in layouts.items()
                if layout in available and "".join(printed[i] for i in span) == word
            }
            layouts = exact or layouts
        needed = Counter(layouts.values())
        for span, layout in layouts.items():
            if needed[layout] <= available[layout]:
                matches.setdefault(word, []).append(span)
    return matches


def _missing(
    part: _Range, *, covered: set[int], marks: set[int], text: str
) -> Iterator[tuple[int, int]]:
    """Combine split quotes and report the precise unsupported stretches."""

    start = None
    end = 0
    for index in range(part.start, part.end):
        if (
            part.component != "mark"
            and index not in marks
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


def _number_fragment(
    place: Place, *, start: int, text: str, value: _Scalar
) -> list[_Words] | None:
    """Check a numeric symbol against its amount, whether attached or spaced.

    Return None for ordinary fragments. An empty list rejects a claim when
    the value cannot account for the cited symbol on that number.
    """

    if len(text) != 1 or text.isalnum() or text == value:
        return None
    marks = _number_marks(place.text)
    anchor = next(
        (i for i, group in marks.items() if any(start in span for span, _ in group)),
        None,
    )
    if anchor is None:
        return None

    spelling = _scalar_text(value)
    numeric = type(value) in (int, float)
    given = _value_words(numeric=numeric, text=spelling)
    cited = _cited_words(number=spelling if numeric else None, printed=place.text)
    supplied = _number_marks(spelling)
    matches: _Spans = {}
    for word in given.keys() & cited.keys():
        positions = _word_positions(
            given=given[word],
            printed=marks,
            spans={span for span in cited[word] if anchor in span},
            supplied=supplied,
        )
        for span, indices in positions.items():
            if start in indices:
                matches.setdefault(word, []).append(span)
    if not matches:
        return []
    return [
        _Words(
            basis="value", fragment=(start, start + 1), place=place.id, spans=matches
        )
    ]


def _number_marks(text: str) -> _Marks:
    """Anchor each printed numeric symbol to its neighboring digit.

    A sign precedes a digit. A separator or scale symbol follows one.
    Horizontal space does not change that relationship.
    """

    marks: _Marks = {}
    separators = set()
    for match in _number_separators(text):
        span = range(*match.span(1))
        separators.update(span)
        marks.setdefault(match.start() - 1, []).append((span, match[1]))
    leading = {
        match.start(): match.end()
        for match in _LEADING_SEPARATOR.finditer(text)
        if match.start() not in separators
    }
    for index, right in leading.items():
        marks.setdefault(right, []).append((range(index, index + 1), text[index]))
    for index, char in enumerate(text):
        currency = unicodedata.category(char) == "Sc"
        if index in separators or not (currency or _sign(char) or char in _SCALE):
            continue
        left = _adjacent_digit(text, index=index, step=-1)
        right = _adjacent_digit(text, index=index, step=1)
        anchor = (
            left if right is None or (char in _SCALE and left is not None) else right
        )
        if anchor is not None:
            marks.setdefault(anchor, []).append((range(index, index + 1), char))
    return marks


def _number_separators(text: str) -> Iterator[re.Match[str]]:
    """Keep punctuation between digits without interpreting the quantity.

    Word comparison ignores punctuation. Preserve the entire separator
    here so that 1·25 and 125, or 1..2 and 1.2, stay distinguishable.
    """

    for match in _NUMBER_SEPARATOR.finditer(text):
        # Leave a sign on the following amount, including a leading decimal.
        if _sign(match[1][0]) and (
            len(match[1]) == 1 or _LEADING_SEPARATOR.match(text, match.start(1) + 1)
        ):
            continue
        if _separator(match[1]):
            yield match


def _number_words(*, offset: int, text: str) -> _Spans:
    """Reserve scientific notation for comparison as a complete number.

    In 2e+3 the plus would otherwise split off 3 as a separate amount.
    Keep all other words at their printed positions.
    """

    plain = _EXPONENT.sub(lambda match: " " * len(match[0]), text)
    return _words(plain, offset=offset)


def _numeric_positions(marks: _Marks) -> set[int]:
    """Collect every position of each sign, separator and unit."""

    return {i for group in marks.values() for span, _ in group for i in span}


def _parts(text: str, *, component: Component, offset: int) -> Iterator[_Range]:
    """Separate marks and punctuation-only tokens from words."""

    start = 0
    for token in _WORD.finditer(text):
        word = token.group()
        punctuation = all(unicodedata.category(c)[0] in "PSM" for c in word)
        for a, b in character_groups(word):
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


def _proven_ranges(
    origins: Sequence[_Origin], *, portions: _Portions, value: str
) -> dict[str, _Evidence]:
    """Reserve the positions each original reading used in the final scalar."""

    proven: dict[str, _Evidence] = {}
    for part in origins:
        if (
            isinstance(part, CoverageSupport)
            and part.start is not None
            and part.end is not None
        ):
            evidence = proven.setdefault(part.place, _Evidence())
            span = range(part.start, part.end)
            evidence.positions.update(span)
            if part.component == "mark":
                evidence.marks.add(span)

    if portions:
        # Equal keys can have different spacing or Unicode compositions.
        targets = tuple(_origins(value, form=whitespace_free_form(value), start=0))
        for key, indices in portions:
            evidence = proven.setdefault(key, _Evidence())
            for index in indices:
                evidence.used.update(targets[index])
    return proven


def _record(
    direct: Mapping[str, _Scalar], *, cell: str | None, sources: Sequence[Place]
) -> Iterator[tuple[str, Sequence[_Origin]]]:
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
) -> Sequence[_Origin]:
    """Compare a nonverbatim scalar only within the specific source leaf."""

    parts = list(_components(place))
    if isinstance(value, bool):
        if _checked(place) is value:
            return [_support(place, basis=basis, component="checked")]
        if len(parts) == 1 and parts[0].component == "mark" and _checked(place) is None:
            return _mark(place, basis=basis, part=parts[0], value=value)
        return []
    text = _scalar_text(value)
    printed = place.text
    left, right = span or (0, len(printed))
    # A mark alongside words needs a specific fragment.
    if printed == text and parts and all(part.component == "mark" for part in parts):
        return [
            _Mark(basis=basis, place=place.id, span=range(part.start, part.end))
            for part in parts
            if left <= part.start and part.end <= right
        ]
    if len(parts) == 1 and parts[0].component == "mark" and text in printed:
        return _mark(place, basis=basis, part=parts[0], value=value)

    # Check each citation locally. Other windows can still contribute matches
    # for the same word when their values merge.
    number = None if isinstance(value, str) else text
    given = _value_words(numeric=number is not None, text=text)
    cited = _cited_words(number=number, printed=printed, span=span)
    if span is not None:
        _split_words(cited=cited, given=given, printed=printed)
    matches = _matching_words(cited, given=given, printed=printed, value=text)
    return (
        [_Words(basis=basis, fragment=span, place=place.id, spans=matches)]
        if matches
        else []
    )


def _scalar_text(value: JsonValue) -> str:
    """Compare numeric scalars the same way before and after JSON decoding."""

    return value if isinstance(value, str) else json.dumps(comparison_value(value))


def _separator(symbol: str) -> bool:
    """Exclude surrounding brackets, quotation marks and scale marks."""

    return all(
        char in _SEPARATORS
        or (unicodedata.category(char) in ("Pc", "Pd", "Po") and char not in _SCALE)
        for char in symbol
    )


def _sign(char: str) -> bool:
    """Preserve the printed dash beside a digit, including a range dash."""

    return char in _SIGNS or unicodedata.category(char) == "Pd"


def _split_words(printed: str, *, cited: _Spans, given: _Spans) -> None:
    """Locate fragments of words that appear intact in the value.

    Two fragments of 1010 can refer to one complete 1010. Keep that word's
    identity for both fragments so an unrelated 10 beside it stays separate.
    """

    pieces = {span[0] for word in cited.keys() - given.keys() for span in cited[word]}
    if not pieces:
        return
    for word, spans in _words(printed).items():
        if word not in given:
            continue
        for span in spans:
            if not pieces.isdisjoint(span):
                current = cited.setdefault(word, [])
                if span not in current:
                    current.append(span)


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


def _uncertain_positions(
    claimed: set[int], *, confirmed: set[int], marks: _Marks, printed: str, value: str
) -> set[int]:
    """Keep an ambiguous quote and ordinary claims within the same scalar.

    The common part of two quote matches can cross word boundaries.
    In 10101010 the middle 1010 already uses two of the three 10s
    in "10 10 10". Either end can use the last one, never both.
    """

    if not confirmed or not claimed:
        return set()
    needed = Counter(
        piece
        for i in confirmed | claimed
        for piece in unicodedata.normalize("NFD", printed[i])
        if not piece.isspace()
    )
    excess = needed - Counter(unicodedata.normalize("NFD", value))
    if not excess:
        return set()

    # Preserve the confirmed positions. Do not choose between competing
    # occurrences or leave a numeric symbol credited without its digit.
    uncertain = {
        i
        for i in claimed
        if not excess.keys().isdisjoint(unicodedata.normalize("NFD", printed[i]))
    }
    return uncertain | {
        i for anchor in uncertain for span, _ in marks.get(anchor, ()) for i in span
    }


def _value_words(*, numeric: bool, text: str) -> _Spans:
    """Share the payload positions of a whole number and its individual digits."""

    if not numeric:
        return _words(text)
    # The point and exponent belong to the magnitude. Compare the
    # leading sign separately, just as for ordinary digit matches.
    words = _number_words(offset=0, text=text)
    magnitude = text.removeprefix("-")
    words[magnitude] = [tuple(range(len(text) - len(magnitude), len(text)))]
    return words


def _word_claims(
    claims: Sequence[_Words], *, evidence: _Evidence, printed: str
) -> dict[str, set[_Span]]:
    """Share a scalar's occurrences with confirmed positions on this leaf."""

    matches: dict[str, set[_Span]] = {}
    for claim in claims:
        for word, spans in claim.spans.items():
            matches.setdefault(word, set()).update(spans)
    if not evidence.positions or evidence.used:
        return matches

    # When no single placement is certain, count the confirmed words
    # alongside the candidates instead of choosing a placement.
    confirmed = "".join(
        c if i in evidence.positions else " " for i, c in enumerate(printed)
    )
    for word, spans in _words(confirmed).items():
        if word in matches:
            matches[word].update(spans)
    return matches


def _word_marks(span: _Span, *, marks: _Marks) -> _Layout:
    """Locate signs and separators by digit position within one occurrence."""

    included = set(span)
    return {
        # A leading sign belongs at the start in both -.50 and -0.5.
        (0 if source.stop <= span[0] else slot, source.start < anchor, symbol): source
        for slot, anchor in enumerate(span)
        for source, symbol in marks.get(anchor, ())
        if source.start not in included
        if source.start < span[-1]
        or (len(symbol) == 1 and (_sign(symbol) or not _separator(symbol)))
    }


def _word_positions(
    spans: set[_Span], *, given: Sequence[_Span], printed: _Marks, supplied: _Marks
) -> dict[_Span, set[int]]:
    """Credit common letters and digits, then compare numeric marks in place."""

    common = common_positions(spans, count=len(given))
    result = {span: common.intersection(span) for span in spans}
    if not common or not (printed or supplied):
        return result

    layouts = Counter(frozenset(_word_marks(span, marks=supplied)) for span in given)
    wanted = {span: _word_marks(span, marks=printed) for span in spans}
    needed = Counter(frozenset(marks) for marks in wanted.values())
    # Allocate exact spellings first. For the remaining occurrences only
    # symbols common to every possible assignment are certain.
    remaining = layouts - needed
    for span, positions in result.items():
        marks = wanted[span]
        layout = frozenset(marks)
        if layouts[layout] >= needed[layout]:
            matched = layout
        else:
            matched = layout.intersection(*remaining) if remaining else frozenset()
            # Joining digit groups in the value cannot prove an unbroken
            # source number. A missing printed separator has its own gap.
            if remaining and matched == layout:
                positions.clear()
        for slot in matched:
            if span[slot[0]] in positions:
                positions.update(marks[slot])
    return result


def _word_support(
    place: Place,
    *,
    claims: Sequence[_Words],
    evidence: _Evidence,
    payload: _Payload,
) -> Iterator[CoverageSupport]:
    """Share each word's occurrences across all claims on this leaf."""

    matches = _word_claims(claims, evidence=evidence, printed=place.text)
    printed = _number_marks(place.text)
    common: dict[_Span, set[int]] = {}
    used = set(evidence.used)
    credited = set(evidence.positions) if used else set()
    # A spaced separator permits both a complete amount and separate
    # words. Choose the complete match first and use its digits only once.
    for word in sorted(matches, key=len, reverse=True):
        available = [
            span for span in payload.words.get(word, ()) if used.isdisjoint(span)
        ]
        pending = {span for span in matches[word] if not credited.issuperset(span)}
        positions = _word_positions(
            pending, given=available, printed=printed, supplied=payload.marks
        )
        common.update(positions)
        if any(positions.values()):
            for indices in positions.values():
                credited.update(indices)
            for span in available:
                used.update(span)
    direct: set[int] = set()
    inferred: set[int] = set()
    for claim in claims:
        offsets = direct if claim.basis == "value" else inferred
        offsets.update(
            i for i in claim.positions(common) if i not in evidence.positions
        )

    uncertain = _uncertain_positions(
        direct | inferred,
        confirmed=evidence.positions,
        marks=printed,
        printed=place.text,
        value=payload.text,
    )
    direct.difference_update(uncertain)
    inferred.difference_update(uncertain)

    # Prefer the specific attribution where a record gives the same evidence.
    if direct:
        yield from _printed(place, basis="value", offsets=direct)
    inferred.difference_update(direct)
    if inferred:
        yield from _printed(place, basis="record", offsets=inferred)


def _word_spans(text: str, *, offset: int) -> _Spans:
    """Keep the original offsets of letters, marks and numbers in each word."""

    words: _Spans = {}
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
                indices = tuple(
                    offset + index
                    for index in range(*match.span())
                    if unicodedata.category(text[index])[0] in "LMN"
                )
                words.setdefault(word, []).append(indices)
    return words


def _words(text: str, *, offset: int = 0) -> _Spans:
    """Group complete words by normalized spelling and keep their original offsets."""

    # Keep separated digits in one candidate only across a printed separator.
    # Compare the actual symbols and their positions after merging.
    joined = list(text)
    spaced = False
    for match in _number_separators(text):
        joined[match.start() : match.end()] = "." * len(match.group())
        spaced |= match.span() != match.span(1)
    words = _word_spans("".join(joined), offset=offset)
    if spaced:
        # A direct citation can still represent one item in a list like 1, 2.
        for word, spans in _word_spans(text, offset=offset).items():
            words[word] = list(dict.fromkeys([*words.get(word, ()), *spans]))
    return words


def contributions(
    walk: "AnswerWalk",
    *,
    cite: str,
    name: str,
    places: Mapping[str, Place],
    infer: bool,
) -> Contributions:
    """Validate optional attributions and keep record evidence local to each answer."""

    result = Contributions()
    parents: dict[str, str | None] = {}
    for at, record in walk.records.items():
        direct = _direct(record, at=at, bad_forms=walk.bad_forms, cite=cite, name=name)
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
            result.failures.append(
                (
                    "shape",
                    path,
                    _Reason(
                        condition="attribution_array",
                        message="expected an array of attributions",
                    ),
                )
            )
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


def final_support(
    origins: Sequence[_Origin],
    *,
    places: Mapping[str, Place],
    portions: _Portions,
    value: JsonValue,
) -> Iterator[CoverageSupport | _Partial]:
    """Reconcile words and marks once per surviving scalar and source place."""

    claims: dict[str, list[_Words]] = {}
    marks: dict[str, list[_Mark]] = {}
    for part in origins:
        if isinstance(part, _Words):
            claims.setdefault(part.place, []).append(part)
        elif isinstance(part, _Mark):
            marks.setdefault(part.place, []).append(part)
        else:
            yield part
    if not claims and not marks:
        return
    text = _scalar_text(value)
    proven = _proven_ranges(origins, portions=portions, value=text)
    supplied = _number_marks(text)
    if marks:
        characters = frozenset(unicodedata.normalize("NFD", text))
        numeric = _numeric_positions(supplied)
        symbols: dict[str, Counter[str]] = {}
        for start, end in character_groups(text):
            if start not in numeric:
                form = unicodedata.normalize("NFD", text[start:end])
                symbols.setdefault(form[0], Counter())[form] += 1
        for key, group in marks.items():
            yield from _mark_support(
                places[key],
                characters=characters,
                claims=group,
                confirmed=proven.get(key, _Evidence()).marks,
                given=symbols,
            )

    numeric = type(value) in (int, float)
    payload = _Payload(
        marks=supplied,
        text=text,
        words=_value_words(numeric=numeric, text=text) if claims else {},
    )
    for key, words in claims.items():
        yield from _word_support(
            places[key],
            claims=words,
            evidence=proven.get(key, _Evidence()),
            payload=payload,
        )


def reading_support(
    place: Place, *, end: int, page: int, start: int
) -> list[CoverageSupport]:
    """Use the recorded page and offsets even for a return to an earlier cell."""

    return [
        part.model_copy(update={"pages": [page]})
        for part in _printed(place, basis="quote", offsets=set(range(start, end)))
    ]


def split_support(
    partials: Sequence[tuple[str, _Partial]], *, places: Mapping[str, Place]
) -> Iterator[CoverageSupport]:
    """Credit a character split across quotes only if all its pieces survived."""

    found: dict[tuple[str, int], set[int]] = {}
    for _, part in partials:
        found.setdefault((part.place, part.index), set()).update(part.pieces)

    positions: dict[tuple[str, str], set[int]] = {}
    for pointer, part in partials:
        if len(found[part.place, part.index]) == part.size:
            positions.setdefault((pointer, part.place), set()).add(part.index)
    for (pointer, key), offsets in positions.items():
        for item in _printed(places[key], basis="quote", offsets=offsets):
            yield item.model_copy(update={"pointer": pointer})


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
    marks = _numeric_positions(_number_marks(text))
    for part in _components(place):
        for start, end in _missing(part, covered=covered, marks=marks, text=text):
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
    offsets: Mapping[str, set[int]], *, copy: bool, places: Mapping[str, Place]
) -> list[CoverageSupport]:
    """Credit only the positions established when resolving a copy or quote."""

    return [
        part
        for key in sorted(offsets, key=lambda k: places[k].position)
        for part in _printed(
            places[key], basis="copy" if copy else "quote", offsets=offsets[key]
        )
    ]
