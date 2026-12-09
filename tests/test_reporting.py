import json

import pandas as pd
import pytest

from reporting import build_performance_report

from reporting import validate_draft_numbers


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

from reporting import build_risk_report


def test_risk_report_preserves_results():
    report = build_risk_report(
        confidence=0.95,
        historical_var=0.02,
        parametric_var=0.018,
        historical_es=0.03,
        monte_carlo_var=0.019,
    )
    assert report["confidence_level"] == 0.95
    assert report["horizon"] == "one_trading_day"
    assert report["metrics"] == {
        "historical_var": 0.02,
        "parametric_var": 0.018,
        "historical_es": 0.03,
        "monte_carlo_var": 0.019,
    }
    assert json.loads(json.dumps(report, allow_nan=False)) == report


@pytest.mark.parametrize("confidence,value", [
    (1.0, 0.02),
    (0.95, float("nan")),
    (0.95, float("inf")),
])
def test_risk_report_rejects_invalid_values(confidence, value):
    with pytest.raises(ValueError):
        build_risk_report(
            confidence=confidence,
            historical_var=value,
            parametric_var=0.018,
            historical_es=0.03,
            monte_carlo_var=0.019,
        )

from reporting import build_analysis_prompt


def test_analysis_prompt_preserves_report():
    report = {
        "performance": {"cumulative_return": 0.12},
        "risk": {"confidence_level": 0.95},
    }
    prompt = build_analysis_prompt(report)
    payload = prompt.split("DONNÉES JSON :\n", 1)[1]
    assert json.loads(payload) == report
    assert "La VaR ne constitue pas une perte maximale" in prompt


def test_analysis_prompt_requires_risk():
    with pytest.raises(ValueError):
        build_analysis_prompt({"performance": {}})

from reporting import build_factual_summary


def summary_report():
    return {
        "performance": {
            "cumulative_return": 0.2315,
            "annualized_return": 0.1106,
            "annualized_volatility": 0.1422,
            "maximum_drawdown": -0.129,
        },
        "risk": {
            "confidence_level": 0.95,
            "horizon": "one_trading_day",
            "units": "decimal_losses",
            "metrics": {
                "historical_var": 0.0132,
                "parametric_var": 0.0143,
                "monte_carlo_var": 0.0142,
                "historical_es": 0.0205,
            },
        },
    }


def test_factual_summary_formats_metrics():
    text = build_factual_summary(summary_report())
    for expected in [
        "Rendement cumulé : 23,15%",
        "Drawdown maximal : -12,90%",
        "VaR Monte Carlo : 1,42%",
        "ES historique : 2,05%",
        "confiance : 95,00%",
    ]:
        assert expected in text


def test_factual_summary_rejects_nonfinite_value():
    report = summary_report()
    report["performance"]["cumulative_return"] = float("nan")
    with pytest.raises(ValueError, match="finite"):
        build_factual_summary(report)

def test_draft_numbers_accept_factual_summary():
    report = summary_report()
    validate_draft_numbers(build_factual_summary(report), report)


@pytest.mark.parametrize("old,new", [
    ("-12,90%", "12,90%"),
    ("ES historique : 2,05%", ""),
    ("23,15%", "25,00%"),
])
def test_draft_numbers_reject_inconsistencies(old, new):
    report = summary_report()
    draft = build_factual_summary(report).replace(old, new)
    with pytest.raises(ValueError):
        validate_draft_numbers(draft, report)

from reporting import validate_structured_metrics


def structured_metrics():
    return {
        "cumulative_return": 0.2315,
        "annualized_return": 0.1106,
        "annualized_volatility": 0.1422,
        "maximum_drawdown": -0.129,
        "historical_var": 0.0132,
        "parametric_var": 0.0143,
        "monte_carlo_var": 0.0142,
        "historical_es": 0.0205,
        "confidence_level": 0.95,
    }


def test_structured_metrics_accept_correct_values():
    validate_structured_metrics(structured_metrics(), summary_report())


def test_structured_metrics_reject_swapped_values():
    metrics = structured_metrics()
    metrics["historical_var"], metrics["parametric_var"] = (
        metrics["parametric_var"], metrics["historical_var"]
    )
    with pytest.raises(ValueError, match="historical_var"):
        validate_structured_metrics(metrics, summary_report())


@pytest.mark.parametrize("value", [True, float("nan"), float("inf")])
def test_structured_metrics_reject_invalid_values(value):
    metrics = structured_metrics()
    metrics["historical_var"] = value
    with pytest.raises(ValueError):
        validate_structured_metrics(metrics, summary_report())


@pytest.mark.parametrize("change", ["missing", "extra"])
def test_structured_metrics_reject_wrong_keys(change):
    metrics = structured_metrics()
    if change == "missing":
        del metrics["historical_var"]
    else:
        metrics["invented_metric"] = 0.01
    with pytest.raises(ValueError, match="metric names"):
        validate_structured_metrics(metrics, summary_report())

from reporting import build_performance_observations
from performance import calculate_cumulative_returns, calculate_drawdowns


@pytest.mark.parametrize("daily_returns,direction,drawdown", [
    ([0.10, 0.10], "positive", False),
    ([-0.10, 0.20], "positive", True),
    ([-0.10, -0.10], "negative", True),
    ([0.10, -0.10], "negative", True),
    ([0.0, 0.0], "zero", False),
    ([-0.50, 1.0], "zero", True),
    ([1.0, -0.50], "zero", True),
    ([-1.0, 0.0], "negative", True),
])
def test_observations_follow_compounded_path(daily_returns, direction, drawdown):
    returns = pd.Series(daily_returns)
    report = {"performance": {
        "cumulative_return": float(calculate_cumulative_returns(returns).iloc[-1]),
        "maximum_drawdown": float(calculate_drawdowns(returns).min()),
    }}
    before = json.dumps(report)
    result = build_performance_observations(report)
    assert result["cumulative_return_direction"] == direction
    assert result["drawdown_observed"] is drawdown
    assert isinstance(result["reference_commentary"], str)
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    assert json.dumps(report) == before


@pytest.mark.parametrize("cumulative,drawdown,direction,observed", [
    (1e-12, 0.0, "positive", False),
    (-1e-12, -1e-12, "negative", True),
    (0.0, -1e-12, "zero", True),
])
def test_observations_use_unrounded_metrics(cumulative, drawdown, direction, observed):
    result = build_performance_observations({"performance": {
        "cumulative_return": cumulative, "maximum_drawdown": drawdown,
    }})
    assert result["cumulative_return_direction"] == direction
    assert result["drawdown_observed"] is observed


@pytest.mark.parametrize("report", [
    {}, None, {"performance": {}}, {"performance": None},
    {"performance": {"cumulative_return": 0.1}},
] + [
    {"performance": {"cumulative_return": cumulative, "maximum_drawdown": drawdown}}
    for cumulative, drawdown in [
        (float("nan"), -0.1), (0.1, float("inf")),
        (True, -0.1), (0.1, False), ("0.1", -0.1), (0.1, None),
        (-1.01, -1.0), (0.1, -1.01), (0.1, 0.01), (-0.2, -0.1),
    ]
])
def test_observations_reject_invalid_or_inconsistent_metrics(report):
    with pytest.raises(ValueError):
        build_performance_observations(report)



@pytest.mark.parametrize("periods,horizon,calendar", [
    (365, "one_calendar_day", "calendar_days"),
    (252, "one_observation_interval", "shared_price_dates"),
])
def test_calendar_assumptions_and_risk_horizon_survive_exports(periods, horizon, calendar):
    from reporting import build_risk_report, build_factual_summary, build_analysis_prompt
    report = build_performance_report(
        weights=pd.Series({"BTC-USD": 1.0}),
        portfolio_returns=pd.Series([.1, -.02], index=pd.date_range("2026-01-03", periods=2)),
        cumulative_return=.078, annualized_return=.15,
        annualized_volatility=.3, maximum_drawdown=-.02,
        periods_per_year=periods, shared_price_calendar=True,
    )
    report["risk"] = build_risk_report(
        confidence=.95, historical_var=.02, parametric_var=.03,
        historical_es=.04, monte_carlo_var=.03, horizon=horizon,
    )
    assert report["assumptions"]["periods_per_year"] == periods
    assert report["assumptions"]["calendar_basis"] == calendar
    assert "trading_sessions_per_year" not in report["assumptions"]
    summary = build_factual_summary(report)
    assert ("un jour calendaire" if periods == 365 else "durée variable") in summary
    exported = json.loads(build_analysis_prompt(report).split("DONNÉES JSON :\n", 1)[1])
    assert exported == report
    assert exported["risk"]["horizon"] == horizon


def test_risk_report_rejects_unknown_horizon():
    from reporting import build_risk_report
    with pytest.raises(ValueError, match="horizon"):
        build_risk_report(confidence=.95, historical_var=.02, parametric_var=.03,
                          historical_es=.04, monte_carlo_var=.03, horizon="unknown")
