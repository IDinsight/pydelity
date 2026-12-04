"""The domain schema: a JSON Schema for the PDF's content, and where each section goes.

The model proposes the schema from the PDF and the evidence pack, and says for each
section of ``document.json``'s outline which schema node its content fills, or why it
is left out. The proposal's fingerprint covers the evidence pack, the PDF, the domain
schema's model, settings and instructions, and the prompt version. So new translations
or plain versions reuse it, while anything that changes the pack asks again.

The proposal is saved in ``schema/`` as soon as it is accepted. The outputs are then
written from it: ``schema_proposed.json``, the schema alone, and
``schema_notes.json``, which holds the schema, each section's heading path and place,
the checks on the answer and the step's review issues. When the notes have a matching
fingerprint, ``overwrite`` is not set, and ``schema_proposed.json`` holds the notes'
schema, both files are used as they are. Otherwise a saved proposal with a matching
fingerprint is written out again with no request. A ``schema_notes.json`` that cannot
be read is warned about and written again. With ``overwrite`` set, ``schema/`` is
emptied before the request.
"""

# Standard Library
import json

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

# Third Party Library
from loguru import logger

# Package Library
from pydelity.assembling.llm import StepModel
from pydelity.assembling.schemas import AnswerRecord, DocumentFile
from pydelity.config.schemas import Config
from pydelity.proposing.llm import ask_proposer
from pydelity.proposing.prompts import (
    PROMPT_VERSION,
    EvidencePack,
    evidence_pack,
    heading_paths,
)
from pydelity.proposing.schemas import (
    ProposalAnswerFile,
    ProposalInputs,
    SchemaNotesFile,
    SchemaSettings,
    SectionNote,
)
from pydelity.proposing.validators import (
    canonical_sha256,
    check_results,
    read_schema_file,
    run_proposal_checks,
)
from pydelity.providers.profiles import PdfTransport
from pydelity.review import CheckFailure, ReviewIssue, SchemaCheckName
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
from pydelity.utils.coroutines import warn
from pydelity.utils.files import load_model, write_model_atomic, write_text_atomic
from pydelity.utils.fingerprints import fingerprint
from pydelity.utils.pdf import PdfInfo

# A proposal's kind, the start of its answer file's name.
_PROPOSAL_KIND = "proposal"

# The domain schema's folder in the output folder, which holds its answer files.
SCHEMA_FOLDER_NAME = "schema"

# The notes' file name in the output folder.
SCHEMA_NOTES_FILE_NAME = "schema_notes.json"

# The proposed schema's file name in the output folder.
SCHEMA_PROPOSED_FILE_NAME = "schema_proposed.json"


def _answer_fingerprint(inputs: ProposalInputs) -> str:
    """Return the fingerprint of what a proposal's answer file depends on.

    Parameters
    ----------
    inputs
        The proposal's inputs.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the inputs and the answer file's schema
        version.
    """

    return fingerprint(
        inputs.model_dump(mode="json")
        | {"schema_version": SCHEMA_ANSWER_SCHEMA_VERSION}
    )


def _current(notes: SchemaNotesFile, *, fingerprint: str, output_folder: Path) -> bool:
    """Tell whether the notes and ``schema_proposed.json`` can be used as they are.

    Parameters
    ----------
    notes
        The notes, as ``schema_notes.json`` holds them.
    fingerprint
        The notes' fingerprint for this run's inputs.
    output_folder
        The output folder.

    Returns
    -------
    bool
        Whether the notes were written for these inputs from a proposal, and
        ``schema_proposed.json`` reads cleanly and holds the notes' schema.
    """

    if notes.fingerprint != fingerprint or notes.schema_source != "proposed":
        return False
    schema, _ = read_schema_file(output_folder / SCHEMA_PROPOSED_FILE_NAME)
    return schema is not None and canonical_sha256(schema) == canonical_sha256(
        notes.domain_schema
    )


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
            message=failure.message,
            page_index=None,
            step="schema",
        )
        for name, found in failures.items()
        for failure in found
    ]


def _notes_fingerprint(inputs: ProposalInputs) -> str:
    """Return the fingerprint of what ``schema_notes.json`` depends on.

    Parameters
    ----------
    inputs
        The proposal's inputs.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the inputs and the notes' schema version.
    """

    return fingerprint(
        inputs.model_dump(mode="json") | {"schema_version": SCHEMA_NOTES_SCHEMA_VERSION}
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


def _write_outputs(
    answer_file: ProposalAnswerFile, *, plan: "SchemaPlan", output_folder: Path
) -> SchemaNotesFile:
    """Write ``schema_proposed.json``, then ``schema_notes.json``, from a proposal.

    Parameters
    ----------
    answer_file
        The proposal's answer file, saved in ``schema/``.
    plan
        The step's plan.
    output_folder
        The output folder.

    Returns
    -------
    SchemaNotesFile
        The notes, as written.
    """

    kept = answer_file.kept
    # The schema is written as the answer gave it: its keys in the answer's order,
    # non-ASCII text kept, and every annotation kept.
    text = json.dumps(kept.domain_schema, allow_nan=False, ensure_ascii=False, indent=2)
    write_text_atomic(path=output_folder / SCHEMA_PROPOSED_FILE_NAME, text=text + "\n")
    logger.info("Domain schema: wrote {name}", name=SCHEMA_PROPOSED_FILE_NAME)

    # The checks are run again on the answer kept, which is the one written.
    failures = run_proposal_checks(
        kept, outline=plan.document.outline, printed=plan.pack.printed
    )
    checks = check_results(failures, attempts=answer_file.attempts)
    name = answer_file_name(fingerprint=answer_file.fingerprint, kind=_PROPOSAL_KIND)
    paths = heading_paths(plan.document)
    notes = SchemaNotesFile(
        answer=AnswerRecord(
            checks=[*checks],
            file=f"{SCHEMA_FOLDER_NAME}/{name}",
            kind=_PROPOSAL_KIND,
            page_index=None,
            target=None,
            verification=None,
        ),
        checks=checks,
        domain_schema=kept.domain_schema,
        fingerprint=_notes_fingerprint(plan.inputs),
        inputs=plan.inputs,
        issues=_issues(failures),
        pydelity_version=version("pydelity"),
        schema_file=SCHEMA_PROPOSED_FILE_NAME,
        schema_source="proposed",
        schema_version=SCHEMA_NOTES_SCHEMA_VERSION,
        sections=[
            SectionNote(
                heading_path=paths.get(section.unit, []),
                path=section.path,
                reason=section.reason,
                unit=section.unit,
            )
            for section in kept.sections
        ],
        verified=answer_file.verification is not None,
    )
    write_model_atomic(model=notes, path=output_folder / SCHEMA_NOTES_FILE_NAME)
    logger.info("Domain schema: wrote {name}", name=SCHEMA_NOTES_FILE_NAME)
    return notes


@dataclass(frozen=True)
class SchemaPlan:
    """What the domain schema reuses, and whether it asks, before it asks.

    Attributes
    ----------
    document
        The document, as ``document.json`` holds it.
    fingerprint
        The ``sha256:`` fingerprint of the proposal's answer file for ``inputs``.
    inputs
        What the proposal depends on.
    notes
        The notes, when they and ``schema_proposed.json`` are current and are used
        as they are, else ``None``.
    pack
        The document's evidence pack.
    saved
        The saved proposal for ``inputs``, or ``None`` when the model is to be asked
        or the notes are used as they are.
    """

    document: DocumentFile
    fingerprint: str
    inputs: ProposalInputs
    notes: SchemaNotesFile | None
    pack: EvidencePack
    saved: ProposalAnswerFile | None

    @property
    def asks_model(self) -> bool:
        """Whether a request is planned."""

        return self.notes is None and self.saved is None

    @property
    def reused(self) -> bool:
        """Whether the notes and ``schema_proposed.json`` are used as they are."""

        return self.notes is not None


@dataclass(frozen=True)
class SchemaResult:
    """The notes the domain schema wrote or reused, and whether it asked the model.

    Attributes
    ----------
    asked
        Whether the model was asked for a proposal.
    notes
        The notes.
    """

    asked: bool
    notes: SchemaNotesFile


async def make_schema(
    plan: SchemaPlan,
    *,
    config: Config,
    model: StepModel | None,
    on_attached: Callable[[PdfTransport], None],
    pdf: PdfInfo,
) -> SchemaResult:
    """Ask for the proposal when none is saved, then write the step's outputs.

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
        If the model refuses, runs out of output tokens, or never gives a usable
        answer.
    """

    if plan.notes is not None:
        return SchemaResult(asked=False, notes=plan.notes)

    output_folder = config.output_folder
    folder = output_folder / SCHEMA_FOLDER_NAME
    if config.overwrite:
        for removed in clear_answers(folder):
            logger.debug("Removed {path}, for overwrite", path=removed)
    answer_file = plan.saved
    if answer_file is None:
        if model is None:
            raise RuntimeError("the domain schema's proposal needs a model")
        result = await ask_proposer(
            plan.pack,
            config=config,
            model=model,
            on_attached=on_attached,
            outline=plan.document.outline,
            pdf=pdf,
        )
        answer_file = ProposalAnswerFile(
            answer=result.answer,
            answered_at=datetime.now(UTC),
            attempts=result.attempts,
            checks=check_results(result.failures, attempts=result.attempts),
            fingerprint=plan.fingerprint,
            inputs=plan.inputs,
            kind=_PROPOSAL_KIND,
            pydelity_version=version("pydelity"),
            schema_version=SCHEMA_ANSWER_SCHEMA_VERSION,
            verification=None,
        )
        name = save_answer(answer_file, folder=folder, kind=_PROPOSAL_KIND)
        logger.info("Domain schema: wrote {name}", name=name)
    notes = _write_outputs(answer_file, output_folder=output_folder, plan=plan)
    return SchemaResult(asked=plan.saved is None, notes=notes)


def plan_schema(
    document: DocumentFile, *, config: Config, quiet: bool = False
) -> SchemaPlan:
    """Plan the domain schema: reuse its outputs, or find the proposal to write them.

    The notes and ``schema_proposed.json`` are used as they are when the notes'
    fingerprint matches, ``overwrite`` is not set, and ``schema_proposed.json`` holds
    the notes' schema. Otherwise the saved proposals are loaded, unless ``overwrite``
    is set, and the one for these inputs is used when it is there.

    Parameters
    ----------
    document
        The document, as ``document.json`` holds it.
    config
        The run's settings.
    quiet
        Whether to leave out the warnings and log lines and remove no file, for the
        cost estimate.

    Returns
    -------
    SchemaPlan
        The plan.
    """

    output_folder = config.output_folder
    pack = evidence_pack(document)
    inputs = ProposalInputs(
        evidence_sha256=pack.sha256,
        instructions=config.advanced.schema.instructions,
        model=config.schema_model.setting,
        pdf_sha256=document.pdf_sha256,
        prompt_version=PROMPT_VERSION,
        settings=_settings(config),
    )
    answer_fingerprint = _answer_fingerprint(inputs)
    notes = None if config.overwrite else _saved_notes(output_folder, quiet=quiet)
    if notes is not None and _current(
        notes, fingerprint=_notes_fingerprint(inputs), output_folder=output_folder
    ):
        if not quiet:
            logger.info(
                "Domain schema: {notes} and {proposed} reused",
                notes=SCHEMA_NOTES_FILE_NAME,
                proposed=SCHEMA_PROPOSED_FILE_NAME,
            )
        return SchemaPlan(
            document=document,
            fingerprint=answer_fingerprint,
            inputs=inputs,
            notes=notes,
            pack=pack,
            saved=None,
        )

    answers = (
        {}
        if config.overwrite
        else load_answers(
            output_folder / SCHEMA_FOLDER_NAME,
            kind=_PROPOSAL_KIND,
            model_type=ProposalAnswerFile,
            quiet=quiet,
            schema_version=SCHEMA_ANSWER_SCHEMA_VERSION,
        )
    )
    saved = answers.get(answer_fingerprint)
    if not quiet:
        if saved is None:
            logger.info(
                "Domain schema: no saved proposal for these inputs; asking the model"
            )
        else:
            logger.info("Domain schema: the saved proposal reused")
    return SchemaPlan(
        document=document,
        fingerprint=answer_fingerprint,
        inputs=inputs,
        notes=None,
        pack=pack,
        saved=saved,
    )
