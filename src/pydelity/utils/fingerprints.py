"""Fingerprints of a step's inputs, used to decide whether an output can be reused."""

# Standard Library
import hashlib
import json
import sys

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING, Annotated, Any, Literal, Self

# Third Party Library
from pydantic import BaseModel, ConfigDict, Field, JsonValue, PositiveInt, TypeAdapter
from pydantic_core import to_jsonable_python

if TYPE_CHECKING:
    # Third Party Library
    from pydantic_ai.models import ModelRequestParameters
    from pydantic_ai.settings import ModelSettings

_JSON = TypeAdapter(JsonValue)

# These settings affect how the SDK delivers a request.
_TRANSPORT_SETTINGS = frozenset(
    {"first_event_timeout", "max_retries", "request_timeout", "timeout"}
)


type _Digest = Annotated[str, Field(pattern=r"^sha256:[0-9a-f]{64}$")]


# Check the magnitude before expanding an integral decimal or exponent.
JSON_DECIMAL_LIMIT = Decimal.from_float(sys.float_info.max)


class _Record(BaseModel):
    """Reject unknown fields and type conversions in the request index."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class _ImagePart(_Record):
    """Describe one rendered view without retaining its pixels."""

    height_px: PositiveInt
    kind: Literal["visible", "supplement", "sheet"]
    sha256: _Digest
    width_px: PositiveInt


class _TextPart(_Record):
    """Keep the position and digest of a rendered section."""

    kind: Literal["guide", "differences", "legend"]
    sha256: _Digest


class _PageMessage(str):
    """Carry the section digests beside the actual user message until dispatch."""

    parts: tuple[_TextPart, ...]
    sha256: str

    def __new__(cls, text: str, *, parts: tuple[_TextPart, ...], sha256: str) -> Self:
        """Keep the text sent to the adapter separate from the saved evidence."""

        message = super().__new__(cls, text)
        message.parts = parts
        message.sha256 = sha256
        return message

    def _with_label(self, label: str) -> Self:
        """Include the visible target label when a supplement follows."""

        return type(self)(
            self + label, parts=self.parts, sha256=fingerprint([self.sha256, label])
        )


class _Evidence(_Record):
    """Keep only the parts that a saved typed answer cannot reproduce."""

    number: PositiveInt | None = Field(default=None, exclude_if=lambda n: n is None)
    parts: list[_ImagePart | _TextPart]
    pdf_sha256: Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")] | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    streamed: bool
    total: PositiveInt | None = Field(default=None, exclude_if=lambda n: n is None)
    transport: Literal["request", "upload"] | None = Field(
        default=None, exclude_if=lambda value: value is None
    )


class _Target(_Record):
    """Identify the unit and inclusive page bounds of one outcome."""

    first_page_index: int | None
    last_page_index: int | None
    name: str | None


class _Review(_Record):
    """Bind one invocation to its own proposal and result."""

    agent: str
    compatibility: _Digest
    evidence: _Evidence
    fingerprint: _Digest
    prompt_sha256: _Digest
    proposal_sha256: _Digest | None
    target: _Target


class _Producer(_Review):
    """Require an explicit final decision even when no strict failures remain."""

    exhausted_strict: list[_Digest]


@dataclass(frozen=True)
class _RequestInputs:
    """Bind one initial model request to its source, role and intended result."""

    agent: str
    bounds: tuple[int, int] | None
    check_retries: int
    model: str
    page_index: int | None
    pdf_sha256: str
    recover_obscured: bool | None
    step: str
    target: str | None

    @property
    def _chain(self) -> bool:
        """Identify a joiner or its reviewer, including individual windows."""

        return (
            self.step == "assembly"
            and self.page_index is not None
            and self.target is not None
            and self.agent in ("joiner", "verifier")
        )

    @property
    def _decision(self) -> bool:
        """Identify an arbiter or its reviewer by the break's earlier page."""

        return (
            self.step == "assembly"
            and self.page_index is not None
            and self.target is None
            and self.agent in ("arbiter", "verifier")
        )

    @property
    def _outline(self) -> bool:
        """Identify the outliner or its review, including either text fallback."""

        return (
            self.step == "assembly"
            and self.page_index is None
            and self.target is None
            and self.agent in ("outliner", "verifier")
        )

    def _fingerprint(
        self,
        *,
        parameters: "ModelRequestParameters",
        parts: Sequence[str],
        settings: "ModelSettings | None",
        streamed: bool,
    ) -> str:
        """Hash the prepared instructions, ordered messages and effective output."""

        output = parameters.output_object
        if (
            output is None
            or parameters.function_tools
            or parameters.output_tools
            or parameters.native_tools
        ):
            raise ValueError("Expected one structured answer without tools.")
        instructions = [
            (part.content, part.dynamic, part.on_change)
            for part in parameters.instruction_parts or ()
        ]
        generation = {
            key: value
            for key, value in (settings or {}).items()
            if key not in _TRANSPORT_SETTINGS
        }
        return fingerprint(
            {
                "agent": self.agent,
                "bounds": self.bounds,
                "cache": parameters.cache,
                "check_retries": self.check_retries,
                "instructions": instructions,
                "messages": parts,
                "model": self.model,
                "output": {
                    "description": output.description,
                    "mode": parameters.output_mode,
                    "name": output.name,
                    "schema": output.json_schema,
                    "strict": output.strict,
                },
                "page_index": self.page_index,
                "pdf_sha256": self.pdf_sha256,
                "recover_obscured": self.recover_obscured,
                "settings": generation,
                "step": self.step,
                "streamed": streamed,
                "target": self.target,
                "thinking": parameters.thinking,
            }
        )


@dataclass(frozen=True, kw_only=True)
class _Completed:
    """Carry the observed request and its terminal decision to the file writer."""

    attempts: int
    decoder_sha256: str | None
    evidence: _Evidence
    exhausted_strict: list[str] | None
    fingerprint: str
    inputs: _RequestInputs
    outcome: str
    prompt_sha256: str
    proposal_sha256: str | None
    snapshot_sha256: str
    transport_sha256: str | None
    visibility_sha256: str | None


def _batch_target(*, number: int, texts: object, total: int) -> str:
    """Separate concurrent requests with the same printed batch number."""

    return f"batch {number} of {total} {prompt_hash(texts)}"


def canonical_json(value: Any) -> str:  # noqa: ANN401 - any JSON value is accepted
    """Return the canonical JSON text of a value.

    Object names are sorted and no whitespace is added. The written form
    distinguishes integers from floats. Use `comparison_value` first when
    comparing numbers by value.

    Parameters
    ----------
    value
        The value to serialize.

    Returns
    -------
    str
        The canonical JSON text.

    Raises
    ------
    TypeError
        If the value holds something JSON cannot represent.
    ValueError
        If the value holds ``NaN`` or an infinity.

    Examples
    --------
    >>> canonical_json({"b": [1, 2], "a": "é"})
    '{"a":"é","b":[1,2]}'
    """

    return json.dumps(
        value,
        allow_nan=False,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    )


def comparison_value(
    value: JsonValue | Mapping[str, JsonValue],
    *,
    strings: Callable[[str], str] | None = None,
) -> JsonValue:
    """Prepare a JSON value for comparison or use in an identifier.

    Parameters
    ----------
    value
        A JSON value. Object names and the order of array items are preserved.
    strings
        Optional normalization for string values in a record key.

    Returns
    -------
    JsonValue
        A value whose integral floats are integers, including zero. Booleans
        keep their JSON type. The original value keeps its spelling.

    Examples
    --------
    >>> comparison_value({"a": [1.0, True, -0.0, 0.25]})
    {'a': [1, True, 0, 0.25]}
    >>> comparison_value(1e23) == 10**23
    True
    """

    if isinstance(value, Mapping):
        return {
            name: comparison_value(strings=strings, value=child)
            for name, child in value.items()
        }
    if isinstance(value, list):
        return [comparison_value(strings=strings, value=child) for child in value]
    if isinstance(value, float) and value.is_integer():
        # Compare the written JSON number. For example, int(1e23) would
        # keep a binary approximation that differs from the saved 1e+23.
        return int(Decimal(str(value)))
    if isinstance(value, str) and strings is not None:
        return strings(value)
    return value


def fingerprint(value: Any) -> str:  # noqa: ANN401 - any JSON value is accepted
    """Return the ``sha256:`` fingerprint of a value's canonical JSON.

    Parameters
    ----------
    value
        The inputs to fingerprint, as JSON types (see `canonical_json`).

    Returns
    -------
    str
        ``"sha256:"`` followed by the 64-character hex digest of the UTF-8 encoded
        canonical JSON.

    Examples
    --------
    >>> fingerprint({"a": 1}) == fingerprint({"a": 1})
    True
    >>> fingerprint({"a": 1})[:7]
    'sha256:'
    """

    digest = hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def json_decimal(token: str) -> int | float:
    """Read a JSON decimal or exponent without rounding its written value.

    Parameters
    ----------
    token
        A decimal or exponent token from the JSON reader.

    Returns
    -------
    int | float
        An exact integer or a fraction that survives both JSON writers.

    Raises
    ------
    ArithmeticError
        If the token exceeds the decimal reader's limits.
    ValueError
        If the value exceeds the finite range or loses precision.

    Examples
    --------
    >>> json_decimal("9007199254740993.0")
    9007199254740993
    """

    number = Decimal(token)
    if number.is_zero():
        return 0
    if number.copy_abs() > JSON_DECIMAL_LIMIT:
        raise ValueError("a number exceeds the finite range")
    if number == number.to_integral_value():
        return int(number)

    value = float(number)
    if (
        Decimal(canonical_json(value)) != number
        or Decimal(_JSON.dump_json(value).decode("ascii")) != number
    ):
        raise ValueError("a fraction loses precision")
    return value


def prompt_hash(*parts: object) -> str:
    """Hash the serialized messages, ordered evidence and rules for one request."""

    return fingerprint(to_jsonable_python(parts))


def same_json(*, other: JsonValue, value: JsonValue) -> bool:
    """Compare JSON values recursively, keeping strings exact.

    Parameters
    ----------
    other, value
        The two values to compare.

    Returns
    -------
    bool
        Whether the values agree, ignoring object order and number spelling.

    Examples
    --------
    >>> same_json(other={"a": [1.0]}, value={"a": [1]})
    True
    >>> same_json(other=[True], value=[1])
    False
    """

    return canonical_json(comparison_value(value)) == canonical_json(
        comparison_value(other)
    )
