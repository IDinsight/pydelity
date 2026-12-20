"""Coordinate model dispatches and response receipts at the shared output root.

An open attempt identifies a possible charge even if no ledger bytes were written.
Only a synced response or a known absence of a response can close that attempt.
The accounting files are independent of the currently selected PDF.
"""

# Standard Library
import asyncio
import json
import os
import secrets

from collections.abc import AsyncGenerator, Callable, Coroutine
from contextlib import asynccontextmanager
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Any

# Third Party Library
from pydantic import BaseModel, ConfigDict, Field, JsonValue

# Package Library
from pydelity.costs.ledger import Ledger, read_ledger
from pydelity.costs.schemas import Money
from pydelity.errors import OutputError
from pydelity.pipeline import current as publication
from pydelity.utils import files


class _Attempt(BaseModel):
    """Identify a possible response without retaining any request content."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    attempt_id: Annotated[str, Field(pattern=r"^[0-9a-f]{32}$")]
    run_id: str
    step: str


class _Receipt(_Attempt):
    """Bind a settled attempt to its exact ledger bytes and rounded amount."""

    row_sha256: Annotated[str, Field(pattern=r"^sha256:[0-9a-f]{64}$")]
    cost_usd: Money | None


class _State(BaseModel):
    """The open requests and completed responses in ledger order."""

    model_config = ConfigDict(extra="forbid", strict=True)
    open_attempts: list[_Attempt]
    receipts: list[_Receipt]
    history_gaps: list[JsonValue]

    def _check(self, ledger: Ledger) -> None:
        """Require an intact history before changing either accounting file."""

        if (
            self.history_gaps
            or ledger.damage
            or len(self.receipts) != len(ledger.entries)
        ):
            raise _uncertain()
        for receipt, row in zip(self.receipts, ledger.entries, strict=True):
            if (
                receipt.attempt_id != row.attempt_id
                or receipt.run_id != row.run_id
                or receipt.step != row.step
                or receipt.cost_usd != row.cost_usd
                or receipt.row_sha256 != ledger._hashes[row.attempt_id]
            ):
                raise _uncertain()


class _Journal:
    """Share the spend guard's lock across admission and response settlement."""

    def __init__(self, *, ledger_path: Path, lock: asyncio.Lock) -> None:
        """Use one journal for all models and steps of this run."""

        self._blocked = False
        self._ledger_path = ledger_path
        self._live: set[str] = set()
        self._lock = lock

    def _change(
        self,
        change: Callable[[_State], None],
        *,
        live: frozenset[str] | None = None,
    ) -> None:
        """Serialize the checked read, any append, and checkpoint replacement."""

        with publication._LEDGER_LOCK:
            if self._blocked:
                raise _uncertain()
            try:
                state = _read(self._ledger_path)
                state._check(read_ledger(self._ledger_path))
                # An abandoned request prevents new sends. Other responses
                # already in flight can still settle against their own IDs.
                if live is not None and live != {
                    item.attempt_id for item in state.open_attempts
                }:
                    raise _uncertain()

                # Once a write begins, an error can leave either file changed.
                self._blocked = True
                change(state)
                _write(ledger_path=self._ledger_path, state=state)
            except OSError:
                raise _uncertain() from None
            self._blocked = False

    @asynccontextmanager
    async def _dispatch(
        self, *, check: Callable[[], None], run_id: str, step: str
    ) -> AsyncGenerator[_Attempt]:
        """Persist a unique intent after reservation and release the lock to send."""

        attempt = _Attempt(attempt_id=secrets.token_hex(16), run_id=run_id, step=step)

        def register(state: _State) -> None:
            """Reserve an ID that has never been used at this root."""

            if attempt.attempt_id in live or any(
                receipt.attempt_id == attempt.attempt_id for receipt in state.receipts
            ):
                raise _uncertain()
            state.open_attempts.append(attempt)

        async with self._lock:
            await asyncio.to_thread(check)
            live = frozenset(self._live)
            canceled = await _wait(asyncio.to_thread(self._change, register, live=live))
            try:
                if canceled is not None:
                    raise canceled
                # The schema or destination may have changed during the sync.
                await asyncio.to_thread(check)
                if self._live != live:
                    raise _uncertain()
            except BaseException:
                await _wait(asyncio.to_thread(self._retire, attempt))
                raise
            self._live.add(attempt.attempt_id)

        try:
            yield attempt
        finally:
            self._live.discard(attempt.attempt_id)

    async def _finish(
        self,
        attempt: _Attempt,
        *,
        append: Callable[[], str] | None = None,
        cost_usd: Decimal | None = None,
    ) -> None:
        """Finish a response or a definitive rejection even during cancellation."""

        def settle(state: _State) -> None:
            """Append before removing the on-disk intent."""

            if attempt not in state.open_attempts:
                raise _uncertain()
            if append is not None:
                digest = append()
                state.receipts.append(
                    _Receipt(
                        attempt_id=attempt.attempt_id,
                        cost_usd=cost_usd,
                        row_sha256=digest,
                        run_id=attempt.run_id,
                        step=attempt.step,
                    )
                )
            state.open_attempts.remove(attempt)

        # A canceled task still owns its hold and any reported usage. Wait for
        # both the writer and its worker before letting another task enter.
        canceled = await _wait(self._lock.acquire())
        try:
            interrupted = await _wait(asyncio.to_thread(self._change, settle))
        finally:
            self._lock.release()
        if canceled is not None:
            raise canceled
        if interrupted is not None:
            raise interrupted

    def _retire(self, attempt: _Attempt) -> None:
        """Close an unsent request while still holding the admission lock."""

        def remove(state: _State) -> None:
            """Remove only this request."""

            state.open_attempts.remove(attempt)

        self._change(remove)


def _distinct(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Reject duplicate checkpoint fields, including escaped spellings."""

    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("Duplicate checkpoint field")
    return values


def _read(ledger_path: Path) -> _State:
    """Read an independent checkpoint without adopting a changed destination."""

    path = ledger_path.with_name(publication._CHECKPOINT)
    stat = publication._check_ledger(path=path, reading=True)
    if stat is None:
        return _State(history_gaps=[], open_attempts=[], receipts=[])
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        descriptor = os.open(flags=flags, path=path)
        with os.fdopen(fd=descriptor, mode="rb") as handle:
            if publication._ledger_version(stat) != publication._ledger_version(
                os.fstat(descriptor)
            ):
                raise _uncertain()
            data = handle.read()
        publication._check_ledger(path=path, reading=True)
        state = _State.model_validate(
            json.loads(
                data.decode("utf-8"),
                object_pairs_hook=_distinct,
                parse_float=Decimal,
                parse_int=Decimal,
            )
        )
    except (OSError, RecursionError, ValueError):
        raise OutputError(
            "Cannot validate cost_state.json. Choose a separate output folder."
        )._for_display() from None
    ids = [item.attempt_id for item in (*state.open_attempts, *state.receipts)]
    if len(set(ids)) != len(ids):
        raise OutputError("Duplicate attempt in cost_state.json.")._for_display()
    return state


def _sync_directory(folder: Path) -> None:
    """Sync directory entries on systems that support directory descriptors."""

    if os.name == "nt":
        return
    descriptor = os.open(flags=os.O_RDONLY | getattr(os, "O_DIRECTORY", 0), path=folder)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _uncertain() -> OutputError:
    """Keep storage details out of diagnostics when recording may have failed."""

    return OutputError(
        "Cannot confirm model spend. Reconcile cost.jsonl and cost_state.json "
        "before sending another request."
    )._for_display()


async def _wait[ResultT](
    operation: Coroutine[Any, Any, ResultT],
) -> asyncio.CancelledError | None:
    """Finish a critical operation and defer cancellation to its caller."""

    task = asyncio.create_task(operation)
    canceled = None
    while not task.done():
        try:
            await asyncio.shield(task)
        except asyncio.CancelledError as error:
            canceled = error
    task.result()
    return canceled


def _write(*, ledger_path: Path, state: _State) -> None:
    """Sync the checkpoint after any ledger append and before allowing a send."""

    path = ledger_path.with_name(publication._CHECKPOINT)
    data = (state.model_dump_json() + "\n").encode("utf-8")
    publication._check_ledger(ledger_path)
    publication._check_ledger(path)
    files.replace_bytes(data=data, path=path)
    _sync_directory(path.parent)
    if _read(ledger_path) != state or not path.exists():
        raise _uncertain()
    publication._check_ledger(ledger_path)
