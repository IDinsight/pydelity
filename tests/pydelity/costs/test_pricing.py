"""Tests for pricing GPT-6.3 Astra requests from their reported usage."""

# Standard Library
from collections.abc import Callable
from decimal import Decimal
from pathlib import Path

# Third Party Library
import pytest

# Package Library
import pydelity

from pydelity.costs.pricing import GENAI_PRICES_SOURCE, price_usage
from tests.fixtures.mock_providers import MockProviders

_ASTRA = "openai:gpt-6.3-astra"

# US dollars per million tokens up to 272,000 input tokens in a request: ordinary
# input, cache reads, cache writes and output.
_SHORT_RATES = (Decimal(8), Decimal("0.40"), Decimal(10), Decimal(40))


@pytest.mark.parametrize(
    ("input_tokens", "expected"),
    [(272_000, Decimal("1.050440")), (272_001, Decimal("2.078676"))],
    ids=["short", "long"],
)
def test_astra_s_input_total_picks_the_rate_for_the_whole_request(
    expected: Decimal, input_tokens: int
) -> None:
    """A request with more than 272,000 input tokens is priced at the long rates.

    Cache reads and writes count in the input total. With 175,000 tokens read and
    80,000 written, 272,000 input tokens cost the short rates and one more token
    doubles input, cache read and cache write rates and raises output by half.
    """

    cost = price_usage(
        cache_read_tokens=175_000,
        cache_write_tokens=80_000,
        input_tokens=input_tokens,
        model=_ASTRA,
        output_tokens=1_111,
        overrides={},
    )

    assert cost is not None
    assert cost.quantize(Decimal("0.000001")) == expected


def test_an_astra_run_prices_its_reported_usage_without_a_warning(
    mock_providers: Callable[..., MockProviders],
    pdf_path: Callable[[str], Path],
    survey_answer: Callable[..., dict],
) -> None:
    """A survey answered by GPT-6.3 Astra is priced at that model's rates.

    Its ledger line names the looked-up price source and costs what the short
    rates give for the tokens it records. The run records no warning, so it has no
    ``unpriced_model`` warning either.
    """

    mock_providers(answers=[survey_answer()])

    result = pydelity.run(
        pdf_path("irs_form_1040a_1965_scan.pdf"), model=_ASTRA, output_dir="out"
    )

    (entry,) = result.ledger
    ordinary = entry.input_tokens - entry.cache_read_tokens - entry.cache_write_tokens
    counts = (
        ordinary,
        entry.cache_read_tokens,
        entry.cache_write_tokens,
        entry.output_tokens,
    )
    expected = sum(
        (count * rate for count, rate in zip(counts, _SHORT_RATES, strict=True)),
        Decimal(0),
    ) / Decimal(1_000_000)
    assert entry.input_tokens <= 272_000
    assert (entry.model, entry.price_source) == ("gpt-6.3-astra", GENAI_PRICES_SOURCE)
    assert entry.cost_usd == expected.quantize(Decimal("0.000001"))
    assert result.record is not None
    assert result.record.warnings == []
