import numpy as np
import pandas as pd

from risk import calculate_historical_var
from scipy.special import xlogy
from scipy.stats import chi2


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

def kupiec_test(
    exception_count,
    observation_count,
    confidence=0.95,
    significance=0.05,
):
    """Test unconditional VaR coverage using Kupiec's likelihood ratio."""

    for value in (exception_count, observation_count):
        if isinstance(value, bool) or not isinstance(value, (int, np.integer)):
            raise ValueError("Counts must be integers.")

    if observation_count <= 0:
        raise ValueError("Observation count must be positive.")

    if not 0 <= exception_count <= observation_count:
        raise ValueError("Exception count must be between 0 and observations.")

    if not 0 < confidence < 1:
        raise ValueError("Confidence must be between 0 and 1.")

    if not 0 < significance < 1:
        raise ValueError("Significance must be between 0 and 1.")

    expected_rate = 1 - confidence
    observed_rate = exception_count / observation_count
    non_exceptions = observation_count - exception_count

    log_likelihood_null = (
        xlogy(exception_count, expected_rate)
        + xlogy(non_exceptions, 1 - expected_rate)
    )

    log_likelihood_fitted = (
        xlogy(exception_count, observed_rate)
        + xlogy(non_exceptions, 1 - observed_rate)
    )

    statistic = max(
        0.0,
        2 * (log_likelihood_fitted - log_likelihood_null),
    )

    p_value = float(chi2.sf(statistic, df=1))

    return {
        "statistic": float(statistic),
        "p_value": p_value,
        "reject_null": p_value < significance,
        "expected_exceptions": observation_count * expected_rate,
    }