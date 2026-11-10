from pathlib import Path

import pandas as pd
import streamlit as st
from streamlit.testing.v1 import AppTest


def test_app_displays_portfolio_analysis(monkeypatch):
    dates = pd.date_range("2025-01-06", periods=4)

    # Identical price paths make the expected portfolio result simple
    prices = pd.DataFrame(
        {
            "SPY": [100.0, 110.0, 99.0, 105.0],
            "QQQ": [100.0, 110.0, 99.0, 105.0],
            "IEF": [100.0, 110.0, 99.0, 105.0],
            "GLD": [100.0, 110.0, 99.0, 105.0],
        },
        index=dates,
    )

    def fake_load_prices(tickers, period):
        return prices.loc[:, list(tickers)].copy()

    monkeypatch.setattr("market_data.load_prices", fake_load_prices)

    app_path = Path(__file__).resolve().parents[1] / "app.py"

    # Ensure the test uses its own prices
    st.cache_data.clear()

    try:
        app = AppTest.from_file(
            str(app_path),
            default_timeout=20,
        ).run()

        # Detect Python exceptions and displayed error messages
        assert len(app.exception) == 0
        assert len(app.error) == 0

        metrics = {
            metric.label: metric.value
            for metric in app.metric
        }

        expected_labels = {
            "Historical VaR",
            "Parametric VaR",
            "Historical ES",
            "Monte Carlo VaR",
            "Cumulative Return",
            "Annualized Return",
            "Annualized Volatility",
            "Maximum Drawdown",
        }

        assert expected_labels.issubset(metrics)
        assert metrics["Cumulative Return"] == "5.00%"
        assert metrics["Maximum Drawdown"] == "-10.00%"

    finally:
        st.cache_data.clear()