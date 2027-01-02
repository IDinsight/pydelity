"""Projection: the domain schema filled with the document's content.

Projection reads ``document.json`` and ``schema_notes.json``. Each unit of the reading
flow goes where the most specific entry of the notes puts it, and the units of one
top-level section of the outline make up a window, cut when its printed characters
pass half of ``advanced.projection.max_output_tokens``. One projector request fills
the domain schema from its root with each window, each unit's content at the schema
node its entry names. Requests run at once, up to
``advanced.projection.concurrent_requests``.

A window's fingerprint covers the prepared request, including its ID, cut text,
answer form, instructions, model and settings. Local placement and schema checks
run against the selected document and notes. A newly strict failure needs another
answer unless a matching correction passes or the producer exhausted that same
failure. Each accepted answer is saved in ``projection/`` with its retry history.
An interrupted run keeps those answers and asks only for the rest on restart.

While the verifier is on, it reviews each window's answer that no verifier has
reviewed, the saved ones included, and the answer file is written again with the
review and the corrections it sent back. Its correction is used in place of the
answer when it passes every check, and the problems it found are otherwise review
issues.

The kept answers are then merged in window order and written to ``domain.json``,
then ``domain_coverage.json`` lists what ``domain.json`` cites in part or not at all.
Each section it lists a place for, other than a place the notes leave out, is a
``section_uncited`` review issue in ``domain.json``. The same merge and coverage
checks run for inspection and reuse, even when there are no windows or styles
are off. A local change can update both files without a model request. With
``overwrite`` set, the step removes its saved answers before making requests.
"""

# Standard Library
import hashlib
import json
import math

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from functools import cache, cached_property, partial
from importlib.metadata import version
from pathlib import Path

# Third Party Library
from loguru import logger
from pydantic import JsonValue

# Package Library
from pydelity.assembling.assembly import DOCUMENT_FILE_NAME
from pydelity.assembling.evidence import Evidence
from pydelity.assembling.llm import (
    StepModel,
    answer_basis,
    answer_name,
    save_answer,
    save_reviewed,
)
from pydelity.assembling.prompts import submitted_text
from pydelity.assembling.schemas import (
    AnswerRecord,
    AnswerVerification,
    DocumentFile,
    ProjectionCheckResult,
    RejectedCorrection,
    verifier_outcome,
)
from pydelity.config.schemas import Config
from pydelity.costs.budget import WindowRequestSize, estimate_projection
from pydelity.costs.schemas import Job, ProjectionTarget, StepEstimate
from pydelity.errors import ProjectionError, for_display
from pydelity.pipeline.current import Basis, OutputFolder
from pydelity.projecting.agents import PROJECTOR
from pydelity.projecting.decoding import can_publish
from pydelity.projecting.llm import (
    WindowRequest,
    ask_projector,
    verify_window,
)
from pydelity.projecting.merging import (
    coverage_sections,
    merge_answers,
    verbatim_retries,
)
from pydelity.projecting.places import (
    Place,
    Placement,
    document_places,
    make_windows,
    place_furniture,
    place_units,
)
from pydelity.projecting.prompts import (
    PROMPT_VERSION,
    answer_form,
    citation_property,
    projector_instructions,
    verifier_instructions,
    window_request,
)
from pydelity.projecting.schemas import (
    CoverageSection,
    DomainCoverageFile,
    DomainFile,
    DomainInputs,
    ProjectionSettings,
    WindowAnswer,
    WindowAnswerFile,
    WindowInputs,
    WindowVerifierVerdict,
    window_decoder,
)
from pydelity.projecting.validators import ResolvedAnswer, check_results
from pydelity.proposing.domain_schema import SCHEMA_NOTES_FILE_NAME
from pydelity.proposing.schemas import SchemaNotesFile
from pydelity.providers.ledger_model import RequestSignature
from pydelity.review import CheckFailure, ProjectionCheckName, ReviewIssue
from pydelity.schema_versions import (
    DOMAIN_COVERAGE_SCHEMA_VERSION,
    DOMAIN_SCHEMA_VERSION,
    PROJECTION_ANSWER_SCHEMA_VERSION,
)
from pydelity.surveying.schemas import Facts
from pydelity.utils.answers import (
    Submission,
    matching_producer,
    matching_review,
    prove_requests,
    select_file,
)
from pydelity.utils.check_retries import mark_kept
from pydelity.utils.coroutines import run_each, warn
from pydelity.utils.files import answer_file_name, digest, model_bytes
from pydelity.utils.fingerprints import (
    DecoderProof,
    ReviewRecord,
    fingerprint,
    prompt_hash,
)
from pydelity.utils.prompts import PromptPair
from pydelity.utils.text import page_span

# The characters of the answer form of a schema the domain schema has yet to
# propose, for the estimate. The forms of 11 real documents' schemas ran from 13,000
# to 133,000 characters, about 41,000 in the middle.
# Include reading choices and the support fields on each record. The support
# fields added about 7,000 characters at the median of four saved forms.
_TYPICAL_FORM_CHARS = 53_000

# The printed characters of a typical window, for counting windows before
# ``document.json`` exists. A window holds the units of one top-level section of the
# outline. The windows of 11 real documents averaged from 120 to 30,000 printed
# characters a document, about 7,800 in the middle.
_TYPICAL_WINDOW_CHARS = 7_800

# A window answer's kind, the start of its answer file's name.
_WINDOW_KIND = "window"

# Characters of a window's text per printed character, for the estimate before
# ``document.json`` exists. Each unit's line gives its ID, kind, pages and places
# around its text. The windows of 11 real documents gave from 2.2 to 19, about 3.8
# in the middle, before styles. The styled stretches of the test PDFs add from 0 to
# 1.6, about 0.3 in the middle.
_WINDOW_TEXT_CHARS_PER_PRINTED_CHAR = 5

# A window's review, including one whose correction could not be read.
type _WindowReview = AnswerVerification[WindowVerifierVerdict] | RejectedCorrection

# The coverage report's file name in the output folder.
DOMAIN_COVERAGE_FILE_NAME = "domain_coverage.json"

# The filled domain's file name in the output folder.
DOMAIN_FILE_NAME = "domain.json"

# Projection's folder in the output folder, which holds its answer files.
PROJECTION_FOLDER_NAME = "projection"


@dataclass(frozen=True)
class _Projection:
    """One merge and its coverage, computed from the same ordered answers."""

    domain: DomainFile
    coverage: DomainCoverageFile

    def _bases(self, folder: OutputFolder) -> dict[str, Basis]:
        """Describe what both files were made from. Each one also needs the other."""

        contents = {
            DOMAIN_COVERAGE_FILE_NAME: self.coverage,
            DOMAIN_FILE_NAME: self.domain,
        }
        sources = [
            DOCUMENT_FILE_NAME,
            SCHEMA_NOTES_FILE_NAME,
            *(record.file for record in self.domain.answers),
        ]
        links = {name: folder.digest(name) or "" for name in sources}
        return {
            name: Basis(
                key=self.domain.fingerprint,
                links=links
                | {
                    other: digest(model_bytes(model))
                    for other, model in contents.items()
                    if other != name
                },
            )
            for name in contents
        }

    def _held(self, folder: OutputFolder) -> bool:
        """Say whether both files are recorded with the inputs as they are now."""

        return all(
            folder.holds(name, basis) for name, basis in self._bases(folder).items()
        )

    def _matches(self, *, coverage: DomainCoverageFile, domain: DomainFile) -> bool:
        """Compare every saved field except the build time and package stamps."""

        return _same_output(domain, expected=self.domain) and _same_output(
            coverage, expected=self.coverage
        )


def _build_projection(plan: "ProjectionPlan") -> _Projection:
    """Derive values, positions, support, gaps and issues from the kept answers."""

    files = plan.answers
    windows = [planned.request.window for planned in plan.windows]
    schema = plan.notes.domain_schema
    answers = [
        planned.request.resolve(file.kept.value)
        for planned, file in zip(plan.windows, files, strict=True)
    ]
    merged = merge_answers(
        answers,
        places=plan.places,
        schema=schema,
        styles=plan.document.assembly.inputs.styles,
    )
    records: list[AnswerRecord] = []
    issues: list[ReviewIssue] = []
    for planned, answer, answer_file in zip(plan.windows, answers, files, strict=True):
        checks = _kept_checks(answer_file)
        failures = {c.name: c.failures for c in checks}
        record = planned._record(checks=checks, file=answer_file)
        records.append(record)
        issues += [
            *_issues(failures),
            *_verifier_issues(record),
            *_window_uncited(answer),
        ]

    # Coverage is found first, so each section it lists is a review issue.
    sections = coverage_sections(
        plan.document,
        placements=plan.placements,
        places=plan.places,
        support=merged.support,
        windows=windows,
    )
    translation = plan.document.translation
    domain = DomainFile(
        answers=records,
        domain_schema=schema,
        fingerprint=_domain_fingerprint(plan.inputs, files=files),
        inputs=plan.inputs,
        issues=[*issues, *merged.issues, *_section_uncited(sections)],
        objects=merged.objects,
        projected_at=datetime.now(UTC),
        pydelity_version=version("pydelity"),
        schema_source=plan.notes.schema_source,
        schema_version=DOMAIN_SCHEMA_VERSION,
        strings=merged.strings,
        translation_language=None if translation is None else translation.language,
        value=merged.value,
        verified=bool(records)
        and all(record.verification is not None for record in records),
    )
    coverage = DomainCoverageFile(
        conflicts=merged.conflicts,
        domain_fingerprint=domain.fingerprint,
        pydelity_version=version("pydelity"),
        schema_version=DOMAIN_COVERAGE_SCHEMA_VERSION,
        sections=sections,
        support=merged.support,
        verbatim_retries=verbatim_retries(
            [
                (window.id, answer_file)
                for window, answer_file in zip(windows, files, strict=True)
            ]
        ),
    )
    return _Projection(coverage=coverage, domain=domain)


def _check_decoding(
    *,
    attempts: int,
    expected: RequestSignature,
    model: StepModel,
    outcome: WindowAnswer | WindowVerifierVerdict | RejectedCorrection,
    proof: DecoderProof | None,
) -> None:
    """Require this window agent's checks before either answer-file write."""

    verifier = not isinstance(outcome, WindowAnswer)
    agent = "verifier" if verifier else "projector"
    rejected = isinstance(outcome, RejectedCorrection)
    if (
        proof is None
        or proof.agent != agent
        or proof.fingerprint != expected.fingerprint
        or proof.streamed != expected.streamed
        or (rejected and attempts != model.settings.check_retries + 1)
        or proof.rejected != rejected
        or not proof.matches(
            attempts=attempts,
            decoder_sha256=window_decoder(
                model.choice.setting, streamed=proof.streamed, verifier=verifier
            ),
            outcome=outcome.submission() if rejected else outcome,
        )
    ):
        raise for_display(ProjectionError(f"Cannot verify the {agent} response."))


def _correction_matches(
    review: AnswerVerification[WindowVerifierVerdict] | RejectedCorrection,
    *,
    check_retries: int,
) -> bool:
    """Require a readable correction or a checked rejection on the final attempt.

    The request record separately proves the historical decoder and verdict.
    Only the safe description of an unsafe correction can be retained.
    """

    if isinstance(review, RejectedCorrection):
        return review.attempts == check_retries + 1
    corrected = review.verdict.corrected
    return corrected is None or can_publish(corrected)


def _domain_fingerprint(
    inputs: DomainInputs, *, files: Sequence[WindowAnswerFile]
) -> str:
    """Return the shared fingerprint of ``domain.json`` and its coverage report.

    Parameters
    ----------
    inputs
        ``domain.json``'s inputs.
    files
        The window answers in merge order, including any corrections.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the inputs, kept answers, coverage rule
        and both output schema versions.
    """

    return fingerprint(
        inputs.model_dump(mode="json")
        | {
            "coverage_schema_version": DOMAIN_COVERAGE_SCHEMA_VERSION,
            "schema_version": DOMAIN_SCHEMA_VERSION,
            "answers": [
                fingerprint(
                    answer.model_dump(
                        mode="json", exclude={"answered_at", "pydelity_version"}
                    )
                )
                for answer in files
            ],
        }
    )


def _issues(
    failures: dict[ProjectionCheckName, list[CheckFailure]],
) -> list[ReviewIssue]:
    """List the check failures a kept answer still has as review issues.

    Parameters
    ----------
    failures
        Each check's failures on the kept answer.

    Returns
    -------
    list[ReviewIssue]
        One issue per failure, in the order the checks run, with no page and no
        item.
    """

    return [
        ReviewIssue(
            check=name,
            details=failure.details,
            item_id=None,
            left_because=failure.left_because,
            message=failure.message,
            page_index=None,
            step="projection",
        )
        for name, found in failures.items()
        for failure in found
    ]


def _kept_checks(file: WindowAnswerFile) -> list[ProjectionCheckResult]:
    """Use the selected answer's checks and its own attempt count."""

    review = file.verification
    if isinstance(review, AnswerVerification) and review.correction_applied:
        # Selection requires a correction to pass every check.
        return check_results(
            {c.name: [] for c in file.checks}, attempts=review.attempts
        )
    return file.checks


def _log_plan(plan: "ProjectionPlan") -> None:
    """Log how many windows the plan sends and how many it reuses.

    Parameters
    ----------
    plan
        The step's plan, with the saved answers found.
    """

    count = len(plan.windows)
    if not count:
        logger.info("Projection: no unit of the reading flow is placed in the schema")
        return
    asked = sum(planned.saved is None for planned in plan.windows)
    logger.info(
        "Projection: {count} windows, {saved} with saved answers, {asked} to ask for",
        asked=asked,
        count=count,
        saved=count - asked,
    )
    if plan.verify:
        logger.info(
            "Projection: {reviewed} answers for the verifier to review",
            reviewed=len(plan.pending),
        )


def _plan(  # noqa: PLR0913 - what is projected and how much of it is reused
    document: DocumentFile,
    *,
    folder: OutputFolder,
    inputs: DomainInputs,
    notes: SchemaNotesFile,
    quiet: bool,
    reuse: bool,
    verify: bool,
) -> "ProjectionPlan":
    """Place the document, cut its windows and find their saved answers.

    The settings come from ``inputs``, so a run and an inspection build the same
    requests. An empty mapping keeps its settings too.
    """

    instructions, settings = inputs.instructions, inputs.settings
    placements = place_units(document=document, notes=notes)
    furniture = place_furniture(document=document, notes=notes)
    evidence = Evidence(
        document=document,
        placements={p.unit: (p.outcome, p.reason) for p in [*placements, *furniture]},
    )
    schema = notes.domain_schema
    form = answer_form(schema)
    form_sha256 = fingerprint(form)
    citation = citation_property(schema)
    styles = document.assembly.inputs.styles
    system_message = projector_instructions(
        instructions, citation=citation, form=form, styles=styles
    )
    verifier_message = verifier_instructions(
        instructions, citation=citation, form=form, styles=styles
    )
    places = document_places(document=document, evidence=evidence)
    windows = []
    for window in make_windows(
        document=document,
        evidence=evidence,
        furniture=furniture,
        limit=_window_limit(settings.max_output_tokens),
        placements=placements,
    ):
        prompts = window_request(
            evidence=evidence, system_message=system_message, window=window
        )
        window_inputs = WindowInputs(
            answer_form_sha256=form_sha256,
            instructions=instructions,
            model=inputs.model,
            prompt_version=PROMPT_VERSION,
            settings=settings,
            styles=styles,
            text_sha256=_text_sha256(prompts),
        )
        request = WindowRequest(
            pdf_sha256=document.pdf_sha256,
            places=places,
            prompts=prompts,
            recover_obscured=folder.recover_obscured,
            schema=schema,
            styles=styles,
            verifier_instructions=verifier_message,
            window=window,
        )
        signature = request.signature(inputs=window_inputs, review=None)
        windows.append(
            PlannedWindow(
                _producer=signature,
                fingerprint=prompt_hash(
                    PROJECTION_ANSWER_SCHEMA_VERSION,
                    PROMPT_VERSION,
                    signature.fingerprint,
                    signature.prompt_sha256,
                ),
                inputs=window_inputs,
                request=request,
                saved=None,
            )
        )
    return ProjectionPlan(
        coverage=None,
        document=document,
        domain=None,
        inputs=inputs.model_copy(
            update={"windows": [planned.fingerprint for planned in windows]}
        ),
        notes=notes,
        placements=placements,
        places=places,
        verify=verify,
        windows=_with_saved(windows, folder=folder, quiet=quiet) if reuse else windows,
    )


def _preserve_stamps[OutputT: DomainFile | DomainCoverageFile](
    expected: OutputT, *, folder: OutputFolder, name: str
) -> OutputT:
    """Keep an equal member untouched when only its partner needs repair."""

    previous = folder.saved(name, model_type=type(expected))
    if previous is not None and _same_output(previous.model, expected=expected):
        return previous.model
    return expected


def _retain(plan: "ProjectionPlan", *, folder: OutputFolder) -> None:
    """Show unchanged answers and save updated local decisions before the merge."""

    shown = {}
    for planned in plan.windows:
        file = planned.saved
        if file is None or planned.pending(verify=plan.verify):
            continue
        if planned._rewrite:
            name = save_answer(
                file,
                completed={},
                folder=folder,
                label=planned.request.window.id,
                previous=planned._records(),
                step=PROJECTION_FOLDER_NAME,
            )
            logger.info("Projection: wrote {name}", name=name)
        else:
            shown[answer_name(file, step=PROJECTION_FOLDER_NAME)] = answer_basis(file)
    folder.select(shown)


def _same_output(
    saved: DomainFile | DomainCoverageFile,
    *,
    expected: DomainFile | DomainCoverageFile,
) -> bool:
    """Compare JSON types, field contents and list order, including empty lists."""

    excluded = {"pydelity_version"}
    if isinstance(expected, DomainFile):
        excluded.add("projected_at")
    return fingerprint(saved.model_dump(exclude=excluded, mode="json")) == fingerprint(
        expected.model_dump(exclude=excluded, mode="json")
    )


def _saved_answers(
    folder: OutputFolder, *, quiet: bool
) -> dict[str, list[Submission[WindowAnswerFile]]]:
    """Group saved answers and independent reviews by their proven window ID."""

    sources: dict[str, list[Submission[WindowAnswerFile]]] = {}
    for name in folder.answers(folder=PROJECTION_FOLDER_NAME, kind=_WINDOW_KIND):
        found = prove_requests(folder.saved(name, model_type=WindowAnswerFile))
        if found is None:
            if not quiet and folder.damaged(name):
                warn(
                    f"Cannot validate {Path(name).name}. Asking for its answer again.",
                    code="damaged_output",
                    details={"file": name},
                )
            continue
        if found.file.inputs.prompt_version != PROMPT_VERSION:
            continue
        for target in {
            r.target.name
            for r in found.records
            if r is not None and r.target.name is not None
        }:
            sources.setdefault(target, []).append(found)
    return sources


def _saved_pair(plan: "ProjectionPlan", *, folder: OutputFolder) -> _Projection | None:
    """Require a complete published or recoverable pair for this exact selection."""

    if plan.pending or any(window._rewrite for window in plan.windows):
        return None
    domain = folder.saved(DOMAIN_FILE_NAME, model_type=DomainFile)
    if domain is None or domain.model.inputs != plan.inputs:
        return None
    coverage = folder.saved(DOMAIN_COVERAGE_FILE_NAME, model_type=DomainCoverageFile)
    if coverage is None or not plan._built._matches(
        coverage=coverage.model, domain=domain.model
    ):
        return None
    pair = _Projection(coverage=coverage.model, domain=domain.model)
    # New notes can leave every value the same. The files were still made from the
    # earlier notes, so the step merges them again.
    return pair if pair._held(folder) else None


def _section_uncited(sections: Sequence[CoverageSection]) -> list[ReviewIssue]:
    """List each section whose content ``domain.json`` cites in part or not at all.

    Parameters
    ----------
    sections
        The coverage report's sections, from `coverage_sections`.

    Returns
    -------
    list[ReviewIssue]
        One ``section_uncited`` issue for each section that lists a place for a reason
        other than ``left_out``, in the report's order. Its ``details`` give the
        section's heading ``unit``, its ``heading_path``, and those places' IDs and
        sorted pages. It is on the first page of its first such place and names no
        item. Its message names the section by its heading path, or as the text
        before the first heading.
    """

    issues = []
    for section in sections:
        # The domain schema chose to leave out a place the notes leave out.
        listed = [place for place in section.places if place.reason != "left_out"]
        if not listed:
            continue
        pages = sorted({page for place in listed for page in place.pages})
        if section.unit is None:
            name = "the text before the first heading"
        else:
            heading = " > ".join(section.heading_path) or section.unit
            name = f"the section {heading!r}"
        names = list(dict.fromkeys(place.place for place in listed))
        cells = dict.fromkeys(
            place.cell
            for place in listed
            if place.component == "figure_link" and place.cell is not None
        )
        links = f". Check picture links for {', '.join(cells)}" if cells else ""
        count = len(names)
        noun = "1 place" if count == 1 else f"{count} places"
        issues.append(
            ReviewIssue(
                check="section_uncited",
                details={
                    "heading_path": section.heading_path,
                    "pages": pages,
                    "places": names,
                    "details": [
                        place.model_dump(exclude={"text"}, mode="json")
                        for place in listed
                    ],
                    "unit": section.unit,
                },
                item_id=None,
                left_because=None,
                message=(
                    f"section_uncited: domain_coverage.json lists {noun} of {name} "
                    f"{page_span(pages)} that domain.json cites in part or not at all"
                    f"{links}"
                ),
                page_index=listed[0].pages[0] if listed[0].pages else None,
                step="projection",
            )
        )
    return issues


def _settings(config: Config) -> ProjectionSettings:
    """Collect the projection settings that its answers depend on.

    Parameters
    ----------
    config
        The run's settings.

    Returns
    -------
    ProjectionSettings
        The settings.
    """

    settings = config.advanced.projection
    return ProjectionSettings(
        check_retries=settings.check_retries,
        effort=settings.effort,
        max_output_tokens=settings.max_output_tokens,
    )


def _verifier_issues(record: AnswerRecord) -> list[ReviewIssue]:
    """List the problems the verifier found in an answer, when no correction fixed them.

    Parameters
    ----------
    record
        The answer's record, with its review.

    Returns
    -------
    list[ReviewIssue]
        One ``verifier`` issue per problem, in the verdict's order, when the
        verifier found problems and its correction is not used, or nothing. Each
        issue's ``details`` give the answer file, its kind, the window and the
        problem's ref.
    """

    verification = record.verification
    if verification is None or verification.correction_applied:
        return []
    explanation = ""
    if isinstance(verification, RejectedCorrection):
        rejection = verification.rejected_correction
        explanation = (
            f" The correction was rejected because {rejection.reason} "
            f"at {rejection.location}."
        )
    return [
        ReviewIssue(
            check="verifier",
            details={
                "file": record.file,
                "kind": record.kind,
                "ref": problem.ref,
                "window": record.target,
            },
            item_id=None,
            left_because=None,
            message=f"verifier: {problem.description}{explanation}",
            page_index=None,
            step="projection",
        )
        for problem in verification.problems
    ]


def _text_sha256(prompts: PromptPair) -> str:
    """Hash the complete user message, including the window's name."""

    return f"sha256:{hashlib.sha256(prompts.user_message.encode('utf-8')).hexdigest()}"


def _window_limit(max_output_tokens: int) -> int:
    """Give the most printed characters a window holds, unless it is one unit.

    Parameters
    ----------
    max_output_tokens
        The output limit for each projection answer.

    Returns
    -------
    int
        Half of projection's ``max_output_tokens``, since an answer repeats its
        window's text with the structure around it.
    """

    return max_output_tokens // 2


def _window_uncited(answer: ResolvedAnswer) -> list[ReviewIssue]:
    """List a kept answer that cites none of its window's units.

    Parameters
    ----------
    answer
        The kept answer with its sources.

    Returns
    -------
    list[ReviewIssue]
        A ``window_uncited`` issue naming the window and its units, when no place the
        answer cites is one of the window's units or inside one, else nothing.
    """

    if answer.cites_window():
        return []
    window = answer.window
    count = len(window.units)
    noun = "unit" if count == 1 else f"{count} units"
    return [
        ReviewIssue(
            check="window_uncited",
            details={"places": list(window.units), "window": window.id},
            item_id=None,
            left_because=None,
            message=(
                f"window_uncited: the answer for {window.id} cites no place in the "
                f"window's {noun}"
            ),
            page_index=None,
            step="projection",
        )
    ]


def _with_saved(
    windows: Sequence["PlannedWindow"], *, folder: OutputFolder, quiet: bool
) -> list["PlannedWindow"]:
    """Give each window its saved answer, trying the one saved under its name first."""

    sources = _saved_answers(folder, quiet=quiet)
    selected = []
    for planned in windows:
        matches = sources.get(planned.request.window.id, [])
        matches.sort(key=lambda source: source.file.fingerprint != planned.fingerprint)
        selected.append(replace(planned, _sources=tuple(matches))._stored())
    return selected


def _write_outputs(
    plan: "ProjectionPlan", *, folder: OutputFolder
) -> tuple[DomainFile, DomainCoverageFile]:
    """Publish the complete pair after the selected answers are saved."""

    built = plan._built
    pair = _Projection(
        coverage=_preserve_stamps(
            built.coverage, folder=folder, name=DOMAIN_COVERAGE_FILE_NAME
        ),
        domain=_preserve_stamps(built.domain, folder=folder, name=DOMAIN_FILE_NAME),
    )
    bases = pair._bases(folder)
    folder.save_pair(
        {
            DOMAIN_FILE_NAME: (pair.domain, bases[DOMAIN_FILE_NAME]),
            DOMAIN_COVERAGE_FILE_NAME: (
                pair.coverage,
                bases[DOMAIN_COVERAGE_FILE_NAME],
            ),
        }
    )
    logger.info(
        "Projection: published {domain} and {coverage}",
        coverage=DOMAIN_COVERAGE_FILE_NAME,
        domain=DOMAIN_FILE_NAME,
    )
    return pair.domain, pair.coverage


@dataclass(frozen=True)
class PlannedWindow:
    """A window to send, or the saved answer that fills it.

    Attributes
    ----------
    fingerprint
        The ``sha256:`` fingerprint of the window's answer file for ``inputs``.
    inputs
        What the window's answer depends on.
    request
        The window's request, and what its answers are checked against.
    saved
        The eligible answer or ``None`` when the producer is needed.
    """

    fingerprint: str
    inputs: WindowInputs
    request: WindowRequest
    saved: WindowAnswerFile | None
    _producer: RequestSignature
    _reviewed: Submission[WindowAnswerFile] | None = None
    _rewrite: bool = False
    _sources: tuple[Submission[WindowAnswerFile], ...] = ()

    def _matching_review(
        self, original: WindowAnswerFile
    ) -> tuple[Submission[WindowAnswerFile], _WindowReview] | None:
        """Match the actual proposal, shown failures, verifier prompt and transport."""

        @cache
        def expected() -> RequestSignature:
            """Show the reviewer this answer with its current findings."""

            return self.request.signature(
                inputs=self.inputs, review=submitted_text(original)
            )

        retries = self.inputs.settings.check_retries
        return matching_review(
            answer=original.answer,
            check_retries=retries,
            matches=lambda record, review: (
                record.fingerprint == expected().fingerprint
                and record.repeats(prompt_sha256=expected().prompt_sha256)
                and _correction_matches(review, check_retries=retries)
            ),
            sources=(
                (source, source.reviewer, source.file.verification)
                for source in self._sources
            ),
        )

    def _record(
        self, *, checks: list[ProjectionCheckResult], file: WindowAnswerFile
    ) -> AnswerRecord:
        """Describe this window's selected answer in the domain."""

        return AnswerRecord(
            checks=[*checks],
            file=answer_name(file, step=PROJECTION_FOLDER_NAME),
            kind=_WINDOW_KIND,
            page_index=None,
            target=self.request.window.id,
            verification=verifier_outcome(file.verification),
        )

    def _records(self) -> list[ReviewRecord]:
        """List the saved requests behind the answer and the review it keeps."""

        records = [
            source.producer
            for source in self._sources
            if source.file.fingerprint == self.fingerprint
        ]
        if self._reviewed is not None:
            records.append(self._reviewed.reviewer)
        return [record for record in records if record is not None]

    def _select(
        self, *, exhausted: list[str], original: WindowAnswerFile
    ) -> "PlannedWindow | None":
        """Select a passing correction or a producer eligible on its own evidence."""

        def check(
            *, answer: WindowAnswer, attempts: int
        ) -> list[ProjectionCheckResult]:
            """Check a correction separately from the already checked proposal."""

            return check_results(self.request.checks(answer.value), attempts=attempts)

        source, review = self._matching_review(original) or (None, None)
        # A correction that could not be read cannot replace the original.
        rejected = review if isinstance(review, RejectedCorrection) else None
        file = select_file(
            check=check,
            check_retries=self.inputs.settings.check_retries,
            exhausted_strict=exhausted,
            original=original,
            review=None if isinstance(review, RejectedCorrection) else review,
        )
        if file is None:
            return None
        sent = [item for item in original.sent_back if item.agent == "projector"]
        if source is not None:
            sent.extend(
                item for item in source.file.sent_back if item.agent == "verifier"
            )
        file = file.model_copy(
            update={"sent_back": sent, "verification": rejected or file.verification}
        )
        return replace(self, _reviewed=source, saved=file)

    def _stored(self) -> "PlannedWindow":
        """Apply current placement and schema checks before counting pending work."""

        for source in self._sources:
            file = source.file
            producer = matching_producer(
                source.producer, prompt_sha256=self._producer.prompt_sha256
            )
            if (
                producer is None
                or producer.fingerprint != self._producer.fingerprint
                or file.fingerprint != self.fingerprint
                or file.inputs != self.inputs
                or not can_publish(file.answer)
            ):
                continue
            checks = check_results(
                attempts=file.attempts,
                failures=mark_kept(
                    failures=self.request.checks(file.answer.value), saved=file.checks
                ),
            )
            plan = self._select(
                exhausted=producer.exhausted_strict,
                original=file.model_copy(update={"checks": checks}),
            )
            if plan is None:
                return self
            rewrite = (
                not all(source.records)
                or plan._reviewed not in (None, source)
                or prompt_hash(plan.saved) != prompt_hash(file)
            )
            return replace(plan, _rewrite=rewrite)
        return self

    def pending(self, *, verify: bool) -> bool:
        """Tell whether the answer, or the review the step requires, is missing."""

        return self.saved is None or (verify and self.saved.verification is None)

    def size(self, *, answer_format: str, verdict_format: str) -> WindowRequestSize:
        """Measure the window's request, or the review of its saved answer.

        The shared part is the instructions and the answer format, and the window's
        own part its text.

        Parameters
        ----------
        answer_format
            The JSON Schema of the projector's answer.
        verdict_format
            The JSON Schema of the verifier's verdict.

        Returns
        -------
        WindowRequestSize
            The size, answered when only the verifier's review is to be sent.
        """

        request, saved = self.request, self.saved
        instructions = request.prompts.system_message
        verifier = request.verifier_instructions
        return WindowRequestSize(
            answered=saved is not None,
            job=Job(
                agent=PROJECTOR,
                step="projection",
                target=ProjectionTarget(request.window.id),
            ),
            own_chars=len(request.prompts.user_message),
            printed_chars=request.window.chars,
            prompt_sha256=prompt_hash(instructions, answer_format),
            review_chars=None if saved is None else len(submitted_text(saved)),
            shared_chars=len(instructions) + len(answer_format),
            verification_fingerprint=prompt_hash(verifier, verdict_format),
            verifier_chars=len(verifier) + len(verdict_format),
        )

    async def write(self, *, model: StepModel, verify: bool) -> "PlannedWindow":
        """Ask for the window's answer unless it is saved, and save it with its review.

        Parameters
        ----------
        model
            Projection's model and settings.
        verify
            Whether projection's verifier is on.

        Returns
        -------
        PlannedWindow
            The window, with the new or reviewed answer file as ``saved``.

        Raises
        ------
        ProjectionError
            If a request gives no usable answer, or its checks cannot be verified.
        """

        request = self.request
        planned, file = self, self.saved
        if file is None:
            accepted = await ask_projector(request, model=model)
            _check_decoding(
                attempts=accepted.attempts,
                expected=self._producer,
                model=model,
                outcome=accepted.answer,
                proof=accepted.decoder,
            )
            # Only the actual replacement and its own failures can match an old review.
            selected = self._select(
                exhausted=accepted.exhausted_strict,
                original=accepted.file(
                    WindowAnswerFile,
                    fingerprint=self.fingerprint,
                    inputs=self.inputs,
                    kind=_WINDOW_KIND,
                    results=check_results,
                    schema_version=PROJECTION_ANSWER_SCHEMA_VERSION,
                    sent_back=accepted.sent_back,
                ),
            )
            if selected is None or selected.saved is None:
                raise for_display(
                    ProjectionError("Cannot verify the projector checks.")
                )
            planned, file = selected, selected.saved

        async def review(file: WindowAnswerFile) -> WindowAnswerFile:
            """Ask the verifier about the answer, and check how its verdict was read."""

            shown = submitted_text(file)
            reviewed = await verify_window(
                request, answer=file.answer, model=model, shown=shown
            )
            verification = reviewed.verification
            _check_decoding(
                attempts=verification.attempts,
                expected=request.signature(inputs=self.inputs, review=shown),
                model=model,
                outcome=verification
                if isinstance(verification, RejectedCorrection)
                else verification.verdict,
                proof=reviewed.decoder,
            )
            return file.model_copy(
                update={
                    "sent_back": [*file.sent_back, *reviewed.sent_back],
                    "verification": verification,
                }
            )

        file = await save_reviewed(
            file,
            fresh=self.saved is None,
            label=request.window.id,
            model=model,
            previous=planned._records(),
            review=review,
            target=ProjectionTarget(request.window.id),
            verify=verify,
        )
        logger.info(
            "Projection: wrote {name}",
            name=answer_name(file, step=PROJECTION_FOLDER_NAME),
        )
        return replace(planned, saved=file)


@dataclass(frozen=True)
class ProjectionPlan:
    """What projection reuses, and which windows it asks about, before it asks.

    Attributes
    ----------
    coverage
        The coverage report, when it is used as it is with ``domain``, else
        ``None``.
    document
        The document, as ``document.json`` holds it.
    domain
        The filled domain, when ``domain.json`` is current and is used as it is,
        else ``None``.
    inputs
        What ``domain.json`` depends on.
    notes
        The notes, as ``schema_notes.json`` holds them.
    placements
        Where each unit of the reading flow goes, in reading order.
    places
        Every place of ``document.json``, by reference.
    verify
        Whether projection's verifier is on.
    windows
        Each window, in window order.
    """

    coverage: DomainCoverageFile | None
    document: DocumentFile
    domain: DomainFile | None
    inputs: DomainInputs
    notes: SchemaNotesFile
    placements: list[Placement]
    places: dict[str, Place]
    verify: bool
    windows: list[PlannedWindow]

    @cached_property
    def _built(self) -> _Projection:
        """Merge the kept answers and find what the result leaves out."""

        return _build_projection(self)

    @property
    def answers(self) -> list[WindowAnswerFile]:
        """The windows' answers so far, in window order."""

        return [window.saved for window in self.windows if window.saved is not None]

    @property
    def asks_answer(self) -> bool:
        """Whether a window's answer is to be asked for."""

        return any(planned.saved is None for planned in self.pending)

    @property
    def asks_model(self) -> bool:
        """Whether a request is planned: for an answer, or for the verifier's review.

        While the verifier is on, new answers and saved ones no verifier reviewed are
        reviewed.
        """

        return bool(self.pending)

    def estimate(self, config: Config) -> StepEstimate:
        """Estimate the requests for every window with an answer or a review to ask for.

        Parameters
        ----------
        config
            The run's settings.

        Returns
        -------
        StepEstimate
            The step's estimate.
        """

        size = partial(
            PlannedWindow.size,
            answer_format=json.dumps(WindowAnswer.model_json_schema()),
            verdict_format=json.dumps(WindowVerifierVerdict.model_json_schema()),
        )
        return estimate_projection(
            config=config, windows=[size(planned) for planned in self.pending]
        )

    @property
    def pending(self) -> list[PlannedWindow]:
        """The windows a request is planned for, in window order.

        A window with no saved answer is asked for, and while the verifier is on, a
        saved answer no verifier reviewed is reviewed. None is pending when
        ``domain.json`` is used as it is.
        """

        return [
            planned for planned in self.windows if planned.pending(verify=self.verify)
        ]

    def plan_writes(self, folder: OutputFolder) -> None:
        """Check where each answer goes before anything is sent.

        Parameters
        ----------
        folder
            The output folder.

        Raises
        ------
        OutputError
            If pydelity did not write a file that an answer would replace.
        """

        for planned in self.pending:
            name = answer_file_name(fingerprint=planned.fingerprint, kind=_WINDOW_KIND)
            folder.plan_write(f"{PROJECTION_FOLDER_NAME}/{name}")

    @property
    def reused(self) -> bool:
        """Whether ``domain.json`` and the coverage report are used as they are."""

        return self.domain is not None

    def show(self, folder: OutputFolder) -> None:
        """Show both outputs with their answers, or hide them until they are made again.

        Parameters
        ----------
        folder
            The output folder.
        """

        if self.domain is None or self.coverage is None:
            folder.withdraw([DOMAIN_COVERAGE_FILE_NAME, DOMAIN_FILE_NAME])
            return
        _retain(self, folder=folder)
        folder.select(
            _Projection(coverage=self.coverage, domain=self.domain)._bases(folder)
        )


@dataclass(frozen=True)
class ProjectionResult:
    """The outputs projection wrote or reused, and whether it asked the model.

    Attributes
    ----------
    asked
        Whether the model was asked anything: for a window's answer, or for the
        verifier's review.
    coverage
        The coverage report.
    domain
        The filled domain.
    reviewed
        How many windows received a new verdict.
    """

    asked: bool
    coverage: DomainCoverageFile
    domain: DomainFile
    reviewed: int


def current_projection(
    document: DocumentFile, *, folder: OutputFolder, notes: SchemaNotesFile
) -> tuple[DomainFile, DomainCoverageFile] | None:
    """Return the saved outputs if they still follow from the document and notes.

    Parameters
    ----------
    document
        The folder's document.
    folder
        The output folder.
    notes
        The folder's notes.

    Returns
    -------
    tuple[DomainFile, DomainCoverageFile] | None
        The filled domain and its coverage report, or ``None`` when either one is
        missing or no longer current.
    """

    saved = folder.saved(DOMAIN_FILE_NAME, model_type=DomainFile)
    report = folder.saved(DOMAIN_COVERAGE_FILE_NAME, model_type=DomainCoverageFile)
    if saved is None or report is None:
        return None
    pair = _Projection(coverage=report.model, domain=saved.model)
    plan = _plan(
        document,
        folder=folder,
        inputs=saved.model.inputs.model_copy(
            update={
                "document_sha256": folder.digest(DOCUMENT_FILE_NAME) or "",
                "notes_fingerprint": notes.fingerprint,
                "prompt_version": PROMPT_VERSION,
            }
        ),
        notes=notes,
        quiet=True,
        reuse=True,
        verify=saved.model.verified,
    )
    if (
        plan.inputs != saved.model.inputs
        or plan.pending
        or any(window._rewrite for window in plan.windows)
        or not plan._built._matches(coverage=pair.coverage, domain=pair.domain)
        or not pair._held(folder)
    ):
        return None
    return pair.domain, pair.coverage


async def make_projection(
    plan: ProjectionPlan,
    *,
    config: Config,
    folder: OutputFolder,
    model: StepModel | None,
) -> ProjectionResult:
    """Ask for the windows' answers that are not saved, then write the outputs.

    With ``overwrite`` set, ``projection/`` is emptied first. Windows are asked at
    once, up to projection's ``concurrent_requests``, and each answer file is saved
    as soon as its answer is accepted, and again after the verifier's review. The
    kept answers are then merged into ``domain.json``, and the coverage report is
    written to ``domain_coverage.json``.

    Parameters
    ----------
    plan
        The step's plan.
    config
        The run's settings.
    folder
        The output folder.
    model
        Projection's model and settings, or ``None`` when the plan asks nothing.

    Returns
    -------
    ProjectionResult
        The outputs, written or reused, and whether the model was asked.

    Raises
    ------
    ProjectionError
        If the model or the verifier refuses, runs out of output tokens, or never
        gives a usable answer for a window.
    ProviderError
        If a request fails after the provider retries.
    RuntimeError
        If the plan asks the model and ``model`` is ``None``.
    """

    if plan.domain is not None and plan.coverage is not None:
        return ProjectionResult(
            asked=False, coverage=plan.coverage, domain=plan.domain, reviewed=0
        )

    if config.overwrite:
        for name in folder.clear_answers(PROJECTION_FOLDER_NAME):
            logger.debug("Removed {path}, for overwrite", path=folder.folder / name)
    _retain(plan, folder=folder)
    pending = plan.pending
    if pending:
        if model is None:
            raise RuntimeError("projection's requests need a model")
        answered = await run_each(
            partial(PlannedWindow.write, model=model, verify=plan.verify),
            items=pending,
            limit=model.concurrent_requests,
        )
        written = {planned.fingerprint: planned for planned in answered}
        plan = replace(
            plan,
            windows=[
                written.get(window.fingerprint, window) for window in plan.windows
            ],
        )

    domain, coverage = _write_outputs(plan, folder=folder)
    return ProjectionResult(
        asked=bool(pending),
        coverage=coverage,
        domain=domain,
        reviewed=model.model.reviews() if model is not None else 0,
    )


def plan_projection(
    document: DocumentFile,
    *,
    config: Config,
    folder: OutputFolder,
    notes: SchemaNotesFile,
    quiet: bool = False,
) -> ProjectionPlan:
    """Plan projection: reuse its outputs, or find the windows' answers to write them.

    Unless ``overwrite`` is set, each window can reuse a saved answer for its
    inputs. Reuse requires the complete domain and coverage report to match
    the local reconstruction, including every required review.

    Parameters
    ----------
    document
        The document, as ``document.json`` in the output folder holds it.
    config
        The run's settings.
    folder
        The output folder.
    notes
        The notes, as ``schema_notes.json`` holds them.
    quiet
        Whether to leave out the warnings and log lines, for the cost estimate.

    Returns
    -------
    ProjectionPlan
        The plan.
    """

    # An estimate can come before the document is saved, or replace a hidden one.
    document_sha256 = (
        digest(model_bytes(document))
        if quiet
        else folder.digest(DOCUMENT_FILE_NAME) or ""
    )
    plan = _plan(
        document,
        folder=folder,
        inputs=DomainInputs(
            document_sha256=document_sha256,
            instructions=config.advanced.projection.instructions,
            model=config.projection_model.setting,
            notes_fingerprint=notes.fingerprint,
            prompt_version=PROMPT_VERSION,
            settings=_settings(config),
            windows=[],
        ),
        notes=notes,
        quiet=quiet,
        reuse=not config.overwrite,
        verify=config.verify_projection,
    )
    if not config.overwrite:
        pair = _saved_pair(plan, folder=folder)
        if pair is not None:
            if not quiet:
                logger.info("Projection: {name} reused", name=DOMAIN_FILE_NAME)
            return replace(plan, coverage=pair.coverage, domain=pair.domain)

    if not quiet:
        _log_plan(plan)
    return plan


def window_request_sizes_before_notes(
    *,
    config: Config,
    document: DocumentFile | None,
    facts: Facts,
    schema: Mapping[str, JsonValue] | None,
) -> list[WindowRequestSize]:
    """Size projection's requests before ``schema_notes.json`` exists.

    With ``document.json``, the windows are made by the window rules, with every unit
    of the reading flow placed and no page furniture sent, and each window's text is
    measured. Before it exists, the text layer's printed characters are split into
    windows of about `_TYPICAL_WINDOW_CHARS` each, and a window's text is counted as
    `_WINDOW_TEXT_CHARS_PER_PRINTED_CHAR` characters for each printed one. The answer
    form is the given schema's, or `_TYPICAL_FORM_CHARS` long when the domain schema
    is to propose one.

    Parameters
    ----------
    config
        The run's settings.
    document
        The document, when ``document.json`` exists, else ``None``.
    facts
        The measured facts, for each page's text-layer characters.
    schema
        The user's schema or the edited proposal, or ``None`` when the domain schema
        is to propose one.

    Returns
    -------
    list[WindowRequestSize]
        One size per expected window, at least one before ``document.json`` exists,
        and none for a document with no unit in its reading flow.
    """

    # An edited or supplied schema already determines both shared prefixes.
    # Only the placement of units and furniture still depends on the mapping.
    citation = citation_property({} if schema is None else schema)
    form = {} if schema is None else answer_form(schema)
    extra = _TYPICAL_FORM_CHARS if schema is None else 0
    styles = config.styles if document is None else document.assembly.inputs.styles
    instructions = config.advanced.projection.instructions
    projector = projector_instructions(
        instructions, citation=citation, form=form, styles=styles
    )
    verifier = verifier_instructions(
        instructions, citation=citation, form=form, styles=styles
    )
    answer_format = json.dumps(WindowAnswer.model_json_schema())
    verdict_format = json.dumps(WindowVerifierVerdict.model_json_schema())
    prefix = WindowRequestSize(
        answered=False,
        own_chars=0,
        printed_chars=0,
        prompt_sha256=None if schema is None else prompt_hash(projector, answer_format),
        shared_chars=len(projector) + len(answer_format) + extra,
        verification_fingerprint=None
        if schema is None
        else prompt_hash(verifier, verdict_format),
        verifier_chars=len(verifier) + len(verdict_format) + extra,
    )
    if document is None:
        printed = sum(page.text.chars for page in facts.pages)
        count = max(1, math.ceil(printed / _TYPICAL_WINDOW_CHARS))
        share = math.ceil(printed / count)
        return [
            replace(
                prefix,
                own_chars=share * _WINDOW_TEXT_CHARS_PER_PRINTED_CHAR
                # Allow for links, short readings, box paths and placement reasons.
                + math.ceil(1_200 * len(facts.pages) / count),
                printed_chars=share,
            )
            for _ in range(count)
        ]
    placements = [
        Placement(outcome="placed", path=None, reason=None, section=None, unit=unit.id)
        for unit in document.units
    ]
    evidence = Evidence(
        document, placements={p.unit: (p.outcome, p.reason) for p in placements}
    )
    return [
        replace(
            prefix,
            own_chars=len(
                window_request(
                    window, evidence=evidence, system_message=""
                ).user_message
            ),
            printed_chars=window.chars,
        )
        for window in make_windows(
            document,
            evidence=evidence,
            furniture=[],
            limit=_window_limit(config.advanced.projection.max_output_tokens),
            placements=placements,
        )
    ]
