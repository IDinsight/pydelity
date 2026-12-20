"""The ``cost.jsonl`` ledger, with one line per model request that returned a response.

pydelity only appends to the file and syncs each line to disk before writing the next,
so an interruption can damage only the last line. Reading skips a damaged last line,
and the next append removes it. A damaged line anywhere else means something else
changed the file, and reading it raises `OutputError`.
"""

# Standard Library
import os
import threading

from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import BinaryIO

# Third Party Library
from pydantic import ValidationError

# Package Library
from pydelity.costs.schemas import LedgerEntry
from pydelity.errors import OutputError
from pydelity.pipeline import current as publication

# Requests can finish at the same time, so appends hold this lock.
_APPEND_LOCK = threading.Lock()

# How much of the file's end is read at a time when looking for the last line break.
_TAIL_CHUNK_BYTES = 4096

# The ledger's name in the output folder.
LEDGER_FILE_NAME = "cost.jsonl"


def _finish_last_line(handle: BinaryIO) -> None:
    """Keep a complete final response even if its line break was lost.

    An invalid last line would become a damaged interior line on append.
    Discard only that incomplete response, just as the reader does.
    """

    end = handle.seek(0, os.SEEK_END)
    if not end:
        return
    position = end
    trailing = True
    while position:
        start = max(0, position - _TAIL_CHUNK_BYTES)
        handle.seek(start)
        chunk = handle.read(position - start)
        if trailing:
            chunk = chunk.rstrip()
            trailing = not chunk
        split = chunk.rfind(b"\n")
        if split >= 0:
            position = start + split + 1
            break
        position = start

    handle.seek(position)
    line = handle.read()
    try:
        LedgerEntry.model_validate_json(line)
    except ValidationError:
        handle.truncate(position)
    else:
        if not line.endswith(b"\n"):
            handle.write(b"\n")


@dataclass(frozen=True)
class Ledger:
    """The lines read from ``cost.jsonl``.

    Attributes
    ----------
    damage
        Why the last line was skipped, if it was damaged.
    entries
        The valid lines, in order.
    """

    damage: str | None
    entries: list[LedgerEntry]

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


def append_entry(*, entry: LedgerEntry, path: Path) -> None:
    """Append one line to ``cost.jsonl``, flushed and synced to disk.

    Preserve a valid last line and discard a damaged tail before appending.

    Parameters
    ----------
    entry
        The request to record.
    path
        The ledger file; created if missing. Its folder must exist.
    """

    line = entry.model_dump_json() + "\n"
    with _APPEND_LOCK:
        publication._check_destination(path)
        with path.open("a+b") as handle:
            publication._check_destination(descriptor=handle.fileno(), path=path)
            _finish_last_line(handle)
            handle.write(line.encode("utf-8"))
            handle.flush()
            os.fsync(handle.fileno())


def read_ledger(path: Path) -> Ledger:
    """Read ``cost.jsonl``, skipping a damaged last line.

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
        If a line other than the last is damaged, or the file is not UTF-8.
    """

    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return Ledger(damage=None, entries=[])
    except UnicodeDecodeError:
        raise OutputError(f"{path}: not UTF-8 text")._for_display() from None

    lines = [(number, line) for number, line in enumerate(text.splitlines(), 1) if line]
    entries = []
    damage = None
    for position, (number, line) in enumerate(lines):
        try:
            entries.append(LedgerEntry.model_validate_json(line))
        except ValidationError:
            if position < len(lines) - 1:
                raise OutputError(
                    f"{path}: line {number} is damaged, and it is not the last line"
                )._for_display() from None
            damage = f"{path.name}: skipped its damaged last line (line {number})"
    return Ledger(damage=damage, entries=entries)
