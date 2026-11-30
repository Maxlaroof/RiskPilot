import pandas as pd
import pytest

from portfolio import (
    calculate_portfolio_returns,
    calculate_weight_concentration,
)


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


@pytest.mark.parametrize(
    "weights, expected",
    [
        ([1], 1.0),
        ([0.25, 0.25, 0.25, 0.25], 0.25),
        ([0.40, 0.25, 0.20, 0.15], 0.285),
        ([0.60, 0.40, 0.0], 0.52),
    ],
    ids=["single_holding", "equal_weights", "default_portfolio", "zero_weight"],
)
def test_weight_concentration(weights, expected):
    assert calculate_weight_concentration(pd.Series(weights)) == pytest.approx(expected)


@pytest.mark.parametrize(
    "weights",
    [
        [],
        [-0.1, 1.1],
        [float("nan"), 1.0],
        [float("inf"), 0.0],
        [0.3, 0.3],
        [[0.5, 0.5]],
        ["bad", "input"],
        [True, False],
        [0.5 + 1j, 0.5],
    ],
    ids=[
        "empty", "negative", "nan", "infinite", "wrong_total",
        "two_dimensions", "text", "boolean", "complex",
    ],
)
def test_weight_concentration_rejects_invalid_weights(weights):
    with pytest.raises(ValueError):
        calculate_weight_concentration(weights)
