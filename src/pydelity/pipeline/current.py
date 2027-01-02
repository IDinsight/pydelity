"""Keep the files of one output folder.

``current.json`` lists the files pydelity wrote and the results a reader can see. A
changed result replaces an older one in two steps, so a stopped run leaves either
version whole. The steps decide what each file means and whether it is still current.
"""

# Standard Library
import json
import os
import re

from collections.abc import Collection, Generator, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from stat import S_ISDIR
from threading import RLock
from types import MappingProxyType
from typing import Annotated, Self

# Third Party Library
from pydantic import BaseModel, ConfigDict, Field, model_validator

# Package Library
from pydelity.errors import ConfigError, OutputError, for_display
from pydelity.utils import coroutines, files
from pydelity.utils.fingerprints import (
    FileOrigin,
    ProducerRecord,
    ReviewRecord,
    fingerprint,
)

_ANSWER_FILE = re.compile(flags=re.IGNORECASE, pattern=r"[a-z]+-[0-9a-f]{16}\.json")
_ANSWER_FOLDERS = ("assembly", "projection", "schema", "translation")
_DIGEST = re.compile("[0-9a-f]{64}")
_DOCUMENT = "document.json"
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
# These files hold spending and uploads for both recovery settings and every PDF.
_LEDGERS = ("cost_state.json", "cost.jsonl")
_NEUTRAL = ("pdf_facts.json", "pdf_survey.json")
_PAIR = ("domain.json", "domain_coverage.json")
_PROPOSAL = "schema_proposed.json"
_REPORT = "report.html"
_RUN = "run.json"
_RESULT_FILES = (
    _DOCUMENT,
    _REPORT,
    "report/manifest.json",
    _RUN,
    "schema_notes.json",
    _PROPOSAL,
    *_PAIR,
)
_UPLOADS = "uploads.json"
_SHARED = (*_LEDGERS, _UPLOADS)

type _Hash = Annotated[str, Field(pattern=r"^sha256:[a-f0-9]{64}$")]
type _PdfHash = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]


@dataclass(frozen=True, kw_only=True)
class Basis:
    """What a step checked before it saved or showed a result.

    Attributes
    ----------
    key
        The fingerprint of the result's own inputs, or an image's recipe.
    links
        The digest of each file that the result was made from, by name.
    proposal_sha256
        The digest of a proposed schema, whatever its spacing and key order.
    requests
        The requests behind a model's answer, or None to keep the recorded ones.
    translation
        The plain versions that a document keeps, or None to keep the recorded ones.
    """

    key: str
    links: Mapping[str, str] = field(default_factory=dict)
    proposal_sha256: str | None = None
    requests: Sequence[ProducerRecord | ReviewRecord] | None = None
    translation: Mapping[str, str] | None = None


class OutputRecord(BaseModel):
    """What ``current.json`` keeps about one result.

    Attributes
    ----------
    sha256
        The digest of the file as written.
    dependencies
        The files that the result was made from. Withdrawing one also withdraws
        this result.
    fingerprint
        Binds the PDF, recovery setting, name, bytes, inputs and dependencies.
    requests
        The requests behind a model's answer.
    pdf_sha256
        The PDF that a run record or a proposed schema was written for.
    proposal_sha256
        The digest of a proposed schema, whatever its spacing and key order.
    translation
        The plain versions that a document keeps.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    sha256: _Hash
    dependencies: list[str]
    fingerprint: _Hash
    requests: list[ProducerRecord | ReviewRecord]
    pdf_sha256: _PdfHash | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    proposal_sha256: _Hash | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    translation: dict[_Hash, _Hash] = Field(
        default_factory=dict, exclude_if=lambda links: not links
    )


type _Owned = OutputRecord | _Hash


class _Write(BaseModel):
    """A replacement that waits beside its destination."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    file: str
    intended: _Owned


class _Index(BaseModel):
    """The contents of ``current.json``."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    pdf_sha256: _PdfHash
    recover_obscured: bool
    owned_files: dict[str, _Owned]
    outputs: list[str]
    pending_writes: dict[str, _Write]

    @model_validator(mode="after")
    def _check(self) -> Self:
        """Reject paths, groups and selections that pydelity never writes."""

        shared = not self.recover_obscured
        waiting = [write.file for write in self.pending_writes.values()]
        for name, owned in [
            *self.owned_files.items(),
            *((write.file, write.intended) for write in self.pending_writes.values()),
        ]:
            if not _generated(name, shared=shared):
                raise ValueError("Unexpected file name.")
            if isinstance(owned, OutputRecord):
                _check_dependencies(name=name, record=owned)
        for temporary, write in self.pending_writes.items():
            # A suffix without its destination could name a file that pydelity never
            # wrote, and a file named here can be deleted.
            if (
                not temporary.startswith(write.file)
                or files.TEMPORARY_NAME.fullmatch(temporary, pos=len(write.file))
                is None
            ):
                raise ValueError("Unexpected temporary name.")
        shown = set(self.outputs)
        if self.outputs != sorted(shown) or len(set(waiting)) != len(waiting):
            raise ValueError("Unexpected order or a repeated name.")
        if not shown.isdisjoint(waiting) or any(
            len(names.intersection(_PAIR)) == 1 for names in (shown, set(waiting))
        ):
            raise ValueError("An unfinished result is shown, or half of a pair.")
        for name in self.outputs:
            record = self.record(name)
            if record is None or not shown.issuperset(_required(record)):
                raise ValueError("A shown result needs its record and its inputs.")
        return self

    def digest(self, name: str) -> str | None:
        """Return the digest of the last completed write to a file."""

        owned = self.owned_files.get(name)
        return owned.sha256 if isinstance(owned, OutputRecord) else owned

    def record(self, name: str) -> OutputRecord | None:
        """Return the full record of a result."""

        owned = self.owned_files.get(name)
        return owned if isinstance(owned, OutputRecord) else None

    def with_dependents(self, names: Collection[str]) -> set[str]:
        """Return the names and every shown result made from them."""

        found = set(names)
        while True:
            more = {
                name
                for name in self.outputs
                if name not in found
                and (record := self.record(name)) is not None
                and not found.isdisjoint(record.dependencies)
            }
            if not more:
                return found
            found |= more


@dataclass(kw_only=True)
class _Content:
    """A file as this call read or wrote it.

    A JSON file's bytes are kept until they are decoded, and then only the model or the
    damage found in them. Any other file, and one that this call wrote, keeps only its
    digest.
    """

    damage: str | None = None
    data: bytes | None = field(default=None, repr=False)
    model: BaseModel | None = field(default=None, repr=False)
    sha256: str
    written: bool = False


@dataclass(frozen=True)
class InputFile:
    """A file that the caller supplied, which pydelity never changes.

    Attributes
    ----------
    label
        What the file is, for error messages.
    path
        The path as given.
    resolved
        The path with links followed.
    """

    label: str
    path: Path
    resolved: Path

    @classmethod
    def _at(cls, path: Path, *, label: str) -> Self:
        """Follow a supplied path's links once."""

        return cls(label=label, path=path, resolved=path.resolve())

    def _is(self, path: Path, *, stat: os.stat_result | None) -> bool:
        """Say whether a path names this file, including by another link."""

        if path in (self.path, self.resolved):
            return True
        if stat is None:
            return False
        source = files.target_status(self.resolved)
        return source is not None and os.path.samestat(s1=source, s2=stat)


@dataclass(frozen=True, kw_only=True)
class Saved[ModelT: BaseModel]:
    """A saved result whose bytes match its record.

    Attributes
    ----------
    model
        The file's contents. Every reader in this call gets this same object.
    name
        The file's name in the folder.
    pdf_sha256
        The digest of the PDF that the folder holds results of.
    record
        What ``current.json`` keeps about the file.
    recover_obscured
        Whether the folder holds recovered content.
    """

    model: ModelT
    name: str
    pdf_sha256: str
    record: OutputRecord
    recover_obscured: bool

    @property
    def origin(self) -> FileOrigin:
        """Where the file was saved and what its answers were asked for."""

        return FileOrigin(
            fingerprint=self.model.model_dump(include={"fingerprint"})["fingerprint"],
            name=self.name,
            pdf_sha256=self.pdf_sha256,
            recover_obscured=self.recover_obscured,
        )

    @property
    def requests(self) -> list[ProducerRecord | ReviewRecord]:
        """The requests behind the file's answers."""

        return self.record.requests


@dataclass(kw_only=True)
class OutputFolder:
    """The output folder of one call.

    Attributes
    ----------
    folder
        The folder that holds this call's results.
    other_pdf
        The files that held another PDF's results when this call opened the folder,
        with that PDF's digest.
    overwrite
        Whether this call asks for every answer again.
    pdf_sha256
        The digest of the PDF.
    recover_obscured
        Whether this call recovers covered content.
    root
        The folder that the user chose. Spending and uploads stay here.
    supplied
        The domain schema that the user supplied.
    """

    folder: Path
    overwrite: bool = False
    pdf_sha256: str
    recover_obscured: bool
    root: Path
    other_pdf: dict[str, str] = field(default_factory=dict)
    supplied: InputFile | None = None
    _contents: dict[Path, _Content] = field(default_factory=dict, repr=False)
    _indexes: dict[Path, _Index] = field(default_factory=dict, repr=False)
    _inputs: list[InputFile] = field(default_factory=list, repr=False)
    _inspecting: bool = False
    _lock: RLock = field(default_factory=RLock, repr=False)
    # The results that a reader could see when this call opened the folder.
    _opened: Collection[str] = ()
    _remnants: list[Path] = field(default_factory=list, repr=False)
    # Paths that stay in the folder and are none of the caller's files. A file that this
    # call puts there is new, so a later write needs no second comparison.
    _separate: set[Path] = field(default_factory=set, repr=False)
    _uncertain: set[Path] = field(default_factory=set)
    _unfinished: list[Path] = field(default_factory=list)
    # The bytes of each index as last read or saved. An equal one is not saved again.
    _written: dict[Path, bytes] = field(default_factory=dict, repr=False)

    def _bind(self, folder: Path) -> None:
        """Read a folder's index, or start one for a folder that has none."""

        recovered = folder != self.root
        saved = _read_index(folder, recovered=recovered)
        if saved is None:
            self._indexes[folder] = _Index(
                outputs=[],
                owned_files={},
                pdf_sha256=self.pdf_sha256,
                pending_writes={},
                recover_obscured=recovered,
            )
            return
        index, self._written[folder] = saved
        if folder == self.folder:
            self._opened = index.outputs
        if index.pending_writes:
            # The names still belong to the PDF that they were written for.
            resolved = self._resolve(index, folder=folder)
            if resolved.pending_writes != index.pending_writes:
                self._unfinished.append(folder)
            index = resolved
        if folder == self.folder and index.pdf_sha256 != self.pdf_sha256:
            self.other_pdf = {
                name: index.pdf_sha256
                for name in (_RUN, _NEUTRAL[0])
                if name in index.outputs
            }
            # Keep what proves the earlier spending and the origin of a schema. The
            # other files can only be replaced.
            index = index.model_copy(
                update={
                    "outputs": [],
                    "owned_files": {
                        name: owned if name in (_PROPOSAL, _RUN) else _sha256(owned)
                        for name, owned in index.owned_files.items()
                    },
                    "pdf_sha256": self.pdf_sha256,
                }
            )
        self._indexes[folder] = index

    def _binding(
        self, basis: Basis, *, folder: Path, name: str, pdf_sha256: str, sha256: str
    ) -> str:
        """Bind a result to its PDF, recovery setting, bytes and inputs."""

        recovered = self._indexes[folder].recover_obscured
        return fingerprint(
            [
                pdf_sha256,
                recovered,
                name,
                sha256,
                basis.key,
                sorted(basis.links.items()),
            ]
        )

    def _can_resolve(self, name: str, *, folder: Path, index: _Index) -> bool:
        """Say whether this call may finish or drop an interrupted write.

        A recovered run uses only a few files of the main folder. The other writes there
        belong to a run without recovery, so they stay as that run left them.
        """

        if folder == self.folder or name == _UPLOADS:
            return True
        if index.pdf_sha256 != self.pdf_sha256:
            return False
        # A new copy of the facts or the survey also replaces the report there.
        return name in _NEUTRAL or (
            name == _REPORT and any(not (folder / item).exists() for item in _NEUTRAL)
        )

    def _check_destination(
        self, path: Path, *, planning: bool = False
    ) -> os.stat_result | None:
        """Refuse links, paths outside the folder and the caller's own files."""

        if path in self._separate:
            stat = files.path_status(path)
        else:
            files.reject_link(path)
            if path.resolve() != path or not path.is_relative_to(self.root):
                raise for_display(
                    OutputError("An output path leaves its selected folder.")
                )
            stat = files.path_status(path)
            self._check_inputs(path, planning=planning, stat=stat)
        if planning and stat is not None and not files.single_file(stat):
            raise for_display(OutputError("An output requires an independent file."))
        return stat

    def _check_inputs(
        self, path: Path, *, planning: bool, stat: os.stat_result | None
    ) -> None:
        """Refuse a path that is one of the caller's own files."""

        sources = [source for source in self._inputs if source._is(path, stat=stat)]
        for source in sources:
            # The caller can pass this folder's own proposal as the schema. Reading it
            # is fine, but a write must not replace it.
            if path == self.folder / _PROPOSAL and (
                source.label == "editable proposal"
                or (planning and source.label == "schema" and source.resolved == path)
            ):
                continue
            raise for_display(
                ConfigError(
                    f"The {source.label} conflicts with an output path. "
                    "Choose a separate output folder."
                )
            )
        if not sources:
            self._separate.add(path)

    def _check_write(self, name: str, *, folder: Path) -> None:
        """Refuse to replace a file that pydelity does not recognize."""

        if self._inspecting:
            raise for_display(OutputError("Cannot replace files during inspection."))
        if folder in self._uncertain:
            raise for_display(
                OutputError("A previous write is uncertain. Reopen the output folder.")
            )
        if not _generated(name, shared=folder == self.root):
            raise for_display(OutputError("Unrecognized output destination."))
        path = folder / name
        owned = self._indexes[folder].digest(name)
        stat = self._check_destination(path)
        if stat is None:
            pass
        elif _is_asset(name):
            if owned is None or self._content(owned, path=path) is None:
                raise for_display(
                    OutputError("Cannot replace an unrecognized image or report.")
                )
        elif not files.single_file(stat):
            raise for_display(OutputError("An output requires an independent file."))
        elif name != _PROPOSAL and (
            owned is None
            or (_is_answer(name) and self._content(owned, path=path) is None)
        ):
            # A changed answer can be the only copy. Other JSON files are rebuilt.
            # Overwriting may replace an edited proposal, because a refusal here would
            # come after the new one was paid for.
            raise for_display(
                OutputError(
                    "Cannot replace an unrecognized output. "
                    "Choose a separate output folder."
                )
            )
        # Check even an absent image path, since creating it can make a link in an
        # edited report resolve.
        if _is_asset(name) and name != _REPORT and self._report_protected(folder):
            raise for_display(
                OutputError(
                    "Cannot change images for an unrecognized report. "
                    "Choose a separate output folder."
                )
            )

    def _commit(
        self,
        records: Mapping[str, _Owned],
        *,
        data: Mapping[str, bytes] = MappingProxyType({}),
        folder: Path,
        hidden: Collection[str] = (),
        shown: Collection[str] = (),
    ) -> None:
        """Install changed files, then show the finished results in one save."""

        for name in records:
            self._check_write(name, folder=folder)
        index = self._indexes[folder]
        # Files that are saved together are replaced together. If a run stopped after
        # one of them, its new record could otherwise meet the other's earlier version.
        changed = any(
            index.digest(name) != _sha256(records[name])
            or self._content(_sha256(records[name]), path=folder / name) is None
            for name in data
        )
        writes = {name: (data[name], records[name]) for name in data if changed}
        outputs = set(index.outputs) - index.with_dependents({*hidden, *writes})
        finished = sorted(outputs.union(shown))
        _check_links(names=shown, outputs=finished, records=records)
        if _REPORT not in finished:
            index = self._without_report(index, folder=folder)
        if writes:
            self._install(
                index.model_copy(update={"outputs": sorted(outputs)}),
                folder=folder,
                writes=writes,
            )
        try:
            self._save(
                index.model_copy(
                    update={
                        "outputs": finished,
                        "owned_files": index.owned_files | dict(records),
                    }
                ),
                folder=folder,
            )
        except BaseException:
            if writes:
                # The saved index still names the files before they were renamed.
                self._uncertain.add(folder)
            # The caller says that the report was not written, so leave none behind.
            if _REPORT in writes:
                (folder / _REPORT).unlink(missing_ok=True)
            raise

    def _content(self, expected: str | None, *, path: Path) -> _Content | None:
        """Return a file's contents if they match a digest."""

        content = self._read(path)
        if content is None or expected is None or content.sha256 != expected:
            return None
        return content

    def _decoded[ModelT: BaseModel](
        self, content: _Content, *, model_type: type[ModelT], path: Path
    ) -> ModelT:
        """Decode a file once for this call, then drop its bytes."""

        with self._lock:
            if content.model is None and content.damage is None:
                data = content.data
                if data is None:
                    # This call wrote the file and kept only its digest.
                    data = self._read_bytes(path) or b""
                try:
                    content.model = files.parse_model(
                        data,
                        # `load` names these two files if they are not valid JSON. It
                        # only leaves out another changed file that holds a NaN.
                        allow_nan=path.name not in _PAIR,
                        model_type=model_type,
                        name=path.name,
                    )
                except files.DamagedFileError as error:
                    content.damage = str(error)
                content.data = None
        if content.damage is not None:
            raise files.DamagedFileError(content.damage)
        if not isinstance(content.model, model_type):
            raise TypeError(f"{path.name} was decoded as another model")
        return content.model

    def _delete(self, names: Mapping[str, str]) -> list[str]:
        """Withdraw files together, then delete the ones that match their digests."""

        if not names:
            return []
        self._commit({}, folder=self.folder, hidden=names)
        removed = []
        for name, owned in sorted(names.items()):
            path = self.folder / name
            self._check_destination(path)
            if self._content(owned, path=path) is not None:
                removed.append(name)
        self._unlink([self.folder / name for name in removed])
        index = self._indexes[self.folder]
        # The next save drops these names. Until then they name absent files.
        self._indexes[self.folder] = index.model_copy(
            update={
                "owned_files": {
                    name: owned
                    for name, owned in index.owned_files.items()
                    if name not in removed
                }
            }
        )
        return removed

    def _destinations(self) -> Generator[Path]:
        """List the files that this call could replace or delete."""

        for name in (*_SHARED, _INDEX, *_NEUTRAL):
            yield self.root / name
        if self.folder != self.root:
            for path in files.temporary_paths(self.root):
                if path.name.startswith((*_SHARED, _INDEX, *_NEUTRAL)):
                    yield path
            for name in (_INDEX, *_NEUTRAL):
                yield self.folder / name
        for name in _RESULT_FILES:
            yield self.folder / name
        yield from files.temporary_paths(self.folder)
        for name in _FOLDERS:
            yield from _step_paths(self.folder / name, overwrite=self.overwrite)

    def _install(
        self, index: _Index, *, folder: Path, writes: Mapping[str, tuple[bytes, _Owned]]
    ) -> None:
        """Write files beside their destinations, record them, then rename them."""

        staged: dict[Path, str] = {}
        try:
            for name, (data, _) in writes.items():
                self._warn_changed(name, index=index, path=folder / name)
                temporary = files.temporary_path(folder / name)
                self._make_folder(temporary.parent)
                files.write_new(data=data, path=temporary)
                staged[temporary] = name
            pending = {
                path.relative_to(folder).as_posix(): _Write(
                    file=name, intended=writes[name][1]
                )
                for path, name in staged.items()
            }
            # The main folder can hold writes that only a run without recovery may
            # finish.
            self._save(
                index.model_copy(
                    update={"pending_writes": index.pending_writes | pending}
                ),
                folder=folder,
            )
        except BaseException:
            # The index names no temporary file yet, unless its own rename failed.
            if folder not in self._uncertain:
                for temporary in staged:
                    temporary.unlink(missing_ok=True)
            raise
        for temporary, name in staged.items():
            path = folder / name
            self._rename(folder=folder, path=path, temporary=temporary)
            self._contents[path] = _Content(
                sha256=_sha256(writes[name][1]), written=True
            )

    def _make_folder(self, folder: Path) -> None:
        """Create a folder and the ones above it, up to the main folder."""

        stat = self._check_destination(folder)
        if stat is not None:
            if not S_ISDIR(stat.st_mode):
                raise for_display(
                    OutputError("The output folder conflicts with a file.")
                )
            return
        if folder != self.root:
            self._make_folder(folder.parent)
        files.make_folder(folder)

    def _open(self) -> None:
        """Check every path that this call could change, then read the index."""

        _check_places(self.folder)
        proposal = self.folder / _PROPOSAL
        if proposal.exists() and all(
            source.path != proposal for source in self._inputs
        ):
            self._inputs.append(
                InputFile(label="editable proposal", path=proposal, resolved=proposal)
            )
        for path in self._destinations():
            if path.parent == self.root and path.name in _LEDGERS:
                self._check_destination(path)
                files.check_ledger(path)
            else:
                self._check_destination(path, planning=True)
        for folder in dict.fromkeys((self.folder, self.root)):
            self._bind(folder)
        if any(self.can_share(name) for name in _NEUTRAL):
            # A new copy in the main folder replaces its report.
            self._check_destination(self.root / _REPORT, planning=True)

    def _read(self, path: Path) -> _Content | None:
        """Read a file once for this call, or return None when there is none.

        A run stops at a folder or a file with a second name. Reading results leaves it
        out, unless every result depends on it.
        """

        with self._lock:
            if path in self._contents:
                return self._contents[path]
            data = self._read_bytes(path)
            if data is None:
                return None
            content = _Content(
                data=data if path.suffix == ".json" else None, sha256=files.digest(data)
            )
            self._contents[path] = content
            return content

    def _read_bytes(self, path: Path) -> bytes | None:
        """Read a file that no link leads to, or return None when it is left out."""

        place = path
        while place not in (self.folder, self.root):
            files.reject_link(place)
            place = place.parent
        try:
            return files.checked_bytes(path)
        except FileNotFoundError:
            return None
        except OSError:
            if self._inspecting and path.name not in (_NEUTRAL[0], _RUN):
                return None
            raise for_display(
                OutputError("Cannot verify the selected output file.")
            ) from None

    def _rebound(
        self, basis: Basis, *, name: str, record: OutputRecord
    ) -> OutputRecord:
        """Describe an unchanged file by its current inputs."""

        update: dict[str, object] = {
            "dependencies": sorted(basis.links),
            "fingerprint": self._binding(
                basis,
                folder=self.folder,
                name=name,
                pdf_sha256=record.pdf_sha256 or self.pdf_sha256,
                sha256=record.sha256,
            ),
        }
        if basis.requests is not None:
            update["requests"] = list(basis.requests)
        if basis.translation is not None:
            update["translation"] = dict(basis.translation)
        return record.model_copy(update=update)

    def _record(
        self, basis: Basis, *, data: bytes, folder: Path, name: str
    ) -> OutputRecord:
        """Describe a result for ``current.json``."""

        sha256 = files.digest(data)
        pdf_sha256 = self._indexes[folder].pdf_sha256
        return OutputRecord(
            dependencies=sorted(basis.links),
            fingerprint=self._binding(
                basis, folder=folder, name=name, pdf_sha256=pdf_sha256, sha256=sha256
            ),
            pdf_sha256=pdf_sha256 if name in (_PROPOSAL, _RUN) else None,
            proposal_sha256=basis.proposal_sha256,
            requests=list(basis.requests or ()),
            sha256=sha256,
            translation=dict(basis.translation or {}),
        )

    def _rename(self, *, folder: Path, path: Path, temporary: Path) -> None:
        """Move a finished file into place, and wait until its new name is on disk."""

        try:
            os.replace(dst=path, src=temporary)
            files.sync_folder(path.parent)
        except BaseException:
            # A rename can take effect even if the caller receives an error. Only a
            # new call can tell which version is there.
            self._contents.pop(path, None)
            self._uncertain.add(folder)
            raise

    def _report_protected(self, folder: Path) -> bool:
        """Say whether the folder holds a report that pydelity did not write."""

        path = folder / _REPORT
        if self._check_destination(path) is None:
            return False
        return self._content(self._indexes[folder].digest(_REPORT), path=path) is None

    def _resolve(self, index: _Index, *, folder: Path) -> _Index:
        """Decide in memory which version an interrupted write left behind."""

        installed: dict[str, _Owned] = {}
        waiting: dict[str, _Write] = {}
        for name, write in index.pending_writes.items():
            if not self._can_resolve(write.file, folder=folder, index=index):
                waiting[name] = write
            elif self._was_installed(write, folder=folder, temporary=folder / name):
                installed[write.file] = write.intended
        pair = installed.keys() & set(_PAIR)
        if len(pair) == 1:
            # Only one of the two files was replaced, so the new pair can't be used. Its
            # file is kept as one that pydelity wrote, which no result is read from,
            # unless it still has the earlier bytes.
            name = pair.pop()
            intended = _sha256(installed.pop(name))
            if index.digest(name) != intended:
                installed[name] = intended
        return index.model_copy(
            update={
                "owned_files": index.owned_files | installed,
                "pending_writes": waiting,
            }
        )

    def _save(self, index: _Index, *, folder: Path) -> None:
        """Save ``current.json`` if it changed."""

        data = files.model_bytes(index)
        if data != self._written.get(folder):
            path = folder / _INDEX
            self._check_destination(path)
            temporary = files.temporary_path(path)
            files.write_new(data=data, path=temporary)
            self._rename(folder=folder, path=path, temporary=temporary)
            self._written[folder] = data
        self._indexes[folder] = index

    def _save_results(
        self,
        results: Mapping[str, tuple[bytes, Basis]],
        *,
        folder: Path,
        hold: bool = False,
    ) -> None:
        """Save results that become visible together."""

        records = {
            name: self._record(basis, data=data, folder=folder, name=name)
            for name, (data, basis) in results.items()
        }
        self._commit(
            records,
            data={name: data for name, (data, _) in results.items()},
            folder=folder,
            hidden=records if hold else (),
            shown=() if hold else records,
        )

    def _unlink(self, paths: Sequence[Path]) -> None:
        """Delete files that pydelity wrote, and wait until their names are gone."""

        if self._inspecting:
            raise for_display(
                OutputError("Deletion requires a writable output folder.")
            )
        for path in paths:
            self._check_destination(path)
            path.unlink()
            self._contents.pop(path, None)
        # A file that came back after ``current.json`` dropped its name would look like
        # the user's own.
        for folder in {path.parent for path in paths}:
            files.sync_folder(folder)

    def _warn_changed(self, name: str, *, index: _Index, path: Path) -> None:
        """Warn once when a file differs from what pydelity wrote."""

        found = self._read(path)
        if (
            found is None
            or name == _PROPOSAL
            or index.digest(name) in (None, found.sha256)
        ):
            return
        for issued in coroutines.COLLECTED_WARNINGS.get() or ():
            if issued.code == "damaged_output" and issued.details.get("file") == name:
                return
        coroutines.warn(
            code="damaged_output",
            details={"file": name},
            message=f"{name} differs from its recorded write. Pydelity is rebuilding "
            "it.",
        )

    def _was_installed(self, write: _Write, *, folder: Path, temporary: Path) -> bool:
        """Say whether an interrupted write reached its destination."""

        intended = _sha256(write.intended)
        if (stat := self._check_destination(temporary)) is not None:
            # The rename never ran. Delete the file only if it is the one that pydelity
            # wrote.
            if (
                files.single_file(stat)
                and files.digest(files.checked_bytes(temporary)) == intended
            ):
                self._remnants.append(temporary)
            return False
        path = folder / write.file
        self._check_destination(path, planning=True)
        return self._content(intended, path=path) is not None

    def _without_report(self, index: _Index, *, folder: Path) -> _Index:
        """Delete this folder's report before its inputs change."""

        path, owned = folder / _REPORT, index.digest(_REPORT)
        if owned is None:
            return index
        self._check_destination(path)
        if self._content(owned, path=path) is not None:
            self._unlink([path])
        elif path.exists():
            # Someone edited the report, so it stays and its images stay too.
            return index
        return index.model_copy(
            update={
                "owned_files": {
                    name: value
                    for name, value in index.owned_files.items()
                    if name != _REPORT
                }
            }
        )

    def answers(self, *, folder: str, kind: str) -> list[str]:
        """List the recorded answer files of one kind.

        Parameters
        ----------
        folder
            The step's folder, such as ``assembly``.
        kind
            The start of the file names, such as ``chain``.

        Returns
        -------
        list[str]
            The names, in order.
        """

        index = self._indexes[self.folder]
        names = index.outputs if self._inspecting else index.owned_files
        start = f"{folder}/{kind}-"
        return sorted(
            name
            for name in names
            if name.startswith(start) and index.record(name) is not None
        )

    def can_share(self, name: str) -> bool:
        """Say whether the main folder needs its own copy of a result.

        Parameters
        ----------
        name
            The measured facts or the survey, which both recovery settings use.

        Returns
        -------
        bool
            False when the main folder has the file, holds another PDF's results or
            doesn't show its facts.
        """

        index = self._indexes[self.root]
        # A survey can't be shown without its facts. Trying would stop the run before
        # the paid survey is saved in its own folder.
        return (
            self.folder != self.root
            and index.pdf_sha256 == self.pdf_sha256
            and not (self.root / name).exists()
            and (self.root not in self._written or _NEUTRAL[0] in index.outputs)
        )

    def clear_answers(self, folder: str) -> list[str]:
        """Withdraw and delete a step's answer files for this PDF.

        A changed answer file stays, since it can be the only copy. Files that were
        written for another PDF stay too.

        Parameters
        ----------
        folder
            The step's folder, such as ``assembly``.

        Returns
        -------
        list[str]
            The names of the deleted files.
        """

        with self._lock:
            index = self._indexes[self.folder]
            return self._delete(
                {
                    name: record.sha256
                    for name in index.owned_files
                    if name.startswith(f"{folder}/")
                    and (record := index.record(name)) is not None
                }
            )

    def damaged(self, name: str, *, shared: bool = False) -> bool:
        """Say whether a recorded result no longer has the bytes that were written.

        Parameters
        ----------
        name
            The file's name in the folder.
        shared
            Whether to look in the main folder.

        Returns
        -------
        bool
            False when there is no file or no record.
        """

        folder = self.root if shared else self.folder
        record = self._indexes[folder].record(name)
        if record is None or (self._inspecting and name not in self.outputs):
            return False
        found = self._read(folder / name)
        return found is not None and found.sha256 != record.sha256

    def digest(self, name: str) -> str | None:
        """Return the digest of a shown result whose bytes are intact.

        Parameters
        ----------
        name
            The file's name in the folder.

        Returns
        -------
        str | None
            The digest, or None when nothing can be made from this file.
        """

        owned = self._indexes[self.folder].digest(name)
        if name not in self.outputs or owned is None:
            return None
        return owned if self._content(owned, path=self.folder / name) else None

    def holds(self, name: str, basis: Basis, *, shared: bool = False) -> bool:
        """Say whether a record still describes a result's current inputs.

        Parameters
        ----------
        name
            The file's name in the folder.
        basis
            The inputs as the step finds them now.
        shared
            Whether to look in the main folder.

        Returns
        -------
        bool
            Whether the recorded inputs are the same.
        """

        folder = self.root if shared else self.folder
        record = self._indexes[folder].record(name)
        return (
            record is not None
            and record.dependencies == sorted(basis.links)
            and record.fingerprint
            == self._binding(
                basis,
                folder=folder,
                name=name,
                pdf_sha256=record.pdf_sha256 or self._indexes[folder].pdf_sha256,
                sha256=record.sha256,
            )
        )

    def holds_image(self, name: str, *, recipe: str, sha256: str | None = None) -> bool:
        """Say whether an image is intact and was drawn the same way.

        Parameters
        ----------
        name
            The image's name in the folder.
        recipe
            The fingerprint of how the image is drawn.
        sha256
            The image's expected digest, without a prefix.

        Returns
        -------
        bool
            Whether the image can be used as it is.
        """

        found = self.digest(name)
        return (
            found is not None
            and sha256 in (None, found.removeprefix("sha256:"))
            and self.holds(name, Basis(key=recipe))
        )

    def intact(self, names: Collection[str]) -> bool:
        """Say whether shown results and everything they depend on are intact.

        Parameters
        ----------
        names
            The files' names in the folder.

        Returns
        -------
        bool
            Whether every file has the bytes that were written.
        """

        index = self._indexes[self.folder]
        waiting, seen = list(names), set()
        while waiting:
            name = waiting.pop()
            if name in seen or name == _PROPOSAL:
                continue
            seen.add(name)
            record = index.record(name)
            if record is None or self.digest(name) is None:
                return False
            waiting.extend(record.dependencies)
        return True

    def make_folders(self, names: Collection[str]) -> None:
        """Create a step's folders before it asks for anything.

        Parameters
        ----------
        names
            The folders' names in the output folder.

        Raises
        ------
        OutputError
            If a file is in the way.
        """

        with self._lock:
            for name in names:
                self._make_folder(self.folder / name)

    def origin(self, name: str, *, key: str, shared: bool = False) -> FileOrigin:
        """Describe where a model's answer is saved, to check its requests.

        Parameters
        ----------
        name
            The file's name in the folder.
        key
            The fingerprint of the answer's inputs.
        shared
            Whether the file is in the main folder.

        Returns
        -------
        FileOrigin
            The PDF, the recovery setting, the name and the fingerprint.
        """

        index = self._indexes[self.root if shared else self.folder]
        return FileOrigin(
            fingerprint=key,
            name=name,
            pdf_sha256=index.pdf_sha256,
            recover_obscured=index.recover_obscured,
        )

    def outdated(self, name: str) -> bool:
        """Say whether a saved result's inputs have changed since it was made.

        Parameters
        ----------
        name
            The result's name in the folder.

        Returns
        -------
        bool
            Whether an earlier call had withdrawn the result, or this call replaced a
            file that it was made from. False when there is no record.
        """

        record = self.record(name)
        if record is None:
            return False
        return name not in self._opened or any(
            (content := self._contents.get(self.folder / item)) is not None
            and content.written
            for item in record.dependencies
        )

    @property
    def outputs(self) -> list[str]:
        """Return the names of the results that a reader can see."""

        return self._indexes[self.folder].outputs

    def plan_uploads(self) -> None:
        """Refuse an unrecognized ``uploads.json`` before the PDF is uploaded.

        Raises
        ------
        OutputError
            If pydelity did not write the file.
        """

        with self._lock:
            self._check_write(_UPLOADS, folder=self.root)

    def plan_write(self, name: str) -> None:
        """Refuse a file that cannot be replaced before this call spends anything.

        Parameters
        ----------
        name
            The file's name in the folder.

        Raises
        ------
        ConfigError
            If the file is one of the caller's own.
        OutputError
            If pydelity did not write the file, or an answer file was changed.
        """

        with self._lock:
            self._check_write(name, folder=self.folder)

    def prepare(self) -> list[Path]:
        """Create the folder and finish what an interrupted call left.

        Returns
        -------
        list[Path]
            The temporary files that were deleted.
        """

        with self._lock:
            self._make_folder(self.folder)
            for folder in self._unfinished:
                # Save the decision first. An unchanged destination must not look like
                # a completed rename once its temporary file is gone.
                self._commit({}, folder=folder)
            removed, self._remnants = self._remnants, []
            self._unlink(removed)
            return removed

    def previous_run[ModelT: BaseModel](
        self, *, model_type: type[ModelT]
    ) -> tuple[ModelT, str] | None:
        """Read the last run record, including one written for another PDF.

        Parameters
        ----------
        model_type
            The model of the file.

        Returns
        -------
        tuple[ModelT, str] | None
            The record and its PDF's digest, or None when there is no intact record.

        Raises
        ------
        DamagedFileError
            If the file does not match its model.
        OutputError
            If a recovered folder holds another PDF's record, or the file cannot be
            read.
        """

        record = self._indexes[self.folder].record(_RUN)
        if record is None or record.pdf_sha256 is None:
            return None
        if self.recover_obscured and record.pdf_sha256 != self.pdf_sha256:
            raise for_display(OutputError("Cannot verify prior spend in run.json."))
        path = self.folder / _RUN
        try:
            content = self._content(record.sha256, path=path)
        except OSError:
            raise for_display(
                OutputError("Cannot read prior spend from run.json.")
            ) from None
        if content is None:
            return None
        model = self._decoded(content, model_type=model_type, path=path)
        return model, record.pdf_sha256

    def problem[ModelT: BaseModel](
        self, name: str, *, model_type: type[ModelT], shared: bool = False
    ) -> str | None:
        """Say why a recorded result cannot be used.

        Parameters
        ----------
        name
            The file's name in the folder.
        model_type
            The model of the file.
        shared
            Whether to look in the main folder.

        Returns
        -------
        str | None
            A message without any of the file's contents, or None when there is no
            file, no record or no damage. A reader sees only that a changed file is
            left out, unless it is no longer valid.
        """

        folder = self.root if shared else self.folder
        index = self._indexes[folder]
        record = index.record(name)
        if record is None or (self._inspecting and name not in index.outputs):
            return None
        path = folder / name
        content = self._read(path)
        if content is None:
            return None
        try:
            self._decoded(content, model_type=model_type, path=path)
        except files.DamagedFileError as error:
            return str(error)
        if self._inspecting or content.sha256 == record.sha256:
            return None
        return f"{path.name} differs from its recorded write"

    def record(self, name: str) -> OutputRecord | None:
        """Return what ``current.json`` keeps about a result, shown or not.

        Parameters
        ----------
        name
            The file's name in the folder.

        Returns
        -------
        OutputRecord | None
            The record, or None for a file pydelity did not write for this PDF.
        """

        return self._indexes[self.folder].record(name)

    def remove(self, names: Collection[str]) -> list[str]:
        """Withdraw results and delete the files that pydelity wrote.

        Parameters
        ----------
        names
            The files' names in the folder.

        Returns
        -------
        list[str]
            The names of the deleted files.
        """

        with self._lock:
            index = self._indexes[self.folder]
            return self._delete(
                {
                    name: owned
                    for name in names
                    if (owned := index.digest(name)) is not None
                }
            )

    def remove_old_crops(self, page_index: int) -> list[str]:
        """Delete the figure images that a page no longer uses.

        Parameters
        ----------
        page_index
            The page (0-based).

        Returns
        -------
        list[str]
            The names of the deleted images.
        """

        with self._lock:
            page = self.record(f"pages/{page_index:04d}.json")
            start = f"figures/p{page_index:04d}-"
            # A report that the user edited is kept, and it can still show these images.
            if page is None or self._report_protected(self.folder):
                return []
            return self.remove(
                [
                    name
                    for name in self.outputs
                    if name.startswith(start) and name not in page.dependencies
                ]
            )

    def save(
        self,
        name: str,
        basis: Basis,
        *,
        data: bytes | BaseModel,
        hold: bool = False,
        shared: bool = False,
    ) -> None:
        """Replace a result, and show it unless it still needs a review.

        Results made from the earlier version are withdrawn first.

        Parameters
        ----------
        name
            The file's name in the folder.
        basis
            What the step checked.
        data
            The file's new contents.
        hold
            Whether to keep the result out of sight until its review is saved.
        shared
            Whether to save the result in the main folder.

        Raises
        ------
        OutputError
            If pydelity did not write the file it would replace, or an input is not
            shown.
        """

        content = data if isinstance(data, bytes) else files.model_bytes(data)
        with self._lock:
            self._save_results(
                {name: (content, basis)},
                folder=self.root if shared else self.folder,
                hold=hold,
            )

    def save_image(self, name: str, *, data: bytes, recipe: str) -> None:
        """Save an image of a page or a figure.

        Parameters
        ----------
        name
            The image's name in the folder.
        data
            The image file.
        recipe
            The fingerprint of how the image is drawn.
        """

        self.save(name, Basis(key=recipe), data=data)

    def save_pair(self, results: Mapping[str, tuple[BaseModel, Basis]]) -> None:
        """Replace two results that a reader sees together or not at all.

        Parameters
        ----------
        results
            Each file's contents and what the step checked, by name.
        """

        with self._lock:
            self._save_results(
                {
                    name: (files.model_bytes(model), basis)
                    for name, (model, basis) in results.items()
                },
                folder=self.folder,
            )

    def save_uploads(self, uploads: BaseModel) -> None:
        """Save ``uploads.json``, which every recovery setting and PDF shares.

        Parameters
        ----------
        uploads
            The file's new contents.
        """

        data = files.model_bytes(uploads)
        with self._lock:
            self._commit(
                {_UPLOADS: files.digest(data)}, data={_UPLOADS: data}, folder=self.root
            )

    def saved[ModelT: BaseModel](
        self, name: str, *, model_type: type[ModelT], shared: bool = False
    ) -> Saved[ModelT] | None:
        """Read a result whose bytes match its record, shown or not.

        Parameters
        ----------
        name
            The file's name in the folder.
        model_type
            The model of the file.
        shared
            Whether to look in the main folder.

        Returns
        -------
        Saved[ModelT] | None
            The result, or None when it is missing, damaged or withheld.
        """

        folder = self.root if shared else self.folder
        index = self._indexes[folder]
        record = index.record(name)
        if record is None or (self._inspecting and name not in index.outputs):
            return None
        path = folder / name
        content = self._content(record.sha256, path=path)
        if content is None:
            return None
        try:
            model = self._decoded(content, model_type=model_type, path=path)
        except files.DamagedFileError:
            return None
        return Saved(
            model=model,
            name=name,
            pdf_sha256=index.pdf_sha256,
            record=record,
            recover_obscured=index.recover_obscured,
        )

    def select(self, results: Mapping[str, Basis | None]) -> None:
        """Show checked results and withdraw the others, in one save.

        Parameters
        ----------
        results
            What the step checked for each result to show, or None to withdraw it.

        Raises
        ------
        OutputError
            If a result to show is missing or damaged, or an input is not shown.
        """

        with self._lock:
            index = self._indexes[self.folder]
            records: dict[str, _Owned] = {}
            for name, basis in results.items():
                if basis is None:
                    continue
                record = index.record(name)
                content = None if record is None else self._read(self.folder / name)
                if record is None or content is None or content.sha256 != record.sha256:
                    raise for_display(
                        OutputError(f"Cannot verify the saved inputs for {name}.")
                    )
                records[name] = self._rebound(basis, name=name, record=record)
            hidden = {name for name, basis in results.items() if basis is None}
            hidden.intersection_update(index.outputs)
            if not hidden and not any(
                name not in index.outputs or index.owned_files[name] != record
                for name, record in records.items()
            ):
                return
            run = index.record(_RUN)
            if run is not None and run.dependencies:
                # A standalone call can show results under different settings. The
                # record of a run in progress lists no files yet. It stays, or a crash
                # would leave no record.
                hidden.add(_RUN)
            self._commit(records, folder=self.folder, hidden=hidden, shown=records)

    @property
    def uncertain(self) -> bool:
        """Say whether a failed write stops this call from writing more."""

        return bool(self._uncertain)

    def uploads[ModelT: BaseModel](self, *, model_type: type[ModelT]) -> ModelT | None:
        """Read ``uploads.json``, which every recovery setting and PDF shares.

        Parameters
        ----------
        model_type
            The model of the file.

        Returns
        -------
        ModelT | None
            The file's contents, or None when there is no file.

        Raises
        ------
        DamagedFileError
            If the file cannot be read or differs from what pydelity wrote.
        """

        path = self.root / _UPLOADS
        content = self._read(path)
        if content is None:
            return None
        if self._indexes[self.root].digest(_UPLOADS) != content.sha256:
            raise files.DamagedFileError(f"{_UPLOADS} differs from its recorded write")
        return self._decoded(content, model_type=model_type, path=path)

    def withdraw(self, names: Collection[str]) -> None:
        """Hide results and everything made from them.

        Parameters
        ----------
        names
            The files' names in the folder.
        """

        with self._lock:
            hidden = set(names).intersection(self.outputs)
            if hidden:
                self._commit({}, folder=self.folder, hidden=hidden)


def _check_dependencies(*, name: str, record: OutputRecord) -> None:
    """Reject a dependency that pydelity never records."""

    names = record.dependencies
    if (
        names != sorted(set(names))
        or name in names
        or not all(_generated(item, shared=False) for item in names)
    ):
        raise ValueError("Unexpected dependency.")


def _check_links(
    *, names: Collection[str], outputs: Collection[str], records: Mapping[str, _Owned]
) -> None:
    """Refuse to show a result whose inputs are not shown."""

    for name in names:
        record = records[name]
        if isinstance(record, OutputRecord) and not _required(record).issubset(outputs):
            raise for_display(OutputError("Missing input for a saved result."))


def _check_places(folder: Path) -> None:
    """Refuse links and special files where pydelity keeps its folders and records."""

    for name in ("", *_FOLDERS, _INDEX, _PROPOSAL):
        files.path_status(folder / name)
    for name in _SHARED:
        files.reject_link(folder / name)


def _check_schema_path(
    source: InputFile, *, folder: Path, recover_obscured: bool
) -> None:
    """Refuse a schema from another PDF's recovered results."""

    beside = source.resolved.parent
    if (
        (_in_recovered(source.path) or _in_recovered(source.resolved))
        and not (recover_obscured and source.resolved.is_relative_to(folder))
    ) or (beside != folder and _holds_recovered(beside)):
        raise for_display(
            ConfigError("A recovered schema requires permission for its own PDF")
        )


def _distinct_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Refuse a JSON object that repeats a field."""

    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate field in current.json.")
    return fields


def _generated(name: str, *, shared: bool) -> bool:
    """Say whether pydelity writes a file with this name."""

    return (
        name in (*_NEUTRAL, *_RESULT_FILES)
        or (shared and name == _UPLOADS)
        or _GENERATED.fullmatch(name) is not None
    )


def _holds_recovered(folder: Path) -> bool:
    """Say whether a folder holds recovered results, even if its index is damaged."""

    path = folder / _INDEX
    files.reject_link(path)
    try:
        value = json.loads(files.checked_bytes(path))
    except FileNotFoundError:
        return False
    except OSError:
        raise for_display(
            ConfigError("Cannot check the recovery setting beside the supplied schema.")
        ) from None
    except (RecursionError, ValueError):
        # An unrelated file can have the same name.
        return False
    return (
        isinstance(value, dict)
        and value.get("recover_obscured") is True
        and ("pdf_sha256" in value or "outputs" in value)
    )


def _in_recovered(path: Path) -> bool:
    """Say whether a path goes through a folder of recovered results."""

    return any(part.casefold() == "recovered" for part in path.parts)


def _is_answer(name: str) -> bool:
    """Say whether a file holds a model's answer."""

    return (
        name.partition("/")[0] in _ANSWER_FOLDERS
        and _GENERATED.fullmatch(name) is not None
    )


def _is_asset(name: str) -> bool:
    """Say whether a file is the report or one of the images it shows."""

    return name in {_REPORT, "report/manifest.json"} or name.startswith(
        ("figures/", "report/pages/")
    )


def _read_index(folder: Path, *, recovered: bool) -> tuple[_Index, bytes] | None:
    """Read and check ``current.json``, or return None when there is none."""

    path = folder / _INDEX
    files.reject_link(path)
    try:
        data = files.checked_bytes(path)
        json.loads(object_pairs_hook=_distinct_fields, s=data.decode("utf-8"))
        index = _Index.model_validate_json(data)
    except FileNotFoundError:
        return None
    except (OSError, RecursionError, ValueError):
        raise for_display(
            OutputError(
                f"Cannot validate {path}. It is damaged, or another version of "
                "pydelity wrote it. Use a new output folder."
            )
        ) from None
    if index.recover_obscured != recovered or (
        recovered and index.pdf_sha256 != folder.name
    ):
        raise for_display(
            OutputError(f"PDF or recovery permission conflicts with {path}")
        )
    return index, data


def _required(record: OutputRecord) -> set[str]:
    """Return the dependencies that must be shown. The user can edit a proposal."""

    return set(record.dependencies) - {_PROPOSAL}


def _root(path: Path) -> Path:
    """Resolve the folder that the user chose."""

    files.reject_link(path)
    folder = path.resolve()
    if _in_recovered(folder) or _in_recovered(path.absolute()):
        raise for_display(
            OutputError("A recovered directory cannot be an ordinary output root")
        )
    return folder


def _sha256(owned: _Owned) -> str:
    """Return the digest of a completed or intended write."""

    return owned.sha256 if isinstance(owned, OutputRecord) else owned


def _step_paths(folder: Path, *, overwrite: bool) -> Generator[Path]:
    """List the files in a step's folder that a run could replace or delete."""

    if not folder.exists():
        return
    if not folder.is_dir():
        raise for_display(ConfigError("An output folder conflicts with a file."))
    if folder.name == "report":
        yield from files.temporary_paths(folder)
        return
    for path in folder.iterdir():
        if files.TEMPORARY_NAME.search(path.name) or _ANSWER_FILE.fullmatch(path.name):
            yield path
        elif folder.name in _ANSWER_FOLDERS:
            if overwrite and not path.is_dir(follow_symlinks=False):
                yield path
        elif path.suffix.casefold() in {".json", ".png", ".jpg"}:
            yield path


def inspect_output(path: Path, *, pdf_sha256: str | None) -> OutputFolder:
    """Open a folder to read its results.

    Parameters
    ----------
    path
        The output folder.
    pdf_sha256
        The PDF's SHA-256 digest, to read results with recovered content.

    Returns
    -------
    OutputFolder
        The folder, which refuses every change.

    Raises
    ------
    OutputError
        If there are no results, or they belong to another PDF or recovery setting.
    """

    if pdf_sha256 is not None and (
        not isinstance(pdf_sha256, str) or not _DIGEST.fullmatch(pdf_sha256.lower())
    ):
        raise for_display(
            OutputError("Reading recovered results requires a matching SHA-256 digest")
        )
    files.reject_link(path)
    if pdf_sha256 is not None and path.absolute().parent.name == "recovered":
        if path.name != pdf_sha256.lower():
            raise for_display(
                OutputError("The requested digest does not match the result directory")
            )
        path = path.absolute().parent.parent
    root = folder = _root(path)
    for name in _LEDGERS:
        files.check_ledger(root / name)
    if pdf_sha256 is not None:
        files.reject_link(root / "recovered")
        folder = root / "recovered" / pdf_sha256.lower()
    _check_places(folder)
    if not folder.is_dir():
        raise for_display(OutputError(f"{folder} does not exist or is not a folder"))
    saved = _read_index(folder, recovered=pdf_sha256 is not None)
    if saved is None:
        raise for_display(
            OutputError(f"Missing PDF and recovery binding in {folder / _INDEX}")
        )
    for name in (_DOCUMENT, _RUN, *saved[0].outputs):
        files.reject_link(folder / name)
    return OutputFolder(
        folder=folder,
        pdf_sha256=saved[0].pdf_sha256,
        recover_obscured=saved[0].recover_obscured,
        root=root,
        _indexes={folder: saved[0]},
        _inspecting=True,
    )


def open_output(
    path: Path,
    *,
    inputs: Mapping[str, Path],
    overwrite: bool,
    pdf_sha256: str,
    recover_obscured: bool,
) -> OutputFolder:
    """Open a folder to save a PDF's results in it. This changes no file.

    Parameters
    ----------
    path
        The output folder.
    inputs
        The files that the caller supplied, by what each one is: ``PDF``,
        ``configuration`` or ``schema``. None of them is ever changed.
    overwrite
        Whether this call asks for every answer again.
    pdf_sha256
        The PDF's SHA-256 digest.
    recover_obscured
        Whether this call recovers covered content, which has a folder of its own.

    Returns
    -------
    OutputFolder
        The folder.

    Raises
    ------
    ConfigError
        If the folder and the caller's own files conflict.
    OutputError
        If the folder holds a link, a shared file or results that cannot be read.
    """

    root = folder = _root(path)
    for name in _SHARED:
        files.reject_link(root / name)
    if recover_obscured:
        files.reject_link(root / "recovered")
        folder = root / "recovered" / pdf_sha256
    sources = {
        label: InputFile._at(source, label=label) for label, source in inputs.items()
    }
    supplied = sources.get("schema")
    if supplied is not None:
        _check_schema_path(supplied, folder=folder, recover_obscured=recover_obscured)
    output = OutputFolder(
        folder=folder,
        overwrite=overwrite,
        pdf_sha256=pdf_sha256,
        recover_obscured=recover_obscured,
        root=root,
        supplied=supplied,
        _inputs=list(sources.values()),
    )
    output._open()
    return output
