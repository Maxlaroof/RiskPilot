import pandas as pd
import pytest

from backtesting import backtest_historical_var, kupiec_test
import math


def test_backtesting_uses_only_previous_returns():
    returns = pd.Series(
        [-0.01, -0.03, -0.10, 0.02],
        index=pd.date_range("2026-01-01", periods=4),
    )

    results = backtest_historical_var(
        returns,
        window=2,
        confidence=0.95,
    )

    # Two observations for estimation, then two days to evaluate.
    assert results.index.equals(returns.index[2:])

    # First estimate uses only -1% and -3%.
    assert results["var"].iloc[0] == pytest.approx(0.029)

    # Second estimate uses only -3% and -10%.
    assert results["var"].iloc[1] == pytest.approx(0.0965)

    assert results["loss"].tolist() == pytest.approx([0.10, -0.02])
    assert results["exception"].tolist() == [True, False]

    # Changing the first tested return must not change its own VaR.
    modified_returns = returns.copy()
    modified_returns.iloc[2] = 0.50

    modified_results = backtest_historical_var(
        modified_returns,
        window=2,
        confidence=0.95,
    )

    assert modified_results["var"].iloc[0] == pytest.approx(
        results["var"].iloc[0]
    )

def test_kupiec_when_observed_rate_matches_nominal_rate():
    result = kupiec_test(
        exception_count=5,
        observation_count=100,
        confidence=0.95,
    )

    assert result["statistic"] == pytest.approx(0.0, abs=1e-12)
    assert result["p_value"] == pytest.approx(1.0)
    assert result["reject_null"] is False
    assert result["expected_exceptions"] == pytest.approx(5.0)


@pytest.mark.parametrize("exception_count", [0, 10])
def test_kupiec_handles_zero_or_all_exceptions(exception_count):
    result = kupiec_test(
        exception_count=exception_count,
        observation_count=10,
        confidence=0.50,
    )

    # At a nominal rate of 50%, both extremes are symmetric.
    expected_statistic = 20 * math.log(2)
    expected_p_value = math.erfc(math.sqrt(expected_statistic / 2))

    assert result["statistic"] == pytest.approx(expected_statistic)
    assert result["p_value"] == pytest.approx(expected_p_value)
    assert result["reject_null"] is True


@pytest.mark.parametrize(
    "exception_count, observation_count",
    [
        (-1, 10),
        (11, 10),
        (0, 0),
    ],
)
def test_kupiec_rejects_invalid_counts(exception_count, observation_count):
    with pytest.raises(ValueError):
        kupiec_test(exception_count, observation_count)