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