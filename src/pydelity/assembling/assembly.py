"""Assembly: reuse ``document.json``, or build it from the page files and verdicts.

``document.json``'s fingerprint covers the bytes of every page file and verdict file,
the survey's profile, the PDF's bookmarks, assembly's settings and the version of its
prompts. A valid file whose fingerprint matches is reused unless ``overwrite`` is set,
as long as assembly's verifier is off or reviewed it. A damaged one gives a warning
and is built again.

Each break's effective verdict is its kept verdict. Assembly keeps the verdict values
it can apply, merges the page containers they link into document containers and
groups the items they link into chains. One request per chain asks the model how the
chain's items join, and each answer is saved in ``assembly/`` as soon as it is
accepted. A saved answer whose fingerprint matches is reused, so a page file or
verdict made again only asks again about the chains that depend on it. With
``overwrite`` set, the folder is emptied before the first request.

A chain whose answer passes every check joins into the units the answer gives, and
the content its verdicts leave out as repeats is listed apart. A chain whose answer
says it cannot be joined, or still fails a check after every retry, stays split: each
of its items is a unit of its own, as is every item in no chain, and one
``chain_split`` issue is listed. Units go in reading order, and page furniture goes
outside the reading flow unless ``advanced.assembly.keep_page_furniture`` is on.
Before the file is written, code checks that every piece of page content is in one
place in the document.
"""

# Standard Library
import asyncio
import hashlib
import json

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
    BreakLinks,
    Chain,
    ChainContext,
    answer_units,
    apply_verdict,
    chain_context,
    check_atoms,
    container_ids,
    find_chains,
    in_reading_order,
    item_units,
    link_captions,
    merge_containers,
    place_markers,
)
from pydelity.assembling.llm import StepModel, ask_joiner
from pydelity.assembling.prompts import PROMPT_VERSION, join_chain, joiner_instructions
from pydelity.assembling.schemas import (
    AnswerRecord,
    AssemblyCheckResult,
    AssemblyInputs,
    AssemblyRecord,
    AssemblySettings,
    ChainAnswer,
    ChainAnswerFile,
    ChainInputs,
    ChainPage,
    DocumentContainer,
    DocumentFile,
    LeftOut,
    Outline,
)
from pydelity.assembling.validators import check_results, run_checks
from pydelity.config.schemas import Config
from pydelity.costs.budget import AssemblyRequestSize
from pydelity.errors import AssemblyError
from pydelity.extracting.extraction import page_file_path
from pydelity.extracting.rendering import RENDERING_SETTINGS, PdfWorker
from pydelity.extracting.schemas import PageFile
from pydelity.review import ReviewIssue
from pydelity.schema_versions import (
    ASSEMBLY_ANSWER_SCHEMA_VERSION,
    DOCUMENT_SCHEMA_VERSION,
)
from pydelity.surveying.schemas import Facts, ItemRole, PdfSurvey
from pydelity.utils.answers import (
    answer_file_name,
    clear_answers,
    load_answers,
    save_answer,
)
from pydelity.utils.coroutines import warn
from pydelity.utils.files import load_model, write_model_atomic
from pydelity.utils.fingerprints import fingerprint
from pydelity.verifying.schemas import BreakFile
from pydelity.verifying.verification import CurrentPage, break_file_path

# The kind of a chain's answer file, the start of its name.
_CHAIN_KIND = "chain"

# What the text sent about one page of a chain holds, in characters, besides twice
# the page's text-layer characters, for the estimate before the page files exist. It
# is the allowance page-break verification's estimate uses for a page.
_PAGE_ALLOWANCE_CHARS = 6_000

# The folder in the output folder that holds assembly's answer files.
ASSEMBLY_FOLDER_NAME = "assembly"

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


def _answer_file(planned: "PlannedChain") -> str:
    """Name a chain's answer file, relative to the output folder.

    Parameters
    ----------
    planned
        The chain.

    Returns
    -------
    str
        Such as ``assembly/chain-3f2a9c41d07b8e65.json``.
    """

    name = answer_file_name(fingerprint=planned.fingerprint, kind=_CHAIN_KIND)
    return f"{ASSEMBLY_FOLDER_NAME}/{name}"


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
        prompt_version=PROMPT_VERSION,
        rendering=RENDERING_SETTINGS,
        settings=_settings(config),
    )


def _build(
    plan: "AssemblyPlan",
    *,
    answers: dict[str, ChainAnswerFile],
    config: Config,
) -> DocumentFile:
    """Build the document from the page files, the verdicts and the chain answers.

    Each answer's checks run again. A chain whose answer joins it and passes every
    check becomes the answer's units, and the content its verdicts leave out is
    listed apart. Any other chain stays split, with a ``chain_split`` issue. Every
    item not in a joined chain becomes a unit of its own.

    Parameters
    ----------
    plan
        The plan, from `plan_assembly`, with no saved document to reuse.
    answers
        Each chain's answer file, by the chain's fingerprint.
    config
        The run's settings.

    Returns
    -------
    DocumentFile
        The document, checked to hold every piece of page content once.

    Raises
    ------
    AssemblyError
        If the document does not hold every piece of page content once.
    """

    pages = plan.pages
    containers = container_ids(plan.containers)
    issues = [issue for link in plan.links for issue in link.issues]
    joined: set[str] = set()
    left_out: list[LeftOut] = []
    records: list[AnswerRecord] = []
    units = []
    for planned in plan.chains:
        answer_file = answers[planned.fingerprint]
        checks = check_results(
            run_checks(answer_file.answer, planned.context),
            attempts=answer_file.attempts,
        )
        file = _answer_file(planned)
        chain = planned.context.chain
        records.append(
            AnswerRecord(
                checks=checks,
                file=file,
                kind=_CHAIN_KIND,
                page_index=chain.pages[0],
                target=chain.unit_id,
            )
        )
        if answer_file.answer.joined and all(check.passed for check in checks):
            units += answer_units(
                answer_file.answer, containers=containers, context=planned.context
            )
            joined.update(chain.items)
            left_out += planned.context.left_out
        else:
            issues.append(
                _split_issue(chain, answer=answer_file.answer, checks=checks, file=file)
            )

    units += [
        unit
        for unit in item_units(containers=containers, pages=pages)
        if unit.pieces[0].item not in joined
    ]
    units = link_captions(in_reading_order(units, pages=pages), pages=pages)
    keep_furniture = config.advanced.assembly.keep_page_furniture
    flow = [unit for unit in units if keep_furniture or unit.role != ItemRole.ARTIFACT]
    furniture = (
        []
        if keep_furniture
        else [unit for unit in units if unit.role == ItemRole.ARTIFACT]
    )
    left_out = _in_page_order(left_out, pages=pages)
    check_atoms(furniture=furniture, left_out=left_out, pages=pages, units=flow)

    split = sum(issue.check == "chain_split" for issue in issues)
    logger.info(
        "Assembly: {units} in the reading flow, {furniture} outside it, {chains} "
        "({split} split), {left} left out as repeats, {skipped} not applied",
        chains=_count(len(plan.chains), "chain"),
        furniture=_count(len(furniture), "page-furniture unit"),
        left=_count(len(left_out), "piece"),
        skipped=_count(len(issues) - split, "verdict value"),
        split=split,
        units=_count(len(flow), "unit"),
    )
    inputs = plan.inputs
    return DocumentFile(
        assembly=AssemblyRecord(
            answers=records,
            assembled_at=datetime.now(UTC),
            fingerprint=_document_fingerprint(inputs),
            inputs=inputs,
            # Assembly has no verifier yet, so the document counts as reviewed only
            # when no model answer was used.
            verified=config.verify_assembly and not records,
        ),
        containers=plan.containers,
        decisions=[],
        furniture=furniture,
        issues=issues,
        left_out=left_out,
        markers=place_markers(plan.links, units=units),
        outline=Outline(left_out=[], nodes=[], unmatched=[]),
        page_count=len(pages),
        pdf_sha256=inputs.pdf_sha256,
        pydelity_version=version("pydelity"),
        schema_version=DOCUMENT_SCHEMA_VERSION,
        translation=None,
        units=flow,
    )


def _chain_fingerprint(inputs: ChainInputs) -> str:
    """Return the fingerprint of what a chain's answer depends on.

    Parameters
    ----------
    inputs
        The answer's inputs.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the inputs and the answer file's schema
        version.
    """

    return fingerprint(
        inputs.model_dump(mode="json")
        | {"schema_version": ASSEMBLY_ANSWER_SCHEMA_VERSION}
    )


def _chain_inputs(
    context: ChainContext,
    *,
    config: Config,
    hashes: dict[int, str],
    pdf_sha256: str,
) -> ChainInputs:
    """Collect what a chain's answer depends on.

    Parameters
    ----------
    context
        The chain's context.
    config
        The run's settings.
    hashes
        Each page's page file SHA-256, by page index.
    pdf_sha256
        The PDF's SHA-256 hex digest.

    Returns
    -------
    ChainInputs
        The inputs, as stored in the chain's answer file.
    """

    chain = context.chain
    return ChainInputs(
        instructions=config.advanced.assembly.instructions,
        items=chain.items,
        model=config.assembly_model.setting,
        offered=context.offered,
        pages=[
            ChainPage(page_file_sha256=hashes[index], page_index=index)
            for index in chain.pages
        ],
        pdf_sha256=pdf_sha256,
        prompt_version=PROMPT_VERSION,
        rendering=RENDERING_SETTINGS,
        settings=_settings(config),
        verdicts=[link.verdict for link in context.links],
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


def _in_page_order(
    records: Sequence[LeftOut], *, pages: Sequence[PageFile]
) -> list[LeftOut]:
    """Order left-out content by page, item, row and cell.

    Parameters
    ----------
    records
        The left-out content.
    pages
        Every page's page file, in page order.

    Returns
    -------
    list[LeftOut]
        The records ordered by page, then by their item's place in its page's
        reading order, then by row and cell, a whole item or row first.
    """

    places = {
        item.id: position for page in pages for position, item in enumerate(page.items)
    }
    return sorted(
        records,
        key=lambda record: (
            record.page_index,
            places[record.item],
            -1 if record.row is None else record.row,
            -1 if record.cell is None else record.cell,
        ),
    )


async def _join_concurrently(
    chains: Sequence["PlannedChain"],
    *,
    folder: Path,
    model: StepModel,
    pdf_path: Path,
) -> dict[str, ChainAnswerFile]:
    """Ask the model about chains, at most ``concurrent_requests`` at once.

    Each answer file is written as soon as its answer is accepted, so a run that
    stops keeps the answers it has.

    Parameters
    ----------
    chains
        The chains to ask about.
    folder
        Assembly's folder in the output folder.
    model
        The step's model and settings.
    pdf_path
        The PDF, for the page images.

    Returns
    -------
    dict[str, ChainAnswerFile]
        Each chain's answer file, by the chain's fingerprint.
    """

    limit = asyncio.Semaphore(model.settings.concurrent_requests)
    found: dict[str, ChainAnswerFile] = {}
    async with PdfWorker(pdf_path) as worker:

        async def limited(planned: PlannedChain) -> None:
            """Ask about a chain once fewer than the limit are running."""

            async with limit:
                images = [
                    await worker.page_image(
                        page_index=page.page_index, rotation=page.rotation
                    )
                    for page in planned.context.pages
                ]
                result = await ask_joiner(planned.context, images=images, model=model)
            attempts = result.attempts
            answer_file = ChainAnswerFile(
                answer=result.answer,
                answered_at=datetime.now(UTC),
                attempts=attempts,
                checks=check_results(result.failures, attempts=attempts),
                fingerprint=planned.fingerprint,
                inputs=planned.inputs,
                kind=_CHAIN_KIND,
                pydelity_version=version("pydelity"),
                schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
            )
            name = save_answer(answer_file, folder=folder, kind=_CHAIN_KIND)
            found[planned.fingerprint] = answer_file
            logger.info("Assembly: wrote {name}", name=name)

        try:
            async with asyncio.TaskGroup() as group:
                for planned in chains:
                    group.create_task(limited(planned))
        except ExceptionGroup as errors:
            # The task group cancels the other chains after the first error, which is
            # the one the step reports.
            first = errors.exceptions[0]
            raise first from first.__cause__
    return found


def _log_chain(chain: Chain, *, reused: bool) -> None:
    """Log a chain's pages and items, and whether its answer is reused.

    Parameters
    ----------
    chain
        The chain.
    reused
        Whether a saved answer is reused, rather than asked for.
    """

    numbers = [index + 1 for index in chain.pages]
    pages = (
        f"pages {numbers[0]} to {numbers[-1]}"
        if len(numbers) > 1
        else f"page {numbers[0]}"
    )
    logger.info(
        "Assembly: chain {unit} across {pages}: {items}; {outcome}",
        items=", ".join(chain.items),
        outcome="answer reused" if reused else "asking the model",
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


def _saved_document(output_folder: Path, *, quiet: bool) -> DocumentFile | None:
    """Load ``document.json``, warning when it is damaged.

    Parameters
    ----------
    output_folder
        The output folder.
    quiet
        Whether to leave out the warning, for the cost estimate.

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
    if damage is None:
        return loaded.model
    if not quiet:
        warn(
            f"{damage}; assembling the document again",
            code="damaged_output",
            details={"file": DOCUMENT_FILE_NAME},
        )
    return None


def _settings(config: Config) -> AssemblySettings:
    """Collect the assembly settings that answers and ``document.json`` depend on.

    Parameters
    ----------
    config
        The run's settings.

    Returns
    -------
    AssemblySettings
        The settings.
    """

    settings = config.advanced.assembly
    return AssemblySettings(
        check_retries=settings.check_retries,
        effort=settings.effort,
        max_output_tokens=settings.max_output_tokens,
    )


def _split_issue(
    chain: Chain,
    *,
    answer: ChainAnswer,
    checks: Sequence[AssemblyCheckResult],
    file: str,
) -> ReviewIssue:
    """Make the ``chain_split`` issue for a chain that stays split.

    Parameters
    ----------
    chain
        The chain.
    answer
        Its answer, which says it cannot be joined or fails a check.
    checks
        Each check's result on the answer.
    file
        The answer file, relative to the output folder.

    Returns
    -------
    ReviewIssue
        The issue, on the chain's first page and its first item.
    """

    if answer.joined:
        failed = [check.name for check in checks if not check.passed]
        why = (
            f"its answer still fails the {', '.join(failed)} "
            f"check{'' if len(failed) == 1 else 's'} after every retry"
        )
    else:
        why = f"the model says it cannot be joined: {answer.reason}"
    first, last = chain.pages[0], chain.pages[-1]
    return ReviewIssue(
        check="chain_split",
        details={
            "file": file,
            "items": chain.items,
            "kind": _CHAIN_KIND,
            "pages": chain.pages,
            "unit": chain.unit_id,
        },
        item_id=chain.items[0],
        message=f"pages {first + 1} to {last + 1}: chain_split: chain "
        f"{chain.unit_id} stays split, each of its {len(chain.items)} items a unit "
        f"of its own, and nothing is left out; {why}",
        page_index=first,
        step="assembly",
    )


@dataclass(frozen=True)
class AssemblyPlan:
    """What assembly reuses, and what it asks about, before it asks.

    Attributes
    ----------
    chains
        Every chain, in reading order of its first item.
    containers
        The document containers.
    inputs
        What ``document.json`` depends on.
    links
        Each break's values that apply, in break order.
    pages
        Every page's page file, in page order.
    saved
        The saved ``document.json`` to reuse, or ``None``. When it is set,
        ``chains``, ``containers`` and ``links`` are empty, since nothing else is
        planned.
    """

    chains: list["PlannedChain"]
    containers: list[DocumentContainer]
    inputs: AssemblyInputs
    links: list[BreakLinks]
    pages: list[PageFile]
    saved: DocumentFile | None

    @property
    def to_ask(self) -> list["PlannedChain"]:
        """The chains with no saved answer to reuse, in reading order."""

        return [planned for planned in self.chains if planned.saved is None]


@dataclass(frozen=True)
class PlannedChain:
    """A chain to join, with its saved answer when one can be reused.

    Attributes
    ----------
    context
        What the chain's request shows and its answer is checked against.
    fingerprint
        The ``sha256:`` fingerprint of ``inputs``.
    inputs
        What the chain's answer depends on.
    saved
        The saved answer file whose fingerprint matches, or ``None`` when the model
        is to be asked.
    """

    context: ChainContext
    fingerprint: str
    inputs: ChainInputs
    saved: ChainAnswerFile | None


async def assemble_document(
    plan: AssemblyPlan, *, config: Config, model: StepModel | None, pdf_path: Path
) -> DocumentFile:
    """Ask about the chains with no saved answer, then build and write the document.

    With ``overwrite`` set, ``assembly/`` is emptied before the first request. A
    request that fails stops the step before ``document.json`` is written, and the
    answers already saved are kept.

    Parameters
    ----------
    plan
        The plan, from `plan_assembly`. Its saved document, when set, is returned as
        it is.
    config
        The run's settings.
    model
        The step's model and settings, or ``None`` when every chain's answer is
        reused.
    pdf_path
        The PDF, for the page images.

    Returns
    -------
    DocumentFile
        The document.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives a usable
        answer for a chain, or the built document does not hold every piece of page
        content once.
    ProviderError
        If a request fails after the provider retries.
    """

    if plan.saved is not None:
        return plan.saved
    to_ask = plan.to_ask
    answers = {
        planned.fingerprint: planned.saved
        for planned in plan.chains
        if planned.saved is not None
    }
    for planned in plan.chains:
        _log_chain(planned.context.chain, reused=planned.saved is not None)
    if to_ask:
        if model is None:
            raise RuntimeError("assembly needs a model to ask about chains")
        folder = config.output_folder / ASSEMBLY_FOLDER_NAME
        if config.overwrite:
            for path in clear_answers(folder):
                logger.debug("Removed {path}, for overwrite", path=path)
        answers |= await _join_concurrently(
            to_ask, folder=folder, model=model, pdf_path=pdf_path
        )

    document = _build(plan, answers=answers, config=config)
    write_model_atomic(model=document, path=config.output_folder / DOCUMENT_FILE_NAME)
    logger.info("Assembly: wrote {name}", name=DOCUMENT_FILE_NAME)
    return document


def plan_assembly(
    *,
    config: Config,
    pages: Sequence[CurrentPage],
    quiet: bool = False,
    survey: PdfSurvey,
) -> AssemblyPlan:
    """Plan assembly: reuse ``document.json``, or find the chains and their answers.

    The saved ``document.json`` is reused when it is valid, its fingerprint matches,
    ``overwrite`` is not set, and assembly's verifier is off or reviewed it.
    Otherwise each break's kept verdict is applied, and the chains are found, each
    with its saved answer when its fingerprint matches and ``overwrite`` is not set.

    Parameters
    ----------
    config
        The run's settings.
    pages
        Every page's current page file, in page order.
    quiet
        Whether to leave out the warnings and log lines and remove no file, for the
        cost estimate.
    survey
        The survey.

    Returns
    -------
    AssemblyPlan
        The plan.

    Raises
    ------
    AssemblyError
        If a verdict file is missing, damaged or out of date.
    """

    folder = config.output_folder
    breaks = _read_breaks(output_folder=folder, pages=pages)
    inputs = _assembly_inputs(breaks=breaks, config=config, pages=pages, survey=survey)
    page_files = [page.page_file for page in pages]
    saved = _saved_document(folder, quiet=quiet)
    if (
        saved is not None
        and saved.assembly.fingerprint == _document_fingerprint(inputs)
        and not config.overwrite
        and (saved.assembly.verified or not config.verify_assembly)
    ):
        if not quiet:
            logger.info("Assembly: {name} reused", name=DOCUMENT_FILE_NAME)
        return AssemblyPlan(
            chains=[],
            containers=[],
            inputs=inputs,
            links=[],
            pages=page_files,
            saved=saved,
        )

    links = [
        apply_verdict(
            current.break_file.verdict,
            decided=False,
            earlier=page_files[current.break_file.earlier_page_index],
            later=page_files[current.break_file.later_page_index],
        )
        for current in breaks
    ]
    containers = merge_containers(links=links, pages=page_files)
    chains = find_chains(containers=containers, links=links, pages=page_files)
    found = (
        {}
        if config.overwrite
        else load_answers(
            folder / ASSEMBLY_FOLDER_NAME,
            kind=_CHAIN_KIND,
            model_type=ChainAnswerFile,
            quiet=quiet,
            schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
        )
    )
    hashes = {page.page_index: page.sha256 for page in pages}
    planned = []
    for chain in chains:
        context = chain_context(chain, links=links, pages=page_files)
        chain_inputs = _chain_inputs(
            context, config=config, hashes=hashes, pdf_sha256=inputs.pdf_sha256
        )
        expected = _chain_fingerprint(chain_inputs)
        planned.append(
            PlannedChain(
                context=context,
                fingerprint=expected,
                inputs=chain_inputs,
                saved=found.get(expected),
            )
        )
    plan = AssemblyPlan(
        chains=planned,
        containers=containers,
        inputs=inputs,
        links=links,
        pages=page_files,
        saved=None,
    )
    if not quiet:
        logger.info(
            "Assembly: {chains}, {reused} reused, {asked} to ask about",
            asked=len(plan.to_ask),
            chains=_count(len(chains), "chain"),
            reused=len(chains) - len(plan.to_ask),
        )
    return plan


def request_sizes(plan: AssemblyPlan) -> list[AssemblyRequestSize]:
    """Measure the requests of the chains to ask about, for the cost estimate.

    Parameters
    ----------
    plan
        The plan, from `plan_assembly`.

    Returns
    -------
    list[AssemblyRequestSize]
        The request size of each chain with no saved answer, in reading order.
    """

    answer_format = len(json.dumps(ChainAnswer.model_json_schema()))
    sizes = []
    for planned in plan.to_ask:
        prompts = join_chain(planned.context, instructions=planned.inputs.instructions)
        sizes.append(
            AssemblyRequestSize(
                chars=len(prompts.system_message)
                + sum(len(text) for text in prompts.page_texts)
                + len(prompts.links_text)
                + answer_format,
                images=len(planned.context.pages),
            )
        )
    return sizes


def request_sizes_before_verdicts(
    *, config: Config, facts: Facts
) -> list[AssemblyRequestSize]:
    """Size the chain requests before the page files and verdicts exist.

    The estimate assumes one chain across each break's two pages. Each page adds an
    allowance plus twice its text-layer characters to the instructions and the
    answer format.

    Parameters
    ----------
    config
        The run's settings.
    facts
        The measured facts, for the page count and each page's text-layer
        characters.

    Returns
    -------
    list[AssemblyRequestSize]
        One request size per break, in break order.
    """

    fixed = len(joiner_instructions(config.advanced.assembly.instructions)) + len(
        json.dumps(ChainAnswer.model_json_schema())
    )
    return [
        AssemblyRequestSize(
            chars=fixed
            + sum(
                _PAGE_ALLOWANCE_CHARS + 2 * facts.pages[page_index].text.chars
                for page_index in (index, index + 1)
            ),
            images=2,
        )
        for index in range(len(facts.pages) - 1)
    ]
