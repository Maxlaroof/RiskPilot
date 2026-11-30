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
