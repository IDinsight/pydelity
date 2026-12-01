"""Assembly: reuse ``document.json``, or build it from the page files and verdicts.

``document.json``'s fingerprint covers the bytes of every page file and verdict file,
the survey's profile, the PDF's bookmarks and assembly's settings. A valid file whose
fingerprint matches is reused unless ``overwrite`` is set, as long as assembly's
verifier is off or reviewed it. A damaged one gives a warning and is built again.

Each break's effective verdict is its kept verdict. Assembly keeps the verdict values
it can apply, merges the page containers they link into document containers, groups
the items they link into chains and logs each chain. Each item becomes its own unit,
in reading order, and page furniture goes outside the reading flow unless
``advanced.assembly.keep_page_furniture`` is on. Before the file is written, code
checks that every piece of page content is in one place in the document.
"""

# Standard Library
import hashlib

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

# Third Party Library
from loguru import logger
from pydantic import ValidationError

# Package Library
from pydelity.assembling.chains import (
    Chain,
    apply_verdict,
    check_atoms,
    container_ids,
    find_chains,
    item_units,
    link_captions,
    merge_containers,
    place_markers,
)
from pydelity.assembling.schemas import (
    AssemblyInputs,
    AssemblyRecord,
    AssemblySettings,
    DocumentFile,
    Outline,
)
from pydelity.config.schemas import Config
from pydelity.errors import AssemblyError
from pydelity.extracting.extraction import page_file_path
from pydelity.extracting.rendering import RENDERING_SETTINGS
from pydelity.extracting.schemas import PageFile
from pydelity.schema_versions import DOCUMENT_SCHEMA_VERSION
from pydelity.surveying.schemas import ItemRole, PdfSurvey
from pydelity.utils.coroutines import warn
from pydelity.utils.files import load_model, write_model_atomic
from pydelity.utils.fingerprints import fingerprint
from pydelity.verifying.schemas import BreakFile
from pydelity.verifying.verification import CurrentPage, break_file_path

# The file in the output folder that holds the assembled document.
DOCUMENT_FILE_NAME = "document.json"


@dataclass(frozen=True)
class _CurrentBreak:
    """A break's verdict file, as written, with the SHA-256 of its bytes.

    Attributes
    ----------
    break_file
        The verdict file.
    name
        Its path relative to the output folder, such as
        ``page_breaks/0003-0004.json``.
    sha256
        ``sha256:`` digest of its bytes on disk.
    """

    break_file: BreakFile
    name: str
    sha256: str


def _assembly_inputs(
    *,
    breaks: Sequence[_CurrentBreak],
    config: Config,
    pages: Sequence[CurrentPage],
    survey: PdfSurvey,
) -> AssemblyInputs:
    """Collect what ``document.json`` with these settings depends on.

    Parameters
    ----------
    breaks
        Every break's verdict file, in break order.
    config
        The run's settings.
    pages
        Every page's current page file, in page order.
    survey
        The survey, for the profile, the bookmarks and the PDF's hash.

    Returns
    -------
    AssemblyInputs
        The inputs, as stored in ``document.json``.
    """

    folder = config.output_folder
    files = {
        page_file_path(output_folder=folder, page_index=page.page_index)
        .relative_to(folder)
        .as_posix(): page.sha256
        for page in pages
    }
    files |= {current.name: current.sha256 for current in breaks}
    settings = config.advanced.assembly
    return AssemblyInputs(
        bookmarks=survey.facts.bookmarks,
        files=files,
        instructions=settings.instructions,
        keep_page_furniture=settings.keep_page_furniture,
        model=config.assembly_model.setting,
        pdf_sha256=survey.inputs.pdf_sha256,
        plain_text=config.plain_text,
        profile=survey.profile,
        rendering=RENDERING_SETTINGS,
        settings=AssemblySettings(
            check_retries=settings.check_retries,
            effort=settings.effort,
            max_output_tokens=settings.max_output_tokens,
        ),
    )


def _build(
    *,
    breaks: Sequence[_CurrentBreak],
    config: Config,
    inputs: AssemblyInputs,
    pages: Sequence[PageFile],
) -> DocumentFile:
    """Build the document from the page files and each break's kept verdict.

    Parameters
    ----------
    breaks
        Every break's verdict file, in break order.
    config
        The run's settings.
    inputs
        What the document depends on.
    pages
        Every page's page file, in page order.

    Returns
    -------
    DocumentFile
        The document, checked to hold every piece of page content once.

    Raises
    ------
    AssemblyError
        If the document does not hold every piece of page content once.
    """

    links = [
        apply_verdict(
            current.break_file.verdict,
            decided=False,
            earlier=pages[current.break_file.earlier_page_index],
            later=pages[current.break_file.later_page_index],
        )
        for current in breaks
    ]
    containers = merge_containers(links=links, pages=pages)
    chains = find_chains(containers=containers, links=links, pages=pages)
    for chain in chains:
        _log_chain(chain)

    units = link_captions(
        item_units(containers=container_ids(containers), pages=pages), pages=pages
    )
    keep_furniture = config.advanced.assembly.keep_page_furniture
    flow = [unit for unit in units if keep_furniture or unit.role != ItemRole.ARTIFACT]
    furniture = (
        []
        if keep_furniture
        else [unit for unit in units if unit.role == ItemRole.ARTIFACT]
    )
    check_atoms(furniture=furniture, left_out=[], pages=pages, units=flow)

    issues = [issue for link in links for issue in link.issues]
    logger.info(
        "Assembly: {units} in the reading flow, {furniture} outside it, {chains}, "
        "{skipped} not applied",
        chains=_count(len(chains), "chain"),
        furniture=_count(len(furniture), "page-furniture unit"),
        skipped=_count(len(issues), "verdict value"),
        units=_count(len(flow), "unit"),
    )
    return DocumentFile(
        assembly=AssemblyRecord(
            assembled_at=datetime.now(UTC),
            fingerprint=_document_fingerprint(inputs),
            inputs=inputs,
            verified=config.verify_assembly,
        ),
        containers=containers,
        decisions=[],
        furniture=furniture,
        issues=issues,
        left_out=[],
        markers=place_markers(links, units=units),
        outline=Outline(left_out=[], nodes=[], unmatched=[]),
        page_count=len(pages),
        pdf_sha256=inputs.pdf_sha256,
        pydelity_version=version("pydelity"),
        schema_version=DOCUMENT_SCHEMA_VERSION,
        translation=None,
        units=flow,
    )


def _count(number: int, noun: str) -> str:
    """Write a count with its noun, adding ``s`` for any number but 1.

    Parameters
    ----------
    number
        The count.
    noun
        The noun for one.

    Returns
    -------
    str
        Such as ``1 chain`` or ``3 chains``.
    """

    return f"{number} {noun}" + ("" if number == 1 else "s")


def _damage(document: DocumentFile) -> str | None:
    """Tell why a ``document.json`` that loaded cannot be used, if it cannot.

    Parameters
    ----------
    document
        The loaded document.

    Returns
    -------
    str | None
        Why the file is damaged, or ``None`` when it is not.
    """

    found_major = document.schema_version.split(".", maxsplit=1)[0]
    major = DOCUMENT_SCHEMA_VERSION.split(".", maxsplit=1)[0]
    if found_major == major:
        return None
    return (
        f"{DOCUMENT_FILE_NAME} has schema version {document.schema_version}; this "
        f"pydelity reads version {major}.x"
    )


def _document_fingerprint(inputs: AssemblyInputs) -> str:
    """Return the fingerprint of what ``document.json`` depends on.

    Parameters
    ----------
    inputs
        The document's inputs.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the inputs and the file's schema version.
    """

    return fingerprint(
        inputs.model_dump(mode="json") | {"schema_version": DOCUMENT_SCHEMA_VERSION}
    )


def _log_chain(chain: Chain) -> None:
    """Log a chain's pages and items.

    Parameters
    ----------
    chain
        The chain.
    """

    numbers = [index + 1 for index in chain.pages]
    pages = (
        f"pages {numbers[0]} to {numbers[-1]}"
        if len(numbers) > 1
        else f"page {numbers[0]}"
    )
    logger.info(
        "Assembly: chain {unit} across {pages}: {items}",
        items=", ".join(chain.items),
        pages=pages,
        unit=chain.unit_id,
    )


def _read_breaks(
    *, output_folder: Path, pages: Sequence[CurrentPage]
) -> list[_CurrentBreak]:
    """Read every break's verdict file with the SHA-256 of its bytes.

    Parameters
    ----------
    output_folder
        The output folder.
    pages
        Every page's current page file, in page order.

    Returns
    -------
    list[_CurrentBreak]
        Each break's verdict file, in break order.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, does not validate, or was not made from the
        current page files of its two pages.
    """

    hashes = {page.page_index: page.sha256 for page in pages}
    breaks = []
    for earlier in range(len(pages) - 1):
        path = break_file_path(earlier_page_index=earlier, output_folder=output_folder)
        name = path.relative_to(output_folder).as_posix()
        try:
            data = path.read_bytes()
            break_file = BreakFile.model_validate_json(data)
        except (FileNotFoundError, ValidationError) as error:
            raise AssemblyError(
                f"Assembly needs a valid {name}, which is missing or damaged. Run "
                "pydelity again to verify the page breaks"
            ) from error
        inputs = break_file.inputs
        if (
            inputs.earlier.page_file_sha256 != hashes[earlier]
            or inputs.later.page_file_sha256 != hashes[earlier + 1]
        ):
            raise AssemblyError(
                f"{name} was not made from the current page files of pages "
                f"{earlier + 1} and {earlier + 2}. Run pydelity again to verify the "
                "page breaks"
            )
        breaks.append(
            _CurrentBreak(
                break_file=break_file,
                name=name,
                sha256=f"sha256:{hashlib.sha256(data).hexdigest()}",
            )
        )
    return breaks


def _saved_document(output_folder: Path) -> DocumentFile | None:
    """Load ``document.json``, warning when it is damaged.

    Parameters
    ----------
    output_folder
        The output folder.

    Returns
    -------
    DocumentFile | None
        The document, or ``None`` when it is absent or damaged.
    """

    loaded = load_model(
        model_type=DocumentFile, path=output_folder / DOCUMENT_FILE_NAME
    )
    damage = loaded.damage
    if loaded.model is not None:
        damage = _damage(loaded.model)
    if damage is not None:
        warn(
            f"{damage}; assembling the document again",
            code="damaged_output",
            details={"file": DOCUMENT_FILE_NAME},
        )
        return None
    return loaded.model


def assemble_document(
    *, config: Config, pages: Sequence[CurrentPage], survey: PdfSurvey
) -> tuple[DocumentFile, bool]:
    """Reuse ``document.json``, or build it and write it atomically.

    Parameters
    ----------
    config
        The run's settings.
    pages
        Every page's current page file, in page order.
    survey
        The survey.

    Returns
    -------
    tuple[DocumentFile, bool]
        The document, and whether it was reused.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date, or the built document
        does not hold every piece of page content once.
    """

    folder = config.output_folder
    breaks = _read_breaks(output_folder=folder, pages=pages)
    inputs = _assembly_inputs(breaks=breaks, config=config, pages=pages, survey=survey)
    saved = _saved_document(folder)
    if (
        saved is not None
        and saved.assembly.fingerprint == _document_fingerprint(inputs)
        and not config.overwrite
        and (saved.assembly.verified or not config.verify_assembly)
    ):
        logger.info("Assembly: {name} reused", name=DOCUMENT_FILE_NAME)
        return saved, True

    document = _build(
        breaks=breaks,
        config=config,
        inputs=inputs,
        pages=[page.page_file for page in pages],
    )
    write_model_atomic(model=document, path=folder / DOCUMENT_FILE_NAME)
    logger.info("Assembly: wrote {name}", name=DOCUMENT_FILE_NAME)
    return document, False
