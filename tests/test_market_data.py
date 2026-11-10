import pandas as pd
import pytest

from market_data import load_prices


def test_load_prices_preserves_requested_order(monkeypatch):
    dates = pd.date_range("2025-01-06", periods=3)

    # Simulate a response with assets in a different order
    downloaded_data = pd.DataFrame(
        {
            ("Close", "GLD"): [250.0, 252.0, 251.0],
            ("Close", "SPY"): [590.0, 592.0, 591.0],
        },
        index=dates,
    )

    def fake_download(**kwargs):
        return downloaded_data

    monkeypatch.setattr("market_data.yf.download", fake_download)

    result = load_prices(("SPY", "GLD"), "1y")

    expected = pd.DataFrame(
        {
            "SPY": [590.0, 592.0, 591.0],
            "GLD": [250.0, 252.0, 251.0],
        },
        index=dates,
    )

    pd.testing.assert_frame_equal(result, expected)


def test_load_prices_rejects_empty_response(monkeypatch):
    def fake_download(**kwargs):
        return pd.DataFrame()

    monkeypatch.setattr("market_data.yf.download", fake_download)

    with pytest.raises(ValueError, match="No prices received"):
        load_prices(("SPY",), "1y")


def test_load_prices_rejects_missing_asset(monkeypatch):
    dates = pd.date_range("2025-01-06", periods=3)

    # Simulate a response containing SPY but no prices for GLD
    downloaded_data = pd.DataFrame(
        {
            ("Close", "SPY"): [590.0, 592.0, 591.0],
        },
        index=dates,
    )

    def fake_download(**kwargs):
        return downloaded_data

    monkeypatch.setattr("market_data.yf.download", fake_download)

    with pytest.raises(ValueError, match="No prices available for: GLD"):
        load_prices(("SPY", "GLD"), "1y")