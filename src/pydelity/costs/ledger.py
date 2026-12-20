"""The ``cost.jsonl`` ledger, with one line per model request that returned a response.

Each response is synced before the next append. Only an unfinished final
object following a valid ledger row can be a repairable tail. Preserve
unrecognized files and complete records that fail validation.
"""

# Standard Library
import codecs
import os

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import BinaryIO, get_args

# Third Party Library
from pydantic import ValidationError
from pydantic_core import from_json

# Package Library
from pydelity.costs.schemas import LedgerEntry
from pydelity.errors import OutputError
from pydelity.pipeline import current as publication

# The ledger's name in the output folder.
LEDGER_FILE_NAME = "cost.jsonl"


def _append_bytes(*, data: bytes, handle: BinaryIO, offset: int) -> None:
    """Require the complete new row at the checked offset after syncing."""

    if handle.write(data) != len(data):
        raise OutputError("Incomplete ledger write.")._for_display()
    handle.flush()
    os.fsync(handle.fileno())
    handle.seek(offset)
    if handle.read() != data:
        raise OutputError("Cannot confirm the appended ledger row.")._for_display()


def _incomplete_row(
    *, error: ValidationError, line: bytes, previous: LedgerEntry
) -> bool:
    """Accept only a cut through a row in the writer's format.

    Parameters
    ----------
    error
        The validation failure for the final line.
    line
        The bytes after the last complete response.
    previous
        A validated response used to fill fields beyond the cut.

    Returns
    -------
    bool
        Whether the writer could have stopped at this byte.
    """

    if line.endswith(b"\n") or not line.startswith(b"{"):
        return False
    problem = error.errors(include_input=False, include_url=False)[0]
    if problem["type"] != "json_invalid" or not str(
        problem.get("ctx", {}).get("error", "")
    ).startswith("EOF while parsing"):
        return False

    # Partial parsing alone can ignore a malformed suffix. Reconstruct the
    # complete fields and require the next key to match the writer as well.
    try:
        codecs.getincrementaldecoder("utf-8")().decode(line)
        partial = from_json(allow_partial=True, data=line)
        if not isinstance(partial, dict):
            return False
        candidate = LedgerEntry.model_validate(previous.model_dump() | partial)
    except ValueError:
        return False
    if candidate.model_dump_json().encode().startswith(line):
        return True

    return _partial_value(candidate=candidate, line=line, names=tuple(partial))


def _partial_value(
    *, candidate: LedgerEntry, line: bytes, names: tuple[str, ...]
) -> bool:
    """Check a cut inside the next value against its declared field type."""

    fields = tuple(LedgerEntry.model_fields)
    if len(names) >= len(fields) or names != fields[: len(names)]:
        return False
    prefix = candidate.model_dump_json(include=set(names)).encode()[:-1]
    name = fields[len(names)]
    key = prefix + (b"," if names else b"") + f'"{name}":'.encode()
    if not line.startswith(key):
        return False
    value = line[len(key) :]
    annotation = LedgerEntry.model_fields[name].annotation
    if value.startswith(b'"'):
        return annotation in (datetime, str, str | None)
    if b"null".startswith(value):
        return type(None) in get_args(annotation)
    return name == "cost_usd" and value[:1].isdigit()


def _read_rows(handle: BinaryIO, *, path: Path) -> tuple["Ledger", int, bytes]:
    """Validate complete records and locate the safe append boundary.

    Parameters
    ----------
    handle
        The open ledger at the start of the file.
    path
        The ledger path for safe diagnostics.

    Returns
    -------
    tuple[Ledger, int, bytes]
        The parsed rows, size of the valid prefix and any needed separator.

    Raises
    ------
    OutputError
        If a complete record is damaged or the file is not recognizable.
    """

    entries = []
    hashes: dict[str, str] = {}
    prefix = 0
    separator = b""
    damage = None
    for number, line in enumerate(iterable=handle, start=1):
        if line in (b"\n", b"\r\n") and entries:
            prefix += len(line)
            continue
        try:
            entry = LedgerEntry.model_validate_json(line)
        except ValidationError as error:
            if not entries or not _incomplete_row(
                error=error, line=line, previous=entries[-1]
            ):
                raise OutputError(
                    f"{path.name}: line {number} is damaged or in an unknown "
                    "format. Choose a separate output folder."
                )._for_display() from None
            damage = f"{path.name}: skipped its damaged last line (line {number})"
            break
        if entry.attempt_id in hashes:
            raise OutputError("Duplicate attempt in cost.jsonl.")._for_display()
        hashes[entry.attempt_id] = publication._digest(
            line.removesuffix(b"\r\n").removesuffix(b"\n")
        )
        entries.append(entry)
        prefix += len(line)
        separator = b"" if line.endswith(b"\n") else b"\n"
    return Ledger(_hashes=hashes, damage=damage, entries=entries), prefix, separator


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
    _hashes: dict[str, str] = field(default_factory=dict, compare=False, repr=False)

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
    with publication._LEDGER_LOCK:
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
                and publication._ledger_version(previous)
                != publication._ledger_version(opened)
            ):
                raise OutputError("The ledger changed before opening.")._for_display()
            publication._ledger_file(descriptor=descriptor, path=path)

            # Read the rows again only if the checked ledger lacks its final
            # newline. Direct appends outside a run always check existing rows.
            separator = b""
            end = opened.st_size
            if end:
                handle.seek(end - 1)
                if publication._ledger_entries() is None or handle.read(1) != b"\n":
                    handle.seek(0)
                    prior, end, separator = _read_rows(handle=handle, path=path)
                    if entry.attempt_id in prior._hashes:
                        raise OutputError(
                            "Duplicate attempt in cost.jsonl."
                        )._for_display()

            publication._ledger_file(descriptor=descriptor, path=path)
            if publication._ledger_version(opened) != publication._ledger_version(
                os.fstat(descriptor)
            ):
                raise OutputError(
                    "The ledger changed before the append."
                )._for_display()
            if end < opened.st_size:
                raise OutputError("The ledger needs reconciliation.")._for_display()
            _append_bytes(data=separator + line + b"\n", handle=handle, offset=end)
            publication._finish_ledger(descriptor=descriptor, entry=entry, path=path)
        return publication._digest(line)


def read_ledger(path: Path) -> Ledger:
    """Read ``cost.jsonl``, skipping a verified partial final response.

    Parameters
    ----------
    path
        The ledger file. A missing file counts as an empty ledger.

    Returns
    -------
    Ledger
        The valid lines, and why the last line was skipped if it was.

    Raises
    ------
    OutputError
        If a complete record is damaged or the file is not recognizable.
    """

    with publication._LEDGER_LOCK:
        stat = publication._check_ledger(path=path, reading=True)
        if stat is None:
            return Ledger(damage=None, entries=[])
        flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
        flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        try:
            descriptor = os.open(flags=flags, path=path)
            with os.fdopen(fd=descriptor, mode="rb") as handle:
                if publication._ledger_version(stat) != publication._ledger_version(
                    os.fstat(descriptor)
                ):
                    raise OutputError(
                        "cost.jsonl changed before reading."
                    )._for_display()
                rows, _, _ = _read_rows(handle=handle, path=path)
        except OSError:
            raise OutputError("Cannot read cost.jsonl.")._for_display() from None
        publication._check_ledger(path=path, reading=True)
        return rows
