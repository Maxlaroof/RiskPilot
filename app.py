import json
import logging
import streamlit as st
import pandas as pd
from market_data import load_prices, search_assets, prepare_price_returns
from portfolio import (
    calculate_portfolio_returns,
    calculate_weight_concentration,
    calculate_return_correlations,
)
from risk import (
    calculate_historical_var,
    calculate_parametric_var,
    calculate_historical_es,
    calculate_monte_carlo_var,
)
from performance import (
    calculate_cumulative_returns,
    calculate_annualized_return,
    calculate_annualized_volatility,
    calculate_drawdowns,
)
from backtesting import backtest_historical_var, kupiec_test

from stress import calculate_stress_impact
from reporting import build_performance_report

from reporting import build_performance_report, build_risk_report

from reporting import (
    build_performance_report,
    build_risk_report,
    build_analysis_prompt,
)

from reporting import (
    build_performance_report,
    build_risk_report,
    build_analysis_prompt,
    build_factual_summary,
    build_performance_observations,
    validate_structured_metrics,
)

import os
from llm_client import generate_local_analysis

logger = logging.getLogger("riskpilot.app")



st.set_page_config(
    page_title="RiskPilot",
    page_icon="📊",
    layout="wide"
)

@st.cache_data(ttl=3600, show_spinner=False)
def cached_load_prices(tickers, period):
    return load_prices(tickers, period)

@st.cache_data(ttl=600, show_spinner=False)
def cached_search_assets(query):
    return search_assets(query)

st.caption("PORTFOLIO ANALYTICS")
st.title("RiskPilot")
st.write("Understand your portfolio. Explore performance, measure risk and test scenarios.")

portfolio_tab, overview_tab, risk_tab, reports_tab = st.tabs(
    ["Portfolio", "Overview", "Risk & scenarios", "Reports & AI"],
    default="Overview",
)
with overview_tab:
    st.header("Portfolio overview")
    overview_metrics = st.container()
    overview_context = st.empty()
    performance_panel = st.container()
    drawdown_panel = st.container()
    data_details = st.expander("Explore price and return data")
with risk_tab:
    risk_overview = st.container()
    correlation_panel = st.expander("Asset correlations")
    backtest_panel = st.expander("Historical VaR backtesting")
    stress_panel = st.container()

with portfolio_tab:
    # Portfolio configuration
    st.header("Portfolio Configuration")

    if "portfolio_data" not in st.session_state:
        st.session_state.portfolio_data = pd.DataFrame({
            "Ticker": ["SPY", "QQQ", "IEF", "GLD"],
            "Weight (%)": [40.0, 25.0, 20.0, 15.0],
        })
        st.session_state.portfolio_editor_version = 0

    st.caption(
        "Search stocks, ETFs and cryptocurrencies by name or ticker, or use Add by ticker. "
        "Edit allocations in the table. Use instruments quoted in the same currency: "
        "currency conversion is not included."
    )
    with st.form("asset_search_form"):
        asset_query = st.text_input(
            "Find a stock, ETF or crypto", placeholder="Apple, Bitcoin, BTC-USD, ETH-USD...",
            max_chars=80, key="asset_query",
        )
        search_submitted = st.form_submit_button("Search", key="search_assets")

    if search_submitted:
        st.session_state.asset_search_results = []
        st.session_state.asset_search_message = ""
        try:
            with st.spinner("Searching instruments..."):
                results = cached_search_assets(asset_query.strip())
            st.session_state.asset_search_results = results
            if not results:
                st.session_state.asset_search_message = (
                    "No matching stocks, ETFs or cryptocurrencies found. Try another name or enter "
                    "a Yahoo Finance ticker directly in the table."
                )
        except ValueError:
            st.session_state.asset_search_message = "Enter between 2 and 80 characters to search."
        except Exception as error:
            logger.warning("asset_search_failed error_type=%s", type(error).__name__)
            st.session_state.asset_search_message = (
                "Search is temporarily unavailable. Try again or enter a ticker "
                "directly in the table; your portfolio has been kept."
            )

    if st.session_state.get("asset_search_message"):
        st.info(st.session_state.asset_search_message)

    results = st.session_state.get("asset_search_results", [])
    add_submitted = False
    if results:
        labels = {
            item["ticker"]: (
                f"{item['ticker']} — {item['name']} "
                f"({item['type']}{', ' + item['exchange'] if item['exchange'] else ''})"
            ) for item in results
        }
        with st.form("add_asset_form"):
            selected_ticker = st.selectbox(
                "Search results", options=list(labels), format_func=labels.get,
                key="selected_asset",
            )
            st.caption("New instruments start at 0%. Adjust the table to keep the total at 100%.")
            add_submitted = st.form_submit_button("Add to portfolio", key="add_asset")

    with st.expander("Add by ticker"):
        with st.form("manual_asset_form"):
            manual_ticker = st.text_input(
                "Yahoo Finance ticker", placeholder="BTC-USD, AAPL...",
                max_chars=32, key="manual_ticker",
            )
            manual_submitted = st.form_submit_button("Add ticker", key="add_manual_asset")

    version = st.session_state.portfolio_editor_version
    edited_portfolio = st.data_editor(
        st.session_state.portfolio_data,
        num_rows="fixed", width="stretch", hide_index=True,
        disabled=["Ticker"], key=f"portfolio_editor_{version}",
        column_config={
            "Ticker": st.column_config.TextColumn("Ticker", required=True),
            "Weight (%)": st.column_config.NumberColumn(
                "Weight (%)", min_value=0.0, max_value=100.0, step=1.0, format="%.2f",
            ),
        },
    )

    # Apply structural changes to the current editor result, preserving edited weights.
    if add_submitted or manual_submitted:
        candidate = (selected_ticker if add_submitted else manual_ticker).strip().upper()
        existing = edited_portfolio["Ticker"].fillna("").astype(str).str.strip().str.upper()
        if not candidate:
            st.error("Enter a ticker before adding an asset.")
        elif candidate in existing.tolist():
            st.error("This ticker is already in your portfolio. Edit its existing weight instead.")
        else:
            st.session_state.portfolio_data = pd.concat([
                edited_portfolio,
                pd.DataFrame({"Ticker": [candidate], "Weight (%)": [0.0]}),
            ], ignore_index=True)
            st.session_state.portfolio_editor_version += 1
            st.rerun()

    if not edited_portfolio.empty:
        with st.form("remove_assets_form"):
            rows_to_remove = st.multiselect(
                "Holdings to remove", options=list(range(len(edited_portfolio))),
                format_func=lambda i: str(edited_portfolio.iloc[i]["Ticker"]),
                key=f"remove_holdings_{version}",
            )
            remove_submitted = st.form_submit_button("Remove selected holdings", key="remove_assets")
        if remove_submitted:
            if not rows_to_remove:
                st.info("Select at least one holding to remove.")
            else:
                st.session_state.portfolio_data = edited_portfolio.drop(
                    edited_portfolio.index[rows_to_remove],
                ).reset_index(drop=True)
                st.session_state.portfolio_editor_version += 1
                st.rerun()

with st.sidebar:
    # Risk configuration
    st.header("Analysis settings")

    period_labels = {"1y": "1 year", "2y": "2 years", "5y": "5 years"}
    period = st.selectbox(
        "Price History",
        options=list(period_labels),
        index=1,
        format_func=period_labels.get,
    )

    confidence = st.selectbox(
        "VaR Confidence Level",
        [0.95, 0.99],
        format_func=lambda x: f"{x:.0%}",
    )

    calendar_labels = {
        "shared": "Stocks / ETFs / mixed · 252 observations/year",
        "crypto": "Crypto only · 365 days/year",
    }
    portfolio_calendar = st.selectbox(
        "Portfolio calendar", options=list(calendar_labels),
        format_func=calendar_labels.get, key="portfolio_calendar",
        help="Use crypto-only for daily crypto prices including weekends. Mixed portfolios use shared price dates.",
    )
    periods_per_year = 365 if portfolio_calendar == "crypto" else 252
    risk_horizon = "one_calendar_day" if portfolio_calendar == "crypto" else "one_observation_interval"
    interval_label = "calendar day" if portfolio_calendar == "crypto" else "shared-price interval"
    st.caption("Rebalancing on each observation · Transaction costs excluded")

# Clean the values entered in the table
ticker_column = (
    edited_portfolio["Ticker"].fillna("").astype(str).str.strip().str.upper()
)
weight_column = pd.to_numeric(edited_portfolio["Weight (%)"], errors="coerce")

# Validate the portfolio before downloading prices
if edited_portfolio.empty or ticker_column.eq("").any():
    st.error("Enter a ticker on every row.")
    st.stop()

if ticker_column.duplicated().any():
    st.error("Each ticker must appear only once.")
    st.stop()

if not weight_column.between(0, 100).all():
    st.error("Each weight must be a number between 0 and 100%.")
    st.stop()

total_weight = weight_column.sum()
portfolio_tab.caption(f"Total allocation: {total_weight:.2f}%")

if abs(total_weight - 100) > 0.0001:
    st.error("Allocation must total 100%.")
    st.stop()

portfolio_tab.success("Portfolio allocation is valid!")

# Prepare the inputs for the next step
active_assets = weight_column.gt(0)
tickers = ticker_column[active_assets].tolist()
weights = pd.Series(
    data=(weight_column[active_assets] / total_weight).to_numpy(),
    index=tickers,
    name="weight",
)

with portfolio_tab.expander("Active allocation details"):
    st.dataframe(weights.to_frame("Weight").style.format("{:.2%}"), width="stretch")

with portfolio_tab:
    st.subheader("Portfolio Concentration")
    weight_hhi = calculate_weight_concentration(weights)
    holdings_col, concentration_col, effective_col = st.columns(3)
    holdings_col.metric("Active holdings", len(weights), border=True)
    concentration_col.metric("Weight concentration (HHI)", f"{weight_hhi:.3f}", border=True)
    effective_col.metric("Effective number of holdings", f"{1.0 / weight_hhi:.2f}", border=True)
    st.caption(
        "HHI is the sum of squared allocation weights; effective holdings = 1 / HHI. "
        "These measures do not account for correlations or overlapping fund holdings."
    )

    st.subheader("Allocation by holding")
    st.bar_chart(
        weights.mul(100).to_frame("Allocation (%)"),
        horizontal=True, color="#2DD4BF", x_label="Allocation (%)",
    )

try:
    with st.spinner("Downloading market prices..."):
        prices = cached_load_prices(tuple(tickers), period)
except Exception as error:
    logger.error("market_data_load_failed error_type=%s", type(error).__name__)
    st.error(f"Unable to load market data: {error}")
    st.stop()

with data_details:
    st.subheader("Adjusted closing prices")
    st.dataframe(prices.tail(10), width="stretch")

    st.caption(
        f"{len(prices)} price rows retrieved. "
        "Showing the last 10 rows of adjusted closing prices."
    )



# Align price dates BEFORE returns so mixed portfolios retain weekend crypto moves.
try:
    daily_returns = prepare_price_returns(prices, periods_per_year=periods_per_year)
except ValueError as error:
    st.error(str(error))
    st.stop()

with overview_tab:
    st.caption(
        f"Calendar: {periods_per_year} observations/year. Returns use consecutive shared price dates; "
        "no missing prices are filled. In mixed portfolios, intervals may span weekends or holidays. "
        "Daily closes can use different market time zones; this is not synchronized intraday valuation."
    )

if len(daily_returns) < 2:
    st.error("Not enough shared price history to calculate returns.")
    st.stop()

# Use the existing portfolio module
portfolio_returns = calculate_portfolio_returns(
    daily_returns,
    weights,
)

with data_details:
    st.subheader("Portfolio returns between shared price dates")
    st.dataframe(
        portfolio_returns.tail(10).to_frame("Portfolio interval return")
        .style.format("{:.2%}"),
        width="stretch",
    )

    st.caption(
        f"{len(portfolio_returns)} return observations available for risk calculations."
    )

with correlation_panel:
    st.subheader("Asset Return Correlations")
    return_correlations = calculate_return_correlations(daily_returns)
    st.dataframe(
        return_correlations.style.format("{:.2f}", na_rep="—"),
        width="stretch",
    )
    st.caption(
        "Historical Pearson correlations using the same daily observations for all assets. "
        "Undefined values (for constant series) are shown as —. "
        "Correlations may change over time."
    )

with risk_overview:
    st.header("Risk estimates per observation")

    historical_var = calculate_historical_var(
        portfolio_returns, confidence=confidence
    )

    parametric_var = calculate_parametric_var(
        portfolio_returns, confidence=confidence
    )

    historical_es = calculate_historical_es(
        portfolio_returns, confidence=confidence
    )

    monte_carlo_var = calculate_monte_carlo_var(
        daily_returns,
        weights,
        confidence=confidence,
        num_simulations=10000,
        seed=42,
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Historical VaR", f"{historical_var:.2%}", border=True)
    col2.metric("Parametric VaR", f"{parametric_var:.2%}", border=True)
    col3.metric("Historical ES", f"{historical_es:.2%}", border=True)
    col4.metric("Monte Carlo VaR", f"{monte_carlo_var:.2%}", border=True)

    st.caption(
        f"Risk per {interval_label} · Confidence level: {confidence:.0%} · "
        f"{len(portfolio_returns)} historical returns · "
        "10,000 Monte Carlo simulations"
    )

with performance_panel:
    st.subheader("Performance over time")

    # Compound daily returns over the selected history
    cumulative_returns = calculate_cumulative_returns(portfolio_returns)

    # Convert decimal returns to percentages for the chart
    performance_chart = (
        cumulative_returns.mul(100)
        .to_frame("Cumulative return (%)")
    )

    st.line_chart(performance_chart, color="#2DD4BF", height=300)

    st.caption(
        "Compounded performance over the available return dates. "
        "Assumes rebalancing to the selected weights on each shared price date, "
        "without transaction costs."
    )

    annualized_return = calculate_annualized_return(portfolio_returns, periods_per_year=periods_per_year)

    annualized_volatility = calculate_annualized_volatility(portfolio_returns, periods_per_year=periods_per_year)

    st.caption(
        f"Annualization assumes {periods_per_year} observations per year. "
        "Calculated from the available shared-price return intervals."
    )

with drawdown_panel:
    st.subheader("Drawdown from the previous peak")

    drawdowns = calculate_drawdowns(portfolio_returns)
    maximum_drawdown = drawdowns.min()

    st.line_chart(
        drawdowns.mul(100).to_frame("Drawdown (%)"), color="#FB7185", height=220
    )

    st.caption(
        "Decline from the highest portfolio value reached so far, "
        "including the initial capital. "
        "Calculated over the available return dates."
    )

with overview_metrics:
    total_col, annual_col, volatility_col, drawdown_col = st.columns(4)
    total_col.metric("Cumulative Return", f"{cumulative_returns.iloc[-1]:.2%}", border=True)
    annual_col.metric("Annualized Return", f"{annualized_return:.2%}", border=True)
    volatility_col.metric("Annualized Volatility", f"{annualized_volatility:.2%}", border=True)
    drawdown_col.metric("Maximum Drawdown", f"{maximum_drawdown:.2%}", border=True)
overview_context.caption(
    f"{len(weights)} active holdings · {len(portfolio_returns)} shared return observations · "
    f"{portfolio_returns.index.min():%d %b %Y} – {portfolio_returns.index.max():%d %b %Y} · "
    f"Risk confidence: {confidence:.0%}"
)

with backtest_panel:
    st.header("Historical VaR Backtesting")

    backtest_window = periods_per_year

    if len(portfolio_returns) <= backtest_window:
        st.info(
            f"Backtesting requires more than {backtest_window} return observations. "
            "Select a longer price history."
        )
    else:
        backtest = backtest_historical_var(
            portfolio_returns,
            window=backtest_window,
            confidence=confidence,
        )

        exception_count = int(backtest["exception"].sum())
        exception_rate = backtest["exception"].mean()
        expected_rate = 1 - confidence

        days_col, exceptions_col, observed_col, expected_col = st.columns(4)

        days_col.metric("Intervals evaluated", len(backtest))
        exceptions_col.metric("VaR exceptions", exception_count)
        observed_col.metric("Observed exception rate", f"{exception_rate:.2%}")
        expected_col.metric("Nominal exception rate", f"{expected_rate:.2%}")

        st.line_chart(
            backtest[["loss", "var"]]
            .mul(100)
            .rename(columns={
                "loss": "Interval loss (%)",
                "var": "Historical VaR (%)",
            })
        )

        st.caption(
            f"Each VaR uses only the previous {backtest_window} return observations. "
            "An exception occurs when the interval loss exceeds VaR. "
            "Negative losses represent gains. "
            "The nominal exception rate is a reference, not a guarantee "
            "or a statistical validation of the model."
        )

        st.subheader("VaR Coverage — Kupiec Test")

        significance = 0.05

        coverage = kupiec_test(
            exception_count=exception_count,
            observation_count=len(backtest),
            confidence=confidence,
            significance=significance,
        )

        statistic_col, pvalue_col, expected_count_col = st.columns(3)

        statistic_col.metric(
            "Kupiec statistic",
            f"{coverage['statistic']:.3f}",
        )
        pvalue_col.metric(
            "Approximate p-value",
            f"{coverage['p_value']:.4f}",
        )
        expected_count_col.metric(
            "Expected exceptions",
            f"{coverage['expected_exceptions']:.2f}",
        )

        if coverage["reject_null"]:
            st.warning(
                "Nominal coverage rejected at the 5% significance level. "
                "The observed exception frequency differs significantly "
                "from the nominal rate under the test assumptions."
            )
        else:
            st.info(
                "Nominal coverage not rejected at the 5% significance level. "
                "This does not establish that the risk model is reliable."
            )

        st.caption(
            "Kupiec tests overall exception frequency, not independence "
            "or clustering over time. Its p-value uses an asymptotic "
            "chi-square approximation, which can be unreliable in small "
            "samples or when expected exceptions are rare."
        )

with stress_panel:
    st.header("Portfolio Stress Testing")

    st.write(
        "Enter a hypothetical price change for each asset. "
        "For example, -10 means a 10% decline."
    )

    stress_inputs = pd.DataFrame({
        "Ticker": weights.index.tolist(),
        "Shock (%)": [0.0] * len(weights),
    })

    edited_stress = st.data_editor(
        stress_inputs,
        hide_index=True,
        width="stretch",
        num_rows="fixed",
        disabled=["Ticker"],
        column_config={
            "Shock (%)": st.column_config.NumberColumn(
                "Shock (%)",
                min_value=-100.0,
                step=1.0,
                required=True,
            ),
        },
    )

    shocks = pd.Series(
        pd.to_numeric(
            edited_stress["Shock (%)"],
            errors="coerce",
        ).to_numpy() / 100,
        index=edited_stress["Ticker"],
    )

    try:
        stress_result = calculate_stress_impact(weights, shocks)
    except ValueError as error:
        st.error(f"Check the scenario: {error}")
    else:
        scenario_return = stress_result["contribution"].sum()

        st.metric(
            "Portfolio return under scenario",
            f"{scenario_return:.2%}",
        )

        st.dataframe(
            stress_result.mul(100).rename(columns={
                "weight": "Weight (%)",
                "shock": "Shock (%)",
                "contribution": "Contribution (percentage points)",
            }).style.format("{:.2f}"),
            width="stretch",
        )

    st.caption(
        "Hypothetical scenario, not a forecast or a probability estimate. "
        "Uses portfolio weights before the shocks, with no trading "
        "during the scenario and no transaction costs."
    )

with reports_tab:
    st.header("Performance Report")

    try:
        performance_report = build_performance_report(
            weights=weights,
            portfolio_returns=portfolio_returns,
            cumulative_return=cumulative_returns.iloc[-1],
            annualized_return=annualized_return,
            annualized_volatility=annualized_volatility,
            maximum_drawdown=maximum_drawdown,
            periods_per_year=periods_per_year,
            shared_price_calendar=True,
        )

        performance_report["risk"] = build_risk_report(
            confidence=confidence,
            historical_var=historical_var,
            parametric_var=parametric_var,
            historical_es=historical_es,
            monte_carlo_var=monte_carlo_var,
            horizon=risk_horizon,
        )


        report_json = json.dumps(performance_report, indent=2, allow_nan=False)
    except ValueError as exc:
        st.error(f"Unable to generate performance report: {exc}")
    else:
        with st.expander("Preview performance report"):
            st.json(performance_report)

            analysis_prompt = build_analysis_prompt(performance_report)

        st.download_button(
            "Download analysis request (TXT)",
            data=analysis_prompt,
            file_name="riskpilot_analysis_request.txt",
            mime="text/plain",
        )

        with st.expander("Factual Portfolio Summary", expanded=True):
            st.text(build_factual_summary(performance_report))
            st.caption("Generated from calculated metrics using fixed definitions.")

        if os.getenv("RISKPILOT_LLM_ENABLED", os.getenv("RISKPILOT_LOCAL_LLM", "0")) == "1":
            st.subheader("AI Portfolio Summary")
            st.warning(
                "Unvalidated AI draft: may contain factual or financial errors. "
                "Check against the factual summary above."
            )

            try:
                observations = build_performance_observations(performance_report)
            except ValueError as exc:
                st.error(f"Unable to build Python reference observations: {exc}")
            else:
                reference_column = st.expander("Python reference observations")
                draft_column = st.container(border=True)
                with reference_column:
                    st.markdown("**Python reference observations**")
                    st.text(observations["reference_commentary"])
                    st.caption("Calculated from unrounded metrics; no LLM generation.")
                with draft_column:
                    st.markdown("**AI commentary**")
                    st.caption(
                        "Compare meaning with the Python reference and factual summary. "
                        "This display does not automatically validate the commentary."
                    )
                    if st.button("Generate AI summary", key="generate_ai_draft"):
                        try:
                            with st.spinner("Generating AI summary..."):
                                analysis = generate_local_analysis(performance_report)
                                validate_structured_metrics(
                                    analysis["metrics"], performance_report
                                )
                        except (RuntimeError, ValueError) as exc:
                            if isinstance(exc, ValueError):
                                logger.warning("local_ai_draft_rejected error_type=%s", type(exc).__name__)
                            else:
                                logger.error("local_ai_generation_failed error_type=%s", type(exc).__name__)
                            st.error(str(exc))
                        else:
                            st.text(analysis["commentary"])

        st.download_button(
            "Download performance report (JSON)",
            data=report_json,
            file_name="riskpilot_performance_report.json",
            mime="application/json",
        )
