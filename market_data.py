import pandas as pd
import yfinance as yf

def load_prices(tickers, period):
    data = yf.download(
        tickers=list(tickers),
        period=period,
        interval="1d",
        auto_adjust=True,
        group_by="column",
        progress=False,
        timeout=20,
    )

    if data is None or data.empty:
        raise ValueError(
            "No prices received. Check your connection and tickers."
        )

    if "Close" not in data.columns:
        raise ValueError("Closing prices are missing from the response.")

    prices = data["Close"]

    # Keep a table even when the portfolio contains only one asset
    if isinstance(prices, pd.Series):
        prices = prices.to_frame(name=tickers[0])

    # Restore the requested asset order and detect missing assets
    prices = prices.reindex(columns=list(tickers))
    missing = prices.columns[prices.isna().all()].tolist()

    if missing:
        raise ValueError(
            f"No prices available for: {', '.join(missing)}. "
            "Check the symbols or try again later."
        )

    # Treat invalid prices as missing values
    prices = prices.where(
        (prices > 0) & (prices < float("inf"))
    )

    if (prices.count() < 3).any():
        raise ValueError("Insufficient valid prices for some assets.")

    return prices.sort_index()


def search_assets(query):
    """Return stock/ETF matches; search results do not prove price availability."""
    if not isinstance(query, str) or not 2 <= len(query.strip()) <= 80:
        raise ValueError("Enter between 2 and 80 characters to search.")
    result = yf.Search(
        query.strip(), max_results=10, news_count=0, lists_count=0,
        include_cb=False, recommended=0, timeout=10, raise_errors=True,
    )
    matches = []
    seen = set()
    for quote in result.quotes:
        if not isinstance(quote, dict) or quote.get("quoteType") not in {"EQUITY", "ETF"}:
            continue
        symbol = quote.get("symbol")
        if not isinstance(symbol, str) or not symbol.strip():
            continue
        symbol = symbol.strip().upper()
        if symbol in seen:
            continue
        seen.add(symbol)
        name = quote.get("longname") or quote.get("shortname") or symbol
        exchange = quote.get("exchDisp") or quote.get("exchange") or ""
        matches.append({
            "ticker": symbol,
            "name": name if isinstance(name, str) else symbol,
            "type": "ETF" if quote["quoteType"] == "ETF" else "Stock",
            "exchange": exchange if isinstance(exchange, str) else "",
        })
    return matches
