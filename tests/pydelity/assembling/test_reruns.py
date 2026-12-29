"""Tests for assembly's reuse and recovery across runs.

Each test runs every step on a small PDF of blank pages against the stand-in, then
runs again after something changed: a page file made again, a request that failed, a
damaged ``document.json`` or assembly's verifier turned on. It checks which requests
the later run sent and what ``document.json`` holds after it.
"""

# Standard Library
from collections.abc import Callable, Sequence
from pathlib import Path

# Third Party Library
import pytest

# Package Library
import pydelity

from pydelity.assembling.schemas import DocumentFile
from pydelity.errors import ProviderError, PydelityWarning
from tests.fixtures.mock_providers import MockProviders, RecordedRequest

# The PDF `blank_pdf` writes in the current folder, which every later run reads again.
_PDF = Path("blank.pdf")

# The settings `assemble_pdf` runs with, which a later run of the same output folder
# keeps so that only what the test changes differs.
_SETTINGS: dict[str, object] = {"output_dir": "out", "pause": False}


def _asked(requests: Sequence[RecordedRequest]) -> list[str]:
    """Describe the model requests sent, in sorted order.

    Parameters
    ----------
    requests
        The stand-in's recorded requests.

    Returns
    -------
    list[str]
        One line per model request: ``extractor page 3`` for page extraction,
        ``break 2`` for page-break verification, ``verifier of joiner u-p0000-001``
        for a review of an assembly answer, and otherwise the agent and its target,
        such as ``joiner u-p0002-001``. Uploads are left out.
    """

    described = []
    for request in requests:
        if request.route != "model":
            continue
        if request.page_index is not None:
            described.append(f"{request.agent} page {request.page_index}")
        elif request.break_index is not None:
            described.append(f"break {request.break_index}")
        elif request.reviews is not None:
            described.append(f"verifier of {request.reviews} {request.target}")
        else:
            described.append(f"{request.agent} {request.target}")
    return sorted(described)


def _text(document: DocumentFile, unit_id: str) -> str:
    """Give a text unit's joined text.

    Parameters
    ----------
    document
        The document.
    unit_id
        The unit's ID.

    Returns
    -------
    str
        The unit's text.
    """

    (unit,) = [each for each in document.units if each.id == unit_id]
    assert unit.text is not None
    return unit.text.text


def _text_chain(*sources: str) -> dict[str, object]:
    """Write a chain answer that joins page texts into one text unit.

    Parameters
    ----------
    *sources
        The text slot's references, in order.

    Returns
    -------
    dict[str, object]
        The answer, as JSON-ready data.
    """

    return {
        "joined": True,
        "reason": "The sentence carries on.",
        "units": [
            {
                "entries": None,
                "item": None,
                "kind": "text",
                "table": None,
                "text": {"separator": None, "sources": list(sources)},
            }
        ],
    }


def _two_sentences(
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
) -> list[dict[str, object]]:
    """Write four pages that hold two sentences, each across a break.

    Parameters
    ----------
    page_answer
        The fixture that writes a page answer.
    page_item
        The fixture that writes an item.

    Returns
    -------
    list[dict[str, object]]
        The four page answers. The first page starts with a heading.
    """

    return [
        page_answer(
            page_item(label="Heading", role="heading", text="Part one"),
            page_item(text="The first part"),
        ),
        page_answer(page_item(text="carries on.")),
        page_answer(page_item(text="The second part")),
        page_answer(page_item(text="runs on.")),
    ]


def test_a_damaged_document_is_made_again_from_the_saved_answers(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A ``document.json`` that does not load gives ``damaged_output`` and is rebuilt.

    The first run assembles two pages whose sentence carries on. The file is then
    damaged, so the next run warns, builds it again from the saved answers without a
    model request, and the rebuilt document holds the same joined text.
    """

    pages = [
        page_answer(page_item(text="The first part")),
        page_answer(page_item(text="carries on.")),
    ]
    mock, first = assemble_pdf(
        pages,
        {
            0: continuing(
                piece("continue_text", "p0000-001", "p0001-001", text_join="space")
            )
        },
        chain_answers={"u-p0000-001": _text_chain("p0000-001", "p0001-001")},
    )
    Path("out/document.json").write_text("{not json", encoding="utf-8")
    before = len(mock.requests)

    with pytest.warns(PydelityWarning, match="assembling the document again"):
        result = pydelity.run(_PDF, config=_SETTINGS)

    assert _asked(mock.requests[before:]) == []
    assert result.record is not None
    (warning,) = result.record.warnings
    assert (warning.code, warning.step) == ("damaged_output", "assembly")
    assert result.document is not None
    assert _text(result.document, "u-p0000-001") == "The first part carries on."
    assert result.document.units == first.units
    reloaded = pydelity.load("out").document
    assert reloaded is not None
    assert reloaded.units == first.units


def test_a_damaged_joined_text_and_outline_are_each_warned_about_once(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """Saved chain and outline answers that do not load give one warning each.

    The first run joins a sentence across a break and makes an outline. Both answer
    files are then damaged. The next run uses another effort for assembly, so it asks
    each of its agents again and saves their answers under new names. It warns about
    each damaged file once and writes the same units and outline.
    """

    outline = {
        "left_out": [],
        "nodes": [{"parent": None, "unit": "u-p0000-001"}],
        "unmatched": [],
    }
    mock, first = assemble_pdf(
        _two_sentences(page_answer, page_item)[:2],
        {
            0: continuing(
                piece("continue_text", "p0000-002", "p0001-001", text_join="space")
            )
        },
        chain_answers={"u-p0000-002": _text_chain("p0000-002", "p0001-001")},
        outline_answers=[outline],
    )
    (chain,) = Path("out/assembly").glob("chain-*.json")
    (contents,) = Path("out/assembly").glob("outline-*.json")
    for path in (chain, contents):
        path.write_text("{not json", encoding="utf-8")
    before = len(mock.requests)

    with pytest.warns(PydelityWarning, match="Cannot validate"):
        result = pydelity.run(
            _PDF, config=_SETTINGS | {"advanced": {"assembly": {"effort": "low"}}}
        )

    assert _asked(mock.requests[before:]) == [
        "joiner u-p0000-002",
        "outliner outline",
        "simplifier batch 1",
    ]
    assert result.record is not None
    assert sorted(
        (warning.code, warning.details["file"], warning.step)
        for warning in result.record.warnings
    ) == [
        ("damaged_output", f"assembly/{path.name}", "assembly")
        for path in (chain, contents)
    ]
    assert result.document is not None
    assert result.document.units == first.units
    assert result.document.outline == first.outline


def test_a_failed_chain_request_stops_the_run_and_the_next_run_asks_only_for_it(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A chain whose request fails stops the run, and the chain answered first is kept.

    With one request at a time, the first chain is answered and saved, and the
    second gets the provider's error. The run raises it, ends ``failed`` and writes
    no ``document.json``. The next run reuses every earlier step and the saved
    chain answer, and asks only for the second chain and the plain versions, which
    the failed run never reached.
    """

    pages = [
        page_answer(page_item(text="The first part")),
        page_answer(page_item(text="carries on.")),
        page_answer(page_item(text="The second part")),
        page_answer(page_item(text="runs on.")),
    ]
    verdicts = {
        0: continuing(
            piece("continue_text", "p0000-001", "p0001-001", text_join="space")
        ),
        2: continuing(
            piece("continue_text", "p0002-001", "p0003-001", text_join="space")
        ),
    }
    chains = {
        "u-p0000-001": _text_chain("p0000-001", "p0001-001"),
        "u-p0002-001": _text_chain("p0002-001", "p0003-001"),
    }
    one_at_a_time = {"advanced": {"assembly": {"concurrent_requests": 1}}}

    with pytest.raises(ProviderError, match=r"HTTP 400 .* joiner, u-p0002-001\."):
        assemble_pdf(
            pages,
            verdicts,
            chain_answers={"u-p0000-001": chains["u-p0000-001"]},
            run=one_at_a_time,
        )

    failed = pydelity.load("out")
    assert failed.record is not None
    assert failed.record.status == "failed"
    assert failed.record.error is not None
    assert "u-p0002-001" in failed.record.error
    assert [(step.name, step.status) for step in failed.record.steps][-1] == (
        "assembly",
        "failed",
    )
    assert not Path("out/document.json").exists()
    assert len(list(Path("out/assembly").glob("chain-*.json"))) == 1

    retry = mock_providers(
        answers=[],
        break_answers=verdicts,
        chain_answers=chains,
        page_answers={index: {"extractor": page} for index, page in enumerate(pages)},
    )
    result = pydelity.run(_PDF, config=_SETTINGS | one_at_a_time)

    # This stand-in holds none of the earlier server's uploads, so the first domain
    # schema proposal request is refused for its file and sent again after a new
    # upload.
    assert _asked(retry.requests) == [
        "joiner u-p0002-001",
        "projector before_first_heading",
        "proposer proposal",
        "proposer proposal",
        "simplifier batch 1",
    ]
    assert [r.status for r in retry.requests if r.agent == "proposer"] == [404, 200]
    assert result.record is not None
    assert [(step.name, step.status) for step in result.record.steps] == [
        ("survey", "reused"),
        ("extraction", "reused"),
        ("page_breaks", "reused"),
        ("assembly", "completed"),
        ("schema", "completed"),
        ("projection", "completed"),
    ]
    assert result.document is not None
    assert _text(result.document, "u-p0000-001") == "The first part carries on."
    assert _text(result.document, "u-p0002-001") == "The second part runs on."


def test_a_page_made_again_rejoins_only_the_chains_holding_its_items(  # noqa: PLR0913, PLR0917 - fixtures
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """A changed last page re-joins its own chain and reuses everything else.

    Four pages hold a heading and two sentences, each across a break. The last
    page's file is removed, and its new answer ends the second sentence another
    way. The next run extracts that page, judges its break and asks about the
    second chain again, and sends only the changed sentence for its plain version.
    The first chain and the outline, whose inputs did not change, are reused.
    """

    pages = _two_sentences(page_answer, page_item)
    verdicts = {
        0: continuing(
            piece("continue_text", "p0000-002", "p0001-001", text_join="space")
        ),
        2: continuing(
            piece("continue_text", "p0002-001", "p0003-001", text_join="space")
        ),
    }
    chains = {
        "u-p0000-002": _text_chain("p0000-002", "p0001-001"),
        "u-p0002-001": _text_chain("p0002-001", "p0003-001"),
    }
    outline = {
        "left_out": [],
        "nodes": [{"parent": None, "unit": "u-p0000-001"}],
        "unmatched": [],
    }
    _, first = assemble_pdf(
        pages, verdicts, chain_answers=chains, outline_answers=[outline]
    )
    Path("out/pages/0003.json").unlink()

    again = mock_providers(
        answers=[],
        break_answers=verdicts,
        chain_answers=chains,
        outline_answers=[outline],
        page_answers={3: {"extractor": page_answer(page_item(text="ends here."))}},
    )
    result = pydelity.run(_PDF, config=_SETTINGS)

    # The page's new text changes what the domain schema and the section's projection
    # window read, so both are asked again. This stand-in holds none of the earlier
    # server's uploads, so the first proposal request is refused for its file and
    # sent again after a new upload.
    assert _asked(again.requests) == [
        "break 2",
        "extractor page 3",
        "joiner u-p0002-001",
        "projector section:u-p0000-001",
        "proposer proposal",
        "proposer proposal",
        "simplifier batch 1",
    ]
    assert [r.status for r in again.requests if r.agent == "proposer"] == [404, 200]
    (simplifier,) = [r for r in again.requests if r.agent == "simplifier"]
    assert "The second part ends here." in str(simplifier.body)
    assert "The first part carries on." not in str(simplifier.body)
    assert result.document is not None
    assert _text(result.document, "u-p0000-002") == "The first part carries on."
    assert _text(result.document, "u-p0002-001") == "The second part ends here."
    assert result.document.outline == first.outline


@pytest.mark.parametrize(
    ("model", "usage"),
    [
        pytest.param(None, (3_000, 1), id="Anthropic"),
        pytest.param("openai:gpt-6.2-astra", (0, 0), id="OpenAI"),
    ],
)
def test_an_assembly_answer_cut_off_part_way_is_recorded_and_asked_again_next_run(  # noqa: PLR0913, PLR0917 - fixtures
    blank_pdf: Callable[..., Path],
    continuing: Callable[..., dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    survey_answer: Callable[..., dict[str, object]],
    model: str | None,
    usage: tuple[int, int],
) -> None:
    """A streamed answer cut off part way is recorded, not retried, and asked again.

    The survey and page extraction run first, since their requests stream too. In
    the run after them, the joiner's answer stops after its first text. The run
    raises the provider's error without sending the request again, records it once
    with the usage its stream gave until then, ends ``failed`` and writes no
    ``document.json``. The next run asks for the chain again and finishes.
    """

    pages = [
        page_answer(page_item(text="The first part")),
        page_answer(page_item(text="carries on.")),
    ]
    mock = mock_providers(
        answers=[survey_answer()],
        break_answers={
            0: continuing(
                piece("continue_text", "p0000-001", "p0001-001", text_join="space")
            )
        },
        chain_answers={"u-p0000-001": _text_chain("p0000-001", "p0001-001")},
        page_answers={index: {"extractor": page} for index, page in enumerate(pages)},
    )
    settings = _SETTINGS | (
        {} if model is None else {"advanced": {"assembly": {"model": model}}}
    )
    blank_pdf(2)
    pydelity.extract(_PDF, config=settings)
    mock.drop_streams()

    with pytest.raises(ProviderError) as raised:
        pydelity.run(_PDF, config=settings)

    assert (
        "The answer stopped part way. A request is not retried once its answer has "
        "started."
    ) in str(raised.value)
    assert [
        (request.target, request.streamed)
        for request in mock.requests
        if request.agent == "joiner"
    ] == [("u-p0000-001", True)]
    failed = pydelity.load("out")
    assert [
        (line.agent, line.target, line.input_tokens, line.output_tokens)
        for line in failed.ledger
        if line.step == "assembly"
    ] == [("joiner", "u-p0000-001", *usage)]
    assert failed.record is not None
    assert failed.record.status == "failed"
    assert not Path("out/document.json").exists()
    before = len(mock.requests)

    result = pydelity.run(_PDF, config=settings)

    assert _asked(mock.requests[before:]) == [
        "joiner u-p0000-001",
        "projector before_first_heading",
        "proposer proposal",
        "simplifier batch 1",
    ]
    assert result.document is not None
    assert _text(result.document, "u-p0000-001") == "The first part carries on."


def test_an_assembly_request_the_provider_fails_before_answering_is_retried(  # noqa: PLR0913, PLR0917 - fixtures
    blank_pdf: Callable[..., Path],
    continuing: Callable[..., dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """A streamed request that fails before its answer starts is sent again.

    Three runs with their pauses survey, extract and verify the break. In the
    fourth the provider answers every request with HTTP 500, so the joiner's
    streamed request is sent three times, the run raises a temporary error that
    names the retry setting, and no assembly request is recorded.
    """

    pages = [
        page_answer(page_item(text="The first part")),
        page_answer(page_item(text="carries on.")),
    ]
    mock = mock_providers(
        answers=[survey_answer()],
        break_answers={
            0: continuing(
                piece("continue_text", "p0000-001", "p0001-001", text_join="space")
            )
        },
        chain_answers={"u-p0000-001": _text_chain("p0000-001", "p0001-001")},
        page_answers={index: {"extractor": page} for index, page in enumerate(pages)},
    )
    blank_pdf(2)
    for _ in range(3):
        pydelity.run(_PDF, config={"output_dir": "out"})
    before = len(mock.requests)
    mock.add_fault(route="model", status=500, times=None)

    with pytest.raises(ProviderError) as raised:
        pydelity.run(_PDF, config={"output_dir": "out"})

    assert raised.value.temporary
    assert "It still failed after 2 retries (advanced.provider_retries)." in str(
        raised.value
    )
    assert [
        (request.agent, request.streamed, request.status)
        for request in mock.requests[before:]
        if request.route == "model"
    ] == [("joiner", True, 500)] * 3
    assert [line.step for line in pydelity.load("out").ledger] == [
        "survey",
        "extraction",
        "extraction",
        "page_breaks",
    ]


def test_turning_the_verifier_on_later_reviews_the_kept_answers_only(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    continuing: Callable[..., dict[str, object]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    piece: Callable[..., dict[str, object]],
) -> None:
    """Assembly's verifier turned on reviews each saved answer and asks for none again.

    The first run assembles a heading and a sentence across a break with the
    verifier off. The next run turns only assembly's verifier on. It reruns no
    earlier step, sends one verifier request for the chain, the outline and the
    batch of plain versions, sends no joiner, outliner or simplifier request, and
    records every answer as reviewed.
    """

    pages = _two_sentences(page_answer, page_item)[:2]
    outline = {
        "left_out": [],
        "nodes": [{"parent": None, "unit": "u-p0000-001"}],
        "unmatched": [],
    }
    mock, first = assemble_pdf(
        pages,
        {
            0: continuing(
                piece("continue_text", "p0000-002", "p0001-001", text_join="space")
            )
        },
        chain_answers={"u-p0000-002": _text_chain("p0000-002", "p0001-001")},
        outline_answers=[outline],
    )
    assert not first.assembly.verified
    before = len(mock.requests)

    result = pydelity.run(
        _PDF, config=_SETTINGS | {"advanced": {"assembly": {"verify": True}}}
    )

    assert _asked(mock.requests[before:]) == [
        "verifier of joiner u-p0000-002",
        "verifier of outliner outline",
        "verifier of simplifier batch 1",
    ]
    assert result.record is not None
    assert [(step.name, step.status) for step in result.record.steps] == [
        ("survey", "reused"),
        ("extraction", "reused"),
        ("page_breaks", "reused"),
        ("assembly", "completed"),
        ("schema", "reused"),
        ("projection", "completed"),
    ]
    assert result.document is not None
    assert result.document.assembly.verified
    assert all(
        answer.verification is not None for answer in result.document.assembly.answers
    )
    assert result.document.units == first.units
