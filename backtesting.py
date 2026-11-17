import numpy as np
import pandas as pd

from risk import calculate_historical_var


def backtest_historical_var(returns, window=252, confidence=0.95):
    """Compare each day's loss with VaR estimated from prior returns."""

    if not isinstance(returns, pd.Series):
        raise ValueError("Returns must be a pandas Series.")

    if not isinstance(window, int) or isinstance(window, bool) or window < 2:
        raise ValueError("Window must be an integer of at least 2.")

    if not 0 < confidence < 1:
        raise ValueError("Confidence must be between 0 and 1.")

    if len(returns) <= window:
        raise ValueError("Not enough returns for the selected window.")

    if not returns.index.is_monotonic_increasing or not returns.index.is_unique:
        raise ValueError("Returns must have a unique, increasing index.")

    returns = pd.to_numeric(returns, errors="raise").astype(float)

    if not np.isfinite(returns.to_numpy()).all():
        raise ValueError("Returns must not contain missing or infinite values.")

    var_estimates = []

    for position in range(window, len(returns)):
        history = returns.iloc[position - window:position]
        var = calculate_historical_var(history, confidence=confidence)
        var_estimates.append(var)

    results = pd.DataFrame({
        "return": returns.iloc[window:],
        "var": var_estimates,
    })

    results["loss"] = -results["return"]
    results["exception"] = results["loss"] > results["var"]

    return results