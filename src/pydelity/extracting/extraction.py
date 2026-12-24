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

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from functools import partial
from importlib.metadata import version
from pathlib import Path

# Third Party Library
from loguru import logger
from pydantic import TypeAdapter

# Package Library
from pydelity.config.schemas import Config, is_language_tag, standard_language_tag
from pydelity.costs.budget import PageRequestSize, format_usd
from pydelity.costs.ledger import LEDGER_FILE_NAME, read_ledger
from pydelity.errors import OutputError, PdfError
from pydelity.extracting import rendering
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
    LEGEND_HEADER,
    SHEET_LABEL,
    mark_proposals,
)
from pydelity.extracting.prompts import (
    PROMPT_VERSION,
    SUPPLEMENT,
    VISIBLE_TARGET,
    extract_page,
    neighbor_label,
    verify_page,
)
from pydelity.extracting.readings import resolve_readings
from pydelity.extracting.rendering import (
    PdfWorker,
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
from pydelity.review import CheckFailure, ExtractionCheckName, ReviewIssue
from pydelity.schema_versions import PAGE_SCHEMA_VERSION
from pydelity.styles import parse_fill, runs_from_pieces
from pydelity.surveying.schemas import Angle, Facts, PdfSurvey, TextFacts
from pydelity.surveying.validators import covering_range
from pydelity.utils.coroutines import warn
from pydelity.utils.files import (
    load_model,
    remove_stale_temp_files,
    write_model_atomic,
)
from pydelity.utils.fingerprints import prompt_hash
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


def _evidence(
    *,
    context: PageContext,
    metadata: Supplement,
    neighbors: Sequence[Neighbor],
    supplement_checked: bool,
    text: PageText,
) -> "PageEvidence":
    """Fingerprint only the hints that can be used on this page."""
    guide = guide_lines(text, context=context)
    authorized = publication.authorized()
    return PageEvidence(
        hints_sha256=prompt_hash(text),
        prompt=prompt_hash(
            extract_page(context, guide=guide),
            verify_page(
                context,
                answer=PageAnswer(column_order=None, containers=[], items=[]),
                differences={},
                failures={},
                guide=guide,
            ),
            LEGEND_HEADER,
            SHEET_LABEL,
            [neighbor_label(neighbor, context=context) for neighbor in neighbors],
            [VISIBLE_TARGET, SUPPLEMENT] if authorized else [],
        ),
        guide_chars=sum(
            len(json.dumps(line, ensure_ascii=False)) + 1 for line in guide
        ),
        supplement=metadata,
        supplement_checked=supplement_checked,
    )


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
    page_text = await run.worker.call(
        lambda document: read_page_text(document, context=context)
    )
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
    if prompt_hash(page_text) != inputs.hints_sha256:
        evidence = _evidence(
            context=context,
            metadata=inputs.supplement,
            neighbors=inputs.neighbors,
            supplement_checked=inputs.recover_obscured,
            text=page_text,
        )
        publication.page_prompts()[page_index] = evidence
        inputs = inputs.model_copy(update={"hints_sha256": evidence.hints_sha256})
    fingerprint = page_fingerprint(inputs)
    page_input = PageInput(
        context=context,
        image=image,
        neighbors=neighbors,
        page_text=page_text,
        supplement=supplement,
    )

    extracted = await ask_extractor(model=run.model, page=page_input)
    original = _original(extracted)
    publication.remember(key=fingerprint, original=original)
    verified = None
    if run.model.verify:
        verified = await ask_verifier(
            answer=extracted.answer,
            differences=compare_with_hints(extracted.answer, context, page_text),
            failures=extracted.failures,
            model=run.model,
            overlays=await run.worker.call(
                lambda _: mark_proposals(answer=extracted.answer, image=image)
            ),
            page=page_input,
        )
    kept = _kept_answer(extracted=extracted, verified=verified)

    built = _page_items(kept.answer, context)
    checks = check_results(kept.failures, attempts=kept.attempts)
    hints = hint_results(compare_with_hints(kept.answer, context, page_text))
    page_file = PageFile(
        checks=checks,
        column_order=kept.answer.column_order,
        containers=built.containers,
        extracted_at=datetime.now(UTC),
        fingerprint=fingerprint,
        height_pt=context.height_pt,
        hints=hints,
        image=PageImageSize(height_px=image.height_px, width_px=image.width_px),
        inputs=inputs,
        issues=_page_issues(
            built=built, checks=checks, context=context, hints=hints, kept=kept
        ),
        items=built.items,
        original=original,
        page_index=page_index,
        page_number=page_index + 1,
        pydelity_version=version("pydelity"),
        rotation=context.rotation,
        schema_version=PAGE_SCHEMA_VERSION,
        text_comparison=comparison_status(kept.answer, context, page_text.lines),
        verification=kept.verification,
        width_pt=context.width_pt,
        writing_direction=context.writing_direction,
    )
    await _write_page(page_file, context=context, run=run)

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

    context = page.inputs.context
    review = page.verification
    answer = (
        review.verdict.corrected
        if review is not None and review.correction_applied
        else page.original.answer
    )
    if answer is None or context.rotation != page.rotation:
        raise OutputError("Cannot verify the figure source.")._for_display()
    if not any(item.figure for item in answer.items) and not any(
        item.figure for item in page.items
    ):
        return {}

    def geometry(items: Sequence[Item]) -> list[tuple[str, list[float], str | None]]:
        """Include names and boxes so a page cannot redirect a crop."""

        return [
            (item.id, item.bbox, item.figure.crop)
            for item in items
            if item.figure is not None
        ]

    if geometry(_page_items(answer=answer, context=context).items) != geometry(
        page.items
    ):
        raise OutputError(
            "The figure boxes differ from the kept answer."
        )._for_display()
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


async def _restore_crops(
    *, folder: Path, pages: Sequence["PlannedPage"], pdf: PdfInfo
) -> None:
    """Restore proven figures on selected pages without opening a model client."""

    pending = []
    for planned in pages:
        page = planned.saved
        if page is None:
            continue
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


def _reusable_page(
    saved: PageFile | None,
    *,
    config: Config,
    evidence: "PageEvidence",
    expected: str,
    quiet: bool,
) -> PageFile | None:
    """Return a page's saved page file when it can be reused.

    It can be reused when its fingerprint matches, ``overwrite`` is not set, and it
    holds a verifier's review or page extraction's verifier is off. So a page
    extracted without the verifier is extracted again once the verifier is turned
    on, while a page the verifier reviewed is still reused after it is turned off.

    Parameters
    ----------
    saved
        The page's valid page file, or ``None`` when it has none.
    config
        The run's settings.
    evidence
        This call's evidence. Only an authorized local check can confirm that a
        failed supplementary view is still unavailable.
    expected
        The fingerprint of the page's current inputs.
    quiet
        Whether to leave out the log line for a page file passed over only because
        no verifier reviewed it.

    Returns
    -------
    PageFile | None
        The page file to reuse, or ``None`` when the page is to be extracted.
    """

    if (
        saved is None
        or saved.fingerprint != expected
        or saved.inputs.recover_obscured != publication.authorized()
        or page_fingerprint(saved.inputs) != expected
        or config.overwrite
        or saved.inputs.supplement != evidence.supplement
        or (evidence.supplement.status == "failed" and not evidence.supplement_checked)
    ):
        return None
    if saved.verification is None and config.verify_extraction:
        if not quiet:
            logger.info(
                "Page {number} (index {index}): no verifier reviewed its page file, so "
                "the page is extracted again with the verifier",
                index=saved.page_index,
                number=saved.page_index + 1,
            )
        return None
    if not quiet and evidence.supplement.status == "failed":
        logger.warning(
            "Supplementary view still unavailable for page {page}. "
            "Reusing the reading of the visible page.",
            page=saved.page_index + 1,
        )
    return saved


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


def _saved_page(
    *, output_folder: Path, page_index: int, quiet: bool
) -> PageFile | None:
    """Load a page's page file, warning when it is damaged.

    Parameters
    ----------
    output_folder
        The output folder.
    page_index
        The page (0-based).
    quiet
        Whether to leave out the warning.

    Returns
    -------
    PageFile | None
        The page file, or ``None`` when it is absent or damaged.
    """

    name = _page_file_name(page_index)
    loaded = load_model(model_type=PageFile, path=output_folder / name)
    damage = loaded.damage
    if loaded.model is not None:
        damage = _damage(loaded.model)
    if damage is not None and not quiet:
        warn(
            f"{damage}; extracting page {page_index + 1} (index {page_index}) again",
            code="damaged_output",
            details={"file": name},
        )
    return None if damage is not None else loaded.model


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


@dataclass(frozen=True)
class PageEvidence:
    """Keep evidence identities and sizes for one call.

    Only a local render sets ``supplement_checked``. An estimate can use saved
    metadata for pricing, but cannot confirm a previous failure.
    """

    guide_chars: int
    hints_sha256: str
    prompt: str
    supplement: Supplement
    supplement_checked: bool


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
        The page file to reuse, or ``None`` when the page is to be extracted.
    """

    fingerprint: str
    inputs: PageInputs
    neighbors: list[Neighbor]
    saved: PageFile | None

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


def page_context(*, config: Config, page_index: int, survey: PdfSurvey) -> PageContext:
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
        The run's settings, for page extraction's instructions and how many
        neighboring pages its requests show.
    page_index
        The page (0-based), which must be in the PDF.
    survey
        The survey, with its profile, its proposal and the facts it used.

    Returns
    -------
    PageContext
        The page's context.
    """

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
        instructions=config.advanced.extraction.instructions,
        labels=profile.labels,
        languages=profile.languages,
        neighbor_pages=config.advanced.extraction.neighbor_pages,
        page_count=page_count,
        page_index=page_index,
        repeated_lines=repeated_lines,
        rotation=_rotation(page_index=page_index, survey=survey),
        rotation_attribute=page.rotation_attribute,
        spelling_guide=config.advanced.extraction.spelling_guide,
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

    return publication.request(
        inputs=inputs.model_dump(
            exclude={"rendering": {"crop_dpi", "crop_margin_pt"}}, mode="json"
        )
        | {
            "schema_version": PAGE_SCHEMA_VERSION,
            "recover_obscured": publication.authorized(),
        },
        prompt=publication.page_prompts()[inputs.context.page_index].prompt,
        visibility_sha256=_page_visibility_sha256(),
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
        inputs = page_inputs(config=config, page_index=page_index, survey=survey)
        expected = page_fingerprint(inputs)
        saved = _saved_page(
            output_folder=output_folder, page_index=page_index, quiet=quiet
        )
        reusable = _reusable_page(
            saved,
            config=config,
            evidence=publication.page_prompts()[page_index],
            expected=expected,
            quiet=quiet,
        )
        planned.append(
            PlannedPage(
                fingerprint=expected,
                inputs=inputs,
                neighbors=inputs.neighbors,
                saved=reusable,
            )
        )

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
    """Preflight saved candidates only on execution. Estimates use saved identities."""

    prompts = publication.page_prompts()
    authorized = publication.authorized()
    async with PdfWorker(config.pdf, digest=survey.inputs.pdf_sha256) as worker:
        for index in range(len(survey.facts.pages)):
            context = page_context(config=config, page_index=index, survey=survey)
            text = await worker.call(partial(read_page_text, context=context))
            metadata = Supplement(
                status="off", sha256=None, height_px=None, width_px=None
            )
            checked = False
            if authorized:
                saved = _saved_page(
                    output_folder=config.output_folder, page_index=index, quiet=True
                )
                if saved is not None and not config.overwrite:
                    if execute:
                        metadata = (
                            await worker.supplement(
                                page_index=index, rotation=context.rotation
                            )
                        )[0]
                        checked = True
                    else:
                        metadata = saved.inputs.supplement
                else:
                    metadata = Supplement(
                        status="failed", sha256=None, height_px=None, width_px=None
                    )
            prompts[index] = _evidence(
                context=context,
                metadata=metadata,
                neighbors=_neighbors(context=context, survey=survey),
                supplement_checked=checked,
                text=text,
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
    # The verifier's own text, without the extraction it reviews, which the
    # estimate counts as the extractor's answer.
    empty = PageAnswer(column_order=None, containers=[], items=[])

    sizes = []
    for page in pages:
        context = page.inputs.context
        answer_format = answer_formats[context.styles]
        verdict_format = verdict_formats[context.styles]
        text = survey.facts.pages[context.page_index].text
        guide_chars = publication.page_prompts()[context.page_index].guide_chars

        # A one-line stand-in guide gives a page the guide applies to the guide's
        # rules and section heading. The page's measured text stands for its lines.
        guide = [""] if guide_chars else []
        extractor = extract_page(context, guide=guide)
        verifier = verify_page(
            context, answer=empty, differences={}, failures={}, guide=guide
        )

        # The neighbors' labels, and the spelling guide counted as the page's
        # measured text.
        added = guide_chars + sum(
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
                verifier_chars=len(verifier.system_message)
                + len(verifier.user_message)
                + added
                + verdict_format,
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
