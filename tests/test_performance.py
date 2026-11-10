import pandas as pd
import pytest
from performance import (
    calculate_cumulative_returns,
    calculate_annualized_return,
    calculate_annualized_volatility,
    calculate_drawdowns,
)

from performance import (
    calculate_cumulative_returns,
    calculate_annualized_return,
    calculate_annualized_volatility,
)


def test_cumulative_returns():
    returns = pd.Series([0.10, -0.10])

    result = calculate_cumulative_returns(returns)

    assert result.iloc[0] == pytest.approx(0.10)
    assert result.iloc[1] == pytest.approx(-0.01)


def test_annualized_return():
    returns = pd.Series([0.10, -0.10])

    result = calculate_annualized_return(
        returns,
        periods_per_year=4,
    )

    assert result == pytest.approx(-0.0199)


def test_annualized_volatility():
    returns = pd.Series([0.10, -0.10])

    result = calculate_annualized_volatility(
        returns,
        periods_per_year=4,
    )

    assert result == pytest.approx(0.2828427125)

def test_drawdowns_track_peaks_and_recovery():
    # Portfolio value evolves from 100 to 120, then 90, then 126
    returns = pd.Series([0.20, -0.25, 0.40])

    result = calculate_drawdowns(returns)

    assert result.tolist() == pytest.approx([0.0, -0.25, 0.0])
    assert result.min() == pytest.approx(-0.25)


def test_drawdowns_include_initial_loss():
    # Portfolio value evolves from 100 to 90, then 99
    returns = pd.Series([-0.10, 0.10])

    result = calculate_drawdowns(returns)

    assert result.tolist() == pytest.approx([-0.10, -0.01])