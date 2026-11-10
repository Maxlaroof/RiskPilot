import pandas as pd
import pytest

from portfolio import calculate_portfolio_returns


def test_portfolio_returns():

    # Simulated daily returns
    returns = pd.DataFrame({
        "SPY": [0.02, -0.01],
        "GLD": [-0.01, 0.03]
    })

    # Portfolio weights in reverse order
    weights = pd.Series({
        "GLD": 0.40,
        "SPY": 0.60
    })

    # Calculate portfolio returns
    result = calculate_portfolio_returns(returns, weights)

    # Verify expected results
    assert result.iloc[0] == pytest.approx(0.008)
    assert result.iloc[1] == pytest.approx(0.006)