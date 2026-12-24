"""Read one complete projection response before validating its answer or verdict."""

# Standard Library
import json
import sys

from dataclasses import dataclass, replace
from decimal import Decimal

# Third Party Library
from pydantic import JsonValue, TypeAdapter
from pydantic_ai import ModelRetry, RunContext
from pydantic_ai._utils import strip_markdown_fences
from pydantic_ai.capabilities import (
    AbstractCapability,
    OutputContext,
    RawOutput,
    WrapOutputValidateHandler,
)
from pydantic_ai.exceptions import ContentFilterError, OutputTokenLimitExceeded
from pydantic_ai.messages import ModelResponse, TextPart, ThinkingPart
from pydantic_ai.models import ModelRequestContext

# Package Library
from pydelity.assembling.schemas import AnswerProblem, AnswerVerdict, _CorrectionProblem
from pydelity.projecting.schemas import WindowAnswer, WindowVerifierVerdict
from pydelity.providers.profiles import parse_model
from pydelity.utils.fingerprints import canonical_json, fingerprint

_CHECKS_SHA256 = fingerprint(
    [
        WindowAnswer.model_json_schema(),
        WindowVerifierVerdict.model_json_schema(),
        "check shape, places, citations and verbatim text on the decoded values",
        "copy one printed text or quote distinct leaf positions in document order",
        "allow omission only of a cited entry's own printed marker",
        "follow only complete readings with their recorded cells and ranges",
        "share retries with format failures and apply only a passing correction",
        "recheck the original answer and correction before reuse and inspection",
    ]
)
_JSON = TypeAdapter(JsonValue)
_MAXIMUM = Decimal.from_float(sys.float_info.max)
_DECODER_SHA256 = fingerprint(
    [
        "completed adapter text in order, with structured output fences removed",
        "unique decoded names in every object",
        "integer tokens within the file reader and writer limits",
        "base ten decimals within the finite range, integral values as integers",
        "same decimal value in canonical JSON, saved JSON and the reloaded value",
        str(_MAXIMUM),
        sys.get_int_max_str_digits(),
    ]
)
_OMITTED = "Invalid structured response."
_OPENAI_DECODER_SHA256 = fingerprint(
    [_DECODER_SHA256, "compare streamed text with finished parts and the full response"]
)
_RETRY = (
    "Give the complete JSON object again. Use each field name only once and "
    "only finite numbers that can be written and read without rounding."
)


class _Members(list[tuple[str, object]]):
    """Preserve every field until the containing object has been checked."""


class _Number(str):
    """Keep number tokens distinct from strings until their location is known."""


@dataclass(frozen=True)
class _RejectedVerdict:
    """Keep the readable findings separate from the discarded correction."""

    problem: _CorrectionProblem
    problems: list[AnswerProblem]


class _UnsafeValue(ValueError):
    """Identify a decoding failure without including the source value."""

    def __init__(self, *, location: str, reason: str) -> None:
        """Use positions alone for locations inside the correction."""

        super().__init__(reason)
        self.location = location


def _checked(value: JsonValue) -> None:
    """Check the answer at the deepest position where it can be saved."""

    # A root conflict can put the entire answer's value in a review issue.
    # Include its enclosing objects and arrays in the JSON reader's depth limit.
    record: JsonValue = {"review": [{"details": {"values": [value]}}]}
    saved = _JSON.dump_json(record, indent=2)
    if canonical_json(_JSON.validate_json(saved)) != canonical_json(record):
        raise ValueError("The saved answer changes when read.")


def _correction(
    raw: object, *, envelope: dict[str, JsonValue]
) -> dict[str, JsonValue] | _RejectedVerdict:
    """Check the verdict before deciding whether it has a usable correction."""

    # A number or string in place of a JSON boolean cannot establish a
    # verdict, even when the proposed correction would pass every check.
    verdict = AnswerVerdict.model_validate(envelope, strict=True)
    if raw is None:
        return envelope
    if verdict.passed:
        raise ValueError("A passing review cannot propose a correction.")

    try:
        value = _value(raw, location="corrected")
        _checked(value)
    except _UnsafeValue as error:
        problem = _CorrectionProblem.model_validate(
            {"location": error.location, "reason": str(error)}
        )
    except (ArithmeticError, RecursionError, ValueError):
        problem = _CorrectionProblem(
            location="corrected",
            reason="the correction cannot be saved and read unchanged",
        )
    else:
        return {**envelope, "corrected": value}

    return _RejectedVerdict(problem=problem, problems=verdict.problems)


def _decode(
    text: str, *, verifier: bool = False
) -> dict[str, JsonValue] | _RejectedVerdict:
    """Check the complete envelope before considering its correction separately."""

    raw = json.loads(
        object_pairs_hook=_Members,
        parse_constant=_Number,
        parse_float=_Number,
        parse_int=_Number,
        s=strip_markdown_fences(text),
    )
    if not isinstance(raw, _Members):
        raise ValueError("Expected a JSON object.")
    fields = _fields(raw, location="response")
    correction = (
        fields.pop("corrected")
        if verifier and fields.get("corrected") is not None
        else None
    )
    value = {key: _value(item, location="response") for key, item in fields.items()}
    _checked(value)
    if verifier:
        return _correction(correction, envelope=value)
    return value


def _fields(pairs: _Members, *, location: str) -> dict[str, object]:
    """Check decoded names before a second occurrence can replace the first."""

    result: dict[str, object] = {}
    for index, (key, value) in enumerate(pairs, start=1):
        if key in result:
            raise _UnsafeValue(
                location=f"{location}, field {index}", reason="a field name is repeated"
            )
        result[key] = value
    return result


def _number(token: str, *, location: str) -> int | float:
    """Keep integral decimals and require a lossless spelling for fractions."""

    if token in {"NaN", "Infinity", "-Infinity"}:
        raise _UnsafeValue(location=location, reason="a number is not finite")
    if not any(mark in token for mark in ".eE"):
        try:
            return int(token)
        except ValueError:
            raise _UnsafeValue(
                location=location, reason="an integer exceeds the supported size"
            ) from None

    number = Decimal(token)
    if number.is_zero():
        return 0
    # Bound the size of the integer before expanding a positive exponent.
    if number.copy_abs() > _MAXIMUM:
        raise _UnsafeValue(
            location=location, reason="a number exceeds the finite range"
        )
    if number == number.to_integral_value():
        return int(number)

    value = float(number)
    if (
        Decimal(canonical_json(value)) != number
        or Decimal(_JSON.dump_json(value).decode("ascii")) != number
    ):
        raise _UnsafeValue(location=location, reason="a fraction loses precision")
    return value


def _value(raw: object, *, location: str) -> JsonValue:
    """Decode in source order, identifying fields and array items by position."""

    if isinstance(raw, _Number):
        return _number(raw, location=location)
    if isinstance(raw, _Members):
        fields = _fields(raw, location=location)
        return {
            key: _value(
                item,
                location="corrected.value"
                if location == "corrected" and key == "value"
                else f"{location}, field {index}",
            )
            for index, (key, item) in enumerate(fields.items(), start=1)
        }
    if isinstance(raw, list):
        return [
            _value(item, location=f"{location}, item {index}")
            for index, item in enumerate(raw, start=1)
        ]
    if raw is None or isinstance(raw, str | bool):
        return raw
    raise ValueError("Unexpected JSON token.")


class ProjectionOutput(AbstractCapability[None]):
    """Give one window agent the checked value of its current attempt only."""

    def __init__(self, *, verifier: bool = False) -> None:
        """Allow a failed review only for a verifier with a usable original."""

        self._attempt: tuple[str, dict[str, JsonValue] | _RejectedVerdict] | None = None
        self._verifier = verifier

    async def after_model_request(
        self,
        ctx: RunContext[None],
        *,
        request_context: ModelRequestContext,
        response: ModelResponse,
    ) -> ModelResponse:
        """Read the adapter's final parts, including all accumulated text deltas."""

        self._attempt = None
        if response.finish_reason == "content_filter":
            raise ContentFilterError("The model refused the request.")
        if response.finish_reason == "length":
            raise OutputTokenLimitExceeded("The model used its output token limit.")

        if (
            response.state == "complete"
            and response.finish_reason == "stop"
            and all(
                isinstance(part, ThinkingPart)
                or (isinstance(part, TextPart) and isinstance(part.content, str))
                for part in response.parts
            )
        ):
            text = "".join(
                part.content for part in response.parts if isinstance(part, TextPart)
            )
            try:
                checked = _decode(text, verifier=self._verifier)
            except (ArithmeticError, RecursionError, ValueError):
                pass
            else:
                if isinstance(checked, _RejectedVerdict):
                    self._attempt = (_OMITTED, checked)
                else:
                    self._attempt = (text, checked)
                    return response

        # The agent includes this response in the next request. Withhold the
        # unsafe body and let output validation use the shared retry allowance.
        return replace(response, parts=[TextPart(_OMITTED)])

    async def wrap_output_validate(
        self,
        ctx: RunContext[None],
        *,
        handler: WrapOutputValidateHandler,
        output_context: OutputContext,
        output: RawOutput,
    ) -> object:
        """Pass a rejection to the retry rule without inventing a corrected value."""

        attempt, self._attempt = self._attempt, None
        if (
            ctx.partial_output
            or attempt is None
            or not isinstance(output, str)
            or output != attempt[0]
        ):
            raise ModelRetry(_RETRY)
        if isinstance(attempt[1], _RejectedVerdict):
            return attempt[1]
        return await handler(attempt[1])


def can_publish(answer: WindowAnswer) -> bool:
    """Check whether a saved answer can also be read back in a merge conflict.

    Parameters
    ----------
    answer
        The original answer or a verifier's proposed correction.

    Returns
    -------
    bool
        Whether its value survives serialization and reload in the review.
    """

    try:
        _checked({"value": answer.value})
    except (ArithmeticError, RecursionError, ValueError):
        return False
    return True


def projection_rules(model: str) -> dict[str, str]:
    """Return the checks and decoder required for a saved window.

    Parameters
    ----------
    model
        The projection model setting, including the provider.

    Returns
    -------
    dict[str, str]
        The rules included in the request fingerprint. Older OpenAI windows
        lack the stream events needed to check agreement after the fact.
    """

    decoder = (
        _OPENAI_DECODER_SHA256
        if parse_model(model).provider == "openai"
        else _DECODER_SHA256
    )
    return {"checks_sha256": _CHECKS_SHA256, "decoder_sha256": decoder}
