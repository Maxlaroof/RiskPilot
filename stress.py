import numpy as np
import pandas as pd


def calculate_stress_impact(weights, shocks):
    """Calculate portfolio contributions under hypothetical asset shocks."""

    if not isinstance(weights, pd.Series) or not isinstance(shocks, pd.Series):
        raise ValueError("Weights and shocks must be pandas Series.")

    if weights.empty:
        raise ValueError("The portfolio must contain at least one asset.")

    if not weights.index.is_unique or not shocks.index.is_unique:
        raise ValueError("Asset tickers must be unique.")

    if weights.index.hasnans or shocks.index.hasnans:
        raise ValueError("Asset tickers must not be missing.")

    if set(weights.index) != set(shocks.index):
        raise ValueError("Provide exactly one shock for each portfolio asset.")

    weights = pd.to_numeric(weights, errors="raise").astype(float)
    shocks = pd.to_numeric(shocks, errors="raise").astype(float)

    # Align shocks with asset names, regardless of their original order.
    shocks = shocks.reindex(weights.index)

    if not np.isfinite(weights.to_numpy()).all():
        raise ValueError("Weights must contain only finite values.")

    if not np.isfinite(shocks.to_numpy()).all():
        raise ValueError("Shocks must contain only finite values.")

    if (weights < 0).any():
        raise ValueError("Weights must be non-negative.")

    if not np.isclose(weights.sum(), 1.0, rtol=0, atol=1e-6):
        raise ValueError("Weights must sum to 1.")

    if (shocks < -1).any():
        raise ValueError("Asset price shocks cannot be below -100%.")

    return pd.DataFrame({
        "weight": weights,
        "shock": shocks,
        "contribution": weights * shocks,
    })