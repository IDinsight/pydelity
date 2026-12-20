"""Answer files: one model answer per file, in a step's own folder.

A step that saves its model answers one by one, such as assembly in ``assembly/``,
names each file by what the answer is about and the first 16 hex digits of its
fingerprint, such as ``chain-3f2a9c41d07b8e65.json``. A file is written atomically as
soon as its answer is accepted. When the step runs again, its folder's files are
loaded and indexed by fingerprint, so an answer whose inputs are unchanged is found
and reused. A damaged file gives a warning and is ignored, so its answer is asked for
again.
"""

# Standard Library
from pathlib import Path

# Third Party Library
from loguru import logger
from pydantic import BaseModel

# Package Library
from pydelity.pipeline import current as publication
from pydelity.utils.coroutines import warn
from pydelity.utils.files import load_model, remove_stale_temp_files, write_model_atomic

# How many hex digits of an answer's fingerprint its file name carries.
_NAME_DIGITS = 16

# The fields every answer file has besides its answer, which these helpers read.
_SHARED_FIELDS = {"fingerprint", "schema_version"}


def _shared(answer_file: BaseModel) -> tuple[str, str]:
    """Read an answer file's fingerprint and schema version.

    Parameters
    ----------
    answer_file
        The answer file.

    Returns
    -------
    tuple[str, str]
        Its ``fingerprint`` and ``schema_version``.
    """

    fields = answer_file.model_dump(include=_SHARED_FIELDS)
    return fields["fingerprint"], fields["schema_version"]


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


def clear_answers(folder: Path) -> list[Path]:
    """Remove only owned, unchanged answers for ``overwrite``.

    Parameters
    ----------
    folder
        The step's folder. A folder that does not exist has nothing to delete.

    Returns
    -------
    list[Path]
        The files deleted, sorted by path.
    """

    for leftover in remove_stale_temp_files(folder):
        logger.debug("Removed {path}, left by an interrupted write", path=leftover)
    answers = {
        path: entry.sha256
        for path, entry in publication._answers(folder).items()
        if path.name
        == answer_file_name(
            fingerprint=entry.fingerprint, kind=path.name.partition("-")[0]
        )
    }
    publication.invalidate(*(f"{folder.name}/{path.name}" for path in answers))
    removed = []
    for path, digest in sorted(answers.items()):
        publication._check_destination(path)
        if publication._owns_file(digest=digest, path=path):
            publication._check_destination(path)
            path.unlink(missing_ok=True)
            removed.append(path)
    return removed


def load_answers[FileT: BaseModel](  # noqa: PLR0913 - answer and review options
    folder: Path,
    *,
    check_review: bool = True,
    kind: str,
    model_type: type[FileT],
    quiet: bool = False,
    schema_version: str,
) -> dict[str, FileT]:
    """Load a step's answer files of one kind, indexed by fingerprint.

    Temporary files that an interrupted write left in the folder are removed first.
    A file that is not valid, or whose schema has another major version, gives a
    ``damaged_output`` warning and is left out.

    Parameters
    ----------
    folder
        The step's folder, such as ``<output folder>/assembly``. A folder that does
        not exist holds no answers.
    check_review
        Check the current verifier rules. Disable only to identify a proposal
        by the schema kept when it was written.
    kind
        What the answers are about, the start of their file names, such as
        ``chain``.
    model_type
        The answer file's model, which has ``fingerprint`` and ``schema_version``
        fields.
    quiet
        Whether to remove no file and give no warning, for the cost estimate.
    schema_version
        The schema version this pydelity writes, ``"MAJOR.MINOR"``.

    Returns
    -------
    dict[str, FileT]
        Each valid answer file by its recorded fingerprint.
    """

    if not quiet:
        for leftover in remove_stale_temp_files(folder):
            logger.debug("Removed {path}, left by an interrupted write", path=leftover)
    if not folder.is_dir():
        return {}

    major = schema_version.split(".", maxsplit=1)[0]
    found: dict[str, FileT] = {}
    for path in sorted(folder.glob(f"{kind}-*.json")):
        loaded = load_model(model_type=model_type, path=path)
        damage, model = loaded.damage, loaded.model
        if model is not None:
            answer_fingerprint, version = _shared(model)
            if path.name != answer_file_name(fingerprint=answer_fingerprint, kind=kind):
                damage = f"{path.name} does not match the saved answer's fingerprint"
            elif version.split(".", maxsplit=1)[0] == major:
                found[answer_fingerprint] = (
                    publication.reviewed(model, path=path) if check_review else model
                )
                continue
            else:
                damage = (
                    f"{path.name} has schema version {version}; this pydelity reads "
                    f"version {major}.x"
                )
        if not quiet and damage is not None:
            warn(
                f"{damage}; asking for its answer again",
                code="damaged_output",
                details={"file": f"{folder.name}/{path.name}"},
            )
    return found


def save_answer(answer_file: BaseModel, *, folder: Path, kind: str) -> str:
    """Write an answer file atomically, creating the step's folder if needed.

    Parameters
    ----------
    answer_file
        The answer file, which has a ``fingerprint`` field.
    folder
        The step's folder, such as ``<output folder>/assembly``.
    kind
        What the answer is about, such as ``chain``.

    Returns
    -------
    str
        The file's path relative to the output folder, such as
        ``assembly/chain-3f2a9c41d07b8e65.json``.
    """

    name = answer_file_name(fingerprint=_shared(answer_file)[0], kind=kind)
    publication._check_destination(folder)
    folder.mkdir(exist_ok=True, parents=True)
    write_model_atomic(model=answer_file, path=folder / name)
    return f"{folder.name}/{name}"
