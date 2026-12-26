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
import asyncio
import hashlib
import json
import math

from collections.abc import Mapping, Sequence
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
    ProjectionCheckResult,
    RejectedCorrection,
    VerifierOutcome,
)
from pydelity.config.schemas import Config
from pydelity.costs.budget import WindowRequestSize
from pydelity.errors import ProjectionError
from pydelity.pipeline import current as publication
from pydelity.projecting.decoding import (
    _correction_matches,
    _window_decoder,
    can_publish,
)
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
from pydelity.providers.ledger_model import _Signature
from pydelity.review import CheckFailure, ProjectionCheckName, ReviewIssue
from pydelity.schema_versions import (
    DOMAIN_COVERAGE_SCHEMA_VERSION,
    DOMAIN_SCHEMA_VERSION,
    PROJECTION_ANSWER_SCHEMA_VERSION,
)
from pydelity.surveying.schemas import Facts
from pydelity.utils.answers import (
    _DecoderProof,
    _select_answer,
    answer_file_name,
    clear_answers,
    save_answer,
)
from pydelity.utils.check_retries import mark_kept
from pydelity.utils.coroutines import _run_all, warn
from pydelity.utils.files import load_model
from pydelity.utils.fingerprints import _Producer, _Review, fingerprint, prompt_hash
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

    _cache_key: str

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

        self.document = document
        self.instructions = instructions
        self.model = model
        self.notes = notes
        self.settings = settings
        self.placements = place_units(document=document, notes=notes)
        furniture = place_furniture(document=document, notes=notes)
        evidence = Evidence(
            document=document,
            placements={
                p.unit: (p.outcome, p.reason) for p in [*self.placements, *furniture]
            },
        )
        windows = make_windows(
            document=document,
            evidence=evidence,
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
        self.places = document_places(document=document, evidence=evidence)
        self.windows: list[PlannedWindow] = []
        for window in windows:
            prompts = window_request(
                evidence=evidence,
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
                pdf_sha256=document.pdf_sha256,
                places=self.places,
                prompts=prompts,
                schema=schema,
                verifier_instructions=verifier_message,
                window=window,
            )
            signature = request._signature(inputs=window_inputs, review=None)
            key = prompt_hash(
                PROJECTION_ANSWER_SCHEMA_VERSION,
                PROMPT_VERSION,
                signature.fingerprint,
                signature.prompt_sha256,
            )
            publication._target(key=key, label=window.id)
            self.windows.append(
                PlannedWindow(
                    _producer=signature,
                    fingerprint=key,
                    inputs=window_inputs,
                    request=request,
                    saved=None,
                )
            )

    def _plan(
        self,
        *,
        document_sha256: str,
        folder: Path,
        overwrite: bool,
        quiet: bool,
        verify: bool,
    ) -> "ProjectionPlan":
        """Select the windows and retain their settings even for an empty mapping."""

        inputs = DomainInputs(
            document_sha256=document_sha256,
            instructions=self.instructions,
            model=self.model,
            notes_fingerprint=self.notes.fingerprint,
            prompt_version=PROMPT_VERSION,
            settings=self.settings,
            windows=[planned.fingerprint for planned in self.windows],
        )
        return ProjectionPlan(
            coverage=None,
            document=self.document,
            domain=None,
            inputs=inputs,
            notes=self.notes,
            placements=self.placements,
            places=self.places,
            verify=verify,
            windows=self.windows
            if overwrite
            else _with_saved(self, folder=folder, quiet=quiet),
        )


@dataclass(frozen=True)
class _Projection:
    """One merge and its coverage, computed from the same ordered answers."""

    domain: DomainFile
    coverage: DomainCoverageFile

    def _matches(
        self, *, coverage: bytes | DomainCoverageFile, domain: bytes | DomainFile
    ) -> bool:
        """Compare every saved field except the build time and package stamps."""

        return _same_output(domain, expected=self.domain) and _same_output(
            coverage, expected=self.coverage
        )


@dataclass(frozen=True)
class _Submission:
    """An owned window and the surviving evidence for each invocation."""

    file: WindowAnswerFile
    records: list[_Review | None]


async def _answer_window(
    planned: "PlannedWindow", *, folder: Path, model: StepModel, verify: bool
) -> tuple[WindowAnswerFile, bool]:
    """Save the selected producer before any outstanding review, then its verdict."""

    file = planned.saved
    if file is None:
        result = await ask_projector(planned.request, model=model)
        _check_decoding(
            attempts=result.attempts,
            expected=planned._producer,
            model=model,
            outcome=result.answer,
            proof=result.decoder,
        )
        original = WindowAnswerFile(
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
        # Only the actual replacement and its own failures can match an old review.
        selected = planned._select(exhausted=result.exhausted_strict, original=original)
        if selected is None or selected.saved is None:
            raise ProjectionError("Cannot verify the projector checks.")._for_display()
        planned, file = selected, selected.saved

    if not verify or file.verification is not None:
        planned._bind()
        _write_answer(file, folder=folder)
        if verify:
            await model.model._reuse_review(target=planned.request.window.id)
        return file, False

    publication._hold_judgment(path=folder / planned._name, result=file)
    shown = _shown(file)
    expected = planned.request._signature(inputs=planned.inputs, review=shown)
    review = await verify_window(
        planned.request, answer=file.answer, model=model, shown=shown
    )
    verification = review.verification
    _check_decoding(
        attempts=verification.attempts,
        expected=expected,
        model=model,
        outcome=verification
        if isinstance(verification, RejectedCorrection)
        else verification.verdict,
        proof=review.decoder,
    )
    file = file.model_copy(
        update={
            "sent_back": [*file.sent_back, *review.sent_back],
            "verification": verification,
        }
    )
    _write_answer(file, folder=folder)
    return file, True


def _build_projection(
    plan: "ProjectionPlan", *, digest: str, files: Sequence[WindowAnswerFile]
) -> _Projection:
    """Derive values, positions, support, gaps and issues from the kept answers."""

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
        checks = _kept_checks(answer_file)
        failures = {c.name: c.failures for c in checks}
        record = planned._record(checks=checks, file=answer_file)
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
        fingerprint=digest,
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
    expected: _Signature,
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
        or proof.fingerprint != expected.fingerprint
        or proof.streamed != expected.streamed
        or (
            isinstance(outcome, RejectedCorrection)
            and attempts != model.settings.check_retries + 1
        )
        or proof.rejected != isinstance(outcome, RejectedCorrection)
        or not proof._matches(
            attempts=attempts,
            decoder_sha256=_window_decoder(
                model.choice.setting, streamed=proof.streamed, verifier=verifier
            ),
            outcome=outcome,
        )
    ):
        raise ProjectionError(f"Cannot verify the {agent} response.")._for_display()


def _current_projection(
    *,
    coverage: bytes,
    document: bytes,
    domain: bytes,
    folder: Path,
    notes: SchemaNotesFile,
) -> bool:
    """Replay the recorded selection without publishing or asking a model."""

    saved = DomainFile.model_validate_json(domain, strict=True)
    DomainCoverageFile.model_validate_json(coverage, strict=True)
    inputs = saved.inputs
    mapped = _mapped(
        document=DocumentFile.model_validate_json(document),
        instructions=inputs.instructions,
        model=inputs.model,
        notes=notes,
        settings=inputs.settings,
    )
    plan = mapped._plan(
        document_sha256=f"sha256:{hashlib.sha256(document).hexdigest()}",
        folder=folder,
        overwrite=False,
        quiet=True,
        verify=saved.verified,
    )
    if plan.inputs != inputs or plan.pending:
        return False
    answers = []
    for window in plan.windows:
        file = window.saved
        if (
            file is None
            or window._rewrite
            or not window._intact(file=file, folder=folder)
        ):
            return False
        answers.append(file)
    return _reconstruct(plan, files=answers)._matches(coverage=coverage, domain=domain)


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


def _kept_answers(
    windows: Sequence[Window], *, files: Sequence[WindowAnswerFile]
) -> list[tuple[Window, JsonValue]]:
    """Pair each window with the answer that survived its review."""

    return [
        (window, answer.kept.value)
        for window, answer in zip(windows, files, strict=True)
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


def _mapped(
    *,
    document: DocumentFile,
    instructions: str | None,
    model: str,
    notes: SchemaNotesFile,
    settings: ProjectionSettings,
) -> _MappedWindows:
    """Share one mapping for identical ordered inputs within a single operation."""

    key = prompt_hash(
        document.model_dump_json(),
        notes.model_dump_json(),
        instructions,
        model,
        settings,
        publication.authorized(),
    )
    mapped = publication._mapped_windows()
    if key not in mapped:
        mapped[key] = _MappedWindows(
            document=document,
            instructions=instructions,
            model=model,
            notes=notes,
            settings=settings,
        )
        mapped[key]._cache_key = key
    return mapped[key]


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


def _preserve_stamps[OutputT: DomainFile | DomainCoverageFile](
    expected: OutputT, *, path: Path
) -> OutputT:
    """Keep an equal member untouched when only its partner needs repair."""

    data = publication._previous_projection(path)
    if data is not None:
        try:
            previous = type(expected).model_validate_json(data, strict=True)
            if _same_output(data, expected=expected):
                return previous
        except (AttributeError, KeyError, RecursionError, TypeError, ValueError):
            pass
    return expected


def _reconstruct(
    plan: "ProjectionPlan", *, files: Sequence[WindowAnswerFile]
) -> _Projection:
    """Merge once per distinct document, mapping and ordered selection per call."""

    digest = _domain_fingerprint(plan.inputs, files=files)
    # A local change to the destinations can leave every request unchanged.
    # Keep the order of properties that the merge walks when emitting strings.
    key = prompt_hash(
        digest, plan.notes.model_dump_json(), [file.model_dump_json() for file in files]
    )
    results = publication._projections()
    if key not in results:
        results[key] = _build_projection(plan, digest=digest, files=files)
    return results[key]


def _retain(plan: "ProjectionPlan", *, folder: Path) -> dict[str, WindowAnswerFile]:
    """Admit intact answers and save updated local decisions before the merge."""

    expected: dict[str, str | None] = {}
    found = {}
    for planned in plan.windows:
        file = planned.saved
        if file is None or (plan.verify and file.verification is None):
            continue
        if planned._rewrite:
            planned._bind()
            _write_answer(file, folder=folder)
        else:
            if not planned._intact(file=file, folder=folder.parent):
                raise ProjectionError(
                    "A saved projection answer changed."
                )._for_display()
            expected[f"{PROJECTION_FOLDER_NAME}/{planned._name}"] = planned.fingerprint
        found[planned.request.window.id] = file
    publication.select_outputs(expected=expected, folder=folder.parent)
    return found


def _same_output(
    data: bytes | DomainFile | DomainCoverageFile,
    *,
    expected: DomainFile | DomainCoverageFile,
) -> bool:
    """Compare JSON types, field contents and list order, including empty lists."""

    excluded = {"pydelity_version"}
    if isinstance(expected, DomainFile):
        excluded.add("projected_at")
    if isinstance(data, bytes):
        saved = json.loads(data)
        for field in excluded:
            del saved[field]
    else:
        saved = data.model_dump(exclude=excluded, mode="json")
    return fingerprint(saved) == fingerprint(
        expected.model_dump(exclude=excluded, mode="json")
    )


def _saved_answers(folder: Path, *, quiet: bool) -> dict[str, list[_Submission]]:
    """Group owned proposals and independent reviews by their proven window ID."""

    sources: dict[str, list[_Submission]] = {}
    for path in sorted(
        (folder / PROJECTION_FOLDER_NAME).glob(f"{_WINDOW_KIND}-*.json")
    ):
        saved = publication._page_result(model_type=WindowAnswerFile, path=path)
        if saved is None:
            if not quiet and publication.damaged(path):
                warn(
                    f"Cannot validate {path.name}. Asking for its answer again.",
                    code="damaged_output",
                    details={"file": f"{PROJECTION_FOLDER_NAME}/{path.name}"},
                )
            continue
        file, records = saved
        if (
            file.inputs.prompt_version != PROMPT_VERSION
            or file.schema_version != PROJECTION_ANSWER_SCHEMA_VERSION
        ):
            continue
        for target in {
            r.target.name
            for r in records
            if r is not None and r.target.name is not None
        }:
            sources.setdefault(target, []).append(
                _Submission(file=file, records=records)
            )
    return sources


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


def _saved_pair(
    plan: "ProjectionPlan", *, folder: Path, quiet: bool
) -> _Projection | None:
    """Require a complete published or recoverable pair for this exact selection."""

    if plan.pending or any(window._rewrite for window in plan.windows):
        return None
    answers = [window.saved for window in plan.windows if window.saved is not None]
    expected = _reconstruct(plan, files=answers)
    domain = _saved_output(
        folder / DOMAIN_FILE_NAME,
        model_type=DomainFile,
        quiet=quiet,
        schema_version=DOMAIN_SCHEMA_VERSION,
    )
    if domain is None or domain.inputs != plan.inputs:
        return None
    coverage = _saved_output(
        folder / DOMAIN_COVERAGE_FILE_NAME,
        model_type=DomainCoverageFile,
        quiet=quiet,
        schema_version=DOMAIN_COVERAGE_SCHEMA_VERSION,
    )
    if coverage is None or not expected._matches(coverage=coverage, domain=domain):
        return None
    return _Projection(coverage=coverage, domain=domain)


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


def _shown(file: WindowAnswerFile) -> str:
    """Render the original answer and the failures the verifier sees."""

    return review_text(file.answer, failures={c.name: c.failures for c in file.checks})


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
        walk,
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
    mapped: _MappedWindows, *, folder: Path, quiet: bool
) -> list["PlannedWindow"]:
    """Share a decision only for the same mapping, file contents and live records."""

    sources = _saved_answers(folder, quiet=quiet)
    decisions = publication._window_plans()
    selected = []
    for planned in mapped.windows:
        matches = sources.get(planned.request.window.id, [])
        if not matches:
            selected.append(planned)
            continue
        matches.sort(key=lambda source: source.file.fingerprint != planned.fingerprint)
        key = prompt_hash(mapped._cache_key, planned.fingerprint, matches)
        if key not in decisions:
            decisions[key] = replace(planned, _sources=tuple(matches))._stored()
        selected.append(decisions[key])
    return selected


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
    """Publish the complete reconstruction after the selected answers are durable."""

    built = _reconstruct(plan, files=files)
    domain = _preserve_stamps(built.domain, path=output_folder / DOMAIN_FILE_NAME)
    coverage = _preserve_stamps(
        built.coverage, path=output_folder / DOMAIN_COVERAGE_FILE_NAME
    )
    publication.pair(coverage=coverage, domain=domain, folder=output_folder)
    logger.info(
        "Projection: published {domain} and {coverage}",
        coverage=DOMAIN_COVERAGE_FILE_NAME,
        domain=DOMAIN_FILE_NAME,
    )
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
        The eligible answer or ``None`` when the producer is needed.
    """

    fingerprint: str
    inputs: WindowInputs
    request: WindowRequest
    saved: WindowAnswerFile | None
    _producer: _Signature
    _review_key: str | None = None
    _rewrite: bool = False
    _sources: tuple[_Submission, ...] = ()

    def _bind(self) -> None:
        """Carry the matching verdict's independent evidence into the new file."""

        if self._review_key is not None:
            publication._window_review(key=self.fingerprint, previous=self._review_key)

    def _intact(self, *, file: WindowAnswerFile, folder: Path) -> bool:
        """Admit only the exact window file selected by the current checks."""

        loaded = load_model(
            model_type=WindowAnswerFile,
            path=folder / PROJECTION_FOLDER_NAME / self._name,
        )
        return loaded.model is not None and prompt_hash(loaded.model) == prompt_hash(
            file
        )

    def _matching_review(self, original: WindowAnswerFile) -> _Submission | None:
        """Match the actual proposal, shown failures, verifier prompt and transport."""

        proposal = prompt_hash(original.answer)
        expected = None
        for source in self._sources:
            review = source.file.verification
            if review is None:
                continue
            record = source.records[1]
            if record is None or record.proposal_sha256 != proposal:
                continue
            if expected is None:
                expected = self.request._signature(
                    inputs=self.inputs, review=_shown(original)
                )
            if (
                record.fingerprint == expected.fingerprint
                and record.prompt_sha256 == expected.prompt_sha256
                and _correction_matches(
                    review, check_retries=self.inputs.settings.check_retries
                )
            ):
                return source
        return None

    @property
    def _name(self) -> str:
        """The owned file name for this producer request."""

        return answer_file_name(fingerprint=self.fingerprint, kind=_WINDOW_KIND)

    def _record(
        self, *, checks: list[ProjectionCheckResult], file: WindowAnswerFile
    ) -> AnswerRecord:
        """Describe this window's selected answer in the domain."""

        return AnswerRecord(
            checks=[*checks],
            file=f"{PROJECTION_FOLDER_NAME}/{self._name}",
            kind=_WINDOW_KIND,
            page_index=None,
            target=self.request.window.id,
            verification=_outcome(file.verification),
        )

    def _select(
        self, *, exhausted: list[str], original: WindowAnswerFile
    ) -> "PlannedWindow | None":
        """Select a passing correction or a producer eligible on its own evidence."""

        def check(
            *, answer: WindowAnswer, attempts: int, correction: bool
        ) -> list[ProjectionCheckResult]:
            """Check a correction separately from the already checked proposal."""

            if not correction:
                return original.checks
            return check_results(self.request.checks(answer.value), attempts=attempts)

        source = self._matching_review(original)
        review = None if source is None else source.file.verification
        chosen = _select_answer(
            check=check,
            check_retries=self.inputs.settings.check_retries,
            exhausted_strict=exhausted,
            original=original,
            require_review=False,
            review=review,
            review_matches=review is not None,
        )
        if chosen.answer is None:
            return None
        checks = original.checks
        if chosen.answer is original.answer:
            checks = [ProjectionCheckResult.model_validate(c) for c in chosen.checks]
        sent = [item for item in original.sent_back if item.agent == "projector"]
        key = None
        if chosen.verification is not None and source is not None:
            key = source.file.fingerprint
            sent.extend(
                item for item in source.file.sent_back if item.agent == "verifier"
            )
        file = original.model_copy(
            update={
                "checks": checks,
                "sent_back": sent,
                "verification": chosen.verification,
            }
        )
        return replace(self, _review_key=key, saved=file)

    def _stored(self) -> "PlannedWindow":
        """Apply current placement and schema checks before counting pending work."""

        for source in self._sources:
            file = source.file
            producer = source.records[0]
            if (
                file.fingerprint != self.fingerprint
                or file.inputs != self.inputs
                or not isinstance(producer, _Producer)
                or producer.fingerprint != self._producer.fingerprint
                or producer.prompt_sha256 != self._producer.prompt_sha256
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
                or plan._review_key not in (None, self.fingerprint)
                or prompt_hash(plan.saved) != prompt_hash(file)
            )
            return replace(plan, _rewrite=rewrite)
        return self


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
    reviewed
        How many windows received a new verdict.
    """

    asked: bool
    coverage: DomainCoverageFile
    domain: DomainFile
    reviewed: int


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
        return ProjectionResult(
            asked=False, coverage=plan.coverage, domain=plan.domain, reviewed=0
        )

    folder = config.output_folder / PROJECTION_FOLDER_NAME
    if config.overwrite:
        for removed in clear_answers(folder):
            logger.debug("Removed {path}, for overwrite", path=removed)
    found = _retain(plan, folder=folder)
    reviewed: set[str] = set()
    pending = plan.pending
    if pending:
        if model is None:
            raise RuntimeError("projection's requests need a model")
        limit = asyncio.Semaphore(model.concurrent_requests)

        async def answer(planned: PlannedWindow) -> None:
            """Ask for or review a window's answer once fewer than the limit run."""

            async with limit:
                await asyncio.to_thread(publication._check_schema)
                file, asked = await _answer_window(
                    planned, folder=folder, model=model, verify=plan.verify
                )
                found[planned.request.window.id] = file
                if asked:
                    reviewed.add(planned.request.window.id)

        await _run_all([answer(planned) for planned in pending])

    publication._check_schema()
    domain, coverage = _write_outputs(
        plan,
        files=[found[planned.request.window.id] for planned in plan.windows],
        output_folder=config.output_folder,
    )
    return ProjectionResult(
        asked=bool(pending), coverage=coverage, domain=domain, reviewed=len(reviewed)
    )


def plan_projection(
    document: DocumentFile,
    *,
    config: Config,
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
    mapped = _mapped(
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
    plan = mapped._plan(
        document_sha256=f"sha256:{hashlib.sha256(data).hexdigest()}",
        folder=output_folder,
        overwrite=config.overwrite,
        quiet=quiet,
        verify=config.verify_projection,
    )
    if not config.overwrite:
        pair = _saved_pair(plan, folder=output_folder, quiet=quiet)
        if pair is not None:
            if not quiet:
                logger.info("Projection: {name} reused", name=DOMAIN_FILE_NAME)
            return replace(plan, coverage=pair.coverage, domain=pair.domain)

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
            review_chars = len(_shown(planned.saved))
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
