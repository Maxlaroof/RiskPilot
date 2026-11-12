# RiskPilot

A portfolio risk analytics application built with Python and Streamlit,
containerized with Docker and deployed on Azure Container Apps.

## Overview

RiskPilot explores the full engineering workflow behind a financial
analytics application: market data retrieval, portfolio calculations,
automated testing, containerization and cloud deployment.

The current version provides quantitative portfolio analytics.
LLM-assisted analysis is planned and is not yet implemented.

## Live demo

https://riskpilot-app.bravewave-db582682.germanywestcentral.azurecontainerapps.io/

The first request may take longer while the application starts.
Demo availability depends on the project's student cloud credits.

## Features

- Interactive portfolio editor with ticker and allocation validation.
- Historical adjusted prices retrieved through yfinance.
- Cached market data retrieval.
- Configurable price history and risk confidence level.
- Weighted daily portfolio returns.
- Historical Value at Risk (VaR).
- Parametric VaR under a normal-distribution assumption.
- Historical Expected Shortfall (ES).
- Monte Carlo VaR using simulated asset returns.
- Cumulative return and annualized performance indicators.
- Drawdown chart and maximum drawdown.

## Architecture

Market data → Python analytics modules → Streamlit dashboard

GitHub Actions → Automated tests → Docker build
→ Container startup check → GitHub Container Registry

Azure Container Apps runs the published container image.
Azure deployment is currently configured manually through the portal.

## Project structure

- `app.py`: Streamlit interface and analysis workflow.
- `market_data.py`: price retrieval and data checks.
- `portfolio.py`: weighted portfolio returns.
- `risk.py`: VaR and Expected Shortfall calculations.
- `performance.py`: performance and drawdown calculations.
- `tests/`: automated tests.
- `Dockerfile`: application container definition.
- `.github/workflows/tests.yml`: continuous integration and image publication.

## Run locally

Use Python 3.12.

From the project directory:

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

## Run tests

    python -m pip install -r requirements-dev.txt
    python -m pytest -v

The current suite contains 15 tests covering portfolio calculations,
risk metrics, performance, selected market-data failure cases and
the Streamlit interface.

Passing these tests does not constitute complete financial model validation.

## Run with Docker

Build the image:

    docker build -t riskpilot:local .

Start the application:

    docker run --rm --name riskpilot -p 127.0.0.1:8502:8501 riskpilot:local

Open http://localhost:8502 in your browser.

## Continuous integration

The GitHub Actions workflow:

1. Installs application and test dependencies.
2. Checks dependency compatibility.
3. Runs the automated tests.
4. Builds the Docker image.
5. Checks the container's Streamlit health endpoint.
6. Publishes the image to GHCR after successful checks on pushes to `main`.

The health check verifies server startup.
It does not independently validate every dashboard calculation.

Published image:

    ghcr.io/maxlaroof/riskpilot:latest

Images are also tagged with the corresponding Git commit SHA.
Publishing a new image does not automatically update the Azure deployment.

## Financial assumptions and limitations

- Portfolio weights are long-only and total 100%.
- The return calculation assumes daily rebalancing to the selected weights.
- Transaction costs, taxes and slippage are excluded.
- Annualization assumes 252 trading sessions per year.
- Risk estimates use a one-trading-day horizon.
- Parametric and Monte Carlo estimates rely on distribution assumptions.
- Historical estimates depend on the selected sample and may miss future extremes.
- Market data availability and quality depend on the external provider.
- Currency conversion and multi-currency portfolio accounting are not implemented.
- The tool does not yet include systematic VaR backtesting or stress testing.

RiskPilot is an educational engineering project, not an investment
recommendation or a production-validated risk system.

## Cloud deployment

- Platform: Azure Container Apps.
- Region: Germany West Central.
- Workload profile: Consumption.
- Container resources: 0.5 vCPU and 1 GiB memory.
- Scaling configuration: minimum 0 replicas, maximum 1 replica.
- Public HTTPS endpoint.
- Persistent application log storage is disabled for the initial demo.

Cloud usage is monitored through a budget alert.
Budget alerts and replica limits do not impose a hard spending cap.

## Roadmap

- Expand input validation and test coverage.
- Add rolling out-of-sample VaR backtesting.
- Add stress scenarios and portfolio diversification analysis.
- Build LLM-assisted explanations grounded in calculated metrics.
- Evaluate the accuracy and reliability of generated explanations.
- Make cloud infrastructure and deployments reproducible.
- Improve observability, documentation and the demo experience.