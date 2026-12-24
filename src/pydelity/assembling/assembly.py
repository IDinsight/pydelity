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
chains. One request per chain asks the model how the chain's items join. When that
request is too long for the model's context window, the chain is joined in windows of
pages that share a page, one request each, and its answer combines theirs. Each
decision and chain answer is saved in ``assembly/`` as soon as it is accepted. A
saved answer whose fingerprint matches is reused, so a page file or verdict made
again only asks again about the decisions and chains that depend on it. With
``overwrite`` set, saved answers are removed before the first request.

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
its runs, its language and what else the answer depends on, so a batch's other texts
do not matter and a change of style asks again. A plain version keeps the styles the
answer gives its words, and a text the answer leaves unchanged keeps its own. A text
the model misses has no plain version and is listed. While ``plain_text`` is off,
nothing is asked, and each text keeps the plain version the previous
``document.json`` held for the same text, runs and language unless ``overwrite`` is
set.

Each text can keep its previous translation and the translation's plain version
unless ``overwrite`` is set or ``translate_to`` names a different language. When a
target is set, the runner checks the held values against translation's current
answers before writing the document.

While assembly's verifier is on, it reviews each decision, chain answer, outline and
batch of plain versions right after the answer is accepted, and the answer file is
written again with the review. A decision is reviewed before the chains are found
from it. The verifier's correction is used in place of the answer when it passes
every check. Otherwise the answer is used, and the problems the verifier found are
listed. A saved answer that no verifier reviewed keeps its answer and is only
reviewed. A chain joined in windows keeps the original answers for review.
A correction to one window can change the evidence for the next.

Before the file is written, code checks that every piece of page content is in one
place in the document.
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
    _Ancestry,
    _linked_repeats,
    answer_units,
    apply_verdict,
    chain_context,
    check_atoms,
    find_chains,
    in_reading_order,
    item_units,
    level_shifts,
    link_captions,
    map_texts,
    merge_containers,
    outline_context,
    place_markers,
    section_paths,
    unit_texts,
    unresolved_figures,
    window_context,
)
from pydelity.assembling.evidence import _ancestry_issues
from pydelity.assembling.llm import (
    ARBITER,
    JOINER,
    OUTLINER,
    SIMPLIFIER,
    VERIFIER,
    StepModel,
    _chain_size,
    _window_target,
    ask_arbiter,
    ask_joiner,
    ask_outliner,
    ask_simplifier,
    join_in_windows,
    verify_chain,
    verify_decision,
    verify_outline,
    verify_plain,
)
from pydelity.assembling.prompts import (
    PLAIN_BATCH_CHARS,
    PROMPT_VERSION,
    PlainBatch,
    arbiter_instructions,
    decide_break,
    join_chain,
    join_window,
    joiner_instructions,
    outline_request,
    outliner_instructions,
    plain_batches,
    plain_request,
    review_chars,
    review_text,
    simplifier_instructions,
    verifier_instructions,
)
from pydelity.assembling.schemas import (
    AnswerRecord,
    AnswerVerification,
    AssemblyCheckResult,
    AssemblyInputs,
    AssemblyRecord,
    AssemblySettings,
    BreakDecision,
    ChainAnswer,
    ChainAnswerFile,
    ChainInputs,
    ChainPage,
    ChainUnit,
    ChainVerifierVerdict,
    ChainWindow,
    DecisionAnswerFile,
    DecisionInputs,
    DecisionVerifierVerdict,
    DocumentContainer,
    DocumentFile,
    LeftOut,
    Outline,
    OutlineAnswer,
    OutlineAnswerFile,
    OutlineInputs,
    OutlineVerifierVerdict,
    PlainAnswer,
    PlainAnswerFile,
    PlainInputs,
    PlainText,
    PlainVerifierVerdict,
    Text,
    TextOnlyPlainAnswer,
    TranslationRecord,
    Unit,
    UnresolvedFigure,
    VerifierOutcome,
)
from pydelity.assembling.validators import (
    _blank_replacement,
    check_results,
    run_checks,
    run_outline_checks,
    run_plain_checks,
    run_window_checks,
)
from pydelity.config.schemas import Config
from pydelity.costs.budget import AssemblyRequestSize, _Job, estimate_assembly
from pydelity.errors import AssemblyError, ProviderError
from pydelity.extracting.extraction import page_file_path
from pydelity.extracting.rendering import RENDERING_SETTINGS, PdfWorker, UprightImage
from pydelity.extracting.schemas import PageFile
from pydelity.pipeline import current as publication
from pydelity.providers.profiles import PdfTransport
from pydelity.review import (
    AssemblyCheckName,
    CheckFailure,
    ReviewIssue,
    pages_as_text_issue,
)
from pydelity.schema_versions import (
    ASSEMBLY_ANSWER_SCHEMA_VERSION,
    DOCUMENT_SCHEMA_VERSION,
)
from pydelity.styles import StyleRun, runs_from_pieces
from pydelity.surveying.schemas import Facts, ItemRole, PdfSurvey
from pydelity.utils.answers import (
    answer_file_name,
    clear_answers,
    load_answers,
    save_answer,
)
from pydelity.utils.check_retries import mark_kept
from pydelity.utils.coroutines import warn
from pydelity.utils.files import load_model
from pydelity.utils.fingerprints import fingerprint, prompt_hash
from pydelity.utils.pdf import PdfInfo
from pydelity.verifying.schemas import BreakFile, BreakPage, BreakVerdict
from pydelity.verifying.validators import check_issues
from pydelity.verifying.validators import check_results as break_check_results
from pydelity.verifying.validators import run_checks as run_break_checks
from pydelity.verifying.verification import CurrentPage, break_file_path

# Any of assembly's answer files.
type _AnswerFile = (
    ChainAnswerFile | DecisionAnswerFile | OutlineAnswerFile | PlainAnswerFile
)

# The kind of a chain's answer file, the start of its name.
_CHAIN_KIND = "chain"

# The kind of a decision's answer file, the start of its name.
_DECISION_KIND = "decision"

# The kind of the outline's answer file, the start of its name.
_OUTLINE_KIND = "outline"

# What the outline request's text holds per page, in characters, besides the survey's
# profile, for the estimate before the page files exist: a few heading and
# contents-page lines.
_OUTLINE_PAGE_CHARS = 500

# What the text sent about one page of a chain holds, in characters, besides twice
# the page's text-layer characters, for the estimate before the page files exist. It
# is the allowance page-break verification's estimate uses for a page.
# Allow for a short sequence of crossing fragments in the page evidence.
_PAGE_ALLOWANCE_CHARS = 6_400

# The kind of a batch of plain versions' answer file, the start of its name.
_PLAIN_KIND = "plain"

# What one page adds to the plain-version requests, in characters, besides its
# text-layer characters, for the estimate before the page files exist: the ID,
# language and JSON of each of its texts, and the styled stretches of those printed
# with styles, which add a few hundred to a few thousand characters on a typical page.
_PLAIN_PAGE_CHARS = 6_000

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
        Whether the answer gives a usable version, including a null copy.
        Missing or rejected versions stay absent while the answer file is kept.
    plain
        The plain version, or ``None`` when it is the text itself or not given.
    plain_styles
        The plain version's runs, none when the plain version is null or its pieces
        do not join to it.
    """

    fingerprint: str
    given: bool
    plain: str | None
    plain_styles: list[StyleRun]


@dataclass(frozen=True)
class _Joined:
    """Every unit, built from the page files and the chains' answers.

    Attributes
    ----------
    issues
        Each chain's ``chain_split`` issue when it stays split, then its verifier
        issues, in chain order. Then issues for repeats needed by surviving links.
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
    *,
    messages: object = None,
) -> str:
    """Return the fingerprint of what an answer file depends on.

    Parameters
    ----------
    inputs
        The answer's inputs.
    messages
        Prepared prompt content when the answer depends on a conversation.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the inputs and the answer file's schema
        version.
    """

    return publication.request(
        inputs=inputs.model_dump(mode="json")
        | {"schema_version": ASSEMBLY_ANSWER_SCHEMA_VERSION},
        prompt=_answer_prompt(inputs, messages=messages),
    )


def _answer_prompt(
    inputs: ChainInputs | DecisionInputs | OutlineInputs | PlainInputs,
    *,
    messages: object,
) -> str:
    """Include the actual joined pages, verdicts, outline or batch text."""

    if isinstance(inputs, PlainInputs):
        return prompt_hash(_batch_rules(inputs), inputs.texts)
    if isinstance(inputs, OutlineInputs):
        return prompt_hash(
            outliner_instructions(
                inputs.instructions, as_text=inputs.pdf_sha256 is None
            ),
            inputs.text,
        )
    return prompt_hash(messages)


def _apply_plain(
    units: Sequence[Unit], *, config: Config, plan: "AssemblyPlan"
) -> tuple[list[Unit], list[AnswerRecord], list[ReviewIssue]]:
    """Give every text its plain version.

    While ``plain_text`` is on, each text gets the plain version its key finds in
    the plan's answer files, and the check runs again on each answer used, the
    verifier's correction when it is used. While it is off, each text keeps the
    plain version and its runs that the previous ``document.json`` held for the same
    text, runs and language, without the runs while ``styles`` is off.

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
        order of its first text, and each answer's check failures about the
        document's texts and its verifier issues.
    """

    found = _plain_index(plan.plain_answers)
    holders: dict[str, Unit] = {}
    if config.plain_text:
        base = _plain_base(config, pdf_sha256=plan.inputs.pdf_sha256)
        changed = [
            _plain_unit(unit, base=base, found=found, holders=holders) for unit in units
        ]
    else:
        held = _held_plain(plan, found=found)
        changed = [
            _keep_plain(unit, held=held, holders=holders, styles=config.styles)
            for unit in units
        ]
    records: list[AnswerRecord] = []
    issues: list[ReviewIssue] = []
    for name in dict.fromkeys(
        found[key].fingerprint for key in holders if key in found
    ):
        answer_file = plan.plain_answers[name]
        used = {
            sent.key: holders[sent.key]
            for sent in answer_file.inputs.texts
            if sent.key in holders and found[sent.key].fingerprint == name
        }
        file = _answer_file(fingerprint=name, kind=_PLAIN_KIND)
        checks = check_results(
            mark_kept(
                failures=run_plain_checks(
                    answer=answer_file.kept, texts=answer_file.inputs.texts
                ),
                review=answer_file.verification,
                saved=answer_file.checks,
            ),
            attempts=answer_file.attempts,
        )
        record = AnswerRecord(
            checks=checks,
            file=file,
            kind=_PLAIN_KIND,
            page_index=None,
            target=None,
            verification=_outcome(answer_file.verification),
        )._without_texts(
            {sent.id for sent in answer_file.inputs.texts if sent.key not in used}
        )
        records.append(record)
        issues += _plain_issues(answer_file, checks=checks, file=file, holders=used)
        issues += _verifier_issues(
            record,
            places={
                sent.id: (holder.pieces[0].item, holder.pages[0])
                for sent in answer_file.inputs.texts
                if (holder := used.get(sent.key)) is not None
            },
        )
    return changed, records, issues


async def _ask_breaks_and_chains(
    plan: "AssemblyPlan",
    *,
    config: Config,
    model: StepModel | None,
    pdf_path: Path,
) -> tuple["AssemblyPlan", dict[str, DecisionAnswerFile], dict[str, ChainAnswerFile]]:
    """Make the decisions, find the chains again from them, and join the chains.

    Only the decisions and chains with no saved answer are asked about, and those
    the verifier is still to review are reviewed, at most ``concurrent_requests`` at
    once.

    Parameters
    ----------
    plan
        The plan, from `plan_assembly`, with no saved document to reuse.
    config
        The run's settings.
    model
        The step's model and settings, or ``None`` when every decision and chain
        answer is reused as it is.
    pdf_path
        The PDF, for the page images.

    Returns
    -------
    tuple[AssemblyPlan, dict[str, DecisionAnswerFile], dict[str, ChainAnswerFile]]
        The plan with the chains the decisions give, whose chains to send are the
        ones asked about or reviewed, then each decision's and each chain's answer
        file by fingerprint.
    """

    for planned in plan.decisions:
        _log_decision(planned, reused=planned.saved is not None)
    decision_answers = {
        planned.fingerprint: planned.saved
        for planned in plan.decisions
        if planned.saved is not None
    }
    new: dict[str, ChainAnswerFile] = {}
    if plan.decisions_to_send or plan.chains_to_send:
        if model is None:
            raise RuntimeError(
                "assembly needs a model to decide breaks and join chains"
            )
        folder = config.output_folder / ASSEMBLY_FOLDER_NAME
        limit = asyncio.Semaphore(model.concurrent_requests)
        async with PdfWorker(digest=plan.inputs.pdf_sha256, path=pdf_path) as worker:
            if plan.decisions_to_send:
                decision_answers |= await _decide_concurrently(
                    plan.decisions_to_send,
                    folder=folder,
                    limit=limit,
                    model=model,
                    pages=plan.pages,
                    verify=plan.verify,
                    worker=worker,
                )
                plan = _with_decisions(
                    plan, config=config, decision_answers=decision_answers
                )
                if plan.chains_to_send:
                    # Keep the outline and plain text in the forecast while
                    # only the joins are ready to send.
                    plan = plan._with_text_requests(config=config)
                    remaining = dataclasses.replace(plan, decisions=[])
                    await model.model._plan(
                        chains=_chain_pages(remaining),
                        estimate=estimate_assembly(
                            chains=chain_request_sizes(remaining),
                            config=config,
                            outline=outline_request_size(remaining),
                            plain=plain_request_sizes(remaining),
                        ),
                        jobs=_assembly_jobs(remaining),
                        reason="Assembly after resolving the break disagreements",
                    )
            for planned in plan.chains:
                _log_chain(planned.context.chain, reused=planned.saved is not None)
            new = await _join_concurrently(
                plan.chains_to_send,
                folder=folder,
                limit=limit,
                model=model,
                verify=plan.verify,
                worker=worker,
            )
    else:
        for planned in plan.chains:
            _log_chain(planned.context.chain, reused=True)
    # A reviewed answer in new takes the place of the saved one without its review.
    chain_answers = {
        planned.fingerprint: planned.saved
        for planned in plan.chains
        if planned.saved is not None
    } | new
    return plan, decision_answers, chain_answers


async def _ask_outline(
    planned: "PlannedOutline",
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> "PlannedOutline":
    """Ask the model for the outline and have it reviewed, saving its answer file.

    The outline is asked for when it has no saved answer. An answer from the text
    form of the request is saved with the text form's inputs. While assembly's
    verifier is on, the verifier reviews it when it has no review, and the answer
    file is written again.

    Parameters
    ----------
    planned
        The outline, with no saved answer or one to review.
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
        The outline, with the new or reviewed answer file as ``saved``.
    """

    folder = config.output_folder / ASSEMBLY_FOLDER_NAME
    answer_file = planned.saved
    if answer_file is None:
        result = await ask_outliner(
            planned.context,
            config=config,
            model=model,
            on_attached=on_attached,
            pdf=pdf,
        )
        attempts = result.attempts
        inputs = planned.text_inputs if result.as_text else planned.inputs
        answer_file = OutlineAnswerFile(
            answer=result.answer,
            answered_at=datetime.now(UTC),
            attempts=attempts,
            checks=check_results(result.failures, attempts=attempts),
            fingerprint=_answer_fingerprint(inputs),
            inputs=inputs,
            kind=_OUTLINE_KIND,
            pydelity_version=version("pydelity"),
            schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
            verification=None,
        )
        _write_answer(answer_file, folder=folder)
    if config.verify_assembly and answer_file.verification is None:
        verification = await verify_outline(
            planned.context,
            answer=answer_file.answer,
            config=config,
            model=model,
            on_attached=on_attached,
            pdf=pdf,
        )
        answer_file = answer_file.model_copy(update={"verification": verification})
        _write_answer(answer_file, folder=folder)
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
    stops keeps the answers it has. While assembly's verifier is on, each answer is
    reviewed in the same turn, and its file is written again with the review.

    Parameters
    ----------
    batches
        The batches of plain versions to ask for, or whose saved answer is to be
        reviewed.
    config
        The run's settings.
    model
        The step's model and settings.
    on_attached
        Called with how the outline's request carries the PDF, each time the PDF is
        attached.
    outline
        The outline, or ``None`` when the document has no heading units. It is asked
        for only when it has no saved answer, and reviewed only when it has no
        review while assembly's verifier is on.
    pdf
        The PDF.

    Returns
    -------
    tuple[PlannedOutline | None, dict[str, PlainAnswerFile]]
        The outline, with its answer as ``saved``, then each batch's new or
        reviewed answer file by the batch's fingerprint.
    """

    folder = config.output_folder / ASSEMBLY_FOLDER_NAME
    found: dict[str, PlainAnswerFile] = {}
    limit = asyncio.Semaphore(model.concurrent_requests)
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
            answer_file = planned.saved
            if answer_file is None:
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
                    verification=None,
                )
                _write_answer(answer_file, folder=folder)
            if config.verify_assembly and answer_file.verification is None:
                verification = await verify_plain(
                    planned.batch, answer=answer_file.answer, model=model
                )
                answer_file = answer_file.model_copy(
                    update={"verification": verification}
                )
                _write_answer(answer_file, folder=folder)
        found[planned.fingerprint] = answer_file

    jobs = [simplify(planned) for planned in batches]
    if outline is not None and _to_send(outline.saved, verify=config.verify_assembly):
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
        styles=config.styles,
    )


def _assembly_jobs(plan: "AssemblyPlan") -> list[_Job]:
    """Select the jobs ready before the next dependent planning decision."""

    if plan.decisions_to_send:
        return [
            job
            for item in plan.decisions_to_send
            for job in _Job(agent=ARBITER, page_index=item.earlier_page_index)._pending(
                answered=item.saved is not None, verify=plan.verify
            )
        ]
    if plan.chains_to_send:
        jobs = []
        for item in plan.chains_to_send:
            chain = item.context.chain
            if item.saved and item.saved.windows:
                jobs.extend(
                    _Job(
                        agent=VERIFIER,
                        page_index=cut.first_page_index,
                        target=_window_target(
                            chain.unit_id,
                            first=cut.first_page_index,
                            last=cut.last_page_index,
                        ),
                    )
                    for cut in item.saved.windows
                )
            else:
                jobs.extend(
                    _Job(
                        agent=JOINER, page_index=chain.pages[0], target=chain.unit_id
                    )._pending(answered=item.saved is not None, verify=plan.verify)
                )
        return jobs
    jobs = []
    if outline := plan.outline_to_send:
        jobs.extend(
            _Job(agent=OUTLINER)._pending(
                answered=outline.saved is not None, verify=plan.verify
            )
        )
    return jobs + _plain_jobs(plan.plain_batches, verify=plan.verify)


def _batch_rules(inputs: PlainInputs) -> str:
    """Identify the plain text instructions used for this batch."""

    return simplifier_instructions(
        inputs.instructions, styles=inputs.styles, subject="assembly"
    )


def _build(  # noqa: PLR0913 - document inputs and logging
    plan: "AssemblyPlan",
    *,
    config: Config,
    decision_answers: Mapping[str, DecisionAnswerFile],
    joined: _Joined,
    outline: "PlannedOutline | None",
    quiet: bool = False,
) -> DocumentFile:
    """Build the document from the units, the decisions, the outline and plain versions.

    The checks run again on each decision, on the outline and on each batch of plain
    versions, the verifier's correction when it is used, and their failures are
    listed, with the headings the outline leaves out and the contents entries and
    bookmarks it matches to no heading. The problems the verifier found are listed
    when its correction is not used. Every unit gets its section path, and every
    text gets its plain version and any translation it can keep.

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
    quiet
        Skip the summary for an in-memory estimate.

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
        earlier, later = pages[index], pages[index + 1]
        answer_file = decision_answers[planned.fingerprint]
        decision = _decision(
            answer_file,
            earlier=earlier,
            file=_answer_file(fingerprint=planned.fingerprint, kind=_DECISION_KIND),
            later=later,
        )
        decisions.append(decision)
        record = AnswerRecord(
            checks=decision.checks,
            file=decision.file,
            kind=_DECISION_KIND,
            page_index=index,
            target=None,
            verification=_outcome(answer_file.verification),
        )
        records.append(record)
        decision_issues[index] = _decision_issues(
            decision, earlier=earlier, later=later
        ) + _verifier_issues(record, places=_item_places([earlier, later]))

    # Each break's issues in break order: its decision's check failures and verifier
    # issues, then the values of its effective verdict that assembly skips. The
    # chains', the outline's and the plain versions' issues follow.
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
        kept = answer_file.kept
        file = _answer_file(fingerprint=answer_file.fingerprint, kind=_OUTLINE_KIND)
        checks = check_results(
            mark_kept(
                failures=run_outline_checks(answer=kept, context=outline.context),
                review=answer_file.verification,
                saved=answer_file.checks,
            ),
            attempts=answer_file.attempts,
        )
        record = AnswerRecord(
            checks=checks,
            file=file,
            kind=_OUTLINE_KIND,
            page_index=None,
            target=None,
            verification=_outcome(answer_file.verification),
        )
        records.append(record)
        issues += _outline_issues(
            kept, checks=checks, context=outline.context, file=file
        )
        issues += _verifier_issues(
            record,
            places={
                unit.id: (unit.pieces[0].item, unit.pages[0])
                for unit in outline.context.headings
            },
        )
        issues += _pages_as_text_issues(answer_file, page_count=len(pages))
        found = Outline.model_validate(kept.model_dump())

    units, plain_records, plain_issues = _apply_plain(
        section_paths(joined.units, outline=found), config=config, plan=plan
    )
    units, translation = _hold_translations(
        units, config=config, previous=plan.previous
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
    unresolved = unresolved_figures(left_out=left_out, pages=pages, units=units)
    issues.extend(_figure_issue(link) for link in unresolved)
    issues.extend(
        _ancestry_issues(containers=plan.containers, styles=config.styles, units=units)
    )

    if not quiet:
        split = sum(issue.check == "chain_split" for issue in issues)
        skipped = sum(issue.check == "verdict_not_applied" for issue in issues)
        logger.info(
            "Assembly: {units} in the reading flow, {furniture} outside it, "
            "{decisions}, {chains} ({split} split), {headings} in the outline, "
            "{plain} with a plain version, {left} left out as repeats, "
            "{skipped} not applied",
            chains=_count(len(plan.chains), "chain"),
            decisions=_count(len(decisions), "decision"),
            furniture=_count(len(furniture), "page-furniture unit"),
            headings=_count(len(found.nodes), "heading"),
            left=_count(len(left_out), "piece"),
            plain=_count(
                sum(
                    text.plain is not None
                    for unit in units
                    for text in unit_texts(unit)
                ),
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
            verified=config.verify_assembly
            and all(record.verification is not None for record in records),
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
        translation=translation,
        units=flow,
        unresolved_figures=unresolved,
    )


def _chain_pages(plan: "AssemblyPlan") -> dict[str, tuple[int, ...]]:
    """Bind each possible chain split to its original unit and page indexes."""

    return {
        item.context.chain.unit_id: tuple(item.context.chain.pages)
        for item in plan.chains_to_send
    }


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


def _checked_chain(
    file: ChainAnswerFile, *, context: ChainContext
) -> tuple[ChainAnswerFile, list[AssemblyCheckResult]]:
    """Check the kept join and restore the proposal if its correction now fails."""

    if file.windows:
        file = _checked_windows(context=context, file=file)
    failures = run_checks(answer=file.kept, context=context)
    review = file.verification
    if review is not None and review.correction_applied and any(failures.values()):
        rejected = _rejected_review(failures=failures, review=review)
        file = file.model_copy(update={"verification": rejected})
        failures = run_checks(answer=file.kept, context=context)
    checks = check_results(
        attempts=file.attempts,
        failures=mark_kept(
            failures=failures, review=file.verification, saved=file.checks
        ),
    )
    return file, checks


def _checked_plain(file: PlainAnswerFile) -> PlainAnswerFile:
    """Recheck a saved correction before indexing either kind of plain version."""

    review = file.verification
    if review is None or not review.correction_applied:
        return file
    failures = run_plain_checks(
        answer=file.kept, original=file.answer, texts=file.inputs.texts
    )
    if not any(failures.values()):
        return file
    rejected = _rejected_review(failures=failures, review=review)
    return file.model_copy(update={"verification": rejected})


def _checked_windows(
    file: ChainAnswerFile, *, context: ChainContext
) -> ChainAnswerFile:
    """Check the retained sources before using a window that saw them."""

    changed = False
    units: list[ChainUnit] = []
    windows = []
    for saved in file.windows:
        window = window_context(
            context=context,
            first_page_index=saved.first_page_index,
            last_page_index=saved.last_page_index,
            so_far=units,
        )
        if changed:
            prompts = join_window(instructions=file.inputs.instructions, window=window)
            if saved.fingerprint != prompt_hash(prompts, window.earlier):
                # The incomplete chain will fail coverage and stay split.
                break
        kept = saved.answer
        review = saved.verification
        if (
            review is not None
            and review.correction_applied
            and review.verdict.corrected is not None
        ):
            corrected = review.verdict.corrected
            failures = run_window_checks(answer=corrected, window=window)
            if any(failures.values()):
                review = _rejected_review(failures=failures, review=review)
                changed = True
            else:
                kept = corrected
        windows.append(saved.model_copy(update={"verification": review}))
        if not kept.joined:
            return file.model_copy(update={"answer": kept, "windows": windows})
        units = [*window.earlier, *kept.units]
        # A later window can replace an invalid unit or drop a picture link.
        # Stop at the same failed check as a fresh join.
        if (
            kept is saved.answer
            and saved is not file.windows[-1]
            and any(run_window_checks(answer=kept, window=window).values())
        ):
            changed = True
            break
    if not changed:
        return file
    answer = file.answer.model_copy(update={"units": units})
    return file.model_copy(update={"answer": answer, "windows": windows})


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
    verify: bool,
    worker: PdfWorker,
) -> dict[str, DecisionAnswerFile]:
    """Ask the model to decide breaks, at most ``concurrent_requests`` at once.

    Each answer file is written as soon as its decision is accepted, so a run that
    stops keeps the decisions it has. With ``verify``, each decision is reviewed in
    the same turn, and its file is written again with the review.

    Parameters
    ----------
    decisions
        The breaks to decide, or whose saved decision is to be reviewed.
    folder
        Assembly's folder in the output folder.
    limit
        The step's limit on requests running at once.
    model
        The step's model and settings.
    pages
        Every page's page file, in page order.
    verify
        Whether assembly's verifier is on.
    worker
        The step's renderer of page images.

    Returns
    -------
    dict[str, DecisionAnswerFile]
        Each new or reviewed decision's answer file, by the decision's fingerprint.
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
            answer_file = planned.saved
            if answer_file is None:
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
                    verification=None,
                )
                _write_answer(answer_file, folder=folder)
            if verify and answer_file.verification is None:
                verification = await verify_decision(
                    planned.break_file,
                    answer=answer_file.answer,
                    earlier=earlier,
                    images=images,
                    later=later,
                    model=model,
                )
                answer_file = answer_file.model_copy(
                    update={"verification": verification}
                )
                _write_answer(answer_file, folder=folder)
        found[planned.fingerprint] = answer_file

    await _run_all([decide(planned) for planned in decisions])
    return found


def _decision(
    answer_file: DecisionAnswerFile, *, earlier: PageFile, file: str, later: PageFile
) -> BreakDecision:
    """Record a decision for ``document.json``, with the checks run on it again.

    The decision is the verifier's correction when it is used.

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

    kept = answer_file.kept
    return BreakDecision(
        checks=break_check_results(
            mark_kept(
                failures=run_break_checks(earlier=earlier, later=later, verdict=kept),
                review=answer_file.verification,
                saved=answer_file.checks,
            ),
            attempts=answer_file.attempts,
        ),
        earlier_page_index=earlier.page_index,
        file=file,
        verdict=kept,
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

    return publication.request(
        inputs=inputs.model_dump(mode="json")
        | {"schema_version": DOCUMENT_SCHEMA_VERSION},
        prompt=_document_rules(inputs),
    )


def _document_rules(inputs: AssemblyInputs) -> str:
    """Check the prompt rules before reusing the assembled document."""

    return prompt_hash(
        arbiter_instructions(inputs.instructions),
        joiner_instructions(inputs.instructions),
        outliner_instructions(inputs.instructions),
        outliner_instructions(inputs.instructions, as_text=True),
        simplifier_instructions(
            inputs.instructions, styles=inputs.styles, subject="assembly"
        )
        if inputs.plain_text
        else None,
        verifier_instructions("", instructions=inputs.instructions, subject="assembly"),
    )


def _figure_issue(link: UnresolvedFigure) -> ReviewIssue:
    """Show the original placement when a repeat has no proven target cell."""

    source = link.source
    return ReviewIssue(
        check="coverage",
        details=link.model_dump(),
        item_id=source.item,
        left_because=None,
        message=_on_page(
            message=(
                f"coverage: picture {link.figure} belonged to {source.item}, "
                f"row {source.row}, cell {source.cell}. No assembled cell "
                "could be identified for this link."
            ),
            page_index=source.page_index,
        ),
        page_index=source.page_index,
        step="assembly",
    )


def _held_key(text: Text) -> str:
    """Match held plain versions and translations to their sources.

    Parameters
    ----------
    text
        The text.

    Returns
    -------
    str
        A fingerprint of the text, its runs and its language evidence.
    """

    return prompt_hash(text.text, text.styles, text._language_key)


def _held_plain(
    plan: "AssemblyPlan", *, found: Mapping[str, _FoundPlain]
) -> dict[str, tuple[str, Text]]:
    """Match held wording to the actual answer used for the same source.

    The new assembly instructions can differ from the ones that produced the
    plain text. Use the saved batch inputs when looking up its language key.
    """

    previous = plan.previous
    if previous is None:
        return {}
    inputs = {
        sent.text: file.inputs
        for file in plan.plain_answers.values()
        for sent in file.inputs.texts
    }
    held: dict[str, tuple[str, Text]] = {}
    for unit in [*previous.units, *previous.furniture]:
        for text in unit_texts(unit):
            if text.plain is None or text.text not in inputs:
                continue
            key = _plain_key(base=inputs[text.text], text=text)
            answer = found.get(key)
            if answer is None or not answer.given:
                continue
            value = text.text if answer.plain is None else answer.plain
            runs = text.styles if answer.plain is None else answer.plain_styles
            if value == text.plain and (
                not text.plain_styles or runs == text.plain_styles
            ):
                held.setdefault(_held_key(text), (key, text))
    return held


def _held_translation(*, styles: bool, text: Text) -> dict[str, object] | None:
    """Keep usable variants from a document that may predate the blank checks."""

    if text.translation is None or _blank_replacement(
        plain=False, source=text.text, value=text.translation
    ):
        return None
    plain = text.translation_plain
    if _blank_replacement(plain=True, source=text.translation, value=plain):
        plain = None
    return {
        "translation": text.translation,
        "translation_plain": plain,
        "translation_plain_styles": text.translation_plain_styles
        if styles and plain is not None
        else [],
        "translation_styles": text.translation_styles if styles else [],
    }


def _hold_translations(
    units: Sequence[Unit], *, config: Config, previous: DocumentFile | None
) -> tuple[list[Unit], TranslationRecord | None]:
    """Give each text the translation the previous ``document.json`` held for it.

    A text gets the translation and the translation's plain version, with their
    runs while ``styles`` is on, held for the same text, runs and language.

    Parameters
    ----------
    units
        Every unit, in reading order.
    config
        Keep translations when translation is off or the target is unchanged.
        Keep their runs only when ``styles`` is on.
    previous
        The previous document, or ``None`` with ``overwrite`` or when there is none.

    Returns
    -------
    tuple[list[Unit], TranslationRecord | None]
        The units and the source record for matching translations. Publication
        checks which answers still apply before making the document available.
    """

    record = None if previous is None else previous.translation
    if previous is None or record is None:
        return list(units), None
    if config.translate_to is not None and config.translate_to != record.language:
        return list(units), None

    held: dict[str, dict[str, object]] = {}
    for unit in [*previous.units, *previous.furniture]:
        for text in unit_texts(unit):
            found = _held_translation(styles=config.styles, text=text)
            if found is not None:
                held.setdefault(_held_key(text), found)
    kept = 0

    def keep(text: Text) -> Text:
        """Give one text its held translation, if there is one."""

        nonlocal kept
        found = held.get(_held_key(text))
        if found is None:
            return text
        kept += 1
        return text.model_copy(update=found)

    changed = [map_texts(unit, keep) for unit in units]
    if not kept:
        return changed, None
    return changed, record.model_copy(update={"fingerprint": None})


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


def _item_places(pages: Sequence[PageFile]) -> dict[str, tuple[str, int]]:
    """Find the page of each item on some pages, for the verifier's issues.

    Parameters
    ----------
    pages
        The pages.

    Returns
    -------
    dict[str, tuple[str, int]]
        Each item's ID and page index, by its ID.
    """

    return {
        item.id: (item.id, page.page_index) for page in pages for item in page.items
    }


def _join_units(
    chains: Sequence["PlannedChain"],
    *,
    chain_answers: Mapping[str, ChainAnswerFile],
    containers: Sequence[DocumentContainer],
    links: Sequence[BreakLinks],
    pages: Sequence[PageFile],
) -> _Joined:
    """Build every unit from the page files and the chains' answers.

    The checks run again on each chain's answer, the verifier's correction when it
    is used. A chain whose answer joins it and passes every check becomes the
    answer's units, and the content its verdicts leave out is listed apart. Any
    other chain stays split, with a ``chain_split`` issue. A chain with no answer
    yet, which happens only while planning, stays split with no issue. An item
    outside a joined chain gets its own unit. So does a whole-item repeat
    that a surviving caption or cell still needs. List the verifier's problems
    with an answer or a window when its correction is not used.

    Parameters
    ----------
    chains
        The chains, in reading order of their first item.
    chain_answers
        The chains' answer files, by fingerprint.
    containers
        The document containers.
    links
        Each break's values that apply, in break order, for the caption links.
    pages
        Every page's page file, in page order.

    Returns
    -------
    _Joined
        The units in reading order, with the chain answers used and what they found.
    """

    ancestry = _Ancestry(containers)
    issues: list[ReviewIssue] = []
    joined: set[str] = set()
    left_out: list[LeftOut] = []
    records: list[AnswerRecord] = []
    units: list[Unit] = []
    for planned in chains:
        answer_file = chain_answers.get(planned.fingerprint)
        if answer_file is None:
            continue
        answer_file, checks = _checked_chain(context=planned.context, file=answer_file)
        kept = answer_file.kept
        file = _answer_file(fingerprint=planned.fingerprint, kind=_CHAIN_KIND)
        chain = planned.context.chain
        record = AnswerRecord(
            checks=checks,
            file=file,
            kind=_CHAIN_KIND,
            page_index=chain.pages[0],
            target=chain.unit_id,
            verification=_outcome(answer_file.verification),
        )
        records.append(record)
        if kept.joined and all(check.passed for check in checks):
            units += answer_units(kept, containers=ancestry, context=planned.context)
            joined.update(chain.items)
            left_out += planned.context.left_out
        else:
            issues.append(_split_issue(chain, answer=kept, checks=checks, file=file))
        places = _item_places(planned.context.pages)
        issues += _verifier_issues(record, places=places)
        for window in answer_file.windows:
            reviewed = record.model_copy(
                update={
                    "page_index": window.first_page_index,
                    "verification": _outcome(window.verification),
                }
            )
            issues += _verifier_issues(reviewed, places=places)

    # A caption or illustrated cell can refer to an item another chain
    # omitted. Keep that item whole before linking captions and planning
    # the outline. Each source must still appear exactly once.
    needed = _linked_repeats(left_out=left_out, links=links, pages=pages, units=units)
    if needed:
        issues.extend(
            _repeat_issue(record=record, source=needed[record.item])
            for record in left_out
            if record.item in needed
        )
        joined.difference_update(needed)
        left_out = [record for record in left_out if record.item not in needed]
    units += [
        unit
        for unit in item_units(containers=ancestry, pages=pages)
        if unit.pieces[0].item not in joined
    ]
    return _Joined(
        issues=issues,
        left_out=left_out,
        records=records,
        units=link_captions(
            in_reading_order(units, pages=pages), links=links, pages=pages
        ),
    )


async def _join_chain(
    planned: "PlannedChain",
    *,
    folder: Path,
    images: list[UprightImage],
    model: StepModel,
    verify: bool,
) -> ChainAnswerFile:
    """Ask the model how a chain's items join, and write its answer file.

    When the request with every page is too long for the model, the chain is joined
    in windows of pages, each reviewed as it is joined when ``verify`` is set.

    Parameters
    ----------
    planned
        The chain.
    folder
        Assembly's folder in the output folder.
    images
        The upright image of each of the chain's pages, in page order.
    model
        The step's model and settings.
    verify
        Whether assembly's verifier is on.

    Returns
    -------
    ChainAnswerFile
        The answer file, as written, with no review of the whole answer.

    Raises
    ------
    AssemblyError
        If the joiner or the verifier gives no usable answer.
    ProviderError
        If a request fails for another reason than its length, or a window of two
        pages or a verifier's request about a window is too long.
    """

    windows: list[ChainWindow] = []
    error = None
    result = None
    if planned.saved is None:
        try:
            result = await ask_joiner(planned.context, images=images, model=model)
        except ProviderError as failure:
            error = failure
    if result is None:
        joined = await join_in_windows(
            planned.context,
            error=error,
            images=images,
            model=model,
            saved=[] if planned.saved is None else planned.saved.windows,
            verify=verify,
        )
        answer, attempts, windows = joined.answer, joined.attempts, joined.windows
        # Only the final window can have checked the complete join.
        last = windows[-1]
        failures = mark_kept(
            failures=run_checks(answer=answer, context=planned.context),
            saved=last.checks
            if last.last_page_index == planned.context.chain.pages[-1]
            else (),
        )
    else:
        answer, attempts, failures = result.answer, result.attempts, result.failures
    answer_file = ChainAnswerFile(
        answer=answer,
        answered_at=datetime.now(UTC),
        attempts=attempts,
        checks=check_results(failures, attempts=attempts),
        fingerprint=planned.fingerprint,
        inputs=planned.inputs,
        kind=_CHAIN_KIND,
        pydelity_version=version("pydelity"),
        schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
        verification=None,
        windows=windows,
    )
    _write_answer(answer_file, folder=folder)
    return answer_file


async def _join_concurrently(  # noqa: PLR0913 - the step's shared parts
    chains: Sequence["PlannedChain"],
    *,
    folder: Path,
    limit: asyncio.Semaphore,
    model: StepModel,
    verify: bool,
    worker: PdfWorker,
) -> dict[str, ChainAnswerFile]:
    """Ask the model about chains, at most ``concurrent_requests`` at once.

    Each answer file is written as soon as its answer is accepted, so a run that
    stops keeps the answers it has. With ``verify``, each answer is reviewed in the
    same turn, and its file is written again with the review. A chain joined in
    windows has each window reviewed as it is joined.

    Parameters
    ----------
    chains
        The chains to ask about, or whose saved answer is to be reviewed.
    folder
        Assembly's folder in the output folder.
    limit
        The step's limit on requests running at once.
    model
        The step's model and settings.
    verify
        Whether assembly's verifier is on.
    worker
        The step's renderer of page images.

    Returns
    -------
    dict[str, ChainAnswerFile]
        Each new or reviewed chain's answer file, by the chain's fingerprint.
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
            answer_file = planned.saved
            if answer_file is None or answer_file.windows:
                answer_file = await _join_chain(
                    planned, folder=folder, images=images, model=model, verify=verify
                )
            if verify and not _reviewed(answer_file):
                verification = await verify_chain(
                    planned.context,
                    answer=answer_file.answer,
                    images=images,
                    model=model,
                )
                answer_file = answer_file.model_copy(
                    update={"verification": verification}
                )
                _write_answer(answer_file, folder=folder)
        found[planned.fingerprint] = answer_file

    await _run_all([join(planned) for planned in chains])
    return found


def _keep_plain(
    unit: Unit,
    *,
    held: Mapping[str, tuple[str, Text]],
    holders: dict[str, Unit],
    styles: bool,
) -> Unit:
    """Register the new location of each retained plain version."""

    def keep(text: Text) -> Text:
        """Copy the version only when its source still matches."""

        match = held.get(_held_key(text))
        if match is None:
            return text
        key, old = match
        holders.setdefault(key, unit)
        return text.model_copy(
            update={
                "plain": old.plain,
                "plain_styles": old.plain_styles if styles else [],
            }
        )

    return map_texts(unit, keep)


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
        "Assembly: chain across {pages} with {items} items, {outcome}",
        items=len(chain.items),
        outcome="answer reused" if reused else "asking the model",
        pages=pages,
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


def _outcome[
    VerdictT: ChainVerifierVerdict
    | DecisionVerifierVerdict
    | OutlineVerifierVerdict
    | PlainVerifierVerdict
](verification: AnswerVerification[VerdictT] | None) -> VerifierOutcome | None:
    """Summarize the verifier's review of an answer for ``document.json``.

    Parameters
    ----------
    verification
        The review in the answer file, or ``None`` when no verifier reviewed it.

    Returns
    -------
    VerifierOutcome | None
        Whether the verifier passed the answer, its problems, and whether its
        correction is used, or ``None`` with no review.
    """

    if verification is None:
        return None
    verdict = verification.verdict
    return VerifierOutcome(
        attempts=verification.attempts,
        correction_applied=verification.correction_applied,
        correction_failures=verification.correction_failures,
        passed=verdict.passed,
        problems=verdict.problems,
    )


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
                    left_because=failure.left_because,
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
                left_because=None,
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
                left_because=None,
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


def _pages_as_text_issues(
    answer_file: OutlineAnswerFile, *, page_count: int
) -> list[ReviewIssue]:
    """List the outline's answer and review that saw the document as text.

    Parameters
    ----------
    answer_file
        The outline's answer file.
    page_count
        The PDF's number of pages.

    Returns
    -------
    list[ReviewIssue]
        A ``pages_as_text`` issue for the answer when it came from the text form of
        the request, then one for the review when it did.
    """

    agents = []
    if answer_file.inputs.pdf_sha256 is None:
        agents.append(OUTLINER)
    review = answer_file.verification
    if review is not None and review.pdf_sha256 is None:
        agents.append(VERIFIER)
    return [
        pages_as_text_issue(agent=agent, page_count=page_count, step="assembly")
        for agent in agents
    ]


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
        styles=config.styles,
        texts=[],
    )


def _plain_index(answers: Mapping[str, PlainAnswerFile]) -> dict[str, _FoundPlain]:
    """Find each text's plain version in the saved answers, by the text's key.

    Parameters
    ----------
    answers
        The plain-version answer files, by fingerprint. Each answer is the
        verifier's correction when it is used.

    Returns
    -------
    dict[str, _FoundPlain]
        Each text sent, by its key. When more than one answer holds the same key,
        prefer a usable version to a missing or rejected one.
    """

    found: dict[str, _FoundPlain] = {}
    for name, answer_file in answers.items():
        given = _plain_texts(answer_file)
        for sent in answer_file.inputs.texts:
            held = found.get(sent.key)
            answered = given.get(sent.id)
            if held is None or (not held.given and answered is not None):
                found[sent.key] = _FoundPlain(
                    fingerprint=name,
                    given=answered is not None,
                    plain=None if answered is None else answered.plain,
                    plain_styles=[]
                    if answered is None
                    else runs_from_pieces(answered.plain_styles, text=answered.plain),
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
                    left_because=failure.left_because,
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
        The ``sha256:`` fingerprint of the text, its runs, its language evidence,
        ``base`` and the answer file's schema version.
    """

    # The inputs record has its own entry, so the text's runs under "styles" cannot
    # replace the record's own ``styles`` setting.
    return fingerprint(
        {
            "inputs": base.model_dump(mode="json", exclude={"texts"}),
            "prompt_sha256": _batch_rules(base),
            "language": text._language_key,
            "schema_version": ASSEMBLY_ANSWER_SCHEMA_VERSION,
            "styles": [run.model_dump(mode="json") for run in text.styles],
            "text": text.text,
        }
    )


def _plain_texts(file: PlainAnswerFile) -> dict[str, PlainText]:
    """Keep the first usable plain version per ID, including a null copy."""

    sent = {text.id: text.text for text in file.inputs.texts}
    given: dict[str, PlainText] = {}
    for text in file.kept.texts:
        if text.id in sent and not _blank_replacement(
            plain=True, source=sent[text.id], value=text.plain
        ):
            given.setdefault(text.id, text)
    return given


def _plain_unit(
    unit: Unit,
    *,
    base: PlainInputs,
    found: Mapping[str, _FoundPlain],
    holders: dict[str, Unit],
) -> Unit:
    """Give each of a unit's texts the plain version its key finds.

    A text whose answer gives ``null`` gets the text itself and its runs. A text
    with no answer, or one the model missed, gets none.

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
        if held.plain is None:
            return text.model_copy(
                update={"plain": text.text, "plain_styles": text.styles}
            )
        return text.model_copy(
            update={"plain": held.plain, "plain_styles": held.plain_styles}
        )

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
        reading order of their first item. A chain joined in windows that no
        verifier reviewed has no saved answer while assembly's verifier is on.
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
    shifts, links = level_shifts(links, pages=pages)
    containers = merge_containers(links=links, pages=pages)
    planned = []
    for chain in find_chains(containers=containers, links=links, pages=pages):
        context = chain_context(chain, links=links, pages=pages, shifts=shifts)
        inputs = _chain_inputs(
            context, config=config, hashes=hashes, pdf_sha256=pdf_sha256
        )
        expected = _answer_fingerprint(
            inputs, messages=join_chain(context, instructions=inputs.instructions)
        )
        crosses_undecided = any(
            index in undecided for index in range(chain.pages[0], chain.pages[-1])
        )
        saved = None if crosses_undecided else answers.get(expected)
        planned.append(
            PlannedChain(
                context=context, fingerprint=expected, inputs=inputs, saved=saved
            )
        )
    return links, containers, planned


def _plan_decisions(  # noqa: PLR0913 - inputs and both pages of each break
    breaks: Sequence[_CurrentBreak],
    *,
    config: Config,
    found: Mapping[str, DecisionAnswerFile],
    hashes: Mapping[int, str],
    pages: Sequence[PageFile],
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
    pages
        The page files shown to the arbiter.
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
        expected = _answer_fingerprint(
            inputs,
            messages=decide_break(
                current.break_file,
                earlier=pages[inputs.earlier.page_index],
                instructions=inputs.instructions,
                later=pages[inputs.later.page_index],
            ),
        )
        saved = found.get(expected)
        if saved is None and config.verify_assembly:
            saved = publication._unverified_judgment(
                expected=expected,
                model_type=DecisionAnswerFile,
                path=config.output_folder
                / _answer_file(fingerprint=expected, kind=_DECISION_KIND),
                schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
            )
        planned.append(
            PlannedDecision(
                break_file=current.break_file,
                fingerprint=expected,
                inputs=inputs,
                saved=saved,
            )
        )
    return planned


def _plain_jobs(batches: Sequence["PlannedBatch"], *, verify: bool) -> list[_Job]:
    """Count only the pending producers and reviewers of plain text."""

    return [
        job
        for item in batches
        for job in _Job(agent=SIMPLIFIER, target=f"batch {item.batch.number}")._pending(
            answered=item.saved is not None, verify=verify
        )
    ]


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
        The outline, with the saved answer of the request with the PDF, else of its
        text form, or ``None`` when no unit is a heading unit.
    """

    context = outline_context(
        units, bookmarks=inputs.bookmarks, pages=pages, profile=inputs.profile
    )
    if not context.headings:
        return None
    instructions = config.advanced.assembly.instructions
    pdf_inputs = OutlineInputs(
        instructions=instructions,
        model=config.assembly_model.setting,
        pdf_sha256=inputs.pdf_sha256,
        prompt_version=PROMPT_VERSION,
        settings=_settings(config),
        text=outline_request(context, instructions=instructions).user_message,
    )
    text_inputs = pdf_inputs.model_copy(
        update={
            "pdf_sha256": None,
            "text": outline_request(
                context, as_text=True, instructions=instructions
            ).user_message,
        }
    )
    names = [_answer_fingerprint(pdf_inputs), _answer_fingerprint(text_inputs)]
    return PlannedOutline(
        context=context,
        inputs=pdf_inputs,
        saved=next((answers[name] for name in names if name in answers), None),
        text_inputs=text_inputs,
    )


def _plan_plain(
    units: Sequence[Unit],
    *,
    answers: Mapping[str, PlainAnswerFile],
    config: Config,
    pdf_sha256: str,
) -> list["PlannedBatch"]:
    """Find the texts with no plain version in the saved answers, in batches.

    While assembly's verifier is on, the saved answers the texts use that no
    verifier reviewed are batches too, numbered after the batches to ask for.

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
        their first use, then the saved answers to review in the same order, or
        nothing while ``plain_text`` is off.
    """

    if not config.plain_text:
        return []
    base = _plain_base(config, pdf_sha256=pdf_sha256)
    found = _plain_index(answers)
    texts: dict[str, Text] = {}
    used: dict[str, None] = {}
    for unit in units:
        for text in unit_texts(unit):
            key = _plain_key(text, base=base)
            held = found.get(key)
            if held is None:
                texts.setdefault(key, text)
            else:
                used.setdefault(held.fingerprint)
    batches = plain_batches(list(texts.items()), styles=config.styles)
    to_review = [
        answers[name]
        for name in used
        if _to_send(answers[name], verify=config.verify_assembly)
    ]
    total = len(batches) + len(to_review)
    planned = []
    for batch in batches:
        inputs = base.model_copy(update={"texts": batch.texts})
        planned.append(
            PlannedBatch(
                batch=dataclasses.replace(batch, total=total),
                fingerprint=_answer_fingerprint(inputs),
                inputs=inputs,
                saved=None,
            )
        )
    for number, answer_file in enumerate(to_review, start=len(batches) + 1):
        planned.append(
            PlannedBatch(
                batch=PlainBatch(
                    number=number,
                    styles=answer_file.inputs.styles,
                    texts=answer_file.inputs.texts,
                    total=total,
                ),
                fingerprint=answer_file.fingerprint,
                inputs=answer_file.inputs,
                saved=answer_file,
            )
        )
    return planned


def _previous_document(
    *, config: Config, pdf_sha256: str, saved: DocumentFile | None
) -> DocumentFile | None:
    """Find the source of held variants after a page or verdict changed.

    An intact document whose inputs have changed can still supply variants
    for matching texts after the planner rules out whole-document reuse.
    """

    if config.overwrite:
        return None
    if saved is None:
        data = publication.previous_document(config.output_folder)
        if data is None:
            return None
        try:
            saved = DocumentFile.model_validate_json(data)
        except ValidationError:
            return None
    if (
        saved.pdf_sha256 != pdf_sha256
        or saved.assembly.inputs.pdf_sha256 != pdf_sha256
        or _damage(saved) is not None
    ):
        return None
    return saved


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
            data = publication.read(path)
            break_file = BreakFile.model_validate_json(data)
        except (FileNotFoundError, ValidationError):
            raise AssemblyError(
                f"Assembly needs a valid {name}, which is missing or damaged. Run "
                "pydelity again to verify the page breaks"
            )._for_display() from None
        inputs = break_file.inputs
        if (
            inputs.earlier.page_file_sha256 != hashes[earlier]
            or inputs.later.page_file_sha256 != hashes[earlier + 1]
        ):
            raise AssemblyError(
                f"{name} was not made from the current page files of pages "
                f"{earlier + 1} and {earlier + 2}. Run pydelity again to verify the "
                "page breaks"
            )._for_display()
        breaks.append(
            _CurrentBreak(
                break_file=break_file,
                name=name,
                sha256=f"sha256:{hashlib.sha256(data).hexdigest()}",
            )
        )
    return breaks


def _rejected_review[VerdictT: ChainVerifierVerdict | PlainVerifierVerdict](
    *,
    failures: Mapping[AssemblyCheckName, list[CheckFailure]],
    review: AnswerVerification[VerdictT],
) -> AnswerVerification[VerdictT]:
    """Keep the review and record the checks that ruled out its correction."""

    checks = check_results(
        attempts=review.attempts,
        failures=mark_kept(failures=failures, saved=review.correction_failures),
    )
    return review.model_copy(
        update={
            "correction_applied": False,
            "correction_failures": [check for check in checks if not check.passed],
        }
    )


def _repeat_issue(*, record: LeftOut, source: str) -> ReviewIssue:
    """Explain why an explicit link prevents a whole-item omission."""

    index = record.earlier_page_index
    return ReviewIssue(
        check="verdict_not_applied",
        details={
            "field": "repeated_items",
            "item": record.item,
            "pages": [index, record.page_index],
            "source": source,
            "verdict": "decision" if record.decided else "kept",
        },
        item_id=record.item,
        left_because=None,
        message=f"pages {index + 1} and {record.page_index + 1}: verdict_not_applied: "
        f"{source} links to {record.item}, so assembly keeps it despite the repeat.",
        page_index=index,
        step="assembly",
    )


def _reviewed(answer_file: _AnswerFile) -> bool:
    """Tell whether the verifier reviewed an answer.

    Parameters
    ----------
    answer_file
        The answer file.

    Returns
    -------
    bool
        Whether the file holds the verifier's review: of each window, for a chain
        joined in windows, else of the answer.
    """

    if isinstance(answer_file, ChainAnswerFile) and answer_file.windows:
        return all(window.verification is not None for window in answer_file.windows)
    return answer_file.verification is not None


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


def _saved_window_sizes(
    planned: "PlannedChain", *, answer_format: int, windows: Sequence[ChainWindow]
) -> list[AssemblyRequestSize]:
    """Rebuild the saved cuts for review with each window's preceding units."""

    sizes = []
    units: list[ChainUnit] = []
    for saved in windows:
        window = window_context(
            planned.context,
            first_page_index=saved.first_page_index,
            last_page_index=saved.last_page_index,
            so_far=units,
        )
        prompts = join_window(window, instructions=planned.inputs.instructions)
        review = None
        if saved.fingerprint == prompt_hash(prompts, window.earlier):
            failures = run_window_checks(saved.answer, window=window)
            review = len(review_text(saved.answer, failures=failures))
        sizes.append(_chain_size(prompts, answer_format=answer_format, review=review))
        units = [*window.earlier, *saved.answer.units]
    return sizes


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
            answered=False,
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
        left_because=None,
        message=f"pages {first + 1} to {last + 1}: chain_split: chain "
        f"{chain.unit_id} stays split, each of its {len(chain.items)} items a unit "
        f"of its own, and nothing is left out; {why}",
        page_index=first,
        step="assembly",
    )


def _to_send(answer_file: _AnswerFile | None, *, verify: bool) -> bool:
    """Tell whether an answer needs a request, to ask for it or to review it.

    Parameters
    ----------
    answer_file
        The saved answer file, or ``None`` when there is none.
    verify
        Whether assembly's verifier is on.

    Returns
    -------
    bool
        ``True`` when there is no saved answer, or the verifier is on and has not
        reviewed it.
    """

    return answer_file is None or (verify and not _reviewed(answer_file))


def _verifier_issues(
    record: AnswerRecord, *, places: Mapping[str, tuple[str, int]]
) -> list[ReviewIssue]:
    """List the problems the verifier found in an answer, when no correction fixed them.

    Parameters
    ----------
    record
        The answer's record, with its review.
    places
        The item and page each ref the request names stands for, by ref, for the
        refs that stand for one.

    Returns
    -------
    list[ReviewIssue]
        One ``verifier`` issue per problem, in the verdict's order, when the
        verifier found problems and its correction is not used, or nothing. An issue
        is on its ref's item and page, or on the answer's page when its ref has
        none.
    """

    verification = record.verification
    if verification is None or verification.correction_applied:
        return []
    issues = []
    for problem in verification.problems:
        item_id, page_index = places.get(problem.ref or "", (None, record.page_index))
        issues.append(
            ReviewIssue(
                check="verifier",
                details={"file": record.file, "kind": record.kind, "ref": problem.ref},
                item_id=item_id,
                left_because=None,
                message=_on_page(page_index, f"verifier: {problem.description}"),
                page_index=page_index,
                step="assembly",
            )
        )
    return issues


def _with_decisions(
    plan: "AssemblyPlan",
    *,
    config: Config,
    decision_answers: Mapping[str, DecisionAnswerFile],
) -> "AssemblyPlan":
    """Find the chains again once every decision is made and reviewed.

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
            planned.earlier_page_index: decision_answers[planned.fingerprint].kept
            for planned in plan.decisions
        },
        hashes=plan.hashes,
        pages=plan.pages,
        pdf_sha256=plan.inputs.pdf_sha256,
        undecided=(),
    )
    _log_chains(chains)
    return dataclasses.replace(plan, chains=chains, containers=containers, links=links)


def _write_answer(answer_file: _AnswerFile, *, folder: Path) -> None:
    """Write an answer file in assembly's folder, and log its name.

    Parameters
    ----------
    answer_file
        The answer file.
    folder
        Assembly's folder in the output folder.
    """

    name = save_answer(answer_file, folder=folder, kind=answer_file.kind)
    logger.info("Assembly: wrote {name}", name=name)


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
        while ``plain_text`` is off. The answers made or reviewed during the run
        are added before the document is built.
    plain_batches
        The batches of texts with no plain version, then those of the saved answers
        the verifier is still to review, made from the units the saved chain
        answers give, or nothing while ``plain_text`` is off. A chain with no saved
        answer counts as split. The batches are found again once the chains are
        joined.
    previous
        The previous ``document.json``, for the plain versions and translations it
        holds, or ``None`` with ``overwrite`` or when there is none.
    saved
        The saved ``document.json`` to reuse, or ``None``. When it is set,
        ``chain_answers``, ``chains``, ``containers``, ``decisions``, ``links``,
        ``outline_answers``, ``plain_answers`` and ``plain_batches`` are empty, and
        ``outline`` and ``previous`` are ``None``, since nothing else is planned.
    verify
        Whether assembly's verifier is on, so that each answer used needs a review.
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
    verify: bool

    def _saved_joins(self) -> _Joined:
        """Join the chains with matching answers and leave pending ones split."""

        return _join_units(
            self.chains,
            chain_answers={
                p.fingerprint: p.saved for p in self.chains if p.saved is not None
            },
            containers=self.containers,
            links=self.links,
            pages=self.pages,
        )

    def _with_text_requests(
        self, *, config: Config, joined: _Joined | None = None
    ) -> "AssemblyPlan":
        """Plan the outline and plain versions from the joins available so far."""

        if joined is None:
            joined = self._saved_joins()
        return dataclasses.replace(
            self,
            outline=_plan_outline(
                joined.units,
                answers=self.outline_answers,
                config=config,
                inputs=self.inputs,
                pages=self.pages,
            ),
            plain_batches=_plan_plain(
                joined.units,
                answers=self.plain_answers,
                config=config,
                pdf_sha256=self.inputs.pdf_sha256,
            ),
        )

    @property
    def asks_model(self) -> bool:
        """Whether a request is planned: an answer to ask for or one to review."""

        return bool(
            self.decisions_to_send
            or self.chains_to_send
            or self.outline_to_send is not None
            or self.plain_batches
        )

    @property
    def chains_to_send(self) -> list["PlannedChain"]:
        """The chains to ask about or whose answer to review, in reading order."""

        return [
            planned
            for planned in self.chains
            if _to_send(planned.saved, verify=self.verify)
        ]

    @property
    def decisions_to_ask(self) -> list["PlannedDecision"]:
        """The decisions with no saved answer to reuse, in break order."""

        return [planned for planned in self.decisions if planned.saved is None]

    @property
    def decisions_to_send(self) -> list["PlannedDecision"]:
        """The decisions to ask for or to review, in break order."""

        return [
            planned
            for planned in self.decisions
            if _to_send(planned.saved, verify=self.verify)
        ]

    def estimate_document(self, config: Config) -> DocumentFile | None:
        """Size later steps from the current answers before any corrections.

        A new decision, join or outline can change the reading flow. Pending
        reviews and plain versions still let us size the current evidence.
        This preview is never published.
        """

        if self.saved is not None:
            return self.saved
        if self.decisions_to_ask or self.to_ask or self.outline_to_ask:
            return None
        return _build(
            self,
            config=config,
            decision_answers={
                p.fingerprint: p.saved for p in self.decisions if p.saved is not None
            },
            joined=self._saved_joins(),
            outline=self.outline,
            quiet=True,
        )

    @property
    def outline_to_ask(self) -> "PlannedOutline | None":
        """The outline, when it has no saved answer to reuse."""

        outline = self.outline
        return outline if outline is not None and outline.saved is None else None

    @property
    def outline_to_send(self) -> "PlannedOutline | None":
        """The outline, when it is to be asked for or reviewed."""

        outline = self.outline
        if outline is None or not _to_send(outline.saved, verify=self.verify):
            return None
        return outline

    @property
    def to_ask(self) -> list["PlannedChain"]:
        """The chains with no saved answer to reuse, in reading order."""

        return [planned for planned in self.chains if planned.saved is None]


@dataclass(frozen=True)
class AssemblyResult:
    """The document assembly built or reused, and how many answers it asked for.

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
    reviewed
        How many answers the verifier reviewed.
    """

    chains_asked: int
    decisions_asked: int
    document: DocumentFile
    outline_asked: bool
    plain_asked: int
    reviewed: int


@dataclass(frozen=True)
class PlannedBatch:
    """A batch of texts to send for their plain versions, or a saved one to review.

    Attributes
    ----------
    batch
        The texts, with their IDs in the batch.
    fingerprint
        The ``sha256:`` fingerprint of ``inputs``.
    inputs
        What the batch's answer depends on.
    saved
        The saved answer file the verifier is to review, or ``None`` when the model
        is to be asked.
    """

    batch: PlainBatch
    fingerprint: str
    inputs: PlainInputs
    saved: PlainAnswerFile | None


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
    inputs
        What the outline's answer depends on when its request carries the PDF.
    saved
        The saved answer file whose fingerprint matches either form's inputs, or
        ``None`` when the model is to be asked.
    text_inputs
        What the outline's answer depends on when its request carries the
        document's text in place of the PDF.
    """

    context: OutlineContext
    inputs: OutlineInputs
    saved: OutlineAnswerFile | None
    text_inputs: OutlineInputs


async def assemble_document(
    plan: AssemblyPlan,
    *,
    config: Config,
    model: StepModel | None,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> AssemblyResult:
    """Build the document from the saved and newly requested answers.

    The decisions come first. Once they are made, the chains are found again from
    them, and the chains with no saved answer are asked about. The outline and the
    batches of plain versions are found again from the joined units, and asked for
    together when they have no saved answer. While assembly's verifier is on, each
    answer used that has no review is reviewed, the new ones right after they are
    accepted. With ``overwrite`` set, saved answers are removed before the first
    request. A request that fails stops the step before ``document.json`` is
    written, and the answers already saved are kept.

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
        whether it was asked for the outline, how many texts it was sent for their
        plain versions, and how many answers the verifier reviewed.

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
            reviewed=0,
        )
    if model is not None and plan.asks_model:
        await model.model._plan(chains=_chain_pages(plan), jobs=_assembly_jobs(plan))
    if config.overwrite and plan.asks_model:
        for path in clear_answers(config.output_folder / ASSEMBLY_FOLDER_NAME):
            logger.debug("Removed {path}, for overwrite", path=path)
    plan, decision_answers, chain_answers = await _ask_breaks_and_chains(
        plan, config=config, model=model, pdf_path=pdf.path
    )
    joined = _join_units(
        plan.chains,
        chain_answers=chain_answers,
        containers=plan.containers,
        links=plan.links,
        pages=plan.pages,
    )
    remaining = dataclasses.replace(plan, chains=[], decisions=[])
    remaining = remaining._with_text_requests(config=config, joined=joined)
    outline = remaining.outline
    batches = remaining.plain_batches
    _log_outline(outline)
    _log_plain(batches, config=config)
    if plan.chains_to_send:
        revise = bool(
            remaining.asks_model or plan.plain_batches or plan.outline_to_send
        )
    else:
        # A decision can leave no joins. Price the remaining work directly.
        revise = bool(plan.decisions_to_send)
    if model is not None and revise:
        await model.model._plan(
            estimate=estimate_assembly(
                config=config,
                outline=outline_request_size(remaining),
                plain=plain_request_sizes(remaining),
            ),
            jobs=_assembly_jobs(remaining),
            reason="Outline and plain text after joining the pages",
        )
    outline_asked = outline is not None and outline.saved is None
    outline_sent = outline is not None and _to_send(outline.saved, verify=plan.verify)
    if outline_sent or batches:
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
    # While the verifier is on, each answer sent gets one review. The plan's
    # decisions and chains keep the saved answers found when planning, so the lists
    # to send name the answers sent.
    sent = (
        len(plan.decisions_to_send)
        + len(plan.chains_to_send)
        + outline_sent
        + len(batches)
    )
    return AssemblyResult(
        chains_asked=len(plan.to_ask),
        decisions_asked=len(plan.decisions_to_ask),
        document=document,
        outline_asked=outline_asked,
        plain_asked=sum(
            len(planned.batch.texts) for planned in batches if planned.saved is None
        ),
        reviewed=sent if plan.verify else 0,
    )


def chain_request_sizes(plan: AssemblyPlan) -> list[AssemblyRequestSize]:
    """Measure the requests of the chains to ask about or review, for the estimate.

    While a decision is still to be made, the chains are those its break's kept
    verdict gives.

    Parameters
    ----------
    plan
        The plan, from `plan_assembly`.

    Returns
    -------
    list[AssemblyRequestSize]
        One size per pending chain or saved window to review, in reading order.
    """

    answer_format = len(json.dumps(ChainAnswer.model_json_schema()))
    sizes = []
    for planned in plan.chains_to_send:
        if planned.saved is not None and planned.saved.windows:
            sizes.extend(
                _saved_window_sizes(
                    planned, answer_format=answer_format, windows=planned.saved.windows
                )
            )
            continue
        prompts = join_chain(planned.context, instructions=planned.inputs.instructions)
        sizes.append(
            _chain_size(
                prompts, answer_format=answer_format, review=review_chars(planned.saved)
            )
        )
    return sizes


def chain_request_sizes_before_verdicts(
    *, config: Config, facts: Facts
) -> list[AssemblyRequestSize]:
    """Size the possible chain requests before the page files and verdicts exist.

    The estimate takes one possible chain across each break's two pages, since the
    verdicts that link pages are not known yet. Each page adds an allowance plus
    twice its text-layer characters to the instructions and the answer format.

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
    """Measure the requests of the decisions to make or review, for the estimate.

    Parameters
    ----------
    plan
        The plan, from `plan_assembly`.

    Returns
    -------
    list[AssemblyRequestSize]
        The request size of each decision with no saved answer or one to review, in
        break order.
    """

    answer_format = len(json.dumps(BreakVerdict.model_json_schema()))
    sizes = []
    for planned in plan.decisions_to_send:
        index = planned.earlier_page_index
        prompts = decide_break(
            planned.break_file,
            earlier=plan.pages[index],
            instructions=planned.inputs.instructions,
            later=plan.pages[index + 1],
        )
        sizes.append(
            AssemblyRequestSize(
                answered=planned.saved is not None,
                chars=len(prompts.system_message)
                + len(prompts.earlier_text)
                + len(prompts.later_text)
                + len(prompts.judgments_text)
                + answer_format,
                images=2,
                pdf_pages=0,
                review_chars=review_chars(planned.saved),
            )
        )
    return sizes


def outline_request_size(plan: AssemblyPlan) -> AssemblyRequestSize | None:
    """Measure the outline's request, for the cost estimate.

    The outline counts when it has no saved answer, and also while a decision or
    chain is still to be asked about, since their answers can change the heading
    and contents-page units. Otherwise it counts as answered while the verifier is
    still to review it.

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
    if planned is None:
        return None
    answered = (
        planned.saved is not None and not plan.to_ask and not plan.decisions_to_ask
    )
    if answered and plan.outline_to_send is None:
        return None
    prompts = outline_request(planned.context, instructions=planned.inputs.instructions)
    return AssemblyRequestSize(
        answered=answered,
        chars=len(prompts.system_message)
        + len(prompts.user_message)
        + len(json.dumps(OutlineAnswer.model_json_schema())),
        images=0,
        pdf_pages=len(plan.pages),
        review_chars=review_chars(planned.saved) if answered else None,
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
        answered=False,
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
    units that count it as split. A batch with a saved answer to review counts as
    answered.

    Parameters
    ----------
    plan
        The plan, from `plan_assembly`.

    Returns
    -------
    list[AssemblyRequestSize]
        The request size of each batch, in batch order.
    """

    answer_formats = {
        styles: len(json.dumps(answer.model_json_schema()))
        for styles, answer in ((True, PlainAnswer), (False, TextOnlyPlainAnswer))
    }
    sizes = []
    for planned in plan.plain_batches:
        prompts = plain_request(
            planned.batch, instructions=planned.inputs.instructions, subject="assembly"
        )
        sizes.append(
            AssemblyRequestSize(
                answered=planned.saved is not None,
                chars=len(prompts.system_message)
                + len(prompts.user_message)
                + answer_formats[planned.batch.styles],
                images=0,
                pdf_pages=0,
                review_chars=review_chars(
                    planned.saved,
                    text_only=None if planned.batch.styles else TextOnlyPlainAnswer,
                ),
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
    instructions = simplifier_instructions(
        config.advanced.assembly.instructions, styles=config.styles, subject="assembly"
    )
    answer = PlainAnswer if config.styles else TextOnlyPlainAnswer
    fixed = len(instructions) + len(json.dumps(answer.model_json_schema()))
    return [
        AssemblyRequestSize(
            answered=False, chars=fixed + sent // count, images=0, pdf_pages=0
        )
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
    counts with its kept verdict until then, and one whose saved decision the
    verifier is still to review counts with that decision.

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
    publication.reviewer(
        folder=ASSEMBLY_FOLDER_NAME,
        rules=verifier_instructions(
            "", instructions=config.advanced.assembly.instructions, subject="assembly"
        ),
    )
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
        and publication._reviews_current(
            saved.assembly.answers,
            plain_text=config.plain_text,
            require_review=config.verify_assembly and not saved.assembly.verified,
        )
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
            verify=config.verify_assembly,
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
        pages=page_files,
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
    previous = _previous_document(
        config=config, pdf_sha256=inputs.pdf_sha256, saved=saved
    )
    retained = (
        {
            record.file
            for record in previous.assembly.answers
            if record.kind == _PLAIN_KIND
        }
        if previous is not None
        else set()
    )
    plain_answers = (
        {}
        if config.overwrite or not (config.plain_text or retained)
        else load_answers(
            answers_folder,
            check_review=config.plain_text,
            kind=_PLAIN_KIND,
            model_type=PlainAnswerFile,
            quiet=quiet or not config.plain_text,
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
            planned.earlier_page_index: planned.saved.kept
            for planned in decisions
            if planned.saved is not None
        },
        hashes=hashes,
        pages=page_files,
        pdf_sha256=inputs.pdf_sha256,
        undecided=undecided,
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
        outline=None,
        outline_answers=outline_answers,
        pages=page_files,
        plain_answers={
            name: _checked_plain(file)
            for name, file in plain_answers.items()
            if config.plain_text
            or _answer_file(fingerprint=name, kind=_PLAIN_KIND) in retained
        },
        plain_batches=[],
        previous=previous,
        saved=None,
        verify=config.verify_assembly,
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
    return plan._with_text_requests(config=config)
