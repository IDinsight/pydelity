"""Read one complete projection response before validating its answer or verdict."""

# Standard Library
import json
import sys

from dataclasses import replace
from decimal import Decimal
from typing import Never

# Third Party Library
from pydantic import JsonValue, TypeAdapter
from pydantic_ai import ModelRetry, RunContext
from pydantic_ai._utils import strip_markdown_fences
from pydantic_ai.capabilities import AbstractCapability, OutputContext, RawOutput
from pydantic_ai.exceptions import ContentFilterError, OutputTokenLimitExceeded
from pydantic_ai.messages import ModelResponse, TextPart, ThinkingPart
from pydantic_ai.models import ModelRequestContext

# Package Library
from pydelity.projecting.schemas import WindowAnswer, WindowVerifierVerdict
from pydelity.utils.fingerprints import canonical_json, fingerprint

_CHECKS_SHA256 = fingerprint(
    [
        WindowAnswer.model_json_schema(),
        WindowVerifierVerdict.model_json_schema(),
        "check shape, places, citations and verbatim text on the decoded values",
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
_RETRY = (
    "Give the complete JSON object again. Use each field name only once and "
    "only finite numbers that can be written and read without rounding."
)

PROJECTION_RULES = {"checks_sha256": _CHECKS_SHA256, "decoder_sha256": _DECODER_SHA256}


def _constant(token: str) -> Never:
    """Reject the extra nonfinite constants that Python's JSON reader accepts."""

    raise ValueError("JSON numbers must be finite.")


def _decimal(token: str) -> int | float:
    """Keep integral decimals and require a lossless spelling for fractions."""

    number = Decimal(token)
    if number.is_zero():
        return 0
    # Bound the size of the integer before expanding a positive exponent.
    if number.copy_abs() > _MAXIMUM:
        raise ValueError("Decimal outside the finite range.")
    if number == number.to_integral_value():
        return int(number)

    value = float(number)
    if (
        Decimal(canonical_json(value)) != number
        or Decimal(_JSON.dump_json(value).decode("ascii")) != number
    ):
        raise ValueError("Fraction loses precision when written.")
    return value


def _decode(text: str) -> dict[str, JsonValue]:
    """Check the original tokens and the JSON reader used for saved answers."""

    value = json.loads(
        object_pairs_hook=_object,
        parse_constant=_constant,
        parse_float=_decimal,
        s=strip_markdown_fences(text),
    )
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object.")
    saved = _JSON.dump_json(value, indent=2)
    if canonical_json(_JSON.validate_json(saved)) != canonical_json(value):
        raise ValueError("The saved answer changes when read.")
    return value


def _object(pairs: list[tuple[str, JsonValue]]) -> dict[str, JsonValue]:
    """Check decoded names before a second occurrence can replace the first."""

    result: dict[str, JsonValue] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Repeated JSON field name.")
        result[key] = value
    return result


class ProjectionOutput(AbstractCapability[None]):
    """Give one window agent the checked value of its current attempt only."""

    _attempt: tuple[str, dict[str, JsonValue]] | None = None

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
                self._attempt = (text, _decode(text))
            except (ArithmeticError, RecursionError, ValueError):
                pass
            else:
                return response

        # The agent includes this response in the next request. Withhold the
        # unsafe body and let output validation use the shared retry allowance.
        return replace(response, parts=[TextPart("Invalid structured response.")])

    async def before_output_validate(
        self,
        ctx: RunContext[None],
        *,
        output_context: OutputContext,
        output: RawOutput,
    ) -> RawOutput:
        """Validate the checked object in Python without a second JSON parse."""

        attempt, self._attempt = self._attempt, None
        if (
            ctx.partial_output
            or attempt is None
            or not isinstance(output, str)
            or output != attempt[0]
        ):
            raise ModelRetry(_RETRY)
        return attempt[1]
