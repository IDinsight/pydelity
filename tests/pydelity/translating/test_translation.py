"""Tests for translation: each text of ``document.json`` in the language asked for."""

# Standard Library
import asyncio
import json

from collections.abc import Callable
from decimal import Decimal
from pathlib import Path

# Third Party Library
import pytest

# Package Library
import pydelity

from pydelity.api import arun_with_questions
from pydelity.assembling.chains import unit_texts
from pydelity.assembling.schemas import DocumentFile, Text
from pydelity.costs.schemas import CostEstimate, MaxCostWarning
from pydelity.errors import BudgetExceededError, PydelityWarning
from pydelity.pipeline.schemas import RunResult
from pydelity.styles import StyleRun
from tests.fixtures.mock_providers import MISSING, MockProviders, RecordedRequest

# The sentence that starts at the end of the first page and carries on at the top of
# the second, as one text once joined.
_FOX = "The quick brown fox jumps over the dog."

# A text already in French, the language most tests translate into.
_FRENCH = "Bonjour tout le monde."

# The survey's labels: one for content of every kind that can continue, and one for
# page furniture.
_LABELS = [
    {
        "description": "Running text, code, lists and tables.",
        "kinds": ["code", "list", "table", "text"],
        "name": "Body",
        "role": "body",
    },
    {
        "description": "Running headers and page numbers.",
        "kinds": ["text"],
        "name": "Page furniture",
        "role": "artifact",
    },
]

# The texts of the two-page document that translation sends: the list's two entries,
# the joined sentence, the table's four cells and the page number. The French text is
# not sent.
_SENT_COUNT = 8

# The joiner's answer for the sentence: the two items, joined as the verdict says.
_SENTENCE_CHAIN = {
    "joined": True,
    "reason": "The sentence reads on across the pages.",
    "units": [
        {
            "entries": None,
            "item": None,
            "kind": "text",
            "table": None,
            "text": {"separator": None, "sources": ["p0000-002", "p0001-001"]},
        }
    ],
}

# The verdict that the first page's sentence carries on at the top of the second page.
_SENTENCE_CONTINUES = {
    "caption_links": [],
    "containers": [],
    "continues": True,
    "mismatched_boxes": [],
    "pieces": [
        {
            "cell_joins": None,
            "continuing_cells": None,
            "earlier_entry": None,
            "earlier_item": "p0000-002",
            "join": "continue_text",
            "later_entry": None,
            "later_item": "p0001-001",
            "level_change": None,
            "markers": [],
            "repeated_header_rows": None,
            "repeated_items": [],
            "text_join": "space",
        }
    ],
    "reason": "The sentence carries on at the top of the next page.",
}


def _item(
    ref: str, *, kind: str = "text", top: int, **fields: object
) -> dict[str, object]:
    """Write one item of a page answer, body text in English unless ``fields`` say.

    Parameters
    ----------
    ref
        The item's reference on its page, such as ``t1``.
    kind
        The item's kind.
    top
        The top of its box, on the page's grid.
    **fields
        Fields to replace, such as ``text``, ``entries`` or ``role``.

    Returns
    -------
    dict[str, object]
        The item, as JSON-ready data.
    """

    item: dict[str, object] = {
        "box": [100, top, 900, top + 80],
        "caption_of": None,
        "caption_of_page": None,
        "container": None,
        "entries": None,
        "field": None,
        "figure": None,
        "kind": kind,
        "label": "Body",
        "language": "en",
        "latex": None,
        "ref": ref,
        "role": "body",
        "table": None,
        "text": None,
    }
    return item | fields


def _red(document: DocumentFile | None) -> tuple[str | None, str | None]:
    """Read the translation of the list entry ``Red`` and its plain version.

    Parameters
    ----------
    document
        The document, which must be given.

    Returns
    -------
    tuple[str | None, str | None]
        The translation and the translation's plain version.
    """

    assert document is not None
    (red,) = [text for text in _texts(document) if text.text == "Red"]
    return red.translation, red.translation_plain


def _run_asking(
    pdf: Path, *, config: dict[str, object]
) -> tuple[RunResult, list[CostEstimate]]:
    """Run on a PDF into ``out``, recording each cost estimate the run asks about.

    Parameters
    ----------
    pdf
        The PDF.
    config
        The run's settings by name, such as ``translate_to``.

    Returns
    -------
    tuple[RunResult, list[CostEstimate]]
        The run's result and each estimate it asked about, in order. Each question is
        answered yes.
    """

    asked: list[CostEstimate] = []

    def confirm(estimate: CostEstimate) -> bool:
        """Record the estimate and answer yes."""

        asked.append(estimate)
        return True

    def decide(warning: MaxCostWarning) -> bool:
        """Answer no; with no ``max_cost`` set, nothing asks."""

        return False

    result = asyncio.run(
        arun_with_questions(
            pdf,
            config=config,
            confirm=confirm,
            decide_over_max_cost=decide,
            output_dir="out",
        )
    )
    return result, asked


def _start(
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
    **options: object,
) -> MockProviders:
    """Start the stand-in for a two-page document whose sentence crosses the break.

    The first page has a list of two entries, the start of the sentence and its
    page number as page furniture. The second page has the end of the sentence, a
    table of two rows and two columns, and a text already in French.

    Parameters
    ----------
    mock_providers
        The fixture that starts the stand-in.
    survey_answer
        The fixture that writes a survey answer.
    **options
        Other options of the stand-in, such as ``translation_texts``.

    Returns
    -------
    MockProviders
        The started stand-in.
    """

    first = [
        _item(
            "t1",
            entries=[
                {"level": 0, "marker": "-", "text": "Red"},
                {"level": 0, "marker": "-", "text": "Blue"},
            ],
            kind="list",
            top=100,
        ),
        _item("t2", text="The quick brown fox", top=300),
        _item("t3", label="Page furniture", role="artifact", text="Page 1", top=850),
    ]
    table = {
        "header_rows": 1,
        "readings": [],
        "rows": [
            [{"col_span": 1, "row_span": 1, "text": text} for text in row]
            for row in (["Name", "Score"], ["Ana", "9"])
        ],
    }
    second = [
        _item("t1", text="jumps over the dog.", top=100),
        _item("t2", kind="table", table=table, top=300),
        _item("t3", language="fr", text=_FRENCH, top=600),
    ]
    return mock_providers(
        answers=[survey_answer(labels=_LABELS)],
        break_answers={0: _SENTENCE_CONTINUES},
        chain_answers={"u-p0000-002": _SENTENCE_CHAIN},
        page_answers={
            index: {
                "extractor": {"column_order": None, "containers": [], "items": items}
            }
            for index, items in enumerate((first, second))
        },
        **options,
    )


def _texts(document: DocumentFile) -> list[Text]:
    """List every text of a document: its units' texts, then its page furniture's.

    Parameters
    ----------
    document
        The document.

    Returns
    -------
    list[Text]
        Each text, list entries and table cells included.
    """

    return [
        text
        for unit in [*document.units, *document.furniture]
        for text in unit_texts(unit)
    ]


def _texts_sent(request: RecordedRequest) -> list[str]:
    """Read the texts a translation or plain-version request lists.

    Parameters
    ----------
    request
        The request.

    Returns
    -------
    list[str]
        Each text listed, in order, or none when the request lists none.
    """

    heading = "The texts, one per line:\n"

    def find(value: object) -> list[str]:
        """Find the texts in one part of the request's body."""

        if isinstance(value, str) and heading in value:
            lines = value.split(heading, 1)[1].splitlines()
            return [str(json.loads(line)["text"]) for line in lines if line.strip()]
        parts: list[object] = []
        if isinstance(value, dict):
            parts = list(value.values())
        elif isinstance(value, list):
            parts = list(value)
        for part in parts:
            found = find(part)
            if found:
                return found
        return []

    return find(request.body)


def _with_agent(
    mock: MockProviders, agent: str, *, start: int = 0
) -> list[RecordedRequest]:
    """List the model requests one agent sent, in order.

    Parameters
    ----------
    mock
        The stand-in.
    agent
        The agent, such as ``translator``.
    start
        How many of the stand-in's requests to skip, such as the count before a run.

    Returns
    -------
    list[RecordedRequest]
        The agent's requests after the first ``start``.
    """

    return [
        request
        for request in mock.requests[start:]
        if request.route == "model" and request.agent == agent
    ]


def test_a_changed_target_language_replaces_the_translations_without_assembling(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """A new ``translate_to`` translates again into it and asks assembly for nothing.

    Every text gets its German translation in place of its French one, the French
    text is sent this time, and the only requests are translation's. The domain
    schema reads no translation, so it is reused, and projection writes
    ``domain.json`` again from its saved answers.
    """

    mock = _start(mock_providers, survey_answer)
    pdf = blank_pdf(2)
    first = pydelity.run(
        pdf, output_dir="out", pause=False, plain_text=False, translate_to="fr"
    )
    before = len(mock.requests)

    result = pydelity.run(
        pdf, output_dir="out", pause=False, plain_text=False, translate_to="de"
    )

    assert {request.agent for request in mock.requests[before:]} == {"translator"}
    (request,) = _with_agent(mock, "translator", start=before)
    assert _FRENCH in _texts_sent(request)
    assert result.record is not None
    assert [(step.name, step.status) for step in result.record.steps][-4:] == [
        ("assembly", "reused"),
        ("translation", "completed"),
        ("schema", "reused"),
        ("projection", "completed"),
    ]
    assert result.document is not None
    assert result.document.translation is not None
    assert result.document.translation.language == "de"
    texts = _texts(result.document)
    assert [text.translation for text in texts] == [
        f"[de] {text.text}" for text in texts
    ]
    assert [line.step for line in result.ledger[len(first.ledger) :]] == ["translation"]


def test_a_figure_s_description_in_another_language_is_translated_and_its_text_is_not(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """A figure's description keeps its own language, apart from its printed text.

    The figure's printed text is English and its description Arabic, tagged ``AR``
    by the extractor. The page file stores the tag in standard form, and in
    ``document.json`` the description is Arabic and the printed text English.
    Translated into English, only the description is sent, and it gets a
    translation and a plain version of it, while the printed text keeps itself.
    """

    description = "شعار دائري لمصلحة الضرائب"
    labels = [
        *_LABELS,
        {
            "description": "Pictures and logos.",
            "kinds": ["figure"],
            "name": "Figure",
            "role": "body",
        },
    ]
    items = [
        _item(
            "f1",
            figure={
                "cell": None,
                "description": description,
                "description_language": "AR",
                "text": "IRS",
            },
            kind="figure",
            label="Figure",
            top=100,
        ),
        _item("t1", text="The form starts here.", top=400),
    ]
    mock = mock_providers(
        answers=[survey_answer(labels=labels)],
        page_answers={
            0: {"extractor": {"column_order": None, "containers": [], "items": items}}
        },
        plain_texts={f"[en] {description}": "A round seal of the tax office."},
    )

    result = pydelity.run(
        blank_pdf(1), output_dir="out", pause=False, translate_to="en"
    )

    stored = json.loads(Path("out/pages/0000.json").read_text(encoding="utf-8"))
    figure_item = stored["items"][0]
    assert (figure_item["language"], figure_item["figure"]["description_language"]) == (
        "en",
        "ar",
    )
    (request,) = _with_agent(mock, "translator")
    assert _texts_sent(request) == [description]
    assert result.document is not None
    (unit,) = [unit for unit in result.document.units if unit.figure is not None]
    assert unit.figure is not None
    assert unit.figure.text is not None
    assert (unit.figure.description.language, unit.figure.text.language) == (
        "ar",
        "en",
    )
    assert (
        unit.figure.description.translation,
        unit.figure.description.translation_plain,
    ) == (f"[en] {description}", "A round seal of the tax office.")
    assert unit.figure.text.translation == "IRS"


def test_a_language_change_stopped_by_max_cost_leaves_no_earlier_translation_current(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """A run stopped before translating into a new language shows no old results.

    The first run translates into French. The next run asks for German with a
    ``max_cost`` just above the folder's spend, so translation stops before its
    request. Loading the folder then gives no document, domain or coverage, so the
    French results cannot pass for German ones. A run without the limit then
    translates into German and asks only translation's model.
    """

    mock = _start(mock_providers, survey_answer)
    pdf = blank_pdf(2)
    first = pydelity.run(
        pdf, output_dir="out", pause=False, plain_text=False, translate_to="fr"
    )
    assert first.record is not None
    max_cost = str(Decimal(first.record.cost.output_folder_usd) + Decimal("0.01"))
    before = len(mock.requests)

    with (
        pytest.raises(BudgetExceededError),
        pytest.warns(PydelityWarning, match="could go over max_cost"),
    ):
        pydelity.run(
            pdf,
            max_cost=max_cost,
            output_dir="out",
            pause=False,
            plain_text=False,
            translate_to="de",
        )

    assert len(mock.requests) == before
    stopped = pydelity.load("out")
    assert stopped.record is not None
    assert (stopped.record.status, stopped.record.settings["translate_to"]) == (
        "stopped",
        "de",
    )
    assert (stopped.document, stopped.domain, stopped.domain_coverage) == (
        None,
        None,
        None,
    )

    resumed = pydelity.run(
        pdf, output_dir="out", pause=False, plain_text=False, translate_to="de"
    )

    assert {request.agent for request in mock.requests[before:]} == {"translator"}
    assert resumed.document is not None
    assert resumed.document.translation is not None
    assert resumed.document.translation.language == "de"
    assert resumed.domain is not None
    assert resumed.domain.translation_language == "de"


def test_a_new_document_s_estimate_counts_the_schema_when_translations_are_saved(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """Saved translations into the same language let a paused run reach the schema.

    The folder holds French translations of a document without plain versions. The
    next run turns plain versions on, so assembly builds a new document, translates
    it into French again and gives the domain schema a new effort. Before any
    request, ``estimate`` counts the domain schema after translation, and the run's
    one question shows the same figures for assembly, translation and the domain
    schema. Translation reuses every saved translation, so the run goes on and sends
    a proposal. The new proposal pauses the run before projection, so neither the
    estimate nor the question counts projection.
    """

    mock = _start(mock_providers, survey_answer)
    pdf = blank_pdf(2)
    pydelity.run(
        pdf, output_dir="out", pause=False, plain_text=False, translate_to="fr"
    )
    before = len(mock.requests)
    settings: dict[str, object] = {
        "advanced": {"schema": {"effort": "low"}},
        "translate_to": "fr",
    }

    estimated = pydelity.estimate(pdf, config=settings, output_dir="out")
    result, asked = _run_asking(pdf, config=settings)

    assert [step.name for step in estimated.steps][-3:] == [
        "assembly",
        "translation",
        "schema",
    ]
    (question,) = asked
    assert question.steps[-3:] == estimated.steps[-3:]
    assert result.record is not None
    assert result.record.status == "paused"
    assert [(step.name, step.status) for step in result.record.steps][-2:] == [
        ("schema", "completed"),
        ("projection", "skipped"),
    ]
    assert len(_with_agent(mock, "proposer", start=before)) == 1
    assert not _with_agent(mock, "translator", start=before)


@pytest.mark.parametrize(
    "saved_language", [None, "de"], ids=["no-translation", "another-language"]
)
def test_a_new_document_s_estimate_leaves_out_the_schema_without_saved_translations(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    saved_language: str | None,
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """With no saved French translation, a paused run stops before the domain schema.

    The folder holds a document without plain versions, translated into German or
    not translated. The next run turns plain versions on, so assembly builds a new
    document, and translates it into French, which asks for new translations.
    ``estimate`` and the run's one question end at translation with the same
    figures, and the run pauses before the domain schema with no proposal.
    """

    mock = _start(mock_providers, survey_answer)
    pdf = blank_pdf(2)
    pydelity.run(
        pdf,
        output_dir="out",
        pause=False,
        plain_text=False,
        translate_to=saved_language,
    )
    before = len(mock.requests)

    estimated = pydelity.estimate(pdf, output_dir="out", translate_to="fr")
    result, asked = _run_asking(pdf, config={"translate_to": "fr"})

    assert [step.name for step in estimated.steps][-2:] == ["assembly", "translation"]
    (question,) = asked
    assert question.steps[-2:] == estimated.steps[-2:]
    assert [step.name for step in question.steps][-1] == "translation"
    assert result.record is not None
    assert result.record.status == "paused"
    assert [(step.name, step.status) for step in result.record.steps][-4:] == [
        ("assembly", "completed"),
        ("translation", "completed"),
        ("schema", "skipped"),
        ("projection", "skipped"),
    ]
    assert _with_agent(mock, "translator", start=before)
    assert not _with_agent(mock, "proposer", start=before)


def test_a_new_language_chosen_as_assembly_pauses_leaves_no_earlier_translation(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """A run that pauses after assembly with a new target keeps no old translation.

    The first run translates into French, with plain versions. The next run changes
    assembly's instructions and asks for German with the pause on, so it pauses
    after assembly writes the new document. Neither the returned document nor the
    loaded one has a translation record, a translation or a plain version of one.
    The next run then translates into German.
    """

    mock = _start(mock_providers, survey_answer)
    pdf = blank_pdf(2)
    first = pydelity.run(pdf, output_dir="out", pause=False, translate_to="fr")
    assert first.document is not None
    assert all(text.translation_plain for text in _texts(first.document))
    changed = {"assembly": {"instructions": "Keep each list entry whole."}}

    paused = pydelity.run(pdf, advanced=changed, output_dir="out", translate_to="de")

    assert paused.record is not None
    assert paused.record.status == "paused"
    assert [(step.name, step.status) for step in paused.record.steps][-4:] == [
        ("assembly", "completed"),
        ("translation", "skipped"),
        ("schema", "skipped"),
        ("projection", "skipped"),
    ]
    loaded = pydelity.load("out").document
    assert loaded == paused.document
    assert loaded is not None
    assert loaded.translation is None
    held = {(text.translation, text.translation_plain) for text in _texts(loaded)}
    assert held == {(None, None)}
    before = len(mock.requests)

    resumed = pydelity.run(
        pdf, advanced=changed, output_dir="out", pause=False, translate_to="de"
    )

    assert _with_agent(mock, "translator", start=before)
    assert resumed.document is not None
    assert resumed.document.translation is not None
    assert resumed.document.translation.language == "de"


def test_a_reused_document_s_estimate_leaves_out_the_schema_before_new_translations(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """A paused run that translates a saved document anew stops before the schema.

    The folder holds the document translated into French. Translating it into German
    reuses ``document.json`` and asks for new translations, so ``estimate`` and the
    run's one question end at translation with the same figures, and the run pauses
    before the domain schema with no proposal.
    """

    mock = _start(mock_providers, survey_answer)
    pdf = blank_pdf(2)
    pydelity.run(
        pdf, output_dir="out", pause=False, plain_text=False, translate_to="fr"
    )
    before = len(mock.requests)

    estimated = pydelity.estimate(
        pdf, output_dir="out", plain_text=False, translate_to="de"
    )
    result, asked = _run_asking(pdf, config={"plain_text": False, "translate_to": "de"})

    assert [(step.name, step.reused) for step in estimated.steps][-2:] == [
        ("assembly", True),
        ("translation", False),
    ]
    (question,) = asked
    assert [step.name for step in question.steps][-1] == "translation"
    assert question.steps[-1] == estimated.steps[-1]
    assert result.record is not None
    assert result.record.status == "paused"
    assert [(step.name, step.status) for step in result.record.steps][-4:] == [
        ("assembly", "reused"),
        ("translation", "completed"),
        ("schema", "skipped"),
        ("projection", "skipped"),
    ]
    assert _with_agent(mock, "translator", start=before)
    assert not _with_agent(mock, "proposer", start=before)


def test_a_text_already_in_the_target_language_is_copied_not_sent(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """A text whose language tag names the target language is not translated.

    The French text is in no translation request and keeps itself as its
    translation, while every English text is sent.
    """

    mock = _start(mock_providers, survey_answer)

    result = pydelity.run(
        blank_pdf(2), output_dir="out", pause=False, plain_text=False, translate_to="fr"
    )

    (request,) = _with_agent(mock, "translator")
    sent = _texts_sent(request)
    assert _FRENCH not in sent
    assert len(sent) == _SENT_COUNT
    assert result.document is not None
    (french,) = [text for text in _texts(result.document) if text.language == "fr"]
    assert french.translation == _FRENCH
    assert all(
        text.translation == f"[fr] {text.text}"
        for text in _texts(result.document)
        if text.language == "en"
    )


def test_a_translation_answer_missing_a_text_is_sent_back_then_kept_and_listed(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """An answer that leaves out a text goes back; the last one is kept and listed.

    The model never translates the page number. Each retry message names the
    missing ID and cites no hint. After the check retries the answer is kept, the
    page number has no translation, the check failure is a review issue on its unit,
    and the run completes.
    """

    mock = _start(mock_providers, survey_answer, translation_texts={"Page 1": MISSING})

    result = pydelity.run(
        blank_pdf(2), output_dir="out", pause=False, plain_text=False, translate_to="fr"
    )

    first, *retries = _with_agent(mock, "translator")
    assert len(retries) == 2
    for request in retries:
        body = json.dumps(request.body, ensure_ascii=False)
        assert "has no translation. Give every ID listed" in body
        assert "hint" not in body.lower()
    assert "has no translation" not in json.dumps(first.body)
    assert result.record is not None
    assert result.record.status == "completed"
    assert result.document is not None
    (furniture,) = result.document.furniture
    assert furniture.text is not None
    assert (furniture.text.translation, furniture.text.translation_plain) == (
        None,
        None,
    )
    (issue,) = [issue for issue in result.record.review if issue.step == "translation"]
    assert (issue.check, issue.page_index, issue.item_id) == (
        "translations",
        0,
        "p0000-003",
    )
    assert issue.details["unit"] == "u-p0000-003"
    assert issue in result.document.issues


def test_a_translation_left_without_a_plain_version_is_listed(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """A translation the plain-version answers keep missing is listed; the run goes on.

    The page number's translation never gets a plain version, so its batch is sent
    three times, the translation stays without one, and translation lists the
    missed text on its unit while every other translation has its plain version.
    """

    _start(mock_providers, survey_answer, plain_texts={"[fr] Page 1": MISSING})

    result = pydelity.run(
        blank_pdf(2), output_dir="out", pause=False, translate_to="fr"
    )

    assert result.record is not None
    assert result.record.status == "completed"
    plain_lines = [
        line
        for line in result.ledger
        if (line.step, line.agent) == ("translation", "simplifier")
    ]
    assert len(plain_lines) == 3
    assert result.document is not None
    (furniture,) = result.document.furniture
    assert furniture.text is not None
    assert (furniture.text.translation, furniture.text.translation_plain) == (
        "[fr] Page 1",
        None,
    )
    others = [text for text in _texts(result.document) if text is not furniture.text]
    assert all(text.translation_plain is not None for text in others)
    (issue,) = [issue for issue in result.record.review if issue.step == "translation"]
    assert (issue.check, issue.details["unit"]) == ("plain_versions", "u-p0000-003")


def test_a_translation_verifier_correction_that_passes_the_check_is_used(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """With translation's verifier on, its full correction replaces the answer.

    The verifier reviews the translator's answer and returns every translation
    again. The document holds the corrected translations, the answer's record says
    the correction was applied, nothing is listed, and the translations count as
    verified.
    """

    corrected = {
        "texts": [
            {"id": f"t{number}", "translation": f"Corrected {number}"}
            for number in range(1, _SENT_COUNT + 1)
        ]
    }
    verdict = {
        "corrected": corrected,
        "passed": False,
        "problems": [{"description": "Each text is left in English.", "ref": "t1"}],
    }
    mock = _start(
        mock_providers, survey_answer, answer_verdicts={"translator": verdict}
    )

    result = pydelity.run(
        blank_pdf(2),
        advanced={"translation": {"verify": True}},
        output_dir="out",
        pause=False,
        plain_text=False,
        translate_to="fr",
    )

    (review,) = _with_agent(mock, "verifier")
    assert review.reviews == "translator"
    assert result.document is not None
    record = result.document.translation
    assert record is not None
    assert record.verified
    (answer,) = record.answers
    assert answer.verification is not None
    assert (answer.verification.passed, answer.verification.correction_applied) == (
        False,
        True,
    )
    translations = {
        text.translation for text in _texts(result.document) if text.language == "en"
    }
    assert translations == {
        f"Corrected {number}" for number in range(1, _SENT_COUNT + 1)
    }
    assert not [
        issue for issue in result.document.issues if issue.step == "translation"
    ]


def test_a_translation_verifier_problem_without_a_correction_is_listed(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """A problem the verifier finds and does not correct is a review issue.

    The translations stay as the translator gave them, and the problem is listed on
    the unit of the text it names, the first text sent.
    """

    problem = "The word fox is left in English."
    verdict = {
        "corrected": None,
        "passed": False,
        "problems": [{"description": problem, "ref": "t1"}],
    }
    mock = _start(
        mock_providers, survey_answer, answer_verdicts={"translator": verdict}
    )

    result = pydelity.run(
        blank_pdf(2),
        advanced={"translation": {"verify": True}},
        output_dir="out",
        pause=False,
        plain_text=False,
        translate_to="fr",
    )

    assert [request.reviews for request in _with_agent(mock, "verifier")] == [
        "translator"
    ]
    assert result.document is not None
    assert all(
        text.translation == f"[fr] {text.text}"
        for text in _texts(result.document)
        if text.language == "en"
    )
    record = result.document.translation
    assert record is not None
    (answer,) = record.answers
    assert answer.verification is not None
    assert (answer.verification.passed, answer.verification.correction_applied) == (
        False,
        False,
    )
    assert result.record is not None
    (issue,) = [issue for issue in result.record.review if issue.step == "translation"]
    assert issue.check == "verifier"
    assert f"verifier: {problem}" in issue.message
    assert (issue.page_index, issue.details["unit"]) == (0, "u-p0000-001")


@pytest.mark.parametrize(
    ("wording", "plain"),
    [("Rouge", "Le rouge"), ("Rouge vif", None)],
    ids=["same-wording", "new-wording"],
)
def test_a_withheld_translation_regains_its_plain_version_only_with_the_same_wording(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    plain: str | None,
    survey_answer: Callable[..., dict[str, object]],
    wording: str,
) -> None:
    """With plain text off, a translation hidden at the pause can get its plain back.

    The first run translates ``Red`` as ``Rouge``, whose plain version is
    ``Le rouge``. The next run turns plain text off and changes the instructions of
    assembly and translation, so it pauses after assembly with the translation and
    its plain version hidden. The run after the pause asks only the translator. When
    the translator gives ``Rouge`` again, the saved plain version comes back. When it
    gives ``Rouge vif``, the text has no plain version of its translation.
    """

    _start(
        mock_providers,
        survey_answer,
        plain_texts={"Rouge": "Le rouge"},
        translation_texts={"Red": "Rouge"},
    )
    pdf = blank_pdf(2)
    first = pydelity.run(pdf, output_dir="out", pause=False, translate_to="fr")
    assert _red(first.document) == ("Rouge", "Le rouge")
    changed = {
        "assembly": {"instructions": "Keep each list entry whole."},
        "translation": {"instructions": "Use formal French."},
    }
    mock = _start(mock_providers, survey_answer, translation_texts={"Red": wording})

    paused = pydelity.run(
        pdf, advanced=changed, output_dir="out", plain_text=False, translate_to="fr"
    )

    assert paused.record is not None
    assert paused.record.status == "paused"
    assert _red(paused.document) == (None, None)
    assert _red(pydelity.load("out").document) == (None, None)
    before = len(mock.requests)

    resumed = pydelity.run(
        pdf,
        advanced=changed,
        output_dir="out",
        pause=False,
        plain_text=False,
        translate_to="fr",
    )

    assert [
        request.agent for request in mock.requests[before:] if request.route == "model"
    ] == ["translator"]
    assert _red(resumed.document) == (wording, plain)
    assert pydelity.load("out").document == resumed.document


def test_a_run_pauses_after_assembly_before_translation(
    blank_pdf: Callable[..., Path],
    log_messages: list[tuple[str, str]],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """With translation on, a run whose assembly joined a chain stops before it.

    The earlier steps are made first without a run. The run that assembles pauses,
    says how to go on and sends nothing to translation. The next run reuses
    ``document.json`` and goes straight on to translation, then pauses before the
    domain schema, since translation asked for new translations. The run after it
    reuses both, makes the domain schema and pauses before projection.
    """

    mock = _start(mock_providers, survey_answer)
    pdf = blank_pdf(2)
    pydelity.verify_breaks(pdf, output_dir="out")

    paused = pydelity.run(pdf, output_dir="out", plain_text=False, translate_to="fr")

    assert paused.record is not None
    assert paused.record.status == "paused"
    assert [(step.name, step.status) for step in paused.record.steps][-4:] == [
        ("assembly", "completed"),
        ("translation", "skipped"),
        ("schema", "skipped"),
        ("projection", "skipped"),
    ]
    assert [request.target for request in _with_agent(mock, "joiner")] == [
        "u-p0000-002"
    ]
    assert not _with_agent(mock, "translator")
    messages = [message for _, message in log_messages]
    assert any(
        "Paused after assembly wrote a new document. Check document.json" in message
        and "run pydelity again to translate the document" in message
        for message in messages
    )

    resumed = pydelity.run(pdf, output_dir="out", plain_text=False, translate_to="fr")

    assert resumed.record is not None
    assert resumed.record.status == "paused"
    assert [(step.name, step.status) for step in resumed.record.steps][-4:] == [
        ("assembly", "reused"),
        ("translation", "completed"),
        ("schema", "skipped"),
        ("projection", "skipped"),
    ]
    assert len(_with_agent(mock, "joiner")) == 1
    assert len(_with_agent(mock, "translator")) == 1
    assert not _with_agent(mock, "proposer")

    finished = pydelity.run(pdf, output_dir="out", plain_text=False, translate_to="fr")

    assert finished.record is not None
    assert finished.record.status == "paused"
    assert [(step.name, step.status) for step in finished.record.steps][-4:] == [
        ("assembly", "reused"),
        ("translation", "reused"),
        ("schema", "completed"),
        ("projection", "skipped"),
    ]
    assert len(_with_agent(mock, "translator")) == 1
    assert len(_with_agent(mock, "proposer")) == 1


def test_rechecking_the_page_break_keeps_the_saved_translations_and_plain_versions(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """A new review of the page break keeps each unchanged text's saved versions.

    The first run translates into French, with plain versions. The next run turns
    page-break verification on, with plain text and translation off. The review of
    the break makes assembly write the document again. Each text keeps its plain
    version, its translation and the translation's plain version, nothing is sent for
    them, and ``load`` gives the same document.
    """

    mock = _start(mock_providers, survey_answer)
    pdf = blank_pdf(2)
    first = pydelity.run(pdf, output_dir="out", pause=False, translate_to="fr")
    assert first.document is not None
    saved = [
        (text.plain, text.translation, text.translation_plain)
        for text in _texts(first.document)
    ]
    assert all(all(versions) for versions in saved)
    before = len(mock.requests)

    rechecked = pydelity.run(
        pdf,
        advanced={"page_breaks": {"verify": True}},
        output_dir="out",
        pause=False,
        plain_text=False,
    )

    assert rechecked.record is not None
    assert rechecked.record.status == "completed"
    assert [(step.name, step.status) for step in rechecked.record.steps][2:4] == [
        ("page_breaks", "completed"),
        ("assembly", "completed"),
    ]
    assert not _with_agent(mock, "simplifier", start=before)
    assert not _with_agent(mock, "translator", start=before)
    assert rechecked.document is not None
    assert [
        (text.plain, text.translation, text.translation_plain)
        for text in _texts(rechecked.document)
    ] == saved
    assert rechecked.document.translation is not None
    assert rechecked.document.translation.language == "fr"
    assert pydelity.load("out").document == rechecked.document


def test_styled_texts_keep_their_runs_through_translation_and_its_plain_versions(
    assemble_pdf: Callable[..., tuple[MockProviders, DocumentFile]],
    page_answer: Callable[..., dict[str, object]],
    page_item: Callable[..., dict[str, object]],
    style_piece: Callable[..., dict[str, object]],
) -> None:
    """With ``styles`` on, translations and their plain versions carry the runs given.

    Three English texts read ``Give ORS``: one with ``ORS`` in bold, two with no
    style. The bold one and the plain one are sent as two texts, since their styles
    differ, and the copy shares the plain one's answers. The bold one's translation
    and its plain version carry the bold run on ``SRO``, inside their own text. A
    French text in italics is copied as its own translation, runs included.
    """

    bold = [style_piece("Give "), style_piece("ORS", bold=True)]
    italic = [style_piece("Urgence", italic=True)]
    pages = [
        page_answer(
            page_item(styles=bold, text="Give ORS"),
            page_item(text="Give ORS"),
            page_item(text="Give ORS"),
            page_item(language="fr", styles=italic, text="Urgence"),
        )
    ]
    unchanged = {"plain": None, "plain_styles": None}
    sro = [style_piece("Donner la "), style_piece("SRO", bold=True)]
    translations = {
        "texts": [
            {"id": "t1", "translation": "Donner la SRO", "translation_styles": sro},
            {"id": "t2", "translation": "Donner la SRO", "translation_styles": None},
        ]
    }
    plain_translation = {
        "texts": [
            {
                "id": "t1",
                "plain": "Donner SRO",
                "plain_styles": [style_piece("Donner "), style_piece("SRO", bold=True)],
            },
            {"id": "t2"} | unchanged,
            {"id": "t3"} | unchanged,
        ]
    }
    english_plain = {
        "texts": [{"id": f"t{number}"} | unchanged for number in range(1, 4)]
    }

    mock, document = assemble_pdf(
        pages,
        plain_answers=[english_plain, plain_translation],
        run={"styles": True, "translate_to": "fr"},
        translation_answers=[translations],
    )

    (request,) = _with_agent(mock, "translator")
    assert _texts_sent(request) == ["Give ORS", "Give ORS"]
    english, translated = _with_agent(mock, "simplifier")
    assert _texts_sent(english) == ["Give ORS", "Give ORS", "Urgence"]
    assert _texts_sent(translated) == ["Donner la SRO", "Donner la SRO", "Urgence"]
    styled, unstyled, copy, french = _texts(document)

    def marked(text: str | None, runs: list[StyleRun]) -> list[tuple[str, bool]]:
        """Give the characters and boldness of each run."""

        assert text is not None
        return [(text[run.start : run.end], run.bold) for run in runs]

    assert styled.translation == "Donner la SRO"
    assert marked(styled.translation, styled.translation_styles) == [("SRO", True)]
    assert styled.translation_plain == "Donner SRO"
    assert marked(styled.translation_plain, styled.translation_plain_styles) == [
        ("SRO", True)
    ]
    for text in (unstyled, copy):
        assert (text.translation, text.translation_styles) == ("Donner la SRO", [])
        assert (text.translation_plain, text.translation_plain_styles) == (
            "Donner la SRO",
            [],
        )
    assert [run.italic for run in french.styles] == [True]
    assert (french.translation, french.translation_styles) == (
        "Urgence",
        french.styles,
    )
    assert french.translation_plain_styles == french.styles


@pytest.mark.parametrize(
    "changed", [True, False], ids=["new-instructions", "same-instructions"]
)
def test_the_assembly_pause_shows_a_held_translation_only_for_the_same_instructions(
    blank_pdf: Callable[..., Path],
    changed: bool,
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """At the pause after assembly, a held translation is shown only if still current.

    The first run translates ``Red`` as ``Rouge``. The next run keeps French, changes
    assembly's instructions and leaves the pause on, so it pauses after assembly.
    With new translation instructions, the returned and loaded documents and the
    report leave out ``Rouge``, and the run after the pause sends the instructions
    and gets ``Red``. With the same instructions, all three keep ``Rouge``, and the
    run after the pause sends nothing.
    """

    instructions = "Keep the color Red in English."
    _start(mock_providers, survey_answer, translation_texts={"Red": "Rouge"})
    pdf = blank_pdf(2)
    pydelity.run(pdf, output_dir="out", pause=False, translate_to="fr")
    advanced: dict[str, object] = {
        "assembly": {"instructions": "Keep each list entry whole."}
    }
    if changed:
        advanced["translation"] = {"instructions": instructions}
    mock = _start(mock_providers, survey_answer, translation_texts={"Red": "Red"})

    paused = pydelity.run(pdf, advanced=advanced, output_dir="out", translate_to="fr")

    held = (None, None) if changed else ("Rouge", "Rouge")
    assert paused.record is not None
    assert paused.record.status == "paused"
    assert [(step.name, step.status) for step in paused.record.steps][-4:-2] == [
        ("assembly", "completed"),
        ("translation", "skipped"),
    ]
    assert _red(paused.document) == held
    assert pydelity.load("out").document == paused.document
    report = Path("out/report.html").read_text(encoding="utf-8")
    assert ("Rouge" in report) is not changed
    before = len(mock.requests)

    resumed = pydelity.run(
        pdf, advanced=advanced, output_dir="out", pause=False, translate_to="fr"
    )

    assert _red(resumed.document) == (("Red", "Red") if changed else held)
    sent = [
        (request.agent, instructions in json.dumps(request.body, ensure_ascii=False))
        for request in mock.requests[before:]
        if request.route == "model"
    ]
    assert sent == ([("translator", True), ("simplifier", True)] if changed else [])


def test_translate_runs_every_step_without_pausing_and_then_reuses_the_document(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """``translate`` runs the steps it needs at once; ``atranslate`` then reuses them.

    The first call surveys, extracts, verifies the break, assembles and translates,
    with no pause, ``run.json`` or report. The second call sends nothing and returns
    the same translations.
    """

    mock = _start(mock_providers, survey_answer)
    pdf = blank_pdf(2)

    document = pydelity.translate(pdf, output_dir="out", translate_to="fr")

    assert isinstance(document, DocumentFile)
    assert {request.agent for request in mock.requests if request.route == "model"} >= {
        "surveyor",
        "extractor",
        "joiner",
        "translator",
    }
    assert all(text.translation is not None for text in _texts(document))
    assert not Path("out/run.json").exists()
    assert not Path("out/report.html").exists()
    before = len(mock.requests)

    again = asyncio.run(pydelity.atranslate(pdf, output_dir="out", translate_to="fr"))

    assert len(mock.requests) == before
    assert again is not None
    assert [text.translation for text in _texts(again)] == [
        text.translation for text in _texts(document)
    ]


def test_translation_instructions_reach_only_translation_s_requests(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """``advanced.translation.instructions`` go to translation's model and verifier.

    The translator's requests, the requests for the translations' plain versions
    and the verifier's reviews of both carry the instructions. The survey, page
    extraction, page-break verification and assembly, its plain versions included,
    get none of them.
    """

    instructions = "Keep the colors in English."
    mock = _start(mock_providers, survey_answer)

    pydelity.run(
        blank_pdf(2),
        advanced={"translation": {"instructions": instructions, "verify": True}},
        output_dir="out",
        pause=False,
        translate_to="fr",
    )

    requests = [request for request in mock.requests if request.route == "model"]

    def of_translation(request: RecordedRequest) -> bool:
        """Tell whether a request is translation's, by its agent and its texts."""

        if request.agent in ("translator", "verifier"):
            return True
        sent = _texts_sent(request)
        return request.agent == "simplifier" and all(
            text.startswith("[fr] ") or text == _FRENCH for text in sent
        )

    carrying = [
        instructions in json.dumps(request.body, ensure_ascii=False)
        for request in requests
    ]
    assert carrying == [of_translation(request) for request in requests]
    reviewed = {request.reviews for request in requests if request.agent == "verifier"}
    assert reviewed == {"simplifier", "translator"}
    assert any(request.agent == "joiner" for request in requests)
    assert (
        sum(
            request.agent == "simplifier" and not of_translation(request)
            for request in requests
        )
        == 1
    )


def test_translation_off_keeps_the_translations_and_on_again_reuses_them(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """Turning translation off keeps the translations; turning it on asks for none.

    With translation off, new assembly instructions make assembly write the
    document again. Each unchanged text keeps its translation, and nothing is sent
    for translation. The domain schema reads the same text, so it is reused, and
    projection writes ``domain.json`` again from its saved answers. Turned on again
    into the same language, translation reuses the saved answers and sends nothing.
    """

    mock = _start(mock_providers, survey_answer)
    pdf = blank_pdf(2)
    first = pydelity.run(
        pdf, output_dir="out", pause=False, plain_text=False, translate_to="fr"
    )
    assert first.document is not None
    translations = [text.translation for text in _texts(first.document)]
    assert all(translations)
    before = len(mock.requests)
    changed = {"assembly": {"instructions": "Keep each list entry whole."}}

    off = pydelity.run(
        pdf, advanced=changed, output_dir="out", pause=False, plain_text=False
    )

    assert [request.agent for request in mock.requests[before:]] == ["joiner"]
    assert off.document is not None
    assert [text.translation for text in _texts(off.document)] == translations
    assert off.document.translation is not None
    assert off.document.translation.language == "fr"
    assert off.record is not None
    assert [(step.name, step.status) for step in off.record.steps][-3:] == [
        ("assembly", "completed"),
        ("schema", "reused"),
        ("projection", "completed"),
    ]
    before = len(mock.requests)

    on = pydelity.run(
        pdf,
        advanced=changed,
        output_dir="out",
        pause=False,
        plain_text=False,
        translate_to="fr",
    )

    assert mock.requests[before:] == []
    assert on.document is not None
    assert [text.translation for text in _texts(on.document)] == translations
    assert on.record is not None
    assert [(step.name, step.status) for step in on.record.steps][-3:] == [
        ("translation", "completed"),
        ("schema", "reused"),
        ("projection", "completed"),
    ]


def test_translation_on_translates_every_text_once_with_plain_versions(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """``translate_to`` gives every text its translation and a plain version of it.

    The sentence joined across the break is sent as one text. List entries, table
    cells and page furniture are sent too. Each translation then gets a plain
    version from a plain-version request listing the translations, and the
    document and the cost ledger record translation's answers.
    """

    mock = _start(
        mock_providers,
        survey_answer,
        plain_texts={"[fr] Page 1": "Page 1 in plain words"},
    )

    result = pydelity.run(
        blank_pdf(2), output_dir="out", pause=False, translate_to="fr"
    )

    (request,) = _with_agent(mock, "translator")
    assert request.target == "batch 1"
    sent = _texts_sent(request)
    assert _FOX in sent
    assert "The quick brown fox" not in sent
    assert {"Red", "Blue", "Name", "Score", "Ana", "9", "Page 1"} <= set(sent)
    plain_requests = _with_agent(mock, "simplifier")
    assert len(plain_requests) == 2
    assert "[fr] Page 1" in _texts_sent(plain_requests[-1])
    assert result.document is not None
    texts = _texts(result.document)
    assert all(
        text.translation is not None and text.translation_plain is not None
        for text in texts
    )
    (sentence,) = [unit for unit in result.document.units if unit.joined]
    assert sentence.text is not None
    assert sentence.text.translation == f"[fr] {_FOX}"
    (furniture,) = result.document.furniture
    assert furniture.text is not None
    assert (furniture.text.translation, furniture.text.translation_plain) == (
        "[fr] Page 1",
        "Page 1 in plain words",
    )
    record = result.document.translation
    assert record is not None
    assert record.language == "fr"
    assert sorted(answer.kind for answer in record.answers) == ["plain", "translation"]
    assert sorted(
        (line.agent, line.target)
        for line in result.ledger
        if line.step == "translation"
    ) == [("simplifier", "batch 1"), ("translator", "batch 1")]
    assert result.record is not None
    assert [(step.name, step.status) for step in result.record.steps][-3:] == [
        ("translation", "completed"),
        ("schema", "completed"),
        ("projection", "completed"),
    ]


def test_translation_s_model_setting_chooses_its_model_and_effort(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    survey_answer: Callable[..., dict[str, object]],
) -> None:
    """``advanced.translation.model`` and ``effort`` apply to translation alone.

    Translation's requests, plain versions included, go to OpenAI's model at low
    effort, and its ledger lines name that model. Every other step keeps its
    default Anthropic model.
    """

    mock = _start(mock_providers, survey_answer)

    result = pydelity.run(
        blank_pdf(2),
        advanced={"translation": {"effort": "low", "model": "openai:gpt-6.2-astra"}},
        output_dir="out",
        pause=False,
        translate_to="fr",
    )

    requests = [request for request in mock.requests if request.route == "model"]
    translation = [request for request in requests if request.provider == "openai"]
    assert [request.agent for request in translation] == ["translator", "simplifier"]
    assert all(
        request.body["model"] == "gpt-6.2-astra"
        and request.body["reasoning"] == {"context": "auto", "effort": "low"}
        for request in translation
    )
    assert {
        request.agent for request in requests if request.provider == "anthropic"
    } >= {
        "joiner",
        "simplifier",
    }
    assert {
        (line.step, line.provider, line.model)
        for line in result.ledger
        if line.step in ("assembly", "translation")
    } == {
        ("assembly", "anthropic", "claude-opus-5-5"),
        ("translation", "openai", "gpt-6.2-astra"),
    }
