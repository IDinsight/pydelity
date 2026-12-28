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

from collections import Counter, defaultdict
from collections.abc import Callable, Coroutine
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, Any, Literal

# Third Party Library
from pydantic import BaseModel, ConfigDict, Field, field_validator

# Package Library
from pydelity.costs.ledger import (
    Ledger,
    _distinct,
    _sync_rows,
    append_entry,
    read_ledger,
)
from pydelity.costs.schemas import (
    Accounting,
    AccountingSummary,
    LedgerEntry,
    Money,
    _RunAccounting,
)
from pydelity.errors import OutputError
from pydelity.pipeline import current as publication
from pydelity.utils import files

if TYPE_CHECKING:
    # Package Library
    from pydelity.costs.ledger import _Fragment
    from pydelity.pipeline.schemas import RunRecord

_DIGEST = r"sha256:[0-9a-f]{64}"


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
    proof: Annotated[
        str,
        Field(pattern=rf"^([0-9a-f]{{32}}|{_DIGEST}(/[1-9][0-9]{{0,18}}/{_DIGEST})?)$"),
    ]

    def _restored(self, ledger: Ledger) -> bool:
        """Require the restored response to explain the surviving fragment."""

        if self.reason == "orphan_row":
            return False
        if "/" not in self.proof:
            return self.proof in ledger._hashes

        # The receipt identifies a possible match. Compare the original
        # writer's bytes too, since the cut may belong to a later request.
        expected, length, fragment = self.proof.split("/")
        for row in ledger.entries:
            if ledger._hashes[row.attempt_id] != expected:
                continue
            data = row.model_dump_json().encode("utf-8")
            size = int(length)
            return (
                size < len(data)
                and publication._digest(data) == expected
                and publication._digest(data[:size]) == fragment
            )
        return False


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
    """Retain contrary totals that receipts alone cannot establish.

    A run shortfall counts confirmed responses. A folder shortfall with a
    step records the minimum number of attempts, including unresolved ones
    whose IDs were lost with the checkpoint.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    reason: Literal["run_shortfall", "folder_shortfall"]
    proof: _RunProof

    def _resolved(self, receipts: list[_Receipt]) -> bool:
        """Require proof for this run and step, never a later folder total."""

        if self.reason == "folder_shortfall":
            # A later total cannot recover a lost identity or establish
            # which run an unattributed amount belonged to.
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

    def _accounting(self, ledger: Ledger) -> Accounting:
        """Count confirmed rows once and report contrary evidence separately."""

        result = Accounting(**_empty().model_dump(), by_run={}, by_step={})
        present = set()
        for row in ledger.entries:
            present.add(row.attempt_id)
            _add_response(result=result, row=row)

        for attempt in self.open_attempts:
            if attempt.attempt_id not in present:
                for group in _groups(result, run_id=attempt.run_id, step=attempt.step):
                    group.unresolved_attempts += 1
        self._history(result, present=present)
        return result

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
            elif not gap._restored(ledger):
                pending.append(gap)
        self.history_gaps = pending

    def _history(self, result: Accounting, *, present: set[str]) -> None:
        """Attribute gaps only where a receipt or saved run identifies them."""

        result.history_incomplete = bool(self.history_gaps)
        orphans = {gap.proof for gap in self.history_gaps if gap.reason == "orphan_row"}
        for item in self.receipts:
            missing = item.attempt_id not in present
            if missing or item.attempt_id in orphans:
                for group in _groups(result, run_id=item.run_id, step=item.step):
                    group.history_incomplete = True
                    if missing:
                        group.missing_responses += 1
                        if item.cost_usd is None:
                            group.missing_unpriced_requests += 1
                        else:
                            group.missing_cost_usd += item.cost_usd

        # A run bound can include the same loss as a step or receipt. Apply
        # the specific evidence first. An unattributed folder bound can
        # establish a gap without identifying any missing responses.
        bounds = [
            gap.proof for gap in self.history_gaps if gap.reason == "run_shortfall"
        ]
        for proof in sorted(bounds, key=lambda item: item.step is None):
            _lower_bound(result, proof=proof)

        # Count possible charges only after accounting for all known responses.
        for gap in self.history_gaps:
            if gap.reason == "folder_shortfall" and gap.proof.step is not None:
                _attempt_bound(result, proof=gap.proof)

    def _loss_keys(self, *, tail: "_Fragment | None" = None) -> set[str]:
        """Collect the attempt IDs and row digests of previously recorded losses."""

        keys = set()
        for gap in self.history_gaps:
            if not isinstance(gap, _Gap) or gap.reason == "orphan_row":
                continue
            key, _, fragment = gap.proof.partition("/")
            # The checkpoint is synced before truncation. A restart can see
            # the same fragment again and must keep its original receipt.
            if tail is None or fragment != f"{tail.size}/{tail.digest}":
                keys.add(key)
        return keys

    def _match(self, ledger: Ledger, *, record: "RunRecord | None" = None) -> bool:
        """Keep receipts for missing rows in order across later appends."""

        old = self.history_gaps.copy()
        count = len(self.receipts)
        self._match_rows(ledger)
        if record is not None:
            self._preserve_fragments(record)
        self._clear_restored(ledger)
        self._preserve_tail(ledger, record=record)
        marked = self._loss_keys()
        for receipt in self.receipts:
            key = receipt.attempt_id
            if (
                key not in ledger._hashes
                and key not in marked
                and receipt.row_sha256 not in marked
            ):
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

    def _next_receipt(self, ledger: Ledger) -> _Receipt | None:
        """Find the first new loss after the last complete row in ledger order."""

        missing = self._loss_keys(tail=ledger._fragment)
        following = None
        for receipt in reversed(self.receipts):
            if receipt.attempt_id in ledger._hashes:
                break
            if receipt.attempt_id not in missing and receipt.row_sha256 not in missing:
                following = receipt
        return following

    def _preserve_fragments(self, record: "RunRecord") -> None:
        """Recover proof of discarded fragments before checking restored rows.

        The folder flag alone cannot distinguish a fragment from a separate
        missing response. Only the selected run can supply this evidence.
        """

        for warning in record.warnings:
            if warning.code != "incomplete_accounting":
                continue
            fragments = warning.details.get("history_gaps", [])
            if not isinstance(fragments, list):
                raise _uncertain()
            for item in fragments:
                try:
                    gap = _Gap.model_validate(item)
                except ValueError:
                    raise _uncertain() from None
                if gap.reason != "torn_row":
                    raise _uncertain()
                if gap not in self.history_gaps:
                    self.history_gaps.append(gap)

    def _preserve_history(self, history: Accounting) -> None:
        """Keep earlier evidence in a selected run even after a free rerun.

        If an intent disappears with its checkpoint, its saved count warns
        of incomplete history. A count alone cannot identify an attempt.
        """

        groups: defaultdict[tuple[str, str], list[_Receipt]] = defaultdict(list)
        for receipt in self.receipts:
            groups[receipt.run_id, receipt.step].append(receipt)
        pending = Counter((item.run_id, item.step) for item in self.open_attempts)
        for run_id, run in history.by_run.items():
            for name, step in run.by_step.items():
                proof = _RunProof(
                    cost_usd=step.cost_usd + step.missing_cost_usd,
                    output_folder_unpriced_requests=history.unpriced_requests,
                    output_folder_usd=history.cost_usd,
                    requests=step.requests + step.missing_responses,
                    run_id=run_id,
                    step=name,
                    unpriced_requests=step.unpriced_requests
                    + step.missing_unpriced_requests,
                )
                receipts = groups[run_id, name]
                if not proof._covered(receipts):
                    self._shortfall(_Shortfall(proof=proof, reason="run_shortfall"))
                # Restoring a missing response accounts for that response
                # alone. Only additional receipts can settle open attempts.
                settled = max(0, len(receipts) - proof.requests)
                if pending[run_id, name] + settled < step.unresolved_attempts:
                    # A stopped run must retain this count if the same older
                    # checkpoint is restored again after the refusal.
                    attempts = proof.requests + step.unresolved_attempts
                    self._shortfall(
                        _Shortfall(
                            proof=proof.model_copy(update={"requests": attempts}),
                            reason="folder_shortfall",
                        )
                    )

    def _preserve_record(self, record: "RunRecord") -> None:
        """Compare the last selected record before any of its totals change.

        A missing row already has a gap if its receipt survived. Compare
        against all receipts so that one loss does not create two claims.
        """

        cost = record.cost
        self._preserve_history(cost.accounting)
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
        attributed = [
            step
            for group in cost.accounting.by_run.values()
            for step in group.by_step.values()
        ]
        if (
            max(
                _priced(earlier) + max(cost.run_usd, _priced(run)),
                sum(step.cost_usd for step in attributed),
            )
            < cost.output_folder_usd
            or max(
                _unpriced(earlier) + max(cost.unpriced_requests, _unpriced(run)),
                sum(step.unpriced_requests for step in attributed),
            )
            < cost.output_folder_unpriced_requests
            or (
                cost.accounting.history_incomplete
                and not self.receipts
                and not self.open_attempts
                and not self.history_gaps
            )
        ):
            self._shortfall(_Shortfall(proof=proof, reason="folder_shortfall"))

    def _preserve_tail(self, ledger: Ledger, *, record: "RunRecord | None") -> None:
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
        if tail.attempt_id is None:
            gap = self._short_fragment(ledger, record=record, tail=tail)
        else:
            gap = _Gap(proof=tail.attempt_id, reason="torn_row")
        if gap not in self.history_gaps:
            self.history_gaps.append(gap)

    def _short_fragment(
        self, ledger: Ledger, *, record: "RunRecord | None", tail: "_Fragment"
    ) -> _Gap:
        """Keep a cut before the attempt ID separate from an earlier loss."""

        unknown = _Gap(proof=tail.digest, reason="torn_row")
        receipt = self._next_receipt(ledger)
        if receipt is None or unknown in self.history_gaps:
            return unknown

        # Retain both hashes and the cut position through interrupted repair.
        candidate = _Gap(
            proof=f"{receipt.row_sha256}/{tail.size}/{tail.digest}", reason="torn_row"
        )
        if candidate in self.history_gaps:
            return candidate

        # Consecutive requests to the same agent can start with identical
        # bytes. A response already missing cannot explain a new fragment.
        if record is not None:
            run = record.cost.accounting.by_run.get(receipt.run_id)
            step = run.by_step.get(receipt.step) if run is not None else None
            if step is not None and step.missing_responses:
                return unknown
        return candidate

    def _shortfall(self, gap: _Shortfall) -> None:
        """Keep the original proof when only the enclosing folder totals change."""

        proof = gap.proof
        for saved in self.history_gaps:
            if not isinstance(saved, _Shortfall) or saved.reason != gap.reason:
                continue
            prior = saved.proof
            if prior.step is None and saved.reason == "folder_shortfall":
                if prior == proof:
                    return
            elif (
                prior.run_id == proof.run_id
                and prior.step == proof.step
                and prior.requests >= proof.requests
                and prior.cost_usd >= proof.cost_usd
                and prior.unpriced_requests >= proof.unpriced_requests
            ):
                return
        self.history_gaps.append(gap)


class _Journal:
    """Share the checked history and the admission lock across one operation."""

    def __init__(
        self,
        *,
        ledger_path: Path,
        record: "RunRecord | None" = None,
        repair: bool = True,
    ) -> None:
        """Check the root before replacing any prior record or sending a request."""

        self._blocked = False
        # Progress messages cover only this call's responses for the survey,
        # a page or a break. Earlier charges still count toward the limit.
        self._charges: defaultdict[tuple[str, int | None], list[Decimal | None]] = (
            defaultdict(list)
        )
        self._last, self._ledger = _reconcile(
            ledger_path=ledger_path, record=record, repair=repair
        )
        self._history = self._last._accounting(self._ledger)
        self._ids = {item.attempt_id for item in self._last.receipts}
        self._ids.update(item.attempt_id for item in self._last.open_attempts)
        self._ids.update(
            gap.proof for gap in self._last.history_gaps if isinstance(gap, _Gap)
        )
        self._ledger_path = ledger_path
        self._live: set[str] = set()
        self._lock = asyncio.Lock()
        self._needs_repair = False

    def _admission(self) -> Accounting:
        """Exclude live attempts already covered by their reservations."""

        if self._blocked:
            raise _uncertain()
        # The entry totals include unresolved prior charges. New attempts
        # count as holds until their rows are committed.
        return self._history

    def _append(self, *, attempt: _Attempt, entry: LedgerEntry) -> _Receipt:
        """Remember a synced row even if its checkpoint replacement later fails."""

        if (
            entry.attempt_id != attempt.attempt_id
            or entry.run_id != attempt.run_id
            or entry.step != attempt.step
        ):
            raise _uncertain()
        digest = append_entry(_ledger=self._ledger, entry=entry, path=self._ledger_path)
        self._ledger.entries.append(entry)
        self._ledger._hashes[attempt.attempt_id] = digest
        return _Receipt(
            attempt_id=attempt.attempt_id,
            cost_usd=entry.cost_usd,
            row_sha256=digest,
            run_id=attempt.run_id,
            step=attempt.step,
        )

    def _change(
        self,
        attempt: _Attempt,
        *,
        entry: LedgerEntry | None = None,
        register: bool = False,
    ) -> None:
        """Publish a new checkpoint only after the write and directory sync."""

        with publication._ledger_lock():
            if self._needs_repair:
                # Other requests may already have been sent. Establish the
                # append boundary before settling any of their responses.
                self._last, self._ledger = _reconcile(
                    ledger_path=self._ledger_path, repair=True
                )
                self._needs_repair = False

            pending = self._last.open_attempts.copy()
            if register:
                pending.append(attempt)
            elif attempt in pending:
                pending.remove(attempt)
            else:
                raise _uncertain()

            proposed = self._last.model_copy(update={"open_attempts": pending})
            try:
                if entry is not None:
                    receipt = self._append(attempt=attempt, entry=entry)
                    proposed.receipts = [*self._last.receipts, receipt]
                _write(ledger_path=self._ledger_path, state=proposed)
            except BaseException as error:
                self._blocked = True
                self._needs_repair = True
                if isinstance(error, OSError):
                    raise _uncertain() from None
                raise
            self._last = proposed
            if entry is not None:
                self._charges[entry.step, entry.page_index].append(entry.cost_usd)
                if not self._blocked:
                    _add_response(result=self._history, row=entry)

    async def _finish(
        self, attempt: _Attempt, *, entry: LedgerEntry | None = None
    ) -> None:
        """Settle a response or a definitive rejection even during cancellation."""

        # A canceled task still owns its hold and any reported usage. Wait for
        # both the writer and its worker before letting another task enter.
        canceled = await _wait(self._lock.acquire())
        try:
            # Each dispatch can settle once. After a failed write only the
            # durable files can establish whether this response was recorded.
            if attempt.attempt_id not in self._live:
                raise _uncertain()
            self._live.remove(attempt.attempt_id)
            interrupted = await _wait(
                asyncio.to_thread(self._change, attempt, entry=entry)
            )
        finally:
            self._lock.release()
        if canceled is not None:
            raise canceled
        if interrupted is not None:
            raise interrupted

    def _inspect(self, *, failed: bool) -> tuple[_State, Accounting]:
        """Return the evidence and amounts together, including after a failed write."""

        if not self._blocked:
            return self._last, self._history
        if not self._needs_repair:
            return self._last, self._last._accounting(self._ledger)
        try:
            state, ledger = _reconcile(ledger_path=self._ledger_path, repair=False)
        except OutputError:
            if not failed:
                raise
            # A failed writer can lose access to either destination. Report
            # only the confirmed rows and keep new sends blocked.
            result = self._last._accounting(self._ledger)
            result.history_incomplete = True
            return self._last, result
        return state, state._accounting(ledger)

    async def _register(
        self,
        *,
        check: Callable[[], Coroutine[Any, Any, None]],
        run_id: str,
        step: str,
    ) -> _Attempt:
        """Persist a unique intent while the guard still holds the admission lock."""

        if self._blocked:
            raise _uncertain()
        await check()
        attempt = _Attempt(attempt_id=secrets.token_hex(16), run_id=run_id, step=step)
        if attempt.attempt_id in self._ids or self._blocked:
            raise _uncertain()
        canceled = await _wait(asyncio.to_thread(self._change, attempt, register=True))
        self._ids.add(attempt.attempt_id)
        try:
            if canceled is not None:
                raise canceled
            # Recheck the actual request and consent after waiting for storage.
            await check()
            if self._blocked:
                raise _uncertain()
        except BaseException:
            await _wait(asyncio.to_thread(self._change, attempt))
            raise
        self._live.add(attempt.attempt_id)
        return attempt

    def _release(self, attempt: _Attempt) -> bool:
        """Stop admission when a request ends without a row or rejection."""

        self._live.discard(attempt.attempt_id)
        if (
            attempt in self._last.open_attempts
            and attempt.attempt_id not in self._ledger._hashes
        ):
            self._blocked = True
            return True
        return False


def _add_response(*, result: Accounting, row: LedgerEntry) -> None:
    """Apply a confirmed response to the folder, run and step totals."""

    for group in _groups(result, run_id=row.run_id, step=row.step):
        group.requests += 1
        if row.cost_usd is None:
            group.unpriced_requests += 1
        else:
            group.cost_usd += row.cost_usd


def _attempt_bound(result: Accounting, *, proof: _RunProof) -> None:
    """Carry unresolved attempts forward without inventing IDs or charges."""

    groups = _groups(result, run_id=proof.run_id, step=proof.step)
    known = groups[-1]
    responses = known.requests + known.missing_responses
    lost = max(0, proof.requests - responses - known.unresolved_attempts)
    for group in groups:
        group.history_incomplete = True
        group.unresolved_attempts += lost


def _current() -> _Journal:
    """Use the journal prepared before the operation changed any outputs."""

    journal = publication._journal()
    if journal is None:
        raise RuntimeError("Missing accounting journal")
    return journal


def _empty() -> AccountingSummary:
    """Start a new group before attributing any responses or evidence to it."""

    return AccountingSummary(
        cost_usd=Decimal(0),
        history_incomplete=False,
        missing_cost_usd=Decimal(0),
        missing_responses=0,
        missing_unpriced_requests=0,
        requests=0,
        unpriced_requests=0,
        unresolved_attempts=0,
    )


def _groups(
    result: Accounting, *, run_id: str, step: str | None
) -> tuple[AccountingSummary, ...]:
    """Find each affected subtotal, ending with the most specific one."""

    if run_id not in result.by_run:
        result.by_run[run_id] = _RunAccounting(**_empty().model_dump(), by_step={})
    run = result.by_run[run_id]
    if step is None:
        return result, run
    if step not in result.by_step:
        result.by_step[step] = _empty()
    if step not in run.by_step:
        run.by_step[step] = _empty()
    return result, run, result.by_step[step], run.by_step[step]


def _lower_bound(result: Accounting, *, proof: _RunProof) -> None:
    """Add only the part of a saved run's shortfall still unexplained."""

    groups = _groups(result, run_id=proof.run_id, step=proof.step)
    known = groups[-1]
    missing = max(0, proof.requests - known.requests - known.missing_responses)
    cost = max(Decimal(0), proof.cost_usd - known.cost_usd - known.missing_cost_usd)
    unpriced = max(
        0,
        proof.unpriced_requests
        - known.unpriced_requests
        - known.missing_unpriced_requests,
    )
    for group in groups:
        group.history_incomplete = True
        group.missing_responses += missing
        group.missing_cost_usd += cost
        group.missing_unpriced_requests += unpriced


def _priced(receipts: list[_Receipt]) -> Decimal:
    """Sum only recorded amounts when comparing earlier evidence."""

    return sum(
        (item.cost_usd for item in receipts if item.cost_usd is not None),
        start=Decimal(0),
    )


def _read(ledger_path: Path) -> _State:
    """Read an independent checkpoint without adopting a changed destination."""

    path = ledger_path.with_name(publication._CHECKPOINT)
    if publication._check_ledger(path=path, reading=True) is None:
        return _State(history_gaps=[], open_attempts=[], receipts=[])
    try:
        data = files._checked_bytes(path)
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

    with publication._ledger_lock():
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
            # The synced file now ends at a complete line boundary.
            ledger = Ledger(_hashes=ledger._hashes, damage=None, entries=ledger.entries)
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
