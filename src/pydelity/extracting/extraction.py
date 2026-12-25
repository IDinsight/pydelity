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
import hashlib
import json

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from decimal import Decimal
from functools import partial
from importlib.metadata import version
from pathlib import Path
from typing import Literal

# Third Party Library
from loguru import logger
from pydantic import TypeAdapter

# Package Library
from pydelity.config.schemas import Config, is_language_tag, standard_language_tag
from pydelity.costs.budget import PageRequestSize, format_usd
from pydelity.costs.ledger import LEDGER_FILE_NAME, read_ledger
from pydelity.errors import PdfError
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
    _review_size,
    extract_page,
    neighbor_label,
    verify_page,
)
from pydelity.extracting.readings import _grids_checked, resolve_readings
from pydelity.extracting.rendering import (
    PdfWorker,
    UprightImage,
    _page_visibility_sha256,
    _render_sha256,
    grid_box_to_points,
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
    _caption_page,
    _caption_targets,
    _field_values,
)
from pydelity.extracting.text_layer import PageText, guide_lines, read_page_text
from pydelity.extracting.validators import (
    Proposal,
    _figure_cell_problem,
    check_results,
    compare_with_hints,
    comparison_status,
    hint_issues,
    hint_results,
    proposal_id,
    proposals,
    review_issues,
    unmatched_labels,
)
from pydelity.pipeline import current as publication
from pydelity.review import (
    CheckFailure,
    ExtractionCheckName,
    ExtractionHintName,
    ReviewIssue,
)
from pydelity.schema_versions import PAGE_SCHEMA_VERSION
from pydelity.styles import parse_fill, runs_from_pieces
from pydelity.surveying.schemas import Angle, Facts, PdfSurvey, TextFacts
from pydelity.surveying.validators import covering_range
from pydelity.utils.answers import _select_answer
from pydelity.utils.check_retries import mark_kept
from pydelity.utils.coroutines import warn
from pydelity.utils.files import (
    load_model,
    remove_stale_temp_files,
    write_model_atomic,
)
from pydelity.utils.fingerprints import (
    _ImagePart,
    _Producer,
    _Review,
    _TextPart,
    fingerprint,
    prompt_hash,
)
from pydelity.utils.pdf import PdfInfo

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
        if cell is None or _figure_cell_problem(item, items=self.items) is not None:
            return None
        return FigureCell(cell=cell.cell, row=cell.row, table=self.ids[cell.table])


@dataclass(frozen=True)
class _Source:
    """Keep the proof for each role even if the other needs a new request."""

    page: PageFile
    producer: _Producer | None
    review: _Review | None

    def _guide(self) -> _TextPart | Sequence[str]:
        """Use the omitted guide only in the producer's proven context."""

        if self.producer is None:
            return ()
        return next(
            (
                item
                for item in self.producer.evidence.parts
                if isinstance(item, _TextPart) and item.kind == "guide"
            ),
            (),
        )

    def _visible(self) -> list[_ImagePart]:
        """Get the ordered visible views used by the producer."""

        if self.producer is None:
            return []
        return [
            item
            for item in self.producer.evidence.parts
            if isinstance(item, _ImagePart) and item.kind == "visible"
        ]


@dataclass(frozen=True)
class _StepRun:
    """What the page tasks of one call to `extract_pages` share.

    Attributes
    ----------
    entries_before
        How many entries ``cost.jsonl`` held when the step started, so a page's cost
        counts only this step's requests.
    model
        The step's model and settings.
    output_folder
        The output folder.
    worker
        The PyMuPDF worker, with the PDF open.
    """

    entries_before: int
    model: StepModel
    output_folder: Path
    worker: PdfWorker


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


def _container_status(
    ref: str | None, *, containers: Mapping[str, str], own: str | None = None
) -> ContainerStatus:
    """Distinguish a root from a missing, ambiguous or self-referential link."""

    if ref is None:
        return "root"
    return "linked" if ref in containers and ref != own else "broken"


def _cost_of_page(*, page_index: int, run: _StepRun) -> str:
    """Describe what this step's requests for one page cost.

    Parameters
    ----------
    page_index
        The page (0-based).
    run
        The step's shared state, for the output folder and where this step's
        entries in ``cost.jsonl`` start.

    Returns
    -------
    str
        Such as ``$0.31 for 2 requests``, or ``unknown`` when a request's price is not
        known.
    """

    ledger = read_ledger(publication.root(run.output_folder) / LEDGER_FILE_NAME)
    entries = [
        entry
        for entry in ledger.entries[run.entries_before :]
        if entry.step == "extraction" and entry.page_index == page_index
    ]
    count = f"{len(entries)} request{'' if len(entries) == 1 else 's'}"
    costs = [entry.cost_usd for entry in entries]
    if any(cost is None for cost in costs):
        return f"unknown for {count}"
    total = sum((cost for cost in costs if cost is not None), start=Decimal(0))
    return f"{format_usd(total)} for {count}"


def _crop_box(bbox: Sequence[float], *, context: PageContext) -> list[float]:
    """Choose the part of the page to cut a figure's image from.

    The figure box grows by `rendering.RENDERING_SETTINGS.crop_margin_pt` on each side
    and kept inside the page.

    Parameters
    ----------
    bbox
        The figure's box in points on the displayed page.
    context
        The page's context, for its size.

    Returns
    -------
    list[float]
        The widened box, or the whole page when the box has no width or height, as a
        box given outside the page has once it is kept inside it.

    Examples
    --------
    A box near the page's left edge reaches 12 points out on the other sides:

    >>> context = PageContext.model_construct(height_pt=792.0, width_pt=612.0)
    >>> _crop_box([5.0, 100.0, 300.0, 400.0], context=context)
    [0.0, 88.0, 312.0, 412.0]
    """

    if not (bbox[2] > bbox[0] and bbox[3] > bbox[1]):
        return [0.0, 0.0, context.width_pt, context.height_pt]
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
        recipe = _render_sha256(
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
    *, page: PageFile, records: Sequence[_Review], survey: PdfSurvey
) -> bool:
    """Check the selected reading without opening the PDF or drawing sheets."""

    if (
        not records
        or not isinstance(records[0], _Producer)
        or _damage(page)
        or not _grids_checked(page)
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
        or inputs.recover_obscured != publication.authorized()
    ):
        return False
    source = _Source(
        page=page, producer=records[0], review=records[1] if len(records) > 1 else None
    )
    evidence = publication.page_prompts().get(page.page_index)
    if evidence is not None and evidence.published == page:
        return True
    if inputs.prompt_version != PROMPT_VERSION:
        return False
    plan = _replay(
        evidence=None,
        inputs=inputs,
        source=source,
        verify=page.verification is not None,
    )
    return plan.saved == page


def _damage(page_file: PageFile) -> str | None:
    """Check the page format independently of its replaceable images."""

    name = _page_file_name(page_file.page_index)
    found_major = page_file.schema_version.split(".", maxsplit=1)[0]
    major = PAGE_SCHEMA_VERSION.split(".", maxsplit=1)[0]
    if found_major != major:
        return (
            f"{name} has schema version {page_file.schema_version}; this pydelity "
            f"reads version {major}.x"
        )
    return None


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
        for neighbor in page.neighbors
    ]
    evidence = publication.page_prompts()[page_index]
    page_text = evidence.text
    inputs = page.inputs
    supplement = None
    if inputs.recover_obscured:
        checked = publication.page_prompts()[page_index].supplement_checked
        # Preflight keeps no pixels. Only a present view needs a second render.
        if not checked or inputs.supplement.status == "present":
            metadata, supplement = await run.worker.supplement(
                page_index=page_index, rotation=context.rotation
            )
            if checked and metadata != inputs.supplement:
                raise PdfError(
                    f"The supplementary view for page {page_index + 1} changed "
                    "during extraction. Run again to recheck the page."
                )._for_display()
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

    if page.producer is not None and evidence.visible != _shown(page_input):
        raise PdfError(
            f"The visible images for page {page_index + 1} changed before review. "
            "Run again to recheck the page."
        )._for_display()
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
            evidence=evidence,
            extracted=extracted,
            inputs=inputs,
            page=page_input,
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
    evidence.published = page_file
    await _write_page(page_file, context=context, run=run)
    evidence.plan = replace(
        page,
        fingerprint=page_file.fingerprint,
        inputs=inputs,
        producer=None,
        saved=page_file,
    )

    logger.info(
        "Page {number} (index {index}): {items} items, {issues} review issues, "
        "{outcome}; {cost}",
        cost=_cost_of_page(page_index=page_index, run=run),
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
    checked, options = _field_values(field)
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
        caption_of_page=_caption_page(context=context, item=item),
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


def _marked(overlays: Overlays) -> list[_ImagePart | _TextPart]:
    """Bind the legend and each sheet to its own position."""

    return [
        _TextPart(kind="legend", sha256=fingerprint(overlays.legend)),
        *[_view(image=image, kind="sheet") for image in overlays.sheets],
    ]


async def _measure_views(
    *,
    evidence: "PageEvidence",
    inputs: PageInputs,
    verify: bool,
    views: dict[tuple[int, Angle], tuple[UprightImage, _ImagePart]],
    worker: PdfWorker,
) -> None:
    """Compare the ordinary images and, for an enabled review, the submitted sheets."""

    source = evidence.source
    if source is None:
        return
    context = inputs.context
    target = (context.page_index, context.rotation)
    needed = {target, *((n.page_index, n.rotation) for n in inputs.neighbors)}
    # Retain at most the current neighborhood and only ordinary visible views.
    for old in views.keys() - needed:
        del views[old]
    for index, rotation in sorted(needed - views.keys()):
        image = await worker.page_image(page_index=index, rotation=rotation)
        views[index, rotation] = (image, _view(image))
    evidence.visible = [views[key][1] for key in sorted(needed)]
    if (
        verify
        and source.review is not None
        and source._visible() == evidence.visible
        and inputs.supplement == source.page.inputs.supplement
    ):
        sheets = await worker.call(
            lambda _: mark_proposals(
                answer=source.page.original.answer, image=views[target][0]
            )
        )
        evidence.marked = _marked(sheets)
        evidence.plan = _replay(
            evidence=evidence, inputs=inputs, source=source, verify=verify
        )
        if evidence.plan.producer is not None:
            evidence.overlays = sheets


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


def _page_file_name(page_index: int) -> str:
    """Name a page's page file relative to the output folder.

    Parameters
    ----------
    page_index
        The page (0-based).

    Returns
    -------
    str
        Such as ``pages/0003.json``.
    """

    return f"{PAGES_FOLDER_NAME}/{page_index:04d}.json"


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


def _pending_crops(*, folder: Path, page: PageFile) -> dict[str, _Crop]:
    """Identify missing or stale images without rendering or changing the page."""

    return {
        name: crop
        for name, crop in _crops(page).items()
        if not publication._image_matches(
            folder=folder,
            name=name,
            parent=_page_file_name(page.page_index),
            recipe=crop.recipe,
        )
    }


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

    Returns
    -------
    list[float]
        The box in points, inside the page; the whole page when the answer's box
        does not have four values, which the checks report.
    """

    if not valid:
        return [0.0, 0.0, round(context.width_pt, 2), round(context.height_pt, 2)]
    return grid_box_to_points(
        box,
        height_pt=context.height_pt,
        rotation=context.rotation,
        width_pt=context.width_pt,
    )


def _preview_pages(*, folder: Path, pages: Sequence["PlannedPage"]) -> None:
    """Check local page writes without drawing crops or publishing anything."""

    for planned in pages:
        page = planned.saved
        if page is None:
            continue
        owner = _page_file_name(page.page_index)
        pending = _pending_crops(folder=folder, page=page)
        if planned.rewrite:
            publication._check_image_writes(
                [folder / owner, *(folder / name for name in pending)]
            )
        elif pending:
            for name in pending:
                publication._crop_owner(folder=folder, name=name, page=owner)
            publication._check_image_writes(folder / name for name in pending)
        publication._preview_page(page=page, path=folder / owner)


def _producer_record(
    *, evidence: "PageEvidence | None", inputs: PageInputs, source: _Source
) -> _Producer | None:
    """Compare only the request and evidence used by the extractor."""

    saved = source.page.inputs
    if (
        source.producer is None
        or inputs.neighbors != saved.neighbors
        or inputs.context.rotation != saved.context.rotation
        or inputs.prompt_version != saved.prompt_version
        or inputs.supplement != saved.supplement
        or inputs.recover_obscured != saved.recover_obscured
        or inputs.recover_obscured == (inputs.supplement.status == "off")
    ):
        return None
    if evidence is not None:
        if evidence.visible != source._visible():
            return None
        if inputs.supplement.status == "failed" and not evidence.supplement_checked:
            return None
    prompts = extract_page(
        context=inputs.context,
        guide=evidence.guide if evidence is not None else source._guide(),
    )
    if llm._page_matches(inputs=inputs, prompts=prompts, record=source.producer):
        return source.producer
    return None


def _replay(
    *,
    evidence: "PageEvidence | None",
    inputs: PageInputs,
    source: _Source | None,
    verify: bool,
) -> "PlannedPage":
    """Apply the live checks before assigning item IDs or accepting a correction."""

    pending = PlannedPage(
        fingerprint=page_fingerprint(inputs),
        inputs=inputs,
        neighbors=inputs.neighbors,
        saved=None,
    )
    if source is None:
        return pending
    record = _producer_record(evidence=evidence, inputs=inputs, source=source)
    target = llm._target_image(inputs=inputs, record=record) if record else None
    if record is None or target is None:
        return pending
    saved = source.page
    # Crops have independent recipes. Keep the original rendering metadata.
    inputs = inputs.model_copy(update={"rendering": saved.inputs.rendering})
    context = inputs.context
    original = saved.original
    text = evidence.text if evidence is not None else None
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
    review_matches = _review_inputs(
        differences=differences,
        evidence=evidence,
        inputs=inputs,
        original=producer,
        source=source,
    )

    def check(
        *, answer: PageAnswer, attempts: int, correction: bool
    ) -> list[ExtractionCheckResult]:
        """Use the current failures for the original or check the full correction."""

        found = (
            validators.run_checks(answer=answer, context=context, page_text=text)
            if correction
            else failures
        )
        return check_results(attempts=attempts, failures=found)

    selected = _select_answer(
        check=check,
        check_retries=inputs.settings.check_retries,
        exhausted_strict=record.exhausted_strict,
        original=original,
        require_review=verify,
        review=saved.verification,
        review_matches=review_matches,
    )
    if selected.jobs == ("reviewer",):
        current = mark_kept(failures=failures, saved=original.checks)
        return replace(
            pending,
            differences=differences,
            producer=replace(producer, failures=current),
        )
    if selected.answer is None or selected.attempts is None:
        return pending
    reviewed = (
        PageVerification.model_validate(selected.verification)
        if selected.verification is not None
        else None
    )
    if evidence is None and reviewed != saved.verification:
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


async def _restore_crops(
    *, folder: Path, pages: Sequence["PlannedPage"], pdf: PdfInfo
) -> None:
    """Restore proven figures on selected pages without opening a model client."""

    pending = []
    for planned in pages:
        page = planned.saved
        if page is None:
            continue
        evidence = publication.page_prompts()[page.page_index]
        evidence.published = page
        if planned.rewrite:
            await _rewrite(folder=folder, page=page, pdf=pdf)
            evidence.plan = replace(planned, rewrite=False)
        for name, crop in _pending_crops(folder=folder, page=page).items():
            owner = _page_file_name(page.page_index)
            publication._crop_owner(folder=folder, name=name, page=owner)
            pending.append((page, name, crop))
    if not pending:
        return

    publication._check_image_writes(folder / name for _, name, _ in pending)
    (folder / FIGURES_FOLDER_NAME).mkdir(exist_ok=True, parents=True)
    async with PdfWorker(digest=pdf.sha256, path=pdf.path) as worker:
        for page, name, crop in pending:
            data = await worker.crop(
                box_pt=crop.box, page_index=page.page_index, rotation=page.rotation
            )
            publication._write_image(
                data=data,
                page=_page_file_name(page.page_index),
                path=folder / name,
                recipe=crop.recipe,
            )


def _review_inputs(
    *,
    evidence: "PageEvidence | None",
    inputs: PageInputs,
    original: ModelPage,
    source: _Source,
    differences: dict[ExtractionHintName, list[CheckFailure]] | None,
) -> bool:
    """Match the actual proposal, checks, differences and marked sheets."""

    record = source.review
    if (
        record is None
        or source.page.verification is None
        or source.page.inputs.prompt_version != inputs.prompt_version
        or source.page.inputs.supplement != inputs.supplement
        or source.page.inputs.neighbors != inputs.neighbors
        or source.page.rotation != inputs.context.rotation
    ):
        return False
    parts = record.evidence.parts
    visible = evidence.visible if evidence is not None else source._visible()
    if [
        p for p in parts if isinstance(p, _ImagePart) and p.kind == "visible"
    ] != visible:
        return False
    if (
        evidence is not None
        and evidence.marked is not None
        and evidence.marked != [p for p in parts if p.kind in {"legend", "sheet"}]
    ):
        return False
    shown = next(
        (p for p in parts if isinstance(p, _TextPart) and p.kind == "differences"), None
    )
    if shown is None:
        return False
    prompts = verify_page(
        answer=original.answer,
        context=inputs.context,
        differences=differences if differences is not None else shown,
        failures=original.failures,
        guide=evidence.guide if evidence is not None else source._guide(),
    )
    return llm._review_matches(
        answer=original.answer, inputs=inputs, prompts=prompts, record=record
    )


async def _rewrite(*, folder: Path, page: PageFile, pdf: PdfInfo) -> None:
    """Replace local page fields and only the crops whose recipe changed."""

    path = folder / _page_file_name(page.page_index)
    pending = _pending_crops(folder=folder, page=page)
    if pending:
        publication._check_image_writes([path, *(folder / name for name in pending)])
        (folder / FIGURES_FOLDER_NAME).mkdir(exist_ok=True, parents=True)
        async with PdfWorker(digest=pdf.sha256, path=pdf.path) as worker:
            for name, crop in pending.items():
                data = await worker.crop(
                    box_pt=crop.box, page_index=page.page_index, rotation=page.rotation
                )
                publication._write_image(
                    data=data, path=folder / name, recipe=crop.recipe
                )
    write_model_atomic(model=page, path=path)
    publication._remove_old_crops(folder=folder, page_index=page.page_index)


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


def _saved_page(*, folder: Path, index: int) -> _Source | None:
    """Keep each matching record from an intact, owned page."""

    candidate = publication._page_candidate(folder / _page_file_name(index))
    if candidate is None:
        return None
    saved, records = candidate
    if _damage(saved) or not any(records):
        return None
    return _Source(
        page=saved,
        producer=records[0] if isinstance(records[0], _Producer) else None,
        review=records[1] if len(records) > 1 else None,
    )


def _shown(page: PageInput) -> list[_ImagePart]:
    """Return the actual visible views in page order."""

    views = {
        neighbor.neighbor.page_index: _view(neighbor.image)
        for neighbor in page.neighbors
    }
    views[page.context.page_index] = _view(page.image)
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
    evidence: "PageEvidence",
    extracted: ModelPage,
    inputs: PageInputs,
    page: PageInput,
    run: _StepRun,
) -> ModelVerdict | None:
    """Recheck a saved verdict on the actual proposal even with review off."""

    source = evidence.source
    evidence.visible = _shown(page)
    overlays = evidence.overlays
    evidence.overlays = None
    if run.model.verify:
        if overlays is None:
            overlays = await run.worker.call(
                lambda _: mark_proposals(answer=extracted.answer, image=page.image)
            )
        evidence.marked = _marked(overlays)

    if (
        source is not None
        and source.page.verification is not None
        and _review_inputs(
            differences=differences,
            evidence=evidence,
            inputs=inputs,
            original=extracted,
            source=source,
        )
    ):
        review = source.page.verification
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


def _view(
    image: UprightImage, *, kind: Literal["sheet", "visible"] = "visible"
) -> _ImagePart:
    """Measure the same bytes the image adapter receives."""

    return _ImagePart(
        height_px=image.height_px,
        kind=kind,
        sha256="sha256:" + hashlib.sha256(image.data).hexdigest(),
        width_px=image.width_px,
    )


async def _write_page(
    page_file: PageFile, *, context: PageContext, run: _StepRun
) -> None:
    """Write a page's figure crops, then its page file, then remove its old crops.

    Every file is written atomically, so a run stopped at any point leaves no
    partly written file, and a page file is written only after the crops it names.

    Parameters
    ----------
    page_file
        The page file.
    context
        The page's context, for cutting the crops.
    run
        The step's shared state.
    """

    crops = _crops(page_file)
    page_path = run.output_folder / _page_file_name(page_file.page_index)
    if crops:
        publication._check_image_writes(
            [page_path, *(run.output_folder / name for name in crops)]
        )
    for name, crop in crops.items():
        data = await run.worker.crop(
            box_pt=crop.box,
            page_index=page_file.page_index,
            rotation=context.rotation,
        )
        publication._write_image(
            data=data, path=run.output_folder / name, recipe=crop.recipe
        )

    write_model_atomic(model=page_file, path=page_path)

    for old in publication._remove_old_crops(
        folder=run.output_folder, page_index=page_file.page_index
    ):
        logger.debug("Removed {path}, which the page no longer has", path=old)


@dataclass
class PageEvidence:
    """Keep evidence identities and sizes for one call.

    Only a local render sets ``supplement_checked``. An estimate can use saved
    metadata for pricing, but cannot confirm a previous failure.
    """

    guide: Sequence[str] = field(repr=False)
    hints_sha256: str
    source: _Source | None = field(repr=False)
    supplement: Supplement
    supplement_checked: bool
    text: PageText = field(repr=False)
    marked: list[_TextPart | _ImagePart] | None = None
    overlays: Overlays | None = field(default=None, repr=False)
    plan: "PlannedPage | None" = field(default=None, repr=False)
    published: PageFile | None = field(default=None, repr=False)
    visible: list[_ImagePart] = field(default_factory=list)


@dataclass(frozen=True)
class PlannedPage:
    """A selected page: what its extraction depends on, and its page file if reused.

    Attributes
    ----------
    fingerprint
        The fingerprint of ``inputs``.
    inputs
        What the page's extraction depends on, its context included.
    neighbors
        Up to the context's ``neighbor_pages`` pages before the page and as many
        after it, where the PDF has them, in page order, which the page's requests
        show for context. Their order and rotations are part of the fingerprint.
    saved
        The rebuilt page, or ``None`` when a model request remains.
    differences
        The original's current hint comparison for a pending review.
    producer
        A checked original that only needs review.
    rewrite
        Whether to publish a local change without making a request.
    """

    fingerprint: str
    inputs: PageInputs
    neighbors: list[Neighbor]
    saved: PageFile | None
    differences: dict[ExtractionHintName, list[CheckFailure]] | None = field(
        default=None, repr=False
    )
    producer: ModelPage | None = field(default=None, repr=False)
    rewrite: bool = False

    @property
    def _stored(self) -> PageFile | None:
        """Return the reading already on disk, subject to file and crop checks."""

        return None if self.rewrite else self.saved

    @property
    def page_index(self) -> int:
        """The page (0-based)."""

        return self.inputs.context.page_index


async def extract_pages(
    *,
    model: StepModel,
    on_written: Callable[[PageFile], None] | None = None,
    output_folder: Path,
    pages: Sequence[PlannedPage],
    pdf_path: Path,
) -> list[PageFile]:
    """Extract the planned pages that have no page file to reuse.

    The ``pages/`` and ``figures/`` folders are created if needed, and temporary
    files that an interrupted write left in them are removed first. At most
    ``advanced.extraction.concurrent_pages`` pages are extracted at once. When a page
    fails, the pages still running are canceled, no other page starts, and its
    error is raised; page files already written stay valid.

    Parameters
    ----------
    model
        The step's model and settings, from
        `pydelity.providers.factory.build_model`.
    on_written
        Called with each new page file once it is written, so a caller can count
        the pages done even when a later page fails.
    output_folder
        The output folder.
    pages
        The selected pages, from `plan_pages`.
    pdf_path
        The PDF.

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
    PdfError
        If a supplementary view changes between planning and extraction.
    ProviderError
        If a request fails after the provider retries.
    """

    for folder in (
        output_folder / PAGES_FOLDER_NAME,
        output_folder / FIGURES_FOLDER_NAME,
    ):
        publication._check_destination(folder)
        folder.mkdir(exist_ok=True, parents=True)
        for leftover in remove_stale_temp_files(folder):
            logger.debug("Removed {path}, left by an interrupted write", path=leftover)

    to_extract = [page for page in pages if page.saved is None]
    extracted: dict[int, PageFile] = {}
    if to_extract:
        limit = asyncio.Semaphore(model.settings.concurrent_pages)
        digest = to_extract[0].inputs.pdf_sha256
        async with PdfWorker(pdf_path, digest=digest) as worker:
            run = _StepRun(
                entries_before=len(
                    read_ledger(
                        publication.root(output_folder) / LEDGER_FILE_NAME
                    ).entries
                ),
                model=model,
                output_folder=output_folder,
                worker=worker,
            )

            async def limited(page: PlannedPage) -> None:
                """Extract a page once fewer than the limit are running."""

                async with limit:
                    page_file = await _extract_page(page, run=run)
                extracted[page.page_index] = page_file
                if on_written is not None:
                    on_written(page_file)

            try:
                async with asyncio.TaskGroup() as group:
                    for page in to_extract:
                        group.create_task(limited(page))
            except ExceptionGroup as errors:
                # The task group cancels the other pages after the first error, which
                # is the one the step reports.
                first = errors.exceptions[0]
                raise first from first.__cause__

    return [
        page.saved if page.saved is not None else extracted[page.page_index]
        for page in pages
    ]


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


def page_file_path(*, output_folder: Path, page_index: int) -> Path:
    """Return the path of a page's page file.

    Parameters
    ----------
    output_folder
        The output folder.
    page_index
        The page (0-based).

    Returns
    -------
    Path
        ``<output folder>/pages/<NNNN>.json``, with the page index in four or more
        digits.
    """

    return output_folder / _page_file_name(page_index)


def page_fingerprint(inputs: PageInputs) -> str:
    """Return the fingerprint of what a page's extraction depends on.

    Parameters
    ----------
    inputs
        The page's inputs.

    Returns
    -------
    str
        The ``sha256:`` fingerprint of the inputs and the page file's schema
        version.
    """

    return prompt_hash(
        PAGE_SCHEMA_VERSION,
        inputs.model_dump(
            exclude={"rendering": {"crop_dpi", "crop_margin_pt"}}, mode="json"
        ),
        _page_visibility_sha256(),
    )


def page_inputs(*, config: Config, page_index: int, survey: PdfSurvey) -> PageInputs:
    """Collect what a page's extraction with these settings depends on.

    Parameters
    ----------
    config
        The run's settings.
    page_index
        The page (0-based), which must be in the PDF.
    survey
        The survey, which also identifies the PDF.

    Returns
    -------
    PageInputs
        The inputs, as stored in the page file.
    """

    settings = config.advanced.extraction
    context = page_context(config=config, page_index=page_index, survey=survey)
    evidence = publication.page_prompts()[page_index]
    return PageInputs(
        context=context,
        hints_sha256=evidence.hints_sha256,
        neighbors=_neighbors(context=context, survey=survey),
        recover_obscured=publication.authorized(),
        supplement=evidence.supplement,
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


def plan_pages(
    *,
    config: Config,
    output_folder: Path,
    page_indexes: Sequence[int],
    quiet: bool = False,
    survey: PdfSurvey,
) -> list[PlannedPage]:
    """Decide which selected pages to extract and which page files to reuse.

    A page file is reused when it is valid, its fingerprint matches the page's
    inputs, ``overwrite`` is not set, and it holds a verifier's review or page
    extraction's verifier is off. A failed supplementary view requires the same
    failure on a local recheck. A damaged page file gives a warning, and the plan
    is logged. Each planned page also names the pages before and after it that its
    requests show for context, up to ``advanced.extraction.neighbor_pages`` on each
    side, where the PDF has them.

    Parameters
    ----------
    config
        The run's settings.
    output_folder
        The output folder.
    page_indexes
        The selected pages (0-based), in page order.
    quiet
        Whether to plan without the warnings and the log line, as an estimate does.
    survey
        The survey.

    Returns
    -------
    list[PlannedPage]
        One entry per selected page, in the order of ``page_indexes``.
    """

    planned = []
    for page_index in page_indexes:
        evidence = publication.page_prompts()[page_index]
        if evidence.plan is None:
            inputs = page_inputs(config=config, page_index=page_index, survey=survey)
            evidence.plan = _replay(
                evidence=evidence,
                inputs=inputs,
                source=evidence.source,
                verify=config.verify_extraction,
            )
        if (
            evidence.source is None
            and not quiet
            and publication.damaged(output_folder / _page_file_name(page_index))
        ):
            loaded = load_model(
                model_type=PageFile,
                path=output_folder / _page_file_name(page_index),
            )
            detail = loaded.damage or f"The saved page {page_index + 1} is damaged"
            warn(
                f"{detail}. Pydelity is extracting page {page_index + 1} "
                f"(index {page_index}) again",
                code="damaged_output",
                details={"file": _page_file_name(page_index)},
            )
        if (
            evidence.source
            and not quiet
            and evidence.source.page.verification is None
            and config.verify_extraction
        ):
            logger.info(
                "Page {number} (index {index}): no verifier reviewed its "
                "page file, so the page is extracted again with the verifier",
                index=page_index,
                number=page_index + 1,
            )
        if evidence.supplement.status == "failed" and evidence.plan.saved and not quiet:
            logger.warning(
                "Supplementary view still unavailable for page {page}. "
                "Reusing the reading of the visible page.",
                page=page_index + 1,
            )
        planned.append(evidence.plan)

    reused = sum(page.saved is not None for page in planned)
    if quiet:
        return planned
    logger.info(
        "Page extraction: {selected} selected, {reused} reused, {extract} to extract",
        extract=len(planned) - reused,
        reused=reused,
        selected=f"{len(planned)} page" + ("" if len(planned) == 1 else "s"),
    )
    return planned


async def prepare_prompts(*, config: Config, execute: bool, survey: PdfSurvey) -> None:
    """Check filtered hints and ordinary views before planning.

    An estimate uses only the bound metadata for any supplementary view.
    """

    prompts = publication.page_prompts()
    views: dict[tuple[int, Angle], tuple[UprightImage, _ImagePart]] = {}
    authorized = publication.authorized()
    async with PdfWorker(config.pdf, digest=survey.inputs.pdf_sha256) as worker:
        for index in range(len(survey.facts.pages)):
            context = page_context(config=config, page_index=index, survey=survey)
            text = await worker.call(partial(read_page_text, context=context))
            source = (
                None
                if config.overwrite
                else _saved_page(folder=config.output_folder, index=index)
            )
            extra = Supplement(height_px=None, sha256=None, status="off", width_px=None)
            checked = False
            if authorized:
                if source is None:
                    extra = extra.model_copy(update={"status": "failed"})
                elif execute:
                    extra, _ = await worker.supplement(
                        page_index=index, rotation=context.rotation
                    )
                    checked = True
                else:
                    extra = source.page.inputs.supplement
            evidence = PageEvidence(
                guide=guide_lines(context=context, page_text=text),
                hints_sha256=prompt_hash(text),
                source=source,
                supplement=extra,
                supplement_checked=checked,
                text=text,
            )
            prompts[index] = evidence
            if source is not None:
                inputs = page_inputs(config=config, page_index=index, survey=survey)
                await _measure_views(
                    evidence=evidence,
                    inputs=inputs,
                    verify=config.verify_extraction,
                    views=views,
                    worker=worker,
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
        The pages to extract, from `plan_pages`.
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
        guide = publication.page_prompts()[context.page_index].guide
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
            verifier_chars = _review_size(context=context, guide=guide)

        # Both messages already include the filtered guide.
        added = sum(
            len(neighbor_label(neighbor, context=context))
            for neighbor in page.neighbors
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
                images=1 + len(page.neighbors) + int(extra),
                marked_chars=_MARKED_CHARS,
                text_chars=text.chars,
                review_only=page.producer is not None,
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
    if publication.authorized():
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
                images=1 + len(neighbors) + int(publication.authorized()),
                marked_chars=_MARKED_CHARS,
                text_chars=text.chars,
                verifier_chars=verifier + shared,
            )
        )
    return sizes
