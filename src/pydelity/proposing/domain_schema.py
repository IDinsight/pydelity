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
An answer's fingerprint covers the evidence pack, the PDF, the domain schema's model,
settings and instructions, the prompt version, and for a mapping the schema's
canonical hash. So new translations or plain versions reuse it, while anything that
changes the pack asks again. When the request with the PDF is too long for the
model's context window, its text form, with no PDF, goes instead, and its answer's
inputs have no PDF. A saved answer is looked up with the PDF form's fingerprint, then
the text form's, and notes are current when they match either.

Each answer is saved in ``schema/`` as soon as it is accepted. The outputs are then
written from it: ``schema_proposed.json``, the proposed schema alone, for a proposal
only, then ``schema_notes.json``, which holds the schema, the answer's entries with the
heading paths of their sections, the checks on the answer and the step's review
issues. Each section the answer leaves out is a ``section_left_out`` issue, so it is
on the review list before projection runs. When the notes have
a matching fingerprint and source, ``overwrite`` is not set, and for a proposal
``schema_proposed.json`` holds the notes' schema, the outputs are used as they are.
Otherwise a saved answer with a matching fingerprint is written out again with no
request. A ``schema_notes.json`` that cannot be read is warned about and written
again. With ``overwrite`` set, when the step runs and before its request, a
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
from pydelity.assembling.schemas import (
    AnswerRecord,
    AnswerVerification,
    DocumentFile,
    VerifierOutcome,
)
from pydelity.config.schemas import Config
from pydelity.errors import ConfigError
from pydelity.pipeline import current as publication
from pydelity.proposing.llm import (
    MAPPER,
    PROPOSER,
    VERIFIER,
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
    mapper_instructions,
    proposer_instructions,
    verifier_instructions,
)
from pydelity.proposing.schemas import (
    BeforeFirstHeadingAnswer,
    MappingAnswerFile,
    MappingInputs,
    MappingVerifierVerdict,
    PartAnswer,
    PartNote,
    ProposalAnswerFile,
    ProposalInputs,
    ProposalVerifierVerdict,
    SchemaNotesFile,
    SchemaSettings,
    SectionAnswer,
    SectionNote,
)
from pydelity.proposing.validators import (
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
    answer_file_name,
    clear_answers,
    load_answers,
    save_answer,
)
from pydelity.utils.check_retries import mark_kept
from pydelity.utils.coroutines import warn
from pydelity.utils.files import load_model, write_model_atomic, write_text_atomic
from pydelity.utils.fingerprints import fingerprint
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

# The domain schema's folder in the output folder, which holds its answer files.
SCHEMA_FOLDER_NAME = "schema"

# The notes' file name in the output folder.
SCHEMA_NOTES_FILE_NAME = "schema_notes.json"

# The proposed schema's file name in the output folder.
SCHEMA_PROPOSED_FILE_NAME = "schema_proposed.json"


def _answer_fingerprint(inputs: MappingInputs | ProposalInputs) -> str:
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

    builder = (
        mapper_instructions
        if isinstance(inputs, MappingInputs)
        else proposer_instructions
    )
    return publication.request(
        inputs=inputs.model_dump(mode="json")
        | {"schema_version": SCHEMA_ANSWER_SCHEMA_VERSION},
        prompt=[
            builder(
                inputs.instructions,
                as_text=inputs.pdf_sha256 is None,
                styles=inputs.styles,
            ),
            inputs.evidence_sha256,
            inputs.schema_sha256 if isinstance(inputs, MappingInputs) else None,
        ],
    )


async def _ask_mapping(  # noqa: PLR0913 - the plan, the request's parts and the PDF
    plan: "SchemaPlan",
    *,
    config: Config,
    inputs: MappingInputs,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
    schema: Mapping[str, JsonValue],
) -> MappingAnswerFile:
    """Ask the model to map the document to a schema, and save its answer file.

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
    MappingAnswerFile
        The answer file, saved in ``schema/``, with no PDF in its inputs when the
        answer came from the text form of the request.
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
        fingerprint=_answer_fingerprint(inputs),
        inputs=inputs,
        kind=_MAPPING_KIND,
        pydelity_version=version("pydelity"),
        schema_version=SCHEMA_ANSWER_SCHEMA_VERSION,
        verification=None,
    )
    folder = config.output_folder / SCHEMA_FOLDER_NAME
    name = save_answer(answer_file, folder=folder, kind=_MAPPING_KIND)
    logger.info("Domain schema: wrote {name}", name=name)
    return answer_file


async def _ask_proposal(
    plan: "SchemaPlan",
    *,
    config: Config,
    model: StepModel,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> ProposalAnswerFile:
    """Ask the model for a proposal, and save its answer file.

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
    ProposalAnswerFile
        The answer file, saved in ``schema/``, with no PDF in its inputs when the
        answer came from the text form of the request.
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
        fingerprint=_answer_fingerprint(inputs),
        inputs=inputs,
        kind=_PROPOSAL_KIND,
        pydelity_version=version("pydelity"),
        schema_version=SCHEMA_ANSWER_SCHEMA_VERSION,
        verification=None,
    )
    folder = config.output_folder / SCHEMA_FOLDER_NAME
    name = save_answer(answer_file, folder=folder, kind=_PROPOSAL_KIND)
    logger.info("Domain schema: wrote {name}", name=name)
    return answer_file


def _check_schema_path(path: Path) -> None:
    """Refuse aliases whose recovery permission cannot be established."""

    if not publication._independent_schema(path):
        raise ConfigError(
            "The schema has multiple hard links and could belong to another "
            "recovery setting. Select an independent schema file."
        )._for_display()


def _current(
    notes: SchemaNotesFile,
    *,
    expected: str,
    output_folder: Path,
    source: "SchemaSource",
    verify: bool,
) -> bool:
    """Tell whether the notes, and for a proposal its file, can be used as they are.

    Parameters
    ----------
    notes
        The notes, as ``schema_notes.json`` holds them.
    expected
        The fingerprint of the request form and its kept answer.
    output_folder
        The output folder.
    source
        The schema the step uses.
    verify
        Whether the domain schema's verifier is on.

    Returns
    -------
    bool
        Whether the notes were written for these inputs from this source and file,
        from a reviewed answer or none while the verifier is on, and for a proposal,
        whether ``schema_proposed.json`` reads cleanly and holds the notes' schema.
    """

    if (
        notes.fingerprint != expected
        or notes.schema_source != source.kind
        or notes.schema_file != source.schema_file
    ):
        return False
    # Notes from an answer no verifier reviewed are written again after its review.
    if verify and notes.answer is not None and not notes.verified:
        return False
    if source.kind == "user":
        return publication._same_schema_source()
    if source.kind != "proposed":
        return True
    schema, _ = read_schema_file(output_folder / SCHEMA_PROPOSED_FILE_NAME)
    return schema is not None and canonical_sha256(schema) == canonical_sha256(
        notes.domain_schema
    )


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
    # The checks are run again on the answer kept, which is the one written.
    if isinstance(answer_file, ProposalAnswerFile):
        kept = answer_file.kept
        schema = kept.domain_schema
        failures = mark_kept(
            failures=run_proposal_checks(
                answer=kept, document=document, printed=plan.pack.printed
            ),
            review=answer_file.verification,
            saved=answer_file.checks,
        )
        before_first_heading, parts, sections = (
            kept.before_first_heading,
            kept.parts,
            kept.sections,
        )
    else:
        schema = plan.source.schema
        if schema is None:
            raise RuntimeError("a mapping needs the schema it maps")
        if answer_file is not None:
            kept = answer_file.kept
            failures = mark_kept(
                failures=run_mapping_checks(
                    answer=kept, document=document, schema=schema
                ),
                review=answer_file.verification,
                saved=answer_file.checks,
            )
            before_first_heading, parts, sections = (
                kept.before_first_heading,
                kept.parts,
                kept.sections,
            )

    record = None
    checks = []
    if answer_file is not None:
        checks = check_results(failures, attempts=answer_file.attempts)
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
            "fingerprint": _answer_fingerprint(inputs),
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
    saved = load_answers(
        output_folder / SCHEMA_FOLDER_NAME,
        check_review=False,
        kind=_PROPOSAL_KIND,
        model_type=ProposalAnswerFile,
        quiet=True,
        schema_version=SCHEMA_ANSWER_SCHEMA_VERSION,
    )
    for answer_file in saved.values():
        # An answer file edited by hand can hold NaN, which no JSON file can.
        try:
            hashes.add(_proposal_hash(answer_file.kept.domain_schema))
        except ValueError:
            continue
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
    """Ask the verifier to review an answer, and save its answer file again.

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
        The answer file with its review, saved in ``schema/``.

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
    folder = config.output_folder / SCHEMA_FOLDER_NAME
    name = save_answer(reviewed, folder=folder, kind=reviewed.kind)
    logger.info("Domain schema: wrote {name}", name=name)
    return reviewed


def _saved_answer(
    *, config: Config, fingerprints: Sequence[str], mapping: bool, quiet: bool
) -> MappingAnswerFile | ProposalAnswerFile | None:
    """Find the saved answer for the step's inputs.

    Parameters
    ----------
    config
        The run's settings.
    fingerprints
        The answer's fingerprints, in the order to look them up.
    mapping
        Whether the answer is a mapping, rather than a proposal.
    quiet
        Whether to give no warning and remove no file, for the cost estimate.

    Returns
    -------
    MappingAnswerFile | ProposalAnswerFile | None
        The saved answer, or ``None`` when there is none or ``overwrite`` is set.
    """

    if config.overwrite:
        return None
    folder = config.output_folder / SCHEMA_FOLDER_NAME
    answers: Mapping[str, MappingAnswerFile | ProposalAnswerFile]
    if mapping:
        answers = load_answers(
            folder,
            kind=_MAPPING_KIND,
            model_type=MappingAnswerFile,
            quiet=quiet,
            schema_version=SCHEMA_ANSWER_SCHEMA_VERSION,
        )
    else:
        answers = load_answers(
            folder,
            kind=_PROPOSAL_KIND,
            model_type=ProposalAnswerFile,
            quiet=quiet,
            schema_version=SCHEMA_ANSWER_SCHEMA_VERSION,
        )
    return next((answers[name] for name in fingerprints if name in answers), None)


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
        model is to be asked, no mapping is needed, or the notes are used as they
        are.
    source
        The schema the step uses.
    verify
        Whether the domain schema's verifier is on.
    """

    document: DocumentFile
    inputs: MappingInputs | ProposalInputs
    notes: SchemaNotesFile | None
    pack: EvidencePack
    saved: MappingAnswerFile | ProposalAnswerFile | None
    source: "SchemaSource"
    verify: bool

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
        return _notes(self.saved, plan=self)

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
    """Ask for the proposal or mapping when none is saved, then write the outputs.

    With ``overwrite`` set, a ``schema_proposed.json`` that pydelity wrote is removed
    first, then the saved answers are removed. While the verifier is on, it reviews the
    answer when no verifier has, and the answer file is written again. A proposal's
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
    answer_file = plan.saved
    if plan.asks_model and model is None:
        raise RuntimeError("the domain schema's request needs a model")
    if plan.asks_answer and model is not None:
        schema, inputs = plan.source.schema, plan.inputs
        if schema is not None and isinstance(inputs, MappingInputs):
            answer_file = await _ask_mapping(
                plan,
                config=config,
                inputs=inputs,
                model=model,
                on_attached=on_attached,
                pdf=pdf,
                schema=schema,
            )
        else:
            answer_file = await _ask_proposal(
                plan, config=config, model=model, on_attached=on_attached, pdf=pdf
            )
    if (
        plan.verify
        and model is not None
        and answer_file is not None
        and answer_file.verification is None
    ):
        answer_file = await _review(
            answer_file,
            config=config,
            model=model,
            on_attached=on_attached,
            pdf=pdf,
            plan=plan,
        )
    # Only a proposal writes schema_proposed.json. Keep user inputs intact.
    if isinstance(answer_file, ProposalAnswerFile):
        publication._check_schema()
        proposed = answer_file.kept.domain_schema
        if config.overwrite or _proposal_needed(
            output_folder, known=known, proposed=proposed
        ):
            _write_proposed(proposed, output_folder=output_folder)
    publication._check_schema()
    notes = _notes(answer_file, plan=plan)
    write_model_atomic(model=notes, path=output_folder / SCHEMA_NOTES_FILE_NAME)
    publication._check_schema()
    logger.info("Domain schema: wrote {name}", name=SCHEMA_NOTES_FILE_NAME)
    return SchemaResult(asked=plan.asks_model, notes=notes)


def plan_schema(
    document: DocumentFile,
    *,
    config: Config,
    quiet: bool = False,
    source: SchemaSource,
) -> SchemaPlan:
    """Plan the domain schema: reuse its outputs, or find the answer to write them.

    The notes are used as they are when their fingerprint matches either form of the
    request, their source and schema file match, ``overwrite`` is not set, a verifier
    reviewed their answer while the verifier is on, and for a proposal,
    ``schema_proposed.json`` holds the notes' schema. Otherwise the saved answers are
    loaded, unless ``overwrite`` is set, and the one for these inputs is used when it
    is there, the PDF form's first, then the text form's.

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
    pack = evidence_pack(document)
    inputs = _inputs(
        config=config, pack=pack, pdf_sha256=document.pdf_sha256, source=source
    )
    forms = [inputs, inputs.model_copy(update={"pdf_sha256": None})]
    publication.reviewer(
        folder=SCHEMA_FOLDER_NAME,
        rules=verifier_instructions("", instructions=inputs.instructions),
    )
    mapping = source.kind != "proposed"
    saved = _saved_answer(
        config=config,
        fingerprints=[_answer_fingerprint(form) for form in forms],
        mapping=mapping,
        quiet=quiet,
    )
    notes = None if config.overwrite else _saved_notes(output_folder, quiet=quiet)
    if notes is not None and _current(
        notes,
        expected=_notes_fingerprint(
            inputs if saved is None else saved.inputs, answer=saved
        ),
        output_folder=output_folder,
        source=source,
        verify=config.verify_schema,
    ):
        if not quiet:
            logger.info("Domain schema: {name} reused", name=SCHEMA_NOTES_FILE_NAME)
        return SchemaPlan(
            document=document,
            inputs=inputs,
            notes=notes,
            pack=pack,
            saved=None,
            source=source,
            verify=config.verify_schema,
        )

    # A new path can require fresh notes for an unchanged schema. Keep the
    # previous key order so the projection prompt still matches its answer.
    if notes is not None and source.sha256 == canonical_sha256(notes.domain_schema):
        source = replace(source, schema=notes.domain_schema)
    plan = SchemaPlan(
        document=document,
        inputs=inputs,
        notes=None,
        pack=pack,
        saved=saved,
        source=source,
        verify=config.verify_schema,
    )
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
