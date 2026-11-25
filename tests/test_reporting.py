import json

import pandas as pd
import pytest

from reporting import build_performance_report


def test_performance_report_preserves_results_and_exports_to_json():
    weights = pd.Series({"SPY": 0.75, "GLD": 0.25})
    returns = pd.Series(
        [0.10, -0.10],
        index=pd.to_datetime(["2026-01-05", "2026-01-06"]),
    )

    report = build_performance_report(
        weights=weights,
        portfolio_returns=returns,
        cumulative_return=-0.01,
        annualized_return=-0.72,
        annualized_volatility=2.24,
        maximum_drawdown=-0.10,
    )

    assert report["portfolio"] == [
        {"ticker": "SPY", "weight": 0.75},
        {"ticker": "GLD", "weight": 0.25},
    ]

    assert report["history"]["return_observations"] == 2
    assert report["history"]["first_return_date"] == "2026-01-05T00:00:00"
    assert report["history"]["last_return_date"] == "2026-01-06T00:00:00"

    assert report["performance"] == {
        "cumulative_return": -0.01,
        "annualized_return": -0.72,
        "annualized_volatility": 2.24,
        "maximum_drawdown": -0.10,
    }

    assert report["units"] == "decimal_returns_and_weights"
    assert report["assumptions"]["transaction_costs_included"] is False

    exported = json.dumps(report, allow_nan=False)
    assert json.loads(exported) == report


@pytest.mark.parametrize("invalid_value", [float("nan"), float("inf")])
def test_performance_report_rejects_non_finite_metrics(invalid_value):
    returns = pd.Series(
        [0.01, -0.02],
        index=pd.to_datetime(["2026-01-05", "2026-01-06"]),
    )

    with pytest.raises(ValueError, match="finite"):
        build_performance_report(
            weights=pd.Series({"SPY": 1.0}),
            portfolio_returns=returns,
            cumulative_return=invalid_value,
            annualized_return=0.05,
            annualized_volatility=0.15,
            maximum_drawdown=-0.02,
        )