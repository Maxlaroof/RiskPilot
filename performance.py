def calculate_cumulative_returns(returns):
    """Calculate compounded returns over time."""
    return (1 + returns).cumprod() - 1


def calculate_annualized_return(returns, periods_per_year=252):
    """Calculate the equivalent annual compounded return."""
    total_growth = (1 + returns).prod()
    number_of_returns = len(returns)

    return total_growth ** (periods_per_year / number_of_returns) - 1


def calculate_annualized_volatility(returns, periods_per_year=252):
    """Annualize the sample standard deviation of returns."""
    return returns.std() * periods_per_year ** 0.5

def calculate_drawdowns(returns):
    """Calculate drawdowns, including the initial portfolio value."""
    wealth = 1 + calculate_cumulative_returns(returns)

    running_peak = wealth.cummax().clip(lower=1.0)

    return wealth / running_peak - 1