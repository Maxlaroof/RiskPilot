import numpy as np
import pandas as pd


def calculate_portfolio_returns(daily_returns, weights):

    # Align weights with asset columns
    weights = weights.reindex(daily_returns.columns)

    # Validate weights
    if weights.isna().any():
        raise ValueError("Missing weights for some assets")

    if (weights < 0).any():
        raise ValueError("Negative weights are not allowed")

    if not np.isclose(weights.sum(), 1.0):
        raise ValueError("Weights must sum to 100%")

    # Calculate portfolio returns
    portfolio_returns = daily_returns @ weights

    return portfolio_returns


def calculate_weight_concentration(weights):
    """Return HHI for nonnegative decimal weights summing to one."""
    values = np.asarray(weights)
    if values.ndim != 1 or values.size == 0:
        raise ValueError("Weights must be a non-empty one-dimensional sequence")
    if values.dtype.kind not in "iuf":
        raise ValueError("Weights must be real numeric values")

    values = values.astype(float)
    if not np.isfinite(values).all() or (values < 0).any():
        raise ValueError("Weights must be finite and nonnegative")
    if not np.isclose(values.sum(), 1.0, rtol=0.0, atol=1e-8):
        raise ValueError("Weights must sum to 100%")

    return float(values @ values)


def calculate_return_correlations(daily_returns):
    """Return Pearson correlations using common, finite return observations."""
    if not isinstance(daily_returns, pd.DataFrame):
        raise ValueError("Returns must be a DataFrame")
    if daily_returns.empty or len(daily_returns) < 2:
        raise ValueError("At least two observations and one asset are required")
    if not daily_returns.columns.is_unique:
        raise ValueError("Asset labels must be unique")

    values = daily_returns.to_numpy()
    if values.dtype.kind not in "iuf":
        raise ValueError("Returns must be real numeric values")
    if not np.isfinite(values).all():
        raise ValueError("Returns must contain only finite common observations")

    return daily_returns.corr(method="pearson", min_periods=2)
