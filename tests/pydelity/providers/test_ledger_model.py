"""Tests for model requests: provider retries, provider errors and the ledger.

The stand-in provider server fails model requests on demand. Temporary failures
carry a 1-millisecond ``retry-after-ms`` header, so retries do not wait.
"""

# Standard Library
import json

from collections.abc import Callable
from pathlib import Path

# Third Party Library
import pytest

# Package Library
import pydelity

from pydelity.costs.pricing import GENAI_PRICES_SOURCE
from pydelity.errors import ProviderError
from tests.fixtures.mock_providers import MockProviders

# The 2-page scanned test PDF, with no text layer.
_SCAN = "irs_form_1040a_1965_scan.pdf"

# Every step that has its own settings in ``advanced``.
_STEPS = (
    "assembly",
    "extraction",
    "page_breaks",
    "projection",
    "schema",
    "survey",
    "translation",
)


def _model_statuses(mock: MockProviders) -> list[int]:
    """List the reply statuses of the model requests the stand-in received.

    Parameters
    ----------
    mock
        The stand-in server.

    Returns
    -------
    list[int]
        Each model request's HTTP status, in order.
    """

    return [request.status for request in mock.requests if request.route == "model"]


@pytest.mark.parametrize(("retries", "status"), [(0, 429), (3, 503)])
def test_a_request_is_sent_at_most_one_plus_the_retry_setting_times(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    retries: int,
    status: int,
    survey_answer: Callable[..., dict],
) -> None:
    """With every attempt failing, the request goes out ``1 + retries`` times.

    The run then raises a temporary `ProviderError` that names the retry count.
    """

    mock = mock_providers(answers=[survey_answer()])
    mock.add_fault(route="model", status=status, times=None)

    with pytest.raises(ProviderError) as raised:
        pydelity.run(
            pdf_path(_SCAN), advanced={"provider_retries": retries}, output_dir="out"
        )

    assert _model_statuses(mock) == [status] * (1 + retries)
    error = raised.value
    assert (error.status_code, error.temporary) == (status, True)
    word = "retry" if retries == 1 else "retries"
    assert f"It still failed after {retries} {word} (advanced.provider_retries)." in (
        str(error)
    )
    assert pydelity.load("out").ledger == []


def test_a_request_the_provider_rejects_is_sent_once_and_keeps_its_message_apart(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """A 400 is not retried, and only the error's own field holds the message.

    The provider's message could quote the PDF. The error's text, its cause and
    ``run.json`` leave it out. The message names the context window, but the
    provider's error is not the one for a request too long for it, so the survey
    does not try page ranges. The run is recorded as failed and every file in the
    folder still loads.
    """

    mock = mock_providers(answers=[survey_answer()])
    rejection = "The PDF exceeds the model's context window."
    mock.add_fault(message=rejection, route="model", status=400, times=None)

    with pytest.raises(ProviderError) as raised:
        pydelity.run(pdf_path(_SCAN), output_dir="out")

    assert _model_statuses(mock) == [400]
    error = raised.value
    assert error.provider_message == rejection
    assert (
        error.status_code,
        error.temporary,
        error.upload_error,
        error.context_window_exceeded,
    ) == (400, False, None, False)
    assert (error.provider, error.model) == ("anthropic", "claude-opus-5-5")
    assert rejection not in str(error)
    assert error.__cause__ is None
    loaded = pydelity.load("out")
    assert loaded.record is not None
    assert loaded.record.status == "failed"
    assert loaded.record.error is not None
    assert "HTTP 400 (Bad Request)" in loaded.record.error
    assert rejection not in Path("out/run.json").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("model", "effort", "level"),
    [
        ("gemini-4-carbon", "medium", "MEDIUM"),
        ("gemini-4-hydrogen", "low", "LOW"),
        ("gemini-4-neon", "high", "HIGH"),
    ],
)
def test_every_step_and_its_verifier_run_on_a_gemini_model_at_its_thinking_level(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    canned_answers: Callable[[str], dict[str, object]],
    effort: str,
    level: str,
    mock_providers: Callable[..., MockProviders],
    model: str,
    pdf_path: Callable[[str], Path],
    survey_verdict: Callable[..., dict],
) -> None:
    """Every request of every step goes to the Gemini model and is priced.

    Each request sends the effort setting as Gemini's thinking level, never
    ``MINIMAL`` or a thinking budget, and asks for JSON with no answer schema, so
    every request uses the same output mode. ``cost.jsonl`` prices each request
    under ``google``.
    """

    mock = mock_providers(**canned_answers(_SCAN), survey_verdicts=[survey_verdict()])
    advanced = {step: {"effort": effort} for step in _STEPS}

    result = pydelity.run(
        pdf_path(_SCAN),
        advanced=advanced,
        model=f"google:{model}",
        output_dir="out",
        pause=False,
        translate_to="fr",
        verify=True,
    )

    assert result.record is not None
    assert result.record.status == "completed"
    requests = [request for request in mock.requests if request.route == "model"]
    assert {(request.provider, request.status) for request in requests} == {
        ("google", 200)
    }
    assert {request.path.split(":")[0].rsplit("/")[-1] for request in requests} == {
        model
    }
    assert {str(request.agent) for request in requests} == {
        "None",
        "extractor",
        "outliner",
        "projector",
        "proposer",
        "simplifier",
        "surveyor",
        "translator",
        "verifier",
    }
    for request in requests:
        config = request.body["generationConfig"]
        assert isinstance(config, dict)
        # google-genai sends the thinking level under its Python field name, which
        # Gemini's REST API accepts as it does the camel-case one.
        assert config["thinkingConfig"] == {"thinking_level": level}
        assert config["responseMimeType"] == "application/json"
        assert not {"responseJsonSchema", "responseSchema"} & set(config)
    ledger = pydelity.load("out").ledger
    assert len(ledger) == len(requests)
    assert {(line.provider, line.model) for line in ledger} == {("google", model)}
    assert all(line.cost_usd is not None and line.cost_usd > 0 for line in ledger)


def test_every_step_and_its_verifier_run_on_gpt_6_3_astra_and_are_priced(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_verdict: Callable[..., dict],
) -> None:
    """Every request of every step goes to GPT-6.3 Astra and is priced upstream.

    Each request sends the effort setting with automatic reasoning context and asks
    for an answer schema. Only the domain schema and projection answers, and their
    verifiers' answers, have ``strict`` off. The PDF is uploaded once, and the
    requests that read it cite the upload. ``cost.jsonl`` prices each request from
    the installed price data, and the run records no warning.
    """

    mock = mock_providers(**canned_answers(_SCAN), survey_verdicts=[survey_verdict()])

    result = pydelity.run(
        pdf_path(_SCAN),
        advanced={step: {"effort": "low"} for step in _STEPS},
        model="openai:gpt-6.3-astra",
        output_dir="out",
        pause=False,
        translate_to="fr",
        verify=True,
    )

    assert result.record is not None
    assert result.record.status == "completed"
    assert result.record.warnings == []
    requests = [request for request in mock.requests if request.route == "model"]
    assert {
        (request.provider, request.path, request.status) for request in requests
    } == {("openai", "/openai/v1/responses", 200)}
    assert {str(request.agent) for request in requests} == {
        "None",
        "extractor",
        "outliner",
        "projector",
        "proposer",
        "simplifier",
        "surveyor",
        "translator",
        "verifier",
    }
    reading_the_pdf = set()
    for request in requests:
        assert request.body["model"] == "gpt-6.3-astra"
        assert request.body["reasoning"] == {"context": "auto", "effort": "low"}
        text, messages = request.body["text"], request.body["input"]
        assert isinstance(text, dict)
        assert isinstance(messages, list)
        answer_format = text["format"]
        assert answer_format["type"] == "json_schema"
        free_form = {request.agent, request.reviews} & {"projector", "proposer"}
        assert answer_format["strict"] is not free_form
        parts = [
            part["type"]
            for message in messages
            if isinstance(message.get("content"), list)
            for part in message["content"]
        ]
        if "input_file" in parts:
            reading_the_pdf.add(str(request.agent))
    assert reading_the_pdf == {"outliner", "proposer", "surveyor", "verifier"}
    uploads = [request for request in mock.requests if request.route == "upload"]
    assert [(request.provider, request.path) for request in uploads] == [
        ("openai", "/openai/v1/files")
    ]
    ledger = pydelity.load("out").ledger
    assert len(ledger) == len(requests)
    assert {(line.provider, line.model, line.price_source) for line in ledger} == {
        ("openai", "gpt-6.3-astra", GENAI_PRICES_SOURCE)
    }
    assert all(line.cost_usd is not None and line.cost_usd > 0 for line in ledger)


def test_each_step_s_own_gemini_model_gets_only_that_step_s_requests(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
) -> None:
    """A step set to a Gemini model sends its requests there; the others do not.

    Page extraction goes to ``gemini-4-carbon`` and the domain schema to
    ``gemini-4-hydrogen``, while every other step keeps the default Anthropic model.
    Each provider that reads the PDF gets its own upload.
    """

    mock = mock_providers(**canned_answers(_SCAN))
    advanced = {
        "extraction": {"model": "google:gemini-4-carbon"},
        "schema": {"model": "google:gemini-4-hydrogen"},
    }

    result = pydelity.run(
        pdf_path(_SCAN), advanced=advanced, output_dir="out", pause=False
    )

    assert result.record is not None
    assert result.record.status == "completed"
    sent = {
        (str(request.agent), request.provider)
        for request in mock.requests
        if request.route == "model"
    }
    assert sent == {
        ("None", "anthropic"),
        ("extractor", "google"),
        ("outliner", "anthropic"),
        ("projector", "anthropic"),
        ("proposer", "google"),
        ("simplifier", "anthropic"),
        ("surveyor", "anthropic"),
    }
    ledger = pydelity.load("out").ledger
    assert {
        (line.step, line.model) for line in ledger if line.provider == "google"
    } == {
        ("extraction", "gemini-4-carbon"),
        ("schema", "gemini-4-hydrogen"),
    }
    uploads = json.loads(Path("out/uploads.json").read_text(encoding="utf-8"))
    assert sorted(upload["provider"] for upload in uploads["uploads"]) == [
        "anthropic",
        "google",
    ]


def test_fewer_temporary_failures_than_the_retries_still_complete(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """Two temporary failures with the default two retries end in a survey.

    Failed attempts return no usage, so only the answered request is a ledger line.
    The run then pauses after the new survey, as every run does by default.
    """

    mock = mock_providers(answers=[survey_answer()])
    mock.add_fault(route="model", status=429, times=2)

    result = pydelity.run(pdf_path(_SCAN), output_dir="out")

    assert _model_statuses(mock) == [429, 429, 200]
    assert result.record is not None
    assert result.record.status == "paused"
    assert len(result.ledger) == 1
    assert result.record.steps[0].requests == 1
