"""Trace final projection values to the parts of the document they represent."""

# Standard Library
import json
import re
import unicodedata

from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from functools import cached_property
from typing import Literal

# Third Party Library
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError

# Package Library
from pydelity.projecting.places import Place, whitespace_free_form
from pydelity.projecting.positions import (
    PartialCharacter,
    Portions,
    character_groups,
    character_origins,
    common_positions,
)
from pydelity.projecting.schemas import Component, CoverageComponent, CoverageSupport
from pydelity.proposing.validators import escape
from pydelity.review import Reason
from pydelity.utils.fingerprints import comparison_value

_CELL_DEPTH = 2
_DECIMAL_MARKS = ".,\u066b\uff0c\uff0e"
_DIGITS = re.compile(r"\d+")
_EXPONENT = re.compile(r"[Ee][+\-\u2212\uff0b\uff0d\ufe62\ufe63]?\d+")
_FRACTION = re.compile(r"([.,\u066b])([0-9]+)\Z")
# A group of zeros can't start a grouped number, or 0.250 would read as 250.
_GROUPED = re.compile(r"(?!0{1,3}\D)[0-9]{1,3}([.,\u066c])[0-9]{3}(?:\1[0-9]{3})*")
_GROUP_SIZE = 3
_LEADING_SEPARATOR = re.compile(rf"(?<!\w)([{_DECIMAL_MARKS}])(?=\d)")
_LINE_BREAK = re.compile(r"[\v\f\x1c-\x1e\x85\u2028\u2029]")
_MINUS = frozenset("-\u2212\uff0d\ufe63")
_NUMBER_FORMS = str.maketrans("\uff0e\uff0c\u2212\uff0d\ufe63\uff0b\ufe62", ".,---++")
_NUMBER_SEPARATOR = re.compile(r"(?<=\d)[^\S\r\n]*([^\s\d]+)[^\S\r\n]*(?=\d)")
_SCALE = frozenset("%‰‱٪\uff05﹪°℃℉")
# `_separator` would miss these by category. Without the apostrophe, 1000 can't match a
# number printed with one after the 1.
_SEPARATORS = frozenset("\u2044\u2215\u2236\u2019")
_SIGNS = frozenset("+\u2212±∓﹢\uff0b")
_WORD = re.compile(r"\S+")

# A copy or quote accounts for the characters it holds. An explicit value or a
# record's citation accounts only for what matches it, so citing a row cannot hide
# a missing cell.
type _Basis = Literal["copy", "quote", "value", "record"]
type _Layout = dict[tuple[int, bool, str], range]
type _Marks = Mapping[int, Sequence[tuple[range, str]]]
type ValueSource = CoverageSupport | _Mark | _Number | PartialCharacter | _Words
type _Scalar = bool | float | int | str
type _Span = tuple[int, ...]
type _Spans = Mapping[str, Sequence[_Span]]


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
    """A mark claimed by one scalar before all its citations are known.

    Marks stay apart from text. Otherwise one boolean could cover a cell's words, or
    two marks could share one value.
    """

    basis: _Basis
    place: str
    span: range


@dataclass(frozen=True)
class _Number:
    """One amount and the part of it this citation can account for.

    Amounts stay apart from words. Otherwise 12.5 or 125 could cover a printed 1.25,
    and a printed 2.500 could count as both 2.5 and 2500.
    """

    basis: _Basis
    fragment: range
    place: str
    # Prefer exact spelling, then equal magnitude, then matching marks.
    priority: tuple[bool, bool, bool]
    span: _Span


@dataclass(frozen=True)
class _Range:
    """One run of printed text or one distinct mark."""

    component: Component
    end: int
    start: int


@dataclass(frozen=True)
class _Reading:
    """The words and numbers of one value or printed text, each found only once."""

    value: _Scalar

    @cached_property
    def amounts(self) -> _Marks:
        """Give the numeric marks that decide whether two amounts are equal."""

        return _number_marks(self.text, amounts=True)

    @cached_property
    def marks(self) -> _Marks:
        """Give the numeric marks and separators by the digit they belong to."""

        return _number_marks(self.text)

    @cached_property
    def numerals(self) -> Sequence[tuple[range, range]]:
        """Give each amount's digits and exponent."""

        return tuple(_numerals(self.text))

    @cached_property
    def text(self) -> str:
        """Give a string as it is, and any other value as JSON spells it."""

        return _scalar_text(self.value)

    @cached_property
    def words(self) -> _Spans:
        """Give every position of each word."""

        return _words(self.text)


@dataclass(frozen=True)
class _Unclaimed:
    """A record's values that its answer attributes to no place."""

    cell: str | None
    sources: Sequence[Place]
    # The field states and marks that attributed values of this record use.
    taken: frozenset[tuple[str, str]]
    values: Mapping[str, _Reading]


@dataclass(frozen=True)
class _Words:
    """Matching words in one citation, with their original printed positions.

    Only whole words match, each at its own position. Otherwise a value of 100 could
    cover both numbers in "10 100".
    """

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
    """The sources an answer gives for its values, by the value's original pointer."""

    failures: list[tuple[Literal["shape", "places"], str, Reason]] = field(
        default_factory=list
    )
    values: dict[str, list[ValueSource]] = field(default_factory=dict)
    _records: dict[str, _Unclaimed] = field(default_factory=dict)

    def with_inferred(
        self, verbatim: Mapping[str, set[str]]
    ) -> dict[str, Sequence[ValueSource]]:
        """Add the sources each record's own citations give its other values.

        Parameters
        ----------
        verbatim
            The printed places each record's copies and quotes use, by the record's
            pointer.

        Returns
        -------
        dict[str, Sequence[ValueSource]]
            Each value's sources by its original pointer, until the merge knows its
            final one.
        """

        found: dict[str, Sequence[ValueSource]] = dict(self.values)
        for at, record in self._records.items():
            for key, support in _record(record, verbatim=verbatim.get(at, set())):
                found[at + key] = support
        return found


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
        # Without this pair, the minus in -$5 would belong to no digit.
        if (_sign(symbol) and unicodedata.category(char) == "Sc") or (
            unicodedata.category(symbol) == "Sc" and _sign(char)
        ):
            symbol = " "
        elif not char.isspace() or char in "\r\n":
            break
        index += step
    return None


def _amount_symbol(char: str) -> bool:
    """Reserve standalone signs, separators and units for numeric evidence."""

    return (
        _sign(char)
        or char in _SCALE
        or char in _DECIMAL_MARKS
        or char == "\u066c"
        or unicodedata.category(char) == "Sc"
    )


def _attribute(  # noqa: PLR0913 - record and source locations for this entry
    raw: JsonValue,
    *,
    at: str,
    cell: str | None,
    claimed: set[str],
    direct: Mapping[str, _Reading],
    path: str,
    places: Mapping[str, Place],
    result: Contributions,
) -> None:
    """Reject malformed, indirect or invisible attributions on reads and retries."""

    if isinstance(raw, dict) and isinstance(pointer := raw.get("pointer"), str):
        # Claim the pointer even if the entry is rejected. Otherwise the record's
        # citations would support a value whose own source is wrong.
        claimed.add(pointer)
    try:
        entry = _Attribution.model_validate(raw)
    except ValidationError:
        result.failures.append(
            (
                "shape",
                path,
                Reason(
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
                Reason(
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
                Reason(
                    condition="attribution_source",
                    message="cite a visible leaf with a matching fragment, state or "
                    "picture link",
                ),
            )
        )
        return
    saved = result.values.setdefault(at + entry.pointer, [])
    saved.extend(part for part in support if part not in saved)


def _between_amounts(text: str, *, index: int) -> bool:
    """Identify punctuation between numbers, including signs and leading fractions."""

    for step in (-1, 1):
        i = index
        while 0 <= i < len(text):
            char = text[i]
            if char.isdecimal():
                break
            if char.isspace():
                if char in "\r\n" or _LINE_BREAK.match(char):
                    return False
            elif not (
                _amount_symbol(char)
                or _separator(char)
                or unicodedata.category(char) == "Sm"
            ):
                return False
            i += step
        else:
            return False
    return True


def _boolean(place: Place, *, basis: _Basis, value: bool) -> Sequence[ValueSource]:
    """Accept a matching field state or one unambiguous mark."""

    if _checked(place) is value:
        return [_support(place, basis=basis, component="checked")]
    parts = place.once(_components)
    # A recorded state decides. Otherwise false could claim the mark of a ticked box.
    if len(parts) == 1 and parts[0].component == "mark" and _checked(place) is None:
        return _mark(basis=basis, part=parts[0], place=place, value=value)
    return []


def _checked(place: Place) -> bool | None:
    """Return the recorded state, including an unchecked field."""

    return place.unit.field.checked if place.unit and place.unit.field else None


def _claimed_marks(
    marks: Mapping[str, Sequence[_Mark]],
    *,
    places: Mapping[str, Place],
    proven: Mapping[str, _Evidence],
    value: _Reading,
) -> Iterator[CoverageSupport]:
    """Reserve numeric symbols before assigning individual marks."""

    text = value.text
    characters = frozenset(unicodedata.normalize("NFD", text))
    numeric = _numeric_positions(value.marks)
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


def _components(place: Place) -> Sequence[_Range]:
    """Separate the text components without duplicating row or table content."""

    return tuple(
        found
        for part, offset in place.offsets()
        if part.leaf == place.id
        for found in _parts(
            component=part.component, offset=offset, text=part.text.text
        )
    )


def _credited(
    place: Place, *, direct: set[int], inferred: set[int]
) -> Iterator[CoverageSupport]:
    """Prefer the specific attribution where a record gives the same evidence."""

    yield from _printed(place, basis="value", offsets=direct)
    yield from _printed(place, basis="record", offsets=inferred - direct)


def _decimal_point(text: str, *, scientific: bool) -> int | None:
    """Locate a proven decimal mark, or return the end for an integer.

    A single separator before three digits can indicate grouping. Treat
    it as grouping whenever the integer fits, even for a fraction of zeros.
    """

    if text.isdecimal() or (not scientific and _GROUPED.fullmatch(text)):
        return len(text)
    fraction = _FRACTION.search(text)
    if fraction is None:
        return None
    whole = text[: fraction.start()]
    if not whole or whole.isdecimal():
        return fraction.start()
    grouping = _GROUPED.fullmatch(whole)
    if scientific or grouping is None or grouping[1] == fraction[1]:
        return None
    return fraction.start()


def _direct(
    record: Mapping[str, JsonValue],
    *,
    at: str,
    bad_forms: frozenset[str],
    cite: str,
    name: str,
) -> dict[str, _Reading]:
    """Find payloads for both explicit attribution and record inference."""

    def scalars(child: JsonValue, *, pointer: str) -> Iterator[tuple[str, _Reading]]:
        """Include scalar array elements at their canonical indices."""

        if at + pointer in bad_forms or (isinstance(child, str) and not child.strip()):
            return
        if isinstance(child, list):
            for index, item in enumerate(child):
                yield from scalars(item, pointer=f"{pointer}/{index}")
        elif isinstance(child, bool | int | float | str):
            yield pointer, _Reading(child)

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


def _explicit(
    entry: _Attribution,
    *,
    cell: str | None,
    places: Mapping[str, Place],
    value: _Reading,
) -> Sequence[ValueSource]:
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
            not isinstance(value.value, bool) or entry.checked is value.value
        )
        return [_support(place, basis="value", component="checked")] if matches else []
    if entry.text is not None and entry.occurrence is not None:
        return _fragment(entry, place=place, value=value)
    if place.unit and place.unit.figure:
        return _picture(place, basis="value", cell=cell)
    return _scalar(place, basis="value", value=value)


def _fragment(
    entry: _Attribution, *, place: Place, value: _Reading
) -> Sequence[ValueSource]:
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
    boolean = isinstance(value.value, bool)
    numeric = _number_fragment(place, start=start, text=text, value=value)
    if numeric is not None:
        return numeric
    for part in place.once(_components):
        if part.component == "mark":
            if (start, end) == (part.start, part.end):
                return _mark(place, basis="value", part=part, value=value.value)
        elif part.start <= start and end <= part.end and not boolean:
            break
    else:
        if boolean or not _marked_fragment(place, end=end, start=start):
            return []
    return _scalar(place, basis="value", span=(start, end), value=value)


def _fragment_words(
    printed: _Reading, *, given: _Spans, span: tuple[int, int]
) -> _Spans:
    """Find a fragment's words, and the whole words of the value that it cuts.

    Two fragments of 1010 can refer to one complete 1010. Keep that word's
    identity for both fragments so an unrelated 10 beside it stays separate.
    """

    cited = _words(printed.text[slice(*span)], offset=span[0])
    pieces = {found[0] for word in cited.keys() - given.keys() for found in cited[word]}
    if pieces:
        for word in printed.words.keys() & given.keys():
            whole = [w for w in printed.words[word] if not pieces.isdisjoint(w)]
            if whole:
                cited[word] = list(dict.fromkeys([*cited.get(word, ()), *whole]))
    return cited


def _mark(
    place: Place, *, basis: _Basis, part: _Range, value: _Scalar
) -> Sequence[ValueSource]:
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
    yield from _credited(place, direct=covered & direct, inferred=covered)


def _marked_fragment(place: Place, *, end: int, start: int) -> bool:
    """Allow a number and its symbols together inside one printed field."""

    if not any(
        offset <= start and end <= offset + len(part.text.text)
        for part, offset in place.offsets()
    ):
        return False
    # A fragment can stop after a sign whose digit is in the next piece.
    numeric = _numeric_positions(place.once(_read).marks)
    if not numeric:
        return (start, end) == (0, len(place.text)) and all(
            part.component == "mark" for part in place.once(_components)
        )
    return all(
        part.start in numeric and part.end == part.start + 1
        for part in place.once(_components)
        if part.component == "mark" and start < part.end and part.start < end
    )


def _matching_words(cited: _Spans, *, printed: _Reading, value: _Reading) -> _Spans:
    """Use the symbols to distinguish repeated digits such as 1.25 and 12.5."""

    given = value.words
    matches: dict[str, list[_Span]] = {}
    ambiguous = []
    for word in cited.keys() & given.keys():
        if len(cited[word]) <= len(given[word]):
            matches[word] = list(cited[word])
        elif any(char.isdecimal() for char in word):
            ambiguous.append(word)
    if not ambiguous:
        return matches

    for word in ambiguous:
        available = Counter(
            frozenset(_word_marks(span, marks=value.marks)) for span in given[word]
        )
        layouts = {
            span: frozenset(_word_marks(span, marks=printed.marks))
            for span in cited[word]
        }
        # Prefer the supplied spelling over an equivalent representation.
        # The signs and separators must agree as well as the digits.
        if word == value.text.removeprefix("-"):
            exact = {
                span: layout
                for span, layout in layouts.items()
                if layout in available
                and "".join(printed.text[i] for i in span) == word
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
        # Punctuation between words isn't a gap, unless it is part of a number.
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


def _number_claim(
    place: Place, *, basis: _Basis, fragment: tuple[int, int] | None, spelling: str
) -> list[_Number]:
    """Find the strongest complete occurrence before limiting its positions."""

    printed = place.once(_read)
    text = printed.text
    bounds = range(*fragment) if fragment is not None else range(len(text))
    best: _Number | None = None
    literal = (
        fragment is not None
        and spelling.isdecimal()
        and _number_form(text[bounds.start : bounds.stop]) == spelling
    )
    repeated = False
    for body, exponent in printed.numerals:
        match = _number_match(
            body=body,
            exponent=exponent,
            marks=printed.amounts,
            spelling=spelling,
            text=text,
        )
        if match is None:
            # A literal cut of 1010 can represent 10. Never reparse a
            # fraction or an exponent as an independent amount.
            if not (
                literal
                and bounds.start in body
                and not exponent
                and text[body.start : body.stop].isdecimal()
            ):
                continue
            match = (False, False, False), tuple(bounds)
        priority, positions = match
        if not any(i in bounds for i in positions):
            continue
        if best is None or priority > best.priority:
            best = _Number(
                basis=basis,
                fragment=bounds,
                place=place.id,
                priority=priority,
                span=positions,
            )
            repeated = False
        elif priority == best.priority:
            # Either of two equal matches could be the source, so credit neither.
            repeated = True

    return [best] if best is not None and not repeated else []


def _number_form(text: str) -> str:
    """Compare decimal digits by value without changing source offsets."""

    return "".join(
        str(unicodedata.decimal(c)) if c.isdecimal() else c
        for c in text.translate(_NUMBER_FORMS)
    )


def _number_fragment(
    place: Place, *, start: int, text: str, value: _Reading
) -> Sequence[ValueSource] | None:
    """Check a numeric symbol against its amount, whether attached or spaced.

    Return None for ordinary fragments. An empty list rejects a claim when
    the value cannot account for the cited symbol on that number.
    """

    if len(text) != 1 or text.isalnum() or text == value.value:
        return None
    printed = place.once(_read)
    marks = printed.marks
    anchor = next(
        (i for i, group in marks.items() if any(start in span for span, _ in group)),
        None,
    )
    number = type(value.value) in (int, float)
    if anchor is None:
        if number and (
            _amount_symbol(text) or _between_amounts(index=start, text=printed.text)
        ):
            return []
        return None

    if number:
        return _number_claim(
            basis="value", fragment=(start, start + 1), place=place, spelling=value.text
        )
    matches: dict[str, list[_Span]] = {}
    for word in value.words.keys() & printed.words.keys():
        positions = _word_positions(
            given=value.words[word],
            printed=marks,
            spans={span for span in printed.words[word] if anchor in span},
            supplied=value.marks,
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


def _number_marks(text: str, *, amounts: bool = False) -> _Marks:
    """Anchor each printed numeric symbol to its neighboring digit.

    A symbol the value lacks stays uncovered, so 100 cannot cover the minus of a
    printed -100, nor 75 the percent sign of 75%.

    A sign precedes a digit. A separator or scale symbol follows one.
    Numeric comparisons handle decimal and grouping marks in the numeral.
    """

    marks: dict[int, list[tuple[range, str]]] = {}
    separators = set() if amounts else _separator_marks(marks=marks, text=text)
    for index, char in enumerate(text):
        currency = unicodedata.category(char) == "Sc"
        if index in separators or not (currency or _sign(char) or char in _SCALE):
            continue
        left = _adjacent_digit(text, index=index, step=-1)
        right = _adjacent_digit(text, index=index, step=1)
        # A range dash cannot distinguish two equal amounts. Keep a
        # dash attached only to the right as a possible sign.
        if (
            amounts
            and left is not None
            and right is not None
            and unicodedata.category(char) == "Pd"
            and char not in _MINUS
            and (left == index - 1 or text[index + 1].isspace())
        ):
            continue
        anchor = (
            left if right is None or (char in _SCALE and left is not None) else right
        )
        if anchor is not None:
            marks.setdefault(anchor, []).append((range(index, index + 1), char))
    return marks


def _number_match(
    *, body: range, exponent: range, marks: _Marks, spelling: str, text: str
) -> tuple[tuple[bool, bool, bool], _Span] | None:
    """Compare one whole magnitude, then account for its leading sign."""

    magnitude = spelling.removeprefix("-")
    positions = tuple(i for i in body if not text[i].isspace())
    raw = "".join(text[i] for i in positions)
    token = _number_form(raw)
    digits = tuple(i for i in positions if text[i].isdecimal())
    suffix = text[exponent.start : exponent.stop]
    point = _decimal_point(scientific=bool(exponent), text=token)
    equivalent = point is not None and _same_magnitude(
        exponent=suffix, point=point, spelling=magnitude, token=token
    )
    if equivalent:
        include = positions[point] if point is not None and point < len(token) else None
        supported = tuple(i for i in positions if text[i].isdecimal() or i == include)
        supported += tuple(exponent)
    else:
        # A misplaced or missing separator can still leave all digits intact.
        # An exponent never supplies digits for a different coefficient.
        if exponent or token.isdecimal() or "e" in magnitude:
            return None
        if "".join(c for c in token if c.isdecimal()) != magnitude.replace(".", ""):
            return None
        supported = digits

    leading, same_marks = _number_sign(
        first=digits[0],
        last=exponent.stop - 1,
        marks=marks,
        negative=spelling.startswith("-"),
    )
    exact = equivalent and same_marks and raw + suffix == magnitude
    return (exact, equivalent, same_marks), leading + supported


def _number_separators(
    text: str, *, adjacent_dashes: bool = False
) -> Iterator[re.Match[str]]:
    """Keep punctuation between digits without interpreting the quantity.

    Word comparison ignores punctuation. Preserve the entire separator
    here so that 1·25 and 125, or 1..2 and 1.2, stay distinguishable.
    """

    for match in _NUMBER_SEPARATOR.finditer(text):
        # Leave a sign on the following amount, including a leading decimal.
        if _sign(match[1][0]) and (
            len(match[1]) == 1
            or _LEADING_SEPARATOR.match(pos=match.start(1) + 1, string=text)
        ):
            # A value of 23 can cover the digits in 2-3 and leave the dash.
            if adjacent_dashes and len(match[0]) == 1 and _separator(match[0]):
                yield match
            continue
        if _separator(match[1]):
            yield match


def _number_sign(
    *, first: int, last: int, marks: _Marks, negative: bool
) -> tuple[_Span, bool]:
    """Keep an actual minus and distinguish amounts with other attached marks."""

    leading: _Span = ()
    extra = False
    for digit in {first, last}:
        for span, symbol in marks.get(digit, ()):
            if span.stop <= first and symbol in _MINUS and negative:
                leading = (span.start,)
            elif span.stop <= first or span.start > last:
                extra = True
    return leading, not extra and bool(leading) == negative


def _number_support(
    place: Place, *, claims: Sequence[_Number]
) -> Iterator[CoverageSupport]:
    """Join cuts of one amount and intersect competing occurrences."""

    priority = max(claim.priority for claim in claims)
    best = [claim for claim in claims if claim.priority == priority]
    common = common_positions({claim.span for claim in best}, count=1)
    direct: set[int] = set()
    inferred: set[int] = set()
    for claim in best:
        offsets = direct if claim.basis == "value" else inferred
        offsets.update(i for i in common if i in claim.fragment)
    yield from _credited(place, direct=direct, inferred=inferred)


def _number_tokens(
    text: str, *, separators: dict[int, re.Match[str]]
) -> Iterator[tuple[range, range]]:
    """Keep decimal and grouping marks and a contiguous exponent with their digits."""

    digits = _DIGITS.finditer(text)
    end = 0
    for first in digits:
        # These digits belong to the exponent before them and are not an amount.
        if first.start() < end:
            continue
        start, stop = first.span()
        fraction = bool(start and _LEADING_SEPARATOR.match(pos=start - 1, string=text))
        if fraction:
            start -= 1
        can_group = len(first[0]) <= _GROUP_SIZE and any(
            map(unicodedata.decimal, first[0])
        )
        grouping = None
        while separator := separators.get(stop):
            # After a fraction, a spaced leading point starts a new
            # amount in "3.0 .50". A group can still precede a decimal.
            if fraction and _LEADING_SEPARATOR.match(
                pos=separator.start(1), string=text
            ):
                break
            group = next(digits)
            stop = group.end()
            # In "1,250.000 .50", the point ends the grouped integer
            # even though three digits follow it.
            mark = separator[1].translate(_NUMBER_FORMS)
            grouping = grouping or mark
            can_group = (
                can_group
                and mark == grouping
                and mark in (".", ",", "\u066c")
                and len(group[0]) == _GROUP_SIZE
            )
            fraction = not can_group and len(mark) == 1 and mark in _DECIMAL_MARKS
        exponent = _EXPONENT.match(pos=stop, string=text)
        end = exponent.end() if exponent else stop
        yield range(start, stop), range(stop, end)


def _numerals(text: str) -> Iterator[tuple[range, range]]:
    """Compare individual amounts and retain digit evidence across punctuation.

    In 2-3, either endpoint can stand alone. A claim of 23 can still
    account for both digits, leaving the dash uncovered.
    """

    separators = {}
    joins = set()
    for match in _number_separators(adjacent_dashes=True, text=text):
        # Numbers on separate lines are separate amounts.
        if _LINE_BREAK.search(match[0]):
            continue
        if all(char in _DECIMAL_MARKS + "\u066c" for char in match[1]):
            separators[match.start()] = match
        else:
            joins.add(match.start())

    start = None
    for body, exponent in _number_tokens(separators=separators, text=text):
        yield body, exponent
        if body.stop in joins:
            if start is None:
                start = body.start
        elif start is not None:
            if not exponent:
                yield range(start, body.stop), exponent
            start = None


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
    for part in place.once(_components):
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
    origins: Sequence[ValueSource], *, portions: Portions, value: str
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
        targets = tuple(
            character_origins(value, form=whitespace_free_form(value), start=0)
        )
        for key, indices in portions:
            evidence = proven.setdefault(key, _Evidence())
            for index in indices:
                evidence.used.update(targets[index])
    return proven


def _read(place: Place) -> _Reading:
    """Prepare a place's printed text for the values compared with it."""

    return _Reading(place.text)


def _record(
    record: _Unclaimed, *, verbatim: set[str]
) -> Iterator[tuple[str, Sequence[ValueSource]]]:
    """Pair only unambiguous direct payloads within this original record."""

    direct, sources = record.values, record.sources
    assigned = {*record.taken, *((place, "mark") for place in verbatim)}
    figures = [
        (part, part.unit.figure.description.text)
        for part in sources
        if part.unit and part.unit.figure
    ]
    booleans = [key for key, item in direct.items() if isinstance(item.value, bool)]
    pending = None
    for key, item in direct.items():
        value = item.value
        # A description isn't printed text. Its picture is credited below.
        if any(value == description for _, description in figures):
            continue
        # Two booleans could each claim the same printed box.
        if isinstance(value, bool) and len(booleans) != 1:
            continue
        choices = [
            hit
            for place in sources
            if not place.leaves and (hit := _scalar(place, basis="record", value=item))
        ]
        if len(choices) != 1:
            continue
        if isinstance(value, bool):
            pending = key, choices[0]
        else:
            assigned.update(_state_sources(choices[0]))
            yield key, choices[0]

    # A literal match takes precedence regardless of property order.
    if pending is not None and assigned.isdisjoint(_state_sources(pending[1])):
        yield pending
    if len(figures) == 1:
        picture, description = figures[0]
        matches = [
            key
            for key, item in direct.items()
            if item.value == description and description.strip()
        ]
        if len(matches) == 1:
            yield matches[0], _picture(picture, basis="record", cell=record.cell)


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


def _same_magnitude(*, exponent: str, point: int, spelling: str, token: str) -> bool:
    """Compare exact coefficients and powers of ten without expanding exponents."""

    whole = "".join(c for c in token[:point] if c.isdecimal())
    fraction = "." + token[point + 1 :] if point < len(token) else ""
    try:
        return Decimal(whole + fraction + _number_form(exponent)) == Decimal(spelling)
    except InvalidOperation:
        # A printed exponent can exceed the decimal reader's limits.
        return False


def _scalar(
    place: Place, *, basis: _Basis, value: _Reading, span: tuple[int, int] | None = None
) -> Sequence[ValueSource]:
    """Compare a nonverbatim scalar only within the specific source leaf."""

    if isinstance(value.value, bool):
        return _boolean(basis=basis, place=place, value=value.value)
    text = value.text
    if not isinstance(value.value, str):
        return _number_claim(basis=basis, fragment=span, place=place, spelling=text)

    parts = place.once(_components)
    source = place.once(_read)
    printed = source.text
    left, right = span or (0, len(printed))
    # A mark alongside words needs a specific fragment.
    if printed == text and parts and all(part.component == "mark" for part in parts):
        return [
            _Mark(basis=basis, place=place.id, span=range(part.start, part.end))
            for part in parts
            if left <= part.start and part.end <= right
        ]
    if len(parts) == 1 and parts[0].component == "mark" and text in printed:
        return _mark(place, basis=basis, part=parts[0], value=text)

    # Check each citation locally. Other windows can still contribute matches
    # for the same word when their values merge.
    cited = (
        source.words
        if span is None
        else _fragment_words(source, given=value.words, span=span)
    )
    matches = _matching_words(cited, printed=source, value=value)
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


def _separator_marks(
    text: str, *, marks: dict[int, list[tuple[range, str]]]
) -> set[int]:
    """Anchor punctuation to its digit for text comparisons and gap reporting."""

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
    return separators


def _sign(char: str) -> bool:
    """Preserve the printed dash beside a digit, including a range dash."""

    return char in _SIGNS or unicodedata.category(char) == "Pd"


def _state_sources(origins: Iterable[ValueSource]) -> set[tuple[str, str]]:
    """Distinguish a field's checked state from a mark in its printed text."""

    states = set()
    for part in origins:
        if isinstance(part, _Mark):
            states.add((part.place, "mark"))
        elif isinstance(part, CoverageSupport) and part.component == "checked":
            states.add((part.place, "checked"))
    return states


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
        # Ignore a separator after the last digit. Otherwise "1" would be credited to
        # the second 1 in "1, 1".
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
    value: _Reading,
) -> Iterator[CoverageSupport]:
    """Share each word's occurrences across all claims on this leaf."""

    printed = place.once(_read)
    matches = _word_claims(claims, evidence=evidence, printed=printed.text)
    common: dict[_Span, set[int]] = {}
    used = set(evidence.used)
    credited = set(evidence.positions) if used else set()
    # A spaced separator permits both a complete amount and separate
    # words. Choose the complete match first and use its digits only once.
    for word in sorted(matches, key=len, reverse=True):
        available = [
            span for span in value.words.get(word, ()) if used.isdisjoint(span)
        ]
        pending = {span for span in matches[word] if not credited.issuperset(span)}
        positions = _word_positions(
            pending, given=available, printed=printed.marks, supplied=value.marks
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
        marks=printed.marks,
        printed=printed.text,
        value=value.text,
    )
    yield from _credited(
        place, direct=direct - uncertain, inferred=inferred - uncertain
    )


def _word_spans(text: str, *, offset: int) -> dict[str, list[_Span]]:
    """Keep the original offsets of letters, marks and numbers in each word."""

    words: dict[str, list[_Span]] = {}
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


def _words(text: str, *, offset: int = 0) -> dict[str, list[_Span]]:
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
    records: Mapping[str, Mapping[str, JsonValue]],
    *,
    bad_forms: frozenset[str],
    cite: str,
    name: str,
    places: Mapping[str, Place],
) -> Contributions:
    """Validate optional attributions and keep record evidence local to each answer."""

    result = Contributions()
    parents: dict[str, str | None] = {}
    for at, record in records.items():
        direct = _direct(record, at=at, bad_forms=bad_forms, cite=cite, name=name)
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
                    Reason(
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
        result._records[at] = _Unclaimed(
            cell=cell,
            sources=sources,
            taken=frozenset(
                _state_sources(
                    part
                    for key in direct.keys() & claimed
                    for part in result.values.get(at + key, ())
                )
            ),
            values={key: v for key, v in direct.items() if key not in claimed},
        )
    return result


def final_support(
    origins: Sequence[ValueSource],
    *,
    places: Mapping[str, Place],
    portions: Portions,
    value: JsonValue,
) -> Iterator[CoverageSupport | PartialCharacter]:
    """Reconcile numbers, words and marks once per surviving scalar and place."""

    claims: dict[str, list[_Words]] = {}
    marks: dict[str, list[_Mark]] = {}
    numbers: dict[str, list[_Number]] = {}
    for part in origins:
        if isinstance(part, _Words):
            claims.setdefault(part.place, []).append(part)
        elif isinstance(part, _Number):
            numbers.setdefault(part.place, []).append(part)
        elif isinstance(part, _Mark):
            marks.setdefault(part.place, []).append(part)
        else:
            yield part
    for key, amounts in numbers.items():
        yield from _number_support(claims=amounts, place=places[key])
    if not claims and not marks:
        return
    final = _Reading(_scalar_text(value))
    proven = _proven_ranges(origins, portions=portions, value=final.text)
    if marks:
        yield from _claimed_marks(
            marks=marks, places=places, proven=proven, value=final
        )

    for key, words in claims.items():
        yield from _word_support(
            places[key],
            claims=words,
            evidence=proven.get(key, _Evidence()),
            value=final,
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
    partials: Sequence[tuple[str, PartialCharacter]], *, places: Mapping[str, Place]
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
    printed = place.once(_read)
    text = printed.text
    marks = _numeric_positions(printed.marks)
    for part in place.once(_components):
        for start, end in _missing(part, covered=covered, marks=marks, text=text):
            yield CoverageComponent(
                component=part.component,
                end=end,
                pages=pages,
                place=place.id,
                start=start,
            )
    kinds = {item.component for item in support}
    # An unchecked box is content too, and a value of false can account for it.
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
