"""The ``cost.jsonl`` ledger, with one line per model request that returned a response.

Each response is synced before the next append. Only a cut through a
recognizable final row can be repaired. A cut through the first row also
needs independent evidence of its attempt.
"""

# Standard Library
import codecs
import hashlib
import json
import os
import re

from collections.abc import Generator, Set
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import BinaryIO, get_args

# Third Party Library
from pydantic import TypeAdapter, ValidationError
from pydantic_core import from_json

# Package Library
from pydelity.costs.schemas import LedgerEntry
from pydelity.errors import OutputError
from pydelity.pipeline import current as publication

# The ledger's name in the output folder.
LEDGER_FILE_NAME = "cost.jsonl"


@dataclass(frozen=True)
class _Fragment:
    """Keep only the boundary and complete identifiers from a torn response."""

    attempt_id: str | None
    digest: str
    run_id: str | None
    size: int
    step: str | None


def _distinct(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Reject duplicate accounting fields, including escaped spellings."""

    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("Duplicate accounting field")
    return values


def _incomplete_row(*, error: ValidationError, line: bytes) -> _Fragment | None:
    """Accept only a cut through a row in the writer's format.

    Parameters
    ----------
    error
        The validation failure for the final line.
    line
        The bytes after the last complete response.

    Returns
    -------
    _Fragment | None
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
    return _Fragment(
        attempt_id=values.get("attempt_id"),
        digest=publication._digest(line),
        run_id=values.get("run_id"),
        size=len(line),
        step=values.get("step"),
    )


def _ledger_digest(*, handle: BinaryIO, size: int, tail: bytes = b"") -> str:
    """Hash the retained bytes with any new tail, or the entire file after writing."""

    handle.seek(0)
    digest = hashlib.sha256()
    while size:
        block = handle.read(min(size, 1024 * 1024))
        if not block:
            raise OutputError("The ledger lost earlier rows.")._for_display()
        digest.update(block)
        size -= len(block)
    digest.update(tail)
    return digest.hexdigest()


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

    opened = os.fstat(handle.fileno())
    digest = hashlib.sha256()
    entries = []
    hashes: dict[str, str] = {}
    separator = b""
    damage = None
    fragment = None
    for number, line in enumerate(iterable=handle, start=1):
        digest.update(line)
        try:
            entry = LedgerEntry.model_validate_json(
                extra="forbid", json_data=line, strict=True
            )
            json.loads(object_pairs_hook=_distinct, s=line)
        except (RecursionError, ValueError) as error:
            if isinstance(error, ValidationError):
                fragment = _incomplete_row(error=error, line=line)
            if fragment is None or (
                not entries and fragment.attempt_id not in first_attempts
            ):
                raise OutputError(
                    f"{path.name}: line {number} is damaged or in an unknown "
                    "format. Choose a separate output folder."
                )._for_display() from None
            damage = f"{path.name}: incomplete last response (line {number})"
            break
        if entry.attempt_id in hashes:
            raise OutputError("Duplicate attempt in cost.jsonl.")._for_display()
        hashes[entry.attempt_id] = publication._digest(
            line.removesuffix(b"\n").removesuffix(b"\r")
        )
        entries.append(entry)
        separator = b"" if line.endswith(b"\n") else b"\n"
    sha256 = digest.hexdigest()
    publication._check_read(path=path, sha256=sha256, stat=opened)
    return Ledger(
        _fragment=fragment,
        _hashes=hashes,
        _separator=separator,
        _version=publication._FileObservation(sha256=sha256, stat=opened),
        damage=damage,
        entries=entries,
    )


@contextmanager
def _sync_rows(*, ledger: "Ledger", path: Path) -> Generator[None]:
    """Sync recognized responses, then wait for proof before touching the tail."""

    if publication._check_ledger(path) is None:
        if ledger._version:
            raise OutputError("The ledger disappeared before syncing.")._for_display()
        # Record the loss before allowing an append to create a new ledger.
        yield
        return
    flags = os.O_RDWR | getattr(os, "O_BINARY", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    descriptor = os.open(flags=flags, path=path)
    with os.fdopen(fd=descriptor, mode="r+b") as handle:
        publication._ledger_file(descriptor=descriptor, path=path)
        opened = os.fstat(descriptor)
        if ledger._version is None or not ledger._version.matches(
            now=opened, path=path
        ):
            raise OutputError("The ledger changed before syncing.")._for_display()
        os.fsync(descriptor)
        yield

        # A receipt or a durable record of uncertainty now covers the last line.
        publication._check_ledger(path.with_name(publication._CHECKPOINT))
        publication._ledger_file(descriptor=descriptor, path=path)
        if not ledger._version.matches(now=os.fstat(descriptor), path=path):
            raise OutputError(
                "The ledger changed during reconciliation."
            )._for_display()
        if ledger._fragment is not None or ledger._separator:
            cut = ledger._fragment.size if ledger._fragment is not None else 0
            verified = _write_tail(
                data=ledger._separator,
                handle=handle,
                offset=opened.st_size - cut,
                opened=opened,
                path=path,
            )
            publication._finish_ledger(
                descriptor=descriptor, entry=None, path=path, verified=verified
            )


def _write_tail(
    *,
    data: bytes,
    handle: BinaryIO,
    offset: int,
    opened: os.stat_result,
    path: Path,
) -> publication._FileObservation:
    """Confirm both the retained rows and the exact change to the end of the file."""

    descriptor = handle.fileno()
    expected = _ledger_digest(handle=handle, size=offset, tail=data)
    publication._ledger_file(descriptor=descriptor, path=path)
    if opened.st_size:
        publication._check_ledger(path)
    if not publication._same_file(before=opened, now=os.fstat(descriptor)):
        raise OutputError("The ledger changed before the write.")._for_display()
    if data:
        handle.seek(offset)
        if handle.write(data) != len(data):
            raise OutputError("Incomplete ledger write.")._for_display()
    else:
        handle.truncate(offset)
    handle.flush()
    os.fsync(descriptor)
    written = os.fstat(descriptor)
    if (
        written.st_size != offset + len(data)
        or _ledger_digest(handle=handle, size=written.st_size) != expected
    ):
        raise OutputError("Cannot confirm the ledger write.")._for_display()
    return publication._FileObservation(sha256=expected, stat=written)


@dataclass(frozen=True)
class Ledger:
    """The lines read from ``cost.jsonl``.

    Attributes
    ----------
    damage
        Why the last line was skipped, if it was incomplete.
    entries
        The valid lines, in order.
    """

    damage: str | None
    entries: list[LedgerEntry]
    _fragment: _Fragment | None = field(default=None, compare=False, repr=False)
    _hashes: dict[str, str] = field(default_factory=dict, compare=False, repr=False)
    _separator: bytes = field(default=b"", compare=False, repr=False)
    _version: publication._FileObservation | None = field(
        default=None, compare=False, repr=False
    )

    @property
    def spent_usd(self) -> Decimal:
        """The total cost of the priced requests, in US dollars."""

        return sum(
            (entry.cost_usd for entry in self.entries if entry.cost_usd is not None),
            start=Decimal(0),
        )

    @property
    def unpriced_requests(self) -> int:
        """How many requests have no known cost."""

        return sum(1 for entry in self.entries if entry.cost_usd is None)


def append_entry(*, entry: LedgerEntry, path: Path) -> str:
    """Append one line to ``cost.jsonl``, flushed and synced to disk.

    Keep the verified prefix intact if the last response needs reconciliation.

    Parameters
    ----------
    entry
        The request to record.
    path
        The ledger file. Its folder must exist. Create the file if missing.

    Returns
    -------
    str
        SHA-256 of the exact UTF-8 bytes of the new row without its newline.
    """

    line = entry.model_dump_json().encode("utf-8")
    with publication._ledger_lock():
        previous = publication._check_ledger(path)

        # A late link must never cause creation of its target outside the folder.
        flags = os.O_APPEND | os.O_RDWR | getattr(os, "O_BINARY", 0)
        flags |= getattr(os, "O_NOFOLLOW", 0)
        if previous is None:
            flags |= os.O_CREAT | os.O_EXCL
        try:
            descriptor = os.open(flags=flags, mode=0o666, path=path)
        except OSError:
            raise OutputError(
                "Cannot open cost.jsonl for appending."
            )._for_display() from None

        with os.fdopen(fd=descriptor, mode="a+b") as handle:
            opened = os.fstat(descriptor)
            if (previous is None and opened.st_size) or (
                previous is not None
                and not publication._same_file(before=previous, now=opened)
            ):
                raise OutputError("The ledger changed before opening.")._for_display()
            publication._ledger_file(descriptor=descriptor, path=path)

            # Reconciliation supplies the separator after saving the checkpoint.
            # A direct append cannot safely repair either kind of interruption.
            end = opened.st_size
            if end:
                handle.seek(end - 1)
                if handle.read(1) != b"\n":
                    raise OutputError("The ledger needs reconciliation.")._for_display()
                if publication._ledger_entries() is None:
                    handle.seek(0)
                    prior = _read_rows(handle=handle, path=path)
                    if entry.attempt_id in prior._hashes:
                        raise OutputError(
                            "Duplicate attempt in cost.jsonl."
                        )._for_display()

            verified = _write_tail(
                data=line + b"\n",
                handle=handle,
                offset=end,
                opened=opened,
                path=path,
            )
            publication._finish_ledger(
                descriptor=descriptor, entry=entry, path=path, verified=verified
            )
        return publication._digest(line)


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

    with publication._ledger_lock():
        stat = publication._check_ledger(path=path, reading=True)
        if stat is None:
            return Ledger(damage=None, entries=[])
        flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
        flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        try:
            descriptor = os.open(flags=flags, path=path)
            with os.fdopen(fd=descriptor, mode="rb") as handle:
                if not publication._same_file(before=stat, now=os.fstat(descriptor)):
                    raise OutputError(
                        "cost.jsonl changed before reading."
                    )._for_display()
                rows = _read_rows(
                    first_attempts=first_attempts, handle=handle, path=path
                )
        except OSError:
            raise OutputError("Cannot read cost.jsonl.")._for_display() from None
        current = publication._check_ledger(path=path, reading=True)
        if rows._version is None or not rows._version.matches(now=current, path=path):
            raise OutputError("cost.jsonl changed while reading.")._for_display()
        return rows
