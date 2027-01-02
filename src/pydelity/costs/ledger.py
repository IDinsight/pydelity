"""The ``cost.jsonl`` ledger, with one line per model request that returned a response.

Each response is synced before the next append. Only a cut through a
recognizable final row can be repaired. A cut through the first row also
needs independent evidence of its attempt.
"""

# Standard Library
import codecs
import json
import os
import re

from collections.abc import Generator, Set
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import BinaryIO, get_args

# Third Party Library
from pydantic import TypeAdapter, ValidationError
from pydantic_core import from_json

# Package Library
from pydelity.costs.schemas import LedgerEntry
from pydelity.errors import OutputError, for_display
from pydelity.utils import files

# The ledger's name in the output folder.
LEDGER_FILE_NAME = "cost.jsonl"
# The path can change after `files.check_ledger`. Refuse a link and don't wait on a
# pipe. Windows must not translate line endings, which would change a row's digest.
_OPEN_FLAGS = (
    getattr(os, "O_BINARY", 0)
    | getattr(os, "O_NOFOLLOW", 0)
    | getattr(os, "O_NONBLOCK", 0)
)


@dataclass(frozen=True)
class Fragment:
    """Keep only the boundary and complete identifiers from a torn response."""

    attempt_id: str | None
    digest: str
    run_id: str | None
    size: int
    step: str | None


def _incomplete_row(*, error: ValidationError, line: bytes) -> Fragment | None:
    """Accept only a cut through a row in the writer's format.

    Parameters
    ----------
    error
        The validation failure for the final line.
    line
        The bytes after the last complete response.

    Returns
    -------
    Fragment | None
        Evidence of an interrupted write if the writer could stop at this byte.
    """

    if line.endswith(b"\n") or not line.startswith(b"{"):
        return None
    problem = error.errors(include_input=False, include_url=False)[0]
    if problem["type"] != "json_invalid" or not str(
        problem.get("ctx", {}).get("error", "")
    ).startswith("EOF while parsing"):
        return None

    # Partial parsing alone can ignore a malformed suffix. Reconstruct the
    # complete fields and require the next key to match the writer as well.
    try:
        codecs.getincrementaldecoder("utf-8")().decode(line)
        partial = from_json(allow_partial=True, data=line)
        fields = LedgerEntry.model_fields
        if (
            not isinstance(partial, dict)
            or tuple(partial) != tuple(fields)[: len(partial)]
        ):
            return None
        values = {
            key: TypeAdapter(fields[key].rebuild_annotation()).validate_python(value)
            for key, value in partial.items()
        }
        candidate = LedgerEntry.model_construct(**values)
    except ValueError:
        return None
    if not _partial_value(candidate=candidate, line=line, names=tuple(partial)):
        return None
    return Fragment(
        attempt_id=values.get("attempt_id"),
        digest=files.digest(line),
        run_id=values.get("run_id"),
        size=len(line),
        step=values.get("step"),
    )


def _partial_scalar(*, name: str, value: bytes) -> bool:
    """Check a cut inside a value against its declared field type."""

    if name == "attempt_id":
        return re.fullmatch(rb'"[0-9a-f]{0,32}', value) is not None
    annotation = LedgerEntry.model_fields[name].annotation
    if value.startswith(b'"'):
        return annotation in (datetime, str, str | None)
    if b"null".startswith(value):
        return type(None) in get_args(annotation)
    return name == "cost_usd" and value[:1].isdigit()


def _partial_value(
    *, candidate: LedgerEntry, line: bytes, names: tuple[str, ...]
) -> bool:
    """Verify the writer's bytes up to the cut, including an unfinished key."""

    fields = tuple(LedgerEntry.model_fields)
    # A partial parser reads the first digits of 5.0006 as the number 5.00.
    # Serializing that number loses a zero while the next digit is still unknown.
    if names and names[-1] == "cost_usd" and line[-1:].isdigit():
        names = names[:-1]
    prefix = candidate.model_dump_json(include=set(names)).encode()[:-1]
    if len(names) == len(fields):
        return line == prefix
    name = fields[len(names)]
    key = prefix + (b"," if names else b"") + f'"{name}":'.encode()
    if key.startswith(line):
        return True
    if not line.startswith(key):
        return False
    return _partial_scalar(name=name, value=line[len(key) :])


def _read_rows(
    handle: BinaryIO, *, first_attempts: Set[str] = frozenset(), path: Path
) -> "Ledger":
    """Validate complete records and locate the safe append boundary.

    Parameters
    ----------
    handle
        The open ledger at the start of the file.
    first_attempts
        Attempt IDs independently recorded at this root.
    path
        The ledger path for safe diagnostics.

    Returns
    -------
    Ledger
        The complete responses and any unfinished last line.

    Raises
    ------
    OutputError
        If a complete record is damaged or the file is not recognizable.
    """

    entries = []
    hashes: dict[str, str] = {}
    separator = b""
    damage = None
    fragment = None
    for number, line in enumerate(iterable=handle, start=1):
        try:
            entry = LedgerEntry.model_validate_json(
                extra="forbid", json_data=line, strict=True
            )
            json.loads(object_pairs_hook=distinct_fields, s=line)
        except (RecursionError, ValueError) as error:
            if isinstance(error, ValidationError):
                fragment = _incomplete_row(error=error, line=line)
            if fragment is None or (
                not entries and fragment.attempt_id not in first_attempts
            ):
                raise for_display(
                    OutputError(
                        f"{path.name}: line {number} is damaged or in an unknown "
                        "format. Choose a separate output folder."
                    )
                ) from None
            damage = f"{path.name}: incomplete last response (line {number})"
            break
        if entry.attempt_id in hashes:
            raise for_display(OutputError("Duplicate attempt in cost.jsonl."))
        # Another tool can change the line endings. That isn't changed spending.
        hashes[entry.attempt_id] = files.digest(
            line.removesuffix(b"\n").removesuffix(b"\r")
        )
        entries.append(entry)
        separator = b"" if line.endswith(b"\n") else b"\n"
    return Ledger(
        damage=damage,
        entries=entries,
        fragment=fragment,
        hashes=hashes,
        separator=separator,
    )


def _write_tail(*, data: bytes, handle: BinaryIO, offset: int) -> None:
    """Sync a complete row or repair an accounted-for tail."""

    if data:
        handle.seek(offset)
        if handle.write(data) != len(data):
            raise for_display(OutputError("Incomplete ledger write."))
    else:
        handle.truncate(offset)
    handle.flush()
    os.fsync(handle.fileno())


@dataclass(frozen=True)
class Ledger:
    """The lines read from ``cost.jsonl``.

    Attributes
    ----------
    damage
        Why the last line was skipped, if it was incomplete.
    entries
        The valid lines, in order.
    fragment
        What could be read of an incomplete last line.
    hashes
        The digest of each line that records a response, by its attempt's ID.
    separator
        The line ending missing from the last valid line, if any.
    """

    damage: str | None
    entries: list[LedgerEntry]
    fragment: Fragment | None = field(default=None, compare=False, repr=False)
    hashes: dict[str, str] = field(default_factory=dict, compare=False, repr=False)
    separator: bytes = field(default=b"", compare=False, repr=False)


def append_entry(*, entry: LedgerEntry, ledger: Ledger, path: Path) -> str:
    """Append one line to ``cost.jsonl``, flushed and synced to disk.

    Parameters
    ----------
    entry
        The request to record.
    ledger
        The reconciled rows already in the file. The new row joins them once it is
        on disk.
    path
        The ledger file. Its folder must exist. Create the file if missing.

    Returns
    -------
    str
        SHA-256 of the exact UTF-8 bytes of the new row without its newline.
    """

    line = entry.model_dump_json().encode("utf-8")
    previous = files.check_ledger(path)
    flags = os.O_APPEND | os.O_WRONLY | _OPEN_FLAGS
    if previous is None:
        flags |= os.O_CREAT | os.O_EXCL
    try:
        descriptor = os.open(flags=flags, mode=0o666, path=path)
    except OSError:
        raise for_display(
            OutputError("Cannot open cost.jsonl for appending.")
        ) from None

    with os.fdopen(fd=descriptor, mode="ab") as handle:
        end = previous.st_size if previous is not None else 0
        _write_tail(data=line + b"\n", handle=handle, offset=end)
    digest = files.digest(line)
    ledger.entries.append(entry)
    ledger.hashes[entry.attempt_id] = digest
    return digest


def distinct_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Reject duplicate accounting fields, including escaped spellings.

    Parameters
    ----------
    pairs
        The names and values of one JSON object, as the decoder read them.

    Returns
    -------
    dict[str, object]
        The fields by name.

    Raises
    ------
    ValueError
        If a name occurs twice.
    """

    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("Duplicate accounting field")
    return values


def read_ledger(path: Path, *, first_attempts: Set[str] = frozenset()) -> Ledger:
    """Read ``cost.jsonl``, skipping a verified partial final response.

    Parameters
    ----------
    path
        The ledger file. A missing file counts as an empty ledger.
    first_attempts
        The checkpoint identities that can prove a partial first row.

    Returns
    -------
    Ledger
        The valid lines, and why the last line was skipped if it was.

    Raises
    ------
    OutputError
        If a complete record is damaged or the file is not recognizable.
    """

    if files.check_ledger(path) is None:
        return Ledger(damage=None, entries=[])
    try:
        descriptor = os.open(flags=os.O_RDONLY | _OPEN_FLAGS, path=path)
        with os.fdopen(fd=descriptor, mode="rb") as handle:
            return _read_rows(first_attempts=first_attempts, handle=handle, path=path)
    except OSError:
        raise for_display(OutputError("Cannot read cost.jsonl.")) from None


@contextmanager
def sync_rows(*, ledger: "Ledger", path: Path) -> Generator[None]:
    """Sync recognized responses, then wait for proof before touching the tail.

    Parameters
    ----------
    ledger
        What was read from the ledger file.
    path
        The ledger file.

    Yields
    ------
    None
        Nothing. The caller records the proof inside the context.
    """

    stat = files.check_ledger(path)
    if stat is None:
        # Record the loss before allowing an append to create a new ledger.
        yield
        return
    descriptor = os.open(flags=os.O_RDWR | _OPEN_FLAGS, path=path)
    with os.fdopen(fd=descriptor, mode="r+b") as handle:
        os.fsync(descriptor)
        yield

        # A durable receipt or record of uncertainty now covers the last line.
        if ledger.fragment is not None or ledger.separator:
            cut = ledger.fragment.size if ledger.fragment is not None else 0
            _write_tail(data=ledger.separator, handle=handle, offset=stat.st_size - cut)
