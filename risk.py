import numpy as np
from scipy.stats import norm

def calculate_historical_var(returns, confidence=0.95):

    if not 0 < confidence < 1:
        raise ValueError("Confidence must be between 0 and 1")

    var = -returns.quantile(1 - confidence)

    return var


def calculate_parametric_var(returns, confidence=0.95):

    if not 0 < confidence < 1:
        raise ValueError("Confidence must be between 0 and 1")

    # Calculate mean return
    mu = returns.mean()

    # Calculate standard deviation
    sigma = returns.std()

    # Calculate normal distribution quantile
    z_score = norm.ppf(1 - confidence)

    # Calculate parametric VaR
    var = -(mu + z_score * sigma)
    
    return var


def calculate_historical_es(returns, confidence=0.95):

    if not 0 < confidence < 1:
        raise ValueError("Confidence must be between 0 and 1")

    # Calculate the historical VaR threshold
    threshold = returns.quantile(1 - confidence)

    # Select returns below the threshold
    tail_returns = returns[returns <= threshold]

    # Calculate the average tail loss
    es = -tail_returns.mean()

    return es


def calculate_monte_carlo_var(
    daily_returns,
    weights,
    confidence=0.95,
    num_simulations=10000,
    seed=42
):
    # Validate confidence level
    if not 0 < confidence < 1:
        raise ValueError("Confidence must be between 0 and 1")

    # Validate number of simulations
    if num_simulations <= 0:
        raise ValueError("Number of simulations must be positive")

    # Align weights with asset returns
    weights = weights.reindex(daily_returns.columns)

    # Validate portfolio weights
    if weights.isna().any():
        raise ValueError("Missing weights for some assets")

    if (weights < 0).any() or not np.isclose(weights.sum(), 1.0):
        raise ValueError("Weights must be non-negative and sum to 1")

    # Validate historical returns
    if len(daily_returns) < 2 or daily_returns.isna().any().any():
        raise ValueError("Invalid or insufficient return data")

    # Calculate historical parameters
    mean_returns = daily_returns.mean()
    cov_matrix = daily_returns.cov()

    # Initialize random generator
    rng = np.random.default_rng(seed)

    # Generate simulated market scenarios
    simulated_returns = rng.multivariate_normal(
        mean=mean_returns,
        cov=cov_matrix,
        size=num_simulations
    )

    # Calculate simulated portfolio returns
    portfolio_returns = simulated_returns @ weights.to_numpy()

    # Calculate Monte Carlo VaR
    var = -np.quantile(portfolio_returns, 1 - confidence)

    return float(var)