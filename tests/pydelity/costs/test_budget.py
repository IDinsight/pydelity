"""Tests for spend control from Python: ``max_cost``, unpriced models and estimates.

The Python API never prompts. A run that could go over ``max_cost`` warns, then
continues only when the caller passed ``allow_over_max_cost=True``.
"""

# Standard Library
import asyncio
import dataclasses
import re

from collections.abc import Callable
from decimal import Decimal
from pathlib import Path

# Third Party Library
import pytest

from pydantic_ai.messages import ModelResponse
from pydantic_ai.usage import RequestUsage

# Package Library
import pydelity

from pydelity.api import arun_with_questions
from pydelity.config.schemas import Config, ModelPrices
from pydelity.costs.budget import (
    TYPICAL_OUTPUT_TOKENS,
    TYPICAL_SURVEY_VERDICT_OUTPUT_TOKENS,
    AssemblyRequestSize,
    SpendDeclinedError,
    SpendGuard,
    WindowRequestSize,
    estimate_assembly,
    estimate_projection,
)
from pydelity.costs.pricing import price_response
from pydelity.costs.schemas import CostEstimate, MaxCostWarning, StepEstimate
from pydelity.errors import BudgetExceededError, PydelityWarning
from pydelity.providers.profiles import PROFILES
from tests.fixtures.mock_providers import MockProviders

# The 2-page scanned test PDF, with no text layer.
_SCAN = "irs_form_1040a_1965_scan.pdf"

# A model ID that genai-prices does not know, so its requests are unpriced.
_UNPRICED_MODEL = "anthropic:claude-not-a-real-model-1"


class _NoStdin:
    """A stand-in for ``sys.stdin`` that fails the test if anything reads it."""

    def isatty(self) -> bool:
        """Claim to be a terminal, so a prompt would be tempted to read."""

        return True

    def read(self, *args: object) -> str:
        """Fail: the Python API must never read input."""

        raise AssertionError("the Python API read stdin")

    def readline(self, *args: object) -> str:
        """Fail: the Python API must never read input."""

        raise AssertionError("the Python API read stdin")


def _sent(mock: MockProviders) -> list[str]:
    """List the routes of the requests the stand-in received.

    Parameters
    ----------
    mock
        The stand-in server.

    Returns
    -------
    list[str]
        ``upload`` or ``model`` for each request, in order.
    """

    return [str(request.route) for request in mock.requests]


def test_a_cache_price_of_zero_is_priced_as_zero() -> None:
    """A cache price of 0 under ``advanced.models`` makes cached tokens free.

    An unset cache price still prices them at the input price.
    """

    response = ModelResponse(
        model_name="claude-opus-5-5",
        parts=[],
        usage=RequestUsage(
            cache_read_tokens=1_000_000,
            cache_write_tokens=1_000_000,
            input_tokens=3_000_000,
            output_tokens=0,
        ),
    )
    free = ModelPrices(
        cache_read_usd_per_mtok=Decimal(0),
        cache_write_usd_per_mtok=Decimal(0),
        input_usd_per_mtok=Decimal(2),
        output_usd_per_mtok=Decimal(10),
    )
    unset = ModelPrices(input_usd_per_mtok=Decimal(2), output_usd_per_mtok=Decimal(10))

    priced = {
        name: price_response(
            model="anthropic:claude-opus-5-5",
            overrides={"anthropic:claude-opus-5-5": prices},
            response=response,
        )
        for name, prices in (("free", free), ("unset", unset))
    }

    assert priced["free"] == (Decimal(2), "config")
    assert priced["unset"] == (Decimal(6), "config")


def test_a_page_about_to_be_sent_leaves_only_the_other_page_in_the_forecast(
    blank_pdf: Callable[..., Path],
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    survey_answer: Callable[..., dict],
) -> None:
    """The check before a page is sent adds the price of the page still to come.

    At the prices set, an image costs $1 of input. The middle page of three sends
    three images and the last page two. Before the middle page is sent, its highest
    possible cost takes the place of its own $3 in the forecast, which adds about the
    $0.13 of a full output limit. That is over a ``max_cost`` set $0.05 above the
    forecast, so nothing is sent. Taking the last page's $2 out instead would put the
    projected spend $1 higher.
    """

    pdf = blank_pdf(3)
    mock = mock_providers(answers=[survey_answer()])
    monkeypatch.setitem(
        PROFILES,
        "anthropic",
        dataclasses.replace(PROFILES["anthropic"], image_tokens=1_000_000),
    )
    settings: dict[str, object] = {
        "advanced": {
            "extraction": {"concurrent_pages": 1},
            "models": {
                "anthropic:claude-opus-5-5": {
                    "input_usd_per_mtok": "1",
                    "output_usd_per_mtok": "1",
                }
            },
        },
        "output_dir": "out",
        "pages": "2-3",
        "pause": False,
    }
    pydelity.survey(pdf, config=settings)
    requests_before = len(mock.requests)
    estimate = pydelity.estimate(pdf, config=settings)
    assert estimate.expected_usd is not None
    forecast = estimate.spent_usd + estimate.expected_usd
    asked: list[MaxCostWarning] = []

    def decide(warning: MaxCostWarning) -> bool:
        """Record the question and answer no."""

        asked.append(warning)
        return False

    with (
        pytest.raises(BudgetExceededError),
        pytest.warns(PydelityWarning, match="could go over max_cost"),
    ):
        asyncio.run(
            arun_with_questions(
                pdf,
                config=settings,
                confirm=lambda _: True,
                decide_over_max_cost=decide,
                max_cost=forecast + Decimal("0.05"),
            )
        )

    assert len(mock.requests) == requests_before
    (warning,) = asked
    assert warning.projected_usd is not None
    assert Decimal("0.05") < warning.projected_usd - forecast < Decimal("0.2")


def test_a_possible_chain_counts_at_a_quarter_expected_and_in_full_in_requests(
    pdf_path: Callable[[str], Path],
) -> None:
    """Before the verdicts exist, a possible chain counts at a quarter of a chain.

    With assembly's verifier on, a possible chain's expected cost, its verifier
    request included, is a quarter of the same request counted as a chain. Its
    request count is the chain's in full.
    """

    config = Config(pdf=pdf_path(_SCAN), verify=True)
    size = AssemblyRequestSize(answered=False, chars=20_000, images=2, pdf_pages=0)

    def estimate(*, possible: bool, sizes: list[AssemblyRequestSize]) -> StepEstimate:
        """Estimate assembly for one request, as a chain or as a possible chain."""

        return estimate_assembly(
            chains=[] if possible else sizes,
            config=config,
            decisions=[],
            outline=None,
            plain=[],
            possible_chains=sizes if possible else [],
            possible_decisions=0,
        )

    chain = estimate(possible=False, sizes=[size])
    possible_chain = estimate(possible=True, sizes=[size])

    assert (chain.verifier, possible_chain.verifier) == (True, True)
    assert chain.expected_usd is not None
    assert possible_chain.expected_usd is not None
    assert possible_chain.expected_usd > 0
    assert possible_chain.expected_usd * 4 == chain.expected_usd
    assert possible_chain.planned_requests == chain.planned_requests == 6
    assert (chain.requests_max, possible_chain.requests_max) == (None, None)
    assert not possible_chain.reused


@pytest.mark.parametrize(("verify", "requests"), [(False, 3), (True, 6)])
def test_a_possible_decision_is_a_condition_and_not_in_the_count_or_expected_cost(
    pdf_path: Callable[[str], Path], requests: int, verify: bool
) -> None:
    """Before the verdicts exist, a possible decision is named and not counted.

    With one possible chain, three possible decisions add only the reason that
    could add requests. The planned count and the expected cost stay the possible
    chain's, and the estimate gives no most requests.
    """

    config = Config(pdf=pdf_path(_SCAN), verify=verify)
    size = AssemblyRequestSize(answered=False, chars=20_000, images=2, pdf_pages=0)

    without, with_decisions = (
        estimate_assembly(
            chains=[],
            config=config,
            decisions=[],
            outline=None,
            plain=[],
            possible_chains=[size],
            possible_decisions=count,
        )
        for count in (0, 3)
    )

    assert (without.planned_requests, with_decisions.planned_requests) == (
        requests,
        requests,
    )
    assert (without.requests_max, with_decisions.requests_max) == (None, None)
    assert with_decisions.conditions == [
        *without.conditions,
        "A disagreement between break judgments can require arbitration.",
    ]
    assert without.expected_usd is not None
    assert without.expected_usd > 0
    assert with_decisions.expected_usd == without.expected_usd
    assert (with_decisions.reused, with_decisions.verifier) == (False, verify)


@pytest.mark.parametrize(
    "model",
    ["anthropic:claude-opus-5-5", "google:gemini-4-neon"],
    ids=["anthropic", "google"],
)
def test_a_request_that_would_go_over_max_cost_stops_before_it_is_sent(
    mock_providers: Callable[..., MockProviders],
    model: str,
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """When real usage beats the estimate, the next request is checked and stopped.

    At one dollar per million tokens, a ``max_cost`` of $1 is above the run's
    expected cost and above the first request's highest possible cost, its input
    plus 32,000 output tokens. The first answer fails a check and its 5,000,000
    input tokens cost $5, so the check before the retry fails and raises before the
    retry is sent.
    """

    advanced = {
        "models": {model: {"input_usd_per_mtok": "1", "output_usd_per_mtok": "1"}},
        "survey": {"check_retries": 1},
    }
    estimate = pydelity.estimate(
        pdf_path(_SCAN), advanced=advanced, model=model, output_dir="out"
    )
    assert estimate.expected_usd is not None
    assert estimate.expected_usd < 1
    mock = mock_providers(
        answers=[survey_answer(languages=[]), survey_answer()], input_tokens=5_000_000
    )

    with (
        pytest.raises(BudgetExceededError),
        pytest.warns(PydelityWarning, match="could go over max_cost"),
    ):
        pydelity.run(
            pdf_path(_SCAN),
            advanced=advanced,
            max_cost="1",
            model=model,
            output_dir="out",
        )

    assert _sent(mock) == ["upload", "model"]
    loaded = pydelity.load("out")
    assert loaded.record is not None
    assert loaded.record.status == "stopped"
    assert loaded.record.warnings[0].details["check"] == "request"
    (line,) = loaded.ledger
    assert (line.provider, line.price_source) == (model.partition(":")[0], "config")
    assert line.cost_usd is not None
    assert line.cost_usd > 5


def test_an_allowed_run_logs_and_records_the_max_cost_warning(
    log_messages: list[tuple[str, str]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """With ``allow_over_max_cost=True`` the warning is logged, issued and recorded.

    The record names ``max_cost``, the spend so far, the projected spend, the check
    and the decision.
    """

    mock = mock_providers(answers=[survey_answer()])

    with pytest.warns(PydelityWarning) as issued:
        result = pydelity.run(
            pdf_path(_SCAN), allow_over_max_cost=True, max_cost="0.01", output_dir="out"
        )

    assert _sent(mock) == ["upload", "model"]
    assert result.record is not None
    (warning,) = result.record.warnings
    assert warning.code == "max_cost_exceeded"
    assert set(warning.details) == {
        "allowed",
        "check",
        "max_cost",
        "projected_usd",
        "spent_usd",
    }
    assert Decimal(str(warning.details["max_cost"])) == Decimal("0.01")
    assert warning.details["check"] == "plan"
    assert [str(item.message) for item in issued] == [warning.message]
    assert ("WARNING", warning.message) in log_messages


def test_an_estimate_and_a_run_s_confirmation_hold_no_maximum_cost(
    pdf_path: Callable[[str], Path],
) -> None:
    """The estimate holds the expected cost and the request count, and no maximum.

    `estimate` returns the same estimate that a run passes to its confirmation.
    Neither the estimate nor any of its steps has a field for the most they could
    cost. Answering no stops the run.
    """

    asked: list[CostEstimate] = []

    def confirm(estimate: CostEstimate) -> bool:
        """Record the estimate and answer no."""

        asked.append(estimate)
        return False

    def decide(warning: MaxCostWarning) -> bool:
        """Answer no; with no ``max_cost`` set, nothing asks."""

        return False

    estimated = pydelity.estimate(
        pdf_path(_SCAN), output_dir="out", pause=False, verify=True
    )
    with pytest.raises(SpendDeclinedError):
        asyncio.run(
            arun_with_questions(
                pdf_path(_SCAN),
                confirm=confirm,
                decide_over_max_cost=decide,
                output_dir="out",
                pause=False,
                verify=True,
            )
        )

    (passed,) = asked
    assert passed == estimated
    assert set(passed.model_dump()) == {
        "accounting",
        "cache_assumptions",
        "expected_usd",
        "max_cost",
        "output_folder_unpriced_requests",
        "over_max_cost",
        "priced",
        "spent_usd",
        "steps",
        "warnings",
    }
    assert [set(step.model_dump()) for step in passed.steps] == [
        {
            "breaks",
            "conditions",
            "expected_usd",
            "model",
            "name",
            "pages",
            "planned_requests",
            "requests_max",
            "reused",
            "verifier",
        }
    ] * 6


def test_an_unpriced_model_trips_max_cost_with_no_projection(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """With ``max_cost`` set, a model with no known price counts as going over it."""

    mock = mock_providers(answers=[survey_answer()])

    with (
        pytest.raises(BudgetExceededError),
        pytest.warns(PydelityWarning, match="(?i)no price is known"),
    ):
        pydelity.run(
            pdf_path(_SCAN), max_cost="100", model=_UNPRICED_MODEL, output_dir="out"
        )

    assert mock.requests == []
    record = pydelity.load("out").record
    assert record is not None
    warnings = {warning.code: warning for warning in record.warnings}
    assert warnings["max_cost_exceeded"].details["projected_usd"] is None


def test_an_unpriced_model_without_max_cost_runs_and_records_no_price(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """Without ``max_cost`` nothing is checked; unpriced requests have null cost."""

    mock_providers(answers=[survey_answer()])

    with pytest.warns(PydelityWarning, match="No price is known"):
        result = pydelity.run(pdf_path(_SCAN), model=_UNPRICED_MODEL, output_dir="out")

    assert result.record is not None
    assert result.record.status == "paused"
    (entry,) = result.ledger
    assert (entry.cost_usd, entry.price_source) == (None, None)
    assert result.record.cost.unpriced_requests == 1
    assert result.record.cost.run_usd == Decimal(0)
    assert [w.code for w in result.record.warnings] == ["unpriced_model"]


def test_each_page_image_counts_toward_a_request_s_highest_cost(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    pdf_path: Callable[[str], Path],
) -> None:
    """A page request's highest cost counts its image at the provider's image tokens.

    With an image priced far above the page's text, the run's expected cost passes
    the check before spending, but the check before the first page request projects
    the image's cost on top of the longest answer, and stops the run unsent.
    """

    mock = mock_providers(**canned_answers(_SCAN))
    pydelity.survey(pdf_path(_SCAN), output_dir="out")
    spent = pydelity.load("out").ledger[0].cost_usd
    assert spent is not None
    monkeypatch.setitem(
        PROFILES,
        "anthropic",
        dataclasses.replace(PROFILES["anthropic"], image_tokens=1_000_000),
    )
    settings: dict[str, object] = {
        "advanced": {
            "models": {
                "anthropic:claude-opus-5-5": {
                    "input_usd_per_mtok": "1",
                    "output_usd_per_mtok": "100",
                }
            }
        },
        "output_dir": "out",
        "pages": "1",
    }
    estimate = pydelity.estimate(pdf_path(_SCAN), config=settings)
    requests_before = len(mock.requests)

    with (
        pytest.raises(BudgetExceededError),
        pytest.warns(PydelityWarning, match="could go over max_cost") as issued,
    ):
        pydelity.extract(pdf_path(_SCAN), config=settings, max_cost=spent + 3)

    assert estimate.expected_usd is not None
    assert estimate.expected_usd < 3
    assert len(mock.requests) == requests_before
    (warning,) = issued
    projected = re.search(r"makes \$([0-9.,]+)", str(warning.message))
    assert projected is not None
    # The longest answer alone costs $3.20; the image adds at least $1.00.
    assert Decimal(projected[1].replace(",", "")) >= spent + Decimal("4.20")


def test_earlier_spend_counts_and_a_disallowed_run_stops_resumably(
    log_messages: list[tuple[str, str]],
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """Spend from earlier runs counts toward ``max_cost``.

    Before the run, the spend so far plus the run's expected cost is compared with
    ``max_cost``. Without ``allow_over_max_cost`` the run raises
    `BudgetExceededError` before any upload or request, records ``stopped`` and
    never reads stdin. The run has ``overwrite`` on, so the error and the log say how
    to resume without paying for the survey again. The same call with
    ``allow_over_max_cost=True`` then runs the survey, pauses after it as usual, and
    keeps the earlier spend.
    """

    mock = mock_providers(answers=[survey_answer()], input_tokens=1_000_000)
    first = pydelity.run(pdf_path(_SCAN), output_dir="out")
    assert first.record is not None
    spent = first.record.cost.run_usd
    estimate = pydelity.estimate(pdf_path(_SCAN), output_dir="out", overwrite=True)
    assert estimate.expected_usd is not None
    assert estimate.expected_usd < spent
    max_cost = spent + estimate.expected_usd / 2
    monkeypatch.setattr("sys.stdin", _NoStdin())
    requests_before = len(mock.requests)

    with (
        pytest.raises(
            BudgetExceededError, match="allow_over_max_cost=True only if"
        ) as raised,
        pytest.warns(PydelityWarning, match="could go over max_cost"),
    ):
        pydelity.run(
            pdf_path(_SCAN), max_cost=max_cost, output_dir="out", overwrite=True
        )

    assert "resume with overwrite=False" in str(raised.value)
    assert any(
        "With overwrite on, paid work starts again at the survey" in message
        and "set overwrite to false in your config file (overwrite=False in Python)"
        in message
        and "including earlier results" in message
        for _, message in log_messages
    )
    assert len(mock.requests) == requests_before
    stopped = pydelity.load("out").record
    assert stopped is not None
    assert stopped.status == "stopped"
    (warning,) = stopped.warnings
    assert Decimal(str(warning.details["spent_usd"])) == spent
    assert (
        Decimal(str(warning.details["projected_usd"])) == spent + estimate.expected_usd
    )
    assert warning.details["allowed"] is False

    with pytest.warns(PydelityWarning, match="could go over max_cost"):
        allowed = pydelity.run(
            pdf_path(_SCAN),
            allow_over_max_cost=True,
            max_cost=max_cost,
            output_dir="out",
            overwrite=True,
        )

    assert allowed.record is not None
    assert allowed.record.status == "paused"
    assert len(allowed.ledger) == 2
    assert allowed.record.cost.output_folder_usd == spent * 2
    assert allowed.record.warnings[0].details["allowed"] is True


def test_estimate_writes_nothing_and_a_reusable_survey_costs_nothing(
    canned_answers: Callable[[str], dict[str, object]],
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_verdict: Callable[..., dict],
) -> None:
    """`estimate` sends nothing and writes nothing; after a full run it costs zero.

    Before the first run, the survey would pause the run, so only the survey is
    estimated. After a run through every step with the verifiers on, the survey,
    every page file, every verdict file, assembly's answers, the domain schema's
    notes and projection's ``domain.json`` are reused, so no step's figures include a
    verifier. The estimate also reports the folder's spend so far.
    """

    mock = mock_providers(**canned_answers(_SCAN), survey_verdicts=[survey_verdict()])

    before = pydelity.estimate(pdf_path(_SCAN), max_cost="0.0001", output_dir="out")

    assert not Path("out").exists()
    assert mock.requests == []
    assert before.over_max_cost is True
    assert [step.name for step in before.steps] == ["survey"]
    assert before.steps[0].planned_requests == 3
    assert before.steps[0].requests_max is None
    assert before.steps[0].conditions
    assert before.expected_usd is not None
    assert before.expected_usd > 0

    run = pydelity.run(pdf_path(_SCAN), output_dir="out", pause=False, verify=True)
    requests_after_run = len(mock.requests)
    after = pydelity.estimate(
        pdf_path(_SCAN), max_cost="0.0001", output_dir="out", verify=True
    )

    assert len(mock.requests) == requests_after_run
    assert [(step.name, step.reused, step.verifier) for step in after.steps] == [
        ("survey", True, False),
        ("extraction", True, False),
        ("page_breaks", True, False),
        ("assembly", True, False),
        ("schema", True, False),
        ("projection", True, False),
    ]
    assert (after.expected_usd, after.over_max_cost) == (0, False)
    assert run.record is not None
    assert after.spent_usd == run.record.cost.output_folder_usd


def test_prices_set_for_a_model_replace_the_looked_up_price(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """Prices under ``advanced.models`` price the model's requests instead."""

    mock_providers(answers=[survey_answer()], input_tokens=3_000, output_tokens=600)
    prices = {"input_usd_per_mtok": "1", "output_usd_per_mtok": "5"}

    result = pydelity.run(
        pdf_path(_SCAN),
        advanced={"models": {"anthropic:claude-opus-5-5": prices}},
        output_dir="out",
    )

    (entry,) = result.ledger
    assert entry.cost_usd == Decimal("0.006")
    assert entry.price_source == "config"


def test_requests_running_at_once_are_held_to_max_cost_together(
    tmp_path: Path,
) -> None:
    """Costs held by requests still running count toward ``max_cost``.

    Two requests of $0.40 and one of $0.20 fit a $1.00 limit together; a fourth
    request of $0.01 sent while they run gets the warning and, with a no, stops.
    The question is asked once.
    """

    asked: list[MaxCostWarning] = []

    def decide(warning: MaxCostWarning) -> bool:
        """Record the question and answer no."""

        asked.append(warning)
        return False

    guard = SpendGuard(
        decide=decide, ledger_path=tmp_path / "cost.jsonl", max_cost=Decimal("1.00")
    )

    async def send_at_once() -> None:
        """Hold three requests' costs, then try a fourth while they run."""

        release = asyncio.Event()
        holding = [asyncio.Event() for _ in range(3)]

        async def hold(cost: str, held: asyncio.Event) -> None:
            """Reserve a request's cost until released."""

            async with guard.reserve(Decimal(cost)):
                held.set()
                await release.wait()

        tasks = [
            asyncio.create_task(hold(cost, held))
            for cost, held in zip(("0.40", "0.40", "0.20"), holding, strict=True)
        ]
        for held in holding:
            await held.wait()
        with pytest.raises(BudgetExceededError):
            async with guard.reserve(Decimal("0.01")):
                pass
        release.set()
        await asyncio.gather(*tasks)

    with pytest.warns(PydelityWarning, match="could go over max_cost"):
        asyncio.run(send_at_once())

    (warning,) = asked
    assert (warning.check, warning.projected_usd) == ("request", Decimal("1.01"))
    assert warning.spent_usd == 0


def test_the_check_before_spending_counts_the_verifier_only_when_it_runs(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """The run's check against ``max_cost`` uses the estimate it would run with.

    A run through both steps projects the estimate without the verifier's requests,
    and the same run with the verifier on projects the estimate with them. Both
    stop before any upload or request.
    """

    mock = mock_providers(answers=[survey_answer()])
    projected: list[Decimal] = []
    estimated: list[Decimal | None] = []

    for verify in (False, True):
        estimate = pydelity.estimate(
            pdf_path(_SCAN), output_dir="out", pause=False, verify=verify
        )
        with (
            pytest.raises(BudgetExceededError),
            pytest.warns(PydelityWarning, match="could go over max_cost"),
        ):
            pydelity.run(
                pdf_path(_SCAN),
                max_cost="0.0001",
                output_dir="out",
                pause=False,
                verify=verify,
            )
        record = pydelity.load("out").record
        assert record is not None
        (warning,) = record.warnings
        projected.append(Decimal(str(warning.details["projected_usd"])))
        estimated.append(estimate.expected_usd)

    assert mock.requests == []
    assert projected == estimated
    assert projected[0] < projected[1]


def test_the_estimate_adds_translation_only_with_translate_to_and_its_verifier_when_on(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """Translation is estimated only when ``translate_to`` is set.

    Without it, the domain schema follows assembly, and projection the domain schema.
    With it, translation comes between assembly and the domain schema, counting a
    batch of translations and a batch of their plain versions with their check
    retries, and doubling its requests only when its verifier is on. The run's
    figures are the steps' sums.
    """

    mock = mock_providers(answers=[survey_answer()])
    pdf = pdf_path(_SCAN)

    estimates = [
        pydelity.estimate(pdf, output_dir="out", pause=False),
        pydelity.estimate(pdf, output_dir="out", pause=False, translate_to="fr"),
        pydelity.estimate(
            pdf, output_dir="out", pause=False, translate_to="fr", verify=True
        ),
    ]

    assert mock.requests == []
    with_translation = [
        "survey",
        "extraction",
        "page_breaks",
        "assembly",
        "translation",
        "schema",
        "projection",
    ]
    assert [[step.name for step in estimate.steps] for estimate in estimates] == [
        ["survey", "extraction", "page_breaks", "assembly", "schema", "projection"],
        with_translation,
        with_translation,
    ]
    without, with_verifier = (estimate.steps[4] for estimate in estimates[1:])
    assert [
        (step.model, step.pages, step.breaks, step.planned_requests, step.verifier)
        for step in (without, with_verifier)
    ] == [
        ("anthropic:claude-opus-5-5", None, None, 6, False),
        ("anthropic:claude-opus-5-5", None, None, 12, True),
    ]
    assert without.expected_usd is not None
    assert with_verifier.expected_usd is not None
    assert 0 < without.expected_usd < with_verifier.expected_usd
    assert estimates[0].expected_usd is not None
    assert estimates[1].expected_usd == estimates[0].expected_usd + without.expected_usd


def test_the_estimate_covers_the_later_steps_and_their_verifiers_only_when_they_run(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """Without the pause, the estimate adds the later steps the run will reach.

    Each page counts its extraction requests with their check retries, each break
    its page-break requests with theirs, and assembly a chain for the break, the
    outline and the plain versions with theirs, with each step's verifier requests
    only when the verifier is on, which the step's estimate says. The page steps'
    counts are the most they can send. The other steps give none and name what
    could add requests, for assembly a decision for the break only with the
    verifiers on. The domain schema
    counts its proposal with its check retries, and a verifier request for each
    attempt only with its verifier on. Projection counts a request for each window
    with its check retries, and a verifier request for each attempt only with its
    verifier on. With only page 2 selected, page 1 would have no page file, so the
    run would judge no break, not assemble, make no domain schema and not fill it,
    and the estimate leaves those steps out. The run's figures are the steps' sums.
    """

    mock = mock_providers(answers=[survey_answer()])

    estimates = [
        pydelity.estimate(pdf_path(_SCAN), output_dir="out", pause=False),
        pydelity.estimate(pdf_path(_SCAN), output_dir="out", pause=False, verify=True),
        pydelity.estimate(pdf_path(_SCAN), output_dir="out", pages=2, pause=False),
        pydelity.estimate(
            pdf_path(_SCAN), output_dir="out", pages=2, pause=False, verify=True
        ),
    ]

    assert mock.requests == []
    every_step = [
        "survey",
        "extraction",
        "page_breaks",
        "assembly",
        "schema",
        "projection",
    ]
    assert [[step.name for step in estimate.steps] for estimate in estimates] == [
        every_step,
        every_step,
        ["survey", "extraction"],
        ["survey", "extraction"],
    ]
    for estimate in estimates:
        for step in estimate.steps:
            assert step.expected_usd is not None
            assert step.expected_usd > 0
        assert estimate.expected_usd == sum(
            (step.expected_usd or 0 for step in estimate.steps), start=Decimal(0)
        )
    pages = [estimate.steps[1] for estimate in estimates]
    assert [
        (step.model, step.pages, step.breaks, step.requests_max, step.verifier)
        for step in pages
    ] == [
        ("anthropic:claude-opus-5-5", 2, None, 6, False),
        ("anthropic:claude-opus-5-5", 2, None, 12, True),
        ("anthropic:claude-opus-5-5", 1, None, 3, False),
        ("anthropic:claude-opus-5-5", 1, None, 6, True),
    ]
    breaks = [estimate.steps[2] for estimate in estimates[:2]]
    assert [
        (step.model, step.pages, step.breaks, step.requests_max, step.verifier)
        for step in breaks
    ] == [
        ("anthropic:claude-opus-5-5", None, 1, 3, False),
        ("anthropic:claude-opus-5-5", None, 1, 6, True),
    ]
    assembly = [estimate.steps[3] for estimate in estimates[:2]]
    # Three answers with three attempts each, and with the verifiers on a verifier
    # request for each attempt.
    assert [
        (step.model, step.pages, step.breaks, step.planned_requests, step.verifier)
        for step in assembly
    ] == [
        ("anthropic:claude-opus-5-5", None, None, 9, False),
        ("anthropic:claude-opus-5-5", None, None, 18, True),
    ]
    arbitration = "A disagreement between break judgments can require arbitration."
    assert [arbitration in step.conditions for step in assembly] == [False, True]
    schema = [estimate.steps[4] for estimate in estimates[:2]]
    # One proposal with three attempts, and with the verifier on a verifier request
    # for each attempt.
    assert [
        (step.model, step.pages, step.breaks, step.planned_requests, step.verifier)
        for step in schema
    ] == [
        ("anthropic:claude-opus-5-5", None, None, 3, False),
        ("anthropic:claude-opus-5-5", None, None, 6, True),
    ]
    projection = [estimate.steps[5] for estimate in estimates[:2]]
    # Before any run, the scan, which has no text layer, counts as one window with
    # three attempts, and with the verifier on a verifier request for each attempt.
    assert [
        (step.model, step.pages, step.breaks, step.planned_requests, step.verifier)
        for step in projection
    ] == [
        ("anthropic:claude-opus-5-5", None, None, 3, False),
        ("anthropic:claude-opus-5-5", None, None, 6, True),
    ]
    for estimate in estimates:
        for step in estimate.steps:
            fixed = step.name in {"extraction", "page_breaks"}
            assert step.requests_max == (step.planned_requests if fixed else None)
            assert bool(step.conditions) is not fixed
    for without, with_verifier in (
        pages[:2],
        pages[2:],
        breaks,
        assembly,
        schema,
        projection,
    ):
        assert without.expected_usd is not None
        assert with_verifier.expected_usd is not None
        assert without.expected_usd < with_verifier.expected_usd


def test_the_estimate_leaves_plain_versions_out_with_plain_text_off(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """With ``plain_text`` off, assembly and translation count no plain versions.

    Each step loses the batch of plain versions and its check retries, three
    requests each, and costs less, while the earlier steps' figures stay the same.
    """

    mock = mock_providers(answers=[survey_answer()])
    pdf = pdf_path(_SCAN)

    plain = pydelity.estimate(pdf, output_dir="out", pause=False, translate_to="fr")
    no_plain = pydelity.estimate(
        pdf, output_dir="out", pause=False, plain_text=False, translate_to="fr"
    )

    assert mock.requests == []
    assert [(step.name, step.planned_requests) for step in plain.steps[3:5]] == [
        ("assembly", 9),
        ("translation", 6),
    ]
    assert [(step.name, step.planned_requests) for step in no_plain.steps[3:5]] == [
        ("assembly", 6),
        ("translation", 3),
    ]
    for with_plain, without in zip(plain.steps[3:5], no_plain.steps[3:5], strict=True):
        assert with_plain.expected_usd is not None
        assert without.expected_usd is not None
        assert 0 < without.expected_usd < with_plain.expected_usd
    assert no_plain.steps[:3] == plain.steps[:3]
    assert no_plain.steps[5:] == plain.steps[5:]


@pytest.mark.parametrize(("neighbor_pages", "images"), [(0, 5), (2, 19)])
def test_the_extraction_estimate_before_the_survey_counts_the_neighbor_pages_setting(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    blank_pdf: Callable[..., Path],
    images: int,
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    neighbor_pages: int,
    survey_answer: Callable[..., dict],
) -> None:
    """Before the survey, each page's requests are priced with the setting's images.

    At the prices set, an image costs $1 of input. Of five pages, at 0 each page's
    requests carry only its own image, 5 in all, and at 2 they carry 3, 4, 5, 4 and
    3, 19 in all. The expected cost of a run through page extraction prices those
    images for the extractor and the verifier, and one marked copy of each page for
    the verifier, 5 more. A run whose ``max_cost`` is too low
    stops before the survey with the same projection as the estimate. Nothing is
    sent.
    """

    pdf = blank_pdf(5)
    mock = mock_providers(answers=[survey_answer()])
    config: dict[str, object] = {
        "advanced": {
            "extraction": {"neighbor_pages": neighbor_pages},
            "models": {
                "anthropic:claude-opus-5-5": {
                    "input_usd_per_mtok": "1",
                    "output_usd_per_mtok": "1",
                }
            },
        }
    }

    steps = []
    estimate = None
    for image_tokens in (0, 1_000_000):
        monkeypatch.setitem(
            PROFILES,
            "anthropic",
            dataclasses.replace(PROFILES["anthropic"], image_tokens=image_tokens),
        )
        estimate = pydelity.estimate(
            pdf, config=config, output_dir="out", pause=False, verify=True
        )
        steps.append(next(step for step in estimate.steps if step.name == "extraction"))
    with (
        pytest.raises(BudgetExceededError),
        pytest.warns(PydelityWarning, match="could go over max_cost"),
    ):
        pydelity.run(
            pdf,
            config=config,
            max_cost="0.0001",
            output_dir="out",
            pause=False,
            verify=True,
        )

    assert mock.requests == []
    without, with_images = steps
    assert without.expected_usd is not None
    assert with_images.expected_usd is not None
    assert with_images.expected_usd - without.expected_usd == 2 * images + 5
    record = pydelity.load("out").record
    assert record is not None
    (warning,) = record.warnings
    assert estimate is not None
    assert Decimal(str(warning.details["projected_usd"])) == estimate.expected_usd


@pytest.mark.parametrize(
    ("surveyed", "pages", "images"),
    [(False, "1-3", 7), (True, "2", 3)],
    ids=["before_the_survey", "after_the_survey"],
)
def test_the_extraction_estimate_prices_every_page_image_its_requests_carry(  # noqa: PLR0913, PLR0917 - fixtures and parameters
    blank_pdf: Callable[..., Path],
    images: int,
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    pages: str,
    survey_answer: Callable[..., dict],
    surveyed: bool,
) -> None:
    """Page extraction's estimate prices each page image a page's requests carry.

    At the prices set, an image costs $1 of input. Of three pages, the first and the
    last send their own image and one neighboring page's, and the middle page its
    own and two. Before the survey, all three pages cost $7 more with images than
    without for each of the extractor and the verifier, and the verifier's one marked
    copy of each page adds $3. After the survey, the middle page alone costs $3 more
    for each and $1 for its marked copy. Nothing is sent.
    """

    pdf = blank_pdf(3)
    mock = mock_providers(answers=[survey_answer()])
    prices: dict[str, object] = {
        "advanced": {
            "models": {
                "anthropic:claude-opus-5-5": {
                    "input_usd_per_mtok": "1",
                    "output_usd_per_mtok": "1",
                }
            }
        }
    }
    if surveyed:
        pydelity.survey(pdf, output_dir="out")
    requests_before = len(mock.requests)

    steps = []
    for image_tokens in (0, 1_000_000):
        monkeypatch.setitem(
            PROFILES,
            "anthropic",
            dataclasses.replace(PROFILES["anthropic"], image_tokens=image_tokens),
        )
        estimate = pydelity.estimate(
            pdf, config=prices, output_dir="out", pages=pages, pause=False, verify=True
        )
        steps.append(next(step for step in estimate.steps if step.name == "extraction"))

    assert len(mock.requests) == requests_before
    without, with_images = steps
    assert [(step.pages, step.verifier) for step in steps] == [
        (3 if pages == "1-3" else 1, True)
    ] * 2
    assert without.expected_usd is not None
    assert with_images.expected_usd is not None
    assert with_images.expected_usd - without.expected_usd == 2 * images + int(
        without.pages or 0
    )


@pytest.mark.parametrize(
    ("verify", "expected", "requests"),
    [(False, Decimal("0.149"), 9), (True, Decimal("0.4235"), 21)],
)
def test_the_projection_estimate_reads_the_shared_part_from_the_cache_after_the_first(
    expected: Decimal, pdf_path: Callable[[str], Path], requests: int, verify: bool
) -> None:
    """Projection's estimate prices the shared part as a cache read after the first.

    With two requests at once, 10 dollars per million input tokens, 1 per million
    read from the cache and 20 per million output tokens, four windows each share
    1,000 tokens of instructions and answer form. The second window's answer is
    saved. Each answer is its window's printed characters plus 1,150 tokens, up to
    ``max_output_tokens``, which caps the third window's. The first two windows
    asked pay the full input price, and the third asked reads the shared part from
    the cache. With the verifier on, each window's review adds the answer to its own
    text, and the third and fourth reviews read the shared part from the cache.
    """

    prices = ModelPrices(
        cache_read_usd_per_mtok=Decimal(1),
        input_usd_per_mtok=Decimal(10),
        output_usd_per_mtok=Decimal(20),
    )
    config = Config(
        advanced={
            "models": {"anthropic:claude-opus-5-5": prices},
            "projection": {"concurrent_requests": 2, "max_output_tokens": 3_000},
        },
        pdf=pdf_path(_SCAN),
        verify=verify,
    )
    windows = [
        WindowRequestSize(
            answered=answered,
            own_chars=own_chars,
            printed_chars=printed_chars,
            shared_chars=4_000,
        )
        for answered, own_chars, printed_chars in (
            (False, 2_000, 500),
            (True, 400, 1_000),
            (False, 800, 2_500),
            (False, 1_200, 100),
        )
    ]

    estimate = estimate_projection(config=config, windows=windows)

    assert estimate.expected_usd == expected
    assert (estimate.requests_max, estimate.verifier) == (requests, verify)
    assert not estimate.reused


def test_the_survey_estimate_prices_its_verifier_only_when_it_runs(
    pdf_path: Callable[[str], Path],
) -> None:
    """The survey's estimate adds the verifier's requests only when it is on.

    At one dollar per million tokens, each figure counts tokens. The expected cost is
    one survey request with a typical answer, and the verifier adds one request that
    reads a typical answer and gives a typical verdict. Both read the PDF, and the
    verifier's prompt is the longer one. The request count is the survey's first
    request and its check retries, and the verifier adds as many again.
    """

    models = {
        "anthropic:claude-opus-5-5": {
            "input_usd_per_mtok": "1",
            "output_usd_per_mtok": "1",
        }
    }
    off = pydelity.estimate(
        pdf_path(_SCAN), advanced={"models": models}, output_dir="out"
    )
    on = pydelity.estimate(
        pdf_path(_SCAN),
        advanced={"models": models, "survey": {"verify": True}},
        output_dir="out",
    )

    (without,) = off.steps
    (with_verifier,) = on.steps
    assert (without.verifier, without.planned_requests) == (False, 3)
    assert (with_verifier.verifier, with_verifier.planned_requests) == (True, 6)
    assert (without.requests_max, with_verifier.requests_max) == (None, None)
    assert without.expected_usd is not None
    assert with_verifier.expected_usd is not None
    per_token = Decimal(1) / 1_000_000
    pdf = 2 * PROFILES["anthropic"].pdf_tokens_per_page
    survey_prompt = without.expected_usd / per_token - pdf - TYPICAL_OUTPUT_TOKENS
    verifier_prompt = (
        (with_verifier.expected_usd - without.expected_usd) / per_token
        - pdf
        - TYPICAL_OUTPUT_TOKENS
        - TYPICAL_SURVEY_VERDICT_OUTPUT_TOKENS
    )
    assert verifier_prompt > survey_prompt > 0
    assert on.expected_usd == with_verifier.expected_usd


def test_the_survey_verifier_s_highest_cost_counts_the_pdf_and_stops_it_unsent(
    mock_providers: Callable[..., MockProviders],
    monkeypatch: pytest.MonkeyPatch,
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """The verifier's request is checked against ``max_cost`` with the PDF counted.

    With each PDF page priced far above the prompts, the run's expected cost passes
    the check before spending. The survey's answer then costs more than expected, so
    the check before the verifier's request stops the run with the request unsent.
    Without the PDF's tokens, the request would fit under ``max_cost``. The survey's
    output-token limit is set to 32,000, so its highest output cost stays below the
    margin and only the PDF's tokens decide the check.
    """

    monkeypatch.setitem(
        PROFILES,
        "anthropic",
        dataclasses.replace(PROFILES["anthropic"], pdf_image_tokens_per_page=500_000),
    )
    settings: dict[str, object] = {
        "advanced": {
            "models": {
                "anthropic:claude-opus-5-5": {
                    "input_usd_per_mtok": "1",
                    "output_usd_per_mtok": "1",
                }
            },
            "survey": {"max_output_tokens": 32_000, "verify": True},
        },
        "output_dir": "out",
    }
    estimate = pydelity.estimate(pdf_path(_SCAN), config=settings)
    assert estimate.expected_usd is not None
    max_cost = estimate.expected_usd + Decimal("0.05")
    mock = mock_providers(answers=[survey_answer()], input_tokens=2_000_000)

    with (
        pytest.raises(BudgetExceededError),
        pytest.warns(PydelityWarning, match="could go over max_cost"),
    ):
        pydelity.run(pdf_path(_SCAN), config=settings, max_cost=max_cost)

    assert [(r.route, r.agent) for r in mock.requests] == [
        ("upload", None),
        ("model", "surveyor"),
    ]
    record = pydelity.load("out").record
    assert record is not None
    assert record.status == "stopped"
    (warning,) = record.warnings
    assert (warning.step, warning.details["check"]) == ("survey", "request")
    projected = Decimal(str(warning.details["projected_usd"]))
    pdf_usd = Decimal(2 * PROFILES["anthropic"].pdf_tokens_per_page) / 1_000_000
    assert projected - pdf_usd <= max_cost < projected
