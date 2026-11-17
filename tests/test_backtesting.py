import pandas as pd
import pytest

from backtesting import backtest_historical_var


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