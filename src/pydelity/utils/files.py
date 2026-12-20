"""Atomic writes, validated loads and temp-file cleanup for pydelity's output files.

Every text file is read and written as UTF-8. A file is written to a temporary file in
the same folder and then moved over the target, so readers never see a partly written
file.
"""

# Standard Library
import os
import re
import secrets

from collections.abc import Generator
from dataclasses import dataclass
from pathlib import Path

# Third Party Library
from pydantic import BaseModel, ValidationError

# Package Library
from pydelity.errors import OutputError
from pydelity.pipeline import current as publication

# Limit the schema field names listed for a damaged output.
_MAX_PROBLEMS_SHOWN = 3

# A temporary file is named `<target name>.tmp-<16 hex digits>`.
_TEMP_INFIX = ".tmp-"

# This pattern identifies possible collisions. Only the output index and
# the original file identity can authorize cleanup.
_TEMP_NAME = re.compile(rf"{re.escape(_TEMP_INFIX)}[0-9a-f]{{16}}$")


def _describe(error: ValidationError) -> str:
    """Summarize a validation error without repeating any of the file's contents.

    Parameters
    ----------
    error
        The error Pydantic raised.

    Returns
    -------
    str
        The number of problems and any missing fields declared by the model.
    """

    count = error.error_count()
    parts = [f"{count} validation problem{'' if count == 1 else 's'}"]
    # A missing field's final key comes from the model. Other location parts
    # and validator messages can contain keys or values from the document.
    for problem in error.errors(include_input=False, include_url=False):
        if problem["type"] == "missing" and problem["loc"]:
            parts.append(f"{problem['loc'][-1]}: Field required")
            if len(parts) > _MAX_PROBLEMS_SHOWN:
                break
    return ". ".join(parts)


def _model_bytes(model: BaseModel) -> bytes:
    """Serialize once so the recorded hash covers the exact bytes written."""

    return (model.model_dump_json(indent=2) + "\n").encode("utf-8")


def _temporary_paths(folder: Path) -> Generator[Path]:
    """Visit direct temporary names when checking for input conflicts."""

    if folder.is_dir():
        for path in folder.iterdir():
            if _TEMP_NAME.search(path.name):
                yield path


def _unchanged(*, data: bytes, opened: os.stat_result, path: Path) -> bool:
    """Check identity and bytes before renaming or removing a temporary file."""

    stat = path.lstat()
    return (
        stat.st_nlink == 1
        and os.path.samestat(s1=opened, s2=stat)
        and path.read_bytes() == data
    )


@dataclass(frozen=True)
class LoadResult[ModelT: BaseModel]:
    """The outcome of loading an output file into a Pydantic model.

    A missing file gives neither a model nor damage.

    Attributes
    ----------
    damage
        Why the file cannot be used (not UTF-8, not JSON, or not the expected schema),
        without any of its contents; ``None`` when the file is absent or valid.
    model
        The validated model; ``None`` when the file is absent or damaged.
    """

    damage: str | None = None
    model: ModelT | None = None


def load_model[ModelT: BaseModel](
    *, model_type: type[ModelT], path: Path
) -> LoadResult[ModelT]:
    """Load a JSON file into a Pydantic model, reporting damage instead of raising.

    Parameters
    ----------
    model_type
        The Pydantic model the file must validate against.
    path
        The JSON file to load.

    Returns
    -------
    LoadResult[ModelT]
        The model, or why the file is damaged, or neither when the file is absent.

    Raises
    ------
    OSError
        If the file exists but cannot be read (for example, permission denied).
    """

    try:
        data = publication.read(path, validate=True)
        text = data.decode("utf-8")
    except FileNotFoundError:
        return LoadResult()
    except UnicodeDecodeError:
        return LoadResult(damage=f"{path.name} is not UTF-8 text")

    try:
        model = model_type.model_validate_json(text)
    except ValidationError as error:
        return LoadResult(damage=f"{path.name} is not valid: {_describe(error)}")
    if not publication.matches(data=data, model=model, path=path):
        return LoadResult()
    return LoadResult(model=model)


def remove_stale_temp_files(folder: Path) -> list[Path]:
    """Delete temporary files that an interrupted write left in a folder.

    Check only recorded writes in this folder. An unrecorded temporary file
    stays in place, including one left before the index could be updated.

    Parameters
    ----------
    folder
        The folder to clean. A folder that does not exist has nothing to clean.

    Returns
    -------
    list[Path]
        The files removed, sorted by path.
    """

    return publication._clean_writes(folder)


def replace_bytes(*, data: bytes, path: Path) -> None:
    """Write bytes to a file atomically.

    The bytes go to a temporary file in the same folder, which is flushed, synced to
    disk and then moved over the target with `os.replace`. Before the rename,
    an interrupted write leaves the target intact. Remove the temporary file
    only if it still has its original identity and contents.

    Parameters
    ----------
    data
        The bytes to write.
    path
        The file to write; its folder must exist.
    """

    temp_path = path.with_name(f"{path.name}{_TEMP_INFIX}{secrets.token_hex(8)}")
    # O_EXCL never reuses an existing file; O_BINARY (Windows only) stops the C runtime
    # from turning "\n" into "\r\n". Mode 0o666 lets the umask set the permissions, as
    # for any newly created file.
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
    previous = publication._check_replacement(path=path)
    publication._check_destination(temp_path)
    descriptor = os.open(temp_path, flags, 0o666)
    opened = None
    try:
        with os.fdopen(descriptor, "wb") as handle:
            opened = os.fstat(handle.fileno())
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        publication._check_destination(temp_path)
        publication._begin_write(
            data=data, opened=opened, path=path, temporary=temp_path
        )
        publication._check_destination(temp_path)
        if not _unchanged(data=data, opened=opened, path=temp_path):
            raise OutputError(
                "The temporary output changed before replacement."
            )._for_display()
        if publication._check_replacement(path=path) != previous:
            raise OutputError("The output changed before replacement.")._for_display()
        os.replace(temp_path, path)
        publication._finish_write(
            data=data, opened=opened, path=path, temporary=temp_path
        )
    except BaseException:
        if (
            opened is not None
            and temp_path.exists()
            and _unchanged(data=data, opened=opened, path=temp_path)
        ):
            publication._check_destination(temp_path)
            temp_path.unlink(missing_ok=True)
        raise


def write_bytes_atomic(*, data: bytes, path: Path) -> None:
    """Atomically replace and publish the output in the current call."""

    publication.write(data=data, path=path)


def write_model_atomic(*, model: BaseModel, path: Path) -> None:
    """Write a Pydantic model to a JSON file atomically.

    Parameters
    ----------
    model
        The model to write, as indented JSON with a final newline.
    path
        The file to write; its folder must exist.
    """

    write_bytes_atomic(data=_model_bytes(model), path=path)


def write_text_atomic(*, path: Path, text: str) -> None:
    """Write text to a file atomically, as UTF-8 with its line endings unchanged.

    See `write_bytes_atomic`.

    Parameters
    ----------
    path
        The file to write; its folder must exist.
    text
        The text to write.
    """

    write_bytes_atomic(data=text.encode("utf-8"), path=path)
