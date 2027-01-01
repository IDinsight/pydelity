"""Bind a call's published outputs to the opened PDF and its recovery permission.

Async tasks and worker threads inherit the call's context. The lock serializes
file replacement and index updates within that call.
"""

# Standard Library
import asyncio
import hashlib
import json
import os
import re

from collections import Counter
from collections.abc import Generator, Iterable
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from pathlib import Path
from stat import S_ISDIR, S_ISREG
from threading import RLock
from typing import TYPE_CHECKING, Annotated, Any, TypedDict

# Third Party Library
from pydantic import BaseModel, ConfigDict, Field, JsonValue

# Package Library
from pydelity.assembling.schemas import (
    ChainAnswerFile,
    DecisionAnswerFile,
    DocumentFile,
    OutlineAnswerFile,
    PlainAnswerFile,
)
from pydelity.errors import AssemblyError, ConfigError, OutputError, PdfError
from pydelity.extracting import rendering
from pydelity.extracting.schemas import PageFile
from pydelity.projecting.schemas import WindowAnswerFile, WindowInputs
from pydelity.proposing import validators as schema_rules
from pydelity.proposing.schemas import (
    MappingAnswerFile,
    ProposalAnswerFile,
    SchemaNotesFile,
)
from pydelity.report.schemas import ReportManifest
from pydelity.surveying.schemas import PdfFacts, PdfSurvey
from pydelity.translating.schemas import TranslationAnswerFile
from pydelity.utils import answers, coroutines, files
from pydelity.utils.fingerprints import (
    _Completed,
    _Origin,
    _Outcome,
    _Producer,
    _RequestInputs,
    _Review,
    fingerprint,
    prompt_hash,
)
from pydelity.utils.pdf import (
    PdfInfo,
    PdfRange,
    _read_snapshot,
    _Snapshot,
    _snapshot_sha256,
    _transport_sha256,
)
from pydelity.utils.visibility import _visibility_sha256
from pydelity.verifying.schemas import BreakFile

if TYPE_CHECKING:
    # Package Library
    from pydelity.assembling.assembly import (
        PlannedDecision,
        PlannedOutline,
        _Joined,
        _Layout,
    )
    from pydelity.assembling.replay import PlannedChain
    from pydelity.assembling.wording import CheckedBatch
    from pydelity.costs.accounting import _Journal
    from pydelity.projecting.projection import (
        PlannedWindow,
        _MappedWindows,
        _Projection,
    )
    from pydelity.proposing.domain_schema import SchemaPlan
    from pydelity.proposing.prompts import EvidencePack
    from pydelity.translating.translation import _Wording
    from pydelity.verifying.verification import PlannedBreak

_ANSWER_FILE = re.compile(flags=re.IGNORECASE, pattern=r"[a-z]+-[0-9a-f]{16}\.json")
_ANSWER_TYPES: "dict[str, type[_AnswerFile]]" = {
    "chain": ChainAnswerFile,
    "decision": DecisionAnswerFile,
    "mapping": MappingAnswerFile,
    "outline": OutlineAnswerFile,
    "plain": PlainAnswerFile,
    "proposal": ProposalAnswerFile,
    "translation": TranslationAnswerFile,
    "window": WindowAnswerFile,
}
_ANSWER_FOLDERS = ("assembly", "projection", "schema", "translation")
_CHECKPOINT = "cost_state.json"
_DIGEST = re.compile("[0-9a-f]{64}")
_FOLDERS = (
    *_ANSWER_FOLDERS,
    "figures",
    "page_breaks",
    "pages",
    "report",
    "report/pages",
)
_GENERATED = re.compile(
    r"(?:pages/[0-9]{4,}\.json|page_breaks/[0-9]{4,}-[0-9]{4,}\.json"
    r"|figures/p[0-9]{4,}-[0-9]{3,}\.png|report/pages/[0-9]{4,}\.jpg"
    r"|(?:assembly/(?:chain|decision|outline|plain)|schema/(?:proposal|mapping)"
    r"|projection/window|translation/(?:plain|translation))-[0-9a-f]{16}\.json)"
)
_INDEX = "current.json"
_LEDGER = "cost.jsonl"
# Serialize the ledger and checkpoint across worker threads.
_LEDGER_LOCK = RLock()
_NEUTRAL = ("pdf_facts.json", "pdf_survey.json")
_PAIR = ("domain.json", "domain_coverage.json")
_REPORT_INPUTS = ("report/manifest.json", "run.json")
_RESULT_FILES = (
    "document.json",
    "report.html",
    "report/manifest.json",
    "run.json",
    "schema_notes.json",
    "schema_proposed.json",
    *_PAIR,
)
_SCHEMA_OUTPUTS = ("schema_notes.json", *_PAIR)
_SHARED = (_CHECKPOINT, _LEDGER, "uploads.json")
# The answers that a PDF request can still give when it falls back to text.
_TEXT_ANSWERS = {"mapper": "mapping", "outliner": "outline", "proposer": "proposal"}
type _AnswerFile = (
    ChainAnswerFile
    | DecisionAnswerFile
    | MappingAnswerFile
    | OutlineAnswerFile
    | PlainAnswerFile
    | ProposalAnswerFile
    | TranslationAnswerFile
    | WindowAnswerFile
)
type _Result = _AnswerFile | BreakFile | PageFile | PdfSurvey
type _Hash = Annotated[str, Field(pattern=r"^sha256:[a-f0-9]{64}$")]
type _PdfHash = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
type _PlainHashes = dict[_Hash, _Hash]
_Retained = TypedDict(
    "_Retained",
    {
        "document.json": tuple[_Hash] | tuple[_Hash, _Hash],
        "run.json": tuple[_PdfHash, _Hash],
        "translation": _PlainHashes | tuple[_PlainHashes, _PlainHashes],
    },
    total=False,
)


@dataclass(frozen=True)
class _Content:
    """Keep the exact bytes and digest together, independently of publication."""

    data: bytes = field(repr=False)
    sha256: str

    @classmethod
    def _from_bytes(cls, data: bytes) -> "_Content":
        """Hash saved or newly serialized bytes once."""

        return cls(data=data, sha256=_digest(data))


@dataclass(frozen=True)
class _Input:
    """Protect the supplied name and its target from output operations."""

    label: str
    path: Path
    resolved: Path

    def matches(self, *, path: Path, stat: os.stat_result | None) -> bool:
        """Include hard links and other aliases of an existing input."""

        if path in (self.path, self.resolved):
            return True
        if stat is None:
            return False
        source = _stat(self.resolved)
        return source is not None and os.path.samestat(s1=source, s2=stat)


class _Output(BaseModel):
    """Identify the input and exact bytes of one saved output."""

    model_config = ConfigDict(extra="forbid", strict=True)
    dependencies: dict[str, _Hash]
    fingerprint: _Hash
    proposal_sha256: _Hash | None
    requests: list[_Producer | _Review]
    sha256: _Hash

    def _admission(self, name: str) -> tuple[str, str]:
        """Tie a planner's approval to the precise records it read."""

        return name, fingerprint(self.model_dump(mode="json"))

    def _history(self, *, name: str, result: _Result) -> list[_Review | None]:
        """Keep unproven reviews separate from proven producers."""

        active = _ACTIVE.get()
        if active is None:
            raise RuntimeError("Missing publication session.")
        index = active.indexes[active.selected]
        origin = _origin(index=index, key=self.fingerprint, name=name)
        label = active.targets.get(self.fingerprint)
        # Each caller has matched the file hash. Equal bytes can still have
        # different dependencies, target labels or ordered request records.
        key = prompt_hash(origin, label, self)
        if key not in active.histories:
            records = answers._records(
                completed=None,
                label=label,
                outcomes=_outcomes(origin=origin, result=result),
                previous=self.requests,
            )
            active.histories[key] = tuple(records)
        return list(active.histories[key])

    def suspended_fingerprint(self, name: str) -> str:
        """Identify an unpublished report asset kept for safe replacement."""

        return fingerprint([name, self.sha256, None])


class _Pending(BaseModel):
    """Keep the intended destination and bytes under the exact temporary name."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    file: str
    sha256: _Hash


class _Replacement(BaseModel):
    """Keep both possible contents of a destination until publication commits."""

    model_config = ConfigDict(extra="forbid", strict=True)
    previous: _Output | None
    intended: _Output


class _Index(BaseModel):
    """Bind published outputs and retained inputs to one PDF and permission."""

    model_config = ConfigDict(extra="forbid", strict=True)
    pdf_sha256: _PdfHash
    recover_obscured: bool
    candidates: dict[str, _Output]
    outputs: dict[str, _Output]
    replacements: dict[str, _Replacement]
    # These records can authorize a write or cleanup, never a read.
    owned_files: dict[str, _Hash]
    pending_writes: dict[str, _Pending]
    # Keep the identities needed for accounting and for matching plain
    # versions after withdrawal. None of these hashes publishes a result.
    dependencies: _Retained = Field(
        default_factory=_Retained, exclude_if=lambda hashes: not hashes
    )
    # Retain the canonical digest, issuing PDF and write proof on withdrawal.
    # A pending replacement has its own exact byte hash until the rename.
    proposal_sha256: tuple[_Hash, ...] = Field(
        default=(), exclude_if=lambda hashes: not hashes, max_length=3
    )

    def _lookup(self, name: str) -> _Output | None:
        """Allow only planners to consult a suspended result."""

        active = _ACTIVE.get()
        if active is None or active.inspecting:
            return self.outputs.get(name)
        return self.outputs.get(name) or self.candidates.get(name)

    def _plain_hashes(self) -> _PlainHashes:
        """Read source links only after resolving any interrupted replacement."""

        links = self.dependencies.get("translation", {})
        if isinstance(links, tuple):
            raise OutputError(
                "Unresolved document replacement in current.json."
            )._for_display()
        return links

    def _record_owner(self, *, name: str, sha256: str) -> None:
        """Keep a suspended page's crop link with the proven rename.

        A new reading can reuse a crop name for different geometry. Only
        transfer an existing link from its recorded owner. Publication still
        checks the image recipe against the selected page.
        """

        previous = self.owned_files.get(name)
        self.owned_files[name] = sha256
        if not name.startswith("figures/p") or previous is None:
            return

        number = name.removeprefix("figures/p").partition("-")[0]
        page = self.candidates.get(f"pages/{number}.json")
        if page is not None and page.dependencies.get(name) == previous:
            page.dependencies[name] = sha256

    def _recover_document(self, *, renamed: bool) -> None:
        """Keep the document hash and plain answers from the same file."""

        hashes = self.dependencies.get("document.json")
        if hashes is None or len(hashes) == 1:
            return
        side = 0 if renamed else 1
        self.dependencies["document.json"] = (hashes[side],)
        links = self.dependencies.pop("translation", None)
        if isinstance(links, tuple) and links[side]:
            self.dependencies["translation"] = links[side]

    def _replace_document(
        self, *, intended: _PlainHashes, replacement: _Output
    ) -> None:
        """Record both sets of source links until the document write commits."""

        previous = self._plain_hashes()
        prior = self.dependencies["document.json"][0]
        # Both pairs put the intended version first. An empty map on either
        # side means that version no longer holds any plain answers.
        self.dependencies["document.json"] = (replacement.sha256, prior)
        if intended or previous:
            self.dependencies["translation"] = (intended, previous)

    def _retain_dependencies(self, removed: set[str]) -> None:
        """Keep evidence for accounting and translation when results are hidden."""

        if "run.json" in removed:
            self.dependencies.update(_retained_run(self))
        if "document.json" in removed:
            self.dependencies["document.json"] = (self.outputs["document.json"].sha256,)


@dataclass
class _Session:
    """Keep the decision local to one call, including concurrent page writes."""

    direct: bool | None
    neutral: bool
    admitted: set[tuple[str, str]] = field(default_factory=set)
    asset_hashes: dict[Path, str] = field(default_factory=dict)
    binary_hashes: dict[Path, str] = field(default_factory=dict)
    # Keep the last committed bytes separate from in-progress changes such
    # as the first half of a domain and coverage pair.
    bindings: dict[Path, bytes] = field(default_factory=dict, repr=False)
    batches: dict[str, "CheckedBatch[PlainAnswerFile | TranslationAnswerFile]"] = field(
        default_factory=dict, repr=False
    )
    break_plans: dict[str, "PlannedBreak"] = field(default_factory=dict, repr=False)
    chain_origins: dict[str, dict[str, str]] = field(default_factory=dict)
    chain_plans: dict[str, "PlannedChain"] = field(default_factory=dict, repr=False)
    checked_evidence: dict[str, bool] = field(default_factory=dict)
    checked_notes: dict[str, SchemaNotesFile] = field(default_factory=dict, repr=False)
    checked_pages: dict[int, PageFile] = field(default_factory=dict, repr=False)
    completed: dict[_RequestInputs, _Completed] = field(
        default_factory=dict, repr=False
    )
    contents: dict[Path, _Content] = field(default_factory=dict, repr=False)
    decision_plans: dict[str, "PlannedDecision"] = field(
        default_factory=dict, repr=False
    )
    documents: dict[str, DocumentFile] = field(default_factory=dict, repr=False)
    histories: dict[str, tuple[_Review | None, ...]] = field(
        default_factory=dict, repr=False
    )
    indexes: dict[Path, _Index] = field(default_factory=dict)
    inputs: list[_Input] = field(default_factory=list, repr=False)
    inspecting: bool = False
    joins: dict[str, "_Joined"] = field(default_factory=dict, repr=False)
    journal: "_Journal | None" = field(default=None, repr=False)
    layouts: dict[str, "_Layout"] = field(default_factory=dict, repr=False)
    lock: RLock = field(default_factory=RLock)
    mapped: dict[str, "_MappedWindows"] = field(default_factory=dict, repr=False)
    outline_origins: dict[str, str] = field(default_factory=dict)
    outline_plans: dict[str, "PlannedOutline"] = field(default_factory=dict, repr=False)
    overwrite: bool = False
    pending_plain: dict[str, str] = field(default_factory=dict)
    preview_facts: tuple[PdfFacts, str] | None = field(default=None, repr=False)
    preview_pages: dict[Path, str] = field(default_factory=dict)
    projections: dict[str, "_Projection"] = field(default_factory=dict, repr=False)
    proposal: schema_rules._SchemaFile | None = field(default=None, repr=False)
    renamed: set[Path] = field(default_factory=set)
    report_installed: bool = False
    root: Path = field(init=False)
    schema_notes: dict[str, SchemaNotesFile] = field(default_factory=dict, repr=False)
    schema_origins: dict[str, str] = field(default_factory=dict)
    schema_packs: dict[str, "EvidencePack"] = field(default_factory=dict, repr=False)
    schema_plans: dict[str, "SchemaPlan"] = field(default_factory=dict, repr=False)
    selected: Path = field(init=False)
    submissions: dict[tuple[type[BaseModel], str], tuple[BaseModel, dict[str, Any]]] = (
        field(default_factory=dict, repr=False)
    )
    supplied: _Input | None = None
    survey_source: Path | None = None
    targets: dict[str, str] = field(default_factory=dict)
    source: _Snapshot | None = field(default=None, repr=False)
    uncertain: set[Path] = field(default_factory=set)
    window_origins: dict[str, str] = field(default_factory=dict)
    window_plans: dict[str, "PlannedWindow"] = field(default_factory=dict, repr=False)
    wording: dict[str, "_Wording"] = field(default_factory=dict, repr=False)

    def _forget(self, path: Path) -> None:
        """Drop the selected content after removal or an uncertain rename."""

        self.contents.pop(path, None)
        self.binary_hashes.pop(path, None)
        if path == self.selected / "schema_proposed.json":
            self.proposal = None
        if path == self.selected / "report.html":
            self.report_installed = False

    def _remember(self, *, content: _Content, path: Path) -> None:
        """Keep JSON for later consumers and only hashes for images and remnants."""

        if path.suffix == ".json":
            self.contents[path] = content
        else:
            self.binary_hashes[path] = content.sha256


_ACTIVE = ContextVar[_Session | None]("pydelity_results", default=None)


async def _acquire(
    path: Path, *, config_path: Path | None = None, schema: Path | None = None
) -> _Snapshot:
    """Capture the call's only PDF before opening any output.

    Parameters
    ----------
    path
        The selected PDF.
    config_path
        The file used to load the settings, if any.
    schema
        The supplied schema, if any.

    Returns
    -------
    _Snapshot
        The same immutable source used by the call's workers.
    """

    active = _ACTIVE.get()
    if active is None or active.inspecting or active.source is not None:
        raise RuntimeError("PDF acquisition requires a new output session")
    active.inputs = [
        _Input(label=label, path=item, resolved=item.resolve())
        for label, item in (
            ("PDF", path),
            ("configuration", config_path),
            ("schema", schema),
        )
        if item is not None
    ]
    active.source = await coroutines._wait_for_worker(
        asyncio.to_thread(_read_snapshot, path)
    )
    return active.source


def _admit_answer(
    *, file: MappingAnswerFile | ProposalAnswerFile | WindowAnswerFile, path: Path
) -> bool:
    """Admit the selected submission under its current request records."""

    try:
        content = _read_result(path=path, validate=True)
        saved, _ = _answer_data(
            data=content.data, digest=content.sha256, model_type=type(file)
        )
        return prompt_hash(saved) == prompt_hash(file) and matches(
            content=content, model=saved, path=path
        )
    except (FileNotFoundError, ValueError):
        return False


def _answer_data[AnswerT: BaseModel](
    *, data: bytes, digest: str, model_type: type[AnswerT]
) -> tuple[AnswerT, dict[str, Any]]:
    """Decode verified schema and window bytes once. Check request proof separately."""

    active = _ACTIVE.get()
    key = model_type, digest
    if active is not None and key in active.submissions:
        saved, value = active.submissions[key]
        if isinstance(saved, model_type):
            return saved, value

    answer = model_type.model_validate_json(data, strict=True)
    value = json.loads(data)
    if active is not None:
        active.submissions[key] = answer, value
    return answer, value


def _answer_paths(*, folder: Path, kind: str) -> list[Path]:
    """Inspect only linked answers. Planners may also choose other proven work."""

    active = _ACTIVE.get()
    if active is None or folder.parent != active.selected:
        return []
    if active.inspecting:
        result = "domain.json" if kind == "window" else "schema_notes.json"
        entry = active.indexes[active.selected].outputs.get(result)
        if entry is None:
            return []
        paths = (active.selected / name for name in entry.dependencies)
    else:
        paths = iter(_answers(folder))
    return sorted(
        path
        for path in paths
        if path.parent == folder and path.name.startswith(f"{kind}-")
    )


def _answers(folder: Path) -> dict[Path, _Output]:
    """List indexed answers directly in this step's selected folder."""

    active = _ACTIVE.get()
    if (
        active is None
        or active.inspecting
        or folder.parent != active.selected
        or folder.name not in _ANSWER_FOLDERS
    ):
        return {}
    index = active.indexes[active.selected]
    return {
        active.selected / name: entry
        for name, entry in (index.outputs | index.candidates).items()
        if Path(name).parent == Path(folder.name)
    }


def _attachment_bytes(pdf: PdfInfo | PdfRange) -> bytes:
    """Get the verified buffer for an upload, replacement or request.

    Parameters
    ----------
    pdf
        The original PDF or its retained in-memory cut.

    Returns
    -------
    bytes
        The bytes for this send. A standalone caller must verify any new read.

    Raises
    ------
    PdfError
        If the selected PDF or range changed after acquisition.
    """

    original = pdf.source if isinstance(pdf, PdfRange) else pdf
    source = _source(original.path)
    if source is None:
        source = _read_snapshot(original.path)
    data = source._checked_bytes(original)
    return pdf._checked_bytes() if isinstance(pdf, PdfRange) else data


def _bind_index(*, active: _Session, digest: str, folder: Path) -> None:
    """Keep ownership proof separate from results for the selected PDF."""

    authorized = folder != active.root
    # A missing neutral input can invalidate the root report even when
    # the call publishes its page results in a separate directory.
    index = _index(active=active, authorized=authorized, folder=folder)
    if index is None:
        active.indexes[folder] = _Index(
            candidates={},
            outputs={},
            owned_files={},
            pdf_sha256=digest,
            pending_writes={},
            recover_obscured=authorized,
            replacements={},
        )
        return

    # A completed rename belongs to the binding that recorded the write.
    # Keep the old report identifiable until the first actual replacement.
    active.indexes[folder] = index
    shared = ()
    if folder != active.selected and index.pdf_sha256 == digest:
        shared = tuple(name for name in _NEUTRAL if name in index.replacements)
    renamed = _recover_writes(
        folder=folder, index=index, shared=("uploads.json", *shared)
    )
    if index.pdf_sha256 == digest:
        names = tuple(index.replacements) if folder == active.selected else shared
        if names:
            _recover_replacements(
                folder=folder, index=index, names=names, renamed=renamed
            )
        return
    # Leave unresolved remnants on disk under the old PDF. Their records
    # cannot authorize a later cleanup or rename for the new PDF.
    index.pending_writes.clear()
    index.proposal_sha256 = _schema_hashes(index)
    index.candidates.clear()
    index.replacements.clear()
    index.dependencies = _retained_run(index)
    index.pdf_sha256 = digest
    index.outputs = {
        name: entry
        for name, entry in index.outputs.items()
        if _is_asset(name) and name != "report.html"
    }
    for name in index.outputs:
        _suspend_asset(index=index, name=name)


def _break_links(value: dict[str, Any]) -> dict[str, str]:
    """Bind each side of a judgment to the page it names."""

    links = {}
    for side in ("earlier", "later"):
        index = value[f"{side}_page_index"]
        page = value["inputs"][side]
        if page["page_index"] != index:
            raise ValueError("Unexpected break page.")
        links[f"pages/{index:04d}.json"] = page["page_file_sha256"]
    return links


def _batch_plans() -> dict[
    str, "CheckedBatch[PlainAnswerFile | TranslationAnswerFile]"
]:
    """Share checked wording until the batch or its evidence changes."""

    active = _ACTIVE.get()
    return active.batches if active is not None else {}


def _break_plans() -> dict[str, "PlannedBreak"]:
    """Share the rechecked judgments for one set of inputs within a call."""

    active = _ACTIVE.get()
    return active.break_plans if active is not None else {}


def _can_recover(name: str) -> bool:
    """Include only files that have a planner to validate the saved inputs."""

    return name == "pdf_facts.json" or _can_suspend(name) or _is_answer(name)


def _can_share(*, active: _Session, path: Path) -> bool:
    """Fill a vacant root path only when its neutral inputs still match.

    A child can have its own valid measurements even after the ordinary
    copy is lost. In that case keep the new survey in the child alone.
    """

    if path.exists():
        return False
    facts = "pdf_facts.json"
    outputs = active.indexes[active.root].outputs
    if path.name == facts:
        return active.root not in active.bindings or facts in outputs
    measured = _facts_digest(json.loads(read(active.selected / facts)))
    return _matches_facts(
        dependencies={facts: measured}, entry=outputs.get(facts), folder=active.root
    )


def _can_suspend(name: str) -> bool:
    """Limit private reuse to results whose planners check the original inputs."""

    return name in ("pdf_survey.json", "document.json", *_SCHEMA_OUTPUTS) or (
        name.startswith(
            ("pages/", "page_breaks/", "assembly/decision-", "assembly/chain-")
        )
        and _GENERATED.fullmatch(name) is not None
    )


def _chain_links(value: dict[str, Any]) -> dict[str, str]:
    """Require the recorded page files in strictly increasing order."""

    pages = value["inputs"]["pages"]
    indices = [page["page_index"] for page in pages]
    if not indices[1:] or indices != sorted(set(indices)):
        raise ValueError("Unexpected chain pages.")
    return {
        f"pages/{page['page_index']:04d}.json": page["page_file_sha256"]
        for page in pages
    }


def _chain_origin(*, key: str, previous: dict[str, str]) -> None:
    """Remember each selected request's proof and the chain that supplied it."""

    active = _ACTIVE.get()
    if active is not None:
        active.chain_origins[key] = previous


def _chain_plans() -> dict[str, "PlannedChain"]:
    """Keep one checked prefix per set of chain inputs and proofs."""

    active = _ACTIVE.get()
    return active.chain_plans if active is not None else {}


def _chain_records(*, active: _Session, key: str) -> list[_Review]:
    """Reopen each contributing chain and carry only the selected records."""

    origins = active.chain_origins.get(key)
    parents = [key] if origins is None else list(dict.fromkeys(origins.values()))
    records = []
    for parent in parents:
        filename = answers.answer_file_name(fingerprint=parent, kind="chain")
        saved = _page_result(
            model_type=ChainAnswerFile, path=active.selected / "assembly" / filename
        )
        if saved is None or saved[0].fingerprint != parent:
            continue
        for record in saved[1]:
            if record is not None and (
                origins is None or origins.get(record.compatibility) == parent
            ):
                records.append(record)
    return records


def _check_asset(*, active: _Session, folder: Path, name: str) -> str:
    """Require the previous image or report to match its recorded write.

    An interruption on either side of an image rename can leave ownership
    intact after withdrawal. Any published hash must agree with that proof.
    """

    entry = active.indexes[folder].owned_files.get(name)
    prior = active.asset_hashes.get(folder / name)
    if (
        entry is None
        or (prior is None and name == "report.html")
        or (prior is not None and prior != entry)
        or not _matches_file(expected=entry, folder=folder, key=name)
    ):
        raise OutputError(
            "Cannot replace an unrecognized image or report."
        )._for_display()
    return entry


def _check_destination(path: Path, *, planning: bool = False) -> os.stat_result | None:
    """Reject an escaped path or an alias of an input before changing a file.

    Parameters
    ----------
    path
        An absolute path under the selected result or its shared root.
    planning
        Allow an explicitly supplied proposal in place during preflight.
        A writer can never replace a supplied schema.

    Returns
    -------
    os.stat_result | None
        The checked file's identity, or ``None`` for an absent or unchecked path.
    """

    active = _ACTIVE.get()
    if active is None or active.inspecting:
        return None
    _reject_link(path)
    if path.resolve() != path or not path.is_relative_to(active.root):
        raise OutputError("An output path leaves its selected folder.")._for_display()
    stat = _status(path)
    for source in active.inputs:
        if not source.matches(path=path, stat=stat):
            continue
        if path == active.selected / "schema_proposed.json" and (
            source.label == "editable proposal"
            or (planning and source.label == "schema" and source.resolved == path)
        ):
            continue
        raise ConfigError(
            f"The {source.label} conflicts with an output path. "
            "Choose a separate output folder."
        )._for_display()
    if planning and stat is not None and not _single_file(stat):
        raise OutputError("An output requires an independent file.")._for_display()
    return stat


def _check_folder(folder: Path) -> None:
    """Reject links before inspecting saved results or planning writes."""

    # Only writers need every step path to be available as a directory.
    _status(folder)
    for name in (*_FOLDERS, _INDEX, "schema_proposed.json"):
        _status(folder / name)
    for name in _SHARED:
        _reject_link(folder / name)


def _check_image_writes(paths: Iterable[Path]) -> None:
    """Check the page or manifest and all replacements before the first image."""

    active = _ACTIVE.get()
    if active is None:
        raise OutputError("Images require a selected output folder.")._for_display()
    with active.lock:
        for path in paths:
            _check_replacement(path=path, planning=True)


def _check_index_paths(*, active: _Session, folder: Path, index: _Index) -> None:
    """Check the role of each saved path before using the file."""

    shared = folder == active.root
    for name in index.owned_files:
        if not _generated(name=name, shared=shared):
            raise OutputError("Invalid owned path in current.json.")._for_display()
    _check_pending(index=index, shared=shared)
    for name, entry in (index.outputs | index.candidates).items():
        _check_result_path(name)
        for dependency in entry.dependencies:
            _check_result_path(dependency)
        if folder == active.selected:
            _reject_link(folder / name)
        if index.owned_files.get(name) != entry.sha256:
            # Withhold conflicting evidence even after withdrawal or a PDF switch.
            index.owned_files.pop(name, None)
    # Withdrawal can leave the write proof without a published result.
    if not active.inspecting:
        for name, digest in index.owned_files.items():
            if _is_asset(name):
                active.asset_hashes[folder / name] = digest


def _check_ledger(path: Path, *, reading: bool = False) -> os.stat_result | None:
    """Require an independent accounting file at the shared root.

    Parameters
    ----------
    path
        The ledger or its checkpoint.
    reading
        Allow read-only access during inspection.

    Returns
    -------
    os.stat_result | None
        The file information, or ``None`` for a vacant path.
    """

    active = _ACTIVE.get()
    if active is not None:
        if active.inspecting and not reading:
            raise OutputError("The inspected ledger is read-only.")._for_display()
        if path.parent != active.root or path.name not in (_LEDGER, _CHECKPOINT):
            raise OutputError(
                "Accounting requires the shared output root."
            )._for_display()
    if active is None or active.inspecting:
        _reject_link(path)
        stat = _stat(path)
    else:
        stat = _check_destination(path)
    if stat is not None and not _single_file(stat):
        raise OutputError(
            f"{path.name} must be a regular file with no hard links. "
            "Choose a separate output folder."
        )._for_display()
    return stat


def _check_links(value: dict[str, Any]) -> None:
    """Confine references in records even when no report is requested."""

    for section in (value, value.get("assembly") or {}, value.get("translation") or {}):
        for answer in section.get("answers", []):
            _relative(answer["file"])
    if value.get("answer"):
        _relative(value["answer"]["file"])
    for unit in [*value.get("units", []), *value.get("furniture", [])]:
        if unit.get("figure") and unit["figure"]["crop"] is not None:
            _relative(unit["figure"]["crop"])


def _check_output(
    *, active: _Session, folder: Path, name: str, planning: bool
) -> str | None:
    """Check the particular output's ownership and replacement rules."""

    if planning and name == "report.html":
        _check_report_inputs(active=active, folder=folder)
    path = folder / name
    stat = _stat(path)
    if stat is None:
        return None
    if _is_asset(name):
        return _check_asset(active=active, folder=folder, name=name)
    if not _single_file(stat):
        raise OutputError("An output requires an independent file.")._for_display()
    index = active.indexes[folder]
    digest = _file_digest(folder=folder, name=name)
    if not _replaceable(digest=digest, index=index, name=name, path=path):
        raise OutputError(
            "Cannot replace an unrecognized output. Choose a separate output folder."
        )._for_display()
    return digest


def _check_pending(*, index: _Index, shared: bool) -> None:
    """Require one unambiguous temporary path for each intended write."""

    counts = Counter(item.file for item in index.pending_writes.values())
    for key, pending in list(index.pending_writes.items()):
        if not _pending_name(entry=pending, key=key, shared=shared):
            raise OutputError("Invalid pending write in current.json.")._for_display()
        name = pending.file
        change = index.replacements.get(name)
        if (
            counts[name] != 1
            or name in index.outputs
            or name in index.candidates
            or (change is not None and change.intended.sha256 != pending.sha256)
            or (
                change is not None
                and change.previous is not None
                and name not in index.owned_files
            )
        ):
            # Neither cleanup nor a rename can resolve conflicting records.
            del index.pending_writes[key]


def _check_replacement(*, path: Path, planning: bool = False) -> str | None:
    """Reject unknown destinations and capture the version about to be replaced.

    Only recorded noneditable results and the upload cache allow damage repair.
    Deletion, images and interrupted writes require the recorded bytes.
    """

    active = _ACTIVE.get()
    if active is None:
        return None
    if active.inspecting:
        raise OutputError("Cannot replace files during inspection.")._for_display()
    if path.name == _CHECKPOINT:
        _check_ledger(path)
        return None
    _check_destination(path)
    folder = _write_folder(active=active, path=path)
    name = path.relative_to(folder).as_posix()
    if path in active.uncertain or folder / _INDEX in active.uncertain:
        raise OutputError(
            "A previous write is uncertain. Reopen the output folder."
        )._for_display()
    if name == _INDEX:
        return None
    if not _generated(name=name, shared=folder == active.root):
        raise OutputError("Unrecognized output destination.")._for_display()
    previous = _check_output(active=active, folder=folder, name=name, planning=planning)
    # The HTML can outlive its index entry. Check even an absent image path
    # since creating it can make a link in a preserved report resolve.
    if _is_asset(name) and name != "report.html" and _report_protected(folder):
        raise OutputError(
            "Cannot change images for an unrecognized report. "
            "Choose a separate output folder."
        )._for_display()
    return previous


def _check_replacements(index: _Index) -> None:
    """Validate journal destinations and both dependency lists before reading."""

    names = index.replacements.keys()
    if not names.isdisjoint(_PAIR) and not set(_PAIR).issubset(names):
        raise OutputError("Incomplete domain replacement.")._for_display()
    for name, change in index.replacements.items():
        _check_result_path(name)
        if not _can_recover(name) or name in index.outputs or name in index.candidates:
            raise OutputError("Unexpected replacement in current.json.")._for_display()
        sides = [change.intended]
        if change.previous is not None:
            sides.append(change.previous)
        if change.previous is not None and index.owned_files.get(name) not in {
            entry.sha256 for entry in sides
        }:
            index.owned_files.pop(name, None)
        for entry in sides:
            for key in entry.dependencies:
                _check_result_path(key)


def _check_report_inputs(*, active: _Session, folder: Path) -> None:
    """Require the published run and the manifest checked with its images."""

    index = active.indexes[folder]
    for name in _REPORT_INPUTS:
        entry = index.outputs.get(name)
        content = active.contents.get(folder / name)
        if (
            entry is None
            or content is None
            or content.sha256 != entry.sha256
            or index.owned_files.get(name) != entry.sha256
        ):
            raise OutputError(
                "The report inputs are no longer available."
            )._for_display()


def _check_result_path(name: str) -> None:
    """Exclude temporary names, accounting and root uploads from result links."""

    if not _generated(name=name, shared=False):
        raise OutputError("Invalid result path in current.json.")._for_display()


def _check_results(*, data: dict[str, bytes], entries: dict[str, _Output]) -> None:
    """Validate a whole intended pair before either member replaces its predecessor."""

    if not entries.keys().isdisjoint(_PAIR):
        active = _ACTIVE.get()
        if (
            active is None
            or any(
                entry.sha256 != _digest(data[name]) for name, entry in entries.items()
            )
            or not _matches_pair(active=active, data=data, entries=entries)
        ):
            raise OutputError("Cannot validate the domain and coverage.")._for_display()
        return
    for name, entry in entries.items():
        if not _matches_data(
            content=_Content._from_bytes(data[name]), entry=entry, name=name
        ):
            raise OutputError(f"Cannot validate the result for {name}.")._for_display()


def _check_shared_report(active: _Session) -> None:
    """Protect inputs at the root when a neutral repair may retire its HTML."""

    index = active.indexes.get(active.root)
    path = active.root / "report.html"
    if (
        active.selected != active.root
        and index is not None
        and "pdf_facts.json" in index.outputs
        and any(not (active.root / name).exists() for name in _NEUTRAL)
        and (
            path in active.asset_hashes
            or any(entry.file == path.name for entry in index.pending_writes.values())
        )
    ):
        _check_destination(path=path, planning=True)


def _clean_writes(folder: Path) -> list[Path]:
    """Clean recorded paths across the selected tree or in one subfolder."""

    active = _ACTIVE.get()
    if active is None or active.inspecting:
        return []
    if folder != active.root and not folder.is_relative_to(active.selected):
        return []
    with active.lock:
        root = active.root if folder == active.root else active.selected
        index = active.indexes[root]
        removed = []
        for key, entry in sorted(index.pending_writes.items()):
            if not _pending_name(entry=entry, key=key, shared=root == active.root):
                continue
            if root != active.selected and entry.file != "uploads.json":
                continue
            path = root / key
            if folder not in (active.selected, path.parent):
                continue
            _check_replacement(path=root / _INDEX)
            _check_destination(path)
            if _matches_file(expected=entry.sha256, folder=root, key=key):
                # Forget the pending rename before cleanup can make an
                # unchanged destination look like a completed replacement.
                del index.pending_writes[key]
                _persist_writes(folder=root, index=index)
                _unlink(path)
                removed.append(path)
        return removed


@contextmanager
def _commit_write(
    *, data: bytes, path: Path, previous: str | None, temporary: Path
) -> Generator[None]:
    """Record a pending write, then commit only after the rename succeeds."""

    active = _ACTIVE.get()
    if active is None or path.name == _CHECKPOINT:
        yield
        return

    folder = _write_folder(active=active, path=path)
    name = path.relative_to(folder).as_posix()
    try:
        if name == _INDEX:
            yield
            active.bindings[folder] = data
            return

        index = active.indexes[folder]
        key = temporary.relative_to(folder).as_posix()
        _warn_repair(index=index, name=name, previous=previous)
        pending = _Pending(file=name, sha256=_digest(data))
        index.pending_writes[key] = pending
        _persist_writes(folder=folder, index=index)

        yield

        index._record_owner(name=name, sha256=pending.sha256)
        active._remember(content=_Content(data=data, sha256=pending.sha256), path=path)
        # Replacements retain their rename evidence until publication.
        if name not in index.replacements:
            del index.pending_writes[key]
        if name == "report.html":
            active.report_installed = True
            active.asset_hashes[path] = pending.sha256
        if name in _SHARED:
            _persist_writes(folder=folder, index=index)
    except BaseException:
        # A rename can take effect even if the caller receives an error.
        # A later status write must not replace an uncertain index.
        active._forget(path)
        active.uncertain.add(path)
        raise


def _completed(result: _Completed) -> None:
    """Store only completed invocations for the current source and permission."""

    active = _ACTIVE.get()
    if active is None:
        return
    with active.lock:
        index = active.indexes[active.selected]
        inputs = result.inputs
        permission = None if inputs.step == "survey" else index.recover_obscured
        if (
            inputs.pdf_sha256 != index.pdf_sha256
            or inputs.recover_obscured != permission
        ):
            raise OutputError("The request belongs to another source.")._for_display()
        active.completed[inputs] = result


def _crop_owner(*, folder: Path, name: str, page: str) -> None:
    """Require a previously published crop of the same intact page."""

    active = _ACTIVE.get()
    if active is None or folder != active.selected:
        raise OutputError("The crop needs its original output folder.")._for_display()
    index = active.indexes[folder]
    owner = index.owned_files.get(name)
    parent = index._lookup(page)
    if (
        parent is None
        or owner is None
        or owner != parent.dependencies.get(name)
        or not _owns_output(digest=parent.sha256, folder=folder, name=page)
        or _page_candidate(folder / page) is None
    ):
        raise OutputError("Cannot verify the original figure crop.")._for_display()


def _decision_links(value: dict[str, Any]) -> dict[str, str]:
    """Bind the decision file to both page files and their current disagreement."""

    inputs = value["inputs"]
    first = inputs["earlier"]["page_index"]
    last = inputs["later"]["page_index"]
    if last != first + 1:
        raise ValueError("Expected consecutive pages.")
    return {
        f"pages/{first:04d}.json": inputs["earlier"]["page_file_sha256"],
        f"pages/{last:04d}.json": inputs["later"]["page_file_sha256"],
        f"page_breaks/{first:04d}-{last:04d}.json": inputs["break_file_sha256"],
    }


def _decision_plans() -> dict[str, "PlannedDecision"]:
    """Share the decision for each checked pair within one operation."""

    active = _ACTIVE.get()
    return active.decision_plans if active is not None else {}


def _dependencies(*, index: _Index, name: str, value: dict[str, Any]) -> dict[str, str]:
    """Capture the exact files used to build this output."""

    names = _result_files(name=name, value=value)
    if name == "run.json" and value["status"] != "running":
        names = _run_files(index=index, value=value)
    elif name == "report/manifest.json":
        names.update(image["file"] for image in value["pages"])
    elif name == "report.html":
        names.update(_REPORT_INPUTS)
    dependencies = {}
    for key in sorted(names):
        entry = index._lookup(key) if _is_answer(key) else index.outputs.get(key)
        if entry is None:
            raise OutputError("Missing input for a saved result.")._for_display()
        dependencies[key] = entry.sha256
    if name == "schema_notes.json" and _local_schema():
        digest = _schema_file(_selected_proposal()).sha256
        if digest is None or digest != schema_rules.canonical_sha256(
            value["domain_schema"]
        ):
            raise OutputError("The notes need the selected schema.")._for_display()
        dependencies["schema_proposed.json"] = digest
    return dependencies


def _dependencies_match(
    *,
    folder: Path,
    index: _Index,
    name: str,
    reading: bool = False,
    verified: frozenset[str] = frozenset(),
) -> bool:
    """Check dependencies, including both links of a newly written pair."""

    # An estimate can follow a chain of candidates without publishing any.
    # A published result must stand on published inputs alone.
    lookup = index._lookup if name in index.candidates else index.outputs.get
    pending, seen = [name], set()
    checked = set(verified)
    while pending:
        current = pending.pop()
        # A read-only estimate already checked the planned page and any
        # necessary crop repairs. Its dependents still need the same page hash.
        if current in seen or _page_preview(folder / current) is not None:
            continue
        seen.add(current)
        output = lookup(current)
        if output is None or (
            current == "schema_notes.json"
            and not _schema_current(output, folder=folder, index=index)
        ):
            return False
        if current == "pdf_survey.json":
            if not _matches_facts(
                dependencies=output.dependencies,
                entry=lookup("pdf_facts.json"),
                folder=folder,
                shared=reading and name == current,
            ):
                return False
            continue
        for key, expected in output.dependencies.items():
            if key == "schema_proposed.json":
                if current != "schema_notes.json":
                    return False
                continue
            entry = lookup(key)
            if (
                entry is None
                or entry.sha256 != expected
                or (
                    key not in checked
                    and not _matches_bytes(entry=entry, path=folder / key)
                )
            ):
                return False
            checked.add(key)
            pending.append(key)
    return True


def _dependents(*, entries: dict[str, _Output], names: set[str]) -> set[str]:
    """Find all results that refer directly or indirectly to a replaced file."""

    removed = set(names)
    while True:
        more = {
            key
            for key, entry in entries.items()
            if removed.intersection(entry.dependencies)
        }
        if more.issubset(removed):
            return removed
        removed.update(more)


def _destinations(active: _Session) -> Generator[Path]:
    """Include existing aliases of files whose final names depend on answers."""

    root, folder = active.root, active.selected
    for name in (*_SHARED, _INDEX, *_NEUTRAL):
        yield root / name
    if folder != root:
        for path in files._temporary_paths(root):
            if path.name.startswith((*_SHARED, _INDEX, *_NEUTRAL)):
                yield path
        for name in (_INDEX, *_NEUTRAL):
            yield folder / name
    for name in _RESULT_FILES:
        yield folder / name
    yield from files._temporary_paths(folder)
    for name in _FOLDERS:
        yield from _step_paths(folder=folder / name, overwrite=active.overwrite)


def _digest(data: bytes) -> str:
    """Hash the exact bytes read or written."""

    return f"sha256:{hashlib.sha256(data).hexdigest()}"


def _distinct_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Reject ambiguous index keys, including escaped duplicates."""

    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate field in current.json.")
    return fields


def _document_records(
    *,
    active: _Session,
    key: str,
    model_type: type[
        MappingAnswerFile | OutlineAnswerFile | ProposalAnswerFile | WindowAnswerFile
    ],
    name: str,
    previous: str,
) -> list[_Review]:
    """Reopen the separate files that supplied a document answer and its review."""

    path = active.selected / name
    saved = _page_result(model_type=model_type, path=path)
    records: list[_Review] = []
    if saved is not None and saved[0].fingerprint == key:
        records.extend(record for record in saved[1][:1] if record is not None)
    if previous != key:
        kind = path.name.partition("-")[0]
        filename = answers.answer_file_name(fingerprint=previous, kind=kind)
        saved = _page_result(model_type=model_type, path=path.with_name(filename))
    if saved is not None and saved[0].fingerprint == previous:
        records.extend(record for record in saved[1][1:] if record is not None)
    return records


def _documents() -> dict[str, DocumentFile]:
    """Share reconstructed assemblies within this operation."""

    active = _ACTIVE.get()
    return active.documents if active is not None else {}


def _entry(*, data: bytes, index: _Index, name: str) -> _Output:
    """Bind a request and its original proposal separately from its kept bytes."""

    active = _ACTIVE.get()
    if active is None:
        raise RuntimeError("Missing output session")
    digest = _digest(data)
    value = (
        json.loads(data)
        if name.endswith(".json") and name != "schema_proposed.json"
        else {}
    )
    inputs = _entry_inputs(digest=digest, name=name, value=value)
    origin = _origin(index=index, key=inputs, name=name)
    requests = _requests(data=data, index=index, origin=origin, value=value)
    proposal = None
    dependencies = _dependencies(index=index, name=name, value=value)
    if name == "schema_notes.json" and value["schema_source"] == "user":
        proposal = _supplied_schema_hash(
            index=index,
            local=dependencies.get("schema_proposed.json"),
            notes=digest,
        )
    return _Output(
        dependencies=dependencies,
        fingerprint=inputs,
        proposal_sha256=proposal,
        requests=requests,
        sha256=digest,
    )


def _entry_inputs(*, digest: str, name: str, value: dict[str, Any]) -> str:
    """Identify the inputs used by the file's planner."""

    if name == "domain_coverage.json":
        return value["domain_fingerprint"]
    if name == "report/manifest.json":
        return value["snapshot_sha256"]
    if name == "document.json":
        return document_fingerprint(value)
    return value.get("fingerprint") or fingerprint(value.get("settings", digest))


def _facts_digest(value: dict[str, Any]) -> str:
    """Bind the effective pages, summary and repetitions across measurements."""

    return fingerprint(
        (
            value["fingerprint"],
            value["facts"],
            value["summary"],
            value["pdf"]["sha256"],
            value["pdf"]["bytes"],
            value["pdf"]["page_count"],
        )
    )


def _file_digest(*, folder: Path, name: str) -> str:
    """Use the bytes installed by this call or hash the saved file."""

    active = _ACTIVE.get()
    path = folder / name
    if active is not None and path in active.binary_hashes:
        return active.binary_hashes[path]
    return _read_output(path).sha256


def _filter_report(index: _Index) -> None:
    """Keep hashes of older images for replacement without publishing them."""

    manifest = index.outputs.get("report/manifest.json")
    if manifest is None or manifest.fingerprint != _snapshot_sha256(index.pdf_sha256):
        index.outputs.pop("report.html", None)
        for name in index.outputs:
            if name.startswith("report/"):
                _suspend_asset(index=index, name=name)
        return

    # Missing links would prevent a later change from withdrawing the HTML.
    report = index.outputs.get("report.html")
    if report is not None and any(
        name not in index.outputs
        or report.dependencies.get(name) != index.outputs[name].sha256
        for name in _REPORT_INPUTS
    ):
        del index.outputs["report.html"]


def _filter_schema(index: _Index) -> None:
    """Discard conflicting or unbound proposal metadata, never the file."""

    name = "schema_proposed.json"
    entry = index.outputs.get(name)
    written = index.owned_files.get(name)
    if entry is None:
        # A PDF change can leave an older generation in the same folder.
        # Check its original binding before comparing it with the local file.
        match index.proposal_sha256:
            case (digest, issuer, proof) if written is not None:
                if proof == _schema_fingerprint(
                    index=index, issuer=issuer, sha256=digest
                ):
                    return
        index.proposal_sha256 = ()
        return
    if (
        index.proposal_sha256
        or written != entry.sha256
        or entry.proposal_sha256 is None
        or entry.requests
        or entry.dependencies
        or entry.fingerprint
        != _schema_fingerprint(index=index, sha256=entry.proposal_sha256)
    ):
        del index.outputs[name]
        index.proposal_sha256 = ()


def _generated(name: str, *, shared: bool) -> bool:
    """Allow only exact relative names produced by atomic writers."""

    return (
        name in (*_NEUTRAL, *_RESULT_FILES)
        or (shared and name == "uploads.json")
        or _GENERATED.fullmatch(name) is not None
    )


@contextmanager
def _guard_report(active: _Session) -> Generator[None]:
    """Withdraw only HTML installed by this call."""

    try:
        yield
    except BaseException:
        with active.lock:
            if active.report_installed:
                _retract_report(active)
        raise


def _has_model(name: str) -> bool:
    """Identify the files that can hold original answers or verdicts."""

    return (
        name == "pdf_survey.json"
        or name.startswith(("pages/", "page_breaks/"))
        or _is_answer(name)
    )


def _hold_judgment(
    *,
    path: Path,
    result: BreakFile
    | ChainAnswerFile
    | DecisionAnswerFile
    | MappingAnswerFile
    | OutlineAnswerFile
    | PlainAnswerFile
    | ProposalAnswerFile
    | TranslationAnswerFile
    | WindowAnswerFile,
) -> None:
    """Save an answer privately until its required review completes."""

    active = _ACTIVE.get()
    if active is None:
        raise RuntimeError("Missing publication session.")
    with active.lock:
        _make_folder(path.parent)
        _check_replacement(path=path, planning=True)
        folder = active.selected
        index = active.indexes[folder]
        name = path.relative_to(folder).as_posix()
        data = files._model_bytes(result)
        entry = _entry(data=data, index=index, name=name)
        _replace_results(
            data={name: data},
            entries={name: entry},
            folder=folder,
            index=index,
            pending_review=True,
        )
        _release_requests(entry=entry, folder=folder)


def _image_fingerprint(*, index: _Index, name: str, recipe: str, sha256: str) -> str:
    """Bind the image bytes and render settings to this PDF, mode and path."""

    return fingerprint([index.pdf_sha256, index.recover_obscured, name, sha256, recipe])


def _image_matches(
    *,
    folder: Path,
    name: str,
    parent: str | _Output,
    recipe: str,
    sha256: str | None = None,
) -> bool:
    """Check the parent link, provenance and owned bytes before reusing an image."""

    bound = _locate(folder / name)
    if bound is None:
        return False
    index, key = bound
    entry = index.outputs.get(key)
    owner = index.owned_files.get(key)
    link = index._lookup(parent) if isinstance(parent, str) else parent
    if entry is None or owner is None or link is None:
        return False
    return (
        key == name
        and owner == entry.sha256 == link.dependencies.get(name)
        and not entry.requests
        and (sha256 is None or entry.sha256 == f"sha256:{sha256}")
        and not entry.dependencies
        and entry.fingerprint
        == _image_fingerprint(index=index, name=name, recipe=recipe, sha256=owner)
        and _matches_file(expected=owner, folder=folder, key=name)
    )


def _in_recovered(path: Path) -> bool:
    """Recognize reserved paths even when their index is missing."""

    return any(part.casefold() == "recovered" for part in path.parts)


def _independent_schema(path: Path) -> bool:
    """Avoid reading a hard-linked proposal from a different permission mode.

    A second name may be in a recovered directory. Do not search other
    result trees to discover it. Missing files still follow normal selection.
    """

    stat = _stat(path)
    return stat is None or stat.st_nlink == 1


def _index(*, active: _Session, authorized: bool, folder: Path) -> _Index | None:
    """Read a binding without inferring permission from it."""

    path = folder / _INDEX
    _reject_link(path)
    try:
        data = files._checked_bytes(path)
        json.loads(object_pairs_hook=_distinct_fields, s=data.decode("utf-8"))
        index = _Index.model_validate_json(data)
    except FileNotFoundError:
        return None
    except (OSError, RecursionError, ValueError):
        raise OutputError(f"Cannot validate {path}")._for_display() from None
    if index.recover_obscured != authorized or (
        authorized and index.pdf_sha256 != folder.name
    ):
        raise OutputError(
            f"PDF or recovery permission conflicts with {path}"
        )._for_display()
    _check_replacements(index)
    if any(
        name in index.outputs or not _can_recover(name) for name in index.candidates
    ):
        raise OutputError(f"Unexpected candidate in {path}")._for_display()
    _check_index_paths(active=active, folder=folder, index=index)
    active.bindings[folder] = data
    _filter_schema(index)
    _filter_report(index)
    return index


def _is_answer(name: str) -> bool:
    """Recognize only the fingerprinted answer files of downstream steps."""

    return (
        name.partition("/")[0] in _ANSWER_FOLDERS
        and _GENERATED.fullmatch(name) is not None
    )


def _is_asset(name: str) -> bool:
    """Recognize image and report destinations that need a replacement check."""

    return name in {"report.html", "report/manifest.json"} or name.startswith(
        ("report/pages/", "figures/")
    )


def _joins() -> dict[str, "_Joined"]:
    """Share joined units for the same pages, links and selected answers."""

    active = _ACTIVE.get()
    return active.joins if active is not None else {}


def _journal() -> "_Journal | None":
    """Return this operation's root accounting journal."""

    active = _ACTIVE.get()
    return active.journal if active is not None else None


def _layouts() -> dict[str, "_Layout"]:
    """Share the applied page relationships for the bound pages and verdicts."""

    active = _ACTIVE.get()
    return active.layouts if active is not None else {}


@contextmanager
def _ledger_lock() -> Generator[None]:
    """Serialize accounting and take its lock before the publication lock."""

    active = _ACTIVE.get()
    with _LEDGER_LOCK:
        if active is None:
            yield
        else:
            with active.lock:
                yield


def _local_schema() -> bool:
    """Keep a dependency on an editable file selected through any safe alias."""

    active = _ACTIVE.get()
    if active is None:
        return False
    return active.supplied is None or active.supplied.resolved == _selected_proposal()


def _locate(path: Path) -> tuple[_Index, str] | None:
    """Check each component, including relative links stored inside JSON."""

    active = _ACTIVE.get()
    if active is None:
        return None
    if path.is_relative_to(active.selected):
        folder = active.selected
    elif path.parent == active.root and path.name in (*_NEUTRAL, *_SHARED):
        folder = active.root
    else:
        raise OutputError(
            "Output path leaves the selected result directory"
        )._for_display()
    name = path.relative_to(folder).as_posix()
    _relative(name)
    if path not in active.contents and path not in active.binary_hashes:
        place = folder
        for part in Path(name).parts:
            place /= part
            _reject_link(place)
    if folder == active.root and name in _SHARED:
        return None
    return active.indexes[folder], name


def _make_folder(folder: Path) -> None:
    """Check each destination before creating output directories."""

    active = _ACTIVE.get()
    if active is None:
        folder.mkdir(exist_ok=True, parents=True)
        return
    with active.lock:
        stat = _check_destination(folder)
        if stat is not None:
            if not S_ISDIR(stat.st_mode):
                raise OutputError(
                    "The output folder conflicts with a file."
                )._for_display()
            return
        if folder != active.root:
            _make_folder(folder.parent)
        folder.mkdir(parents=folder == active.root)


def _mapped_windows() -> dict[str, "_MappedWindows"]:
    """Share the placed windows for each document and projection configuration."""

    active = _ACTIVE.get()
    return active.mapped if active is not None else {}


def _matches_asset(path: Path) -> bool:
    """Require an exact file match in the selected output before replacement."""

    active = _ACTIVE.get()
    if active is None or path not in active.asset_hashes:
        return False
    _reject_link(path)
    return _owns_file(digest=active.asset_hashes[path], path=path)


def _matches_bytes(*, entry: _Output, path: Path) -> bool:
    """Check the current record against the file selected for this call."""

    bound = _locate(path)
    try:
        if bound is not None:
            index, name = bound
            if not _owned_result(entry=entry, index=index, name=name, path=path):
                return False
            if _is_asset(name):
                if entry.fingerprint == entry.suspended_fingerprint(name):
                    return False
                if path.suffix != ".json":
                    folder = path.parents[len(Path(name).parts) - 1]
                    return not entry.requests and _matches_file(
                        expected=entry.sha256, folder=folder, key=name
                    )
        return _matches_data(
            content=_read_output(path),
            entry=entry,
            name=bound[1] if bound else path.name,
        )
    except FileNotFoundError:
        return False


def _matches_data(
    *, content: _Content, entry: _Output, name: str, planning: bool = False
) -> bool:
    """Match the selected bytes before checking the evidence for this result."""

    if entry.sha256 != content.sha256:
        return False
    data = content.data
    active = _ACTIVE.get()
    if active is None:
        return True
    if not _has_model(name):
        return _matches_local(active=active, data=data, entry=entry, name=name)
    try:
        return _matches_outcomes(
            active=active,
            data=data,
            entry=entry,
            name=name,
            planning=planning and not active.inspecting,
        )
    except (
        AttributeError,
        FileNotFoundError,
        IndexError,
        KeyError,
        RecursionError,
        TypeError,
        ValueError,
    ):
        return False


def _matches_document(*, active: _Session, data: bytes, entry: _Output) -> bool:
    """Check the document's own bytes before reading it or its held variants."""

    if entry.requests or entry.proposal_sha256 is not None:
        return False
    key = entry._admission("document.json")[1]
    if key not in active.checked_evidence:
        try:
            document = json.loads(data)
            if document["pdf_sha256"] != active.indexes[active.selected].pdf_sha256:
                return False
            translation = document.get("translation") or {}
            if translation.get("verified") and any(
                answer["verification"] is None for answer in translation["answers"]
            ):
                return False
            if not _result_matches(entry=entry, name="document.json", value=document):
                return False
            sources = document["assembly"]["inputs"]["files"]
            active.checked_evidence[key] = all(
                entry.dependencies.get(name) == digest
                for name, digest in sources.items()
            )
        except (AttributeError, KeyError, RecursionError, TypeError, ValueError):
            return False
    return active.checked_evidence[key]


def _matches_facts(
    *,
    dependencies: dict[str, str],
    entry: _Output | None,
    folder: Path,
    shared: bool = False,
) -> bool:
    """Check the current file's exact bytes and the evidence used by the survey."""

    if dependencies.keys() != {"pdf_facts.json"}:
        return False
    expected = dependencies["pdf_facts.json"]
    active = _ACTIVE.get()
    if (
        active is not None
        and folder == active.selected
        and active.preview_facts is not None
    ):
        return active.preview_facts[1] == expected
    path = folder / "pdf_facts.json"
    if (
        active is None
        or entry is None
        or entry.dependencies
        or not _measured(entry=entry, pdf_sha256=active.indexes[folder].pdf_sha256)
    ):
        return False
    _locate(path)
    try:
        content = _read_output(path)
    except FileNotFoundError:
        content = None
    if (
        content is None
        or content.sha256 != entry.sha256
        or not _owned_result(
            entry=entry, index=active.indexes[folder], name=path.name, path=path
        )
    ):
        # A child can still validate a shared survey against its own
        # measurements. Publishing at the root always requires the root copy.
        return (
            shared
            and active is not None
            and folder != active.selected
            and _matches_facts(
                dependencies=dependencies,
                entry=active.indexes[active.selected]._lookup("pdf_facts.json"),
                folder=active.selected,
            )
        )

    try:
        value = json.loads(content.data)
        return (
            _matches_local(
                active=active, data=content.data, entry=entry, name=path.name
            )
            and _facts_digest(value) == expected
        )
    except (KeyError, RecursionError, TypeError, ValueError):
        return False


def _matches_file(*, expected: str, folder: Path, key: str) -> bool:
    """Check the exact path and bytes against the selected index or this call."""

    path = folder / key
    active = _ACTIVE.get()
    if active is None or (
        path not in active.contents and path not in active.binary_hashes
    ):
        stat = _status(path)
        if stat is None or not _single_file(stat):
            return False
    return _file_digest(folder=folder, name=key) == expected


def _matches_judgment(
    *,
    active: _Session,
    entry: _Output,
    name: str,
    result: BreakFile | DecisionAnswerFile,
) -> bool:
    """Replay a judgment once for each selection of survey, pages and reviews."""

    # Package Library
    from pydelity.assembling.assembly import _current_decision  # noqa: PLC0415 - assembly uses publication
    from pydelity.verifying.verification import _current_break  # noqa: PLC0415 - verification uses publication

    index = active.indexes[active.selected]
    key = prompt_hash(
        name,
        entry,
        index._lookup("pdf_survey.json"),
        [index._lookup(link) for link in entry.dependencies],
    )
    if key in active.checked_evidence:
        return True
    if isinstance(result, BreakFile):
        valid = _current_break(
            folder=active.selected, records=entry.requests, result=result
        )
    else:
        valid = _current_decision(
            folder=active.selected, records=entry.requests, result=result
        )
    if valid:
        active.checked_evidence[key] = True
    return valid


def _matches_links(*, active: _Session, data: bytes, entry: _Output) -> bool:
    """Require a matching reconstruction of the assembly and its translations."""

    # Package Library
    from pydelity.assembling.assembly import _current_links  # noqa: PLC0415 - assembly uses publication
    from pydelity.translating.translation import _current_translation  # noqa: PLC0415 - translation uses publication

    index = active.indexes[active.selected]
    # Before the rename the saved hashes describe the outgoing document.
    # The proposed bytes must already match the incoming hashes.
    retained = (
        index._plain_hashes()
        if entry is index._lookup("document.json")
        else active.pending_plain
    )
    key = prompt_hash(
        "links", entry, retained, [index._lookup(name) for name in entry.dependencies]
    )
    if key not in active.checked_evidence:
        try:
            document = DocumentFile.model_validate_json(data)
            if not _current_links(document=document, folder=active.selected):
                return False
            if not _current_translation(
                document=document, folder=active.selected, retained=retained
            ):
                return False
        except (
            AssemblyError,
            AttributeError,
            FileNotFoundError,
            IndexError,
            KeyError,
            RecursionError,
            TypeError,
            ValueError,
        ):
            return False
        active.checked_evidence[key] = True
    return True


def _matches_local(*, active: _Session, data: bytes, entry: _Output, name: str) -> bool:
    """Require empty request lists and the local input binding."""

    if entry.requests:
        return False
    if name == "document.json":
        return _matches_document(
            active=active, data=data, entry=entry
        ) and _matches_links(active=active, data=data, entry=entry)
    if name == "pdf_facts.json":
        return _matches_measurement(active=active, data=data, entry=entry)
    if name == "run.json":
        return _matches_run(
            data=data, entry=entry, index=active.indexes[active.selected]
        )
    if name == "schema_notes.json":
        return _matches_notes(active=active, data=data, entry=entry)
    return name not in _PAIR or _matches_pair_member(
        active=active, data=data, entry=entry, name=name
    )


def _matches_measurement(*, active: _Session, data: bytes, entry: _Output) -> bool:
    """Check typed measurements once per owned file in this operation."""

    # Package Library
    from pydelity.surveying.facts import _current_facts  # noqa: PLC0415 - measurement uses publication

    digest = active.indexes[active.selected].pdf_sha256
    if entry.dependencies or not _measured(entry=entry, pdf_sha256=digest):
        return False
    key = entry._admission("pdf_facts.json")[1]
    if key not in active.checked_evidence:
        try:
            measured = PdfFacts.model_validate_json(data, strict=True)
            active.checked_evidence[key] = _current_facts(
                digest=digest, measured=measured
            )
        except (IndexError, KeyError, RecursionError, TypeError, ValueError):
            return False
    return active.checked_evidence[key]


def _matches_model(*, entry: _Output, model: BaseModel, name: str) -> bool:
    """Check typed links before admitting a saved file to the planner."""

    if isinstance(model, ReportManifest):
        return (
            name == "report/manifest.json"
            and entry.fingerprint == model.snapshot_sha256
            and entry.dependencies
            == {page.file: f"sha256:{page.sha256}" for page in model.pages}
        )
    if getattr(model, "fingerprint", entry.fingerprint) != entry.fingerprint:
        return False
    if name in {"document.json", "schema_notes.json", "domain.json"}:
        _check_links(model.model_dump(mode="json"))
    # Answer, document and pair checks already compared their recorded inputs.
    if name == "pdf_facts.json":
        return _result_matches(
            entry=entry, name=name, value=model.model_dump(mode="json")
        )
    return True


def _matches_notes(*, active: _Session, data: bytes, entry: _Output) -> bool:
    """Rebuild destinations and issues using only the bound document and inputs."""

    # Package Library
    from pydelity.proposing.domain_schema import _current_notes  # noqa: PLC0415 - proposing uses publication

    index = active.indexes[active.selected]
    key = _notes_key(entry=entry, index=index)
    if key in active.checked_notes:
        return True
    try:
        value = json.loads(data)
        if not _result_matches(
            entry=entry, name="schema_notes.json", value=value
        ) or not _schema_link(entry, index=index, value=value):
            return False
        notes = SchemaNotesFile.model_validate_json(data, strict=True)
        document = DocumentFile.model_validate_json(
            read(active.selected / "document.json")
        )
        if not _current_notes(document=document, folder=active.selected, notes=notes):
            return False
        active.checked_notes[key] = notes
        return True
    except (
        AttributeError,
        ConfigError,
        FileNotFoundError,
        IndexError,
        KeyError,
        RecursionError,
        TypeError,
        ValueError,
    ):
        return False


def _matches_outcomes(
    *, active: _Session, data: bytes, entry: _Output, name: str, planning: bool
) -> bool:
    """Verify every recorded outcome before admitting dependent publications."""

    result, history = _recorded_outcomes(data=data, entry=entry, name=name)
    origin = _origin(
        index=active.indexes[active.selected], key=entry.fingerprint, name=name
    )
    if not _proven(history=history, origin=origin, planning=planning, result=result):
        return False
    if isinstance(result, PdfSurvey):
        return _matches_survey(active=active, entry=entry, survey=result)
    if isinstance(result, PageFile):
        return _matches_page(active=active, entry=entry, page=result)
    if isinstance(result, BreakFile | DecisionAnswerFile):
        if isinstance(result, DecisionAnswerFile) and not all(history):
            return False
        return _matches_judgment(active=active, entry=entry, name=name, result=result)
    return True


def _matches_page(*, active: _Session, entry: _Output, page: PageFile) -> bool:
    """Require the complete selected reading and its exact crop dependencies."""

    # Package Library
    from pydelity.extracting.extraction import _crops, _current_page  # noqa: PLC0415 - extraction uses publication

    preview = active.preview_pages.get(
        active.selected / f"pages/{page.page_index:04d}.json"
    )
    if preview is not None:
        return entry.sha256 == preview

    bound = active.indexes[active.selected]._lookup("pdf_survey.json")
    if bound is None:
        return False
    key = prompt_hash("page", bound, entry)
    if key not in active.checked_evidence:
        survey = PdfSurvey.model_validate_json(
            read(active.selected / "pdf_survey.json")
        )
        active.checked_evidence[key] = _current_page(
            checked=active.checked_pages.get(page.page_index) == page,
            page=page,
            records=entry.requests,
            survey=survey,
        )
    if not active.checked_evidence[key]:
        return False
    return all(
        _image_matches(
            folder=active.selected,
            name=name,
            parent=entry,
            recipe=crop.recipe,
        )
        for name, crop in _crops(page).items()
    )


def _matches_pair(
    *, active: _Session, data: dict[str, bytes], entries: dict[str, _Output]
) -> bool:
    """Check both links and reconstruct both results from the same selection."""

    # Package Library
    from pydelity.projecting.projection import _current_projection  # noqa: PLC0415 - projection uses publication

    domain, report = _PAIR
    index = active.indexes[active.selected]
    try:
        sources = _pair_sources(entries=entries, index=index)
        if sources is None:
            return False
        key = prompt_hash("projection", entries, sources)
        if key in active.checked_evidence:
            return True
        if not _result_matches(
            entry=entries[domain], name=domain, value=json.loads(data[domain])
        ):
            return False

        folder = active.selected
        if not _current_projection(
            coverage=data[report],
            document=_read_result(folder / "document.json"),
            domain=data[domain],
            folder=folder,
            notes=_read_notes(active=active, entry=sources["schema_notes.json"]),
        ):
            return False
    except (
        AttributeError,
        ConfigError,
        FileNotFoundError,
        IndexError,
        KeyError,
        RecursionError,
        TypeError,
        ValueError,
    ):
        return False
    active.checked_evidence[key] = True
    return True


def _matches_pair_member(
    *, active: _Session, data: bytes, entry: _Output, name: str
) -> bool:
    """Read the other member from the same side of an interrupted write."""

    index = active.indexes[active.selected]
    other = _PAIR[1] if name == _PAIR[0] else _PAIR[0]
    change = index.replacements.get(name)
    if change is None:
        peer = index._lookup(other)
    else:
        partner = index.replacements[other]
        # One member can be identical on both sides. Its partner may differ.
        peer = partner.intended if entry is change.intended else partner.previous

    path = active.selected / other
    _locate(path)
    if peer is None or not _owned_result(
        entry=peer, index=index, name=other, path=path
    ):
        return False
    try:
        content = _read_output(path)
    except FileNotFoundError:
        return False
    if content.sha256 != peer.sha256:
        return False
    return _matches_pair(
        active=active,
        data={name: data, other: content.data},
        entries={name: entry, other: peer},
    )


def _matches_run(*, data: bytes, entry: _Output, index: _Index) -> bool:
    """Recheck the settings and the complete set of outputs named by the run."""

    try:
        value = json.loads(data)
        dependencies = (
            set()
            if value["status"] == "running"
            else _run_files(index=index, value=value)
        )
        return (
            dependencies == entry.dependencies.keys()
            and entry.fingerprint
            == _entry_inputs(digest=entry.sha256, name="run.json", value=value)
        )
    except (AttributeError, KeyError, TypeError, ValueError):
        return False


def _matches_survey(*, active: _Session, entry: _Output, survey: PdfSurvey) -> bool:
    """Reconstruct the published survey from the checked measurements."""

    # Package Library
    from pydelity.surveying.survey import _current_survey  # noqa: PLC0415 - survey uses publication

    # A read-only estimate can measure a missing file without repairing it.
    # Use the same measurement when rechecking the survey for a later step.
    if active.preview_facts is None:
        facts = PdfFacts.model_validate_json(read(active.selected / "pdf_facts.json"))
        digest = _facts_digest(facts.model_dump(mode="json"))
    else:
        facts, digest = active.preview_facts
    if entry.dependencies != {"pdf_facts.json": digest}:
        return False
    key = prompt_hash(digest, entry.requests, survey)
    if key not in active.checked_evidence:
        active.checked_evidence[key] = _current_survey(
            facts=facts, records=entry.requests, survey=survey
        )
    return active.checked_evidence[key]


def _measured(*, entry: _Output, pdf_sha256: str) -> bool:
    """Check a local measurement with the same builder that created it."""

    # Package Library
    from pydelity.surveying.facts import facts_fingerprint  # noqa: PLC0415 - the facts builder calls request here

    return (
        not entry.requests
        and entry.proposal_sha256 is None
        and entry.fingerprint == facts_fingerprint(pdf_sha256)
    )


def _notes_key(*, entry: _Output, index: _Index) -> str:
    """Include the actual answer, document and generation behind these notes."""

    return prompt_hash(
        entry,
        [index._lookup(name) for name in entry.dependencies],
        _schema_hashes(index) if entry.proposal_sha256 is None else None,
    )


def _origin(*, index: _Index, key: str, name: str) -> _Origin:
    """Bind shareable surveys to their source independently of the folder."""

    return _Origin(
        fingerprint=key,
        name=name,
        pdf_sha256=index.pdf_sha256,
        recover_obscured=index.recover_obscured,
    )


def _outcomes(*, origin: _Origin, result: _Result) -> list[_Outcome]:
    """List a saved file's outcomes once its name matches its own key."""

    if not isinstance(result, BreakFile | PageFile | PdfSurvey) and Path(
        origin.name
    ).name != answers.answer_file_name(
        fingerprint=origin.fingerprint, kind=result.kind
    ):
        raise ValueError("Unexpected answer key.")
    return result._outcomes(origin)


def _outline_origin(*, key: str, previous: str) -> None:
    """Identify the proven review retained when the outliner request changed."""

    active = _ACTIVE.get()
    if active is not None:
        active.outline_origins[key] = previous


def _outline_plans() -> dict[str, "PlannedOutline"]:
    """Share the checked selections within this operation."""

    active = _ACTIVE.get()
    return active.outline_plans if active is not None else {}


def _owned_result(*, entry: _Output, index: _Index, name: str, path: Path) -> bool:
    """Check the record before comparing the actual bytes in the reader."""

    if index.owned_files.get(name) != entry.sha256:
        return False
    active = _ACTIVE.get()
    if active is not None and (path in active.contents or path in active.binary_hashes):
        return True
    stat = _status(path)
    return stat is not None and _single_file(stat)


def _owns_file(*, digest: str | None = None, path: Path) -> bool:
    """Require the original file and contents before removing an output."""

    active = _ACTIVE.get()
    if active is None or active.inspecting:
        return False
    bound = _locate(path)
    if bound is None:
        return False
    _, name = bound
    return _owns_output(digest=digest, folder=active.selected, name=name)


def _owns_output(*, digest: str | None, folder: Path, name: str) -> bool:
    """Verify ownership against the binding whose output is being retired."""

    active = _ACTIVE.get()
    if active is None or active.inspecting:
        return False
    _check_replacement(path=folder / _INDEX)
    entry = active.indexes[folder].owned_files.get(name)
    return (
        entry is not None
        and (digest is None or entry == digest)
        and _generated(name=name, shared=False)
        and _matches_file(expected=entry, folder=folder, key=name)
    )


def _owns_schema(index: _Index) -> bool:
    """Require the original PDF and permission before treating a change as an edit."""

    hashes = _schema_hashes(index)
    return bool(hashes) and hashes[1] == f"sha256:{index.pdf_sha256}"


def _owns_schema_edit(folder: Path) -> bool:
    """Check the selected folder's proof independently of its current PDF label."""

    bound = _locate(folder / "schema_proposed.json")
    return bound is not None and _owns_schema(bound[0])


def _owns_schema_result(folder: Path) -> bool:
    """Require proof in this folder before withdrawing a rejected selection."""

    bound = _locate(folder / "schema_notes.json")
    if bound is None:
        return False
    index, name = bound
    notes = index.outputs.get(name)
    if notes is None:
        return False
    if notes.proposal_sha256 is None:
        return _owns_schema(index)
    return "schema_proposed.json" in notes.dependencies and _supplied_schema_matches(
        notes, index=index
    )


def _page_candidate(path: Path) -> tuple[PageFile, list[_Review | None]] | None:
    """Read intact page answers privately before checking current inputs or crops."""

    return _page_result(model_type=PageFile, path=path)


def _page_record(page: PageFile) -> _Producer:
    """Find the extractor's visible target for a validated page or its preview."""

    active = _ACTIVE.get()
    if active is None:
        raise RuntimeError("Missing page preparation session.")
    index = active.indexes[active.selected]
    entry = index._lookup(f"pages/{page.page_index:04d}.json")
    if (
        entry is None
        or not entry.requests
        or not isinstance(entry.requests[0], _Producer)
    ):
        raise OutputError("Missing page image evidence.")._for_display()
    return entry.requests[0]


def _page_result[
    ResultT: PageFile
    | BreakFile
    | ChainAnswerFile
    | DecisionAnswerFile
    | MappingAnswerFile
    | OutlineAnswerFile
    | PdfSurvey
    | PlainAnswerFile
    | ProposalAnswerFile
    | TranslationAnswerFile
    | WindowAnswerFile
](
    *, model_type: type[ResultT], path: Path
) -> tuple[ResultT, list[_Review | None]] | None:
    """Read an intact private result and its request history before checking reuse."""

    bound = _locate(path)
    if bound is None:
        return None
    index, name = bound
    entry = index._lookup(name)
    if (
        entry is None
        or entry.proposal_sha256 is not None
        or not _owned_result(entry=entry, index=index, name=name, path=path)
    ):
        return None
    try:
        content = _read_output(path)
        if content.sha256 != entry.sha256:
            return None
        if name.startswith(("schema/", "projection/")):
            result, value = _answer_data(
                data=content.data, digest=content.sha256, model_type=model_type
            )
        else:
            result = model_type.model_validate_json(content.data, strict=True)
            value = json.loads(content.data)

        inputs = result.inputs
        as_text = (
            isinstance(
                result, MappingAnswerFile | OutlineAnswerFile | ProposalAnswerFile
            )
            and result.inputs.pdf_sha256 is None
        )
        if (
            (
                not isinstance(inputs, WindowInputs)
                and not as_text
                and inputs.pdf_sha256 != index.pdf_sha256
            )
            or (
                isinstance(result, PageFile)
                and result.inputs.recover_obscured != index.recover_obscured
            )
            or not _result_matches(entry=entry, name=name, value=value)
        ):
            return None
        return result, entry._history(name=name, result=result)
    except (
        AttributeError,
        FileNotFoundError,
        IndexError,
        KeyError,
        RecursionError,
        TypeError,
        ValueError,
    ):
        return None


def _page_preview(path: Path) -> str | None:
    """Return the predicted page digest only during a read-only estimate."""

    active = _ACTIVE.get()
    return active.preview_pages.get(path) if active is not None else None


def _pair_sources(
    *, entries: dict[str, _Output], index: _Index
) -> dict[str, _Output] | None:
    """Require mutual hashes and identical document, notes and answer bindings."""

    for name in _PAIR:
        entry = entries[name]
        if entry.requests or entry.proposal_sha256 is not None:
            return None

    domain, report = _PAIR
    selected = entries[domain]
    dependencies = selected.dependencies.copy()
    if (
        dependencies.pop(report, None) != entries[report].sha256
        or entries[report].dependencies != dependencies | {domain: selected.sha256}
        or entries[report].fingerprint != selected.fingerprint
    ):
        return None

    sources = {}
    for name, digest in dependencies.items():
        source = index._lookup(name)
        if source is None or source.sha256 != digest:
            return None
        sources[name] = source
    return sources


def _pending_name(*, entry: _Pending, key: str, shared: bool) -> bool:
    """Validate the destination and suffix before using a path from the index."""

    return (
        _generated(name=entry.file, shared=shared)
        and key.startswith(entry.file)
        and files._TEMP_NAME.fullmatch(key[len(entry.file) :]) is not None
    )


def _persist_writes(*, folder: Path, index: _Index) -> None:
    """Commit only ownership metadata, leaving all published results unchanged.

    A pair may be half written. The shared upload cache may also be changing
    while the root still describes an ordinary run for a different PDF.
    """

    active = _ACTIVE.get()
    if active is None:
        raise RuntimeError("Missing output session")
    saved = active.bindings.get(folder)
    published = (
        _Index.model_validate_json(saved)
        if saved
        else _Index(
            candidates={},
            outputs={},
            owned_files={},
            pdf_sha256=index.pdf_sha256,
            pending_writes={},
            recover_obscured=index.recover_obscured,
            replacements={},
        )
    )
    # A cleanup can be the first write after a crop rename. Save the
    # suspended page's link with the new owner even if cleanup stops here.
    if published.pdf_sha256 != index.pdf_sha256:
        if folder == active.selected:
            # The first write for a different PDF must use its own journal.
            _save(folder=folder, index=index)
            return
        # A child can update uploads without changing the ordinary PDF.
        published.pending_writes = {
            key: entry
            for key, entry in published.pending_writes.items()
            if entry.file != "uploads.json"
        }
    else:
        for pending in published.pending_writes.values():
            owner = index.owned_files.get(pending.file)
            if owner == pending.sha256:
                published._record_owner(name=pending.file, sha256=pending.sha256)
    published.owned_files = index.owned_files
    # Cleanup and uploads can save ownership before the results are committed.
    # Keep proof of completed renames until the result index changes.
    published.pending_writes = {
        key: entry
        for key, entry in published.pending_writes.items()
        if folder / key in active.renamed or published.pdf_sha256 != index.pdf_sha256
    } | index.pending_writes
    files.replace_bytes(
        data=(published.model_dump_json(indent=2) + "\n").encode(), path=folder / _INDEX
    )


def _plan_text_answer(*, inputs: _RequestInputs, prompt_sha256: str) -> None:
    """Check the alternate answer path only when a PDF request falls back to text.

    A review still belongs to its producer's file, even if the review alone
    needs the shorter request.
    """

    active = _ACTIVE.get()
    if active is None or inputs.agent == "verifier":
        return
    if inputs.step != "schema" and not inputs._outline:
        return
    name = answers.answer_file_name(
        fingerprint=prompt_sha256, kind=_TEXT_ANSWERS[inputs.agent]
    )
    _plan_write(active.selected / inputs.step / name)


def _plan_write(path: Path) -> None:
    """Check the destination as soon as the job determines its name."""

    active = _ACTIVE.get()
    if active is not None and not active.inspecting:
        with active.lock:
            _check_replacement(path=path, planning=True)


def _preflight(active: _Session) -> None:
    """Check known destinations once, before cleanup, writing or spending."""

    _check_folder(active.selected)
    proposal = active.selected / "schema_proposed.json"
    if proposal.exists() and not any(
        source.path == proposal for source in active.inputs
    ):
        active.inputs.append(
            _Input(label="editable proposal", path=proposal, resolved=proposal)
        )
    for path in _destinations(active):
        if path in (active.root / _LEDGER, active.root / _CHECKPOINT):
            _check_ledger(path)
        else:
            _check_destination(path=path, planning=True)


def _preview_facts(facts: PdfFacts) -> None:
    """Let a read-only estimate use facts just measured from the opened PDF."""

    active = _ACTIVE.get()
    if active is not None and not active.inspecting:
        active.preview_facts = facts, _facts_digest(facts.model_dump(mode="json"))


def _preview_page(*, page: PageFile, path: Path) -> None:
    """Remember the exact bytes of a locally checked page for this estimate."""

    active = _ACTIVE.get()
    if active is not None and not active.inspecting:
        active.preview_pages[path] = _digest(files._model_bytes(page))


def _previous_projection(path: Path) -> bytes | None:
    """Read an intact prior member privately to preserve its build stamps."""

    bound = _locate(path)
    if bound is None:
        return None
    index, name = bound
    entry = index._lookup(name)
    if (
        name not in _PAIR
        or entry is None
        or not _owned_result(entry=entry, index=index, name=name, path=path)
    ):
        return None
    try:
        content = _read_output(path)
    except FileNotFoundError:
        return None
    return content.data if content.sha256 == entry.sha256 else None


def _previous_requests(
    *, active: _Session, index: _Index, key: str, name: str
) -> list[_Producer | _Review]:
    """Recheck the previous bytes before carrying any proof into a rewrite."""

    if name.startswith(("assembly/outline-", "projection/", "schema/")):
        kind = Path(name).name.partition("-")[0]
        types = {
            "mapping": MappingAnswerFile,
            "outline": OutlineAnswerFile,
            "proposal": ProposalAnswerFile,
            "window": WindowAnswerFile,
        }
        origins = {
            "assembly": active.outline_origins,
            "projection": active.window_origins,
            "schema": active.schema_origins,
        }[name.partition("/")[0]]
        return _document_records(
            active=active,
            key=key,
            model_type=types[kind],
            name=name,
            previous=origins.get(key, key),
        )
    if name.startswith("assembly/chain-"):
        return _chain_records(active=active, key=key)
    if name.startswith(("pages/", "page_breaks/")):
        path = active.selected / name
        source = (
            _page_candidate(path)
            if name.startswith("pages/")
            else _page_result(model_type=BreakFile, path=path)
        )
        return (
            [] if source is None else [item for item in source[1] if item is not None]
        )
    if name == "pdf_survey.json" and active.survey_source is not None:
        original = _survey_candidate(active.survey_source)
        return (
            []
            if original is None
            else [item for item in original[1] if item is not None]
        )
    entry = index._lookup(name)
    owner = index.owned_files.get(name)
    folder = active.selected if index.recover_obscured else active.root
    if (
        entry is None
        or entry.fingerprint != key
        or owner is None
        or entry.sha256 != owner
        or not _matches_file(expected=owner, folder=folder, key=name)
    ):
        return []
    return entry.requests


def _previous_run() -> tuple[bytes, str] | None:
    """Read spend evidence only from the selected folder's committed binding.

    A PDF switch or a changed dependency can hide the old run from the
    planner. Its indexed bytes can still prove a lower bound on charges.
    """

    active = _ACTIVE.get()
    if active is None or active.selected not in active.bindings:
        return None
    folder = active.selected
    index = _Index.model_validate_json(active.bindings[folder])
    hashes = _retained_run(index).get("run.json")
    if hashes is None:
        return None
    pdf_sha256, run_sha256 = hashes
    if index.recover_obscured and pdf_sha256 != index.pdf_sha256:
        raise OutputError("Cannot verify prior spend in run.json.")._for_display()
    path = folder / "run.json"
    _locate(path)
    try:
        content = _read_output(path)
    except FileNotFoundError:
        return None
    except OSError:
        raise OutputError(
            "Cannot read prior spend from run.json."
        )._for_display() from None
    if index.owned_files.get("run.json") != run_sha256 or content.sha256 != run_sha256:
        return None
    return content.data, pdf_sha256


def _projections() -> dict[str, "_Projection"]:
    """Share the complete projection for each checked selection in this operation."""

    active = _ACTIVE.get()
    return active.projections if active is not None else {}


def _proposal_current(*, path: Path, sha256: str) -> bool:
    """Avoid rewriting a matching proposal already published for this PDF."""

    bound = _locate(path)
    if bound is None:
        return False
    index, name = bound
    entry = index.outputs.get(name)
    return (
        entry is not None
        and entry.proposal_sha256 == sha256
        and _schema_file(path).sha256 == sha256
    )


def _proposal_generated(path: Path) -> bool:
    """Recognize only a proven write, independently of any saved model answer."""

    bound = _locate(path)
    return bound is not None and _proposal_matches(
        index=bound[0], sha256=_schema_file(path).sha256
    )


def _proposal_matches(*, index: _Index, sha256: str | None) -> bool:
    """Recognize unchanged generated content even after a PDF switch."""

    hashes = _schema_hashes(index)
    return bool(hashes) and hashes[0] == sha256


def _proven(
    *, history: list[_Review | None], origin: _Origin, planning: bool, result: _Result
) -> bool:
    """Retain an intact original for the planner when its review fails."""

    if all(history):
        return True
    if not planning or not _is_answer(origin.name):
        return False
    outcomes = _outcomes(origin=origin, result=result)
    return all(
        part.review or record is not None
        for part, record in zip(outcomes, history, strict=True)
    )


def _publish(
    *,
    data: bytes,
    image_recipe: str | None = None,
    path: Path,
    snapshot: _Output | None = None,
) -> None:
    """Commit a file and publish its hash only after replacement succeeds."""

    bound = _locate(path)
    _check_replacement(path=path, planning=True)
    if bound is None:
        files.replace_bytes(data=data, path=path)
        return
    index, name = bound
    folder = path.parents[len(Path(name).parts) - 1]
    entry = snapshot or _entry(data=data, index=index, name=name)
    if name == "pdf_survey.json":
        entry.dependencies = {
            "pdf_facts.json": _facts_digest(json.loads(read(folder / "pdf_facts.json")))
        }
        # Preparing the new page inputs can be interrupted after this write.
        # A copied survey can change them just like a newly requested one.
        suspend_pages(folder)
    if _can_recover(name):
        _replace_results(
            data={name: data}, entries={name: entry}, folder=folder, index=index
        )
        _release_requests(entry=entry, folder=folder)
        return
    _withdraw(folder=folder, index=index, names={name}, replacement=entry)
    files.replace_bytes(data=data, path=path)
    if image_recipe is not None:
        entry.fingerprint = _image_fingerprint(
            index=index, name=name, recipe=image_recipe, sha256=entry.sha256
        )
    if name == "run.json":
        index.dependencies.pop(name, None)
    if name == "schema_proposed.json":
        # Bind the canonical proposal to its recorded write after the rename.
        if entry.proposal_sha256 is None:
            raise RuntimeError("Missing generated schema digest.")
        entry.fingerprint = _schema_fingerprint(
            index=index, sha256=entry.proposal_sha256
        )
        index.proposal_sha256 = ()
    index.outputs[name] = entry
    try:
        _save(folder=folder, index=index)
    except BaseException:
        # A later run-status write must not publish a failed replacement.
        if name == "schema_proposed.json":
            index.proposal_sha256 = _schema_hashes(index)
        index.outputs.pop(name, None)
        raise


def _read_notes(*, active: _Session, entry: _Output) -> SchemaNotesFile:
    """Use the notes validated against the same document and schema as the pair."""

    _read_result(active.selected / "schema_notes.json")
    key = _notes_key(entry=entry, index=active.indexes[active.selected])
    return active.checked_notes[key]


def _read_output(path: Path) -> _Content:
    """Read an independent file once. Its bytes alone cannot publish a result."""

    active = _ACTIVE.get()
    if active is None:
        return _Content._from_bytes(path.read_bytes())
    with active.lock:
        if path in active.uncertain:
            raise OutputError("Cannot read an unfinished write.")._for_display()
        if path in active.contents:
            return active.contents[path]
        if not path.is_relative_to(active.root):
            raise OutputError(
                "An output path leaves its selected folder."
            )._for_display()
        try:
            content = _Content._from_bytes(files._checked_bytes(path))
            active._remember(content=content, path=path)
            return content
        except FileNotFoundError:
            raise
        except OSError:
            raise OutputError(
                "Cannot verify the selected output file."
            )._for_display() from None


def _read_result(path: Path, *, validate: bool = False) -> _Content:
    """Read bound bytes, withholding all suspended results from inspection."""

    bound = _locate(path)
    if bound is None:
        return _read_shared(path=path, validate=validate)
    index, name = bound
    entry = index._lookup(name)
    if entry is None:
        raise FileNotFoundError(path)
    if _is_asset(name) and entry.fingerprint == entry.suspended_fingerprint(name):
        raise FileNotFoundError(path)
    folder = path.parents[len(Path(name).parts) - 1]
    if not _owned_result(entry=entry, index=index, name=name, path=path):
        raise FileNotFoundError(path)
    if validate and name == "schema_notes.json" and entry is index.candidates.get(name):
        preview = _rebind_notes(entry=entry, index=index)
        index = index.model_copy(
            update={"candidates": index.candidates | {name: preview}}
        )
    checks_assets = validate and (
        name.startswith("pages/") or name == "report/manifest.json"
    )
    if not checks_assets and not _dependencies_match(
        folder=folder, index=index, name=name, reading=True
    ):
        raise FileNotFoundError(path)
    content = _read_output(path)
    # A typed load calls matches after parsing. It can then distinguish
    # malformed data from a valid result whose inputs no longer match.
    if not validate and not _matches_data(content=content, entry=entry, name=name):
        raise FileNotFoundError(path)
    return content


def _read_shared(*, path: Path, validate: bool) -> _Content:
    """Only the root index can identify an upload cache for reuse."""

    content = _read_output(path)
    active = _ACTIVE.get()
    if active is not None and path == active.root / "uploads.json":
        owner = active.indexes[active.root].owned_files.get(path.name)
        if owner != content.sha256:
            if validate:
                raise files._DamagedFile(path.name)
            raise FileNotFoundError(path)
    return content


def _rebind_notes(*, entry: _Output, index: _Index) -> _Output:
    """Try a suspended mapping against the current document.

    A new translation can change the document without changing the printed
    evidence. Only the document link may move. Both planning and restoration
    still require the original answer, the selected schema and equal notes
    rebuilt from the current document.
    """

    document = index._lookup("document.json")
    if document is None or "document.json" not in entry.dependencies:
        return entry
    dependencies = entry.dependencies | {"document.json": document.sha256}
    return entry.model_copy(update={"dependencies": dependencies})


def _recorded_outcomes(
    *, data: bytes, entry: _Output, name: str
) -> tuple[_Result, list[_Review | None]]:
    """Check the stored result and its individual proofs before replay."""

    if name.startswith(("schema/", "projection/")):
        kind = Path(name).name.partition("-")[0]
        result, value = _answer_data(
            data=data, digest=entry.sha256, model_type=_ANSWER_TYPES[kind]
        )
    else:
        value = json.loads(data)
        result = _typed_result(data=data, name=name, value=value)
    if entry.proposal_sha256 is not None or not _result_matches(
        entry=entry, name=name, value=value
    ):
        raise ValueError("The recorded inputs do not match the saved result.")
    return result, entry._history(name=name, result=result)


def _recover_owner(*, entry: _Pending, index: _Index, path: Path) -> None:
    """Bind a completed rename to the PDF that recorded the pending write."""

    index._record_owner(name=entry.file, sha256=entry.sha256)
    if entry.file == "schema_proposed.json":
        digest = _schema_file(path).sha256
        index.proposal_sha256 = (
            (
                digest,
                f"sha256:{index.pdf_sha256}",
                _schema_fingerprint(index=index, sha256=digest),
            )
            if digest is not None
            else ()
        )


def _recover_pair(
    *, folder: Path, index: _Index, options: dict[str, list[_Output]]
) -> None:
    """Require domain and coverage to survive on the same complete side."""

    for intended in (True, False):
        pair = {}
        for name in _PAIR:
            change = index.replacements[name]
            entry = change.intended if intended else change.previous
            if entry is not None and any(entry is side for side in options[name]):
                pair[name] = entry
        if len(pair) != len(_PAIR):
            continue
        index.candidates.update(pair)
        if all(
            _dependencies_match(folder=folder, index=index, name=key) for key in _PAIR
        ):
            return
    for name in _PAIR:
        index.candidates.pop(name, None)


def _recover_replacements(
    *, folder: Path, index: _Index, names: tuple[str, ...], renamed: set[str]
) -> None:
    """Offer the intended side only when the pending rename reached its path."""

    options = {
        name: _surviving_outputs(
            folder=folder, index=index, name=name, renamed=name in renamed
        )
        for name in names
    }
    recovered = {name: sides[0] for name, sides in options.items() if sides}
    preview = index.model_copy()
    preview.candidates = index.candidates | recovered
    for name, sides in options.items():
        if name in _PAIR or name == "document.json":
            continue
        preview.candidates.pop(name, None)
        for side in sides:
            preview.candidates[name] = side
            if _dependencies_match(folder=folder, index=preview, name=name):
                break
            # An interruption can leave the previous intact answer on disk
            # with obsolete links. Recheck it privately before rebinding.
            if (
                name.startswith(
                    ("page_breaks/", "assembly/decision-", "assembly/chain-")
                )
                and side is index.replacements[name].previous
            ):
                break
            del preview.candidates[name]
    if set(_PAIR).issubset(options):
        _recover_pair(folder=folder, index=preview, options=options)
    document = "document.json"
    if document in names:
        chosen = preview.candidates.get(document)
        if chosen is None:
            index.dependencies.pop(document, None)
            index.dependencies.pop("translation", None)
        else:
            index._recover_document(
                renamed=chosen is index.replacements[document].intended
            )
    index.candidates = preview.candidates
    for name in names:
        del index.replacements[name]


def _recover_writes(
    *, folder: Path, index: _Index, shared: tuple[str, ...] = ()
) -> set[str]:
    """Recognize a rename only under the binding that recorded the pending write."""

    active = _ACTIVE.get()
    renamed: set[str] = set()
    if active is None:
        return renamed
    for key, entry in list(index.pending_writes.items()):
        name = entry.file
        if folder != active.selected and name not in shared:
            continue
        if _check_destination(folder / key) is not None:
            if not _matches_file(expected=entry.sha256, folder=folder, key=key):
                # A changed remnant cannot later prove a completed rename.
                del index.pending_writes[key]
            continue
        path = folder / name
        _check_destination(path=path, planning=True)
        if _matches_file(expected=entry.sha256, folder=folder, key=name):
            renamed.add(name)
            _recover_owner(entry=entry, index=index, path=path)
            if _is_asset(name):
                active.asset_hashes[path] = entry.sha256
            if (
                name in ("report.html", "schema_proposed.json")
                or name in index.replacements
            ):
                active.renamed.add(folder / key)
        elif folder != active.selected and name != "uploads.json":
            continue
        del index.pending_writes[key]
    return renamed


def _recovered_folder(folder: Path) -> bool:
    """Recognize a moved result beside a supplied schema.

    The adjacent index can restrict selection. It never grants permission
    or supplies paths to follow.
    """

    path = folder / _INDEX
    _reject_link(path)
    try:
        data = files._checked_bytes(path)
    except FileNotFoundError:
        return False
    except OSError:
        raise ConfigError(
            "Cannot check the recovery setting beside the supplied schema."
        )._for_display() from None

    # An unrelated file can have the same name. A damaged PDF digest
    # does not cancel the recovery setting on a recognizable result.
    try:
        value = json.loads(data)
    except (RecursionError, ValueError):
        return False
    return (
        isinstance(value, dict)
        and value.get("recover_obscured") is True
        and ("pdf_sha256" in value or "outputs" in value)
    )


def _reject_link(path: Path) -> None:
    """Refuse symbolic links before following them."""

    if path.is_symlink() or path.is_junction():
        raise OutputError(f"Unsafe symbolic link in output path {path}")._for_display(
            "Unsafe symbolic link in an output path."
        )


def _relative(name: str) -> None:
    """Reject absolute paths, parent traversal and nonlocal report URLs."""

    if not re.fullmatch(r"[a-zA-Z0-9_./-]+", name) or any(
        part.casefold() in {"", ".", "..", "recovered"} for part in name.split("/")
    ):
        raise OutputError("Unsafe relative output path")._for_display()


def _release_requests(*, entry: _Output, folder: Path) -> None:
    """Use the durable records for later rewrites, including a new review."""

    active = _ACTIVE.get()
    if not entry.requests or active is None or folder != active.selected:
        return
    saved = {record.fingerprint for record in entry.requests}
    active.completed = {
        inputs: result
        for inputs, result in active.completed.items()
        if result.fingerprint not in saved
    }


def _remember_journal(journal: "_Journal") -> None:
    """Share the history checked before preparing the output folder."""

    active = _ACTIVE.get()
    if active is not None:
        active.journal = journal


def _remove_old_crops(*, folder: Path, page_index: int) -> list[Path]:
    """Retire obsolete crops only after the replacement page is on disk."""

    active = _ACTIVE.get()
    if active is None or active.inspecting or folder != active.selected:
        return []
    with active.lock:
        index = active.indexes[folder]
        stale = _unused_crops(index=index, page_index=page_index)
        page = f"pages/{page_index:04d}.json"
        if (
            not stale
            or page not in index.outputs
            or not _owns_file(digest=index.outputs[page].sha256, path=folder / page)
        ):
            return []

        _withdraw(folder=folder, index=index, names=stale)
        removed = []
        for name in sorted(stale):
            path = folder / name
            if _matches_asset(path):
                _check_destination(path)
                if _report_protected(folder):
                    continue
                _unlink(path)
                removed.append(path)
        _persist_writes(folder=folder, index=index)
        return removed


def _replace_results(
    *,
    data: dict[str, bytes],
    entries: dict[str, _Output],
    folder: Path,
    index: _Index,
    pending_review: bool = False,
) -> None:
    """Journal the whole selection before replacing the first file."""

    _check_results(data=data, entries=entries)
    for name, entry in entries.items():
        previous = index._lookup(name)
        if previous is not None and index.owned_files.get(name) != previous.sha256:
            previous = None
        index.replacements[name] = _Replacement(intended=entry, previous=previous)
        index.candidates.pop(name, None)
    _withdraw(
        folder=folder,
        index=index,
        names=set(entries),
        replacement=entries.get("document.json"),
    )
    pending = index.pending_writes.copy()
    for name, content in data.items():
        change = index.replacements[name]
        owner = index.owned_files.get(name)
        # A different review or terminal retry decision needs its own rename
        # even when the answer serializes to the previous bytes.
        if (
            owner == change.intended.sha256
            and (not change.intended.requests or change.previous == change.intended)
            and _matches_file(expected=owner, folder=folder, key=name)
        ):
            continue
        files.replace_bytes(data=content, path=folder / name)
    _restore(
        folder=folder,
        index=index,
        pending=pending,
        pending_review=pending_review,
        ready=entries,
    )


def _replaceable(*, digest: str, index: _Index, name: str, path: Path) -> bool:
    """Allow exact writes, deliberate proposal overwrite and limited JSON repair."""

    owner = index.owned_files.get(name)
    if name == "schema_proposed.json":
        active = _ACTIVE.get()
        if active is not None and active.overwrite:
            return True
        # A generated proposal can be reformatted between calls. An edit
        # with different canonical content must stay in place.
        return _proposal_matches(index=index, sha256=_schema_file(path).sha256)
    if owner is None:
        return False
    if owner == digest:
        return True
    return name.endswith(".json") and not _is_answer(name) and not _is_asset(name)


def _report_protected(folder: Path) -> bool:
    """Return whether existing HTML must stay in place with its linked images."""

    path = folder / "report.html"
    return _check_destination(path) is not None and not _matches_asset(path)


def _requests(
    *, data: bytes, index: _Index, origin: _Origin, value: dict[str, Any]
) -> list[_Producer | _Review]:
    """Carry proven originals through local changes and review replacement."""

    key, name = origin.fingerprint, origin.name
    if not _has_model(name):
        return []
    active = _ACTIVE.get()
    if active is None:
        raise RuntimeError("Missing output session.")
    try:
        result = _typed_result(data=data, name=name, value=value)
        records = answers._records(
            completed=active.completed,
            label=active.targets.get(key),
            outcomes=_outcomes(origin=origin, result=result),
            previous=_previous_requests(active=active, index=index, key=key, name=name),
        )
        if any(record is None for record in records):
            raise ValueError("Unproven request.")
        return [record for record in records if record is not None]
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        raise OutputError(
            f"Cannot verify the requests for {name}."
        )._for_display() from None


def _restore(
    *,
    folder: Path,
    index: _Index,
    pending: dict[str, _Pending],
    pending_review: bool = False,
    ready: dict[str, _Output],
) -> None:
    """Publish verified writes alongside any separately validated candidates."""

    # A validated document, mapping or window can use an interrupted answer.
    # Include just those answers in the same commit as their consumer.
    ready = ready | {
        key: index.candidates[key]
        for entry in ready.values()
        for key in entry.dependencies
        if key in index.candidates and _is_answer(key)
    }
    active = _ACTIVE.get()
    if active is None or any(
        name not in index.replacements and entry._admission(name) not in active.admitted
        for name, entry in ready.items()
    ):
        raise OutputError(
            "A saved candidate needs validation before publication."
        )._for_display()
    if "schema_notes.json" in ready and "schema_notes.json" in index.candidates:
        ready["schema_notes.json"] = _rebind_notes(
            entry=ready["schema_notes.json"], index=index
        )
    selected = index.model_copy()
    selected.outputs = index.outputs | ready
    selected.pending_writes = pending
    selected.candidates = {
        name: entry for name, entry in index.candidates.items() if name not in ready
    }
    selected.replacements = {
        name: change for name, change in index.replacements.items() if name not in ready
    }
    if "document.json" in ready:
        selected.dependencies = _retained_inputs(index)
    # _replace_results checked the serialized bytes before installation.
    # A restored candidate still needs its own file and dependency checks.
    verified = frozenset(ready.keys() & index.replacements.keys())
    for name, entry in ready.items():
        path = folder / name
        if (
            selected.owned_files.get(name) != entry.sha256
            or (name not in verified and not _matches_bytes(entry=entry, path=path))
            or not _dependencies_match(
                folder=folder, index=selected, name=name, verified=verified
            )
        ):
            raise OutputError(
                f"Cannot verify the saved inputs for {path}"
            )._for_display()
    if pending_review:
        for name in ready:
            selected.candidates[name] = selected.outputs.pop(name)
    _save(folder=folder, index=selected)
    index.outputs = selected.outputs
    index.candidates = selected.candidates
    index.dependencies = selected.dependencies
    index.pending_writes = selected.pending_writes
    index.replacements = selected.replacements
    active = _ACTIVE.get()
    if active is not None and "document.json" in ready:
        active.pending_plain = {}


def _result_files(*, name: str, value: dict[str, Any]) -> set[str]:
    """List the files a result needs before linking its schema or paired file."""

    names = {"document.json"} if name == "schema_notes.json" else set()
    if name == "pdf_survey.json":
        names.add("pdf_facts.json")
    elif name.startswith("pages/"):
        names.update(
            item["figure"]["crop"]
            for item in value["items"]
            if item.get("figure") and item["figure"]["crop"] is not None
        )
    elif name.startswith("page_breaks/"):
        names.update(
            f"pages/{value[side]:04d}.json"
            for side in ("earlier_page_index", "later_page_index")
        )
    elif name.startswith("assembly/chain-"):
        names.update(_chain_links(value))
    elif name.startswith("assembly/decision-"):
        names.update(_decision_links(value))
    elif name == "document.json":
        assembly = value["assembly"]
        names.update(assembly["inputs"]["files"])
        for part in (assembly, value.get("translation") or {}):
            names.update(answer["file"] for answer in part.get("answers", []))
    elif name == "schema_notes.json" and value["answer"] is not None:
        names.add(value["answer"]["file"])
    elif name == "domain.json":
        names.update(("document.json", "schema_notes.json"))
        names.update(answer["file"] for answer in value["answers"])
    return names


def _result_matches(*, entry: _Output, name: str, value: dict[str, Any]) -> bool:
    """Require the original inputs and the complete set of recorded dependencies."""

    if entry.fingerprint != _entry_inputs(digest=entry.sha256, name=name, value=value):
        return False
    if name.startswith("assembly/chain-"):
        return value["kind"] == "chain" and entry.dependencies == _chain_links(value)
    if name.startswith("assembly/decision-"):
        return (
            value["kind"] == "decision"
            and Path(name).name
            == answers.answer_file_name(fingerprint=entry.fingerprint, kind="decision")
            and entry.dependencies == _decision_links(value)
        )
    if name.startswith("page_breaks/"):
        return entry.dependencies == _break_links(value)
    names = _result_files(name=name, value=value)
    if name in _PAIR:
        names.update(set(_PAIR) - {name})
    if name == "schema_notes.json" and "schema_proposed.json" in entry.dependencies:
        names.add("schema_proposed.json")
    return names == entry.dependencies.keys()


def _retained_inputs(index: _Index) -> _Retained:
    """Carry held plain versions only for the document being published."""

    retained = index.dependencies.copy()
    retained.pop("document.json", None)
    if "document.json" in index.replacements:
        retained.pop("translation", None)
        active = _ACTIVE.get()
        if active is not None and active.pending_plain:
            retained["translation"] = active.pending_plain
    return retained


def _retained_run(index: _Index) -> _Retained:
    """Keep the original PDF and run hashes for checking prior spend only."""

    entry = index.outputs.get("run.json")
    if entry is not None:
        return {"run.json": (index.pdf_sha256, entry.sha256)}
    hashes = index.dependencies.get("run.json")
    return {"run.json": hashes} if hashes is not None else {}


def _retract_report(active: _Session) -> None:
    """Remove a failed report without trusting its changed inputs."""

    folder = active.selected
    path = folder / "report.html"
    index = active.indexes[folder]
    active.report_installed = False
    try:
        _check_replacement(path=folder / _INDEX)
        _unlink(path)
    finally:
        active.asset_hashes.pop(path, None)
        index.outputs.pop(path.name, None)
        _save(folder=folder, index=index)


def _root(path: Path) -> Path:
    """Resolve an ordinary result root before looking for saved work."""

    _reject_link(path)
    folder = path.resolve()
    if _in_recovered(folder) or _in_recovered(path.absolute()):
        raise OutputError(
            "A recovered directory cannot be an ordinary output root"
        )._for_display()
    return folder


def _run_files(*, index: _Index, value: dict[str, Any]) -> set[str]:
    """Include the outputs a run actually reached, including partial pages."""

    outputs = {path for step in value["steps"] for path in step["outputs"]}
    return {
        name
        for name in index.outputs
        if (
            (name in outputs and name != "schema_proposed.json")
            or (
                name.startswith(("pages/", "page_breaks/"))
                and name.split("/")[0] + "/" in outputs
            )
        )
    }


def _same_schema_source() -> bool:
    """Check whether a supplied name still selects the same kind of file.

    A link may switch between an independent snapshot and the editable
    schema even when the two files have identical contents.
    """

    active = _ACTIVE.get()
    if active is None:
        return False
    notes = active.indexes[active.selected]._lookup("schema_notes.json")
    return notes is not None and _local_schema() == (
        "schema_proposed.json" in notes.dependencies
    )


def _save(*, folder: Path, index: _Index) -> None:
    """Replace the complete index in one atomic write."""

    if "report.html" not in index.outputs:
        _withdraw_report(folder)
    files.replace_bytes(
        data=(index.model_dump_json(indent=2) + "\n").encode(), path=folder / _INDEX
    )


def _schema_current(entry: _Output, *, folder: Path, index: _Index) -> bool:
    """Recheck the selected local schema without following a saved path."""

    expected = entry.dependencies.get("schema_proposed.json")
    if entry.proposal_sha256 is not None:
        if not _supplied_schema_matches(entry, index=index):
            return False
        if expected is None:
            return True
    elif expected is None or not _owns_schema(index):
        return False
    selected = _schema_file(folder / "schema_proposed.json")
    return selected.sha256 == expected and (
        (
            entry.proposal_sha256 is None
            and _proposal_matches(index=index, sha256=expected)
        )
        or not selected.problems
    )


def _schema_file(path: Path) -> schema_rules._SchemaFile:
    """Decode a supplied file or reuse the local proposal already read for this call."""

    active = _ACTIVE.get()
    if active is None:
        raise RuntimeError("Missing output session")
    local = path == _selected_proposal()
    if local and active.proposal is not None:
        return active.proposal
    try:
        data = _read_output(path).data if local else files._checked_bytes(path)
    except (OSError, OutputError) as error:
        selected = schema_rules._SchemaFile(
            problems=[f"the file cannot be read: {error}"]
        )
    else:
        selected = schema_rules._schema_object(data)
    if local:
        active.proposal = selected
    return selected


def _schema_fingerprint(
    *, index: _Index, issuer: str | None = None, sha256: str
) -> str:
    """Bind canonical content to the original PDF, permission and exact write."""

    name = "schema_proposed.json"
    pdf = index.pdf_sha256 if issuer is None else issuer.removeprefix("sha256:")
    return fingerprint(
        [pdf, index.recover_obscured, name, sha256, index.owned_files.get(name)]
    )


def _schema_hashes(index: _Index) -> tuple[str, ...]:
    """Keep the same generation evidence after withdrawing the published output."""

    entry = index.outputs.get("schema_proposed.json")
    if entry is None or entry.proposal_sha256 is None:
        return index.proposal_sha256
    return entry.proposal_sha256, f"sha256:{index.pdf_sha256}", entry.fingerprint


def _schema_indexed() -> bool:
    """Check for notes to reconsider before a pause, including suspended ones."""

    active = _ACTIVE.get()
    return (
        active is not None
        and active.indexes[active.selected]._lookup("schema_notes.json") is not None
    )


def _schema_input(path: Path) -> _Input:
    """Require the supplied input to belong to an allowed result directory."""

    active = _ACTIVE.get()
    if active is None:
        raise RuntimeError("Missing output session")
    source = next(item for item in active.inputs if item.label == "schema")
    if source.path != path:
        raise ConfigError("Unexpected schema input.")._for_display()
    folder = source.resolved.parent
    if (
        (_in_recovered(path) or _in_recovered(source.resolved))
        and (not authorized() or not source.resolved.is_relative_to(active.selected))
    ) or (folder != active.selected and _recovered_folder(folder)):
        raise ConfigError(
            "A recovered schema requires permission for its own PDF"
        )._for_display()
    return source


def _schema_link(entry: _Output, *, index: _Index, value: dict[str, Any]) -> bool:
    """Require the notes to record the current schema origin as well as its value."""

    expected = entry.dependencies.get("schema_proposed.json")
    if entry.proposal_sha256 is not None:
        if value["schema_source"] != "user":
            return False
        if expected is None:
            return True
    else:
        # The same JSON can be a proposal for one generation and an edit
        # of another. Reuse only the matching proposal or mapping.
        generated = _proposal_matches(index=index, sha256=expected)
        if value["schema_source"] != ("proposed" if generated else "edited"):
            return False
    return expected == schema_rules.canonical_sha256(value["domain_schema"])


def _schema_notes() -> dict[str, SchemaNotesFile]:
    """Share reconstructed notes within a single operation."""

    active = _ACTIVE.get()
    return active.schema_notes if active is not None else {}


def _schema_packs() -> dict[str, "EvidencePack"]:
    """Share printed evidence within a single operation."""

    active = _ACTIVE.get()
    return active.schema_packs if active is not None else {}


def _schema_plans() -> dict[str, "SchemaPlan"]:
    """Share checked submissions for one document and schema selection."""

    active = _ACTIVE.get()
    return active.schema_plans if active is not None else {}


def _schema_review(*, key: str, previous: str) -> None:
    """Remember which saved submission supplied this review."""

    active = _ACTIVE.get()
    if active is not None:
        active.schema_origins[key] = previous


def _selected_proposal() -> Path:
    """Return the editable path in the selected permission scope."""

    active = _ACTIVE.get()
    if active is None:
        raise RuntimeError("Missing output session")
    return active.selected / "schema_proposed.json"


def _single_file(stat: os.stat_result) -> bool:
    """Require a regular file with a usable file number and no hard-link aliases."""

    return S_ISREG(stat.st_mode) and stat.st_nlink == 1 and stat.st_ino != 0


def _source(path: Path) -> _Snapshot | None:
    """Look up a worker's input before dispatching to its dedicated thread.

    Parameters
    ----------
    path
        The PDF requested by the worker.

    Returns
    -------
    _Snapshot | None
        The call's source. Standalone workers have no output session.

    Raises
    ------
    PdfError
        If a worker requests a different PDF or the session has no input.
    """

    active = _ACTIVE.get()
    if active is None:
        return None
    if (
        active.source is None
        or active.source.path != path
        or active.source.snapshot_sha256 != _snapshot_sha256(active.source.sha256)
    ):
        raise PdfError("The PDF does not match this call.")._for_display()
    return active.source


def _stale_schema(folder: Path) -> bool:
    """Recheck the local proposal only if the published notes used it."""

    bound = _locate(folder / "schema_notes.json")
    if bound is None:
        return False
    index, name = bound
    notes = index.outputs.get(name)
    if notes is None:
        return False
    try:
        content = _read_output(folder / name)
        if content.sha256 != notes.sha256 or not _schema_link(
            notes, index=index, value=json.loads(content.data)
        ):
            return True
    except (KeyError, OSError, RecursionError, TypeError, ValueError):
        return True
    return not _schema_current(notes, folder=folder, index=index)


def _stat(path: Path) -> os.stat_result | None:
    """Treat only an absent file as a free path."""

    try:
        return path.stat()
    except FileNotFoundError:
        return None
    except OSError:
        raise OutputError(
            "Cannot check an input or output path."
        )._for_display() from None


def _status(path: Path) -> os.stat_result | None:
    """Inspect one output path without following links."""

    try:
        stat = path.lstat()
    except FileNotFoundError:
        return None
    except OSError:
        raise OutputError("Cannot check an output path.")._for_display() from None
    if not (S_ISDIR(stat.st_mode) or S_ISREG(stat.st_mode)) or path.is_junction():
        raise OutputError(
            "An output path requires a regular file or directory."
        )._for_display()
    return stat


def _step_paths(*, folder: Path, overwrite: bool) -> Generator[Path]:
    """Check existing destinations before requests determine the final names.

    Overwrite reserves each answer folder. Ordinary runs can still read a
    separate input there unless it shares a generated or temporary name.
    """

    if not folder.exists():
        return
    if not folder.is_dir():
        raise ConfigError("An output folder conflicts with a file.")._for_display()
    if folder.name == "report":
        yield from files._temporary_paths(folder)
        return
    for path in folder.iterdir():
        if files._TEMP_NAME.search(path.name) or _ANSWER_FILE.fullmatch(path.name):
            yield path
        elif folder.name in _ANSWER_FOLDERS:
            if overwrite and not path.is_dir(follow_symlinks=False):
                yield path
        elif path.suffix.casefold() in {".json", ".png", ".jpg"}:
            yield path


def _supplied_schema() -> _Input | None:
    """Return the supplied target resolved and checked at the start of the call."""

    active = _ACTIVE.get()
    return active.supplied if active is not None else None


def _supplied_schema_hash(*, index: _Index, local: str | None, notes: str) -> str:
    """Bind supplied notes to the selected source and choice of editable file.

    A missing dependency must not turn a local selection into an independent
    snapshot. This hash grants no permission to change the selected file.
    """

    return fingerprint(
        [index.pdf_sha256, index.recover_obscured, "schema_notes.json", notes, local]
    )


def _supplied_schema_matches(entry: _Output, *, index: _Index) -> bool:
    """Verify the original choice independently of any generation history."""

    return entry.proposal_sha256 == _supplied_schema_hash(
        index=index,
        local=entry.dependencies.get("schema_proposed.json"),
        notes=entry.sha256,
    )


def _survey_candidate(path: Path) -> tuple[PdfSurvey, list[_Review | None]] | None:
    """Open an intact aggregate privately before checking each actual request.

    A new facts dependency can change any subset of the ranges. Never use
    this path for publication or allow it to admit an unchecked candidate.
    """

    return _page_result(model_type=PdfSurvey, path=path)


def _survey_checked(
    *, facts: PdfFacts, records: list[_Review | None], survey: PdfSurvey
) -> None:
    """Remember an exact replay without admitting the file for publication."""

    active = _ACTIVE.get()
    if active is not None:
        digest = _facts_digest(facts.model_dump(mode="json"))
        active.checked_evidence[prompt_hash(digest, records, survey)] = True


def _survey_source(path: Path) -> None:
    """Carry proven parts from this source through a local or partial rewrite."""

    active = _ACTIVE.get()
    if active is not None:
        active.survey_source = path


def _surviving_answers(
    *, data: bytes, name: str, sides: list[_Output]
) -> list[_Output]:
    """Keep proven answers private until the planner checks current inputs.

    Equal bytes can have different request records. Prefer complete proof
    and preserve the intended side first within each group. A changed check
    or a missing review can leave other parts of the file usable.
    """

    complete = []
    partial = []
    for entry in sides:
        try:
            _, history = _recorded_outcomes(data=data, entry=entry, name=name)
        except (
            AttributeError,
            FileNotFoundError,
            IndexError,
            KeyError,
            RecursionError,
            TypeError,
            ValueError,
        ):
            continue
        if all(history):
            complete.append(entry)
        elif any(history):
            partial.append(entry)
    return complete + partial


def _surviving_documents(
    *, data: bytes, folder: Path, index: _Index, sides: list[_Output]
) -> list[_Output]:
    """Prefer a complete document, keeping intact variants for a local rebuild."""

    active = _ACTIVE.get()
    if active is None:
        return []
    name = "document.json"
    hashes = index.dependencies.get(name)
    complete = []
    held = []
    for entry in sides:
        position = 0 if entry is index.replacements[name].intended else 1
        if hashes is not None and (
            len(hashes) == 1 or hashes[position] != entry.sha256
        ):
            continue
        if not _matches_document(active=active, data=data, entry=entry):
            continue
        preview = index.model_copy(
            update={"candidates": index.candidates | {name: entry}}
        )
        if _dependencies_match(folder=folder, index=preview, name=name):
            complete.append(entry)
        else:
            held.append(entry)
    return complete + held


def _surviving_outputs(
    *, folder: Path, index: _Index, name: str, renamed: bool
) -> list[_Output]:
    """Check both records against the confined owned file, before dependencies."""

    path = folder / name
    _locate(path)
    owner = index.owned_files.get(name)
    if owner is None or not _matches_file(expected=owner, folder=folder, key=name):
        return []
    content = _read_output(path)
    data = content.data
    change = index.replacements[name]
    sides = [
        entry
        for entry in (change.intended if renamed else None, change.previous)
        if entry is not None and entry.sha256 == owner
    ]
    if name == "document.json":
        return _surviving_documents(data=data, folder=folder, index=index, sides=sides)
    if _has_model(name):
        return _surviving_answers(data=data, name=name, sides=sides)
    return [
        entry
        for entry in sides
        if _matches_data(content=content, entry=entry, name=name)
    ]


def _suspend_asset(*, index: _Index, name: str) -> None:
    """Keep the exact previous bytes identifiable across standalone calls."""

    entry = index.outputs[name]
    entry.dependencies = {}
    entry.fingerprint = entry.suspended_fingerprint(name)


def _target(*, key: str, label: str) -> None:
    """Associate a planned window, chain or printed batch with its file."""

    active = _ACTIVE.get()
    if active is not None:
        active.targets[key] = label


def _typed_result(*, data: bytes, name: str, value: dict[str, Any]) -> _Result:
    """Read the strict file shape for the recorded role and path."""

    if name == "pdf_survey.json":
        return PdfSurvey.model_validate_json(data)
    if name.startswith("pages/"):
        return PageFile.model_validate_json(data)
    if name.startswith("page_breaks/"):
        return BreakFile.model_validate_json(data, strict=True)
    if name.startswith("assembly/chain-"):
        return ChainAnswerFile.model_validate_json(data, strict=True)
    if name.startswith("assembly/decision-"):
        return DecisionAnswerFile.model_validate_json(data, strict=True)
    return _ANSWER_TYPES[value["kind"]].model_validate_json(data)


def _unlink(path: Path) -> None:
    """Remove a proven output without touching an input."""

    active = _ACTIVE.get()
    if active is None or active.inspecting:
        raise OutputError("Deletion requires a writable output folder.")._for_display()
    with active.lock:
        _check_destination(path)
        path.unlink()
        active._forget(path)


def _unused_crops(*, index: _Index, page_index: int) -> set[str]:
    """Find this page's indexed crops that no published result still needs."""

    pattern = re.compile(rf"figures/p{page_index:04d}-[0-9]{{3,}}\.png")
    candidates = {
        name
        for name, entry in index.outputs.items()
        if pattern.fullmatch(name)
        and entry.fingerprint != entry.suspended_fingerprint(name)
    }
    for entry in index.outputs.values():
        candidates.difference_update(entry.dependencies)
        if not candidates:
            break
    return candidates


def _visibility(inputs: _RequestInputs) -> str | None:
    """Check measurement and rendering versions only where they were used."""

    if inputs.step == "survey":
        return _visibility_sha256()
    if inputs.page_index is not None:
        return rendering._page_visibility_sha256()
    return None


def _visible_fingerprint(
    *, pdf_sha256: str, prompt_sha256: str, transport: bool, visibility_sha256: str
) -> str:
    """Bind the complete request to the source bytes and visibility rule."""

    return fingerprint(
        {
            "prompt_sha256": prompt_sha256,
            "snapshot_sha256": _transport_sha256(pdf_sha256)
            if transport
            else _snapshot_sha256(pdf_sha256),
            "visibility_sha256": visibility_sha256,
        }
    )


def _warn_repair(*, index: _Index, name: str, previous: str | None) -> None:
    """Report a repair even when overwrite or withdrawal skipped the reader."""

    if previous is None or name == "schema_proposed.json":
        return
    if index.owned_files.get(name) == previous:
        return
    for issued in coroutines._COLLECTED.get() or ():
        if issued.code == "damaged_output" and issued.details.get("file") == name:
            return
    coroutines.warn(
        code="damaged_output",
        details={"file": name},
        message=f"{name} differs from its recorded write. Pydelity is rebuilding it.",
    )


def _window_plans() -> dict[str, "PlannedWindow"]:
    """Share the checked selection for each window within one operation."""

    active = _ACTIVE.get()
    return active.window_plans if active is not None else {}


def _window_review(*, key: str, previous: str) -> None:
    """Identify the submission carrying the matching verifier record."""

    active = _ACTIVE.get()
    if active is not None:
        active.window_origins[key] = previous


def _withdraw(
    *,
    folder: Path,
    index: _Index,
    names: set[str],
    replacement: _Output | None = None,
) -> None:
    """Unpublish stale results before the first replacement or model call."""

    active = _ACTIVE.get()
    # On a PDF switch the in-memory index already excludes the old HTML.
    # Commit its withdrawal before changing even the first file on disk.
    stale_report = (
        active is not None
        and "report.html" not in index.outputs
        and folder / "report.html" in active.asset_hashes
    )
    removed = _dependents(entries=index.outputs, names=names).intersection(
        index.outputs
    )
    discarded = {key for key in names.intersection(index.candidates) if _is_answer(key)}
    index._retain_dependencies(removed)
    if (
        "document.json" in names
        and replacement is not None
        and "document.json" in index.dependencies
    ):
        index._replace_document(
            intended=active.pending_plain if active is not None else {},
            replacement=replacement,
        )
    elif "schema_proposed.json" in names:
        index.proposal_sha256 = _schema_hashes(index)
    elif (
        not removed
        and not discarded
        and not stale_report
        and names.isdisjoint(index.replacements)
    ):
        return
    for key in discarded:
        del index.candidates[key]
    for key in removed:
        if key == "report/manifest.json" and key not in names:
            # Replacing a JPEG can be interrupted before the new manifest.
            _suspend_asset(index=index, name=key)
        elif _can_suspend(key) and key not in index.replacements:
            index.candidates[key] = index.outputs.pop(key)
        else:
            del index.outputs[key]
    _save(folder=folder, index=index)


def _withdraw_report(folder: Path) -> None:
    """Withdraw only the exact report whose inputs are no longer published."""

    active = _ACTIVE.get()
    if active is None:
        return
    path = folder / "report.html"
    if folder != active.selected:
        # Only a shared input repair can retire an interrupted root report.
        _recover_writes(
            folder=folder, index=active.indexes[folder], shared=("report.html",)
        )
    if path in active.asset_hashes:
        _check_destination(path)
        if _owns_output(
            digest=active.asset_hashes[path], folder=folder, name="report.html"
        ):
            _unlink(path)
        del active.asset_hashes[path]


def _wording() -> dict[str, "_Wording"]:
    """Share the selected translations, runs and objections for this operation."""

    active = _ACTIVE.get()
    return active.wording if active is not None else {}


def _write_folder(*, active: _Session, path: Path) -> Path:
    """Confine metadata and replacements to the selected output or shared root."""

    if path.is_relative_to(active.selected):
        return active.selected
    if path.parent == active.root and path.name in (_INDEX, *_NEUTRAL, "uploads.json"):
        return active.root
    raise OutputError("Cannot write outside the selected output.")._for_display()


def _write_image(
    *, data: bytes, page: str | None = None, path: Path, recipe: str
) -> None:
    """Publish a newly encoded image and refresh a retained page's link."""

    active = _ACTIVE.get()
    if active is None or active.inspecting:
        raise OutputError("An image needs a writable output session.")._for_display()
    with active.lock:
        bound = _locate(path)
        if bound is None or not bound[1].startswith(("figures/", "report/pages/")):
            raise OutputError("Invalid image path.")._for_display()
        index, name = bound
        if page is not None:
            _crop_owner(folder=active.selected, name=name, page=page)
        _publish(data=data, image_recipe=recipe, path=path)
        active.asset_hashes[path] = index.outputs[name].sha256


def _write_proposal(*, path: Path, schema: dict[str, JsonValue]) -> None:
    """Publish the generated value and use it directly for the new notes."""

    active = _ACTIVE.get()
    if active is None or active.supplied is not None or path != _selected_proposal():
        raise OutputError("Cannot replace a supplied schema.")._for_display()
    text = json.dumps(schema, allow_nan=False, ensure_ascii=False, indent=2)
    data = (text + "\n").encode()
    digest = schema_rules.canonical_sha256(schema)
    with active.lock:
        entry = _entry(data=data, index=active.indexes[active.selected], name=path.name)
        entry.proposal_sha256 = digest
        _publish(data=data, path=path, snapshot=entry)
        active.proposal = schema_rules._SchemaFile(
            problems=[], schema=schema, sha256=digest
        )


def asset(*, folder: Path, name: str, sha256: str | None = None) -> bool:
    """Check a relative image link and the bytes of its target."""

    _relative(name)
    try:
        content = _read_result(folder / name)
    except FileNotFoundError:
        return False
    return sha256 is None or content.sha256 == f"sha256:{sha256}"


def authorized() -> bool:
    """Return the permission applied to the selected result."""

    active = _ACTIVE.get()
    return active is not None and active.root != active.selected


def bind(
    *, digest: str, grant: str | bool, overwrite: bool, root: Path, schema: Path | None
) -> Path:
    """Select a result directory only after hashing the opened PDF."""

    active = _ACTIVE.get()
    if active is None:
        raise RuntimeError("Missing output session")
    if active.source is None or active.source.sha256 != digest:
        raise PdfError("The PDF does not match this call.")._for_display()
    if grant is not False and grant != digest:
        raise ConfigError(
            "recover_obscured must match the SHA-256 of the selected PDF"
        )._for_display()
    authorized = not active.neutral and (active.direct is True or grant == digest)
    active.root = _root(root)
    for name in _SHARED:
        _reject_link(active.root / name)
    folder = active.root
    if authorized:
        _reject_link(folder / "recovered")
        folder = folder / "recovered" / digest
    active.selected = folder
    if schema is not None:
        active.supplied = _schema_input(schema)
    active.overwrite = overwrite
    _preflight(active)
    for place in dict.fromkeys((folder, active.root)):
        _bind_index(active=active, digest=digest, folder=place)
    _check_shared_report(active)
    return folder


def check_identity(*, digest: str, recovered: object = None) -> None:
    """Reject saved PDF identities inconsistent with the selected binding."""

    active = _ACTIVE.get()
    if active is not None and (
        digest != active.indexes[active.selected].pdf_sha256
        or (recovered is not None and recovered is not authorized())
    ):
        raise OutputError(
            "Saved PDF or recovery permission disagrees with current.json"
        )._for_display()


def damaged(path: Path) -> bool:
    """Check for changed bytes without using the file as an input."""

    bound = _locate(path)
    if bound is None or not path.is_file():
        return False
    index, name = bound
    entry = index._lookup(name)
    return entry is not None and entry.sha256 != _read_output(path).sha256


def document_fingerprint(value: dict[str, Any]) -> str:
    """Identify the assembled document including its translation, if present."""

    return fingerprint(
        {key: part for key, part in value.items() if key != "pydelity_version"}
    )


@contextmanager
def inspection(path: Path, *, digest: str | None) -> Generator[Path]:
    """Read a bound directory without opening the PDF or writing anything."""

    with session(direct=None, neutral=False) as active:
        if digest is not None and (
            not isinstance(digest, str) or not _DIGEST.fullmatch(digest.lower())
        ):
            raise OutputError(
                "Reading recovered results requires a matching SHA-256 digest"
            )._for_display()
        _reject_link(path)
        if digest is not None and path.absolute().parent.name == "recovered":
            if path.name != digest.lower():
                raise OutputError(
                    "The requested digest does not match the result directory"
                )._for_display()
            path = path.absolute().parent.parent
        active.root = _root(path)
        _check_ledger(active.root / _LEDGER)
        _check_ledger(active.root / _CHECKPOINT)
        folder = active.root
        if digest is not None:
            _reject_link(folder / "recovered")
            folder = folder / "recovered" / digest.lower()
        _check_folder(folder)
        if not folder.is_dir():
            raise OutputError(
                f"{folder} does not exist or is not a folder"
            )._for_display()
        active.selected = folder
        active.inspecting = True
        index = _index(active=active, authorized=digest is not None, folder=folder)
        if index is None:
            raise OutputError(
                f"Missing PDF and recovery binding in {folder / _INDEX}"
            )._for_display()
        active.indexes[folder] = index
        yield folder


def invalidate(*names: str) -> None:
    """Withdraw pending work while retaining unrelated completed answers."""

    active = _ACTIVE.get()
    if active is None or not names:
        return
    with active.lock:
        _withdraw(
            folder=active.selected,
            index=active.indexes[active.selected],
            names=set(names),
        )


def matches(*, content: _Content, model: BaseModel, path: Path) -> bool:
    """Check the exact bytes and original inputs of a saved result."""

    bound = _locate(path)
    if bound is None:
        return True
    index, name = bound
    entry = index._lookup(name)
    active = _ACTIVE.get()
    if entry is None or index.owned_files.get(name) != entry.sha256:
        return False
    if not _matches_data(content=content, entry=entry, name=name, planning=True):
        if (
            active is not None
            and not active.inspecting
            and content.sha256 != entry.sha256
        ):
            raise files._DamagedFile(path.name)
        return False
    if not _matches_model(entry=entry, model=model, name=name):
        return False
    if active is not None:
        active.admitted.add(entry._admission(name))
    return True


def notice() -> str:
    """Describe the effective permission without quoting PDF content."""

    if authorized():
        choice = (
            "Recovery of intentionally concealed content is on. Covered material, "
            "including deliberate concealment, can reach other step providers, "
            "caches, files and the report."
        )
    else:
        choice = (
            "Recovery of intentionally concealed content is off. Some steps "
            "still send the original PDF to their providers."
        )
    return f"{choice} pydelity neither identifies redactions nor sanitizes the PDF."


def page_checked(page: PageFile) -> None:
    """Remember a page that this call checked against the opened PDF."""

    active = _ACTIVE.get()
    if active is None:
        raise RuntimeError("Missing page preparation session")
    active.checked_pages[page.page_index] = page


def pair(*, coverage: BaseModel, domain: BaseModel, folder: Path) -> None:
    """Bind both output hashes before writing the domain and its coverage."""

    result, report = _PAIR
    data = {result: files._model_bytes(domain), report: files._model_bytes(coverage)}
    active = _ACTIVE.get()
    if active is None or active.inspecting or folder != active.selected:
        raise OutputError("Projection needs a writable output session.")._for_display()
    with active.lock:
        index = active.indexes[folder]
        for name in _PAIR:
            _check_replacement(path=folder / name, planning=True)
        entries = {
            name: _entry(data=content, index=index, name=name)
            for name, content in data.items()
        }
        entries[report].dependencies.update(entries[result].dependencies)
        entries[result].dependencies[report] = entries[report].sha256
        entries[report].dependencies[result] = entries[result].sha256
        _replace_results(data=data, entries=entries, folder=folder, index=index)


def prerequisite(path: Path) -> Path:
    """Prefer an authorized snapshot and otherwise check the neutral root."""

    if (
        authorized()
        and path.name in _NEUTRAL
        and not asset(folder=path.parent, name=path.name)
    ):
        return root(path.parent) / path.name
    return path


def previous(folder: Path, *, digest: str) -> dict[str, str]:
    """Identify replaced outputs without opening a different PDF's files."""

    active = _ACTIVE.get()
    if active is None or folder not in active.bindings:
        return {}
    index = _Index.model_validate_json(active.bindings[folder])
    if index.pdf_sha256 == digest:
        return {}
    return {
        name: index.pdf_sha256
        for name in ("run.json", "pdf_facts.json")
        if name in index.outputs
    }


def previous_document(folder: Path) -> bytes | None:
    """Read intact document bytes only as a source of whole-text variants.

    An answer can fail validation before the document is withdrawn. In that
    case its published hash still identifies the document's own bytes.
    """

    active = _ACTIVE.get()
    if active is None or active.inspecting or folder != active.selected:
        return None
    path = folder / "document.json"
    _locate(path)
    index = active.indexes[folder]
    entry = index._lookup("document.json")
    if entry is None or not _owned_result(
        entry=entry, index=index, name="document.json", path=path
    ):
        return None
    try:
        content = _read_output(path)
    except FileNotFoundError:
        return None
    if content.sha256 != entry.sha256:
        return None
    data = content.data
    return data if _matches_document(active=active, data=data, entry=entry) else None


def previous_plain() -> dict[str, str]:
    """Identify retained or withheld plain answers by their original sources."""

    active = _ACTIVE.get()
    if active is None:
        return {}
    pending = active.indexes[active.selected]._plain_hashes()
    if active.inspecting:
        # The inspected document has already passed its ownership and byte checks.
        return pending
    if pending and previous_document(active.selected) is not None:
        return pending
    return {}


def read(path: Path) -> bytes:
    """Read a result only after checking its current publication evidence."""

    return _read_result(path).data


def request(
    *,
    inputs: dict[str, Any],
    prompt: object,
    transport: bool = False,
    visibility_sha256: str | None = None,
) -> str:
    """Hash the stable prompt independently of runtime cost and concurrency."""

    digest = fingerprint(prompt)
    key = fingerprint(inputs | {"prompt_sha256": digest})
    if visibility_sha256 is not None:
        # Keep the full request digest in the index. This lets a reader verify
        # both rules before opening any saved hints, corrections or reviews.
        digest = key
        key = _visible_fingerprint(
            pdf_sha256=inputs["pdf_sha256"],
            prompt_sha256=digest,
            transport=transport,
            visibility_sha256=visibility_sha256,
        )
    return key


def retain_plain(hashes: dict[str, str]) -> None:
    """Keep plain answer hashes with the next document while simplification is off."""

    active = _ACTIVE.get()
    if active is not None:
        active.pending_plain = hashes


def root(folder: Path) -> Path:
    """Return the shared ledger and original-upload directory."""

    active = _ACTIVE.get()
    return folder if active is None else active.root


def select_outputs(*, expected: dict[str, str | None], folder: Path) -> None:
    """Publish only the original entries confirmed by the step's planner."""

    active = _ACTIVE.get()
    if active is None or active.inspecting:
        return
    with active.lock:
        index = active.indexes[folder]
        hidden = {
            name
            for name, key in expected.items()
            if name in index.outputs and key != index.outputs[name].fingerprint
        }
        ready = {
            name: entry
            for name, entry in index.candidates.items()
            if expected.get(name) == entry.fingerprint
            and entry._admission(name) in active.admitted
        }
        if not hidden and not ready:
            return
        # A standalone call can restore candidates under different settings.
        # A running record has no output dependencies yet.
        record = index.outputs.get("run.json")
        if record is not None and record.dependencies:
            hidden.add("run.json")
        if hidden:
            _withdraw(folder=folder, index=index, names=hidden)
        if ready:
            _restore(
                folder=folder, index=index, pending=index.pending_writes, ready=ready
            )


@contextmanager
def session(*, direct: bool | None, neutral: bool) -> Generator[_Session]:
    """Scope permission and result publication to the current call."""

    active = _Session(direct=direct, neutral=neutral)
    token = _ACTIVE.set(active)
    try:
        yield active
    finally:
        active.source = None
        _ACTIVE.reset(token)


def snapshot(path: Path, *, source: Path | None = None) -> None:
    """Copy an independently validated neutral prerequisite into the child."""

    source = prerequisite(path) if source is None else source
    if source != path:
        active = _ACTIVE.get()
        if (
            active is None
            or path.name not in _NEUTRAL
            or source != active.root / path.name
        ):
            raise OutputError(
                "Only matching neutral prerequisites may be copied"
            )._for_display()
        with active.lock:
            data = read(source)
            saved = active.indexes[active.root]._lookup(source.name)
            if (
                saved is None
                or active.indexes[active.root].pdf_sha256
                != active.indexes[active.selected].pdf_sha256
            ):
                raise FileNotFoundError(source)
            entry = saved.model_copy(deep=True)
            _publish(data=data, path=path, snapshot=entry)


def suspend_pages(folder: Path, *, include_survey: bool = False) -> None:
    """Hide unchecked results before publishing a survey or new run settings."""

    active = _ACTIVE.get()
    if active is not None:
        select_outputs(
            expected={
                name: None
                for name in active.indexes[folder].outputs
                if _can_suspend(name) and (include_survey or name != "pdf_survey.json")
            },
            folder=folder,
        )


def write(*, data: bytes, path: Path) -> None:
    """Serialize publication across page workers and report generation."""

    active = _ACTIVE.get()
    if active is None:
        files.replace_bytes(data=data, path=path)
        return
    with active.lock:
        if authorized() and path.name in _NEUTRAL:
            shared = active.root / path.name
            if _can_share(active=active, path=shared):
                _publish(data=data, path=shared)
        if path == active.selected / "report.html":
            with _guard_report(active):
                _publish(data=data, path=path)
        else:
            _publish(data=data, path=path)
