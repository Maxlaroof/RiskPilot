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
        ignore_tz=True,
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
    """Return stock/ETF/crypto matches; search results do not prove price availability."""
    if not isinstance(query, str) or not 2 <= len(query.strip()) <= 80:
        raise ValueError("Enter between 2 and 80 characters to search.")
    result = yf.Search(
        query.strip(), max_results=10, news_count=0, lists_count=0,
        include_cb=False, recommended=0, timeout=10, raise_errors=True,
    )
    matches = []
    seen = set()
    for quote in result.quotes:
        if not isinstance(quote, dict) or quote.get("quoteType") not in {"EQUITY", "ETF", "CRYPTOCURRENCY"}:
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
            "type": {"EQUITY": "Stock", "ETF": "ETF", "CRYPTOCURRENCY": "Crypto"}[quote["quoteType"]],
            "exchange": exchange if isinstance(exchange, str) else "",
        })
    return matches



def prepare_price_returns(prices, *, periods_per_year=252):
    """Use common price dates before pct_change; never fill closed markets."""
    if periods_per_year not in (252, 365):
        raise ValueError("Annualization must use 252 observations or 365 calendar days.")
    if not isinstance(prices.index, pd.DatetimeIndex) or prices.index.hasnans or not prices.index.is_unique:
        raise ValueError("Prices must have unique, valid daily dates.")
    common = prices.sort_index().dropna(how="any")
    if periods_per_year == 365 and len(common) > 1:
        gaps = common.index.to_series().diff().dropna()
        if not gaps.eq(pd.Timedelta(days=1)).all():
            raise ValueError(
                "The crypto-only calendar requires consecutive daily prices. "
                "For a mixed portfolio choose the 252-observation calendar; "
                "otherwise check for missing crypto prices."
            )
    return common.pct_change(fill_method=None).dropna(how="any")
