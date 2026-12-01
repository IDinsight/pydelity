"""Assembly: reuse ``document.json``, or build it from the page files and verdicts.

``document.json``'s fingerprint covers the bytes of every page file and verdict file,
the survey's profile, the PDF's bookmarks, assembly's settings and the version of its
prompts. A valid file whose fingerprint matches is reused unless ``overwrite`` is set,
as long as assembly's verifier is off or reviewed it. A damaged one gives a warning
and is built again.

Each break has one effective verdict. It is the break's kept verdict, except at a
break whose verifier ran and whose two judgments differ. There, one request asks the
model to decide the break, the decision is checked with page-break verification's
checks, and it becomes the break's effective verdict, also when it still fails a
check. Decisions are made before any chain is formed, since they decide the links.

Assembly keeps the values of the effective verdicts it can apply, merges the page
containers they link into document containers and groups the items they link into
chains. One request per chain asks the model how the chain's items join. Each
decision and chain answer is saved in ``assembly/`` as soon as it is accepted. A
saved answer whose fingerprint matches is reused, so a page file or verdict made
again only asks again about the decisions and chains that depend on it. With
``overwrite`` set, the folder is emptied before the first request.

A chain whose answer passes every check joins into the units the answer gives, and
the content its verdicts leave out as repeats is listed apart. A chain whose answer
says it cannot be joined, or still fails a check after every retry, stays split: each
of its items is a unit of its own, as is every item in no chain, and one
``chain_split`` issue is listed. Units go in reading order, and page furniture goes
outside the reading flow unless ``advanced.assembly.keep_page_furniture`` is on.

When the units hold heading units, one request asks the model for the outline. It
carries the whole PDF and lists the heading and contents-page units, the bookmarks and
the survey's profile. The outline is saved in ``assembly/`` like the other answers,
reused while what it was made from is unchanged, and kept when it still fails a check,
with its failures listed. The headings it leaves out and the contents entries and
bookmarks it matches to no heading are listed too. A document with no heading units
gets an empty outline without a request. Every unit then gets its section path from
the outline.

While ``plain_text`` is on, every text gets a plain version: the same words without
the marks and notation that annotate them. The texts with no plain version in a saved
answer go to the model in batches, each text and language once, at the same time as
the outline's request. A text's plain version is found by a key made from the text,
its language and what else the answer depends on, so a batch's other texts do not
matter. A text the model misses has no plain version and is listed. While
``plain_text`` is off, nothing is asked, and each text keeps the plain version the
previous ``document.json`` held for it unless ``overwrite`` is set. Before the file is
written, code checks that every piece of page content is in one place in the
document.
"""

# Standard Library
import asyncio
import dataclasses
import hashlib
import json
import math
import textwrap

from collections.abc import Callable, Collection, Coroutine, Mapping, Sequence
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
    OutlineContext,
    answer_units,
    apply_verdict,
    chain_context,
    check_atoms,
    container_ids,
    find_chains,
    in_reading_order,
    item_units,
    link_captions,
    map_texts,
    merge_containers,
    outline_context,
    place_markers,
    section_paths,
    unit_texts,
)
from pydelity.assembling.llm import (
    StepModel,
    ask_arbiter,
    ask_joiner,
    ask_outliner,
    ask_simplifier,
)
from pydelity.assembling.prompts import (
    PLAIN_BATCH_CHARS,
    PROMPT_VERSION,
    PlainBatch,
    arbiter_instructions,
    decide_break,
    join_chain,
    joiner_instructions,
    outline_request,
    outliner_instructions,
    plain_batches,
    plain_request,
    simplifier_instructions,
)
from pydelity.assembling.schemas import (
    AnswerRecord,
    AssemblyCheckResult,
    AssemblyInputs,
    AssemblyRecord,
    AssemblySettings,
    BreakDecision,
    ChainAnswer,
    ChainAnswerFile,
    ChainInputs,
    ChainPage,
    DecisionAnswerFile,
    DecisionInputs,
    DocumentContainer,
    DocumentFile,
    LeftOut,
    Outline,
    OutlineAnswer,
    OutlineAnswerFile,
    OutlineInputs,
    PlainAnswer,
    PlainAnswerFile,
    PlainInputs,
    Text,
    Unit,
)
from pydelity.assembling.validators import (
    check_results,
    run_checks,
    run_outline_checks,
    run_plain_checks,
)
from pydelity.config.schemas import Config
from pydelity.costs.budget import AssemblyRequestSize
from pydelity.errors import AssemblyError
from pydelity.extracting.extraction import page_file_path
from pydelity.extracting.rendering import RENDERING_SETTINGS, PdfWorker
from pydelity.extracting.schemas import PageFile
from pydelity.providers.profiles import PdfTransport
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
from pydelity.utils.pdf import PdfInfo
from pydelity.verifying.schemas import BreakFile, BreakPage, BreakVerdict
from pydelity.verifying.validators import check_issues
from pydelity.verifying.validators import check_results as break_check_results
from pydelity.verifying.validators import run_checks as run_break_checks
from pydelity.verifying.verification import CurrentPage, break_file_path

# The kind of a chain's answer file, the start of its name.
_CHAIN_KIND = "chain"

# The kind of a decision's answer file, the start of its name.
_DECISION_KIND = "decision"

# What one judgment of a break adds to a decision request, in characters, for the
# estimate before the verdicts exist.
_JUDGMENT_CHARS = 2_000

# The kind of the outline's answer file, the start of its name.
_OUTLINE_KIND = "outline"

# What the outline request's text holds per page, in characters, besides the survey's
# profile, for the estimate before the page files exist: a few heading and
# contents-page lines.
_OUTLINE_PAGE_CHARS = 500

# What the text sent about one page of a chain or decision holds, in characters,
# besides twice the page's text-layer characters, for the estimate before the page
# files exist. It is the allowance page-break verification's estimate uses for a page.
_PAGE_ALLOWANCE_CHARS = 6_000

# The kind of a batch of plain versions' answer file, the start of its name.
_PLAIN_KIND = "plain"

# What one page adds to the plain-version requests, in characters, besides its
# text-layer characters, for the estimate before the page files exist: the ID,
# language and JSON of each of its texts.
_PLAIN_PAGE_CHARS = 2_000

# What the survey's profile adds to the outline request, in characters, for the
# estimate before the page files exist.
_PROFILE_CHARS = 3_000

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


@dataclass(frozen=True)
class _FoundPlain:
    """A text's plain version from a saved answer, found by the text's key.

    Attributes
    ----------
    fingerprint
        The fingerprint of the batch whose answer holds it.
    given
        Whether the answer gives the text's ID. A text the model missed has no plain
        version, and is not sent again while the answer file is kept.
    plain
        The plain version, or ``None`` when it is the text itself or not given.
    """

    fingerprint: str
    given: bool
    plain: str | None


@dataclass(frozen=True)
class _Joined:
    """Every unit, built from the page files and the chains' answers.

    Attributes
    ----------
    issues
        One ``chain_split`` issue per chain that stays split, in chain order.
    left_out
        The content the joined chains' verdicts leave out as repeats, unordered.
    records
        The record of each chain answer used, in chain order.
    units
        Every unit, page furniture included, in reading order, with captions linked
        and no section paths yet.
    """

    issues: list[ReviewIssue]
    left_out: list[LeftOut]
    records: list[AnswerRecord]
    units: list[Unit]


def _answer_file(*, fingerprint: str, kind: str) -> str:
    """Name an answer file, relative to the output folder.

    Parameters
    ----------
    fingerprint
        The answer's fingerprint.
    kind
        What the answer is about, `_CHAIN_KIND`, `_DECISION_KIND`, `_OUTLINE_KIND`
        or `_PLAIN_KIND`.

    Returns
    -------
    str
        Such as ``assembly/chain-3f2a9c41d07b8e65.json``.
    """

    name = answer_file_name(fingerprint=fingerprint, kind=kind)
    return f"{ASSEMBLY_FOLDER_NAME}/{name}"


def _answer_fingerprint(
    inputs: ChainInputs | DecisionInputs | OutlineInputs | PlainInputs,
) -> str:
    """Return the fingerprint of what an answer file depends on.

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


def _apply_plain(
    units: Sequence[Unit], *, config: Config, plan: "AssemblyPlan"
) -> tuple[list[Unit], list[AnswerRecord], list[ReviewIssue]]:
    """Give every text its plain version.

    While ``plain_text`` is on, each text gets the plain version its key finds in
    the plan's answer files, and the check runs again on each answer used. While it
    is off, each text keeps the plain version the previous ``document.json`` held
    for the same text and language.

    Parameters
    ----------
    units
        Every unit, in reading order.
    config
        The run's settings.
    plan
        The plan, with every plain-version answer file the document uses and the
        previous ``document.json``.

    Returns
    -------
    tuple[list[Unit], list[AnswerRecord], list[ReviewIssue]]
        The units with their plain versions, the record of each answer used in the
        order of its first text, and the check failures about the document's texts.
    """

    if not config.plain_text:
        held = _held_plain(plan.previous)
        return (
            [
                map_texts(
                    unit,
                    lambda text: text.model_copy(
                        update={"plain": held.get((text.text, text.language))}
                    ),
                )
                for unit in units
            ],
            [],
            [],
        )
    base = _plain_base(config, pdf_sha256=plan.inputs.pdf_sha256)
    found = _plain_index(plan.plain_answers)
    holders: dict[str, Unit] = {}
    changed = [
        _plain_unit(unit, base=base, found=found, holders=holders) for unit in units
    ]
    records: list[AnswerRecord] = []
    issues: list[ReviewIssue] = []
    for name in dict.fromkeys(
        found[key].fingerprint for key in holders if key in found
    ):
        answer_file = plan.plain_answers[name]
        file = _answer_file(fingerprint=name, kind=_PLAIN_KIND)
        checks = check_results(
            run_plain_checks(answer_file.answer, answer_file.inputs.texts),
            attempts=answer_file.attempts,
        )
        records.append(
            AnswerRecord(
                checks=checks,
                file=file,
                kind=_PLAIN_KIND,
                page_index=None,
                target=None,
            )
        )
        issues += _plain_issues(answer_file, checks=checks, file=file, holders=holders)
    return changed, records, issues


async def _ask_breaks_and_chains(
    plan: "AssemblyPlan",
    *,
    config: Config,
    model: StepModel | None,
    pdf_path: Path,
) -> tuple["AssemblyPlan", dict[str, DecisionAnswerFile], dict[str, ChainAnswerFile]]:
    """Make the decisions, find the chains again from them, and join the chains.

    Only the decisions and chains with no saved answer are asked about, at most
    ``concurrent_requests`` at once.

    Parameters
    ----------
    plan
        The plan, from `plan_assembly`, with no saved document to reuse.
    config
        The run's settings.
    model
        The step's model and settings, or ``None`` when every decision and chain
        answer is reused.
    pdf_path
        The PDF, for the page images.

    Returns
    -------
    tuple[AssemblyPlan, dict[str, DecisionAnswerFile], dict[str, ChainAnswerFile]]
        The plan with the chains the decisions give, whose chains with no saved
        answer are the ones asked about, then each decision's and each chain's
        answer file by fingerprint.
    """

    for planned in plan.decisions:
        _log_decision(planned, reused=planned.saved is not None)
    decision_answers = {
        planned.fingerprint: planned.saved
        for planned in plan.decisions
        if planned.saved is not None
    }
    new: dict[str, ChainAnswerFile] = {}
    if plan.decisions_to_ask or plan.to_ask:
        if model is None:
            raise RuntimeError(
                "assembly needs a model to decide breaks and join chains"
            )
        folder = config.output_folder / ASSEMBLY_FOLDER_NAME
        limit = asyncio.Semaphore(model.settings.concurrent_requests)
        async with PdfWorker(pdf_path) as worker:
            if plan.decisions_to_ask:
                decision_answers |= await _decide_concurrently(
                    plan.decisions_to_ask,
                    folder=folder,
                    limit=limit,
                    model=model,
                    pages=plan.pages,
                    worker=worker,
                )
                plan = _with_decisions(
                    plan, config=config, decision_answers=decision_answers
                )
            for planned in plan.chains:
                _log_chain(planned.context.chain, reused=planned.saved is not None)
            new = await _join_concurrently(
                plan.to_ask, folder=folder, limit=limit, model=model, worker=worker
            )
    else:
        for planned in plan.chains:
            _log_chain(planned.context.chain, reused=True)
    chain_answers = new | {
        planned.fingerprint: planned.saved
        for planned in plan.chains
        if planned.saved is not None
    }
    return plan, decision_answers, chain_answers


async def _ask_outline(
    planned: "PlannedOutline",
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> "PlannedOutline":
    """Ask the model for the outline and save its answer file.

    Parameters
    ----------
    planned
        The outline, with no saved answer.
    config
        The run's settings.
    model
        The step's model and settings.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached.
    pdf
        The PDF.

    Returns
    -------
    PlannedOutline
        The outline, with the new answer file as ``saved``.
    """

    result = await ask_outliner(
        planned.context, config=config, model=model, on_attached=on_attached, pdf=pdf
    )
    attempts = result.attempts
    answer_file = OutlineAnswerFile(
        answer=result.answer,
        answered_at=datetime.now(UTC),
        attempts=attempts,
        checks=check_results(result.failures, attempts=attempts),
        fingerprint=planned.fingerprint,
        inputs=planned.inputs,
        kind=_OUTLINE_KIND,
        pydelity_version=version("pydelity"),
        schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
    )
    name = save_answer(
        answer_file,
        folder=config.output_folder / ASSEMBLY_FOLDER_NAME,
        kind=_OUTLINE_KIND,
    )
    logger.info("Assembly: wrote {name}", name=name)
    return dataclasses.replace(planned, saved=answer_file)


async def _ask_outline_and_plain(  # noqa: PLR0913 - the outline's and the batches' parts
    batches: Sequence["PlannedBatch"],
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    outline: "PlannedOutline | None",
    pdf: PdfInfo,
) -> tuple["PlannedOutline | None", dict[str, PlainAnswerFile]]:
    """Ask for the outline and plain versions, at most ``concurrent_requests`` at once.

    Each answer file is written as soon as its answer is accepted, so a run that
    stops keeps the answers it has.

    Parameters
    ----------
    batches
        The batches of plain versions to ask for.
    config
        The run's settings.
    model
        The step's model and settings.
    on_attached
        Called with how the outline's request carries the PDF, each time the PDF is
        attached.
    outline
        The outline, or ``None`` when the document has no heading units. It is asked
        for only when it has no saved answer.
    pdf
        The PDF.

    Returns
    -------
    tuple[PlannedOutline | None, dict[str, PlainAnswerFile]]
        The outline, with its answer as ``saved``, then each batch's answer file by
        the batch's fingerprint.
    """

    folder = config.output_folder / ASSEMBLY_FOLDER_NAME
    found: dict[str, PlainAnswerFile] = {}
    limit = asyncio.Semaphore(model.settings.concurrent_requests)
    made: list[PlannedOutline] = []

    async def make_outline(planned: PlannedOutline) -> None:
        """Ask for the outline once fewer than the limit are running."""

        async with limit:
            made.append(
                await _ask_outline(
                    planned,
                    config=config,
                    model=model,
                    on_attached=on_attached,
                    pdf=pdf,
                )
            )

    async def simplify(planned: PlannedBatch) -> None:
        """Ask for a batch's plain versions once fewer than the limit are running."""

        async with limit:
            result = await ask_simplifier(planned.batch, model=model)
        attempts = result.attempts
        answer_file = PlainAnswerFile(
            answer=result.answer,
            answered_at=datetime.now(UTC),
            attempts=attempts,
            checks=check_results(result.failures, attempts=attempts),
            fingerprint=planned.fingerprint,
            inputs=planned.inputs,
            kind=_PLAIN_KIND,
            pydelity_version=version("pydelity"),
            schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
        )
        name = save_answer(answer_file, folder=folder, kind=_PLAIN_KIND)
        found[planned.fingerprint] = answer_file
        logger.info("Assembly: wrote {name}", name=name)

    jobs = [simplify(planned) for planned in batches]
    if outline is not None and outline.saved is None:
        jobs.insert(0, make_outline(outline))
    await _run_all(jobs)
    return (made[0] if made else outline), found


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
    config: Config,
    decision_answers: Mapping[str, DecisionAnswerFile],
    joined: _Joined,
    outline: "PlannedOutline | None",
) -> DocumentFile:
    """Build the document from the units, the decisions, the outline and plain versions.

    The checks run again on each decision, on the outline and on each batch of plain
    versions, and their failures are listed, with the headings the outline leaves
    out and the contents entries and bookmarks it matches to no heading. Every unit
    gets its section path, and every text its plain version.

    Parameters
    ----------
    plan
        The plan, from `plan_assembly`, with no saved document to reuse, its chains
        found from the decisions, and every plain-version answer file the document
        uses.
    config
        The run's settings.
    decision_answers
        Each decision's answer file, by the decision's fingerprint.
    joined
        Every unit, built from the chains' answers.
    outline
        The outline, with its answer as ``saved``, or ``None`` when the document has
        no heading units.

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
    decisions: list[BreakDecision] = []
    decision_issues: dict[int, list[ReviewIssue]] = {}
    records: list[AnswerRecord] = []
    for planned in plan.decisions:
        index = planned.earlier_page_index
        decision = _decision(
            decision_answers[planned.fingerprint],
            earlier=pages[index],
            file=_answer_file(fingerprint=planned.fingerprint, kind=_DECISION_KIND),
            later=pages[index + 1],
        )
        decisions.append(decision)
        records.append(
            AnswerRecord(
                checks=decision.checks,
                file=decision.file,
                kind=_DECISION_KIND,
                page_index=index,
                target=None,
            )
        )
        decision_issues[index] = _decision_issues(
            decision, earlier=pages[index], later=pages[index + 1]
        )

    # Each break's issues in break order: its decision's check failures, then the
    # values of its effective verdict that assembly skips. The chains', the
    # outline's and the plain versions' issues follow.
    issues = [
        issue
        for link in plan.links
        for issue in decision_issues.get(link.earlier_page_index, []) + link.issues
    ]
    issues += joined.issues
    records += joined.records
    found = Outline(left_out=[], nodes=[], unmatched=[])
    if outline is not None and outline.saved is not None:
        answer_file = outline.saved
        file = _answer_file(fingerprint=outline.fingerprint, kind=_OUTLINE_KIND)
        checks = check_results(
            run_outline_checks(answer_file.answer, outline.context),
            attempts=answer_file.attempts,
        )
        records.append(
            AnswerRecord(
                checks=checks,
                file=file,
                kind=_OUTLINE_KIND,
                page_index=None,
                target=None,
            )
        )
        issues += _outline_issues(
            answer_file.answer, checks=checks, context=outline.context, file=file
        )
        found = Outline.model_validate(answer_file.answer.model_dump())

    units, plain_records, plain_issues = _apply_plain(
        section_paths(joined.units, outline=found), config=config, plan=plan
    )
    issues += plain_issues
    records += plain_records
    keep_furniture = config.advanced.assembly.keep_page_furniture
    flow = [unit for unit in units if keep_furniture or unit.role != ItemRole.ARTIFACT]
    furniture = (
        []
        if keep_furniture
        else [unit for unit in units if unit.role == ItemRole.ARTIFACT]
    )
    left_out = _in_page_order(joined.left_out, pages=pages)
    check_atoms(furniture=furniture, left_out=left_out, pages=pages, units=flow)

    split = sum(issue.check == "chain_split" for issue in issues)
    skipped = sum(issue.check == "verdict_not_applied" for issue in issues)
    logger.info(
        "Assembly: {units} in the reading flow, {furniture} outside it, {decisions}, "
        "{chains} ({split} split), {headings} in the outline, {plain} with a plain "
        "version, {left} left out as repeats, {skipped} not applied",
        chains=_count(len(plan.chains), "chain"),
        decisions=_count(len(decisions), "decision"),
        furniture=_count(len(furniture), "page-furniture unit"),
        headings=_count(len(found.nodes), "heading"),
        left=_count(len(left_out), "piece"),
        plain=_count(
            sum(text.plain is not None for unit in units for text in unit_texts(unit)),
            "text",
        ),
        skipped=_count(skipped, "verdict value"),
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
        decisions=decisions,
        furniture=furniture,
        issues=issues,
        left_out=left_out,
        markers=place_markers(plan.links, units=units),
        outline=found,
        page_count=len(pages),
        pdf_sha256=inputs.pdf_sha256,
        pydelity_version=version("pydelity"),
        schema_version=DOCUMENT_SCHEMA_VERSION,
        translation=None,
        units=flow,
    )


def _chain_inputs(
    context: ChainContext,
    *,
    config: Config,
    hashes: Mapping[int, str],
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


async def _decide_concurrently(  # noqa: PLR0913 - the pages and the step's shared parts
    decisions: Sequence["PlannedDecision"],
    *,
    folder: Path,
    limit: asyncio.Semaphore,
    model: StepModel,
    pages: Sequence[PageFile],
    worker: PdfWorker,
) -> dict[str, DecisionAnswerFile]:
    """Ask the model to decide breaks, at most ``concurrent_requests`` at once.

    Each answer file is written as soon as its decision is accepted, so a run that
    stops keeps the decisions it has.

    Parameters
    ----------
    decisions
        The breaks to decide.
    folder
        Assembly's folder in the output folder.
    limit
        The step's limit on requests running at once.
    model
        The step's model and settings.
    pages
        Every page's page file, in page order.
    worker
        The step's renderer of page images.

    Returns
    -------
    dict[str, DecisionAnswerFile]
        Each decision's answer file, by the decision's fingerprint.
    """

    found: dict[str, DecisionAnswerFile] = {}

    async def decide(planned: PlannedDecision) -> None:
        """Ask for one decision once fewer than the limit are running."""

        earlier = pages[planned.earlier_page_index]
        later = pages[planned.earlier_page_index + 1]
        async with limit:
            images = [
                await worker.page_image(
                    page_index=page.page_index, rotation=page.rotation
                )
                for page in (earlier, later)
            ]
            result = await ask_arbiter(
                planned.break_file,
                earlier=earlier,
                images=images,
                later=later,
                model=model,
            )
        attempts = result.attempts
        answer_file = DecisionAnswerFile(
            answer=result.verdict,
            answered_at=datetime.now(UTC),
            attempts=attempts,
            checks=break_check_results(result.failures, attempts=attempts),
            fingerprint=planned.fingerprint,
            inputs=planned.inputs,
            kind=_DECISION_KIND,
            pydelity_version=version("pydelity"),
            schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
        )
        name = save_answer(answer_file, folder=folder, kind=_DECISION_KIND)
        found[planned.fingerprint] = answer_file
        logger.info("Assembly: wrote {name}", name=name)

    await _run_all([decide(planned) for planned in decisions])
    return found


def _decision(
    answer_file: DecisionAnswerFile, *, earlier: PageFile, file: str, later: PageFile
) -> BreakDecision:
    """Record a decision for ``document.json``, with the checks run on it again.

    Parameters
    ----------
    answer_file
        The decision's answer file.
    earlier
        The page file of the page before the break.
    file
        The answer file, relative to the output folder.
    later
        The page file of the page after the break.

    Returns
    -------
    BreakDecision
        The decision with its reason and each page-break check's result on it.
    """

    return BreakDecision(
        checks=break_check_results(
            run_break_checks(answer_file.answer, earlier, later),
            attempts=answer_file.attempts,
        ),
        earlier_page_index=earlier.page_index,
        file=file,
        verdict=answer_file.answer,
    )


def _decision_inputs(
    current: _CurrentBreak,
    *,
    config: Config,
    hashes: Mapping[int, str],
    pdf_sha256: str,
) -> DecisionInputs:
    """Collect what a decision on a break depends on.

    Parameters
    ----------
    current
        The break's verdict file, with the SHA-256 of its bytes.
    config
        The run's settings.
    hashes
        Each page's page file SHA-256, by page index.
    pdf_sha256
        The PDF's SHA-256 hex digest.

    Returns
    -------
    DecisionInputs
        The inputs, as stored in the decision's answer file.
    """

    break_file = current.break_file
    earlier, later = break_file.earlier_page_index, break_file.later_page_index
    return DecisionInputs(
        break_file_sha256=current.sha256,
        earlier=BreakPage(page_file_sha256=hashes[earlier], page_index=earlier),
        instructions=config.advanced.assembly.instructions,
        later=BreakPage(page_file_sha256=hashes[later], page_index=later),
        model=config.assembly_model.setting,
        pdf_sha256=pdf_sha256,
        prompt_version=PROMPT_VERSION,
        rendering=RENDERING_SETTINGS,
        settings=_settings(config),
    )


def _decision_issues(
    decision: BreakDecision, *, earlier: PageFile, later: PageFile
) -> list[ReviewIssue]:
    """List the page-break checks a decision still fails, as assembly's issues.

    Parameters
    ----------
    decision
        The decision, with its check results.
    earlier
        The page file of the page before the break.
    later
        The page file of the page after the break.

    Returns
    -------
    list[ReviewIssue]
        One issue per failure, in the order the checks run, on the page before the
        break, with the answer file, its kind and the break's pages in its details.
    """

    pages = [earlier.page_index, later.page_index]
    return [
        issue.model_copy(
            update={
                "details": issue.details
                | {"file": decision.file, "kind": _DECISION_KIND, "pages": pages},
                "step": "assembly",
            }
        )
        for issue in check_issues(decision.checks, earlier=earlier, later=later)
    ]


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


def _held_plain(previous: DocumentFile | None) -> dict[tuple[str, str | None], str]:
    """Collect the plain versions the previous ``document.json`` holds.

    Parameters
    ----------
    previous
        The previous document, or ``None``.

    Returns
    -------
    dict[tuple[str, str | None], str]
        Each held plain version, by its text and language, the first one found when
        the same text and language have more than one.
    """

    if previous is None:
        return {}
    held: dict[tuple[str, str | None], str] = {}
    for unit in [*previous.units, *previous.furniture]:
        for text in unit_texts(unit):
            if text.plain is not None:
                held.setdefault((text.text, text.language), text.plain)
    return held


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


def _join_units(
    chains: Sequence["PlannedChain"],
    *,
    chain_answers: Mapping[str, ChainAnswerFile],
    containers: Sequence[DocumentContainer],
    pages: Sequence[PageFile],
) -> _Joined:
    """Build every unit from the page files and the chains' answers.

    The checks run again on each chain's answer. A chain whose answer joins it and
    passes every check becomes the answer's units, and the content its verdicts leave
    out is listed apart. Any other chain stays split, with a ``chain_split`` issue. A
    chain with no answer yet, which happens only while planning, stays split with no
    issue. Every item not in a joined chain becomes a unit of its own.

    Parameters
    ----------
    chains
        The chains, in reading order of their first item.
    chain_answers
        The chains' answer files, by fingerprint.
    containers
        The document containers.
    pages
        Every page's page file, in page order.

    Returns
    -------
    _Joined
        The units in reading order, with the chain answers used and what they found.
    """

    ids = container_ids(containers)
    issues: list[ReviewIssue] = []
    joined: set[str] = set()
    left_out: list[LeftOut] = []
    records: list[AnswerRecord] = []
    units: list[Unit] = []
    for planned in chains:
        answer_file = chain_answers.get(planned.fingerprint)
        if answer_file is None:
            continue
        checks = check_results(
            run_checks(answer_file.answer, planned.context),
            attempts=answer_file.attempts,
        )
        file = _answer_file(fingerprint=planned.fingerprint, kind=_CHAIN_KIND)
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
                answer_file.answer, containers=ids, context=planned.context
            )
            joined.update(chain.items)
            left_out += planned.context.left_out
        else:
            issues.append(
                _split_issue(chain, answer=answer_file.answer, checks=checks, file=file)
            )

    units += [
        unit
        for unit in item_units(containers=ids, pages=pages)
        if unit.pieces[0].item not in joined
    ]
    return _Joined(
        issues=issues,
        left_out=left_out,
        records=records,
        units=link_captions(in_reading_order(units, pages=pages), pages=pages),
    )


async def _join_concurrently(
    chains: Sequence["PlannedChain"],
    *,
    folder: Path,
    limit: asyncio.Semaphore,
    model: StepModel,
    worker: PdfWorker,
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
    limit
        The step's limit on requests running at once.
    model
        The step's model and settings.
    worker
        The step's renderer of page images.

    Returns
    -------
    dict[str, ChainAnswerFile]
        Each chain's answer file, by the chain's fingerprint.
    """

    found: dict[str, ChainAnswerFile] = {}

    async def join(planned: PlannedChain) -> None:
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

    await _run_all([join(planned) for planned in chains])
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


def _log_chains(chains: Sequence["PlannedChain"]) -> None:
    """Log how many chains there are, and how many have an answer to reuse.

    Parameters
    ----------
    chains
        The chains, found from the effective verdicts.
    """

    asked = sum(planned.saved is None for planned in chains)
    logger.info(
        "Assembly: {chains}, {reused} reused, {asked} to ask about",
        asked=asked,
        chains=_count(len(chains), "chain"),
        reused=len(chains) - asked,
    )


def _log_decision(planned: "PlannedDecision", *, reused: bool) -> None:
    """Log a break whose two judgments differ, and whether its decision is reused.

    Parameters
    ----------
    planned
        The decision.
    reused
        Whether a saved decision is reused, rather than asked for.
    """

    verification = planned.break_file.verification
    count = 0 if verification is None else len(verification.differences)
    number = planned.earlier_page_index + 1
    logger.info(
        "Assembly: the two judgments of the break after page {number} (pages "
        "{number} and {next}) differ in {places}; {outcome}",
        next=number + 1,
        number=number,
        outcome="decision reused" if reused else "asking the model to decide",
        places=_count(count, "place"),
    )


def _log_outline(planned: "PlannedOutline | None") -> None:
    """Log how many heading units the outline is made from, and whether it is reused.

    Parameters
    ----------
    planned
        The outline, or ``None`` when the document has no heading units.
    """

    if planned is None:
        logger.info("Assembly: no heading units, so the outline is empty")
        return
    logger.info(
        "Assembly: outline of {headings}; {outcome}",
        headings=_count(len(planned.context.headings), "heading unit"),
        outcome="answer reused" if planned.saved is not None else "asking the model",
    )


def _log_plain(batches: Sequence["PlannedBatch"], *, config: Config) -> None:
    """Log how many texts are sent for their plain versions, and in how many batches.

    Parameters
    ----------
    batches
        The batches to ask for.
    config
        The run's settings.
    """

    if not config.plain_text:
        logger.info("Assembly: plain text is off, so held plain versions are kept")
    elif batches:
        logger.info(
            "Assembly: {texts} with no plain version; asking the model in {batches}",
            batches=_count(len(batches), "request"),
            texts=_count(sum(len(planned.batch.texts) for planned in batches), "text"),
        )
    else:
        logger.info("Assembly: every text has its plain version; answers reused")


def _on_page(page_index: int | None, message: str) -> str:
    """Start an issue's message with its page, when it has one.

    Parameters
    ----------
    page_index
        The page (0-based), or ``None``.
    message
        What is wrong, starting with the check or issue name.

    Returns
    -------
    str
        Such as ``page 3: heading_left_out: ...``, or the message as it is.
    """

    return message if page_index is None else f"page {page_index + 1}: {message}"


def _outline_issues(
    answer: OutlineAnswer,
    *,
    checks: Sequence[AssemblyCheckResult],
    context: OutlineContext,
    file: str,
) -> list[ReviewIssue]:
    """List the outline's check failures, left-out headings and unmatched refs.

    Parameters
    ----------
    answer
        The outline's answer.
    checks
        Each check's result on the answer.
    context
        What the answer is checked against.
    file
        The answer file, relative to the output folder.

    Returns
    -------
    list[ReviewIssue]
        The check failures in the order the checks run, then one
        ``heading_left_out`` issue per heading unit left out, then one
        ``contents_unmatched`` issue per ref that matches no heading, each in the
        answer's order. A left-out unit that is not a heading unit is listed only by
        the ``headings`` check.
    """

    headings = {unit.id: unit for unit in context.headings}
    first_items = {unit_id: unit.pieces[0].item for unit_id, unit in headings.items()}
    issues = []
    for result in checks:
        for failure in result.failures:
            unit = failure.details.get("unit")
            issues.append(
                ReviewIssue(
                    check=result.name,
                    details=failure.details | {"file": file, "kind": _OUTLINE_KIND},
                    item_id=first_items.get(unit) if isinstance(unit, str) else None,
                    message=_on_page(failure.page_index, failure.message),
                    page_index=failure.page_index,
                    step="assembly",
                )
            )
    for left_out in answer.left_out:
        heading = headings.get(left_out.unit)
        if heading is None:
            continue
        page = heading.pages[0]
        issues.append(
            ReviewIssue(
                check="heading_left_out",
                details={
                    "file": file,
                    "kind": _OUTLINE_KIND,
                    "pages": heading.pages,
                    "reason": left_out.reason,
                    "unit": heading.id,
                },
                item_id=first_items[heading.id],
                message=_on_page(
                    page,
                    f"heading_left_out: heading unit {heading.id} is left out of the "
                    f"outline: {left_out.reason}",
                ),
                page_index=page,
                step="assembly",
            )
        )
    for unmatched in answer.unmatched:
        page = context.ref_pages.get(unmatched.ref)
        issues.append(
            ReviewIssue(
                check="contents_unmatched",
                details={
                    "file": file,
                    "kind": _OUTLINE_KIND,
                    "reason": unmatched.reason,
                    "ref": unmatched.ref,
                },
                item_id=None,
                message=_on_page(
                    page,
                    f"contents_unmatched: {unmatched.ref} matches no heading in the "
                    f"outline: {unmatched.reason}",
                ),
                page_index=page,
                step="assembly",
            )
        )
    return issues


def _plain_base(config: Config, *, pdf_sha256: str) -> PlainInputs:
    """Collect what every batch of plain versions depends on, besides its texts.

    Parameters
    ----------
    config
        The run's settings.
    pdf_sha256
        The PDF's SHA-256 hex digest.

    Returns
    -------
    PlainInputs
        The inputs, with no texts.
    """

    return PlainInputs(
        instructions=config.advanced.assembly.instructions,
        model=config.assembly_model.setting,
        pdf_sha256=pdf_sha256,
        prompt_version=PROMPT_VERSION,
        settings=_settings(config),
        texts=[],
    )


def _plain_index(answers: Mapping[str, PlainAnswerFile]) -> dict[str, _FoundPlain]:
    """Find each text's plain version in the saved answers, by the text's key.

    Parameters
    ----------
    answers
        The plain-version answer files, by fingerprint.

    Returns
    -------
    dict[str, _FoundPlain]
        Each text sent, by its key. When more than one answer holds the same key,
        one that gives its ID is kept over one that does not.
    """

    found: dict[str, _FoundPlain] = {}
    for name, answer_file in answers.items():
        given: dict[str, str | None] = {}
        for text in answer_file.answer.texts:
            given.setdefault(text.id, text.plain)
        for sent in answer_file.inputs.texts:
            held = found.get(sent.key)
            if held is None or (not held.given and sent.id in given):
                found[sent.key] = _FoundPlain(
                    fingerprint=name, given=sent.id in given, plain=given.get(sent.id)
                )
    return found


def _plain_issues(
    answer_file: PlainAnswerFile,
    *,
    checks: Sequence[AssemblyCheckResult],
    file: str,
    holders: Mapping[str, Unit],
) -> list[ReviewIssue]:
    """List a batch's check failures about texts the document holds.

    Parameters
    ----------
    answer_file
        The batch's answer file.
    checks
        Each check's result on the answer.
    file
        The answer file, relative to the output folder.
    holders
        The first unit that holds each of the document's texts, by the text's key.

    Returns
    -------
    list[ReviewIssue]
        One issue per failure whose ID names a text the document holds, in the
        order the checks run, on that text's first unit. Other failures are only in
        the answer's record.
    """

    sent = {text.id: text for text in answer_file.inputs.texts}
    issues = []
    for result in checks:
        for failure in result.failures:
            text = sent.get(str(failure.details.get("id")))
            unit = None if text is None else holders.get(text.key)
            if text is None or unit is None:
                continue
            page = unit.pages[0]
            snippet = textwrap.shorten(text.text, placeholder=" ...", width=60)
            issues.append(
                ReviewIssue(
                    check=result.name,
                    details=failure.details
                    | {
                        "file": file,
                        "kind": _PLAIN_KIND,
                        "pages": unit.pages,
                        "text": text.text,
                        "unit": unit.id,
                    },
                    item_id=unit.pieces[0].item,
                    message=_on_page(
                        page, f'{failure.message} (unit {unit.id}, text "{snippet}")'
                    ),
                    page_index=page,
                    step="assembly",
                )
            )
    return issues


def _plain_key(text: Text, *, base: PlainInputs) -> str:
    """Return a text's key: what its plain version depends on.

    Parameters
    ----------
    text
        The text.
    base
        What every batch depends on, besides its texts.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the text, its language, ``base`` and the
        answer file's schema version.
    """

    return fingerprint(
        base.model_dump(mode="json", exclude={"texts"})
        | {
            "language": text.language,
            "schema_version": ASSEMBLY_ANSWER_SCHEMA_VERSION,
            "text": text.text,
        }
    )


def _plain_unit(
    unit: Unit,
    *,
    base: PlainInputs,
    found: Mapping[str, _FoundPlain],
    holders: dict[str, Unit],
) -> Unit:
    """Give each of a unit's texts the plain version its key finds.

    A text whose answer gives ``null`` gets the text itself. A text with no answer,
    or one the model missed, gets none.

    Parameters
    ----------
    unit
        The unit.
    base
        What every batch depends on, besides its texts.
    found
        Each text's plain version in the saved answers, by the text's key.
    holders
        The first unit that holds each text, by the text's key. The unit is added
        for each of its texts not there yet.

    Returns
    -------
    Unit
        The unit with its plain versions.
    """

    def change(text: Text) -> Text:
        """Give one text its plain version."""

        key = _plain_key(text, base=base)
        holders.setdefault(key, unit)
        held = found.get(key)
        if held is None or not held.given:
            return text
        plain = text.text if held.plain is None else held.plain
        return text.model_copy(update={"plain": plain})

    return map_texts(unit, change)


def _plan_chains(  # noqa: PLR0913 - the verdicts, the pages and the saved answers
    *,
    answers: Mapping[str, ChainAnswerFile],
    break_files: Sequence[BreakFile],
    config: Config,
    decisions: Mapping[int, BreakVerdict],
    hashes: Mapping[int, str],
    pages: Sequence[PageFile],
    pdf_sha256: str,
    undecided: Collection[int],
) -> tuple[list[BreakLinks], list[DocumentContainer], list["PlannedChain"]]:
    """Apply the effective verdicts and find the chains, with their saved answers.

    Parameters
    ----------
    answers
        The saved chain answer files, by fingerprint.
    break_files
        Every break's verdict file, in break order.
    config
        The run's settings.
    decisions
        The decision on each break that has one, by the page before the break. Every
        other break's effective verdict is its kept verdict.
    hashes
        Each page's page file SHA-256, by page index.
    pages
        Every page's page file, in page order.
    pdf_sha256
        The PDF's SHA-256 hex digest.
    undecided
        The breaks, by the page before each, whose decision is still to be made.
        Their kept verdicts stand in for now, for the cost estimate, and a chain
        across one of them is counted as one to ask about.

    Returns
    -------
    tuple[list[BreakLinks], list[DocumentContainer], list[PlannedChain]]
        Each break's values that apply, the document containers, and the chains in
        reading order of their first item.
    """

    links = []
    for break_file in break_files:
        index = break_file.earlier_page_index
        decision = decisions.get(index)
        links.append(
            apply_verdict(
                break_file.verdict if decision is None else decision,
                decided=decision is not None,
                earlier=pages[index],
                later=pages[index + 1],
            )
        )
    containers = merge_containers(links=links, pages=pages)
    planned = []
    for chain in find_chains(containers=containers, links=links, pages=pages):
        context = chain_context(chain, links=links, pages=pages)
        inputs = _chain_inputs(
            context, config=config, hashes=hashes, pdf_sha256=pdf_sha256
        )
        expected = _answer_fingerprint(inputs)
        crosses_undecided = any(
            index in undecided for index in range(chain.pages[0], chain.pages[-1])
        )
        planned.append(
            PlannedChain(
                context=context,
                fingerprint=expected,
                inputs=inputs,
                saved=None if crosses_undecided else answers.get(expected),
            )
        )
    return links, containers, planned


def _plan_decisions(
    breaks: Sequence[_CurrentBreak],
    *,
    config: Config,
    found: Mapping[str, DecisionAnswerFile],
    hashes: Mapping[int, str],
    pdf_sha256: str,
) -> list["PlannedDecision"]:
    """Find the breaks whose two judgments differ, each with its saved decision.

    Parameters
    ----------
    breaks
        Every break's verdict file, in break order.
    config
        The run's settings.
    found
        The saved decision answer files, by fingerprint.
    hashes
        Each page's page file SHA-256, by page index.
    pdf_sha256
        The PDF's SHA-256 hex digest.

    Returns
    -------
    list[PlannedDecision]
        One decision per break whose verifier ran and found differences, in break
        order.
    """

    planned = []
    for current in breaks:
        verification = current.break_file.verification
        if verification is None or not verification.differences:
            continue
        inputs = _decision_inputs(
            current, config=config, hashes=hashes, pdf_sha256=pdf_sha256
        )
        expected = _answer_fingerprint(inputs)
        planned.append(
            PlannedDecision(
                break_file=current.break_file,
                fingerprint=expected,
                inputs=inputs,
                saved=found.get(expected),
            )
        )
    return planned


def _plan_outline(
    units: Sequence[Unit],
    *,
    answers: Mapping[str, OutlineAnswerFile],
    config: Config,
    inputs: AssemblyInputs,
    pages: Sequence[PageFile],
) -> "PlannedOutline | None":
    """Find the outline's request, with its saved answer.

    Parameters
    ----------
    units
        Every unit, in reading order.
    answers
        The saved outline answer files, by fingerprint.
    config
        The run's settings.
    inputs
        What ``document.json`` depends on, for the bookmarks, the profile and the
        PDF's SHA-256.
    pages
        Every page's page file, in page order.

    Returns
    -------
    PlannedOutline | None
        The outline, or ``None`` when no unit is a heading unit.
    """

    context = outline_context(
        units, bookmarks=inputs.bookmarks, pages=pages, profile=inputs.profile
    )
    if not context.headings:
        return None
    instructions = config.advanced.assembly.instructions
    outline_inputs = OutlineInputs(
        instructions=instructions,
        model=config.assembly_model.setting,
        pdf_sha256=inputs.pdf_sha256,
        prompt_version=PROMPT_VERSION,
        settings=_settings(config),
        text=outline_request(context, instructions=instructions).text,
    )
    expected = _answer_fingerprint(outline_inputs)
    return PlannedOutline(
        context=context,
        fingerprint=expected,
        inputs=outline_inputs,
        saved=answers.get(expected),
    )


def _plan_plain(
    units: Sequence[Unit],
    *,
    answers: Mapping[str, PlainAnswerFile],
    config: Config,
    pdf_sha256: str,
) -> list["PlannedBatch"]:
    """Find the texts with no plain version in the saved answers, in batches.

    Parameters
    ----------
    units
        Every unit, in reading order.
    answers
        The saved plain-version answer files, by fingerprint.
    config
        The run's settings.
    pdf_sha256
        The PDF's SHA-256 hex digest.

    Returns
    -------
    list[PlannedBatch]
        The batches to ask for, each text and language once, in reading order of
        their first use, or nothing while ``plain_text`` is off.
    """

    if not config.plain_text:
        return []
    base = _plain_base(config, pdf_sha256=pdf_sha256)
    found = _plain_index(answers)
    texts: dict[str, Text] = {}
    for unit in units:
        for text in unit_texts(unit):
            key = _plain_key(text, base=base)
            if key not in found:
                texts.setdefault(key, text)
    planned = []
    for batch in plain_batches(list(texts.items())):
        inputs = base.model_copy(update={"texts": batch.texts})
        planned.append(
            PlannedBatch(
                batch=batch, fingerprint=_answer_fingerprint(inputs), inputs=inputs
            )
        )
    return planned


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


async def _run_all(jobs: Sequence[Coroutine[object, object, None]]) -> None:
    """Run jobs together, stopping the others at the first error and raising it.

    Parameters
    ----------
    jobs
        The jobs, each a coroutine that limits itself to the step's requests at once.

    Raises
    ------
    Exception
        The first error a job raises, with its own cause.
    """

    try:
        async with asyncio.TaskGroup() as group:
            for job in jobs:
                group.create_task(job)
    except ExceptionGroup as errors:
        # The task group cancels the other jobs after the first error, which is the
        # one the step reports.
        first = errors.exceptions[0]
        raise first from first.__cause__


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


def _sizes_before_verdicts(fixed: int, *, facts: Facts) -> list[AssemblyRequestSize]:
    """Size one two-page request per break, before the page files exist.

    Parameters
    ----------
    fixed
        The characters every request holds whatever its pages, such as its
        instructions and answer format.
    facts
        The measured facts, for the page count and each page's text-layer
        characters.

    Returns
    -------
    list[AssemblyRequestSize]
        One request size per break, in break order: ``fixed`` plus, for each of the
        break's two pages, an allowance and twice its text-layer characters.
    """

    return [
        AssemblyRequestSize(
            chars=fixed
            + sum(
                _PAGE_ALLOWANCE_CHARS + 2 * facts.pages[page_index].text.chars
                for page_index in (index, index + 1)
            ),
            images=2,
            pdf_pages=0,
        )
        for index in range(len(facts.pages) - 1)
    ]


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


def _with_decisions(
    plan: "AssemblyPlan",
    *,
    config: Config,
    decision_answers: Mapping[str, DecisionAnswerFile],
) -> "AssemblyPlan":
    """Find the chains again once every decision is made.

    Parameters
    ----------
    plan
        The plan, from `plan_assembly`.
    config
        The run's settings.
    decision_answers
        Each decision's answer file, by the decision's fingerprint.

    Returns
    -------
    AssemblyPlan
        The plan with the links, containers and chains the decisions give.
    """

    links, containers, chains = _plan_chains(
        answers=plan.chain_answers,
        break_files=plan.break_files,
        config=config,
        decisions={
            planned.earlier_page_index: decision_answers[planned.fingerprint].answer
            for planned in plan.decisions
        },
        hashes=plan.hashes,
        pages=plan.pages,
        pdf_sha256=plan.inputs.pdf_sha256,
        undecided=(),
    )
    _log_chains(chains)
    return dataclasses.replace(plan, chains=chains, containers=containers, links=links)


@dataclass(frozen=True)
class AssemblyPlan:
    """What assembly reuses, and what it asks about, before it asks.

    Attributes
    ----------
    break_files
        Every break's verdict file, in break order.
    chain_answers
        The saved chain answer files, by fingerprint; empty with ``overwrite``.
    chains
        Every chain, in reading order of its first item. While a decision is still
        to be made, they are found with that break's kept verdict, and each chain
        across it is one to ask about. They are found again once the decisions are
        made.
    containers
        The document containers, found as the chains are.
    decisions
        One decision per break whose two judgments differ, in break order.
    hashes
        Each page's page file SHA-256, by page index.
    inputs
        What ``document.json`` depends on.
    links
        Each break's values that apply, in break order, found as the chains are.
    outline
        The outline, made from the units the saved chain answers give, or ``None``
        when they hold no heading unit. A chain with no saved answer counts as split.
        The outline is found again once the chains are joined.
    outline_answers
        The saved outline answer files, by fingerprint; empty with ``overwrite``.
    pages
        Every page's page file, in page order.
    plain_answers
        The plain-version answer files, by fingerprint; empty with ``overwrite`` or
        while ``plain_text`` is off. The answers made during the run are added
        before the document is built.
    plain_batches
        The batches of texts with no plain version, made from the units the saved
        chain answers give, or nothing while ``plain_text`` is off. A chain with no
        saved answer counts as split. The batches are found again once the chains
        are joined.
    previous
        The previous ``document.json``, for the plain versions it holds, or ``None``
        with ``overwrite`` or when there is none.
    saved
        The saved ``document.json`` to reuse, or ``None``. When it is set,
        ``chain_answers``, ``chains``, ``containers``, ``decisions``, ``links``,
        ``outline_answers``, ``plain_answers`` and ``plain_batches`` are empty, and
        ``outline`` and ``previous`` are ``None``, since nothing else is planned.
    """

    break_files: list[BreakFile]
    chain_answers: dict[str, ChainAnswerFile]
    chains: list["PlannedChain"]
    containers: list[DocumentContainer]
    decisions: list["PlannedDecision"]
    hashes: dict[int, str]
    inputs: AssemblyInputs
    links: list[BreakLinks]
    outline: "PlannedOutline | None"
    outline_answers: dict[str, OutlineAnswerFile]
    pages: list[PageFile]
    plain_answers: dict[str, PlainAnswerFile]
    plain_batches: list["PlannedBatch"]
    previous: DocumentFile | None
    saved: DocumentFile | None

    @property
    def decisions_to_ask(self) -> list["PlannedDecision"]:
        """The decisions with no saved answer to reuse, in break order."""

        return [planned for planned in self.decisions if planned.saved is None]

    @property
    def outline_to_ask(self) -> "PlannedOutline | None":
        """The outline, when it has no saved answer to reuse."""

        outline = self.outline
        return outline if outline is not None and outline.saved is None else None

    @property
    def to_ask(self) -> list["PlannedChain"]:
        """The chains with no saved answer to reuse, in reading order."""

        return [planned for planned in self.chains if planned.saved is None]


@dataclass(frozen=True)
class AssemblyResult:
    """The document assembly wrote or reused, and how many answers it asked for.

    Attributes
    ----------
    chains_asked
        How many chains the model was asked about.
    decisions_asked
        How many breaks the model was asked to decide.
    document
        The document.
    outline_asked
        Whether the model was asked for the outline.
    plain_asked
        How many texts were sent for their plain versions.
    """

    chains_asked: int
    decisions_asked: int
    document: DocumentFile
    outline_asked: bool
    plain_asked: int


@dataclass(frozen=True)
class PlannedBatch:
    """A batch of texts to send for their plain versions.

    Attributes
    ----------
    batch
        The texts, with their IDs in the batch.
    fingerprint
        The ``sha256:`` fingerprint of ``inputs``.
    inputs
        What the batch's answer depends on.
    """

    batch: PlainBatch
    fingerprint: str
    inputs: PlainInputs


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


@dataclass(frozen=True)
class PlannedDecision:
    """A break whose two judgments differ, with its saved decision when reusable.

    Attributes
    ----------
    break_file
        The break's verdict file, with both judgments.
    fingerprint
        The ``sha256:`` fingerprint of ``inputs``.
    inputs
        What the decision depends on.
    saved
        The saved decision whose fingerprint matches, or ``None`` when the model is
        to be asked.
    """

    break_file: BreakFile
    fingerprint: str
    inputs: DecisionInputs
    saved: DecisionAnswerFile | None

    @property
    def earlier_page_index(self) -> int:
        """The page before the break (0-based)."""

        return self.break_file.earlier_page_index


@dataclass(frozen=True)
class PlannedOutline:
    """The outline's request, with its saved answer when one can be reused.

    Attributes
    ----------
    context
        What the outline's request shows and its answer is checked against, with at
        least one heading unit.
    fingerprint
        The ``sha256:`` fingerprint of ``inputs``.
    inputs
        What the outline depends on.
    saved
        The saved answer file whose fingerprint matches, or ``None`` when the model
        is to be asked.
    """

    context: OutlineContext
    fingerprint: str
    inputs: OutlineInputs
    saved: OutlineAnswerFile | None


async def assemble_document(
    plan: AssemblyPlan,
    *,
    config: Config,
    model: StepModel | None,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> AssemblyResult:
    """Ask for the decisions, chains, outline and plain versions not saved, then write.

    The decisions come first. Once they are made, the chains are found again from
    them, and the chains with no saved answer are asked about. The outline and the
    batches of plain versions are found again from the joined units, and asked for
    together when they have no saved answer. With ``overwrite`` set, ``assembly/``
    is emptied before the first request. A request that fails stops the step before
    ``document.json`` is written, and the answers already saved are kept.

    Parameters
    ----------
    plan
        The plan, from `plan_assembly`. Its saved document, when set, is returned as
        it is.
    config
        The run's settings.
    model
        The step's model and settings, or ``None`` when the plan has nothing to ask.
    on_attached
        Called with how the outline's request carries the PDF, each time the PDF is
        attached.
    pdf
        The PDF, for the page images and the outline's request.

    Returns
    -------
    AssemblyResult
        The document, how many decisions and chains the model was asked about,
        whether it was asked for the outline, and how many texts it was sent for
        their plain versions.

    Raises
    ------
    AssemblyError
        If the model refuses, runs out of output tokens, or never gives a usable
        answer, or the built document does not hold every piece of page content
        once.
    ProviderError
        If a request or the PDF's upload fails after the provider retries.
    """

    if plan.saved is not None:
        return AssemblyResult(
            chains_asked=0,
            decisions_asked=0,
            document=plan.saved,
            outline_asked=False,
            plain_asked=0,
        )
    if config.overwrite and (
        plan.decisions_to_ask
        or plan.to_ask
        or plan.outline_to_ask
        or plan.plain_batches
    ):
        for path in clear_answers(config.output_folder / ASSEMBLY_FOLDER_NAME):
            logger.debug("Removed {path}, for overwrite", path=path)
    plan, decision_answers, chain_answers = await _ask_breaks_and_chains(
        plan, config=config, model=model, pdf_path=pdf.path
    )
    joined = _join_units(
        plan.chains,
        chain_answers=chain_answers,
        containers=plan.containers,
        pages=plan.pages,
    )
    outline = _plan_outline(
        joined.units,
        answers=plan.outline_answers,
        config=config,
        inputs=plan.inputs,
        pages=plan.pages,
    )
    _log_outline(outline)
    batches = _plan_plain(
        joined.units,
        answers=plan.plain_answers,
        config=config,
        pdf_sha256=plan.inputs.pdf_sha256,
    )
    _log_plain(batches, config=config)
    outline_asked = outline is not None and outline.saved is None
    if outline_asked or batches:
        if model is None:
            raise RuntimeError(
                "assembly needs a model to make the outline and plain versions"
            )
        outline, new = await _ask_outline_and_plain(
            batches,
            config=config,
            model=model,
            on_attached=on_attached,
            outline=outline,
            pdf=pdf,
        )
        plan = dataclasses.replace(plan, plain_answers=plan.plain_answers | new)
    document = _build(
        plan,
        config=config,
        decision_answers=decision_answers,
        joined=joined,
        outline=outline,
    )
    write_model_atomic(model=document, path=config.output_folder / DOCUMENT_FILE_NAME)
    logger.info("Assembly: wrote {name}", name=DOCUMENT_FILE_NAME)
    return AssemblyResult(
        chains_asked=len(plan.to_ask),
        decisions_asked=len(plan.decisions_to_ask),
        document=document,
        outline_asked=outline_asked,
        plain_asked=sum(len(planned.batch.texts) for planned in batches),
    )


def chain_request_sizes(plan: AssemblyPlan) -> list[AssemblyRequestSize]:
    """Measure the requests of the chains to ask about, for the cost estimate.

    While a decision is still to be made, the chains are those its break's kept
    verdict gives.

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
                pdf_pages=0,
            )
        )
    return sizes


def chain_request_sizes_before_verdicts(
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
    return _sizes_before_verdicts(fixed, facts=facts)


def decision_request_sizes(plan: AssemblyPlan) -> list[AssemblyRequestSize]:
    """Measure the requests of the decisions to make, for the cost estimate.

    Parameters
    ----------
    plan
        The plan, from `plan_assembly`.

    Returns
    -------
    list[AssemblyRequestSize]
        The request size of each decision with no saved answer, in break order.
    """

    answer_format = len(json.dumps(BreakVerdict.model_json_schema()))
    sizes = []
    for planned in plan.decisions_to_ask:
        index = planned.earlier_page_index
        prompts = decide_break(
            planned.break_file,
            earlier=plan.pages[index],
            instructions=planned.inputs.instructions,
            later=plan.pages[index + 1],
        )
        sizes.append(
            AssemblyRequestSize(
                chars=len(prompts.system_message)
                + len(prompts.earlier_text)
                + len(prompts.later_text)
                + len(prompts.judgments_text)
                + answer_format,
                images=2,
                pdf_pages=0,
            )
        )
    return sizes


def decision_request_sizes_before_verdicts(
    *, config: Config, facts: Facts
) -> list[AssemblyRequestSize]:
    """Size the decision requests that could be made, before the verdicts exist.

    A decision is possible at a break only when page-break verification's verifier
    is on. Each page adds an allowance plus twice its text-layer characters to the
    instructions, the answer format and two judgments.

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
        One request size per break, in break order, or nothing when page-break
        verification's verifier is off.
    """

    if not config.verify_page_breaks:
        return []
    fixed = (
        len(arbiter_instructions(config.advanced.assembly.instructions))
        + len(json.dumps(BreakVerdict.model_json_schema()))
        + 2 * _JUDGMENT_CHARS
    )
    return _sizes_before_verdicts(fixed, facts=facts)


def outline_request_size(plan: AssemblyPlan) -> AssemblyRequestSize | None:
    """Measure the outline's request, for the cost estimate.

    The outline counts when it has no saved answer, and also while a decision or
    chain is still to be asked about, since their answers can change the heading
    and contents-page units.

    Parameters
    ----------
    plan
        The plan, from `plan_assembly`.

    Returns
    -------
    AssemblyRequestSize | None
        The request's size, with every page of the PDF, or ``None`` when no outline
        request is expected.
    """

    planned = plan.outline
    if planned is None or (
        planned.saved is not None and not plan.to_ask and not plan.decisions_to_ask
    ):
        return None
    prompts = outline_request(planned.context, instructions=planned.inputs.instructions)
    return AssemblyRequestSize(
        chars=len(prompts.system_message)
        + len(prompts.text)
        + len(json.dumps(OutlineAnswer.model_json_schema())),
        images=0,
        pdf_pages=len(plan.pages),
    )


def outline_request_size_before_verdicts(
    *, config: Config, facts: Facts
) -> AssemblyRequestSize:
    """Size the outline's request before the page files exist.

    The estimate assumes the document has heading units. Each page adds an allowance
    for its heading and contents-page lines to the instructions, the answer format
    and the survey's profile.

    Parameters
    ----------
    config
        The run's settings.
    facts
        The measured facts, for the page count.

    Returns
    -------
    AssemblyRequestSize
        The request's size, with every page of the PDF.
    """

    count = len(facts.pages)
    return AssemblyRequestSize(
        chars=len(outliner_instructions(config.advanced.assembly.instructions))
        + len(json.dumps(OutlineAnswer.model_json_schema()))
        + count * _OUTLINE_PAGE_CHARS
        + _PROFILE_CHARS,
        images=0,
        pdf_pages=count,
    )


def plain_request_sizes(plan: AssemblyPlan) -> list[AssemblyRequestSize]:
    """Measure the plain-version requests, for the cost estimate.

    While a chain is still to be asked about, the batches are those made from the
    units that count it as split.

    Parameters
    ----------
    plan
        The plan, from `plan_assembly`.

    Returns
    -------
    list[AssemblyRequestSize]
        The request size of each batch, in batch order.
    """

    answer_format = len(json.dumps(PlainAnswer.model_json_schema()))
    sizes = []
    for planned in plan.plain_batches:
        prompts = plain_request(planned.batch, instructions=planned.inputs.instructions)
        sizes.append(
            AssemblyRequestSize(
                chars=len(prompts.system_message) + len(prompts.text) + answer_format,
                images=0,
                pdf_pages=0,
            )
        )
    return sizes


def plain_request_sizes_before_verdicts(
    *, config: Config, facts: Facts
) -> list[AssemblyRequestSize]:
    """Size the plain-version requests before the page files exist.

    Each page adds an allowance plus its text-layer characters to what is sent.
    That is split into requests of about `PLAIN_BATCH_CHARS` characters each, every
    one with the instructions and the answer format.

    Parameters
    ----------
    config
        The run's settings.
    facts
        The measured facts, for each page's text-layer characters.

    Returns
    -------
    list[AssemblyRequestSize]
        One request size per expected batch, or nothing while ``plain_text`` is off
        or the PDF has no pages.
    """

    if not config.plain_text or not facts.pages:
        return []
    sent = sum(_PLAIN_PAGE_CHARS + page.text.chars for page in facts.pages)
    count = math.ceil(sent / PLAIN_BATCH_CHARS)
    fixed = len(simplifier_instructions(config.advanced.assembly.instructions)) + len(
        json.dumps(PlainAnswer.model_json_schema())
    )
    return [
        AssemblyRequestSize(chars=fixed + sent // count, images=0, pdf_pages=0)
        for _ in range(count)
    ]


def plan_assembly(
    *,
    config: Config,
    pages: Sequence[CurrentPage],
    quiet: bool = False,
    survey: PdfSurvey,
) -> AssemblyPlan:
    """Plan assembly: reuse ``document.json``, or find what to ask the model.

    The saved ``document.json`` is reused when it is valid, its fingerprint matches,
    ``overwrite`` is not set, and assembly's verifier is off or reviewed it.
    Otherwise each break whose verifier ran and found differences needs a decision,
    and the chains are found from the effective verdicts. The outline and the
    batches of plain versions are found from the units the saved chain answers
    give. Each decision, chain and outline comes with its saved answer when its
    fingerprint matches and ``overwrite`` is not set, and a text is batched only
    when no saved answer holds its key. A break whose decision is still to be made
    counts with its kept verdict until then.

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
    break_files = [current.break_file for current in breaks]
    hashes = {page.page_index: page.sha256 for page in pages}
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
            break_files=break_files,
            chain_answers={},
            chains=[],
            containers=[],
            decisions=[],
            hashes=hashes,
            inputs=inputs,
            links=[],
            outline=None,
            outline_answers={},
            pages=page_files,
            plain_answers={},
            plain_batches=[],
            previous=None,
            saved=saved,
        )

    answers_folder = folder / ASSEMBLY_FOLDER_NAME
    decisions = _plan_decisions(
        breaks,
        config=config,
        found={}
        if config.overwrite
        else load_answers(
            answers_folder,
            kind=_DECISION_KIND,
            model_type=DecisionAnswerFile,
            quiet=quiet,
            schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
        ),
        hashes=hashes,
        pdf_sha256=inputs.pdf_sha256,
    )
    chain_answers = (
        {}
        if config.overwrite
        else load_answers(
            answers_folder,
            kind=_CHAIN_KIND,
            model_type=ChainAnswerFile,
            quiet=quiet,
            schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
        )
    )
    outline_answers = (
        {}
        if config.overwrite
        else load_answers(
            answers_folder,
            kind=_OUTLINE_KIND,
            model_type=OutlineAnswerFile,
            quiet=quiet,
            schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
        )
    )
    plain_answers = (
        {}
        if config.overwrite or not config.plain_text
        else load_answers(
            answers_folder,
            kind=_PLAIN_KIND,
            model_type=PlainAnswerFile,
            quiet=quiet,
            schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
        )
    )
    undecided = [
        planned.earlier_page_index for planned in decisions if planned.saved is None
    ]
    links, containers, chains = _plan_chains(
        answers=chain_answers,
        break_files=break_files,
        config=config,
        decisions={
            planned.earlier_page_index: planned.saved.answer
            for planned in decisions
            if planned.saved is not None
        },
        hashes=hashes,
        pages=page_files,
        pdf_sha256=inputs.pdf_sha256,
        undecided=undecided,
    )
    joined = _join_units(
        chains,
        chain_answers={
            planned.fingerprint: planned.saved
            for planned in chains
            if planned.saved is not None
        },
        containers=containers,
        pages=page_files,
    )
    plan = AssemblyPlan(
        break_files=break_files,
        chain_answers=chain_answers,
        chains=chains,
        containers=containers,
        decisions=decisions,
        hashes=hashes,
        inputs=inputs,
        links=links,
        outline=_plan_outline(
            joined.units,
            answers=outline_answers,
            config=config,
            inputs=inputs,
            pages=page_files,
        ),
        outline_answers=outline_answers,
        pages=page_files,
        plain_answers=plain_answers,
        plain_batches=_plan_plain(
            joined.units,
            answers=plain_answers,
            config=config,
            pdf_sha256=inputs.pdf_sha256,
        ),
        previous=None if config.overwrite else saved,
        saved=None,
    )
    if not quiet:
        if decisions:
            logger.info(
                "Assembly: {decisions}, {reused} reused, {asked} to make",
                asked=len(undecided),
                decisions=_count(len(decisions), "decision"),
                reused=len(decisions) - len(undecided),
            )
        if undecided:
            logger.info("Assembly: the chains are found once the decisions are made")
        else:
            _log_chains(chains)
    return plan
