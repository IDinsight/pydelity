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
from typing import TYPE_CHECKING, Annotated, Any, Literal

# Third Party Library
from pydantic import BaseModel, ConfigDict, Field, field_validator

# Package Library
from pydelity.costs.ledger import Ledger, _distinct, _sync_rows, read_ledger
from pydelity.costs.schemas import LedgerEntry, Money
from pydelity.errors import OutputError
from pydelity.pipeline import current as publication
from pydelity.utils import files

if TYPE_CHECKING:
    # Package Library
    from pydelity.pipeline.schemas import RunRecord


class _Attempt(BaseModel):
    """Identify a possible response without retaining any request content."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    attempt_id: Annotated[str, Field(pattern=r"^[0-9a-f]{32}$")]
    run_id: str
    step: str


class _Gap(BaseModel):
    """Refer to an unmatched receipt, an orphan row or a torn fragment."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    reason: Literal["missing_row", "orphan_row", "torn_row"]
    proof: Annotated[str, Field(pattern=r"^([0-9a-f]{32}|sha256:[0-9a-f]{64})$")]


class _Receipt(_Attempt):
    """Bind a settled attempt to its exact ledger bytes and rounded amount."""

    row_sha256: Annotated[str, Field(pattern=r"^sha256:[0-9a-f]{64}$")]
    cost_usd: Money | None

    def _matches(self, *, digest: str, row: LedgerEntry) -> bool:
        """Compare both the literal bytes and the facts recorded independently."""

        return (
            self.row_sha256 == digest
            and self.run_id == row.run_id
            and self.step == row.step
            and self.cost_usd == row.cost_usd
        )


class _RunProof(BaseModel):
    """Keep the saved lower bounds without any PDF or request content."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    run_id: str
    step: str | None
    requests: Annotated[int, Field(ge=0)]
    cost_usd: Money
    unpriced_requests: Annotated[int, Field(ge=0)]
    output_folder_usd: Money
    output_folder_unpriced_requests: Annotated[int, Field(ge=0)]

    def _covered(self, receipts: list[_Receipt]) -> bool:
        """Require the recorded count and both kinds of spend in the same run."""

        return (
            len(receipts) >= self.requests
            and _priced(receipts) >= self.cost_usd
            and _unpriced(receipts) >= self.unpriced_requests
        )

    @field_validator(
        "requests",
        "unpriced_requests",
        "output_folder_unpriced_requests",
        mode="before",
    )
    @classmethod
    def _count(cls, value: object) -> object:
        """Accept integer counts from the exact decimal checkpoint decoder."""

        if isinstance(value, Decimal) and value.as_tuple().exponent == 0:
            return int(value)
        return value


class _Shortfall(BaseModel):
    """Retain contrary totals that receipts alone cannot establish."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    reason: Literal["run_shortfall", "folder_shortfall"]
    proof: _RunProof

    def _resolved(self, receipts: list[_Receipt]) -> bool:
        """Require proof for this run and step, never a later folder total."""

        if self.reason == "folder_shortfall":
            # Only restoring the independent history can resolve a lower
            # bound with no attributable run.
            return False
        return self.proof._covered(
            [
                item
                for item in receipts
                if item.run_id == self.proof.run_id
                and (self.proof.step is None or item.step == self.proof.step)
            ]
        )


class _State(BaseModel):
    """The open requests and completed responses in ledger order."""

    model_config = ConfigDict(extra="forbid", strict=True)
    open_attempts: list[_Attempt]
    receipts: list[_Receipt]
    history_gaps: list[_Gap | _Shortfall]

    def _clear_restored(self, ledger: Ledger) -> None:
        """Clear only gaps explained by returning rows or independent receipts."""

        if not self.history_gaps:
            return
        orphans = {gap.proof for gap in self.history_gaps if gap.reason == "orphan_row"}
        verified = [item for item in self.receipts if item.attempt_id not in orphans]
        pending: list[_Gap | _Shortfall] = []
        for gap in self.history_gaps:
            if isinstance(gap, _Shortfall):
                if not gap._resolved(verified):
                    pending.append(gap)
            elif gap.reason == "orphan_row" or gap.proof not in ledger._hashes:
                pending.append(gap)
        self.history_gaps = pending

    def _incomplete(self, live: frozenset[str] = frozenset()) -> bool:
        """Exclude requests already covered by active reservations."""

        return bool(self.history_gaps) or any(
            item.attempt_id not in live for item in self.open_attempts
        )

    def _match(self, ledger: Ledger, *, record: "RunRecord | None" = None) -> bool:
        """Keep receipts for missing rows in order across later appends."""

        old = self.history_gaps.copy()
        count = len(self.receipts)
        self._match_rows(ledger)
        self._clear_restored(ledger)
        self._preserve_tail(ledger)
        marked = {
            gap.proof
            for gap in self.history_gaps
            if isinstance(gap, _Gap) and gap.reason != "orphan_row"
        }
        for receipt in self.receipts:
            key = receipt.attempt_id
            if key not in ledger._hashes and key not in marked:
                self.history_gaps.append(_Gap(proof=key, reason="missing_row"))
        if record is not None:
            self._preserve_record(record)
        return len(self.receipts) != count or self.history_gaps != old

    def _match_rows(self, ledger: Ledger) -> None:
        """Bind every intact row, marking any without independent evidence."""

        attempts = {item.attempt_id: item for item in self.open_attempts}
        positions = {item.attempt_id: i for i, item in enumerate(self.receipts)}
        # Merge from the end so an additional row follows all earlier
        # receipts, even those whose rows have disappeared.
        before = len(self.receipts)
        merged: list[_Receipt] = []
        for row in reversed(ledger.entries):
            key = row.attempt_id
            digest = ledger._hashes[key]
            if key in positions:
                index = positions[key]
                if index >= before or not self.receipts[index]._matches(
                    digest=digest, row=row
                ):
                    raise _uncertain()
                merged.extend(reversed(self.receipts[index:before]))
                before = index
                continue
            attempt = attempts.pop(key, None)
            if attempt is None:
                # A new receipt protects these bytes on the next call. It
                # cannot establish what else the lost checkpoint contained.
                self.history_gaps.append(_Gap(proof=key, reason="orphan_row"))
            elif attempt.run_id != row.run_id or attempt.step != row.step:
                raise _uncertain()
            receipt = _Receipt(
                attempt_id=key,
                cost_usd=row.cost_usd,
                row_sha256=digest,
                run_id=row.run_id,
                step=row.step,
            )
            merged.append(receipt)
        merged.extend(reversed(self.receipts[:before]))
        merged.reverse()
        self.receipts = merged
        self.open_attempts = list(attempts.values())

    def _preserve_record(self, record: "RunRecord") -> None:
        """Compare the last selected record before any of its totals change.

        A missing row already has a gap if its receipt survived. Compare
        against all receipts so that one loss does not create two claims.
        """

        cost = record.cost
        run = [item for item in self.receipts if item.run_id == record.run_id]
        steps = {step.name: step for step in record.steps}
        for name in sorted(steps.keys() | cost.by_step.keys()):
            step = steps.get(name)
            proof = _RunProof(
                cost_usd=max(
                    cost.by_step.get(name, Decimal(0)),
                    step.cost_usd if step else Decimal(0),
                ),
                output_folder_unpriced_requests=cost.output_folder_unpriced_requests,
                output_folder_usd=cost.output_folder_usd,
                requests=step.requests if step else 0,
                run_id=record.run_id,
                step=name,
                unpriced_requests=step.unpriced_requests if step else 0,
            )
            if not proof._covered([item for item in run if item.step == name]):
                self._shortfall(_Shortfall(proof=proof, reason="run_shortfall"))

        proof = _RunProof(
            cost_usd=cost.run_usd,
            output_folder_unpriced_requests=cost.output_folder_unpriced_requests,
            output_folder_usd=cost.output_folder_usd,
            requests=sum(step.requests for step in record.steps),
            run_id=record.run_id,
            step=None,
            unpriced_requests=cost.unpriced_requests,
        )
        # Step bounds already cover their own shortfalls. The run can
        # provide additional evidence for steps missing from its summary.
        if not proof._covered(run) and (
            cost.run_usd > sum(cost.by_step.values(), start=Decimal(0))
            or cost.unpriced_requests
            > sum(step.unpriced_requests for step in record.steps)
        ):
            self._shortfall(_Shortfall(proof=proof, reason="run_shortfall"))
        # A folder bound can also describe an earlier run we cannot inspect.
        # Later spending cannot settle an unidentified loss.
        earlier = [item for item in self.receipts if item.run_id != record.run_id]
        if (
            _priced(earlier) + max(cost.run_usd, _priced(run)) < cost.output_folder_usd
            or _unpriced(earlier) + max(cost.unpriced_requests, _unpriced(run))
            < cost.output_folder_unpriced_requests
        ):
            self._shortfall(_Shortfall(proof=proof, reason="folder_shortfall"))

    def _preserve_tail(self, ledger: Ledger) -> None:
        """Keep attributable intents open and record any other torn boundary."""

        tail = ledger._fragment
        if tail is None:
            return
        if tail.attempt_id in ledger._hashes:
            raise _uncertain()
        for item in (*self.open_attempts, *self.receipts):
            if item.attempt_id == tail.attempt_id:
                if tail.run_id not in (None, item.run_id) or tail.step not in (
                    None,
                    item.step,
                ):
                    raise _uncertain()
                if not isinstance(item, _Receipt):
                    return
                break
        # The receipt remains independent proof even if the cut precedes
        # the ID. Never infer which open request produced a short fragment.
        proof = tail.attempt_id or tail.digest
        if tail.attempt_id is None and self.receipts:
            last = self.receipts[-1].attempt_id
            if last not in ledger._hashes:
                proof = last
        gap = _Gap(proof=proof, reason="torn_row")
        if gap not in self.history_gaps:
            self.history_gaps.append(gap)

    def _shortfall(self, gap: _Shortfall) -> None:
        """Retain the original proof across multiple calls using the same record."""

        if gap not in self.history_gaps:
            self.history_gaps.append(gap)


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
        run_id: str | None = None,
    ) -> None:
        """Serialize the checked read, any append, and checkpoint replacement."""

        with publication._LEDGER_LOCK:
            if self._blocked:
                raise _uncertain()
            try:
                state, _ = _reconcile(ledger_path=self._ledger_path, repair=True)
                # A request abandoned during this run still stops new sends.
                # Other live requests can finish against their own IDs.
                if live is not None and live != {
                    item.attempt_id
                    for item in state.open_attempts
                    if item.run_id == run_id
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

            if any(
                item.attempt_id == attempt.attempt_id
                for item in (*state.open_attempts, *state.receipts)
            ) or any(gap.proof == attempt.attempt_id for gap in state.history_gaps):
                raise _uncertain()
            state.open_attempts.append(attempt)

        async with self._lock:
            await asyncio.to_thread(check)
            live = frozenset(self._live)
            canceled = await _wait(
                asyncio.to_thread(self._change, register, live=live, run_id=run_id)
            )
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


def _priced(receipts: list[_Receipt]) -> Decimal:
    """Sum only recorded amounts when comparing earlier evidence."""

    return sum(
        (item.cost_usd for item in receipts if item.cost_usd is not None),
        start=Decimal(0),
    )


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
    receipts = {item.attempt_id for item in state.receipts}
    if any(
        isinstance(gap, _Gap) and gap.reason != "torn_row" and gap.proof not in receipts
        for gap in state.history_gaps
    ):
        raise _uncertain()
    return state


def _reconcile(
    *, ledger_path: Path, record: "RunRecord | None" = None, repair: bool
) -> tuple[_State, Ledger]:
    """Match the durable pair without resending or reconstructing a request.

    Read-only callers derive the same receipts and gaps without writing them.
    A writer syncs complete responses before saving the checkpoint. Only then
    can it discard a recognized fragment or supply a missing newline.
    """

    with publication._LEDGER_LOCK:
        state = _read(ledger_path)
        ledger = read_ledger(
            first_attempts={
                item.attempt_id for item in (*state.open_attempts, *state.receipts)
            },
            path=ledger_path,
        )
        changed = state._match(ledger, record=record)
        if repair and (changed or ledger.damage or ledger._separator):
            try:
                with _sync_rows(ledger=ledger, path=ledger_path):
                    _write(ledger_path=ledger_path, state=state)
            except OSError:
                raise _uncertain() from None
        return state, ledger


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


def _unpriced(receipts: list[_Receipt]) -> int:
    """Count responses with unknown prices separately from free responses."""

    return sum(item.cost_usd is None for item in receipts)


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
