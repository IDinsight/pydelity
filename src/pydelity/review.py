"""The review list: problems a person should check, from every step.

A step's checks find problems in a model's answer, and its hints compare the answer
with what pydelity measured or the survey found. Checks still failing on the kept
answer, and hint differences that no verifier accepted, become review issues. So do
the problems the verifiers of the survey, page extraction, assembly, translation, the
domain schema and projection find when their corrections are not kept, the ways
page-break verification's two judgments of a break differ, what assembly could not do
or the outline's model reported, where projection's answers disagree or its filled
schema fails validation, which sections the domain schema leaves out, and which
answers and reviews of the outline or the domain schema saw the document as text in
place of the PDF. Each step saves its own issues
with its output, and ``run.json`` lists them all. The check and hint names are part
of the ``run.json`` contract.
"""

# Standard Library
from functools import cached_property
from typing import Literal, NamedTuple

# Third Party Library
from pydantic import BaseModel, ConfigDict

# Assembly's checks on each answer, in the order they run: on each chain's answer,
# on the outline and on each batch of plain versions. A failure may send the answer
# back. A decision at a break whose two judgments differ runs page-break
# verification's checks instead.
type AssemblyCheckName = Literal[
    "references",
    "kinds",
    "coverage",
    "verdict_joins",
    "tree",
    "order",
    "headings",
    "navigation",
    "plain_versions",
]

# Assembly also reports split chains, broken or inconsistent physical paths,
# unmatched titles, omitted headings and verdicts it could not apply. These
# issues never send an answer back.
type AssemblyIssueName = Literal[
    "chain_split",
    "container_ancestry",
    "contents_unmatched",
    "heading_left_out",
    "verdict_not_applied",
]

# Page-break verification's checks on each verdict, in the order they run. A failure
# may send the verdict back.
type BreakCheckName = Literal[
    "ids",
    "continues",
    "duplicates",
    "joins",
    "caption_links",
    "furniture",
    "header_rows",
    "repeats",
    "markers",
]

# Page-break verification's comparison of the verifier's verdict for a break with the
# kept verdict. Each difference between the two is a review issue.
type BreakComparisonName = Literal["verdicts_differ"]

# Page-break verification's hints, the comparisons of each verdict with what the
# survey found. A difference never sends the verdict back.
type BreakHintName = Literal["start_markers"]

# Page-break verification's other review issue, which is listed whatever the checks,
# hints and comparison found and never sends a verdict back: a box or table that a
# verdict records as a table on one page and a container on the other.
type BreakIssueName = Literal["box_forms_differ"]

# Page extraction's checks on each answer, in the order they run. A failure may send
# the answer back.
type ExtractionCheckName = Literal[
    "labels",
    "content",
    "languages",
    "boxes",
    "containers",
    "captions",
]

# Page extraction's hints, the comparisons of each answer with what code measured or
# the survey found about the page, in the order they run. A difference never sends
# the answer back.
type ExtractionHintName = Literal[
    "reading_order",
    "artifacts",
    "form_fields",
    "text_dropped",
    "text_added",
    "text_outside_box",
    "images_dropped",
    "styles_differ",
    "fills_differ",
]

# Page extraction's other review issue, which is recorded without sending the answer
# back: content that no label in the profile fits.
type ExtractionIssueName = Literal["no_matching_label"]

# Projection's checks on each answer for a window of the document, in the order they
# run. A failure may send the answer back.
type ProjectionCheckName = Literal["shape", "places", "citations", "verbatim"]

# Projection's other review issues, found once every answer is merged and never sent
# back: two answers that give one field different values, a part of the filled schema
# that fails validation against the domain schema, a kept answer that cites none of
# its window's units, and a section whose content the filled schema cites in part or
# not at all.
type ProjectionIssueName = Literal[
    "values_differ", "domain_invalid", "window_uncited", "section_uncited"
]

# The domain schema's checks on each answer, in the order they run: on a proposed
# schema and its mapping of the document, or on a mapping of the document to a schema
# the user gave or edited. A failure may send the answer back. A schema the user gave
# or edited is checked by ``keywords``, ``keys`` and ``verbatim`` before any request.
type SchemaCheckName = Literal[
    "keywords",
    "keys",
    "printed_keys",
    "verbatim",
    "enums",
    "other_text",
    "sections",
    "parts",
    "paths",
    "reach",
]

# The domain schema's other review issue, which never sends an answer back: a section
# of the outline that the kept proposal or mapping leaves out of the schema.
type SchemaIssueName = Literal["section_left_out"]

# The name of what found a review issue, in any step.
type IssueName = (
    AssemblyCheckName
    | AssemblyIssueName
    | BreakCheckName
    | BreakComparisonName
    | BreakHintName
    | BreakIssueName
    | ExtractionCheckName
    | ExtractionHintName
    | ExtractionIssueName
    | ProjectionCheckName
    | ProjectionIssueName
    | SchemaCheckName
    | SchemaIssueName
    | SurveyCheckName
    | SurveyHintName
    | TextFormIssueName
    | TranslationCheckName
    | VerifierIssueName
)

# Why a failure remains on a retained answer or its review.
type LeftBecause = Literal["model_kept", "rechecked", "retries_ran_out"]

# The steps whose problems go on the review list.
type StepName = Literal[
    "survey",
    "extraction",
    "page_breaks",
    "assembly",
    "translation",
    "schema",
    "projection",
]

# The survey's checks, C1 to C8 in order.
type SurveyCheckName = Literal[
    "labels",
    "regions",
    "rotation",
    "page_numbering",
    "artifacts",
    "writing_direction",
    "languages",
    "artifact_label",
]

# The survey's hints, the comparisons of each answer with what the probe measured, in
# the order they run. A difference never sends the answer back.
type SurveyHintName = Literal["rotation_differs", "page_number_differs"]

# Translation's checks on each answer, in the order they run: on each batch of
# translations and on each batch of their plain versions. A failure may send the
# answer back.
type TranslationCheckName = Literal["translations", "plain_versions"]

# An answer or review of assembly's outline or of the domain schema whose request
# carried the document's text in place of the PDF, because the request with the PDF
# was too long for the model's context window.
type TextFormIssueName = Literal["pages_as_text"]

# A problem the verifier of the survey, page extraction, assembly, translation, the
# domain schema or projection found whose correction was not kept.
type VerifierIssueName = Literal["verifier"]


class _Output(BaseModel):
    """Base for the models stored in output files."""

    model_config = ConfigDict(use_attribute_docstrings=True)


class CheckFailure(_Output):
    """A problem a check found in a model's answer, or a difference from a hint."""

    details: dict[str, object]
    """The values the problem is about. A survey check gives the proposed value and,
    where it applies, what it was checked against, such as
    ``{"proposed": 9, "page_count": 6}``, and a survey hint gives the measured value
    and the profile's, such as ``{"measured": 90, "profile": 0}``. A page extraction
    check or hint gives the ref that the model's answer gave the item or container,
    or ``None`` when no single one applies, such as ``{"item_ref": "t3"}``. That ref
    comes from the answer, and the page file's items have IDs instead. The
    ``text_outside_box`` hint also gives the ``share`` of the item's matched stored
    text whose center lies inside the item's box, such as
    ``{"item_ref": "t3", "share": 0.2}``. A page-break
    verification check or hint gives the IDs of the item, list entry or container it
    is about, and the row and cell of a table cell, such as ``{"item": "p0004-002"}``
    or ``{"cell": 1, "item": "p0004-002", "row": 0}``. A difference between two
    verdicts for the same break gives the ``field`` that differs, each verdict's value
    as ``kept`` and ``verifier``, the ``item`` and ``entry`` where the piece ends on
    the earlier page, and the ``cell`` of a cell join, such as
    ``{"entry": "p0004-002.3", "field": "join", "item": "p0004-002", "kept":
    "continue_entry", "verifier": "new_entry"}``. A domain schema check gives, where
    they apply, the JSON Pointer of the schema node it is about as ``path``, the
    heading unit's ID of the outline section it is about as ``section``, the ID of the
    unit or box it is about as ``part``, and ``before_first_heading`` as ``true`` for
    the entry for the text before the first heading, such as
    ``{"path": "/properties/grades"}`` or
    ``{"path": "/properties/grades/items", "section": "u-p0002-001"}``. A projection
    check gives the ID of the window it is about as ``window``, the JSON Pointer of the
    value in the answer as ``pointer`` and, where it applies, the places it is about as
    ``places``, such as ``{"places": ["u-p0003-007.2"], "pointer": "/grades/0",
    "window": "section:u-p0002-001"}``."""

    left_because: LeftBecause | None
    """Why this failure remains. ``model_kept`` records a repeated non-strict
    failure. ``retries_ran_out`` records a failure kept at the retry limit.
    ``rechecked`` identifies a finding from a local check on retained work.
    Hints, verdict differences and failures sent back to the model use ``None``."""

    message: str
    """What is wrong or differs, starting with the name of the check, hint or
    comparison."""

    page_index: int | None
    """The page the problem is on, or ``None`` when no single page applies."""

    strict: bool
    """Whether the failure goes back to the model while retries remain even when the
    model gives it again, because no document makes it right. False for a hint
    difference and a difference between two verdicts."""

    @cached_property
    def _condition(self) -> str | None:
        """Keep validator distinctions separate from the displayed failure.

        Pydantic copies cached values with a marked failure and excludes them
        from its fields, equality and serialized output.
        """

        return None


class Reason(NamedTuple):
    """Keep a stable condition alongside the explanation shown to the model."""

    condition: str
    message: str

    def __str__(self) -> str:
        """Show only the explanation in a diagnostic."""

        return self.message


class ReviewIssue(_Output):
    """A problem a person should review.

    It comes from a check that still failed on a step's kept answer, from a
    difference between the kept answer and a hint, or from a problem found another
    way, such as by a step's verifier.
    """

    check: IssueName
    """What found the problem: a check, a hint or another source. ``step`` says
    whose, since two steps can have checks and hints of the same name."""

    details: dict[str, object]
    """The values the problem is about. A survey hint gives values such as
    ``{"measured": 90, "profile": 0}``, and a check gives its failure's ``details``,
    such as ``{"item_ref": "t3"}`` on a page, ``{"item": "p0004-002"}`` on a page
    break, ``{"path": "/properties/grades", "section": "u-p0002-001"}`` in the
    domain schema, or ``{"pointer": "/grades/0", "window": "section:u-p0002-001"}`` in
    projection. A ``no_matching_label`` issue gives the ``kind`` and ``role`` that no
    label fits, with the items' refs and IDs (``item_refs``, ``item_ids``). A
    ``verifier`` issue gives the problem's ``category``, with its ``item_ref`` on a
    page. A ``verdicts_differ`` issue gives the difference's ``details``, with the
    ``field``, the ``kept`` and ``verifier`` values, and the ``item``, ``entry`` and
    ``cell`` where they apply. A ``box_forms_differ`` issue gives the box's ID on the
    page before the break and on the page after it (``earlier``, ``later``), and the
    ``verdict`` that records it, ``kept`` or ``verifier``. A ``pages_as_text`` issue
    gives the ``agent`` whose request carried the document's text in place of the PDF
    and the first and last page indexes it covers (``pages``). A
    ``section_left_out`` issue gives the section's heading ``unit``, its
    ``heading_path``, the sorted page indexes of its heading and content
    (``pages``) and the ``reason`` the answer gives for leaving it out. A
    ``section_uncited`` issue gives the section's heading ``unit``, ``None`` for the
    text before the first heading, its ``heading_path``, and the IDs and sorted page
    indexes of the places the coverage report lists for it, other than those left
    out (``places``, ``pages``)."""

    item_id: str | None
    """The item the problem is about, or ``None`` when no single item applies."""

    left_because: LeftBecause | None
    """Why the kept answer still has the check failure this issue comes from, as the
    failure's ``left_because`` gives it. ``None`` for an issue that does not come
    from a check failure on a kept answer."""

    message: str
    """What is wrong."""

    page_index: int | None
    """The page the problem is on, or ``None`` when no single page applies. For
    page-break verification, it is the page before the break."""

    step: StepName
    """The step whose check found the problem."""


def failure_condition(failure: CheckFailure) -> str | None:
    """Give the cause that a validator recorded with a failure.

    Parameters
    ----------
    failure
        The failure.

    Returns
    -------
    str | None
        The cause, or ``None`` when the validator named none or the failure was
        read from a file.
    """

    return failure._condition


def pages_as_text_issue(*, agent: str, page_count: int, step: StepName) -> ReviewIssue:
    """Record that a model saw the document as text, with no PDF.

    Parameters
    ----------
    agent
        The agent whose answer or review came from the text form of its request,
        such as ``outliner`` or ``verifier``.
    page_count
        The PDF's number of pages.
    step
        The step the request belongs to, ``assembly`` or ``schema``.

    Returns
    -------
    ReviewIssue
        A ``pages_as_text`` issue that gives the agent and the first and last page
        indexes, with no page and no item.
    """

    last = page_count - 1
    pages = "page 1" if last == 0 else f"pages 1 to {last + 1}"
    return ReviewIssue(
        check="pages_as_text",
        details={"agent": agent, "pages": [0, last]},
        item_id=None,
        left_because=None,
        message=f"pages_as_text: the {agent} saw {pages} as text, not as PDF pages, "
        "because the request with the PDF was longer than the model's context window",
        page_index=None,
        step=step,
    )


def with_condition(failure: CheckFailure, condition: str | None) -> CheckFailure:
    """Identify different causes that can have the same check and details.

    Parameters
    ----------
    failure
        The new failure.
    condition
        The cause, or ``None`` when the check and details already identify it.

    Returns
    -------
    CheckFailure
        The same failure with its cause set.
    """

    failure._condition = condition
    return failure
