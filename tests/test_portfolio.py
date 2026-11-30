import pandas as pd
import pytest

from portfolio import (
    calculate_portfolio_returns,
    calculate_weight_concentration,
    calculate_return_correlations,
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


def test_return_correlations_known_relationships():
    returns = pd.DataFrame({
        "SPY": [-0.02, -0.01, 0.01, 0.02],
        "QQQ": [-0.04, -0.02, 0.02, 0.04],
        "HEDGE": [0.02, 0.01, -0.01, -0.02],
        "OTHER": [0.01, -0.01, -0.01, 0.01],
    })
    expected = pd.DataFrame(
        [
            [1.0, 1.0, -1.0, 0.0],
            [1.0, 1.0, -1.0, 0.0],
            [-1.0, -1.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ],
        index=returns.columns,
        columns=returns.columns,
    )
    result = calculate_return_correlations(returns)
    pd.testing.assert_frame_equal(result, expected, atol=1e-12, rtol=0.0)


def test_return_correlations_constant_series_are_undefined():
    returns = pd.DataFrame({
        "VARIABLE": [-0.01, 0.0, 0.01],
        "CONSTANT": [0.005, 0.005, 0.005],
    })
    result = calculate_return_correlations(returns)
    assert result.loc["CONSTANT"].isna().all()
    assert result["CONSTANT"].isna().all()
    assert result.loc["VARIABLE", "VARIABLE"] == pytest.approx(1.0)


def test_return_correlations_accept_two_observations():
    returns = pd.DataFrame({"A": [-0.01, 0.02], "B": [0.02, -0.01]})
    assert calculate_return_correlations(returns).loc["A", "B"] == pytest.approx(-1.0)


def test_return_correlations_single_asset():
    returns = pd.DataFrame({"SPY": [-0.01, 0.0, 0.01]})
    expected = pd.DataFrame([[1.0]], index=["SPY"], columns=["SPY"])
    pd.testing.assert_frame_equal(calculate_return_correlations(returns), expected)


@pytest.mark.parametrize(
    "returns",
    [
        [[0.01], [0.02]],
        pd.DataFrame(),
        pd.DataFrame({"A": [0.01]}),
        pd.DataFrame([[0.01, 0.02], [0.02, 0.01]], columns=["A", "A"]),
        pd.DataFrame({"A": [float("nan"), 0.01]}),
        pd.DataFrame({"A": [float("inf"), 0.01]}),
        pd.DataFrame({"A": ["0.01", "0.02"]}),
        pd.DataFrame({"A": [True, False]}),
        pd.DataFrame({"A": [0.01 + 1j, 0.02]}),
    ],
    ids=[
        "not_dataframe", "empty", "one_observation", "duplicate_assets",
        "missing", "infinite", "text", "boolean", "complex",
    ],
)
def test_return_correlations_reject_invalid_inputs(returns):
    with pytest.raises(ValueError):
        calculate_return_correlations(returns)
