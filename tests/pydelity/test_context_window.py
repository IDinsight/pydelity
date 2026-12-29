"""Tests for runs whose requests pass the model's context window.

The stand-in rejects a request as too long by what it carries, with each provider's
HTTP 400 for a request longer than the model's context window. The survey then reads
the PDF in page ranges, assembly joins a chain in windows of pages, and the outline
and the domain schema send the document's text in place of the PDF.
"""

# Standard Library
import contextlib
import json
import warnings

from collections.abc import Callable
from decimal import Decimal
from pathlib import Path

# Third Party Library
import pytest

# Package Library
import pydelity

from pydelity.assembling.schemas import ChainAnswerFile, DocumentFile
from pydelity.errors import (
    AssemblyError,
    BudgetExceededError,
    ProviderError,
    PydelityWarning,
    SchemaError,
)
from tests.fixtures.mock_providers import MockProviders, RecordedRequest

# The heading of the long document, on its first page.
_HEADING = "u-p0000-001"

# The Gemini and OpenAI models the tests choose for every step.
_GOOGLE = "google:gemini-4-neon"
_OPENAI = "openai:gpt-6.2-astra"

# The settings that turn on the verifiers of the survey, assembly and the domain
# schema, and no other.
_VERIFIERS: dict[str, object] = {
    "advanced": {step: {"verify": True} for step in ("assembly", "schema", "survey")}
}


def _images(request: RecordedRequest) -> int:
    """Count the images a model request holds.

    Parameters
    ----------
    request
        A model request the stand-in received.

    Returns
    -------
    int
        The number of image parts in its body, Gemini's inline images included.
    """

    def count(value: object) -> int:
        """Count the image parts of a body or any part of it."""

        if isinstance(value, dict):
            inline = value.get("inlineData")
            media = inline.get("mime_type", "") if isinstance(inline, dict) else ""
            image = value.get("type") in {"image", "input_image"}
            own = 1 if image or str(media).startswith("image/") else 0
            return own + sum(count(item) for item in value.values())
        if isinstance(value, list):
            return sum(count(item) for item in value)
        return 0

    return count(request.body)


def _model_requests(mock: MockProviders, *, start: int = 0) -> list[RecordedRequest]:
    """List the model requests the stand-in received.

    Parameters
    ----------
    mock
        The stand-in server.
    start
        How many of its requests to skip first.

    Returns
    -------
    list[RecordedRequest]
        Its model requests, in order.
    """

    return [request for request in mock.requests[start:] if request.route == "model"]


def _range_line(request: RecordedRequest) -> str | None:
    """Give the line that names a survey range request's pages.

    Parameters
    ----------
    request
        A survey request the stand-in received.

    Returns
    -------
    str | None
        The first sentence of the line that starts ``The PDF holds``, or
        ``None`` for a request about the whole PDF.
    """

    for text in request.texts:
        for line in text.splitlines():
            if line.startswith("The PDF holds "):
                return line.split(". ", 1)[0] + "."
    return None


def _survey_requests(mock: MockProviders) -> list[tuple[str, int, str | None]]:
    """Describe the survey's model requests the stand-in received.

    Parameters
    ----------
    mock
        The stand-in server.

    Returns
    -------
    list[tuple[str, int, str | None]]
        Each survey request's agent, status and range line, in order.
    """

    return [
        (str(request.agent), request.status, _range_line(request))
        for request in _model_requests(mock)
        if request.agent == "surveyor"
        or (request.agent == "verifier" and request.target is None)
    ]


def _uploads(mock: MockProviders) -> list[tuple[str, int]]:
    """List the PDFs uploaded to the stand-in with their page counts.

    Parameters
    ----------
    mock
        The stand-in server.

    Returns
    -------
    list[tuple[str, int]]
        Each upload's file name and page count, in order.
    """

    return [
        (str(request.body["filename"]), int(str(request.body["pages"])))
        for request in mock.requests
        if request.route == "upload"
    ]


@pytest.mark.parametrize(
    "model", [None, _GOOGLE, _OPENAI], ids=["Anthropic", "Google", "OpenAI"]
)
def test_a_pdf_too_long_for_one_request_runs_to_the_end_and_a_rerun_asks_nothing(
    long_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    model: str | None,
) -> None:
    """Each request too long for the model is split or sent as text, and the run ends.

    The model takes two PDF pages or three images at most. The survey reads the
    four pages in two ranges, each its own two-page PDF, each reviewed right after
    it is accepted. Assembly joins the four-page chain in windows of pages 0 to 2
    and 2 to 3, so every page is an image in one window and the break between pages
    2 and 3 lies inside one. The outline, the domain schema's proposal and both
    verifiers go again as text and list the pages they saw as text in ``run.json``
    and ``report.html``. A rerun sends no model request.
    """

    settings = _VERIFIERS | ({"model": model} if model else {})
    mock, document = long_pdf(
        run=settings, too_long=lambda size: size.pdf_pages > 2 or size.images > 3
    )

    assert _uploads(mock)[:3] == [
        ("blank.pdf", 4),
        ("blank-pages-0000-0001.pdf", 2),
        ("blank-pages-0002-0003.pdf", 2),
    ]
    first = (
        "The PDF holds pages 1 to 2 of a document of 4 pages, with the document's "
        "indexes 0 to 1."
    )
    second = (
        "The PDF holds pages 3 to 4 of a document of 4 pages, with the document's "
        "indexes 2 to 3."
    )
    assert _survey_requests(mock) == [
        ("surveyor", 400, None),
        ("surveyor", 200, first),
        ("verifier", 200, first),
        ("surveyor", 200, second),
        ("verifier", 200, second),
    ]
    result = pydelity.load("out")
    assert result.survey is not None
    assert [
        (one.first_page_index, one.last_page_index, one.verification is not None)
        for one in result.survey.ranges
    ] == [(0, 1, True), (2, 3, True)]
    assert [line.target for line in result.ledger if line.step == "survey"] == [
        "pages 1 to 2 (indexes 0 to 1)",
        "pages 1 to 2 (indexes 0 to 1)",
        "pages 3 to 4 (indexes 2 to 3)",
        "pages 3 to 4 (indexes 2 to 3)",
    ]

    chain = [
        (request.agent, request.status, _images(request))
        for request in _model_requests(mock)
        if "joiner" in {request.agent, request.reviews}
    ]
    assert chain == [
        ("joiner", 400, 4),
        ("joiner", 200, 3),
        ("verifier", 200, 3),
        ("joiner", 200, 2),
        ("verifier", 200, 2),
    ]
    (chain_file,) = Path("out/assembly").glob("chain-*.json")
    answer_file = ChainAnswerFile.model_validate_json(chain_file.read_text("utf-8"))
    windows = [
        (window.first_page_index, window.last_page_index)
        for window in answer_file.windows
    ]
    assert windows == [(0, 2), (2, 3)]
    joined = next(unit for unit in document.units if unit.id == "u-p0000-002")
    assert joined.text is not None
    assert joined.text.text == "A text that starts here goes on and on and ends here."
    assert joined.pages == [0, 1, 2, 3]

    assert result.record is not None
    assert (result.record.status, result.record.steps[-1].name) == (
        "completed",
        "projection",
    )
    as_text = [
        (issue.step, issue.details["agent"], issue.details["pages"])
        for issue in result.record.review
        if issue.check == "pages_as_text"
    ]
    assert as_text == [
        ("assembly", "outliner", [0, 3]),
        ("assembly", "verifier", [0, 3]),
        ("schema", "proposer", [0, 3]),
        ("schema", "verifier", [0, 3]),
    ]
    report = Path("out/report.html").read_text(encoding="utf-8")
    for agent in ("outliner", "proposer", "verifier"):
        assert (
            f"pages_as_text: the {agent} saw pages 1 to 4 as text, not as PDF pages"
            in report
        )
    sent = len(mock.requests)

    rerun = pydelity.run(
        "blank.pdf", config={"output_dir": "out", "pause": False} | settings
    )

    assert _model_requests(mock, start=sent) == []
    assert rerun.record is not None
    assert rerun.record.status == "completed"


def test_a_mapping_too_long_with_the_pdf_is_asked_and_reviewed_with_the_text(
    long_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
) -> None:
    """With a user's schema, the mapper and its verifier go again as text.

    Only the requests about the mapping are too long with the PDF. Each is sent
    again with the document's text and no PDF, the mapping is kept, the run ends,
    and the review list names both requests with the pages they saw as text.
    """

    Path("schema.json").write_text(
        json.dumps(
            {
                "additionalProperties": False,
                "properties": {"text": {"type": "string"}},
                "type": "object",
            }
        ),
        encoding="utf-8",
    )
    mapping = {
        "before_first_heading": None,
        "parts": [],
        "sections": [{"path": "/properties/text", "reason": None, "unit": _HEADING}],
    }
    mock, _ = long_pdf(
        mapping_answers=[mapping],
        run=_VERIFIERS | {"schema": "schema.json"},
        too_long=lambda size: (
            size.pdf_pages > 0 and "mapper" in {size.agent, size.reviews}
        ),
    )

    mapping_requests = [
        (request.agent, request.status, any("file_" in text for text in request.texts))
        for request in _model_requests(mock)
        if "mapper" in {request.agent, request.reviews}
    ]
    assert mapping_requests == [
        ("mapper", 400, True),
        ("mapper", 200, False),
        ("verifier", 400, True),
        ("verifier", 200, False),
    ]
    result = pydelity.load("out")
    assert result.schema_notes is not None
    assert result.record is not None
    assert (result.record.status, result.record.steps[-1].name) == (
        "completed",
        "projection",
    )
    as_text = [
        (issue.step, issue.details["agent"], issue.details["pages"])
        for issue in result.record.review
        if issue.check == "pages_as_text"
    ]
    assert as_text == [("schema", "mapper", [0, 3]), ("schema", "verifier", [0, 3])]


@pytest.mark.parametrize(
    ("agent", "error", "where", "step"),
    [
        ("outliner", AssemblyError, "Outline, outliner", "assembly"),
        ("proposer", SchemaError, "Domain schema, proposer", "schema"),
    ],
    ids=["outline", "domain schema"],
)
def test_a_document_whose_text_is_too_long_stops_the_run_naming_the_step(
    agent: str,
    error: type[Exception],
    long_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    step: str,
    where: str,
) -> None:
    """When the request with the PDF and its text form are both too long, the run stops.

    The error names the step, the agent and the model, says the document's text is
    too long for one request to it, and names the setting that chooses the step's
    model. ``run.json`` records the run as failed with that error.
    """

    with pytest.raises(error) as raised:
        long_pdf(too_long=lambda size: size.agent == agent)

    message = (
        f"{where}: the document's text is too long for one request to the {step} "
        f"model, anthropic:claude-opus-5-5, even with no PDF. Set "
        f"advanced.{step}.model to a model with a larger context window."
    )
    assert str(raised.value) == message
    record = pydelity.load("out").record
    assert record is not None
    assert record.status == "failed"
    assert record.error is not None
    assert message in record.error


def test_a_chain_whose_two_page_window_is_too_long_stops_with_the_provider_error(
    long_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
) -> None:
    """A chain is cut into windows until two pages are left, which then stops the run.

    Every request of the four-page chain is rejected. The error names the chain and
    the window of its first two pages, and the ``advanced.assembly.model`` setting.
    ``run.json`` records the run as failed with that error, and no
    ``document.json`` is written.
    """

    with pytest.raises(ProviderError) as raised:
        long_pdf(too_long=lambda size: size.agent == "joiner")

    assert raised.value.context_window_exceeded
    message = str(raised.value)
    assert (
        "The request was for assembly, page 1 (index 0), joiner, u-p0000-002, page "
        "indexes 0 to 1." in message
    )
    assert message.endswith(
        "Two pages are the smallest window of a chain's pages. Set "
        "advanced.assembly.model to a model with a larger context window."
    )
    record = pydelity.load("out").record
    assert record is not None
    assert record.status == "failed"
    assert record.error is not None
    assert "advanced.assembly.model" in record.error
    assert not Path("out/document.json").exists()


def test_a_survey_whose_one_page_range_is_too_long_stops_with_the_provider_error(
    mock_providers: Callable[..., MockProviders],
    blank_pdf: Callable[..., Path],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """A page range is cut in two until one page is left, which then stops the run.

    The two-page PDF and then its first page alone are rejected. The error names the
    page and the one-page PDF the request carried, and the ``model`` setting, since
    the survey has no model setting of its own. No survey is written.
    """

    mock = mock_providers(
        answers=[survey_answer()], too_long=lambda size: size.pdf_pages > 0
    )

    with pytest.raises(ProviderError) as raised:
        pydelity.run(blank_pdf(2), output_dir="out")

    assert _survey_requests(mock) == [
        ("surveyor", 400, None),
        (
            "surveyor",
            400,
            "The PDF holds page 1 of a document of 2 pages, with the document's "
            "index 0.",
        ),
    ]
    assert raised.value.context_window_exceeded
    message = str(raised.value)
    assert "The request was for survey, surveyor, page 1 (index 0)." in message
    assert "as a PDF of their own (1 page," in message
    assert message.endswith(
        "One page is the smallest range the survey can send. Set model to a model "
        "with a larger context window."
    )
    assert not Path("out/pdf_survey.json").exists()


def test_a_fillable_pdf_is_surveyed_in_page_ranges_and_a_rerun_asks_nothing(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """Cutting one page range from a PDF with form fields leaves it fit for the next.

    The six-page form is too long for one request, so the survey reads it in two
    ranges of three pages. Both cuts succeed and the survey is saved. A second call
    uploads and asks nothing.
    """

    form = pdf_path("irs_form_w9.pdf")
    mock = mock_providers(
        answers=[survey_answer()], too_long=lambda size: size.pdf_pages > 3
    )

    survey = pydelity.survey(form, output_dir="out")

    assert _uploads(mock) == [
        ("irs_form_w9.pdf", 6),
        ("irs_form_w9-pages-0000-0002.pdf", 3),
        ("irs_form_w9-pages-0003-0005.pdf", 3),
    ]
    ranges = [(one.first_page_index, one.last_page_index) for one in survey.ranges]
    assert ranges == [(0, 2), (3, 5)]
    sent = len(mock.requests)

    assert pydelity.survey(form, output_dir="out") == survey
    assert len(mock.requests) == sent


def test_the_survey_s_verifier_reviews_the_answer_in_page_ranges_when_it_is_too_long(
    mock_providers: Callable[..., MockProviders],
    blank_pdf: Callable[..., Path],
    survey_answer: Callable[..., dict[str, object]],
    survey_verdict: Callable[..., dict[str, object]],
) -> None:
    """The survey fits in one request, but its verifier's request does not.

    The verifier reviews the answer cut to pages 0 to 1 and 2 to 3, each with its
    own PDF. The first range passes, and the second range's correction passes every
    check, so it is kept. Each review is in ``ranges``, and the survey as a whole
    has none.
    """

    corrected = survey_answer(notes=["The pages are blank."])
    mock = mock_providers(
        answers=[survey_answer()],
        survey_verdicts=[
            survey_verdict(),
            survey_verdict(
                ("other", "No note on the blank pages.", 2), corrected=corrected
            ),
        ],
        too_long=lambda size: size.agent == "verifier" and size.pdf_pages > 2,
    )

    result = pydelity.run(
        blank_pdf(4), advanced={"survey": {"verify": True}}, output_dir="out"
    )

    assert [(agent, status) for agent, status, _ in _survey_requests(mock)] == [
        ("surveyor", 200),
        ("verifier", 400),
        ("verifier", 200),
        ("verifier", 200),
    ]
    assert result.survey is not None
    assert result.survey.verification is None
    reviews = [
        (
            one.first_page_index,
            one.last_page_index,
            None if one.verification is None else one.verification.correction_applied,
        )
        for one in result.survey.ranges
    ]
    assert reviews == [(0, 1, False), (2, 3, True)]
    assert result.survey.proposal.notes == ["The pages are blank."]
    assert result.survey.issues == []


def test_a_range_answer_with_pages_outside_its_range_joins_only_its_own_pages(
    mock_providers: Callable[..., MockProviders],
    blank_pdf: Callable[..., Path],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """A range answer that keeps naming another range's pages is joined on its own.

    The four pages go in two ranges. On both of its attempts, the second range's
    answer gives a region, a rotation and a writing-direction range on pages 0 and
    1, as if they were indexes of its own two-page PDF, beside a region on its page
    2. It is kept with those failures. The survey keeps the first range's region on
    page 1, adds the second range's region on page 2, leaves pages 0 and 1 unturned
    and left to right, and lists the three failures in ``pdf_survey.json``,
    ``run.json`` and ``report.html``.
    """

    def region(page_index: int) -> dict[str, object]:
        """Write a region of the body label on this page."""

        return {
            "bbox": {"x0": 0.1, "x1": 0.9, "y0": 0.1, "y1": 0.2},
            "label": "Body",
            "note": "",
            "page_index": page_index,
        }

    misplaced = survey_answer(
        regions=[region(0), region(2)],
        rotation=[{"degrees": 180, "first_page_index": 0, "last_page_index": 1}],
        writing_direction={
            "default": "ltr",
            "ranges": [
                {"direction": "rtl", "first_page_index": 0, "last_page_index": 1}
            ],
        },
    )
    mock = mock_providers(
        answers=[survey_answer(regions=[region(1)]), misplaced],
        too_long=lambda size: size.pdf_pages > 2,
    )

    result = pydelity.run(
        blank_pdf(4), advanced={"survey": {"check_retries": 1}}, output_dir="out"
    )

    assert [(agent, status) for agent, status, _ in _survey_requests(mock)] == [
        ("surveyor", 400),
        ("surveyor", 200),
        ("surveyor", 200),
        ("surveyor", 200),
    ]
    survey = result.survey
    assert survey is not None
    failed = {
        (one.first_page_index, one.last_page_index): sorted(
            check.name for check in one.checks if not check.passed
        )
        for one in survey.ranges
    }
    assert failed == {
        (0, 1): [],
        (2, 3): ["regions", "rotation", "writing_direction"],
    }
    assert [found.page_index for found in survey.proposal.regions] == [1, 2]
    assert survey.profile.rotation == []
    assert survey.profile.writing_direction.model_dump() == {
        "default": "ltr",
        "ranges": [],
    }
    assert all(check.passed for check in survey.checks)
    listed = [(issue.step, issue.check, issue.message) for issue in survey.issues]
    outside = "range 0-1 is not inside this request's page indexes 2-3"
    assert listed == [
        (
            "survey",
            "regions",
            "regions: a region is on page index 0, but this request's page indexes "
            "are 2-3",
        ),
        ("survey", "rotation", f"rotation: {outside}, or ends before it starts"),
        (
            "survey",
            "writing_direction",
            f"writing_direction: {outside}, or ends before it starts",
        ),
    ]
    assert result.record is not None
    assert result.record.review == survey.issues
    report = Path("out/report.html").read_text(encoding="utf-8")
    assert "a region is on page index 0, but this request" in report


@pytest.mark.parametrize(
    ("finishes", "page_count", "reviewed", "room"),
    [(True, 3, 1, "4"), (False, 4, 2, "3.99")],
    ids=["enough", "one cent short"],
)
def test_a_new_survey_in_ranges_leaves_the_reviews_it_replaces_out_of_max_cost(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    blank_pdf: Callable[..., Path],
    finishes: bool,
    mock_providers: Callable[..., MockProviders],
    page_count: int,
    reviewed: int,
    room: str,
    survey_answer: Callable[..., dict[str, object]],
    survey_verdict: Callable[..., dict[str, object]],
) -> None:
    """Reviews of a replaced survey answer do not count toward ``max_cost``.

    The first survey covers the whole PDF, and its verifier reviews one or two pages
    at a time. New instructions ask for the survey again, and this time no request
    can hold more than two pages. That leaves two page ranges, each with a survey and
    a review. Input is free and each request costs at most $1, so $4 above the
    earlier spend is enough. One cent less stops the run before any range is sent.
    """

    limits = {"surveyor": page_count, "verifier": reviewed}
    mock = mock_providers(
        answers=[survey_answer()],
        output_tokens=1_000,
        survey_verdicts=[survey_verdict()],
        too_long=lambda size: size.pdf_pages > limits[str(size.agent)],
    )
    pdf = blank_pdf(page_count)
    prices = {"input_usd_per_mtok": "0", "output_usd_per_mtok": "1000"}
    survey = {"check_retries": 0, "max_output_tokens": 1_000, "verify": True}
    advanced: dict[str, object] = {
        "models": {"anthropic:claude-opus-5-5": prices},
        "survey": survey,
    }
    settings: dict[str, object] = {"advanced": advanced, "output_dir": "out"}
    pydelity.survey(pdf, config=settings)
    earlier = pydelity.load("out").accounting.cost_usd
    limits.update(surveyor=2, verifier=2)
    advanced["survey"] = {**survey, "instructions": "Use the new guidelines."}
    start = len(mock.requests)
    stops = contextlib.nullcontext()
    if not finishes:
        stops = pytest.raises(BudgetExceededError)

    with stops, warnings.catch_warnings():
        warnings.simplefilter("ignore", PydelityWarning)
        pydelity.survey(pdf, config=settings, max_cost=earlier + Decimal(room))

    sent = [
        (request.agent, request.status)
        for request in _model_requests(mock, start=start)
    ]
    ranges = [("surveyor", 200), ("verifier", 200)] * 2 if finishes else []
    assert sent == [("surveyor", 400), *ranges]
    assert pydelity.load("out").accounting.cost_usd == earlier + len(ranges)


def test_a_survey_saved_in_one_page_ranges_is_asked_again_after_new_instructions(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """New instructions send each saved one-page range again, as the estimate says.

    Every range is already one page, so none of the new requests is a further cut. A
    third call with the same instructions sends nothing.
    """

    mock = mock_providers(
        answers=[survey_answer()], too_long=lambda size: size.pdf_pages > 1
    )
    pdf = blank_pdf(3)
    pydelity.survey(pdf, advanced={"survey": {"check_retries": 0}}, output_dir="out")
    settings: dict[str, object] = {
        "advanced": {
            "survey": {"check_retries": 0, "instructions": "Use the new guidelines."}
        },
        "output_dir": "out",
    }
    planned = pydelity.estimate(pdf, config=settings).steps[0].planned_requests
    start = len(mock.requests)

    survey = pydelity.survey(pdf, config=settings)

    sent = _model_requests(mock, start=start)
    assert [(request.agent, request.status) for request in sent] == [
        ("surveyor", 200)
    ] * 3
    assert planned == len(sent)
    assert [one.first_page_index for one in survey.ranges] == [0, 1, 2]
    start = len(mock.requests)

    assert pydelity.survey(pdf, config=settings) == survey
    assert len(mock.requests) == start


def test_long_notes_from_one_page_range_raise_the_price_of_the_ranges_after_it(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
    survey_verdict: Callable[..., dict[str, object]],
) -> None:
    """The text carried into later ranges counts before the next request is sent.

    The survey of two pages goes in two ranges, each with a review. The first range's
    answer has notes of 400,000 characters, about 100,000 tokens or $1 of input. The
    review of that range, the survey of the second and its review each repeat them.
    ``max_cost`` leaves room for the notes twice, so the run stops before the first
    review. With no notes, the same limit lets all four requests go.
    """

    prices = {"input_usd_per_mtok": "10", "output_usd_per_mtok": "0"}
    settings: dict[str, object] = {
        "advanced": {
            "models": {"anthropic:claude-opus-5-5": prices},
            "survey": {"check_retries": 0, "verify": True},
        },
    }
    pdf = blank_pdf(2)
    sent = {}
    for name, notes in (("short", []), ("long", ["Note " * 80_000])):
        mock = mock_providers(
            answers=[survey_answer(notes=notes), survey_answer()],
            input_tokens=0,
            survey_verdicts=[survey_verdict()],
            too_long=lambda size: size.pdf_pages > 1,
        )
        estimate = pydelity.estimate(pdf, config=settings, output_dir=name)
        whole = estimate.steps[0].expected_usd
        assert whole is not None
        with contextlib.suppress(BudgetExceededError):
            pydelity.survey(
                pdf, config=settings, max_cost=2 * whole + 2, output_dir=name
            )
        sent[name] = [
            request.agent for request in _model_requests(mock) if request.status == 200
        ]

    assert sent == {"long": ["surveyor"], "short": ["surveyor", "verifier"] * 2}


def test_a_page_range_is_held_to_max_cost_before_it_is_sent(
    mock_providers: Callable[..., MockProviders],
    blank_pdf: Callable[..., Path],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """A range request goes through the ``max_cost`` check as every request does.

    At one dollar per million tokens, ``max_cost`` $1 is above the run's estimate and
    the whole PDF's request. That request is rejected as too long and costs nothing.
    The first range's 5,000,000 input tokens cost $5, so the second range is stopped
    before it is sent.
    """

    advanced = {
        "models": {
            "anthropic:claude-opus-5-5": {
                "input_usd_per_mtok": "1",
                "output_usd_per_mtok": "1",
            }
        }
    }
    mock = mock_providers(
        answers=[survey_answer()],
        input_tokens=5_000_000,
        too_long=lambda size: size.pdf_pages > 2,
    )

    with (
        pytest.raises(BudgetExceededError),
        pytest.warns(PydelityWarning, match="could go over max_cost"),
    ):
        pydelity.run(blank_pdf(4), advanced=advanced, max_cost="1", output_dir="out")

    assert [(agent, status) for agent, status, _ in _survey_requests(mock)] == [
        ("surveyor", 400),
        ("surveyor", 200),
    ]
    result = pydelity.load("out")
    assert [(line.agent, line.target) for line in result.ledger] == [
        ("surveyor", "pages 1 to 2 (indexes 0 to 1)")
    ]
    assert result.record is not None
    assert result.record.status == "stopped"
    assert result.record.warnings[0].details["check"] == "request"
    assert json.loads(Path("out/run.json").read_text("utf-8"))["status"] == "stopped"
