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

# Matches only the temporary files that `write_bytes_atomic` creates, so cleanup does
# not delete a user's file that happens to have ".tmp-" in its name.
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


def _temporary_paths(folder: Path) -> Generator[Path]:
    """Visit only direct temporary names when checking inputs and cleaning up."""

    if folder.is_dir():
        for path in folder.iterdir():
            if _TEMP_NAME.search(path.name):
                yield path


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

    Only the folder itself is searched, not its subfolders, and only names that
    `write_bytes_atomic` creates are removed.

    Parameters
    ----------
    folder
        The folder to clean. A folder that does not exist has nothing to clean.

    Returns
    -------
    list[Path]
        The files removed, sorted by path.
    """

    removed = []
    for candidate in sorted(_temporary_paths(folder)):
        if candidate.is_file():
            publication._check_destination(candidate)
            candidate.unlink(missing_ok=True)
            removed.append(candidate)
    return removed


def replace_bytes(*, data: bytes, path: Path) -> None:
    """Write bytes to a file atomically.

    The bytes go to a temporary file in the same folder, which is flushed, synced to
    disk and then moved over the target with `os.replace`. If anything fails, the
    temporary file is removed and the target is left as it was.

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
    publication._check_destination(path)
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
        if not os.path.samestat(s1=opened, s2=temp_path.lstat()):
            raise OutputError(
                "The temporary output changed before replacement."
            )._for_display()
        publication._check_destination(path)
        os.replace(temp_path, path)
    except BaseException:
        if (
            opened is not None
            and temp_path.exists()
            and os.path.samestat(s1=opened, s2=temp_path.lstat())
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

    write_text_atomic(path=path, text=model.model_dump_json(indent=2) + "\n")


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
