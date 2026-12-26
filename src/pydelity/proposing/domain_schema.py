"""The domain schema: a JSON Schema for the PDF's content, and where the content goes.

Which schema the step uses is settled once, before any request, by the first rule that
applies:

- ``schema`` is set: the user's file (``user``). ``schema_proposed.json`` is not read.
- ``overwrite`` is set, or there is no ``schema_proposed.json``: a proposal
  (``proposed``).
- ``schema_proposed.json`` matches a saved proposal or a generated schema the
  index identifies in this folder. Request or reuse a proposal for the current
  PDF (``proposed``). Ignore spacing and key order. Once a verifier's correction
  is published, restoring the model's original schema by hand counts as an edit.
- A change to a proposal bound to this PDF and permission is the user's edit
  (``edited``). An unbound file requires an explicit choice before planning.

A ``user`` or ``edited`` schema must read cleanly and pass the ``keywords``, ``keys``
and ``verbatim`` checks, or the run stops with `ConfigError` before any request.
A supplied file stays intact. The editable proposal is checked again before dependent
requests and publication. If its content changes, run again to use the new schema.

For a proposal, the model proposes the schema from the PDF and the evidence pack, and
says for each section of ``document.json``'s outline, and for the text before the
first heading, which schema node its content fills, or why it is left out. It also
names each unit or box whose content fills a different place from its section, with
that place. For a ``user`` or ``edited`` schema, the model maps the document to that
schema the same way. A document with no outline sections and no units in its reading
flow needs no mapping request.
Each answer's fingerprint identifies its prepared PDF or text request. The
reviewer's request depends on the submitted answer, its findings and the form
the reviewer saw. The two requests can use different forms.

Recheck the original and any matching correction before reusing an answer in
``schema/``. Rebuild the notes, including the section destinations, exclusions and
issues. Reuse equal notes only while the selected schema and their inputs still
match. With ``overwrite`` set, when the step runs and before its request, a
``schema_proposed.json`` that pydelity wrote is removed along with the saved
answers. A run that stops after that leaves no ``schema_proposed.json`` of pydelity's
for the next run to take for the user's edit. An edit stays until a new proposal
replaces it.

While the verifier is on, it reviews each proposal or mapping that no verifier has
reviewed, the saved ones included, and the answer file is written again with the
review. So turning the verifier on later asks for no new answer. Its correction is used
in place of the answer when it passes every check, and the problems it found are
otherwise review issues. Notes written from an answer no verifier reviewed are not
used as they are while the verifier is on.
"""

# Standard Library
import json

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from typing import Literal

# Third Party Library
from loguru import logger
from pydantic import JsonValue

# Package Library
from pydelity.assembling.chains import _Ancestry
from pydelity.assembling.llm import StepModel
from pydelity.assembling.prompts import review_text
from pydelity.assembling.schemas import (
    AnswerRecord,
    AnswerVerification,
    DocumentFile,
    PdfAnswerVerification,
    SchemaCheckResult,
    VerifierOutcome,
)
from pydelity.config.schemas import Config
from pydelity.errors import ConfigError, SchemaError
from pydelity.pipeline import current as publication
from pydelity.proposing.llm import (
    MAPPER,
    PROPOSER,
    VERIFIER,
    _correction_failures,
    _SchemaRequest,
    ask_mapper,
    ask_proposer,
    verify_mapping,
    verify_proposal,
)
from pydelity.proposing.prompts import (
    PROMPT_VERSION,
    EvidencePack,
    evidence_pack,
    heading_paths,
)
from pydelity.proposing.schemas import (
    BeforeFirstHeadingAnswer,
    MappingAnswer,
    MappingAnswerFile,
    MappingInputs,
    MappingVerifierVerdict,
    PartAnswer,
    PartNote,
    ProposalAnswer,
    ProposalAnswerFile,
    ProposalInputs,
    ProposalVerifierVerdict,
    SchemaNotesFile,
    SchemaSettings,
    SectionAnswer,
    SectionNote,
)
from pydelity.proposing.validators import (
    _schema_problems,
    canonical_sha256,
    check_results,
    check_user_schema,
    read_schema_file,
    run_mapping_checks,
    run_proposal_checks,
)
from pydelity.providers.profiles import PdfTransport
from pydelity.review import (
    CheckFailure,
    ReviewIssue,
    SchemaCheckName,
    pages_as_text_issue,
)
from pydelity.schema_versions import (
    SCHEMA_ANSWER_SCHEMA_VERSION,
    SCHEMA_NOTES_SCHEMA_VERSION,
)
from pydelity.utils.answers import (
    _select_answer,
    answer_file_name,
    clear_answers,
    save_answer,
)
from pydelity.utils.check_retries import mark_kept
from pydelity.utils.coroutines import warn
from pydelity.utils.files import load_model, write_model_atomic, write_text_atomic
from pydelity.utils.fingerprints import _Producer, _Review, fingerprint, prompt_hash
from pydelity.utils.pdf import PdfInfo
from pydelity.utils.text import page_span

# What the error for an edited ``schema_proposed.json`` that cannot be used adds.
_EDITED_WAYS_ON = (
    "pydelity keeps an edited schema_proposed.json as your schema and never replaces "
    "it. To go on, fix the file, delete it to drop your edit, or rerun with overwrite "
    "and the pause off (--overwrite --no-pause), which redoes every step."
)

# A mapping's and a proposal's kinds, the start of their answer files' names.
_MAPPING_KIND = "mapping"
_PROPOSAL_KIND = "proposal"

type _SchemaFile = MappingAnswerFile | ProposalAnswerFile
type _SchemaReview = (
    PdfAnswerVerification[MappingVerifierVerdict]
    | PdfAnswerVerification[ProposalVerifierVerdict]
)


# The domain schema's folder in the output folder, which holds its answer files.
SCHEMA_FOLDER_NAME = "schema"

# The notes' file name in the output folder.
SCHEMA_NOTES_FILE_NAME = "schema_notes.json"

# The proposed schema's file name in the output folder.
SCHEMA_PROPOSED_FILE_NAME = "schema_proposed.json"


@dataclass(frozen=True)
class _Submission:
    """The intact answer file and the proof available for each request."""

    file: _SchemaFile
    records: list[_Review | None]


async def _ask(
    plan: "SchemaPlan",
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> "SchemaPlan":
    """Match any existing review against the actual replacement before sending."""

    if plan.asks_answer:
        inputs, schema = plan.inputs, plan.source.schema
        if isinstance(inputs, MappingInputs) and schema is not None:
            file, exhausted = await _ask_mapping(
                plan,
                config=config,
                inputs=inputs,
                model=model,
                on_attached=on_attached,
                pdf=pdf,
                schema=schema,
            )
        else:
            file, exhausted = await _ask_proposal(
                plan, config=config, model=model, on_attached=on_attached, pdf=pdf
            )
        selected = plan._select(exhausted=exhausted, original=file)
        if selected is None:
            raise SchemaError("Cannot validate the new schema answer.")._for_display()
        plan = selected

    answer = plan.saved
    if not plan.verify or answer is None:
        return plan
    if answer.verification is not None:
        await model.model._reuse_review()
        return plan
    publication._check_schema()
    name = answer_file_name(fingerprint=answer.fingerprint, kind=answer.kind)
    publication._hold_judgment(
        path=config.output_folder / SCHEMA_FOLDER_NAME / name, result=answer
    )
    reviewed = await _review(
        answer, config=config, model=model, on_attached=on_attached, pdf=pdf, plan=plan
    )
    return replace(plan, saved=reviewed)


async def _ask_mapping(  # noqa: PLR0913 - the plan, the request's parts and the PDF
    plan: "SchemaPlan",
    *,
    config: Config,
    inputs: MappingInputs,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
    schema: Mapping[str, JsonValue],
) -> tuple[MappingAnswerFile, list[str]]:
    """Ask the model to map the document to the selected schema.

    Parameters
    ----------
    plan
        The step's plan.
    config
        The run's settings.
    inputs
        What the mapping depends on when its request carries the PDF.
    model
        The domain schema's model and settings.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached.
    pdf
        The PDF.
    schema
        The schema the user gave or edited.

    Returns
    -------
    tuple[MappingAnswerFile, list[str]]
        The submission in its actual PDF or text form and the strict failures
        remaining after its final attempt.
    """

    result = await ask_mapper(
        plan.pack,
        config=config,
        document=plan.document,
        model=model,
        on_attached=on_attached,
        pdf=pdf,
        schema=schema,
    )
    if result.as_text:
        inputs = inputs.model_copy(update={"pdf_sha256": None})
    answer_file = MappingAnswerFile(
        answer=result.answer,
        answered_at=datetime.now(UTC),
        attempts=result.attempts,
        checks=check_results(result.failures, attempts=result.attempts),
        fingerprint=plan._request._prompt(as_text=result.as_text, review=None),
        inputs=inputs,
        kind=_MAPPING_KIND,
        pydelity_version=version("pydelity"),
        schema_version=SCHEMA_ANSWER_SCHEMA_VERSION,
        verification=None,
    )
    return answer_file, result.exhausted_strict


async def _ask_proposal(
    plan: "SchemaPlan",
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> tuple[ProposalAnswerFile, list[str]]:
    """Ask the model to propose a schema for the printed document.

    Parameters
    ----------
    plan
        The step's plan.
    config
        The run's settings.
    model
        The domain schema's model and settings.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached.
    pdf
        The PDF.

    Returns
    -------
    tuple[ProposalAnswerFile, list[str]]
        The submission in its actual PDF or text form and the strict failures
        remaining after its final attempt.
    """

    result = await ask_proposer(
        plan.pack,
        config=config,
        document=plan.document,
        model=model,
        on_attached=on_attached,
        pdf=pdf,
    )
    inputs = plan.text_inputs if result.as_text else plan.inputs
    answer_file = ProposalAnswerFile(
        answer=result.answer,
        answered_at=datetime.now(UTC),
        attempts=result.attempts,
        checks=check_results(result.failures, attempts=result.attempts),
        fingerprint=plan._request._prompt(as_text=result.as_text, review=None),
        inputs=inputs,
        kind=_PROPOSAL_KIND,
        pydelity_version=version("pydelity"),
        schema_version=SCHEMA_ANSWER_SCHEMA_VERSION,
        verification=None,
    )
    return answer_file, result.exhausted_strict


def _check_schema_path(path: Path) -> None:
    """Refuse aliases whose recovery permission cannot be established."""

    if not publication._independent_schema(path):
        raise ConfigError(
            "The schema has multiple hard links and could belong to another "
            "recovery setting. Select an independent schema file."
        )._for_display()


def _checked(  # noqa: PLR0913 - the selected inputs and reuse settings
    document: DocumentFile,
    *,
    folder: Path,
    overwrite: bool = False,
    quiet: bool,
    request: _SchemaRequest,
    source: "SchemaSource",
    verify: bool,
) -> "SchemaPlan":
    """Share a selection until a request, submission or recorded proof changes."""

    mapping = source.kind != "proposed"
    local = mapping and not document.outline.nodes and not document.units
    sources = (
        {} if overwrite or local else _submissions(folder, mapping=mapping, quiet=quiet)
    )
    cache = publication._schema_plans()
    key = prompt_hash(document, request, source, sources, verify)
    if key not in cache:
        plan = SchemaPlan(
            _request=request,
            _sources=sources,
            document=document,
            notes=None,
            saved=None,
            source=source,
            verify=verify,
        )
        cache[key] = plan._stored() if sources else plan
    return cache[key]


def _current_notes(
    *, document: DocumentFile, folder: Path, notes: SchemaNotesFile
) -> bool:
    """Check recorded inputs without following a path from the notes."""

    pack = _printed_pack(document)
    inputs = notes.inputs.model_copy(update={"pdf_sha256": document.pdf_sha256})
    mapping = notes.schema_source != "proposed"
    if (
        inputs.evidence_sha256 != pack.sha256
        or inputs.styles != pack.styles
        or inputs.prompt_version != PROMPT_VERSION
        or mapping != isinstance(inputs, MappingInputs)
    ):
        return False
    digest = canonical_sha256(notes.domain_schema) if mapping else None
    if isinstance(inputs, MappingInputs) and (
        inputs.schema_sha256 != digest or _schema_problems(notes.domain_schema)
    ):
        return False
    source = SchemaSource(
        file=Path(notes.schema_file)
        if notes.schema_source == "user"
        else folder / SCHEMA_PROPOSED_FILE_NAME,
        kind=notes.schema_source,
        schema=notes.domain_schema if mapping else None,
        sha256=digest,
    )
    plan = _checked(
        document,
        folder=folder,
        quiet=True,
        request=_SchemaRequest(inputs=inputs, pack=pack, schema=source.schema),
        source=source,
        verify=notes.verified,
    )
    return _same_notes(notes, plan=plan)


def _inputs(
    *, config: Config, pack: EvidencePack, pdf_sha256: str, source: "SchemaSource"
) -> MappingInputs | ProposalInputs:
    """Collect what the step's answer depends on.

    Parameters
    ----------
    config
        The run's settings.
    pack
        The document's evidence pack.
    pdf_sha256
        The PDF's SHA-256 hex digest.
    source
        The schema the step uses.

    Returns
    -------
    MappingInputs | ProposalInputs
        A mapping's inputs, with the schema's canonical hash, for a ``user`` or
        ``edited`` schema, else a proposal's.
    """

    inputs = ProposalInputs(
        evidence_sha256=pack.sha256,
        instructions=config.advanced.schema.instructions,
        model=config.schema_model.setting,
        pdf_sha256=pdf_sha256,
        prompt_version=PROMPT_VERSION,
        settings=_settings(config),
        styles=pack.styles,
    )
    if source.sha256 is None:
        return inputs
    return MappingInputs(**inputs.model_dump(), schema_sha256=source.sha256)


def _issues(
    failures: Mapping[SchemaCheckName, list[CheckFailure]],
) -> list[ReviewIssue]:
    """List the check failures the kept answer still has as review issues.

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
            step="schema",
        )
        for name, found in failures.items()
        for failure in found
    ]


def _left_out_issues(
    sections: Sequence[SectionAnswer],
    *,
    document: DocumentFile,
    paths: Mapping[str, list[str]],
) -> list[ReviewIssue]:
    """List each section the kept answer leaves out of the schema.

    The text before the first heading is no section, so it gets no issue.

    Parameters
    ----------
    sections
        The kept answer's section entries.
    document
        The contents of ``document.json``.
    paths
        Each section's printed heading path, by its heading unit's ID.

    Returns
    -------
    list[ReviewIssue]
        One ``section_left_out`` issue for each entry with a null ``path``, in the
        answer's order. It is on the section's first page and names no item. Its
        message gives the heading path, the pages counted from 1 and the reason.
    """

    left_out = [section for section in sections if section.path is None]
    if not left_out:
        return []

    pages = _section_pages(document)
    issues = []
    for section in left_out:
        heading_path = paths.get(section.unit, [])
        found = pages.get(section.unit, [])
        heading = " > ".join(heading_path) or section.unit
        reason = "no reason" if section.reason is None else f"reason {section.reason!r}"
        issues.append(
            ReviewIssue(
                check="section_left_out",
                details={
                    "heading_path": heading_path,
                    "pages": found,
                    "reason": section.reason,
                    "unit": section.unit,
                },
                item_id=None,
                left_because=None,
                message=f"section_left_out: the schema leaves out the section "
                f"{heading!r} {page_span(found)}, with {reason}",
                page_index=found[0] if found else None,
                step="schema",
            )
        )
    return issues


def _notes(
    answer_file: MappingAnswerFile | ProposalAnswerFile | None,
    *,
    plan: "SchemaPlan",
) -> SchemaNotesFile:
    """Build the notes from the answer used.

    Parameters
    ----------
    answer_file
        The proposal or mapping, saved in ``schema/``, or ``None`` when a document
        with no outline sections and no units needed no mapping.
    plan
        The step's plan.

    Returns
    -------
    SchemaNotesFile
        The notes for the given answer.

    Raises
    ------
    RuntimeError
        If a mapping's plan has no schema.
    """

    document = plan.document
    before_first_heading: BeforeFirstHeadingAnswer | None = None
    parts: list[PartAnswer] = []
    sections: list[SectionAnswer] = []
    failures: dict[SchemaCheckName, list[CheckFailure]] = {}
    schema = plan.source.schema
    if isinstance(answer_file, ProposalAnswerFile):
        schema = answer_file.kept.domain_schema
    if schema is None:
        raise RuntimeError("a mapping needs the schema it maps")

    record = None
    checks = []
    if answer_file is not None:
        kept = answer_file.kept
        before_first_heading, parts, sections = (
            kept.before_first_heading,
            kept.parts,
            kept.sections,
        )
        checks = answer_file.checks
        review = answer_file.verification
        if review is not None and review.correction_applied:
            checks = check_results(
                attempts=review.attempts, failures={c.name: [] for c in checks}
            )
        failures = {c.name: c.failures for c in checks}
        name = answer_file_name(
            fingerprint=answer_file.fingerprint, kind=answer_file.kind
        )
        record = AnswerRecord(
            checks=[*checks],
            file=f"{SCHEMA_FOLDER_NAME}/{name}",
            kind=answer_file.kind,
            page_index=None,
            target=None,
            verification=_outcome(answer_file.verification),
        )
    # The check failures come first, then the verifier's problems no correction
    # fixed, then the answer and review that saw the document as text, then the
    # sections left out.
    issues = _issues(failures)
    inputs = plan.inputs
    if answer_file is not None and record is not None:
        issues += _verifier_issues(record)
        issues += _pages_as_text_issues(answer_file, page_count=document.page_count)
        inputs = answer_file.inputs
    paths = heading_paths(document)
    issues += _left_out_issues(sections, document=document, paths=paths)
    return SchemaNotesFile(
        answer=record,
        before_first_heading=before_first_heading,
        checks=checks,
        domain_schema=schema,
        fingerprint=_notes_fingerprint(inputs, answer=answer_file),
        inputs=inputs,
        issues=issues,
        parts=_part_notes(parts, document=document),
        pydelity_version=version("pydelity"),
        schema_file=plan.source.schema_file,
        schema_source=plan.source.kind,
        schema_version=SCHEMA_NOTES_SCHEMA_VERSION,
        sections=[
            SectionNote(
                heading_path=paths.get(section.unit, []),
                path=section.path,
                reason=section.reason,
                unit=section.unit,
            )
            for section in sections
        ],
        verified=answer_file is not None and answer_file.verification is not None,
    )


def _notes_fingerprint(
    inputs: MappingInputs | ProposalInputs,
    *,
    answer: MappingAnswerFile | ProposalAnswerFile | None,
) -> str:
    """Return the fingerprint of what ``schema_notes.json`` depends on.

    Parameters
    ----------
    inputs
        The answer's inputs.
    answer
        The kept proposal or mapping and its review, if available.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the inputs and the notes' schema version.
    """

    return fingerprint(
        {
            "fingerprint": prompt_hash(inputs)
            if answer is None
            else answer.fingerprint,
            "answer": None if answer is None else answer.kept.model_dump(mode="json"),
            "verification": None
            if answer is None or answer.verification is None
            else answer.verification.model_dump(mode="json"),
            "schema_version": SCHEMA_NOTES_SCHEMA_VERSION,
        }
    )


def _outcome(
    verification: AnswerVerification[MappingVerifierVerdict]
    | AnswerVerification[ProposalVerifierVerdict]
    | None,
) -> VerifierOutcome | None:
    """Summarize the verifier's review of an answer for ``schema_notes.json``.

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


def _pages_as_text_issues(
    answer_file: MappingAnswerFile | ProposalAnswerFile, *, page_count: int
) -> list[ReviewIssue]:
    """List the answer and review that saw the document as text, with no PDF.

    Parameters
    ----------
    answer_file
        The proposal or mapping.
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
        agents.append(PROPOSER if answer_file.kind == _PROPOSAL_KIND else MAPPER)
    review = answer_file.verification
    if review is not None and review.pdf_sha256 is None:
        agents.append(VERIFIER)
    return [
        pages_as_text_issue(agent=agent, page_count=page_count, step="schema")
        for agent in agents
    ]


def _part_notes(parts: list[PartAnswer], *, document: DocumentFile) -> list[PartNote]:
    """Add the heading path and pages of each unit or box given a place of its own.

    Parameters
    ----------
    parts
        The answer's unit and box entries.
    document
        The contents of ``document.json``.

    Returns
    -------
    list[PartNote]
        Each entry in the answer's order. A unit's heading path is its
        ``section_path_text``. A box's comes from the first unit of the reading flow
        with a piece inside it, including through a nested box. When
        that unit is a section's heading, the box sits in that section and gets its
        path, ending with the heading. Otherwise the box gets the unit's
        ``section_path_text``. A box that holds no unit of the reading flow has no
        heading path, and an ID that names nothing has no heading path and no pages.
    """

    units = {unit.id: unit for unit in [*document.units, *document.furniture]}
    boxes = {box.id: box for box in document.containers}
    sections = heading_paths(document)
    # The heading path of each box, from the first unit of the reading flow it holds,
    # found by walking up from each unit's box through the boxes it sits in.
    box_paths: dict[str, list[str]] = {}
    index = _Ancestry(document.containers)
    for unit in document.units:
        path = sections.get(unit.id, unit.section_path_text)
        for piece in unit.pieces:
            for box_id in index.walk(piece).ids:
                box_paths.setdefault(box_id, path)

    notes = []
    for part in parts:
        unit = units.get(part.id)
        box = boxes.get(part.id)
        heading_path: list[str] | None
        if unit is not None:
            heading_path, pages = unit.section_path_text, unit.pages
        elif box is not None:
            heading_path, pages = box_paths.get(box.id), box.pages
        else:
            heading_path, pages = None, []
        notes.append(
            PartNote(heading_path=heading_path, id=part.id, pages=pages, path=part.path)
        )
    return notes


def _prepare_proposal(*, config: Config, source: "SchemaSource") -> set[str]:
    """Preserve the known proposals before review replaces an answer file."""

    output_folder = config.output_folder
    known = (
        _proposed_schemas(output_folder)
        if source.kind == "proposed" and not config.overwrite
        else set()
    )
    if config.overwrite:
        if (
            config.schema is None
            or publication._schema_input(config.schema).resolved
            != output_folder / SCHEMA_PROPOSED_FILE_NAME
        ):
            removed_proposal = _remove_unedited_proposed(output_folder)
            if removed_proposal and source.kind == "proposed":
                publication._watch_schema(None)
        for removed in clear_answers(output_folder / SCHEMA_FOLDER_NAME):
            logger.debug("Removed {path}, for overwrite", path=removed)
    return known


def _printed_pack(document: DocumentFile) -> EvidencePack:
    """Build printed evidence once per distinct document in this operation."""

    cache = publication._schema_packs()
    key = prompt_hash(document)
    if key not in cache:
        cache[key] = evidence_pack(document)
    return cache[key]


def _proposal_hash(schema: Mapping[str, JsonValue]) -> str:
    """Compare generated content only in the selected permission mode."""

    return publication._schema_candidate(
        authorized=publication.authorized(), sha256=canonical_sha256(schema)
    )


def _proposal_needed(
    folder: Path, *, known: set[str], proposed: Mapping[str, JsonValue]
) -> bool:
    """Keep an existing equivalent proposal and reject a concurrent edit."""

    path = folder / SCHEMA_PROPOSED_FILE_NAME
    if not path.exists():
        return True
    _check_schema_path(path)
    schema, _ = read_schema_file(path)
    if schema is None or _proposal_hash(schema) not in known:
        raise ConfigError(
            "schema_proposed.json changed during the run. Run again to map the edit."
        )._for_display()
    digest = canonical_sha256(proposed)
    return canonical_sha256(schema) != digest or not publication._proposal_current(
        path=path, sha256=digest
    )


def _proposed_schemas(output_folder: Path) -> set[str]:
    """Find comparison hashes for generated schemas in this output folder.

    A saved answer identifies only its kept schema. The index identifies what
    pydelity wrote to disk, even across a PDF change or a review that stopped
    before it could publish its correction.

    Parameters
    ----------
    output_folder
        The output folder.

    Returns
    -------
    set[str]
        The hashes of the indexed and kept schemas. Planning warns about damaged
        answer files skipped here.
    """

    hashes = set(publication.previous_proposals(output_folder))
    if not publication._owns_schema_edit(output_folder):
        # A saved answer alone cannot identify the editable file's origin.
        return hashes
    for source in _submissions(output_folder, mapping=False, quiet=True).values():
        if isinstance(source.file, ProposalAnswerFile) and all(source.records):
            hashes.add(_proposal_hash(source.file.kept.domain_schema))
    return hashes


def _remove_unedited_proposed(output_folder: Path) -> bool:
    """Remove ``schema_proposed.json`` when pydelity wrote it, for ``overwrite``.

    Keep the user's edit if the file cannot be read or its content differs from
    every known proposal in this folder.

    Parameters
    ----------
    output_folder
        The output folder.

    Returns
    -------
    bool
        Whether this call removed the generated proposal.
    """

    path = output_folder / SCHEMA_PROPOSED_FILE_NAME
    if not path.is_file() or not publication._independent_schema(path):
        return False
    schema, _ = read_schema_file(path)
    if schema is None or _proposal_hash(schema) not in _proposed_schemas(output_folder):
        return False
    publication._check_destination(path)
    if not publication._owns_file(path=path):
        return False
    publication.invalidate(SCHEMA_PROPOSED_FILE_NAME)
    publication._check_destination(path)
    if not publication._owns_file(path=path):
        return False
    path.unlink(missing_ok=True)
    logger.debug("Removed {path}, for overwrite", path=path)
    return True


async def _review(  # noqa: PLR0913 - the answer, the plan and the request's parts
    answer_file: MappingAnswerFile | ProposalAnswerFile,
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
    plan: "SchemaPlan",
) -> MappingAnswerFile | ProposalAnswerFile:
    """Ask the verifier to review the submitted answer.

    Parameters
    ----------
    answer_file
        The proposal or mapping, with no review.
    config
        The run's settings.
    model
        The domain schema's model and settings.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached.
    pdf
        The PDF.
    plan
        The step's plan.

    Returns
    -------
    MappingAnswerFile | ProposalAnswerFile
        The answer file with its review.

    Raises
    ------
    RuntimeError
        If a mapping's plan has no schema.
    """

    reviewed: MappingAnswerFile | ProposalAnswerFile
    if isinstance(answer_file, ProposalAnswerFile):
        proposal_review = await verify_proposal(
            plan.pack,
            answer=answer_file.answer,
            config=config,
            document=plan.document,
            model=model,
            on_attached=on_attached,
            pdf=pdf,
        )
        reviewed = answer_file.model_copy(update={"verification": proposal_review})
    else:
        schema = plan.source.schema
        if schema is None:
            raise RuntimeError("a mapping needs the schema it maps")
        mapping_review = await verify_mapping(
            plan.pack,
            answer=answer_file.answer,
            config=config,
            document=plan.document,
            model=model,
            on_attached=on_attached,
            pdf=pdf,
            schema=schema,
        )
        reviewed = answer_file.model_copy(update={"verification": mapping_review})
    return reviewed


def _same_notes(notes: SchemaNotesFile, *, plan: "SchemaPlan") -> bool:
    """Compare the whole selected result except the package stamp."""

    if plan.asks_model or not plan._current:
        return False
    rebuilt = plan._notes()
    return notes == rebuilt.model_copy(
        update={"pydelity_version": notes.pydelity_version}
    )


def _saved_notes(output_folder: Path, *, quiet: bool) -> SchemaNotesFile | None:
    """Load ``schema_notes.json``, warning when it is damaged.

    Parameters
    ----------
    output_folder
        The output folder.
    quiet
        Whether to leave out the warning, for the cost estimate.

    Returns
    -------
    SchemaNotesFile | None
        The notes, or ``None`` when the file is absent or damaged.
    """

    loaded = load_model(
        model_type=SchemaNotesFile, path=output_folder / SCHEMA_NOTES_FILE_NAME
    )
    damage, notes = loaded.damage, loaded.model
    if notes is not None:
        found_major = notes.schema_version.split(".", maxsplit=1)[0]
        major = SCHEMA_NOTES_SCHEMA_VERSION.split(".", maxsplit=1)[0]
        if found_major == major:
            return notes
        damage = (
            f"{SCHEMA_NOTES_FILE_NAME} has schema version {notes.schema_version}; "
            f"this pydelity reads version {major}.x"
        )
    if damage is not None and not quiet:
        warn(
            f"{damage}; writing it again",
            code="damaged_output",
            details={"file": SCHEMA_NOTES_FILE_NAME},
        )
    return None


def _section_pages(document: DocumentFile) -> dict[str, list[int]]:
    """Give each section of the outline the pages of its heading and content.

    A section's pages are those of each unit of the reading flow whose innermost
    section it is. A section's heading unit is in its own section, and every other
    unit is in the section of the last heading in its ``section_path``. Projection
    gives each unit its section by the same rule.

    Parameters
    ----------
    document
        The contents of ``document.json``.

    Returns
    -------
    dict[str, list[int]]
        The sorted page indexes of each section that holds a unit, by its heading
        unit's ID.
    """

    headings = {node.unit for node in document.outline.nodes}
    pages: dict[str, set[int]] = {}
    for unit in document.units:
        if unit.id in headings:
            section = unit.id
        elif unit.section_path:
            section = unit.section_path[-1]
        else:
            continue
        pages.setdefault(section, set()).update(unit.pages)
    return {section: sorted(found) for section, found in pages.items()}


def _settings(config: Config) -> SchemaSettings:
    """Collect the domain schema settings that its answers depend on.

    Parameters
    ----------
    config
        The run's settings.

    Returns
    -------
    SchemaSettings
        The settings.
    """

    settings = config.advanced.schema
    return SchemaSettings(
        check_retries=settings.check_retries,
        effort=settings.effort,
        max_output_tokens=settings.max_output_tokens,
    )


def _submissions(folder: Path, *, mapping: bool, quiet: bool) -> dict[str, _Submission]:
    """Open owned schema answers with independent producer and review records."""

    sources = {}
    kind = _MAPPING_KIND if mapping else _PROPOSAL_KIND
    for path in sorted((folder / SCHEMA_FOLDER_NAME).glob(f"{kind}-*.json")):
        saved = publication._page_result(
            model_type=MappingAnswerFile if mapping else ProposalAnswerFile, path=path
        )
        if saved is None:
            if not quiet and publication.damaged(path):
                warn(
                    f"Cannot validate {path.name}. Asking for its answer again.",
                    code="damaged_output",
                    details={"file": f"{SCHEMA_FOLDER_NAME}/{path.name}"},
                )
            continue
        file, records = saved
        if (
            file.inputs.prompt_version == PROMPT_VERSION
            and file.schema_version == SCHEMA_ANSWER_SCHEMA_VERSION
        ):
            sources[file.fingerprint] = _Submission(file=file, records=records)
    return sources


def _unusable(path: Path, *, edited: bool, problems: list[str]) -> ConfigError:
    """Make the error for a schema the user gave or edited that cannot be used.

    Parameters
    ----------
    path
        The schema file.
    edited
        Whether the file is an edited ``schema_proposed.json``.
    problems
        Every problem found, each on its own line of the message.

    Returns
    -------
    ConfigError
        The error, naming the file and each problem, and for an edited
        ``schema_proposed.json``, the ways on.
    """

    lines = [f"The domain schema in {path} cannot be used:"]
    lines += [f"- {problem}" for problem in problems]
    if edited:
        lines.append(_EDITED_WAYS_ON)
    # User-defined schema paths and validator messages can contain source text.
    checks = [
        name
        for name in ("keywords", "keys", "verbatim")
        if any(problem.startswith(f"{name}:") for problem in problems)
    ]
    count = len(problems)
    summary = f"{lines[0]} {count} validation problem{'' if count == 1 else 's'}."
    if checks:
        summary += f" Failed checks: {', '.join(checks)}."
    if edited:
        summary += f"\n{_EDITED_WAYS_ON}"
    return ConfigError("\n".join(lines))._for_display(summary)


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
        issue's ``details`` give the answer file, its kind and the problem's ref.
    """

    verification = record.verification
    if verification is None or verification.correction_applied:
        return []
    return [
        ReviewIssue(
            check="verifier",
            details={"file": record.file, "kind": record.kind, "ref": problem.ref},
            item_id=None,
            left_because=None,
            message=f"verifier: {problem.description}",
            page_index=None,
            step="schema",
        )
        for problem in verification.problems
    ]


def _write_proposed(schema: Mapping[str, JsonValue], *, output_folder: Path) -> None:
    """Write a proposal's schema to ``schema_proposed.json``.

    Parameters
    ----------
    schema
        The proposal's kept schema.
    output_folder
        The output folder.
    """

    # The schema is written as the answer gave it: its keys in the answer's order,
    # non-ASCII text kept, and every annotation kept.
    text = json.dumps(schema, allow_nan=False, ensure_ascii=False, indent=2)
    write_text_atomic(path=output_folder / SCHEMA_PROPOSED_FILE_NAME, text=text + "\n")
    logger.info("Domain schema: wrote {name}", name=SCHEMA_PROPOSED_FILE_NAME)


@dataclass(frozen=True)
class SchemaPlan:
    """What the domain schema reuses, and whether it asks, before it asks.

    Attributes
    ----------
    document
        The document, as ``document.json`` holds it.
    inputs
        What the answer depends on when its request carries the PDF: a proposal's
        inputs, or a mapping's for a ``user`` or ``edited`` schema.
    notes
        The notes, when they are current and are used as they are, else ``None``.
    pack
        The document's evidence pack.
    saved
        The saved answer for ``inputs`` or ``text_inputs``, or ``None`` when the
        model is to be asked or no mapping is needed.
    source
        The schema the step uses.
    verify
        Whether the domain schema's verifier is on.
    """

    _request: _SchemaRequest
    _sources: Mapping[str, _Submission]
    document: DocumentFile
    notes: SchemaNotesFile | None
    saved: _SchemaFile | None
    source: "SchemaSource"
    verify: bool
    _review_key: str | None = None

    def _check(
        self, answer: MappingAnswer | ProposalAnswer, *, correction: bool
    ) -> dict[SchemaCheckName, list[CheckFailure]]:
        """Use printed text for proposals and the selected schema for mappings."""

        if isinstance(answer, ProposalAnswer):
            check = _correction_failures if correction else run_proposal_checks
            return check(answer, document=self.document, printed=self.pack.printed)
        schema = self.source.schema
        if schema is None:
            raise ValueError("Missing schema for a mapping.")
        return run_mapping_checks(answer, document=self.document, schema=schema)

    @property
    def _current(self) -> bool:
        """Require the selected result and its complete history in the same file."""

        if self.saved is None:
            return not self.asks_answer
        key = self.saved.fingerprint
        source = self._sources.get(key)
        return (
            source is not None
            and source.file == self.saved
            and all(source.records)
            and self._review_key in (None, key)
        )

    def _matching_review(
        self, original: _SchemaFile
    ) -> tuple[str | None, _SchemaReview | None]:
        """Compare the submitted answer and the reviewer's own rendered request."""

        proposal = prompt_hash(original.answer)
        prompts: dict[bool, str] = {}
        for key in sorted(self._sources, key=lambda key: key != original.fingerprint):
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
            if record.prompt_sha256 == prompts[as_text]:
                return key, review
        return None, None

    def _notes(self) -> SchemaNotesFile:
        """Build the kept destinations once for each checked set of inputs."""

        cache = publication._schema_notes()
        key = prompt_hash(self.document, self.inputs, self.source, self.saved)
        if key not in cache:
            cache[key] = _notes(self.saved, plan=self)
        return cache[key]

    def _plan_writes(self, folder: Path) -> None:
        """Keep reviews with the saved producer, including text answers."""

        if self.saved is None:
            key = self._request._prompt(as_text=False, review=None)
            kind = _PROPOSAL_KIND if self.source.schema is None else _MAPPING_KIND
        else:
            key, kind = self.saved.fingerprint, self.saved.kind
        name = answer_file_name(fingerprint=key, kind=kind)
        publication._plan_write(folder / SCHEMA_FOLDER_NAME / name)

    def _publish_answer(self, folder: Path, *, fresh: bool = False) -> None:
        """Publish only the selected submission, keeping equal bytes intact."""

        file = self.saved
        if file is None:
            return
        publication._check_schema()
        name = answer_file_name(fingerprint=file.fingerprint, kind=file.kind)
        path = folder / SCHEMA_FOLDER_NAME / name
        # A new review can repeat the old verdict on a different request.
        # Commit its own proof even if the reviewed bytes happen to match.
        if fresh or not self._current:
            if self._review_key is not None:
                publication._schema_review(
                    key=file.fingerprint, previous=self._review_key
                )
            save_answer(file, folder=path.parent, kind=file.kind)
            logger.info("Domain schema: wrote {name}", name=name)
        elif load_model(model_type=type(file), path=path).model != file:
            raise SchemaError(
                "The schema answer changed before publication."
            )._for_display()
        publication.select_outputs(
            expected={f"{SCHEMA_FOLDER_NAME}/{name}": file.fingerprint}, folder=folder
        )

    def _select(
        self, *, exhausted: list[str], original: _SchemaFile
    ) -> "SchemaPlan | None":
        """Check the correction separately before deciding whether to ask again."""

        def check(
            *, answer: MappingAnswer | ProposalAnswer, attempts: int, correction: bool
        ) -> list[SchemaCheckResult]:
            """Reuse the original findings shown to the reviewer."""

            if not correction:
                return original.checks
            return check_results(
                attempts=attempts, failures=self._check(answer, correction=True)
            )

        key, review = self._matching_review(original)
        selected = _select_answer(
            check=check,
            check_retries=self.inputs.settings.check_retries,
            exhausted_strict=exhausted,
            original=original,
            require_review=False,
            review=review,
            review_matches=review is not None,
        )
        if selected.answer is None:
            return None
        kept: _SchemaReview | None = None
        if selected.verification is not None:
            if isinstance(original, ProposalAnswerFile):
                kept = PdfAnswerVerification[ProposalVerifierVerdict].model_validate(
                    selected.verification
                )
            else:
                kept = PdfAnswerVerification[MappingVerifierVerdict].model_validate(
                    selected.verification
                )
        checks = original.checks
        if kept is None or not kept.correction_applied:
            checks = [SchemaCheckResult.model_validate(c) for c in selected.checks]
        saved = original.model_copy(update={"checks": checks, "verification": kept})
        return replace(self, _review_key=key if kept is not None else None, saved=saved)

    def _stored(self) -> "SchemaPlan":
        """Prefer a complete PDF or text submission over a pending review."""

        pending = None
        for as_text in (False, True):
            key = self._request._prompt(as_text=as_text, review=None)
            source = self._sources.get(key)
            if source is None or source.file.inputs != (
                self.text_inputs if as_text else self.inputs
            ):
                continue
            producer = source.records[0]
            if not isinstance(producer, _Producer) or producer.prompt_sha256 != key:
                continue
            file = source.file
            checks = check_results(
                attempts=file.attempts,
                failures=mark_kept(
                    failures=self._check(file.answer, correction=False),
                    saved=file.checks,
                ),
            )
            plan = self._select(
                exhausted=producer.exhausted_strict,
                original=file.model_copy(update={"checks": checks}),
            )
            if plan is not None:
                if not plan.asks_model:
                    return plan
                pending = pending or plan
        return pending or self

    @property
    def asks_answer(self) -> bool:
        """Whether a proposal or a mapping is to be asked for.

        A proposal always needs an answer. A mapping needs none when it has no entry
        to give: the outline has no sections and the reading flow has no units.
        """

        if self.notes is not None or self.saved is not None:
            return False
        return (
            self.source.kind == "proposed"
            or bool(self.document.outline.nodes)
            or bool(self.document.units)
        )

    @property
    def asks_model(self) -> bool:
        """Whether a request is planned: for an answer, or for the verifier's review.

        While the verifier is on, a new answer and a saved one no verifier reviewed
        are reviewed.
        """

        if self.asks_answer:
            return True
        return (
            self.verify and self.saved is not None and self.saved.verification is None
        )

    @property
    def estimate_notes(self) -> SchemaNotesFile | None:
        """Use the kept mapping for planning while a review is pending."""

        if self.notes is not None or self.asks_answer:
            return self.notes
        return self._notes()

    @property
    def inputs(self) -> MappingInputs | ProposalInputs:
        """Return the inputs for the PDF form."""

        return self._request.inputs

    @property
    def pack(self) -> EvidencePack:
        """Return the printed evidence used for both agents."""

        return self._request.pack

    @property
    def reused(self) -> bool:
        """Whether the notes, and for a proposal its file, are used as they are."""

        return self.notes is not None

    @property
    def text_inputs(self) -> MappingInputs | ProposalInputs:
        """What the answer depends on when its request carries the document's text.

        The text form carries the same text with no PDF, so only the PDF differs.
        """

        return self.inputs.model_copy(update={"pdf_sha256": None})


@dataclass(frozen=True)
class SchemaResult:
    """The notes the domain schema wrote or reused, and whether it asked the model.

    Attributes
    ----------
    asked
        Whether the model was asked anything: for a proposal or a mapping, or for
        the verifier's review.
    notes
        The notes.
    """

    asked: bool
    notes: SchemaNotesFile


@dataclass(frozen=True)
class SchemaSource:
    """Which schema the domain schema uses, settled once before any request.

    Attributes
    ----------
    file
        The user's file, as an absolute path, for ``user``, else
        ``schema_proposed.json`` in the output folder.
    kind
        ``user`` when ``schema`` is set, ``edited`` for a ``schema_proposed.json``
        the user edited, else ``proposed``.
    schema
        The schema read from ``file``, or ``None`` for ``proposed``.
    sha256
        The schema's canonical hash, or ``None`` for ``proposed``.
    """

    file: Path
    kind: Literal["proposed", "edited", "user"]
    schema: dict[str, JsonValue] | None
    sha256: str | None

    @property
    def schema_file(self) -> str:
        """The schema's file as the notes name it.

        The user's file's absolute path for ``user``, else ``schema_proposed.json``.
        """

        return str(self.file) if self.kind == "user" else SCHEMA_PROPOSED_FILE_NAME


async def make_schema(
    plan: SchemaPlan,
    *,
    config: Config,
    model: StepModel | None,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> SchemaResult:
    """Request any missing answer or review and publish the checked result.

    With ``overwrite`` set, a ``schema_proposed.json`` that pydelity wrote is removed
    first, then the saved answers are removed. A required review uses the
    original submission and its current findings. A proposal's
    schema is written when needed, then the notes to ``schema_notes.json``.
    A mapping writes only the notes.

    Parameters
    ----------
    plan
        The step's plan.
    config
        The run's settings.
    model
        The domain schema's model and settings, or ``None`` when the plan asks
        nothing.
    on_attached
        Called with how the request carries the PDF, each time the PDF is attached.
    pdf
        The PDF.

    Returns
    -------
    SchemaResult
        The notes, written or reused, and whether the model was asked.

    Raises
    ------
    ProviderError
        If the provider rejects the upload for an invalid API key or as too large,
        or a request fails after the provider retries.
    RuntimeError
        If the plan asks the model and ``model`` is ``None``.
    SchemaError
        If the model or the verifier refuses, runs out of output tokens, or never
        gives a usable answer.
    """

    publication._check_schema()
    if plan.notes is not None:
        return SchemaResult(asked=False, notes=plan.notes)

    output_folder = config.output_folder
    known = _prepare_proposal(config=config, source=plan.source)
    asked = plan.asks_model
    if asked:
        if model is None:
            raise RuntimeError("the domain schema's request needs a model")
        plan = await _ask(
            plan, config=config, model=model, on_attached=on_attached, pdf=pdf
        )
    plan._publish_answer(output_folder, fresh=asked)
    answer_file = plan.saved
    # Only a proposal writes schema_proposed.json. Keep user inputs intact.
    if isinstance(answer_file, ProposalAnswerFile):
        publication._check_schema()
        proposed = answer_file.kept.domain_schema
        if config.overwrite or _proposal_needed(
            output_folder, known=known, proposed=proposed
        ):
            _write_proposed(proposed, output_folder=output_folder)
    publication._check_schema()
    notes = plan._notes()
    write_model_atomic(model=notes, path=output_folder / SCHEMA_NOTES_FILE_NAME)
    publication._check_schema()
    logger.info("Domain schema: wrote {name}", name=SCHEMA_NOTES_FILE_NAME)
    return SchemaResult(asked=asked, notes=notes)


def plan_schema(
    document: DocumentFile,
    *,
    config: Config,
    quiet: bool = False,
    source: SchemaSource,
) -> SchemaPlan:
    """Select the proposal or mapping and its review before estimating any work.

    Check the PDF and text forms against the printed evidence and the selected
    schema. Reuse notes only when every destination, issue and source agrees
    with the reconstructed result and all required reviews are present.

    Parameters
    ----------
    document
        The document, as ``document.json`` holds it.
    config
        The run's settings.
    quiet
        Whether to leave out the warnings and log lines and remove no file, for the
        cost estimate.
    source
        The schema the step uses, from `resolve_schema_source`.

    Returns
    -------
    SchemaPlan
        The plan.
    """

    publication._check_schema()
    output_folder = config.output_folder
    pack = _printed_pack(document)
    inputs = _inputs(
        config=config, pack=pack, pdf_sha256=document.pdf_sha256, source=source
    )
    notes = None if config.overwrite else _saved_notes(output_folder, quiet=quiet)
    if notes is not None and source.sha256 == canonical_sha256(notes.domain_schema):
        source = replace(source, schema=notes.domain_schema)
    plan = _checked(
        document,
        folder=output_folder,
        overwrite=config.overwrite,
        quiet=quiet,
        request=_SchemaRequest(inputs=inputs, pack=pack, schema=source.schema),
        source=source,
        verify=config.verify_schema,
    )
    publication._check_schema()
    if (
        notes is not None
        and _same_notes(notes, plan=plan)
        and (source.kind != "user" or publication._same_schema_source())
    ):
        if not quiet:
            logger.info("Domain schema: {name} reused", name=SCHEMA_NOTES_FILE_NAME)
        return replace(plan, notes=notes)
    saved = plan.saved
    mapping = source.kind != "proposed"
    if not quiet:
        noun = "mapping" if mapping else "proposal"
        if saved is not None and plan.asks_model:
            logger.info(
                "Domain schema: the saved {noun} reused, for the verifier to review",
                noun=noun,
            )
        elif saved is not None:
            logger.info("Domain schema: the saved {noun} reused", noun=noun)
        elif plan.asks_answer:
            logger.info(
                "Domain schema: no saved {noun} for these inputs; asking the model",
                noun=noun,
            )
        else:
            logger.info("Domain schema: the document has no sections or text to map")
    return plan


def resolve_schema_source(config: Config) -> SchemaSource:
    """Settle which schema the domain schema uses, before any request.

    An explicit ``schema`` gives ``user``. Otherwise ``overwrite`` or a missing
    ``schema_proposed.json`` gives ``proposed``. A file matching a known proposal
    in this folder also gives ``proposed``, even after a PDF change. Only a
    change to this PDF's own proposal gives ``edited``. Check user schemas
    and edits without writing files.

    Parameters
    ----------
    config
        The run's settings, with the output folder prepared.

    Returns
    -------
    SchemaSource
        The source, with the schema and its canonical hash for ``user`` and
        ``edited``.

    Raises
    ------
    ConfigError
        If the proposal's origin is uncertain or a ``user`` or ``edited``
        schema cannot be read, is not valid JSON,
        repeats a name in an object, is not an object at the top, or fails the
        ``keywords``, ``keys`` or ``verbatim`` check. The message names the file and
        each problem, and for ``schema_proposed.json``, the ways on.
    """

    if config.schema is not None:
        supplied = publication._schema_input(config.schema)
        _check_schema_path(supplied.resolved)
        schema, problems = check_user_schema(
            expected=supplied.stat, path=supplied.resolved
        )
        publication._schema_input(config.schema)
        if schema is None or problems:
            raise _unusable(config.schema, edited=False, problems=problems)
        digest = canonical_sha256(schema)
        publication._watch_supplied(digest=digest, path=config.schema)
        if supplied.resolved == config.output_folder / SCHEMA_PROPOSED_FILE_NAME:
            publication._watch_schema(digest)
        logger.info("Domain schema: using your schema in {path}", path=config.schema)
        return SchemaSource(
            file=config.schema, kind="user", schema=schema, sha256=digest
        )

    path = config.output_folder / SCHEMA_PROPOSED_FILE_NAME
    proposed = SchemaSource(file=path, kind="proposed", schema=None, sha256=None)
    if config.overwrite or not path.exists():
        publication._watch_schema(
            publication._schema_digest(path, overwrite=True)
            if config.overwrite
            else None
        )
        return proposed
    _check_schema_path(path)
    schema, problems = check_user_schema(path)
    digest = None if schema is None else canonical_sha256(schema)
    publication._watch_schema(digest)
    # A known proposal can fail checks. Compare it before validating an edit.
    if schema is not None and _proposal_hash(schema) in _proposed_schemas(
        config.output_folder
    ):
        return proposed
    if not publication._owns_schema_edit(config.output_folder):
        raise ConfigError(
            "Cannot confirm that schema_proposed.json belongs to this PDF and "
            "recovery setting. Select a schema explicitly, choose a separate "
            "output folder, or use --overwrite --no-pause to request a new proposal."
        )._for_display()
    if schema is None or problems:
        raise _unusable(path, edited=True, problems=problems)
    logger.info(
        "Domain schema: {name} was edited, so it is used as your schema",
        name=SCHEMA_PROPOSED_FILE_NAME,
    )
    return SchemaSource(file=path, kind="edited", schema=schema, sha256=digest)
