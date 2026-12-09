import json
import logging
from pathlib import Path

import pandas as pd
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from reporting import build_factual_summary


def test_app_displays_portfolio_analysis(monkeypatch):
    monkeypatch.delenv("RISKPILOT_LOCAL_LLM", raising=False)
    monkeypatch.delenv("RISKPILOT_LLM_ENABLED", raising=False)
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
        assert not any(item.value == "**Python reference observations**" for item in app.markdown)
        assert not any(item.key == "generate_ai_draft" for item in app.button)

        correlation_matrix = next(
            element.value for element in app.dataframe
            if list(element.value.index) == ["SPY", "QQQ", "IEF", "GLD"]
            and list(element.value.columns) == ["SPY", "QQQ", "IEF", "GLD"]
        )
        expected_correlations = pd.DataFrame(
            1.0, index=prices.columns, columns=prices.columns,
        )
        pd.testing.assert_frame_equal(correlation_matrix, expected_correlations)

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
            "Weight concentration (HHI)",
            "Effective number of holdings",
        }

        report = json.loads(app.json[0].value)
        expected_draft = build_factual_summary(report)
        analysis_metrics = {
            **report["performance"],
            **report["risk"]["metrics"],
            "confidence_level": report["risk"]["confidence_level"],
        }
        valid_analysis = {
            "metrics": analysis_metrics,
            "commentary": "Commentaire de test",
        }

        monkeypatch.setenv("RISKPILOT_LOCAL_LLM", "1")
        monkeypatch.setattr(
            "llm_client.generate_local_analysis",
            lambda report: valid_analysis,
        )
        app.run()
        reference = (
            "Le rendement cumulé est positif sur la période observée. "
            "Un recul depuis un sommet a été observé sur cette période."
        )
        assert any(item.value == reference for item in app.text)
        assert not any(item.value == "Commentaire de test" for item in app.text)
        app.button(key="generate_ai_draft").click().run()

        assert len(app.exception) == 0
        assert len(app.error) == 0
        assert any(item.value == expected_draft for item in app.text)
        assert any(item.value == "Commentaire de test" for item in app.text)

        invalid_analysis = {
            "metrics": {**analysis_metrics, "historical_var": 999.99},
            "commentary": "Commentaire à bloquer",
        }
        monkeypatch.setattr(
            "llm_client.generate_local_analysis",
            lambda report: invalid_analysis,
        )
        app.run()
        app.button(key="generate_ai_draft").click().run()

        assert len(app.exception) == 0
        assert len(app.error) == 1
        assert app.error[0].value == "Inconsistent metric: historical_var"
        assert all(item.value != "Commentaire à bloquer" for item in app.text)
        assert any(item.value == reference for item in app.text)
        assert any(item.value == expected_draft for item in app.text)

        assert expected_labels.issubset(metrics)
        assert metrics["Cumulative Return"] == "5.00%"
        assert metrics["Maximum Drawdown"] == "-10.00%"
        assert metrics["Weight concentration (HHI)"] == "0.285"
        assert metrics["Effective number of holdings"] == "3.51"

        report = json.loads(app.json[0].value)
        assert report["report_type"] == "portfolio_performance"
        assert report["history"]["return_observations"] == 3
        assert abs(report["performance"]["cumulative_return"] - 0.05) < 1e-10
        assert len(app.get("download_button")) == 2

        prices["GLD"] = 100.0
        st.cache_data.clear()
        app.run()
        assert len(app.exception) == 0
        assert len(app.error) == 0
        constant_matrix = next(
            element.value for element in app.dataframe
            if list(element.value.index) == ["SPY", "QQQ", "IEF", "GLD"]
            and list(element.value.columns) == ["SPY", "QQQ", "IEF", "GLD"]
        )
        assert constant_matrix.loc["GLD"].isna().all()
        assert constant_matrix["GLD"].isna().all()

    finally:
        st.cache_data.clear()


@pytest.mark.parametrize(
    "failure_stage, error_type, event, level",
    [
        ("market", TimeoutError, "market_data_load_failed", logging.ERROR),
        ("ai", RuntimeError, "local_ai_generation_failed", logging.ERROR),
        ("ai", ValueError, "local_ai_draft_rejected", logging.WARNING),
    ],
    ids=["market_timeout", "ollama_failure", "draft_rejected"],
)
def test_app_logs_failures_without_payloads(
    monkeypatch, caplog, failure_stage, error_type, event, level,
):
    private_marker = "PRIVATE_PORTFOLIO_PROMPT_RESPONSE"
    dates = pd.date_range("2025-01-06", periods=4)
    prices = pd.DataFrame(
        {ticker: [100.0, 110.0, 99.0, 105.0] for ticker in ("SPY", "QQQ", "IEF", "GLD")},
        index=dates,
    )

    def fail(*args, **kwargs):
        raise error_type(private_marker)

    def fake_prices(tickers, period):
        return prices.loc[:, list(tickers)].copy()

    monkeypatch.setattr("market_data.load_prices", fail if failure_stage == "market" else fake_prices)
    monkeypatch.setenv("RISKPILOT_LOCAL_LLM", "1")
    monkeypatch.setattr("llm_client.generate_local_analysis", fail)
    st.cache_data.clear()
    try:
        with caplog.at_level(logging.WARNING, logger="riskpilot.app"):
            app_path = Path(__file__).resolve().parents[1] / "app.py"
            app = AppTest.from_file(str(app_path), default_timeout=20).run()
            if failure_stage == "ai":
                app.button(key="generate_ai_draft").click().run()

        assert len(app.exception) == 0
        assert len(app.error) == 1
        records = [record for record in caplog.records if record.name == "riskpilot.app"]
        assert len(records) == 1
        record = records[0]
        assert record.levelno == level
        assert record.getMessage() == f"{event} error_type={error_type.__name__}"
        assert private_marker not in record.getMessage()
        assert record.exc_info is None
    finally:
        st.cache_data.clear()


@pytest.mark.parametrize("path,expected_return,expected_drawdown", [
    ([100.0, 90.0, 81.0, 75.0], "négatif", True),
    ([100.0, 50.0, 100.0, 100.0], "nul", True),
    ([100.0, 100.0, 100.0, 100.0], "nul", False),
])
def test_ai_review_reference_survives_generation_failure(
    monkeypatch, path, expected_return, expected_drawdown,
):
    prices = pd.DataFrame(
        {ticker: path for ticker in ("SPY", "QQQ", "IEF", "GLD")},
        index=pd.date_range("2025-01-06", periods=4),
    )
    monkeypatch.setattr("market_data.load_prices", lambda tickers, period: prices[list(tickers)])
    monkeypatch.setenv("RISKPILOT_LOCAL_LLM", "1")
    calls = []

    def fail(report):
        calls.append(report)
        raise RuntimeError("Ollama unavailable for test")

    monkeypatch.setattr("llm_client.generate_local_analysis", fail)
    st.cache_data.clear()
    try:
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        app = AppTest.from_file(str(app_path), default_timeout=20).run()
        assert not app.exception
        assert not app.error
        assert not calls
        reference = next(
            item.value for item in app.text
            if item.value.startswith("Le rendement cumulé est " + expected_return)
        )
        if expected_drawdown:
            assert "Un recul depuis un sommet a été observé" in reference
        else:
            assert "Aucun recul depuis un sommet" in reference
            assert "ne signifie pas une absence de risque" in reference
        app.button(key="generate_ai_draft").click().run()
        assert not app.exception
        assert len(app.error) == 1
        assert len(calls) == 1
        assert any(item.value == reference for item in app.text)
        assert len(app.get("download_button")) == 2
    finally:
        st.cache_data.clear()


@pytest.mark.parametrize("enabled,visible", [("1", True), ("0", False)])
def test_server_feature_flag_overrides_legacy_flag(monkeypatch, enabled, visible):
    prices = pd.DataFrame(
        {ticker: [100.0, 110.0, 99.0, 105.0] for ticker in ("SPY", "QQQ", "IEF", "GLD")},
        index=pd.date_range("2025-01-06", periods=4),
    )
    monkeypatch.setattr("market_data.load_prices", lambda tickers, period: prices[list(tickers)])
    monkeypatch.setenv("RISKPILOT_LOCAL_LLM", "1")
    monkeypatch.setenv("RISKPILOT_LLM_ENABLED", enabled)
    st.cache_data.clear()
    try:
        app = AppTest.from_file(
            str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=20,
        ).run()
        assert not app.exception
        assert not app.error
        assert any(item.key == "generate_ai_draft" for item in app.button) is visible
        assert len(app.get("download_button")) == 2
    finally:
        st.cache_data.clear()



def _asset_search_app(monkeypatch, search):
    prices = pd.DataFrame(
        {ticker: [100.0, 110.0, 99.0, 105.0] for ticker in ("SPY", "QQQ", "IEF", "GLD")},
        index=pd.date_range("2025-01-06", periods=4),
    )
    monkeypatch.delenv("RISKPILOT_LLM_ENABLED", raising=False)
    monkeypatch.delenv("RISKPILOT_LOCAL_LLM", raising=False)
    monkeypatch.setattr("market_data.load_prices", lambda tickers, period: prices[list(tickers)])
    monkeypatch.setattr("market_data.search_assets", search)
    st.cache_data.clear()
    return AppTest.from_file(
        str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=20,
    ).run()


def test_search_add_remove_preserves_edits_and_never_rebalances(monkeypatch):
    calls = []
    def search(query):
        calls.append(query)
        return [{"ticker": "AAPL", "name": "Apple Inc.", "type": "Stock", "exchange": "NASDAQ"}]
    try:
        app = _asset_search_app(monkeypatch, search)
        assert not calls  # No provider request on initial load.
        app.session_state["portfolio_editor_0"] = {
            "edited_rows": {0: {"Weight (%)": 35.0}, 1: {"Weight (%)": 30.0}},
            "added_rows": [], "deleted_rows": [],
        }
        app.text_input(key="asset_query").set_value("Apple")
        app.button(key="search_assets").click().run()
        assert not app.exception
        assert calls == ["Apple"]
        app.button(key="add_asset").click().run()
        assert not app.exception
        assert not app.error
        holdings = app.session_state["portfolio_data"]
        assert holdings["Ticker"].tolist() == ["SPY", "QQQ", "IEF", "GLD", "AAPL"]
        assert holdings["Weight (%)"].tolist() == [35.0, 30.0, 20.0, 15.0, 0.0]
        # Zero-weight addition is not downloaded or silently assigned an allocation.
        report = json.loads(app.json[0].value)
        assert [item["ticker"] for item in report["portfolio"]] == ["SPY", "QQQ", "IEF", "GLD"]
        app.button(key="add_asset").click().run()
        assert len(app.session_state["portfolio_data"]) == 5
        assert any("already in your portfolio" in item.value for item in app.error)
        app.multiselect(key="remove_holdings_1").set_value([0])
        app.button(key="remove_assets").click().run()
        assert not app.exception
        holdings = app.session_state["portfolio_data"]
        assert holdings["Ticker"].tolist() == ["QQQ", "IEF", "GLD", "AAPL"]
        assert holdings["Weight (%)"].tolist() == [30.0, 20.0, 15.0, 0.0]
        assert any(item.value == "Allocation must total 100%." for item in app.error)
        app.multiselect(key="remove_holdings_2").set_value([0, 1, 2, 3])
        app.button(key="remove_assets").click().run()
        assert not app.exception
        assert app.session_state["portfolio_data"].empty
        # An empty portfolio is recoverable through the search/add controls.
        app.button(key="add_asset").click().run()
        assert not app.exception
        assert app.session_state["portfolio_data"]["Ticker"].tolist() == ["AAPL"]
        assert calls == ["Apple"]
    finally:
        st.cache_data.clear()


@pytest.mark.parametrize("failure", ["empty", "unavailable"])
def test_search_failure_keeps_portfolio_and_clears_old_results(monkeypatch, failure):
    def search(query):
        if query == "Apple":
            return [{"ticker": "AAPL", "name": "Apple", "type": "Stock", "exchange": "NASDAQ"}]
        if failure == "unavailable":
            raise TimeoutError("provider timeout")
        return []
    try:
        app = _asset_search_app(monkeypatch, search)
        original = app.session_state["portfolio_data"].copy()
        app.text_input(key="asset_query").set_value("Apple")
        app.button(key="search_assets").click().run()
        assert any(button.key == "add_asset" for button in app.button)
        app.text_input(key="asset_query").set_value("Unavailable")
        app.button(key="search_assets").click().run()
        assert not app.exception
        assert not app.error
        assert not app.session_state["asset_search_results"]
        assert not any(button.key == "add_asset" for button in app.button)
        pd.testing.assert_frame_equal(app.session_state["portfolio_data"], original)
        assert app.json
        expected = "temporarily unavailable" if failure == "unavailable" else "No matching"
        assert any(expected in item.value for item in app.info)
    finally:
        st.cache_data.clear()



@pytest.mark.parametrize("calendar,tickers,weights,expected_count,expected_horizon", [
    ("crypto", ["BTC-USD", "ETH-USD"], [60., 40.], 5, "one_calendar_day"),
    ("shared", ["SPY", "BTC-USD"], [50., 50.], 3, "one_observation_interval"),
])
def test_crypto_and_mixed_calendars_reach_metrics_and_report(
    monkeypatch, calendar, tickers, weights, expected_count, expected_horizon,
):
    prices = pd.DataFrame({
        "SPY": [100., None, None, 110., 99., 105.],
        "BTC-USD": [100., 110., 121., 115., 126., 133.],
        "ETH-USD": [50., 52., 54., 51., 55., 57.],
    }, index=pd.date_range("2026-01-02", periods=6))
    monkeypatch.setattr("market_data.load_prices", lambda requested, period: prices[list(requested)])
    monkeypatch.delenv("RISKPILOT_LLM_ENABLED", raising=False)
    monkeypatch.delenv("RISKPILOT_LOCAL_LLM", raising=False)
    st.cache_data.clear()
    try:
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=20)
        app.session_state["portfolio_data"] = pd.DataFrame({"Ticker": tickers, "Weight (%)": weights})
        app.session_state["portfolio_editor_version"] = 0
        app.session_state["portfolio_calendar"] = calendar
        app.run()
        assert not app.exception
        assert not app.error
        report = json.loads(app.json[0].value)
        assert report["history"]["return_observations"] == expected_count
        assert report["risk"]["horizon"] == expected_horizon
        periods = 365 if calendar == "crypto" else 252
        assert report["assumptions"]["periods_per_year"] == periods
        common = prices[tickers].dropna()
        expected_returns = common.pct_change(fill_method=None).dropna().mul(pd.Series(dict(zip(tickers, weights))) / 100).sum(axis=1)
        expected_annual = (1 + expected_returns).prod() ** (periods / len(expected_returns)) - 1
        expected_vol = expected_returns.std() * periods ** .5
        assert report["performance"]["annualized_return"] == pytest.approx(expected_annual)
        assert report["performance"]["annualized_volatility"] == pytest.approx(expected_vol)
        assert any(f"more than {periods} return observations" in x.value for x in app.info)
        assert len(app.get("download_button")) == 2
    finally:
        st.cache_data.clear()


def test_search_crypto_is_added_at_zero_weight_without_changing_allocation(monkeypatch):
    def search(query):
        return [{"ticker": "BTC-USD", "name": "Bitcoin USD", "type": "Crypto", "exchange": "CCC"}]
    try:
        app = _asset_search_app(monkeypatch, search)
        app.text_input(key="asset_query").set_value("Bitcoin")
        app.button(key="search_assets").click().run()
        app.button(key="add_asset").click().run()
        assert not app.exception
        assert not app.error
        holdings = app.session_state["portfolio_data"]
        assert holdings.iloc[-1].to_dict() == {"Ticker": "BTC-USD", "Weight (%)": 0.0}
        assert holdings["Weight (%)"].tolist() == [40., 25., 20., 15., 0.]
        assert app.session_state["portfolio_calendar"] == "shared"
    finally:
        st.cache_data.clear()



@pytest.mark.parametrize("entry", ["SPY", " spy ", "SpY"])
def test_duplicate_manual_add_keeps_editor_weights_and_reports(monkeypatch, entry):
    try:
        app = _asset_search_app(monkeypatch, lambda query: [])
        app.session_state["portfolio_editor_0"] = {
            "edited_rows": {0: {"Weight (%)": 35.0}, 1: {"Weight (%)": 30.0}},
            "added_rows": [], "deleted_rows": [],
        }
        app.text_input(key="manual_ticker").set_value(entry)
        app.button(key="add_manual_asset").click().run()
        assert not app.exception
        assert app.session_state["portfolio_editor_version"] == 0
        assert len(app.session_state["portfolio_data"]) == 4
        assert len(app.error) == 1
        assert "already in your portfolio" in app.error[0].value
        report = json.loads(app.json[0].value)
        assert [x["ticker"] for x in report["portfolio"]] == ["SPY", "QQQ", "IEF", "GLD"]
        assert [x["weight"] for x in report["portfolio"]] == [.35, .30, .20, .15]
        # The same session remains usable; a valid addition commits the edited weights.
        app.text_input(key="manual_ticker").set_value(" btc-usd ")
        app.button(key="add_manual_asset").click().run()
        assert not app.exception
        assert not app.error
        holdings = app.session_state["portfolio_data"]
        assert holdings["Ticker"].tolist() == ["SPY", "QQQ", "IEF", "GLD", "BTC-USD"]
        assert holdings["Weight (%)"].tolist() == [35., 30., 20., 15., 0.]
        app.button(key="add_manual_asset").click().run()
        assert not app.exception
        assert len(app.session_state["portfolio_data"]) == 5
        assert app.session_state["portfolio_editor_version"] == 1
        assert len(app.error) == 1
        assert "already in your portfolio" in app.error[0].value
        assert len(app.get("download_button")) == 2
        assert not app.session_state["portfolio_data"]["Ticker"].isna().any()
    finally:
        st.cache_data.clear()


def test_empty_manual_add_does_not_create_blank_row(monkeypatch):
    try:
        app = _asset_search_app(monkeypatch, lambda query: [])
        original = app.session_state["portfolio_data"].copy()
        app.text_input(key="manual_ticker").set_value("   ")
        app.button(key="add_manual_asset").click().run()
        assert not app.exception
        assert len(app.error) == 1
        assert "Enter a ticker" in app.error[0].value
        pd.testing.assert_frame_equal(app.session_state["portfolio_data"], original)
        assert app.session_state["portfolio_editor_version"] == 0
        assert app.json
    finally:
        st.cache_data.clear()
