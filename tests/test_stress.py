import pandas as pd
import pytest

from stress import calculate_stress_impact


def test_stress_impact_matches_manual_calculation():
    weights = pd.Series(
        [0.40, 0.25, 0.20, 0.15],
        index=["SPY", "QQQ", "IEF", "GLD"],
    )
    shocks = pd.Series(
        [-0.10, -0.20, 0.02, 0.05],
        index=["SPY", "QQQ", "IEF", "GLD"],
    )

    result = calculate_stress_impact(weights, shocks)

    assert result["contribution"].tolist() == pytest.approx(
        [-0.04, -0.05, 0.004, 0.0075]
    )
    assert result["contribution"].sum() == pytest.approx(-0.0785)


def test_stress_impact_aligns_shocks_by_ticker():
    weights = pd.Series(
        [0.75, 0.25],
        index=["SPY", "GLD"],
    )

    # Deliberately reverse the asset order.
    shocks = pd.Series(
        [0.08, -0.20],
        index=["GLD", "SPY"],
    )

    result = calculate_stress_impact(weights, shocks)

    assert result.index.tolist() == ["SPY", "GLD"]
    assert result.loc["SPY", "contribution"] == pytest.approx(-0.15)
    assert result.loc["GLD", "contribution"] == pytest.approx(0.02)
    assert result["contribution"].sum() == pytest.approx(-0.13)


def test_stress_impact_rejects_missing_asset():
    weights = pd.Series(
        [0.75, 0.25],
        index=["SPY", "GLD"],
    )
    shocks = pd.Series(
        [-0.20],
        index=["SPY"],
    )

    with pytest.raises(ValueError, match="exactly one shock"):
        calculate_stress_impact(weights, shocks)