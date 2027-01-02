"""Check, read and write pydelity's files.

Every text file is read and written as UTF-8. A file is written to a temporary file in
the same folder and then moved over the target, so readers never see a partly written
file.
"""

# Standard Library
import hashlib
import os
import re
import secrets

from collections.abc import Generator
from pathlib import Path
from stat import S_ISDIR, S_ISREG

# Third Party Library
from pydantic import BaseModel, ValidationError
from pydantic_core import from_json

# Package Library
from pydelity.errors import OutputError, for_display

# Limit the schema field names listed for a damaged output.
_MAX_PROBLEMS_SHOWN = 3

# How many hex digits of an answer's fingerprint its file name carries.
_NAME_DIGITS = 16

# A temporary file is named `<target name>.tmp-<16 hex digits>`.
_TEMP_INFIX = ".tmp-"

# This pattern finds possible leftovers. Only a file that `current.json` names is
# deleted.
TEMPORARY_NAME = re.compile(rf"{re.escape(_TEMP_INFIX)}[0-9a-f]{{16}}$")


class DamagedFileError(ValueError):
    """A file's contents cannot be used. The message never quotes them."""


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


def answer_file_name(*, fingerprint: str, kind: str) -> str:
    """Name an answer's file by its kind and fingerprint.

    Parameters
    ----------
    fingerprint
        The answer's ``sha256:`` fingerprint.
    kind
        What the answer is about, such as ``chain``.

    Returns
    -------
    str
        The file name, such as ``chain-3f2a9c41d07b8e65.json``.

    Examples
    --------
    >>> answer_file_name(fingerprint="sha256:3f2a9c41d07b8e65aa", kind="chain")
    'chain-3f2a9c41d07b8e65.json'
    """

    digits = fingerprint.removeprefix("sha256:")[:_NAME_DIGITS]
    return f"{kind}-{digits}.json"


def check_ledger(path: Path) -> os.stat_result | None:
    """Refuse a spending file that is a link or shares its contents.

    Parameters
    ----------
    path
        The ledger or the saved spending totals.

    Returns
    -------
    os.stat_result | None
        The file's status, or None when there is no file.

    Raises
    ------
    OutputError
        If the path is a link or the file has another name.
    """

    reject_link(path)
    stat = target_status(path)
    if stat is not None and not single_file(stat):
        raise for_display(
            OutputError(
                f"{path.name} must be a regular file with no hard links. "
                "Choose a separate output folder."
            )
        )
    return stat


def checked_bytes(path: Path) -> bytes:
    """Read an independent regular file at its resolved path.

    Parameters
    ----------
    path
        The file.

    Returns
    -------
    bytes
        The file's contents.

    Raises
    ------
    OSError
        If there is no file, it cannot be read, or the path leads through a link.
    """

    if not single_file(path.lstat()) or path.resolve(strict=True) != path.absolute():
        raise OSError("The selected path requires an independent regular file.")
    return path.read_bytes()


def digest(data: bytes) -> str:
    """Return the digest of a file's bytes.

    Parameters
    ----------
    data
        The file's contents.

    Returns
    -------
    str
        The ``sha256:`` digest.
    """

    return f"sha256:{hashlib.sha256(data).hexdigest()}"


def make_folder(path: Path) -> None:
    """Create a folder and any missing ones above it, and wait until they are on disk.

    Parameters
    ----------
    path
        The new folder.
    """

    created = [path]
    while not created[-1].parent.exists():
        created.append(created[-1].parent)
    path.mkdir(parents=True)
    for folder in created:
        sync_folder(folder.parent)


def model_bytes(model: BaseModel) -> bytes:
    """Return a model as the JSON file that holds it.

    Parameters
    ----------
    model
        The model.

    Returns
    -------
    bytes
        Indented JSON with a final newline.
    """

    return (model.model_dump_json(indent=2) + "\n").encode("utf-8")


def parse_model[ModelT: BaseModel](
    data: bytes, *, allow_nan: bool = True, model_type: type[ModelT], name: str
) -> ModelT:
    """Read a model from a JSON file's bytes.

    Parameters
    ----------
    data
        The file's contents.
    allow_nan
        Whether to accept ``NaN``, ``Infinity`` and ``-Infinity``. Pydantic reads these
        as numbers, but JSON has no such values.
    model_type
        The model that the file must hold.
    name
        The file's name, for the error.

    Returns
    -------
    ModelT
        The model.

    Raises
    ------
    DamagedFileError
        If the file is not UTF-8, not JSON, or not the expected model.
    """

    try:
        text = data.decode("utf-8")
        model = model_type.model_validate_json(text)
    except UnicodeDecodeError:
        raise DamagedFileError(f"{name} is not UTF-8 text") from None
    except ValidationError as error:
        raise DamagedFileError(f"{name} is not valid: {_describe(error)}") from None
    if not allow_nan:
        # Parse the text again, because Pydantic can't turn this off for a field that
        # takes any JSON value or one that the model ignores.
        try:
            from_json(text, allow_inf_nan=False)
        except ValueError:
            raise DamagedFileError(f"{name} is not valid JSON") from None
    return model


def path_status(path: Path) -> os.stat_result | None:
    """Check that a path holds a regular file, a folder or nothing.

    Parameters
    ----------
    path
        The path, whose last part is not followed if it is a link.

    Returns
    -------
    os.stat_result | None
        The path's status, or None when it is free.

    Raises
    ------
    OutputError
        If the path holds something else or cannot be checked.
    """

    try:
        stat = path.lstat()
    except FileNotFoundError:
        return None
    except OSError:
        raise for_display(OutputError("Cannot check an output path.")) from None
    if not (S_ISDIR(stat.st_mode) or S_ISREG(stat.st_mode)) or path.is_junction():
        raise for_display(
            OutputError("An output path requires a regular file or directory.")
        )
    return stat


def reject_link(path: Path) -> None:
    """Refuse a symbolic link or a junction.

    Parameters
    ----------
    path
        The path to check.

    Raises
    ------
    OutputError
        If the path is a link.
    """

    if path.is_symlink() or path.is_junction():
        raise for_display(
            OutputError(f"Unsafe symbolic link in output path {path}"),
            "Unsafe symbolic link in an output path.",
        )


def replace_bytes(*, data: bytes, path: Path) -> None:
    """Write a complete file beside the target, then move it into place.

    Parameters
    ----------
    data
        The bytes to write.
    path
        The destination in an existing folder.
    """

    temporary = temporary_path(path)
    write_new(data=data, path=temporary)
    os.replace(dst=path, src=temporary)


def single_file(stat: os.stat_result) -> bool:
    """Say whether a path holds a regular file that has no other name.

    Parameters
    ----------
    stat
        The path's status.

    Returns
    -------
    bool
        False for a folder, a link or a hard-linked file.
    """

    # File number 0 means that the file system can't tell its files apart, so this could
    # be one of the caller's own files.
    return S_ISREG(stat.st_mode) and stat.st_nlink == 1 and stat.st_ino != 0


def sync_folder(path: Path) -> None:
    """Wait until the names of a folder's files are on disk.

    A synced file can still lose its new name, or a deleted one come back, when the
    power fails. Windows can't sync a folder, so this does nothing there.

    Parameters
    ----------
    path
        The folder whose files were created, renamed or deleted.
    """

    if os.name == "nt":
        return
    descriptor = os.open(flags=os.O_RDONLY | getattr(os, "O_DIRECTORY", 0), path=path)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def target_status(path: Path) -> os.stat_result | None:
    """Follow links to a file.

    Parameters
    ----------
    path
        The path to follow.

    Returns
    -------
    os.stat_result | None
        The file's status, or None when there is none.

    Raises
    ------
    OutputError
        If the path cannot be checked.
    """

    try:
        return path.stat()
    except FileNotFoundError:
        return None
    except OSError:
        raise for_display(
            OutputError("Cannot check an input or output path.")
        ) from None


def temporary_path(path: Path) -> Path:
    """Choose a new temporary name beside a file.

    Parameters
    ----------
    path
        The file to replace.

    Returns
    -------
    Path
        A path in the same folder.
    """

    return path.with_name(f"{path.name}{_TEMP_INFIX}{secrets.token_hex(8)}")


def temporary_paths(folder: Path) -> Generator[Path]:
    """List the files in a folder that are named like temporary files.

    Parameters
    ----------
    folder
        The folder, which does not have to exist.

    Yields
    ------
    Path
        Each file directly in the folder.
    """

    if folder.is_dir():
        for path in folder.iterdir():
            if TEMPORARY_NAME.search(path.name):
                yield path


def write_new(*, data: bytes, path: Path) -> None:
    """Write a file that does not exist yet and wait until it is on disk.

    Parameters
    ----------
    data
        The bytes to write.
    path
        The new file in an existing folder.

    Raises
    ------
    OutputError
        If only part of the file was written.
    """

    handle = path.open("xb")
    try:
        with handle:
            if handle.write(data) != len(data):
                raise for_display(OutputError("Incomplete output write."))
            handle.flush()
            os.fsync(handle.fileno())
    except BaseException:
        # Opening the file succeeded, so it is this call's own.
        path.unlink(missing_ok=True)
        raise


def write_text_atomic(*, path: Path, text: str) -> None:
    """Write text to a file as UTF-8, with its line endings unchanged.

    Parameters
    ----------
    path
        The file to write in an existing folder.
    text
        The text to write.
    """

    replace_bytes(data=text.encode("utf-8"), path=path)
