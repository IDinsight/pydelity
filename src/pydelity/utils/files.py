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

# This pattern identifies possible collisions. Cleanup requires a matching
# temporary path, destination and digest in the selected index.
_TEMP_NAME = re.compile(rf"{re.escape(_TEMP_INFIX)}[0-9a-f]{{16}}$")


class _DamagedFile(ValueError):
    """The file differs from the write recorded for this path."""


def _checked_bytes(path: Path) -> bytes:
    """Read an independent regular file at its resolved path."""

    if (
        not publication._single_file(path.lstat())
        or path.resolve(strict=True) != path.absolute()
    ):
        raise OSError("The selected path requires an independent regular file.")
    return path.read_bytes()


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
        content = publication._read_result(path=path, validate=True)
        text = content.data.decode("utf-8")
        model = model_type.model_validate_json(text)
        if not publication.matches(content=content, model=model, path=path):
            return LoadResult()
    except FileNotFoundError:
        return LoadResult()
    except _DamagedFile:
        return LoadResult(damage=f"{path.name} differs from its recorded write")
    except UnicodeDecodeError:
        return LoadResult(damage=f"{path.name} is not UTF-8 text")
    except ValidationError as error:
        return LoadResult(damage=f"{path.name} is not valid: {_describe(error)}")
    return LoadResult(model=model)


def remove_stale_temp_files(folder: Path) -> list[Path]:
    """Delete temporary files that an interrupted write left in a folder.

    At the selected root, check the exact recorded paths across the tree.
    In a subfolder, check only that folder. Leave unrecorded files in place,
    including any left before the index could be updated.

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
    """Flush a complete file beside the target before replacing it atomically.

    Parameters
    ----------
    data
        The bytes to write.
    path
        The destination in an existing folder.
    """

    previous = publication._check_replacement(path=path)
    temporary = path.with_name(f"{path.name}{_TEMP_INFIX}{secrets.token_hex(8)}")
    publication._check_destination(temporary)
    handle = temporary.open("xb")
    try:
        with handle:
            if handle.write(data) != len(data):
                raise OutputError("Incomplete output write.")._for_display()
            handle.flush()
            os.fsync(handle.fileno())
    except BaseException:
        # Exclusive creation succeeded and no pending write refers to this file.
        temporary.unlink(missing_ok=True)
        raise

    # Once recorded, the temporary file can distinguish an interrupted
    # rename from a completed one even when both versions have equal bytes.
    with publication._commit_write(
        data=data, path=path, previous=previous, temporary=temporary
    ):
        os.replace(dst=path, src=temporary)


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
