import math


def build_performance_report(
    *,
    weights,
    portfolio_returns,
    cumulative_return,
    annualized_return,
    annualized_volatility,
    maximum_drawdown,
):
    """Structure existing performance results without recalculating them."""
    if portfolio_returns.empty:
        raise ValueError("Portfolio returns must not be empty.")

    metrics = {
        "cumulative_return": float(cumulative_return),
        "annualized_return": float(annualized_return),
        "annualized_volatility": float(annualized_volatility),
        "maximum_drawdown": float(maximum_drawdown),
    }

    if not all(math.isfinite(value) for value in metrics.values()):
        raise ValueError("Performance metrics must contain only finite values.")

    return {
        "schema_version": "1.0",
        "report_type": "portfolio_performance",
        "units": "decimal_returns_and_weights",
        "portfolio": [
            {"ticker": str(ticker), "weight": float(weight)}
            for ticker, weight in weights.items()
        ],
        "history": {
            "first_return_date": portfolio_returns.index.min().isoformat(),
            "last_return_date": portfolio_returns.index.max().isoformat(),
            "return_observations": int(len(portfolio_returns)),
        },
        "performance": metrics,
        "assumptions": {
            "trading_sessions_per_year": 252,
            "rebalancing": "daily_to_selected_weights",
            "transaction_costs_included": False,
        },
        "limitations": [
            "Historical performance is not a forecast.",
            "Results depend on the available market data.",
        ],
    }

def build_risk_report(*, confidence, historical_var, parametric_var,
                      historical_es, monte_carlo_var):
    metrics = {
        "historical_var": float(historical_var),
        "parametric_var": float(parametric_var),
        "historical_es": float(historical_es),
        "monte_carlo_var": float(monte_carlo_var),
    }
    confidence = float(confidence)

    if not 0 < confidence < 1:
        raise ValueError("Confidence must be between 0 and 1.")
    if not all(math.isfinite(value) for value in metrics.values()):
        raise ValueError("Risk metrics must contain only finite values.")

    return {
        "confidence_level": confidence,
        "horizon": "one_trading_day",
        "units": "decimal_losses",
        "metrics": metrics,
    }