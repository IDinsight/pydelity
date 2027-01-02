"""``report.html``, the page that shows a run's results.

It shows the run, its cost and review issues, the profile, the facts, the pages, the
page breaks, the document, the domain schema and projection. Each extracted page shows
its items and containers drawn over the page image, beside a list of its items. Other
pages show the survey's regions and the form fields. Each page break shows its two
pages with the items and containers its verdict names drawn over them, and the
verdict below. The document shows its units in reading order, each joined unit with
the pages it spans, its page furniture, containers, continuation markers and the
content left out as repeats, with each assembly issue, such as a chain that stays
split, on its unit, and the model answers it was built from, among them each window
of pages of a chain joined in windows. The domain schema shows where it came from,
the schema itself and each section of the outline with the schema node it goes to or
the reason it is left out. Projection shows the filled domain, each window's answer,
each object with the places it cites, and the coverage report: the places nothing
cites, by section and with why, the answers sent back for a verbatim string, and the
fields that answers gave different values. It is static HTML with its stylesheet
inlined, so it runs no JavaScript and loads nothing from elsewhere. Every string taken
from the PDF, the settings, the user's schema or the model is HTML-escaped.
"""

# Standard Library
import html
import json
import re

from collections import Counter, defaultdict
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

# Third Party Library
from pydantic import ValidationError

# Package Library
from pydelity.assembling.chains import unit_texts
from pydelity.assembling.schemas import (
    AnswerRecord,
    BreakDecision,
    ChainWindow,
    DocumentContainer,
    DocumentFile,
    LeftOut,
    MarkerRecord,
    Outline,
    Text,
    Unit,
    UnitCell,
    UnitEntry,
    UnitField,
    UnitFigure,
    UnitTable,
    UnresolvedFigure,
    VerifierOutcome,
    _verifier_outcome,
)
from pydelity.costs.budget import _format_accounting
from pydelity.extracting.schemas import (
    Container,
    ContainerStatus,
    Entry,
    FieldContent,
    Figure,
    Item,
    PageFile,
    PageVerification,
    Table,
    TableCell,
)
from pydelity.pipeline.current import Basis, OutputFolder
from pydelity.pipeline.schemas import RUN_FILE_NAME, RunRecord
from pydelity.projecting.schemas import (
    Citation,
    ConflictValue,
    CoverageComponent,
    CoveragePlace,
    CoverageSection,
    DomainCoverageFile,
    DomainFile,
    DomainObject,
    MergeConflict,
    UncitedReason,
    VerbatimRetry,
)
from pydelity.proposing.schemas import SchemaNotesFile
from pydelity.proposing.validators import (
    _exclusion_reason,
    _section_exclusions,
    schema_nodes,
)
from pydelity.report.images import MANIFEST_FILE_NAME
from pydelity.report.schemas import PageImage, ReportManifest
from pydelity.review import LeftBecause, ReviewIssue
from pydelity.surveying.schemas import (
    Facts,
    ItemKind,
    PageFacts,
    PdfFacts,
    PdfSurvey,
    SurveyVerification,
)
from pydelity.surveying.validators import covering_range
from pydelity.utils.files import digest
from pydelity.verifying.schemas import (
    BreakFile,
    BreakVerdict,
    BreakVerification,
    ContinuationMarker,
    ContinuingCell,
    ContinuingPiece,
)

# Assembly's name in the review issues.
_ASSEMBLY_STEP = "assembly"

# How a box's ID starts in ``document.json``. A unit's ID starts with ``u-``.
_BOX_PREFIX = "c-"

# Page-break verification's name in the review issues.
_BREAKS_STEP = "page_breaks"

# The label after a review issue whose check failure stayed on a kept answer, by why
# it stayed.
_MARK_LABELS: dict[LeftBecause, str] = {
    "model_kept": "kept as the model gave it",
    "rechecked": "found on local recheck",
    "retries_ran_out": "kept with no retries left",
}

# Projection's name in the review issues.
_PROJECTION_STEP = "projection"

# The domain schema's name in the review issues.
_SCHEMA_STEP = "schema"

# Where a domain schema came from, by its source in ``schema_notes.json``.
_SCHEMA_SOURCES = {
    "edited": "edited by you in schema_proposed.json",
    "proposed": "proposed by the model",
    "user": "yours, given with the schema setting",
}

# Translation's name in the review issues. It comes before `_STEP_TITLES` and
# `_UNIT_STEPS`, which use it.
_TRANSLATION_STEP = "translation"

# Each step's heading in the review section, by the step's name in the review issues.
_STEP_TITLES = {
    _ASSEMBLY_STEP: "Assembly",
    _BREAKS_STEP: "Page-break verification",
    "extraction": "Page extraction",
    _PROJECTION_STEP: "Projection",
    _SCHEMA_STEP: "Domain schema",
    "survey": "Survey",
    _TRANSLATION_STEP: "Translation",
}

# What a page file's text comparison status means, for the page's findings.
_TEXT_COMPARISON = {
    "compared": "yes",
    "garbled_text_layer": "no, the stored text is garbled",
    "no_text_layer": "no, the page has no stored text",
    "text_layer_mismatch": "no, the stored text shares too little with the items' text",
}

# Why the coverage report lists a place, for projection's counts.
_UNCITED_REASONS: dict[UncitedReason, str] = {
    "left_out": "left out by the notes",
    "not_placed": "no agreed placement",
    "partly_cited": "sent in a window and cited in part",
    "uncited": "sent in a window and not cited",
    "unknown_path": "placed at a path the schema lacks",
}

# The steps whose review issues are about the document's units, by their names in
# the review issues.
_UNIT_STEPS = frozenset({_ASSEMBLY_STEP, _TRANSLATION_STEP})

# The report's file name in the output folder.
REPORT_FILE_NAME = "report.html"


class _Html(str):
    """Markup built in this module, which `_table` puts in a cell as it is."""

    __slots__ = ()


def _answer_verifier_text(outcome: VerifierOutcome | None) -> str:
    """Say what assembly's verifier made of a model answer.

    Parameters
    ----------
    outcome
        The verifier's outcome on the answer, or ``None`` when no verifier ran.

    Returns
    -------
    str
        ``passed``, the problems it found and whether its correction was kept, or
        ``no verifier ran``.
    """

    if outcome is None:
        return "no verifier ran"
    if outcome.passed:
        return "passed"
    count = len(outcome.problems)
    if not count:
        return (
            "correction kept"
            if outcome.correction_applied
            else "no problem with the texts in use"
        )
    problems = f"{count} problem{'' if count == 1 else 's'}"
    if outcome.correction_applied:
        return f"found {problems} and its correction was kept"
    return f"found {problems}, listed for review"


def _answers_table(
    answers: list[AnswerRecord],
    *,
    windows: Mapping[str, list[ChainWindow]] | None = None,
) -> str:
    """List the model answers the document was built from, with the verifier's outcome.

    A chain joined in windows of pages is followed by a row for each window, with
    the window's checks and what the verifier made of its answer.

    Parameters
    ----------
    answers
        The answers, in the order ``document.json`` lists them.
    windows
        The windows of each chain answer file joined in windows, by the file's path
        relative to the output folder; none when not given.

    Returns
    -------
    str
        A ``table`` element.
    """

    rows = []
    for answer in answers:
        joined = (windows or {}).get(answer.file, [])
        failed = [str(result.name) for result in answer.checks if not result.passed]
        reviewed = any(window.verification is not None for window in joined)
        rows.append(
            [
                answer.kind,
                "" if answer.page_index is None else str(answer.page_index + 1),
                answer.target or "",
                "failed: " + ", ".join(failed) if failed else "passed",
                "in its windows below"
                if reviewed
                else _answer_verifier_text(answer.verification),
                answer.file,
            ]
        )
        for window in joined:
            first, last = window.first_page_index, window.last_page_index
            failed = [str(result.name) for result in window.checks if not result.passed]
            rows.append(
                [
                    "chain window",
                    str(first + 1),
                    f"{answer.target}, {_page_span(first, last)}",
                    "failed: " + ", ".join(failed) if failed else "passed",
                    _answer_verifier_text(_verifier_outcome(window.verification)),
                    answer.file,
                ]
            )
    return _table(
        caption=None,
        headers=["Kind", "First page", "About", "Checks", "Verifier", "Answer file"],
        rows=rows,
    )


def _answers_verifier(
    answers: list[AnswerRecord],
    *,
    windows: Mapping[str, list[ChainWindow]] | None = None,
) -> str:
    """Count what a step's verifier made of the answers a document was built from.

    A chain joined in windows of pages counts the answer of each window.

    Parameters
    ----------
    answers
        The step's answer records.
    windows
        The windows of each chain answer file joined in windows, by the file's path
        relative to the output folder; none when not given.

    Returns
    -------
    str
        Such as ``6 of 6 answers reviewed: 4 passed, 1 corrected, 1 listed for
        review``, or ``no verifier ran``.
    """

    every: list[VerifierOutcome | None] = []
    for answer in answers:
        joined = (windows or {}).get(answer.file)
        if joined:
            every += [_verifier_outcome(window.verification) for window in joined]
        else:
            every.append(answer.verification)
    outcomes = [outcome for outcome in every if outcome is not None]
    if not outcomes:
        return "no verifier ran"
    corrected = sum(outcome.correction_applied for outcome in outcomes)
    passed = sum(outcome.passed for outcome in outcomes)
    omitted = sum(
        not outcome.passed and not outcome.correction_applied and not outcome.problems
        for outcome in outcomes
    )
    listed = len(outcomes) - passed - corrected - omitted
    other = f", {omitted} with problems only in unused texts" if omitted else ""
    return (
        f"{len(outcomes)} of {len(every)} answers reviewed: {passed} passed, "
        f"{corrected} corrected, {listed} listed for review{other}"
    )


def _box(*, bbox: Sequence[float], kind: str, label: str, page: PageFacts) -> str:
    """Draw a survey region or a form field over a page image.

    Parameters
    ----------
    bbox
        The box in points on the displayed page, as ``(x0, y0, x1, y1)``.
    kind
        ``region`` or ``field``, which sets the box's style.
    label
        The text shown in the box.
    page
        The page's facts, for its size.

    Returns
    -------
    str
        The box's HTML.
    """

    style = _box_style(bbox, height_pt=page.height_pt, width_pt=page.width_pt)
    return (
        f'<div class="box {kind}" style="{style}">'
        f'<span class="box-label">{_escape(label)}</span></div>'
    )


def _box_part(box_id: str, page_file: PageFile) -> str:
    """Name an ID of a box in two forms by what it is on its page.

    Parameters
    ----------
    box_id
        The ID.
    page_file
        The page file of the page the verdict names it on.

    Returns
    -------
    str
        ``the table <ID>`` for a table item, ``the container <ID>`` for a
        container, and the ID alone for anything else.
    """

    if any(
        item.id == box_id and item.kind == ItemKind.TABLE for item in page_file.items
    ):
        return f"the table {box_id}"
    if any(container.id == box_id for container in page_file.containers):
        return f"the container {box_id}"
    return box_id


def _box_style(bbox: Sequence[float], *, height_pt: float, width_pt: float) -> str:
    """Position a box over a page image, in percent of the page.

    Parameters
    ----------
    bbox
        The box in points on the displayed page, as ``(x0, y0, x1, y1)``.
    height_pt
        The displayed page's height in points.
    width_pt
        The displayed page's width in points.

    Returns
    -------
    str
        The box's ``style`` attribute, kept on the page.

    Examples
    --------
    >>> _box_style([61.2, 79.2, 306.0, 396.0], height_pt=792.0, width_pt=612.0)
    'left:10.00%;top:10.00%;width:40.00%;height:40.00%'
    """

    def percent(value: float, size: float) -> float:
        """Turn a coordinate into a percentage of the page, kept on the page."""

        return min(max(value / size * 100, 0), 100)

    left = percent(bbox[0], width_pt)
    top = percent(bbox[1], height_pt)
    width = percent(bbox[2], width_pt) - left
    height = percent(bbox[3], height_pt) - top
    return f"left:{left:.2f}%;top:{top:.2f}%;width:{width:.2f}%;height:{height:.2f}%"


def _break_anchor(earlier_page_index: int) -> str:
    """Name a break's card, for the links to it.

    Parameters
    ----------
    earlier_page_index
        The page before the break.

    Returns
    -------
    str
        The card's ID.

    Examples
    --------
    >>> _break_anchor(3)
    'break-0003'
    """

    return f"break-{earlier_page_index:04d}"


def _break_card(
    break_file: BreakFile,
    *,
    images: dict[int, PageImage],
    pages: dict[int, PageFile],
) -> str:
    """Show a break's two pages with what its verdict names, then the verdict.

    Parameters
    ----------
    break_file
        The break's verdict file.
    images
        The page images by page index, with both of the break's pages.
    pages
        The page files the verdict was judged from, by page index, with both of the
        break's pages.

    Returns
    -------
    str
        An ``article`` element, with the anchor the break's review issues link to.
    """

    verdict = break_file.verdict
    earlier, later = break_file.earlier_page_index, break_file.later_page_index
    flagged = {issue.item_id for issue in break_file.issues if issue.item_id}
    earlier_ids = {item.id for item in pages[earlier].items}
    earlier_labels, later_labels = _break_labels(verdict, earlier_ids=earlier_ids)
    figures = _break_page(
        pages[earlier], flagged=flagged, image=images[earlier], labels=earlier_labels
    ) + _break_page(
        pages[later], flagged=flagged, image=images[later], labels=later_labels
    )
    pieces = "".join(
        _piece_entry(piece, number=number)
        for number, piece in enumerate(verdict.pieces, start=1)
    )
    containers = [
        f"container {number}: {container.earlier} on page {earlier + 1} carries on "
        f"as {container.later} on page {later + 1}"
        for number, container in enumerate(verdict.containers, start=1)
    ]
    boxes = [
        f"box {number}: {_box_part(box.earlier, pages[earlier])} on page "
        f"{earlier + 1} and {_box_part(box.later, pages[later])} on page {later + 1}"
        for number, box in enumerate(verdict.mismatched_boxes, start=1)
    ]
    links = []
    for number, link in enumerate(verdict.caption_links, start=1):
        sides = (earlier + 1, later + 1)
        caption_page, items_page = (
            sides if link.caption in earlier_ids else tuple(reversed(sides))
        )
        links.append(
            f"caption link {number}: {link.caption} on page {caption_page} names "
            f"{', '.join(link.items) or 'nothing'} on page {items_page}"
        )
    issues = (
        "<h4>Review issues</h4>"
        + _list([_issue_text(issue) for issue in break_file.issues])
        if break_file.issues
        else ""
    )
    details = (
        f"{_definitions(_break_findings(break_file))}<h4>Pieces</h4>"
        + (f'<ol class="pieces">{pieces}</ol>' if pieces else "<p>None.</p>")
        + f"<h4>Containers</h4>{_list(containers)}"
        f"<h4>Boxes in two forms</h4>{_list(boxes)}"
        f"<h4>Caption links</h4>{_list(links)}<h4>Reason</h4>"
        f'<p class="item-text" dir="auto">{_escape(verdict.reason)}</p>{issues}'
    )
    caption = (
        "Boxes show where each piece ends and starts, the items that repeat it or mark "
        "it as continued, the containers that carry on, each box that is a table "
        "on one page and a container on the other, and each caption linked to a table "
        "or figure on the other page. Solid boxes are items and dotted boxes "
        "containers. A box marked ! has review issues."
        if verdict.pieces
        or verdict.containers
        or verdict.mismatched_boxes
        or verdict.caption_links
        else "The verdict names no items or containers on these pages."
    )
    return (
        f'<article class="break" id="{_break_anchor(earlier)}">'
        f"<h3>Pages {earlier + 1} and {later + 1}</h3>"
        f'<figure><div class="break-pages">{figures}</div>'
        f"<figcaption>{caption}</figcaption></figure>"
        f'<div class="break-details">{details}</div></article>'
    )


def _break_findings(break_file: BreakFile) -> list[tuple[str, str]]:
    """List whether content carries on across a break and how its verdict was made.

    Parameters
    ----------
    break_file
        The break's verdict file.

    Returns
    -------
    list[tuple[str, str]]
        Each finding's name and value.
    """

    findings = [("Content continues", "yes" if break_file.verdict.continues else "no")]
    if break_file.judgment == "no_content":
        findings.append(
            ("Requests", "none, because a page of the break has no content items")
        )
    else:
        findings.append(("Verifier", _break_verifier_text(break_file.verification)))
    return findings


def _break_labels(
    verdict: BreakVerdict, *, earlier_ids: Collection[str]
) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """Name what a verdict marks on each page of its break, by item or container ID.

    Parameters
    ----------
    verdict
        The verdict.
    earlier_ids
        The IDs of the earlier page's items, which tell which page a caption link's
        caption is on.

    Returns
    -------
    tuple[dict[str, list[str]], dict[str, list[str]]]
        The labels on the earlier page and on the later page, such as
        ``{"p0001-001": ["start 1", "marker 1"]}``. Pieces, containers, boxes in two
        forms and caption links are numbered from 1 in the verdict's order.

    Examples
    --------
    >>> from pydelity.verifying.schemas import CaptionLink, ContinuingContainer
    >>> verdict = BreakVerdict(
    ...     caption_links=[CaptionLink(caption="p0001-001", items=["p0000-012"])],
    ...     containers=[ContinuingContainer(earlier="p0000-c01", later="p0001-c01")],
    ...     continues=True,
    ...     mismatched_boxes=[],
    ...     pieces=[
    ...         ContinuingPiece(
    ...             cell_joins=None,
    ...             continuing_cells=None,
    ...             earlier_entry=None,
    ...             earlier_item="p0000-009",
    ...             join="continue_text",
    ...             later_entry=None,
    ...             later_item="p0001-002",
    ...             level_change=None,
    ...             markers=[],
    ...             repeated_header_rows=None,
    ...             repeated_items=["p0001-001"],
    ...             text_join="space",
    ...         )
    ...     ],
    ...     reason="The sentence carries on.",
    ... )
    >>> ids = {"p0000-009", "p0000-012"}
    >>> earlier, later = _break_labels(verdict, earlier_ids=ids)
    >>> for item_id, names in earlier.items():
    ...     print(item_id, names)
    p0000-009 ['end 1']
    p0000-c01 ['container 1']
    p0000-012 ['caption link 1']
    >>> for item_id, names in later.items():
    ...     print(item_id, names)
    p0001-002 ['start 1']
    p0001-001 ['repeat 1', 'caption link 1']
    p0001-c01 ['container 1']
    """

    earlier: defaultdict[str, list[str]] = defaultdict(list)
    later: defaultdict[str, list[str]] = defaultdict(list)
    for number, piece in enumerate(verdict.pieces, start=1):
        earlier[piece.earlier_item].append(f"end {number}")
        later[piece.later_item].append(f"start {number}")
        for item_id in piece.repeated_items:
            later[item_id].append(f"repeat {number}")
        for marker in piece.markers:
            later[marker.item].append(f"marker {number}")
    for number, container in enumerate(verdict.containers, start=1):
        earlier[container.earlier].append(f"container {number}")
        later[container.later].append(f"container {number}")
    for number, box in enumerate(verdict.mismatched_boxes, start=1):
        earlier[box.earlier].append(f"two forms {number}")
        later[box.later].append(f"two forms {number}")
    for number, link in enumerate(verdict.caption_links, start=1):
        own, other = (
            (earlier, later) if link.caption in earlier_ids else (later, earlier)
        )
        own[link.caption].append(f"caption link {number}")
        for item_id in link.items:
            other[item_id].append(f"caption link {number}")
    return dict(earlier), dict(later)


def _break_page(
    page_file: PageFile,
    *,
    flagged: set[str],
    image: PageImage,
    labels: dict[str, list[str]],
) -> str:
    """Show one page of a break, with the items and containers its verdict names.

    Parameters
    ----------
    page_file
        The page file the verdict was judged from.
    flagged
        The IDs the break's review issues name, whose boxes are marked.
    image
        The page's image.
    labels
        What the verdict names each item or container on this page for, by its ID.
        An ID the page does not have gets no box.

    Returns
    -------
    str
        A ``figure`` element.
    """

    boxes = []
    for shape in [*page_file.containers, *page_file.items]:
        if shape.id not in labels or not shape.bbox_valid:
            continue
        style = _box_style(
            shape.bbox, height_pt=page_file.height_pt, width_pt=page_file.width_pt
        )
        kind = "container" if isinstance(shape, Container) else "item"
        flag, mark = (" flagged", " !") if shape.id in flagged else ("", "")
        label = ", ".join(dict.fromkeys(labels[shape.id]))
        boxes.append(
            f'<div class="box {kind}{flag}" style="{style}">'
            f'<span class="box-label">{_escape(label)}{mark}</span></div>'
        )
    heading = _page_heading(page_file.page_index)
    return (
        f'<figure><div class="page-image"><img src="{_escape(image.file)}" '
        f'alt="{heading} as displayed" width="{image.width_px}" '
        f'height="{image.height_px}">{"".join(boxes)}</div>'
        f"<figcaption>{heading}</figcaption></figure>"
    )


def _break_verifier_text(verification: BreakVerification | None) -> str:
    """Say how the verifier's verdict on a break compares with the kept verdict.

    Parameters
    ----------
    verification
        The verifier's second judgment of the break, or ``None`` when no verifier
        ran.

    Returns
    -------
    str
        ``its verdict matches``, each difference's message after how many there
        are, or ``no verifier ran``.
    """

    if verification is None:
        return "no verifier ran"
    count = len(verification.differences)
    if not count:
        return "its verdict matches"
    messages = "; ".join(
        difference.message.removeprefix("verdicts_differ: ")
        for difference in verification.differences
    )
    return (
        f"its verdict differs in {count} place{'' if count == 1 else 's'}: {messages}"
    )


def _breaks_section(
    breaks: list[BreakFile],
    *,
    manifest: ReportManifest,
    pages: dict[int, PageFile],
) -> str:
    """Show every verdict as a card, in break order.

    Parameters
    ----------
    breaks
        The verdicts, in break order.
    manifest
        The page images.
    pages
        The page files the verdicts were judged from, by page index.

    Returns
    -------
    str
        The section's HTML, or nothing when there are no verdicts.
    """

    if not breaks:
        return ""
    images = {image.index: image for image in manifest.pages}
    shown = images.keys() & pages.keys()
    cards = [
        _break_card(break_file, images=images, pages=pages)
        for break_file in breaks
        if {break_file.earlier_page_index, break_file.later_page_index} <= shown
    ]
    return _section("page-breaks", "Page breaks", "".join(cards))


def _component(part: CoverageComponent) -> str:
    """Name the affected component and its source offsets or cell."""

    if part.cell is not None:
        return f"{part.component} ({part.cell})"
    if part.start is not None:
        return f"{part.component} [{part.start}, {part.end})"
    return part.component


def _conflict_links(citations: Sequence[Citation]) -> str:
    """Show the pages of each source beside its link to the unit."""

    links = []
    for citation in citations:
        link = _place_links([citation.place])
        if citation.pages:
            noun = "page" if len(citation.pages) == 1 else "pages"
            link += f" ({noun} {_page_numbers(citation.pages)})"
        links.append(link)
    return ", ".join(links) or "-"


def _conflict_review(values: object) -> str:
    """Keep each window beside its own sources in the review row."""

    if not isinstance(values, list):
        return ""
    rows = []
    for value in values:
        try:
            given = ConflictValue.model_validate(value, strict=True)
        except ValidationError:
            rows.append("Invalid conflict details")
            continue
        links = _conflict_links(given.citations)
        rows.append(f"<code>{_escape(given.window)}</code> {links}")
    return "<br>".join(rows)


def _conflicts_table(
    conflicts: list[MergeConflict], *, anchors: Mapping[str, str]
) -> str:
    """List the fields that answers gave different values, each value on its row.

    Parameters
    ----------
    conflicts
        The coverage report's conflicts.
    anchors
        The report anchor for each published object ID.

    Returns
    -------
    str
        A ``table`` element, the kept value first for each field.
    """

    rows: list[list[str]] = []
    for conflict in conflicts:
        field = _object_field(
            conflict.pointer, anchors=anchors, object_id=conflict.object
        )
        for number, given in enumerate(conflict.values):
            value = json.dumps(given.value, ensure_ascii=False)
            rows.append(
                [
                    _Html(field),
                    "kept" if number == 0 else "not kept",
                    given.window,
                    _Html(f'<code dir="auto">{_escape(value)}</code>'),
                    _Html(_conflict_links(given.citations)),
                ]
            )
    return _table(
        caption=None,
        headers=["Field", "Value", "Window", "Given", "Cites"],
        rows=rows,
    )


def _container_box(container: Container, *, flagged: bool, page_file: PageFile) -> str:
    """Draw a container over its page image, named by its number on the page.

    Parameters
    ----------
    container
        The container.
    flagged
        Whether a review issue names the container, which marks its box.
    page_file
        The container's page file, for the page's size.

    Returns
    -------
    str
        The box's HTML, with an anchor that review issues link to.
    """

    style = _box_style(
        container.bbox, height_pt=page_file.height_pt, width_pt=page_file.width_pt
    )
    number = container.id.rsplit("-", 1)[-1]
    flag = " flagged" if flagged else ""
    mark = " !" if flagged else ""
    return (
        f'<div class="box container{flag}" id="box-{_escape(container.id)}" '
        f'style="{style}"><span class="box-label">{_escape(number)}{mark}</span></div>'
    )


def _container_link(container_id: str) -> str:
    """Link to a document container's row in the document section.

    Parameters
    ----------
    container_id
        The document container's ID.

    Returns
    -------
    str
        An ``a`` element showing the ID.
    """

    escaped = _escape(container_id)
    return f'<a class="ref" href="#container-{escaped}">{escaped}</a>'


def _container_parent(
    *, boxed: set[int], page_index: int, parent: str | None, status: ContainerStatus
) -> str:
    """Show a local parent or distinguish a known root from a failed link."""

    if status == "broken":
        return "broken box link"
    if parent is None:
        return "root"
    return "inside " + _page_item_link(parent, boxed=boxed, page_index=page_index)


def _containers_table(containers: list[DocumentContainer], *, boxed: set[int]) -> str:
    """List the document's containers, each with the page containers it joins.

    Parameters
    ----------
    containers
        The document containers.
    boxed
        The pages whose boxes the report draws, which links can go to.

    Returns
    -------
    str
        A ``table`` element.
    """

    rows = [
        [
            _Html(
                f'<span id="container-{_escape(container.id)}">'
                f"{_escape(container.id)}</span>"
            ),
            container.label,
            ", ".join(str(index + 1) for index in container.pages),
            _Html(
                ", ".join(
                    _page_item_link(
                        piece.container, boxed=boxed, page_index=piece.page_index
                    )
                    + " "
                    + _container_parent(
                        boxed=boxed,
                        page_index=piece.page_index,
                        parent=piece.parent,
                        status=piece.status,
                    )
                    + (f" (fill {_escape(piece.fill)})" if piece.fill else "")
                    for piece in container.pieces
                )
            ),
            _Html(
                "-"
                if container.container is None
                else _container_link(container.container)
            ),
        ]
        for container in containers
    ]
    return _table(
        caption=None,
        headers=["ID", "Label", "Pages", "Page containers", "Shared parent"],
        rows=rows,
    )


def _continuing_cell_text(cell: ContinuingCell) -> str:
    """Describe a cell that goes on past a break and how it joins the cell under it.

    Parameters
    ----------
    cell
        The continuing cell.

    Returns
    -------
    str
        Such as ``row 2, cell 0 to cell 0 (space)``, or ``row 2, cell 0 to no cell``.

    Examples
    --------
    >>> _continuing_cell_text(
    ...     ContinuingCell(
    ...         earlier_cell=0, earlier_row=2, later_cell=0, text_join="space"
    ...     )
    ... )
    'row 2, cell 0 to cell 0 (space)'
    >>> _continuing_cell_text(
    ...     ContinuingCell(
    ...         earlier_cell=1, earlier_row=3, later_cell=None, text_join=None
    ...     )
    ... )
    'row 3, cell 1 to no cell'
    """

    earlier = f"row {cell.earlier_row}, cell {cell.earlier_cell}"
    if cell.later_cell is None:
        return f"{earlier} to no cell"
    return f"{earlier} to cell {cell.later_cell} ({cell.text_join or 'none'})"


def _cost_section(record: RunRecord) -> str:
    """Show what the run cost, by step, and what the output folder has spent.

    Parameters
    ----------
    record
        The run's record.

    Returns
    -------
    str
        The section's HTML.
    """

    history = record.cost.accounting
    run = history.by_run.get(record.run_id)
    rows = [
        [
            step.name,
            step.status,
            str(step.requests),
            _format_accounting(run.by_step.get(step.name) if run else None),
        ]
        for step in record.steps
    ]
    lines = [
        ("This run", _format_accounting(run)),
        ("Output folder, every run", _format_accounting(history, folder=True)),
    ]
    return _section(
        "cost",
        "Cost",
        _table(
            caption="Steps of this run",
            headers=["Step", "Status", "Requests", "Cost"],
            rows=rows,
        )
        + _definitions(lines),
    )


def _coverage_reason(place: CoveragePlace) -> str:
    """Say why nothing in ``domain.json`` cites a place, or cites all of it.

    Parameters
    ----------
    place
        The place listed.

    Returns
    -------
    str
        Plain text: the reason its entry gives for leaving it out, that no entry
        places it, the path its entry names that is no node of the domain schema, or
        the window it was sent in and the path it was to fill, with whether nothing
        cites it or the values that cite it leave out some of its words.
    """

    path = place.path or "the root"
    if place.reason == "left_out":
        return f"left out by the notes ({place.entry_reason or ''})"
    if place.destinations:
        return " / ".join(
            f"page {route.page_index + 1}, {route.status.replace('_', ' ')}"
            + (f" at {route.path or 'the root'}" if route.path is not None else "")
            + (f" ({route.reason})" if route.reason else "")
            for route in place.destinations
        )
    if place.reason == "not_placed":
        return "no entry of the notes places it"
    if place.reason == "unknown_path":
        return f"its entry names {path}, which is no node of the domain schema"
    return f"{place.reason} in window {place.window} at {path}"


def _coverage_tables(sections: list[CoverageSection]) -> str:
    """List the places nothing in ``domain.json`` cites, a table for each section.

    Parameters
    ----------
    sections
        The coverage report's sections, in reading order.

    Returns
    -------
    str
        A ``table`` element for each section with an uncited place, captioned with
        its heading path, or a paragraph saying everything is cited.
    """

    tables = [
        _table(
            caption=" / ".join(section.heading_path) or "Before the first heading",
            headers=["Place", "Pages", "Component", "Text", "Why"],
            rows=[
                [
                    _Html(_place_links([place.place])),
                    _page_numbers(place.pages),
                    _component(place),
                    _Html(f'<span dir="auto">{_escape(place.text)}</span>'),
                    _coverage_reason(place),
                ]
                for place in section.places
            ],
        )
        for section in sections
        if section.places
    ]
    return "".join(tables) or "<p>No gaps found in the reading flow.</p>"


def _decisions_table(decisions: list[BreakDecision], *, boxed: set[int]) -> str:
    """List the decisions at breaks whose two judgments differ.

    Parameters
    ----------
    decisions
        The decisions, in break order.
    boxed
        The pages whose boxes the report draws, which links can go to.

    Returns
    -------
    str
        A ``table`` element.
    """

    rows = []
    for decision in decisions:
        earlier = decision.earlier_page_index
        verdict = decision.verdict
        pieces = "; ".join(
            f"{_escape(piece.join)}: "
            + _page_item_link(piece.earlier_item, boxed=boxed, page_index=earlier)
            + " to "
            + _page_item_link(piece.later_item, boxed=boxed, page_index=earlier + 1)
            for piece in verdict.pieces
        )
        failed = [str(result.name) for result in decision.checks if not result.passed]
        rows.append(
            [
                _Html(
                    f'<a class="ref" href="#{_break_anchor(earlier)}">{earlier + 1} '
                    f"and {earlier + 2}</a>"
                ),
                "yes" if verdict.continues else "no",
                _Html(pieces or "none"),
                verdict.reason,
                "failed: " + ", ".join(failed) if failed else "passed",
                decision.file,
            ]
        )
    return _table(
        caption=None,
        headers=[
            "Break between pages",
            "Content continues",
            "Pieces",
            "Reason",
            "Checks",
            "Answer file",
        ],
        rows=rows,
    )


def _definitions(items: list[tuple[str, str]]) -> str:
    """List terms and their values.

    Parameters
    ----------
    items
        Each term and its value, as plain text.

    Returns
    -------
    str
        A ``dl`` element.
    """

    body = "".join(
        f"<dt>{_escape(term)}</dt><dd>{_escape(value)}</dd>" for term, value in items
    )
    return f"<dl>{body}</dl>"


def _document_answers(
    document: DocumentFile, *, windows: Mapping[str, list[ChainWindow]]
) -> list[str]:
    """Show the model answers assembly and translation used, a table for each step.

    Parameters
    ----------
    document
        The document.
    windows
        The windows of each chain answer file joined in windows, by the file's path
        relative to the output folder.

    Returns
    -------
    list[str]
        A heading and table for assembly's answers, then for translation's, each
        left out when the step used no answer.
    """

    parts = []
    if document.assembly.answers:
        parts += [
            "<h3>Model answers</h3>",
            _answers_table(document.assembly.answers, windows=windows),
        ]
    translation = document.translation
    if translation is not None and translation.answers:
        parts += ["<h3>Translation answers</h3>", _answers_table(translation.answers)]
    return parts


def _document_section(
    document: DocumentFile,
    *,
    boxed: set[int],
    item_units: dict[str, str],
    review: list[ReviewIssue],
    windows: Mapping[str, list[ChainWindow]],
) -> str:
    """Show the document, its units and what assembly and translation found.

    Parameters
    ----------
    document
        The document.
    boxed
        The pages whose boxes the report draws, which links can go to.
    item_units
        The ID of the unit that holds each page item, by the item's ID.
    review
        The run's review issues. An assembly or translation issue goes on its unit's
        card.
    windows
        The windows of each chain answer file joined in windows, by the file's path
        relative to the output folder.

    Returns
    -------
    str
        The section's HTML.
    """

    translation = document.translation
    language = None if translation is None else translation.language
    by_unit: defaultdict[str, list[ReviewIssue]] = defaultdict(list)
    for issue in review:
        unit_id = _issue_unit(issue, item_units=item_units)
        if unit_id is not None:
            by_unit[unit_id].append(issue)

    def cards(units: list[Unit]) -> str:
        """List units as cards, in order."""

        entries = "".join(
            _unit_card(
                unit, boxed=boxed, issues=by_unit.get(unit.id, []), language=language
            )
            for unit in units
        )
        return f'<ol class="items">{entries}</ol>' if entries else "<p>None.</p>"

    furniture = (
        "kept in the reading flow"
        if document.assembly.inputs.keep_page_furniture
        else f"{len(document.furniture)} units outside the reading flow"
    )
    chains = sum(answer.kind == "chain" for answer in document.assembly.answers)
    split = sum(issue.check == "chain_split" for issue in document.issues)
    outline = document.outline
    texts = [
        text
        for unit in document.units + document.furniture
        for text in unit_texts(unit)
    ]
    held = [text for text in texts if text.plain is not None]
    changed = sum(text.plain != text.text for text in held)
    counts = [
        ("Units in the reading flow", str(len(document.units))),
        ("Units joined across pages", str(sum(unit.joined for unit in document.units))),
        ("Decisions at breaks whose judgments differ", str(len(document.decisions))),
        ("Chains", f"{chains}: {chains - split} joined, {split} split"),
        (
            "Outline",
            f"{len(outline.nodes)} headings, {len(outline.left_out)} heading units "
            f"left out, {len(outline.unmatched)} contents entries or bookmarks "
            "unmatched",
        ),
        (
            "Plain versions",
            f"{len(held)} of {len(texts)} texts, {changed} different from the text",
        ),
        *_translation_counts(document, texts=texts),
        ("Page furniture", furniture),
        ("Containers", str(len(document.containers))),
        ("Continuation markers", str(len(document.markers))),
        ("Left out as repeats", str(len(document.left_out))),
        ("Verifier", _answers_verifier(document.assembly.answers, windows=windows)),
        ("Assembled", f"{document.assembly.assembled_at:%Y-%m-%d %H:%M:%S} UTC"),
    ]
    parts = [
        _definitions(counts),
        "<h3>Outline</h3>",
        _outline_part(
            outline,
            units={unit.id: unit for unit in document.units + document.furniture},
        ),
        "<h3>Units in reading order</h3>",
        cards(document.units),
    ]
    if document.furniture:
        parts += ["<h3>Page furniture</h3>", cards(document.furniture)]
    if document.decisions:
        parts += [
            "<h3>Decisions at breaks whose judgments differ</h3>",
            _decisions_table(document.decisions, boxed=boxed),
        ]
    if document.containers:
        parts += [
            "<h3>Containers</h3>",
            _containers_table(document.containers, boxed=boxed),
        ]
    if document.markers:
        parts += [
            "<h3>Continuation markers</h3>",
            _markers_table(document.markers, boxed=boxed),
        ]
    if document.left_out:
        parts += [
            "<h3>Left out as repeats</h3>",
            _left_out_table(document.left_out, boxed=boxed),
        ]
    if document.unresolved_figures:
        parts += [
            "<h3>Unresolved picture links</h3>",
            _unresolved_figures(document.unresolved_figures, boxed=boxed),
        ]
    parts += _document_answers(document, windows=windows)
    return _section("document", "Document", "".join(parts))


def _entries_list(entries: list[Entry], *, attributes: str) -> str:
    """Show a list item's entries, each with its printed marker and its nesting.

    Parameters
    ----------
    entries
        The entries, in reading order.
    attributes
        The direction and language attributes for the list.

    Returns
    -------
    str
        A ``ul`` element.
    """

    rows = "".join(
        f'<li style="--level:{entry.level}">'
        + (
            f'<span class="marker">{_escape(entry.marker)}</span> '
            if entry.marker
            else ""
        )
        + f"{_escape(entry.text)}</li>"
        for entry in entries
    )
    return f'<ul class="entries"{attributes}>{rows}</ul>'


def _escape(value: object) -> str:
    """Escape text for HTML, quotes included.

    Parameters
    ----------
    value
        The value, written as text.

    Returns
    -------
    str
        The escaped text.
    """

    return html.escape(str(value), quote=True)


def _extracted_page_card(
    page_file: PageFile,
    *,
    findings: list[tuple[str, str]],
    image: PageImage,
    issues: list[ReviewIssue],
) -> str:
    """Show an extracted page: its items drawn over its image, beside the item list.

    Parameters
    ----------
    page_file
        The page's page file.
    findings
        What was measured and found on the page.
    image
        The page's image.
    issues
        The review issues on this page, from the survey and page extraction.

    Returns
    -------
    str
        An ``article`` element.
    """

    by_item: defaultdict[str, list[ReviewIssue]] = defaultdict(list)
    for issue in issues:
        if issue.item_id is not None:
            by_item[issue.item_id].append(issue)
    boxes = [
        _container_box(container, flagged=container.id in by_item, page_file=page_file)
        for container in page_file.containers
        if container.bbox_valid
    ] + [
        _item_box(item, flagged=item.id in by_item, number=number, page_file=page_file)
        for number, item in enumerate(page_file.items, start=1)
        if item.bbox_valid
    ]
    heading = _page_heading(page_file.page_index)
    figure = (
        f'<figure><div class="page-image"><img src="{_escape(image.file)}" '
        f'alt="{heading} as displayed" width="{image.width_px}" '
        f'height="{image.height_px}">{"".join(boxes)}</div>'
        "<figcaption>Numbered boxes show the items in reading order, where the model "
        "placed them. Dotted boxes show the containers. A box marked ! has review "
        "issues. Select a box to go to its item.</figcaption></figure>"
    )
    entries = "".join(
        _item_entry(item, issues=by_item.get(item.id, [])) for item in page_file.items
    )
    items = f'<ol class="items">{entries}</ol>' if entries else "<p>None.</p>"
    item_ids = {item.id for item in page_file.items}
    others = [issue for issue in issues if issue.item_id not in item_ids]
    other_list = (
        "<h4>Review issues about the page</h4>" + _issue_list(others) if others else ""
    )
    invalid = "".join(
        f'<p id="box-{_escape(shape.id)}">{_escape(shape.id)} has an invalid box. '
        "No highlight is available.</p>"
        for shape in [*page_file.containers, *page_file.items]
        if not shape.bbox_valid
    )
    details = f"{_definitions(findings)}{invalid}<h4>Items</h4>{items}{other_list}"
    return (
        f'<article class="page" id="page-{page_file.page_index}"><h3>{heading}</h3>'
        f'<div class="page-layout">{figure}<div class="page-details">{details}</div>'
        "</div></article>"
    )


def _extraction_findings(page_file: PageFile) -> list[tuple[str, str]]:
    """List what page extraction found on a page.

    Parameters
    ----------
    page_file
        The page's page file.

    Returns
    -------
    list[tuple[str, str]]
        Each finding's name and value.
    """

    findings = [
        ("Items", str(len(page_file.items))),
        ("Containers", str(len(page_file.containers))),
        ("Verifier", _verifier_text(page_file.verification)),
        (
            "Text compared with the stored text",
            _TEXT_COMPARISON.get(page_file.text_comparison, page_file.text_comparison),
        ),
    ]
    if page_file.column_order is not None:
        findings.append(("Column order", page_file.column_order.replace("_", " ")))
    return findings


def _facts_section(
    facts: Facts, *, summary: list[str], survey: PdfSurvey | None
) -> str:
    """Show the measured facts: the summary lines first, then the details.

    Parameters
    ----------
    facts
        The measured facts.
    summary
        The facts summary lines from ``pdf_facts.json``.
    survey
        The survey, if any, for which repeated lines are artifacts.

    Returns
    -------
    str
        The section's HTML.
    """

    parts = [_list(summary)]
    if facts.bookmarks:
        parts.append(
            _table(
                caption="Bookmarks",
                headers=["Level", "Title", "Page"],
                rows=[
                    [str(mark.level), mark.title, _page_text(mark.page_index)]
                    for mark in facts.bookmarks
                ],
            )
        )
    if facts.form_fields:
        parts.append(
            _table(
                caption="Form fields",
                headers=["Page", "Name", "Type", "Value"],
                rows=[
                    [str(field.page_index), field.name, field.type, field.value or ""]
                    for field in facts.form_fields
                ],
            )
        )
    if facts.structure is not None:
        parts.append(_definitions([("Structure tags", facts.structure.quality)]))
    if facts.repeated_lines:
        parts.append(_repeated_lines_table(facts, survey=survey))
    return _section("facts", "Measured facts", "".join(parts))


def _field_content(field: FieldContent) -> str:
    """Show a form field's type, prompt and value.

    Parameters
    ----------
    field
        The field's content.

    Returns
    -------
    str
        A ``dl`` element.
    """

    lines = [("Field type", str(field.field_type))]
    if field.prompt is not None:
        lines.append(("Prompt", field.prompt))
    if field.checked is not None:
        lines.append(("Marked", "yes" if field.checked else "no"))
    if field.value is not None or field.checked is None:
        lines.append(("Value", "empty" if field.value is None else field.value))
    if field.options:
        lines.append(("Options", ", ".join(field.options)))
    if field.fillable_name is not None:
        lines.append(("Fillable field", field.fillable_name))
    return _definitions(lines)


def _figure_content(figure: Figure) -> str:
    """Show a figure's crop, its description and any text inside it.

    Parameters
    ----------
    figure
        The figure's content.

    Returns
    -------
    str
        The figure's HTML.
    """

    text = (
        f'<p class="item-text" dir="auto">{_escape(figure.text)}</p>'
        if figure.text
        else ""
    )
    crop = (
        "<p>Invalid figure box. No crop is available.</p>"
        if figure.crop is None
        else f'<img class="crop" src="{_escape(figure.crop)}" '
        f'alt="{_escape(figure.description)}" loading="lazy">'
    )
    return crop + f'<p dir="auto">{_escape(figure.description)}</p>{text}'


def _issue_list(issues: list[ReviewIssue]) -> str:
    """List review issues, each linked to the box it names when it names one.

    Parameters
    ----------
    issues
        The issues.

    Returns
    -------
    str
        A ``ul`` element.
    """

    rows = "".join(
        f"<li>{_escape(_issue_text(issue))}"
        + (f" ({_item_link(issue.item_id)})" if issue.item_id is not None else "")
        + "</li>"
        for issue in issues
    )
    return f"<ul>{rows}</ul>"


def _issue_text(issue: ReviewIssue) -> str:
    """Write a review issue's message, with the label for its mark when it has one.

    Parameters
    ----------
    issue
        The issue.

    Returns
    -------
    str
        The message, followed by the mark's label in parentheses when the issue's
        check failure stayed on a kept answer.
    """

    if issue.left_because is None:
        return issue.message
    return f"{issue.message} ({_MARK_LABELS[issue.left_because]})"


def _issue_unit(issue: ReviewIssue, *, item_units: dict[str, str]) -> str | None:
    """Find the unit an assembly or translation issue is about.

    Parameters
    ----------
    issue
        The review issue.
    item_units
        The ID of the unit that holds each page item, by the item's ID.

    Returns
    -------
    str | None
        The ``unit`` in the issue's details, or else the unit that holds the item it
        names; ``None`` for an issue of another step, and when no unit applies.
    """

    if issue.step not in _UNIT_STEPS:
        return None
    unit_id = issue.details.get("unit")
    if isinstance(unit_id, str):
        return unit_id
    return None if issue.item_id is None else item_units.get(issue.item_id)


def _item_box(item: Item, *, flagged: bool, number: int, page_file: PageFile) -> str:
    """Draw an item's box over its page image, numbered in reading order.

    Parameters
    ----------
    item
        The item.
    flagged
        Whether a review issue names the item, which marks its box.
    number
        The item's position in reading order, from 1.
    page_file
        The item's page file, for the page's size.

    Returns
    -------
    str
        A link to the item's entry in the item list, drawn as the box, with an
        anchor that review issues link to.
    """

    style = _box_style(
        item.bbox, height_pt=page_file.height_pt, width_pt=page_file.width_pt
    )
    flag = " flagged" if flagged else ""
    mark = " !" if flagged else ""
    item_id = _escape(item.id)
    return (
        f'<a class="box item{flag}" id="box-{item_id}" href="#item-{item_id}" '
        f'style="{style}" aria-label="Item {number}, {item_id}">'
        f'<span class="box-label">{number}{mark}</span></a>'
    )


def _item_content(item: Item) -> str:
    """Show an item's content: its text, entries, table, field or figure.

    Parameters
    ----------
    item
        The item.

    Returns
    -------
    str
        The content's HTML, with the item's language and its own writing direction
        on text from the page.
    """

    language = "" if item.language is None else f' lang="{_escape(item.language)}"'
    attributes = f' dir="auto"{language}'
    parts: list[str] = []
    if item.text is not None and item.kind == ItemKind.CODE:
        parts.append(f"<pre{attributes}><code>{_escape(item.text)}</code></pre>")
    elif item.text is not None:
        parts.append(f'<p class="item-text"{attributes}>{_escape(item.text)}</p>')
    if item.latex is not None:
        parts.append(f'<p><code dir="ltr">{_escape(item.latex)}</code></p>')
    if item.entries:
        parts.append(_entries_list(item.entries, attributes=attributes))
    if item.table is not None:
        parts.append(_item_table(item.table, attributes=attributes))
    if item.field is not None:
        parts.append(_field_content(item.field))
    if item.figure is not None:
        parts.append(_figure_content(item.figure))
    return "".join(parts)


def _item_entry(item: Item, *, issues: list[ReviewIssue]) -> str:
    """Show one item in the page's item list.

    Parameters
    ----------
    item
        The item.
    issues
        The review issues that name the item.

    Returns
    -------
    str
        An ``li`` element, with an anchor that the item's box links to.
    """

    item_id = _escape(item.id)
    about = [str(item.kind), str(item.role), item.label]
    if item.language is not None:
        about.append(item.language)
    meta = f'<a href="#box-{item_id}">{item_id}</a>, {_escape(", ".join(about))}'
    if item.container_status == "broken":
        meta += ", broken box link"
    elif item.container is not None:
        meta += f", in container {_item_link(item.container)}"
    if item.caption_of is not None:
        meta += ", caption of " + ", ".join(map(_item_link, item.caption_of))
    if item.caption_of_page is not None:
        meta += f", caption of a table or figure on the page {item.caption_of_page}"
    flags = (
        '<div class="item-issues"><p>Review issues:</p>'
        + _list([_issue_text(issue) for issue in issues])
        + "</div>"
        if issues
        else ""
    )
    return (
        f'<li class="item" id="item-{item_id}"><p class="item-meta">{meta}</p>'
        f"{_item_content(item)}{flags}</li>"
    )


def _item_link(item_id: str) -> str:
    """Link to the box of an item or container.

    Parameters
    ----------
    item_id
        The item's or container's ID.

    Returns
    -------
    str
        An ``a`` element showing the ID.
    """

    escaped = _escape(item_id)
    return f'<a class="ref" href="#box-{escaped}">{escaped}</a>'


def _item_table(table: Table, *, attributes: str) -> str:
    """Show a table item as an HTML table, with its spans and header rows.

    Every row goes in one row group, with header-row cells as ``th``. HTML ends a
    cell's row span at the end of its row group, so a header cell that spans into
    the body would otherwise stop short and push the body's cells into the wrong
    columns.

    Parameters
    ----------
    table
        The table's content.
    attributes
        The direction and language attributes for the table.

    Returns
    -------
    str
        A ``table`` element.
    """

    def cell_html(cell: TableCell, *, header: bool) -> str:
        """Write one cell, with its spans."""

        tag = "th" if header else "td"
        spans = (f' colspan="{cell.col_span}"' if cell.col_span > 1 else "") + (
            f' rowspan="{cell.row_span}"' if cell.row_span > 1 else ""
        )
        scope = ' scope="col"' if header else ""
        return f"<{tag}{scope}{spans}>{_escape(cell.text or '')}</{tag}>"

    rows = [
        "<tr>"
        + "".join(cell_html(cell, header=number < table.header_rows) for cell in row)
        + "</tr>"
        for number, row in enumerate(table.rows)
    ]
    return (
        f'<table class="item-table"{attributes}><tbody>{"".join(rows)}</tbody></table>'
    )


def _left_out_table(left_out: list[LeftOut], *, boxed: set[int]) -> str:
    """List the content the verdicts leave out as repeats, each with its break.

    Parameters
    ----------
    left_out
        The left-out content, in page order.
    boxed
        The pages whose boxes the report draws, which links can go to.

    Returns
    -------
    str
        A ``table`` element.
    """

    rows = []
    for record in left_out:
        place = _page_item_link(record.item, boxed=boxed, page_index=record.page_index)
        if record.row is not None:
            place += f", row {record.row}"
        if record.cell is not None:
            place += f", cell {record.cell}"
        earlier = record.earlier_page_index
        rows.append(
            [
                str(record.page_index + 1),
                _Html(place),
                record.reason.replace("_", " "),
                _Html(
                    f'<a class="ref" href="#{_break_anchor(earlier)}">{earlier + 1} '
                    f"and {earlier + 2}</a>"
                ),
            ]
        )
    return _table(
        caption=None,
        headers=["Page", "Item", "Why", "Break between pages"],
        rows=rows,
    )


def _list(items: list[str]) -> str:
    """List plain-text items.

    Parameters
    ----------
    items
        The items.

    Returns
    -------
    str
        A ``ul`` element, or a paragraph saying there are none.
    """

    if not items:
        return "<p>None.</p>"
    return "<ul>" + "".join(f"<li>{_escape(item)}</li>" for item in items) + "</ul>"


def _marker_text(marker: ContinuationMarker) -> str:
    """Describe a continuation marker and where it is printed.

    Parameters
    ----------
    marker
        The marker.

    Returns
    -------
    str
        Such as ``"cont." on p0004-001`` or ``"(continued)" on row 0 of p0004-002``.

    Examples
    --------
    >>> _marker_text(
    ...     ContinuationMarker(cell=2, item="p0004-002", row=0, text="(continued)")
    ... )
    '"(continued)" on row 0, cell 2 of p0004-002'
    """

    place = marker.item
    if marker.row is not None:
        cell = "" if marker.cell is None else f", cell {marker.cell}"
        place = f"row {marker.row}{cell} of {marker.item}"
    return f'"{marker.text}" on {place}'


def _markers_table(markers: list[MarkerRecord], *, boxed: set[int]) -> str:
    """List the continuation markers, each with its item, unit and break.

    Parameters
    ----------
    markers
        The markers.
    boxed
        The pages whose boxes the report draws, which links can go to.

    Returns
    -------
    str
        A ``table`` element.
    """

    rows = []
    for marker in markers:
        place = _page_item_link(marker.item, boxed=boxed, page_index=marker.page_index)
        if marker.row is not None:
            place += f", row {marker.row}"
        if marker.cell is not None:
            place += f", cell {marker.cell}"
        earlier = marker.earlier_page_index
        rows.append(
            [
                marker.text,
                str(marker.page_index + 1),
                _Html(place),
                _Html("left out" if marker.unit is None else _unit_link(marker.unit)),
                _Html(
                    f'<a class="ref" href="#{_break_anchor(earlier)}">{earlier + 1} '
                    f"and {earlier + 2}</a>"
                ),
            ]
        )
    return _table(
        caption=None,
        headers=["Marker", "Page", "Item", "Unit", "Break between pages"],
        rows=rows,
    )


def _object_field(
    pointer: str, *, anchors: Mapping[str, str], object_id: object
) -> str:
    """Link a field to the object that holds it when the report includes it."""

    field = _schema_path(pointer)
    if isinstance(object_id, str) and object_id in anchors:
        return f'<a class="ref" href="#{anchors[object_id]}">{field}</a>'
    return field


def _objects_table(objects: list[DomainObject], *, anchors: Mapping[str, str]) -> str:
    """List the objects of the filled domain, with the places each cites.

    Parameters
    ----------
    objects
        The objects, in pre-order.
    anchors
        The report anchor for each published object ID.

    Returns
    -------
    str
        A ``table`` element. An object that no object node of the schema describes
        shows ``-`` for its schema node.
    """

    rows = [
        [
            _Html(_schema_path(found.pointer)),
            _Html(
                f'<code dir="ltr" id="{anchors[found.id]}">{_escape(found.id)}</code>'
            ),
            "-"
            if found.schema_path is None
            else _Html(_schema_path(found.schema_path)),
            _Html(_place_links([cited.place for cited in found.citations])),
            _page_numbers(
                sorted({page for cited in found.citations for page in cited.pages})
            ),
        ]
        for found in objects
    ]
    return _table(
        caption=None,
        headers=["Object", "Object ID", "Schema node", "Cites", "Pages"],
        rows=rows,
    )


def _outline_part(outline: Outline, *, units: dict[str, Unit]) -> str:
    """Show the outline as a nested list, with what it leaves out or cannot match.

    Parameters
    ----------
    outline
        The outline.
    units
        Every unit in the document, by ID, for each heading's text.

    Returns
    -------
    str
        The nested list, each heading linked to its unit's card, then the heading
        units left out and the refs that match no heading, each with its reason.
    """

    nodes = {node.unit for node in outline.nodes}
    children: defaultdict[str | None, list[str]] = defaultdict(list)
    for node in outline.nodes:
        parent = node.parent if node.parent in nodes else None
        children[parent].append(node.unit)
    shown: set[str] = set()

    def branch(unit_ids: list[str]) -> str:
        """List headings not shown yet, each with the headings under it."""

        items = []
        for unit_id in unit_ids:
            if unit_id in shown:
                continue
            shown.add(unit_id)
            unit = units.get(unit_id)
            text = "" if unit is None or unit.text is None else unit.text.text
            items.append(
                f"<li>{_unit_link(unit_id)} {_escape(text)}"
                f"{branch(children[unit_id])}</li>"
            )
        return f"<ol>{''.join(items)}</ol>" if items else ""

    # A heading whose parents loop is under no top-level heading, so it is listed
    # after them.
    parts = [
        branch(children[None])
        + branch([node.unit for node in outline.nodes if node.unit not in shown])
        or "<p>None.</p>"
    ]
    if outline.left_out:
        rows = "".join(
            f"<li>{_unit_link(left.unit)}: {_escape(left.reason)}</li>"
            for left in outline.left_out
        )
        parts.append(f"<p>Heading units left out:</p><ul>{rows}</ul>")
    if outline.unmatched:
        parts.append(
            "<p>Contents entries and bookmarks that match no heading:</p>"
            + _list([f"{ref.ref}: {ref.reason}" for ref in outline.unmatched])
        )
    return "".join(parts)


def _page_card(
    page: PageFacts,
    *,
    facts: Facts,
    image: PageImage,
    issues: list[ReviewIssue],
    survey: PdfSurvey | None,
) -> str:
    """Show a page with no page file: its image with the survey's boxes drawn over it.

    Parameters
    ----------
    page
        The page's facts.
    facts
        All the measured facts, for the form fields and repeated lines.
    image
        The page's image.
    issues
        The review issues on this page.
    survey
        The survey, if any, for the regions and the rotation.

    Returns
    -------
    str
        An ``article`` element.
    """

    regions = [] if survey is None else survey.proposal.regions
    boxes = [
        _box(bbox=region.bbox, kind="region", label=region.label, page=page)
        for region in regions
        if region.page_index == page.index
    ] + [
        _box(bbox=field.bbox, kind="field", label=_short_name(field.name), page=page)
        for field in facts.form_fields or []
        if field.page_index == page.index
    ]
    heading = _page_heading(page.index)
    figure = (
        f'<figure><div class="page-image"><img src="{_escape(image.file)}" '
        f'alt="{heading} as displayed" width="{image.width_px}" '
        f'height="{image.height_px}">{"".join(boxes)}</div>'
        "<figcaption>Solid boxes show the survey's regions where the model placed "
        "them, which can be off. Dashed boxes show the form fields, measured from the "
        "PDF.</figcaption></figure>"
    )
    findings = _definitions(_page_findings(page, facts=facts, survey=survey))
    issue_list = (
        "<h4>Review issues</h4>" + _list([_issue_text(issue) for issue in issues])
        if issues
        else ""
    )
    return (
        f'<article class="page" id="page-{page.index}"><h3>{heading}</h3>'
        f"{figure}{findings}{issue_list}</article>"
    )


def _page_findings(
    page: PageFacts, *, facts: Facts, survey: PdfSurvey | None
) -> list[tuple[str, str]]:
    """List what was measured on a page and how the survey treats it.

    Parameters
    ----------
    page
        The page's facts.
    facts
        All the measured facts, for the repeated lines and the page count.
    survey
        The survey, if any, for the rotation and the regions.

    Returns
    -------
    list[tuple[str, str]]
        Each finding's name and value.
    """

    orientation = page.orientation
    angle = "unknown" if orientation.dominant is None else f"{orientation.dominant}"
    sureness = "measured with confidence" if orientation.confident else "uncertain"
    findings = [
        ("Text layer", f"{page.text.quality}, {page.text.chars:,} characters"),
        ("Text angle", f"{angle} degrees counterclockwise ({sureness})"),
        ("Writing direction", page.direction.inline),
        (
            "Printed page number",
            page.printed_number.text if page.printed_number else "none found",
        ),
    ]
    if survey is not None:
        turn = covering_range(
            survey.profile.rotation,
            page_count=len(facts.pages),
            page_index=page.index,
        )
        degrees = 0 if turn is None else turn.degrees
        findings.append(("Rotation to make it upright", f"{degrees} degrees clockwise"))
        labels = [
            r.label for r in survey.proposal.regions if r.page_index == page.index
        ]
        findings.append(("Regions", ", ".join(labels) or "none"))
    repeated = [line.id for line in facts.repeated_lines if page.index in line.pages]
    findings.append(("Repeated lines", ", ".join(repeated) or "none"))
    return findings


def _page_heading(index: int) -> str:
    """Name a page by its number and its index.

    Parameters
    ----------
    index
        The page's index.

    Returns
    -------
    str
        The page's name.

    Examples
    --------
    >>> _page_heading(0)
    'Page 1 (index 0)'
    """

    return f"Page {index + 1} (index {index})"


def _page_item_link(item_id: str, *, boxed: set[int], page_index: int) -> str:
    """Link to an item's or page container's box, when the report draws its page.

    Parameters
    ----------
    item_id
        The item's or page container's ID.
    boxed
        The pages whose boxes the report draws.
    page_index
        The page it is on.

    Returns
    -------
    str
        An ``a`` element showing the ID, or the escaped ID alone.
    """

    return _item_link(item_id) if page_index in boxed else _escape(item_id)


def _page_numbers(page_indexes: Sequence[int]) -> str:
    """Write page indexes as page numbers.

    Parameters
    ----------
    page_indexes
        The pages (0-based), in order.

    Returns
    -------
    str
        The page numbers, separated by commas, or ``-`` when there are none.

    Examples
    --------
    >>> _page_numbers([0, 2]), _page_numbers([])
    ('1, 3', '-')
    """

    return ", ".join(str(index + 1) for index in page_indexes) or "-"


def _page_span(first_page_index: int, last_page_index: int) -> str:
    """Write a run of pages by their page numbers.

    Parameters
    ----------
    first_page_index
        The first page (0-based).
    last_page_index
        The last page (0-based).

    Returns
    -------
    str
        ``page`` and its number for one page, or ``pages`` and the first and last
        numbers.

    Examples
    --------
    >>> _page_span(0, 0), _page_span(2, 4)
    ('page 1', 'pages 3 to 5')
    """

    if first_page_index == last_page_index:
        return f"page {first_page_index + 1}"
    return f"pages {first_page_index + 1} to {last_page_index + 1}"


def _page_text(index: int | None) -> str:
    """Write a page index, or a dash when there is none.

    Parameters
    ----------
    index
        The page index.

    Returns
    -------
    str
        The index, or ``-``.
    """

    return "-" if index is None else str(index)


def _pages_section(
    *,
    facts: Facts,
    manifest: ReportManifest,
    pages: list[PageFile],
    review: list[ReviewIssue],
    survey: PdfSurvey | None,
) -> str:
    """Show every page as a card, with its items when it was extracted.

    Parameters
    ----------
    facts
        The measured facts.
    manifest
        The page images.
    pages
        The page files of the selected pages.
    review
        The run's review issues, without the assembly issues about a unit, which go
        on the unit's card. A break's issues go on its own card, not on its pages'
        cards.
    survey
        The survey, if any.

    Returns
    -------
    str
        The section's HTML.
    """

    images = {image.index: image for image in manifest.pages}
    extracted = {page_file.page_index: page_file for page_file in pages}
    cards = []
    for page in facts.pages:
        if page.index not in images:
            continue
        issues = [
            issue
            for issue in review
            if issue.page_index == page.index and issue.step != _BREAKS_STEP
        ]
        page_file = extracted.get(page.index)
        if page_file is None:
            cards.append(
                _page_card(
                    page,
                    facts=facts,
                    image=images[page.index],
                    issues=issues,
                    survey=survey,
                )
            )
            continue
        findings = _page_findings(page, facts=facts, survey=survey)
        cards.append(
            _extracted_page_card(
                page_file,
                findings=findings + _extraction_findings(page_file),
                image=images[page.index],
                issues=issues,
            )
        )
    return _section("pages", "Pages", "".join(cards))


def _piece_entry(piece: ContinuingPiece, *, number: int) -> str:
    """Show one piece of a verdict: where it ends and starts, and how it joins.

    Parameters
    ----------
    piece
        The piece.
    number
        The piece's position in the verdict, from 1, which its boxes are labeled
        with.

    Returns
    -------
    str
        An ``li`` element.
    """

    def place(item_id: str, entry_id: str | None) -> str:
        """Name an item, and the entry in it when there is one."""

        return item_id if entry_id is None else f"{item_id}, entry {entry_id}"

    lines = [
        ("Join", str(piece.join)),
        ("Ends in", place(piece.earlier_item, piece.earlier_entry)),
        ("Starts in", place(piece.later_item, piece.later_entry)),
    ]
    if piece.text_join is not None:
        lines.append(("Text join", str(piece.text_join)))
    if piece.level_change is not None:
        lines.append(("Level change", str(piece.level_change)))
    if piece.cell_joins is not None:
        joins = ", ".join(str(join or "none") for join in piece.cell_joins)
        lines.append(("Cell joins", joins or "none"))
    if piece.continuing_cells is not None:
        cells = "; ".join(map(_continuing_cell_text, piece.continuing_cells))
        lines.append(("Continuing cells", cells or "none"))
    if piece.repeated_header_rows is not None:
        lines.append(("Repeated header rows", str(piece.repeated_header_rows)))
    lines += [
        ("Repeated items", ", ".join(piece.repeated_items) or "none"),
        ("Markers", "; ".join(map(_marker_text, piece.markers)) or "none"),
    ]
    return f"<li><h5>Piece {number}</h5>{_definitions(lines)}</li>"


def _place_links(places: Sequence[str]) -> str:
    """Link each place to the card of the unit that holds it.

    A place is a unit's ID, or a unit's ID followed by a list entry (``.2``), a table
    row (``/r2``) or a table cell (``/r2/c1``).

    Parameters
    ----------
    places
        The places.

    Returns
    -------
    str
        An ``a`` element for each place, showing the place, separated by commas, or
        ``-`` when there are none.
    """

    links = []
    for place in places:
        unit_id = re.split(r"[./]", place, maxsplit=1)[0]
        links.append(
            f'<a class="ref" href="#unit-{_escape(unit_id)}">{_escape(place)}</a>'
        )
    return ", ".join(links) or "-"


def _profile_section(survey: PdfSurvey) -> str:
    """Show the profile later steps rely on.

    Parameters
    ----------
    survey
        The survey.

    Returns
    -------
    str
        The section's HTML.
    """

    profile = survey.profile
    labels = _table(
        caption="Labels",
        headers=["Name", "Role", "Kinds", "Description"],
        rows=[
            [label.name, label.role, ", ".join(label.kinds), label.description]
            for label in profile.labels
        ],
    )
    direction = profile.writing_direction
    ranges = [
        f"pages {r.first_page_index}-{r.last_page_index}: {r.direction}"
        for r in direction.ranges
    ]
    details = _definitions(
        [
            ("Languages", ", ".join(profile.languages) or "none"),
            ("Writing direction", ", ".join([f"default {direction.default}", *ranges])),
            (
                "Rotation",
                ", ".join(
                    f"pages {r.first_page_index}-{r.last_page_index}: {r.degrees} "
                    "degrees clockwise"
                    for r in profile.rotation
                )
                or "none",
            ),
            (
                "Page numbering",
                ", ".join(
                    f"pages {r.first_page_index}-{r.last_page_index}: {r.style}, "
                    f"offset {r.offset}"
                    for r in profile.page_numbering
                )
                or "none",
            ),
            ("Your survey instructions", survey.inputs.instructions or "none"),
            (
                "Page ranges",
                ", ".join(
                    _page_span(r.first_page_index, r.last_page_index)
                    for r in survey.ranges
                )
                or "none",
            ),
            ("Verifier", _survey_verifier_text(survey)),
        ]
    )
    notes = "<h3>Continuation notes</h3>" + _list(profile.continuation_notes)
    markers = "<h3>Start markers</h3>" + _list(
        [f"{marker.text}: {marker.description}" for marker in profile.start_markers]
    )
    other = "<h3>Other notes</h3>" + _list(survey.proposal.notes)
    return _section("profile", "Profile", labels + details + notes + markers + other)


def _projection_place(issue: ReviewIssue, *, anchors: Mapping[str, str]) -> str:
    """Show the window, value and places a projection issue names.

    A check's issue names them in ``details`` as ``window``, ``pointer`` and
    ``places``, a ``window_uncited`` issue its ``window`` and the window's units as
    ``places``, a ``section_uncited`` issue the places the coverage report lists as
    ``places``, and a ``values_differ`` issue each window's sources. Both it and
    ``domain_invalid`` name a ``pointer`` into ``domain.json``'s value.
    A verifier issue names its ``window`` and, in ``ref``, a JSON Pointer into
    that window's answer, or a place.

    Parameters
    ----------
    issue
        The issue, from projection.
    anchors
        The report anchor for each published object ID.

    Returns
    -------
    str
        The window's ID as code, the pointer as code, and a link for each place, or
        ``-`` when the issue names none of them.
    """

    details = issue.details
    window, pointer, places = (
        details.get("window"),
        details.get("pointer"),
        details.get("places"),
    )
    parts = []
    if isinstance(window, str):
        parts.append(f"<code>{_escape(window)}</code>")
    if isinstance(pointer, str):
        parts.append(
            _object_field(pointer, anchors=anchors, object_id=details.get("object"))
        )
    if issue.check == "values_differ":
        parts.append(_conflict_review(details.get("values")))
        return "<br>".join(parts)
    ref = details.get("ref")
    if isinstance(ref, str) and (ref == "" or ref.startswith("/")):
        parts.append(f"{_schema_path(ref)} in its answer")
    elif isinstance(ref, str):
        places = [ref]
    if isinstance(places, list):
        named = [place for place in places if isinstance(place, str)]
        if named:
            parts.append(_place_links(named))
    return " ".join(parts) or "-"


def _projection_section(
    domain: DomainFile, *, anchors: Mapping[str, str], coverage: DomainCoverageFile
) -> str:
    """Show the filled domain, its windows and objects, and the coverage report.

    Parameters
    ----------
    domain
        The filled domain.
    anchors
        The report anchor for each published object ID.
    coverage
        Its coverage report.

    Returns
    -------
    str
        The section's HTML, with the counts and what the verifier did, the filled
        value as indented JSON, a table of the windows' answers, a table of the
        objects, the places nothing cites, and the answers sent back for a verbatim
        string and the fields that answers gave different values when there are
        any. The step's review issues are in the review section.
    """

    uncited = Counter(
        place.reason for section in coverage.sections for place in section.places
    )
    reasons = ", ".join(
        f"{count} {_UNCITED_REASONS[reason]}" for reason, count in uncited.items()
    )
    issues = len(domain.issues)
    counts = [
        ("Windows", str(len(domain.answers))),
        ("Objects", str(len(domain.objects))),
        ("Verbatim strings", str(len(domain.strings))),
        ("Missing or excluded components", reasons or "none"),
        ("Review issues", f"{issues} issue{'' if issues == 1 else 's'}"),
        ("Verifier", _answers_verifier(domain.answers)),
    ]
    value = json.dumps(domain.value, ensure_ascii=False, indent=2)
    parts = [
        _definitions(counts),
        "<h3>Filled domain</h3>",
        f'<pre class="schema-json" dir="ltr"><code>{_escape(value)}</code></pre>',
        "<h3>Windows</h3>",
        _answers_table(domain.answers)
        if domain.answers
        else "<p>No unit was placed, so no window was filled.</p>",
        "<h3>Objects</h3>",
        _objects_table(domain.objects, anchors=anchors)
        if domain.objects
        else "<p>None.</p>",
        "<h3>Source support</h3>",
        "<p>Attribution does not establish accuracy. Ranges use zero-based "
        "character positions and exclude the end position.</p>",
        _table(
            caption="Sources of final values",
            headers=["Pointer", "Basis", "Place", "Pages", "Component"],
            rows=[
                [
                    part.pointer,
                    part.basis,
                    _Html(_place_links([part.place])),
                    _page_numbers(part.pages),
                    _component(part),
                ]
                for part in coverage.support
            ],
        )
        if coverage.support
        else "<p>No attributed values.</p>",
        "<h3>Uncited places</h3>",
        _coverage_tables(coverage.sections),
    ]
    if coverage.verbatim_retries:
        parts += [
            "<h3>Answers sent back for a verbatim string</h3>",
            _retries_table(coverage.verbatim_retries),
        ]
    if coverage.conflicts:
        parts += [
            "<h3>Fields given different values</h3>",
            _conflicts_table(coverage.conflicts, anchors=anchors),
        ]
    return _section("projection", "Projection", "".join(parts))


def _repeated_lines_table(facts: Facts, *, survey: PdfSurvey | None) -> str:
    """List the repeated lines and what the survey made of each.

    Parameters
    ----------
    facts
        The measured facts.
    survey
        The survey, if any.

    Returns
    -------
    str
        A ``table`` element.
    """

    meaning: dict[str, str] = {}
    if survey is not None:
        for artifact in survey.proposal.artifacts:
            for line_id in artifact.repeated_line_ids:
                meaning[line_id] = f"artifact {artifact.id}: {artifact.description}"
        for line in survey.proposal.non_artifact_lines:
            meaning[line.repeated_line_id] = f"content: {line.reason}"
    return _table(
        caption="Repeated lines",
        headers=["ID", "Text", "Pages", "Band", "Survey"],
        rows=[
            [
                line.id,
                line.text,
                str(len(line.pages)),
                line.band,
                meaning.get(line.id, "-"),
            ]
            for line in facts.repeated_lines
        ],
    )


def _retries_table(retries: list[VerbatimRetry]) -> str:
    """List the answers sent back because a verbatim string differed from its text.

    Parameters
    ----------
    retries
        The coverage report's verbatim retries, in window order.

    Returns
    -------
    str
        A ``table`` element.
    """

    return _table(
        caption=None,
        headers=["Window", "Agent", "Answer", "Problems"],
        rows=[
            [
                retry.window,
                retry.agent,
                str(retry.attempt),
                _Html(_list([failure.message for failure in retry.failures])),
            ]
            for retry in retries
        ],
    )


def _review_row(
    issue: ReviewIssue, *, anchors: Mapping[str, str], item_units: dict[str, str]
) -> list[str]:
    """Write a review issue's row in the review section, linked to where it is.

    A break's issue links to the break's card, and an assembly or translation issue
    to its page and to its unit's card when a unit applies. A domain schema issue,
    which has no page, shows the section, unit, box, text or schema path it names,
    and a projection issue the window, value and places it names. Any other issue
    links to its page and to the box it names.

    Parameters
    ----------
    issue
        The issue.
    anchors
        The report anchor for each published object ID.
    item_units
        The ID of the unit that holds each page item, by the item's ID.

    Returns
    -------
    list[str]
        The issue's check, page or pages, item or unit, and message, or for a domain
        schema or projection issue, its check, what it names and its message.
    """

    if issue.step == _SCHEMA_STEP:
        return [issue.check, _Html(_schema_place(issue)), _issue_text(issue)]
    if issue.step == _PROJECTION_STEP:
        return [
            issue.check,
            _Html(_projection_place(issue, anchors=anchors)),
            _issue_text(issue),
        ]
    index, item_id = issue.page_index, issue.item_id
    if issue.step == _BREAKS_STEP and index is not None:
        place = _Html(
            f'<a class="ref" href="#{_break_anchor(index)}">{index + 1} and '
            f"{index + 2}</a>"
        )
        return [issue.check, place, item_id or "-", _issue_text(issue)]
    page = _Html(
        "-"
        if index is None
        else f'<a class="ref" href="#page-{index}">{index + 1} (index {index})</a>'
    )
    if issue.step in _UNIT_STEPS:
        unit_id = _issue_unit(issue, item_units=item_units)
        unit = _Html("-" if unit_id is None else _unit_link(unit_id))
        return [issue.check, page, unit, _issue_text(issue)]
    item = _Html("-" if item_id is None else _item_link(item_id))
    return [issue.check, page, item, _issue_text(issue)]


def _review_section(
    review: list[ReviewIssue], *, anchors: Mapping[str, str], item_units: dict[str, str]
) -> str:
    """Show the review issues, counted by check, then by step and page.

    Parameters
    ----------
    review
        The run's review issues.
    anchors
        The report anchor for each published object ID.
    item_units
        The ID of the unit that holds each page item, by the item's ID.

    Returns
    -------
    str
        The section's HTML, with a heading for each step that has issues.
    """

    if not review:
        return _section("review", "Review issues", "<p>None.</p>")
    counts = Counter(issue.check for issue in review)
    parts = [_definitions([(check, str(count)) for check, count in counts.items()])]
    for step in dict.fromkeys(issue.step for issue in review):
        # Issues about the whole PDF come first, then by page; the order is otherwise
        # kept.
        issues = sorted(
            (issue for issue in review if issue.step == step),
            key=lambda issue: -1 if issue.page_index is None else issue.page_index,
        )
        if step == _SCHEMA_STEP:
            headers = ["Check", "Section, unit, box or schema path", "Issue"]
        elif step == _PROJECTION_STEP:
            headers = ["Check", "Window, value or place", "Issue"]
        else:
            place = "Pages" if step == _BREAKS_STEP else "Page"
            part = "Unit" if step in _UNIT_STEPS else "Item"
            headers = ["Check", place, part, "Issue"]
        parts.append(
            f"<h3>{_escape(_STEP_TITLES.get(step, step))}</h3>"
            + _table(
                caption=None,
                headers=headers,
                rows=[
                    _review_row(issue, anchors=anchors, item_units=item_units)
                    for issue in issues
                ],
            )
        )
    return _section("review", "Review issues", "".join(parts))


def _run_header(
    record: RunRecord,
    *,
    breaks: list[BreakFile],
    pages: list[PageFile],
    survey: PdfSurvey | None,
) -> str:
    """Show which PDF the run processed, how it ended and with which models.

    Parameters
    ----------
    record
        The run's record.
    breaks
        The verdicts, for the page-break verification model.
    pages
        The page files of the selected pages, for the page extraction model.
    survey
        The survey, if any, for its model.

    Returns
    -------
    str
        A ``header`` element.
    """

    pdf = record.pdf
    items = [("Status", record.status)]
    if survey is not None:
        items.append(("Survey model", survey.inputs.model))
    if pages:
        items.append(("Page extraction model", pages[0].inputs.model))
    if breaks:
        items.append(("Page-break verification model", breaks[0].inputs.model))
    items += [
        ("PDF", f"{pdf.path} ({pdf.page_count} pages, {pdf.bytes:,} bytes)"),
        ("SHA-256", pdf.sha256),
        ("Selected pages", str(record.settings.get("pages") or "all")),
        ("Verification requested", _verification_choices(record)),
        ("Run", record.run_id),
        ("Started", f"{record.started_at:%Y-%m-%d %H:%M:%S} UTC"),
    ]
    if record.ended_at is not None:
        items.append(("Ended", f"{record.ended_at:%Y-%m-%d %H:%M:%S} UTC"))
    if record.error is not None:
        items.append(("Error", record.error))
    name = Path(pdf.path).name
    return f"<header><h1>{_escape(name)}</h1>{_definitions(items)}</header>"


def _schema_entry(path: str | None, *, nodes: set[str], reason: str | None) -> str:
    """Show where an entry of the domain schema's notes puts its content.

    Parameters
    ----------
    path
        The entry's schema path, or ``None`` when it is left out.
    nodes
        The schema's actual node paths, including the root.
    reason
        Why the entry is left out, or ``None``.

    Returns
    -------
    str
        The schema path, a deliberate exclusion or a missing decision.
    """

    if path is None:
        if not _exclusion_reason(path=path, reason=reason):
            return "not placed (no single exclusion with a nonblank reason)"
        return f"left out ({reason})"
    if path not in nodes:
        return _Html(f"unknown path {_schema_path(path)}")
    return _Html(_schema_path(path))


def _schema_path(path: str) -> str:
    """Show a JSON Pointer, of a schema node or of a value, as code.

    Parameters
    ----------
    path
        The JSON Pointer.

    Returns
    -------
    str
        A ``code`` element. The root's pointer is empty, so it shows as ``the root``,
        as the checks' messages name it.
    """

    return f'<code dir="ltr">{_escape(path or "the root")}</code>'


def _schema_place(issue: ReviewIssue) -> str:
    """Show the section, unit, box, text or schema path a domain schema issue names.

    A check's issue names them in ``details`` as ``section``, ``part``,
    ``before_first_heading`` and ``path``. A verifier issue names one in ``ref``: a
    JSON Pointer when it starts with ``/`` or is empty (the root),
    ``before_first_heading``, a box's ID, or else a unit's ID, such as a section's
    heading unit.

    Parameters
    ----------
    issue
        The issue, from the domain schema.

    Returns
    -------
    str
        The text before the first heading, a link to each unit's card, each box's ID
        and each path as code, or ``-`` when the issue names none of them.
    """

    details = issue.details
    section, part, path = (
        details.get("section"),
        details.get("part"),
        details.get("path"),
    )
    before = details.get("before_first_heading") is True
    ref = details.get("ref")
    if isinstance(ref, str):
        if ref == "" or ref.startswith("/"):
            path = ref
        elif ref == "before_first_heading":
            before = True
        else:
            part = ref
    parts = []
    if before:
        parts.append("the text before the first heading")
    if isinstance(section, str):
        parts.append(_unit_link(section))
    if isinstance(part, str):
        parts.append(_unit_or_box(part))
    if isinstance(path, str):
        parts.append(_schema_path(path))
    return " ".join(parts) or "-"


def _schema_section(notes: SchemaNotesFile) -> str:
    """Show the domain schema, where it came from and where the content goes.

    Parameters
    ----------
    notes
        The domain schema's notes.

    Returns
    -------
    str
        The section's HTML, with the source, the counts and what the verifier did,
        the schema as indented JSON, a table of the notes' entries, and the model
        answer the notes come from when there is one. The step's review issues are in
        the review section.
    """

    nodes = {path for path, _ in schema_nodes(notes.domain_schema)}
    exclusions = _section_exclusions([s for s in notes.sections if s.heading_path])
    mapped = sum(section.path in nodes for section in notes.sections)
    left = len(exclusions)
    summary = f"{mapped} mapped, {left} left out"
    unknown = sum(s.path is not None and s.path not in nodes for s in notes.sections)
    if unknown:
        summary += f", {unknown} with unknown paths"
    if unplaced := len(notes.sections) - mapped - left - unknown:
        summary += f", {unplaced} not placed"
    issues = len(notes.issues)
    before = notes.before_first_heading
    if before is None:
        before_text = "none"
    elif before.path is not None:
        before_text = "mapped" if before.path in nodes else "unknown path"
    elif _exclusion_reason(path=before.path, reason=before.reason):
        before_text = "left out"
    else:
        before_text = "not placed"
    placed = len(notes.parts)
    counts = [
        ("Source", _SCHEMA_SOURCES[notes.schema_source]),
        ("Schema file", notes.schema_file),
        ("Model", notes.inputs.model),
        ("Sections", summary),
        ("Before the first heading", before_text),
        (
            "Units and boxes",
            f"{placed} placed on {'its' if placed == 1 else 'their'} own",
        ),
        ("Review issues", f"{issues} issue{'' if issues == 1 else 's'}"),
        (
            "Verifier",
            "no verifier ran"
            if notes.answer is None
            else _answers_verifier([notes.answer]),
        ),
    ]
    schema = json.dumps(notes.domain_schema, ensure_ascii=False, indent=2)
    rows: list[list[str]] = []
    if before is not None:
        rows.append(
            [
                "Before the first heading",
                "-",
                _schema_entry(before.path, nodes=nodes, reason=before.reason),
            ]
        )
    rows += [
        [
            " / ".join(section.heading_path),
            _Html(_unit_link(section.unit)),
            _schema_entry(
                section.path, nodes=nodes, reason=exclusions.get(section.unit)
            ),
        ]
        for section in notes.sections
    ]
    for part in notes.parts:
        # An empty heading path means the unit or box sits before the first heading. A
        # null one means it has no place in the outline.
        if part.heading_path is None:
            where = "-"
        else:
            where = " / ".join(part.heading_path) or "Before the first heading"
        rows.append(
            [
                where,
                _Html(_unit_or_box(part.id)),
                _schema_entry(part.path, nodes=nodes, reason=None),
            ]
        )
    parts = [
        _definitions(counts),
        "<h3>Schema</h3>",
        f'<pre class="schema-json" dir="ltr"><code>{_escape(schema)}</code></pre>',
        "<h3>Entries</h3>",
        _table(
            caption=None,
            headers=["Where", "Unit or box", "Schema path or reason"],
            rows=rows,
        )
        if rows
        else "<p>The document has no sections and no text to map.</p>",
    ]
    if notes.answer is not None:
        parts += ["<h3>Model answer</h3>", _answers_table([notes.answer])]
    return _section("domain-schema", "Domain schema", "".join(parts))


def _section(anchor: str, title: str, body: str) -> str:
    """Wrap HTML in a section with a heading.

    Parameters
    ----------
    anchor
        The section's ID, for links and its heading.
    title
        The heading's text.
    body
        The section's HTML.

    Returns
    -------
    str
        A ``section`` element labeled by its heading.
    """

    return (
        f'<section aria-labelledby="{anchor}-title"><h2 id="{anchor}-title">'
        f"{_escape(title)}</h2>{body}</section>"
    )


def _short_name(name: str) -> str:
    """Shorten a form field's full name to its last part, for a box on the page.

    Parameters
    ----------
    name
        The field's fully qualified name.

    Returns
    -------
    str
        The last part of the name, without a trailing index.

    Examples
    --------
    >>> _short_name("topmostSubform[0].Page1[0].f1_01[0]")
    'f1_01'
    """

    return re.sub(r"\[\d+\]$", "", name.rsplit(".", 1)[-1])


def _survey_verifier_text(survey: PdfSurvey) -> str:
    """Say what the verifier made of the survey, reviewed whole or in page ranges.

    Parameters
    ----------
    survey
        The survey.

    Returns
    -------
    str
        ``passed``, or the problems the verifier found and whether its correction
        was kept, for the whole survey or for each page range it reviewed, or ``no
        verifier ran``.
    """

    reviewed = [r for r in survey.ranges if r.verification is not None]
    if survey.verification is not None or not reviewed:
        return _verifier_text(survey.verification)
    return "; ".join(
        f"{_page_span(r.first_page_index, r.last_page_index)}: "
        f"{_verifier_text(r.verification)}"
        for r in reviewed
    )


def _table(*, caption: str | None, headers: list[str], rows: list[list[str]]) -> str:
    """Build a table of plain-text cells.

    Parameters
    ----------
    caption
        The table's caption, or ``None`` for a table under its own heading.
    headers
        The column headings.
    rows
        The cells, row by row. A cell given as `_Html` is put in as it is; any other
        cell is escaped.

    Returns
    -------
    str
        A ``table`` element.
    """

    head = "".join(f'<th scope="col">{_escape(header)}</th>' for header in headers)
    body = "".join(
        "<tr>"
        + "".join(
            f"<td>{cell if isinstance(cell, _Html) else _escape(cell)}</td>"
            for cell in row
        )
        + "</tr>"
        for row in rows
    )
    title = "" if caption is None else f"<caption>{_escape(caption)}</caption>"
    return f"<table>{title}<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def _text_attributes(text: Text) -> str:
    """Write the direction and language attributes for a text of the document.

    Parameters
    ----------
    text
        The text.

    Returns
    -------
    str
        ``dir="auto"``, with the text's language when it has one.
    """

    language = "" if text.language is None else f' lang="{_escape(text.language)}"'
    return f' dir="auto"{language}'


def _translation_counts(
    document: DocumentFile, *, texts: list[Text]
) -> list[tuple[str, str]]:
    """Count the document's translations, for the document's counts.

    Parameters
    ----------
    document
        The document.
    texts
        Every text of the document.

    Returns
    -------
    list[tuple[str, str]]
        The translations' term and value, such as ``34 of 35 texts into fr, 30 with
        a plain version``, then what translation's verifier made of its answers;
        empty when the document has no translations.
    """

    translation = document.translation
    if translation is None:
        return []
    held = sum(text.translation is not None for text in texts)
    plain = sum(text.translation_plain is not None for text in texts)
    made = f"{translation.translated_at:%Y-%m-%d %H:%M:%S} UTC"
    return [
        (
            "Translations",
            f"{held} of {len(texts)} texts into {translation.language}, {plain} with "
            f"a plain version, made {made}",
        ),
        ("Translation verifier", _answers_verifier(translation.answers)),
    ]


def _unit_card(
    unit: Unit, *, boxed: set[int], issues: list[ReviewIssue], language: str | None
) -> str:
    """Show one unit: its ID, kind, role, label and pages, its content and its pieces.

    Parameters
    ----------
    unit
        The unit.
    boxed
        The pages whose boxes the report draws, which links can go to.
    issues
        The assembly and translation issues about the unit.
    language
        The language of the document's translations, as a BCP-47 tag; ``None`` when
        the document has none.

    Returns
    -------
    str
        An ``li`` element, with an anchor that links to the unit go to.
    """

    unit_id = _escape(unit.id)
    numbers = ", ".join(str(index + 1) for index in unit.pages)
    pages = f"page {numbers}" if len(unit.pages) == 1 else f"pages {numbers}"
    about = [str(unit.kind), str(unit.role), unit.label, pages]
    meta = f"<strong>{unit_id}</strong>, {_escape(', '.join(about))}"
    if unit.joined:
        meta += ", joined across pages"
    if unit.container is not None:
        meta += f", in container {_container_link(unit.container)}"
    if unit.caption_of is not None:
        meta += ", caption of " + ", ".join(map(_unit_link, unit.caption_of))
    if unit.section_path:
        meta += ", in section " + " / ".join(map(_unit_link, unit.section_path))
    pieces = ", ".join(
        _page_item_link(piece.item, boxed=boxed, page_index=piece.page_index)
        + " "
        + _container_parent(
            boxed=boxed,
            page_index=piece.page_index,
            parent=piece.container,
            status=piece.status,
        )
        for piece in unit.pieces
    )
    flags = (
        '<div class="item-issues"><p>Review issues:</p>'
        + _list([_issue_text(issue) for issue in issues])
        + "</div>"
        if issues
        else ""
    )
    return (
        f'<li class="item" id="unit-{unit_id}"><p class="item-meta">{meta}</p>'
        f"{_unit_content(unit)}{_unit_plain(unit)}"
        f"{_unit_translation(unit, language=language)}"
        f'<p class="item-meta">From {pieces}</p>{flags}</li>'
    )


def _unit_content(unit: Unit) -> str:
    """Show a unit's content: its text, entries, table, field or figure.

    Parameters
    ----------
    unit
        The unit.

    Returns
    -------
    str
        The content's HTML, with each text's language and its own writing direction.
    """

    parts: list[str] = []
    text = unit.text
    if text is not None and unit.kind == ItemKind.CODE:
        parts.append(
            f"<pre{_text_attributes(text)}><code>{_escape(text.text)}</code></pre>"
        )
    elif text is not None:
        parts.append(
            f'<p class="item-text"{_text_attributes(text)}>{_escape(text.text)}</p>'
        )
    if unit.latex is not None:
        parts.append(f'<p><code dir="ltr">{_escape(unit.latex)}</code></p>')
    if unit.entries:
        parts.append(_unit_entries(unit.entries))
    if unit.table is not None:
        parts.append(_unit_table(unit.table))
    if unit.field is not None:
        parts.append(_unit_field(unit.field))
    if unit.figure is not None:
        parts.append(_unit_figure(unit.figure))
    return "".join(parts)


def _unit_entries(entries: list[UnitEntry]) -> str:
    """Show a list unit's entries, each with its printed marker and its nesting.

    Parameters
    ----------
    entries
        The entries, in reading order.

    Returns
    -------
    str
        A ``ul`` element.
    """

    rows = "".join(
        f'<li style="--level:{entry.level}"{_text_attributes(entry.text)}>'
        + (
            f'<span class="marker">{_escape(entry.marker)}</span> '
            if entry.marker
            else ""
        )
        + f"{_escape(entry.text.text)}</li>"
        for entry in entries
    )
    return f'<ul class="entries">{rows}</ul>'


def _unit_field(field: UnitField) -> str:
    """Show a form field unit's type, prompt and value.

    Parameters
    ----------
    field
        The field's content.

    Returns
    -------
    str
        A ``dl`` element.
    """

    lines = [("Field type", str(field.field_type))]
    if field.prompt is not None:
        lines.append(("Prompt", field.prompt.text))
    if field.checked is not None:
        lines.append(("Marked", "yes" if field.checked else "no"))
    if field.value is not None or field.checked is None:
        lines.append(("Value", "empty" if field.value is None else field.value.text))
    if field.options:
        lines.append(("Options", ", ".join(option.text for option in field.options)))
    if field.fillable_name is not None:
        lines.append(("Fillable field", field.fillable_name))
    return _definitions(lines)


def _unit_figure(figure: UnitFigure) -> str:
    """Show a figure unit's crop, its description and any text inside it.

    Parameters
    ----------
    figure
        The figure's content.

    Returns
    -------
    str
        The figure's HTML.
    """

    description = figure.description
    text = (
        f'<p class="item-text"{_text_attributes(figure.text)}>'
        f"{_escape(figure.text.text)}</p>"
        if figure.text is not None
        else ""
    )
    crop = (
        "<p>Invalid figure box. No crop is available.</p>"
        if figure.crop is None
        else f'<img class="crop" src="{_escape(figure.crop)}" '
        f'alt="{_escape(description.text)}" loading="lazy">'
    )
    return (
        crop
        + f"<p{_text_attributes(description)}>{_escape(description.text)}</p>{text}"
    )


def _unit_plain(unit: Unit) -> str:
    """Show the plain versions of a unit's texts that differ from the texts.

    Parameters
    ----------
    unit
        The unit.

    Returns
    -------
    str
        Each different text and its plain version, once each, in the unit's order,
        or nothing when no plain version differs.
    """

    rows = "".join(
        dict.fromkeys(
            f"<li{_text_attributes(text)}>{_escape(text.text)} &rarr; "
            f"{_escape(text.plain)}</li>"
            for text in unit_texts(unit)
            if text.plain is not None and text.plain != text.text
        )
    )
    return (
        f'<div class="item-plain"><p>Plain versions:</p><ul>{rows}</ul></div>'
        if rows
        else ""
    )


def _unit_link(unit_id: str) -> str:
    """Link to a unit's card in the document section.

    Parameters
    ----------
    unit_id
        The unit's ID.

    Returns
    -------
    str
        An ``a`` element showing the ID.
    """

    escaped = _escape(unit_id)
    return f'<a class="ref" href="#unit-{escaped}">{escaped}</a>'


def _unit_or_box(part_id: str) -> str:
    """Show a unit's ID as a link to its card, or a box's ID as code.

    Parameters
    ----------
    part_id
        The ID of a unit or box, as ``document.json`` gives it.

    Returns
    -------
    str
        An ``a`` element for a unit, or a ``code`` element for a box.
    """

    if part_id.startswith(_BOX_PREFIX):
        return f"<code>{_escape(part_id)}</code>"
    return _unit_link(part_id)


def _unit_table(table: UnitTable) -> str:
    """Show a table unit as an HTML table, with its spans, header rows and figures.

    Every row goes in one row group, with header-row cells as ``th``, as in
    `_item_table`.

    Parameters
    ----------
    table
        The table's content.

    Returns
    -------
    str
        A ``table`` element.
    """

    def cell_html(cell: UnitCell, *, header: bool) -> str:
        """Write one cell, with its spans, its text and links to its figures."""

        tag = "th" if header else "td"
        spans = (f' colspan="{cell.col_span}"' if cell.col_span > 1 else "") + (
            f' rowspan="{cell.row_span}"' if cell.row_span > 1 else ""
        )
        scope = ' scope="col"' if header else ""
        text = cell.text
        attributes = "" if text is None else _text_attributes(text)
        content = [] if text is None else [_escape(text.text)]
        content += [_unit_link(figure) for figure in cell.figures]
        return f"<{tag}{scope}{spans}{attributes}>{' '.join(content)}</{tag}>"

    rows = [
        "<tr>"
        + "".join(cell_html(cell, header=number < table.header_rows) for cell in row)
        + "</tr>"
        for number, row in enumerate(table.rows)
    ]
    return f'<table class="item-table"><tbody>{"".join(rows)}</tbody></table>'


def _unit_translation(unit: Unit, *, language: str | None) -> str:
    """Show the translations of a unit's texts, each with its plain version.

    Parameters
    ----------
    unit
        The unit.
    language
        The language of the translations, as a BCP-47 tag; ``None`` when the
        document has none.

    Returns
    -------
    str
        Each translation, once each, in the unit's order, followed by its plain
        version when that differs, or nothing when the unit holds no translation.
    """

    if language is None:
        return ""
    rows = "".join(
        dict.fromkeys(
            f'<li dir="auto" lang="{_escape(language)}">{_escape(text.translation)}'
            + (
                f" &rarr; {_escape(text.translation_plain)}"
                if text.translation_plain not in {None, text.translation}
                else ""
            )
            + "</li>"
            for text in unit_texts(unit)
            if text.translation is not None
        )
    )
    return (
        f'<div class="item-translation"><p>Translation into {_escape(language)}:</p>'
        f"<ul>{rows}</ul></div>"
        if rows
        else ""
    )


def _unresolved_figures(links: list[UnresolvedFigure], *, boxed: set[int]) -> str:
    """Link each picture to its original page item without naming a new cell."""

    rows = []
    for link in links:
        source = link.source
        item = _page_item_link(source.item, boxed=boxed, page_index=source.page_index)
        rows.append(
            [
                str(source.page_index + 1),
                _Html(item),
                str(source.row),
                str(source.cell),
                _Html(_unit_link(link.figure)),
            ]
        )
    return _table(
        caption="Original placements without an identified cell in the joined table",
        headers=["Page", "Page item", "Row index", "Cell index", "Picture"],
        rows=rows,
    )


def _verification_choices(record: RunRecord) -> str:
    """Show each step's effective setting independently of its review outcome."""
    default = record.settings.get("verify")
    advanced = record.settings.get("advanced")
    choices = []
    for step in record.steps:
        settings = advanced.get(step.name) if isinstance(advanced, dict) else None
        override = settings.get("verify") if isinstance(settings, dict) else None
        enabled = default if override is None else override
        label = _STEP_TITLES.get(step.name, step.name)
        choices.append(f"{label} {'on' if enabled else 'off'}")
    return ", ".join(choices)


def _verifier_text(verification: PageVerification | SurveyVerification | None) -> str:
    """Say what the verifier made of the survey or a page.

    Parameters
    ----------
    verification
        The verifier's review of the survey or the page, or ``None`` when no
        verifier ran.

    Returns
    -------
    str
        ``passed``, the problems it found and whether its correction was kept, or
        ``no verifier ran``.
    """

    if verification is None:
        return "no verifier ran"
    verdict = verification.verdict
    if verdict.passed:
        return "passed"
    count = len(verdict.problems)
    problems = f"{count} problem{'' if count == 1 else 's'}"
    if verification.correction_applied:
        return f"found {problems} and its correction was kept"
    return f"found {problems}, listed for review"


def _warnings_section(record: RunRecord) -> str:
    """Show the run's warnings.

    Parameters
    ----------
    record
        The run's record.

    Returns
    -------
    str
        The section's HTML, or nothing when the run gave no warnings.
    """

    if not record.warnings:
        return ""
    return _section(
        "warnings",
        "Warnings",
        _list([f"{warning.code}: {warning.message}" for warning in record.warnings]),
    )


@dataclass(frozen=True)
class ReportInputs:
    """What a report is written from: the run's record and the files it has."""

    break_pages: dict[int, PageFile]
    """The page files the verdicts were judged from, by page index. They can include
    pages the run did not select."""

    breaks: list[BreakFile]
    """The verdicts, in break order."""

    chain_windows: dict[str, list[ChainWindow]]
    """The windows of each chain answer file joined in windows of pages that the
    document was built from, by the file's path relative to the output folder."""

    document: DocumentFile | None
    """The document, if the run assembled or reused one."""

    domain: DomainFile | None
    """The filled domain, if the run's projection wrote or reused one."""

    domain_coverage: DomainCoverageFile | None
    """The coverage report, with ``domain``."""

    facts: PdfFacts | None
    """The facts, if the run measured or reused them."""

    folder: OutputFolder
    """The output folder, where the report is written."""

    manifest: ReportManifest
    """The page images."""

    pages: list[PageFile]
    """The current page files, in page order. They can include pages the run did not
    select."""

    record: RunRecord
    """The run's record, as written to ``run.json``."""

    schema_notes: SchemaNotesFile | None
    """The domain schema's notes, if the run made or reused them."""

    survey: PdfSurvey | None
    """The survey, if the run made or reused one."""


def recovery_notice(recover_obscured: bool) -> str:
    """Say what the recovery setting means for the PDF's covered content.

    Parameters
    ----------
    recover_obscured
        Whether the run may recover content that the PDF covers.

    Returns
    -------
    str
        The notice, for the report and the summary.
    """

    if recover_obscured:
        choice = (
            "Recovery of intentionally concealed content is on. Covered material, "
            "including deliberate concealment, can reach other step providers, "
            "caches, files and the report."
        )
    else:
        choice = (
            "Recovery of intentionally concealed content is off. Some steps "
            "still send the original PDF to their providers."
        )
    return f"{choice} pydelity neither identifies redactions nor sanitizes the PDF."


def write_report(inputs: ReportInputs) -> Path:
    """Write ``report.html`` atomically, with the data the run has.

    Parameters
    ----------
    inputs
        The run's record, its files and the output folder.

    Returns
    -------
    Path
        The report's path.
    """

    record, survey, document = inputs.record, inputs.survey, inputs.document
    domain, coverage = inputs.domain, inputs.domain_coverage
    # Object IDs can contain arbitrary text. Keep it out of URL fragments.
    anchors = {}
    if domain is not None and coverage is not None:
        anchors = {
            obj.id: f"domain-object-{index}" for index, obj in enumerate(domain.objects)
        }
    item_units = (
        {}
        if document is None
        else {
            piece.item: unit.id
            for unit in [*document.units, *document.furniture]
            for piece in unit.pieces
        }
    )
    parts = [
        _run_header(record, breaks=inputs.breaks, pages=inputs.pages, survey=survey),
        "<main>",
        f"<p>{_escape(recovery_notice(inputs.folder.recover_obscured))}</p>",
        _cost_section(record),
        _warnings_section(record),
        _review_section(record.review, anchors=anchors, item_units=item_units),
    ]
    if survey is not None:
        parts.append(_profile_section(survey))
    if inputs.facts is not None:
        facts = inputs.facts
        parts.append(_facts_section(facts.facts, summary=facts.summary, survey=survey))
        parts.append(
            _pages_section(
                facts=facts.facts,
                manifest=inputs.manifest,
                pages=inputs.pages,
                review=[
                    issue
                    for issue in record.review
                    if _issue_unit(issue, item_units=item_units) is None
                ],
                survey=survey,
            )
        )
    parts.append(
        _breaks_section(
            inputs.breaks, manifest=inputs.manifest, pages=inputs.break_pages
        )
    )
    if document is not None:
        # Links go to the item boxes of the extracted pages the pages section shows.
        shown = {image.index for image in inputs.manifest.pages}
        boxed = (
            set()
            if inputs.facts is None
            else {page.page_index for page in inputs.pages} & shown
        )
        parts.append(
            _document_section(
                document,
                boxed=boxed,
                item_units=item_units,
                review=record.review,
                windows=inputs.chain_windows,
            )
        )
    if inputs.schema_notes is not None:
        parts.append(_schema_section(inputs.schema_notes))
    if domain is not None and coverage is not None:
        parts.append(_projection_section(domain, anchors=anchors, coverage=coverage))
    parts.append("</main>")

    stylesheet = files("pydelity.report").joinpath("report.css").read_text("utf-8")
    title = f"pydelity report: {Path(record.pdf.path).name}"
    document = (
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{_escape(title)}</title>\n<style>\n{stylesheet}</style>\n</head>\n"
        f"<body>\n{''.join(parts)}\n</body>\n</html>\n"
    )
    data = document.encode("utf-8")
    folder = inputs.folder
    folder.save(
        REPORT_FILE_NAME,
        Basis(
            key=digest(data),
            links={
                name: folder.digest(name) or ""
                for name in (MANIFEST_FILE_NAME, RUN_FILE_NAME)
            },
        ),
        data=data,
    )
    return folder.folder / REPORT_FILE_NAME
