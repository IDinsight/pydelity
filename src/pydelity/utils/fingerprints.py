"""Fingerprints of a step's inputs, used to decide whether an output can be reused."""

# Standard Library
import hashlib
import json

from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

# Third Party Library
from pydantic_core import to_jsonable_python

if TYPE_CHECKING:
    # Third Party Library
    from pydantic_ai.models import ModelRequestParameters
    from pydantic_ai.settings import ModelSettings

# These settings affect how the SDK delivers a request.
_TRANSPORT_SETTINGS = frozenset(
    {"first_event_timeout", "max_retries", "request_timeout", "timeout"}
)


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


def canonical_json(value: Any) -> str:  # noqa: ANN401 - any JSON value is accepted
    """Return the canonical JSON text of a value.

    Keys are sorted and no whitespace is added, so equal values always give the same
    text. Only JSON types are accepted: dicts with string keys, lists, strings, numbers,
    booleans and ``None``.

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


def prompt_hash(*parts: object) -> str:
    """Hash the serialized messages, ordered evidence and rules for one request."""

    return fingerprint(to_jsonable_python(parts))
