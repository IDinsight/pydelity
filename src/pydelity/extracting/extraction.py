"""The page extraction step: reuse page files, or extract pages and write new ones.

Each selected page has its own page file, ``pages/<NNNN>.json``, whose fingerprint
covers only what that page's requests are made from. A valid page file whose
fingerprint matches is reused unless ``overwrite`` is set. A damaged one gives a
warning and the page is extracted again.

Pages to extract run several at a time, at most
``advanced.extraction.concurrent_pages`` at once. For each page, the extraction model
reads the page, shown between images of the pages before and after it for context,
up to ``advanced.extraction.neighbor_pages`` on each side. When page extraction's
verifier is on, the model reviews the reading with the same images and numbered
copies. Python assigns item IDs, maps boxes to points, turns style pieces into runs
and writes the figure crops and then the page file. A text whose
pieces do not join to it keeps no runs, and a color or fill that is not ``#rrggbb`` is
left out. When one page fails, the others are canceled and the
first error ends the step; page files already written stay valid.
"""

# Standard Library
import asyncio
import json

from collections.abc import Callable, Mapping, MutableMapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from functools import partial
from importlib.metadata import version

# Third Party Library
from loguru import logger
from pydantic import TypeAdapter

# Package Library
from pydelity.config.schemas import Config, is_language_tag, standard_language_tag
from pydelity.costs.budget import PageRequestSize
from pydelity.costs.schemas import Job, PageTarget
from pydelity.errors import OutputError, for_display
from pydelity.extracting import llm, rendering, validators
from pydelity.extracting.llm import (
    ModelPage,
    ModelVerdict,
    NeighborImage,
    PageInput,
    StepModel,
    ask_extractor,
    ask_verifier,
)
from pydelity.extracting.overlays import (
    LEGEND_CHARS,
    SHEET_LABEL,
    Overlays,
    mark_proposals,
)
from pydelity.extracting.prompts import (
    PROMPT_VERSION,
    SUPPLEMENT,
    VISIBLE_TARGET,
    extract_page,
    neighbor_label,
    review_chars,
    verify_page,
)
from pydelity.extracting.readings import grids_checked, resolve_readings
from pydelity.extracting.rendering import (
    PdfWorker,
    grid_box_to_points,
    page_visibility_sha256,
    render_sha256,
)
from pydelity.extracting.schemas import (
    AnswerField,
    AnswerItem,
    AnswerTable,
    Container,
    ContainerStatus,
    Entry,
    ExtractionCheckResult,
    ExtractionHintResult,
    ExtractionSettings,
    FieldContent,
    Figure,
    FigureCell,
    Item,
    Neighbor,
    PageAnswer,
    PageContext,
    PageFile,
    PageImageSize,
    PageInputs,
    PageOriginal,
    PageRepeatedLine,
    PageVerification,
    RepeatedLineUse,
    Supplement,
    Table,
    TableCell,
    TextOnlyPageAnswer,
    TextOnlyVerifierVerdict,
    VerifierProblem,
    VerifierVerdict,
    caption_page,
    field_values,
)
from pydelity.extracting.text_layer import PageText, guide_lines, read_page_text
from pydelity.extracting.validators import (
    Proposal,
    check_results,
    compare_with_hints,
    comparison_status,
    figure_cell_problem,
    hint_issues,
    hint_results,
    proposal_id,
    proposals,
    review_issues,
    unmatched_labels,
)
from pydelity.pipeline.current import Basis, OutputFolder
from pydelity.review import (
    CheckFailure,
    ExtractionCheckName,
    ExtractionHintName,
    ReviewIssue,
)
from pydelity.schema_versions import PAGE_SCHEMA_VERSION
from pydelity.styles import parse_fill, runs_from_pieces
from pydelity.surveying.schemas import Angle, Facts, ItemRole, PdfSurvey, TextFacts
from pydelity.surveying.survey import SURVEY_FILE_NAME
from pydelity.surveying.validators import covering_range
from pydelity.utils.answers import (
    issue_requests,
    matching_review,
    prove_requests,
    select_answer,
)
from pydelity.utils.check_retries import mark_kept
from pydelity.utils.coroutines import run_all, warn
from pydelity.utils.fingerprints import (
    CompletedRequest,
    ProducerRecord,
    PromptImage,
    PromptText,
    RequestInputs,
    ReviewRecord,
    fingerprint,
    prompt_hash,
)

# Instructions and a small profile before the survey is available. Count the
# answer or verdict format separately, along with each available neighbor.
_EXTRACTOR_ALLOWANCE_CHARS = 15_000
_MARKED_CHARS = LEGEND_CHARS + len(f"{SHEET_LABEL} 1 of 1.")
_NEIGHBOR_CHARS = 180
_VERIFIER_ALLOWANCE_CHARS = 17_500

# The folder in the output folder that holds the figure crops,
# ``figures/<item ID>.png``.
FIGURES_FOLDER_NAME = "figures"

# The folder in the output folder that holds the page files, ``pages/<NNNN>.json``.
PAGES_FOLDER_NAME = "pages"


@dataclass(frozen=True)
class _Crop:
    """The clip and rendering settings for one figure on the displayed page."""

    box: list[float]
    recipe: str


@dataclass(frozen=True)
class _KeptAnswer:
    """The answer a page file is built from, after the verifier's review if one ran.

    Attributes
    ----------
    answer
        The extraction model's answer, or the verifier's correction when it replaced
        it.
    attempts
        How many answers were checked from the model that gave it.
    failures
        Each check's failures on it, in the order the checks run.
    verification
        The verifier's review, for the page file; ``None`` when no verifier ran.
    """

    answer: PageAnswer
    attempts: int
    failures: Mapping[ExtractionCheckName, list[CheckFailure]]
    verification: PageVerification | None


@dataclass(frozen=True)
class _PageItems:
    """A page's items and containers with the IDs and boxes pydelity gives them.

    Attributes
    ----------
    containers
        The containers, in the answer's order.
    ids
        The ID of each item and container by the ref the answer gave it, for the
        review issues. Only unambiguous refs have entries.
    items
        The items, in reading order.
    """

    containers: list[Container]
    ids: dict[str, str]
    items: list[Item]


@dataclass(frozen=True)
class _PageRefs:
    """Unambiguous references in a page answer and their assigned IDs."""

    containers: Mapping[str, str]
    ids: Mapping[str, str]
    items: Mapping[str, AnswerItem]

    def figure_cell(self, item: AnswerItem) -> FigureCell | None:
        """Resolve a picture's cell only when the proposed link passes its check."""

        cell = None if item.figure is None else item.figure.cell
        if cell is None or figure_cell_problem(item, items=self.items) is not None:
            return None
        return FigureCell(cell=cell.cell, row=cell.row, table=self.ids[cell.table])


@dataclass(frozen=True)
class _Source:
    """Keep the proof for each role even if the other needs a new request."""

    page: PageFile
    producer: ProducerRecord | None
    requests: Sequence[ReviewRecord] = field(repr=False)
    review: ReviewRecord | None

    def _guide(self) -> PromptText | Sequence[str]:
        """Use the omitted guide only in the producer's proven context."""

        if self.producer is None:
            return ()
        return next(
            (
                item
                for item in self.producer.evidence.parts
                if isinstance(item, PromptText) and item.kind == "guide"
            ),
            (),
        )

    def _visible(self) -> list[PromptImage]:
        """Get the ordered visible views used by the producer."""

        if self.producer is None:
            return []
        return [
            item
            for item in self.producer.evidence.parts
            if isinstance(item, PromptImage) and item.kind == "visible"
        ]


@dataclass(frozen=True)
class _StepRun:
    """What the page tasks of one call to `extract_pages` share.

    Attributes
    ----------
    model
        The step's model and settings.
    worker
        The PyMuPDF worker, with the PDF open.
    """

    model: StepModel
    worker: PdfWorker


def _basis(page: PageFile, *, folder: OutputFolder) -> Basis:
    """Describe what a saved page depends on, including its figure images."""

    links = {}
    for name in (SURVEY_FILE_NAME, *_crops(page)):
        digest = folder.digest(name)
        if digest is None:
            raise for_display(OutputError("Missing input for a saved result."))
        links[name] = digest
    return Basis(key=page.fingerprint, links=links)


def _build_page(  # noqa: PLR0913 - the selected reading and its source
    *,
    image: PageImageSize,
    inputs: PageInputs,
    kept: _KeptAnswer,
    original: PageOriginal,
    saved: PageFile | None,
    text: PageText | None,
    differences: Mapping[ExtractionHintName, list[CheckFailure]] | None = None,
) -> PageFile:
    """Build every derived field from the selected answer, after both checks."""

    context = inputs.context
    index = context.page_index
    if text is None:
        if (
            saved is None
            or saved.inputs != inputs
            or kept.verification != saved.verification
        ):
            raise ValueError("Cannot transfer an earlier hint comparison.")
        hints, comparison = saved.hints, saved.text_comparison
    else:
        if differences is None or kept.answer != original.answer:
            differences = compare_with_hints(
                answer=kept.answer, context=context, page_text=text
            )
        hints = hint_results(differences)
        comparison = comparison_status(
            answer=kept.answer, context=context, text_lines=text.lines
        )
    built = _page_items(answer=kept.answer, context=context)
    checks = check_results(attempts=kept.attempts, failures=kept.failures)
    return PageFile(
        checks=checks,
        column_order=kept.answer.column_order,
        containers=built.containers,
        extracted_at=saved.extracted_at if saved else datetime.now(UTC),
        fingerprint=page_fingerprint(inputs),
        height_pt=context.height_pt,
        hints=hints,
        image=image,
        inputs=inputs,
        issues=_page_issues(
            built=built, checks=checks, context=context, hints=hints, kept=kept
        ),
        items=built.items,
        original=original,
        page_index=index,
        page_number=index + 1,
        pydelity_version=saved.pydelity_version if saved else version("pydelity"),
        rotation=context.rotation,
        schema_version=PAGE_SCHEMA_VERSION,
        text_comparison=comparison,
        verification=kept.verification,
        width_pt=context.width_pt,
        writing_direction=context.writing_direction,
    )


def _caption_targets(
    item: "AnswerItem | Item", *, items: Mapping[str, "AnswerItem | Item"]
) -> list[str]:
    """Keep each local target once, using page refs on answers and IDs on files."""

    if item.role != ItemRole.CAPTION:
        return []
    return [
        ref
        for ref in dict.fromkeys(item.caption_of or [])
        if ref in items and items[ref].role != ItemRole.CAPTION
    ]


def _container_status(
    ref: str | None, *, containers: Mapping[str, str], own: str | None = None
) -> ContainerStatus:
    """Distinguish a root from a missing, ambiguous or self-referential link."""

    if ref is None:
        return "root"
    return "linked" if ref in containers and ref != own else "broken"


def _crop_box(bbox: Sequence[float], *, context: PageContext) -> list[float]:
    """Choose the part of the page to cut a figure's image from.

    The figure box grows by `rendering.RENDERING_SETTINGS.crop_margin_pt` on each side
    and is kept inside the page.

    Parameters
    ----------
    bbox
        The figure's box in points on the displayed page.
    context
        The page's context, for its size.

    Returns
    -------
    list[float]
        The widened box.

    Examples
    --------
    A box near the page's left edge reaches 12 points out on the other sides:

    >>> context = PageContext.model_construct(height_pt=792.0, width_pt=612.0)
    >>> _crop_box([5.0, 100.0, 300.0, 400.0], context=context)
    [0.0, 88.0, 312.0, 412.0]
    """

    margin = rendering.RENDERING_SETTINGS.crop_margin_pt
    return [
        max(bbox[0] - margin, 0.0),
        max(bbox[1] - margin, 0.0),
        min(bbox[2] + margin, context.width_pt),
        min(bbox[3] + margin, context.height_pt),
    ]


def _crops(page: PageFile) -> dict[str, _Crop]:
    """Derive each crop from the kept geometry and current PNG settings."""

    crops = {}
    context = page.inputs.context
    for item in page.items:
        if item.figure is None or item.figure.crop is None:
            continue
        box = _crop_box(item.bbox, context=context)
        recipe = render_sha256(
            kind="crop",
            page_index=page.page_index,
            pdf_sha256=page.inputs.pdf_sha256,
            rotation=context.rotation,
            settings=[
                item.id,
                item.bbox,
                box,
                rendering.RENDERING_SETTINGS.crop_margin_pt,
                rendering.RENDERING_SETTINGS.crop_dpi,
            ],
        )
        crops[item.figure.crop] = _Crop(box=box, recipe=recipe)
    return crops


def _current_page(
    page: PageFile,
    *,
    records: Sequence[ReviewRecord],
    recover_obscured: bool,
    survey: PdfSurvey,
) -> bool:
    """Check the selected reading without opening the PDF or drawing sheets."""

    if (
        not records
        or not isinstance(records[0], ProducerRecord)
        or not grids_checked(page)
    ):
        return False
    inputs = page.inputs
    if (
        page.fingerprint != page_fingerprint(inputs)
        or inputs.pdf_sha256 != survey.inputs.pdf_sha256
        or inputs.context
        != page_context(
            config=inputs.context, page_index=page.page_index, survey=survey
        )
        or inputs.neighbors != _neighbors(context=inputs.context, survey=survey)
        or inputs.recover_obscured != recover_obscured
    ):
        return False
    if inputs.prompt_version != PROMPT_VERSION:
        return False
    source = _Source(
        page=page,
        producer=records[0],
        requests=records,
        review=records[1] if len(records) > 1 else None,
    )
    # Without the PDF, the producer's own guide and views stand in for today's.
    evidence = PageEvidence(
        guide=source._guide(),
        source=source,
        supplement_checked=True,
        text=None,
        visible=source._visible(),
    )
    plan = _replay(
        evidence=evidence, inputs=inputs, verify=page.verification is not None
    )
    return plan.saved == page


def _current_review(
    *,
    differences: dict[ExtractionHintName, list[CheckFailure]] | None,
    evidence: "PageEvidence",
    inputs: PageInputs,
    original: ModelPage,
) -> PageVerification | None:
    """Return the saved review if this answer would get the same request today."""

    source = evidence.source
    if source is None:
        return None
    found = matching_review(
        answer=original.answer,
        check_retries=inputs.settings.check_retries,
        matches=lambda record, _review: _review_matches(
            differences=differences,
            evidence=evidence,
            inputs=inputs,
            original=original,
            record=record,
            source=source,
        ),
        sources=[(source, source.review, source.page.verification)],
    )
    return None if found is None else found[1]


async def _draw_crops(
    crops: Mapping[str, _Crop],
    *,
    folder: OutputFolder,
    page: PageFile,
    worker: PdfWorker,
) -> None:
    """Draw and save some of a page's figures."""

    for name, crop in crops.items():
        data = await worker.crop(
            box_pt=crop.box, page_index=page.page_index, rotation=page.rotation
        )
        folder.save_image(name, data=data, recipe=crop.recipe)


async def _extract_page(page: "PlannedPage", *, run: _StepRun) -> PageFile:
    """Extract one page and write its figure crops and page file.

    Parameters
    ----------
    page
        The page to extract.
    run
        The step's shared state.

    Returns
    -------
    PageFile
        The page file, as written.
    """

    context = page.inputs.context
    page_index = context.page_index
    image = await run.worker.page_image(
        page_index=page_index, rotation=context.rotation
    )
    neighbors = [
        NeighborImage(
            image=await run.worker.page_image(
                page_index=neighbor.page_index, rotation=neighbor.rotation
            ),
            neighbor=neighbor,
        )
        for neighbor in page.inputs.neighbors
    ]
    evidence, inputs = page.evidence, page.inputs
    page_text = evidence.text
    if page_text is None:
        raise RuntimeError("The page has not been measured.")
    supplement = None
    if inputs.recover_obscured:
        metadata, supplement = await run.worker.supplement(
            page_index=page_index, rotation=context.rotation
        )
        inputs = inputs.model_copy(update={"supplement": metadata})
        if inputs.supplement.status == "failed":
            logger.warning(
                "Supplementary view unavailable for page {page}. Resume to retry.",
                page=page_index + 1,
            )
    page_input = PageInput(
        context=context,
        image=image,
        neighbors=neighbors,
        page_text=page_text,
        supplement=supplement,
    )
    extracted = page.producer or await ask_extractor(model=run.model, page=page_input)
    saved = evidence.source.page if evidence.source and page.producer else None
    original = saved.original if saved else _original(extracted)
    differences = page.differences
    verified = None
    if run.model.verify or (evidence.source and evidence.source.review is not None):
        if differences is None:
            differences = compare_with_hints(
                answer=extracted.answer, context=context, page_text=page_text
            )
        verified = await _verify(
            differences=differences,
            extracted=extracted,
            inputs=inputs,
            page=page_input,
            planned=page,
            run=run,
        )
    kept = _kept_answer(extracted=extracted, verified=verified)
    page_file = _build_page(
        differences=differences,
        image=PageImageSize(height_px=image.height_px, width_px=image.width_px),
        inputs=inputs,
        kept=kept,
        original=original,
        saved=saved,
        text=page_text,
    )
    source = evidence.source
    await _save_page(
        page_file,
        completed=run.model.model.completed,
        crops=_crops(page_file),
        folder=run.model.model.folder,
        previous=[] if source is None else source.requests,
        worker=run.worker,
    )
    logger.info(
        "Page {number} (index {index}): {items} items, {issues} review issues, "
        "{outcome}; {cost}",
        cost=run.model.model.progress(page_index),
        index=page_index,
        issues=len(page_file.issues),
        items=len(page_file.items),
        number=page_index + 1,
        outcome=_verifier_outcome(page_file.verification),
    )
    return page_file


def _field(field: AnswerField) -> FieldContent:
    """Turn an answer's form field into the page file's form, with runs.

    Parameters
    ----------
    field
        The answer's field.

    Returns
    -------
    FieldContent
        The field, with the runs of its prompt, value and options. Every option has
        no runs when ``option_styles`` does not give one entry per option.
    """

    # An exhausted answer keeps its content failures. Do not pass an
    # incompatible mark or list of choices on as evidence.
    checked, options = field_values(field)
    option_styles = [[] for _ in options]
    if len(field.option_styles) == len(options):
        option_styles = [
            runs_from_pieces(pieces, text=option)
            for option, pieces in zip(options, field.option_styles, strict=True)
        ]
    return FieldContent(
        checked=checked,
        field_type=field.field_type,
        fillable_name=field.fillable_name,
        option_styles=option_styles,
        options=options,
        prompt=field.prompt,
        prompt_styles=runs_from_pieces(field.prompt_styles, text=field.prompt),
        value=field.value,
        value_styles=runs_from_pieces(field.value_styles, text=field.value),
    )


def _guide_chars(*, spelling_guide: bool, text: TextFacts) -> int:
    """Size a page's spelling guide for the cost estimate.

    Parameters
    ----------
    spelling_guide
        Whether the spelling guide is on.
    text
        The page's measured text layer.

    Returns
    -------
    int
        The page's measured characters when the guide applies to the page, else 0.

    Examples
    --------
    >>> text = TextFacts.model_construct(chars=1200, quality="good")
    >>> _guide_chars(spelling_guide=True, text=text)
    1200
    >>> _guide_chars(spelling_guide=False, text=text)
    0
    """

    return text.chars if spelling_guide and text.quality == "good" else 0


def _item(
    item: AnswerItem,
    *,
    context: PageContext,
    proposal: Proposal,
    refs: _PageRefs,
) -> Item:
    """Turn one answer item into a page file item.

    Parameters
    ----------
    item
        The answer item.
    context
        The page's context, for mapping the item's box to points.
    proposal
        The item's position and geometry checks.
    refs
        The items and containers that links can name.

    Returns
    -------
    Item
        The item, with its ID, its box in points, the IDs it refers to, its
        language tag in standard form, its texts' runs and its cells' fills and, for
        a figure, its crop's path and its description's language tag in standard
        form.
    """

    bbox_valid = proposal.problem is None
    item_id = proposal_id(
        kind=proposal.kind, page_index=context.page_index, position=proposal.position
    )
    entries = (
        None
        if item.entries is None
        else [
            Entry(
                id=f"{item_id}.{position}",
                level=entry.level,
                marker=entry.marker,
                styles=runs_from_pieces(entry.styles, text=entry.text),
                text=entry.text,
            )
            for position, entry in enumerate(item.entries, start=1)
        ]
    )
    figure = (
        None
        if item.figure is None
        else Figure(
            cell=refs.figure_cell(item),
            crop=f"{FIGURES_FOLDER_NAME}/{item_id}.png" if bbox_valid else None,
            description=item.figure.description,
            description_language=_standard_form(item.figure.description_language),
            styles=runs_from_pieces(item.figure.styles, text=item.figure.text),
            text=item.figure.text,
        )
    )
    language = None if item.language is None else _standard_form(item.language)
    captioned = [refs.ids[ref] for ref in _caption_targets(item=item, items=refs.items)]
    return Item(
        bbox=_points_box(item.box, context=context, valid=bbox_valid),
        bbox_valid=bbox_valid,
        caption_of=captioned or None,
        caption_of_page=caption_page(context=context, item=item),
        container=None
        if item.container is None
        else refs.containers.get(item.container),
        container_status=_container_status(item.container, containers=refs.containers),
        entries=entries,
        field=None if item.field is None else _field(item.field),
        figure=figure,
        id=item_id,
        kind=item.kind,
        label=item.label,
        language=language,
        latex=item.latex,
        role=item.role,
        styles=runs_from_pieces(item.styles, text=item.text),
        table=None if item.table is None else _table(item.table),
        text=item.text,
    )


def _kept_answer(*, extracted: ModelPage, verified: ModelVerdict | None) -> _KeptAnswer:
    """Apply the verifier's verdict, keeping its correction when the checks allow.

    A correction is kept when it passes every check, whatever its hint differences,
    since the hints come from the PDF's stored data and the survey, which can be
    wrong.

    Parameters
    ----------
    extracted
        The extraction model's kept answer.
    verified
        The verifier's verdict on it, or ``None`` when no verifier ran.

    Returns
    -------
    _KeptAnswer
        The correction, with its check failures, when the verdict has one that is
        kept, and otherwise the extraction model's answer, with the verifier's
        review when one ran.
    """

    if verified is None:
        return _KeptAnswer(
            answer=extracted.answer,
            attempts=extracted.attempts,
            failures=extracted.failures,
            verification=None,
        )

    # Use the same persisted type on first return and after loading a page.
    verdict = verified.verdict
    if isinstance(verdict, TextOnlyVerifierVerdict):
        # Serialize as the stored type to include the null style fields that
        # the text-only model omits from its own corrections.
        stored = TypeAdapter(VerifierVerdict)
        verdict = stored.validate_python(stored.dump_python(verdict))
    corrected = verdict.corrected
    correction_failures = verified.correction_failures
    if (
        corrected is not None
        and correction_failures is not None
        and not any(correction_failures.values())
    ):
        return _KeptAnswer(
            answer=corrected,
            attempts=verified.attempts,
            failures=correction_failures,
            verification=PageVerification(
                attempts=verified.attempts,
                correction_applied=True,
                correction_failures=[],
                verdict=verdict,
            ),
        )

    rejected = []
    if correction_failures is not None:
        results = check_results(correction_failures, attempts=verified.attempts)
        rejected = [result for result in results if not result.passed]
    return _KeptAnswer(
        answer=extracted.answer,
        attempts=extracted.attempts,
        failures=extracted.failures,
        verification=PageVerification(
            attempts=verified.attempts,
            correction_applied=False,
            correction_failures=rejected,
            verdict=verdict,
        ),
    )


def _marked(overlays: Overlays) -> list[PromptImage | PromptText]:
    """Bind the legend and each sheet to its own position."""

    return [
        PromptText(kind="legend", sha256=fingerprint(overlays.legend)),
        *[image.identity() for image in overlays.sheets],
    ]


def _matching_page(
    page_index: int, *, folder: OutputFolder, survey: PdfSurvey
) -> PageFile | None:
    """Return a saved page with every figure image if its reading fits the survey."""

    saved = prove_requests(
        folder.saved(page_file_name(page_index), model_type=PageFile),
        visibility_sha256=page_visibility_sha256(),
    )
    if saved is None:
        return None
    records = [record for record in saved.records if record is not None]
    if (
        len(records) == len(saved.records)
        and not _pending_crops(saved.file, folder=folder)
        and _current_page(
            saved.file,
            records=records,
            recover_obscured=folder.recover_obscured,
            survey=survey,
        )
    ):
        return saved.file
    return None


async def _measure_views(
    evidence: "PageEvidence", *, inputs: PageInputs, verify: bool, worker: PdfWorker
) -> "PageEvidence":
    """Draw the ordinary images and, for an enabled review, the submitted sheets."""

    source = evidence.source
    if source is None:
        return evidence
    views = {n.page_index: n.rotation for n in inputs.neighbors}
    target = inputs.context.page_index
    views[target] = inputs.context.rotation
    images = {
        index: await worker.page_image(page_index=index, rotation=rotation)
        for index, rotation in sorted(views.items())
    }
    evidence = replace(
        evidence, visible=[image.identity() for image in images.values()]
    )
    if (
        not verify
        or source.review is None
        or source._visible() != evidence.visible
        or inputs.supplement != source.page.inputs.supplement
    ):
        return evidence
    sheets = await worker.call(
        lambda _: mark_proposals(
            answer=source.page.original.answer, image=images[target]
        )
    )
    return replace(evidence, marked=_marked(sheets), overlays=sheets)


def _neighbor_indexes(
    *, neighbor_pages: int, page_count: int, page_index: int
) -> list[int]:
    """List the pages near a page that its requests show, where the PDF has them.

    Parameters
    ----------
    neighbor_pages
        The most pages before and the most pages after the page to list.
    page_count
        How many pages the PDF has.
    page_index
        The page (0-based).

    Returns
    -------
    list[int]
        Up to ``neighbor_pages`` pages before the page and up to ``neighbor_pages``
        after it, where the PDF has them, in page order.

    Examples
    --------
    >>> _neighbor_indexes(neighbor_pages=1, page_count=5, page_index=2)
    [1, 3]
    >>> _neighbor_indexes(neighbor_pages=1, page_count=5, page_index=0)
    [1]
    >>> _neighbor_indexes(neighbor_pages=2, page_count=5, page_index=2)
    [0, 1, 3, 4]
    >>> _neighbor_indexes(neighbor_pages=2, page_count=5, page_index=4)
    [2, 3]
    >>> _neighbor_indexes(neighbor_pages=0, page_count=5, page_index=2)
    []
    >>> _neighbor_indexes(neighbor_pages=2, page_count=1, page_index=0)
    []
    """

    first = max(0, page_index - neighbor_pages)
    last = min(page_count - 1, page_index + neighbor_pages)
    return [other for other in range(first, last + 1) if other != page_index]


def _neighbors(*, context: PageContext, survey: PdfSurvey) -> list[Neighbor]:
    """Find the pages a page's requests show for context, with their rotations.

    Parameters
    ----------
    context
        The page's context, for its index, the PDF's page count and how many
        neighboring pages its requests show.
    survey
        The survey, for each page's rotation.

    Returns
    -------
    list[Neighbor]
        Up to ``context.neighbor_pages`` pages before the page and as many after it,
        where the PDF has them, in page order, whether or not they are selected.
    """

    return [
        Neighbor(page_index=other, rotation=_rotation(page_index=other, survey=survey))
        for other in _neighbor_indexes(
            neighbor_pages=context.neighbor_pages,
            page_count=context.page_count,
            page_index=context.page_index,
        )
    ]


def _original(extracted: ModelPage) -> PageOriginal:
    """Keep the extractor's refs, boxes and marked checks before review.

    Preserve the submitted fields. A blank page has the same fields in
    both formats, so use the same type for it on creation and reload.
    """

    return PageOriginal.model_validate(
        {
            "answer": extracted.answer.model_dump(),
            "attempts": extracted.attempts,
            "checks": check_results(
                attempts=extracted.attempts, failures=extracted.failures
            ),
        }
    ).model_copy(deep=True)


def _page_issues(
    *,
    built: _PageItems,
    checks: Sequence[ExtractionCheckResult],
    context: PageContext,
    hints: Sequence[ExtractionHintResult],
    kept: _KeptAnswer,
) -> list[ReviewIssue]:
    """Collect a page's review issues.

    Parameters
    ----------
    built
        The page's items, for the IDs the issues name.
    checks
        The check results on the kept answer.
    context
        The page's context.
    hints
        The hint results on the kept answer.
    kept
        The kept answer and the verifier's review, if one ran.

    Returns
    -------
    list[ReviewIssue]
        The checks still failing on the kept answer, then its hint differences,
        then content no label fits, with its items' IDs added, then the verifier's
        problems when its correction was not kept. Hint differences are left out
        when the verifier passed the page or its correction was kept, since it
        judged the reading against the image. On a page no verifier reviewed, every
        hint difference is listed. They all stay in the page file's ``hints``.
    """

    verification = kept.verification
    accepted = verification is not None and (
        verification.verdict.passed or verification.correction_applied
    )
    issues = review_issues(checks, item_ids=built.ids)
    if not accepted:
        issues += hint_issues(hints, item_ids=built.ids)
    for issue in unmatched_labels(kept.answer, context):
        refs = issue.details.get("item_refs")
        item_ids = (
            [built.ids.get(str(ref)) for ref in refs] if isinstance(refs, list) else []
        )
        issues.append(
            issue.model_copy(update={"details": issue.details | {"item_ids": item_ids}})
        )
    if verification is not None and not verification.correction_applied:
        issues += [
            _verifier_issue(problem, context=context, ids=built.ids)
            for problem in verification.verdict.problems
        ]
    return issues


def _page_items(answer: PageAnswer, context: PageContext) -> _PageItems:
    """Give an answer's items and containers their IDs and their boxes in points.

    Items are numbered in reading order and containers in the answer's order, from
    1, so the same answer always gives the same IDs. On page index 3, the seventh
    item is ``p0003-007``, the second entry of that item's list is
    ``p0003-007.2``, and the first container is ``p0003-c01``.

    Parameters
    ----------
    answer
        The kept answer.
    context
        The page's context.

    Returns
    -------
    _PageItems
        The items, the containers and the IDs by ref.
    """

    entries = proposals(answer)
    item_boxes = entries[: len(answer.items)]
    container_boxes = entries[len(answer.items) :]
    item_by_ref = {
        entry.ref: proposal_id(
            kind=entry.kind, page_index=context.page_index, position=entry.position
        )
        for entry in item_boxes
        if not entry.ref_problem
    }
    container_by_ref = {
        entry.ref: proposal_id(
            kind=entry.kind, page_index=context.page_index, position=entry.position
        )
        for entry in container_boxes
        if not entry.ref_problem
    }

    containers = [
        Container(
            bbox=_points_box(
                container.box, context=context, valid=entry.problem is None
            ),
            bbox_valid=entry.problem is None,
            container=(
                None
                if container.container is None
                else container_by_ref.get(container.container)
            ),
            container_status=_container_status(
                container.container, containers=container_by_ref, own=container.ref
            ),
            fill=parse_fill(container.fill) if context.styles else None,
            id=proposal_id(
                kind=entry.kind, page_index=context.page_index, position=entry.position
            ),
            label=container.label,
        )
        for container, entry in zip(answer.containers, container_boxes, strict=True)
    ]
    refs = _PageRefs(
        containers=container_by_ref,
        ids=item_by_ref,
        items={item.ref: item for item in answer.items if item.ref in item_by_ref},
    )
    items = [
        _item(item, context=context, proposal=entry, refs=refs)
        for item, entry in zip(answer.items, item_boxes, strict=True)
    ]
    return _PageItems(
        containers=containers, ids=container_by_ref | item_by_ref, items=items
    )


def _pending_crops(page: PageFile, *, folder: OutputFolder) -> dict[str, _Crop]:
    """Return the figure crops that are missing or were drawn another way."""

    return {
        name: crop
        for name, crop in _crops(page).items()
        if not folder.holds_image(name, recipe=crop.recipe)
    }


async def _plan_page(  # noqa: PLR0913 - one page of the PDF and its settings
    *,
    config: Config,
    execute: bool,
    folder: OutputFolder,
    page_index: int,
    survey: PdfSurvey,
    worker: PdfWorker,
) -> "PlannedPage":
    """Measure what a page's requests show today, and decide what it still needs."""

    context = page_context(config=config, page_index=page_index, survey=survey)
    text = await worker.call(
        partial(read_page_text, context=context, kept=worker.measurements)
    )
    source = None if config.overwrite else _saved_page(page_index, folder=folder)
    supplement = Supplement(height_px=None, sha256=None, status="off", width_px=None)
    checked = False
    if folder.recover_obscured:
        if source is None:
            # The image isn't drawn yet. "failed" makes the estimate count it, and "off"
            # would leave it out.
            supplement = supplement.model_copy(update={"status": "failed"})
        elif execute:
            supplement, _ = await worker.supplement(
                page_index=page_index, rotation=context.rotation
            )
            checked = True
        else:
            supplement = source.page.inputs.supplement
    inputs = page_inputs(
        config=config,
        hints_sha256=prompt_hash(text),
        page_index=page_index,
        recover_obscured=folder.recover_obscured,
        supplement=supplement,
        survey=survey,
    )
    verify = config.verify_extraction
    evidence = await _measure_views(
        PageEvidence(
            guide=guide_lines(context=context, page_text=text),
            source=source,
            supplement_checked=checked,
            text=text,
        ),
        inputs=inputs,
        verify=verify,
        worker=worker,
    )
    planned = _replay(evidence=evidence, inputs=inputs, verify=verify)
    if planned.producer is None:
        # Only a page that still needs its review sends the sheets.
        planned = replace(planned, evidence=replace(evidence, overlays=None))
    if planned.saved is None:
        return planned
    return replace(planned, crops=_pending_crops(planned.saved, folder=folder))


def _points_box(
    box: Sequence[int], *, context: PageContext, valid: bool
) -> list[float]:
    """Map a box on the upright image's grid to points on the displayed page.

    Parameters
    ----------
    box
        The answer's ``[x0, y0, x1, y1]`` on the grid.
    context
        The page's context, for its size and rotation.
    valid
        Whether the checks accepted the answer's box.

    Returns
    -------
    list[float]
        The box in points, inside the page. It is the whole page when the checks
        rejected the answer's box.
    """

    if not valid:
        return [0.0, 0.0, round(context.width_pt, 2), round(context.height_pt, 2)]
    return grid_box_to_points(
        box,
        height_pt=context.height_pt,
        rotation=context.rotation,
        width_pt=context.width_pt,
    )


def _producer_record(
    *, evidence: "PageEvidence", inputs: PageInputs
) -> ProducerRecord | None:
    """Compare only the request and evidence used by the extractor."""

    source = evidence.source
    if source is None or source.producer is None:
        return None
    saved = source.page.inputs
    if (
        inputs.neighbors != saved.neighbors
        or inputs.context.rotation != saved.context.rotation
        or inputs.prompt_version != saved.prompt_version
        or inputs.supplement != saved.supplement
        or inputs.recover_obscured != saved.recover_obscured
        or evidence.visible != source._visible()
        or (inputs.supplement.status == "failed" and not evidence.supplement_checked)
    ):
        return None
    prompts = extract_page(context=inputs.context, guide=evidence.guide)
    if llm.page_matches(inputs=inputs, prompts=prompts, record=source.producer):
        return source.producer
    return None


def _replay(
    *, evidence: "PageEvidence", inputs: PageInputs, verify: bool
) -> "PlannedPage":
    """Apply the live checks before assigning item IDs or accepting a correction."""

    pending = PlannedPage(evidence=evidence, inputs=inputs, saved=None)
    record = _producer_record(evidence=evidence, inputs=inputs)
    target = llm.target_image(inputs=inputs, record=record) if record else None
    if evidence.source is None or record is None or target is None:
        return pending
    saved, text = evidence.source.page, evidence.text
    # Crops have independent recipes. Keep the original rendering metadata.
    inputs = inputs.model_copy(update={"rendering": saved.inputs.rendering})
    context = inputs.context
    original = saved.original
    failures = validators.run_checks(
        answer=original.answer, context=context, page_text=text
    )
    producer = ModelPage(
        answer=original.answer,
        attempts=original.attempts,
        decoder=None,
        exhausted_strict=record.exhausted_strict,
        failures=failures,
    )
    differences = (
        compare_with_hints(answer=original.answer, context=context, page_text=text)
        if text is not None
        else None
    )
    review = _current_review(
        differences=differences, evidence=evidence, inputs=inputs, original=producer
    )

    def check(*, answer: PageAnswer, attempts: int) -> list[ExtractionCheckResult]:
        """Check the full correction against the same page."""

        return check_results(
            attempts=attempts,
            failures=validators.run_checks(
                answer=answer, context=context, page_text=text
            ),
        )

    selected = select_answer(
        check=check,
        check_retries=inputs.settings.check_retries,
        checks=check_results(attempts=original.attempts, failures=failures),
        exhausted_strict=record.exhausted_strict,
        original=original,
        review=review,
    )
    # When review is first turned on, a page that was never reviewed repeats
    # both requests. An outdated review needs only the reviewer.
    unreviewed = verify and review is None
    if selected is None or (unreviewed and saved.verification is None):
        return pending
    if unreviewed:
        current = mark_kept(failures=failures, saved=original.checks)
        return replace(
            pending,
            differences=differences,
            producer=replace(producer, failures=current),
        )
    reviewed = (
        PageVerification.model_validate(selected.verification)
        if selected.verification is not None
        else None
    )
    # The hints can't be compared again without the PDF, so call the page outdated.
    if text is None and reviewed != saved.verification:
        return pending
    kept = _KeptAnswer(
        answer=selected.answer,
        attempts=selected.attempts,
        failures={
            c.name: c.failures
            for c in (
                ExtractionCheckResult.model_validate(item) for item in selected.checks
            )
        },
        verification=reviewed,
    )
    rebuilt = _build_page(
        differences=differences,
        image=PageImageSize(height_px=target.height_px, width_px=target.width_px),
        inputs=inputs,
        kept=kept,
        original=original,
        saved=saved,
        text=text,
    )
    return replace(pending, inputs=inputs, rewrite=rebuilt != saved, saved=rebuilt)


def _review_matches(  # noqa: PLR0913 - the answer, its findings and the page
    *,
    differences: dict[ExtractionHintName, list[CheckFailure]] | None,
    evidence: "PageEvidence",
    inputs: PageInputs,
    original: ModelPage,
    record: ReviewRecord,
    source: _Source,
) -> bool:
    """Match the checks, differences and marked sheets that the reviewer saw."""

    saved = source.page.inputs
    if (
        saved.prompt_version != inputs.prompt_version
        or saved.supplement != inputs.supplement
        or saved.neighbors != inputs.neighbors
        or source.page.rotation != inputs.context.rotation
    ):
        return False
    parts = record.evidence.parts
    visible = [p for p in parts if isinstance(p, PromptImage) and p.kind == "visible"]
    if visible != evidence.visible or (
        evidence.marked is not None
        and evidence.marked != [p for p in parts if p.kind in {"legend", "sheet"}]
    ):
        return False
    shown = next(
        (p for p in parts if isinstance(p, PromptText) and p.kind == "differences"),
        None,
    )
    if shown is None:
        return False
    prompts = verify_page(
        answer=original.answer,
        context=inputs.context,
        differences=differences if differences is not None else shown,
        failures=original.failures,
        guide=evidence.guide,
    )
    return llm.review_matches(
        answer=original.answer, inputs=inputs, prompts=prompts, record=record
    )


def _rotation(*, page_index: int, survey: PdfSurvey) -> Angle:
    """Find the rotation that makes a page's content upright.

    Parameters
    ----------
    page_index
        The page (0-based), which must be in the PDF.
    survey
        The survey, whose profile gives the rotation of page ranges.

    Returns
    -------
    Angle
        The rotation of the first range inside the PDF that covers the page, else 0.
    """

    rotation = covering_range(
        survey.profile.rotation,
        page_count=len(survey.facts.pages),
        page_index=page_index,
    )
    return 0 if rotation is None else rotation.degrees


async def _save_page(  # noqa: PLR0913 - a page, its requests and its figures
    page: PageFile,
    *,
    completed: MutableMapping[RequestInputs, CompletedRequest],
    crops: Mapping[str, _Crop],
    folder: OutputFolder,
    previous: Sequence[ReviewRecord],
    worker: PdfWorker,
) -> None:
    """Draw a page's figures, save the page, then delete the figures it dropped."""

    name = page_file_name(page.page_index)
    for planned in (name, *crops):
        folder.plan_write(planned)
    await _draw_crops(crops, folder=folder, page=page, worker=worker)
    requests = issue_requests(
        page,
        completed=completed,
        origin=folder.origin(name, key=page.fingerprint),
        previous=previous,
        visibility_sha256=page_visibility_sha256(),
    )
    folder.save(
        name, replace(_basis(page, folder=folder), requests=requests), data=page
    )
    for old in folder.remove_old_crops(page.page_index):
        logger.debug(
            "Removed {path}, which the page no longer has", path=folder.folder / old
        )


def _saved_page(page_index: int, *, folder: OutputFolder) -> _Source | None:
    """Return the saved page if it can supply an answer or a review."""

    saved = folder.saved(page_file_name(page_index), model_type=PageFile)
    found = prove_requests(saved, visibility_sha256=page_visibility_sha256())
    if saved is None or found is None or not any(found.records):
        return None
    producer = found.producer
    return _Source(
        page=saved.model,
        producer=producer if isinstance(producer, ProducerRecord) else None,
        requests=saved.requests,
        review=found.reviewer,
    )


def _shown(page: PageInput) -> list[PromptImage]:
    """Return the actual visible views in page order."""

    views = {
        neighbor.neighbor.page_index: neighbor.image.identity()
        for neighbor in page.neighbors
    }
    views[page.context.page_index] = page.image.identity()
    return [views[index] for index in sorted(views)]


def _standard_form(tag: str) -> str:
    """Put a language tag in standard form when it is valid.

    Parameters
    ----------
    tag
        The tag, as the model gave it.

    Returns
    -------
    str
        The tag in standard form when it is a valid BCP-47 tag, and unchanged
        otherwise, so that the ``languages`` check can list it.

    Examples
    --------
    >>> _standard_form("AR"), _standard_form("en_US"), _standard_form("not a tag")
    ('ar', 'en-US', 'not a tag')
    """

    return standard_language_tag(tag) if is_language_tag(tag) else tag


def _table(table: AnswerTable) -> Table:
    """Turn an answer's table into the page file's form, with runs and fills.

    Parameters
    ----------
    table
        The answer's table.

    Returns
    -------
    Table
        The table, each cell with the runs of its text and its fill.
    """

    return Table(
        header_rows=table.header_rows,
        readings=resolve_readings(table)[0],
        rows=[
            [
                TableCell(
                    col_span=cell.col_span,
                    fill=parse_fill(cell.fill),
                    row_span=cell.row_span,
                    styles=runs_from_pieces(cell.styles, text=cell.text),
                    text=cell.text,
                )
                for cell in row
            ]
            for row in table.rows
        ],
    )


def _verifier_issue(
    problem: VerifierProblem, *, context: PageContext, ids: Mapping[str, str]
) -> ReviewIssue:
    """Turn a problem the verifier found into a review issue.

    Parameters
    ----------
    problem
        The problem.
    context
        The page's context, for its index.
    ids
        The page's item and container IDs by ref.

    Returns
    -------
    ReviewIssue
        A ``verifier`` issue naming the problem's item when it names one the page
        has.
    """

    item_id = None if problem.item_ref is None else ids.get(problem.item_ref)
    return ReviewIssue(
        check="verifier",
        details={"category": problem.category, "item_ref": problem.item_ref},
        item_id=item_id,
        left_because=None,
        message=f"verifier: {problem.description}",
        page_index=context.page_index,
        step="extraction",
    )


def _verifier_outcome(verification: PageVerification | None) -> str:
    """Describe the verifier's review for the page's log line.

    Parameters
    ----------
    verification
        The verifier's review, or ``None`` when no verifier ran.

    Returns
    -------
    str
        ``verifier passed``, ``verifier corrected the extraction``, such as
        ``verifier found 2 problems``, or ``no verifier``.
    """

    if verification is None:
        return "no verifier"
    if verification.verdict.passed:
        return "verifier passed"
    if verification.correction_applied:
        return "verifier corrected the extraction"
    count = len(verification.verdict.problems)
    return f"verifier found {count} problem{'' if count == 1 else 's'}"


async def _verify(  # noqa: PLR0913 - the actual submitted page and review inputs
    *,
    differences: dict[ExtractionHintName, list[CheckFailure]],
    extracted: ModelPage,
    inputs: PageInputs,
    page: PageInput,
    planned: "PlannedPage",
    run: _StepRun,
) -> ModelVerdict | None:
    """Review the proposal, or recheck a saved verdict on it even with review off."""

    overlays = planned.evidence.overlays
    if run.model.verify and overlays is None:
        overlays = await run.worker.call(
            lambda _: mark_proposals(answer=extracted.answer, image=page.image)
        )
    review = None
    # A page planned with its answer has no saved review that still applies.
    if planned.producer is None:
        evidence = replace(
            planned.evidence,
            marked=None if overlays is None else _marked(overlays),
            visible=_shown(page),
        )
        review = _current_review(
            differences=differences,
            evidence=evidence,
            inputs=inputs,
            original=extracted,
        )
    if review is not None:
        if run.model.verify:
            await run.model.model.reuse_review(PageTarget(inputs.context.page_index))
        answer = review.verdict.corrected
        failures = (
            validators.run_checks(
                answer=answer, context=inputs.context, page_text=page.page_text
            )
            if answer is not None
            else None
        )
        return ModelVerdict(
            attempts=review.attempts,
            correction_failures=mark_kept(
                failures=failures, saved=review.correction_failures
            )
            if failures is not None
            else None,
            decoder=None,
            verdict=review.verdict,
        )
    if not run.model.verify or overlays is None:
        return None
    return await ask_verifier(
        answer=extracted.answer,
        differences=differences,
        failures=extracted.failures,
        model=run.model,
        overlays=overlays,
        page=page,
    )


@dataclass(frozen=True)
class PageEvidence:
    """What a page's requests show today, and the saved page to compare it with.

    Attributes
    ----------
    guide
        The spelling guide's lines, or the record of a saved request's guide when
        the PDF is not open.
    source
        The saved page and the proof of its requests, if it has any.
    supplement_checked
        Whether the supplementary view was drawn in this call. An estimate can use
        saved metadata for pricing, but cannot confirm a previous failure.
    text
        The page's measured text, or ``None`` when the PDF is not open.
    marked
        What the verifier is shown of the marked sheets, when they were drawn.
    overlays
        The marked sheets themselves, while a review still has to send them.
    visible
        The ordinary views, in page order, when there is a saved page.
    """

    guide: PromptText | Sequence[str] = field(repr=False)
    source: _Source | None = field(repr=False)
    supplement_checked: bool
    text: PageText | None = field(repr=False)
    marked: list[PromptText | PromptImage] | None = None
    overlays: Overlays | None = field(default=None, repr=False)
    visible: list[PromptImage] = field(default_factory=list)


@dataclass(frozen=True)
class PlannedPage:
    """A page: what its extraction depends on, and what is left to do for it.

    Attributes
    ----------
    evidence
        What the page's requests show today.
    inputs
        What the page's extraction depends on, its context and neighbors included.
    saved
        The rebuilt page, or ``None`` when a model request remains.
    crops
        The figure crops of ``saved`` that are missing or out of date.
    differences
        The original's current hint comparison for a pending review.
    producer
        A checked original that only needs review.
    rewrite
        Whether to publish a local change without making a request.
    """

    evidence: PageEvidence = field(repr=False)
    inputs: PageInputs
    saved: PageFile | None
    crops: dict[str, _Crop] = field(default_factory=dict, repr=False)
    differences: dict[ExtractionHintName, list[CheckFailure]] | None = field(
        default=None, repr=False
    )
    producer: ModelPage | None = field(default=None, repr=False)
    rewrite: bool = False

    @property
    def page_index(self) -> int:
        """The page (0-based)."""

        return self.inputs.context.page_index

    @property
    def stored(self) -> PageFile | None:
        """Return the reading already on disk, subject to file and crop checks."""

        return None if self.rewrite else self.saved

    def written(self, page: PageFile) -> "PlannedPage":
        """Return the same page with nothing left to do, once its file is on disk.

        Parameters
        ----------
        page
            The page file, as written or already there.

        Returns
        -------
        PlannedPage
            The page, without the sheets its review sent.
        """

        evidence = replace(self.evidence, overlays=None)
        return replace(
            self, crops={}, evidence=evidence, producer=None, rewrite=False, saved=page
        )


def check_page_writes(pages: Sequence[PlannedPage], *, folder: OutputFolder) -> None:
    """Refuse pages and figures that cannot be replaced before asking for anything.

    Parameters
    ----------
    pages
        The planned pages.
    folder
        The output folder.

    Raises
    ------
    OutputError
        If pydelity did not write a file that it would replace.
    """

    for page in pages:
        if page.saved is not None:
            owner = [page_file_name(page.page_index)] if page.rewrite else []
            for name in (*owner, *page.crops):
                folder.plan_write(name)


def current_page(
    page_index: int, *, folder: OutputFolder, survey: PdfSurvey
) -> PageFile | None:
    """Return a shown page if it still follows from the survey.

    Parameters
    ----------
    page_index
        The page (0-based).
    folder
        The output folder.
    survey
        The folder's survey.

    Returns
    -------
    PageFile | None
        The page, or None when it is missing or no longer current, or when one of its
        figure images is missing or was changed.
    """

    page = _matching_page(page_index, folder=folder, survey=survey)
    if page is None or not folder.holds(
        page_file_name(page_index), _basis(page, folder=folder)
    ):
        return None
    return page


async def extract_pages(
    *,
    model: StepModel,
    on_written: Callable[[PageFile], None] | None = None,
    pages: Sequence[PlannedPage],
    worker: PdfWorker,
) -> list[PageFile]:
    """Extract the planned pages that have no page file to reuse.

    The ``pages/`` and ``figures/`` folders are created if needed. At most
    ``advanced.extraction.concurrent_pages`` pages are extracted at once. When a page
    fails, the pages still running are canceled, no other page starts, and its
    error is raised. Page files already written stay valid.

    Parameters
    ----------
    model
        The step's model and settings, from
        `pydelity.providers.factory.build_model`.
    on_written
        Called with each new page file once it is written, so a caller can count
        the pages done even when a later page fails.
    pages
        The selected pages, from `prepare_prompts`.
    worker
        The run's PDF worker.

    Returns
    -------
    list[PageFile]
        Every selected page's page file, reused or new, in the order of ``pages``.

    Raises
    ------
    BudgetExceededError
        If a request would go over ``max_cost`` and the run was not allowed to.
    ExtractionError
        If a model refuses, runs out of output tokens, or never gives a usable
        answer for a page.
    ProviderError
        If a request fails after the provider retries.
    """

    to_extract = [page for page in pages if page.saved is None]
    extracted: dict[int, PageFile] = {}
    if to_extract:
        model.model.folder.make_folders([FIGURES_FOLDER_NAME, PAGES_FOLDER_NAME])
        limit = asyncio.Semaphore(model.settings.concurrent_pages)
        run = _StepRun(model=model, worker=worker)

        async def limited(page: PlannedPage) -> None:
            """Extract a page once fewer than the limit are running."""

            async with limit:
                page_file = await _extract_page(page, run=run)
            extracted[page.page_index] = page_file
            if on_written is not None:
                on_written(page_file)

        await run_all([limited(page) for page in to_extract])

    return [
        page.saved if page.saved is not None else extracted[page.page_index]
        for page in pages
    ]


def has_page(page_index: int, *, folder: OutputFolder) -> bool:
    """Tell whether a page could be reused, before the new survey is known.

    The page has to match the saved survey. Without an intact one, nothing tells
    whether the page will match the new survey.

    Parameters
    ----------
    page_index
        The page (0-based).
    folder
        The output folder.

    Returns
    -------
    bool
        Whether extraction might reuse the page without selecting it.
    """

    survey = folder.saved(SURVEY_FILE_NAME, model_type=PdfSurvey)
    return (
        survey is not None
        and _matching_page(page_index, folder=folder, survey=survey.model) is not None
    )


def page_context(
    *, config: Config | PageContext, page_index: int, survey: PdfSurvey
) -> PageContext:
    """Resolve what one page's requests are made from and its answers checked against.

    It never fails on a survey the survey step accepted. A page takes its direction
    and rotation from the first range inside the PDF that covers it, else the
    profile's default direction and no rotation. A repeated line on the page is
    page furniture when an artifact lists it, else content when the survey said so,
    else unclassified; IDs the facts do not have are ignored. A form field whose box
    has no width or height cannot be seen on the page, so it is left out.

    Parameters
    ----------
    config
        The run's extraction settings or the recorded choices during inspection.
    page_index
        The page (0-based), which must be in the PDF.
    survey
        The survey, with its profile, its proposal and the facts it used.

    Returns
    -------
    PageContext
        The page's context.
    """

    settings = config if isinstance(config, PageContext) else config.advanced.extraction
    facts, profile = survey.facts, survey.profile
    page_count = len(facts.pages)
    page = facts.pages[page_index]

    direction = covering_range(
        profile.writing_direction.ranges, page_count=page_count, page_index=page_index
    )

    # Being listed in an artifact wins over being listed as content.
    uses: dict[str, RepeatedLineUse] = {
        line.repeated_line_id: "content" for line in survey.proposal.non_artifact_lines
    }
    for artifact in survey.proposal.artifacts:
        uses.update(dict.fromkeys(artifact.repeated_line_ids, "artifact"))
    repeated_lines = [
        PageRepeatedLine(
            id=line.id,
            normalized=line.normalized,
            text=line.text,
            use=uses.get(line.id, "unclassified"),
        )
        for line in facts.repeated_lines
        if page_index in line.pages
    ]

    return PageContext(
        form_fields=[
            field
            for field in facts.form_fields or []
            if field.name
            and field.page_index == page_index
            and field.bbox[2] > field.bbox[0]
            and field.bbox[3] > field.bbox[1]
        ],
        height_pt=page.height_pt,
        instructions=settings.instructions,
        labels=profile.labels,
        languages=profile.languages,
        neighbor_pages=settings.neighbor_pages,
        page_count=page_count,
        page_index=page_index,
        repeated_lines=repeated_lines,
        rotation=_rotation(page_index=page_index, survey=survey),
        rotation_attribute=page.rotation_attribute,
        spelling_guide=settings.spelling_guide,
        styles=config.styles,
        text_quality=page.text.quality,
        width_pt=page.width_pt,
        writing_direction=(
            profile.writing_direction.default
            if direction is None
            else direction.direction
        ),
    )


def page_file_name(page_index: int) -> str:
    """Name a page's file in the output folder.

    Parameters
    ----------
    page_index
        The page (0-based).

    Returns
    -------
    str
        The name, such as ``pages/0003.json`` for index 3.

    Examples
    --------
    >>> page_file_name(3)
    'pages/0003.json'
    """

    return f"{PAGES_FOLDER_NAME}/{page_index:04d}.json"


def page_fingerprint(inputs: PageInputs) -> str:
    """Return the fingerprint of what a page's extraction depends on.

    Parameters
    ----------
    inputs
        The page's inputs.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the inputs, the page file's schema version and
        the rules for what a page displays. It leaves out the crop settings, because
        crops can be cut again without a request.
    """

    return prompt_hash(
        PAGE_SCHEMA_VERSION,
        inputs.model_dump(
            exclude={"rendering": {"crop_dpi", "crop_margin_pt"}}, mode="json"
        ),
        page_visibility_sha256(),
    )


def page_inputs(  # noqa: PLR0913 - the settings and what was measured on the page
    *,
    config: Config,
    hints_sha256: str,
    page_index: int,
    recover_obscured: bool,
    supplement: Supplement,
    survey: PdfSurvey,
) -> PageInputs:
    """Collect what a page's extraction with these settings depends on.

    Parameters
    ----------
    config
        The run's settings.
    hints_sha256
        The hash of the page's measured text, which the hints come from.
    page_index
        The page (0-based), which must be in the PDF.
    recover_obscured
        Whether the page's covered content may be read.
    supplement
        What is known of the page's supplementary view.
    survey
        The survey, which also identifies the PDF.

    Returns
    -------
    PageInputs
        The inputs, as stored in the page file.
    """

    settings = config.advanced.extraction
    context = page_context(config=config, page_index=page_index, survey=survey)
    return PageInputs(
        context=context,
        hints_sha256=hints_sha256,
        neighbors=_neighbors(context=context, survey=survey),
        recover_obscured=recover_obscured,
        supplement=supplement,
        model=config.extraction_model.setting,
        pdf_sha256=survey.inputs.pdf_sha256,
        prompt_version=PROMPT_VERSION,
        rendering=rendering.RENDERING_SETTINGS,
        settings=ExtractionSettings(
            check_retries=settings.check_retries,
            effort=settings.effort,
            max_output_tokens=settings.max_output_tokens,
        ),
    )


async def prepare_prompts(
    *,
    config: Config,
    execute: bool,
    folder: OutputFolder,
    survey: PdfSurvey,
    worker: PdfWorker,
) -> list[PlannedPage]:
    """Decide for every page of the PDF what to reuse, rebuild or request.

    A page file is reused when it is valid, its requests would be the same today,
    ``overwrite`` is not set, and it holds a verifier's review or page extraction's
    verifier is off. A failed supplementary view requires the same failure on a local
    recheck.

    Parameters
    ----------
    config
        The run's settings.
    execute
        Whether the pages will be extracted. An estimate uses only the saved metadata
        of any supplementary view.
    folder
        The output folder.
    survey
        The survey.
    worker
        The run's PDF worker.

    Returns
    -------
    list[PlannedPage]
        One entry per page of the PDF, in page order.
    """

    page_count = len(survey.facts.pages)
    planned = []
    for index in range(page_count):
        page = await _plan_page(
            config=config,
            execute=execute,
            folder=folder,
            page_index=index,
            survey=survey,
            worker=worker,
        )
        planned.append(page)
        if not execute:
            # An estimate draws no page again, so keep only the next pages' neighbors.
            first = index + 1 - page.inputs.context.neighbor_pages
            await worker.release_images(keep=range(first, page_count))
    return planned


def report_pages(
    pages: Sequence[PlannedPage], *, config: Config, folder: OutputFolder
) -> None:
    """Log how many pages are reused, and warn about those with a damaged file.

    Parameters
    ----------
    pages
        The selected pages, from `prepare_prompts`.
    config
        The run's settings.
    folder
        The output folder.
    """

    for page in pages:
        index, source = page.page_index, page.evidence.source
        name = page_file_name(index)
        if source is None:
            if folder.damaged(name):
                damage = folder.problem(name, model_type=PageFile)
                detail = damage or f"The saved page {index + 1} is damaged"
                warn(
                    f"{detail}. Pydelity is extracting page {index + 1} "
                    f"(index {index}) again",
                    code="damaged_output",
                    details={"file": name},
                )
            continue
        if source.page.verification is None and config.verify_extraction:
            logger.info(
                "Page {number} (index {index}): no verifier reviewed its "
                "page file, so the page is extracted again with the verifier",
                index=index,
                number=index + 1,
            )
        if page.saved is not None and page.inputs.supplement.status == "failed":
            logger.warning(
                "Supplementary view still unavailable for page {page}. "
                "Reusing the reading of the visible page.",
                page=index + 1,
            )

    reused = sum(page.saved is not None for page in pages)
    logger.info(
        "Page extraction: {selected} selected, {reused} reused, {extract} to extract",
        extract=len(pages) - reused,
        reused=reused,
        selected=f"{len(pages)} page" + ("" if len(pages) == 1 else "s"),
    )


def request_sizes(
    pages: Sequence[PlannedPage], *, survey: PdfSurvey
) -> list[PageRequestSize]:
    """Measure the requests of the pages to extract, for the cost estimate.

    A page the spelling guide applies to is measured with the guide's rules, plus its
    measured text for the guide's lines. Every other page is measured with the rules
    used when the guide is off. Each page's rules and answer formats are those of its
    ``styles`` setting.

    Parameters
    ----------
    pages
        The pages to extract, from `prepare_prompts`.
    survey
        The survey, for each page's measured text layer.

    Returns
    -------
    list[PageRequestSize]
        Each page's request sizes, in the order of ``pages``.
    """

    # The answer formats with the ``styles`` setting on and off, by the setting.
    answer_formats = {
        styles: len(json.dumps(answer.model_json_schema()))
        for styles, answer in ((True, PageAnswer), (False, TextOnlyPageAnswer))
    }
    verdict_formats = {
        styles: len(json.dumps(verdict.model_json_schema()))
        for styles, verdict in (
            (True, VerifierVerdict),
            (False, TextOnlyVerifierVerdict),
        )
    }
    sizes = []
    for page in pages:
        context = page.inputs.context
        answer_format = answer_formats[context.styles]
        verdict_format = verdict_formats[context.styles]
        text = survey.facts.pages[context.page_index].text
        guide = page.evidence.guide
        extractor = extract_page(context=context, guide=guide)
        if page.producer is not None:
            verifier = verify_page(
                answer=page.producer.answer,
                context=context,
                differences=page.differences or {},
                failures=page.producer.failures,
                guide=guide,
            )
            verifier_chars = len(verifier.system_message) + len(verifier.user_message)
        else:
            verifier_chars = review_chars(context=context, guide=guide)

        # Both messages already include the filtered guide.
        added = sum(
            len(neighbor_label(neighbor, context=context))
            for neighbor in page.inputs.neighbors
        )
        extra = page.inputs.supplement.status in {"present", "failed"}
        if extra:
            added += len(VISIBLE_TARGET) + len(SUPPLEMENT) + 1
        sizes.append(
            PageRequestSize(
                extractor_chars=len(extractor.system_message)
                + len(extractor.user_message)
                + added
                + answer_format,
                images=1 + len(page.inputs.neighbors) + int(extra),
                job=Job(
                    agent=llm.EXTRACTOR,
                    step="extraction",
                    target=PageTarget(page.page_index),
                ),
                marked_chars=_MARKED_CHARS,
                review_only=page.producer is not None,
                text_chars=text.chars,
                verifier_chars=verifier_chars + added + verdict_format,
            )
        )
    return sizes


def request_sizes_before_survey(  # noqa: PLR0913 - the evidence and settings
    *,
    facts: Facts,
    instructions: str | None,
    neighbor_pages: int,
    page_indexes: Sequence[int],
    recover_obscured: bool,
    spelling_guide: bool,
    styles: bool,
) -> list[PageRequestSize]:
    """Size the selected pages' requests before the survey has run.

    The requests are built from the survey's profile, so their text size is an
    allowance, plus the page's measured text when the spelling guide applies to it.
    Each page's images are its own and those of up to ``neighbor_pages`` pages before
    it and as many after it, where the PDF has them.

    Parameters
    ----------
    facts
        The measured facts.
    instructions
        Additional extraction instructions sent with the page.
    neighbor_pages
        How many pages before and after each page its requests show, from
        ``advanced.extraction.neighbor_pages``.
    page_indexes
        The selected pages (0-based).
    recover_obscured
        Whether each page's requests also carry its supplementary view.
    spelling_guide
        Whether the spelling guide is on, from
        ``advanced.extraction.spelling_guide``.
    styles
        Whether the answer and verdict include styles.

    Returns
    -------
    list[PageRequestSize]
        Each page's request sizes, in the order of ``page_indexes``.
    """

    page_count = len(facts.pages)
    answer = PageAnswer if styles else TextOnlyPageAnswer
    verdict = VerifierVerdict if styles else TextOnlyVerifierVerdict
    extractor = _EXTRACTOR_ALLOWANCE_CHARS + len(json.dumps(answer.model_json_schema()))
    verifier = _VERIFIER_ALLOWANCE_CHARS + len(json.dumps(verdict.model_json_schema()))
    added = len(instructions or "")
    if recover_obscured:
        added += len(VISIBLE_TARGET) + len(SUPPLEMENT) + 1
    sizes = []
    for page_index in page_indexes:
        text = facts.pages[page_index].text
        guide = _guide_chars(spelling_guide=spelling_guide, text=text)
        neighbors = _neighbor_indexes(
            neighbor_pages=neighbor_pages, page_count=page_count, page_index=page_index
        )
        shared = added + guide + len(neighbors) * _NEIGHBOR_CHARS
        sizes.append(
            PageRequestSize(
                extractor_chars=extractor + shared,
                images=1 + len(neighbors) + int(recover_obscured),
                marked_chars=_MARKED_CHARS,
                text_chars=text.chars,
                verifier_chars=verifier + shared,
            )
        )
    return sizes


async def restore_pages(
    pages: Sequence[PlannedPage], *, folder: OutputFolder, worker: PdfWorker
) -> list[PlannedPage]:
    """Save the pages that need no request, and draw their missing figures.

    Parameters
    ----------
    pages
        The selected pages, from `prepare_prompts`.
    folder
        The output folder.
    worker
        The run's PDF worker.

    Returns
    -------
    list[PlannedPage]
        The pages in the same order, with those saved here up to date.

    Raises
    ------
    OutputError
        If pydelity did not write a file that it would replace. Nothing is saved then.
    """

    check_page_writes(pages, folder=folder)
    restored = []
    for planned in pages:
        page, source = planned.saved, planned.evidence.source
        if page is None or source is None:
            restored.append(planned)
            continue
        if planned.rewrite:
            await _save_page(
                page,
                completed={},
                crops=planned.crops,
                folder=folder,
                previous=source.requests,
                worker=worker,
            )
        else:
            await _draw_crops(planned.crops, folder=folder, page=page, worker=worker)
        restored.append(planned.written(page))
    return restored


def show_pages(
    pages: Mapping[int, PageFile], *, folder: OutputFolder, page_count: int
) -> None:
    """Show the checked pages and withdraw every other one in one save.

    Parameters
    ----------
    pages
        The current pages by index (0-based).
    folder
        The output folder.
    page_count
        The number of pages in the PDF.
    """

    folder.select(
        {
            page_file_name(index): _basis(pages[index], folder=folder)
            if index in pages
            else None
            for index in range(page_count)
        }
    )
