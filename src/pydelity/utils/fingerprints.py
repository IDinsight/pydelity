"""Fingerprints of a step's inputs, used to decide whether an output can be reused."""

# Standard Library
import hashlib
import json
import sys

from collections.abc import Callable, Mapping, Sequence
from dataclasses import InitVar, dataclass, field, replace
from decimal import Decimal
from typing import TYPE_CHECKING, Annotated, Any, Literal, Protocol, Self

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

    @property
    def _sections(self) -> list[str] | None:
        """Name the page sections sent, or None for a PDF or a numbered batch."""

        if (self.number, self.total, self.transport) != (None, None, None):
            return None
        return [part.kind for part in self.parts]

    @property
    def _whole(self) -> bool:
        """Whether the request sent neither page sections nor a numbered batch."""

        return not self.parts and self.number is None and self.total is None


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

    def _repeats(
        self, *, parts: Sequence[_ImagePart | _TextPart] = (), prompt_sha256: str
    ) -> bool:
        """Whether today's prompt and page sections are the ones recorded."""

        return self.prompt_sha256 == prompt_sha256 and self.evidence.parts == list(
            parts
        )


class _Producer(_Review):
    """Require an explicit final decision even when no strict failures remain."""

    exhausted_strict: list[_Digest]


class _RetrySettings(Protocol):
    """The step setting that limits a request's retries."""

    @property
    def check_retries(self) -> int:
        """How many retries failed checks can use."""


class _SavedAnswer[InputsT, ReviewT](Protocol):
    """The fields that every answer file keeps from its producer and reviewer."""

    @property
    def answer(self) -> BaseModel:
        """The answer before review."""

    @property
    def attempts(self) -> int:
        """How many answers the producer gave."""

    @property
    def inputs(self) -> InputsT:
        """What the answer depends on."""

    @property
    def kind(self) -> str:
        """What the answer is about."""

    @property
    def verification(self) -> ReviewT | None:
        """The saved review, if there is one."""


class _SavedInputs(Protocol):
    """The fields of a saved file's inputs that every request depends on."""

    @property
    def model(self) -> str:
        """The model, as ``<provider>:<model-id>``."""

    @property
    def settings(self) -> _RetrySettings:
        """The step's settings."""


class _SavedReview(Protocol):
    """The fields that every saved review keeps from its reviewer."""

    @property
    def attempts(self) -> int:
        """How many verdicts the reviewer gave."""

    @property
    def verdict(self) -> BaseModel:
        """The verdict before any correction was applied."""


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


@dataclass(frozen=True, kw_only=True)
class _DecoderProof:
    """Keep the checks observed on one accepted answer or review.

    The request fingerprint already includes the source, target, model and
    effective output schema. The outcome excludes the decision to apply a
    correction and any checks that can be run again.
    """

    agent: str
    attempts: int
    compatibility: str = field(init=False)
    decoder_sha256: str
    fingerprint: str
    outcome: InitVar[object]
    rejected: bool
    streamed: bool

    def __post_init__(self, outcome: object) -> None:
        """Keep only the digest once the adapter has checked the typed output."""

        object.__setattr__(self, "compatibility", self._digest(outcome))

    def _digest(self, outcome: object) -> str:
        """Bind the output to the request, attempt and rules that accepted it."""

        return prompt_hash(
            self.fingerprint,
            self.agent,
            self.attempts,
            self.streamed,
            self.decoder_sha256,
            self.rejected,
            outcome,
        )

    def _matches(self, *, attempts: int, decoder_sha256: str, outcome: object) -> bool:
        """Require the original attempt, decoding rules and immutable output."""

        return (
            type(attempts) is int
            and self.attempts == attempts
            and self.decoder_sha256 == decoder_sha256
            and self.compatibility == self._digest(outcome)
        )


@dataclass(frozen=True, kw_only=True)
class _Origin:
    """Identify the source and the result that owns these requests."""

    fingerprint: str
    name: str
    pdf_sha256: str
    recover_obscured: bool

    def _request(
        self,
        *,
        agent: str,
        inputs: _SavedInputs,
        page_index: int | None = None,
        step: str,
    ) -> _RequestInputs:
        """Rebuild the request that the spend guard approved, before its label."""

        return _RequestInputs(
            agent=agent,
            bounds=None,
            check_retries=inputs.settings.check_retries,
            model=inputs.model,
            page_index=page_index,
            pdf_sha256=self.pdf_sha256,
            recover_obscured=self.recover_obscured,
            step=step,
            target=None,
        )


@dataclass(frozen=True, kw_only=True)
class _Outcome:
    """One answer, independent judgment or review, as the step that saved it tells it.

    A step lists its outcomes in the order they were requested. The selection
    rule can then check each one against its record without knowing the step.

    Attributes
    ----------
    accepts
        Whether this request could have sent the recorded evidence.
    answer
        What the agent answered, before any correction.
    attempts
        How many answers the agent gave.
    context
        The saved inputs that this outcome depends on besides its own request.
    decoder_sha256
        The rules that read the answer, when the step has rules of its own.
    final
        Whether the outcome is valid only on the last allowed attempt.
    first, last
        The inclusive pages the request was about, or ``None``.
    inputs
        The request, without the label that ``_labeled`` adds.
    key
        The file's key, or ``None`` when the outcome can outlive it.
    name
        The file, or the kind of file when the outcome can move to another.
    proposal
        The digest of the reviewed answer, when this outcome's record needs it.
    review
        Whether the agent reviewed another answer in the same file.
    schema
        The JSON schema of the answer, when the outcome depends on it.
    suffix
        What follows the planned label in the request's target, or ``None`` when
        the target has no label.
    """

    accepts: Callable[[_Evidence, _RequestInputs], bool]
    answer: BaseModel | dict[str, object]
    attempts: int
    context: object
    decoder_sha256: str | None = None
    final: bool = False
    first: int | None = None
    inputs: _RequestInputs
    key: str | None = None
    last: int | None = None
    name: str
    proposal: str | None = None
    review: bool = False
    schema: dict[str, Any] | None = None
    suffix: str | None = None

    def _labeled(self, *, label: str | None, record: _Review | None) -> Self:
        """Add the planned label, or the one its own record can still prove."""

        if self.suffix is None:
            return self
        if label is not None:
            target = label + self.suffix
        else:
            target = None if record is None else record.target.name
        return replace(self, inputs=replace(self.inputs, target=target))

    def _reviewed(
        self, *, answer: BaseModel | dict[str, object], attempts: int
    ) -> Self:
        """Describe the review of this answer, before any correction."""

        return replace(
            self,
            answer=answer,
            attempts=attempts,
            inputs=replace(self.inputs, agent="verifier"),
            proposal=fingerprint(to_jsonable_python(self.answer)),
            review=True,
        )

    def _reviews(self, review: _SavedReview | None) -> list[Self]:
        """Describe the one review saved with this answer, if there is one."""

        if review is None:
            return []
        return [self._reviewed(answer=review.verdict, attempts=review.attempts)]

    @property
    def _target(self) -> _Target:
        """The label and pages that the record must name."""

        return _Target(
            first_page_index=self.first,
            last_page_index=self.last,
            name=self.inputs.target,
        )


def _batch_target(*, number: int, texts: object, total: int) -> str:
    """Separate concurrent requests with the same printed batch number."""

    return f"batch {number} of {total} {prompt_hash(texts)}"


def _outcome_hash(output: object) -> str:
    """Hash an answer as its file holds it.

    A text-only class names the styled class that its file field is declared with.
    That class writes the missing styles as null.
    """

    saved_as = getattr(output, "_saved_as", None)
    if saved_as is None:
        return prompt_hash(output)
    return prompt_hash(TypeAdapter(saved_as).dump_python(output, mode="json"))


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
