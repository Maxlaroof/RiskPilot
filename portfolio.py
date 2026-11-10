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