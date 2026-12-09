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



def test_search_includes_crypto_but_not_derivatives(monkeypatch):
    from types import SimpleNamespace
    from market_data import search_assets
    monkeypatch.setattr("market_data.yf.Search", lambda *a, **k: SimpleNamespace(quotes=[
        {"symbol": "BTC-USD", "quoteType": "CRYPTOCURRENCY", "shortname": "Bitcoin USD", "exchange": "CCC"},
        {"symbol": "ETH-USD", "quoteType": "CRYPTOCURRENCY", "shortname": "Ethereum USD"},
        {"symbol": "BTC=F", "quoteType": "FUTURE"},
        {"symbol": "EURUSD=X", "quoteType": "CURRENCY"},
    ]))
    assert [(x["ticker"], x["type"]) for x in search_assets("Bitcoin")] == [
        ("BTC-USD", "Crypto"), ("ETH-USD", "Crypto"),
    ]


def test_mixed_returns_include_friday_to_monday_crypto_move():
    from market_data import prepare_price_returns
    prices = pd.DataFrame({
        "SPY": [100.0, None, None, 110.0, 99.0, 105.0],
        "BTC-USD": [100.0, 110.0, 121.0, 133.1, 146.41, 161.051],
    }, index=pd.date_range("2026-01-02", periods=6))
    returns = prepare_price_returns(prices)
    assert list(returns.index) == list(pd.to_datetime(["2026-01-05", "2026-01-06", "2026-01-07"]))
    assert returns.loc["2026-01-05", "BTC-USD"] == pytest.approx(.331)
    assert returns.loc["2026-01-05", "SPY"] == pytest.approx(.10)
    assert returns["BTC-USD"].tolist() == pytest.approx([.331, .1, .1])
    # The unfilled input remains unchanged.
    assert prices["SPY"].isna().sum() == 2


def test_crypto_calendar_keeps_weekends():
    from market_data import prepare_price_returns
    prices = pd.DataFrame({"BTC-USD": [100., 110., 121., 133.1]}, index=pd.date_range("2026-01-02", periods=4))
    returns = prepare_price_returns(prices, periods_per_year=365)
    assert returns.index.day_of_week.tolist() == [5, 6, 0]
    assert returns["BTC-USD"].tolist() == pytest.approx([.1, .1, .1])


@pytest.mark.parametrize("missing_day", ["2026-01-03", "2026-01-05"])
def test_crypto_daily_calendar_rejects_gaps_without_filling(missing_day):
    from market_data import prepare_price_returns
    prices = pd.DataFrame({"BTC-USD": [100., 110., 121., 133.1, 140.]}, index=pd.date_range("2026-01-02", periods=5))
    prices.loc[missing_day] = float("nan")
    with pytest.raises(ValueError, match="consecutive daily prices"):
        prepare_price_returns(prices, periods_per_year=365)


def test_shared_calendar_uses_matched_endpoints_for_missing_weekday():
    from market_data import prepare_price_returns
    prices = pd.DataFrame({"SPY": [100., None, 121.], "BTC-USD": [100., 110., 121.]}, index=pd.date_range("2026-01-05", periods=3))
    returns = prepare_price_returns(prices)
    assert len(returns) == 1
    assert returns.iloc[0].tolist() == pytest.approx([.21, .21])
