import pandas as pd
import pytest

from risk import (calculate_historical_var, calculate_parametric_var, calculate_historical_es, calculate_monte_carlo_var )


def test_historical_var():
    # Create a portfolio with known daily returns
    returns = pd.Series([-0.04, -0.02, 0.00, 0.01, 0.02])

    # Calculate historical VaR at 80%
    result = calculate_historical_var(returns, confidence=0.80)

    # Check the expected result
    assert result == pytest.approx(0.024)


def test_parametric_var():
    # Create returns with a known mean and volatility
    returns = pd.Series([-0.02, -0.01, 0.00, 0.01, 0.02])

    # Calculate parametric VaR at 95%
    result = calculate_parametric_var(returns, confidence=0.95)

    # Expected result using the normal distribution
    expected = 0.0260074194

    assert result == pytest.approx(expected, abs=0.000001)


def test_invalid_confidence():

    returns = pd.Series([-0.01, 0.01, 0.02])

    for calculate_var in [calculate_historical_var, calculate_parametric_var]:

        with pytest.raises(ValueError):
            calculate_var(returns, confidence=1.20)


def test_historical_es():

    returns = pd.Series([-0.04, -0.02, 0.00, 0.01, 0.02])

    result = calculate_historical_es(returns, confidence=0.80)

    assert result == pytest.approx(0.04)


def test_monte_carlo_reproducibility():
    # Two assets with historical daily returns
    returns = pd.DataFrame({
        "SPY": [0.01, -0.02, 0.015, -0.01, 0.005],
        "GLD": [-0.005, 0.01, 0.002, 0.015, -0.01]
    })

    weights = pd.Series({"SPY": 0.60, "GLD": 0.40})

    # Run the simulation twice with the same seed
    result_1 = calculate_monte_carlo_var(
        returns, weights, seed=42
    )

    result_2 = calculate_monte_carlo_var(
        returns, weights, seed=42
    )

    # Both results must be identical
    assert result_1 == result_2