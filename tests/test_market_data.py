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


def test_search_assets_filters_types_deduplicates_and_preserves_identity(monkeypatch):
    from types import SimpleNamespace
    from market_data import search_assets
    calls = []
    def fake_search(query, **kwargs):
        calls.append(query)
        assert kwargs["news_count"] == 0
        assert kwargs["timeout"] == 10
        return SimpleNamespace(quotes=[
            {"symbol": " aapl ", "quoteType": "EQUITY", "longname": "Apple Inc.", "exchDisp": "NASDAQ"},
            {"symbol": "AAPL", "quoteType": "EQUITY", "shortname": "Duplicate"},
            {"symbol": "MC.PA", "quoteType": "EQUITY", "shortname": "LVMH"},
            {"symbol": "SPY", "quoteType": "ETF", "shortname": "SPDR S&P 500"},
            {"symbol": "ES=F", "quoteType": "FUTURE"},
            {"symbol": "EURUSD=X", "quoteType": "CURRENCY"},
            {"symbol": "^GSPC", "quoteType": "INDEX"},
            {"symbol": None, "quoteType": "EQUITY"},
            {"symbol": " ", "quoteType": "ETF"},
            None,
        ])
    monkeypatch.setattr("market_data.yf.Search", fake_search)
    results = search_assets("  Apple  ")
    assert calls == ["Apple"]
    assert [item["ticker"] for item in results] == ["AAPL", "MC.PA", "SPY"]
    assert results[0] == {"ticker": "AAPL", "name": "Apple Inc.", "type": "Stock", "exchange": "NASDAQ"}
    assert results[2]["type"] == "ETF"


@pytest.mark.parametrize("query", [None, "", "  ", "A", "x" * 81])
def test_search_rejects_invalid_query_before_network(monkeypatch, query):
    from market_data import search_assets
    def unexpected_search(*args, **kwargs):
        pytest.fail("Invalid query must not contact the provider.")
    monkeypatch.setattr("market_data.yf.Search", unexpected_search)
    with pytest.raises(ValueError):
        search_assets(query)


def test_search_provider_failure_is_not_an_empty_result(monkeypatch):
    from market_data import search_assets
    def fail(*args, **kwargs):
        raise TimeoutError("provider timeout")
    monkeypatch.setattr("market_data.yf.Search", fail)
    with pytest.raises(TimeoutError):
        search_assets("Apple")
