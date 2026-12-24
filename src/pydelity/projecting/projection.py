"""Projection: the domain schema filled with the document's content.

Projection reads ``document.json`` and ``schema_notes.json``. Each unit of the reading
flow goes where the most specific entry of the notes puts it, and the units of one
top-level section of the outline make up a window, cut when its printed characters
pass half of ``advanced.projection.max_output_tokens``. One projector request fills
the domain schema from its root with each window, each unit's content at the schema
node its entry names. Requests run at once, up to
``advanced.projection.concurrent_requests``.

A window's answer fingerprint covers its name, context, ordered units, schema nodes
and printed text. It includes the answer form, instructions, model, settings,
prompt version, decoder and checks. New translations or plain versions reuse
every answer, while a changed unit, schema or
setting asks again only for the windows it touches. Each answer is saved in
``projection/`` as soon as it is accepted, with each answer sent back for failing a
check. An interrupted run keeps the answers it got, and the next run asks only for
the rest.

While the verifier is on, it reviews each window's answer that no verifier has
reviewed, the saved ones included, and the answer file is written again with the
review and the corrections it sent back. Its correction is used in place of the
answer when it passes every check, and the problems it found are otherwise review
issues.

The kept answers are then merged in window order and written to ``domain.json``,
then ``domain_coverage.json`` lists what ``domain.json`` cites in part or not at all.
Each section it lists a place for, other than a place the notes leave out, is a
``section_uncited`` review issue in ``domain.json``. Reuse requires a matching
fingerprint and coverage report and, while the verifier is on, a review for
every answer. With styles enabled, projection also compares the saved strings
with a fresh merge of the kept answers. A change to style mapping alone rewrites
the outputs without a model request. ``domain.json``'s fingerprint covers
``document.json``'s bytes, so a new translation or plain version writes both again
from the saved answers, with no request. With ``overwrite`` set, the step removes
its saved answers before making requests.
"""

# Standard Library
import asyncio
import hashlib
import json
import math

from collections.abc import Coroutine, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

# Third Party Library
from loguru import logger
from pydantic import JsonValue

# Package Library
from pydelity.assembling.assembly import DOCUMENT_FILE_NAME
from pydelity.assembling.evidence import Evidence
from pydelity.assembling.llm import StepModel
from pydelity.assembling.prompts import review_text
from pydelity.assembling.schemas import (
    AnswerRecord,
    AnswerVerification,
    DocumentFile,
    RejectedCorrection,
    VerifierOutcome,
)
from pydelity.config.schemas import Config
from pydelity.costs.budget import WindowRequestSize
from pydelity.errors import OutputError, ProjectionError
from pydelity.pipeline import current as publication
from pydelity.projecting.decoding import can_publish, projection_rules
from pydelity.projecting.llm import (
    WindowRequest,
    _verification,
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
    Window,
    document_places,
    local_places,
    make_windows,
    place_furniture,
    place_units,
)
from pydelity.projecting.prompts import (
    PROMPT_VERSION,
    answer_form,
    citation_property,
    projector_instructions,
    support_property,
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
)
from pydelity.projecting.support import contributions
from pydelity.projecting.validators import check_results, walk_answer
from pydelity.proposing.schemas import SchemaNotesFile
from pydelity.review import CheckFailure, ProjectionCheckName, ReviewIssue
from pydelity.schema_versions import (
    DOMAIN_COVERAGE_SCHEMA_VERSION,
    DOMAIN_SCHEMA_VERSION,
    PROJECTION_ANSWER_SCHEMA_VERSION,
)
from pydelity.surveying.schemas import Facts
from pydelity.utils.answers import (
    _DecoderProof,
    answer_file_name,
    clear_answers,
    load_answers,
    save_answer,
)
from pydelity.utils.check_retries import mark_kept
from pydelity.utils.coroutines import warn
from pydelity.utils.files import load_model
from pydelity.utils.fingerprints import fingerprint, prompt_hash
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

# The coverage report's file name in the output folder.
DOMAIN_COVERAGE_FILE_NAME = "domain_coverage.json"

# The filled domain's file name in the output folder.
DOMAIN_FILE_NAME = "domain.json"

# Projection's folder in the output folder, which holds its answer files.
PROJECTION_FOLDER_NAME = "projection"


class _MappedWindows:
    """Place the document and build the windows for execution or inspection."""

    def __init__(
        self,
        *,
        document: DocumentFile,
        instructions: str | None,
        model: str,
        notes: SchemaNotesFile,
        settings: ProjectionSettings,
    ) -> None:
        """Build the same requests when planning a run and inspecting its output."""

        self.placements = place_units(document=document, notes=notes)
        furniture = place_furniture(document=document, notes=notes)
        self.by_unit = {p.unit: p for p in [*self.placements, *furniture]}
        self.evidence = Evidence(
            document=document,
            placements={key: (p.outcome, p.reason) for key, p in self.by_unit.items()},
        )
        windows = make_windows(
            document=document,
            evidence=self.evidence,
            furniture=furniture,
            limit=_window_limit(settings.max_output_tokens),
            placements=self.placements,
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
        publication.reviewer(
            folder=PROJECTION_FOLDER_NAME,
            rules=prompt_hash(
                verifier_message, projection_rules(model, streamed=True, verifier=True)
            ),
        )
        self.places = document_places(document=document, evidence=self.evidence)
        self.windows: list[PlannedWindow] = []
        for window in windows:
            prompts = window_request(
                evidence=self.evidence,
                system_message=system_message,
                window=window,
            )
            window_inputs = WindowInputs(
                answer_form_sha256=form_sha256,
                instructions=instructions,
                model=model,
                prompt_version=PROMPT_VERSION,
                settings=settings,
                styles=styles,
                text_sha256=_text_sha256(prompts),
            )
            request = WindowRequest(
                places=self.places,
                prompts=prompts,
                schema=schema,
                verifier_instructions=verifier_message,
                window=window,
            )
            self.windows.append(
                PlannedWindow(
                    fingerprint=_answer_fingerprint(
                        inputs=window_inputs, placements=self.by_unit, request=request
                    ),
                    inputs=window_inputs,
                    request=request,
                    saved=None,
                )
            )


def _answer_fingerprint(
    inputs: WindowInputs, *, placements: Mapping[str, Placement], request: WindowRequest
) -> str:
    """Return the fingerprint of what a window's answer file depends on.

    Parameters
    ----------
    inputs
        The answer's inputs.
    placements
        The mapping of units to schema locations.
    request
        The window and its prepared prompts, including each visible entry's marker.

    Returns
    -------
    str
        The fingerprint of the request, decoder and validation rules.
    """

    window = request.window
    # Context lines precede the window in the prompt. An ordinary quote can
    # span both and follows their relative order in the document.
    members = sorted(
        (*window.context, *window.units), key=lambda key: request.places[key].position
    )
    return publication.request(
        inputs=projection_rules(inputs.model, streamed=True, verifier=False),
        prompt=prompt_hash(
            inputs,
            PROJECTION_ANSWER_SCHEMA_VERSION,
            request.prompts,
            request.schema,
            window,
            [(unit, placements.get(unit)) for unit in members],
        ),
    )


async def _answer_window(
    planned: "PlannedWindow", *, folder: Path, model: StepModel, verify: bool
) -> WindowAnswerFile:
    """Ask for a window's answer when none is saved, and its review when one is due.

    Parameters
    ----------
    planned
        The window.
    folder
        Projection's folder in the output folder.
    model
        Projection's model and settings.
    verify
        Whether projection's verifier is on.

    Returns
    -------
    WindowAnswerFile
        The answer file, saved in ``projection/`` after each request.
    """

    answer_file = planned.saved
    if answer_file is None:
        result = await ask_projector(planned.request, model=model)
        _check_decoding(
            attempts=result.attempts,
            model=model,
            outcome=result.answer,
            proof=result.decoder,
        )
        answer_file = WindowAnswerFile(
            answer=result.answer,
            answered_at=datetime.now(UTC),
            attempts=result.attempts,
            checks=check_results(result.failures, attempts=result.attempts),
            fingerprint=planned.fingerprint,
            inputs=planned.inputs,
            kind=_WINDOW_KIND,
            pydelity_version=version("pydelity"),
            schema_version=PROJECTION_ANSWER_SCHEMA_VERSION,
            sent_back=result.sent_back,
            verification=None,
        )
        _write_answer(answer_file, folder=folder)
    if verify and answer_file.verification is None:
        review = await verify_window(
            planned.request, answer=answer_file.answer, model=model
        )
        verification = review.verification
        _check_decoding(
            attempts=verification.attempts,
            model=model,
            outcome=verification
            if isinstance(verification, RejectedCorrection)
            else verification.verdict,
            proof=review.decoder,
        )
        answer_file = answer_file.model_copy(
            update={
                "sent_back": [*answer_file.sent_back, *review.sent_back],
                "verification": review.verification,
            }
        )
        _write_answer(answer_file, folder=folder)
    return answer_file


def _check_decoding(
    *,
    attempts: int,
    model: StepModel,
    outcome: WindowAnswer | WindowVerifierVerdict | RejectedCorrection,
    proof: _DecoderProof | None,
) -> None:
    """Require this window agent's checks before either answer-file write."""

    verifier = not isinstance(outcome, WindowAnswer)
    agent = "verifier" if verifier else "projector"
    if (
        proof is None
        or proof.agent != agent
        or proof.rejected != isinstance(outcome, RejectedCorrection)
        or not proof._matches(
            attempts=attempts,
            decoder_sha256=projection_rules(
                model.choice.setting, streamed=proof.streamed, verifier=verifier
            )["decoder_sha256"],
            outcome=outcome,
        )
    ):
        raise ProjectionError(f"Cannot verify the {agent} response.")._for_display()


def _correction_matches(
    review: AnswerVerification[WindowVerifierVerdict], *, request: WindowRequest
) -> bool:
    """Check that the same correction still gives the recorded review outcome."""

    correction = review.verdict.corrected
    if correction is not None and not can_publish(correction):
        return False
    failures = (
        mark_kept(request.checks(correction.value), saved=review.correction_failures)
        if correction is not None
        else {}
    )
    return review == _verification(
        review.verdict,
        attempts=review.attempts,
        checks=check_results(failures, attempts=review.attempts),
    )


def _current(
    domain: DomainFile, *, coverage: DomainCoverageFile, fingerprint: str, verify: bool
) -> bool:
    """Tell whether ``domain.json`` and the coverage report can be used as they are.

    Parameters
    ----------
    domain
        The filled domain, as ``domain.json`` holds it.
    coverage
        The coverage report, as ``domain_coverage.json`` holds it.
    fingerprint
        ``domain.json``'s fingerprint for this run's inputs.
    verify
        Whether projection's verifier is on.

    Returns
    -------
    bool
        Whether ``domain.json`` was written for these inputs, the coverage report
        describes it, and while the verifier is on, a verifier reviewed every
        answer.
    """

    if domain.fingerprint != fingerprint:
        return False
    if coverage.domain_fingerprint != domain.fingerprint:
        return False
    return not verify or all(
        record.verification is not None for record in domain.answers
    )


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
            "scalar_support": "whole word occurrences",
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


def _kept_answers(
    windows: Sequence[Window], *, files: Sequence[WindowAnswerFile]
) -> list[tuple[Window, JsonValue]]:
    """Pair each window with the answer that survived its review."""

    return [
        (window, answer.kept.value)
        for window, answer in zip(windows, files, strict=True)
    ]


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


def _outcome(
    verification: AnswerVerification[WindowVerifierVerdict] | RejectedCorrection | None,
) -> VerifierOutcome | None:
    """Summarize the verifier's review of a window's answer for ``domain.json``.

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

    if verification is None or isinstance(verification, RejectedCorrection):
        return verification
    verdict = verification.verdict
    return VerifierOutcome(
        attempts=verification.attempts,
        correction_applied=verification.correction_applied,
        correction_failures=verification.correction_failures,
        passed=verdict.passed,
        problems=verdict.problems,
    )


def _reused(
    plan: "ProjectionPlan", *, output_folder: Path, quiet: bool
) -> "ProjectionPlan | None":
    """Find ``domain.json`` and the coverage report when they can be used as they are.

    Parameters
    ----------
    plan
        The step's plan, with no outputs and no saved answers.
    output_folder
        The output folder.
    quiet
        Whether to leave out the warnings, for the cost estimate.

    Returns
    -------
    ProjectionPlan | None
        The plan with both outputs, or ``None`` when either is absent, damaged or
        not current.
    """

    domain = _saved_output(
        output_folder / DOMAIN_FILE_NAME,
        model_type=DomainFile,
        quiet=quiet,
        schema_version=DOMAIN_SCHEMA_VERSION,
    )
    if domain is None:
        return None
    coverage = _saved_output(
        output_folder / DOMAIN_COVERAGE_FILE_NAME,
        model_type=DomainCoverageFile,
        quiet=quiet,
        schema_version=DOMAIN_COVERAGE_SCHEMA_VERSION,
    )
    files = [planned.saved for planned in plan.windows if planned.saved is not None]
    if coverage is None or not _current(
        domain,
        coverage=coverage,
        fingerprint=_domain_fingerprint(plan.inputs, files=files),
        verify=plan.verify,
    ):
        return None
    if not _styles_current(domain, files=files, windows=plan.windows):
        return None
    return replace(plan, coverage=coverage, domain=domain)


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


def _saved_answers(*, config: Config, quiet: bool) -> dict[str, WindowAnswerFile]:
    """Load the saved window answers, by fingerprint.

    Parameters
    ----------
    config
        The run's settings.
    quiet
        Whether to give no warning and remove no file, for the cost estimate.

    Returns
    -------
    dict[str, WindowAnswerFile]
        Each saved answer by its fingerprint, or nothing when ``overwrite`` is set.
    """

    if config.overwrite:
        return {}
    return load_answers(
        config.output_folder / PROJECTION_FOLDER_NAME,
        check_review=False,
        kind=_WINDOW_KIND,
        model_type=WindowAnswerFile,
        quiet=quiet,
        schema_version=PROJECTION_ANSWER_SCHEMA_VERSION,
    )


def _saved_output[OutputT: DomainCoverageFile | DomainFile](
    path: Path, *, model_type: type[OutputT], quiet: bool, schema_version: str
) -> OutputT | None:
    """Load one of projection's outputs, warning when it is damaged.

    Parameters
    ----------
    path
        The output's file.
    model_type
        The output's model.
    quiet
        Whether to leave out the warning, for the cost estimate.
    schema_version
        The output's schema version that this pydelity writes.

    Returns
    -------
    OutputT | None
        The output, or ``None`` when the file is absent, damaged, or has a schema
        version this pydelity does not read.
    """

    loaded = load_model(model_type=model_type, path=path)
    damage, output, name = loaded.damage, loaded.model, path.name
    if output is not None:
        found_major = output.schema_version.split(".", maxsplit=1)[0]
        major = schema_version.split(".", maxsplit=1)[0]
        if found_major == major:
            return output
        damage = (
            f"{name} has schema version {output.schema_version}; this pydelity reads "
            f"version {major}.x"
        )
    if damage is not None and not quiet:
        warn(
            f"{damage}; writing it again", code="damaged_output", details={"file": name}
        )
    return None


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


def _styles_current(
    domain: DomainFile,
    *,
    files: Sequence[WindowAnswerFile],
    windows: Sequence["PlannedWindow"],
) -> bool:
    """Recheck stored styles locally without invalidating answers or reviews."""

    # All windows share the document's places, schema and style setting.
    if not windows or not windows[0].inputs.styles:
        return True
    request = windows[0].request
    # Merge in window order so repeated values, corrections and conflicting
    # answers use the same sources as the published strings.
    merged = merge_answers(
        _kept_answers([w.request.window for w in windows], files=files),
        places=request.places,
        schema=request.schema,
        styles=True,
    )
    return merged.strings == domain.strings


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
    """Hash a window's text as sent, without the line that names the window.

    Parameters
    ----------
    prompts
        The window's request, from `window_request`.

    Returns
    -------
    str
        ``sha256:`` and the hex digest of the window's text after its first line,
        encoded as UTF-8.
    """

    _, _, body = prompts.user_message.partition("\n")
    return f"sha256:{hashlib.sha256(body.encode('utf-8')).hexdigest()}"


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


def _window_uncited(
    window: Window,
    *,
    places: Mapping[str, Place],
    schema: Mapping[str, JsonValue],
    value: JsonValue,
) -> list[ReviewIssue]:
    """List a kept answer that cites none of its window's units.

    Parameters
    ----------
    window
        The window.
    places
        Every place of ``document.json``, by reference.
    schema
        The domain schema in use.
    value
        The kept answer's ``value``, ``None`` when it fills nothing.

    Returns
    -------
    list[ReviewIssue]
        A ``window_uncited`` issue naming the window and its units, when no place the
        answer cites is one of the window's units or inside one, else nothing.
    """

    units = set(window.units)
    walk = walk_answer(value, schema=schema)
    for found in walk.cited.values():
        for reference in found.places:
            place = places.get(reference)
            if place is not None and not units.isdisjoint((place.id, *place.within)):
                return []
    attributes = contributions(
        walk.records,
        cite=citation_property(schema),
        infer=False,
        name=support_property(schema),
        places=local_places(window, places=places),
    )
    if any(
        not units.isdisjoint((part.place, *places[part.place].within))
        for parts in attributes.values.values()
        for part in parts
    ):
        return []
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
    planned: "PlannedWindow", *, folder: Path, saved: WindowAnswerFile | None
) -> "PlannedWindow":
    """Check the original answer and its review against this window's evidence."""

    if (
        saved is None
        or saved.fingerprint != planned.fingerprint
        or saved.inputs != planned.inputs
        or not can_publish(saved.answer)
    ):
        return planned
    failures = mark_kept(planned.request.checks(saved.answer.value), saved=saved.checks)
    if saved.checks != check_results(failures, attempts=saved.attempts):
        return planned

    if saved.verification is None:
        return replace(planned, saved=saved)
    name = answer_file_name(fingerprint=planned.fingerprint, kind=_WINDOW_KIND)
    path = folder / PROJECTION_FOLDER_NAME / name
    review = publication.reviewed(saved, path=path).verification
    if isinstance(review, RejectedCorrection):
        # Its strict failure is final only after the shared retries ran out.
        if review.attempts == planned.inputs.settings.check_retries + 1:
            return replace(planned, saved=saved)
    elif review is not None and _correction_matches(review, request=planned.request):
        return replace(planned, saved=saved)

    # A change to the verifier alone leaves the original answer usable.
    sent_back = [item for item in saved.sent_back if item.agent == "projector"]
    original = saved.model_copy(update={"sent_back": sent_back, "verification": None})
    return replace(planned, _discard_review=True, saved=original)


def _write_answer(answer_file: WindowAnswerFile, *, folder: Path) -> None:
    """Write an answer file in projection's folder, and log its name.

    Parameters
    ----------
    answer_file
        The answer file.
    folder
        Projection's folder in the output folder.
    """

    name = save_answer(answer_file, folder=folder, kind=_WINDOW_KIND)
    logger.info("Projection: wrote {name}", name=name)


def _write_outputs(
    plan: "ProjectionPlan", *, files: Sequence[WindowAnswerFile], output_folder: Path
) -> tuple[DomainFile, DomainCoverageFile]:
    """Merge the kept answers, and write ``domain.json`` and the coverage report.

    Parameters
    ----------
    plan
        The step's plan.
    files
        Each window's answer file, in window order.
    output_folder
        The output folder.

    Returns
    -------
    tuple[DomainFile, DomainCoverageFile]
        The filled domain and the coverage report, as written.
    """

    windows = [planned.request.window for planned in plan.windows]
    schema = plan.notes.domain_schema
    merged = merge_answers(
        _kept_answers(windows, files=files),
        places=plan.places,
        schema=schema,
        styles=plan.document.assembly.inputs.styles,
    )
    records: list[AnswerRecord] = []
    issues: list[ReviewIssue] = []
    for planned, answer_file in zip(plan.windows, files, strict=True):
        # The checks are run again on the answer kept, which is the one merged.
        failures = mark_kept(
            failures=planned.request.checks(answer_file.kept.value),
            review=answer_file.verification,
            saved=answer_file.checks,
        )
        name = answer_file_name(fingerprint=answer_file.fingerprint, kind=_WINDOW_KIND)
        record = AnswerRecord(
            checks=[*check_results(failures, attempts=answer_file.attempts)],
            file=f"{PROJECTION_FOLDER_NAME}/{name}",
            kind=_WINDOW_KIND,
            page_index=None,
            target=planned.request.window.id,
            verification=_outcome(answer_file.verification),
        )
        records.append(record)
        issues += [
            *_issues(failures),
            *_verifier_issues(record),
            *_window_uncited(
                planned.request.window,
                places=plan.places,
                schema=schema,
                value=answer_file.kept.value,
            ),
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
    publication.pair(coverage=coverage, domain=domain, folder=output_folder)
    logger.info("Projection: wrote {name}", name=DOMAIN_FILE_NAME)
    logger.info("Projection: wrote {name}", name=DOMAIN_COVERAGE_FILE_NAME)
    return domain, coverage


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
        The saved answer for ``inputs``, or ``None`` when the model is to be asked or
        ``domain.json`` is used as it is.
    """

    fingerprint: str
    inputs: WindowInputs
    request: WindowRequest
    saved: WindowAnswerFile | None
    _discard_review: bool = False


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

    @property
    def pending(self) -> list[PlannedWindow]:
        """The windows a request is planned for, in window order.

        A window with no saved answer is asked for, and while the verifier is on, a
        saved answer no verifier reviewed is reviewed. None is pending when
        ``domain.json`` is used as it is.
        """

        if self.domain is not None:
            return []
        return [
            planned
            for planned in self.windows
            if planned.saved is None
            or (self.verify and planned.saved.verification is None)
        ]

    @property
    def reused(self) -> bool:
        """Whether ``domain.json`` and the coverage report are used as they are."""

        return self.domain is not None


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
    """

    asked: bool
    coverage: DomainCoverageFile
    domain: DomainFile


def coverage_is_current(
    domain: DomainFile, *, document: DocumentFile, folder: Path, notes: SchemaNotesFile
) -> bool:
    """Check the saved merge and its mapped evidence during inspection.

    Parameters
    ----------
    domain
        The published domain with its answer files in merge order.
    document
        The document used for projection.
    folder
        The selected result directory.
    notes
        The mapping that places the document's units.

    Returns
    -------
    bool
        Whether the saved answers, reviews and styles pass the current checks.

    Raises
    ------
    OutputError
        If the saved answers and coverage rules no longer give the recorded merge.
    """

    files: list[WindowAnswerFile] = []
    for record in domain.answers:
        saved = load_model(model_type=WindowAnswerFile, path=folder / record.file)
        if saved.model is None:
            raise OutputError("Run projection again to refresh the saved coverage.")
        files.append(saved.model)
    if domain.fingerprint != _domain_fingerprint(files=files, inputs=domain.inputs):
        raise OutputError("Run projection again to refresh the saved coverage.")

    if not files:
        return not domain.inputs.windows and not place_furniture(
            document=document, notes=notes
        )

    inputs = files[0].inputs
    mapped = _MappedWindows(
        document=document,
        instructions=inputs.instructions,
        model=inputs.model,
        notes=notes,
        settings=inputs.settings,
    )
    if domain.inputs.windows != [window.fingerprint for window in mapped.windows]:
        return False
    if len(files) != len(mapped.windows):
        return False
    return all(
        _with_saved(window, folder=folder, saved=answer).saved == answer
        for window, answer in zip(mapped.windows, files, strict=True)
    ) and _styles_current(domain, files=files, windows=mapped.windows)


async def make_projection(
    plan: ProjectionPlan, *, config: Config, model: StepModel | None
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

    publication._check_schema()
    if plan.domain is not None and plan.coverage is not None:
        return ProjectionResult(asked=False, coverage=plan.coverage, domain=plan.domain)

    folder = config.output_folder / PROJECTION_FOLDER_NAME
    if config.overwrite:
        for removed in clear_answers(folder):
            logger.debug("Removed {path}, for overwrite", path=removed)
    found: dict[str, WindowAnswerFile] = {}
    for planned in plan.windows:
        if planned.saved is not None:
            if planned._discard_review and not plan.verify:
                _write_answer(planned.saved, folder=folder)
            found[planned.request.window.id] = planned.saved
    pending = plan.pending
    if pending:
        if model is None:
            raise RuntimeError("projection's requests need a model")
        limit = asyncio.Semaphore(model.concurrent_requests)

        async def answer(planned: PlannedWindow) -> None:
            """Ask for or review a window's answer once fewer than the limit run."""

            async with limit:
                await asyncio.to_thread(publication._check_schema)
                found[planned.request.window.id] = await _answer_window(
                    planned, folder=folder, model=model, verify=plan.verify
                )

        await _run_all([answer(planned) for planned in pending])

    domain, coverage = _write_outputs(
        plan,
        files=[found[planned.request.window.id] for planned in plan.windows],
        output_folder=config.output_folder,
    )
    return ProjectionResult(asked=bool(pending), coverage=coverage, domain=domain)


def plan_projection(
    document: DocumentFile,
    *,
    config: Config,
    notes: SchemaNotesFile,
    quiet: bool = False,
) -> ProjectionPlan:
    """Plan projection: reuse its outputs, or find the windows' answers to write them.

    Unless ``overwrite`` is set, each window can reuse a saved answer for its
    inputs. Reusing ``domain.json`` also requires a matching fingerprint, coverage
    report and styles, and a review of every answer while the verifier is on.

    Parameters
    ----------
    document
        The document, as ``document.json`` in the output folder holds it.
    config
        The run's settings.
    notes
        The notes, as ``schema_notes.json`` holds them.
    quiet
        Whether to leave out the warnings and log lines and remove no file, for the
        cost estimate.

    Returns
    -------
    ProjectionPlan
        The plan.
    """

    output_folder = config.output_folder
    mapped = _MappedWindows(
        document=document,
        instructions=config.advanced.projection.instructions,
        model=config.projection_model.setting,
        notes=notes,
        settings=_settings(config),
    )

    # A preview can precede publication or replace a withdrawn document.
    # Execution always checks the actual bytes in the selected directory.
    data = (
        (document.model_dump_json(indent=2) + "\n").encode("utf-8")
        if quiet
        else publication.read(output_folder / DOCUMENT_FILE_NAME)
    )
    digest = hashlib.sha256(data)
    plan = ProjectionPlan(
        coverage=None,
        document=document,
        domain=None,
        inputs=DomainInputs(
            document_sha256=f"sha256:{digest.hexdigest()}",
            notes_fingerprint=notes.fingerprint,
            prompt_version=PROMPT_VERSION,
            windows=[planned.fingerprint for planned in mapped.windows],
        ),
        notes=notes,
        placements=mapped.placements,
        places=mapped.places,
        verify=config.verify_projection,
        windows=mapped.windows,
    )
    saved = _saved_answers(config=config, quiet=quiet)
    plan = replace(
        plan,
        windows=[
            _with_saved(
                planned, folder=output_folder, saved=saved.get(planned.fingerprint)
            )
            for planned in mapped.windows
        ],
    )
    if not config.overwrite and all(
        planned.saved is not None for planned in plan.windows
    ):
        reused = _reused(plan, output_folder=output_folder, quiet=quiet)
        if reused is not None:
            if not quiet:
                logger.info("Projection: {name} reused", name=DOMAIN_FILE_NAME)
            return reused

    if not quiet:
        _log_plan(plan)
    return plan


def window_request_sizes(plan: ProjectionPlan) -> list[WindowRequestSize]:
    """Size the requests projection's plan makes, for the estimate.

    Parameters
    ----------
    plan
        Projection's plan.

    Returns
    -------
    list[WindowRequestSize]
        One size per window a request is planned for, in window order, answered when
        only the verifier's review is to be sent. The shared part is the projector's
        instructions and the answer format, and the window's own part its text.
    """

    answer_format = json.dumps(WindowAnswer.model_json_schema())
    verdict_format = json.dumps(WindowVerifierVerdict.model_json_schema())
    sizes = []
    for planned in plan.pending:
        request = planned.request
        instructions = request.prompts.system_message
        verifier = request.verifier_instructions
        review_chars = None
        if planned.saved is not None:
            answer = planned.saved.answer
            review_chars = len(
                review_text(answer, failures=request.checks(answer.value))
            )
        sizes.append(
            WindowRequestSize(
                answered=planned.saved is not None,
                own_chars=len(request.prompts.user_message),
                printed_chars=request.window.chars,
                prompt_sha256=prompt_hash(instructions, answer_format),
                review_chars=review_chars,
                shared_chars=len(instructions) + len(answer_format),
                verification_fingerprint=prompt_hash(verifier, verdict_format),
                verifier_chars=len(verifier) + len(verdict_format),
            )
        )
    return sizes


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
