"""Assembly: reuse ``document.json``, or build it from the page files and verdicts.

``document.json``'s fingerprint covers the bytes of every page file and verdict file,
the survey's profile, the PDF's bookmarks, assembly's settings and the version of its
prompts. Plan decisions, chains, the outline and wording before accepting
the saved document. A damaged document gives a warning and is built again.

When two page-break judgments disagree, assembly asks an arbiter. Both the
arbiter's original answer and any correction are checked against the current
pages. Each request has its own evidence. A changed page file can leave the
request unchanged. An agreement needs no decision.

Assembly keeps the values of the effective verdicts it can apply, merges the page
containers they link into document containers and groups the items they link into
chains. One request per chain asks the model how the chain's items join. When that
request is too long for the model's context window, the chain is joined in windows of
pages that share a page, one request each, and its answer combines theirs. Each
decision and chain answer is saved in ``assembly/`` as soon as it is accepted. A
saved decision can be rebound to current files once its evidence and checks
match. Chain planning uses the resulting verdicts and list levels. With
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
unless ``overwrite`` is set or ``translate_to`` names a different language. The
runner checks held values against their original requests and selected answers
before writing the document.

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

from collections.abc import Callable, Collection, Mapping, Sequence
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
)
from pydelity.assembling.evidence import _ancestry_issues
from pydelity.assembling.llm import (
    ARBITER,
    OUTLINER,
    SIMPLIFIER,
    VERIFIER,
    StepModel,
    _decision_prompt,
    _OutlineRequest,
    ask_arbiter,
    ask_outliner,
    ask_simplifier,
    verify_decision,
    verify_outline,
    verify_plain,
)
from pydelity.assembling.prompts import (
    PLAIN_BATCH_CHARS,
    PROMPT_VERSION,
    DecisionPrompts,
    PlainBatch,
    arbiter_instructions,
    decide_break,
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
from pydelity.assembling.replay import (
    ChainSource,
    FinishedChain,
    PlannedChain,
    _kept_checks,
    chain_sources,
    plan_chain,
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
    ChainVerifierVerdict,
    DecisionAnswerFile,
    DecisionInputs,
    DecisionVerifierVerdict,
    DocumentContainer,
    DocumentFile,
    LeftOut,
    Outline,
    OutlineAnswer,
    OutlineAnswerFile,
    OutlineVerifierVerdict,
    PdfAnswerVerification,
    PlainAnswer,
    PlainAnswerFile,
    PlainInputs,
    PlainText,
    PlainVerifierVerdict,
    Text,
    TextOnlyPlainAnswer,
    Unit,
    UnresolvedFigure,
    VerifierOutcome,
)
from pydelity.assembling.validators import (
    _blank_replacement,
    check_results,
    run_outline_checks,
)
from pydelity.assembling.wording import (
    CheckedBatch,
    batch_issue,
    batches_current,
    checked_batches,
    completed_batch,
    preferred_batches,
    prepare_review,
    publish_batches,
    shown_answer,
)
from pydelity.config.schemas import Config
from pydelity.costs.budget import AssemblyRequestSize, _Job, estimate_assembly
from pydelity.errors import AssemblyError
from pydelity.extracting.extraction import page_file_path
from pydelity.extracting.rendering import RENDERING_SETTINGS, PdfWorker
from pydelity.extracting.schemas import PageFile
from pydelity.pipeline import current as publication
from pydelity.providers.profiles import PdfTransport
from pydelity.review import (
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
    _select_answer,
    answer_file_name,
    clear_answers,
    save_answer,
)
from pydelity.utils.check_retries import mark_kept
from pydelity.utils.coroutines import _run_all, warn
from pydelity.utils.files import _model_bytes, load_model
from pydelity.utils.fingerprints import (
    _ImagePart,
    _Producer,
    _Review,
    fingerprint,
    prompt_hash,
)
from pydelity.utils.pdf import PdfInfo
from pydelity.verifying.schemas import BreakCheckResult, BreakFile, BreakVerdict
from pydelity.verifying.validators import check_issues
from pydelity.verifying.validators import check_results as break_check_results
from pydelity.verifying.validators import run_checks as run_break_checks
from pydelity.verifying.verification import (
    CurrentPage,
    _read_current,
    _visible,
    break_file_path,
)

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
class _DecisionSource:
    """Keep the intact answer and the proof available for each role."""

    file: DecisionAnswerFile
    records: Sequence[_Review | None]


@dataclass(frozen=True)
class _DecisionRequest:
    """The current pages and the complete input shown to both agents."""

    earlier: PageFile
    images: tuple[_ImagePart, _ImagePart]
    inputs: DecisionInputs
    later: PageFile
    prompts: DecisionPrompts

    def _fingerprint(self, review: str | None) -> str:
        """Use the same ordered message parts as the live request."""

        return _decision_prompt(
            images=self.images, inputs=self.inputs, prompts=self.prompts, review=review
        )

    def _review(
        self, *, original: DecisionAnswerFile, source: _DecisionSource
    ) -> AnswerVerification[DecisionVerifierVerdict] | None:
        """Match the actual proposal and the failures printed for the reviewer."""

        review = source.file.verification
        if review is None:
            return None
        record = source.records[1]
        if (
            record is None
            or record.proposal_sha256 != prompt_hash(original.answer)
            or record.evidence.parts != list(self.images)
        ):
            return None
        shown = review_text(
            original.answer, failures={c.name: c.failures for c in original.checks}
        )
        return review if record.prompt_sha256 == self._fingerprint(shown) else None

    def _select(
        self,
        *,
        exhausted_strict: list[str],
        original: DecisionAnswerFile,
        source: _DecisionSource,
    ) -> DecisionAnswerFile | None:
        """Check the full correction and require proof for any needed original."""

        def check(
            *, answer: BreakVerdict, attempts: int, correction: bool
        ) -> list[BreakCheckResult]:
            """Reuse the current original checks or check the correction."""

            if not correction:
                return original.checks
            return break_check_results(
                attempts=attempts,
                failures=run_break_checks(
                    earlier=self.earlier, later=self.later, verdict=answer
                ),
            )

        review = self._review(original=original, source=source)
        selected = _select_answer(
            check=check,
            check_retries=self.inputs.settings.check_retries,
            exhausted_strict=exhausted_strict,
            original=original,
            # Select the usable answer first. The assembly plan schedules
            # any missing review before applying it.
            require_review=False,
            review=review,
            review_matches=review is not None,
        )
        if selected.answer is None:
            return None
        kept = (
            AnswerVerification[DecisionVerifierVerdict].model_validate(
                selected.verification
            )
            if selected.verification is not None
            else None
        )
        checks = original.checks
        if kept is None or not kept.correction_applied:
            checks = [BreakCheckResult.model_validate(c) for c in selected.checks]
        return original.model_copy(
            update={"checks": checks, "inputs": self.inputs, "verification": kept}
        )

    def _stored(
        self, *, expected: str, source: _DecisionSource | None
    ) -> DecisionAnswerFile | None:
        """Recheck a matching producer before considering its review."""

        if source is None:
            return None
        file = source.file
        producer = source.records[0]
        if (
            not isinstance(producer, _Producer)
            or producer.prompt_sha256 != expected
            or producer.evidence.parts != list(self.images)
            or file.fingerprint != expected
        ):
            return None
        failures = run_break_checks(
            earlier=self.earlier, later=self.later, verdict=file.answer
        )
        checks = break_check_results(
            attempts=file.attempts,
            failures=mark_kept(failures=failures, saved=file.checks),
        )
        return self._select(
            exhausted_strict=producer.exhausted_strict,
            original=file.model_copy(update={"checks": checks}),
            source=source,
        )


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
    reviewed
        Whether each chain or each of its individual windows has a review.
    units
        Every unit, page furniture included, in reading order, with captions linked
        and no section paths yet.
    """

    issues: list[ReviewIssue]
    left_out: list[LeftOut]
    records: list[AnswerRecord]
    reviewed: bool
    units: list[Unit]


@dataclass(frozen=True)
class _Layout:
    """Page relationships and chain contexts for one selection of verdicts."""

    containers: list[DocumentContainer]
    contexts: list[ChainContext]
    links: list[BreakLinks]


@dataclass(frozen=True)
class _OutlineSource:
    """An owned outline with independent evidence for the outliner and reviewer."""

    file: OutlineAnswerFile
    records: list[_Review | None]


@dataclass(frozen=True)
class _PlainSelection:
    """Bind each source to its selected plain answer under the producing settings."""

    found: dict[str, _FoundPlain]
    keys: dict[str, str]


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


def _answer_fingerprint(inputs: PlainInputs) -> str:
    """Identify the plain versions requested for a batch."""

    return publication.request(
        inputs=inputs.model_dump(mode="json")
        | {"schema_version": ASSEMBLY_ANSWER_SCHEMA_VERSION},
        prompt=prompt_hash(_batch_rules(inputs), inputs.texts),
    )


def _apply_plain(
    units: Sequence[Unit],
    *,
    answers: Mapping[str, CheckedBatch[PlainAnswerFile]],
    plain: _PlainSelection,
    styles: bool,
) -> tuple[list[Unit], list[AnswerRecord], list[ReviewIssue]]:
    """Apply checked plain versions and report only the members in use."""

    found = plain.found
    holders: dict[str, Unit] = {}
    changed = [
        _plain_unit(unit, holders=holders, plain=plain, styles=styles) for unit in units
    ]
    records: list[AnswerRecord] = []
    issues: list[ReviewIssue] = []
    for name in dict.fromkeys(
        found[key].fingerprint for key in holders if key in found
    ):
        selected = answers[name]
        answer_file = selected.file
        used = {
            sent.key: holders[sent.key]
            for sent in answer_file.inputs.texts
            if sent.key in holders and found[sent.key].fingerprint == name
        }
        file = _answer_file(fingerprint=name, kind=_PLAIN_KIND)
        checks = [
            AssemblyCheckResult.model_validate(check) for check in selected.checks
        ]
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
) -> tuple["AssemblyPlan", dict[str, DecisionAnswerFile], dict[str, FinishedChain]]:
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
    tuple[AssemblyPlan, dict[str, DecisionAnswerFile], dict[str, FinishedChain]]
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
    new: dict[str, FinishedChain] = {}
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
                plan = _with_decisions(plan, decision_answers=decision_answers)
                _select_chains(plan, folder=config.output_folder)
                if plan.chains_to_send:
                    # Keep the outline and plain text in the forecast while
                    # only the joins are ready to send.
                    plan = plan._with_text_requests()
                    remaining = dataclasses.replace(plan, decisions=[])
                    remaining._plan_writes(config.output_folder)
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
    chain_answers = {
        planned.fingerprint: FinishedChain(file=planned.saved)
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
            planned._request,
            config=config,
            model=model,
            on_attached=on_attached,
            pdf=pdf,
        )
        attempts = result.attempts
        inputs = planned._request._inputs(as_text=result.as_text)
        answer_file = OutlineAnswerFile(
            answer=result.answer,
            answered_at=datetime.now(UTC),
            attempts=attempts,
            checks=check_results(result.failures, attempts=attempts),
            fingerprint=planned._keys[int(result.as_text)],
            inputs=inputs,
            kind=_OUTLINE_KIND,
            pydelity_version=version("pydelity"),
            schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
            verification=None,
        )
        selected = planned._select(
            exhausted=result.exhausted_strict, original=answer_file
        )
        if selected is None or selected.saved is None:
            raise AssemblyError("Cannot validate the new outline.")._for_display()
        planned = selected
        answer_file = selected.saved
        if config.verify_assembly and answer_file.verification is None:
            name = answer_file_name(
                fingerprint=answer_file.fingerprint, kind=_OUTLINE_KIND
            )
            publication._hold_judgment(path=folder / name, result=answer_file)
    if config.verify_assembly and answer_file.verification is None:
        verification = await verify_outline(
            planned._request,
            answer=answer_file.answer,
            config=config,
            model=model,
            on_attached=on_attached,
            pdf=pdf,
        )
        answer_file = answer_file.model_copy(update={"verification": verification})
    elif config.verify_assembly:
        await model.model._reuse_review()
    planned._bind()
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
) -> tuple["PlannedOutline | None", dict[str, CheckedBatch[PlainAnswerFile]]]:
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
    tuple[PlannedOutline | None, dict[str, CheckedBatch[PlainAnswerFile]]]
        The outline, with its answer as ``saved``, then each batch's new or
        reviewed answer file by the batch's fingerprint.
    """

    folder = config.output_folder / ASSEMBLY_FOLDER_NAME
    found: dict[str, CheckedBatch[PlainAnswerFile]] = {}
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
            found[planned.fingerprint] = await _simplify(
                folder=folder,
                model=model,
                planned=planned,
                schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
                verify=config.verify_assembly,
            )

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
        return [
            job
            for item in plan.chains_to_send
            for target, size in item._work
            for job in target._pending(answered=size.answered, verify=plan.verify)
        ]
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


def _build(
    plan: "AssemblyPlan",
    *,
    decision_answers: Mapping[str, DecisionAnswerFile],
    joined: _Joined,
    outline: "PlannedOutline | None",
    plain: _PlainSelection,
) -> DocumentFile:
    """Reconstruct every assembly field from the selected answers and pages.

    Apply translations separately so a held translation cannot affect a
    printed unit, its physical evidence or the ordering of assembly issues.
    """

    pages = plan.pages
    decisions, records, issues = _decision_records(
        answers=decision_answers, links=plan.links, pages=pages, planned=plan.decisions
    )
    issues += joined.issues
    records += joined.records
    found, outline_records, outline_issues = _outline_result(outline)
    records += outline_records
    issues += outline_issues

    units, plain_records, plain_issues = _apply_plain(
        answers=plan.plain_answers,
        plain=plain,
        styles=plan.inputs.styles,
        units=section_paths(outline=found, units=joined.units),
    )
    issues += plain_issues
    records += plain_records
    keep_furniture = plan.inputs.keep_page_furniture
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
        _ancestry_issues(
            containers=plan.containers, styles=plan.inputs.styles, units=units
        )
    )

    inputs = plan.inputs
    return DocumentFile(
        assembly=AssemblyRecord(
            answers=records,
            assembled_at=datetime.now(UTC),
            fingerprint=_document_fingerprint(inputs),
            inputs=inputs,
            verified=plan.verify
            and joined.reviewed
            and all(
                record.verification is not None
                for record in records
                if record.kind != _CHAIN_KIND
            ),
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
        unresolved_figures=unresolved,
    )


def _chain_pages(plan: "AssemblyPlan") -> dict[str, tuple[int, ...]]:
    """Bind each possible chain split to its original unit and page indexes."""

    return {
        item.context.chain.unit_id: tuple(item.context.chain.pages)
        for item in plan.chains_to_send
    }


def _chain_inputs(
    context: ChainContext, *, assembly: AssemblyInputs, hashes: Mapping[int, str]
) -> ChainInputs:
    """Collect the chain inputs from the selected assembly and current pages."""

    chain = context.chain
    return ChainInputs(
        instructions=assembly.instructions,
        items=chain.items,
        model=assembly.model,
        offered=context.offered,
        pages=[
            ChainPage(page_file_sha256=hashes[index], page_index=index)
            for index in chain.pages
        ],
        pdf_sha256=assembly.pdf_sha256,
        prompt_version=PROMPT_VERSION,
        rendering=RENDERING_SETTINGS,
        settings=assembly.settings,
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


def _current_decision(
    *, folder: Path, records: Sequence[_Review], result: DecisionAnswerFile
) -> bool:
    """Require the current disagreement and its complete selected decision."""

    inputs = result.inputs
    index = inputs.earlier.page_index
    data = publication.read(
        break_file_path(earlier_page_index=index, output_folder=folder)
    )
    pair = BreakFile.model_validate_json(data, strict=True)
    if (
        pair.verification is None
        or not pair.verification.differences
        or pair.inputs.pdf_sha256 != inputs.pdf_sha256
        or pair.inputs.earlier != inputs.earlier
        or pair.inputs.later != inputs.later
        or inputs.prompt_version != PROMPT_VERSION
        or inputs.break_file_sha256 != f"sha256:{hashlib.sha256(data).hexdigest()}"
    ):
        return False
    pages = [
        PageFile.model_validate_json(
            publication.read(page_file_path(output_folder=folder, page_index=number))
        )
        for number in (index, index + 1)
    ]
    planned = _plan_decision(
        break_file=pair,
        inputs=inputs,
        pages=(pages[0], pages[1]),
        source=_DecisionSource(file=result, records=records),
    )
    return planned.saved == result


def _current_links(*, document: DocumentFile, folder: Path) -> bool:
    """Rebuild the recorded assembly from its bound pages without opening the PDF."""

    inputs = document.assembly.inputs
    if document.page_count < 1 or len(inputs.files) != document.page_count * 2 - 1:
        return False
    pages = []
    for index in range(document.page_count):
        path = page_file_path(output_folder=folder, page_index=index)
        page = _read_current(path)
        if (
            page is None
            or page.page_index != index
            or inputs.files.get(path.relative_to(folder).as_posix()) != page.sha256
        ):
            return False
        pages.append(page)
    breaks = _read_breaks(output_folder=folder, pages=pages, preview={})
    if any(inputs.files.get(pair.name) != pair.sha256 for pair in breaks):
        return False
    plan = _plan_document(
        breaks=breaks,
        folder=folder,
        inputs=inputs,
        pages=pages,
        previous=document,
        quiet=True,
        recorded=True,
        verify=document.assembly.verified,
    )
    return _same_assembly(plan, document=document)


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
                if planned._source is not None:
                    # A fresh answer can still match the proposal shown to a
                    # previous reviewer. Check it before asking a second time.
                    matched = planned._request._select(
                        exhausted_strict=result.exhausted_strict,
                        original=answer_file,
                        source=planned._source,
                    )
                    if matched is not None:
                        answer_file = matched
                if verify and answer_file.verification is None:
                    name = answer_file_name(
                        fingerprint=planned.fingerprint, kind=_DECISION_KIND
                    )
                    publication._hold_judgment(path=folder / name, result=answer_file)
                else:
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
            elif verify:
                await model.model._reuse_review(page_index=planned.earlier_page_index)
        found[planned.fingerprint] = answer_file

    await _run_all([decide(planned) for planned in decisions])
    return found


def _decision(answer_file: DecisionAnswerFile, *, file: str) -> BreakDecision:
    """Record only the checks on the selected answer."""

    review = answer_file.verification
    checks = answer_file.checks
    if review is not None and review.correction_applied:
        # A correction is applied only after passing every check.
        checks = break_check_results(
            attempts=review.attempts, failures={check.name: [] for check in checks}
        )
    return BreakDecision(
        checks=checks,
        earlier_page_index=answer_file.inputs.earlier.page_index,
        file=file,
        verdict=answer_file.kept,
    )


def _decision_inputs(
    current: _CurrentBreak, *, assembly: AssemblyInputs
) -> DecisionInputs:
    """Use both checked page links and the bytes of the selected break."""

    inputs = current.break_file.inputs
    return DecisionInputs(
        break_file_sha256=current.sha256,
        earlier=inputs.earlier,
        instructions=assembly.instructions,
        later=inputs.later,
        model=assembly.model,
        pdf_sha256=assembly.pdf_sha256,
        prompt_version=PROMPT_VERSION,
        rendering=RENDERING_SETTINGS,
        settings=assembly.settings,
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


def _decision_records(
    *,
    answers: Mapping[str, DecisionAnswerFile],
    links: Sequence[BreakLinks],
    pages: Sequence[PageFile],
    planned: Sequence["PlannedDecision"],
) -> tuple[list[BreakDecision], list[AnswerRecord], list[ReviewIssue]]:
    """Use the same decisions and issues for publication and inspection."""

    decisions: list[BreakDecision] = []
    decision_issues: dict[int, list[ReviewIssue]] = {}
    records: list[AnswerRecord] = []
    for one in planned:
        index = one.earlier_page_index
        earlier, later = pages[index], pages[index + 1]
        answer_file = answers[one.fingerprint]
        decision = _decision(
            answer_file,
            file=_answer_file(fingerprint=one.fingerprint, kind=_DECISION_KIND),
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
        for link in links
        for issue in decision_issues.get(link.earlier_page_index, []) + link.issues
    ]
    return decisions, records, issues


def _decision_source(*, folder: Path, key: str, quiet: bool) -> _DecisionSource | None:
    """Read only the owned candidate for this arbiter request."""

    name = _answer_file(fingerprint=key, kind=_DECISION_KIND)
    path = folder / name
    candidate = publication._page_result(model_type=DecisionAnswerFile, path=path)
    if candidate is not None:
        file, records = candidate
        return _DecisionSource(file=file, records=records)
    if not quiet and publication.damaged(path):
        warn(
            f"Cannot validate {name}. Asking for its answer again.",
            code="damaged_output",
            details={"file": name},
        )
    return None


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
    *,
    answers: Mapping[str, CheckedBatch[PlainAnswerFile]],
    found: Mapping[str, _FoundPlain],
    previous: DocumentFile | None,
) -> dict[str, str]:
    """Find the producing key for each previously displayed source variant."""

    if previous is None:
        return {}
    inputs = previous.assembly.inputs
    bases = (
        [_plain_base(inputs)]
        if inputs.plain_text
        else [checked.file.inputs for checked in answers.values()]
    )
    held = {}
    for unit in [*previous.units, *previous.furniture]:
        for text in unit_texts(unit):
            if text.plain is None:
                continue
            for base in bases:
                key = _plain_key(base=base, text=text)
                answer = found.get(key)
                if answer is None or not answer.given:
                    continue
                value = text.text if answer.plain is None else answer.plain
                runs = text.styles if answer.plain is None else answer.plain_styles
                if value == text.plain and text.plain_styles == (
                    runs if inputs.styles else []
                ):
                    held[_held_key(text)] = key
                    break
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


def _join(
    chains: Sequence["PlannedChain"],
    *,
    chain_answers: Mapping[str, ChainAnswerFile],
    containers: Sequence[DocumentContainer],
    links: Sequence[BreakLinks],
    pages: Sequence[PageFile],
) -> _Joined:
    """Reuse the local joins only for the same evidence and kept answers."""

    key = prompt_hash(
        [(chain.fingerprint, chain.context) for chain in chains],
        chain_answers,
        containers,
        links,
        pages,
    )
    joined = publication._joins()
    if key not in joined:
        joined[key] = _join_units(
            chains,
            chain_answers=chain_answers,
            containers=containers,
            links=links,
            pages=pages,
        )
    return joined[key]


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
        checks = _kept_checks(answer_file)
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
        reviewed=all(_reviewed(file) for file in chain_answers.values()),
        units=link_captions(
            in_reading_order(units, pages=pages), links=links, pages=pages
        ),
    )


async def _join_concurrently(  # noqa: PLR0913 - the step's shared parts
    chains: Sequence["PlannedChain"],
    *,
    folder: Path,
    limit: asyncio.Semaphore,
    model: StepModel,
    verify: bool,
    worker: PdfWorker,
) -> dict[str, FinishedChain]:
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
    dict[str, FinishedChain]
        Each new or reviewed chain's answer file, by the chain's fingerprint.
    """

    found: dict[str, FinishedChain] = {}

    async def join(planned: PlannedChain) -> None:
        """Ask about a chain once fewer than the limit are running."""

        async with limit:
            images = [
                await worker.page_image(
                    page_index=page.page_index, rotation=page.rotation
                )
                for page in planned.context.pages
            ]
            joined = await planned.join(
                folder=folder, images=images, model=model, verify=verify
            )
            _write_answer(joined.file, folder=folder)
        found[planned.fingerprint] = joined

    await _run_all([join(planned) for planned in chains])
    return found


def _layout(
    *,
    break_files: Sequence[BreakFile],
    decisions: Mapping[int, BreakVerdict],
    hashes: Mapping[int, str],
    pages: Sequence[PageFile],
    undecided: Collection[int],
) -> _Layout:
    """Apply each selection of verdicts to the bound page bytes once."""

    layouts = publication._layouts()
    key = prompt_hash(hashes, break_files, decisions, sorted(undecided))
    if key in layouts:
        return layouts[key]

    links = []
    for break_file in break_files:
        index = break_file.earlier_page_index
        if index in undecided:
            continue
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
    contexts = [
        chain_context(chain, links=links, pages=pages, shifts=shifts)
        for chain in find_chains(containers=containers, links=links, pages=pages)
    ]
    layouts[key] = _Layout(containers=containers, contexts=contexts, links=links)
    return layouts[key]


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


def _log_document(document: DocumentFile, *, chains: int) -> None:
    """Summarize the selected assembly, including a cached reconstruction."""

    issues = document.issues
    units = [*document.units, *document.furniture]
    split = sum(issue.check == "chain_split" for issue in issues)
    skipped = sum(issue.check == "verdict_not_applied" for issue in issues)
    logger.info(
        "Assembly: {units} in the reading flow, {furniture} outside it, "
        "{decisions}, {chains} ({split} split), {headings} in the outline, "
        "{plain} with a plain version, {left} left out as repeats, "
        "{skipped} not applied",
        chains=_count(chains, "chain"),
        decisions=_count(len(document.decisions), "decision"),
        furniture=_count(len(document.furniture), "page-furniture unit"),
        headings=_count(len(document.outline.nodes), "heading"),
        left=_count(len(document.left_out), "piece"),
        plain=_count(
            sum(text.plain is not None for unit in units for text in unit_texts(unit)),
            "text",
        ),
        skipped=_count(skipped, "verdict value"),
        split=split,
        units=_count(len(document.units), "unit"),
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


def _outline_result(
    outline: "PlannedOutline | None",
) -> tuple[Outline, list[AnswerRecord], list[ReviewIssue]]:
    """Use the same headings, omission reasons and diagnostics on build and load."""

    records: list[AnswerRecord] = []
    issues: list[ReviewIssue] = []
    found = Outline(left_out=[], nodes=[], unmatched=[])
    if outline is not None and outline.saved is not None:
        answer_file = outline.saved
        kept = answer_file.kept
        file = _answer_file(fingerprint=answer_file.fingerprint, kind=_OUTLINE_KIND)
        checks = _kept_checks(answer_file)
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
        issues += _pages_as_text_issues(
            answer_file, page_count=len(outline.context.pages)
        )
        found = Outline.model_validate(kept.model_dump())

    return found, records, issues


def _outline_sources(folder: Path, *, quiet: bool) -> dict[str, _OutlineSource]:
    """Collect intact submissions, including those awaiting a required review."""

    sources = {}
    for path in sorted(folder.glob("outline-*.json")):
        candidate = publication._page_result(model_type=OutlineAnswerFile, path=path)
        if candidate is None:
            if not quiet and publication.damaged(path):
                warn(
                    f"Cannot validate {path.name}. Asking for its answer again.",
                    code="damaged_output",
                    details={"file": f"{folder.name}/{path.name}"},
                )
            continue
        file, records = candidate
        if (
            file.inputs.prompt_version == PROMPT_VERSION
            and file.schema_version.partition(".")[0]
            == ASSEMBLY_ANSWER_SCHEMA_VERSION.partition(".")[0]
        ):
            sources[file.fingerprint] = _OutlineSource(file=file, records=records)
    return sources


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


def _plain_base(inputs: AssemblyInputs) -> PlainInputs:
    """Use the same assembly settings for planning, selection and inspection."""

    return PlainInputs(
        instructions=inputs.instructions,
        model=inputs.model,
        pdf_sha256=inputs.pdf_sha256,
        prompt_version=PROMPT_VERSION,
        settings=inputs.settings,
        styles=inputs.styles,
        texts=[],
    )


def _plain_index(
    answers: Mapping[str, CheckedBatch[PlainAnswerFile]],
) -> dict[str, _FoundPlain]:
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
    for name, checked in preferred_batches(answers):
        given = _plain_texts(checked.file)
        for sent in checked.members:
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
            if text is None:
                issues.append(
                    batch_issue(
                        check=result.name,
                        failure=failure,
                        file=file,
                        kind=_PLAIN_KIND,
                        step="assembly",
                    )
                )
                continue
            unit = holders.get(text.key)
            if unit is None:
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
            "step": "assembly",
            "styles": [run.model_dump(mode="json") for run in text.styles],
            "text": text.text,
        }
    )


def _plain_selection(plan: "AssemblyPlan", *, units: Sequence[Unit]) -> _PlainSelection:
    """Select only wording that contributes to the reconstructed units."""

    found = _plain_index(plan.plain_answers)
    base = _plain_base(plan.inputs)
    held = (
        {}
        if plan.inputs.plain_text
        else _held_plain(
            answers=plan.plain_answers, found=found, previous=plan.previous
        )
    )
    keys = {}
    for unit in units:
        for text in unit_texts(unit):
            source = _held_key(text)
            key = (
                _plain_key(base=base, text=text)
                if plan.inputs.plain_text
                else held.get(source)
            )
            if key is not None and key in found:
                keys[source] = key
    return _PlainSelection(found={key: found[key] for key in keys.values()}, keys=keys)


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
    holders: dict[str, Unit],
    plain: _PlainSelection,
    styles: bool,
) -> Unit:
    """Rebuild each version from its checked answer, including restored runs."""

    def change(text: Text) -> Text:
        """Keep a reference to omissions and copy the source on a null answer."""

        key = plain.keys.get(_held_key(text))
        if key is None:
            return text
        holders.setdefault(key, unit)
        answer = plain.found[key]
        if not answer.given:
            return text
        value = text.text if answer.plain is None else answer.plain
        runs = text.styles if answer.plain is None else answer.plain_styles
        return text.model_copy(
            update={"plain": value, "plain_styles": runs if styles else []}
        )

    return map_texts(unit, change)


def _plan_chains(  # noqa: PLR0913 - selected inputs, verdicts and reusable answers
    *,
    answers: dict[str, ChainSource],
    assembly: AssemblyInputs,
    break_files: Sequence[BreakFile],
    decisions: Mapping[int, BreakVerdict],
    hashes: Mapping[int, str],
    pages: Sequence[PageFile],
    undecided: Collection[int],
    verify: bool,
) -> tuple[list[BreakLinks], list[DocumentContainer], list["PlannedChain"]]:
    """Apply settled verdicts and cumulative level shifts before finding chains.

    An unresolved disagreement can change adjacent chains. Leave that link
    open in estimates and rebuild the plan after arbitration.
    """

    layout = _layout(
        break_files=break_files,
        decisions=decisions,
        hashes=hashes,
        pages=pages,
        undecided=undecided,
    )
    planned = []
    for context in layout.contexts:
        inputs = _chain_inputs(context, assembly=assembly, hashes=hashes)
        planned.append(
            plan_chain(context, inputs=inputs, sources=answers, verify=verify)
        )
    return layout.links, layout.containers, planned


def _plan_decision(  # noqa: PLR0913 - published source or folder to plan
    *,
    break_file: BreakFile,
    folder: Path | None = None,
    inputs: DecisionInputs,
    pages: tuple[PageFile, PageFile],
    quiet: bool = True,
    source: _DecisionSource | None = None,
) -> "PlannedDecision":
    """Prepare the request once per pair and reselect when its proof changes.

    The inputs bind both page files and the break. Inspection supplies the
    recorded source directly. Planning finds it by the prepared request.
    """

    earlier, later = pages
    images = (_visible(earlier), _visible(later))
    plans = publication._decision_plans()
    key = prompt_hash(inputs, images)
    prior = plans.get(key)
    if prior is None:
        request = _DecisionRequest(
            earlier=earlier,
            images=images,
            inputs=inputs,
            later=later,
            prompts=decide_break(
                break_file,
                earlier=earlier,
                instructions=inputs.instructions,
                later=later,
            ),
        )
        expected = request._fingerprint(None)
    else:
        request = prior._request
        expected = prior.fingerprint

    if folder is not None:
        source = _decision_source(folder=folder, key=expected, quiet=quiet)
    if source is not None and (
        source.file.inputs.prompt_version != inputs.prompt_version
        or source.file.schema_version.partition(".")[0]
        != ASSEMBLY_ANSWER_SCHEMA_VERSION.partition(".")[0]
    ):
        source = None
    if prior is not None and prior._source == source:
        return prior

    plans[key] = PlannedDecision(
        _request=request,
        _source=source,
        break_file=break_file,
        fingerprint=expected,
        saved=request._stored(expected=expected, source=source),
    )
    return plans[key]


def _plan_decisions(
    breaks: Sequence[_CurrentBreak],
    *,
    assembly: AssemblyInputs,
    folder: Path | None,
    pages: Sequence[PageFile],
    quiet: bool,
) -> list["PlannedDecision"]:
    """Select one decision per current disagreement before planning joins."""

    planned = []
    for current in breaks:
        pair = current.break_file
        if pair.verification is None or not pair.verification.differences:
            continue
        planned.append(
            _plan_decision(
                break_file=pair,
                folder=folder,
                inputs=_decision_inputs(current, assembly=assembly),
                pages=(pages[pair.earlier_page_index], pages[pair.later_page_index]),
                quiet=quiet,
            )
        )
    return planned


def _plain_jobs(batches: Sequence["PlannedBatch"], *, verify: bool) -> list[_Job]:
    """Count only the pending producers and reviewers of plain text."""

    return [
        job
        for item in batches
        for job in _Job(agent=SIMPLIFIER, target=item.batch._target)._pending(
            answered=item.saved is not None, verify=verify
        )
    ]


def _plan_document(  # noqa: PLR0913 - recorded or requested selection
    *,
    breaks: Sequence[_CurrentBreak],
    folder: Path | None,
    inputs: AssemblyInputs,
    pages: Sequence[CurrentPage],
    previous: DocumentFile | None,
    quiet: bool,
    recorded: bool,
    verify: bool,
) -> "AssemblyPlan":
    """Select every contribution from the same page and break evidence.

    Inspection uses the recorded settings and contributing wording files.
    A new plan can use other checked batches when plain text is enabled.
    """

    break_files = [current.break_file for current in breaks]
    hashes = {page.page_index: page.sha256 for page in pages}
    page_files = [page.page_file for page in pages]
    decisions = _plan_decisions(
        breaks,
        assembly=inputs,
        folder=folder,
        pages=page_files,
        quiet=quiet,
    )
    answers_folder = folder / ASSEMBLY_FOLDER_NAME if folder is not None else None
    chain_answers = (
        {} if answers_folder is None else chain_sources(answers_folder, quiet=quiet)
    )
    outline_answers = (
        {} if answers_folder is None else _outline_sources(answers_folder, quiet=quiet)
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
        if answers_folder is None or not (inputs.plain_text or retained)
        else checked_batches(
            files=retained if recorded or not inputs.plain_text else None,
            folder=answers_folder,
            model_type=PlainAnswerFile,
            quiet=quiet or not inputs.plain_text,
            schema_version=ASSEMBLY_ANSWER_SCHEMA_VERSION,
        )
    )
    # A checked arbiter proposal can size the provisional joins. Resolve
    # its review before selecting any chain for publication or dispatch.
    undecided = [
        planned.earlier_page_index for planned in decisions if planned.saved is None
    ]
    links, containers, chains = _plan_chains(
        answers=chain_answers,
        assembly=inputs,
        break_files=break_files,
        decisions={
            planned.earlier_page_index: planned.saved.kept
            for planned in decisions
            if planned.saved is not None
        },
        hashes=hashes,
        pages=page_files,
        undecided=undecided,
        verify=verify,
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
        plain_answers=plain_answers,
        plain_batches=[],
        previous=previous,
        saved=None,
        verify=verify,
    )
    if not quiet:
        pending = len(plan.decisions_to_send)
        if decisions:
            logger.info(
                "Assembly: {decisions}, {reused} reused, {asked} to make",
                asked=pending,
                decisions=_count(len(decisions), "decision"),
                reused=len(decisions) - pending,
            )
        if pending:
            logger.info("Assembly: the chains are found once the decisions are made")
        else:
            _log_chains(chains)
    return plan._with_text_requests()


def _plan_outline(
    units: Sequence[Unit],
    *,
    answers: Mapping[str, _OutlineSource],
    inputs: AssemblyInputs,
    pages: Sequence[PageFile],
    verify: bool,
) -> "PlannedOutline | None":
    """Replay the producer and review from the current joined units.

    Inspection supplies the assembly's recorded bookmarks and profile.
    A run supplies the current survey's evidence, even on a document hit.
    """

    context = outline_context(
        units, bookmarks=inputs.bookmarks, pages=pages, profile=inputs.profile
    )
    if not context.headings:
        return None
    plans = publication._outline_plans()
    key = prompt_hash(inputs, units, answers, verify)
    if key in plans:
        return plans[key]
    request = _OutlineRequest(
        assembly=inputs,
        context=context,
        pdf=outline_request(context, instructions=inputs.instructions),
        text=outline_request(context, as_text=True, instructions=inputs.instructions),
    )
    planned = PlannedOutline(
        _keys=(
            request._prompt(as_text=False, review=None),
            request._prompt(as_text=True, review=None),
        ),
        _request=request,
        _sources=answers,
        saved=None,
    )
    plans[key] = planned._stored(verify=verify)
    return plans[key]


def _plan_plain(
    units: Sequence[Unit],
    *,
    answers: Mapping[str, CheckedBatch[PlainAnswerFile]],
    assembly: AssemblyInputs,
    verify: bool,
) -> list["PlannedBatch"]:
    """Group only missing keys and keep each saved review in its original batch."""

    if not assembly.plain_text:
        return []
    base = _plain_base(assembly)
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
    batches = plain_batches(list(texts.items()), styles=assembly.styles)
    planned = []
    for batch in batches:
        inputs = base.model_copy(update={"texts": batch.texts})
        planned.append(
            PlannedBatch(
                batch=batch,
                fingerprint=_answer_fingerprint(inputs),
                inputs=inputs,
                saved=None,
            )
        )
    for name in used:
        saved = answers[name]
        if verify and saved.file.verification is None:
            planned.append(
                PlannedBatch(
                    batch=saved.batch,
                    fingerprint=name,
                    inputs=saved.file.inputs,
                    saved=saved,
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
    *,
    output_folder: Path,
    pages: Sequence[CurrentPage],
    preview: Mapping[int, BreakFile],
) -> list[_CurrentBreak]:
    """Read every break's verdict file with the SHA-256 of its bytes.

    Parameters
    ----------
    output_folder
        The output folder.
    pages
        Every page's current page file, in page order.
    preview
        Locally rebuilt files for a read-only estimate, keyed by the earlier page.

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
            data = (
                _model_bytes(preview[earlier])
                if earlier in preview
                else publication.read(path)
            )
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


def _rebuild(
    plan: "AssemblyPlan",
    *,
    decision_answers: Mapping[str, DecisionAnswerFile],
    joined: _Joined,
    outline: "PlannedOutline | None",
) -> DocumentFile:
    """Share one assembly for the same selected answers, links and wording."""

    plain = _plain_selection(plan, units=joined.units)
    used = {answer.fingerprint for answer in plain.found.values()}
    key = prompt_hash(
        plan.inputs,
        plan.verify,
        plan.links,
        plan.containers,
        joined,
        decision_answers,
        outline.saved if outline is not None else None,
        plain,
        {
            name: (entry.file, entry.checks)
            for name, entry in plan.plain_answers.items()
            if name in used
        },
    )
    documents = publication._documents()
    if key not in documents:
        documents[key] = _build(
            plan,
            decision_answers=decision_answers,
            joined=joined,
            outline=outline,
            plain=plain,
        )
    return documents[key]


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


def _same_assembly(plan: "AssemblyPlan", *, document: DocumentFile) -> bool:
    """Require the selected proofs and the complete assembly, including issues."""

    if (
        plan.previous is None
        or plan.asks_model
        or document.assembly.inputs != plan.inputs
        or any(p._source is None or p.saved != p._source.file for p in plan.decisions)
        or any(not chain.current for chain in plan.chains)
        or (plan.outline is not None and not plan.outline._current)
        or not batches_current(
            answers=plan.plain_answers,
            folder=ASSEMBLY_FOLDER_NAME,
            records=document.assembly.answers,
        )
    ):
        return False

    rebuilt = plan.estimate_document()
    if rebuilt is None:
        return False
    comparable = rebuilt.model_copy(
        update={
            "assembly": rebuilt.assembly.model_copy(
                update={"assembled_at": document.assembly.assembled_at}
            ),
            "pydelity_version": document.pydelity_version,
        }
    )
    return comparable == _source_document(document)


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


def _select_chains(plan: "AssemblyPlan", *, folder: Path) -> None:
    """Publish only the checked aggregates on settled breaks."""

    expected: dict[str, str | None] = {}
    for chain in plan.chains:
        file = chain.saved
        if file is None:
            continue
        name = _answer_file(fingerprint=chain.fingerprint, kind=_CHAIN_KIND)
        if not chain.current:
            chain._bind()
            _write_answer(file, folder=folder / ASSEMBLY_FOLDER_NAME)
        elif load_model(model_type=ChainAnswerFile, path=folder / name).model != file:
            raise AssemblyError(
                "The saved chain changed before publication."
            )._for_display()
        expected[name] = file.fingerprint
    publication.select_outputs(expected=expected, folder=folder)


def _select_decisions(plan: "AssemblyPlan", *, folder: Path) -> None:
    """Commit local repairs and admit complete decisions before dependent work."""

    expected: dict[str, str | None] = {}
    for planned in plan.decisions:
        file = planned.saved
        if file is None or _to_send(file, verify=plan.verify):
            continue
        name = _answer_file(fingerprint=planned.fingerprint, kind=_DECISION_KIND)
        if planned._source is None or file != planned._source.file:
            _write_answer(file, folder=folder / ASSEMBLY_FOLDER_NAME)
        elif (
            load_model(model_type=DecisionAnswerFile, path=folder / name).model != file
        ):
            raise AssemblyError(
                "The saved decision changed before publication."
            )._for_display()
        expected[name] = file.fingerprint
    publication.select_outputs(expected=expected, folder=folder)


def _select_outline(plan: "AssemblyPlan", *, folder: Path) -> None:
    """Admit only a complete checked answer for the settled headings."""

    planned = plan.outline
    if planned is None or planned.saved is None or plan.outline_to_send is not None:
        return
    file = planned.saved
    name = _answer_file(fingerprint=file.fingerprint, kind=_OUTLINE_KIND)
    if not planned._current:
        planned._bind()
        _write_answer(file, folder=folder / ASSEMBLY_FOLDER_NAME)
    elif load_model(model_type=OutlineAnswerFile, path=folder / name).model != file:
        raise AssemblyError(
            "The saved outline changed before publication."
        )._for_display()
    publication.select_outputs(expected={name: file.fingerprint}, folder=folder)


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


async def _simplify(
    planned: "PlannedBatch",
    *,
    folder: Path,
    model: StepModel,
    schema_version: str,
    verify: bool,
) -> CheckedBatch[PlainAnswerFile]:
    """Apply the same review and save boundaries to source and translated text."""

    publication._target(key=planned.fingerprint, label=planned.batch._target)
    if planned.saved is None:
        result = await ask_simplifier(batch=planned.batch, model=model)
        attempts = result.attempts
        answer_file = PlainAnswerFile(
            answer=result.answer,
            answered_at=datetime.now(UTC),
            attempts=attempts,
            checks=check_results(attempts=attempts, failures=result.failures),
            fingerprint=planned.fingerprint,
            inputs=planned.inputs,
            kind=_PLAIN_KIND,
            pydelity_version=version("pydelity"),
            schema_version=schema_version,
            verification=None,
        )
        answer_file = prepare_review(
            batch=planned.batch,
            exhausted=result.exhausted_strict,
            file=answer_file,
            folder=folder,
            required=verify,
        )
        shown = shown_answer(checks=answer_file.checks, file=answer_file)
    else:
        answer_file = planned.saved.file
        shown = planned.saved.shown
    if verify and answer_file.verification is None:
        verification = await verify_plain(
            answer=answer_file.answer, batch=planned.batch, model=model, shown=shown
        )
        answer_file = answer_file.model_copy(update={"verification": verification})
        _write_answer(answer_file=answer_file, folder=folder)
    elif verify:
        await model.model._reuse_review(target=planned.batch._target)
    return completed_batch(file=answer_file, folder=folder)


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


def _source_document(document: DocumentFile) -> DocumentFile:
    """Keep assembly's content when independently selecting translations."""

    def source(text: Text) -> Text:
        """Remove only the fields supplied by translation."""

        return text.model_copy(
            update={
                "translation": None,
                "translation_plain": None,
                "translation_plain_styles": [],
                "translation_styles": [],
            }
        )

    return document.model_copy(
        update={
            "furniture": [map_texts(unit, source) for unit in document.furniture],
            "issues": [
                issue for issue in document.issues if issue.step != "translation"
            ],
            "translation": None,
            "units": [map_texts(unit, source) for unit in document.units],
        }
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
    decision_answers: Mapping[str, DecisionAnswerFile],
) -> "AssemblyPlan":
    """Recompute joins after resolving every disagreement and required review."""

    links, containers, chains = _plan_chains(
        answers=plan.chain_answers,
        assembly=plan.inputs,
        break_files=plan.break_files,
        decisions={
            planned.earlier_page_index: decision_answers[planned.fingerprint].kept
            for planned in plan.decisions
        },
        hashes=plan.hashes,
        pages=plan.pages,
        undecided=(),
        verify=plan.verify,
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
        The intact chain files and their independent request records.
    chains
        The chains on breaks with a checked proposal, in reading order.
        Resolve any pending reviews before selecting the final chains.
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
        The outline from the checked joins, or ``None`` when there are no headings.
        Estimates use the proposal while a review is pending. Plan the outline
        again after applying the reviews.
    outline_answers
        The saved outline answer files, by fingerprint; empty with ``overwrite``.
    pages
        Every page's page file, in page order.
    plain_answers
        Checked plain answers by fingerprint. When plain text is off, only
        the batches that supplied held versions are considered.
    plain_batches
        The batches needing plain versions or reviews, or none when
        ``plain_text`` is off. Estimate them from the same units as the
        outline and plan them again after joining the pages.
    previous
        The previous ``document.json``, for the plain versions and translations it
        holds, or ``None`` with ``overwrite`` or when there is none.
    saved
        The saved document when the completed selection permits reuse.
    verify
        Whether assembly's verifier is on, so that each answer used needs a review.
    """

    break_files: list[BreakFile]
    chain_answers: dict[str, ChainSource]
    chains: list["PlannedChain"]
    containers: list[DocumentContainer]
    decisions: list["PlannedDecision"]
    hashes: dict[int, str]
    inputs: AssemblyInputs
    links: list[BreakLinks]
    outline: "PlannedOutline | None"
    outline_answers: dict[str, _OutlineSource]
    pages: list[PageFile]
    plain_answers: dict[str, CheckedBatch[PlainAnswerFile]]
    plain_batches: list["PlannedBatch"]
    previous: DocumentFile | None
    saved: DocumentFile | None
    verify: bool

    def _plan_writes(self, folder: Path) -> None:
        """Check every answer in the next group before any worker can send."""

        if decisions := self.decisions_to_send:
            for decision in decisions:
                name = _answer_file(
                    fingerprint=decision.fingerprint, kind=_DECISION_KIND
                )
                publication._plan_write(folder / name)
            return
        if chains := self.chains_to_send:
            for chain in chains:
                name = _answer_file(fingerprint=chain.fingerprint, kind=_CHAIN_KIND)
                publication._plan_write(folder / name)
            return
        if outline := self.outline_to_send:
            saved = outline.saved
            key = outline._keys[0] if saved is None else saved.fingerprint
            name = _answer_file(fingerprint=key, kind=_OUTLINE_KIND)
            publication._plan_write(folder / name)
        for batch in self.plain_batches:
            name = _answer_file(fingerprint=batch.fingerprint, kind=_PLAIN_KIND)
            publication._plan_write(folder / name)

    def _preview_joins(self) -> _Joined:
        """Size text requests using checked answers, including pending reviews."""

        return _join(
            self.chains,
            chain_answers={
                p.fingerprint: p._preview for p in self.chains if p._preview is not None
            },
            containers=self.containers,
            links=self.links,
            pages=self.pages,
        )

    def _publish_plain(self, *, document: DocumentFile, folder: Path) -> None:
        """Admit the contributing plain files before restoring the document."""

        publish_batches(
            answers=self.plain_answers,
            folder=folder / ASSEMBLY_FOLDER_NAME,
            records=document.assembly.answers,
        )

    def _with_text_requests(self, *, joined: _Joined | None = None) -> "AssemblyPlan":
        """Plan the outline and plain versions from the joins available so far."""

        if joined is None:
            joined = self._preview_joins()
        return dataclasses.replace(
            self,
            outline=_plan_outline(
                joined.units,
                answers=self.outline_answers,
                inputs=self.inputs,
                pages=self.pages,
                verify=self.verify,
            ),
            plain_batches=_plan_plain(
                joined.units,
                answers=self.plain_answers,
                assembly=self.inputs,
                verify=self.verify,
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

    def estimate_document(self) -> DocumentFile | None:
        """Size later steps from the current answers before any corrections.

        A new decision, join or outline can change the reading flow. Pending
        reviews and plain versions still let us size the current evidence.
        This preview is never published.
        """

        if self.saved is not None:
            return self.saved
        if (
            self.decisions_to_ask
            or any(chain._preview is None for chain in self.chains)
            or self.outline_to_ask
        ):
            return None
        return _rebuild(
            self,
            decision_answers={
                p.fingerprint: p.saved for p in self.decisions if p.saved is not None
            },
            joined=self._preview_joins(),
            outline=self.outline,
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

        return [planned for planned in self.chains if planned.asks_joiner]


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
    saved: CheckedBatch[PlainAnswerFile] | None


@dataclass(frozen=True)
class PlannedDecision:
    """A current disagreement and the arbiter answer eligible for reuse."""

    _request: _DecisionRequest
    _source: _DecisionSource | None
    break_file: BreakFile
    fingerprint: str
    saved: DecisionAnswerFile | None

    @property
    def earlier_page_index(self) -> int:
        """The page before the break (0-based)."""

        return self.break_file.earlier_page_index

    @property
    def inputs(self) -> DecisionInputs:
        """Return the current file links and request settings."""

        return self._request.inputs


@dataclass(frozen=True)
class PlannedOutline:
    """The outline's request, with its saved answer when one can be reused.

    Attributes
    ----------
    context
        What the outline's request shows and its answer is checked against, with at
        least one heading unit.
    saved
        The checked original and any matching review, or None when the
        outliner needs a fresh request.
    """

    _keys: tuple[str, str]
    _request: _OutlineRequest
    _sources: Mapping[str, _OutlineSource]
    saved: OutlineAnswerFile | None
    _review_key: str | None = None

    def _bind(self) -> None:
        """Bind a kept review to its owned source before publication."""

        if self.saved is not None and self._review_key is not None:
            publication._outline_origin(
                key=self.saved.fingerprint, previous=self._review_key
            )

    @property
    def _current(self) -> bool:
        """Check that the chosen file already holds every selected outcome."""

        file = self.saved
        if file is None:
            return False
        source = self._sources.get(file.fingerprint)
        return (
            source is not None
            and source.file == file
            and all(source.records)
            and self._review_key in (None, file.fingerprint)
        )

    def _matching_review(
        self, original: OutlineAnswerFile
    ) -> tuple[str | None, PdfAnswerVerification[OutlineVerifierVerdict] | None]:
        """Match the exact proposal, findings and document form the reviewer saw."""

        proposal = prompt_hash(original.answer)
        prompts: dict[bool, str] = {}
        # Prefer the review stored alongside this submission. A new outliner
        # can also return the same proposal after changing its own transport.
        keys = sorted(self._sources, key=lambda key: key != original.fingerprint)
        for key in keys:
            source = self._sources[key]
            review = source.file.verification
            if review is None:
                continue
            record = source.records[1]
            if record is None or record.proposal_sha256 != proposal:
                continue
            as_text = review.pdf_sha256 is None
            if as_text not in prompts:
                shown = review_text(
                    original.answer,
                    failures={c.name: c.failures for c in original.checks},
                )
                prompts[as_text] = self._request._prompt(as_text=as_text, review=shown)
            if prompts[as_text] == record.prompt_sha256:
                return key, review
        return None, None

    def _select(
        self, *, exhausted: list[str], original: OutlineAnswerFile
    ) -> "PlannedOutline | None":
        """Check a proposed correction independently of the original's retries."""

        def check(
            *, answer: OutlineAnswer, attempts: int, correction: bool
        ) -> list[AssemblyCheckResult]:
            """Check either submission against the same headings and references."""

            if not correction:
                return original.checks
            return check_results(
                attempts=attempts,
                failures=run_outline_checks(answer=answer, context=self.context),
            )

        key, review = self._matching_review(original)
        selected = _select_answer(
            check=check,
            check_retries=self._request.assembly.settings.check_retries,
            exhausted_strict=exhausted,
            original=original,
            require_review=False,
            review=review,
            review_matches=review is not None,
        )
        if selected.answer is None:
            return None
        kept = (
            PdfAnswerVerification[OutlineVerifierVerdict].model_validate(
                selected.verification
            )
            if selected.verification is not None
            else None
        )
        checks = original.checks
        if kept is None or not kept.correction_applied:
            checks = [AssemblyCheckResult.model_validate(c) for c in selected.checks]
        file = original.model_copy(update={"checks": checks, "verification": kept})
        return dataclasses.replace(
            self, _review_key=key if kept is not None else None, saved=file
        )

    def _stored(self, *, verify: bool) -> "PlannedOutline":
        """Prefer a complete selection over a producer awaiting review."""

        pending = None
        for as_text, key in zip((False, True), self._keys, strict=True):
            source = self._sources.get(key)
            if source is None or source.file.inputs != self._request._inputs(
                as_text=as_text
            ):
                continue
            producer = source.records[0]
            if not isinstance(producer, _Producer) or producer.prompt_sha256 != key:
                continue
            file = source.file
            checks = check_results(
                attempts=file.attempts,
                failures=mark_kept(
                    failures=run_outline_checks(
                        answer=file.answer, context=self.context
                    ),
                    saved=file.checks,
                ),
            )
            plan = self._select(
                exhausted=producer.exhausted_strict,
                original=file.model_copy(update={"checks": checks}),
            )
            if plan is None:
                continue
            if not _to_send(plan.saved, verify=verify):
                return plan
            pending = pending or plan
        return pending or self

    @property
    def context(self) -> OutlineContext:
        """The headings, navigation and ordered units used to check both answers."""

        return self._request.context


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
    plan, decision_answers, completed = await _ask_breaks_and_chains(
        plan, config=config, model=model, pdf_path=pdf.path
    )
    joined = _join(
        plan.chains,
        chain_answers={key: result.file for key, result in completed.items()},
        containers=plan.containers,
        links=plan.links,
        pages=plan.pages,
    )
    remaining = dataclasses.replace(plan, chains=[], decisions=[])
    if plan.decisions_to_send or plan.chains_to_send:
        remaining = remaining._with_text_requests(joined=joined)
        _select_outline(remaining, folder=config.output_folder)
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
        remaining._plan_writes(config.output_folder)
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
    document = _rebuild(
        plan,
        decision_answers=decision_answers,
        joined=joined,
        outline=outline,
    )
    _log_document(document, chains=len(plan.chains))
    plan._publish_plain(document=document, folder=config.output_folder)
    # A new proposal can match a saved review. A correction can also
    # reopen later windows. Count only the reviews that actually ran.
    return AssemblyResult(
        chains_asked=sum(result.asked for result in completed.values()),
        decisions_asked=len(plan.decisions_to_ask),
        document=document,
        outline_asked=outline_asked,
        plain_asked=sum(
            len(planned.batch.texts) for planned in batches if planned.saved is None
        ),
        reviewed=model.model._reviews() if model is not None else 0,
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

    return [size for planned in plan.chains_to_send for _, size in planned._work]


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
        prompts = planned._request.prompts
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
    prompts = planned._request.pdf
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
                review_chars=None
                if planned.saved is None
                else len(planned.saved.shown),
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
    preview: Mapping[int, BreakFile] | None = None,
    quiet: bool = False,
    survey: PdfSurvey,
) -> AssemblyPlan:
    """Select current break decisions and plan the assembly requests.

    Check the saved decisions and their effects before reusing a document.
    Leave unresolved disagreements open until their decisions and any required
    reviews are complete. Plan the outline and plain versions from the units
    available after applying the selected verdicts. With ``overwrite`` set,
    start without saved answers.

    Parameters
    ----------
    config
        The run's settings.
    pages
        Every page's current page file, in page order.
    preview
        Checked local replacements available during an estimate.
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
    breaks = _read_breaks(
        output_folder=folder, pages=pages, preview=preview if quiet and preview else {}
    )
    inputs = _assembly_inputs(breaks=breaks, config=config, pages=pages, survey=survey)
    saved = _saved_document(folder, quiet=quiet)
    plan = _plan_document(
        breaks=breaks,
        folder=None if config.overwrite else folder,
        inputs=inputs,
        pages=pages,
        previous=_previous_document(
            config=config, pdf_sha256=inputs.pdf_sha256, saved=saved
        ),
        quiet=quiet,
        recorded=False,
        verify=config.verify_assembly,
    )
    if saved is not None and _same_assembly(plan, document=saved):
        if not quiet:
            logger.info("Assembly: {name} reused", name=DOCUMENT_FILE_NAME)
        return dataclasses.replace(plan, saved=saved)
    return plan
