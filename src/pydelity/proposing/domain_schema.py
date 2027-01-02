"""The domain schema: a JSON Schema for the PDF's content, and where the content goes.

Choose the schema once before the first request.

- A supplied ``schema`` selects the user's file (``user``), including a link to
  the local ``schema_proposed.json``.
- Otherwise, ``overwrite`` or a missing ``schema_proposed.json`` calls for a
  proposal (``proposed``).
- If the file matches a proven generation, request or reuse a proposal for the
  current PDF (``proposed``). Ignore spacing and key order. Once a verifier's
  correction is published, restoring the original schema by hand counts as an edit.
- A change to a proposal bound to this PDF and permission is the user's edit
  (``edited``). An unbound file requires an explicit choice before planning.

A ``user`` or ``edited`` schema must read cleanly and pass the ``keywords``, ``keys``
and ``verbatim`` checks, or the run stops with `ConfigError` before any request.
A supplied file stays intact. Planning and publication use the selected value.
A new call checks the file again, including edits made after a pause.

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
match. When ``overwrite`` reaches the schema step, clear saved answers and
remove an intact generated proposal unless it was supplied as input. An edit
stays in place until a new proposal replaces it.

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
from functools import cached_property
from importlib.metadata import version
from pathlib import Path
from typing import Literal

# Third Party Library
from loguru import logger
from pydantic import JsonValue

# Package Library
from pydelity.assembling.assembly import DOCUMENT_FILE_NAME
from pydelity.assembling.chains import Ancestry
from pydelity.assembling.llm import StepModel, answer_basis, answer_name
from pydelity.assembling.replay import PlannedDocumentAnswer
from pydelity.assembling.schemas import (
    AnswerRecord,
    DocumentFile,
    verifier_outcome,
)
from pydelity.config.schemas import Config
from pydelity.costs.budget import estimate_schema
from pydelity.costs.schemas import StepEstimate
from pydelity.errors import ConfigError, OutputError, for_display
from pydelity.pipeline.current import Basis, OutputFolder
from pydelity.proposing.llm import (
    MAPPER,
    PROPOSER,
    VERIFIER,
    MappingRequest,
    ProposalRequest,
    SchemaRequest,
    ask_mapper,
    ask_proposer,
)
from pydelity.proposing.prompts import (
    PROMPT_VERSION,
    EvidencePack,
    evidence_pack,
    heading_paths,
)
from pydelity.proposing.schemas import (
    BeforeFirstHeadingAnswer,
    MappingAnswerFile,
    MappingInputs,
    PartAnswer,
    PartNote,
    ProposalAnswerFile,
    ProposalInputs,
    SchemaNotesFile,
    SchemaSettings,
    SectionAnswer,
    SectionNote,
)
from pydelity.proposing.validators import (
    SchemaFile,
    canonical_sha256,
    check_results,
    schema_object,
    schema_problems,
    section_exclusions,
)
from pydelity.providers.profiles import PdfTransport
from pydelity.review import (
    CheckFailure,
    ReviewIssue,
    SchemaCheckName,
    pages_as_text_issue,
)
from pydelity.schema_versions import (
    SCHEMA_NOTES_SCHEMA_VERSION,
)
from pydelity.utils.answers import Submission, prove_requests
from pydelity.utils.coroutines import warn
from pydelity.utils.files import checked_bytes, path_status
from pydelity.utils.fingerprints import fingerprint, prompt_hash
from pydelity.utils.pdf import PdfInfo
from pydelity.utils.text import page_span

type _AnswerFile = MappingAnswerFile | ProposalAnswerFile

# The domain schema's folder in the output folder, which holds its answer files.
SCHEMA_FOLDER_NAME = "schema"

# The notes' file name in the output folder.
SCHEMA_NOTES_FILE_NAME = "schema_notes.json"

# The proposed schema's file name in the output folder.
SCHEMA_PROPOSED_FILE_NAME = "schema_proposed.json"


def _basis(notes: SchemaNotesFile, *, folder: OutputFolder, local: bool) -> Basis:
    """Describe what the notes were made from.

    ``local`` tells whether their schema is ``schema_proposed.json``. The user can
    edit that file, so the notes depend on its content, whatever its spacing.
    """

    links = {DOCUMENT_FILE_NAME: folder.digest(DOCUMENT_FILE_NAME) or ""}
    if notes.answer is not None:
        links[notes.answer.file] = folder.digest(notes.answer.file) or ""
    if local:
        links[SCHEMA_PROPOSED_FILE_NAME] = canonical_sha256(notes.domain_schema)
    return Basis(key=notes.fingerprint, links=links)


def _check_schema_path(path: Path) -> None:
    """Refuse aliases whose recovery permission cannot be established."""

    stat = path_status(path)
    if stat is not None and stat.st_nlink != 1:
        raise for_display(
            ConfigError(
                "The schema has multiple hard links and could belong to another "
                "recovery setting. Select an independent schema file."
            )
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
        One ``section_left_out`` issue per deliberate exclusion, in answer order.
        The section checks report missing reasons and duplicate entries.
    """

    left_out = section_exclusions(sections)
    if not left_out:
        return []

    pages = _section_pages(document)
    issues = []
    for unit, reason in left_out.items():
        if unit not in paths:
            continue
        heading_path = paths[unit]
        found = pages.get(unit, [])
        heading = " > ".join(heading_path) or unit
        issues.append(
            ReviewIssue(
                check="section_left_out",
                details={
                    "heading_path": heading_path,
                    "pages": found,
                    "reason": reason,
                    "unit": unit,
                },
                item_id=None,
                left_because=None,
                message=f"section_left_out: the schema leaves out the section "
                f"{heading!r} {page_span(found)}, with reason {reason!r}",
                page_index=found[0] if found else None,
                step="schema",
            )
        )
    return issues


def _notes(plan: "SchemaPlan") -> SchemaNotesFile:
    """Build the notes from the answer used.

    Parameters
    ----------
    plan
        The step's plan, with its proposal or mapping saved in ``schema/``, or with
        none when a document with no outline sections and no units needed no mapping.

    Returns
    -------
    SchemaNotesFile
        The notes for the plan's answer.

    Raises
    ------
    RuntimeError
        If a mapping's plan has no schema.
    """

    answer_file, document = plan.saved, plan.document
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
        record = AnswerRecord(
            checks=[*checks],
            file=answer_name(answer_file, step=SCHEMA_FOLDER_NAME),
            kind=answer_file.kind,
            page_index=None,
            target=None,
            verification=verifier_outcome(answer_file.verification),
        )
    # The check failures come first, then the verifier's problems no correction
    # fixed, then the answer and review that saw the document as text, then the
    # sections left out.
    issues = _issues(failures)
    inputs = plan.answer.request.inputs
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


def _overwrite_warning(config: Config) -> str:
    """Explain how to protect edits and avoid paying for an incomplete refresh."""

    warning = (
        "Copy schema_proposed.json outside the output folder before using overwrite. "
        "With overwrite on and no schema supplied, pydelity replaces any edits when "
        "it writes the new proposal, even if a later step fails."
    )
    if config.pages is not None:
        warning += (
            " A new proposal with overwrite requires all pages. A partial refresh "
            "can cost money without replacing the file. Omit --pages (-p) and remove "
            "pages from your config file, or pass pages=None in Python."
        )
    return warning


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
        agents.append(PROPOSER if answer_file.kind == ProposalRequest.kind else MAPPER)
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
    index = Ancestry(document.containers)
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


def _plan(
    request: SchemaRequest,
    *,
    folder: OutputFolder | None,
    quiet: bool,
    source: "SchemaSource",
    verify: bool,
) -> "SchemaPlan":
    """Select the saved answer to a request. Without a folder none is reused."""

    sources = (
        _submissions(request, folder=folder, quiet=quiet)
        if request.needed and folder is not None
        else {}
    )
    answer = PlannedDocumentAnswer(request=request, sources=sources).stored(
        verify=verify
    )
    return SchemaPlan(answer=answer, notes=None, source=source, verify=verify)


def _prepare_overwrite(folder: OutputFolder, *, source: "SchemaSource") -> None:
    """Clear generated work once overwrite reaches the schema step.

    An edited proposal stays, and so does one that the user supplied as the schema.
    """

    removed = []
    if not (source.kind == "user" and source.local) and not folder.damaged(
        SCHEMA_PROPOSED_FILE_NAME
    ):
        removed = folder.remove([SCHEMA_PROPOSED_FILE_NAME])
    for name in [*removed, *folder.clear_answers(SCHEMA_FOLDER_NAME)]:
        logger.debug("Removed {path}, for overwrite", path=folder.folder / name)


def _read_schema(path: Path) -> SchemaFile:
    """Read and check a schema file, keeping each problem with it."""

    try:
        data = checked_bytes(path)
    except (OSError, OutputError) as error:
        return SchemaFile(problems=[f"the file cannot be read: {error}"])
    return schema_object(data)


def _recorded_source(
    notes: SchemaNotesFile, *, folder: OutputFolder, local: bool
) -> "SchemaSource | None":
    """Return the schema that saved notes used, if it is still the same one.

    Never follow the path that the notes give for the user's own file.
    """

    path = folder.folder / SCHEMA_PROPOSED_FILE_NAME
    digest = canonical_sha256(notes.domain_schema)
    if local:
        found = _read_schema(path)
        record = folder.record(SCHEMA_PROPOSED_FILE_NAME)
        if found.sha256 != digest:
            return None
        if notes.schema_source == "user":
            if found.problems:
                return None
        elif (
            record is None
            or record.pdf_sha256 != folder.pdf_sha256
            or (record.proposal_sha256 == digest) != (notes.schema_source == "proposed")
            or (notes.schema_source == "edited" and found.problems)
        ):
            return None
    elif notes.schema_source != "user":
        return None
    proposed = notes.schema_source == "proposed"
    return SchemaSource(
        file=Path(notes.schema_file) if notes.schema_source == "user" else path,
        kind=notes.schema_source,
        local=local,
        schema=None if proposed else notes.domain_schema,
        sha256=None if proposed else digest,
    )


def _request(
    document: DocumentFile,
    *,
    inputs: ProposalInputs,
    pack: EvidencePack,
    recover_obscured: bool,
    schema: Mapping[str, JsonValue] | None,
) -> SchemaRequest:
    """Ask for a mapping to the given schema, or for a proposal without one."""

    if schema is None:
        return ProposalRequest(
            document=document,
            inputs=inputs,
            pack=pack,
            recover_obscured=recover_obscured,
        )
    return MappingRequest(
        document=document,
        inputs=inputs,
        pack=pack,
        recover_obscured=recover_obscured,
        schema=schema,
    )


def _same_notes(notes: SchemaNotesFile, *, plan: "SchemaPlan") -> bool:
    """Compare the whole selected result except the package stamp."""

    if plan.asks_model or not (plan.saved is None or plan.answer.kept is not None):
        return False
    return notes == plan._rebuilt.model_copy(
        update={"pydelity_version": notes.pydelity_version}
    )


def _saved_notes(folder: OutputFolder, *, quiet: bool) -> SchemaNotesFile | None:
    """Return an intact ``schema_notes.json``, warning when it is damaged.

    Parameters
    ----------
    folder
        The output folder.
    quiet
        Whether to leave out the warning, for the cost estimate.

    Returns
    -------
    SchemaNotesFile | None
        The notes, or ``None`` when the file is absent or damaged.
    """

    saved = folder.saved(SCHEMA_NOTES_FILE_NAME, model_type=SchemaNotesFile)
    if saved is not None:
        return saved.model
    damage = folder.problem(SCHEMA_NOTES_FILE_NAME, model_type=SchemaNotesFile)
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


def _submissions(
    request: SchemaRequest, *, folder: OutputFolder, quiet: bool
) -> dict[str, Submission[_AnswerFile]]:
    """Open the saved schema answers with their producer and review records."""

    sources = {}
    for name in folder.answers(folder=SCHEMA_FOLDER_NAME, kind=request.kind):
        found = prove_requests(folder.saved(name, model_type=request.file_type))
        if found is None:
            if not quiet and folder.damaged(name):
                warn(
                    f"Cannot validate {Path(name).name}. Asking for its answer again.",
                    code="damaged_output",
                    details={"file": name},
                )
        elif found.file.inputs.prompt_version == PROMPT_VERSION:
            sources[found.file.fingerprint] = found
    return sources


def _unusable(
    path: Path, *, advice: str | None = None, problems: list[str]
) -> ConfigError:
    """Make the error for a schema the user gave or edited that cannot be used.

    Parameters
    ----------
    path
        The schema file.
    advice
        What to do with a rejected edit. Omit for a supplied schema.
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
    if advice is not None:
        lines.append(advice)
        summary += f"\n{advice}"
    return for_display(ConfigError("\n".join(lines)), summary)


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


def _write_proposed(schema: dict[str, JsonValue], *, folder: OutputFolder) -> None:
    """Write a proposal's schema to ``schema_proposed.json``.

    Parameters
    ----------
    schema
        The proposal's kept schema.
    folder
        The output folder.
    """

    text = json.dumps(schema, allow_nan=False, ensure_ascii=False, indent=2)
    digest = canonical_sha256(schema)
    folder.save(
        SCHEMA_PROPOSED_FILE_NAME,
        Basis(key=digest, proposal_sha256=digest),
        data=(text + "\n").encode(),
    )
    logger.info("Domain schema: wrote {name}", name=SCHEMA_PROPOSED_FILE_NAME)


@dataclass(frozen=True)
class SchemaPlan:
    """What the domain schema reuses, and whether it asks, before it asks.

    Attributes
    ----------
    answer
        The proposal's request, or the mapping's for a ``user`` or ``edited`` schema,
        with its saved answer when one can be reused.
    notes
        The notes, when they are current and are used as they are, else ``None``.
    source
        The schema the step uses.
    verify
        Whether the domain schema's verifier is on.
    """

    answer: PlannedDocumentAnswer[SchemaRequest, _AnswerFile]
    notes: SchemaNotesFile | None
    source: "SchemaSource"
    verify: bool

    @cached_property
    def _rebuilt(self) -> SchemaNotesFile:
        """Build the notes from the selected answer."""

        return _notes(self)

    @property
    def asks_answer(self) -> bool:
        """Whether a proposal or a mapping is to be asked for.

        A proposal always needs an answer. A mapping needs none when it has no entry
        to give: the outline has no sections and the reading flow has no units.
        """

        return self.saved is None and self.answer.request.needed

    @property
    def asks_model(self) -> bool:
        """Whether a request is planned: for an answer, or for the verifier's review.

        While the verifier is on, a new answer and a saved one no verifier reviewed
        are reviewed.
        """

        return self.answer.request.needed and self.answer.pending(verify=self.verify)

    @property
    def document(self) -> DocumentFile:
        """The document, as ``document.json`` holds it."""

        return self.answer.request.document

    def estimate(self, config: Config) -> StepEstimate:
        """Estimate the request the step expects to make, or the review it is due.

        Parameters
        ----------
        config
            The run's settings.

        Returns
        -------
        StepEstimate
            The step's estimate: a proposal or mapping with no saved answer, its
            review while the verifier is on, or nothing.
        """

        return estimate_schema(
            config=config,
            kind="proposal" if self.source.kind == "proposed" else "mapping",
            size=self.answer.size(answered=not self.asks_answer)
            if self.asks_model
            else None,
        )

    @property
    def estimate_notes(self) -> SchemaNotesFile | None:
        """Use the kept mapping for planning while a review is pending."""

        if self.notes is not None or self.asks_answer:
            return self.notes
        return self._rebuilt

    @property
    def reused(self) -> bool:
        """Whether the notes, and for a proposal its file, are used as they are."""

        return self.notes is not None

    @property
    def saved(self) -> _AnswerFile | None:
        """The saved answer, or ``None`` when it is to be asked for or not needed."""

        return self.answer.saved

    def show_answer(self, folder: OutputFolder) -> None:
        """Show the saved answer, saving it first when its review changed.

        Parameters
        ----------
        folder
            The output folder.
        """

        kept = self.answer.kept
        if kept is not None:
            name = answer_name(kept, step=SCHEMA_FOLDER_NAME)
            folder.select({name: answer_basis(kept)})
        elif self.saved is not None:
            self.answer.save(folder)
            logger.info("Domain schema: wrote {name}", name=self.answer.name)

    def show_notes(self, folder: OutputFolder) -> None:
        """Show the notes with their answer, or hide them until they are made again.

        Parameters
        ----------
        folder
            The output folder.
        """

        if self.notes is None:
            folder.withdraw([SCHEMA_NOTES_FILE_NAME])
            return
        self.show_answer(folder)
        basis = _basis(self.notes, folder=folder, local=self.source.local)
        folder.select({SCHEMA_NOTES_FILE_NAME: basis})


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
    local
        Whether ``file`` is ``schema_proposed.json`` in the output folder, which
        ``schema`` can name too.
    schema
        The schema read from ``file``, or ``None`` for ``proposed``.
    sha256
        The schema's canonical hash, or ``None`` for ``proposed``.
    written
        The canonical hash of the proposal that ``file`` already holds, or ``None``
        when there is none to keep.
    """

    file: Path
    kind: Literal["proposed", "edited", "user"]
    local: bool
    schema: dict[str, JsonValue] | None
    sha256: str | None
    written: str | None = None

    @property
    def schema_file(self) -> str:
        """The schema's file as the notes name it.

        The user's file's absolute path for ``user``, else ``schema_proposed.json``.
        """

        return str(self.file) if self.kind == "user" else SCHEMA_PROPOSED_FILE_NAME


def current_notes(
    document: DocumentFile, *, folder: OutputFolder
) -> SchemaNotesFile | None:
    """Return the saved notes if they still follow from the document and schema.

    Parameters
    ----------
    document
        The folder's document.
    folder
        The output folder.

    Returns
    -------
    SchemaNotesFile | None
        The notes, or ``None`` when they are missing or no longer current.
    """

    saved = folder.saved(SCHEMA_NOTES_FILE_NAME, model_type=SchemaNotesFile)
    if saved is None:
        return None
    notes = saved.model
    source = _recorded_source(
        notes,
        folder=folder,
        local=SCHEMA_PROPOSED_FILE_NAME in saved.record.dependencies,
    )
    if source is None or not folder.holds(
        SCHEMA_NOTES_FILE_NAME, _basis(notes, folder=folder, local=source.local)
    ):
        return None
    pack = evidence_pack(document)
    inputs = notes.inputs.model_copy(update={"pdf_sha256": document.pdf_sha256})
    mapping = notes.schema_source != "proposed"
    if (
        inputs.evidence_sha256 != pack.sha256
        or inputs.styles != pack.styles
        or inputs.prompt_version != PROMPT_VERSION
        or mapping != isinstance(inputs, MappingInputs)
    ):
        return None
    if isinstance(inputs, MappingInputs) and (
        inputs.schema_sha256 != source.sha256 or schema_problems(notes.domain_schema)
    ):
        return None
    plan = _plan(
        _request(
            document,
            inputs=inputs,
            pack=pack,
            recover_obscured=folder.recover_obscured,
            schema=source.schema,
        ),
        folder=folder,
        quiet=True,
        source=source,
        verify=notes.verified,
    )
    return notes if _same_notes(notes, plan=plan) else None


async def make_schema(  # noqa: PLR0913 - the plan and live request resources
    plan: SchemaPlan,
    *,
    config: Config,
    folder: OutputFolder,
    model: StepModel | None,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> SchemaResult:
    """Request any missing answer or review and publish the checked result.

    Overwrite clears saved answers and any intact generated proposal that
    was not supplied as input. Review uses the original submission and its
    current findings. Write the proposed schema when needed, then the notes
    to ``schema_notes.json``. A mapping writes only the notes.

    Parameters
    ----------
    plan
        The step's plan.
    config
        The run's settings.
    folder
        The output folder.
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

    if plan.notes is not None:
        return SchemaResult(asked=False, notes=plan.notes)

    if config.overwrite:
        _prepare_overwrite(folder, source=plan.source)
    asked = plan.asks_model
    if asked:
        if model is None:
            raise RuntimeError("the domain schema's request needs a model")
        answer = await plan.answer.write(
            ask=ask_proposer if plan.source.kind == "proposed" else ask_mapper,
            config=config,
            model=model,
            on_attached=on_attached,
            pdf=pdf,
            verify=plan.verify,
        )
        plan = replace(plan, answer=answer)
        logger.info("Domain schema: wrote {name}", name=answer.name)
    else:
        plan.show_answer(folder)
    # Use the kept answer for both the editable file and the destinations.
    # The earlier estimate may have used the original before its review.
    notes = plan._rebuilt
    if notes.schema_source == "proposed" and (
        config.overwrite
        or SCHEMA_PROPOSED_FILE_NAME not in folder.outputs
        or plan.source.written != canonical_sha256(notes.domain_schema)
    ):
        _write_proposed(notes.domain_schema, folder=folder)
    folder.save(
        SCHEMA_NOTES_FILE_NAME,
        _basis(notes, folder=folder, local=plan.source.local),
        data=notes,
    )
    logger.info("Domain schema: wrote {name}", name=SCHEMA_NOTES_FILE_NAME)
    return SchemaResult(asked=asked, notes=notes)


def plan_schema(
    document: DocumentFile,
    *,
    config: Config,
    folder: OutputFolder,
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
    folder
        The output folder.
    quiet
        Whether to leave out the warnings and log lines, for the cost estimate.
    source
        The schema the step uses, from `resolve_schema_source`.

    Returns
    -------
    SchemaPlan
        The plan.
    """

    pack = evidence_pack(document)
    inputs = _inputs(
        config=config, pack=pack, pdf_sha256=document.pdf_sha256, source=source
    )
    notes = None if config.overwrite else _saved_notes(folder, quiet=quiet)
    if notes is not None and source.sha256 == canonical_sha256(notes.domain_schema):
        source = replace(source, schema=notes.domain_schema)
    plan = _plan(
        _request(
            document,
            inputs=inputs,
            pack=pack,
            recover_obscured=folder.recover_obscured,
            schema=source.schema,
        ),
        folder=None if config.overwrite else folder,
        quiet=quiet,
        source=source,
        verify=config.verify_schema,
    )
    record = folder.record(SCHEMA_NOTES_FILE_NAME)
    if (
        notes is not None
        and record is not None
        and source.local == (SCHEMA_PROPOSED_FILE_NAME in record.dependencies)
        and (
            source.kind != "proposed"
            or source.written == canonical_sha256(notes.domain_schema)
        )
        and _same_notes(notes, plan=plan)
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


def resolve_schema_source(config: Config, *, folder: OutputFolder) -> SchemaSource:
    """Settle which schema the domain schema uses, before any request.

    An explicit ``schema`` gives ``user``. Otherwise ``overwrite`` or a missing
    ``schema_proposed.json`` gives ``proposed``. A file matching a known proposal
    in this folder also gives ``proposed``, even after a PDF change. Only a
    change to this PDF's own proposal gives ``edited``. Check user schemas
    and edits without writing files.

    Parameters
    ----------
    config
        The run's settings.
    folder
        The output folder.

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

    path = folder.folder / SCHEMA_PROPOSED_FILE_NAME
    supplied = folder.supplied
    if supplied is not None:
        _check_schema_path(supplied.resolved)
        selected = _read_schema(supplied.resolved)
        if selected.schema is None or selected.problems:
            raise _unusable(path=supplied.path, problems=selected.problems)
        logger.info("Domain schema: using your schema in {path}", path=supplied.path)
        return SchemaSource(
            file=supplied.path,
            kind="user",
            local=supplied.resolved == path,
            schema=selected.schema,
            sha256=selected.sha256,
        )

    proposed = SchemaSource(
        file=path, kind="proposed", local=True, schema=None, sha256=None
    )
    if config.overwrite or not path.exists():
        return proposed
    _check_schema_path(path)
    # A kept proposal can have check failures. Classify it before accepting edits.
    selected = _read_schema(path)
    record = folder.record(SCHEMA_PROPOSED_FILE_NAME)
    if record is not None and record.proposal_sha256 == selected.sha256:
        return replace(proposed, written=selected.sha256)
    if record is None or record.pdf_sha256 != folder.pdf_sha256:
        raise for_display(
            ConfigError(
                "Cannot confirm that schema_proposed.json belongs to this PDF and "
                "recovery setting. Select a schema explicitly or choose a separate "
                f"output folder. {_overwrite_warning(config)} "
                "To request a new proposal here, use --overwrite --no-pause."
            )
        )
    if selected.schema is None or selected.problems:
        advice = (
            f"This run left your edit unchanged. {_overwrite_warning(config)} "
            "To go on, fix the file, delete it to drop your edit, or rerun with "
            "overwrite and the pause off (--overwrite --no-pause), which redoes "
            "every step."
        )
        raise _unusable(advice=advice, path=path, problems=selected.problems)
    logger.info(
        "Domain schema: {name} was edited, so it is used as your schema",
        name=SCHEMA_PROPOSED_FILE_NAME,
    )
    return SchemaSource(
        file=path,
        kind="edited",
        local=True,
        schema=selected.schema,
        sha256=selected.sha256,
    )


def schema_changed(folder: OutputFolder) -> bool:
    """Tell whether ``schema_proposed.json`` no longer holds the notes' schema.

    Parameters
    ----------
    folder
        The output folder.

    Returns
    -------
    bool
        Whether the shown notes came from an earlier version of that file. A schema
        from another file leaves them alone, and so does a file with other names.
    """

    path = folder.folder / SCHEMA_PROPOSED_FILE_NAME
    if folder.supplied is not None and folder.supplied.resolved != path:
        return False
    stat = path_status(path)
    saved = folder.saved(SCHEMA_NOTES_FILE_NAME, model_type=SchemaNotesFile)
    return (
        SCHEMA_NOTES_FILE_NAME in folder.outputs
        and (stat is None or stat.st_nlink == 1)
        and saved is not None
        and SCHEMA_PROPOSED_FILE_NAME in saved.record.dependencies
        and _recorded_source(saved.model, folder=folder, local=True) is None
    )
