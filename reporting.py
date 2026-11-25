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